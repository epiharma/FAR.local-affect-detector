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
    if type(x) is MechanismContribution:
        if type(x.mechanism) is not MechanismId or type(x.status) is not ContributionStatus:
            raise ValueError('invalid contribution type')
        if type(x.channel_id) is not str or not x.channel_id or any(type(s) is not AudioEvidenceSpan or s.channel_ids!=(x.channel_id,) for s in x.source_evidence):
            raise ValueError('invalid contributor evidence/channel')
        if len(set(x.source_evidence)) != len(x.source_evidence):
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
        if any(type(s) is not AudioEvidenceSpan or s.registration!=x.context.registration for s in x.source_evidence):
            raise ValueError('invalid state source evidence')
        aggregate_spans = set(x.source_evidence)
        if len(aggregate_spans) != len(x.source_evidence):
            raise ValueError('duplicate state source evidence')
        if not x.source_evidence or set(x.chunk_ids) != {s.chunk_id for s in x.source_evidence}:
            raise ValueError('invalid evidence projection')
        if len(set(x.chunk_ids))!=len(x.chunk_ids) or any(type(v) is not UUID for v in x.chunk_ids):raise ValueError('invalid chunk identities')
        if not x.mechanisms or any(type(v) is not MechanismContribution for v in x.mechanisms):raise ValueError('invalid mechanism records')
        pairs={(v.mechanism,v.channel_id) for v in x.mechanisms};channels={v.channel_id for v in x.mechanisms}
        if len(pairs)!=len(x.mechanisms) or pairs!={(m,c) for m in MechanismId for c in channels} or not channels<=set(x.context.registration.channel_ids):raise ValueError('incomplete contributor roster')
        for contribution in x.mechanisms:
            for span in contribution.source_evidence:
                if span.registration != x.context.registration:
                    raise ValueError('contributor evidence outside state registration')
                if span not in aggregate_spans and not _evidence_is_covered(span, x.source_evidence):
                    raise ValueError('aggregate evidence does not cover contributor evidence')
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


def _evidence_is_covered(required, aggregate):
    """Check interval coverage, including merged, adjacent or overlapping spans.

    Source registration is checked by the caller. A range from another chunk
    or channel cannot satisfy a direct dependency at the same coordinates.
    No evidence is changed or retained by this constructor check.
    """
    intervals = sorted(
        (span.start_frame, span.stop_frame)
        for span in aggregate
        if span.chunk_id == required.chunk_id
        and all(channel in span.channel_ids for channel in required.channel_ids)
    )
    covered_until = required.start_frame
    for start, stop in intervals:
        if start > covered_until:
            break
        covered_until = max(covered_until, stop)
        if covered_until >= required.stop_frame:
            return True
    return False
