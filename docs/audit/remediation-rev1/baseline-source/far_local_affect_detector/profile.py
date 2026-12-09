"""Approved experimental digital profile. No human pain calibration."""
from dataclasses import dataclass, fields
from math import isfinite
from far_contracts import DetectorConfigurationError
__all__ = ['PowerResponse', 'MechanismSchedule', 'LevelProfile', 'FrequencyProfile', 'ConcentrationProfile', 'TransientProfile', 'SharpnessProfile', 'ExposureProfile', 'RecoveryProfile', 'StreamingAudioPainProfile', 'AudioPainResourceLimits']

def _finite(x):
    try:
        return type(x) in (int, float) and isfinite(x)
    except OverflowError:
        return False

@dataclass(frozen=True, slots=True)
class PowerResponse:
    onset: float
    saturation: float
    exponent: float

    def __post_init__(self):
        if any((not _finite(x) for x in (self.onset, self.saturation, self.exponent))) or self.saturation <= self.onset or (not 0 < self.exponent <= 8):
            raise DetectorConfigurationError('invalid power response')

    def __call__(self, x):
        if x <= self.onset:
            return 0.0
        if x >= self.saturation:
            return 1.0
        return ((x - self.onset) / (self.saturation - self.onset)) ** self.exponent

@dataclass(frozen=True, slots=True)
class MechanismSchedule:
    window_ns: int
    hop_ns: int

    def __post_init__(self):
        if any((type(x) is not int or x <= 0 for x in (self.window_ns, self.hop_ns))) or self.hop_ns > self.window_ns:
            raise DetectorConfigurationError('invalid schedule')

@dataclass(frozen=True, slots=True)
class LevelProfile:
    schedule: MechanismSchedule = MechanismSchedule(6000000, 2000000)
    response_dbfs: PowerResponse = PowerResponse(-15, -4.5, 1.6)

@dataclass(frozen=True, slots=True)
class FrequencyProfile:
    schedule: MechanismSchedule = MechanismSchedule(48000000, 12000000)
    analysis_min_hz: float = 100
    analysis_max_hz: float = 18000
    knots_hz_gain_db: tuple[tuple[float,float], ...] = ((100.0, 0.0), (700.0, 0.0), (2500.0, 5.0), (6000.0, 7.0), (14000.0, 2.0), (22000.0, 0.0))
    excess_power_response_dbfs: PowerResponse = PowerResponse(-24, -9, 1.3)
    level_gate_dbfs: PowerResponse = PowerResponse(-42, -21, 1)

@dataclass(frozen=True, slots=True)
class ConcentrationProfile:
    schedule: MechanismSchedule = MechanismSchedule(80000000, 20000000)
    analysis_min_hz: float = 100
    analysis_max_hz: float = 18000
    neighborhood_half_width_hz: float = 150
    level_gate_dbfs: PowerResponse = PowerResponse(-38, -17, 1)
    concentration_response: PowerResponse = PowerResponse(0.55, 0.9, 1.4)

@dataclass(frozen=True, slots=True)
class TransientProfile:
    schedule: MechanismSchedule = MechanismSchedule(1500000, 500000)
    crest_response_db: PowerResponse = PowerResponse(8, 19, 1.2)
    rise_response_db_per_s: PowerResponse = PowerResponse(2400, 10000, 1.3)
    peak_gate_amplitude: PowerResponse = PowerResponse(0.12, 0.72, 1.3)
    transformed_response: PowerResponse = PowerResponse(0.15, 0.85, 1.1)

@dataclass(frozen=True, slots=True)
class SharpnessProfile:
    schedule: MechanismSchedule = MechanismSchedule(16000000, 4000000)
    analysis_min_hz: float = 100
    analysis_max_hz: float = 18000
    ramp_low_hz: float = 3000
    ramp_high_hz: float = 12000
    level_gate_dbfs: PowerResponse = PowerResponse(-38, -17, 1)
    response: PowerResponse = PowerResponse(0.2, 0.7, 1.2)

@dataclass(frozen=True, slots=True)
class ExposureProfile:
    schedule: MechanismSchedule = MechanismSchedule(4000000, 4000000)
    load_response_dbfs: PowerResponse = PowerResponse(-45, -10, 1.1)
    accumulation_per_second: float = 0.1
    recovery_seconds: float = 35
    exposure_response: PowerResponse = PowerResponse(0.75, 2.5, 1.2)

@dataclass(frozen=True, slots=True)
class RecoveryProfile:
    short_gap_limit_ns: int = 150000000

