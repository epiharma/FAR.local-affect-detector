"""Final experiments are serial, isolated subprocesses with retained logs."""
import json
import subprocess
import sys
import time
from pathlib import Path
base=Path(__file__).resolve().parent;label=sys.argv[1] if len(sys.argv)>1 else 'final';out=base/label;out.mkdir(exist_ok=True)
commands=[]
for mode in ('primary','sustained','matrix','irregular','delivery','edges','allocations','visits'):
    commands.append((mode,[str(base/'final_experiments.py'),mode,label]))
commands += [('long-exposure',[str(base/'verify.py'),'long_exposure','after',label]),('random-before',[str(base/'random_equivalence.py'),'before',label+'-random']),('random-after',[str(base/'random_equivalence.py'),'after',label+'-random']),('stress',[str(base/'final_experiments.py'),'stress',label])]
records=[]
for name,args in commands:
    cmd=[sys.executable,'-B',*args];t=time.perf_counter()
    with (out/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(name=name,command=cmd,returncode=r.returncode,wall=time.perf_counter()-t));(out/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8');print(name,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
