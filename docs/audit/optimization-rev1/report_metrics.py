"""Derive report numbers from raw experiments; no performance estimates."""
import json
import statistics as st
from pathlib import Path
base=Path(__file__).resolve().parent
def read(path):return json.loads((base/path).read_text(encoding='utf-8'))
def timings(rows,channels):
    v=[x for x in rows if x['channels']==channels]
    return dict(repeats=len(v),wall_min=min(x['wall_seconds'] for x in v),wall_median=st.median(x['wall_seconds'] for x in v),wall_max=max(x['wall_seconds'] for x in v),cpu_median=st.median(x['cpu_seconds'] for x in v),rtf=1/st.median(x['wall_seconds'] for x in v),latency_medians={k:st.median(x['process_ms_percentiles'][k] for x in v) for k in v[0]['process_ms_percentiles']},states=v[0]['states'],references=v[0]['span_references'])
phases={label:{ch:timings(read(label+'/corrected-performance.json'),ch) for ch in (1,4)} for label in ('baseline','opt01','opt02','opt04','opt05','opt03b')}
previous=phases['baseline']
for label,r in phases.items():
    for ch in (1,4):
        r[ch]['incremental_speedup']=previous[ch]['wall_median']/r[ch]['wall_median'];r[ch]['cumulative_speedup']=phases['baseline'][ch]['wall_median']/r[ch]['wall_median']
    previous=r
primary={ch:timings(read('final03b-experiments/primary.json'),ch) for ch in (1,2,4)}
paired={}
for label in ('baseline','final'):
    rows=[json.loads(p.read_text()) for p in (base/'final03b-paired').glob(label+'-*.json')]
    paired[label]={ch:timings(rows,ch) for ch in (1,4)}
paired['speedup']={ch:paired['baseline'][ch]['wall_median']/paired['final'][ch]['wall_median'] for ch in (1,4)}
profiles=[]
for phase in ('baseline','opt01','opt02','opt04','opt05','opt03b'):
    for r in read(phase+'/profiles.json'):
        profiles.append(dict(phase=phase,channels=r['channels'],total_self=r['total_self'],top_self=[dict(**v,percent=100*v['self']/r['total_self']) for v in r['functions'][:15]],selected=[v for v in r['functions'] if v['name'] in ('_spans','_union','_due','_drain','_validate_state','_validate_coverage','__eq__','__hash__','__post_init__','_trim','_snapshot')]))
result=dict(phases=phases,primary=primary,paired=paired,profiles=profiles,long_exposure=read('final03b/long-exposure.json'),stress=read('final03b-experiments/five-second-one-frame-stress.json'),delivery=read('final03b-experiments/delivery-latency.json'),random_equivalence=read('final03b-random/result.json'),sustained=read('final03b-experiments/sustained.json'))
(base/'performance-summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
for key in ('phases','primary','paired','long_exposure','stress','delivery','random_equivalence'):print(key,json.dumps(result[key],indent=2))
