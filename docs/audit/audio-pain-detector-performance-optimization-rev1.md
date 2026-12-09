# Audio Pain Detector Performance Optimization — Revision 1

Date: 2026-12-09. Overall verdict: **PERFORMANCE OPTIMIZATION COMPLETE WITH EXPLICIT LIMITATIONS.**

## Executive summary and verdicts

The corrected implementation was reproduced and optimized in five independently gated production phases (OPT-02/03 combined). Range provenance, canonical immutable union reuse, scalar-key projections, fully active specialized validation, indexed coverage checking and a bounded ready heap preserve the approved model and exact outputs. No unchecked construction, persistent public evidence handle, cadence reduction, retained-history truncation or resource-limit relaxation was introduced.

Functional correctness: **PASS for the executed scope**. Architecture compliance: **PASS**. Performance optimization: **COMPLETE WITH EXPLICIT LIMITATIONS**. Real-time readiness: **NOT VERIFIED; approved targets remain unmet**. Packaging readiness: **NOT ASSESSED**, a separate task. Integration readiness: **NOT ASSESSED / EXCLUDED**. H01 remains outside scope.

The complete 40-second analytic fixture passes. The full five-second one-frame fixture was attempted with its exact stimulus, corrected weak-phase RMS and original approved overrides, under a predeclared 240-second wall budget. Its partial outcome below is **not a pass**. No architecture decision is required to accept the completed internal changes; redesign, native migration, packaging work and integration remain future tasks.

## Reference implementation and controlled methodology

The reference is the correctness-remediated source captured before production edits in [baseline-source](optimization-rev1/baseline-source), with initial fingerprints and repository states in [baseline.json](optimization-rev1/baseline.json). It is not the defect-bearing original implementation. Historical audit/remediation reports, assertions and evidence were preserved.

Named reference machine: Windows 11 build 26300, Intel Core Ultra 7 155U, 14 logical processors; Python 3.14.2, NumPy 2.4.6. Source fingerprints are available for the baseline, every accepted phase and [final source](optimization-rev1/final-source.json). All benchmarks were synthetic. No microphone or physical painful exposure was used.

Each phase ran the unchanged regression discovery harness, all 14 original independent checks, all ten exact semantic fixtures, three uninstrumented original-harness mono/four-channel runs, cProfile and a separate tracemalloc run. A separate 100 ms warm-up precedes original-harness trials. Experiments ran serially; lightweight source/document inspections occurred during long runs. No two audit compute benchmarks ran concurrently. Wall time includes input construction and reference counting; process latency brackets processing only. CPU time is `process_time`. RTF is audio seconds / wall seconds.

Wall time varies materially on this shared workstation. Final primary results therefore include three mono/stereo/four-channel repetitions, and a second fresh-process alternating baseline/final comparison with three repetitions per channel count. The paired harness adds only reporting of the maximum percentile after the original timed loop. Raw trials are retained. Instrumented cProfile/tracemalloc/line-tracing/delivery times are never substituted for uninstrumented throughput.

Counts follow the original benchmark: processing outputs, with close-time partial outputs verified separately by regressions and equivalence fixtures. Published reference cardinality counts positions in public evidence tuples, including repeated immutable references. It is not a unique allocation count, byte estimate or CPU visit count.

## Corrected baseline reproduction and phase history

| Phase | Change | Mono wall s | Four-channel wall s | Incremental speedup mono / four | Cumulative speedup mono / four | Result |
|---|---|---:|---:|---:|---:|---|
| BASELINE | Corrected reference | 2.414 | 15.888 | 1.00× / 1.00× | 1.00× / 1.00× | Verified reference |
| OPT01 | Range provenance | 1.808 | 15.704 | 1.34× / 1.01× | 1.34× / 1.01× | Accepted; exact equivalence |
| OPT02 | Canonical union and projection reuse (OPT-02/03) | 2.421 | 12.634 | 0.75× / 1.24× | 1.00× / 1.26× | Accepted; exact equivalence |
| OPT04 | Specialized validation and indexed coverage | 1.202 | 8.232 | 2.01× / 1.53× | 2.01× / 1.93× | Accepted; exact equivalence |
| OPT05 | Ready heap and conservative scratch reserves | 1.260 | 7.731 | 0.95× / 1.06× | 1.92× / 2.06× | Accepted; exact equivalence |
| OPT03B | Scalar-key retirement after fragmented profile | 1.172 | 7.971 | 1.07× / 0.97× | 2.06× / 1.99× | Accepted; exact equivalence |

These are observed per-phase medians, not controlled causal estimates under identical scheduling conditions. OPT-02 mono wall time regressed in this run set while median CPU decreased; OPT-05 mono wall time also increased slightly. OPT-03b four-channel primary wall time increased slightly; its benefit is measured separately on its intended fragmented-input workload below. The later paired comparison supports the cumulative result. The ready heap was retained for its exact ordering, bounded scratch and large reduction in scheduling checks; no isolated mono speedup is claimed for it.

