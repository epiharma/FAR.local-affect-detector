"""Shared clock and detector sensitivity contracts."""

from .clock import AgentDuration, AgentTimestamp, Clock
from .sensitivity import SensitivityControllable, SensitivityRange

__all__ = [
    "AgentDuration",
    "AgentTimestamp",
    "Clock",
    "SensitivityControllable",
    "SensitivityRange",
]

from .sensory import (
    TemporalStatus,
    EvidenceInterval,
    ClockStamp,
    AcquisitionQuality,
    AudioRegistration,
    InterleavedAudio,
    PlanarAudio,
    AudioPayload,
    SensoryChunk,
    AudioEvidenceSpan,
    LocalPainState,
    LocalBlissState,
    DetectorResultBatch,
    DiscontinuityReason,
    AudioDiscontinuityDetails,
    SensorDiscontinuity,
    DetectorState,
    DetectorError,
    DetectorConfigurationError,
    DetectorInputError,
    DetectorLifecycleError,
    DetectorProcessingError,
    DetectorResourceError,
)

__all__ += [
    "TemporalStatus",
    "EvidenceInterval",
    "ClockStamp",
    "AcquisitionQuality",
    "AudioRegistration",
    "InterleavedAudio",
    "PlanarAudio",
    "AudioPayload",
    "SensoryChunk",
    "AudioEvidenceSpan",
    "LocalPainState",
    "LocalBlissState",
    "DetectorResultBatch",
    "DiscontinuityReason",
    "AudioDiscontinuityDetails",
    "SensorDiscontinuity",
    "DetectorState",
    "DetectorError",
    "DetectorConfigurationError",
    "DetectorInputError",
    "DetectorLifecycleError",
    "DetectorProcessingError",
    "DetectorResourceError",
]
