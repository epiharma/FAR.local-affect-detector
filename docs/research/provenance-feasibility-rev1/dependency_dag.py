"""RESEARCH ONLY: exact dependency-root publication, no flat aggregate yet.

Window leaves preserve the ORIGINAL contributor sequence. Exposure uses an
ordered persistent index only while actual lineage exists. Aggregate children
are the trigger plus exactly the valid contributors. Expiry excludes a root;
it does not delete history from an aggregate map and reconstruct it later.
"""
from dataclasses import dataclass
from common import activate
activate()
from far_contracts import AudioEvidenceSpan,AudioRegistration
from far_local_affect_detector import AudioPainDetector
from persistent import Version,range_covered

@dataclass(frozen=True,slots=True)
class Leaf:
    registration:AudioRegistration
    spans:tuple
    def __post_init__(self):
        if type(self.registration) is not AudioRegistration or type(self.spans) is not tuple:raise ValueError('leaf shape')
        keys=[]
        for s in self.spans:
            if type(s) is not AudioEvidenceSpan or (s.registration is not self.registration and s.registration!=self.registration):raise ValueError('foreign leaf')
            keys.append((s.chunk_id.int,s.start_frame,s.stop_frame,s.channel_ids))
        if len(set(keys))!=len(keys):raise ValueError('duplicate leaf')
    def materialize(self):return self.spans
    def covers(self,required):
        if required.registration!=self.registration:return False
        return range_covered(required,(s for s in self.spans if s.chunk_id==required.chunk_id and all(c in s.channel_ids for c in required.channel_ids)))

@dataclass(frozen=True,slots=True)
class Aggregate:
    registration:AudioRegistration
    children:tuple
    def __post_init__(self):
        if type(self.registration) is not AudioRegistration or type(self.children) is not tuple or not self.children:raise ValueError('aggregate shape')
        if any(type(c) not in (Leaf,Version) or c.registration!=self.registration for c in self.children):raise ValueError('foreign dependency')
    def materialize(self):return AudioPainDetector._union(*(c.materialize() for c in self.children))
    def covers(self,required):
        if required.registration!=self.registration:return False
        if any(c.covers(required) for c in self.children):return True
        return range_covered(required,(s for s in self.materialize() if s.chunk_id==required.chunk_id and all(c in s.channel_ids for c in required.channel_ids)))

class Engine:
    def __init__(self,reg,lineages=()):
        self.reg=reg;self.history={c:Version.from_spans(reg,spans) for c,spans in lineages if spans};self.leaves={}
    def update(self,event):
        reg=event['registration']
        if reg!=self.reg:self.reg=reg;self.history={};self.leaves={}
        actual_lineages=dict(event['lineages'])
        for c,spans in event['lineages']:
            if not spans:self.history.pop(c,None)
        mechanism,channel=event['trigger_identity']
        if mechanism=='exposure' and actual_lineages[channel]:
            root=self.history.get(channel,Version(reg))
            for span in event['current_evidence']:root=root.add(span)
            self.history[channel]=root
        roots=[];lookup={};contributor_roots=[]
        for m in event['state'].mechanisms:
            identity=(m.mechanism.value,m.channel_id)
            if m.source_evidence and m.mechanism.value=='exposure' and m.source_evidence is actual_lineages[m.channel_id]:
                root=self.history[m.channel_id]
            else:
                cached=self.leaves.get(identity)
                if cached and cached[0] is m:root=cached[1]
                else:root=Leaf(reg,m.source_evidence);self.leaves[identity]=(m,root)
            contributor_roots.append((identity,root));lookup[identity]=root
            if m.status.value=='valid':roots.append(root)
        trigger_member=next(m for m in event['state'].mechanisms if (m.mechanism.value,m.channel_id)==event['trigger_identity'])
        if trigger_member.source_evidence is event['trigger']:trigger=lookup[event['trigger_identity']]
        elif mechanism=='exposure' and actual_lineages[channel]:trigger=self.history[channel]
        else:trigger=Leaf(reg,event['trigger'])
        children=[];seen=set()
        for root in (trigger,*roots):
            if id(root) not in seen:seen.add(id(root));children.append(root)
        return Aggregate(reg,tuple(children)),tuple(contributor_roots)

def encode(roots):
    """Standalone multi-root graph checkpoint, preserves leaf order exactly."""
    regs=[];ri={};nodes=[];seen={}
    def regid(reg):
        if reg not in ri:ri[reg]=len(regs);regs.append([reg.source_id,reg.session_id,reg.epoch_id,reg.clock_id,reg.sample_rate_hz,list(reg.channel_ids)])
        return ri[reg]
    def visit(root):
        if id(root) in seen:return seen[id(root)]
        reg=regid(root.registration)
        if type(root) is Aggregate:row=['union',reg,[visit(c) for c in root.children]]
        else:
            # Full exposure materialization is paid here; cross-version AVL
            # sharing is not claimed for this simple DAG codec.
            row=['leaf',reg,[[str(s.chunk_id.int),str(s.start_frame),str(s.stop_frame),list(s.channel_ids)] for s in root.materialize()]]
        index=len(nodes);seen[id(root)]=index;nodes.append(row);return index
    result=[visit(root) for root in roots]
    return dict(schema='research-dependency-dag-1',registrations=regs,nodes=nodes,roots=result)

def decode(data):
    from uuid import UUID
    if data['schema']!='research-dependency-dag-1' or len(data['nodes'])>1000000:raise ValueError('schema/capacity')
    regs=[AudioRegistration(*r[:5],tuple(r[5])) for r in data['registrations']];nodes=[]
    def number(x):
        if type(x) is not str or len(x)>128 or not x.isdecimal():raise ValueError('decimal')
        return int(x)
    for row in data['nodes']:
        kind,ri,values=row
        if type(ri) is not int or not 0<=ri<len(regs):raise ValueError('registration')
        reg=regs[ri]
        if kind=='leaf':value=Leaf(reg,tuple(AudioEvidenceSpan(UUID(int=number(uid)),reg,number(a),number(b),tuple(c)) for uid,a,b,c in values))
        elif kind=='union':
            if any(type(i) is not int or not 0<=i<len(nodes) for i in values):raise ValueError('missing/cyclic dependency')
            value=Aggregate(reg,tuple(nodes[i] for i in values))
        else:raise ValueError('node type')
        nodes.append(value)
    if any(type(i) is not int or not 0<=i<len(nodes) for i in data['roots']):raise ValueError('root')
    return tuple(nodes[i] for i in data['roots'])
