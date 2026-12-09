"""Verify preserved files/Git state; only this audit directory may be new."""
import hashlib
import json
import subprocess
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[2]
baseline=json.loads((here/'baseline.json').read_text(encoding='utf-8'))
result=dict(files_checked=0,changed_files=[],head_changes=[],staging_changes=[],unexpected_new_files=[],status_changes=[],repos={})
for name,entry in baseline['repos'].items():
    repo=root/name
    def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True)
    for path,digest in entry['files'].items():
        p=repo/path;result['files_checked']+=1
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:result['changed_files'].append(name+'/'+path)
    h=git('rev-parse','--verify','HEAD');head=h.stdout.strip() if h.returncode==0 else None
    if head!=entry['head']:result['head_changes'].append(name)
    if git('diff','--cached','--stat').stdout!=entry['staged_diff']:result['staging_changes'].append(name)
    status=git('status','--porcelain=v1','--untracked-files=all').stdout
    filtered=''.join(line+'\n' for line in status.splitlines() if not (name=='FAR.local-affect-detector' and line[3:].startswith('docs/audit/')))
    if filtered!=entry['status']:result['status_changes'].append(name)
    files=set(x for x in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\x00') if x)
    new=sorted(files-set(entry['files']))
    unexpected=[x for x in new if not (name=='FAR.local-affect-detector' and x.startswith('docs/audit/'))]
    result['unexpected_new_files'] += [name+'/'+x for x in unexpected]
    result['repos'][name]=dict(head=head,new_files=new)
result['passed']=not any(result[k] for k in ('changed_files','head_changes','staging_changes','unexpected_new_files','status_changes'))
(here/'integrity-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='repos'},indent=2))
assert result['passed']
