"""Supplementary public-boundary amplitude probes; no production mutation."""
import json
import math
import runpy
from pathlib import Path

here=Path(__file__).resolve().parent
a=runpy.run_path(str(here/'audit_harness.py'));np=a['np'];observations=[]
for value in (0.,-0.,float(np.nextafter(np.float32(0),np.float32(1))),1.,-1.,math.nan,math.inf,-math.inf,1.01,-1.01):
    d,r,s,c=a['setup']();out=d.process(a['chunk'](r,s,0,np.full(4800,value)))
    complete=[v.intensity for v in out.states if v.assessment is a['AssessmentStatus'].COMPLETE]
    valid=math.isfinite(value) and -1<=value<=1
    assert d.state is a['DetectorState'].ACTIVE
    if not valid:assert not out.states
    elif abs(value)==1:assert complete and all(v==1 for v in complete)
    else:assert complete and all(v==0 for v in complete)
    observations.append(dict(value=repr(value),states=len(out.states),complete_count=len(complete),outcome='PASS'));d.close()
(here/'sample-edge-probes.json').write_text(json.dumps(observations,indent=2),encoding='utf-8')
print(json.dumps(observations,indent=2))