Baseline reproduction and per-phase raw distributions/CPU times are in [performance-summary.json](optimization-rev1/performance-summary.json), with individual commands/logs and source snapshots under `optimization-rev1/opt*/`. OPT-01 passed 63 tests, OPT-02/03 66, OPT-04, OPT-05 and OPT-03b 68; an additional final retirement regression brings the complete final suite to 69. Each phase passed the 14 independent checks and exact ten-fixture comparison before the next production phase began. No attempted production phase was rejected. OPT-06/07 were evaluated and skipped for measured reasons below.

### Implementation and complexity

- **OPT-01** — `detector.py`: `_Lane`, `_index_source`, `_spans`, ingestion, gap reset and trimming use ordered source runs plus binary search. A window query changes from scanning every sample UUID to O(log R + intersected runs), where R is retained runs. Intersections remain exact, contiguous and fail-stop on holes. Coarse chunks benefit strongly; one-frame chunks have R near the sample count, so required flat provenance remains expensive. Raw samples are unchanged. The former 64 bytes/raw-frame charge remains; 256 bytes per range is added.
- **OPT-02/03** — `_union` groups proven same-registration evidence by channel tuple and UUID integer value, sorts/merges intervals, reuses a covering immutable span and returns an existing canonical tuple only when every result object matches by identity. Mixed registrations retain the original general path. Integer UUID sorting equals big-endian UUID-byte order. `_snapshot` projects full chunk IDs with integer keys and reuses a single immutable unmapped interval. UUIDs and Clock readings are still generated/read at their original boundaries; projection construction follows the aggregate Clock read. Union work remains input/history dependent: grouping plus bucket sorting and interval merging, not constant time. No persistent union/projection cache exists.
- **OPT-04** — local `contracts.py` specializes scalar checks by exact record type, retains the reflective subclass fallback, validates all public scalars/rosters/bounds/projections/registrations/duplicates, and indexes missing dependency coverage by chunk/channel. Same-registration scalar keys replace deep dataclass/UUID hashing after registration equality is established. Coverage builds one transient index instead of scanning the entire aggregate separately for each missing dependency. Public fragmented intervals still have range-dependent worst cases; no unconditional linear-time claim is made. Shared `sensory.py` specializes only exact `AudioEvidenceSpan`, with every original check retained; all other shared validation, including generic unhashable evidence duplicate checks, is unchanged. Every public `__post_init__` remains active, including detector publication. A trusted bypass was not implemented: these checks establish new aggregate relationships and remain the defensive publication boundary.
- **OPT-05** — `_drain` creates at most six ready entries per lane, ordered by endpoint, mechanism enumeration and channel order. It updates only the consumed schedule. Full rescans O(SCM) become O(CM + S log(CM)) for S completed evaluations, C channels, M=6 mechanisms. Exact rational deadlines and partial-channel progress remain unchanged. The heap is rebuilt per drain, so no persistent scheduling cache can survive a gap/epoch incorrectly.
- **OPT-03b** — a later fragmented-input profile found `_trim` consuming 72.8% / 74.7% cumulative CPU in 30 ms silence/positive prefixes. Retirement membership now uses UUID integer values in temporary sets while retaining the original UUID objects and insertion order in `_chunks`. Exact UUID equality is equivalent to integer-value equality after strict UUID validation. This removes repeated Python UUID hashing without a persistent reference index, changed lifetime, changed admission formula or additional retained storage. Complexity remains O(retained runs + retained evidence + retained chunk records) per trim; this phase removes overhead rather than claiming constant-time retirement. A permanent independent UUID-set oracle covers positive history, invalid input, gaps, epochs, value-equal distinct UUID instances and cleanup. The additional final regression passes as part of the 69-test suite.

**OPT-06 skipped:** the updated four-channel profile spends 0.4252 s cumulatively in `fsum` including its nested generator, plus 0.0220 s in `expm1`, out of 23.4898 s: about 1.9%. Incremental arithmetic caching would add input comparisons, retained state and invalidation while leaving the dominant evidence/validation work. No division update or numerical ordering change was justified.

**OPT-07 skipped:** `spectrum` cumulative cost is 0.4430 s (1.89%); `numpy.asarray` self is 0.2940 s (1.25%, overlapping spectrum/other preparation); `rfft` cumulative is 0.1385 s within spectrum. Sample/ring-buffer or FFT rewrites do not address the measured dominant costs. No sample storage, normalization, intrinsic threshold, DSP schedule or dependency changed. [Decision record](optimization-rev1/deferred-phases.md).

## Correctness verification

