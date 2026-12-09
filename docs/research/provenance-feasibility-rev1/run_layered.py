"""Final three-way order-interleaved update and consumer experiments."""
import json
import subprocess
import sys
import time
from common import BASE,save
records=[]
def command(mode,name,representation=None,retention=None,tag=None):
    tag=tag or '-'.join(x for x in (name,mode,representation,retention) if x);args=[sys.executable,'-B',str(BASE/'component_worker.py'),mode,name,tag]
    if representation:args.append(representation)
    if retention:args.append(retention)
    path=BASE/'components';path.mkdir(exist_ok=True);start=time.perf_counter()
    with (path/(tag+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=180)
    records.append(dict(command=args,returncode=r.returncode,wall=time.perf_counter()-start));save('layered-commands.json',records);print(tag,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
for case in json.loads((BASE/'corpus-index.json').read_text()):command('bench',case['name'],'layer')
for case in ('actual-4ch-10ms','actual-positive-history','actual-one-frame','history-10000','history-10000-repeated'):
    command('paired-update',case,'include-layer',tag=case+'-three-way-paired')
    for representation in ('flat','tree','layer'):
        for retention in ('last','all'):command('allocation-active',case,representation,retention)
