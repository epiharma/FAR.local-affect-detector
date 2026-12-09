"""Serial phase gate. A phase is accepted only after all checks and measurements."""
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

base=Path(__file__).resolve().parent;root=base.parents[3];label=sys.argv[1]
out=base/label;out.mkdir(exist_ok=True);records=[]
commands=[('regression',[sys.executable,'-B',str(root/'FAR.local-affect-detector/tests/run_tests.py')]),('independent',[sys.executable,'-B',str(base/'verify.py'),'independent','after',label]),('equivalence',[sys.executable,'-B',str(base/'verify.py'),'equivalence','after',label]),('benchmarks',[sys.executable,'-B',str(base/'verify.py'),'benchmarks','after',label]),('profile',[sys.executable,'-B',str(base/'worker.py'),'profile',label]),('allocation',[sys.executable,'-B',str(base/'worker.py'),'allocation',label])]
for name,cmd in commands:
    t=time.perf_counter()
    with (out/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    record=dict(name=name,command=cmd,returncode=r.returncode,wall=time.perf_counter()-t);records.append(record)
    if name=='equivalence' and r.returncode==0:
        expected=json.loads((base/'baseline/equivalence-before.json').read_text(encoding='utf-8'))
        actual=json.loads((out/'equivalence-after.json').read_text(encoding='utf-8'));record['exact_equivalence']=expected==actual
        if expected!=actual:record['returncode']=1
    (out/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8');print(label,name,record['returncode'],flush=True)
    if record['returncode']:raise SystemExit(1)
fingerprints={}
for repo,package in (('FAR.contracts','far_contracts'),('FAR.local-affect-detector','far_local_affect_detector')):
    dst=base/(label+'-source')/package;dst.mkdir(parents=True,exist_ok=True)
    for p in (root/repo/'src'/package).iterdir():
        if p.is_file():shutil.copyfile(p,dst/p.name);fingerprints[repo+'/src/'+package+'/'+p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
(out/'accepted.json').write_text(json.dumps(dict(accepted=True,source=fingerprints),indent=2),encoding='utf-8')
