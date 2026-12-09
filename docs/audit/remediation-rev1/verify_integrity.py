"""Check only authorized source edits/new files; preserve prior audit evidence."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
baseline=json.loads((HERE/'baseline.json').read_text(encoding='utf-8'))
allowed={
    'FAR.local-affect-detector/src/far_local_affect_detector/detector.py',
    'FAR.local-affect-detector/src/far_local_affect_detector/contracts.py',
    'FAR.contracts/src/far_contracts/sensory.py',
}
new_allowed={
    'FAR.local-affect-detector/tests/test_correctness_remediation.py',
    'FAR.local-affect-detector/docs/audit/audio-pain-detector-correctness-remediation-rev1.md',
}
changed=[];errors=[];count=0;states={}
for name,entry in baseline['repos'].items():
    repo=ROOT/name
    def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True)
    for path,sha in entry['files'].items():
        p=repo/path;count+=1
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
            changed.append(name+'/'+path)
            if name+'/'+path not in allowed:errors.append('unexpected modification: '+name+'/'+path)
    head=git('rev-parse','--verify','HEAD');actual=head.stdout.strip() if head.returncode==0 else None
    if actual!=entry['head']:errors.append('HEAD changed: '+name)
    if git('diff','--cached','--stat').stdout!=entry['staged']:errors.append('staging changed: '+name)
    current=set(x for x in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if x)
    added=sorted(current-set(entry['files']))
    for rel in added:
        path=name+'/'+rel
        if path not in new_allowed and not path.startswith('FAR.local-affect-detector/docs/audit/remediation-rev1/'):
            errors.append('unexpected new file: '+path)
    states[name]=dict(head=actual,new_files=added,status=git('status','--porcelain=v1','--untracked-files=all').stdout)


class MaskAuthorized(ast.NodeTransformer):
    def __init__(self,names,new):self.names=names;self.new=new
    def visit_FunctionDef(self,node):
        if node.name in self.new:return None
        if node.name in self.names:node.body=[ast.Pass()];return node
        return self.generic_visit(node)


scope=[]
for relative,snapshot,functions,new_functions in (
    ('FAR.local-affect-detector/src/far_local_affect_detector/detector.py','far_local_affect_detector/detector.py',{'notify_discontinuity'},set()),
    ('FAR.local-affect-detector/src/far_local_affect_detector/contracts.py','far_local_affect_detector/contracts.py',{'_validate_state'},{'_evidence_is_covered'}),
    ('FAR.contracts/src/far_contracts/sensory.py','far_contracts/sensory.py',{'_validate'},{'_validate_unique_evidence'})):
    old=ast.parse((HERE/'baseline-source'/snapshot).read_text(encoding='utf-8'))
    new=ast.parse((ROOT/relative).read_text(encoding='utf-8'),feature_version=(3,11))
    old=MaskAuthorized(functions,new_functions).visit(old);new=MaskAuthorized(functions,new_functions).visit(new)
    same=ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False)
    scope.append(dict(file=relative,unchanged_outside_authorized_validators=same))
    if not same:errors.append('unexpected AST changes: '+relative)
assert set(changed)==allowed,(changed,allowed)
result=dict(baseline_files_checked=count,changed_files=changed,unchanged_baseline_files=count-len(changed),errors=errors,passed=not errors,source_scope=scope,repos=states)
(HERE/'integrity-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='repos'},indent=2))
assert not errors,errors