- **69/69 complete regressions pass**: all 60 existing checks, including the permanent F01–F04 cases and original shared/Clock checks, plus nine new optimization tests. New coverage checks one-frame/large-coordinate intersections, trimming, invalid/epoch reset, damaged-index fail-stop, independent canonical union/containment, scalar/tuple guards and equal-registration instances.
- **14/14 original independent audit checks pass** after every accepted phase; assertions were not edited.
- **Exact semantic equivalence:** the original ten fixtures preserve all 3,573 states, their order, contexts, endpoints, completeness, every contribution/status/value/support endpoint, exact bounds, chunk projections and canonical evidence coordinates/channel attribution. No floating tolerance is used to conceal change. UUID/Clock semantics and old-output immutability are checked separately.
- **Longer seeded irregular equivalence:** ten 500 ms cases preserve all 18,608 states exactly against the isolated corrected baseline, with partitions 1/37/48/240/480/960/4800 frames and seed 20261209. Includes invalid runs, gaps, epochs, supported rates, multiple channels and huge coordinates. [Results](optimization-rev1/final03b-random/result.json).
- **Public constructors:** all 1,078 field mutations have identical accepted/rejected outcomes against the corrected reference. This compares acceptance, not exception wording. Public provenance/duplicate/missing-dependency assertions, equal registration objects, multi-channel coverage, merged/adjacent/overlap intervals and unhashable generic evidence remain covered. [Constructor evidence](optimization-rev1/opt04/constructor-after.json).
- **Sample edges:** ten probes pass: signed zero, smallest positive float32 subnormal, ±1, NaN, infinities and out-of-range ±1.01. Fault-injection, input atomicity, future/historical notification rejection, resource exhaustion, historical output immutability and cleanup retry remain in the full regression/independent suites. Range indexes are exercised after invalid input, gaps and epochs; the heap has no persistent recovery state.

[Consolidated assertions](optimization-rev1/final-verification.json), [complete final regression log](optimization-rev1/final03b/regression-final.log), [final regression command](optimization-rev1/final03b/regression-final-command.json).

### Complete long exposure/decay fixture

The complete 40 seconds at 48 kHz / 250 ms chunks produced **125,320 states**, first positive at frame **990,144 / 20.628 s**, **15,175,918 published evidence references**, and maximum analytic absolute error **1.24689614189e-09 < 1.3e-9**. All **160 source chunks** remain in the final evidence; every final span is checked against its source range and registration. Wall time was 61.669 s. [Raw result](optimization-rev1/final03b/long-exposure.json).

The onset is independently derived from S=(18/35)^1.1 and E(t)=0.1·35·S·(1−exp(−t/35)): solve E=0.75, then take the first 192-frame grid endpoint strictly above the crossing. Evaluation counts are independently enumerated from all six exact window/hop formulas, yielding 125,320. The implementation contains no hardcoded expected onset/count. Recovery after 30 seconds follows analytic decay. Cardinality is checked against 15,175,918; no reference traversal estimate is substituted for it.

## Final primary performance

Original benchmark, one second of 48 kHz silence, 10 ms chunks, three uninstrumented repetitions each. Latency columns are medians of the per-run percentiles.

| Channels | Wall min / median / max s | CPU median s | RTF | Process p50 / p95 / p99 ms | States | Published references |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.125 / 1.560 / 2.410 | 0.922 | 0.641 | 13.335 / 30.129 / 44.503 | 3,120 | 82,285 |
| 2 | 3.240 / 4.542 / 5.766 | 2.016 | 0.220 | 29.482 / 120.072 / 145.971 | 6,240 | 323,671 |
| 4 | 7.101 / 7.407 / 7.632 | 5.891 | 0.135 | 65.732 / 127.424 / 222.509 | 12,480 | 1,283,746 |

### Alternating fresh-process baseline/final comparison

Three repetitions each, alternating order across repetitions; identical original timed loop, input definitions and warm-up. Maximum process latency is reported from the same raw durations after timing.

| Channels | Baseline wall median s | Final wall median s | Wall speedup | Baseline / final CPU median s | Final RTF | Final p50 / p95 / p99 / max ms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.830 | 0.413 | 2.01× | 0.766 / 0.375 | 2.422 | 3.437 / 7.335 / 8.927 / 12.165 |
| 4 | 7.004 | 2.806 | 2.50× | 6.516 / 2.625 | 0.356 | 27.236 / 33.897 / 38.444 / 38.785 |

The two final measurement sets are shown separately because workstation variability is large. No favorable isolated run is selected as representative. [All paired trials and commands](optimization-rev1/final03b-paired), [all final primary trials](optimization-rev1/final03b-experiments/primary.json).

### Sustained execution and headroom

Five seconds of 1-channel silence in 10 ms chunks required 8.586 s wall / 4.094 s CPU (RTF 0.582), preserving 15,653 states and 428,648 references. No resource failure occurred.
Five seconds of 4-channel silence in 10 ms chunks required 37.199 s wall / 27.312 s CPU (RTF 0.134), preserving 62,612 states and 6,693,158 references. No resource failure occurred.

