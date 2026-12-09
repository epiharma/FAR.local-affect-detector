"""Three fresh-process comparisons of scalar retirement with its prior phase."""
import json
import runpy
import subprocess
import sys
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3];out=base/'final03b-fragmented';out.mkdir(exist_ok=True)
if len(sys.argv)>1:
    label,repeat=sys.argv[1:];sys.path[:0]=[str(base/(label+'-source')),str(root/'FAR.clock/src')]
    import far_contracts,far_local_affect_detector
    a=runpy.run_path(str(root/'FAR.local-affect-detector/docs/audit/audit_harness.py'));a['measure'].__globals__['HERE']=out
    a['measure']('silence',seconds=.1,block=480)
    r=a['measure']('positive',seconds=.03,block=1);r.update(source_phase=label,repeat=int(repeat))
    (out/(label+'-'+repeat+'.json')).write_text(json.dumps(r,indent=2),encoding='utf-8')
else:
    records=[]
    for repeat in range(3):
        for label in (('opt05','opt03b') if repeat%2==0 else ('opt03b','opt05')):
            cmd=[sys.executable,'-B',str(Path(__file__)),label,str(repeat)];r=subprocess.run(cmd,capture_output=True,text=True)
            records.append(dict(command=cmd,returncode=r.returncode,output=r.stdout+r.stderr));(out/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
            if r.returncode:raise SystemExit(1)
