"""Capture all nonignored workspace files and exact Git state before experiments."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
repos={}
for repo in sorted(ROOT.iterdir()):
    if not (repo/'.git').exists():continue
    def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True,encoding='utf-8',errors='surrogateescape')
    head=git('rev-parse','--verify','HEAD')
    paths=[s for s in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if s]
    hashes={p:sha(repo/p) for p in paths if (repo/p).is_file() and not (repo/p).resolve().is_relative_to(BASE)}
    repos[repo.name]=dict(head=head.stdout.strip() if head.returncode==0 else None,unborn=head.returncode!=0,status=git('status','--porcelain=v1','--untracked-files=all').stdout,staged=git('diff','--cached','--binary').stdout,unstaged=git('diff','--binary').stdout,files=hashes)
result=dict(repos=repos,environment=dict(python=sys.version,executable=sys.executable,numpy=np.__version__,platform=platform.platform(),processor=platform.processor(),logical_cpus=os.cpu_count(),gil_enabled=getattr(sys,'_is_gil_enabled',lambda:None)(),py_gil_disabled=sysconfig.get_config_var('Py_GIL_DISABLED'),python_include=sysconfig.get_path('include'),python_libdir=sysconfig.get_config_var('LIBDIR'),thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','PYTHONMALLOC','PYTHONHASHSEED') if k in os.environ}),scope='Git tracked and nonignored untracked files across every workspace Git repository; ignored dependency/build/cache trees and Git internals excluded')
target=BASE/'baseline.json';assert not target.exists();target.write_text(json.dumps(result,indent=2),encoding='utf-8')
for repo,package in (('FAR.local-affect-detector','far_local_affect_detector'),('FAR.contracts','far_contracts')):
    dest=BASE/'source'/package;dest.mkdir(parents=True,exist_ok=True)
    for p in (ROOT/repo/'src'/package).iterdir():
        if p.is_file():shutil.copyfile(p,dest/p.name)
old=ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1';manifest=json.loads((old/'evidence-manifest.json').read_text())
assert all(sha(old/k)==v for k,v in manifest['files'].items())
assert sha(old.parent/'audio-pain-detector-performance-optimization-rev1.md')==manifest['report_sha256']
(BASE/'historical-manifest-verification.json').write_text(json.dumps(dict(passed=True,evidence_files=len(manifest['files']),report_verified=True),indent=2),encoding='utf-8')
print('Captured',len(repos),'repositories,',sum(len(r['files']) for r in repos.values()),'files; historical optimization manifest PASS')
