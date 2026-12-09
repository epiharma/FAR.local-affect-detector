"""Synchronous experimental streaming state detector; no transport or workers."""
from dataclasses import dataclass, field
from bisect import bisect_right
from heapq import heapify, heappop, heappush
from math import exp, expm1, log10, log1p, isfinite, fsum
from uuid import UUID, uuid4
import numpy as np
from far_contracts import (
    AudioDiscontinuityDetails, AudioEvidenceSpan, AudioPayload, AudioRegistration,
    Clock, DetectorConfigurationError, DetectorError, DetectorInputError,
    DetectorLifecycleError, DetectorProcessingError, DetectorResourceError,
    DetectorState, DiscontinuityReason, EvidenceInterval, InterleavedAudio,
    SensoryChunk, SensorDiscontinuity, TemporalStatus,
)
from .contracts import (
    AssessmentStatus, AudioEvaluationContext, AudioPainStateBatch,
    ContributionStatus, LocalPainState, MechanismContribution, MechanismId,
)
from .profile import StreamingAudioPainProfile, AudioPainResourceLimits
from ._spectral import spectrum, concentration

_UNMAPPED = EvidenceInterval(TemporalStatus.UNSYNCHRONIZED, None, None, None)

@dataclass
class _Lane:
    cursor: int = 0
    origin: int = 0
    raw: list = field(default_factory=list)
    provenance: list = field(default_factory=list)
    provenance_stops: list = field(default_factory=list)
    run: int = 0
    steps: dict = field(default_factory=dict)
    previous: tuple | None = None
    exposure: float = 0.0
    lineage: tuple = ()
    unavailable: bool = False
    gap_start: int | None = None
    gap_stop: int | None = None
    reset: bool = False
    started: bool = False
    exposure_end: int | None = None

