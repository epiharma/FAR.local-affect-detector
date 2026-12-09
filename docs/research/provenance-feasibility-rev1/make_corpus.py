"""Capture actual optimized detector states; derive edits outside component timing."""
import json
import pickle
import runpy
import time
from dataclasses import replace
from uuid import UUID
import numpy as np
from common import BASE,ROOT,activate,save
activate()
from far_local_affect_detector import AudioPainDetector
from far_contracts import AudioRegistration,AudioEvidenceSpan
from persistent import key
a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'))
index=[]

def grouped(spans):
    result={}
    for s in spans:result.setdefault(key(s),[]).append(s)
    return {k:tuple(v) for k,v in result.items()}
def differences(old,new):return tuple((k,new.get(k,())) for k in sorted(old.keys()|new.keys()) if old.get(k,())!=new.get(k,()))
def write(name,case):
    path=BASE/'corpus'/(name+'.pickle');path.parent.mkdir(exist_ok=True);path.write_bytes(pickle.dumps(case,protocol=5))
    index.append(dict(name=name,kind=case['kind'],events=len(case['events']),published_aggregate_references=sum(len(e['aggregate']) for e in case['events']),published_contributor_references=sum(sum(len(v) for _,v in e.get('contributors',())) for e in case['events']),unique_span_objects=len({id(s) for e in case['events'] for s in e['aggregate']}),max_spans=max(map(lambda e:len(e['aggregate']),case['events'])),corpus_bytes=path.stat().st_size,parameters=case.get('parameters',{}),delta_derivation_wall=case.get('delta_derivation_wall'),delta_derivation_cpu=case.get('delta_derivation_cpu')))
    save('corpus-index.json',index)

def actual(name,channels=1,kind='positive',seconds=.1,block=480,preload=0):
    d,r,s,clock=a['setup'](channels);states=[];ordinal=1000;frame=0;rng=np.random.default_rng(20261209)
    def submit(start,n,reg=None,order=None):
        nonlocal ordinal
        data=a['waveform']('positive' if kind in ('lagged','gap-epoch','irregular') else kind,start,n,48000,channels)
        if kind=='gap-epoch' and 1800<=start<2200:data[:min(n,24)]=np.nan
        ordinal+=1;chunk=replace(a['chunk'](reg or r,s,start,data,order=order),id=UUID(int=ordinal));batch=d.process(chunk)
        return batch.states
    while frame<round(preload*48000):
        n=min(480,round(preload*48000)-frame);submit(frame,n);frame+=n
    stop=frame+round(seconds*48000)
    if kind=='lagged':
        begin=frame
        for channel in r.channel_ids:
            for frame in range(begin,stop,480):states.extend(submit(frame,min(480,stop-frame),order=(channel,)))
    else:
        while frame<stop:
            n=min(stop-frame,int(rng.choice((1,37,48,240,480,960))) if kind=='irregular' else block)
            states.extend(submit(frame,n));frame+=n
            if kind=='gap-epoch' and frame==2400:
                ordinal+=1;gap=replace(a['notification'](r,s,frame,frame+120),id=UUID(int=ordinal));states.extend(d.notify_discontinuity(gap).states);frame+=120
        if kind=='gap-epoch':
            new=replace(r,epoch_id='next');states.extend(submit(0,480,new))
    d.close()  # All corpus states remain accessible after real detector closure.
    old={};reg=None;old_contributors={};events=[];wall=time.perf_counter();cpu=time.process_time()
    for state in states:
        if state.context.registration!=reg:old={};old_contributors={};reg=state.context.registration
        current=grouped(state.source_evidence);contrib=[];contrib_edits=[]
        for v in state.mechanisms:
            identity=(v.mechanism.value,v.channel_id);values=grouped(v.source_evidence);contrib.append((identity,v.source_evidence));contrib_edits.append((identity,differences(old_contributors.get(identity,{}),values)));old_contributors[identity]=values
        events.append(dict(registration=reg,edits=differences(old,current),aggregate=state.source_evidence,contributors=tuple(contrib),contributor_edits=tuple(contrib_edits),state=state));old=current
    write(name,dict(kind='actual-detector',parameters=dict(channels=channels,kind=kind,seconds=seconds,block_frames=block,preload_seconds=preload,seed=20261209),events=events,delta_derivation_wall=time.perf_counter()-wall,delta_derivation_cpu=time.process_time()-cpu))

for channels in (1,2,4):actual(f'actual-{channels}ch-10ms',channels)
actual('actual-irregular',kind='irregular');actual('actual-one-frame',seconds=.03,block=1)
actual('actual-positive-history',seconds=.05,preload=3)
actual('actual-lagged',channels=2,kind='lagged')
actual('actual-gap-epoch',seconds=.1,kind='gap-epoch',block=240)

for total in (100,1000,10000):
    reg=AudioRegistration('synthetic-derived','session','epoch','adc',48000,('ch0',));count=min(64,total//2);base=total-count;events=[]
    values=[AudioEvidenceSpan(UUID(int=i+1),reg,i*480,(i+1)*480,('ch0',)) for i in range(total)]
    for i in range(base,total):
        spans=tuple(values[:i+1]);events.append(dict(registration=reg,edits=((key(values[i]),(values[i],)),),aggregate=spans,contributors=()))
    write(f'history-{total}',dict(kind='synthetic-history',parameters=dict(total_chunks=total,base_chunks=base,updates=count,pattern='append full distinct chunk'),base=tuple(values[:base]),events=events))
    repeated=[]
    for i,event in enumerate(events):
        repeated.extend((event,dict(event,edits=()),dict(event,edits=()),dict(event,edits=())))
    write(f'history-{total}-repeated',dict(kind='synthetic-history',parameters=dict(total_chunks=total,base_chunks=base,updates=count*4,pattern='append then three identical-evidence state publications'),base=tuple(values[:base]),events=repeated))
print('Captured',len(index),'semantic workloads')
