# Audio Pain streaming-state implementation and verification

2026-12-09 · Revision 1 · **READY WITH EXPLICIT LIMITATIONS**

The approved standalone implementation is present and functional synthetic
checks pass. Four-channel real-time performance is below the approved target;
this report does not claim release readiness or indefinite streaming success.

## Authority and revisions

The user's current “Audio Pain Detector Implementation” brief controls this
work. Attached specifications supplied architectural evidence and proposed
contracts; their embedded historical stop/proposal statements were reconciled
with the owner's explicit approvals in this chat. Gates A, B, C, D1, D2, D3 and
E were individually approved, followed by “yes, proceed”. No gate remains
awaiting architecture-owner approval for this experiment.

| Repository inspected | Exact unchanged HEAD |
|---|---|
| FAR.contracts | `a450a8f54d104b046177f3eb429e8edeb7e35911` |
| FAR.clock | `f87843acf00283df5fdf8c0e79523a43021d7a6d` |
| FAR.audio-salience-detector | `1d0c556777ada5bcebb6186e258160a921e26d06` |
| FAR.thalamus | `6e2c19b7547832170cfa1abe7535f7f6020fd79a` |
| FAR.core | `4fc2dfd3bdf0ff1091c314f4dca45ddf1ddea37f` |
| FAR.intellectual-artifacts | `9fd6347f5d20acef60e58dc60174d2a5359a2b18` |
| FAR.local-affect-detector | Existing singular checkout; unborn HEAD, initially empty |

The SHA-256 baseline covers 234 tracked/non-ignored source/document files. The
only modified baseline file is the authorized additive shared export file,
`FAR.contracts/src/far_contracts/__init__.py`; the other 233 remain byte-for-byte
unchanged. Core's three pre-existing untracked runtime-composition documents
and the pre-existing untracked streaming-state design remain unchanged. No
commits, pushes, dependency installs, physical sensor acquisition or external
runtime integration occurred.

## Design evidence actually reviewed

All design paths below are in sibling `FAR.intellectual-artifacts`.

| Path | Role |
|---|---|
| `FAR.core/docs/design/FAR-local-pain-streaming-state-design-rev1.md` | Latest state model, approved discussion decisions, withdrawn choices and then-open gates |
| `FAR.core/docs/design/DESIGN-26-FAR-local-pain-bliss-design-rev1.md` | Historical Local Pain/Bliss R1 |
| `FAR.core/docs/design/DESIGN-26-FAR-local-affect-detectors-design-rev2.md` | Shared input and synchronous R2 contracts |
| `FAR.core/docs/design/DESIGN-27-FAR-local-affect-detectors-design-rev3.md` | R3 input/evidence/lifecycle constraints |
| `FAR.core/docs/design/DESIGN-28-FAR-local-affect-detectors-design-rev4.md` | R4 five groups, power responses and exposure/recovery |
| `FAR.core/docs/design/DESIGN-29-FAR-acoustic-pain-detector-algorithmic-specification-rev1.md` | Older proposed algorithm; compatible declaration shapes only |
| `FAR.core/docs/design/DESIGN-29-FAR-acoustic-pain-detector-implementation-readiness-review-rev1.md` | Historical blockers and compatibility evidence |
| `FAR-architecture-and-design-specification.md` | Architecture and subsystem boundaries |
| `FAR-sensory-contracts-pre-implementation-audit-rev1.md` | Sensory contract ownership and compatibility |
| `FAR.core/docs/design/DESIGN-24-FAR-clock-design.md` | Shared Clock ownership/read-only view |
| `FAR.core/docs/design/DESIGN-25-FAR-core-runtime-design.md` | Composition boundaries |
| `FAR.core/docs/design/FAR-audio-pain-streaming-state-compatibility-assessment-rev1.md` | Task's completed Phase 1 assessment and exact source evidence |
| `FAR.core/docs/design/FAR-audio-pain-streaming-state-implementation-proposal-rev1.md` | Phase 2 schema, algorithms, resources and subsequently approved gates |

## Applied approvals and superseded requirements

| Gate | Implementation |
|---|---|
| A | One aggregate snapshot per completed mechanism/channel evaluation; explicit zero and repeated states, no coalescing |
| B | Separate immutable state/batch; COMPLETE intensity [0,1], incomplete intensity None plus bounds; evaluation and positive detection timestamps |
| C | Six independent contributors; own next-boundary support, valid-subset complement bounds, per-channel combination then channel max; lagged expired measurements stay unknown |
| D1 | Exact finite-session exposure load/decay lineage; explicit cap failure, no forgetting/truncation/reset at a cap |
| D2 | Additive certified gap anchor; known coverage normalization, lifetime ID/key dedup, reject ambiguous/contradictory/unsafe late refinements |
| D3 | UNSYNCHRONIZED capture input only; exact partial source spans; None Agent capture bounds/uncertainty; actual Shared Clock assessments |
| E | Approved new independent digital fixture, typed profile/resources, 150 ms recovery boundary, standalone package naming, shared additions and deterministic validation |

