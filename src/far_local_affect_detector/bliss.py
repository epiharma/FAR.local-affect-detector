"""Native Primary Local Bliss v1: restricted measured harmonic coherence.

Only the explicitly calibrated, normalized mono 48 kHz profile is supported.
This module owns detector mathematics and temporal qualification; it neither
reads Pain nor acquires experience. Public output remains LocalBlissState.
"""
from dataclasses import dataclass
import json
from math import gcd, isfinite
from uuid import UUID, uuid4, uuid5

import numpy as np

from far_contracts import (
    AudioDiscontinuityDetails, AudioPayload, AudioRegistration, DetectorConfigurationError,
    DetectorError, DetectorInputError, DetectorLifecycleError, DetectorProcessingError,
    DetectorResourceError, DetectorResultBatch, DetectorState, InterleavedAudio,
    LocalBlissState, SensoryChunk, SensorDiscontinuity, TemporalStatus,
)

__all__ = ['AudioBlissDetector', 'HarmonicCoherenceProfile', 'AudioBlissResourceLimits']

_RATE = 48_000
_N = 3_840
_NFFT = 4_096
_HOP = _N
_CRITERION = 'far.primary.local.bliss.harmonic-coherence.v1'
_NAMESPACE = UUID('25636033-e146-574d-a57b-f4dabba1bcea')


def _number(x):
    try:
        return type(x) in (float, int) and isfinite(x)
    except OverflowError:
        return False


@dataclass(frozen=True, slots=True)
class HarmonicCoherenceProfile:
    """Explicit source-bound calibration; numerical tuning, not affect policy."""
    calibrated_source_id: str
    channel_id: str = 'ch0'
    calibrated_band_power_floor: float = 1e-10
    coherence_onset: float = .35
    coherence_saturation: float = .80
    tube_lobes: float = 2.
    tube_relative: float = .01
    peak_floor_ratio: float = 4.

    def __post_init__(self):
        if any(type(x) is not str or not x or len(x.encode('utf8')) > 192
               for x in (self.calibrated_source_id, self.channel_id)):
            raise DetectorConfigurationError('explicit calibrated source and channel required')
        vals = (self.calibrated_band_power_floor, self.coherence_onset,
                self.coherence_saturation, self.tube_lobes, self.tube_relative,
                self.peak_floor_ratio)
        if not all(_number(x) for x in vals):
            raise DetectorConfigurationError('finite profile parameters required')
        if not (0 < self.calibrated_band_power_floor < 1 and
                0 <= self.coherence_onset < self.coherence_saturation <= 1 and
                1.5 <= self.tube_lobes <= 3 and .005 <= self.tube_relative <= .02 and
                1 < self.peak_floor_ratio <= 32):
            raise DetectorConfigurationError('unsupported calibration domain')


@dataclass(frozen=True, slots=True)
class AudioBlissResourceLimits:
    max_input_duration_ns: int = 250_000_000
    max_states_per_operation: int = 16
    max_fragments_per_window: int = 80
    max_identity_utf8_bytes: int = 192
    max_integer_bits: int = 128

    def __post_init__(self):
        limits = (self.max_input_duration_ns, self.max_states_per_operation,
                  self.max_fragments_per_window, self.max_identity_utf8_bytes, self.max_integer_bits)
        if not all(type(v) is int and v > 0 for v in limits):
            raise DetectorConfigurationError('positive strict integer limits required')
        if not (self.max_input_duration_ns <= 250_000_000 and self.max_states_per_operation <= 16
                and self.max_fragments_per_window <= 80 and self.max_identity_utf8_bytes <= 192
                and self.max_integer_bits <= 128):
            raise DetectorConfigurationError('above supported profile resource bounds')


@dataclass(frozen=True, slots=True)
class _Candidate:
    fundamental: float
    indices: tuple[int, ...]
    peak_frequencies: tuple[float, ...]
    coherence: float
    harmonic_energy_fraction: float
    bandwidth_fraction: float


