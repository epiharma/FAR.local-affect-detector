from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from uuid import UUID
from far_contracts import AgentTimestamp, Clock
from far_contracts.detector import DetectorState
from far_contracts.sensory import AudioPayload, AudioRegistration, SensoryChunk, AudioEvidenceSpan, EvidenceInterval, AudioDiscontinuityDetails, SensorDiscontinuity

class MechanismId(Enum):
    LEVEL = 'level'
    FREQUENCY = 'frequency'
    CONCENTRATION = 'concentration'
    TRANSIENT = 'transient'
    SHARPNESS = 'sharpness'
    EXPOSURE = 'exposure'

class ContributionStatus(Enum):
    VALID = 'valid'
    INSUFFICIENT = 'insufficient'
    UNAVAILABLE = 'unavailable'
    EXPIRED = 'expired'

class AssessmentStatus(Enum):
    COMPLETE = 'complete'
    PARTIAL = 'partial'
    UNAVAILABLE = 'unavailable'

@dataclass(frozen=True, slots=True)
class AudioEvaluationContext:

    def __post_init__(self):
        _validate_state(self)
    registration: AudioRegistration
    frontier_frame: int

@dataclass(frozen=True, slots=True)
class MechanismContribution:

    def __post_init__(self):
        _validate_state(self)
    mechanism: MechanismId
    channel_id: str
    status: ContributionStatus
    value: float | None
    evaluated_at: AgentTimestamp | None
    supported_until_frame: int | None
    evidence_interval: EvidenceInterval | None
    source_evidence: tuple[AudioEvidenceSpan, ...]

@dataclass(frozen=True, slots=True)
class LocalPainState:

    def __post_init__(self):
        _validate_state(self)
    id: UUID
    sensor_id: UUID
    detector_id: UUID
    sequence: int
    context: AudioEvaluationContext
    evaluated_at: AgentTimestamp
    detected_at: AgentTimestamp | None
    assessment: AssessmentStatus
    intensity: float | None
    known_intensity_lower_bound: float
    possible_intensity_upper_bound: float
    mechanisms: tuple[MechanismContribution, ...]
    chunk_ids: tuple[UUID, ...]
    evidence_interval: EvidenceInterval
    source_evidence: tuple[AudioEvidenceSpan, ...]

@dataclass(frozen=True, slots=True)
class AudioPainStateBatch:

    def __post_init__(self):
        _validate_state(self)
    states: tuple[LocalPainState, ...]

def _validate_state(x):
    from math import isfinite, prod, isclose
    _validate_scalars(x)
    if type(x) is MechanismContribution:
        if type(x.mechanism) is not MechanismId or type(x.status) is not ContributionStatus:
            raise ValueError('invalid contribution type')
        if type(x.channel_id) is not str or not x.channel_id or any(type(s) is not AudioEvidenceSpan or s.channel_ids!=(x.channel_id,) for s in x.source_evidence):
            raise ValueError('invalid contributor evidence/channel')
        if x.source_evidence:
            reg = x.source_evidence[0].registration
            if all(s.registration is reg for s in x.source_evidence):
                unique = {_span_key(s) for s in x.source_evidence}
            else:
                unique = set(x.source_evidence)
            if len(unique) != len(x.source_evidence):
                raise ValueError('duplicate contributor evidence')
        if x.status is ContributionStatus.VALID:
            if x.value is None or x.evaluated_at is None or x.supported_until_frame is None or (not x.source_evidence) or type(x.evidence_interval) is not EvidenceInterval:
                raise ValueError('valid contribution missing evidence')
        elif x.value is not None or x.source_evidence or x.evidence_interval is not None:
            raise ValueError('unavailable contribution must be nonnumeric')
    if type(x) is LocalPainState:
        if not x.sequence or type(x.assessment) is not AssessmentStatus:
            raise ValueError('invalid sequence/status')
        if type(x.context) is not AudioEvaluationContext or type(x.evidence_interval) is not EvidenceInterval:
            raise ValueError('invalid state context/interval')
        reg = x.context.registration
        if any(type(s) is not AudioEvidenceSpan or (s.registration is not reg and s.registration!=reg) for s in x.source_evidence):
            raise ValueError('invalid state source evidence')
        aggregate_spans = {_span_key(s) for s in x.source_evidence}
        if len(aggregate_spans) != len(x.source_evidence):
            raise ValueError('duplicate state source evidence')
        if any(type(v) is not UUID for v in x.chunk_ids):
            raise ValueError('invalid chunk identities')
        chunk_keys = {v.int for v in x.chunk_ids}
        if not x.source_evidence or chunk_keys != {s.chunk_id.int for s in x.source_evidence}:
            raise ValueError('invalid evidence projection')
        if len(chunk_keys)!=len(x.chunk_ids):raise ValueError('invalid chunk identities')
        if not x.mechanisms or any(type(v) is not MechanismContribution for v in x.mechanisms):raise ValueError('invalid mechanism records')
        pairs={(v.mechanism,v.channel_id) for v in x.mechanisms};channels={v.channel_id for v in x.mechanisms}
        if len(pairs)!=len(x.mechanisms) or pairs!={(m,c) for m in MechanismId for c in channels} or not channels<=set(reg.channel_ids):raise ValueError('incomplete contributor roster')
        missing = []
        for contribution in x.mechanisms:
            for span in contribution.source_evidence:
                if span.registration is not reg and span.registration != reg:
                    raise ValueError('contributor evidence outside state registration')
                if _span_key(span) not in aggregate_spans:
                    missing.append(span)
        if missing:
            _validate_coverage(missing, x.source_evidence)
        valid=[v for v in x.mechanisms if v.status is ContributionStatus.VALID]
        expected=AssessmentStatus.COMPLETE if len(valid)==len(x.mechanisms) else AssessmentStatus.PARTIAL if valid else AssessmentStatus.UNAVAILABLE
        if x.assessment is not expected:raise ValueError('inconsistent completeness')
        if any(v.evaluated_at is not None and v.evaluated_at>x.evaluated_at for v in x.mechanisms):raise ValueError('future evaluation timestamp')
        if any(v.supported_until_frame<=x.context.frontier_frame for v in valid):raise ValueError('expired valid contribution')
        lower=max(1-prod(1-v.value for v in valid if v.channel_id==c) for c in channels)
        if not isclose(lower,x.known_intensity_lower_bound,rel_tol=0,abs_tol=1e-12):raise ValueError('inconsistent aggregate bound')
        if x.known_intensity_lower_bound > x.possible_intensity_upper_bound:
            raise ValueError('inverted bounds')
        if x.assessment is AssessmentStatus.COMPLETE:
            if x.intensity is None or x.intensity != x.known_intensity_lower_bound or x.intensity != x.possible_intensity_upper_bound:
                raise ValueError('invalid complete state')
        elif x.intensity is not None or x.possible_intensity_upper_bound != 1:
            raise ValueError('invalid incomplete state')
        if (x.detected_at is not None) != (x.known_intensity_lower_bound > 0):
            raise ValueError('invalid detection timestamp')
        if x.detected_at is not None and x.detected_at!=x.evaluated_at:raise ValueError('detection must identify this assessment')
    if type(x) is AudioEvaluationContext and type(x.registration) is not AudioRegistration:raise ValueError('invalid registration')
    if type(x) is AudioPainStateBatch and any((type(v) is not LocalPainState for v in x.states)):
        raise ValueError('wrong state family')