The per-second windows show variable latency and service times above the incoming audio budget; stable bounded streaming latency is not established. These are service-time experiments, not integrated queue measurements. With serial 10 ms arrivals and no drops, average service above 10 ms necessarily accumulates backlog. There is **no verified real-time headroom for concurrent FAR components**. The four-channel residual acceleration required for average throughput is the final wall/audio ratio in the tables; p95/p99 and history growth impose additional limits even if average RTF later reaches one.

The later paired mono window leaves an observed 58.7% of the one-second wall budget unused, but the earlier final primary and sustained mono runs do not reproduce that headroom. It cannot be promised for concurrent FAR execution. Four-channel average throughput still needs **2.81×** further acceleration in the later paired window and **7.41×** under the earlier final primary conditions. Host-condition variability is a material limitation; neither window is silently selected as the sole readiness result.


The exact approved Gate E target is mono48kHz processing median below the observed chunk duration, four-channel aggregate real-time throughput on a named reference host, and no state/source-data drops below accepted resource bounds. See the [approved proposal, Gate E](../../../FAR.intellectual-artifacts/FAR.core/docs/design/FAR-audio-pain-streaming-state-implementation-proposal-rev1.md). Targets were not replaced with the older design's different channel/median goals or with an output-thinned workload. RTF≥1 establishes average throughput only for that measured case; it is not an integration certificate.

## Representative stimuli, partitions and channel scaling

The matrix is exploratory (one run/case) and must not be used as a stable-speed certification. Original matrix cases are unchanged; additions cover one-frame fragmentation, 44.1/96 kHz, three channels, planar invalid input and longer positive histories. Additional probes cover all remaining supported rates, deterministic irregular partitions, an exact-frontier known gap and staggered channel subsets. Full Cartesian timing is intentionally avoided; all six rates and 1/2/3/4 channels are represented across these measurements and correctness tests.

