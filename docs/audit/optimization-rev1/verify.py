"""Isolated verification; historical audit/benchmark artifacts are never outputs."""
import os
import contextlib
import hashlib
import json
import math
import runpy
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

import numpy as np

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
MODE=sys.argv[1]
STAGE=sys.argv[2] if len(sys.argv)>2 else 'after'
LABEL=sys.argv[3] if len(sys.argv)>3 else 'baseline'
HERE=BASE/LABEL
HERE.mkdir(exist_ok=True)
sources=BASE/'baseline-source' if STAGE=='before' else ROOT/'FAR.local-affect-detector/src'
sys.path[:0]=[str(sources),str(ROOT/'FAR.contracts/src'),str(ROOT/'FAR.clock/src')]
if STAGE=='before':sys.path.insert(0,str(BASE/'baseline-source'))
from far_contracts import *
from far_local_affect_detector import *


def save(name,value):
    (HERE/name).write_text(json.dumps(value,indent=2,default=str)+'\n',encoding='utf-8')


class CounterClock:
    timeline_id=UUID(int=1)
    def __init__(self):self.t=0
    def now(self):self.t+=1;return self.t


def equivalence():
    cases=[]
    for kind,rate,channels,size in (
        ('silence',48000,1,480),('positive',48000,1,4800),
        ('moderate',48000,1,37),('mixed',48000,2,480),
        ('invalid',48000,2,37),('moderate',44100,1,441),
        ('transient',48000,1,480),('gaps',48000,1,480),
        ('large',48000,1,480),('epoch',48000,1,480)):
        ids=tuple('ch'+str(i) for i in range(channels));r=AudioRegistration('source','session','epoch','adc',rate,ids)
        clock=CounterClock();d=AudioPainDetector(sensor_id=UUID(int=2),detector_id=UUID(int=3),clock=clock,profile=StreamingAudioPainProfile(channel_ids=ids));d.start()
        count=round(rate*.1);t=np.arange(count)/rate
        if kind in ('silence','large','epoch','gaps'):x=np.zeros(count)
        elif kind=='positive':x=np.full(count,.8)
        elif kind=='mixed':x=.15*np.sin(2*np.pi*1000*t)+.18*np.sin(2*np.pi*6000*t)
        elif kind=='transient':x=np.zeros(count);x[count//2:count//2+24]=.75
        else:x=.2*np.sin(2*np.pi*1000*t)
        x=np.repeat(x[:,None],channels,axis=1).astype(np.float32)
        if channels==2:x[:,1]*=-1
        if kind=='invalid':x[1000:1050,1]=np.nan;x[2400:2450,0]=np.inf
        digest=hashlib.sha256();states=0;seen=[];ordinal=1000
        def span(s):return (s.chunk_id.int,s.registration.source_id,s.registration.session_id,s.registration.epoch_id,s.registration.sample_rate_hz,s.start_frame,s.stop_frame,s.channel_ids)
        def accept(batch):
            nonlocal states
            for s in batch.states:
                assert s.sequence==states+1
                assert (s.detected_at is not None)==(s.known_intensity_lower_bound>0)
                assert s.detected_at is None or s.detected_at==s.evaluated_at
                assert all(v.evaluated_at<=s.evaluated_at for v in s.mechanisms if v.evaluated_at is not None)
                assert s.evidence_interval.status is TemporalStatus.UNSYNCHRONIZED
                record=(s.sequence,s.context.registration.epoch_id,s.context.frontier_frame,s.assessment.value,s.intensity,s.known_intensity_lower_bound,s.possible_intensity_upper_bound,
                    tuple((v.mechanism.value,v.channel_id,v.status.value,v.value,v.supported_until_frame,tuple(span(z) for z in v.source_evidence)) for v in s.mechanisms),
                    tuple(v.int for v in s.chunk_ids),tuple(span(z) for z in s.source_evidence))
                digest.update(json.dumps(record,separators=(',',':')).encode());states+=1
                if not seen:seen.append((s,repr(s)))
        offset=2**80 if kind=='large' else 0
        for a in range(0,count,size):
            z=x[a:a+size];audio=PlanarAudio(ids,tuple(z[:,i].tobytes() for i in range(channels))) if kind in ('mixed','invalid') else InterleavedAudio(ids,z.tobytes())
            ordinal+=1;accept(d.process(SensoryChunk(UUID(int=ordinal),UUID(int=2),EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(r,offset+a,offset+a+len(z),audio))))
        if kind=='gaps':
            for start,stop in ((count,count+48),(count+48,count+7248)):
                ordinal+=1;accept(d.notify_discontinuity(SensorDiscontinuity(UUID(int=ordinal),UUID(int=2),clock.t,EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),DiscontinuityReason.MISSING_DATA,AudioDiscontinuityDetails(r,ids,start,stop))))
        if kind=='epoch':
            from dataclasses import replace
            r=replace(r,epoch_id='next');ordinal+=1
            accept(d.process(SensoryChunk(UUID(int=ordinal),UUID(int=2),EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None),AudioPayload(r,0,100,InterleavedAudio(ids,bytes(400))))))
        accept(d.close());assert all(repr(s)==text for s,text in seen)
        cases.append(dict(kind=kind,rate=rate,channels=channels,partition_frames=size,states=states,semantic_sha256=digest.hexdigest(),timestamp_and_immutability_checks='PASS'))
    save('equivalence-'+STAGE+'.json',cases);print(json.dumps(cases,indent=2))


