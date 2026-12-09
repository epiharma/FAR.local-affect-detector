# FAR Audio Pain Detector

Experimental standalone, synchronous Audio Pain **state** streaming. Runtime
dependencies are shared `far-contracts` and NumPy. The owner approved the
streaming decisions and the new digital fixture on 2026-12-09.

**Readiness: READY WITH EXPLICIT LIMITATIONS.** Functional verification passes;
the measured four-channel real-time target is unmet. This is a finite-session
experiment with exact provenance and explicit resource failures. See the
[verification report](docs/implementation-verification.md).

## Interface

`AudioPainDetector(sensor_id=UUID, detector_id=UUID, clock=Clock,
profile=StreamingAudioPainProfile(), limits=AudioPainResourceLimits())` exposes
`start()`, `process(chunk)`, `notify_discontinuity(notification)` and `close()`.
Each returns an immutable `AudioPainStateBatch`. The constructor's omitted
profile selects the explicitly approved experimental fixture. Public identity,
Clock, profile, limits and lifecycle properties are read-only.

The caller supplies the read-only Shared Agent Clock view, owns its lifecycle,
and serializes calls. The detector creates no workers or timers and sends no
messages to downstream components.

In this example, `agent_clock_view` is that caller-supplied running Clock view.

```python
from uuid import uuid4
from far_contracts import (
    AudioPayload, AudioRegistration, EvidenceInterval, InterleavedAudio,
    SensoryChunk, TemporalStatus,
)
from far_local_affect_detector import AudioPainDetector, AssessmentStatus

sensor = uuid4()
detector = AudioPainDetector(
    sensor_id=sensor, detector_id=uuid4(), clock=agent_clock_view,
)
detector.start()
registration = AudioRegistration("source", "session", "epoch", "adc", 48000, ("ch0",))
chunk = SensoryChunk(
    uuid4(), sensor,
    EvidenceInterval(TemporalStatus.UNSYNCHRONIZED, None, None, None),
    AudioPayload(registration, 0, 4800, InterleavedAudio(("ch0",), bytes(4800 * 4))),
)
batch = detector.process(chunk)
for state in batch.states:
    if state.assessment is AssessmentStatus.COMPLETE:
        observed_intensity = state.intensity  # includes explicit/repeated 0.0
    else:
        bounds = (state.known_intensity_lower_bound, state.possible_intensity_upper_bound)
final_batch = detector.close()  # may evaluate one actual exposure tail per channel
```

## State and temporal meaning

Every completed internal mechanism evaluation produces a fresh aggregate
snapshot, including unchanged values. At startup and after gaps, incomplete
states have `intensity=None` and explicit bounds. They are never represented as
complete numeric zero. For valid contributors, channel intensity is
`1-product(1-p)`; the aggregate takes the channel maximum. Unknown contributors
make the upper bound 1. A valid contribution of 1 can prove a lower bound of 1
while the assessment still remains incomplete.

Six independent paths cover five feature groups:

| Path | Window / hop | Measurement |
|---|---|---|
| LEVEL | 6 / 2 ms | RMS level response |
| FREQUENCY | 48 / 12 ms | Intrinsic gain-excess spectral power, level gated |
| CONCENTRATION | 80 / 20 ms | Bandwidth-adjusted neighborhood concentration |
| TRANSIENT | 1.5 / 0.5 ms | Crest / contiguous RMS rise, peak gated |
| SHARPNESS | 16 / 4 ms | Fixed-frequency high-frequency power ratio |
| EXPOSURE | 4 / 4 ms | Exact constant-cell exponential accumulation / recovery |

Frozen typed profiles expose all configured response, schedule and recovery
parameters. The default fixture is uncalibrated digital audio; it does not
estimate SPL or claim human pain thresholds. DSP is independent of Audio
Salience. There are no learned baselines or emission thresholds.

Each path's support ends at its own next scheduled boundary. Ready evaluations
are ordered by source endpoint, mechanism enum and configured channel order,
without waiting for missing channels or slower paths. The current context uses
the maximum processed evaluation endpoint. A late measurement whose support
has already expired remains nonnumeric in the current assessment. Previous
snapshots are immutable and never revised.

