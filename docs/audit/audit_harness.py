"""Read-only production audit. All generated files stay beside this harness."""
import argparse
import ast
import cProfile
import dataclasses as dc
import importlib.metadata
import json
import math
import platform
import pstats
import runpy
import statistics
import sys
import time
import traceback
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from uuid import UUID, uuid4

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT/n/'src') for n in ('FAR.contracts','FAR.local-affect-detector')]
from far_contracts import *
from far_local_affect_detector import *
import far_local_affect_detector.detector as implementation


class AuditClock:
    timeline_id = UUID(int=1)
    def __init__(self, real=False): self.reads=[]; self.real=real
    def now(self):
        value=time.perf_counter_ns() if self.real else len(self.reads)
        self.reads.append(value)
        return value


def save(name,value):
    (HERE/name).write_text(json.dumps(value,indent=2,default=str)+'\n',encoding='utf-8')


def setup(channels=1,rate=48000,limits=None,profile=None,real=False):
    ids=tuple(f'ch{i}' for i in range(channels));clock=AuditClock(real)
    profile=profile or StreamingAudioPainProfile(channel_ids=ids)
    sensor=UUID(int=2);reg=AudioRegistration('audit','session','epoch','adc',rate,ids)
    d=AudioPainDetector(sensor_id=sensor,detector_id=UUID(int=3),clock=clock,profile=profile,limits=limits);d.start()
    return d,reg,sensor,clock


def chunk(reg,sensor,start,x,layout='interleaved',order=None):
    x=np.asarray(x,dtype=np.float32)
    if x.ndim==1:x=x[:,None]
    order=order or reg.channel_ids
    columns=[reg.channel_ids.index(c) for c in order]
    audio=InterleavedAudio(order,x[:,columns].tobytes()) if layout=='interleaved' else PlanarAudio(order,tuple(x[:,i].tobytes() for i in columns))
    return SensoryChunk(uuid4(),sensor,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(reg,start,start+len(x),audio))


def notification(reg,sensor,a,b=None,reason=DiscontinuityReason.MISSING_DATA):
    details=AudioDiscontinuityDetails(reg,reg.channel_ids,a,b) if b is not None else AudioDiscontinuityDetails(reg,reg.channel_ids,gap_anchor_frame=a)
    return SensorDiscontinuity(uuid4(),sensor,0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),reason,details)


def signature(s):
    return (s.context.frontier_frame,s.intensity,s.known_intensity_lower_bound,s.assessment.value,
            tuple((v.mechanism.value,v.channel_id,v.status.value,v.value,v.supported_until_frame) for v in s.mechanisms))


def expected_counts(n,rate,channels=1):
    # Literal approved schedule, independently enumerated with exact integers.
    pairs=((6000000,2000000),(48000000,12000000),(80000000,20000000),(1500000,500000),(16000000,4000000),(4000000,4000000))
    counts=[]
    for window,hop in pairs:
        length=(window*rate+500000000)//1000000000
        j=0
        while length+j*hop*rate//1000000000<=n:j+=1
        counts.append(j)
    return counts,sum(counts)*channels


