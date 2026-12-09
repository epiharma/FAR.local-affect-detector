"""One-time approved migration, retained for review; do not rerun."""
import ast,json,re
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def replace_method(text,name,body):
    tree=ast.parse(text);cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='AudioPainDetector');n=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==name)
    lines=text.splitlines(True);start=min([n.lineno]+[d.lineno for d in n.decorator_list])-1
    lines[start:n.end_lineno]=[body+'\n'];return ''.join(lines)
p=ROOT/'FAR.contracts/src/far_contracts/sensory.py';s=p.read_text()
a=s.index('@dataclass(frozen=True, slots=True)\nclass LocalPain(');b=s.index('class DiscontinuityReason',a)
s=s[:a]+'''@dataclass(frozen=True, slots=True)
class LocalPainState:
    id: UUID
    sensor_id: UUID
    detector_id: UUID
    detected_at: AgentTimestamp
    intensity: float | None

    def __post_init__(self):
        _validate_affect(self)

@dataclass(frozen=True, slots=True)
class LocalBlissState:
    id: UUID
    sensor_id: UUID
    detector_id: UUID
    detected_at: AgentTimestamp
    intensity: float | None

    def __post_init__(self):
        _validate_affect(self)

Signal_co = TypeVar('Signal_co', bound=LocalPainState | LocalBlissState, covariant=True)

@dataclass(frozen=True, slots=True)
class DetectorResultBatch(Generic[Signal_co]):
    signals: tuple[Signal_co, ...]

    def __post_init__(self):
        if type(self.signals) is not tuple:
            raise ValueError('immutable affect state tuple required')
        if self.signals:
            kind = type(self.signals[0])
            if kind not in (LocalPainState, LocalBlissState) or any(type(s) is not kind for s in self.signals):
                raise ValueError('one typed affect family required')

def _validate_affect(value):
    from math import isfinite
    if any(type(x) is not UUID for x in (value.id,value.sensor_id,value.detector_id)):
        raise ValueError('UUID identities required')
    if type(value.detected_at) is not int or value.detected_at < 0:
        raise ValueError('nonnegative strict AgentTimestamp required')
    x=value.intensity
    if x is not None and (type(x) not in (float,int) or not 0 <= x <= 1 or not isfinite(x)):
        raise ValueError('finite unit intensity or None required')

'''+s[b:]
s=s.replace('    gap_anchor_frame: int | None = None','    gap_anchor_frame: int | None = None\n    next_registration: AudioRegistration | None = None')
a=s.index("    if n in ('LocalPain', 'LocalBliss'):");b=s.index('\ndef _immutable',a)
s=s[:a]+s[b:]
needle="    if n == 'SensorDiscontinuity' and"
a=s.index(needle)
s=s[:a]+'''    if n == 'AudioDiscontinuityDetails' and value.next_registration is not None:
        r=value.next_registration
        if type(r) is not AudioRegistration:
            raise ValueError('typed next registration required')
        r.__post_init__()
        old=value.registration
        if r.source_id != old.source_id or (r.session_id,r.epoch_id)==(old.session_id,old.epoch_id):
            raise ValueError('transition requires new acquisition identity of same source')
    if n == 'SensorDiscontinuity' and type(value.details) is AudioDiscontinuityDetails:
        transition=value.reason in (DiscontinuityReason.SOURCE_RESTART,DiscontinuityReason.SOURCE_RECONFIGURATION)
        if transition != (value.details.next_registration is not None):
            raise ValueError('restart/reconfiguration requires explicit previous and next registration')
'''+s[a:];p.write_text(s)
p=ROOT/'FAR.contracts/src/far_contracts/__init__.py';s=p.read_text().replace('LocalPain','LocalPainState').replace('LocalBliss','LocalBlissState');p.write_text(s)
p=ROOT/'FAR.local-affect-detector/src/far_local_affect_detector/contracts.py'
p.write_text('''"""Private computational identities; public affect records live in FAR.contracts."""
from dataclasses import dataclass
from enum import Enum

class _MechanismId(Enum):
    LEVEL='level'
    FREQUENCY='frequency'
    CONCENTRATION='concentration'
    TRANSIENT='transient'
    SHARPNESS='sharpness'
    EXPOSURE='exposure'

@dataclass(frozen=True,slots=True)
class _Contribution:
    value: float
    supported_until_frame: int
''')
p=ROOT/'FAR.local-affect-detector/src/far_local_affect_detector/__init__.py';p.write_text('''"""Standalone acoustic pain computation with shared scalar affect states."""
from .detector import AudioPainDetector
from .profile import *
''')
p=ROOT/'FAR.local-affect-detector/src/far_local_affect_detector/detector.py';s=p.read_text()
s=s.replace('from bisect import bisect_right\n','').replace('AudioDiscontinuityDetails, AudioEvidenceSpan,','AudioDiscontinuityDetails, DetectorResultBatch, LocalPainState,')
a=s.index('from .contracts import (');b=s.index('from .profile',a);s=s[:a]+'from .contracts import _MechanismId as MechanismId, _Contribution\n'+s[b:]
s=s.replace('_UNMAPPED = EvidenceInterval(TemporalStatus.UNSYNCHRONIZED, None, None, None)\n','')
for line in ('    provenance: list = field(default_factory=list)\n','    provenance_stops: list = field(default_factory=list)\n','    lineage: tuple = ()\n'):
    s=s.replace(line,'')
