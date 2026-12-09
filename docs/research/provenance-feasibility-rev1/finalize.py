"""Validate research artifacts and fingerprint the completed deliverables."""
import ast
import hashlib
import json
import re
from pathlib import Path
from common import BASE,ROOT,save

def read(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

assert read('integrity-verification.json')['passed']
assert read('integrity-verification.json')['preexisting_files_checked']==844
assert read('historical-manifest-verification.json')['evidence_files']==309
assert read('research-summary.json')['equivalence']==dict(exact=True,fixtures=10,states=3573)
assert read('research-summary.json')['production_source_unchanged_vs_prior_optimization']
tests={}
for path,count in (('prototype-tests.json',11),('layered-tests.json',2),('dag-tests.json',3)):
    r=read(path);assert r['passed'] and r['tests']==count and not r['errors'] and not r['failures'];tests[path]=r
for candidate in ('production','a'):
    log=(BASE/f'runs/{candidate}-regression/output.log').read_text(encoding='utf-8')
    assert 'Ran 69 tests' in log and log.rstrip().endswith('OK')
    rows=read(f'runs/{candidate}-independent/independent-tests.json')
    assert len(rows)==14 and all(r['status']=='PASS' for r in rows)

journals={}
prod=read('production-commands.json');success={r['command'][5] for r in prod if r['returncode']==0}
expected={f'{c}-{m}' for c in ('production','a') for m in ('regression','independent','equivalence')}
for repeat in range(3):
    expected.update(f'{c}-{ch}ch-fresh-{repeat}' for c in ('production','a') for ch in (1,4))
    expected.add(f'production-2ch-fresh-{repeat}');expected.update(f'{c}-fragmented-{repeat}' for c in ('production','a'))
for ch in (1,4):
    expected.update(f'production-{ch}ch-{condition}' for condition in ('cold','long-lived','gc-off','profile','allocation'))
expected.add('production-delivery');assert success==expected,(success^expected)
failures=[r for r in prod if r['returncode']!=0]
assert len(failures)==1 and failures[0]['command'][5]=='production-equivalence'
assert (BASE/'runs/production-equivalence/output-first-attempt.log').exists()
journals['production-commands.json']=dict(successful_tags=len(success),retained_recovered_harness_failures=len(failures))
for path in ('component-commands.json','supplemental-commands.json','layered-commands.json','dag-commands.json','final-probe-commands.json'):
    rows=read(path);assert rows and all(r['returncode']==0 for r in rows);journals[path]=dict(commands=len(rows),all_successful=True)
assert len(read('corpus-index.json'))==14 and len(read('dag-corpus-index.json'))==9
for item in read('corpus-index.json'):
    for kind in ('flat','tree','layer'):
        rows=read(f"components/{item['name']}-bench-{kind}.json");assert len(rows)==3 and all(r['exact_equivalence'] for r in rows)
for item in read('dag-corpus-index.json'):
    rows=read(f"dag-results/{item['name']}-bench.json");assert len(rows)==6 and all(r['exact_aggregate_and_contributor_order'] for r in rows)
assert len(read('dag-graph-statistics.json')['rows'])==36
for p in read('research-summary.json')['profiles']:
    assert abs(sum(r['self_seconds'] for r in p['categories'])-p['total_profiled_cpu'])<1e-8
assert read('native-build.json')['built'] and not read('native-build.json')['loaded']
assert '4551' in read('native-build.json')['load_error']

parsed_python=parsed_json=0
for path in BASE.rglob('*'):
    if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8'));parsed_python+=1
    elif path.suffix=='.json':json.loads(path.read_text(encoding='utf-8'));parsed_json+=1
reports=[BASE.parent/'FAR-provenance-architecture-assessment-rev1.md',BASE.parent/'audio-pain-detector-performance-feasibility-rev1.md']
docs=[*reports,BASE/'README.md'];links=[]
expected_later={BASE/'evidence-manifest.json',BASE/'artifact-verification.json'}
for path in docs:
    text=path.read_text(encoding='utf-8');assert text.count('```')%2==0
    for match in re.finditer(r'\[[^\]\n]+\]\(([^)\n]+)\)',text):
        target=match.group(1).strip('<>')
        if target.startswith(('https://','http://','#')):continue
        target=target.split('#',1)[0];p=Path(target)
        if not p.is_absolute():p=path.parent/p
        p=p.resolve();assert p.exists() or p in expected_later,(str(path),target)
        links.append(dict(document=path.name,target=str(p)))
    assert 'OPEN' in text and 'approval' in text.lower()
    if path.name.startswith('FAR-provenance-'):assert 'PROPOSED' in text

save('external-sources.json',dict(review_date='2026-12-09',sources=[dict(url=url,purpose=purpose) for url,purpose in (
('https://docs.python.org/3.14/c-api/threads.html','Python object access, attached state and GIL; owned-buffer native sections'),
('https://docs.python.org/3.14/library/ctypes.html','CDLL foreign calls and GIL'),
('https://learn.microsoft.com/en-us/windows/win32/power/processor-power-information-str','Interpret advisory processor power fields'),
('https://learn.microsoft.com/en-us/windows/win32/api/powerbase/nf-powerbase-callntpowerinformation','Read-only ProcessorInformation query interface'))]))
save('artifact-verification.json',dict(passed=True,python_files_parsed=parsed_python,json_files_parsed=parsed_json,local_markdown_links_checked=len(links),journals=journals,production_regressions_per_candidate=69,independent_checks_per_candidate=14,exact_fixtures=10,exact_states=3573,research_unit_cases=16,prototype_tests=tests,canonical_component_cases=14,dependency_dag_cases=9,graph_closures=36,native_custom_execution='UNAVAILABLE: App Control 4551; not a correctness/performance pass',limitations=['No complete new public contract or production root detector','No actual cognitive consumer access traces','Historical long exposure/mutation/full stress evidence preserved and inspected, not rerun'],links=links))
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='evidence-manifest.json'}
manifest=dict(schema='far-provenance-research-evidence-1',research_date='2026-12-09',files=files,reports={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in reports},scope='All files within this isolated research directory, except the manifest itself; both new reports separately. No production authorization.',file_count=len(files),total_evidence_bytes=sum((BASE/k).stat().st_size for k in files))
save('evidence-manifest.json',manifest)
assert all((BASE/k).is_file() and sha(BASE/k)==v for k,v in files.items())
assert all(sha(ROOT/k)==v for k,v in manifest['reports'].items())
print(json.dumps(dict(passed=True,evidence_files=len(files),evidence_bytes=manifest['total_evidence_bytes'],reports=len(reports),python_files_parsed=parsed_python,json_files_parsed=parsed_json,local_links_checked=len(links),baseline_files_unchanged=844,historical_files_verified=309,research_unit_cases=16,production_checks='69 regression + 14 independent + 3573 exact states for current and A1',native='compiled; load blocked; not executed'),indent=2))