@dataclass(frozen=True, slots=True)
class StreamingAudioPainProfile:
    measurement_mode: str = 'uncalibrated'
    channel_ids: tuple[str, ...] = ('ch0',)
    level: LevelProfile = LevelProfile()
    frequency: FrequencyProfile = FrequencyProfile()
    concentration: ConcentrationProfile = ConcentrationProfile()
    transient: TransientProfile = TransientProfile()
    sharpness: SharpnessProfile = SharpnessProfile()
    exposure: ExposureProfile = ExposureProfile()
    recovery: RecoveryProfile = RecoveryProfile()

    def __post_init__(self):
        if type(self.measurement_mode) is not str or self.measurement_mode != 'uncalibrated':
            raise DetectorConfigurationError('only uncalibrated mode supported')
        if type(self.channel_ids) is not tuple or not 1 <= len(self.channel_ids) <= 4 or any((type(c) is not str or not c for c in self.channel_ids)) or (len(set(self.channel_ids)) != len(self.channel_ids)):
            raise DetectorConfigurationError('invalid channels')
        expected = (LevelProfile, FrequencyProfile, ConcentrationProfile, TransientProfile, SharpnessProfile, ExposureProfile, RecoveryProfile)
        for name, cls in zip(('level', 'frequency', 'concentration', 'transient', 'sharpness', 'exposure', 'recovery'), expected):
            v = getattr(self, name)
            if type(v) is not cls:
                raise DetectorConfigurationError('wrong subprofile')
            for f in fields(v):
                x = getattr(v, f.name)
                if 'schedule' == f.name and type(x) is not MechanismSchedule:
                    raise DetectorConfigurationError('wrong schedule')
                if ('response' in f.name or 'gate' in f.name) and type(x) is not PowerResponse:
                    raise DetectorConfigurationError('wrong response')
                if type(x) is bool or (f.type in (float, int) and (not _finite(x))):
                    raise DetectorConfigurationError('nonfinite parameter')
        for v in (self.frequency, self.concentration, self.sharpness):
            if (v.schedule.window_ns*8000+500000000)//1000000000<2:
                raise DetectorConfigurationError('spectral Hann window needs at least two samples')
            if not 0 < v.analysis_min_hz < v.analysis_max_hz <= 22000:
                raise DetectorConfigurationError('invalid spectral domain')
        knots = self.frequency.knots_hz_gain_db
        if type(knots) is not tuple or not 2 <= len(knots) <= 32 or any((type(k) is not tuple or len(k) != 2 or any((not _finite(x) for x in k)) or (k[0] <= 0) or (not 0 <= k[1] <= 18) for k in knots)) or any((a[0] >= b[0] for a, b in zip(knots, knots[1:]))) or (knots[0][0] > self.frequency.analysis_min_hz) or (knots[-1][0] < self.frequency.analysis_max_hz):
            raise DetectorConfigurationError('invalid frequency curve')
        if not 0 < self.concentration.neighborhood_half_width_hz < (4000 - self.concentration.analysis_min_hz) / 4:
            raise DetectorConfigurationError('invalid concentration width')
        if not 0 <= self.sharpness.ramp_low_hz < self.sharpness.ramp_high_hz <= self.sharpness.analysis_max_hz:
            raise DetectorConfigurationError('invalid sharpness ramp')
        for v in (self.concentration.concentration_response, self.transient.peak_gate_amplitude, self.transient.transformed_response, self.sharpness.response):
            if not 0 <= v.onset < v.saturation <= 1:
                raise DetectorConfigurationError('invalid normalized response')
        for v in (self.level.response_dbfs, self.frequency.excess_power_response_dbfs, self.frequency.level_gate_dbfs, self.concentration.level_gate_dbfs, self.sharpness.level_gate_dbfs, self.exposure.load_response_dbfs):
            if not -200 <= v.onset < v.saturation <= 18:
                raise DetectorConfigurationError('invalid dBFS response')
        for v in (self.transient.crest_response_db, self.transient.rise_response_db_per_s):
            if not 0 <= v.onset < v.saturation:
                raise DetectorConfigurationError('invalid nonnegative response')
        if any((s.schedule.hop_ns * 8000 < 1000000000 for s in (self.level, self.frequency, self.concentration, self.transient, self.sharpness, self.exposure))):
            raise DetectorConfigurationError('subsample hop')
        e = self.exposure
        if not e.accumulation_per_second > 0 or not e.recovery_seconds > 0 or (not isfinite(e.accumulation_per_second * e.recovery_seconds)) or (not 0 < e.exposure_response.onset < e.exposure_response.saturation <= e.accumulation_per_second * e.recovery_seconds) or (e.schedule.window_ns != e.schedule.hop_ns):
            raise DetectorConfigurationError('invalid exposure')
        if type(self.recovery.short_gap_limit_ns) is not int or self.recovery.short_gap_limit_ns < 0:
            raise DetectorConfigurationError('invalid recovery')

@dataclass(frozen=True, slots=True)
class AudioPainResourceLimits:
    max_channels: int = 4
    max_input_duration_ns: int = 250000000
    max_raw_lookback_duration_ns: int = 100000000
    max_retained_chunk_records: int = 20000
    max_retained_source_spans: int = 40000
    max_discontinuity_ids: int = 4000
    max_states_per_operation: int = 8192
    max_batch_span_references: int = 1000000
    max_logical_state_bytes: int = 50331648
    max_identity_utf8_bytes: int = 192
    max_integer_bits: int = 128
    max_frequency_knots: int = 32

    def __post_init__(self):
        if any((type(getattr(self, f.name)) is not int or getattr(self, f.name) <= 0 for f in fields(self))) or self.max_channels > 4:
            raise DetectorConfigurationError('invalid resource limits')
