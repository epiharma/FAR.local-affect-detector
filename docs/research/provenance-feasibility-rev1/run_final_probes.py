import subprocess
import sys
import time
from common import BASE,save
commands=[('dag-tests',[str(BASE/'test_dag.py')]),('metadata',[str(BASE/'misc_worker.py'),'system']),('capacity-production',[str(BASE/'misc_worker.py'),'capacity','production']),('capacity-a',[str(BASE/'misc_worker.py'),'capacity','a']),('native-exact',[str(BASE/'misc_worker.py'),'native-exact'])];records=[]
for name,args in commands:
    cmd=[sys.executable,'-B',*args];start=time.perf_counter()
    with (BASE/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(name=name,command=cmd,returncode=r.returncode,wall=time.perf_counter()-start));save('final-probe-commands.json',records);print(name,r.returncode,flush=True)
    if r.returncode:raise SystemExit(1)
