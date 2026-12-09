"""Consolidate exact assertions without changing historical test assertions."""
import json
import re
from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):return json.loads((base/name).read_text(encoding='utf-8'))
checks={};baseline=read('baseline/equivalence-before.json')
assert len(baseline)==10 and sum(v['states'] for v in baseline)==3573
for phase,tests in (('opt01',63),('opt02',66),('opt04',68),('opt05',68),('opt03b',68)):
    commands=read(phase+'/commands.json');assert len(commands)==6 and all(v['returncode']==0 for v in commands)
    log=(base/phase/'regression.log').read_text();assert re.search(r'Ran '+str(tests)+r' tests',log) and log.rstrip().endswith('OK')
    independent=read(phase+'/independent-after/independent-tests.json');assert len(independent)==14 and all(v['status']=='PASS' for v in independent)
    assert read(phase+'/equivalence-after.json')==baseline
    assert read(phase+'/accepted.json')['accepted']
    checks[phase]=dict(regressions=tests,independent=14,exact_equivalence_states=3573,phase_gate='PASS')
assert read('opt04/constructor-before.json')==read('opt04/constructor-after.json')
checks['constructors']=dict(mutations=len(read('opt04/constructor-after.json')),acceptance_equivalence='PASS')
assert read('final03b-random/equivalence-before.json')==read('final03b-random/equivalence-after.json')
random=read('final03b-random/result.json');assert random['exact_equivalence'] and random['states']==18608
checks['extended_equivalence']=random
long=read('final03b/long-exposure.json');assert long['seconds']==40 and long['first_positive_frame']==long['derived_first_positive_frame']==990144
assert long['states']==long['derived_state_count']==125320 and long['span_references']==15175918 and long['max_ode_absolute_error']<1.3e-9 and long['retained_all_160_chunks']
checks['complete_long_exposure']='PASS'
edges=read('final03b-experiments/sample-edges.json');assert len(edges)==10 and all(v['outcome']=='PASS' for v in edges);checks['sample_edges']=10
for scope in ('final03b','final03b-post'):
    records=read(scope+'/commands.json');assert all(v['returncode']==0 for v in records);checks[scope+'_subprocesses']=dict(count=len(records),all_returned_zero=True)
stress=read('final03b-experiments/five-second-one-frame-stress.json');plan=read('stress-plan.json')
assert stress['requested_frames']==240000 and stress['budget_seconds']==plan['budget_seconds']==240
assert stress['status']!='COMPLETED' or stress['completed_frames']==240000
total=0
for window,hop in ((6000000,2000000),(48000000,12000000),(80000000,20000000),(1500000,500000),(16000000,4000000),(4000000,4000000)):
    size=(window*48000+500000000)//1000000000;j=0
    while size+j*hop*48000//1000000000<=stress['completed_frames']:j+=1
    total+=j
assert stress['states']==total
assert read('stress-rms-verification.json')['outcome']=='PASS'
checks['stress']=dict(status=stress['status'],complete=stress['completed_frames']==240000,independently_derived_prefix_states=total,passed=stress['status']=='COMPLETED')
assert read('integrity-verification.json')['passed'];checks['repository_integrity']='PASS'
log=(base/'final03b/regression-final.log').read_text();assert 'Ran 69 tests' in log and log.rstrip().endswith('OK');checks['final_regressions']=69
(base/'final-verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8');print(json.dumps(checks,indent=2))
