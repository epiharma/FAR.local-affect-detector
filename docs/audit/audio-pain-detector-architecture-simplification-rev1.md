# Audio Pain Detector architecture simplification — revision 1

Overall verdict: **ARCHITECTURE SIMPLIFICATION IMPLEMENTED WITH EXPLICIT LIMITATIONS.** All15 owner decisions are implemented; the acoustic numerical path is preserved. Packaging could not be verified because the existing environment cannot import setuptools.build_meta. No installation, OS changes, native dependency, integration, commit or push occurred.

## Authority and architectural change

The [new authoritative design](../../../FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md) reproduces the15 approved decisions and scopes supersession of all49 LPB requirements and Gates A/B/C/D1/D2/D3/E. Numerical/profile/window/hop/exposure/lifecycle/Clock/raw sensory/Memory semantics remain preserved. Affective completeness bounds and computational evidence are superseded. Consolidation of older architecture prose is explicitly pending; the new supersession record governs. Previous research decisions are not treated as blockers against these new approvals.

| Decisions | Status | Implementation | Evidence |
| --- | --- | --- | --- |
| 01–03 | COMPLIANT | Shared five-field scalar contracts; no public/private explanatory provenance. | contract shapes; source audit; test_simplified |
| 04–05 | COMPLIANT | Available valid subset, None/zero distinction and mandatory actual Clock determination time. | 10577 expected scalars; independent LPB40/None/Clock probes |
| 06–07 | COMPLIANT | Distinct shared Pain/Bliss types; legacy occurrence interfaces removed; no Bliss algorithm. | strict field/export tests; dependencies.json |
| 08–09 | COMPLIANT | Per-channel received cursor; active-only gap idempotence; historical/future contradictions reject atomically. | F01/F02 regressions; independent gaps/ordering |
| 10–12 | COMPLIANT | Explicit previous/next-only transition; complete reset without fragment transfer/history. | transition regressions; independent reset;500epochs |
| 13 | COMPLIANT | Immediate affected reset for unknown gap and forward resume. | independent channel reset;500unknown gaps |
| 14 | COMPLIANT | Shared frozen homogeneous signals batch, synchronous/no partial failure batch. | batch/resource/cleanup tests |
| 15 | COMPLIANT | Standalone simplification, complete mandatory fixtures, measured resources/performance/audit. | 23 regressions;20 independent probes; full long/stress; packaging blocked |

## Public contracts and dependencies

FAR.contracts owns separate frozen LocalPainState/LocalBlissState with exactly id/sensor_id/detector_id/detected_at/intensity. Strict UUID/nonnegative integer timestamp and finite [0,1] or None validation reject bool/NaN/infinity. DetectorResultBatch[T] contains only a homogeneous immutable signals tuple. No compatibility alias is kept for LocalPain,LocalBliss or AudioPainStateBatch. LocalPainState is no longer defined/exported by the detector package. LocalBlissState does not implement a Bliss detector. None means no valid contribution; zero means available measurements aggregate to zero; other unavailable mechanisms do not block progress. LPB40 and channel maximum remain unchanged. Actual Shared Clock sampling occurs after aggregate determination, before UUID/state allocation, for every value including None/zero.

AudioDiscontinuityDetails.registration is previous/current and next_registration optionally supplies next. Restart/reconfiguration require next; other reasons prohibit it. Transitions prohibit all gap coordinates, identify every monitored channel, match current previous exactly and validate compatible next before reset. This rejects contradictory unused coordinates rather than silently ignoring them. Initial binding is not an implicit reconfiguration; unknown-epoch chunks reject. Producer epoch uniqueness is an explicit assumption, with no history retained to verify it. Clock/logical IDs/profile/lifecycle persist; all epoch computations reset without old terminal-fragment transfer.

