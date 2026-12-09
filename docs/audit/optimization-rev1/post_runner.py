"""Additional serial comparisons after the full final experiment run."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path
base=Path(__file__).resolve().parent;label=sys.argv[1] if len(sys.argv)>1 else None;out=base/(label+'-post' if label else 'post');out.mkdir(exist_ok=True)
commands=[('paired',[str(base/'paired.py')]),('rate-scaling',[str(base/'supplement.py'),'rates',out.name]),('one-frame-profile',[str(base/'supplement.py'),'fragmented-profile',out.name])]
if label is None:commands.insert(1,('baseline-allocation',[str(base/'worker.py'),'allocation','baseline']))
else:commands.append(('fragmented-comparison',[str(base/'fragmented_comparison.py')]))
records=[]
for name,args in commands:
    cmd=[sys.executable,'-B',*args];t=time.perf_counter()
    env=dict(os.environ)
    if label:env['FAR_OPT_COMPARISON']=label+'-paired'
    with (out/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
    records.append(dict(name=name,command=cmd,returncode=r.returncode,wall=time.perf_counter()-t));(out/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8');print(name,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
