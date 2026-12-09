"""All production/candidate experiments run serially in separate processes."""
import json
import subprocess
import sys
import time
import shutil
from common import BASE,save
records=[]
if (BASE/'production-commands.json').exists():
    records=json.loads((BASE/'production-commands.json').read_text())
    shutil.copyfile(BASE/'production-commands.json',BASE/'production-commands-first-attempt.json')
def run(mode,candidate,tag,*args):
    if any(v['returncode']==0 and v['command'][5]==tag for v in records):return
    path=BASE/'runs'/tag;path.mkdir(parents=True,exist_ok=True);cmd=[sys.executable,'-B',str(BASE/'production_worker.py'),mode,candidate,tag,*map(str,args)];t=time.perf_counter()
    if (path/'output.log').exists():shutil.copyfile(path/'output.log',path/'output-first-attempt.log')
    with (path/'output.log').open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(command=cmd,returncode=r.returncode,wall=time.perf_counter()-t));save('production-commands.json',records);print(tag,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
for candidate in ('production','a'):
    for mode in ('regression','independent','equivalence'):run(mode,candidate,candidate+'-'+mode)
for repeat in range(3):
    for channels in (1,4):
        for candidate in (('production','a') if repeat%2==0 else ('a','production')):run('bench',candidate,f'{candidate}-{channels}ch-fresh-{repeat}',channels)
    run('bench','production',f'production-2ch-fresh-{repeat}',2)
    for candidate in (('production','a') if repeat%2==0 else ('a','production')):run('fragmented',candidate,f'{candidate}-fragmented-{repeat}')
for channels in (1,4):
    for condition in ('cold','long-lived','gc-off'):run('bench','production',f'production-{channels}ch-{condition}',channels,condition)
    run('profile','production',f'production-{channels}ch-profile',channels)
    run('allocation','production',f'production-{channels}ch-allocation',channels)
run('delivery','production','production-delivery')
