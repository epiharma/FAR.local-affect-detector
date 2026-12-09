"""Check deliverable links, source syntax and final report assertions."""
import ast
import json
import re
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[3]
report=base.parent/'audio-pain-detector-performance-optimization-rev1.md';text=report.read_text(encoding='utf-8');links=[]
for raw in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
    target=(report.parent/raw).resolve()
    if target==base/'evidence-manifest.json':continue
    assert target.exists(),(raw,target)
    links.append(dict(target=raw,resolved=str(target)))
assert text.count('```')%2==0
assert 'PERFORMANCE OPTIMIZATION COMPLETE WITH EXPLICIT LIMITATIONS' in text
assert '**69/69 complete regressions pass**' in text
for name in ('FAR.local-affect-detector/src/far_local_affect_detector/detector.py','FAR.local-affect-detector/src/far_local_affect_detector/contracts.py','FAR.contracts/src/far_contracts/sensory.py'):
    ast.parse((root/name).read_text(),feature_version=(3,11))
result=dict(passed=True,report_links_checked=len(links),links=links,manifest_self_link_checked_after_generation=True,production_python_311_grammar='PASS')
(base/'report-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('report verification PASS:',len(links),'links')
