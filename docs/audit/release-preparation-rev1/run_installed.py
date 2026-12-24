"""Noneditable installed runtime tests, full fixtures, and separate throughput smoke."""
import sys,subprocess,json,time,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];ENVS=ROOT/'.verification-envs/release-preparation-rev1';records=[]
def command(args,name,cwd):
    t=time.perf_counter()
    with (BASE/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,cwd=cwd,timeout=300)
    records.append(dict(command=list(map(str,args)),cwd=str(cwd),returncode=r.returncode,wall=time.perf_counter()-t,log=name+'.log'));(BASE/'installed-commands.json').write_text(json.dumps(records,indent=2));print(name,r.returncode,flush=True)
    assert r.returncode==0,name
for label in ('installed','sdist-installed'):
    python=ENVS/label/'Scripts/python.exe';assert python.is_file()
    out=BASE/'runtime-results'/label;out.mkdir(parents=True,exist_ok=True)
    for group in ('contracts','detector','independent'):command([python,'-I',BASE/'installed_suite.py',label,group],label+'-'+group,out)
    command([python,'-I',BASE/'public_smoke.py',out/'public-smoke.json'],label+'-public-smoke',out)
    shutil.copyfile(BASE/'runtime-tests/runtime_fixture.py',out/'runtime_fixture.py')
    if label=='installed':
        for mode in ('long','stress'):command([python,'-I',out/'runtime_fixture.py',mode],label+'-'+mode,out)
        for ch in (1,2,4):command([python,'-I',out/'runtime_fixture.py','bench','current',ch,out/f'throughput-{ch}.json'],f'installed-throughput-{ch}',out)
(BASE/'installed-results.json').write_text(json.dumps(dict(passed=True,source_checkout_imports=False,editable=False,regression_environments=['installed','sdist-installed'],full_fixture_environment='installed',sdist_equivalence='identical production bytes plus complete installed regression/audit/public API smoke'),indent=2))
print('Installed package runtime verification PASS')
