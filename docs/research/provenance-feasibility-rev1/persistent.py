"""RESEARCH ONLY. Self-contained immutable AVL provenance, not a FAR contract.

Both tuple and tree engines consume the same already validated immutable spans.
Every version is source-registration scoped; foreign versions cannot be unioned.
No identifier resolves through detector-owned mutable storage.
"""
from dataclasses import dataclass
from uuid import UUID
from common import activate
activate()
from far_contracts import AudioEvidenceSpan,AudioRegistration

def key(span):return (span.channel_ids,span.chunk_id.int)
def check_group(reg,k,values):
    last=-1
    for s in values:
        if type(s) is not AudioEvidenceSpan or s.registration!=reg or key(s)!=k:raise ValueError('foreign or wrong group')
        if s.start_frame<=last:raise ValueError('noncanonical interval group')
        last=s.stop_frame

def merge(values):
    out=[]
    for s in sorted(values,key=lambda x:(x.start_frame,x.stop_frame)):
        if out and s.start_frame<=out[-1].stop_frame:
            old=out[-1]
            if s.stop_frame>old.stop_frame:
                out[-1]=s if s.start_frame==old.start_frame else AudioEvidenceSpan(old.chunk_id,old.registration,old.start_frame,s.stop_frame,old.channel_ids)
        else:out.append(s)
    return tuple(out)

@dataclass(frozen=True,slots=True)
class Node:
    key:tuple
    values:tuple
    left:object
    right:object
    height:int
    spans:int
    low:tuple
    high:tuple
    single_channel:bool
    registration:AudioRegistration

def height(n):return n.height if n else 0
def node(k,v,l=None,r=None):
    if not v:raise ValueError('empty group')
    reg=v[0].registration;check_group(reg,k,v)
    if (l and l.registration!=reg) or (r and r.registration!=reg):raise ValueError('foreign subtree')
    if (l and l.high>=k) or (r and r.low<=k):raise ValueError('tree ordering')
    return Node(k,v,l,r,1+max(height(l),height(r)),len(v)+(l.spans if l else 0)+(r.spans if r else 0),l.low if l else k,r.high if r else k,len(k[0])==1 and (l.single_channel if l else True) and (r.single_channel if r else True),reg)
def rotate_left(n):
    r=n.right;return node(r.key,r.values,node(n.key,n.values,n.left,r.left),r.right)
def rotate_right(n):
    l=n.left;return node(l.key,l.values,l.left,node(n.key,n.values,l.right,n.right))
def balance(n):
    d=height(n.left)-height(n.right)
    if d>1:
        if height(n.left.left)<height(n.left.right):n=node(n.key,n.values,rotate_left(n.left),n.right)
        return rotate_right(n)
    if d< -1:
        if height(n.right.right)<height(n.right.left):n=node(n.key,n.values,n.left,rotate_right(n.right))
        return rotate_left(n)
    return n
def get(n,k):
    while n:
        if k==n.key:return n.values
        n=n.left if k<n.key else n.right
    return ()
def put(n,k,v):
    if not n:return node(k,v)
    if k==n.key:return n if v==n.values else node(k,v,n.left,n.right)
    if k<n.key:
        l=put(n.left,k,v);return n if l is n.left else balance(node(n.key,n.values,l,n.right))
    r=put(n.right,k,v);return n if r is n.right else balance(node(n.key,n.values,n.left,r))
def delete(n,k):
    if not n:return None
    if k<n.key:
        l=delete(n.left,k);return n if l is n.left else balance(node(n.key,n.values,l,n.right))
    if k>n.key:
        r=delete(n.right,k);return n if r is n.right else balance(node(n.key,n.values,n.left,r))
    if not n.left:return n.right
    if not n.right:return n.left
    successor=n.right
    while successor.left:successor=successor.left
    return balance(node(successor.key,successor.values,n.left,delete(n.right,successor.key)))
def groups(n):
    if n:
        yield from groups(n.left);yield n.key,n.values;yield from groups(n.right)

def range_covered(required,spans):
    end=required.start_frame
    for a,b in sorted((s.start_frame,s.stop_frame) for s in spans):
        if a>end:break
        end=max(end,b)
        if end>=required.stop_frame:return True
    return False

@dataclass(frozen=True,slots=True)
class Version:
    registration:AudioRegistration
    root:Node|None=None
    def __post_init__(self):
        if type(self.registration) is not AudioRegistration:raise ValueError('registration')
        if self.root is not None and (type(self.root) is not Node or self.root.registration!=self.registration):raise ValueError('foreign root')
    def replace_group(self,k,values):
        values=tuple(values);check_group(self.registration,k,values)
        root=put(self.root,k,values) if values else delete(self.root,k)
        return self if root is self.root else Version(self.registration,root)
    def add(self,span):
        if type(span) is not AudioEvidenceSpan or span.registration!=self.registration:raise ValueError('foreign evidence')
        k=key(span);return self.replace_group(k,merge((*get(self.root,k),span)))
    def union(self,other):
        if self.registration!=other.registration:raise ValueError('foreign version')
        if self.root is other.root:return self
        result=self
        for _,values in groups(other.root):
            for span in values:result=result.add(span)
        return result
    def __iter__(self):
        for _,values in groups(self.root):yield from values
    def materialize(self):return tuple(self)
    def projection(self):
        values={s.chunk_id.int:s.chunk_id for s in self}
        return tuple(values[k] for k in sorted(values))
    def covers(self,required):
        if type(required) is not AudioEvidenceSpan or required.registration!=self.registration:return False
        if self.root and self.root.single_channel:
            if len(required.channel_ids)!=1:return False
            candidates=get(self.root,key(required))
        else:candidates=tuple(s for s in self if s.chunk_id==required.chunk_id and all(c in s.channel_ids for c in required.channel_ids))
        return range_covered(required,candidates)
    @classmethod
    def from_spans(cls,reg,spans,strict=False):
        spans=tuple(spans)
        if strict and len(set(spans))!=len(spans):raise ValueError('duplicate evidence')
        result=cls(reg)
        for span in spans:result=result.add(span)
        return result

