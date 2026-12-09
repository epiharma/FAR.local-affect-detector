# Audio Pain Detector performance feasibility — revision 1

Research date: 2026-12-09 (Europe/Warsaw). Status: **research evidence, not production readiness or architecture approval**. See the [architecture assessment](FAR-provenance-architecture-assessment-rev1.md) for field/consumer authority, complexity, lifecycle, A–F comparison and OPEN decisions.

## Verdicts

| Question | Verdict | Evidence / uncertainty |
| --- | --- | --- |
| Current-contract real-time | NOT DEMONSTRATED generally; four-channel target unmet on this workstation | One-second fresh median wall mono 0.859 s, stereo 3.721 s, four 7.900 s; mono throughput alone does not prove per-chunk latency/headroom. Finite workload is not proved intrinsically impossible. |
| Further Python optimization | FEASIBLE locally; sufficient headroom UNPROVEN | A1 modest CPU reduction with dictionary-capacity proof issue; flat tuple/validation costs remain. |
| Native implementation | CUSTOM NATIVE PERFORMANCE INCONCLUSIVE | C compiled/linked; App Control blocked DLL load (4551). Existing NumPy exact union bridge was slower. No language migration conclusion. |
| Persistent exact provenance | COMPONENT FEASIBILITY DEMONSTRATED; RT CONDITIONAL/UNVERIFIED | Exact immutable graphs/lifetime/serialization and faster update cases; full reads/public adapters can lose. No production root detector. |
| Alternative delivery | ARCHITECTURAL FEASIBILITY CONDITIONAL; PERFORMANCE UNVERIFIED | Offline delta reconstruction only; callbacks/iterators not implemented. Current successful batch atomicity would need explicit policy. |
| Research evidence | COMPLETE FOR DECISION SUPPORT WITH LIMITS | New production checks, current profiles, repeated comparisons and exact prototypes supplied. No actual cognitive access traces, custom loaded-native timing, production new contract, full long-session rerun or platform packaging claim. |


## Preservation, authority and environment

The [previous optimization report](C:/Users/xarma/Projects/FAR/FAR.local-affect-detector/docs/audit/audio-pain-detector-performance-optimization-rev1.md) and its full 309-file evidence manifest were verified; current source fingerprints match its final-source record. Earlier primary 1.560/4.542/7.407 s and paired final 0.413/2.806 s are distinct measurement cohorts, not one baseline. The prior 22,181-state equivalence, 1,078 constructor mutations, full 40-second exposure/decay, and 240-second terminated stress attempt are reviewed historical observations. They are not represented as newly rerun here. Raw phase profiles for baseline/opt01/opt02/opt04/opt05/opt03b were parsed and fingerprinted in [source-review.json](provenance-feasibility-rev1/source-review.json).

All experiments use the already installed `C:\Python314\python.exe`, Python 3.14.2 64-bit, NumPy 2.4.6, Windows 11 build 26300, Intel Core Ultra 7 155U, 14 logical CPUs, GIL enabled. `-B` avoids bytecode writes. Source copies/candidate code, compiled files, test output and all new measurements reside only in `docs/research/provenance-feasibility-rev1`. No dependencies were installed; production/test/design/configuration/history files, power settings, priorities and affinity were not changed. No acquisition, packaging remediation, integration, commit or push occurred.

The [baseline](provenance-feasibility-rev1/baseline.json) records exact HEADs, staged/unstaged binary diffs, status and SHA-256 for 844 pre-existing tracked and nonignored untracked files across ten repositories. The standalone repository has a current committed HEAD; its historical unborn status was checked, not assumed. [Integrity verification](provenance-feasibility-rev1/integrity-verification.json) verifies all 844 remain unchanged, HEAD/diffs unchanged, new files confined to the authorized research paths and the historical optimization manifest intact. Ignored dependency/build/cache trees and Git internals are explicitly outside that file-hash census. The research [manifest](provenance-feasibility-rev1/evidence-manifest.json) fingerprints the new deliverables/artifacts separately.

## Reproduced optimized baseline and A1

Current detector and isolated A1 each pass **69 existing regression checks, 14 independent checks and exact equality across 10 fixtures / 3,573 states** against retained canonical pre-optimization fixture results. The historical broader 22,181-state/mutation/long-exposure evidence remains intact. A recovered initial equivalence harness `NameError` is retained in first-attempt logs; the corrected harness reran successfully. Do not interpret that one harness failure as a production failure or claim all raw command return codes are zero.

The uninstrumented benchmark is unchanged `benchmarks/synthetic.py`: 1 second, 48 kHz silence, 10 ms chunks, identical profile/limits. Fresh runs use a 0.1-second mono warm-up, then new detector instances; three separate processes per candidate/channel, alternating candidate order across rounds. Stereo current is three separate runs. Bench wall time covers its processing loop; measured process CPU surrounds the whole `run` call including small setup/close work, so it is not an exactly identical interval. Both are retained independently. A1 changes only the isolated metadata-retirement dictionary update; production stays unchanged.