def correctness():
    results=[]
    def check(name,fn):
        try: detail=fn();results.append(dict(name=name,status='PASS',detail=detail))
        except Exception as e: results.append(dict(name=name,status='FAIL',error=repr(e),traceback=traceback.format_exc()))
    def rates_counts():
        observations=[]
        for rate in (8000,16000,24000,44100,48000,96000):
            for channels in (1,2,4):
                d,r,s,c=setup(channels,rate);n=rate//10
                out=d.process(chunk(r,s,0,np.zeros((n,channels))));counts,total=expected_counts(n,rate,channels)
                assert len(out.states)==total,(rate,channels,len(out.states),total)
                assert all(x.intensity==0 for x in out.states if x.assessment is AssessmentStatus.COMPLETE)
                assert len(c.reads)==1+2*total
                assert all(v.evaluated_at<x.evaluated_at for x in out.states for v in x.mechanisms if v.status is ContributionStatus.VALID)
                observations.append((rate,channels,total,counts));d.close()
        return observations
    check('independent_counts_all_rates_1_2_4_channels',rates_counts)
    def fixture():
        p=StreamingAudioPainProfile()
        expected={'level':(6000000,2000000),'frequency':(48000000,12000000),'concentration':(80000000,20000000),'transient':(1500000,500000),'sharpness':(16000000,4000000),'exposure':(4000000,4000000)}
        for name,(window,hop) in expected.items():assert dc.astuple(getattr(p,name).schedule)==(window,hop)
        for value,expected_value in ((p.level.response_dbfs,(-15,-4.5,1.6)),(p.frequency.excess_power_response_dbfs,(-24,-9,1.3)),(p.frequency.level_gate_dbfs,(-42,-21,1)),(p.concentration.level_gate_dbfs,(-38,-17,1)),(p.concentration.concentration_response,(.55,.9,1.4)),(p.transient.crest_response_db,(8,19,1.2)),(p.transient.rise_response_db_per_s,(2400,10000,1.3)),(p.transient.peak_gate_amplitude,(.12,.72,1.3)),(p.transient.transformed_response,(.15,.85,1.1)),(p.sharpness.level_gate_dbfs,(-38,-17,1)),(p.sharpness.response,(.2,.7,1.2)),(p.exposure.load_response_dbfs,(-45,-10,1.1)),(p.exposure.exposure_response,(.75,2.5,1.2))):assert dc.astuple(value)==expected_value
        assert p.frequency.knots_hz_gain_db==((100.,0.),(700.,0.),(2500.,5.),(6000.,7.),(14000.,2.),(22000.,0.))
        assert (p.exposure.accumulation_per_second,p.exposure.recovery_seconds,p.recovery.short_gap_limit_ns)==(.1,35,150000000)
        return dict(matched=True)
    check('literal_approved_fixture',fixture)
    def direct_dft():
        from far_local_affect_detector._spectral import spectrum
        rng=np.random.default_rng(59)
        for n in (117,128):
            x=rng.uniform(-1,1,n);k=1<<(n-1).bit_length();w=np.array([.5-.5*math.cos(2*math.pi*j/n) for j in range(n)])
            transform=np.exp(-2j*np.pi*np.arange(k//2+1)[:,None]*np.arange(n)[None,:]/k)@(x*w)
            reference=np.abs(transform)**2/(k*sum(w*w));reference[1:-1]*=2
            f,q=spectrum(x,48000,0,24000);assert np.max(np.abs(q-reference))<1e-13
            assert abs(sum(q)-sum((x*w)**2)/sum(w*w))<1e-13
        return dict(seed=59,max_tolerance=1e-13)
    check('direct_dft_hann_parseval_independent_of_fft',direct_dft)
    def gap_forward():
        d,r,s,c=setup();d.process(chunk(r,s,0,np.full(480,.2)));before=d._lanes['ch0'].exposure
        # A future notification must not silently skip an earlier unobserved hole.
        try:d.notify_discontinuity(notification(r,s,10000,10048))
        except DetectorInputError:return dict(rejected=True)
        after=d._lanes['ch0'].exposure
        d.process(chunk(r,s,10048,np.zeros(192)))
        resumed=d._lanes['ch0'].exposure
        assert resumed==0,dict(before=before,after_notification=after,after_valid_silence=resumed,cursor=d._lanes['ch0'].cursor)
    check('forward_notification_accounts_for_entire_missing_interval',gap_forward)
    def late_contradiction():
        d,r,s,c=setup();d.process(chunk(r,s,0,np.full(480,.2)))
        d.notify_discontinuity(notification(r,s,480,528));d.process(chunk(r,s,528,np.full(480,.2)))
        d.notify_discontinuity(notification(r,s,1008,1056));sequence=d._sequence
        try:d.notify_discontinuity(notification(r,s,480,1200))
        except DetectorInputError:assert d._sequence==sequence;return dict(rejected=True)
        raise AssertionError('Accepted gap [480,1200) contradicting previously used valid [528,1008) while another gap is open')
    check('late_contradiction_rejected_while_different_gap_open',late_contradiction)
    def contracts():
        d,r,s,c=setup();state=d.process(chunk(r,s,0,np.zeros(4800))).states[-1]
        record=next(v for v in state.mechanisms if v.status is ContributionStatus.VALID)
        foreign=dc.replace(record.source_evidence[0],registration=dc.replace(r,epoch_id='foreign'))
        changed=dc.replace(record,source_evidence=(foreign,))
        try:dc.replace(state,mechanisms=tuple(changed if v is record else v for v in state.mechanisms))
        except ValueError:return dict(rejected=True)
        raise AssertionError('LocalPainState accepts contributor evidence from a foreign epoch absent from aggregate provenance')
    check('state_contract_rejects_foreign_contribution_provenance',contracts)
    def duplicates():
        d,r,s,c=setup();state=d.process(chunk(r,s,0,np.zeros(4800))).states[-1]
        try:dc.replace(state,source_evidence=state.source_evidence+(state.source_evidence[0],))
        except ValueError:return dict(rejected=True)
        raise AssertionError('LocalPainState accepts identical duplicate source spans, contrary to approved schema invariant')
    check('state_contract_excludes_identical_duplicate_spans',duplicates)
    def occurrence_duplicates():
        d,r,s,c=setup();span=AudioEvidenceSpan(uuid4(),r,0,1,('ch0',))
        try:LocalPain(uuid4(),s,uuid4(),(span.chunk_id,),0,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),(span,span),.1)
        except ValueError:return dict(rejected=True)
        raise AssertionError('Shared LocalPain accepts identical duplicate evidence spans')
    check('occurrence_contract_excludes_duplicate_spans',occurrence_duplicates)
    def partitions():
        rng=np.random.default_rng(20261209);x=rng.normal(0,.035,(4800,2)).astype(np.float32);x[900:916,0]=.8;x[1700:1750,1]=np.nan
        def run(sizes,layout,order):
            d,r,s,c=setup(2);out=[];start=0
            for size in sizes:
                z=x[start:start+size]
                if not len(z):break
                out.extend(d.process(chunk(r,s,start,z,layout,order)).states);start+=len(z)
            assert start==4800
            sig=[signature(v) for v in out];frozen=repr(out[0]);d.close();assert repr(out[0])==frozen
            return sig
        base=run([4800],'interleaved',('ch0','ch1'))
        for i in range(5):assert run(np.random.default_rng(100+i).integers(1,501,100),'planar',('ch1','ch0'))==base
        return dict(seed=20261209,partition_seeds=list(range(100,105)),states=len(base))
    check('random_invalid_stereo_layout_partition_immutability',partitions)
    def math_integrator():
        d,r,s,c=setup(2);d.process(chunk(r,s,0,np.zeros((100,2))));evidence=(AudioEvidenceSpan(uuid4(),r,0,100,('ch0',)),)
        for ch in r.channel_ids:
            for m in MechanismId:
                value={('ch0',MechanismId.LEVEL):.2,('ch0',MechanismId.FREQUENCY):.3,('ch1',MechanismId.LEVEL):.5}.get((ch,m),0.)
                spans=tuple(dc.replace(v,channel_ids=(ch,)) for v in evidence)
                d._values[m,ch]=MechanismContribution(m,ch,ContributionStatus.VALID,value,0,1000,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),spans)
        out=d._snapshot(100,evidence);assert abs(out.intensity-.5)<1e-14
        d._values[MechanismId.LEVEL,'ch1']=dc.replace(d._values[MechanismId.LEVEL,'ch1'],status=ContributionStatus.UNAVAILABLE,value=None,evidence_interval=None,source_evidence=())
        out=d._snapshot(100,evidence);assert out.intensity is None and abs(out.known_intensity_lower_bound-.44)<1e-14 and out.possible_intensity_upper_bound==1
        return dict(complete=.5,partial_lower=out.known_intensity_lower_bound)
    check('independent_complement_channelmax_and_unknown',math_integrator)
    def fractional():
        d,r,s,c=setup(rate=44100);captured=[];original=d._evaluate
        def evaluate(ch,m,a,b):
            if m is MechanismId.EXPOSURE:captured.append((a,b))
            return original(ch,m,a,b)
        with patch.object(d,'_evaluate',side_effect=evaluate):
            for a in range(0,4410,37):d.process(chunk(r,s,a,np.full(min(37,4410-a),.2)))
            d.close()
        assert captured[0][0]==0 and captured[-1][1]==4410
        assert all(a[1]==b[0] for a,b in zip(captured,captured[1:]))
        return dict(cells=len(captured),frames=sum(b-a for a,b in captured))
    check('fractional_exposure_and_terminal_exact_cover',fractional)
    def concurrent():
        def work(_):
            d,r,s,c=setup();out=d.process(chunk(r,s,0,np.zeros(4800)));d.close();return [signature(x) for x in out.states]
        with ThreadPoolExecutor(max_workers=2) as pool:a,b=pool.map(work,range(2))
        assert a==b;return dict(states=len(a))
    check('concurrent_independent_instances',concurrent)
    def failures():
        d,r,s,c=setup();prior=d.process(chunk(r,s,0,np.zeros(480)));old=repr(prior)
        with patch.object(d,'_evaluate',side_effect=RuntimeError('audit injected DSP')):
            try:d.process(chunk(r,s,480,np.zeros(480)))
            except DetectorProcessingError:pass
            else:raise AssertionError('missing failure')
        assert d.state is DetectorState.FAILED and repr(prior)==old;assert not d.close().states;assert not d.close().states
        return dict(fail_stop=True,prior_unchanged=True)
    check('fault_injection_and_old_output_lifetime',failures)
    def reason_matrix():
        obs=[]
        for reason in DiscontinuityReason:
            d,r,s,c=setup();d.process(chunk(r,s,0,np.full(384,.2)));before=d._lanes['ch0'].exposure
            d.notify_discontinuity(notification(r,s,384,432,reason))
            expected=0 if reason in (DiscontinuityReason.SOURCE_RESTART,DiscontinuityReason.SOURCE_RECONFIGURATION) else before
            assert d._lanes['ch0'].exposure==expected;obs.append((reason.value,expected))
        return obs
    check('discontinuity_reason_matrix',reason_matrix)
    save('independent-tests.json',results);print(json.dumps(results,indent=2))


