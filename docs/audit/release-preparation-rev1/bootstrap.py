"""Install build dependencies only into a new dedicated verification venv."""
import subprocess,sys,json,time,venv
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];ENVS=ROOT/'.verification-envs/release-preparation-rev1';records=[]
def command(args,name):
    t=time.perf_counter()
    with (BASE/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(command=list(map(str,args)),returncode=r.returncode,wall=time.perf_counter()-t,log=name+'.log'));(BASE/'bootstrap-commands.json').write_text(json.dumps(records,indent=2));print(name,r.returncode,flush=True)
    return r.returncode
env=ENVS/'build';assert not env.exists(),'Refuse to reuse or overwrite an environment'
assert command([sys.executable,'-B','-m','venv',env],'create-build-env')==0
python=env/'Scripts/python.exe'
assert command([python,'-I','-m','pip','install','--disable-pip-version-check','--report',BASE/'build-install-report.json','setuptools>=77','build>=1.2','wheel'],'install-build-tools')==0
assert command([python,'-I','-m','pip','freeze','--all'],'build-freeze')==0
assert command([python,'-I','-m','pip','download','--dest',BASE/'wheelhouse','setuptools>=77','build>=1.2','wheel','pytest>=8','numpy==2.4.6'],'download-verification-wheels')==0
print('Build environment prepared',flush=True)