| Implementation | Channels | n | Median wall s | Wall min–max s | Median CPU s | CPU min–max s | States | Aggregate span positions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Current optimized | 1 | 3 | 0.858552 | 0.800–4.680 | 0.656250 | 0.593750–0.750000 | 3120 | 82285 |
| Current optimized | 2 | 3 | 3.721393 | 1.969–6.761 | 1.484375 | 1.421875–1.562500 | 6240 | 323671 |
| Current optimized | 4 | 3 | 7.900194 | 5.162–7.934 | 4.062500 | 3.984375–4.156250 | 12480 | 1283746 |
| Isolated A1 | 1 | 3 | 0.705856 | 0.700–0.803 | 0.640625 | 0.531250–0.671875 | 3120 | 82285 |
| Isolated A1 | 4 | 3 | 5.524187 | 4.510–6.823 | 3.781250 | 3.671875–4.187500 | 12480 | 1283746 |


The four-channel current median needs approximately 7.90× wall throughput and 4.06× measured process-CPU reduction to finish this workload in one second on this machine, ignoring residual waits. The latter is a workload observation, not an invariant architecture ceiling. Mono median throughput is below one second, but its slowest trial is 4.680 s; no stable real-time headroom is established. Per-process p50/p95/p99 chunk timings and telemetry remain in each raw `bench.json`.

A1 mono/four median CPU speedups are about 1.024× / 1.074×; wall medians improve more but cannot be attributed entirely to code under observed environmental variability. The 0.03-second positive one-frame fixture gave current median wall/CPU 1.586346/1.218750 s and A1 1.754155/0.984375 s: CPU improved while wall median worsened. This is why CPU and order-interleaved repeats matter.

The A1 dictionary-capacity probe is a material limitation: 10,000 private metadata keys → zero live keys leaves production at 64 dictionary bytes, A1 at 294,992 bytes, both with zero live-key chunk charge. It is a representation-level retirement experiment, not an admitted sensor resource trajectory or proof of a whole-bound violation. A bounded compaction/capacity charge argument is required before adoption; semantic checks alone do not prove resource equivalence.

## Workstation variability assessment

Fresh current mono wall spread is 0.800–4.680 s against CPU 0.594–0.750 s; four wall 5.162–7.934 against CPU 3.984–4.156. CPU/wall gaps and changing whole-machine busy fractions support the presence of environmental wait/contention variability. They do not identify a scheduler, process, thermal or frequency cause. Kernel GetSystemTimes before/after, process affinity, power-information fields and raw observations are in [system-observations.json](provenance-feasibility-rev1/system-observations.json) and each timing record.

| Channels | Condition | n | Median wall s | Median CPU s | GC collections per run |
| --- | --- | --- | --- | --- | --- |
| 1 | cold | 1 | 0.991955 | 0.609375 | [0] |
| 1 | long-lived | 3 | 1.289045 | 0.515625 | [0, 0, 0] |
| 1 | gc-off | 3 | 1.082350 | 0.625000 | [0, 0, 0] |
| 4 | cold | 1 | 7.117021 | 4.046875 | [0] |
| 4 | long-lived | 3 | 5.266092 | 4.234375 | [0, 0, 0] |
| 4 | gc-off | 3 | 6.318444 | 4.375000 | [0, 0, 0] |


Cold means no warm-up; long-lived means repeated `run` calls in one warmed process, each with a fresh detector; GC-off is an exploratory child-process Python toggle restored afterward. It is not an OS setting change. GC collections are zero in all these timed runs, so cyclic collection is not a supported explanation for their gaps. This does not eliminate allocation/refcount or allocator-cache costs. Silent workloads retain at most ten chunks and no exposure lineage in raw results, which argues against growing exposure history explaining those trials. No isolated allocator-state intervention or proof of a process-lifetime cause is available. Warm-up does not consistently improve wall time.