def _time(v, required=False):
    if (required or v is not None) and (type(v) is not int or v < 0):
        raise ValueError('invalid coordinate/time')


def _unit(v, required=False):
    from math import isfinite
    if required and v is None:
        raise ValueError('state bounds are required')
    if v is not None and (type(v) not in (float, int) or not 0 <= v <= 1 or not isfinite(v)):
        raise ValueError('invalid state intensity')


def _tuple(v):
    if type(v) is not tuple:
        raise ValueError('immutable tuple required')


def _validate_scalars(x):
    if type(x) is AudioEvaluationContext:
        _time(x.frontier_frame, True)
        return
    if type(x) is MechanismContribution:
        _unit(x.value)
        _time(x.evaluated_at)
        _time(x.supported_until_frame)
        _tuple(x.source_evidence)
        return
    if type(x) is AudioPainStateBatch:
        _tuple(x.states)
        return
    if type(x) is LocalPainState:
        if any(type(v) is not UUID for v in (x.id, x.sensor_id, x.detector_id)):
            raise ValueError('UUID required')
        _time(x.sequence, True)
        _time(x.evaluated_at, True)
        _time(x.detected_at)
        _unit(x.intensity)
        _unit(x.known_intensity_lower_bound, True)
        _unit(x.possible_intensity_upper_bound, True)
        _tuple(x.mechanisms)
        _tuple(x.chunk_ids)
        _tuple(x.source_evidence)
        return
    # Preserve the former reflective behavior for subclasses and other records.
    from math import isfinite
    from dataclasses import fields
    for f in fields(x):
        v = getattr(x, f.name)
        if f.name in ('id', 'sensor_id', 'detector_id') and type(v) is not UUID:
            raise ValueError('UUID required')
        if f.name in ('known_intensity_lower_bound','possible_intensity_upper_bound') and v is None:
            raise ValueError('state bounds are required')
        if f.name in ('frontier_frame','sequence') or (f.name=='evaluated_at' and type(x) is LocalPainState):
            if type(v) is not int or v<0:raise ValueError('required coordinate/time missing')
        if f.name in ('intensity', 'value', 'known_intensity_lower_bound', 'possible_intensity_upper_bound') and v is not None and (type(v) not in (float, int) or (not 0 <= v <= 1) or not isfinite(v)):
            raise ValueError('invalid state intensity')
        if f.name in ('sequence', 'frontier_frame', 'supported_until_frame', 'evaluated_at', 'detected_at') and v is not None and (type(v) is not int or v < 0):
            raise ValueError('invalid coordinate/time')
        if f.name in ('mechanisms', 'chunk_ids', 'source_evidence', 'states') and type(v) is not tuple:
            raise ValueError('immutable tuple required')


def _span_key(span):
    # Registration equality is established separately before using this key.
    return (span.chunk_id.int, span.start_frame, span.stop_frame, span.channel_ids)


def _validate_coverage(required, aggregate):
    # Per-construction scratch only. Avoid rescanning every aggregate span for
    # each dependency. Multi-channel public spans retain the subset rule.
    wanted = {}
    for span in required:
        wanted.setdefault(span.chunk_id.int, set()).add(span.channel_ids)
    intervals = {}
    for span in aggregate:
        for channels in wanted.get(span.chunk_id.int, ()):
            if all(channel in span.channel_ids for channel in channels):
                intervals.setdefault((span.chunk_id.int, channels), []).append((span.start_frame, span.stop_frame))
    for ranges in intervals.values():
        ranges.sort()
    for span in required:
        covered = span.start_frame
        for start, stop in intervals.get((span.chunk_id.int, span.channel_ids), ()):
            if start > covered:
                break
            covered = max(covered, stop)
            if covered >= span.stop_frame:
                break
        if covered < span.stop_frame:
            raise ValueError('aggregate evidence does not cover contributor evidence')
