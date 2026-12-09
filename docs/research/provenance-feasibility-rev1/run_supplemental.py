import subprocess
import sys
import time
from common import BASE,save
records=[]
commands=[]
for channels in (1,4):commands.append((f'process-profile-{channels}',[str(BASE/'production_worker.py'),'profile-process','production',f'production-{channels}ch-process-profile',str(channels)]))
commands.extend((('union-sites',[str(BASE/'supplemental.py'),'sites']),('inline',[str(BASE/'supplemental.py'),'inline'])))
for case in ('actual-4ch-10ms','actual-positive-history','actual-one-frame','history-10000','history-10000-repeated'):
    commands.append((case+'-paired-update',[str(BASE/'component_worker.py'),'paired-update',case,case+'-paired-update']))
for name,args in commands:
    cmd=[sys.executable,'-B',*args];start=time.perf_counter()
    with (BASE/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(name=name,command=cmd,returncode=r.returncode,wall=time.perf_counter()-start));save('supplemental-commands.json',records);print(name,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
