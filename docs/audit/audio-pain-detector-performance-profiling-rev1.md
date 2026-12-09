# Audio Pain Detector — Performance Profiling, Revision 1

2026-12-09. No optimization or remediation was implemented. See the [technical audit](audio-pain-detector-independent-technical-audit-rev1.md) for correctness findings and separate readiness verdicts.

## Method and environment

Environment: Windows 11 build 26300, Intel Core Ultra 7 155U, 14 logical CPUs, registry nominal 2688 MHz, 64-bit CPython 3.14.2 and NumPy 2.4.6. `baseline.json` and `hardware.json` preserve details. CPU affinity, power policy, temperature and background host load were not controlled; nominal frequency is not measured execution frequency. No additional dependencies were installed.

Timing uses perf_counter/perf_counter_ns and process_time. RTF is **audio seconds / measured wall seconds**. Wall measurements include input construction and evidence-reference counting unless a field explicitly says process latency. Process latency brackets only `process()`. Setup/preload and final cleanup are outside the measured interval. Warm-up is a separate 100 ms run for the original benchmark; the representative matrix includes explicit startup and preloaded cases. Short cases are not treated as steady-state certification.

Modes were executed serially: existing tests, original-workload baseline reproduction, independent correctness/matrix/delivery/CPU profiles, allocation tracing, and a wall-budgeted stress attempt. Cheap source/metadata inspections occurred during some long runs; no other audit compute benchmark ran concurrently. cProfile and tracemalloc are separate experiments. Instrumented times never stand in for uninstrumented throughput.

There are two timing harnesses:

1. The original `benchmarks/synthetic.py:run` function, with the real AgentClock/ManualTimeSource, for repeated one-second silence and tracing comparisons.
2. The independent audit runner, with an instrumented integer Clock, for the two 40-second analytic replays, representative matrix and CPU/delivery probes. It retains a Clock read log; its extra allocations are identified separately. These timings are not directly interchangeable with the original harness.

Raw `.pstats` files are authoritative for CPU profiling. `cpu-profiles.json`, `profile-analysis.json`, `original-clock-control.json` and `allocations.json` provide summaries. Profile self time is disjoint by function; cumulative times include descendants and **must not be added together**. Python-level instrumentation affects absolute times. Native FFT internals are visible only through their enclosing NumPy calls.

## Baseline reproduction and variability

“Evidence references” below means the sum of aggregate and contribution evidence tuple lengths across returned states. It counts shared/transitive references again across snapshots. It is not a measured traversal, copy or unique-allocation count; the earlier report's “traversals” wording is not independently substantiated by that counter. CPU call counts and allocation observations are separate evidence.

| Workload | Historical wall s | Audit wall s, min / median / max | Repetitions | RTF using audit median |
|---|---:|---|---:|---:|
| Mono, 1 s silence, 10 ms chunks | 1.073 | 2.719 / 3.005 / 3.039 | 3 | .333 |
| Four channels, same input | 6.156 | 16.611 / 16.679 / 18.293 | 3 | .0600 |
| Mono, allocation tracing enabled | 2.890 | 9.109 / 9.365 / 10.248 | 3 | .107 |
| Mono, 40 s load/decay, 250 ms chunks | 48.958 | 145.802 / 147.809 / 149.816 | 2 | .271 |

The 40-second rows use the independent Clock, unlike the historical benchmark; they reproduce its stimulus, model, source partition and exact counts, not its complete harness environment. Both derive onset/count expectations independently and meet the reported 1.3e-9 analytic-error bound.

| Original-harness process latency | Median of run p50 | Median of run p95 | Median of run p99 |
|---|---:|---:|---:|
| Mono | 26.97 ms | 46.87 ms | 48.28 ms |
| Four channels | 166.65 ms | 231.96 ms | 253.69 ms |
| Mono traced | 93.01 ms | 111.92 ms | 123.87 ms |

Counts reproduce exactly: mono 3,120 states and 82,285 published evidence references; four channels 12,480 states and 1,283,746 published references. The 40-second runs each give 125,320 states, 15,175,918 published references and 160 retained exposure spans/chunk identities. The largest measured successful batch is **785 states**, in the 40-second 250 ms replay. This is an observation, not the configured maximum of 8,192.

