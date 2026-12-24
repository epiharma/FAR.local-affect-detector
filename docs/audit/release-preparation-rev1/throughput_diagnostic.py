"""Explicit source-vs-installed diagnostic; separate from source-excluding installed tests."""
import sys,json,time,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];python=ROOT/'.verification-envs/release-preparation-rev1/installed/Scripts/python.exe'
if len(sys.argv)>1:
    kind=sys.argv[1];repeat=int(sys.argv[2])
    if kind=='source':sys.path[:0]=[str(ROOT/'FAR.contracts/src'),str(ROOT/'FAR.local-affect-detector/src')]
    sys.argv=[str(BASE/'runtime-tests/runtime_fixture.py'),'diagnostic']
    original=ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py'
    prefix=original.read_text().split("if mode=='baseline-check':")[0]
    prefix=''.join(line for line in prefix.splitlines(True) if 'sys.path[:0]=' not in line)
    ns={'__file__':str(BASE/'diagnostic-helper.py')};exec(compile(prefix,'unchanged-numerical-fixture-helper','exec'),ns)
    module=ns['lad'];path=Path(module.__file__).resolve()
    assert path.is_relative_to(ROOT/'FAR.local-affect-detector/src') if kind=='source' else path.is_relative_to(Path(sys.prefix).resolve())
    ns['run'](.1);result=ns['run'](1,ch=4)
    result.update(diagnostic_kind=kind,repeat=repeat,python=sys.executable,numpy_path=ns['np'].__file__,module_path=str(path),sys_path=sys.path)
    (BASE/f'diagnostic-{kind}-{repeat}.json').write_text(json.dumps(result,indent=2));print(kind,result['wall'],result['cpu'],flush=True)
else:
    commands=[]
    for i in range(3):
        for kind in (('source','installed') if i%2==0 else ('installed','source')):
            args=[str(python),'-I',str(BASE/'throughput_diagnostic.py'),kind,str(i)];start=time.perf_counter()
            with (BASE/f'diagnostic-{kind}-{i}.log').open('w',encoding='utf-8') as f:r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,cwd=BASE)
            commands.append(dict(command=args,returncode=r.returncode,wall=time.perf_counter()-start));(BASE/'diagnostic-commands.json').write_text(json.dumps(commands,indent=2));assert r.returncode==0
            print(kind,i,'completed',flush=True)
