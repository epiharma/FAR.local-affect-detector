"""Synchronous experimental streaming state detector; no transport or workers."""
from dataclasses import dataclass, field
from heapq import heapify, heappop, heappush
from math import exp, expm1, log10, log1p, isfinite, fsum
from uuid import UUID, uuid4
import numpy as np
from far_contracts import (
    AudioDiscontinuityDetails, DetectorResultBatch, LocalPainState, AudioPayload, AudioRegistration,
    Clock, DetectorConfigurationError, DetectorError, DetectorInputError,
    DetectorLifecycleError, DetectorProcessingError, DetectorResourceError,
    DetectorState, DiscontinuityReason, InterleavedAudio,
    SensoryChunk, SensorDiscontinuity, TemporalStatus,
)
from .contracts import _MechanismId as MechanismId, _Contribution
from .profile import StreamingAudioPainProfile, AudioPainResourceLimits
from ._spectral import spectrum, concentration


@dataclass
class _Lane:
    cursor: int = 0
    origin: int = 0
    raw: list = field(default_factory=list)
    run: int = 0
    steps: dict = field(default_factory=dict)
    previous: tuple | None = None
    exposure: float = 0.0
    unavailable: bool = False
    gap_start: int | None = None
    gap_stop: int | None = None
    reset: bool = False
    started: bool = False
    exposure_end: int | None = None

