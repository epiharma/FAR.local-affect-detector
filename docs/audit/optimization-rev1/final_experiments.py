"""Serial final experiments. No historical evidence is an output destination."""
import cProfile
import json
import math
import runpy
import statistics
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch
import numpy as np

base=Path(__file__).resolve().parent;root=base.parents[3]
mode=sys.argv[1];label=sys.argv[2] if len(sys.argv)>2 else 'final'
source=base/'baseline-source' if label=='baseline' else root/'FAR.local-affect-detector/src'
sys.path[:0]=[str(source),str(root/'FAR.contracts/src'),str(root/'FAR.clock/src')]
import far_local_affect_detector
import far_contracts
from far_local_affect_detector import AudioPainResourceLimits
import far_local_affect_detector.detector as implementation
a=runpy.run_path(str(root/'FAR.local-affect-detector/docs/audit/audit_harness.py'))
out=base/(label+'-experiments');out.mkdir(exist_ok=True)
for fn in a.values():
    if hasattr(fn,'__globals__') and getattr(fn,'__module__',None)=='<run_path>':fn.__globals__['HERE']=out
b=runpy.run_path(str(root/'FAR.local-affect-detector/benchmarks/synthetic.py'))

def save(name,value):
    (out/name).write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')

def matrix():
    a['matrix']()
    rows=json.loads((out/'benchmark-matrix.json').read_text())
    cases=[dict(kind='positive',seconds=.1,block=1),dict(kind='positive',seconds=.2,block=441,rate=44100),dict(kind='positive',seconds=.2,block=960,rate=96000),dict(kind='mixed',seconds=.25,channels=3,block=480),dict(kind='invalid',seconds=.25,channels=2,block=480,layout='planar')]
    for kw in cases:
        try:r=a['measure'](**kw)
        except Exception as e:r=dict(**kw,resource_outcome=repr(e))
        rows.append(r);save('benchmark-matrix.json',rows)
    # Positive history measured independently from startup silence.
    for channels in (1,2,4):
        r=a['measure']('positive',seconds=3,channels=channels,block=480)
        rows.append(r);save('benchmark-matrix.json',rows)
    print('matrix',len(rows),flush=True)

def irregular():
    rows=[]
    for kind in ('irregular-positive','known-gap','staggered-subsets'):
        channels=2 if kind=='staggered-subsets' else 1
        d,r,s,c=a['setup'](channels,real=True);rng=np.random.default_rng(92);frame=0;times=[];states=refs=0;start=time.perf_counter();cpu=time.process_time()
        while frame<12000:
            n=min(12000-frame,int(rng.choice((1,48,240,480,960,4800))))
            if kind=='known-gap' and frame>=6000 and frame<6240:
                # Notify exactly at the reached source frontier.
                t=time.perf_counter();batch=d.notify_discontinuity(a['notification'](r,s,frame,6240));times.append(time.perf_counter()-t);frame=6240
                states+=len(batch.states);refs+=sum(len(v.source_evidence)+sum(len(m.source_evidence) for m in v.mechanisms) for v in batch.states)
            else:
                if kind=='known-gap' and frame<6000:n=min(n,6000-frame)
                for channel in range(channels):
                    data=a['chunk'](r,s,frame,np.full((n,channels),.8))
                    if channels==2:
                        from far_contracts import AudioPayload,InterleavedAudio
                        payload=AudioPayload(r,frame,frame+n,InterleavedAudio((r.channel_ids[channel],),np.full(n,.8,dtype=np.float32).tobytes()))
                        data=replace(data,payload=payload)
                    t=time.perf_counter();batch=d.process(data);times.append(time.perf_counter()-t)
                    states+=len(batch.states);refs+=sum(len(v.source_evidence)+sum(len(m.source_evidence) for m in v.mechanisms) for v in batch.states)
                frame+=n
        wall=time.perf_counter()-start
        rows.append(dict(kind=kind,seconds=.25,channels=channels,partition_seed=92,wall_seconds=wall,cpu_seconds=time.process_time()-cpu,rtf=.25/wall,states=states,evidence_references=refs,latency_ms=dict(zip(('p50','p95','p99','max'),[float(v)*1000 for v in (*np.percentile(times,[50,95,99]),max(times))])),resource_outcome='SUCCESS',retained_chunks=len(d._chunks),lineage=sum(len(v.lineage) for v in d._lanes.values()),process_memory=b['process_memory']()))
        d.close()
    save('irregular-and-discontinuities.json',rows)

