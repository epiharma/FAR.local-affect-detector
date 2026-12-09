"""Verify historical files, repository state and frozen public schemas."""
import ast
import difflib
import hashlib
import json
import subprocess
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3]
baseline=json.loads((base/'baseline.json').read_text(encoding='utf-8'))
allowed={'FAR.local-affect-detector/src/far_local_affect_detector/detector.py','FAR.local-affect-detector/src/far_local_affect_detector/contracts.py','FAR.contracts/src/far_contracts/sensory.py'}
new_allowed={'FAR.local-affect-detector/tests/test_optimization.py','FAR.local-affect-detector/docs/audit/audio-pain-detector-performance-optimization-rev1.md'}
errors=[];changed=[];count=0;states={};source={}
for name,entry in baseline['repos'].items():
    repo=root/name
    def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True)
    for path,sha in entry['files'].items():
        p=repo/path;count+=1
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
            changed.append(name+'/'+path)
            if name+'/'+path not in allowed:errors.append('unexpected modification: '+name+'/'+path)
    head=git('rev-parse','--verify','HEAD');actual=head.stdout.strip() if head.returncode==0 else None
    if actual!=entry['head']:errors.append('HEAD changed: '+name)
    if git('diff','--cached','--stat').stdout!=entry['staged']:errors.append('staging changed: '+name)
    current=set(v for v in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if v)
    added=sorted(current-set(entry['files']))
    for rel in added:
        path=name+'/'+rel
        if path not in new_allowed and not path.startswith('FAR.local-affect-detector/docs/audit/optimization-rev1/'):
            errors.append('unexpected new file: '+path)
    states[name]=dict(head=actual,new_files=added,status=git('status','--porcelain=v1','--untracked-files=all').stdout)

def public_shape(tree):
    result=[]
    for node in tree.body:
        if isinstance(node,ast.ClassDef) and not node.name.startswith('_'):
            fields=[ast.dump(v,include_attributes=False) for v in node.body if isinstance(v,ast.AnnAssign)]
            methods=[(v.name,ast.dump(v.args,include_attributes=False),ast.dump(v.returns,include_attributes=False) if v.returns else None,[ast.dump(d,include_attributes=False) for d in v.decorator_list]) for v in node.body if isinstance(v,ast.FunctionDef) and (not v.name.startswith('_') or v.name in ('__init__','__post_init__'))]
            result.append((node.name,[ast.dump(b,include_attributes=False) for b in node.bases],[ast.dump(d,include_attributes=False) for d in node.decorator_list],fields,methods))
    return result
schemas=[];diff=[]
for relative,snapshot in (('FAR.local-affect-detector/src/far_local_affect_detector/detector.py','far_local_affect_detector/detector.py'),('FAR.local-affect-detector/src/far_local_affect_detector/contracts.py','far_local_affect_detector/contracts.py'),('FAR.contracts/src/far_contracts/sensory.py','far_contracts/sensory.py')):
    old=(base/'baseline-source'/snapshot).read_text();new=(root/relative).read_text()
    same=public_shape(ast.parse(old))==public_shape(ast.parse(new,feature_version=(3,11)))
    schemas.append(dict(file=relative,public_fields_signatures_decorators_unchanged=same))
    if not same:errors.append('public schema changed: '+relative)
    diff.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='corrected-baseline/'+relative,tofile='optimized/'+relative))
for repo,package in (('FAR.contracts','far_contracts'),('FAR.local-affect-detector','far_local_affect_detector')):
    for p in (root/repo/'src'/package).iterdir():
        if p.is_file():source[repo+'/src/'+package+'/'+p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
accepted=json.loads((base/'opt03b/accepted.json').read_text())['source']
if source!=accepted:errors.append('production changed after final accepted phase')
(base/'production-changes.patch').write_text(''.join(diff),encoding='utf-8')
(base/'final-source.json').write_text(json.dumps(source,indent=2),encoding='utf-8')
result=dict(passed=not errors,baseline_files_checked=count,changed_files=changed,unchanged_baseline_files=count-len(changed),errors=errors,public_schemas=schemas,repos=states)
(base/'integrity-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='repos'},indent=2));assert not errors,errors