Timing differs substantially from the earlier artifact and also between audit harnesses. Extra original-clock control runs take 2.789 and 2.967 seconds, while an independent-clock mono matrix case takes .837 seconds. Source-call counts and bottleneck proportions remain similar. A cProfile original-clock control places Clock-view `now` at only .118 s cumulative out of about 8.216 s instrumented wall time; Clock work cannot by itself explain that broad multiplier. Do not interpret the harness difference as an implemented speedup or assign it conclusively to a code regression. Historical results lack a matching source fingerprint and controlled power/load record. The current audit's immutable working-tree fingerprint is available.

## Representative benchmark matrix

`benchmark-matrix.json` stores every case's audio duration, CPU/wall time, RTF, p50/p95/p99/max process latency, outputs/references, maximum batch, retained raw frames/chunks/lineage, and resource outcome. The representative selection avoids a costly full Cartesian product.

| Workload | Audio s | Block | Wall s | RTF | States | Evidence references |
|---|---:|---:|---:|---:|---:|---:|
| Positive .8 constant | .25 | 1 ms | .710 | .352 | 768 | 241,452 |
| Same | .25 | 5 ms | .255 | .981 | 768 | 50,895 |
| Same | .25 | 10 ms | .211 | 1.187 | 768 | 26,789 |
| Same | .25 | 20 ms | .223 | 1.123 | 768 | 14,901 |
| Same | .25 | 100 ms | .184 | 1.361 | 768 | 6,109 |
| Same | .25 | 250 ms | .223 | 1.122 | 768 | 4,462 |
| Mono silence | 1 | 10 ms | .837 | 1.195 | 3,120 | 82,285 |
| Stereo silence | 1 | 10 ms | 2.118 | .472 | 6,240 | 323,671 |
| Four-channel silence | 1 | 10 ms | 5.732 | .174 | 12,480 | 1,283,746 |
| Weak 1 kHz | .25 | 10 ms | .198 | 1.262 | 768 | 17,234 |
| Mixed 1/6 kHz | .25 | 10 ms | .228 | 1.098 | 768 | 26,789 |
| Short repeated transients | .25 | 10 ms | .247 | 1.012 | 768 | 26,789 |
| Invalid runs | .25 | 10 ms | .091 | 2.740 | 549 | 1,696 |

Invalid data reduces the number of completed valid evaluations; that row is not a faster implementation of equivalent valid evidence. Positive, silence and transient columns are different workloads; no suppression is inferred from their startup counts. Rate/channel count correctness is checked separately across all six rates and 1/2/4 channels. Randomized stereo layout/order/subset behavior is functional evidence, not a fully repeated performance matrix. All successful matrix cases stay within their declared resource limits.

The following are explicitly omitted or incomplete: full five-second one-frame positive-history completion; performance at every rate; three channels; every channel-subset timing; all frequency-boundary/leakage combinations; long randomized outages; exhaustive resource-bound intersections; and long real-time integration. No shorter case is claimed as a pass for an omitted larger one.

## CPU attribution

The primary cProfile mono/four-channel experiments use the independent Clock and one second of silence in 10 ms chunks. Total profiled self time is 2.874 / 19.583 seconds respectively. All table entries below are **self** time; the rows partition profiler self time, including an explicit residual bucket.

| Disjoint category | Mono s | Four-channel s |
|---|---:|---:|
| Hash/equality: UUID, generated dataclass and built-in hash | .594 | 4.217 |
| Shared/local contract validation frames | .519 | 3.817 |
| Provenance construction, union and retention frames | .416 | 2.383 |
| Dataclass reflection | .137 | .927 |
| Scheduling frames | .105 | 1.147 |
| Aggregate/lifecycle/projection coordinator frame | .091 | .827 |
| Mechanism DSP/coordinator frame | .114 | .472 |
| Spectral/FFT Python frames | .058 | .196 |
| Resource accounting | .037 | .150 |
| Ingestion/process frames | .009 | .016 |
| Input validation coordinator frames | .004 | .005 |
| Other runtime, comprehensions, dispatch and nested numeric calls | .790 | 5.425 |

