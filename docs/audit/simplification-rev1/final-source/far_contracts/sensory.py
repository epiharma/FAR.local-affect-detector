from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any, Generic, Protocol, TypeVar
from uuid import UUID
from far_contracts.clock import AgentDuration, AgentTimestamp, Clock
T_co = TypeVar('T_co', covariant=True)
P_contra = TypeVar('P_contra', contravariant=True)
D_contra = TypeVar('D_contra', contravariant=True)

class TemporalStatus(Enum):
    SYNCHRONIZED = 'synchronized'
    ESTIMATED = 'estimated'
    UNSYNCHRONIZED = 'unsynchronized'

@dataclass(frozen=True, slots=True)
class EvidenceInterval:

    def __post_init__(self):
        _validate(self)
    status: TemporalStatus
    started_at: AgentTimestamp | None
    ended_at: AgentTimestamp | None
    uncertainty_ns: AgentDuration | None

@dataclass(frozen=True, slots=True)
class ClockStamp:

    def __post_init__(self):
        _validate(self)
    clock_id: str
    ns: int

@dataclass(frozen=True, slots=True)
class AcquisitionQuality:

    def __post_init__(self):
        _validate(self)
    overflow: bool | None = None
    reported_dropped_frames: int | None = None
    reported_dropped_blocks: int | None = None

@dataclass(frozen=True, slots=True)
class AudioRegistration:

    def __post_init__(self):
        _validate(self)
    source_id: str
    session_id: str
    epoch_id: str
    clock_id: str
    sample_rate_hz: int
    channel_ids: tuple[str, ...]

@dataclass(frozen=True, slots=True)
class InterleavedAudio:

    def __post_init__(self):
        _validate(self)
    channel_ids: tuple[str, ...]
    samples: bytes

@dataclass(frozen=True, slots=True)
class PlanarAudio:

    def __post_init__(self):
        _validate(self)
    channel_ids: tuple[str, ...]
    planes: tuple[bytes, ...]

@dataclass(frozen=True, slots=True)
class AudioPayload:

    def __post_init__(self):
        _validate(self)
    registration: AudioRegistration
    start_frame: int
    stop_frame: int
    audio: InterleavedAudio | PlanarAudio
    measured_start: ClockStamp | None = None
    received_at: ClockStamp | None = None
    quality: AcquisitionQuality | None = None

@dataclass(frozen=True, slots=True)
class SensoryChunk(Generic[T_co]):

    def __post_init__(self):
        _validate(self)
    id: UUID
    sensor_id: UUID
    capture_interval: EvidenceInterval
    payload: T_co

@dataclass(frozen=True, slots=True)
class AudioEvidenceSpan:

    def __post_init__(self):
        _validate(self)
    chunk_id: UUID
    registration: AudioRegistration
    start_frame: int
    stop_frame: int
    channel_ids: tuple[str, ...]

@dataclass(frozen=True, slots=True)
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

class DiscontinuityReason(Enum):
    MISSING_DATA = 'missing_data'
    INVALID_DATA = 'invalid_data'
    SOURCE_RESTART = 'source_restart'
    SOURCE_RECONFIGURATION = 'source_reconfiguration'
    SOURCE_UNAVAILABLE = 'source_unavailable'

@dataclass(frozen=True, slots=True)
class AudioDiscontinuityDetails:

    def __post_init__(self):
        _validate(self)
    registration: AudioRegistration
    channel_ids: tuple[str, ...]
    start_frame: int | None = None
    stop_frame: int | None = None
    gap_anchor_frame: int | None = None
    next_registration: AudioRegistration | None = None

@dataclass(frozen=True, slots=True)
class SensorDiscontinuity(Generic[T_co]):

    def __post_init__(self):
        _validate(self)
    id: UUID
    sensor_id: UUID
    detected_at: AgentTimestamp
    evidence_interval: EvidenceInterval
    reason: DiscontinuityReason
    details: T_co

