"""Build/inspect distributions and provision isolated offline verification environments."""
import sys,subprocess,json,time,shutil,hashlib,zipfile,tarfile,email.parser
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];ENVS=ROOT/'.verification-envs/release-preparation-rev1';records=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(BASE/n).write_text(json.dumps(v,indent=2),encoding='utf-8')
def command(args,name,cwd=None):
    t=time.perf_counter()
    with (BASE/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(list(map(str,args)),cwd=cwd or BASE,stdout=f,stderr=subprocess.STDOUT)
    records.append(dict(command=list(map(str,args)),cwd=str(cwd or BASE),returncode=r.returncode,wall=time.perf_counter()-t,log=name+'.log'));save('build-commands.json',records);print(name,r.returncode,flush=True)
    assert r.returncode==0,name
def python(env):return ENVS/env/'Scripts/python.exe'
def create(env,dependencies):
    path=ENVS/env;assert not path.exists()
    command([sys.executable,'-B','-m','venv',path],'create-'+env)
    command([python(env),'-I','-m','pip','install','--no-index','--find-links',BASE/'wheelhouse','--report',BASE/(env+'-dependency-report.json'),*dependencies],'install-'+env+'-dependencies')
    command([python(env),'-I','-m','pip','freeze','--all'],env+'-freeze')
def inspect(p):
    contents={}
    if p.suffix=='.whl':
        with zipfile.ZipFile(p) as z:contents={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
        metadata=next(v for k,v in contents.items() if k.endswith('.dist-info/METADATA'))
    else:
        with tarfile.open(p) as t:contents={m.name:t.extractfile(m).read() for m in t if m.isfile()}
        metadata=next(v for k,v in contents.items() if k.count('/')==1 and k.endswith('/PKG-INFO'))
    msg=email.parser.BytesParser().parsebytes(metadata)
    prohibited=[n for n in contents if any(x in n.split('/') for x in ('.git','.env','.codex','.obsidian','__pycache__','historical-tests','research','audit')) or n.endswith(('.pyc','.pyo'))]
    machine=[n for n,v in contents.items() if b'C:\\Users\\xarma' in v or b'C:/Users/xarma' in v or b'C:\\Python314' in v]
    secrets=[n for n,v in contents.items() if b'-----BEGIN PRIVATE KEY-----' in v or b'-----BEGIN RSA PRIVATE KEY-----' in v]
    assert not prohibited and not machine and not secrets,(prohibited,machine,secrets)
    assert msg['Version']=='0.1.0.dev0' and msg['Requires-Python']=='>=3.11'
    files={n:hashlib.sha256(v).hexdigest() for n,v in contents.items()}
    return dict(artifact=str(p),sha256=sha(p),name=msg['Name'],version=msg['Version'],requires_python=msg['Requires-Python'],requires_dist=msg.get_all('Requires-Dist',[]),files=files,prohibited_files=prohibited,machine_paths=machine,credential_markers=secrets)
command([python('build'),'-I','-m','pip','freeze','--all'],'build-freeze')
for repo in ('FAR.contracts','FAR.local-affect-detector'):
    target=BASE/'projects'/repo;target.mkdir(parents=True,exist_ok=True)
    paths=subprocess.check_output(['git','--no-optional-locks','-C',str(ROOT/repo),'ls-files','--cached','--others','--exclude-standard','-z']).decode().split('\0')
    for name in paths:
        p=ROOT/repo/name
        if not name or not p.is_file() or p.resolve().is_relative_to(BASE):continue
        dest=target/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
    command([python('build'),'-I','-m','build','--no-isolation','--sdist','--wheel','--outdir',BASE/'dist',target],'build-'+repo)
artifacts=[inspect(p) for p in (BASE/'dist').iterdir()];assert len(artifacts)==4;save('distribution-inspection.json',artifacts)
create('installed',['numpy==2.4.6','pytest>=8'])
wheels=list((BASE/'dist').glob('*.whl'));contracts=next(p for p in wheels if p.name.startswith('far_contracts-'));detector=next(p for p in wheels if p.name.startswith('far_local_affect_detector-'))
for name,p in (('contracts',contracts),('detector',detector)):
    command([python('installed'),'-I','-m','pip','install','--no-index','--no-deps','--report',BASE/('installed-'+name+'-report.json'),p],'installed-'+name)
command([python('installed'),'-I','-m','pip','check'],'installed-pip-check')
create('sdist-build',['setuptools>=77','build>=1.2','wheel'])
for p in (BASE/'dist').glob('*.tar.gz'):
    dest=BASE/'extracted'/p.name.removesuffix('.tar.gz');dest.mkdir(parents=True,exist_ok=True)
    with tarfile.open(p) as t:t.extractall(dest,filter='data')
    project=next(x for x in dest.iterdir() if x.is_dir())
    command([python('sdist-build'),'-I','-m','build','--no-isolation','--wheel','--outdir',BASE/'rebuilt',project],'rebuild-'+p.name)
rebuilt=[inspect(p) for p in (BASE/'rebuilt').glob('*.whl')];assert len(rebuilt)==2;save('rebuilt-inspection.json',rebuilt)
for original in (a for a in artifacts if a['artifact'].endswith('.whl')):
    other=next(a for a in rebuilt if a['name']==original['name'])
    assert {k:v for k,v in original['files'].items() if '.dist-info/' not in k}=={k:v for k,v in other['files'].items() if '.dist-info/' not in k}
    assert original['requires_dist']==other['requires_dist']
create('sdist-installed',['numpy==2.4.6','pytest>=8'])
for p in (BASE/'rebuilt').glob('*.whl'):
    command([python('sdist-installed'),'-I','-m','pip','install','--no-index','--no-deps',p],'sdist-install-'+p.name)
command([python('sdist-installed'),'-I','-m','pip','check'],'sdist-pip-check')
save('build-results.json',dict(passed=True,wheels=2,sdists=2,rebuilt_wheels=2,production_content_equal=True,backend='setuptools.build_meta',build_framework_unchanged=True,installed_envs=['installed','sdist-installed']))
print('Distribution builds, inspection, installation and sdist rebuild PASS')