The first four categories alone account for approximately **58%** of self time in both cases. This is an attribution of executed frames, not a claim that all of that time can be removed. Reflection/hash work has multiple callers; the grouping does not pretend to apportion every primitive to one conceptual feature.

| Important function | Mono self / cumulative s | Four-channel self / cumulative s |
|---|---|---|
| `_spans` | .314 / .714 | 1.263 / 2.840 |
| `_union` | .097 / .569 | 1.108 / 6.917 |
| `_snapshot` | .091 / 1.134 | .827 / 11.429 |
| `_evaluate` | .114 / 2.355 | .472 / 16.265 |
| `_drain` | .053 / 2.629 | .496 / 18.989 |
| `_due` | .052 / .106 | .651 / 1.376 |
| `_validate_state` | .219 / .408 | 1.355 / 2.853 |
| Shared `_validate` | .188 / .364 | 1.512 / 2.842 |
| `_check_limits` | .033 / .084 | .135 / .506 |
| `uuid4` | .010 / .025 | .044 / .109 |
| spectral `spectrum` | .037 / .072 | .119 / .224 |
| NumPy `rfft`, cumulative only | .022 | .079 |

Nested cumulative rows overlap. For example `_evaluate` includes `_snapshot`, which includes `_union` and state validation. They are useful stack views, not additive cost categories.

FFT accounts for 374 / 1,496 calls, exactly fourfold scaling, and less than 1% of total profiled self time through its enclosing rfft cumulative time. Eliminating FFT alone cannot close a multi-fold throughput gap. Spectral gates and scalar responses are not the primary bottleneck in these cases. There is no measured justification for changing them.

PCM decoding/channel extraction (`frombuffer`, reshape/slices), list ingestion, window conversion (`asarray`), reductions, spectral math and ODE updates remain present in raw profiles. Function-level profiling does not isolate every arithmetic statement within `_evaluate`, nor every temporary native allocation. Those subcosts are explicitly **not individually measured**. Resource accounting is a modest fraction; its current reference counter is incremental, not a quadratic rescan of the entire result batch. General claims that all result accounting is O(batch²) would be incorrect for this baseline.

## Allocation and immutable publication

The mono/four-channel profilers count these post-initialization calls:

| Record | Mono | Four channels | Interpretation |
|---|---:|---:|---|
| LocalPainState | 3,120 | 12,480 | One construction per emitted state |
| AudioEvaluationContext | 3,120 | 12,480 | One per state |
| MechanismContribution | 4,244 | 22,964 | Includes new evaluated and expired records |
| AudioEvidenceSpan | 18,638 | 200,432 | Newly constructed/merged span records, approximately 5.97 / 16.06 per state |
| EvidenceInterval | 6,340 | 25,060 | Approximately two per state plus input records |
| AudioPainStateBatch | 100 | 100 | One per processing call |

Span/state/context post-init counts correspond to constructor calls in this profiled path. Input registration/payload validators are also explicitly invoked again by preflight, so their post-init call counts are **not** unique-object allocation counts. cProfile does not count every tuple/list/native allocation. No total allocated bytes per evaluation is asserted.

Tracemalloc's separate .2 s positive 10 ms experiment emits 613 states, peaks at 462,695 traced bytes and retains 262,774 bytes before cleanup. Largest live deltas: owned sample floats/list at D:486, 160,448 bytes / 4,885 blocks; UUID-reference list at D:487, 43,232 bytes; audit Clock logging approximately 40,992 bytes. It deletes returned batches each iteration, so these are live/retained measurements, not accumulated allocation churn. Freed temporary arrays/tuples are visible only through the peak, not a complete allocation history. Output-retention behavior would increase caller-owned memory separately.

The repeated original-harness traced runs peak near 426,817 bytes. Whole-process peak working set in those runs is around 47.8 MB, including interpreter/libraries and prior allocations; it is not private detector usage or a per-case RSS reservation. The raw sample store is Python lists, not retained ndarrays. DSP arrays are temporary; source arrays/bytes remain caller-owned.