| Stimulus | Audio s / preload s | Channels / rate | Block frames | Wall s / CPU s | RTF | p50 / p95 / p99 / max ms | States / references | Outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| positive | 0.25 / 0 | 1 / 48000 | 48 | 1.426 / 0.719 | 0.175 | 3.183 / 15.954 / 45.031 / 63.025 | 768 / 241,452 | SUCCESS |
| positive | 0.25 / 0 | 1 / 48000 | 240 | 0.337 / 0.312 | 0.742 | 6.050 / 11.403 / 15.061 / 15.918 | 768 / 50,895 | SUCCESS |
| positive | 0.25 / 0 | 1 / 48000 | 480 | 0.241 / 0.234 | 1.038 | 8.986 / 13.675 / 13.834 / 13.879 | 768 / 26,789 | SUCCESS |
| positive | 0.25 / 0 | 1 / 48000 | 960 | 0.225 / 0.203 | 1.110 | 17.728 / 25.978 / 26.219 / 26.279 | 768 / 14,901 | SUCCESS |
| positive | 0.25 / 0 | 1 / 48000 | 4800 | 0.307 / 0.250 | 0.815 | 92.782 / 109.412 / 110.890 / 111.260 | 768 / 6,109 | SUCCESS |
| positive | 0.25 / 0 | 1 / 48000 | 12000 | 0.327 / 0.109 | 0.764 | 324.733 / 324.733 / 324.733 / 324.733 | 768 / 4,462 | SUCCESS |
| silence | 1 / 0 | 1 / 48000 | 480 | 1.758 / 0.891 | 0.569 | 11.212 / 44.309 / 88.063 / 89.347 | 3,120 / 82,285 | SUCCESS |
| silence | 1 / 0 | 2 / 48000 | 480 | 2.474 / 1.547 | 0.404 | 18.152 / 78.377 / 95.498 / 134.873 | 6,240 / 323,671 | SUCCESS |
| silence | 1 / 0 | 4 / 48000 | 480 | 7.071 / 5.703 | 0.141 | 65.688 / 169.692 / 234.571 / 299.400 | 12,480 / 1,283,746 | SUCCESS |
| weak | 0.25 / 0 | 1 / 48000 | 480 | 0.225 / 0.234 | 1.111 | 8.479 / 15.218 / 18.165 / 18.995 | 768 / 17,234 | SUCCESS |
| mixed | 0.25 / 0 | 1 / 48000 | 480 | 0.274 / 0.266 | 0.914 | 9.926 / 14.665 / 20.367 / 22.066 | 768 / 26,789 | SUCCESS |
| transient | 0.25 / 0 | 1 / 48000 | 480 | 0.228 / 0.219 | 1.096 | 8.227 / 12.451 / 13.038 / 13.204 | 768 / 26,789 | SUCCESS |
| invalid | 0.25 / 0 | 1 / 48000 | 480 | 0.132 / 0.141 | 1.891 | 4.760 / 6.305 / 8.195 / 8.791 | 549 / 1,696 | SUCCESS |
| positive | 0.1 / 0 | 1 / 48000 | 4800 | 0.089 / 0.062 | 1.121 | 85.051 / 85.051 / 85.051 / 85.051 | 300 / 1,500 | SUCCESS |
| positive | 0.1 / 1 | 1 / 48000 | 4800 | 0.085 / 0.094 | 1.170 | 84.271 / 84.271 / 84.271 / 84.271 | 313 / 6,909 | SUCCESS |
| positive | 0.1 / 5 | 1 / 48000 | 4800 | 0.141 / 0.141 | 0.707 | 140.189 / 140.189 / 140.189 / 140.189 | 314 / 24,913 | SUCCESS |
| positive | 0.1 / 0 | 1 / 48000 | 12000 | 0.063 / 0.062 | 1.575 | 62.522 / 62.522 / 62.522 / 62.522 | 300 / 1,500 | SUCCESS |
| positive | 0.1 / 1 | 1 / 48000 | 12000 | 0.150 / 0.062 | 0.669 | 146.935 / 146.935 / 146.935 / 146.935 | 313 / 4,209 | SUCCESS |
| positive | 0.1 / 5 | 1 / 48000 | 12000 | 0.100 / 0.094 | 0.998 | 98.890 / 98.890 / 98.890 / 98.890 | 314 / 11,413 | SUCCESS |
| positive | 0.1 / 0 | 1 / 48000 | 1 | 22.475 / 17.719 | 0.004 | 2.644 / 10.860 / 40.942 / 163.503 | 300 / 2,121,552 | SUCCESS |
| positive | 0.2 / 0 | 1 / 44100 | 441 | 0.213 / 0.172 | 0.940 | 8.624 / 18.215 / 23.534 / 24.864 | 613 / 20,360 | SUCCESS |
| positive | 0.2 / 0 | 1 / 96000 | 960 | 0.237 / 0.203 | 0.844 | 10.661 / 17.141 / 22.121 / 23.366 | 613 / 18,543 | SUCCESS |
| mixed | 0.25 / 0 | 3 / 48000 | 480 | 2.056 / 1.047 | 0.122 | 53.145 / 204.598 / 218.334 / 219.373 | 2,304 / 233,904 | SUCCESS |
| invalid | 0.25 / 0 | 2 / 48000 | 480 | 0.240 / 0.203 | 1.043 | 9.311 / 12.769 / 15.549 / 16.379 | 1,098 / 5,988 | SUCCESS |
| positive | 3 / 0 | 1 / 48000 | 480 | 6.621 / 5.438 | 0.453 | 18.177 / 40.997 / 82.401 / 141.964 | 9,387 / 2,214,596 | SUCCESS |
| positive | 3 / 0 | 2 / 48000 | 480 | 17.757 / 15.734 | 0.169 | 55.545 / 98.792 / 125.414 / 256.820 | 18,774 / 8,623,670 | SUCCESS |
| positive | 3 / 0 | 4 / 48000 | 480 | 68.416 / 60.625 | 0.044 | 203.462 / 390.971 / 526.713 / 818.575 | 37,548 / 34,025,252 | SUCCESS |
| positive | 0.2 / 0 | 1 / 8000 | 80 | 0.073 / 0.078 | 2.732 | 3.119 / 5.396 / 6.727 / 7.059 | 613 / 18,543 | SUCCESS |
| positive | 0.2 / 0 | 1 / 16000 | 160 | 0.065 / 0.078 | 3.093 | 2.959 / 4.261 / 5.194 / 5.427 | 613 / 18,543 | SUCCESS |
| positive | 0.2 / 0 | 1 / 24000 | 240 | 0.077 / 0.078 | 2.610 | 3.256 / 6.695 / 8.496 / 8.947 | 613 / 18,543 | SUCCESS |
| irregular-positive | 0.25 / 0 | 1 / 48000 | seeded | 0.354 / 0.250 | 0.706 | 4.850 / 126.187 / 127.108 / 127.338 | 768 / 16,479 | SUCCESS |
| known-gap | 0.25 / 0 | 1 / 48000 | seeded | 0.223 / 0.125 | 1.119 | 6.773 / 84.038 / 86.769 / 87.451 | 741 / 11,653 | SUCCESS |
| staggered-subsets | 0.25 / 0 | 2 / 48000 | seeded | 0.344 / 0.312 | 0.727 | 3.652 / 62.448 / 84.660 / 90.901 | 1,536 / 39,971 | SUCCESS |