class _Output(list):
    """Per-operation result accounting; never retained for replay."""

    def __init__(self):
        super().__init__()
        self.references = 0
        self.logical_bytes = 64
        self.validation_scratch = 0

    def append(self, state):
        refs = len(state.source_evidence) + sum((len(v.source_evidence) for v in state.mechanisms))
        self.references += refs
        self.validation_scratch = max(self.validation_scratch, 512 * refs)
        self.logical_bytes += 512 + 512 * len(state.mechanisms) + 256 * len(state.source_evidence) + 32 * len(state.chunk_ids) + 16 * refs
        super().append(state)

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
        self._chunks = {}
        self._notifications = {}
        self._gaps = {}
        self._sequence = 0
        self._frontier = 0
        self._epochs = set()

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

    def start(self) -> AudioPainStateBatch:
        if self.state is not DetectorState.CREATED:
            raise DetectorLifecycleError('start requires CREATED')
        try:
            self._now()
            self._state = DetectorState.ACTIVE
            return AudioPainStateBatch(())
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
                if r != old and (r.session_id,r.epoch_id) in self._epochs:
                    raise ValueError('retired epoch cannot resume')
                if r == old and any((p.start_frame < self._lanes[c].cursor for c in p.audio.channel_ids if c in self._lanes)):
                    raise ValueError('reordered or overlapping channel input')
            if chunk.id in self._chunks and self._chunks[chunk.id] != (r, p.start_frame, p.stop_frame, p.audio.channel_ids):
                raise ValueError('retained UUID conflict')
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
        self._resource(len(self._epochs)<self.limits.max_retained_chunk_records,'epoch metadata capacity')
        self._epochs.add((r.session_id,r.epoch_id))
        self._registration = r
        self._frontier = 0
        self._chunks = {}
        self._values = {}
        self._lanes = {c: _Lane(steps={m: 0 for m in MechanismId}) for c in self.profile.channel_ids}
        for c in self._lanes:
            for m in MechanismId:
                self._values[m, c] = MechanismContribution(m, c, ContributionStatus.INSUFFICIENT, None, None, None, None, ())

    def _spans(self, c, a, b):
        lane = self._lanes[c]
        out = []
        covered = a
        index = bisect_right(lane.provenance_stops, a)
        while index < len(lane.provenance):
            start, stop, uid = lane.provenance[index]
            if start >= b:
                break
            start, stop = max(a, start), min(b, stop)
            if start != covered:
                raise DetectorProcessingError('source index does not cover the analysis window')
            out.append(AudioEvidenceSpan(uid, self._registration, start, stop, (c,)))
            covered = stop
            if covered == b:
                break
            index += 1
        if covered != b:
            raise DetectorProcessingError('source index does not cover the analysis window')
        return tuple(out)

    @staticmethod
    def _index_source(lane, start, stop, chunk_id):
        if lane.provenance and lane.provenance[-1][1] == start and lane.provenance[-1][2] == chunk_id:
            lane.provenance[-1] = (lane.provenance[-1][0], stop, chunk_id)
            lane.provenance_stops[-1] = stop
        else:
            lane.provenance.append((start, stop, chunk_id))
            lane.provenance_stops.append(stop)

    @staticmethod
    def _union(*groups):
        # All ordinary detector evidence belongs to the same frozen registration.
        # Keep the general path for mixed registrations (including fault probes).
        first = next((span for group in groups for span in group), None)
        if first is None:
            return ()
        registration = first.registration
        if all(span.registration is registration for group in groups for span in group):
            buckets = {}
            for group in groups:
                for span in group:
                    buckets.setdefault((span.channel_ids, span.chunk_id.int), []).append(span)
            out = []
            for key in sorted(buckets):
                spans = sorted(buckets[key], key=lambda span: (span.start_frame, span.stop_frame))
                representative = spans[0]
                start, stop = representative.start_frame, representative.stop_frame
                for span in spans[1:]:
                    if span.start_frame <= stop:
                        stop = max(stop, span.stop_frame)
                        if span.start_frame == start and span.stop_frame == stop:
                            representative = span
                        elif representative is not None and representative.stop_frame < stop:
                            representative = None
                    else:
                        out.append(representative if representative is not None else AudioEvidenceSpan(spans[0].chunk_id, registration, start, stop, key[0]))
                        representative = span
                        start, stop = span.start_frame, span.stop_frame
                out.append(representative if representative is not None else AudioEvidenceSpan(spans[0].chunk_id, registration, start, stop, key[0]))
            for group in groups:
                if type(group) is tuple and len(group) == len(out) and all(a is b for a,b in zip(group,out)):
                    return group
            return tuple(out)
        spans = sorted(set((s for g in groups for s in g)), key=lambda s: (s.registration.source_id, s.registration.session_id, s.registration.epoch_id, s.channel_ids, s.chunk_id.bytes, s.start_frame, s.stop_frame))
        out = []
        for s in spans:
            if out and (out[-1].registration, out[-1].channel_ids, out[-1].chunk_id) == (s.registration, s.channel_ids, s.chunk_id) and (s.start_frame <= out[-1].stop_frame):
                v = out[-1]
                out[-1] = AudioEvidenceSpan(v.chunk_id, v.registration, v.start_frame, max(v.stop_frame, s.stop_frame), v.channel_ids)
            else:
                out.append(s)
        return tuple(out)

    def _evaluate(self, c, m, a, b):
        lane = self._lanes[c]
        spec = self._specs[m]
        r = self._registration
        rate = r.sample_rate_hz
        x = np.asarray(lane.raw[a - lane.origin:b - lane.origin], dtype=np.float64)
        rms = float(np.sqrt(np.dot(x, x) / len(x)))
        level = 20 * log10(max(rms, 1e-12))
        peak = float(np.max(np.abs(x)))
        evidence = self._spans(c, a, b)
        current_evidence = evidence
        if m is MechanismId.LEVEL:
            v = spec.response_dbfs(level)
        elif m is MechanismId.TRANSIENT:
            crest = 20 * log10(max(peak, 1e-12) / max(rms, 1e-12))
            z = spec.crest_response_db(max(crest, 0))
            if lane.previous:
                prev, mid, sp = lane.previous
                dt = ((a + b) - mid) / (2 * rate)
                z = max(z, spec.rise_response_db_per_s(max(0, (level - prev) / dt)))
                evidence = self._union(evidence, sp)
            lane.previous = (level, a + b, current_evidence)
            v = spec.transformed_response(z * spec.peak_gate_amplitude(peak))
        elif m is MechanismId.EXPOSURE:
            load = spec.load_response_dbfs(level)
            dt = (b - a) / rate
            E = lane.exposure
            lane.exposure = exp(-dt / spec.recovery_seconds) * E + spec.accumulation_per_second * spec.recovery_seconds * load * -expm1(-dt / spec.recovery_seconds)
            lane.exposure_end = b
            if lane.lineage or load > 0:
                lane.lineage = self._union(lane.lineage, evidence)
            evidence = lane.lineage or evidence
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
        t = self._now()
        lane.steps[m] += 1
        until = self._due(lane, m)
        self._values[m, c] = MechanismContribution(m, c, ContributionStatus.VALID, float(v), t, until, _UNMAPPED, evidence)
        return self._snapshot(b, evidence)

    def _due(self, lane, m):
        spec = self._specs[m]
        F = self._registration.sample_rate_hz
        N = max(1, (spec.schedule.window_ns * F + 500000000) // 1000000000)
        return lane.run + N + lane.steps.get(m, 0) * spec.schedule.hop_ns * F // 1000000000

    def _snapshot(self, end, trigger):
        self._frontier = max(self._frontier, end)
        records = []
        valid = []
        complete = True
        lower = 0.0
        for c in self.profile.channel_ids:
            vals = []
            for m in MechanismId:
                x = self._values[m, c]
                if x.status is ContributionStatus.VALID and x.supported_until_frame <= self._frontier:
                    x = MechanismContribution(m, c, ContributionStatus.EXPIRED, None, x.evaluated_at, x.supported_until_frame, None, ())
                    self._values[m, c] = x
                records.append(x)
                if x.status is ContributionStatus.VALID:
                    vals.append(x.value)
                    valid.append(x.source_evidence)
                else:
                    complete = False
            bound = 1.0 if 1.0 in vals else -expm1(fsum((log1p(-v) for v in vals)))
            lower = max(lower, bound)
        status = AssessmentStatus.COMPLETE if complete else AssessmentStatus.PARTIAL if valid else AssessmentStatus.UNAVAILABLE
        evidence = self._union(trigger, *valid)
        time = self._now()
        chunk_ids = {span.chunk_id.int: span.chunk_id for span in evidence}
        self._sequence += 1
        return LocalPainState(
            id=uuid4(), sensor_id=self.sensor_id, detector_id=self.detector_id,
            sequence=self._sequence,
            context=AudioEvaluationContext(self._registration,self._frontier),
            evaluated_at=time, detected_at=time if lower>0 else None,
            assessment=status, intensity=lower if complete else None,
            known_intensity_lower_bound=lower,
            possible_intensity_upper_bound=lower if complete else 1.,
            mechanisms=tuple(records),
            chunk_ids=tuple(chunk_ids[key] for key in sorted(chunk_ids)),
            evidence_interval=_UNMAPPED,
            source_evidence=evidence,
        )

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
        """Conservative logical admission charges; not allocator-specific RSS.

        Includes owned samples, numerical scratch, bounded identity/history
        tables, exact spans, and every result object/reference in this call.
        """
        L = self.limits
        spans = sum((len(l.lineage) + (len(l.previous[2]) if l.previous else 0) for l in self._lanes.values())) + sum((len(v.source_evidence) for v in self._values.values()))
        refs = output.references
        self._resource(len(self._chunks) <= L.max_retained_chunk_records, 'exact chunk provenance capacity')
        self._resource(self._sequence.bit_length() <= L.max_integer_bits, 'sequence capacity')
        self._resource(spans <= L.max_retained_source_spans, 'exact span provenance capacity')
        self._resource(len(output) <= L.max_states_per_operation and refs <= L.max_batch_span_references, 'output capacity')
        rate = self._registration.sample_rate_hz if self._registration else 96000
        window = max((s.schedule.window_ns for s in self._specs.values())) * rate // 1000000000 + 1
        fft = 1 << (window - 1).bit_length()
        scratch = 96 * fft + 64 * window
        # Additional conservative reserves for transient validation indexes and
        # at most six heap entries per lane. No former charge is reduced.
        size = 32768 + scratch + sum((len(l.raw) * 64 + len(l.provenance) * 256 + 1024 for l in self._lanes.values())) + len(self._chunks) * 1024 + spans * 256 + len(self._notifications) * 2048 + len(self._gaps) * 1024 + len(self._epochs)*1024 + output.logical_bytes + output.validation_scratch + 1536 * len(self._lanes)
        self._resource(size <= L.max_logical_state_bytes, 'logical state capacity')

    def _trim(self):
        used = set()
        for c, l in self._lanes.items():
            keep = max(l.run, l.cursor - self.limits.max_raw_lookback_duration_ns * self._registration.sample_rate_hz // 1000000000)
            n = max(0, keep - l.origin)
            del l.raw[:n]
            l.origin += n
            retired = bisect_right(l.provenance_stops, l.origin)
            del l.provenance[:retired]
            del l.provenance_stops[:retired]
            if l.provenance and l.provenance[0][0] < l.origin:
                _, stop, uid = l.provenance[0]
                l.provenance[0] = (l.origin, stop, uid)
            used.update(uid.int for _, _, uid in l.provenance)
            used.update((s.chunk_id.int for s in l.lineage))
            if l.previous:
                used.update((s.chunk_id.int for s in l.previous[2]))
        for v in self._values.values():
            used.update((s.chunk_id.int for s in v.source_evidence))
        # RESEARCH A: retain the existing private dict and remove dead keys.
        # UUID objects/order, exact membership and conservative charges persist.
        for key in tuple(key for key in self._chunks if key.int not in used):
            del self._chunks[key]

    def _gap(self, c, a, b, unknown=False):
        l = self._lanes[c]
        if l.unavailable and l.gap_stop == a:
            a = l.gap_start
        key = (self._registration, c, a)
        previous = self._gaps.get(key)
        stop = max(b, previous[0]) if previous else b
        long = unknown or (stop - a) * 1000000000 > self.profile.recovery.short_gap_limit_ns * self._registration.sample_rate_hz
        if previous is not None and b <= previous[0] and (previous[1] or not long):
            return
        self._resource(len(self._gaps) < self.limits.max_discontinuity_ids or key in self._gaps, 'gap dedup capacity')
        reset = long or bool(previous and previous[1])
        if long and (not (previous and previous[1])):
            l.exposure = 0.0
            l.lineage = ()
        self._gaps[key] = (stop, reset)
        l.reset = reset
        l.unavailable = True
        l.gap_start = a
        l.gap_stop = stop
        l.raw.clear()
        l.provenance.clear()
        l.provenance_stops.clear()
        l.origin = stop
        l.run = stop
        l.steps = {m: 0 for m in MechanismId}
        l.previous = None
        l.exposure_end = None
        l.started = True
        for m in MechanismId:
            self._values[m, c] = MechanismContribution(m, c, ContributionStatus.UNAVAILABLE, None, None, None, None, ())

    def _reported_gap(self, registration, channel, anchor, known):
        key=(registration,channel,anchor)
        if key in self._gaps:return anchor,self._gaps[key]
        if known:
            for (reg,c,start),record in self._gaps.items():
                if reg==registration and c==channel and start<=anchor<record[0]:return start,record
        return anchor,None

    def _fragment(self, c, end, output):
        l = self._lanes[c]
        m = MechanismId.EXPOSURE
        a = l.run if l.exposure_end is None else l.exposure_end
        if end > a and a >= l.origin and l.raw:
            output.append(self._evaluate(c, m, a, end))
            self._check_limits(output)

    def _ingest_slice(self, arrays, payload, chunk_id, off, stop, output):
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
            self._chunks[chunk_id] = (payload.registration,payload.start_frame,payload.stop_frame,payload.audio.channel_ids)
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
                        lane.run = lane.origin = a
                        lane.steps = {m:0 for m in MechanismId}
                        lane.exposure_end = None
                    lane.raw.extend(arrays[c][off+left:off+right].tolist())
                    self._index_source(lane, a, b, chunk_id)
                    lane.cursor = b
            self._drain({c:self._lanes[c].cursor for c in channels},output)
            self._trim()
            self._check_limits(output)

    def process(self, chunk: SensoryChunk[AudioPayload]) -> AudioPainStateBatch:
        self._active()
        self._preflight(chunk)
        output = _Output()
        try:
            p = chunk.payload
            r = p.registration
            if r != self._registration:
                if self._registration:
                    for c, l in sorted(self._lanes.items(),key=lambda item:item[1].cursor):
                        self._fragment(c, l.cursor, output)
                self._bind(r)
            self._chunks[chunk.id] = (r, p.start_frame, p.stop_frame, p.audio.channel_ids)
            arrays = {c: np.frombuffer(p.audio.samples, dtype=np.float32).reshape(-1, len(p.audio.channel_ids))[:, i] if type(p.audio) is InterleavedAudio else np.frombuffer(p.audio.planes[i], dtype=np.float32) for i, c in enumerate(p.audio.channel_ids) if c in self._lanes}
            width = max(1, self.limits.max_raw_lookback_duration_ns * r.sample_rate_hz // 2000000000)
            for off in range(0, p.stop_frame - p.start_frame, width):
                stop = min(p.stop_frame-p.start_frame, off+width)
                self._ingest_slice(arrays, p, chunk.id, off, stop, output)
            return AudioPainStateBatch(tuple(output))
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e, DetectorError):
                raise
            raise DetectorProcessingError(str(e)) from e

    def notify_discontinuity(self, value: SensorDiscontinuity[AudioDiscontinuityDetails]) -> AudioPainStateBatch:
        self._active()
        try:
            if type(value) is not SensorDiscontinuity or value.sensor_id != self.sensor_id or type(value.details) is not AudioDiscontinuityDetails:
                raise ValueError('invalid notification')
            value.__post_init__()
            d = value.details
            d.__post_init__()
            self._registration_preflight(d.registration)
            if value.evidence_interval.status is not TemporalStatus.UNSYNCHRONIZED:
                raise ValueError('unmapped scope only')
            if value.id in self._notifications:
                if self._notifications[value.id] != value:
                    raise ValueError('UUID conflict')
                return AudioPainStateBatch(())
            a = d.start_frame if d.start_frame is not None else d.gap_anchor_frame
            b = d.stop_frame if d.stop_frame is not None else a
            historical=self._registration is not None and d.registration!=self._registration
            for v in (a, b, value.detected_at):
                self._resource(v.bit_length() <= self.limits.max_integer_bits, 'integer capacity')
            for c in d.channel_ids:
                if c in self._lanes:
                    lane = self._lanes[c]
                    anchor,old = self._reported_gap(d.registration,c,a,d.start_frame is not None)
                    unknown=d.start_frame is None or value.reason in (DiscontinuityReason.SOURCE_RESTART,DiscontinuityReason.SOURCE_RECONFIGURATION)
                    if historical:
                        if old is None or b>old[0] or (unknown and not old[1]):
                            raise ValueError('new facts for a retired registration cannot be recovered safely')
                        continue
                    if lane.started and a > lane.cursor:
                        raise ValueError('gap begins beyond the established channel frontier')
                    if lane.started and a < lane.cursor and (old is None):
                        raise ValueError('gap contradicts admitted samples')
                    # A different open gap does not prove that the interval
                    # after this historical gap contained no valid evidence.
                    if old is not None and b > old[0] and lane.cursor > old[0]:
                        raise ValueError('gap refinement contradicts admitted samples')
                    unknown=d.start_frame is None or value.reason in (DiscontinuityReason.SOURCE_RESTART,DiscontinuityReason.SOURCE_RECONFIGURATION)
                    if old is not None and not old[1] and unknown and lane.cursor>old[0]:
                        raise ValueError('late unknown refinement cannot safely recover used evidence')
        except (ValueError, TypeError, AttributeError) as e:
            raise DetectorInputError(str(e)) from e
        self._resource(len(self._notifications) < self.limits.max_discontinuity_ids, 'notification capacity')
        output = _Output()
        try:
            if self._registration is None:
                self._bind(d.registration)
            self._notifications[value.id] = value
            actions=[]
            for c in self.profile.channel_ids:
                if c in d.channel_ids and not historical:
                    unknown = d.start_frame is None or value.reason in (DiscontinuityReason.SOURCE_RESTART, DiscontinuityReason.SOURCE_RECONFIGURATION)
                    anchor,old = self._reported_gap(d.registration,c,a,d.start_frame is not None)
                    long = unknown or (b - a) * 1000000000 > self.profile.recovery.short_gap_limit_ns * d.registration.sample_rate_hz
                    if old is not None and b <= old[0] and (old[1] or not long):
                        continue
                    actions.append((c,anchor,unknown))
            for c,anchor,unknown in sorted(actions,key=lambda item:self._lanes[item[0]].cursor):
                self._fragment(c,self._lanes[c].cursor,output)
            for c,anchor,unknown in actions:
                self._gap(c,anchor,b,unknown)
                self._lanes[c].cursor=max(self._lanes[c].cursor,b)
            self._trim()
            self._check_limits(output)
            return AudioPainStateBatch(tuple(output))
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e, DetectorError):
                raise
            raise DetectorProcessingError(str(e)) from e

    def _cleanup(self):
        self._lanes.clear()
        self._chunks.clear()
        self._values.clear()
        self._gaps.clear()
        self._notifications.clear()
        self._epochs.clear()

    def close(self) -> AudioPainStateBatch:
        if self.state is DetectorState.CLOSED:
            return AudioPainStateBatch(())
        output = _Output()
        try:
            if self.state is DetectorState.ACTIVE and self._registration:
                for c, l in sorted(self._lanes.items(),key=lambda item:item[1].cursor):
                    self._fragment(c, l.cursor, output)
            self._cleanup()
            self._state = DetectorState.CLOSED
            return AudioPainStateBatch(tuple(output))
        except BaseException as e:
            self._state = DetectorState.FAILED
            if isinstance(e, DetectorError):
                raise
            raise DetectorProcessingError(str(e)) from e
