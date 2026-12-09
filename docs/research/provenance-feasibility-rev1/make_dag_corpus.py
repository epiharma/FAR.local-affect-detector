"""Actual trigger/dependency capture with a collision-free nonchronological UID permutation."""
import pickle
import runpy
from dataclasses import replace
from uuid import UUID
import numpy as np
from common import BASE,ROOT,activate,save
activate()
a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'));index=[]
MULT=(0x9e3779b97f4a7c15<<64)|0x85ebca77c2b2ae63
def case(name,channels=1,kind='positive',seconds=.1,block=480,preload=0):
    d,r,s,clock=a['setup'](channels);states=[];traces={};collect=False;ordinal=1000;frame=0;original=d._snapshot;rng=np.random.default_rng(20261209)
    def observe(end,trigger):
        import sys
        caller=sys._getframe(1);m=caller.f_locals['m'];c=caller.f_locals['c'];direct=caller.f_locals['current_evidence'];state=original(end,trigger)
        if collect:traces[state.sequence]=(trigger,(m.value,c),direct,tuple((c,l.lineage) for c,l in d._lanes.items()))
        return state
    d._snapshot=observe
    def submit(start,n,reg=None,order=None):
        nonlocal ordinal
        ordinal+=1;data=a['waveform']('positive' if kind in ('lagged','reset','irregular') else kind,start,n,48000,channels)
        chunk=replace(a['chunk'](reg or r,s,start,data,order=order),id=UUID(int=(ordinal*MULT+17)%(1<<128)));return d.process(chunk).states
    while frame<round(preload*48000):n=min(block,round(preload*48000)-frame);submit(frame,n);frame+=n
    base=tuple((c,l.lineage) for c,l in d._lanes.items());collect=True;stop=frame+round(seconds*48000)
    if kind=='lagged':
        begin=frame
        for channel in r.channel_ids:
            for frame in range(begin,stop,480):states.extend(submit(frame,min(480,stop-frame),order=(channel,)))
    else:
        while frame<stop:
            n=min(stop-frame,int(rng.choice((1,37,48,240,480,960))) if kind=='irregular' else block);states.extend(submit(frame,n));frame+=n
            if kind=='reset' and frame==2400:
                states.extend(d.notify_discontinuity(a['notification'](r,s,frame,frame+8000)).states);frame+=8000;stop+=8000
        if kind=='reset':states.extend(submit(0,480,replace(r,epoch_id='next')))
    d.close();del d._snapshot
    events=[]
    for state in states:
        trigger,identity,direct,lineages=traces[state.sequence];events.append(dict(state=state,registration=state.context.registration,aggregate=state.source_evidence,contributors=tuple(((m.mechanism.value,m.channel_id),m.source_evidence) for m in state.mechanisms),trigger=trigger,trigger_identity=identity,current_evidence=direct,lineages=lineages))
    data=dict(kind='actual-dependency-trace',base_lineages=base,events=events,parameters=dict(channels=channels,seconds=seconds,preload_seconds=preload,block_frames=block,kind=kind,uid_permutation_multiplier=str(MULT),uid_permutation_offset=17))
    target=BASE/'dag-corpus'/(name+'.pickle');target.parent.mkdir(exist_ok=True);target.write_bytes(pickle.dumps(data,protocol=5));index.append(dict(name=name,events=len(events),parameters=data['parameters'],aggregate_references=sum(len(e['aggregate']) for e in events),contributor_references=sum(sum(len(x) for _,x in e['contributors']) for e in events),nonchronological_order=True));save('dag-corpus-index.json',index)
for c in (1,2,4):case(f'dag-{c}ch-10ms',c)
case('dag-one-frame',seconds=.03,block=1);case('dag-history',seconds=.05,preload=3)
case('dag-silence-one-frame',kind='silence',seconds=.03,block=1)
case('dag-lagged',channels=2,kind='lagged');case('dag-reset-epoch',kind='reset',block=240)
case('dag-irregular',kind='irregular')
print('Captured',len(index),'dependency traces')