[Dependency index](simplification-rev1/dependencies.json) classifies production/test/documentation/research/historical references across all required repos. No excluded production repository imports a retired local affect interface. Shared EvidenceInterval, AudioEvidenceSpan, SensorDiscontinuity and raw sensory schemas remain because their roles are independent; only the approved transition variant and affect types changed. Memory Pain/Bliss and all excluded repositories are byte-identical to baseline. New state-to-Memory mapping remains OPEN/outside scope. Source imports/exports passed; packaging is separately limited below.

## Removed structures and resource proof

Removed exposure lineage, range/source evidence indexes, union/projection/cache/coverage/duplicate processing, public contribution/context/completeness records, historical chunk records, notification ledger, completed-gap map, epoch set and output reference accounting. Private _Contribution retains only value and support endpoint; six _MechanismId identities remain private. All six DSP/profile class ASTs and spectral source are preserved. No disabled alternative implementation remains.

Per-channel owner state is bounded by lookback samples, six schedule steps/contribution slots, transient previous(level,midpoint), exposure scalar/observed endpoint, current cursor/run and one active gap. Active gap facts merge until valid resume, when coordinates clear. Known<=150ms gaps freeze E across missing time, longer gaps reset E, unknown gaps immediately reset affected state. Actual valid exposure terminal fragments are finalized for ordinary gaps. No samples span a missing range. Every received missing frame range is classified before cursor advance; received cursor is separate from completed evaluation frontier. Admission checks across channels precede mutation; postmutation failures fail-stop and return no partial successful batch. Cleanup retry remains available without replay.

Only four obsolete resource-limit fields were removed: max_retained_chunk_records/max_retained_source_spans/max_discontinuity_ids/max_batch_span_references. All unrelated defaults remain. Logical charges cover samples64each, fixed32768, FFT scratch96*fft+64*window, lane4096+32integer widths, private contribution512+2widths, output512+width, and cached current-registration Unicode storage. Integer reserve32+4*ceil((max_integer_bits+64)/30) covers configured widths plus arithmetic slack. Registration size1024+sum(128+4*len(identity)) is checked pre-reset. No live-key dictionary-capacity issue from research A1 is carried forward. The independent resource probe compares representative graph+batch shallow bytes for1/4channels and128/2048-bit limits; it is not a universal allocator/RSS proof. Allocator fragmentation, borrowed Clock/profile/caller PCM and returned caller history are separate. Fixed cardinality plus explicit byte/coordinate/input limits establish structural bounds; finite measurements alone do not prove infinite operation.

| Original limit | Classification |
| --- | --- |
| max_channels | Still required |
| max_input_duration_ns | Still required |
| max_raw_lookback_duration_ns | Still required |
| max_retained_chunk_records | Obsolete due to D01–14 |
| max_retained_source_spans | Obsolete due to D01–14 |
| max_discontinuity_ids | Obsolete due to D01–14 |
| max_states_per_operation | Still required |
| max_batch_span_references | Obsolete due to D01–14 |
| max_logical_state_bytes | Implementation-specific charging adjustment |
| max_identity_utf8_bytes | Still required |
| max_integer_bits | Still required |
| max_frequency_knots | Still required |


## Test migration and numerical verification

The actual optimized baseline passed69 regressions in44.324s and14 independent checks before/using its isolated frozen source. Historical broader22181state/1078mutation records remain unchanged and are not passed off as new scalar equality tests. The new current suite passes23 top-level tests, including all six supported rates with1/2/4channels, strict contracts, LPB40/None/zero/expiry, planar/irregular partitions, gaps/unknowns/epochs, fail-stop/resources/lifecycle. The independent reviewer executes20 additional probes plus static and resource checks.

Five original detector test modules are moved byte-identically into simplification-rev1/historical-tests. They are historical assertions, not falsely reported passing under an incompatible API. [Test migration register](simplification-rev1/test-migration.json) records each old assertion, location, retirement authority and replacement evidence; the shared strictly-positive occurrence test is replaced by scalar zero/None checks while unrelated sensory/time/sensitivity tests remain. Evidence/lineage/old bounds/implicit epochs/lifetime aliases are retired by D01–14. Preserved numerical/safety intent is checked by the new suite, isolated baseline comparison and reviewer oracles. Top-level test counts differ because architecture-specific assertions are replaced, not because69 old tests were claimed compatible.

