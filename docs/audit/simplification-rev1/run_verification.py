"""Serial fresh-process comparison and current workload verification."""
import subprocess,sys,json,time,hashlib,statistics,importlib.util,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];records=[]
def command(args,log):
    cmd=[sys.executable,'-B',*map(str,args)];t=time.perf_counter()
    with (BASE/log).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(command=cmd,returncode=r.returncode,wall=time.perf_counter()-t,log=log));(BASE/'commands.json').write_text(json.dumps(records,indent=2));print(log,r.returncode,flush=True)
    return r.returncode
command([ROOT/'FAR.local-affect-detector/tests/run_tests.py'],'current-regressions.log')
for repeat in range(3):
    for ch in (1,2,4):
        for variant in (('baseline','current') if repeat%2==0 else ('current','baseline')):
            name=f'bench-{variant}-{ch}-{repeat}.json'
            assert command([BASE/'verify.py','bench-agent',variant,ch,name],name+'.log')==0
for mode in ('sustained','profile'):
    assert command([BASE/'verify.py',mode],mode+'.log')==0
# Build only in copies, no installation or dependency resolution.
packaging=[]
for repo in ('FAR.contracts','FAR.local-affect-detector'):
    target=BASE/'packaging'/repo;target.mkdir(parents=True,exist_ok=True)
    for name in ('pyproject.toml','README.md','LICENSE'):
        if (ROOT/repo/name).is_file():shutil.copyfile(ROOT/repo/name,target/name)
    shutil.copytree(ROOT/repo/'src',target/'src',dirs_exist_ok=True)
    rc=command(['-m','pip','wheel','--no-build-isolation','--no-deps','--no-index','--wheel-dir',BASE/'wheels',target],repo+'-wheel.log')
    packaging.append(dict(repository=repo,wheel_returncode=rc))
(BASE/'packaging-results.json').write_text(json.dumps(packaging,indent=2))
print('Serial validation finished',flush=True)