At equivalent 250 ms positive audio, all regular 1/5/10/20/100/250 ms partition cases preserve 768 process states; reference cardinality varies with legitimate source fragmentation. The separate one-frame case covers 100 ms and produces 300 states; it is not claimed equivalent in duration to the 250 ms cases. All partition sizes are exercised without suppressing outputs or increasing the caller chunk size to meet a target. Coarse chunks reduce metadata fragmentation but delay synchronous publication; this is a measured tradeoff, not a free performance change.

Three-second positive histories grow to 2,214,596 / 8,623,670 / 34,025,252 published references for mono/stereo/four channels. Exact flat aggregate materialization and public checking still produce super-proportional channel cost: every channel evaluation publishes an aggregate containing the other channels' retained evidence. Immutable sharing reduces allocation, not flat tuple cardinality or every validation traversal.

## Final CPU breakdown and operation counts

The following are normalized **profiled self costs**, not uninstrumented wall-time categories or direct process-CPU measurements. Cumulative columns in the raw files overlap. Process CPU totals are measured separately with `process_time`; cProfile timings remain instrumented attributions. Top four-channel rows after OPT-03b:

| Function | Calls | Self s | Share of total self |
|---|---:|---:|---:|
| `_validate_state` | 48,026 | 2.639 | 12.58% |
| `_union` | 20,468 | 2.533 | 12.07% |
| `_validate_coverage` | 12,020 | 1.765 | 8.41% |
| `_snapshot` | 12,480 | 1.425 | 6.79% |
| `<built-in method builtins.sorted>` | 479,945 | 0.827 | 3.94% |
| `_evaluate` | 12,480 | 0.746 | 3.56% |
| `<method 'append' of 'list' objects>` | 2,483,338 | 0.707 | 3.37% |
| `<method 'setdefault' of 'dict' objects>` | 1,226,402 | 0.532 | 2.53% |
| `__hash__` | 1,026,194 | 0.517 | 2.47% |
| `<built-in method builtins.len>` | 2,035,704 | 0.491 | 2.34% |
| `_validate` | 45,209 | 0.438 | 2.09% |
| `<built-in method builtins.max>` | 867,618 | 0.362 | 1.73% |

| Four-channel phase | Evidence-span constructions | UUID equality | UUID hashing | Scheduling `_due` |
|---|---:|---:|---:|---:|
| baseline | 200,432 | 12,563,545 | 5,125,572 | 539,052 |
| opt01 | 200,432 | 9,017,317 | 3,295,792 | 539,052 |
| opt02 | 44,308 | 8,290,553 | 1,975,658 | 539,052 |
| opt04 | 44,308 | 25,457 | 13,600 | 539,052 |
| opt05 | 44,308 | 25,457 | 13,600 | 27,360 |
| opt03b | 44,308 | 25,457 | 1,255 | 27,360 |

The same four-channel workload still publishes 12,480 states and 1,283,746 references. Fewer constructions/hash/schedule calls therefore reflect internal work reductions, not output suppression. [Raw CPU profiles](optimization-rev1/opt03b/profiles.json), [pstats](optimization-rev1/opt03b/4ch.pstats). Final 100 ms line-traced probes separately count executed union bucket insertions, aggregate-coverage visits and required-span checks in [reference-visits.json](optimization-rev1/final03b-experiments/reference-visits.json). These are actual selected loop-body visits, not inferred cardinality; they do not count every CPU memory access.

The additional one-frame profiles use only 30 ms of silence/positive input, before full spectral startup, and are explicitly prefix diagnostics, not the full stress fixture. They quantify Python provenance, validation and retirement costs before long exposure history. [Fragmentation profiles](optimization-rev1/final03b-post/one-frame-profiles.json).

### Measured retirement refinement

| 30 ms one-frame profile | Before / after total profiled self s | Before / after `_trim` cumulative s | Before / after UUID hash calls |
|---|---:|---:|---:|
| silence | 7.430 / 1.888 | 5.409 / 1.014 | 4,435,032 / 1,041,840 |
| positive | 15.914 / 2.339 | 11.886 / 1.331 | 6,004,248 / 1,041,840 |

| Alternating 30 ms positive one-frame trials | Median wall s | Median CPU s | States | Published references |
|---|---:|---:|---:|---:|
| opt05, three fresh processes | 1.065 | 0.953 | 82 | 156,480 |
| opt03b, three fresh processes | 0.718 | 0.672 | 82 | 156,480 |

The observed prefix wall speedup from OPT-03b is **1.48×** under this controlled comparison. cProfile amplifies Python-call overhead, so the profile-table reduction is not presented as an uninstrumented speedup. This is a separate workload from the primary one-second/10 ms phase table; it is not extrapolated to full stress completion. Full final experiments, including the 40-second fixture and a new 240-second full-target stress attempt, were repeated after OPT-03b. The earlier completed experiments remain under `final/`, `final-experiments/`, `post/`, `paired/` and `pre-opt03b-*`. No earlier measured result was overwritten.