The old adaptive occurrence emission rules, universal decision grid, correlated
magnitude pool and withdrawn profile/resource choices are not implemented.
Shared LocalPain/LocalBliss remain strictly positive occurrence records, and
the occurrence batch remains separate from the new state batch. No change to
Memory Pain semantics or conversion/routing adapter is introduced.

## Implemented files and interfaces

| Repository/file | Responsibility |
|---|---|
| `FAR.contracts/src/far_contracts/sensory.py` | Frozen shared audio/envelope, time/source evidence, anchored discontinuities, positive occurrence declarations, errors/lifecycle/protocol and validators |
| `FAR.contracts/src/far_contracts/detector.py` | Same shared error/state identities re-exported from the detector port |
| `FAR.contracts/src/far_contracts/__init__.py` | Additive exports; original Clock/time/sensitivity exports preserved |
| `FAR.contracts/tests/test_sensory.py` | New shape/immutability/anchor/occurrence and time/sensitivity compatibility tests |
| `src/far_local_affect_detector/contracts.py` | Frozen LocalPainState/batch, contribution/completeness/context records and invariants |
| `src/far_local_affect_detector/profile.py` | Typed immutable numerical fixture, response/schedule validation, resource limits |
| `src/far_local_affect_detector/detector.py` | Public synchronous API, independent scheduling/DSP, aggregation, exact provenance, invalid-run/gap handling and lifecycle |
| `src/far_local_affect_detector/_spectral.py` | Independently implemented Hann/Parseval FFT and concentration helper |
| `src/far_local_affect_detector/__init__.py`, `py.typed` | Package API and typing marker |
| `pyproject.toml`, `.gitignore`, `README.md` | Package metadata, repository hygiene, usage and operational constraints |
| `tests/test_detector.py`, `test_numerics.py`, `test_safety.py`, `run_tests.py` | Deterministic standard-library unittest harness and independent scalar/numerical oracles |
| `benchmarks/synthetic.py`, `results-2026-12-09.json` | Synthetic latency, memory, output volume and analytic long-exposure checks/results |
| `docs/implementation-verification.md` | This final report |

The first implementation groups the private ingestion, provenance, recovery,
mechanism and aggregation routines in `detector.py`; resource configuration is
grouped with the typed profile. This is a smaller file factoring than the
proposal's illustrative private module list. It retains separate temporal
state, schedules and validity for each mechanism and introduces no shared DSP
framework or universal hop.

Public detector operations are `start()`, `process(SensoryChunk[AudioPayload])`,
`notify_discontinuity(SensorDiscontinuity[AudioDiscontinuityDetails])`, and
`close()`, each returning `AudioPainStateBatch`. Clock, profile, limits,
identities and state are read-only properties. Callers own synchronization,
Clock lifecycle and delivery. A rejected input preserves the instance;
postmutation failure is fail-stop with no returned partial batch. Failed close
retries cleanup only, never finalization replay.

## DSP, source time and resources

The approved numerical fixture is implemented directly: RMS level; intrinsic
gain-excess power; bandwidth-adjusted concentration; crest/RMS-rise transient;
fixed-Hz sharpness; nonoverlapping exact exponential exposure integration.
Power responses preserve the approved boundaries and exponent shape. There
are no dBFS-to-physical-unit conversions or calibrated mode.

Each mechanism has its own window/hop from the approved table. Rational
nearest-half-up window lengths and floor hop offsets avoid cumulative drift;
exposure uses consecutive actual endpoints so 44.1 kHz cells leave no holes or
overlaps. Transient midpoint differences subtract integer coordinates before
conversion, including large admissible source indices. Only exposure admits
an actual terminal/gap-adjacent fragment. Mechanism and aggregate evaluation
times are separate Clock reads taken before their record allocation. Actual
positive detection is the aggregate assessment read, not capture or delivery.

NaN/Inf/out-of-range runs invalidate only affected channels. Delivered channels
are staged at invalid-run boundaries so channel delivery order cannot advance
one lane ahead of other known ready work. A current source frontier uses
processed evaluation endpoints, not future admitted input. Zero and positive
snapshots include the exact union of trigger/valid dependencies and chunk-ID
projection. Exposure includes every required valid decay cell even after
binary64 underflow; exact history is not replaced by a summary.

The approved default caps are enforced for input duration, channel count,
owned lookback, source metadata/spans, notification IDs/keys, output states/
references, logical bytes, identity size, integer size and frequency knots.
Logical charges account conservatively for samples, FFT/working scratch,
profiles, identities, span objects, result records and result reference tuples.
They are admission accounting, not an OS memory reservation or an RSS limit;
one failing evaluation can allocate scratch before the failure is reported.
No output queue, provenance eviction, cap-triggered reset or silent output drop
exists. Raw history is 100 ms/lane plus a bounded working ingestion slice;
published outputs and caller PCM have independent ownership.

## Verification performed

Environment: Windows 11 build 26300, Intel64 Family 6 Model 170 Stepping 4,
64-bit CPython 3.14.2, NumPy 2.4.6. Source syntax also checks against Python
3.11 grammar; execution on Python 3.11 itself was not performed.

