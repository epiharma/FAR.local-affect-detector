"""Compare public constructor acceptance against the archived corrected source."""
import json
import sys
from dataclasses import fields, replace
from pathlib import Path
from uuid import UUID
import numpy as np
base=Path(__file__).resolve().parent;root=base.parents[3];stage=sys.argv[1]
sys.path[:0]=[str(base/'baseline-source') if stage=='before' else str(root/'FAR.local-affect-detector/src'),str(root/'FAR.contracts/src'),str(root/'FAR.clock/src')]
from far_contracts import *
from far_local_affect_detector import *
class C:
    timeline_id=UUID(int=1)
    def __init__(self):self.t=0
    def now(self):self.t+=1;return self.t
reg=AudioRegistration('s','s','e','c',48000,('ch0',))
d=AudioPainDetector(sensor_id=UUID(int=2),detector_id=UUID(int=3),clock=C(),profile=StreamingAudioPainProfile(channel_ids=('ch0',)))
d.start();interval=EvidenceInterval(TemporalStatus.UNSYNCHRONIZED,None,None,None)
b=d.process(SensoryChunk(UUID(int=4),UUID(int=2),interval,AudioPayload(reg,0,4800,InterleavedAudio(('ch0',),np.zeros(4800,dtype=np.float32).tobytes()))))
s=b.states[-1]
records={}
for obj in (s,s.context,*s.mechanisms,b,s.source_evidence[0],reg):
    name=type(obj).__name__+(':'+obj.mechanism.value if type(obj) is MechanismContribution else '')
    for f in fields(obj):
        candidates=(None,True,False,-1,0,1,1.1,float('nan'),float('inf'),'',(),[],{},UUID(int=20))
        for i,value in enumerate(candidates):
            try:replace(obj,**{f.name:value});accepted=True
            except Exception:accepted=False
            records[f'{name}.{f.name}:{i}']=accepted
out=base/(sys.argv[2] if len(sys.argv)>2 else 'opt04');out.mkdir(exist_ok=True)
(out/f'constructor-{stage}.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(len(records),'constructor mutations',flush=True)