The active policy is `HP Optimized (Modern Standby)` GUID `fb5220ff-7e1a-47aa-9a42-50ffbf45c673`. Affinity mask `16383` spans all 14 logical processors. Registry nominal ~MHz is 2688; ProcessorInformation reports heterogeneous nominal/limit/current fields (often 1700/1200/700). Those snapshots are advisory power-manager data, not a continuous actual-core/turbo/thermal trace. Microsoft defines CurrentMhz using maximum MHz and throttle and documents the query interface; no power setting was written. [Processor power fields](https://learn.microsoft.com/en-us/windows/win32/power/processor-power-information-str), [CallNtPowerInformation](https://learn.microsoft.com/en-us/windows/win32/api/powerbase/nf-powerbase-callntpowerinformation).

Win32_Processor CIM access was denied; the attempted Processor Performance counter returned `c0000bb8`; no per-trial temperature, actual core residency or process-level scheduling trace is available. Background execution, core selection, throttling or blocking remain plausible, **unconfirmed** explanations. No particular background process or thermal policy is blamed.

Comparisons therefore use identical retained input, separate processes where feasible, consistent warm-up, interleaved candidate order, three repeats, CPU and wall separately, and uninstrumented timing separate from cProfile/tracemalloc. Report medians plus ranges; do not combine historical/new cohorts or use the fastest sample as a guarantee. Short component CPU intervals quantize to 0 or 0.015625 s on this setup; zero is below measurement granularity, not free work. Ten fresh-owner trace replays were used for DAG update timing to reduce that issue. More repeats cannot remove the missing hardware/scheduler observability, so speedup confidence remains workload-specific.

## Current CPU attribution

These are **new latest-source profiles**, not the original pre-optimization breakdown. The primary attribution wraps only `AudioPainDetector.process` calls with cProfile using `process_time_ns`; mono total self CPU is 3.062500 s, four 30.734375 s. Profiling overhead is very large relative to uninstrumented timing, especially with millions of small Python calls and the coarse observed CPU tick. Fractions are diagnostic and conditional, not unbiased native speed estimates. Separate elapsed-timer whole-benchmark profiles are retained for comparison, not mixed into this table.

Each profiler entry belongs to exactly one category in `analyze.py`; self times sum exactly to the profile total. Hash/equality is classified before generic validation, and numeric math/locks are separated from shared containers. Generated dataclass ctor code identity is retained by `getstats`; raw pstats can merge `<string>:2` constructors. An inherited Enum `__hash__` code object was labeled `AssessmentStatus.__hash__` by the identity map; it is shared Enum code, not proof all such calls hash that one enum. Category conclusions use file/code identity, not that label.

| Disjoint self category | Mono CPU s | Mono % | Four CPU s | Four % |
| --- | --- | --- | --- | --- |
| Public contract validation | 0.843750 | 27.55 | 5.765625 | 18.76 |
| Shared builtins/container operations | 0.468750 | 15.31 | 7.234375 | 23.54 |
| Canonical union | 0.375000 | 12.24 | 4.875000 | 15.86 |
| Snapshot orchestration (inline projection/roster/bounds) | 0.218750 | 7.14 | 2.031250 | 6.61 |
| DSP/NumPy | 0.203125 | 6.63 | 0.781250 | 2.54 |
| Mechanism evaluation self (DSP/exposure arithmetic) | 0.187500 | 6.12 | 0.734375 | 2.39 |
| Clock reads | 0.125000 | 4.08 | 0.640625 | 2.08 |
| Hashing and equality | 0.109375 | 3.57 | 1.156250 | 3.76 |
| Contributor coverage | 0.093750 | 3.06 | 3.375000 | 10.98 |
| UUID generation/support | 0.093750 | 3.06 | 0.171875 | 0.56 |
| Resource accounting | 0.078125 | 2.55 | 1.359375 | 4.42 |
| Immutable record construction | 0.062500 | 2.04 | 0.218750 | 0.71 |
| Scheduling | 0.046875 | 1.53 | 0.312500 | 1.02 |
| Other support | 0.031250 | 1.02 | 0.265625 | 0.86 |
| Scalar evidence keys | 0.031250 | 1.02 | 0.593750 | 1.93 |
| Input/ingest/lifecycle scaffolding | 0.031250 | 1.02 | 0.078125 | 0.25 |
| Window provenance extraction/index | 0.015625 | 0.51 | 0.125000 | 0.41 |
| Metadata retirement | 0.015625 | 0.51 | 0.000000 | 0.00 |
| Numeric math builtins (DSP/LPB) | 0.015625 | 0.51 | 0.921875 | 3.00 |
| Clock/synchronization primitives | 0.015625 | 0.51 | 0.093750 | 0.31 |


Relevant cumulative **call edges** below explain where descendant work occurs. They overlap; they must never be added to the disjoint self table or to each other as total costs.

| Channels | Call edge | Calls | Inclusive CPU s |
| --- | --- | --- | --- |
| 1 | AudioPainDetector._drain → AudioPainDetector._evaluate | 3120 | 2.765625 |
| 1 | AudioPainDetector._evaluate → AudioPainDetector._snapshot | 3120 | 2.031250 |
| 1 | AudioPainDetector._snapshot → LocalPainState.__init__ | 3120 | 0.953125 |
| 1 | AudioPainDetector._snapshot → AudioPainDetector._union | 3120 | 0.468750 |
| 1 | _validate_state → _validate_coverage | 3005 | 0.156250 |
| 1 | AudioPainDetector._drain → AudioPainDetector._check_limits | 3120 | 0.109375 |
| 1 | AudioPainDetector._evaluate → AudioPainDetector._spans | 3120 | 0.046875 |
| 4 | AudioPainDetector._drain → AudioPainDetector._evaluate | 12480 | 27.781250 |
| 4 | AudioPainDetector._evaluate → AudioPainDetector._snapshot | 12480 | 24.250000 |
| 4 | AudioPainDetector._snapshot → LocalPainState.__init__ | 12480 | 11.250000 |
| 4 | AudioPainDetector._snapshot → AudioPainDetector._union | 12480 | 8.484375 |
| 4 | _validate_state → _validate_coverage | 12020 | 4.265625 |
| 4 | AudioPainDetector._drain → AudioPainDetector._check_limits | 12480 | 1.531250 |
| 4 | AudioPainDetector._evaluate → AudioPainDetector._spans | 12480 | 0.531250 |


State construction/coverage, union grouping/sorting, mixed snapshot logic and shared container work remain large. Range indexing and retirement/heap changes substantially reduced formerly repeated full-window scans, recursive hash/field validation and scheduling overhead; current window-extraction self share is small on regular chunks, but one-frame output size remains large. DSP/NumPy alone is 2.54% four-channel self, so FFT migration is not the supported first target. Mechanism self contains both arithmetic and exposure bookkeeping; shared math includes LPB calculations, so no claim all remaining nonmetadata time is FFT.

### Finer component attribution without double counting

Chunk projection, duplicate-key set creation, roster tuple, actual list→tuple allocation, complete checked public-state clone and checked Span construction are separately timed in [inline component probes](provenance-feasibility-rev1/inline-component-probes.json). Projection/roster/bounds are inline in `_snapshot`, duplicate detection inside validators, tuple materialization inside union/extraction and output assembly, and exposure lineage maintenance inside `_evaluate` plus `_union`. There is no independent profiler frame for each inline expression. Their microprobe totals overlap full constructor costs and are **not added** to whole-detector self time. Batch construction is retained as a separate delivery probe below; output accounting is in the resource category.

| Source-derived operation | Calls per trial | Spans / roster size | Median wall s | Median CPU s |
| --- | --- | --- | --- | --- |
| chunk_projection | 1000 | 305 / 6 | 0.096869 | 0.031250 |
| duplicate_keys | 1000 | 305 / 6 | 0.052667 | 0.046875 |
| roster_only | 1000 | 305 / 6 | 0.002828 | 0.000000 |
| flat_tuple_copy_only | 1000 | 305 / 6 | 0.000860 | 0.000000 |
| fully_validated_state | 100 | 305 / 6 | 0.027346 | 0.015625 |
| fully_validated_leaf | 1000 | 305 / 6 | 0.003376 | 0.000000 |


[Positive union sites](provenance-feasibility-rev1/positive-union-sites.json) measures direct callsites after three seconds of positive preload and 0.05 seconds observed audio, separating exposure, transient and aggregate paths. Counts of union input/output positions measure repeated published positions, not all CPU visits. Inclusive callsite timers overlap descendants. This complements the silent baseline without falsely assigning zero-lineage results to positive exposure. Detailed raw entries/edges and allocations remain linked in the evidence README.

## Native feasibility under current contracts

Existing tool discovery found MSVC 14.44.35207 x64 `cl.exe`/`link.exe`; rustc/cargo/clang/gcc/cmake/ninja were absent from PATH. `vswhere` marks BuildTools incomplete/nonlaunchable, but direct compilation and linking of `native_union.c` succeeded. The pure scalar scoped uint64 interval heapsort/merge prototype used no CRT/Python API. Windows rejected DLL loading with **`OSError(22, 'An Application Control policy has blocked this file', None, 4551, None)`**. [Build/load record](provenance-feasibility-rev1/native-build.json). No custom C execution, correctness result or speedup exists, and no policy bypass, installation or OS change was attempted. This is an execution-policy blocker, not evidence that native interval processing is intrinsically infeasible.

An independent prototype using the already installed NumPy native kernels includes scope checking, Python-object→uint64 packing, sorting/segmented merge and checked public Span construction. Large coordinates and excessively skewed/padded layouts fall back to the original exact Python union; no approved coordinate domain is narrowed. Forty seeded random comparisons and huge-coordinate tests passed. Actual trigger + VALID-contribution inputs from the later nonchronological traces also match exactly. Packing, kernel and checked-output microtimes are retained separately in `components/*-native.json`; complete boundary trials are:

| Actual trigger/VALID union inputs | Unions | Python median wall s | NumPy bridge median wall s | Python CPU s | NumPy CPU s |
| --- | --- | --- | --- | --- | --- |
| dag-1ch-10ms | 300 | 0.009359 | 0.106700 | 0.000000 | 0.093750 |
| dag-4ch-10ms | 1200 | 0.132469 | 0.666860 | 0.125000 | 0.640625 |
| dag-one-frame | 82 | 0.233609 | 0.658623 | 0.218750 | 0.671875 |
| dag-history | 155 | 0.076697 | 0.301613 | 0.078125 | 0.296875 |
| dag-lagged | 600 | 0.024921 | 0.226354 | 0.031250 | 0.234375 |


The tested array bridge is slower for all five selected real input sets; moving its inner interval loop into native code does not repay conversion and object costs. This is evidence against this bridge, not against custom native indexing, a retained native representation or a better batched extension. A C uint64 kernel would also need exact big-int fallback and translated errors. Preserving public tuples means final Python references, UUIDs, Span/State constructors and coverage checks remain unless equivalently reimplemented; returning an unchecked scalar ID is not a same-contract comparison.

For a measured fraction p accelerated by factor a, conditional CPU speedup is `1 / ((1-p) + p/a)`. The zero-cost ceilings below use current instrumented **self** categories only. Narrow p includes canonical union, exact extraction/index, coverage and scalar-key frames but excludes shared child builtins, so it is not the total native-eligible fraction. Broad p adds all validation, construction, hashing, snapshot, shared containers and trim, implausibly assuming even required Python reference/object work disappears. It is an intentionally optimistic scenario, not an attainable implementation bound.

| Channels | Narrow self p | 1/(1-p) | Broad optimistic p | 1/(1-p) |
| --- | --- | --- | --- | --- |
| 1 | 0.1684 | 1.202 | 0.7296 | 3.698 |
| 4 | 0.2918 | 1.412 | 0.8256 | 5.735 |


These scenarios bracket assumptions, not guaranteed true native p. They cannot be applied directly to noisy wall time, or interpreted as measured 1.41×/5.73× native speedups. A small isolated kernel cannot automatically capture the broad category. Four-channel CPU is about 4.06 seconds per second of audio in fresh uninstrumented runs; native feasibility depends on a sufficiently large actually removable fraction, low conversion cost and retained Python/public work. No data here establishes that.

The installed interpreter has the GIL enabled. Native access to Python objects requires the appropriate attached thread state/GIL; a pure owned-buffer section can release it. `ctypes.CDLL` releases the GIL around foreign calls, but that alone does not make Python construction parallel or the detector thread-safe. [Python C API threading](https://docs.python.org/3.14/c-api/threads.html), [ctypes calling conventions](https://docs.python.org/3.14/library/ctypes.html). Independent detectors might overlap native sections only with independent mutable state and thread-safe buffers; actual parallel scaling is unmeasured.

A viable extension must define ownership (owned immutable buffers or explicit pins, never trimmed borrowed arrays), refcounts, allocator/free pairing, integer overflow/fallback, channel/source scope, exception translation, allocation/error atomicity, thread safety/reentrancy and fail-stop propagation. Stage native mutations before publishing any successful batch. Rust borrow checking or C++ RAII can help internal memory discipline but does not settle FAR semantics or Python lifetime. Platform wheels, ABI/build isolation, compiler policy, maintenance and tests remain material burdens. No packaging remediation or language decision is authorized.

## Persistent provenance experiments

### Semantic workload and measurement scope

Fourteen canonical group-edit corpora include actual mono/stereo/four-channel 10 ms positive input, seeded irregular chunks, positive one-frame 0.03 s, three-second positive preload plus 0.05 s observations, lagged channels, gap/epoch reset and synthetic H=100/1,000/10,000 histories with append/repeated snapshots. `make_corpus.py` records original capture/derivation costs. Update edits are derived offline from full validated states and **are not free work available in the existing producer**. Monotonic UUIDs in that initial cohort also make contributor order happen to match canonical order; it is not a general compatibility proof.

The final nine dependency-DAG traces use actual snapshot trigger/current-evaluation evidence, real private exposure lineages and collision-free nonchronological UUIDs. They do not replace DSP, schedules, model arithmetic, Clock or public state computation. IDs/times are read-only trace inputs. Update measurements compare two evidence engines over identical inputs: a flat reference repeats real exposure union and aggregate union; the DAG updates ordered leaves/exposure paths and composes typed roots. Both validate/construct representation data. Separate public adapters rebuild entire current public states with original constructors and assert complete value equality, preserving original unchanged contributor records where possible. That adapter still pays all required checks; this is not a checked state versus unchecked handle comparison.

| Trace | Updates/versions | Aggregate positions | Contributor positions | Unique input objects / values | Scoped chunks | Peak aggregate S |
| --- | --- | --- | --- | --- | --- | --- |
| dag-1ch-10ms | 300 | 1617 | 3783 | 574 / 415 | 10 | 11 |
| dag-2ch-10ms | 600 | 6364 | 14605 | 1350 / 830 | 10 | 22 |
| dag-4ch-10ms | 1200 | 25248 | 57366 | 3508 / 1660 | 10 | 44 |
| dag-one-frame | 82 | 56376 | 100104 | 12288 / 1440 | 1440 | 1440 |
| dag-history | 155 | 34621 | 36954 | 627 / 520 | 305 | 305 |
| dag-silence-one-frame | 82 | 43320 | 67272 | 12288 / 1440 | 1440 | 936 |
| dag-lagged | 600 | 5214 | 12339 | 988 / 706 | 20 | 20 |
| dag-reset-epoch | 311 | 1493 | 2956 | 602 / 415 | 21 | 10 |
| dag-irregular | 300 | 3057 | 6472 | 723 / 455 | 18 | 18 |


Unique input object identities include production objects retained by the trace; equal span values can be represented by different objects. Values are fully source/epoch/channel scoped. Neither column is a count of prototype allocations. Each trace produces the listed number of logical versions regardless of sharing; identical collection roots may be reused without suppressing a state header.

### AVL / bounded overlays: useful and negative evidence

Three-way paired runs use a rotating order across three repeats. Setup is separate from updates. CPU zeros reflect timer granularity.

| Group-edit corpus | Representation | n | Setup wall s | Update wall s | Update CPU s | Median run p95 update μs |
| --- | --- | --- | --- | --- | --- | --- |
| actual-4ch-10ms | flat | 3 | 0.000014 | 0.144134 | 0.015625 | 31.405000 |
| actual-4ch-10ms | tree | 3 | 0.000012 | 0.252043 | 0.078125 | 210.465000 |
| actual-4ch-10ms | layer | 3 | 0.000011 | 0.069375 | 0.046875 | 64.930000 |
| actual-positive-history | flat | 3 | 0.000012 | 0.014185 | 0.015625 | 404.350000 |
| actual-positive-history | tree | 3 | 0.000012 | 0.406420 | 0.359375 | 18564.590000 |
| actual-positive-history | layer | 3 | 0.000012 | 0.022457 | 0.015625 | 587.350000 |
| actual-one-frame | flat | 3 | 0.000015 | 0.036138 | 0.031250 | 1514.900000 |
| actual-one-frame | tree | 3 | 0.000012 | 1.836463 | 0.968750 | 126066.430000 |
| actual-one-frame | layer | 3 | 0.000014 | 0.056081 | 0.046875 | 2222.740000 |
| history-10000 | flat | 3 | 0.022462 | 0.122218 | 0.093750 | 4198.695000 |
| history-10000 | tree | 3 | 1.304048 | 0.006294 | 0.000000 | 64.195000 |
| history-10000 | layer | 3 | 0.032561 | 0.007313 | 0.000000 | 7.685000 |
| history-10000-repeated | flat | 3 | 0.032350 | 0.335307 | 0.109375 | 2458.975000 |
| history-10000-repeated | tree | 3 | 0.637430 | 0.006666 | 0.000000 | 77.850000 |
| history-10000-repeated | layer | 3 | 0.026193 | 0.003721 | 0.000000 | 7.500000 |


Large append-only histories favor path sharing; real short-window/expiry workloads can favor flat arrays or overlays and can make AVL expensive. The first map design treats history exclusion/reinclusion as many edits, although private lineage is unchanged. This motivated the DAG refinement rather than a universal tree recommendation. Complete raw query, enumeration, contributor, projection, JSON, graph, percentile and allocation metrics for all three representations are retained in `components/` and summarized in [research-summary.json](provenance-feasibility-rev1/research-summary.json).

For synthetic H=10,000 / 64 append versions, the tree graph retains 10,882 unique nodes and 10,000 unique input Span objects for 637,984 aggregate positions. This shows reference/path sharing, not bounded unique history. Initial tree construction is separately measured and much more expensive than accepting an existing flat tuple. The repeated-history workload reuses entire versions on unchanged edits; neither comparator assumes every snapshot must copy.

### Dependency DAG: exact ordered contributors and whole-root validity

Each new root includes the trigger plus exactly currently VALID contributors, reusing whole exposure versions across expiry/reinclusion. Frozen contributor leaves preserve their original tuple order; aggregate enumeration uses the original exact canonical `_union`. In the positive-history trace 42 of 155 states exclude an existing private exposure history. This case is common enough to matter when selecting an update model.

The following are medians of three alternating trials. Update wall/CPU are **per trace**, normalized from ten fresh-owner replays; base-history setup is excluded and separately retained. Other columns measure one retained final trace. Do not sum medians from different trials as an exact end-to-end run.

| Trace | Versions | Flat update wall/CPU s | DAG update wall/CPU s | Full aggregate flat/DAG s | Public adapter flat/DAG s |
| --- | --- | --- | --- | --- | --- |
| dag-1ch-10ms | 300 | 0.016591 / 0.015625 | 0.011184 / 0.012500 | 0.000631 / 0.010219 | 0.042411 / 0.060678 |
| dag-2ch-10ms | 600 | 0.052449 / 0.046875 | 0.035455 / 0.034375 | 0.001656 / 0.037965 | 0.117689 / 0.173493 |
| dag-4ch-10ms | 1200 | 0.195468 / 0.181250 | 0.114217 / 0.107813 | 0.005623 / 0.148702 | 0.387000 / 0.612011 |
| dag-one-frame | 82 | 0.251599 / 0.232813 | 0.119786 / 0.114062 | 0.008998 / 0.281699 | 0.175248 / 0.485872 |
| dag-history | 155 | 0.084911 / 0.078125 | 0.007694 / 0.007812 | 0.005202 / 0.117069 | 0.091523 / 0.221783 |
| dag-silence-one-frame | 82 | 0.159565 / 0.151562 | 0.010979 / 0.010937 | 0.007250 / 0.150513 | 0.117945 / 0.283557 |
| dag-lagged | 600 | 0.047520 / 0.045312 | 0.034925 / 0.034375 | 0.001511 / 0.030182 | 0.111368 / 0.150755 |
| dag-reset-epoch | 311 | 0.015178 / 0.015625 | 0.011831 / 0.012500 | 0.000559 / 0.008229 | 0.043333 / 0.059490 |
| dag-irregular | 300 | 0.023416 / 0.021875 | 0.012045 / 0.012500 | 0.000773 / 0.015433 | 0.052553 / 0.069376 |


The history case improves evidence-update wall about 11.0× (0.084911→0.007694 s), but full aggregate materialization/visit goes 0.005202→0.117069 s and full public-state adapter 0.091523→0.221783 s. Four-channel update improves about 1.71×, while full aggregate access becomes roughly 26× slower in this prototype. The representation moves work to access and can add repeated traversal overhead; it is not unconditional total-work elimination.

| Case / representation | Scalar wall/CPU s | Selected coverage wall/CPU s | All contributors wall/CPU s | Full evidence JSON wall/CPU s | JSON bytes |
| --- | --- | --- | --- | --- | --- |
| dag-4ch-10ms / flat | 0.001081 / 0.000000 | 0.012365 / 0.015625 | 0.024307 / 0.031250 | 0.091339 / 0.093750 | 1742562 |
| dag-4ch-10ms / dag | 0.001282 / 0.000000 | 0.047685 / 0.046875 | 0.050974 / 0.046875 | 0.249018 / 0.250000 | 1742562 |
| dag-one-frame / flat | 0.000132 / 0.000000 | 0.023335 / 0.015625 | 0.014018 / 0.015625 | 0.177764 / 0.171875 | 3594468 |
| dag-one-frame / dag | 0.000148 / 0.000000 | 0.016389 / 0.015625 | 0.072838 / 0.078125 | 0.475450 / 0.468750 | 3594468 |
| dag-history / flat | 0.000142 / 0.000000 | 0.011493 / 0.000000 | 0.006009 / 0.000000 | 0.095786 / 0.093750 | 2371112 |
| dag-history / dag | 0.000197 / 0.000000 | 0.003318 / 0.000000 | 0.043783 / 0.031250 | 0.214868 / 0.203125 | 2371112 |


Scalar reads use original state intensity/context identically; they demonstrate that a scalar-only consumer need not traverse evidence, not that the DAG accelerated state production. Selected coverage tests one known-present span per state and includes exact child/fallback logic. It is not a full arbitrary query distribution or proof of bounded worst-case latency. Full contributor scans preserve order and visit each contributor's exact evidence. Full-evidence JSON serializes aggregate provenance/source registration, not the complete assessment/contributor header; equal encoded bytes establish equivalent evidence payload size only. Full JSON remains proportional to complete output evidence for all versions even when internal roots share.

### Retention, allocations, serialization and restoration

These traced measurements retain an **active producer plus last/all published representation graphs** after construction. Input corpus, its original public states and common evidence leaves were loaded before tracemalloc and are excluded. Values below are additional allocations in a component replay, not whole detector memory or the unique-information lower bound.

| Trace | Representation | Retained versions | Additional current bytes | Additional peak bytes |
| --- | --- | --- | --- | --- |
| dag-4ch-10ms | flat | last | 1060916 | 1167272 |
| dag-4ch-10ms | flat | all | 5453441 | 5559691 |
| dag-4ch-10ms | dag | last | 1072642 | 1178888 |
| dag-4ch-10ms | dag | all | 5463897 | 5570143 |
| dag-history | flat | last | 1061464 | 1116856 |
| dag-history | flat | all | 1481777 | 1537114 |
| dag-history | dag | last | 1124758 | 1176654 |
| dag-history | dag | all | 1307112 | 1358892 |
| dag-one-frame | flat | last | 1150495 | 1202259 |
| dag-one-frame | flat | all | 1649661 | 1701315 |
| dag-one-frame | dag | last | 1415189 | 1466009 |
| dag-one-frame | dag | all | 1787884 | 1838759 |


The replay's setup, percentile/result bookkeeping and first-use library allocation are also inside this tracing interval; these figures are not pure graph byte counts. To separate them, [dag-graph-statistics.json](provenance-feasibility-rev1/dag-graph-statistics.json) traverses only published aggregate/contributor graph closures and sums `sys.getsizeof` once per object identity. It excludes owner caches/state headers/Clock/PCM/harness and treats UUID/Enum/string/int as leaves. New-vs-input subtracts all objects reachable from the identical preloaded input trace. Direct span slots count only unique nonempty tuples whose elements are Span objects; tree edges/root references are counted separately by type, not mislabeled as Span slots. Shallow graph bytes omit allocator fragmentation and UUID/runtime internals and are not peak allocation/RSS.

| Trace | Representation | Retention | New-vs-input shallow bytes | Direct span reference slots | Unique Span objects |
| --- | --- | --- | --- | --- | --- |
| dag-4ch-10ms | flat | last | 3760 | 152 | 112 |
| dag-4ch-10ms | flat | all | 405968 | 27338 | 3508 |
| dag-4ch-10ms | dag | last | 14068 | 112 | 112 |
| dag-4ch-10ms | dag | all | 416036 | 1668 | 1668 |
| dag-one-frame | flat | last | 22368 | 3936 | 2496 |
| dag-one-frame | flat | all | 450864 | 68256 | 12288 |
| dag-one-frame | dag | last | 371536 | 2496 | 2496 |
| dag-one-frame | dag | all | 673688 | 13704 | 12288 |
| dag-history | flat | last | 5408 | 627 | 323 |
| dag-history | flat | all | 290744 | 35155 | 627 |
| dag-history | dag | last | 85612 | 322 | 322 |
| dag-history | dag | all | 132736 | 548 | 548 |


For the retained history trace, the DAG reduces new-vs-input published graph bytes (290,744→132,736) and direct Span tuple slots (35,155→548). For the one-frame trace it reduces Span slots but adds more index/node overhead (450,864→673,688 new shallow bytes). Four-channel graph bytes are slightly higher. Reduced reference duplication therefore does not guarantee reduced total memory for every workload. Full all-type counts, root references and reachable common leaves for all nine traces are retained in the artifact.

Separate `components/*-allocation-*.json` measurements explicitly destroy producer owners before measuring retained published graphs; `*-allocation-active-*.json` includes active owners. Those scopes are labeled and must not be mixed. `graph` counters distinguish nodes, collection versions, leaves and referenced unique Span objects. Allocation-mode update times are instrumented and are not compared as throughput against untraced runs.

For each tree corpus, self-contained multi-version checkpoint/restore wall time and bytes are in `components/*-bench-tree.json`; DAG counterparts are in `dag-results/*-bench.json`. The tree codec shares indexed nodes across roots; the DAG codec shares immutable leaves/aggregates but expands each distinct exposure Version to a full leaf and restores exact evidence without the same tree index. It is not an optimized equal-query-cost transport or a full state codec. Independent evidence JSON bytes, shared graph checkpoint bytes and heap allocations are different measurements.

Reset/expiry/cache loss/owner destruction tests show old immutable values survive; caller retention pins reachable nodes. Unique H still grows; active reset can drop a root cheaply but cannot free objects retained by historical callers. Later full access can allocate and fail; any production lazy API must specify that failure and charge cached materializations. The prototypes do not establish current resource-limit equivalence or production parser hardening.

### Correctness coverage and limits

Sixteen isolated unit cases passed: eleven initial persistent/native/delta cases, two overlay cases and three DAG cases. They include seeded 240-update tree and 260-update overlay comparisons, integer-grid coverage oracles, duplicates, overlapping/adjacent ranges, one-frame holes, foreign registration/epoch/channel, compound channel subset coverage, coordinates beyond uint64 (including 2**100), reset/discontinuity, immutable historical retention, corruption/missing-reference rejection, offline delta restart/idempotence, and actual detector close/failure/epoch/destruction lifetimes. Every component replay checks all historical versions; DAG also checks exact original contributor order and complete validated public-state adapters. These are research tests, not replacements or modifications to the existing test suite.

No full 40-second/240-second stress rerun is claimed here; the earlier verified source-identical evidence is retained. The bounded one-frame traces expose representation scaling without pretending the historical full stress reached positive history. Native custom code was not executed. New public root equality/hash and noncanonical constructor acceptance, whole-detector root overhead, full state wire semantics, cross-process failure recovery and future cognitive access traces remain unresolved.

## Synchronous detection and external visibility

The prior instrumented positive-to-return figures (approximately 2.3/196.4/519.0 ms for 10/100/250 ms input) come from monkeypatch observation of actual `_snapshot` completion within `process`, with the complete input already in memory. They are processing delays, not physical acquisition/detection latency. Repeating the same retained harness on current source gives:

| Input ms at 48 kHz | States | First positive endpoint | Entry → internal positive ms | Positive → caller access ms | Total process ms | Batch validator ms |
| --- | --- | --- | --- | --- | --- | --- |
| 10.0 | 23 | 288 | 6.5821 | 7.8074 | 14.3895 | 0.0132 |
| 100.0 | 300 | 288 | 11.2816 | 188.6211 | 199.9027 | 0.0223 |
| 250.0 | 768 | 288 | 4.1724 | 263.116 | 267.2884 | 0.1576 |


These are representative single instrumented measurements, not distributions. The first positive source endpoint is frame 288 (6 ms) for each. After that internal positive, later independent evaluations, evidence unions/validation, scheduling and output accounting continue before `process` returns. The new profile places most four-channel evaluation time in snapshots and their descendants; it does not identify a disjoint per-latency-interval fraction. Batch validation itself is only 0.013–0.158 ms here, far below the positive-to-return delay. No evidence supports blaming batch tuple construction alone.

Faster provenance/state work can shorten synchronous completion and backlog. It does not make an early internal positive externally visible before return under the current API. Callbacks/iterators/incremental publication would change operation visibility, reentrancy, cancellation, consumer exceptions and failure atomicity: a later failed operation could no longer retract already observed assessments. Public deltas additionally need exact reconstruction/recovery. These are PRV-05 decisions; none is implemented. Smaller permitted input operations can change processing latency but do not alter acquisition buffering already incurred or authorize cadence suppression.

## Performance ceiling and next evidence

Current flat tuples impose Ω(S) reference initialization when new S-element evidence must be materialized, and the present validator visits evidence/roster fields. Identical immutable tuple/record reuse already exists. There is no proof that every state makes a full deep copy or that every validation pass is unavoidable. More incremental internal proof/caching may reduce constants, but typed source-window leaves for one-frame inputs and public output conversion still cost work. A self-contained immutable source-run index/window slice could be a future research option; it is **not implemented** and could not safely borrow the mutable trimmed source index.

Measured A1 does not close four-channel headroom. Theoretical native fractions are too assumption-dependent to approve migration. Persistent graphs preserve exact semantics at the component level and improve update cost in useful cases; a consumer enumerating all evidence for every state reinstates linear work and this prototype often loses. If PRV-01 establishes selected/deferred access, follow-up should build a separately approved typed root contract and complete validated producer comparison, including real limits and access distributions, before any RT claim.

The architecture report compares all A–F dimensions and orders owner decisions: **PRV-01 access/value requirements → PRV-02 representation → PRV-03 proof/resources and PRV-04 ownership/serialization/Memory → PRV-05 delivery**. PRV-06 native follow-up is optional and separately authorized. Preserve F meanwhile. Exact arbitrary indefinite history cannot become bounded through sharing; changing retention or adding storage needs explicit approval.

## Evidence completeness and completion boundary

Reproduction scripts, source copies/fingerprints, raw logs/profiles, timing CPU/wall/latency distributions, input sizes, graph/position counts, resource scopes, native blocker and integrity records are in the [evidence README](provenance-feasibility-rev1/README.md). The root [research summary](provenance-feasibility-rev1/research-summary.json) is derived from raw artifacts; no prototype was imported by production. All required research questions have a supported finding or explicit uncertainty classification. This completes research decision support, **not an implementation approval or production-readiness declaration**. Further production work waits for explicit architecture-owner approval.