def independent():
    ns=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'))
    target=HERE/('independent-'+STAGE);target.mkdir(exist_ok=True)
    fn=ns['correctness'];fn.__globals__['HERE']=target;fn()
    records=json.loads((target/'independent-tests.json').read_text(encoding='utf-8'))
    assert len(records)==14
    if STAGE=='after':assert all(v['status']=='PASS' for v in records),records


def original():
    directory=ROOT/'FAR.local-affect-detector/tests';suite=unittest.TestSuite()
    for name in ('test_detector.py','test_numerics.py','test_safety.py'):
        suite.addTests(unittest.defaultTestLoader.discover(str(directory),pattern=name,top_level_dir=str(directory)))
    directory=ROOT/'FAR.contracts/tests'
    suite.addTests(unittest.defaultTestLoader.discover(str(directory),pattern='test_sensory.py',top_level_dir=str(directory)))
    fn=runpy.run_path(str(directory/'test_clock.py'))['test_semantic_integer_types_and_structural_read_only_clock']
    suite.addTest(unittest.FunctionTestCase(fn));assert suite.countTestCases()==42
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    save('original-42-result.json',dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors)))
    assert result.wasSuccessful()


def targeted():
    directory=ROOT/'FAR.local-affect-detector/tests'
    suite=unittest.defaultTestLoader.discover(str(directory),pattern='test_correctness_remediation.py',top_level_dir=str(directory))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    save('targeted-result.json',dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors)))
    assert result.wasSuccessful()


def long_exposure():
    b=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'))
    original_process=AudioPainDetector.process;inputs={};last=[]
    def observe(detector,chunk):
        inputs[chunk.id]=(chunk.payload.start_frame,chunk.payload.stop_frame)
        batch=original_process(detector,chunk)
        if batch.states:last[:]=[batch.states[-1]]
        return batch
    with patch.object(AudioPainDetector,'process',observe):result=b['run'](40,1,250,True,False)
    S=(((-27)-(-45))/((-10)-(-45)))**1.1
    crossing=-35*math.log(1-.75/(.1*35*S));first=(math.floor(crossing/.004)+1)*192
    total=0
    for w,h in ((6000000,2000000),(48000000,12000000),(80000000,20000000),(1500000,500000),(16000000,4000000),(4000000,4000000)):
        n=(w*48000+500000000)//1000000000;j=0
        while n+j*h*48000//1000000000<=40*48000:j+=1
        total+=j
    assert result['first_positive_frame']==first and result['states']==total
    assert result['max_ode_absolute_error']<1.3e-9
    state=last[0];assert set(state.chunk_ids)==set(inputs) and len(inputs)==160
    for s in state.source_evidence:
        a,bounds=inputs[s.chunk_id];assert a<=s.start_frame<s.stop_frame<=bounds
    assert all(v.registration==state.context.registration for v in state.source_evidence)
    result.update(derived_first_positive_frame=first,derived_state_count=total,retained_all_160_chunks=True,final_evidence_coverage='PASS')
    save('long-exposure.json',result);print(json.dumps(result,indent=2))


def benchmarks():
    b=runpy.run_path(str(ROOT/'FAR.local-affect-detector/benchmarks/synthetic.py'));b['run'](.1,1,10)
    records=[]
    for channels in (1,4):
        for repeat in range(3):
            start=time.process_time();result=b['run'](1,channels,10,False,False)
            result.update(repeat=repeat,cpu_seconds=time.process_time()-start,rtf=1/result['wall_seconds'])
            records.append(result);save('corrected-performance.json',records);print(json.dumps(result),flush=True)


if __name__=='__main__':globals()[MODE]()