Frozen registration and unchanged MechanismContribution records are already shared between snapshots. Exposure-union tuples can reuse unchanged span objects. Thus “no structure sharing exists” would be false. Remaining work includes repeated scanning, hashing, sorting, merging, projections and validation around those shared objects.

## Provenance and history scaling

At equivalent .25 s positive input and exactly 768 states, changing 250 ms chunks to 1 ms chunks increases published reference counts from 4,462 to 241,452, about 54-fold, and increases wall time from .223 to .710 s in that selection. Exposed count is unchanged; provenance partitioning changes cost. These single runs establish sensitivity, not a precise asymptotic fit.

For a measured .1 s positive tail with 100 ms chunks, preload 0 / 1 / 5 seconds yields retained lineage 1 / 11 / 51, published reference counts 1,500 / 6,909 / 24,913 and wall .072 / .085 / .109 s. The startup case has 300 states versus 313/314 for steady tails, so it is not a perfectly normalized history-only comparison. With 250 ms preload chunks the same five-second history uses 21 spans and the tail takes .089 s. Duration alone does not determine cost; distinct evidence chunks matter.

Source reasoning explains the measurements:

- `_spans` scans each window's frame UUID references, O(window frames), repeatedly even when many adjacent IDs are the same. In the mono profile UUID equality executes about 932,791 times; four channels about 4,194,130.
- `_union` traverses incoming references, hashes nested immutable records, sorts unique spans and merges overlaps. Average hashing work grows with references; sorting is O(U log U) in unique spans. Python/library implementation and overlap affect constants and exact paths.
- `_snapshot` scans six contributors per channel, builds union/projection tuples and validates the new record; valid exposure evidence brings its retained prefix to later snapshots.
- `_trim` revisits raw reference buffers and retained lineage on ingestion slices/calls. Very small caller chunks amplify that fixed-lookback work even without exposure accumulation.
- Flat public tuple materialization and UUID projection can require linear work in changed historical content. Repeated sorting/revalidation and temporary reconstruction are not themselves mandated by that contract.

The full five-second one-frame fixture was attempted with the exact documented stress-limit overrides: 300,000 chunk records, 600,000 retained span references, 20,000,000 batch references and 512 MiB logical budget. It stopped at the 120 s wall budget after **12,664 frames, .263833 s audio, 809 process states**, without a resource exception. At .1 s it had taken 10.19 s; at .2 s, 74.21 s. It never reached the positive segment. The full requested workload is **NOT EXECUTED TO COMPLETION**, not passed. This specifically demonstrates a window-provenance fragmentation cost during initial silence; it does not demonstrate long positive exposure under one-frame partitioning.

Exact non-forgetting exposure means growing history at fixed nonzero chunk rate until an approved reset/cap. Infinite exact history plus bounded memory cannot become an indefinite-success guarantee through optimization. D1 already accepts this limitation. Internal representation improvements can substantially reduce overhead without resolving that fundamental information requirement.

## Channel scaling and output costs

The recorded stress source snapshot and its later reproduction correction for an unexecuted weak-phase RMS normalization are documented in the audit README. The processed prefix was unchanged. Do not infer completion of either future weak or positive phases from these timing records.

The representative mono/stereo/four-channel walls are .837 / 2.118 / 5.732 s, ratios 1 / 2.53 / 6.85. Outputs scale 1 / 2 / 4, but published reference counts scale 1 / 3.93 / 15.60. Each channel-triggered snapshot includes the current roster/evidence across channels. `_drain` also rescans all channel/mechanism schedules for every result. This creates super-proportional work around a linearly growing number of DSP evaluations.

The four-channel profiler constructs about 10.75 times as many span records as mono, despite four times the state count. Its `_union` cumulative time grows about 12.15-fold. `_due` calls rise from 36,678 to 539,052, about 14.7-fold, reflecting repeated all-lane scheduling scans. FFT calls only grow fourfold. These observations support metadata/scheduling explanations; they do not justify blaming FFT.

