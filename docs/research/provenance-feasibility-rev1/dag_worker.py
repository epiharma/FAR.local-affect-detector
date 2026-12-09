"""Dependency-DAG versus actual flat-union pipeline, equivalent traced inputs."""
import dataclasses
import gc
import json
import pickle
import sys
import time
import tracemalloc
import numpy as np
from common import BASE,activate,save
activate()
from far_local_affect_detector import AudioPainDetector
from dependency_dag import Engine,Aggregate,Leaf,encode,decode
from persistent import Version
name=sys.argv[1];case=pickle.loads((BASE/'dag-corpus'/(name+'.pickle')).read_bytes());events=case['events']
for event in events:event['state'].__post_init__()

class Flat:
    def __init__(self,reg,lineages):self.reg=reg;self.history=dict(lineages)
    def update(self,event):
        reg=event['registration']
        if reg!=self.reg:self.reg=reg;self.history={}
        actual=dict(event['lineages']);mechanism,channel=event['trigger_identity']
        for c,spans in event['lineages']:
            if not spans:self.history.pop(c,None)
        if mechanism=='exposure' and actual[channel]:self.history[channel]=AudioPainDetector._union(self.history.get(channel,()),event['current_evidence'])
        roots=[];members=[];lookup={}
        for m in event['state'].mechanisms:
            spans=self.history[m.channel_id] if m.source_evidence and m.mechanism.value=='exposure' and m.source_evidence is actual[m.channel_id] else m.source_evidence
            identity=(m.mechanism.value,m.channel_id);members.append((identity,spans));lookup[identity]=spans
            if m.status.value=='valid':roots.append(spans)
        trigger_member=next(m for m in event['state'].mechanisms if (m.mechanism.value,m.channel_id)==event['trigger_identity'])
        if trigger_member.source_evidence is event['trigger']:trigger=lookup[event['trigger_identity']]
        elif mechanism=='exposure' and actual[channel]:trigger=self.history[channel]
        else:trigger=event['trigger']
        return AudioPainDetector._union(trigger,*roots),tuple(members)

def material(v):return v.materialize() if hasattr(v,'materialize') else v
def run(kind,cycles=1,keep=True):
    owners=[];setup_wall=setup_cpu=update_wall=update_cpu=0.;times=[];versions=[];members=[]
    for cycle in range(cycles):
        start=time.perf_counter();cpu=time.process_time();engine=(Engine if kind=='dag' else Flat)(events[0]['registration'],case['base_lineages']);setup_wall+=time.perf_counter()-start;setup_cpu+=time.process_time()-cpu
        versions=[];members=[];start=time.perf_counter();cpu=time.process_time()
        for event in events:
            t=time.perf_counter_ns();root,cm=engine.update(event);times.append(time.perf_counter_ns()-t)
            if keep:versions.append(root);members.append(cm)
            else:versions[:]=[root];members[:]=[cm]
        update_wall+=time.perf_counter()-start;update_cpu+=time.process_time()-cpu
    result=dict(kind=kind,case=name,trace_replays=cycles,updates=len(events)*cycles,versions_in_last_replay=len(versions),setup_wall=setup_wall,setup_cpu=setup_cpu,update_wall=update_wall,update_cpu=update_cpu,latency_us=dict(zip(('p50','p95','p99','max'),[float(v)/1000 for v in (*np.percentile(times,[50,95,99]),max(times))])))
    return result,versions,members,engine

if len(sys.argv)>2 and sys.argv[2]=='allocation':
    kind,retention=sys.argv[3:5];gc.collect();tracemalloc.start();r,roots,members,owner=run(kind,keep=retention=='all');r.update(retention=retention,traced_current_peak=tracemalloc.get_traced_memory(),allocation_scope='active-producer-and-published-graphs');tracemalloc.stop();save('dag-results/'+name+'-'+kind+'-'+retention+'-allocation.json',r)
else:
    rows=[]
    for repeat in range(3):
        for kind in (('flat','dag') if repeat%2==0 else ('dag','flat')):
            gc.collect();r,roots,members,owner=run(kind,10);r['repeat']=repeat
            for event,root,cm in zip(events,roots,members):
                assert material(root)==event['aggregate']
                assert {k:material(v) for k,v in cm}==dict(event['contributors'])
                assert all(root.covers(s) for _,v in cm for s in material(v)) if kind=='dag' else True
            start=time.perf_counter();cpu=time.process_time();checksum=0.
            for event in events:checksum+=event['state'].known_intensity_lower_bound+event['state'].context.frontier_frame
            r['scalar_read_wall']=time.perf_counter()-start;r['scalar_read_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for event,root in zip(events,roots):
                if kind=='dag':assert root.covers(event['aggregate'][0])
                else:
                    from persistent import range_covered
                    required=event['aggregate'][0];assert range_covered(required,(s for s in root if s.chunk_id==required.chunk_id and s.channel_ids==required.channel_ids))
            r['selected_query_wall']=time.perf_counter()-start;r['selected_query_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for root in roots:checksum+=sum(s.stop_frame-s.start_frame for s in material(root))
            r['full_materialize_and_visit_wall']=time.perf_counter()-start;r['full_materialize_and_visit_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for cm in members:checksum+=sum(s.stop_frame-s.start_frame for _,root in cm for s in material(root))
            r['contributors_visit_wall']=time.perf_counter()-start;r['contributors_visit_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time();record_cache={}
            for event,root,cm in zip(events,roots,members):
                state=event['state'];lookup=dict(cm);converted=[]
                for m in state.mechanisms:
                    identity=(m.mechanism.value,m.channel_id);old=record_cache.get(identity)
                    if old and old[0] is m:value=old[1]
                    else:value=dataclasses.replace(m,source_evidence=material(lookup[identity]));record_cache[identity]=(m,value)
                    converted.append(value)
                evidence=material(root);ids={s.chunk_id.int:s.chunk_id for s in evidence};state2=dataclasses.replace(state,source_evidence=evidence,chunk_ids=tuple(ids[k] for k in sorted(ids)),mechanisms=tuple(converted));assert state2==state
            r['public_adapter_wall']=time.perf_counter()-start;r['public_adapter_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time();total=0
            for event,root in zip(events,roots):
                reg=event['registration'];blob=json.dumps(dict(registration=[reg.source_id,reg.session_id,reg.epoch_id,reg.clock_id,reg.sample_rate_hz,reg.channel_ids],spans=[[str(s.chunk_id.int),str(s.start_frame),str(s.stop_frame),s.channel_ids] for s in material(root)]),separators=(',',':'));total+=len(blob.encode())
            r['full_evidence_json_wall']=time.perf_counter()-start;r['full_evidence_json_cpu']=time.process_time()-cpu;r['full_evidence_json_bytes']=total
            if kind=='dag':
                start=time.perf_counter();blob=json.dumps(encode(roots),separators=(',',':')).encode();r['checkpoint_wall']=time.perf_counter()-start;r['checkpoint_bytes']=len(blob)
                start=time.perf_counter();restored=decode(json.loads(blob));r['restore_wall']=time.perf_counter()-start;assert [material(v) for v in restored]==[material(v) for v in roots]
            r.update(checksum=checksum,exact_aggregate_and_contributor_order=True,aggregate_positions=sum(len(e['aggregate']) for e in events),contributor_positions=sum(sum(len(x) for _,x in e['contributors']) for e in events));rows.append(r);save('dag-results/'+name+'-bench.json',rows)