@dataclass(frozen=True, slots=True)
class _Frame:
    band_power: float
    coherence: float
    intensity: float
    candidates: tuple[_Candidate, ...]


class _HarmonicEvaluator:
    """Fixed-grid FFT/tube calculation; memory and work bounded by the profile."""
    def __init__(self, profile):
        self.profile = profile
        self.window = .5 - .5*np.cos(2*np.pi*np.arange(_N)/_N)
        self.freq = np.fft.rfftfreq(_NFFT, 1/_RATE)
        self.band = np.flatnonzero((self.freq >= 80) & (self.freq <= 6000))
        self.f = self.freq[self.band]
        self.fundamentals = np.arange(80., 801., 5.)
        self.harmonics = np.arange(1, 13)
        centers = self.fundamentals[:, None]*self.harmonics
        half_widths = np.maximum(profile.tube_lobes*_RATE/_N,
                                  profile.tube_relative*centers)
        applicable = centers <= 6000
        self.left = np.searchsorted(self.f, centers-half_widths, side='left')
        self.right = np.searchsorted(self.f, centers+half_widths, side='right')
        self.right = np.where(applicable, self.right, self.left)
        self.applicable = applicable & (self.right > self.left)
        # Disallow both geometrically overlapping tubes and overlapping counted bins.
        conflict = ((centers[:, :-1]+half_widths[:, :-1] >=
                     centers[:, 1:]-half_widths[:, 1:]) |
                    (self.right[:, :-1] > self.left[:, 1:]))
        self.resolved = ~np.any(conflict & applicable[:, :-1] & applicable[:, 1:], axis=1)
        self.widths = np.where(self.applicable, self.right-self.left, 0)
        self.coverage = self.widths.sum(axis=1)/len(self.f)
        width = int(self.widths.max())
        gather = self.left[..., None]+np.arange(width)
        self.gather_valid = self.applicable[..., None] & (gather < self.right[..., None])
        self.gather = np.minimum(gather, len(self.band)-1)
        self.energy_scale = 2/(_NFFT*np.dot(self.window, self.window))
        # Main lobe is ~2*fs/N on either side. Measure adjacent floor outside it
        # on three successive FFT bins per side, not at neighboring leakage bins.
        self.floor_offset = int(np.ceil((2*_RATE/_N)/(_RATE/_NFFT)))
        k = self.band
        offsets = np.arange(self.floor_offset, self.floor_offset+3)
        self.floor_indices = np.clip(np.c_[k[:, None]-offsets, k[:, None]+offsets],
                                     0, len(self.freq)-1)
        self.tie_atol = 1e-12

    def evaluate(self, samples):
        x = np.asarray(samples, dtype=np.float64)
        if x.shape != (_N,) or not np.isfinite(x).all() or np.any(np.abs(x) >= 1):
            raise DetectorInputError('complete finite unclipped 80 ms frame required')
        z = np.fft.rfft((x-x.mean())*self.window, n=_NFFT)
        energy = np.abs(z)**2*self.energy_scale
        e = energy[self.band]
        total = float(e.sum())
        if not isfinite(total):
            raise DetectorProcessingError('nonfinite FFT band power')
        if total <= self.profile.calibrated_band_power_floor:
            return _Frame(total, 0., 0., ())
        p = e/total
        prefix = np.r_[0., np.cumsum(p)]
        tube_mass = prefix[self.right]-prefix[self.left]
        k = self.band
        local = (energy[k] > energy[k-1]) & (energy[k] >= energy[k+1])
        adjacent = np.max(energy[self.floor_indices], axis=1)
        # A peak must be prominent above adjacent physical sidelobe floor.
        # The candidate's .02 support gate applies to the whole harmonic tube,
        # not to individual peak bins; don't impose an extra intensity gate.
        prominent = local & (energy[k] > self.profile.peak_floor_ratio*adjacent)
        peak_hits = prominent[self.gather] & self.gather_valid
        peak_count = peak_hits.sum(axis=2)
        peak_bin = self.gather[np.indices(self.left.shape)[0],
                               np.indices(self.left.shape)[1], np.argmax(peak_hits, axis=2)]
        present = self.applicable & (tube_mass >= .02) & (peak_count == 1)
        # Owner requires at least three overtones, not counting the required
        # observed fundamental. The all-present-indices GCD is one with h=1.
        eligible = (self.resolved & (self.coverage < 1.) & present[:, 0] &
                    (present[:, 1:].sum(axis=1) >= 3))
        # A tube containing material mass with ambiguous multiple prominent
        # peaks must not be used to manufacture a qualified candidate.
        eligible &= ~np.any(self.applicable & (tube_mass >= .02) & (peak_count > 1), axis=1)
        qualified = np.flatnonzero(eligible)
        if not len(qualified):
            return _Frame(total, 0., 0., ())
        h = np.where(self.applicable, tube_mass, 0.).sum(axis=1)
        v = self.coverage
        c = np.zeros_like(v)
        c[qualified] = np.clip((h[qualified]-v[qualified])/(1-v[qualified]), 0, 1)
        candidates = []
        best = float(c[qualified].max())
        for row in qualified[np.isclose(c[qualified], best, rtol=0., atol=self.tie_atol)]:
            indices = tuple(int(i) for i in self.harmonics[present[row]])
            if gcd(*indices) != 1:
                continue
            candidates.append(_Candidate(float(self.fundamentals[row]), indices,
                              tuple(float(i) for i in self.f[peak_bin[row][present[row]]]),
                              float(c[row]), float(h[row]), float(v[row])))
        if not candidates:
            return _Frame(total, 0., 0., ())
        intensity = float(np.clip((best-self.profile.coherence_onset)/
                                   (self.profile.coherence_saturation-self.profile.coherence_onset), 0, 1))
        return _Frame(total, best, intensity, tuple(candidates))