An initial .1-second four-channel one-frame differential case hit the old detector's default logical resource limit. Final differential one-frame cases are explicitly .03seconds on both implementations, with no relaxed old limits; other cases are .1seconds. This selected18-case comparison is separate from the mandatory full5-second stress. The exact baseline/current records match for10577 evaluations and10577 scalar states across mono/stereo/four silence, positive, mixed, invalid, one-frame and irregular input. Records include evaluation order/boundaries, individual response v,RMS,level,peak,E and expected new scalar derived independently from old currently VALID roster. Clock identities/state UUIDs/full oldpublic metadata are intentionally not compared. Old incomplete numerical lower bounds become scalar values; no valid roster becomes None. Static review independently confirms unchanged _spectral bytes, intrinsic profile ASTs, preserved numerical _evaluate AST after documented evidence/time/record removal, and identical _due/_drain schedules/order. The initial gap-boundary test expectation was corrected to include valid terminal-fragment decay; numerical production code was not changed to fit it.

## Complete mandatory fixtures

| Fixture | Frames / evaluations | Outcome | Wall / CPU seconds | Independent expected result |
| --- | --- | --- | --- | --- |
| 40s exposure/decay | 1920000 / 125320 | PASS | 6.081253 / 5.859375 | onset990144 (20.628s); max analytic error1.24689614189e-09 |
| 5s one-frame stress | 240000 / 15653 | PASS complete | 40.543489 / 38.921875 | 240000frame full five-phase input; no resource failure |

The40s fixture uses30s RMS-27dBFS1kHz with flat frequency override followed by10s valid silence,250ms partitions. Analytic E(t)=3.5*(18/35)^1.1*(1-exp(-min(t,30)/35))*exp(-max(t-30,0)/35). Solving the approved onset threshold and rounding to exposure schedule gives990144; this is exposure onset, not first aggregate pain. Total evaluations125320 are schedule-derived. Error must remain below1.3e-9; no historical160chunk/reference requirement applies.

The stress plan declares240s budget before execution. Exact phases are1s zero,1s1kHz RMS-70dBFS with sqrt(2) normalization,1s constant0.8,1s weak sinusoid,1s zero, all240000 individual frames. Candidate uses unchanged unrelated default limits; retired provenance fields no longer need oversized stress overrides. Result records exact processed frames, output count, CPU/wall, latency and retained checkpoints. Completion is not real-time: stress RTF is 0.123.

## Sustained bounded-state evidence

| 10s workload | Wall / CPU s | RTF | Output count | Final samples / contribution slots | Allocation trace |
| --- | --- | --- | --- | --- | --- |
| silence | 5.692 / 5.547 | 1.757 | 31320 | 4800 / 6 | [336196, 514088] |
| weak | 2.008 / 1.938 | 4.979 | 31320 | 4800 / 6 | not traced |
| positive | 2.114 / 2.000 | 4.731 | 31320 | 4800 / 6 | not traced |
| mixed | 2.000 / 1.953 | 4.999 | 31320 | 4800 / 6 | not traced |
| transient | 1.938 / 1.891 | 5.159 | 31320 | 4800 / 6 | not traced |
| invalid | 0.923 / 0.906 | 10.838 | 22799 | 388 / 3 | not traced |

One-second checkpoints, long exposure accumulation/decay and stress checkpoints record retained samples, slots, current registration and active gap count. Additional500cycles execute1500known gaps (short/equality/long),500unknown gaps and500authorized epoch transitions, with working-set and owner-shallow checkpoints. There is no lifetime-growth collection; reset drops old epoch state. Shallow owner size is diagnostic, excludes runtime/class internals and is not equivalent to RSS. Traced silence includes harness latency/checkpoint arrays; these increasing harness arrays are not detector-owned history. Each workload discards returned batches. The injected test CounterClock does not retain read history. Borrowed Clock-owned internals in other tests remain caller-owned.