## Allocations, ownership and resource accounting

Original-harness mono, one-second silence, 10 ms chunks, separate tracemalloc measurements:

| Source | Traced current / peak bytes | Instrumented wall s | Whole-process working set bytes |
|---|---:|---:|---:|
| baseline | 375,133 / 576,941 | 8.594 | 33,976,320 |
| opt01 | 332,857 / 534,305 | 8.332 | 34,037,760 |
| opt02 | 330,949 / 524,765 | 6.408 | 34,119,680 |
| opt04 | 331,297 / 525,113 | 4.400 | 34,103,296 |
| opt05 | 331,152 / 525,068 | 4.679 | 33,710,080 |
| opt03b | 331,303 / 525,223 | 5.008 | 34,021,376 |

The corrected-baseline trace was measured separately after final experiments using the archived source, not a different implementation. Trace timing is instrumentation overhead, not throughput. Additional final allocation snapshots cover mono/stereo/four-channel silence, a preloaded positive history and a one-frame positive prefix; line-level live deltas and peaks are retained in [allocation-samples.json](optimization-rev1/final03b-experiments/allocation-samples.json). Peak allocation is not measured inside every uninstrumented matrix trial; representative traced experiments are separate. Working set includes Python, NumPy/native allocations, harness and caller memory, so it is not detector-private logical state. Caller-retained output memory remains outside detector ownership. There are no retained private NumPy arrays in the original workload; exact float samples remain in private bounded lists. PCM bytes remain caller-owned immutable data.

No existing logical charge or configured limit was reduced. The added retained range index costs 256 bytes/range. Validation scratch reserves 512 bytes per maximum simultaneous public evidence input reference in an operation; six ready heap entries reserve 1536 bytes/lane. Scalar-key sets, interval lists and wanted-channel sets exist only during construction. These reserves are additional to the original sample, DSP scratch, chunk/notification/epoch/gap, retained-span and every-output-object/reference charges. The single immutable unmapped interval fits the fixed base reserve. There is no unbounded interner, output replay cache or permanent aggregate cache.

The conservative new charges can reject a workload closer to its configured logical cap earlier; no formerly rejected workload was admitted by weakening accounting. Resource failure remains explicit and postmutation failure remains FAILED without partial publication. Regression checks cover metadata/output/lineage/logical caps, exhaustion and cleanup retry. Logical admission estimates, retained Python allocations, temporary peaks, NumPy/native allocations, process RSS and caller-retained outputs are distinct quantities. Flat exact exposure history retains its approved finite-session limitation; this task does not promise indefinite streaming.

## Mandatory complete-target one-frame stress attempt

**NOT COMPLETED - declared wall budget — NOT A PASS.** Requested 240,000 frames / five seconds; completed **75,616 frames / 1.575333333 s**, **4,919 states**, **53,960,040 published references**, in **240.001 s wall / 215.391 s CPU**. Exact termination: NOT COMPLETED - declared wall budget. Final retained chunks 4,800, exposure lineage spans 0; final working set 52,109,312 bytes.

Executed phase coverage: **initial silence completed and first weak phase partially executed; positive phase not reached**. Final exposure lineage is zero; the full-target attempt does not measure positive exposure-history cost.

Published references above are cumulative across operations. The 20,000,000 batch-reference override applies to each operation, not to that cumulative total.

The complete approved stimulus remained one second zero, one second 1 kHz RMS −70 dBFS, one second constant 0.8, one second RMS −70 dBFS, one second zero, all in one-frame submissions. The weak amplitude includes sqrt(2); an independent full-period numerical check verifies −70 dBFS. The corrected historical harness was inspected. Original overrides: 300,000 chunk records, 600,000 retained span references, 20,000,000 batch references, 512 MiB logical budget. No configured override was changed to obtain success.

The [240-second plan](optimization-rev1/stress-plan.json) was recorded before execution; budget checks occur between processing calls. [Full outcome](optimization-rev1/final03b-experiments/five-second-one-frame-stress.json) and [0.1-second checkpoints](optimization-rev1/final03b-experiments/stress-progress.json) include output/reference growth, p50/p95/p99/max latency, retained metadata and working set. Checkpoint lineage distinguishes initial-window fragmentation from retained positive exposure history. The separate 100 ms positive one-frame matrix case does exercise retained positive history but cannot stand in for the full five-second fixture. Previous 120-second and current 240-second prefixes are not a controlled speedup comparison under different budgets/workstation conditions.

Initial one-frame cost comes from constructing/checking many exact window-evidence spans and repeatedly retiring/traversing fragmented metadata. Positive histories additionally grow exposure lineage and flat evidence in every required aggregate. Range indexing cannot make a one-frame window contain fewer required distinct source chunks. Public flat materialization has at least output-cardinality cost. Retirement bookkeeping may admit further internal improvement, but it does not eliminate the required flat publication cost or establish full-stress feasibility.