class DetectorState(Enum):
    CREATED = 'created'
    ACTIVE = 'active'
    FAILED = 'failed'
    CLOSED = 'closed'

class DetectorError(Exception):
    pass

class DetectorConfigurationError(DetectorError):
    pass

class DetectorInputError(DetectorError):
    pass

class DetectorLifecycleError(DetectorError):
    pass

class DetectorProcessingError(DetectorError):
    pass

class DetectorResourceError(DetectorError):
    pass

class LocalAffectDetector(Protocol[P_contra, D_contra, Signal_co]):

    @property
    def detector_id(self) -> UUID:
        ...

    @property
    def sensor_id(self) -> UUID:
        ...

    @property
    def state(self) -> DetectorState:
        ...

    def start(self) -> DetectorResultBatch[Signal_co]:
        ...

    def process(self, chunk: SensoryChunk[P_contra]) -> DetectorResultBatch[Signal_co]:
        ...

    def notify_discontinuity(self, discontinuity: SensorDiscontinuity[D_contra]) -> DetectorResultBatch[Signal_co]:
        ...

    def close(self) -> DetectorResultBatch[Signal_co]:
        ...

def _integer(x):
    return type(x) is int and x >= 0

def _validate(value):
    # This high-volume record has the same checks as the generic path below.
    # Keep validation on every public construction; only avoid field reflection.
    if type(value) is AudioEvidenceSpan:
        if type(value.chunk_id) is not UUID:
            raise ValueError('chunk_id must be UUID')
        c = value.channel_ids
        if type(c) is not tuple or not c or any(type(x) is not str or not x for x in c) or len(set(c)) != len(c):
            raise ValueError('invalid channels')
        if type(value.registration) is not AudioRegistration:
            raise ValueError('invalid registration')
        if any(channel not in value.registration.channel_ids for channel in c):
            raise ValueError('unregistered channels')
        if not _integer(value.start_frame) or not _integer(value.stop_frame) or value.start_frame >= value.stop_frame:
            raise ValueError('invalid frame range')
        return
    from math import isfinite
    from dataclasses import fields
    n = type(value).__name__
    for f in fields(value):
        x = getattr(value, f.name)
        if f.name in ('id', 'sensor_id', 'detector_id', 'chunk_id') and type(x) is not UUID:
            raise ValueError(f.name + ' must be UUID')
    if n == 'EvidenceInterval':
        if type(value.status) is not TemporalStatus:
            raise ValueError('invalid temporal status')
        if value.status is TemporalStatus.UNSYNCHRONIZED:
            if any((x is not None for x in (value.started_at, value.ended_at, value.uncertainty_ns))):
                raise ValueError('unmapped boundaries must be None')
        elif not all((_integer(x) for x in (value.started_at, value.ended_at, value.uncertainty_ns))) or value.started_at > value.ended_at or (value.status is TemporalStatus.SYNCHRONIZED and value.uncertainty_ns != 0) or (value.status is TemporalStatus.ESTIMATED and value.uncertainty_ns == 0):
            raise ValueError('invalid mapped interval')
    if n in ('ClockStamp', 'AudioRegistration'):
        names = ('clock_id',) if n == 'ClockStamp' else ('source_id', 'session_id', 'epoch_id', 'clock_id')
        if any((type(getattr(value, k)) is not str or not getattr(value, k) for k in names)):
            raise ValueError('empty identity')
    if n == 'ClockStamp' and (not _integer(value.ns)):
        raise ValueError('invalid stamp')
    if n == 'AcquisitionQuality':
        if value.overflow is not None and type(value.overflow) is not bool:
            raise ValueError('invalid overflow')
        if any((x is not None and (not _integer(x)) for x in (value.reported_dropped_frames, value.reported_dropped_blocks))):
            raise ValueError('invalid loss count')
    if hasattr(value, 'channel_ids'):
        c = value.channel_ids
        if type(c) is not tuple or not c or any((type(x) is not str or not x for x in c)) or (len(set(c)) != len(c)):
            raise ValueError('invalid channels')
    if n == 'AudioRegistration' and (not _integer(value.sample_rate_hz) or not value.sample_rate_hz):
        raise ValueError('invalid rate')
    if n == 'InterleavedAudio' and type(value.samples) is not bytes:
        raise ValueError('immutable bytes required')
    if n == 'PlanarAudio' and (type(value.planes) is not tuple or len(value.planes) != len(value.channel_ids) or any((type(x) is not bytes for x in value.planes))):
        raise ValueError('immutable planes required')
    if n in ('AudioPayload', 'AudioEvidenceSpan', 'AudioDiscontinuityDetails'):
        if type(value.registration) is not AudioRegistration:
            raise ValueError('invalid registration')
        if n == 'AudioPayload' and type(value.audio) not in (InterleavedAudio, PlanarAudio):
            raise ValueError('invalid audio')
        c = value.audio.channel_ids if n == 'AudioPayload' else value.channel_ids
        if not set(c) <= set(value.registration.channel_ids):
            raise ValueError('unregistered channels')
        a, b = (value.start_frame, value.stop_frame)
        unknown = n == 'AudioDiscontinuityDetails' and a is None and (b is None)
        if not unknown and (not _integer(a) or not _integer(b) or a >= b):
            raise ValueError('invalid frame range')
        if n == 'AudioPayload':
            if type(value.audio) not in (InterleavedAudio, PlanarAudio):
                raise ValueError('invalid audio')
            sizes = [len(value.audio.samples) // len(c)] if type(value.audio) is InterleavedAudio else [len(x) for x in value.audio.planes]
            if any((x != 4 * (b - a) for x in sizes)) or (type(value.audio) is InterleavedAudio and len(value.audio.samples) != 4 * (b - a) * len(c)):
                raise ValueError('PCM length mismatch')
            if value.measured_start is not None and (type(value.measured_start) is not ClockStamp or value.measured_start.clock_id != value.registration.clock_id):
                raise ValueError('wrong measurement clock')
            if value.received_at is not None and type(value.received_at) is not ClockStamp:
                raise ValueError('invalid receipt')
            if value.quality is not None and type(value.quality) is not AcquisitionQuality:
                raise ValueError('invalid quality')
        if n == 'AudioDiscontinuityDetails':
            anchor = value.gap_anchor_frame
            if anchor is not None and (not _integer(anchor)):
                raise ValueError('invalid anchor')
            if value.next_registration is not None and (a is not None or b is not None or anchor is not None):
                raise ValueError('epoch transition cannot carry gap coordinates')
            if unknown and anchor is None and value.next_registration is None:
                raise ValueError('unknown gap requires anchor')
            if not unknown and anchor is not None and (anchor != a):
                raise ValueError('anchor mismatch')
    if n == 'SensoryChunk' and (type(value.capture_interval) is not EvidenceInterval or not _immutable(value.payload)):
        raise ValueError('validated interval and deeply immutable payload required')
    if n == 'AudioDiscontinuityDetails' and value.next_registration is not None:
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
    if n == 'SensorDiscontinuity' and (not _integer(value.detected_at) or type(value.reason) is not DiscontinuityReason or type(value.evidence_interval) is not EvidenceInterval or (not _immutable(value.details))):
        raise ValueError('invalid discontinuity')

def _immutable(x):
    from dataclasses import is_dataclass, fields
    if isinstance(x,Enum):return _immutable(x.value)
    if x is None or type(x) in (str, bytes, int, float, bool, UUID):
        return True
    if type(x) is tuple:
        return all((_immutable(v) for v in x))
    if is_dataclass(x) and x.__dataclass_params__.frozen:
        return all((_immutable(getattr(x, f.name)) for f in fields(x)))
    return False