def primary():
    rows=[];b['run'](.1,1,10)
    for channels in (1,2,4):
        for repeat in range(3):
            cpu=time.process_time();r=b['run'](1,channels,10)
            r.update(repeat=repeat,cpu_seconds=time.process_time()-cpu,rtf=1/r['wall_seconds'])
            rows.append(r);save('primary.json',rows);print(channels,repeat,r['wall_seconds'],flush=True)

def sustained():
    # One-second windows expose latency/backlog trend under 10 ms arrivals.
    rows=[]
    for channels in (1,4):
        d,r,s,c=a['setup'](channels,real=True);all_times=[];states=refs=0;start=time.perf_counter();cpu=time.process_time()
        for second in range(5):
            times=[];before=time.perf_counter();count=reference=0
            for frame in range(second*48000,(second+1)*48000,480):
                t=time.perf_counter();batch=d.process(a['chunk'](r,s,frame,np.zeros((480,channels))));times.append(time.perf_counter()-t)
                count+=len(batch.states);reference+=sum(len(v.source_evidence)+sum(len(m.source_evidence) for m in v.mechanisms) for v in batch.states)
            all_times.extend(times);states+=count;refs+=reference
            rows.append(dict(channels=channels,audio_window=second,wall_seconds=time.perf_counter()-before,latency_ms=dict(zip(('p50','p95','p99','max'),[float(v)*1000 for v in (*np.percentile(times,[50,95,99]),max(times))])),states=count,evidence_references=reference,chunks=len(d._chunks),lineage=sum(len(v.lineage) for v in d._lanes.values()),resource_outcome='SUCCESS'))
            save('sustained.json',rows);print('sustained',channels,second,rows[-1]['wall_seconds'],flush=True)
        rows.append(dict(channels=channels,total_audio_seconds=5,total_wall_seconds=time.perf_counter()-start,cpu_seconds=time.process_time()-cpu,states=states,evidence_references=refs,resource_outcome='SUCCESS'))
        save('sustained.json',rows);d.close()

def delivery():
    rows=[]
    for block in (480,4800,12000):
        d,r,s,c=a['setup'](real=True);chunk=a['chunk'](r,s,0,np.full(block,.9));evals=[];snapshots=[];batches=[]
        evaluate=implementation.AudioPainDetector._evaluate;snapshot=implementation.AudioPainDetector._snapshot;ctor=implementation.AudioPainStateBatch
        def ev(self,*args):
            t=time.perf_counter_ns();v=evaluate(self,*args);evals.append((t,time.perf_counter_ns(),v.evaluated_at));return v
        def sn(self,*args):
            t=time.perf_counter_ns();v=snapshot(self,*args);snapshots.append((t,time.perf_counter_ns()));return v
        def ba(*args,**kw):
            t=time.perf_counter_ns();v=ctor(*args,**kw);batches.append(time.perf_counter_ns()-t);return v
        with patch.object(implementation.AudioPainDetector,'_evaluate',ev),patch.object(implementation.AudioPainDetector,'_snapshot',sn),patch.object(implementation,'AudioPainStateBatch',side_effect=ba):
            entered=time.perf_counter_ns();batch=d.process(chunk);returned=time.perf_counter_ns()
        positive=next(v for v in batch.states if v.known_intensity_lower_bound>0)
        aggregate=sum(y-x for x,y in snapshots);total_eval=sum(y-x for x,y,_ in evals)
        rows.append(dict(block_frames=block,states=len(batch.states),first_positive_endpoint=positive.context.frontier_frame,first_positive_after_entry_ms=(positive.detected_at-entered)/1e6,remaining_to_return_ms=(returned-positive.detected_at)/1e6,caller_return_ms=(returned-entered)/1e6,mechanism_work_ms_excluding_aggregate=(total_eval-aggregate)/1e6,aggregate_assessment_ms=aggregate/1e6,batch_construction_ms=sum(batches)/1e6,clock_semantics='actual AuditClock perf_counter_ns readings; instrumentation overhead included'))
        d.close()
    save('delivery-latency.json',rows);print(json.dumps(rows),flush=True)

