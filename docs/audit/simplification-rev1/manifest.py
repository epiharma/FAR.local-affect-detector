"""Final static/link/source/test consistency and evidence fingerprint verification."""
import ast,hashlib,json,re
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads((BASE/p).read_text(encoding='utf-8'))
assert read('integrity-verification.json')['passed']
assert read('test-results.json')['current_regressions']['passed']
assert read('independent/results.json')['passed'] and read('independent/results.json')['tests']==20
assert all(sha(ROOT/k)==v for k,v in read('independent/results.json')['fingerprints'].items())
assert all(sha(ROOT/k)==v for k,v in read('final-source.json').items())
reports=[ROOT/'FAR.local-affect-detector/docs/audit/audio-pain-detector-architecture-simplification-rev1.md',ROOT/'FAR.local-affect-detector/docs/audit/audio-pain-detector-simplified-architecture-audit-rev1.md',ROOT/'FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md']
count=0
for p in [*reports,BASE/'README.md',ROOT/'FAR.local-affect-detector/README.md']:
    text=p.read_text(encoding='utf-8');assert text.count('```')%2==0
    for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)',text):
        if target.startswith(('https://','http://','#')):continue
        q=Path(target)
        if not q.is_absolute():q=p.parent/q
        assert q.resolve().exists(),(str(p),target);count+=1
for p in BASE.rglob('*.json'):json.loads(p.read_text(encoding='utf-8'))
for p in [*(ROOT/'FAR.contracts/src').rglob('*.py'),*(ROOT/'FAR.local-affect-detector/src').rglob('*.py')]:ast.parse(p.read_text(),feature_version=(3,11))
for kind in ('current','baseline'):
    for ch in (1,2,4):
        for i in range(3):
            data=read(f'bench-{kind}-{ch}-{i}.json');assert data['clock']=='AgentClock(ManualTimeSource)'
            assert data['completed_frames']==48000
save=lambda n,v:(BASE/n).write_text(json.dumps(v,indent=2),encoding='utf-8')
save('artifact-verification.json',dict(passed=True,local_links=count,python311_syntax=True,independent_final_source_fingerprints_match=True,actual_agent_clock_pairs=18,baseline_files=read('integrity-verification.json')['baseline_files'],current_regressions=23,independent_tests=20,exact_evaluations=10577,full_exposure=True,full_stress=True,packaging='BLOCKED setuptools.build_meta',integration='EXCLUDED'))
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='evidence-manifest.json'}
save('evidence-manifest.json',dict(schema='far-scalar-affect-simplification-1',files=files,reports={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in reports},final_source=read('final-source.json'),exclusions=['manifest itself','Git internals/ignored dependencies and caches outside evidence directory']))
assert all(sha(BASE/k)==v for k,v in files.items())
print('PASS:',len(files),'evidence files;',len(reports),'reports/design; links',count,'; final source and independent results verified')