def waveform(kind,a,n,rate,channels):
    t=np.arange(a,a+n)/rate
    if kind=='silence':x=np.zeros(n)
    elif kind=='weak':x=10**(-70/20)*np.sin(2*np.pi*1000*t)
    elif kind=='positive':x=np.full(n,.8)
    elif kind=='mixed':x=.15*np.sin(2*np.pi*1000*t)+.18*np.sin(2*np.pi*6000*t)
    elif kind=='invalid':x=np.zeros(n);x[(np.arange(a,a+n)%480)<24]=np.nan
    elif kind=='transient':x=np.zeros(n);x[(np.arange(a,a+n)%4800)<24]=.75
    elif kind=='exposure':x=np.sqrt(2)*10**(-27/20)*np.sin(2*np.pi*1000*t);x[t>=30]=0
    else:raise ValueError(kind)
    return np.repeat(x[:,None],channels,axis=1)


def measure(kind='silence',seconds=1,channels=1,block=480,rate=48000,trace=False,profile=False,preload=0,layout='interleaved',real=False):
    d,r,s,clock=setup(channels,rate,real=real)
    if kind=='exposure':
        p=dc.replace(d.profile,frequency=dc.replace(d.profile.frequency,knots_hz_gain_db=((100.,0.),(22000.,0.))))
        d.close();d,r,s,clock=setup(channels,rate,profile=p,real=real)
    for a in range(0,round(preload*rate),block):d.process(chunk(r,s,a,waveform(kind,a,min(block,round(preload*rate)-a),rate,channels),layout))
    start_frame=round(preload*rate);nframes=round(seconds*rate);times=[];outputs=refs=max_batch=0;error=0.;first=None;retained=[]
    profiler=cProfile.Profile() if profile else None
    if trace:tracemalloc.start();before=tracemalloc.take_snapshot()
    wall0=time.perf_counter();cpu0=time.process_time()
    if profiler:profiler.enable()
    for offset in range(0,nframes,block):
        a=start_frame+offset;n=min(block,nframes-offset);data=chunk(r,s,a,waveform(kind,a,n,rate,channels),layout)
        t=time.perf_counter_ns();out=d.process(data);times.append(time.perf_counter_ns()-t)
        outputs+=len(out.states);max_batch=max(max_batch,len(out.states));refs+=sum(len(v.source_evidence)+sum(len(m.source_evidence) for m in v.mechanisms) for v in out.states)
        if kind=='exposure':
            for v in out.states:
                if first is None and v.known_intensity_lower_bound>0:first=v.context.frontier_frame
            elapsed=d._lanes['ch0'].exposure_end/rate
            load=(((-27)-(-45))/((-10)-(-45)))**1.1
            expected=.1*35*load*(-math.expm1(-min(elapsed,30)/35))*math.exp(-max(0,elapsed-30)/35)
            error=max(error,abs(d._lanes['ch0'].exposure-expected))
        if offset==0 or offset+n==nframes:retained.append(dict(at_frame=a+n,chunks=len(d._chunks),lineage=sum(len(v.lineage) for v in d._lanes.values()),raw_frames=sum(len(v.raw) for v in d._lanes.values())))
        del out
    if profiler:profiler.disable()
    wall=time.perf_counter()-wall0;cpu=time.process_time()-cpu0
    result=dict(kind=kind,seconds=seconds,preload_seconds=preload,rate=rate,channels=channels,block_frames=block,layout=layout,traced=trace,profiled=profile,wall_seconds=wall,cpu_seconds=cpu,rtf=seconds/wall,latency_ms=dict(zip(('p50','p95','p99','max'),[float(v)/1e6 for v in (*np.percentile(times,[50,95,99]),max(times))])),states=outputs,evidence_references=refs,max_batch=max_batch,retained=retained,resource_outcome='SUCCESS')
    if trace:
        after=tracemalloc.take_snapshot();result['tracemalloc_current_peak']=tracemalloc.get_traced_memory();result['allocation_live_deltas']=[dict(location=str(v.traceback),size_diff=v.size_diff,count_diff=v.count_diff) for v in after.compare_to(before,'lineno')[:30]];tracemalloc.stop()
    if kind=='exposure':
        crossing=-35*math.log(1-.75/(.1*35*load));expected_first=(math.floor(crossing/.004)+1)*round(.004*rate)
        assert first==expected_first,(first,expected_first)
        assert error<1.3e-9,error
        counts,expected_total=expected_counts(nframes,rate,channels);assert outputs==expected_total
        result.update(first_positive_frame=first,derived_positive_frame=expected_first,max_ode_error=error,derived_output_count=expected_total)
    if profiler:
        tag=f'{kind}-{channels}ch-{block}f-pre{preload}'
        profiler.dump_stats(str(HERE/(tag+'.pstats')))
        stats=pstats.Stats(profiler)
        result['profile_total_self_seconds']=stats.total_tt
        result['functions']=[dict(file=k[0],line=k[1],name=k[2],primitive_calls=v[0],calls=v[1],self_seconds=v[2],cumulative_seconds=v[3]) for k,v in sorted(stats.stats.items(),key=lambda kv:kv[1][2],reverse=True)]
    d.close();return result