Normalized profiled self cost is about 921 µs per completed evaluation/state for mono and 1,569 µs for four channels. Uninstrumented matrix totals are about 268 / 459 µs per state; original-harness medians about 963 / 1,336 µs. Do not mix these as one benchmark distribution. Dividing wall time by reference visits gives a workload-normalized ratio, not a causal per-reference operation cost; no universal constant is estimated from it. All successful paths preserve one required snapshot per completed evaluation.

## Internal detection versus caller visibility

The instrumented Clock supplies monotonic integer readings at the same protocol boundaries; `delivery-latency.json` records actual elapsed readings, constructor timing and return time.

| Chunk | States | Full process wall | First positive → caller access |
|---|---:|---:|---:|
| 10 ms | 23 | 4.85 ms | 1.70 ms |
| 100 ms | 300 | 66.22 ms | 64.36 ms |
| 250 ms | 768 | 171.06 ms | 169.41 ms |

These are synthetic high-level startup inputs with no exposure preload. Internal lower-bound detection occurs early, before slow paths warm, but remaining evaluations, result construction and return retain it inside the same synchronous call. The JSON separately records time spent in the batch validator; tuple conversion occurs before that wrapper and is not included in its isolated constructor figure. Downstream transport time is **NOT MEASURED**.

This is a material latency limitation, not proof that the approved batch API was secretly made asynchronous or event-driven. Changing to callbacks/iterators/partial publication would change public delivery and operation atomicity and needs owner approval. Choosing smaller already supported caller chunks is an external scheduling option, with the measured provenance-cost tradeoff; it is not a free throughput optimization.

## Real-time/backlog assessment

For a serialized caller receiving one 10 ms chunk every 10 ms, assume no queue drops, no parallel processing of one instance, and constant measured service cost. The repeated original four-channel median needs about .1668 s service per .01 s audio: waiting work grows by approximately **15.68 wall seconds per second of arrivals**, or about **.940 seconds of unprocessed audio per wall second** once continuously busy. Using the independent four-channel matrix gives about 4.73 seconds of added service work / .826 s unprocessed audio per second. These are illustrative average-rate estimates, not measured integrated queues or tail guarantees.

Original mono medians also show average backlog risk, while some independent mono short cases have RTF≥1. Even those have process p95/p99 above a 10 ms arrival period and worsening history/partition costs. RTF≥1 on short mono silence does not certify bounded latency. Resource caps permit some useful coarse-chunk finite sessions (the 40 s case succeeds); they do not promise every input duration/channel/partition combination can run indefinitely or even reach an affect onset under expensive one-frame delivery.

Standalone throughput, synchronous return latency, future Thalamus delivery and full FAR runtime are distinct. Only the first two are measured here.

## Prioritized optimization backlog — recommendations only

Benefit estimates below are opportunity bounds/qualitative expectations, **not measured speedups**. Re-measure after every change, preserve all outputs and run the corrected gap/contract tests first.