def _compatible(previous, current):
    """Same structural interpretation within a one-grid-step fundamental drift."""
    return any(a.indices == b.indices and abs(a.fundamental-b.fundamental) <= 5.
               and all(abs(x-y) <= max(2*_RATE/_N, h*5.)
                       for h, x, y in zip(a.indices, a.peak_frequencies, b.peak_frequencies))
               for a in previous.candidates for b in current.candidates)


def bliss_assessment_id(*, detector_id, sensor_id, timeline_id, registration,
                        frame_start, frame_end, raw_ids):
    """Private positive-assessment identity shared with native provenance validation.

    No original observations are inferred by this helper. The producer uses
    actual complete support; the consumer must independently verify it.
    """
    if not (all(type(v) is UUID for v in (detector_id, sensor_id, timeline_id)) and
            type(registration) is AudioRegistration and type(frame_start) is int and
            type(frame_end) is int and 0 <= frame_start and frame_end-frame_start == 2*_N and
            type(raw_ids) is tuple and 1 <= len(raw_ids) <= 160 and
            all(type(v) is UUID for v in raw_ids) and len(set(raw_ids)) == len(raw_ids)):
        raise ValueError('invalid two-window support identity')
    name = json.dumps([
        _CRITERION, str(detector_id), str(sensor_id), str(timeline_id),
        registration.source_id, registration.session_id, registration.epoch_id,
        registration.clock_id, registration.sample_rate_hz, registration.channel_ids,
        frame_start, frame_end, [str(value) for value in raw_ids]],
        ensure_ascii=True, separators=(',', ':'))
    return uuid5(_NAMESPACE, name)


@dataclass(frozen=True, slots=True)
class _Observation:
    frame: _Frame
    start: int
    end: int
    started_at: int
    ended_at: int
    spans: tuple  # immutable (original chunk UUID, sample start, sample end)


@dataclass(frozen=True, slots=True)
class _Support:
    assessment_id: UUID
    detected_at: int
    registration: AudioRegistration
    windows: tuple[_Observation, ...]
    reason: str