class AudioPainDetector:
    """Externally serialized, finite-session experimental Audio Pain stream.

    Input/lifecycle rejection preserves state. A failure after mutation makes
    the instance FAILED; close then performs cleanup without replay.
    """

    def __init__(self, *, sensor_id: UUID, detector_id: UUID, clock: Clock,
                 profile: StreamingAudioPainProfile | None = None,
                 limits: AudioPainResourceLimits | None = None) -> None:
        if type(sensor_id) is not UUID or type(detector_id) is not UUID:
            raise DetectorConfigurationError('UUID identities required')
        self._profile = StreamingAudioPainProfile() if profile is None else profile
        self._limits = AudioPainResourceLimits() if limits is None else limits
        if type(self.profile) is not StreamingAudioPainProfile or type(self.limits) is not AudioPainResourceLimits:
            raise DetectorConfigurationError('typed configuration required')
        self.profile.__post_init__()
        self.limits.__post_init__()
        if not callable(getattr(clock, 'now', None)) or type(getattr(clock, 'timeline_id', None)) is not UUID:
            raise DetectorConfigurationError('read-only Clock required')
        if len(self.profile.channel_ids) > self.limits.max_channels or len(self.profile.frequency.knots_hz_gain_db) > self.limits.max_frequency_knots:
            raise DetectorConfigurationError('configuration exceeds limits')
        self._specs = {m: getattr(self.profile, m.value) for m in MechanismId}
        if any((s.schedule.window_ns > self.limits.max_raw_lookback_duration_ns for s in self._specs.values())):
            raise DetectorConfigurationError('insufficient lookback limit')
        if any((len(c.encode()) > self.limits.max_identity_utf8_bytes for c in self.profile.channel_ids)):
            raise DetectorConfigurationError('channel identity capacity')
        self._sensor_id = sensor_id
        self._detector_id = detector_id
        self._clock = clock
        self._timeline = clock.timeline_id
        self._state = DetectorState.CREATED
        self._last_time = 0
        self._registration = None
        self._lanes = {}
        self._values = {}
        self._frontier = 0
        self._registration_charge = 0

    @property
    def sensor_id(self) -> UUID:
        return self._sensor_id

    @property
    def detector_id(self) -> UUID:
        return self._detector_id

    @property
    def clock(self) -> Clock:
        return self._clock

    @property
    def state(self) -> DetectorState:
        return self._state

    @property
    def profile(self) -> StreamingAudioPainProfile:
        return self._profile

    @property
    def limits(self) -> AudioPainResourceLimits:
        return self._limits

    def _active(self):
        if self.state is not DetectorState.ACTIVE:
            raise DetectorLifecycleError('operation requires ACTIVE')

    def _now(self):
        t = self.clock.now()
        if self.clock.timeline_id != self._timeline or type(t) is not int or t < self._last_time:
            raise DetectorProcessingError('invalid authoritative clock')
        self._resource(t.bit_length() <= self.limits.max_integer_bits, 'Clock timestamp capacity')
        self._last_time = t
        return t

    def _registration_preflight(self, r):
        if type(r) is not AudioRegistration:
            raise DetectorInputError('shared registration required')
        r.__post_init__()
        if r.sample_rate_hz not in (8000, 16000, 24000, 44100, 48000, 96000) or not set(self.profile.channel_ids) <= set(r.channel_ids):
            raise DetectorInputError('unsupported registration')
        for spec in (self.profile.frequency,self.profile.concentration,self.profile.sharpness):
            if min(spec.analysis_max_hz,r.sample_rate_hz/2)<=spec.analysis_min_hz:
                raise DetectorInputError('spectral domain is unobservable at this rate')
        spec=self.profile.concentration
        if min(spec.analysis_max_hz,r.sample_rate_hz/2)-spec.analysis_min_hz<=max(600,4*spec.neighborhood_half_width_hz):
            raise DetectorInputError('insufficient observable concentration bandwidth')
        L = self.limits
        self._resource(len(r.channel_ids) <= L.max_channels, 'channel capacity')
        self._resource(r.sample_rate_hz.bit_length() <= L.max_integer_bits, 'integer capacity')
        for v in (r.source_id, r.session_id, r.epoch_id, r.clock_id, *r.channel_ids):
            self._resource(len(v.encode()) <= L.max_identity_utf8_bytes, 'identity capacity')
        self._resource(self._registration_size(r)<=L.max_logical_state_bytes,'registration metadata capacity')

    @staticmethod
    def _registration_size(r):
        return 1024+sum(128+4*len(v) for v in (r.source_id,r.session_id,r.epoch_id,r.clock_id,*r.channel_ids))

    def start(self) -> DetectorResultBatch[LocalPainState]:
        if self.state is not DetectorState.CREATED:
            raise DetectorLifecycleError('start requires CREATED')
        try:
            self._now()
            self._state = DetectorState.ACTIVE
            return DetectorResultBatch(())
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e,DetectorError):raise
            raise DetectorProcessingError(str(e)) from e

    def _resource(self, condition, message):
        if not condition:
            raise DetectorResourceError(message)

    def _preflight(self, chunk):
        try:
            if type(chunk) is not SensoryChunk or type(chunk.payload) is not AudioPayload:
                raise ValueError('shared audio chunk required')
            chunk.__post_init__()
            p = chunk.payload
            p.__post_init__()
            p.registration.__post_init__()
            p.audio.__post_init__()
            if chunk.sensor_id != self.sensor_id:
                raise ValueError('wrong sensor')
            if chunk.capture_interval.status is not TemporalStatus.UNSYNCHRONIZED:
                raise ValueError('initial scope requires unsynchronized capture')
            r = p.registration
            self._registration_preflight(r)
            if self._registration:
                old = self._registration
                if r.source_id != old.source_id:
                    raise ValueError('new physical source requires new instance')
                if (r.session_id, r.epoch_id) == (old.session_id, old.epoch_id) and r != old:
                    raise ValueError('same epoch changed metadata')
                if r != old:
                    raise ValueError('epoch change requires explicit transition notification')
                if r == old and any((p.start_frame < self._lanes[c].cursor for c in p.audio.channel_ids if c in self._lanes)):
                    raise ValueError('reordered or overlapping channel input')
        except (ValueError, TypeError, AttributeError) as e:
            raise DetectorInputError(str(e)) from e
        L = self.limits
        self._resource(len(r.channel_ids) <= L.max_channels, 'channel capacity')
        self._resource((p.stop_frame - p.start_frame) * 1000000000 <= L.max_input_duration_ns * r.sample_rate_hz, 'input duration capacity')
        for v in (p.start_frame, p.stop_frame, r.sample_rate_hz):
            self._resource(v.bit_length() <= L.max_integer_bits, 'integer capacity')
        for stamp in (p.measured_start, p.received_at):
            if stamp is not None:
                self._resource(stamp.ns.bit_length() <= L.max_integer_bits and len(stamp.clock_id.encode()) <= L.max_identity_utf8_bytes, 'stamp capacity')
        if p.quality:
            for v in (p.quality.reported_dropped_frames, p.quality.reported_dropped_blocks):
                if v is not None:
                    self._resource(v.bit_length() <= L.max_integer_bits, 'quality integer capacity')
        for v in (r.source_id, r.session_id, r.epoch_id, r.clock_id, *r.channel_ids):
            self._resource(len(v.encode()) <= L.max_identity_utf8_bytes, 'identity capacity')

    def _bind(self, r):
        self._registration = r
        self._registration_charge = self._registration_size(r)
        self._frontier = 0
        self._values = {}
        self._lanes = {c: _Lane(steps={m: 0 for m in MechanismId}) for c in self.profile.channel_ids}
    def _evaluate(self, c, m, a, b):
        lane = self._lanes[c]
        spec = self._specs[m]
        r = self._registration
        rate = r.sample_rate_hz
        x = np.asarray(lane.raw[a - lane.origin:b - lane.origin], dtype=np.float64)
        rms = float(np.sqrt(np.dot(x, x) / len(x)))
        level = 20 * log10(max(rms, 1e-12))
        peak = float(np.max(np.abs(x)))
        if m is MechanismId.LEVEL:
            v = spec.response_dbfs(level)
        elif m is MechanismId.TRANSIENT:
            crest = 20 * log10(max(peak, 1e-12) / max(rms, 1e-12))
            z = spec.crest_response_db(max(crest, 0))
            if lane.previous:
                prev, mid = lane.previous
                dt = ((a + b) - mid) / (2 * rate)
                z = max(z, spec.rise_response_db_per_s(max(0, (level - prev) / dt)))
            lane.previous = (level, a + b)
            v = spec.transformed_response(z * spec.peak_gate_amplitude(peak))
        elif m is MechanismId.EXPOSURE:
            load = spec.load_response_dbfs(level)
            dt = (b - a) / rate
            E = lane.exposure
            lane.exposure = exp(-dt / spec.recovery_seconds) * E + spec.accumulation_per_second * spec.recovery_seconds * load * -expm1(-dt / spec.recovery_seconds)
            lane.exposure_end = b
            v = spec.exposure_response(lane.exposure)
        else:
            f, q = spectrum(x, rate, spec.analysis_min_hz, spec.analysis_max_hz)
            total = float(q.sum())
            if m is MechanismId.FREQUENCY:
                knots = np.asarray(spec.knots_hz_gain_db,dtype=np.float64)
                g = np.interp(np.log2(f), np.log2(knots[:, 0]), knots[:, 1])
                power = float(np.sum(np.maximum(10 ** (g / 10) - 1, 0) * q))
                v = spec.excess_power_response_dbfs(10 * log10(max(power, 1e-24))) * spec.level_gate_dbfs(level)
            elif m is MechanismId.CONCENTRATION:
                t = concentration(f, q, spec.neighborhood_half_width_hz, spec.analysis_min_hz, min(spec.analysis_max_hz, rate / 2))
                v = spec.concentration_response(t * spec.level_gate_dbfs(level))
            else:
                h = 0 if total <= 1e-24 else float(np.dot(q, np.clip((f - spec.ramp_low_hz) / (spec.ramp_high_hz - spec.ramp_low_hz), 0, 1)) / total)
                v = spec.response(h * spec.level_gate_dbfs(level))
        if not isfinite(v) or not 0 <= v <= 1:
            raise DetectorProcessingError('invalid intensity')
        lane.steps[m] += 1
        until = self._due(lane, m)
        self._values[m, c] = _Contribution(float(v), until)
        return self._snapshot(b)

    def _due(self, lane, m):
        spec = self._specs[m]
        F = self._registration.sample_rate_hz
        N = max(1, (spec.schedule.window_ns * F + 500000000) // 1000000000)
        return lane.run + N + lane.steps.get(m, 0) * spec.schedule.hop_ns * F // 1000000000

    def _snapshot(self, end):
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


    def _drain(self, ends, output):
        # One ready item per channel/mechanism, with the original tie order.
        # Rebuild at every drain boundary, so gaps/epochs need no cache repair.
        ready = []
        for j, (c, lane) in enumerate(self._lanes.items()):
            for i, m in enumerate(MechanismId):
                end = self._due(lane, m)
                if end <= ends.get(c, lane.cursor):
                    ready.append((end, i, j, c, m))
        heapify(ready)
        while ready:
            end, i, j, c, m = heappop(ready)
            lane = self._lanes[c]
            N = max(1, (self._specs[m].schedule.window_ns * self._registration.sample_rate_hz + 500000000) // 1000000000)
            start = (lane.run if lane.exposure_end is None else lane.exposure_end) if m is MechanismId.EXPOSURE else end - N
            output.append(self._evaluate(c, m, start, end))
            self._check_limits(output)
            following = self._due(lane, m)
            if following <= ends.get(c, lane.cursor):
                heappush(ready, (following, i, j, c, m))

    def _check_limits(self, output):
        L=self.limits
        self._resource(len(output)<=L.max_states_per_operation,'output capacity')
        rate=self._registration.sample_rate_hz if self._registration else 96000
        window=max(s.schedule.window_ns for s in self._specs.values())*rate//1000000000+1
        fft=1<<(window-1).bit_length()
        integer_bytes=32+4*((L.max_integer_bits+93)//30)
        size=32768+self._registration_charge+96*fft+64*window+sum(len(l.raw)*64+4096+32*integer_bytes for l in self._lanes.values())+(512+2*integer_bytes)*len(self._values)+(512+integer_bytes)*len(output)
        self._resource(size<=L.max_logical_state_bytes,'logical state capacity')


    def _trim(self):
        for l in self._lanes.values():
            keep=max(l.run,l.cursor-self.limits.max_raw_lookback_duration_ns*self._registration.sample_rate_hz//1000000000)
            n=max(0,keep-l.origin)
            del l.raw[:n]
            l.origin+=n


    def _gap(self,c,a,b,unknown=False):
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




    def _fragment(self, c, end, output):
        l = self._lanes[c]
        m = MechanismId.EXPOSURE
        a = l.run if l.exposure_end is None else l.exposure_end
        if end > a and a >= l.origin and l.raw:
            output.append(self._evaluate(c, m, a, end))
            self._check_limits(output)

    def _ingest_slice(self, arrays, payload, off, stop, output):
        """Stage known channels by invalid-run boundaries, then order ready work.

        Invalid data in one delivered channel cannot let delivery order advance
        another channel ahead of ready work in the same source interval.
        """
        channels = [c for c in self.profile.channel_ids if c in arrays]
        start = payload.start_frame+off
        masks = {}
        boundaries = {0, stop-off}
        for c in sorted(channels,key=lambda c:self._lanes[c].cursor):
            lane = self._lanes[c]
            if not lane.started:
                lane.cursor = lane.run = lane.origin = start
                lane.started = True
            if start > lane.cursor:
                self._fragment(c, lane.cursor, output)
                self._gap(c, lane.cursor, start)
            q = payload.quality
            if off == 0 and q and (q.overflow or q.reported_dropped_frames or q.reported_dropped_blocks):
                self._fragment(c, lane.cursor, output)
                self._gap(c, start, start, True)
            x = arrays[c][off:stop]
            valid = np.isfinite(x) & (x >= -1) & (x <= 1)
            masks[c] = valid
            boundaries.update(int(i)+1 for i in np.flatnonzero(valid[1:] != valid[:-1]))
        ordered = sorted(boundaries)
        for left, right in zip(ordered, ordered[1:]):
            a, b = start+left, start+right
            for c in channels:
                if not masks[c][left]:
                    self._fragment(c, a, output)
                    self._gap(c, a, b)
                    self._lanes[c].cursor = b
            for c in channels:
                if masks[c][left]:
                    lane = self._lanes[c]
                    if lane.unavailable:
                        lane.unavailable = False
                        lane.reset = False
                        lane.gap_start = lane.gap_stop = None
                        lane.run = lane.origin = a
                        lane.steps = {m:0 for m in MechanismId}
                        lane.exposure_end = None
                    lane.raw.extend(arrays[c][off+left:off+right].tolist())
                    lane.cursor = b
            self._drain({c:self._lanes[c].cursor for c in channels},output)
            self._trim()
            self._check_limits(output)

    def process(self, chunk: SensoryChunk[AudioPayload]) -> DetectorResultBatch[LocalPainState]:
        self._active()
        self._preflight(chunk)
        output = []
        try:
            p = chunk.payload
            r = p.registration
            if r != self._registration:
                if self._registration:
                    for c, l in sorted(self._lanes.items(),key=lambda item:item[1].cursor):
                        self._fragment(c, l.cursor, output)
                self._bind(r)
            arrays = {c: np.frombuffer(p.audio.samples, dtype=np.float32).reshape(-1, len(p.audio.channel_ids))[:, i] if type(p.audio) is InterleavedAudio else np.frombuffer(p.audio.planes[i], dtype=np.float32) for i, c in enumerate(p.audio.channel_ids) if c in self._lanes}
            width = max(1, self.limits.max_raw_lookback_duration_ns * r.sample_rate_hz // 2000000000)
            for off in range(0, p.stop_frame - p.start_frame, width):
                stop = min(p.stop_frame-p.start_frame, off+width)
                self._ingest_slice(arrays, p, off, stop, output)
            return DetectorResultBatch(tuple(output))
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e, DetectorError):
                raise
            raise DetectorProcessingError(str(e)) from e

    def notify_discontinuity(self,value: SensorDiscontinuity[AudioDiscontinuityDetails]) -> DetectorResultBatch[LocalPainState]:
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


    def _cleanup(self):
        self._lanes.clear();self._values.clear()
        self._registration=None
        self._registration_charge=0
        self._frontier=0


    def close(self) -> DetectorResultBatch[LocalPainState]:
        if self.state is DetectorState.CLOSED:
            return DetectorResultBatch(())
        output = []
        try:
            if self.state is DetectorState.ACTIVE and self._registration:
                for c, l in sorted(self._lanes.items(),key=lambda item:item[1].cursor):
                    self._fragment(c, l.cursor, output)
            self._cleanup()
            self._state = DetectorState.CLOSED
            return DetectorResultBatch(tuple(output))
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e, DetectorError):
                raise
            raise DetectorProcessingError(str(e)) from e
