"""RESEARCH ONLY: immutable bounded overlay DAG with exact checkpoints.

Cheap batches of group edits trade indexed queries for deferred enumeration.
Compaction creates a NEW exact base every 64 nonempty updates. No prior version
is mutated, and no evidence is lost. This is not a public delta-delivery API.
"""
from bisect import bisect_left
from dataclasses import dataclass
from persistent import check_group,key,range_covered
from far_contracts import AudioRegistration,AudioEvidenceSpan

@dataclass(frozen=True,slots=True)
class Layer:
    parent:object
    keys:tuple
    values:tuple
    depth:int

@dataclass(frozen=True,slots=True)
class LayerVersion:
    registration:AudioRegistration
    base_keys:tuple=()
    base_values:tuple=()
    layer:Layer|None=None
    single_channel:bool=True
    def __post_init__(self):
        if type(self.registration) is not AudioRegistration:raise ValueError('registration')
    def lookup(self,k):
        layer=self.layer
        while layer:
            i=bisect_left(layer.keys,k)
            if i<len(layer.keys) and layer.keys[i]==k:return layer.values[i]
            layer=layer.parent
        i=bisect_left(self.base_keys,k)
        return self.base_values[i] if i<len(self.base_keys) and self.base_keys[i]==k else ()
    def mapping(self):
        values=dict(zip(self.base_keys,self.base_values));layers=[];layer=self.layer
        while layer:layers.append(layer);layer=layer.parent
        for layer in reversed(layers):
            for k,v in zip(layer.keys,layer.values):
                if v:values[k]=v
                else:values.pop(k,None)
        return values
    def apply(self,edits):
        edits=tuple(edits)
        if not edits:return self
        keys=[];values=[];single=self.single_channel
        for k,v in edits:
            v=tuple(v);check_group(self.registration,k,v)
            keys.append(k);values.append(v);single=single and len(k[0])==1
        if len(set(keys))!=len(keys):raise ValueError('duplicate edit')
        pairs=sorted(zip(keys,values));keys=tuple(k for k,_ in pairs);values=tuple(v for _,v in pairs)
        if self.layer and self.layer.depth>=64:
            mapping=self.mapping()
            for k,v in pairs:
                if v:mapping[k]=v
                else:mapping.pop(k,None)
            ordered=sorted(mapping.items());return LayerVersion(self.registration,tuple(k for k,_ in ordered),tuple(v for _,v in ordered),None,single)
        return LayerVersion(self.registration,self.base_keys,self.base_values,Layer(self.layer,keys,values,1+(self.layer.depth if self.layer else 0)),single)
    def __iter__(self):
        mapping=self.mapping()
        for k in sorted(mapping):yield from mapping[k]
    def materialize(self):return tuple(self)
    def covers(self,required):
        if type(required) is not AudioEvidenceSpan or required.registration!=self.registration:return False
        if self.single_channel:
            if len(required.channel_ids)!=1:return False
            spans=self.lookup(key(required))
        else:spans=tuple(s for s in self if s.chunk_id==required.chunk_id and all(c in s.channel_ids for c in required.channel_ids))
        return range_covered(required,spans)

class LayerEngine:
    def __init__(self,reg):self.version=LayerVersion(reg)
    def update(self,edits):self.version=self.version.apply(edits);return self.version