## Fresh paired performance

Final cohort: one second48kHz silence,10ms chunks,0.1s consistent mono warm-up, separate processes,3repetitions per implementation/channel, interleaved old/current ordering, same actual AgentClock(ManualTimeSource). Every run records source fingerprints and exact resource configuration. Timings include input chunk creation/waveform helper work in the processing loop; baseline and candidate are identical in that respect. CPU/wall are separate. Earlier counter-clock and initial AgentClock cohorts are preserved in named subdirectories and are not merged. Earlier cohorts overlapped expensive research activity; final paired cohort ran after it. Source-only private resource charges were strengthened before finaltimings. Working-set/environment variation remains possible; no OS/power/priority setting was changed.

| Channels | Version | Median wall s | Wall min–max | Median CPU s | RTF | p50/p95/p99/max ms (median per-run) | States | Wall speedup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | baseline | 0.514332 | 0.498–0.525 | 0.484375 | 1.944 | 4.542/7.733/9.544/12.118 | 3120 | 1.00× |
| 1 | current | 0.197555 | 0.161–0.209 | 0.203125 | 5.062 | 1.684/3.316/3.724/3.925 | 3120 | 2.60× |
| 2 | baseline | 1.270609 | 1.231–1.302 | 1.203125 | 0.787 | 12.252/17.227/19.115/21.246 | 6240 | 1.00× |
| 2 | current | 0.348261 | 0.331–0.403 | 0.343750 | 2.871 | 3.194/5.565/6.305/6.663 | 6240 | 3.65× |
| 4 | baseline | 3.501193 | 3.494–3.689 | 3.375000 | 0.286 | 34.610/44.362/47.848/54.544 | 12480 | 1.00× |
| 4 | current | 0.889965 | 0.812–0.917 | 0.843750 | 1.124 | 8.504/12.768/15.980/17.109 | 12480 | 3.93× |

Applicable Gate E target is mono median process latency below10ms for10ms input and four-channel aggregate throughput at least real-time. These representative final silence measurements meet those standalone targets. Stereo also exceedsRTF1. Four-channel per-process tails can exceed10ms and available average headroom is limited; burst backlog is possible even when average throughput catches up. No CPU reservation, concurrent FAR runtime, sensor acquisition, absolute scheduling deadline or full integration readiness is proved. One-frame stress is explicitly slower than real-time. Sustained10s workloads above establish their own throughput, not a full-runtime guarantee.

The workstation baseline metadata records Python3.14.2/NumPy2.4.6/Windows11build26300/CoreUltra7 155U,14logicalCPUs/GILenabled. Historical feasibility timings0.859/3.721/7.900 came from a different cohort; source-paired new baseline is used for speedup. Old/new CPU-time differences and wide historical wall spreads prevent attributing timing changes to a specific thermal/power/background cause. No such cause is claimed.

## Final process CPU breakdown

The current profile uses process_time_ns and wraps only process calls; self categories are disjoint and sum exactly to the profile total. Small intervals can quantize to15.625ms; profiler overhead is substantial. These are diagnostic instrumented CPU fractions, not unbiased uninstrumented timing. DSP/window/scalar math, aggregation/validity, scheduling, ingestion, UUID/Clock, public validation, batch assembly and resources remain. Retired provenance operations are absent, not merely cheaper.

| Disjoint category | CPU self s | Share |
| --- | --- | --- |
| Shared containers/hash/support | 2.265625 | 42.40% |
| DSP/window extraction/math | 1.234375 | 23.10% |
| Scalar aggregation/validity | 0.921875 | 17.25% |
| Scheduling | 0.265625 | 4.97% |
| Shared public validation/input shape support | 0.218750 | 4.09% |
| Resource accounting | 0.203125 | 3.80% |
| UUID generation | 0.109375 | 2.05% |
| Clock reads | 0.093750 | 1.75% |
| Input validation | 0.015625 | 0.29% |
| Sample ingestion/continuity | 0.015625 | 0.29% |
| Immutable record construction | 0.000000 | 0.00% |
| Process/batch assembly self | 0.000000 | 0.00% |