`evaluated_at` is the authoritative Clock read at aggregate assessment;
`detected_at` equals that read only for a confirmed positive lower bound. Each
mechanism also retains its own evaluation time. Delivery happens when the
synchronous operation returns. Capture evidence remains UNSYNCHRONIZED with
None Agent boundaries/uncertainty; exact source frame/channel/chunk spans are
retained for zero and positive measurements. Mapped capture input is rejected.

## Input, gaps and lifecycle

Input is immutable native-endian float32 PCM bytes, planar or interleaved.
Supported sample rates are 8/16/24/44.1/48/96 kHz with 1–4 registered channels;
the configured spectral domain must be observable at that rate. Channels are
identified by ID, including disjoint subsets and layout permutations. Inputs
must be monotonic and nonoverlapping per channel. A changed rate/registration
requires a new epoch; retired epochs cannot resume. UUID uniqueness and honest
source/gap identity are producer obligations.

NaN, infinity and samples outside [-1,1] form unavailable evidence runs.
Windows never bridge a gap. Known gaps up to and including 150 ms freeze
private exposure; longer or unknown gaps reset it. Neither missing data nor
close fabricates a no-pain result. Only exposure evaluates an actual
positive-duration terminal/gap-adjacent fragment; other paths require full
windows.

Unknown-range discontinuities require a caller-certified `gap_anchor_frame`.
Known-range anchors, when supplied, equal `start_frame`. Notification UUIDs
and registration/channel/anchor recovery keys are retained for idempotence;
covered known intervals normalize to existing coverage. Conflicting UUIDs,
ambiguous reports and refinements contradicting used valid evidence reject
before mutation. An unsafe late unknown refinement also rejects, rather than
erasing already used post-gap evidence.
Already known notifications and covered aliases remain idempotent after an
epoch transition; new historical facts that cannot be checked safely reject.

CREATED → ACTIVE → CLOSED is normal. Input/lifecycle rejection preserves state.
A DSP, Clock or resource failure after mutation raises and makes the instance
FAILED; no partial batch is returned. FAILED close performs cleanup only.
Cleanup failure permits another cleanup attempt without replaying final
evaluations. Repeated CLOSED close returns an empty batch.

## Resource policy

The approved defaults cap input at 250 ms, history lookback at 100 ms/lane,
retained chunk records at 20,000, retained span references at 40,000,
notification IDs and canonical gap keys at 4,000 each, and results at 8,192
states / 1,000,000 span references per operation. Logical storage is capped at
48 MiB, identities at 192 UTF-8 bytes and source integers at 128 bits. The
typed `AudioPainResourceLimits` contains every limit.

Raw history uses owned Python samples and UUID references; borrowed PCM bytes
are not retained. Ingestion uses at most another half-lookback working slice
(50 ms by default), with validity masks and numerical scratch charged to the
logical budget. Conservative charges include metadata, profile reserve,
canonical spans, result records and result reference tuples. This admission
budget is distinct from interpreter/library RSS and may fail before another
cardinality cap. A failing evaluation can construct scratch before reporting
the failure; it is not an operating-system memory reservation.

Exposure retains exact prior load and valid-decay provenance until an approved
reset, including after floating-point underflow. There is no epsilon
forgetting, provenance truncation, automatic reset at a cap, output dropping
or dedup eviction. Finite capacity deliberately limits uninterrupted session
duration, especially with very small chunks. Epoch identities also have a
bounded history charged against the retained-record limit.

## Verification

With sibling `FAR.contracts` and `FAR.clock` source checkouts and NumPy available:

```powershell
python -B tests/run_tests.py
python -B benchmarks/synthetic.py --seconds 1 --channels 4 --block-ms 10
python -B benchmarks/synthetic.py --seconds 40 --block-ms 250 --exposure
python -B benchmarks/synthetic.py --seconds 1 --trace
```

The test/benchmark harness uses the real Shared Clock implementation backed by
ManualTimeSource; the runtime package imports only the Clock protocol from
shared contracts. No microphone, physical painful exposure, downstream
integration or dependency installation is required by these checks.
