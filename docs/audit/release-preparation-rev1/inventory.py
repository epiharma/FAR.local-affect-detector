"""Record isolated/global dependency inventory and verify installed production hashes."""
import sys,subprocess,json,hashlib,ast
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];ENVS=ROOT/'.verification-envs/release-preparation-rev1'
script="""import sys,json,site,importlib.metadata as m,importlib.util
names=('setuptools','build','wheel','pytest','numpy')
v={}
for n in names:
 try:v[n]=m.version(n)
 except m.PackageNotFoundError:v[n]=None
print(json.dumps(dict(executable=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,python=sys.version,flags=str(sys.flags),user_site_enabled=site.ENABLE_USER_SITE,packages=sorted([dict(name=d.metadata['Name'],version=d.version) for d in m.distributions()],key=lambda x:x['name'].lower()),selected=v)))"""
rows={}
for label in ('build','installed','sdist-build','sdist-installed'):
    python=ENVS/label/'Scripts/python.exe';r=subprocess.run([str(python),'-I','-c',script],capture_output=True,text=True,encoding='utf-8');assert r.returncode==0,r.stderr
    rows[label]=json.loads(r.stdout);rows[label]['pyvenv_cfg']=(ENVS/label/'pyvenv.cfg').read_text();assert 'include-system-site-packages = false' in rows[label]['pyvenv_cfg']
r=subprocess.run([sys.executable,'-B','-c',script],capture_output=True,text=True,encoding='utf-8');assert r.returncode==0
host=json.loads(r.stdout);assert host['selected']==dict(setuptools=None,build=None,wheel=None,pytest=None,numpy='2.4.6')
(BASE/'environment-inventory.json').write_text(json.dumps(dict(isolated=rows,global_after=host,global_selected_packages_unchanged=True,scope='Only newly created dedicated venvs receive installations; no existing development environment or OS policy changed.'),indent=2))
expected=json.loads((ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/final-source.json').read_text());installed={}
for label in ('installed','sdist-installed'):
    actual={}
    for source,digest in expected.items():
        parts=Path(source).parts
        if parts[2].endswith('.egg-info'):continue # generated source metadata becomes dist-info, not production module payload
        relative=Path(*parts[2:]);p=ENVS/label/'Lib/site-packages'/relative
        assert p.is_file(),p
        h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==digest,(source,p)
        actual[source]=dict(installed_path=str(p),sha256=h)
    installed[label]=actual
(BASE/'installed-production-hashes.json').write_text(json.dumps(installed,indent=2))
for p in (ROOT/'FAR.contracts/src').rglob('*.py'):ast.parse(p.read_text(encoding='utf-8'),feature_version=(3,11))
for p in (ROOT/'FAR.local-affect-detector/src').rglob('*.py'):ast.parse(p.read_text(encoding='utf-8'),feature_version=(3,11))
(BASE/'python-support.json').write_text(json.dumps(dict(declared='>=3.11',source_syntax_python311=True,installed_runtime_tested='CPython3.14.2 Windows x64 only',other_supported_runtimes='not executed in this task'),indent=2))
print('Inventories, global package isolation and installed production hashes PASS')