## Internal detection-to-return latency

Instrumented positive mono input, actual Clock readings preserved. First positive source endpoint is frame 288 (6 ms) in all cases. Totals include wrapper overhead, and input acquisition/buffering before entry is excluded.

| Input ms | Mechanism work excluding aggregate ms | Aggregate assessments ms | First positive after entry ms | Remaining to return ms | Batch construction ms | Caller return ms |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1.858 | 2.077 | 2.765 | 2.317 | 0.012 | 5.082 |
| 100 | 105.016 | 78.525 | 1.307 | 196.392 | 0.046 | 197.699 |
| 250 | 306.886 | 190.525 | 11.991 | 518.979 | 0.079 | 530.970 |

The Clock read occurs after mechanism computation for contributions and after aggregate calculation/evidence union, before public allocation/projection, for assessments. A positive detection timestamp therefore identifies internal assessment, not caller delivery. The caller receives the batch only after remaining evaluations, validation and batch construction finish. No callback, iterator, partial publication or asynchronous API was introduced. Reducing this synchronous delay through a new delivery API requires a separate architecture-owner decision.

## Prioritized remaining work

| Priority / classification | Evidence and possible benefit | Uncertainty / decision |
|---|---|---|
| 1 — NATIVE IMPLEMENTATION CANDIDATE | Union, scalar-key coverage, validation and flat record construction dominate final profiles. Optimize these loops while preserving all public records, ordering, clocks and failure checks. | No native speedup was measured. Python object construction/public tuple cardinality remain costs. New dependencies or language migration need separate authorization. |
| 2 — INTERNAL OPTIMIZATION | Investigate incremental chunk-retirement membership for highly fragmented one-frame inputs, and avoid repeated private metadata scans. | A new bounded reference index would need proof across every gap, epoch, expiry and cleanup path, conservative accounting and differential fail-stop tests. Benefit is workload specific; the original 10 ms profile has tiny `_trim` self time. Not implemented as an unverified lifetime cache. |
| 3 — PUBLIC CONTRACT CHANGE REQUIRED | Persistent/lazy public provenance could avoid flattening and rechecking full history in every aggregate. | Changes evidence representation, equality/ownership/lifetime and validation guarantees; owner approval required. No such change made. |
| 4 — ARCHITECTURAL DECISION REQUIRED | Incremental delivery could expose a positive result before the rest of a large synchronous call completes. | Changes operation atomicity/delivery and possibly concurrency. Requires owner-defined semantics and separate work. |
| 5 — NOT JUSTIFIED BY MEASUREMENTS | Aggregate arithmetic cache, FFT kernels and sample-ring rewrite. | Current measured shares are small; no benefit sufficient to justify implementation risk/complexity. Reconsider only after metadata costs move. |

No proposed future acceleration is presented as measured. No concurrency, native dependency, history relaxation, model/cadence change or downstream integration was silently adopted.

## Artifacts, production scope and repository integrity

Production changes are exactly `FAR.local-affect-detector/src/far_local_affect_detector/detector.py`, its `contracts.py`, and `FAR.contracts/src/far_contracts/sensory.py`. Supporting changes are the new `tests/test_optimization.py`, this report and the isolated `docs/audit/optimization-rev1/` evidence tree. [Production patch](optimization-rev1/production-changes.patch), [final source hashes](optimization-rev1/final-source.json), [integrity verification](optimization-rev1/integrity-verification.json), [reproduction commands](optimization-rev1/README.md).

All 338 initial files across the seven captured repositories were checked: only the three authorized production files differ, and the other 335 match byte-for-byte, including historical reports/evidence, existing tests, profiles, package configuration and approved designs. HEADs and staging are unchanged. Public class fields, annotations, frozen/slots decorators and method signatures match the corrected baseline; exported package files and dependency declarations are unchanged. Final production hashes match the last accepted OPT-03b source snapshot.

The initial hash baseline covers local detector, contracts, Clock, audio-salience, Thalamus, core and intellectual-artifacts. Additional excluded repositories were never written by this task; their final read-only status is recorded separately in [additional-repositories.json](optimization-rev1/additional-repositories.json), without claiming an initial hash comparison for them. No commit, push, dependency installation, sensor acquisition, architecture redesign, packaging remediation or integration occurred.

A startup-only final harness error (class objects were mistaken for functions while redirecting output globals) was corrected before measurement; its failed command/log is preserved as `final/startup-failure-*`. It was not a production or correctness failure. All subsequent final/post subprocess checks returned zero; the stress subprocess returning normally means its partial outcome was recorded, not that the workload passed. [Evidence manifest](optimization-rev1/evidence-manifest.json) fingerprints the finished artifacts, excluding itself.