def baseline():
    b=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'));b['run'](.1,1,10)
    runs=[]
    for ch,trace,repeats in ((1,False,3),(4,False,3),(1,True,3)):
        for i in range(repeats):
            t=time.process_time();result=b['run'](1,ch,10,False,trace);result.update(repeat=i,cpu_seconds=time.process_time()-t,rtf=1/result['wall_seconds']);runs.append(result);print(json.dumps(result),flush=True)
    for i in range(2):
        result=measure('exposure',40,1,12000);result['repeat']=i;runs.append(result);print(json.dumps(result),flush=True)
    save('baseline-reproduction.json',runs)


def matrix():
    runs=[]
    cases=[('positive',.25,1,b,0) for b in (48,240,480,960,4800,12000)]
    cases += [('silence',1,ch,480,0) for ch in (1,2,4)]
    cases += [(kind,.25,1,480,0) for kind in ('weak','mixed','transient','invalid')]
    cases += [('positive',.1,1,b,pre) for b in (4800,12000) for pre in (0,1,5)]
    for kind,seconds,ch,block,pre in cases:
        try:result=measure(kind,seconds,ch,block,preload=pre)
        except Exception as e:result=dict(kind=kind,seconds=seconds,channels=ch,block_frames=block,preload_seconds=pre,resource_outcome=repr(e))
        runs.append(result);save('benchmark-matrix.json',runs);print(json.dumps(result),flush=True)


