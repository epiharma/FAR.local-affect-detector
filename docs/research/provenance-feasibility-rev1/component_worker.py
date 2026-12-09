"""Equivalent evidence-component work, never advertised as a detector replacement."""
import dataclasses
import gc
import json
import pickle
import statistics
import sys
import time
import tracemalloc
from collections import defaultdict
from uuid import UUID
import numpy as np
from common import BASE,activate,save
activate()
from far_local_affect_detector import AudioPainDetector
from far_local_affect_detector.contracts import MechanismContribution
from persistent import FlatEngine,TreeEngine,Version,key,encode_graph,decode_graph,range_covered
from layered import LayerEngine,LayerVersion,Layer
import native_array
mode,name,tag=sys.argv[1:4];case=pickle.loads((BASE/'corpus'/(name+'.pickle')).read_bytes());events=case['events']
# Trusted local corpus only. Revalidate each distinct leaf and every public
# state before either representation receives input; same cost/domain for both.
seen=set()
for event in events:
    for span in (*event['aggregate'],*(s for _,spans in event.get('contributors',()) for s in spans)):
        if id(span) not in seen:span.__post_init__();seen.add(id(span))
    if event.get('state'):event['state'].__post_init__()

def grouped(spans):
    result=defaultdict(list)
    for span in spans:result[key(span)].append(span)
    return tuple((k,tuple(v)) for k,v in sorted(result.items()))
def span_json(span):return [str(span.chunk_id.int),str(span.start_frame),str(span.stop_frame),span.channel_ids]
def canonical(v):return v.materialize() if hasattr(v,'materialize') else v
def projection(v):
    values={s.chunk_id.int:s.chunk_id for s in canonical(v)};return tuple(values[k] for k in sorted(values))
def query(v,required):
    if hasattr(v,'covers'):return v.covers(required)
    return range_covered(required,(s for s in v if s.registration==required.registration and s.chunk_id==required.chunk_id and all(c in s.channel_ids for c in required.channel_ids)))
def setup(representation):
    reg=events[0]['registration'];engine={'tree':TreeEngine,'flat':FlatEngine,'layer':LayerEngine}[representation](reg)
    start=time.perf_counter();cpu=time.process_time()
    if case.get('base'):engine.update(grouped(case['base']))
    return engine,reg,time.perf_counter()-start,time.process_time()-cpu
OWNERS=[]
def run(representation,keep=True,retain_owners=False):
    engine,reg,setup_wall,setup_cpu=setup(representation);contributors={};versions=[];cversions=[];times=[];wall=time.perf_counter();cpu=time.process_time()
    for event in events:
        t=time.perf_counter_ns()
        if event['registration']!=reg:reg=event['registration'];engine={'tree':TreeEngine,'flat':FlatEngine,'layer':LayerEngine}[representation](reg);contributors={}
        v=engine.update(event['edits']);cv=[]
        for identity,edits in event.get('contributor_edits',()):
            if identity not in contributors:contributors[identity]={'tree':TreeEngine,'flat':FlatEngine,'layer':LayerEngine}[representation](reg)
            cv.append((identity,contributors[identity].update(edits)))
        times.append(time.perf_counter_ns()-t)
        if keep:versions.append(v);cversions.append(tuple(cv))
        else:versions[:]=[v];cversions[:]=[tuple(cv)]
    result=dict(representation=representation,case=name,logical_updates=len(events),setup_wall=setup_wall,setup_cpu=setup_cpu,update_wall=time.perf_counter()-wall,update_cpu=time.process_time()-cpu,update_latency_us=dict(zip(('p50','p95','p99','max'),[float(v)/1000 for v in (*np.percentile(times,[50,95,99]),max(times))])))
    if retain_owners:OWNERS[:]=[engine,*contributors.values()]
    return result,versions,cversions