a=s.index('class _Output(list):');b=s.index('class AudioPainDetector:',a);s=s[:a]+s[b:]
s=s.replace('AudioPainStateBatch','DetectorResultBatch[LocalPainState]').replace('DetectorResultBatch[LocalPainState](', 'DetectorResultBatch(').replace('output = _Output()','output = []')
for line in ('        self._chunks = {}\n','        self._notifications = {}\n','        self._gaps = {}\n','        self._sequence = 0\n','        self._epochs = set()\n'):
    s=s.replace(line,'')
s=s.replace("        self._resource(len(self._epochs)<self.limits.max_retained_chunk_records,'epoch metadata capacity')\n        self._epochs.add((r.session_id,r.epoch_id))\n",'')
a=s.index('        for c in self._lanes:',s.index('    def _bind'));b=s.index('    def _evaluate',a)
s=s[:a]+s[b:]
s=s.replace('        evidence = self._spans(c, a, b)\n        current_evidence = evidence\n','').replace('                prev, mid, sp = lane.previous','                prev, mid = lane.previous').replace('                evidence = self._union(evidence, sp)\n','').replace('            lane.previous = (level, a + b, current_evidence)','            lane.previous = (level, a + b)')
a=s.index('            if lane.lineage or load > 0:');b=s.index('            v = spec.exposure_response',a);s=s[:a]+s[b:]
s=s.replace('        t = self._now()\n        lane.steps[m] += 1','        lane.steps[m] += 1').replace('        self._values[m, c] = MechanismContribution(m, c, ContributionStatus.VALID, float(v), t, until, _UNMAPPED, evidence)\n        return self._snapshot(b, evidence)','        self._values[m, c] = _Contribution(float(v), until)\n        return self._snapshot(b)')
s=replace_method(s,'_snapshot','''    def _snapshot(self, end):
        self._frontier = max(self._frontier, end)
        bounds=[]
        for c in self.profile.channel_ids:
            vals=[]
            for m in MechanismId:
                x=self._values.get((m,c))
                if x is not None and x.supported_until_frame <= self._frontier:
                    del self._values[m,c]
                elif x is not None:
                    vals.append(x.value)
            if vals:
                bounds.append(1.0 if 1.0 in vals else -expm1(fsum(log1p(-v) for v in vals)))
        intensity=max(bounds) if bounds else None
        detected_at=self._now()
        return LocalPainState(uuid4(),self.sensor_id,self.detector_id,detected_at,intensity)
''')
s=replace_method(s,'_check_limits','''    def _check_limits(self, output):
        L=self.limits
        self._resource(len(output)<=L.max_states_per_operation,'output capacity')
        rate=self._registration.sample_rate_hz if self._registration else 96000
        window=max(s.schedule.window_ns for s in self._specs.values())*rate//1000000000+1
        fft=1<<(window-1).bit_length()
        size=32768+96*fft+64*window+sum(len(l.raw)*64+4096 for l in self._lanes.values())+512*len(self._values)+256*len(output)
        self._resource(size<=L.max_logical_state_bytes,'logical state capacity')
''')
s=replace_method(s,'_trim','''    def _trim(self):
        for l in self._lanes.values():
            keep=max(l.run,l.cursor-self.limits.max_raw_lookback_duration_ns*self._registration.sample_rate_hz//1000000000)
            n=max(0,keep-l.origin)
            del l.raw[:n]
            l.origin+=n
''')
s=replace_method(s,'_gap','''    def _gap(self,c,a,b,unknown=False):
        l=self._lanes[c]
        if l.unavailable and l.gap_stop is not None and a<=l.gap_stop:
            a=min(a,l.gap_start)
            b=max(b,l.gap_stop)
        long=unknown or l.reset or (b-a)*1000000000>self.profile.recovery.short_gap_limit_ns*self._registration.sample_rate_hz
        if long:l.exposure=0.0
        l.reset=long
        l.unavailable=True
        l.gap_start=a;l.gap_stop=b
        l.raw.clear();l.origin=l.run=b
        l.steps={m:0 for m in MechanismId}
        l.previous=None;l.exposure_end=None;l.started=True
        for m in MechanismId:self._values.pop((m,c),None)
''')
s=replace_method(s,'_reported_gap','')
s=s.replace('            self._chunks[chunk_id] = (payload.registration,payload.start_frame,payload.stop_frame,payload.audio.channel_ids)\n','').replace('                    self._index_source(lane, a, b, chunk_id)\n','')
s=s.replace('                        lane.reset = False','                        lane.reset = False\n                        lane.gap_start = lane.gap_stop = None')
a=s.index('            if chunk.id in self._chunks');b=s.index('        except',a);s=s[:a]+s[b:]
a=s.index('                if r != old and (r.session_id');b=s.index('                if r == old and any',a);s=s[:a]+"                if r != old:\n                    raise ValueError('epoch change requires explicit transition notification')\n"+s[b:]
s=s.replace('            self._chunks[chunk.id] = (r, p.start_frame, p.stop_frame, p.audio.channel_ids)\n','')
s=replace_method(s,'notify_discontinuity','''    def notify_discontinuity(self,value: SensorDiscontinuity[AudioDiscontinuityDetails]) -> DetectorResultBatch[LocalPainState]:
        self._active()
        try:
            if type(value) is not SensorDiscontinuity or value.sensor_id!=self.sensor_id or type(value.details) is not AudioDiscontinuityDetails:
                raise ValueError('invalid notification')
            value.__post_init__();d=value.details;d.__post_init__()
            self._registration_preflight(d.registration)
            if value.evidence_interval.status is not TemporalStatus.UNSYNCHRONIZED:raise ValueError('unmapped scope only')
            if self._registration is not None and d.registration!=self._registration:raise ValueError('stale previous registration')
            transition=d.next_registration is not None
            if transition:
                if self._registration is None:raise ValueError('transition requires current registration')
                self._registration_preflight(d.next_registration)
                if not set(self.profile.channel_ids)<=set(d.channel_ids):raise ValueError('transition must identify all monitored channels')
                actions=[]
            else:
                a=d.start_frame if d.start_frame is not None else d.gap_anchor_frame
                b=d.stop_frame if d.stop_frame is not None else a
                for x in (a,b,value.detected_at):self._resource(x.bit_length()<=self.limits.max_integer_bits,'integer capacity')
                actions=[]
                for c in self.profile.channel_ids:
                    if c not in d.channel_ids:continue
                    l=self._lanes.get(c)
                    if l is not None and l.started:
                        active=l.unavailable and l.gap_start is not None and l.gap_start<=a<=l.gap_stop
                        if a>l.cursor or (a<l.cursor and not active):raise ValueError('historical or future gap contradicts received cursor')
                        if active and b<=l.gap_stop and (d.start_frame is not None or l.reset):continue
                    actions.append(c)
        except (ValueError,TypeError,AttributeError) as e:
            raise DetectorInputError(str(e)) from e
        output=[]
        try:
            if transition:
                self._bind(d.next_registration)
            else:
                if self._registration is None:self._bind(d.registration)
                for c in sorted(actions,key=lambda c:self._lanes[c].cursor):self._fragment(c,self._lanes[c].cursor,output)
                for c in actions:
                    self._gap(c,a,b,d.start_frame is None)
                    self._lanes[c].cursor=max(self._lanes[c].cursor,b)
            self._trim();self._check_limits(output)
            return DetectorResultBatch(tuple(output))
        except BaseException as e:
            self._state=DetectorState.FAILED
            if isinstance(e,DetectorError):raise
            raise DetectorProcessingError(str(e)) from e
''')
s=replace_method(s,'_cleanup','''    def _cleanup(self):
        self._lanes.clear();self._values.clear()
        self._registration=None
        self._frontier=0
''')
ast.parse(s);p.write_text(s)
p=ROOT/'FAR.local-affect-detector/src/far_local_affect_detector/profile.py';s=p.read_text()
for name in ('max_retained_chunk_records','max_retained_source_spans','max_discontinuity_ids','max_batch_span_references'):
    s=re.sub(r'^    '+name+r': int = .*\n','',s,flags=re.M)
p.write_text(s)
print('Approved scalar migration applied')
