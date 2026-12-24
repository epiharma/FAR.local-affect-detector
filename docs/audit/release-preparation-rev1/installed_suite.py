"""Installed wheel tests: Python -I, copied tests, path assertions, JUnit inventory."""
import sys,json,hashlib,importlib.metadata as md,xml.etree.ElementTree as ET
from pathlib import Path
BASE=Path(__file__).resolve().parent;label=sys.argv[1];group=sys.argv[2];out=BASE/'runtime-results'/label;out.mkdir(parents=True,exist_ok=True)
import far_contracts as fc,far_local_affect_detector as lad,numpy,pytest
def guard():
    for package in (fc,lad,numpy):assert Path(package.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()),package.__file__
    assert not any(('FAR.contracts/src' in x.replace('\\','/') or 'FAR.local-affect-detector/src' in x.replace('\\','/')) for x in sys.path)
guard()
sys.path.insert(0,str(BASE/'runtime-tests')) # copied test-only examples helper, never production src
class Guard:
    def pytest_runtest_setup(self,item):guard()
    def pytest_sessionfinish(self,session,exitstatus):guard()
files={'contracts':['test_clock.py','test_sensitivity.py','test_sensory.py'],'detector':['test_simplified.py','test_sensory.py','test_clock.py'],'independent':['test_independent.py']}[group]
result=pytest.main(['-q','--import-mode=importlib','--noconftest','-p','no:cacheprovider','--rootdir',str(BASE/'runtime-tests'),'--junitxml',str(out/(group+'.xml')),*[str(BASE/'runtime-tests'/n) for n in files]],plugins=[Guard()])
tree=ET.parse(out/(group+'.xml'));suites=tree.findall('.//testsuite');counts={k:sum(int(s.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}
counts['xml_reported_tests']=counts['tests'];counts['tests']=len(tree.findall('.//testcase'))
counts['subtest_passes']=counts['xml_reported_tests']-counts['tests'] # pytest9.2 includes successful unittest subtests in aggregate XML count
modules={name:dict(file=str(Path(module.__file__).resolve()),sha256=hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()) for name,module in sys.modules.items() if module is not None and (name=='far_contracts' or name.startswith('far_contracts.') or name=='far_local_affect_detector' or name.startswith('far_local_affect_detector.')) and getattr(module,'__file__',None)}
(out/(group+'.json')).write_text(json.dumps(dict(passed=result==0,counts=counts,sys_path=sys.path,cwd=str(Path.cwd()),prefix=sys.prefix,python=sys.version,versions={n:md.version(n) for n in ('far-contracts','far-local-affect-detector','numpy','pytest')},modules=modules),indent=2));raise SystemExit(result)