def profiles():
    runs=[]
    for kwargs in (dict(),dict(channels=4),dict(kind='positive',seconds=.1,block=4800,preload=5),dict(kind='invalid',seconds=.1)):
        result=measure(profile=True,**kwargs);runs.append(result);print(json.dumps({k:v for k,v in result.items() if k!='functions'}),flush=True)
    save('cpu-profiles.json',runs)
    result=measure('positive',.2,trace=True);save('allocations.json',result)


def latency():
    results=[]
    for block in (480,4800,12000):
        d,r,s,c=setup(real=True);data=chunk(r,s,0,np.full(block,.9));batch_times=[];ctor=implementation.AudioPainStateBatch
        def batch(*args,**kw):
            t=time.perf_counter_ns();v=ctor(*args,**kw);batch_times.append(time.perf_counter_ns()-t);return v
        before=time.perf_counter_ns()
        with patch.object(implementation,'AudioPainStateBatch',side_effect=batch):out=d.process(data)
        returned=time.perf_counter_ns();positive=next(v for v in out.states if v.known_intensity_lower_bound>0)
        results.append(dict(block_frames=block,states=len(out.states),first_positive_endpoint=positive.context.frontier_frame,internal_positive_after_entry_ms=(positive.detected_at-before)/1e6,positive_to_caller_access_ms=(returned-positive.detected_at)/1e6,process_wall_ms=(returned-before)/1e6,batch_validator_ms=sum(batch_times)/1e6));d.close()
    save('delivery-latency.json',results);print(json.dumps(results,indent=2))


