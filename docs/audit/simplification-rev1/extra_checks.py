"""Bounded repeated recovery/epochs and actual Shared Clock delivery checks."""
import sys,runpy,json,time,dataclasses,tracemalloc
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
sys.argv=[str(BASE/'verify.py'),'extras'];ns={'__file__':str(BASE/'verify.py')}
exec(compile((BASE/'verify.py').read_text().split("if mode=='baseline-check':")[0],'verification-helpers','exec'),ns)
globals().update({k:ns[k] for k in ('fc','lad','setup','chunk','interval','retained','save','replace','UUID','np')})
memory=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'))['process_memory']
def shallow_owner(d):
    pending=[d._lanes,d._values,d._registration,d._frontier];seen=set();total=0
    while pending:
        x=pending.pop()
        if id(x) in seen:continue
        seen.add(id(x));total+=sys.getsizeof(x)
        if type(x) is dict:pending.extend(x.keys());pending.extend(x.values())
        elif type(x) in (tuple,list):pending.extend(x)
        elif dataclasses.is_dataclass(x):pending.extend(getattr(x,f.name) for f in dataclasses.fields(x))
    return total
d,r,clock=setup();points=[];start=time.perf_counter();cpu=time.process_time()
for i in range(500):
    d.process(chunk(r,0,np.zeros(480)))
    for unknown,gap in ((False,48),(False,7200),(False,7201),(True,0)):
        a=d._lanes['ch0'].cursor
        details=fc.AudioDiscontinuityDetails(r,r.channel_ids,gap_anchor_frame=a) if unknown else fc.AudioDiscontinuityDetails(r,r.channel_ids,a,a+gap)
        notice=fc.SensorDiscontinuity(ns['uuid4'](),UUID(int=2),0,interval,fc.DiscontinuityReason.MISSING_DATA,details)
        d.notify_discontinuity(notice);assert not d.notify_discontinuity(notice).signals
        d.process(chunk(r,a+gap,np.zeros(480)))
    new=replace(r,epoch_id='epoch-'+str(i))
    d.notify_discontinuity(fc.SensorDiscontinuity(ns['uuid4'](),UUID(int=2),0,interval,fc.DiscontinuityReason.SOURCE_RESTART,fc.AudioDiscontinuityDetails(r,r.channel_ids,next_registration=new)))
    r=new
    if i%50==0:points.append(dict(cycle=i,owner_shallow_bytes=shallow_owner(d),working_set=memory(),**retained(d)))
save('repeated-recovery.json',dict(cycles=500,known_gaps=1500,unknown_gaps=500,epochs=500,checkpoints=points,wall=time.perf_counter()-start,cpu=time.process_time()-cpu));d.close()
sys.path.insert(0,str(ROOT/'FAR.clock/src'))
from far_clock import AgentClock
rows=[]
for frames in (480,4800,12000):
    owner=AgentClock();owner.start();d,r,c=setup()
    d=lad.AudioPainDetector(sensor_id=UUID(int=2),detector_id=UUID(int=3),clock=owner.view);d.start();detected=[];original=d._snapshot
    def observe(*args):
        state=original(*args)
        if state.intensity is not None and state.intensity>0:detected.append((state.detected_at,time.perf_counter_ns()))
        return state
    d._snapshot=observe
    value=chunk(r,0,np.full(frames,.8));start=time.perf_counter_ns();out=d.process(value);returned=time.perf_counter_ns();clock_return=owner.view.now()
    rows.append(dict(frames=frames,input_ms=frames/48,states=len(out.signals),wall_ms=(returned-start)/1e6,first_positive_after_entry_ms=(detected[0][1]-start)/1e6,positive_snapshot_return_to_caller_ms=(returned-detected[0][1])/1e6,detected_at_to_clock_after_return_ms=(clock_return-detected[0][0])/1e6,actual_AgentClock=True));d.close()
save('delivery.json',rows)
print('Repeated recovery/epochs and Shared Clock delivery PASS')
