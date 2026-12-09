"""Inline source components and positive-history call-site attribution."""
import dataclasses
import json
import pickle
import runpy
import sys
import time
from unittest.mock import patch
import numpy as np
from common import BASE,ROOT,activate,save
activate()
from far_local_affect_detector import AudioPainDetector
from far_local_affect_detector.contracts import MechanismId
from far_contracts import AudioEvidenceSpan
a=runpy.run_path(str(ROOT/'FAR.local-affect-detector/docs/audit/audit_harness.py'))
if sys.argv[1]=='sites':
    d,r,s,c=a['setup']();original=AudioPainDetector._union;records={}
    for frame in range(0,144000,480):d.process(a['chunk'](r,s,frame,np.full(480,.8)))
    def observe(*groups):
        caller=sys._getframe(1);site=caller.f_code.co_name
        if site=='_evaluate':site+=':'+caller.f_locals['m'].value
        row=records.setdefault(site,dict(calls=0,input_span_positions=0,output_span_positions=0,cpu_ns=0,wall_ns=0));row['calls']+=1;row['input_span_positions']+=sum(len(g) for g in groups)
        wall=time.perf_counter_ns();cpu=time.process_time_ns();out=original(*groups);row['cpu_ns']+=time.process_time_ns()-cpu;row['wall_ns']+=time.perf_counter_ns()-wall;row['output_span_positions']+=len(out);return out
    states=0
    with patch.object(AudioPainDetector,'_union',staticmethod(observe)):
        for frame in range(144000,146400,480):states+=len(d.process(a['chunk'](r,s,frame,np.full(480,.8))).states)
    save('positive-union-sites.json',dict(preload_seconds=3,measured_seconds=.05,states=states,sites=records,interpretation='inclusive per-union call-site times, not disjoint categories; positions are inputs/outputs, not inferred total visits'));d.close()
else:
    case=pickle.loads((BASE/'corpus/actual-positive-history.pickle').read_bytes());state=case['events'][-1]['state'];evidence=state.source_evidence;flat_list=list(evidence);values={(m.mechanism,m.channel_id):m for m in state.mechanisms};channels=state.context.registration.channel_ids
    def projection():
        ids={s.chunk_id.int:s.chunk_id for s in evidence};return tuple(ids[k] for k in sorted(ids))
    def duplicate_check():return {(s.chunk_id.int,s.start_frame,s.stop_frame,s.channel_ids) for s in evidence}
    def roster():return tuple(values[m,c] for c in channels for m in MechanismId)
    def tuple_copy():return tuple(flat_list)
    def public_state():return dataclasses.replace(state)
    def leaf():
        s=evidence[0];return AudioEvidenceSpan(s.chunk_id,s.registration,s.start_frame,s.stop_frame,s.channel_ids)
    rows=[]
    for name,fn,repeats in (('chunk_projection',projection,1000),('duplicate_keys',duplicate_check,1000),('roster_only',roster,1000),('flat_tuple_copy_only',tuple_copy,1000),('fully_validated_state',public_state,100),('fully_validated_leaf',leaf,1000)):
        for repeat in range(3):
            start=time.perf_counter();cpu=time.process_time()
            for _ in range(repeats):value=fn()
            rows.append(dict(operation=name,repeat=repeat,calls=repeats,spans=len(evidence),mechanisms=len(state.mechanisms),wall=time.perf_counter()-start,cpu=time.process_time()-cpu))
    save('inline-component-probes.json',dict(rows=rows,interpretation='isolated source-derived operations; overlap the full constructor and must not be added as disjoint whole-detector costs'))