From the standalone package, `python -B tests/run_tests.py` runs **42 checks**:
36 detector tests, five new shared-contract tests and the original shared Clock
contract test. The tests cover:

- Explicit/repeated complete zeros; progressive partial positives before slow
  windows; exact per-path counts/ordering and independent cadence changes.
- Independent response/feature/LPB-40 reference calculations, Parseval
  normalization, frequency/concentration/sharpness relationships and weak
  stimulus gates. All six accepted rates satisfy the common-band comparison.
- Startup, valid/expired/unavailable states, lagged channel bounds, channel
  maximum/no cancellation, instance isolation and immutable historical output.
- 48 kHz partition/layout equivalence for whole, 480-frame, 37-frame, one-frame
  and seed-9 irregular inputs; invalid multichannel runs and channel order
  permutations preserve semantic snapshots.
- Fractional-rate exposure coverage, accelerated analytic onset, valid tail
  integration, exact multi-chunk source containment/projection, no evidence
  forgetting after numerical underflow, and bounded silence history.
- Actual mechanism/assessment/detection times and delayed allocation; mapped
  input rejection, large source coordinates, full input rejection atomicity,
  epoch transition/reuse, malformed/frozen payloads and profiles.
- Known short/equality/long/unknown gaps, invalid runs, explicit/inferred
  coverage aliases, UUID conflicts, contradictory/unsafe late refinements and
  rejection of unanchored unknown reports.
- CREATED/ACTIVE/FAILED/CLOSED behavior, DSP/Clock failures, finalization and
  cleanup retry, output/span/reference/lineage/logical-byte limits and
  predictable preflight refusal.

The full proposed five-second one-frame positive-history stress fixture was
not executed. One-frame/irregular equivalence uses 100 ms; the longer analytic
exposure experiment uses 250 ms chunks. No claim is made that the entire
proposed stress matrix or unrestricted stream duration was certified.

An isolated Python process imports and starts/closes the detector with only
shared-contract source and the NumPy installation supplied. No Clock runtime,
Core, Thalamus, Audio Salience or Memory implementation is imported. Package
metadata declares only `far-contracts==0.1.0.dev0` and `numpy>=1.26` at runtime.
The existing dependency-free Clock/time/sensitivity implementation files are
unchanged. The full pre-existing pytest suites were not run because pytest is
not installed. Wheel/sdist construction was not run because setuptools/build
are unavailable; metadata, source syntax and independent import were checked.

The 40-second digital exposure check uses 30 seconds of -27 dBFS RMS 1 kHz
stimulation with a flat frequency gain override, followed by 10 seconds of
valid zero samples. Its first positive frame is exactly **990,144** (20.628 s),
matching the analytic own-4-ms boundary. Accumulation/decay error is below
1.3e-9 against the independent analytic model. It retains 160 exact source
chunks/spans, returns 125,320 states and traverses 15,175,918 span references
across successful batches. All instances close cleanly.

## Measured runtime limits and final verdict

The recorded JSON contains p50/p95/p99 process latency, total wall time, output
and reference counts, retained metadata, traced Python allocations, borrowed
PCM size and whole-process working set. Timing is descriptive on this host;
it is not a controlled statistical certification. The interpreter, libraries
and caller input are included in working-set measurements. The detector
retains owned Python sample lists, with zero retained NumPy array bytes.

For 10 ms chunks, representative mono median latency is about 10 ms and
four-channel median about 61 ms. One second of four-channel silence takes
about 6.2 seconds wall time and emits all 12,480 required startup-adjusted
snapshots. Mono silence emits 3,120 snapshots. Longer exact exposure histories
also add substantial provenance work. **The four-channel real-time target is
not met; sustained real-time behavior is not established for mono either.**
No output suppression or threshold change was used to improve these numbers.

| Recorded case | Process p50 / p95 / p99, ms | Total wall seconds |
|---|---|---|
| Mono, 1 s silence, 10 ms chunks | 9.82 / 16.83 / 18.65 | 1.073 |
| Four channels, 1 s silence, 10 ms chunks | 60.88 / 75.32 / 78.15 | 6.156 |
| Mono, 1 s silence, allocation tracing | 28.08 / 38.85 / 40.54 | 2.890 |
| Mono, 40 s load/decay, 250 ms chunks | 312.71 / 435.32 / 451.70 | 48.958 |

The traced case peaked at 426,865 traced bytes after detector construction;
its timing includes tracing overhead. Peak whole-process working set across
these cases was 45,219,840 bytes. These values include a warm interpreter and
vary with scheduling, allocator state and other host work.

**READY WITH EXPLICIT LIMITATIONS:** the approved standalone experiment is
implemented and functionally verified on the stated environment. Remaining
readiness work is performance optimization/measurement, broader stress and
Python-version testing, and normal packaging/build validation. None of these
is an unresolved architecture approval gate. Physical calibration, mapped
capture support, unrestricted unknown-gap input, indefinite exact-history
streaming and downstream integration remain outside the approved scope.
