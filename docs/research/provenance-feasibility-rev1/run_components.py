"""Serial research component experiments, bounded workload and subprocess time."""
import json
import subprocess
import sys
import time
from common import BASE,save
cases=json.loads((BASE/'corpus-index.json').read_text());records=[]
def run(mode,name,representation=None,retention=None):
    tag='-'.join(x for x in (name,mode,representation,retention) if x);path=BASE/'components';path.mkdir(exist_ok=True)
    cmd=[sys.executable,'-B',str(BASE/'component_worker.py'),mode,name,tag]
    if representation:cmd.append(representation)
    if retention:cmd.append(retention)
    t=time.perf_counter()
    try:
        with (path/(tag+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=180)
        result=dict(command=cmd,returncode=r.returncode,wall=time.perf_counter()-t)
    except subprocess.TimeoutExpired:result=dict(command=cmd,returncode=None,termination='180-second research subprocess budget',wall=time.perf_counter()-t)
    records.append(result);save('component-commands.json',records);print(tag,result['returncode'],flush=True)
    if result['returncode']!=0:raise SystemExit(1)
for case in cases:
    name=case['name']
    for representation in ('flat','tree'):run('bench',name,representation)
    if name in ('actual-1ch-10ms','actual-4ch-10ms','actual-one-frame','actual-positive-history','history-10000','history-10000-repeated'):
        for representation in ('flat','tree'):
            for retention in ('last','all'):run('allocation',name,representation,retention)
    if case['kind']=='actual-detector':run('native',name)
