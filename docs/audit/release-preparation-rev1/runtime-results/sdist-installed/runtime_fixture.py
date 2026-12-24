"""Current/baseline isolated numerical, performance and bounded-state experiments."""
import sys,json,time,math,runpy,cProfile,pstats,tracemalloc,statistics,hashlib
from pathlib import Path
from dataclasses import replace,asdict
from uuid import UUID,uuid4
import numpy as np
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
mode=sys.argv[1];old=len(sys.argv)>2 and sys.argv[2]=='baseline'
import far_contracts as fc
import far_local_affect_detector as lad
assert Path(fc.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'contracts source leakage'
assert Path(lad.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), 'detector source leakage'
from far_local_affect_detector.detector import MechanismId
class Clock:
    timeline_id=UUID(int=1)
    def __init__(self):self.t=0
    def now(self):self.t+=1;return self.t
def save(name,value):(BASE/name).write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')
interval=fc.EvidenceInterval(fc.TemporalStatus.UNSYNCHRONIZED,None,None,None)
def setup(ch=1,flat=False,limits=None):
    ids=tuple('ch'+str(i) for i in range(ch));p=lad.StreamingAudioPainProfile(channel_ids=ids)
    if flat:p=replace(p,frequency=replace(p.frequency,knots_hz_gain_db=((100.,0.),(22000.,0.))))
    clock=Clock()
    if mode=='bench-agent':
        from far_clock import AgentClock,ManualTimeSource
        owner=AgentClock(ManualTimeSource());owner.start();clock=owner.view
    r=fc.AudioRegistration('synthetic','session','epoch','adc',48000,ids)
    d=lad.AudioPainDetector(sensor_id=UUID(int=2),detector_id=UUID(int=3),clock=clock,profile=p,limits=limits);d.start();return d,r,clock
def chunk(r,a,x):
    x=np.asarray(x,dtype=np.float32)
    if x.ndim==1:x=x[:,None]
    return fc.SensoryChunk(uuid4(),UUID(int=2),interval,fc.AudioPayload(r,a,a+len(x),fc.InterleavedAudio(r.channel_ids,x.tobytes())))
def signals(batch):return batch.states if old else batch.signals
def retained(d):return dict(raw=sum(len(l.raw) for l in d._lanes.values()),values=len(d._values),lanes=len(d._lanes),active_gaps=sum(l.unavailable for l in d._lanes.values()),registration=d._registration is not None,owner_keys=sorted(d.__dict__))
def run(seconds=1,ch=1,block=480,kind='silence',trace=False,checkpoint=False):
    d,r,clock=setup(ch,kind=='exposure');times=[];count=0;points=[];errors=[];onset=None
    original=d._evaluate
    def observe(c,m,a,b):
        nonlocal onset
        v=original(c,m,a,b)
        if m is MechanismId.EXPOSURE:
            elapsed=b/48000;load=(18/35)**1.1
            expected=3.5*load*(-math.expm1(-min(elapsed,30)/35))*math.exp(-max(0,elapsed-30)/35)
            errors.append(abs(d._lanes[c].exposure-expected))
            if onset is None and d.profile.exposure.exposure_response(d._lanes[c].exposure)>0:onset=b
        return v
    if kind=='exposure':d._evaluate=observe
    if trace:tracemalloc.start()
    start=time.perf_counter();cpu=time.process_time();completed=0
    for frame in range(0,round(seconds*48000),block):
        if kind=='stress' and time.perf_counter()-start>240:break
        n=min(block,round(seconds*48000)-frame);t=np.arange(frame,frame+n)/48000
        if kind=='stress':x=np.where((t<1)|(t>=4),0,np.where((t<2)|(t>=3),math.sqrt(2)*10**(-70/20)*np.sin(2*np.pi*1000*t),.8))
        elif kind=='exposure':x=np.where(t<30,math.sqrt(2)*10**(-27/20)*np.sin(2*np.pi*1000*t),0)
        elif kind=='positive':x=np.full(n,.8)
        elif kind=='weak':x=math.sqrt(2)*10**(-70/20)*np.sin(2*np.pi*1000*t)
        elif kind=='mixed':x=.08*np.sin(2*np.pi*1000*t)+.03*np.sin(2*np.pi*4500*t)
        elif kind=='transient':x=np.where((np.arange(frame,frame+n)%480)==0,.9,0)
        elif kind=='invalid':x=np.where((np.arange(frame,frame+n)%400)<12,np.nan,0)
        else:x=np.zeros(n)
        data=np.repeat(x[:,None],ch,axis=1);value=chunk(r,frame,data)
        before=time.perf_counter();out=d.process(value);times.append(time.perf_counter()-before);count+=len(signals(out));del out;completed=frame+n
        if checkpoint and (frame+n)%(48000 if block>1 else 4800)==0:points.append(dict(frames=frame+n,wall=time.perf_counter()-start,**retained(d)))
    wall=time.perf_counter()-start;cpu=time.process_time()-cpu
    heap=tracemalloc.get_traced_memory() if trace else None
    if trace:tracemalloc.stop()
    terminal=retained(d);d.close()
    fingerprints={name:hashlib.sha256(Path(sys.modules[name].__file__).read_bytes()).hexdigest() for name in ('far_local_affect_detector.detector','far_local_affect_detector.profile','far_local_affect_detector._spectral','far_contracts.sensory')}
    return dict(kind=kind,baseline=old,clock='AgentClock(ManualTimeSource)' if mode=='bench-agent' else 'incrementing structural Clock',source_fingerprints=fingerprints,limits=asdict(d.limits),channels=ch,seconds=seconds,completed_frames=completed,wall=wall,cpu=cpu,rtf=completed/48000/wall,states=count,latency_ms=dict(zip(('p50','p95','p99','max'),[float(z)*1000 for z in (*np.percentile(times,[50,95,99]),max(times))])),retained=terminal,checkpoints=points,traced_current_peak=heap,exposure_error=max(errors) if errors else None,exposure_onset=onset)
if mode=='baseline-check':
    a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'));a['correctness'].__globals__['HERE']=BASE;a['correctness']()
elif mode in ('bench','bench-agent'):
    run(.1);result=run(ch=int(sys.argv[3]));save(sys.argv[4],result)
elif mode=='long':
    result=run(40,block=12000,kind='exposure',checkpoint=True)
    load=(18/35)**1.1;first=(math.floor(-35*math.log(1-.75/(3.5*load))/.004)+1)*192
    assert result['exposure_onset']==first==990144 and result['states']==125320 and result['exposure_error']<1.3e-9,result
    save('long-exposure.json',result)
elif mode=='stress':
    save('stress-plan.json',dict(declared_before_execution=True,budget_seconds=240,frames=240000,stimuli=['zero','RMS -70dBFS 1kHz','constant .8','RMS -70dBFS 1kHz','zero'],limits=asdict(lad.AudioPainResourceLimits()),translation='obsolete provenance limits removed; unrelated default limits unchanged'))
    result=run(5,block=1,kind='stress',checkpoint=True);save('stress.json',result);assert result['completed_frames']==240000,result
elif mode=='sustained':
    results=[]
    for kind in ('silence','weak','positive','mixed','transient','invalid'):
        results.append(run(10,kind=kind,checkpoint=True,trace=kind=='silence'));save('sustained.json',results)
elif mode=='profile':
    p=cProfile.Profile(time.process_time_ns,1e-9);original_process=lad.AudioPainDetector.process
    def profiled_process(self,chunk):
        p.enable()
        try:return original_process(self,chunk)
        finally:p.disable()
    lad.AudioPainDetector.process=profiled_process
    r=run(ch=4);p.dump_stats(str(BASE/'current.pstats'));stats=pstats.Stats(p)
    save('profile.json',dict(result=r,total_self=stats.total_tt,entries=[dict(file=k[0],line=k[1],name=k[2],calls=v[1],self=v[2],cumulative=v[3]) for k,v in sorted(stats.stats.items(),key=lambda z:z[1][2],reverse=True)]))
elif mode=='equivalence':
    rows=[];states=[]
    for ch in (1,2,4):
      for kind in ('silence','positive','mixed','invalid','one-frame','irregular'):
        d,r,clock=setup(ch);observations=[];o=d._snapshot
        def capture(*args):
            state=o(*args)
            if old:
                available=any(v.status.value=='valid' for v in state.mechanisms);expected=state.known_intensity_lower_bound if available else None
            else:expected=state.intensity
            states.append((ch,kind,expected));return state
        d._snapshot=capture
        code=d._evaluate.__func__.__code__
        def record(frame,event,arg):
            if event=='return' and frame.f_code is code:
                v=frame.f_locals
                observations.append((v['c'],v['m'].value,v['a'],v['b'],v['v'],v['rms'],v['level'],v['peak'],v['lane'].exposure))
        sys.setprofile(record)
        frame=0;rng=np.random.default_rng(42);stop=1440 if kind=='one-frame' else 4800
        while frame<stop:
            n=min(stop-frame,1 if kind=='one-frame' else int(rng.choice((1,37,240,480,960))) if kind=='irregular' else 480)
            t=np.arange(frame,frame+n)/48000;x=np.zeros(n) if kind=='silence' else np.full(n,.8) if kind=='positive' else .08*np.sin(2*np.pi*1000*t)+.03*np.sin(2*np.pi*4500*t)
            if kind=='invalid':x[np.arange(frame,frame+n)%400<12]=np.nan
            d.process(chunk(r,frame,np.repeat(x[:,None],ch,axis=1)));frame+=n
        d.close();sys.setprofile(None);rows.append(dict(channels=ch,kind=kind,evaluations=len(observations),observations=observations))
    save('equivalence-'+('baseline' if old else 'current')+'.json',dict(cases=rows,scalars=states))
else:raise ValueError(mode)
print(mode,'PASS',flush=True)