def edges():
    rows=[]
    for value in (0.,-0.,float(np.nextafter(np.float32(0),np.float32(1))),1.,-1.,math.nan,math.inf,-math.inf,1.01,-1.01):
        d,r,s,c=a['setup']();batch=d.process(a['chunk'](r,s,0,np.full(4800,value)))
        complete=[v.intensity for v in batch.states if v.assessment is a['AssessmentStatus'].COMPLETE]
        valid=math.isfinite(value) and -1<=value<=1
        assert d.state is a['DetectorState'].ACTIVE
        if not valid:assert not batch.states
        elif abs(value)==1:assert complete and all(v==1 for v in complete)
        else:assert complete and all(v==0 for v in complete)
        rows.append(dict(value=repr(value),states=len(batch.states),outcome='PASS'));d.close()
    save('sample-edges.json',rows)

def allocations():
    rows=[]
    for kw in (dict(seconds=1),dict(seconds=.25,channels=2),dict(seconds=.25,channels=4),dict(kind='positive',seconds=.25,preload=3),dict(kind='positive',seconds=.05,block=1)):
        rows.append(a['measure'](trace=True,**kw));save('allocation-samples.json',rows)

def visits():
    # Count executed Python loop-body lines, rather than inferring visits from
    # published cardinality. Run separately because tracing changes timings.
    files={}
    for module,targets in ((implementation,('buckets.setdefault(',)),(sys.modules['far_local_affect_detector.contracts'],('for channels in wanted.get(', 'covered = span.start_frame'))):
        path=Path(module.__file__).resolve()
        for number,line in enumerate(path.read_text().splitlines(),1):
            for target in targets:
                if target in line:files[(str(path),number)]=target
    rows=[]
    for channels in (1,4):
        counts={key:0 for key in files.values()}
        def trace(frame,event,arg):
            if event=='line':
                key=files.get((frame.f_code.co_filename,frame.f_lineno))
                if key is not None:counts[key]+=1
            return trace
        sys.settrace(trace)
        try:r=a['measure'](seconds=.1,channels=channels)
        finally:sys.settrace(None)
        rows.append(dict(channels=channels,seconds=.1,executed_loop_body_visits=counts,workload=r,locations=[dict(file=k[0],line=k[1],meaning=v) for k,v in files.items()]))
    save('reference-visits.json',rows)

def stress():
    plan=json.loads((base/'stress-plan.json').read_text());budget=plan['budget_seconds']
    limits=replace(AudioPainResourceLimits(),**plan['limit_overrides'])
    d,r,s,c=a['setup'](limits=limits);start=time.perf_counter();cpu=time.process_time();states=refs=0;completed=0;checkpoints=[];times=[];status='COMPLETED';exception=None
    # Same approved five phases, with corrected RMS normalization.
    for frame in range(240000):
        if time.perf_counter()-start>=budget:status='NOT COMPLETED - declared wall budget';break
        value=0 if frame<48000 or frame>=192000 else math.sqrt(2)*10**(-70/20)*math.sin(2*math.pi*1000*frame/48000) if frame<96000 or frame>=144000 else .8
        try:
            t=time.perf_counter();batch=d.process(a['chunk'](r,s,frame,[value]));times.append(time.perf_counter()-t);completed=frame+1;states+=len(batch.states)
            refs+=sum(len(v.source_evidence)+sum(len(m.source_evidence) for m in v.mechanisms) for v in batch.states)
        except Exception as e:status='FAILED';exception=repr(e);break
        if completed%4800==0:
            cp=dict(frames=completed,audio_seconds=completed/48000,wall_seconds=time.perf_counter()-start,states=states,published_evidence_references=refs,chunks=len(d._chunks),lineage=len(d._lanes['ch0'].lineage),raw_frames=len(d._lanes['ch0'].raw),process_latency_ms=dict(zip(('p50','p95','p99','max'),[float(v)*1000 for v in (*np.percentile(times,[50,95,99]),max(times))])),process_memory=b['process_memory']())
            checkpoints.append(cp);times.clear();save('stress-progress.json',checkpoints);print(json.dumps(cp),flush=True)
    result=dict(status=status,exception=exception,requested_frames=240000,completed_frames=completed,completed_audio_seconds=completed/48000,wall_seconds=time.perf_counter()-start,cpu_seconds=time.process_time()-cpu,states=states,published_evidence_references=refs,budget_seconds=budget,limits=asdict(limits),checkpoints=checkpoints,final_chunks=len(d._chunks),final_lineage=len(d._lanes['ch0'].lineage),process_memory=b['process_memory']())
    d.close();save('five-second-one-frame-stress.json',result);print(json.dumps(result),flush=True)

if __name__=='__main__':globals()[mode]()
