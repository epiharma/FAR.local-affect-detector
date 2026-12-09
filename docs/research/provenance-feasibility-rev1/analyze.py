"""Derive research tables from raw records; no predicted native speedups as measurements."""
import json
import math
import statistics as st
from collections import defaultdict
from common import BASE,ROOT,save,activate
activate()
def read(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def trials(paths):return [r for p in paths for r in json.loads(p.read_text())]
def summary(rows,wall='wall_seconds',cpu='cpu_seconds'):
    return dict(n=len(rows),wall_min=min(r[wall] for r in rows),wall_median=st.median(r[wall] for r in rows),wall_max=max(r[wall] for r in rows),cpu_min=min(r[cpu] for r in rows),cpu_median=st.median(r[cpu] for r in rows),cpu_max=max(r[cpu] for r in rows))
fresh={};conditions=[];environment=[]
for candidate in ('production','a'):
    fresh[candidate]={}
    for ch in (1,2,4):
        rows=trials((BASE/'runs').glob(f'{candidate}-{ch}ch-fresh-*/bench.json'))
        if rows:
            assert len(rows)==3;fresh[candidate][ch]=summary(rows);fresh[candidate][ch].update(states=rows[0]['states'],references=rows[0]['span_references'])
    rows=[json.loads(p.read_text()) for p in (BASE/'runs').glob(candidate+'-fragmented-*/fragmented.json')]
    fresh[candidate]['fragmented']=summary(rows)
for ch in (1,4):
    for condition in ('cold','long-lived','gc-off'):
        rows=read(f'runs/production-{ch}ch-{condition}/bench.json');conditions.append(dict(channels=ch,condition=condition,summary=summary(rows),gc_collections=[sum(b['collections']-a['collections'] for a,b in zip(r['gc_before'],r['gc_after'])) for r in rows]))
for p in (BASE/'runs').glob('*/bench.json'):
    for r in json.loads(p.read_text()):
        b,a=r['telemetry_before'],r['telemetry_after'];row=dict(tag=p.parent.name,candidate=r['candidate'],channels=r['channels'],condition=r['condition'],repeat=r['repeat'],wall=r['wall_seconds'],cpu=r['cpu_seconds'],cpu_wall_ratio=r['cpu_seconds']/r['wall_seconds'],affinity_mask=b.get('affinity_mask'))
        if 'system_times_100ns' in a and 'system_times_100ns' in b:
            delta={k:a['system_times_100ns'][k]-b['system_times_100ns'][k] for k in ('idle','kernel','user')};total=delta['kernel']+delta['user'];row['machine_busy_fraction']=(total-delta['idle'])/total if total else None
        row['reported_mhz_before']=[x['current_mhz'] for x in b.get('reported_processor_power',[])];row['reported_mhz_after']=[x['current_mhz'] for x in a.get('reported_processor_power',[])];environment.append(row)

def category(entry):
    name=entry['name'];path=entry['file'].replace('\\','/').lower()
    if '__hash__' in name or '__eq__' in name or '__ne__' in name:return 'Hashing and equality'
    if '_validate_coverage' in name:return 'Contributor coverage'
    if '_span_key' in name:return 'Scalar evidence keys'
    if '/far_local_affect_detector/contracts.py' in path or '/far_contracts/sensory.py' in path:
        return 'Public contract validation'
    if path=='<string>' and '__init__' in name:return 'Immutable record construction'
    if '/far_clock/' in path or '._now' in name:return 'Clock reads'
    if '/uuid.py' in path or 'urandom' in name:return 'UUID generation/support'
    if '._spans' in name or '._index_source' in name:return 'Window provenance extraction/index'
    if '._union' in name:return 'Canonical union'
    if '._trim' in name:return 'Metadata retirement'
    if '._due' in name or '._drain' in name:return 'Scheduling'
    if '._check_limits' in name or '._resource' in name or '_Output.' in name:return 'Resource accounting'
    if '._snapshot' in name:return 'Snapshot orchestration (inline projection/roster/bounds)'
    if 'math.' in name:return 'Numeric math builtins (DSP/LPB)'
    if '_thread.lock' in name:return 'Clock/synchronization primitives'
    if '/_spectral.py' in path or '/numpy/' in path or 'numpy.' in name:return 'DSP/NumPy'
    if '._evaluate' in name:return 'Mechanism evaluation self (DSP/exposure arithmetic)'
    if '/far_local_affect_detector/detector.py' in path:return 'Input/ingest/lifecycle scaffolding'
    if path=='~':return 'Shared builtins/container operations'
    return 'Other support'
profiles=[]
for ch in (1,4):
    raw=read(f'runs/production-{ch}ch-process-profile/profile.json');totals=defaultdict(float);calls=defaultdict(int)
    for e in raw['entries']:k=category(e);totals[k]+=e['self'];calls[k]+=e['calls']
    assert math.isclose(sum(totals.values()),raw['total_self'],abs_tol=1e-9)
    narrow={'Canonical union','Window provenance extraction/index','Contributor coverage','Scalar evidence keys'}
    broad=narrow|{'Public contract validation','Immutable record construction','Hashing and equality','Snapshot orchestration (inline projection/roster/bounds)','Shared builtins/container operations','Metadata retirement'}
    pn=sum(totals[k] for k in narrow)/raw['total_self'];pb=sum(totals[k] for k in broad)/raw['total_self']
    profiles.append(dict(channels=ch,timer=raw['timer'],total_profiled_cpu=raw['total_self'],categories=[dict(category=k,self_seconds=v,share=v/raw['total_self'],calls=calls[k]) for k,v in sorted(totals.items(),key=lambda x:x[1],reverse=True)],selected_call_edges=sorted(raw['edges'],key=lambda x:x['cumulative'],reverse=True)[:30],amdahl=dict(narrow_python_self_fraction=pn,narrow_zero_cost_ceiling=1/(1-pn),broad_optimistic_fraction=pb,broad_zero_cost_ceiling=1/(1-pb)),note='Narrow excludes shared callee work; broad assumes even required object/container work free. Both are instrumented-CPU conditional bounds, not native predictions. Inherited enum method labels normalized by source/category.'))

components=[]
for item in read('corpus-index.json'):
    name=item['name'];row=dict(case=name,definition=item,representations={})
    for rep in ('flat','tree','layer'):
        rows=read(f'components/{name}-bench-{rep}.json');assert len(rows)==3 and all(r['exact_equivalence'] for r in rows)
        row['representations'][rep]={k:st.median(r[k] for r in rows) for k in rows[0] if k.endswith(('_wall','_cpu','_bytes'))}
        row['representations'][rep]['graph']=rows[0]['graph']
    components.append(row)
dags=[]
for item in read('dag-corpus-index.json'):
    name=item['name'];rows=read(f'dag-results/{name}-bench.json');assert len(rows)==6 and all(r['exact_aggregate_and_contributor_order'] for r in rows);row=dict(case=name,definition=item,representations={})
    for rep in ('flat','dag'):
        group=[r for r in rows if r['kind']==rep];row['representations'][rep]={k:st.median(r[k] for r in group) for k in group[0] if k.endswith(('_wall','_cpu','_bytes'))};row['representations'][rep]['update_per_trace']=st.median(r['update_wall']/r['trace_replays'] for r in group);row['representations'][rep]['cpu_per_trace']=st.median(r['update_cpu']/r['trace_replays'] for r in group);row['representations'][rep]['trials']=3
    case=__import__('pickle').loads((BASE/'dag-corpus'/(name+'.pickle')).read_bytes());events=case['events']
    row['history_excluded_snapshots']=sum(bool(dict(e['lineages']).get('ch0')) and not any(m.mechanism.value=='exposure' and m.channel_id=='ch0' and m.status.value=='valid' for m in e['state'].mechanisms) and e['trigger_identity']!=('exposure','ch0') for e in events)
    dags.append(row)

baseeq=read('runs/production-equivalence/equivalence-current.json');aeq=read('runs/a-equivalence/equivalence-current.json');assert baseeq==aeq
gold=json.loads((ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1/baseline/equivalence-before.json').read_text());assert baseeq==gold
assert sum(v['states'] for v in baseeq)==3573
save('research-summary.json',dict(fresh=fresh,conditions=conditions,environment=environment,profiles=profiles,components=components,dependency_dags=dags,native_custom=read('native-build.json'),native_exact=read('native-exact.json'),capacity=[read('capacity-production.json'),read('capacity-a.json')],equivalence=dict(exact=True,fixtures=len(baseeq),states=sum(v['states'] for v in baseeq)),production_source_unchanged_vs_prior_optimization=all(__import__('hashlib').sha256((ROOT/p).read_bytes()).hexdigest()==sha for p,sha in json.loads((ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1/final-source.json').read_text()).items())))
print('Summary derived; production/A exact 3573-state comparison PASS; all component oracles PASS')
