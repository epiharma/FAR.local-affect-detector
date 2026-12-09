"""RESEARCH: existing NumPy native kernels, exact uint64 fast path + fallback."""
import numpy as np
from common import activate
activate()
from far_contracts import AudioEvidenceSpan
from far_local_affect_detector import AudioPainDetector
MAX=(1<<64)-1

def pack(groups):
    spans=tuple(s for g in groups for s in g)
    if not spans:return None
    reg=spans[0].registration
    if any(type(s) is not AudioEvidenceSpan or s.registration!=reg for s in spans):raise ValueError('foreign registration')
    if any(s.start_frame<0 or s.stop_frame>MAX for s in spans):return None
    keys=sorted({(s.channel_ids,s.chunk_id.int) for s in spans});index={k:i for i,k in enumerate(keys)};data=np.empty((len(spans),3),dtype=np.uint64);meta={};reuse={}
    for i,s in enumerate(spans):
        group=index[s.channel_ids,s.chunk_id.int];data[i]=(group,s.start_frame,s.stop_frame);meta[group]=s;reuse[group,s.start_frame,s.stop_frame]=s
    return data,meta,reuse,reg

def kernel(data):
    if not len(data):return data.copy(),0
    order=np.lexsort((data[:,2],data[:,1],data[:,0]));ordered=data[order];g,a,b=ordered.T
    unique,first,counts=np.unique(g,return_index=True,return_counts=True);width=int(counts.max());cells=len(unique)*width
    if cells>max(16*len(data),64) or cells>4000000:return None,0
    rows=np.repeat(np.arange(len(unique)),counts);cols=np.arange(len(data))-np.repeat(first,counts)
    starts=np.full((len(unique),width),MAX,dtype=np.uint64);stops=np.zeros_like(starts);valid=np.zeros(starts.shape,dtype=bool)
    starts[rows,cols]=a;stops[rows,cols]=b;valid[rows,cols]=True;maximum=np.maximum.accumulate(stops,axis=1)
    boundaries=valid.copy();boundaries[:,1:] &= starts[:,1:]>maximum[:,:-1]
    begin=np.flatnonzero(boundaries.ravel());end=np.r_[begin[1:]-1,cells-1]
    output=np.column_stack((unique[begin//width],starts.ravel()[begin],maximum.ravel()[end]))
    return output,sum(x.nbytes for x in (data,order,ordered,unique,first,counts,rows,cols,starts,stops,valid,maximum,boundaries,begin,end,output))

def materialize(output,bundle):
    _,meta,reuse,reg=bundle;out=[]
    for group,a,b in output:
        group,a,b=int(group),int(a),int(b);s=meta[group]
        out.append(reuse.get((group,a,b)) or AudioEvidenceSpan(s.chunk_id,reg,a,b,s.channel_ids))
    return tuple(out)

def union(*groups):
    bundle=pack(groups)
    if bundle is None:return AudioPainDetector._union(*groups)
    output,_=kernel(bundle[0])
    if output is None:return AudioPainDetector._union(*groups)
    return materialize(output,bundle)
