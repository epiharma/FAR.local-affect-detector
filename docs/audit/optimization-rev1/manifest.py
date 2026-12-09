"""Seal finished evidence and verify every recorded byte fingerprint."""
import hashlib
import json
from pathlib import Path
base=Path(__file__).resolve().parent;target=base/'evidence-manifest.json';report=base.parent/'audio-pain-detector-performance-optimization-rev1.md'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files={p.relative_to(base).as_posix():digest(p) for p in sorted(base.rglob('*')) if p.is_file() and p!=target and '__pycache__' not in p.parts}
result=dict(algorithm='SHA-256',self_excluded=True,report_path='../'+report.name,report_sha256=digest(report),files=files)
target.write_text(json.dumps(result,indent=2),encoding='utf-8')
assert all(digest(base/name)==sha for name,sha in files.items())
assert digest(report)==result['report_sha256']
print('verified evidence manifest:',len(files),'files plus report')
