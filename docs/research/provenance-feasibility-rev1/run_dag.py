import json
import subprocess
import sys
import time
from common import BASE,save
records=[]
for case in json.loads((BASE/'dag-corpus-index.json').read_text()):
    name=case['name'];variants=[[]]
    if name in ('dag-4ch-10ms','dag-history','dag-one-frame'):variants += [['allocation',kind,keep] for kind in ('flat','dag') for keep in ('last','all')]
    for variant in variants:
        tag=name+'-'+('-'.join(variant) if variant else 'bench');cmd=[sys.executable,'-B',str(BASE/'dag_worker.py'),name,*variant];path=BASE/'dag-results';path.mkdir(exist_ok=True);start=time.perf_counter()
        with (path/(tag+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=180)
        records.append(dict(command=cmd,returncode=r.returncode,wall=time.perf_counter()-start));save('dag-commands.json',records);print(tag,r.returncode,flush=True)
        if r.returncode:raise SystemExit(1)