| Priority / classification | Measured target and source | Mechanism, benefit uncertainty, complexity and memory | Risks, regression evidence and approval |
|---|---|---|---|
| 0 — correctness remediation | F01–F04, D gap/preflight and L/C validators | Restore existing invariants before optimizing; performance benefit not claimed. Moderate bounded-history/validation work. | Add adversarial gap and constructor regressions. Requires a later remediation authorization, not a new affect model. |
| 1 — INTERNAL OPTIMIZATION | `_spans` D:221–233; UUID equality/scanning; raw span boundaries | Track chunk-ID runs/ranges and select intervals rather than compare UUIDs per frame. Reduce redundant work within the measured .714/2.840 s cumulative path; actual gain unmeasured. Moderate complexity, extra bounded index metadata but potentially fewer per-frame ID references. | Exact partial frames/channels/epoch and same-ID semantics must remain. Run one-frame, irregular, invalid multichannel and provenance containment tests. No architecture decision if public tuples remain identical. |
| 2 — INTERNAL OPTIMIZATION | `_union` D:236–245, projection D:330–344; 6.917 s four-channel cumulative | Incremental/cached canonical unions and projections, reuse immutable spans when the result is unchanged, avoid repeated deep registration hashing. High potential from union/hash/constructor costs; no justified numeric speedup. High complexity; caches must be bounded and charged, without evicting required evidence. | Preserve source union and current tuple ordering, trigger/zero dependencies, channel context, caps and lifetime. Reuse must survive close/failure and never mutate earlier results. No owner decision for identical public behavior. |
| 3 — INTERNAL OPTIMIZATION | L:78–137 and C:224–309; validation/reflection ≈23% self including dataclass reflection | Specialize validators; validate immutable metadata once; consider a rigorously trusted internal construction path while retaining strong public validation. Removing those self costs entirely is only an optimistic ceiling, not an achievable promise. Moderate/high proof burden; small cache memory. | Must first fix F03/F04, and must not weaken input atomicity or publication invariants. Test invalid public constructors, foreign context, duplicates, injected failure and all state statuses. Approval needed only if external validation guarantees change. |
| 4 — INTERNAL OPTIMIZATION | `_due`/`_drain`, 539,052 due calls in four-channel profile | Maintain next-due values and a deterministic ready structure rather than recompute every lane for each state. Scheduling self ≈5.9% in that profile plus child overhead; bounded modest state. Moderate complexity. | Preserve source endpoint, enum/channel ties, lagged expiration, gap/epoch resets and every A update. No universal hop/coalescing. No architecture decision needed. |
| 5 — INTERNAL OPTIMIZATION | `_snapshot` roster/product duplicated in validation | Incrementally retain per-channel valid products/unknown counts and update affected contributions; retain exact expiry behavior. Potential modest reduction of roster scans, not guaranteed gain. Extra O(channels×mechanisms) metadata. | Stable zero/unit/log complement, order independence and complete/partial bounds require independent oracles. No integration-model changes. |
| 6 — INTERNAL OPTIMIZATION, lower priority | `asarray`/raw slice in D:252, ingestion D:486–487 | NumPy-backed bounded ring storage may reduce list slicing/conversion and sample memory. It does not by itself solve the dominant provenance/validation cost. Moderate complexity; explicit buffer/temporary accounting required. | Preserve immutable caller backing, partition/rate equivalence and exact invalid-run boundaries. No new public buffer manager or release lifetime. |
| 7 — NOT JUSTIFIED AS PRIMARY FIX | FFT workspace/cache, S:5–13 | Compatible spectral workspace reuse may save small allocations; rfft cumulative <1% gives a strict warning against expecting multi-fold gains. Caching only identical mathematical windows is allowed. | Never reuse across incompatible source/window/channel/normalization. Do not change schedules or sensitivity. |
| 8 — INTERNAL OPTIMIZATION, low priority | `_check_limits` resource accounting, ≈.8–1.3% self | Incremental conservative counters and invariant reservation may reduce repeated max/sums. Small expected scope, low/moderate complexity and counters. | No weakened bounds, silent failures, unsafe dedup eviction or cap reset. Boundary/fault tests required. |
| Separate — CONTRACT CHANGE REQUIRED | Public flat evidence/chunk tuples | Persistent/lazy provenance handles could reduce eager materialization but alter ownership, validation, traversal and consumer costs. Not necessary to begin internal work; gain unmeasured and transferred costs likely. | Requires owner-approved schema/lifetime semantics and new consumer tests. No unauthorized summary/epsilon eviction. |
| Separate — ARCHITECTURAL DECISION REQUIRED | Earlier public delivery / indefinite operation / correlation model | Iterator/callback publication, reduced cadence, history summarization, altered integration or threshold models are semantic changes, not optimizations of this implementation. | No such change is proposed as an implicit path to a favorable result. Explicit owner decisions and new atomicity/provenance contracts required if desired. |

Proposed sequence: authorize and fix the confirmed correctness defects; lock in independent regression/oracle coverage; optimize per-frame provenance scanning and canonical union/projection reuse; simplify validation and scheduling with preserved public guarantees; then consider numeric-buffer and small allocation work. Re-run uninstrumented repeated workloads, latency, exact counts, cap failures and a resource-budgeted full stress attempt. Build/install validation is separate. There is no evidence that beginning these internal improvements requires a new pain-model architecture.