class FlatEngine:
    """Best-case incremental flat publication; reuse the whole tuple if unchanged."""
    def __init__(self,reg):self.reg=reg;self.mapping={};self.last=()
    def update(self,edits):
        changed=False
        for k,values in edits:
            values=tuple(values);check_group(self.reg,k,values)
            if values!=self.mapping.get(k,()):
                changed=True
                if values:self.mapping[k]=values
                else:self.mapping.pop(k,None)
        if changed:self.last=tuple(s for k in sorted(self.mapping) for s in self.mapping[k])
        return self.last

class TreeEngine:
    def __init__(self,reg):self.version=Version(reg)
    def update(self,edits):
        for k,values in edits:self.version=self.version.replace_group(k,values)
        return self.version

def validate_tree(n,reg):
    if not n:return 0
    check_group(reg,n.key,n.values);left=validate_tree(n.left,reg);right=validate_tree(n.right,reg)
    assert abs(left-right)<=1 and n.height==max(left,right)+1
    assert (not n.left or n.left.high<n.key) and (not n.right or n.right.low>n.key)
    return n.height

def encode_graph(versions):
    """Self-contained multi-version checkpoint, not a transport protocol."""
    regs=[];reg_index={};nodes=[];seen={}
    def registration(reg):
        if reg not in reg_index:
            reg_index[reg]=len(regs);regs.append([reg.source_id,reg.session_id,reg.epoch_id,reg.clock_id,reg.sample_rate_hz,list(reg.channel_ids)])
        return reg_index[reg]
    def visit(n,reg):
        if n is None:return -1
        identity=id(n)
        if identity in seen:return seen[identity]
        l=visit(n.left,reg);r=visit(n.right,reg);index=len(nodes);seen[identity]=index
        nodes.append([registration(reg),list(n.key[0]),str(n.key[1]),[[str(s.start_frame),str(s.stop_frame)] for s in n.values],l,r]);return index
    roots=[[registration(v.registration),visit(v.root,v.registration)] for v in versions]
    return dict(schema='research-avl-checkpoint-1',registrations=regs,nodes=nodes,roots=roots)
def decode_graph(data,max_nodes=1000000,max_versions=100000):
    if data['schema']!='research-avl-checkpoint-1' or len(data['nodes'])>max_nodes or len(data['roots'])>max_versions:raise ValueError('schema/capacity')
    regs=[AudioRegistration(*r[:5],tuple(r[5])) for r in data['registrations']];nodes=[];node_regs=[]
    def coordinate(v):
        if type(v) is not str or len(v)>128 or not v.isdecimal():raise ValueError('decimal coordinate')
        return int(v)
    for i,(ri,channels,uid,ranges,li,rr) in enumerate(data['nodes']):
        if type(ri) is not int or not 0<=ri<len(regs):raise ValueError('registration index')
        for child in (li,rr):
            if type(child) is not int or not -1<=child<i:raise ValueError('missing/cyclic child')
            if child>=0 and node_regs[child]!=ri:raise ValueError('foreign child')
        reg=regs[ri];uid=UUID(int=coordinate(uid));values=tuple(AudioEvidenceSpan(uid,reg,coordinate(a),coordinate(b),tuple(channels)) for a,b in ranges);k=(tuple(channels),uid.int);check_group(reg,k,values)
        n=node(k,values,nodes[li] if li>=0 else None,nodes[rr] if rr>=0 else None)
        if abs(height(n.left)-height(n.right))>1:raise ValueError('unbalanced node')
        nodes.append(n);node_regs.append(ri)
    versions=[]
    for ri,index in data['roots']:
        if type(ri) is not int or not 0<=ri<len(regs) or type(index) is not int or not -1<=index<len(nodes):raise ValueError('missing root')
        if index>=0 and node_regs[index]!=ri:raise ValueError('foreign root')
        versions.append(Version(regs[ri],nodes[index] if index>=0 else None))
    return tuple(versions)

@dataclass(frozen=True,slots=True)
class Delta:
    version_id:int
    parent_id:int
    edits:tuple

def replay(checkpoint,checkpoint_id,deltas):
    """Offline strict-order model; demonstrates recovery obligations only."""
    current=checkpoint;identity=checkpoint_id;seen={};versions=[]
    for delta in deltas:
        if delta.version_id in seen:
            if seen[delta.version_id]!=delta:raise ValueError('conflicting duplicate')
            continue
        if delta.parent_id!=identity or delta.version_id<=identity:raise ValueError('missing/out-of-order dependency')
        proposed=current
        for k,values in delta.edits:proposed=proposed.replace_group(k,values)
        current=proposed;identity=delta.version_id;seen[identity]=delta;versions.append(current)
    return current,tuple(versions)