def stress(budget):
    limits=dc.replace(AudioPainResourceLimits(),max_retained_chunk_records=300000,max_retained_source_spans=600000,max_batch_span_references=20000000,max_logical_state_bytes=536870912)
    d,r,s,c=setup(limits=limits);start=time.perf_counter();frames=240000;states=0;checkpoints=[];completed=0;status='COMPLETED';exc=None
    for a in range(frames):
        if time.perf_counter()-start>budget:status='NOT COMPLETED - wall budget';break
        value=0 if a<48000 or a>=192000 else math.sqrt(2)*10**(-70/20)*math.sin(2*math.pi*1000*a/48000) if a<96000 or a>=144000 else .8
        try:out=d.process(chunk(r,s,a,[value]));states+=len(out.states);completed=a+1
        except Exception as e:status='FAILED';exc=repr(e);break
        if completed%4800==0:
            v=dict(frames=completed,seconds=completed/48000,wall=time.perf_counter()-start,states=states,chunks=len(d._chunks),lineage=len(d._lanes['ch0'].lineage));checkpoints.append(v);print(json.dumps(v),flush=True)
    result=dict(status=status,exception=exc,requested_frames=frames,completed_frames=completed,completed_audio_seconds=completed/48000,wall_seconds=time.perf_counter()-start,budget_seconds=budget,states=states,limits=dc.asdict(limits),checkpoints=checkpoints)
    d.close();save('five-second-one-frame-stress.json',result);print(json.dumps(result),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('correctness','baseline','matrix','profiles','latency','stress'));p.add_argument('--budget',type=float,default=120)
    args=p.parse_args();globals()[args.mode](args.budget) if args.mode=='stress' else globals()[args.mode]()
