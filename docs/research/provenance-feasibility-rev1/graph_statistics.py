"""Reachable evidence graph counts/shallow bytes, separate from timed allocations."""
import dataclasses
import json
import pickle
import runpy
import sys
from collections import Counter
from enum import Enum
from common import BASE,activate,save
activate()
from far_contracts import AudioEvidenceSpan

def closure(roots):
    objects={};stack=list(roots)
    while stack:
        obj=stack.pop();identity=id(obj)
        if identity in objects:continue
        objects[identity]=obj
        if isinstance(obj,dict):stack.extend(obj.keys());stack.extend(obj.values())
        elif isinstance(obj,(tuple,list)):stack.extend(obj)
        elif dataclasses.is_dataclass(obj) and not isinstance(obj,type):
            stack.extend(getattr(obj,f.name) for f in dataclasses.fields(obj))
        # UUID/int/str/Enum leaves: no type/runtime/class internals counted.
    return objects

def stats(roots,inputs):
    objs=closure(roots);types=Counter(type(o).__module__+'.'+type(o).__name__ for o in objs.values())
    span_tuples=[o for o in objs.values() if type(o) is tuple and o and all(type(s) is AudioEvidenceSpan for s in o)]
    return dict(unique_reachable_objects=len(objs),shallow_reachable_bytes=sum(sys.getsizeof(o) for o in objs.values()),new_vs_input_objects=sum(i not in inputs for i in objs),new_vs_input_shallow_bytes=sum(sys.getsizeof(o) for i,o in objs.items() if i not in inputs),types=dict(types),unique_nonempty_direct_span_tuples=len(span_tuples),direct_span_reference_slots=sum(len(t) for t in span_tuples),direct_span_tuple_shallow_bytes=sum(sys.getsizeof(t) for t in span_tuples),unique_span_objects=sum(type(o) is AudioEvidenceSpan for o in objs.values()))

rows=[]
# Use the identical evidence engines without executing dag_worker's benchmark branch.
worker=(BASE/'dag_worker.py').read_text(encoding='utf-8');prefix=worker.split("if len(sys.argv)>2 and sys.argv[2]=='allocation':")[0]
for item in json.loads((BASE/'dag-corpus-index.json').read_text()):
    name=item['name'];sys.argv=[str(BASE/'dag_worker.py'),name];ns={};exec(compile(prefix,'unchanged-dag-worker-definitions','exec'),ns)
    inputs=closure((ns['case'],))
    for kind in ('flat','dag'):
        result,roots,members,owner=ns['run'](kind)
        for retention in ('last','all'):
            r=roots[-1:] if retention=='last' else roots
            m=members[-1:] if retention=='last' else members
            evidence_roots=[*r,*(v for cm in m for _,v in cm)]
            rows.append(dict(case=name,kind=kind,retention=retention,logical_versions=len(r),published_top_level_root_references=len(evidence_roots),**stats(evidence_roots,inputs)))
save('dag-graph-statistics.json',dict(scope='Published evidence graph closure only, excludes owner caches/state headers/Clock/PCM/harness. sys.getsizeof shallow bytes summed once per identity; UUID/Enum/string/int leaves exclude runtime internals. New-vs-input subtracts the identical preloaded input closure. Not peak allocation or RSS.',rows=rows))
print('Recorded',len(rows),'published evidence graph closures')
