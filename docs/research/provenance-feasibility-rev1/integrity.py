"""Every captured pre-existing workspace file must be byte-identical."""
import hashlib
import json
import subprocess
from common import BASE,ROOT,save
baseline=json.loads((BASE/'baseline.json').read_text());errors=[];count=0;states={}
reports={'FAR.local-affect-detector/docs/research/FAR-provenance-architecture-assessment-rev1.md','FAR.local-affect-detector/docs/research/audio-pain-detector-performance-feasibility-rev1.md'}
for name,before in baseline['repos'].items():
    repo=ROOT/name
    def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True,encoding='utf-8',errors='surrogateescape')
    for path,sha in before['files'].items():
        count+=1;p=repo/path
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:errors.append('changed/deleted pre-existing file: '+name+'/'+path)
    head=git('rev-parse','--verify','HEAD');actual=head.stdout.strip() if head.returncode==0 else None
    if actual!=before['head']:errors.append('HEAD changed: '+name)
    if git('diff','--cached','--binary').stdout!=before['staged']:errors.append('staging changed: '+name)
    if git('diff','--binary').stdout!=before['unstaged']:errors.append('tracked unstaged diff changed: '+name)
    files=set(x for x in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if x)
    added=sorted(files-set(before['files']))
    for path in added:
        p=(repo/path).resolve()
        if not p.is_relative_to(BASE) and name+'/'+path not in reports:errors.append('out-of-scope new file: '+name+'/'+path)
    states[name]=dict(head=actual,unborn=actual is None,status=git('status','--porcelain=v1','--untracked-files=all').stdout,new_files=added)
old=ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1';manifest=json.loads((old/'evidence-manifest.json').read_text())
historical=all(hashlib.sha256((old/k).read_bytes()).hexdigest()==v for k,v in manifest['files'].items()) and hashlib.sha256((old.parent/'audio-pain-detector-performance-optimization-rev1.md').read_bytes()).hexdigest()==manifest['report_sha256']
if not historical:errors.append('historical optimization evidence changed')
result=dict(passed=not errors,preexisting_files_checked=count,preexisting_files_changed=0 if not errors else None,production_changes=0,existing_tests_changed=0,historical_optimization_manifest_verified=historical,errors=errors,repos=states,scope=baseline['scope'])
save('integrity-verification.json',result);print(json.dumps({k:v for k,v in result.items() if k!='repos'},indent=2));assert not errors,errors