def graph_counts(versions,cversions):
    nodes=set();span_objects=set();tuples=set();version_objects=set();layers=set();bases=set();stack=list(versions)+[v for cv in cversions for _,v in cv]
    while stack:
        v=stack.pop()
        if isinstance(v,LayerVersion):
            version_objects.add(id(v));stack.append(v.layer)
            if id(v.base_values) not in bases:bases.add(id(v.base_values));stack.extend(v.base_values)
        elif isinstance(v,Layer):
            if id(v) in layers:continue
            layers.add(id(v));stack.append(v.parent);stack.extend(v.values)
        elif isinstance(v,Version):
            version_objects.add(id(v));stack.append(v.root)
        elif v is None:continue
        elif type(v) is tuple:
            if id(v) in tuples:continue
            tuples.add(id(v));span_objects.update(id(s) for s in v)
        else:
            if id(v) in nodes:continue
            nodes.add(id(v));stack.extend((v.left,v.right,v.values))
    return dict(unique_tree_nodes=len(nodes),unique_layer_nodes=len(layers),unique_collection_versions=len(version_objects),unique_leaf_tuples=len(tuples),referenced_unique_span_objects=len(span_objects))

if mode in ('bench','allocation','allocation-active'):
    representation=sys.argv[4]
    if mode in ('allocation','allocation-active'):
        keep=sys.argv[5]=='all';gc.collect();tracemalloc.start();r,versions,cversions=run(representation,keep,mode=='allocation-active');r.update(retention='all' if keep else 'last',allocation_scope='active-producer-and-published-graphs' if mode=='allocation-active' else 'published-graphs-after-producer-destruction',traced_current_peak=tracemalloc.get_traced_memory(),graph=graph_counts(versions,cversions));tracemalloc.stop();save('components/'+tag+'.json',r)
    else:
        rows=[]
        for repeat in range(3):
            gc.collect();r,versions,cversions=run(representation);r['repeat']=repeat
            # The exact complete aggregate/contribution oracle runs OUTSIDE
            # timing, and retains/checks all historical versions.
            for event,v,cv in zip(events,versions,cversions):
                assert canonical(v)==event['aggregate']
                assert {k:canonical(x) for k,x in cv}==dict(event.get('contributors',()))
            query_wall=material_wall=project_wall=contributor_wall=0.;checksum=0
            start=time.perf_counter();cpu=time.process_time()
            for event in events:
                state=event.get('state');checksum+=state.known_intensity_lower_bound if state else .5
                checksum+=event['registration'].sample_rate_hz
            r['scalar_consumer_wall']=time.perf_counter()-start;r['scalar_consumer_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for event,v in zip(events,versions):assert query(v,event['aggregate'][0])
            r['selected_query_wall']=time.perf_counter()-start;r['selected_query_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for v in versions:checksum+=sum(s.stop_frame-s.start_frame for s in canonical(v))
            r['full_materialize_and_visit_wall']=time.perf_counter()-start;r['full_materialize_and_visit_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for cv in cversions:checksum+=sum(s.stop_frame-s.start_frame for _,v in cv for s in canonical(v))
            r['all_contributors_wall']=time.perf_counter()-start;r['all_contributors_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time()
            for v in versions:checksum+=len(projection(v))
            r['projection_wall']=time.perf_counter()-start;r['projection_cpu']=time.process_time()-cpu
            start=time.perf_counter();cpu=time.process_time();encoded=[]
            for event,v in zip(events,versions):
                reg=event['registration'];encoded.append(json.dumps(dict(registration=[reg.source_id,reg.session_id,reg.epoch_id,reg.clock_id,reg.sample_rate_hz,reg.channel_ids],spans=[span_json(s) for s in canonical(v)]),separators=(',',':')))
            r['full_json_wall']=time.perf_counter()-start;r['full_json_cpu']=time.process_time()-cpu;r['full_json_bytes']=sum(len(s.encode()) for s in encoded);del encoded
            if representation=='tree':
                start=time.perf_counter();cpu=time.process_time();blob=json.dumps(encode_graph(versions),separators=(',',':')).encode();r['graph_checkpoint_wall']=time.perf_counter()-start;r['graph_checkpoint_cpu']=time.process_time()-cpu;r['graph_checkpoint_bytes']=len(blob)
                start=time.perf_counter();restored=decode_graph(json.loads(blob));r['graph_restore_wall']=time.perf_counter()-start;assert [x.materialize() for x in restored]==[canonical(v) for v in versions]
            # Existing public fields still demand full materialization and all
            # original constructors/coverage checks. This is measured separately.
            if case['kind']=='actual-detector':
                start=time.perf_counter();cpu=time.process_time();record_cache={}
                for event,v,cv in zip(events,versions,cversions):
                    state=event['state'];lookup=dict(cv);mechanisms=[]
                    for m in state.mechanisms:
                        identity=(m.mechanism.value,m.channel_id);old=record_cache.get(identity)
                        if old is not None and old[0] is m:converted=old[1]
                        else:converted=dataclasses.replace(m,source_evidence=canonical(lookup[identity]));record_cache[identity]=(m,converted)
                        mechanisms.append(converted)
                    aggregate=canonical(v)
                    rebuilt=dataclasses.replace(state,source_evidence=aggregate,chunk_ids=projection(aggregate),mechanisms=tuple(mechanisms));assert rebuilt==state
                r['validated_public_adapter_wall']=time.perf_counter()-start;r['validated_public_adapter_cpu']=time.process_time()-cpu
            r.update(checksum=checksum,exact_equivalence=True,graph=graph_counts(versions,cversions),published_aggregate_references=sum(len(e['aggregate']) for e in events),published_contributor_references=sum(sum(len(s) for _,s in e.get('contributors',())) for e in events))
            rows.append(r);save('components/'+tag+'.json',rows)
elif mode=='native':
    source=[tuple(spans for _,spans in e.get('contributors',()) if spans)+(e['aggregate'],) for e in events]
    # All semantics are identical; input aggregate is intentionally included to
    # exercise containment/reuse as observed in the production union pattern.
    rows=[]
    for repeat in range(3):
        for kind in (('python','numpy') if repeat%2==0 else ('numpy','python')):
            start=time.perf_counter();cpu=time.process_time();results=[(AudioPainDetector._union(*g) if kind=='python' else native_array.union(*g)) for g in source];wall=time.perf_counter()-start;cpu=time.process_time()-cpu
            assert results==[e['aggregate'] for e in events]
            rows.append(dict(kind=kind,repeat=repeat,wall=wall,cpu=cpu,updates=len(events),exact_equivalence=True))
    # Packing, native numeric kernel and object/public-span conversion are
    # reported independently; their attributions are not detector speedups.
    pack_wall=kernel_wall=material_wall=0.;fallback=0;workspace=0
    for g in source:
        start=time.perf_counter();bundle=native_array.pack(g);pack_wall+=time.perf_counter()-start
        if bundle is None:fallback+=1;continue
        start=time.perf_counter();output,nbytes=native_array.kernel(bundle[0]);kernel_wall+=time.perf_counter()-start
        if output is None:fallback+=1;continue
        workspace=max(workspace,nbytes);start=time.perf_counter();native_array.materialize(output,bundle);material_wall+=time.perf_counter()-start
    save('components/'+tag+'.json',dict(trials=rows,packing_wall=pack_wall,native_array_kernel_wall=kernel_wall,python_materialization_wall=material_wall,conservative_array_nbytes_peak=workspace,fallbacks=fallback))
elif mode=='paired-update':
    rows=[]
    for repeat in range(3):
        reps=('flat','tree','layer') if len(sys.argv)>4 and sys.argv[4]=='include-layer' else ('flat','tree')
        for representation in (reps if repeat%2==0 else tuple(reversed(reps))):
            gc.collect();r,versions,cversions=run(representation);r['repeat']=repeat
            assert all(canonical(v)==e['aggregate'] for e,v in zip(events,versions));r['exact_equivalence']=True;rows.append(r)
    save('components/'+tag+'.json',rows)
else:raise ValueError(mode)