Raw per-function cumulative edges/times are in profile.json/current.pstats and overlap; they are not added as totals. Immutable generated constructor frames may merge in pstats. Batch tuple construction is inline process self/shared containers; generic batch validation is shared-public validation. Clock profile uses an incrementing structural Clock; actual AgentClock overhead is included in paired throughput/delivery, so this fraction is not a measurement of AgentClock locks. Exact _union/_spans/_span_key/_validate_coverage/_index_source calls are asserted absent. No native/persistent implementation was introduced.

## Caller-visible delivery

| Input ms | States | Total process ms | Positive snapshot→caller ms | detected_at→Clock after return ms |
| --- | --- | --- | --- | --- |
| 10.0 | 23 | 1.0402 | 0.3281 | 0.3367 |
| 100.0 | 300 | 18.7514 | 18.2529 | 18.2620 |
| 250.0 | 768 | 43.5045 | 43.0644 | 43.0718 |

These are representative single instrumented actual AgentClock measurements, with input already in memory. Positive detection is earlier than successful batch return because remaining evaluations still run. The same-timebase Clock-after-return difference includes a small extra read delay. No acquisition/delivery-network latency is claimed. Synchronous visibility/operation failure atomicity remains; no callback, iterator or partial delivery was added.

## Packaging, audit and readiness

Both isolated copied projects were attempted with pip wheel --no-build-isolation --no-deps --no-index. Existing setuptools.build_meta is unavailable; exact BackendUnavailable traces are retained. Wheel/sdist/installed-distribution readiness is UNVERIFIED/BLOCKED, with no missing dependency installed and no package metadata/dependency change. Source imports, separate public state types and retired export absence pass. No installed-package readiness is inferred from source tests.

The [independent reviewer](simplification-rev1/independent/independent-review.md) did not implement the refactor and derived20 own probes and static/resource checks. The reviewer found transition coordinates could initially be silently ignored; SA-01 was fixed by the strict previous/next-only variant and rerun. No remaining confirmed functional defect was found in the reviewed paths. Long/stress records were independently source/data reviewed, not independently re-executed; their implementation-side executions are distinguished. Reviewer source fingerprints identify the tested final production code.

| Readiness dimension | Verdict |
| --- | --- |
| Architecture implementation | IMPLEMENTED: D01–15 with explicit scope/readiness limits |
| Functional correctness | VERIFIED by current23 regressions + independent20 probes for tested requirements |
| Numerical correctness | VERIFIED preserved path/static proof +10577 differential evaluations + analytic40s |
| Resource boundedness | STRUCTURAL/EMPIRICAL evidence; logical fees and representative graph checks; no universal RSS guarantee |
| Stress verification | PASS complete240000frames under declared240s budget |
| Real-time readiness | Representative standalone silence targets met; tails/one-frame/concurrent runtime remain limitations |
| Independent audit | Independent targeted audit passed; long/performance executions source/data reviewed, not independently rerun |
| Packaging readiness | BLOCKED: missing setuptools.build_meta; wheel/sdist/install unverified |
| Integration readiness | NOT IMPLEMENTED / OUT OF SCOPE; Memory mapping OPEN |

## Repository integrity and reproducibility

Baseline1314pre-existing files/ten repository HEADs and staging were recorded. [Integrity verification](simplification-rev1/integrity-verification.json) checks every file outside the exact authorized change set, and confirms byte-identical archived removed tests. All prior audit/research/design evidence is preserved, including309optimization evidence files and report. Exact modified/removed/added paths are machine-readable. Changed source diff and final source copies/fingerprints are retained. No excluded repository was modified. Ignore/build/cache/Git internals remain outside the file census as declared at capture.

See [evidence README](simplification-rev1/README.md) for reproduction commands, archived test migration, environment and source fingerprints. This concludes standalone work. Downstream integration requires separate explicit owner authorization.