class AudioBlissDetector:
    """Synchronous native detector; externally serialized, finite-session state."""
    criterion = _CRITERION

    def __init__(self, *, sensor_id, detector_id, clock, profile, limits=None):
        if type(sensor_id) is not UUID or type(detector_id) is not UUID:
            raise DetectorConfigurationError('UUID identities required')
        if type(profile) is not HarmonicCoherenceProfile:
            raise DetectorConfigurationError('explicit calibrated profile required')
        self._limits = AudioBlissResourceLimits() if limits is None else limits
        if type(self._limits) is not AudioBlissResourceLimits:
            raise DetectorConfigurationError('typed limits required')
        profile.__post_init__()
        self._limits.__post_init__()
        if not callable(getattr(clock, 'now', None)) or type(getattr(clock, 'timeline_id', None)) is not UUID:
            raise DetectorConfigurationError('read-only Clock required')
        self._sensor_id, self._detector_id = sensor_id, detector_id
        self._clock, self._timeline = clock, clock.timeline_id
        self._profile = profile
        self._state = DetectorState.CREATED
        self._registration = None
        self._last_time = 0
        self._cursor = None
        self._capture_origin = None
        self._buffer = np.empty(_N, dtype=np.float32)
        self._filled = 0
        self._frame_start = None
        self._spans = []
        self._previous = None
        self._last_support = ()
        self._evaluator = _HarmonicEvaluator(profile)

    @property
    def sensor_id(self): return self._sensor_id

    @property
    def detector_id(self): return self._detector_id

    @property
    def clock(self): return self._clock

    @property
    def profile(self): return self._profile

    @property
    def limits(self): return self._limits

    @property
    def state(self): return self._state

    def _active(self):
        if self.state is not DetectorState.ACTIVE:
            raise DetectorLifecycleError('operation requires ACTIVE')

    def _resource(self, condition, message):
        if not condition:
            raise DetectorResourceError(message)

    def _now(self):
        t = self.clock.now()
        if self.clock.timeline_id != self._timeline or type(t) is not int or t < self._last_time:
            raise DetectorProcessingError('invalid authoritative Clock')
        self._resource(t.bit_length() <= self.limits.max_integer_bits, 'timestamp bound')
        self._last_time = t
        return t

    def _fail(self, error):
        self._state = DetectorState.FAILED
        if isinstance(error, DetectorError):
            raise error
        raise DetectorProcessingError(str(error)) from error

    def _check_registration(self, r):
        if type(r) is not AudioRegistration:
            raise DetectorInputError('shared audio registration required')
        r.__post_init__()
        if (r.source_id != self.profile.calibrated_source_id or
                r.sample_rate_hz != _RATE or r.channel_ids != (self.profile.channel_id,)):
            raise DetectorInputError('unsupported/unqualified source, sample rate or channel profile')
        self._resource(all(len(v.encode('utf8')) <= self.limits.max_identity_utf8_bytes
                           for v in (r.source_id, r.session_id, r.epoch_id, r.clock_id, *r.channel_ids)),
                       'registration identity bound')

    def start(self):
        if self.state is not DetectorState.CREATED:
            raise DetectorLifecycleError('start requires CREATED')
        try:
            self._now()
            self._state = DetectorState.ACTIVE
            return DetectorResultBatch(())
        except Exception as error:
            self._fail(error)

    def _reset(self, cursor):
        self._cursor = cursor
        self._capture_origin = None
        self._filled = 0
        self._frame_start = None
        self._spans.clear()
        self._previous = None

    def _emit(self, intensity, windows, reason, output, support):
        self._resource(len(output) < self.limits.max_states_per_operation, 'output capacity')
        identity = uuid4()
        if intensity is not None and intensity > 0:
            raw_ids = tuple(dict.fromkeys(span[0] for observation in windows for span in observation.spans))
            identity = bliss_assessment_id(detector_id=self.detector_id, sensor_id=self.sensor_id,
                           timeline_id=self._timeline, registration=self._registration,
                           frame_start=windows[0].start, frame_end=windows[-1].end, raw_ids=raw_ids)
        state = LocalBlissState(identity, self.sensor_id, self.detector_id, self._now(), intensity)
        output.append(state)
        support.append(_Support(state.id, state.detected_at, self._registration, windows, reason))

    def _preflight(self, chunk):
        try:
            if type(chunk) is not SensoryChunk or type(chunk.payload) is not AudioPayload:
                raise ValueError('shared audio chunk required')
            chunk.__post_init__()
            p = chunk.payload
            p.__post_init__()
            p.audio.__post_init__()
            if chunk.sensor_id != self.sensor_id:
                raise ValueError('foreign logical sensor')
            self._check_registration(p.registration)
            if p.audio.channel_ids != (self.profile.channel_id,):
                raise ValueError('missing monitored channel')
            if self._registration is not None and p.registration != self._registration:
                raise ValueError('registration change requires explicit transition')
            if self._cursor is not None and p.start_frame < self._cursor:
                raise ValueError('replayed or overlapping frame coordinates')
            if (any(s[0] == chunk.id for s in self._spans) or
                    self._previous is not None and any(s[0] == chunk.id for s in self._previous.spans)):
                raise ValueError('reused original observation identity in support')
        except (ValueError, TypeError, AttributeError) as error:
            raise DetectorInputError(str(error)) from error
        self._resource((p.stop_frame-p.start_frame)*1_000_000_000 <=
                       self.limits.max_input_duration_ns*_RATE, 'input duration capacity')
        self._resource(all(v.bit_length() <= self.limits.max_integer_bits
                           for v in (p.start_frame, p.stop_frame)), 'frame coordinate bound')

    def process(self, chunk):
        self._active()
        self._preflight(chunk)
        output, support = [], []
        try:
            p = chunk.payload
            if self._registration is None:
                self._registration = p.registration
            if self._cursor is None:
                self._cursor = p.start_frame
            if p.start_frame != self._cursor:
                self._reset(p.start_frame)
                self._emit(None, (), 'frame_gap', output, support)
            interval = chunk.capture_interval
            # This restricted profile requires exactly synchronized capture
            # endpoints corresponding to the original sample coordinates.
            # Never infer time alignment from detector receipt timestamps.
            coordinates = (p.start_frame*1_000_000_000//_RATE,
                           p.stop_frame*1_000_000_000//_RATE)
            if (interval.status is not TemporalStatus.SYNCHRONIZED or
                    interval.uncertainty_ns != 0 or
                    interval.ended_at-interval.started_at != coordinates[1]-coordinates[0]):
                self._reset(p.stop_frame)
                self._emit(None, (), 'unqualified_capture_timing', output, support)
                self._last_support = tuple(support)
                return DetectorResultBatch(tuple(output))
            origin = interval.started_at-coordinates[0]
            self._resource(all(v.bit_length() <= self.limits.max_integer_bits
                               for v in (interval.started_at, interval.ended_at, origin)),
                           'capture timestamp bound')
            if self._capture_origin is not None and origin != self._capture_origin:
                self._reset(p.stop_frame)
                self._emit(None, (), 'capture_timing_discontinuity', output, support)
                self._last_support = tuple(support)
                return DetectorResultBatch(tuple(output))
            self._capture_origin = origin
            q = p.quality
            if q is not None and (q.overflow or q.reported_dropped_frames or q.reported_dropped_blocks):
                self._reset(p.stop_frame)
                self._emit(None, (), 'reported_quality_loss', output, support)
                self._last_support = tuple(support)
                return DetectorResultBatch(tuple(output))
            raw = p.audio.samples if type(p.audio) is InterleavedAudio else p.audio.planes[0]
            x = np.frombuffer(raw, dtype=np.float32)
            if not np.isfinite(x).all() or np.any(np.abs(x) >= 1):
                # Clipping or unreliable normalization makes this whole
                # received interval unqualified. Never turn it into zero.
                self._reset(p.stop_frame)
                self._emit(None, (), 'invalid_or_clipped_input', output, support)
                self._last_support = tuple(support)
                return DetectorResultBatch(tuple(output))
            offset = 0
            while offset < len(x):
                if not self._filled:
                    self._frame_start = p.start_frame+offset
                length = min(_N-self._filled, len(x)-offset)
                self._resource(len(self._spans) < self.limits.max_fragments_per_window,
                               'window original-fragment capacity')
                self._spans.append((chunk.id, p.start_frame+offset, p.start_frame+offset+length))
                self._buffer[self._filled:self._filled+length] = x[offset:offset+length]
                offset += length
                self._filled += length
                if self._filled != _N:
                    continue
                measurement = self._evaluator.evaluate(self._buffer)
                current = _Observation(measurement, self._frame_start, self._frame_start+_N,
                                       origin+self._frame_start*1_000_000_000//_RATE,
                                       origin+(self._frame_start+_N)*1_000_000_000//_RATE,
                                       tuple(self._spans))
                previous = self._previous
                if measurement.intensity == 0:
                    self._emit(0., (current,), 'complete_no_positive_basis', output, support)
                    self._previous = None
                elif (previous is not None and previous.end == current.start and
                      previous.ended_at == current.started_at and _compatible(previous.frame, measurement)):
                    # Current-window M(C) is the published magnitude; prior
                    # window gates persistence, never changes the formula.
                    self._emit(measurement.intensity, (previous, current),
                               'two_compatible_distinct_windows', output, support)
                    self._previous = current
                else:
                    self._emit(None, (current,), 'insufficient_persistence', output, support)
                    self._previous = current
                self._filled = 0
                self._spans.clear()
                self._frame_start = None
            self._cursor = p.stop_frame
            self._last_support = tuple(support)
            return DetectorResultBatch(tuple(output))
        except Exception as error:
            self._fail(error)

    def notify_discontinuity(self, value):
        self._active()
        try:
            if (type(value) is not SensorDiscontinuity or value.sensor_id != self.sensor_id or
                    type(value.details) is not AudioDiscontinuityDetails):
                raise ValueError('shared matching discontinuity required')
            value.__post_init__()
            d = value.details
            d.__post_init__()
            self._check_registration(d.registration)
            if self._registration is not None and d.registration != self._registration:
                raise ValueError('stale registration')
            if self.profile.channel_id not in d.channel_ids:
                raise ValueError('discontinuity lacks monitored channel')
            if d.next_registration is not None:
                self._check_registration(d.next_registration)
                if self._registration is None:
                    raise ValueError('explicit transition requires current registration')
                cursor = None
            else:
                start = d.start_frame if d.start_frame is not None else d.gap_anchor_frame
                cursor = d.stop_frame if d.stop_frame is not None else start
                if self._cursor is not None and start != self._cursor:
                    raise ValueError('discontinuity does not match received frontier')
                self._resource(all(v.bit_length() <= self.limits.max_integer_bits
                                   for v in (start, cursor, value.detected_at)), 'gap coordinate bound')
        except (ValueError, TypeError, AttributeError) as error:
            raise DetectorInputError(str(error)) from error
        output, support = [], []
        try:
            self._registration = d.next_registration or d.registration
            self._reset(cursor)
            self._emit(None, (), 'source_discontinuity', output, support)
            self._last_support = tuple(support)
            return DetectorResultBatch(tuple(output))
        except Exception as error:
            self._fail(error)

    def close(self):
        if self.state is DetectorState.CLOSED:
            return DetectorResultBatch(())
        output, support = [], []
        try:
            if self.state is DetectorState.ACTIVE and self._registration is not None:
                self._emit(None, (), 'source_terminated', output, support)
            self._reset(None)
            self._registration = None
            self._last_support = tuple(support)
            self._state = DetectorState.CLOSED
            return DetectorResultBatch(tuple(output))
        except Exception as error:
            self._fail(error)
