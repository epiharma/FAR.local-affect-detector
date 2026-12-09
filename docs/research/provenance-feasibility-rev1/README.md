# Provenance architecture and performance feasibility evidence — revision 1

Research only, 2026-12-09 (Europe/Warsaw). Production source, existing tests, designs, dependencies, configuration and historical evidence are unchanged. No integration, packaging remediation, sensor acquisition, installation, OS changes, commit or push was performed. New architecture choices remain OPEN/PROPOSED.

Read the [architecture assessment](../FAR-provenance-architecture-assessment-rev1.md) and [performance feasibility report](../audio-pain-detector-performance-feasibility-rev1.md) together. The prototypes are not public contracts or production packages and are not imported by production. They do not establish detector real-time readiness.

## Baseline and integrity

- [baseline.json](baseline.json): ten exact repository HEADs (including checking unborn status), staged/unstaged binary diffs, full status, 844 pre-existing file hashes, Python/NumPy/OS/GIL environment. The current detector HEAD exists; an earlier phase's unborn status is historical.
- [source/](source/): frozen detector and shared-contract source copies used to prepare A1.
- [source-review.json](source-review.json): 26 reviewed document/code entries, approval precedence, previous phase/mutation/long exposure/stress context, twelve prior raw profile fingerprints. Prior constructor acceptance over 1,078 mutations was checked equal; it was not rerun here.
- [historical-manifest-verification.json](historical-manifest-verification.json): all 309 historical optimization evidence files and report verified before experiments.
- [integrity-verification.json](integrity-verification.json): all baseline files/HEADs/diffs preserved and new files confined to this directory and the two new reports. Ignored dependency/build/cache trees and Git internals are excluded from the file-hash census.
- [evidence-manifest.json](evidence-manifest.json): hashes of new evidence and both reports; excludes itself to avoid a self-hash cycle.
- [artifact-verification.json](artifact-verification.json): artifact parsing, local report links, required successful command tags, expected research test counts and comparison assertions checked at finalization.

`baseline.py` refuses to replace an existing baseline. Do not recapture it over these retained measurements. `integrity.py` can be rerun read-only apart from its own new verification JSON. Existing user modifications remain exactly as captured; a dirty tree is not mistaken for task edits.

## Experiments and raw records

| Area | Source / runner | Retained evidence |
| --- | --- | --- |
| Production and A1 | `production_worker.py`, `run_production_experiments.py`, `prepare_candidate.py` | `production-commands.json`, `runs/*/{bench,fragmented,profile,allocation,independent-tests,equivalence-current,delivery-latency}.json`, logs and `.pstats` |
| A1 resource caveat | `misc_worker.py capacity production` / `capacity a` | `capacity-production.json`, `capacity-a.json`; private dictionary retirement probe, not an admitted sensor trajectory |
| Current process CPU profiles / inline attribution | `run_supplemental.py`, `supplemental.py` | `runs/production-{1,4}ch-process-profile/`, `positive-union-sites.json`, `inline-component-probes.json`, supplemental command journal |
| Native C toolchain/load attempt | `native_union.c`, `build_native.py` | `native-build.json`, DLL/OBJ/LIB/EXP; compile/link succeeded, App Control blocked load, error 4551; no C runtime timings |
| Native NumPy bridge | `native_array.py`, `misc_worker.py native-exact` | `components/*-native.json` (packing/kernel/output), `native-exact.json` (whole same-contract union bridge on actual inputs), exact assertions |
| Scoped persistent AVL | `persistent.py`, `test_prototypes.py` | `prototype-tests.json` (11 cases); exact tree/flat comparison, codec, offline delta replay; no public protocol |
| Bounded overlay | `layered.py`, `test_layered.py`, `run_layered.py` | `layered-tests.json` (2 cases); three-way paired update and allocation-active evidence |
| Canonical group-edit inputs | `make_corpus.py` | `corpus/`, `corpus-index.json` (14 cases, parameter/input sizes, offline derivation CPU/wall) |
| Component access/retention | `component_worker.py`, `run_components.py` | `components/`, `component-commands.json`, `layered-commands.json`; tree/flat/layer update, coverage, enumeration, contributors, projection, checked public adapters, JSON, graph checkpoint/restore, allocation scopes |
| Exact ordered dependency DAG | `dependency_dag.py`, `test_dag.py` | `dag-tests.json` (3 cases); preservation of contributor source order, aggregate canonical union, scope, lifetime and codec |
| Real trigger/history traces | `make_dag_corpus.py` | `dag-corpus/`, `dag-corpus-index.json` (9 cases, collision-free nonchronological UUID permutation) |
| DAG versus real flat update model | `dag_worker.py`, `run_dag.py` | `dag-results/`, `dag-commands.json`; 3 alternating trials, 10 fresh-owner trace replays for update CPU/wall, separate full access and validated public-state reconstruction |
| Published graph counts | `graph_statistics.py` | `dag-graph-statistics.json` (36 closures, last/all); shallow graph bytes, new-vs-input allocation identities, type/node counts and unique direct Span slots |
| System/remaining probes | `misc_worker.py`, `run_final_probes.py` | `system-observations.json`, `final-probe-commands.json`, power query/registry/toolchain/NumPy config, unavailable counter/CIM details |
| Derived report tables | `analyze.py`, `write_reports.py` | `research-summary.json`, `corpus-size-summary.json`, `field-requirements.json`, `consumer-requirements.json`, two reports |

The initial equivalence harness attempt lacked an imported UUID in its extracted fixture namespace. `production-commands-first-attempt.json` and `output-first-attempt.log` retain the failure. The harness import was corrected and the required production/A1 equivalence tags passed. No production/test fix was involved. All later required journals completed successfully. Expected native load rejection is recorded as unavailable execution, not a passed native correctness experiment.

## Workloads and interpretation

Production throughput uses the original synthetic benchmark: one second, 48 kHz silence, 10 ms chunks, current profile/limits; three separate processes per candidate/channel after a 0.1-second mono warm-up, alternating candidate order. Mono/stereo/four current and mono/four A1 have retained raw CPU/wall/ranges. Cold, repeated fresh detector instances within one long-lived process, child GC-off, positive one-frame 0.03-second processing, whole elapsed and process-only CPU profiling, allocations and representative delivery timing are separate cohorts.

The initial component corpus has eight real detector cases (mono/stereo/four, irregular, positive one-frame, positive history, lagged, gap/epoch) and six synthetic histories (100/1,000/10,000 total distinct chunks; append and append-with-three-repeats). Updates are 50 for H=100, 64 for larger append cases and four times these for repeated publication. Base history is initialized separately. Offline group edits from full states are not a free production capability. Those UUIDs are monotonic, so the final DAG cohort adds nonchronological IDs and asserts original contributor order.

The nine DAG cases are 0.1-second mono/stereo/four positive 10 ms, irregular, two-channel lagged and reset/epoch traces; 0.03-second positive and silent one-frame traces; and 0.05-second positive observations following three seconds of preload. The reset case includes an 8,000-frame gap (>150 ms) then a new epoch. Each case records every actual state, trigger identity, direct current evaluation evidence and private lineage during capture; capture itself is not a timing result. All corpora are trusted local pickle artifacts; the public codec research uses separately validated JSON envelopes.

The DAG update benchmark includes evidence engine operations, not DSP/model/Clock/public header production. Flat and DAG consume identical trace facts. It compares exact evidence values/order and then separately reconstructs complete states through unchanged original constructors and asserts full equality. Scalar-only reads, one selected present-span coverage query per state, full aggregate visits, all-contributor visits, retaining last/all versions, complete aggregate-evidence JSON and shared graph checkpoint/restore are separate access patterns. None is claimed to describe an implemented cognitive consumer.

Timing uses `perf_counter` and `process_time` independently. Short CPU intervals can quantize to zero/15.625 ms; a zero value means below observed timer granularity. cProfile self categories are disjoint; cumulative edges overlap and are never added. Microprobes overlap full constructors. Allocation-mode timings are instrumented. Traced graphs exclude preloaded common input leaves but include replay setup/result/library overhead; graph statistics separately count just published evidence closure. `sys.getsizeof` shallow bytes, tracemalloc peaks, process working set, unique object/value counts, tuple reference slots and serialized bytes are distinct metrics.

Persistent version construction can be cheap while full materialization is expensive. Original tuples/records already share unchanged objects. New graph equality/hash and arbitrary noncanonical public-constructor acceptance have not been standardized. The DAG codec preserves evidence values/order but restores expanded exposure leaves rather than identical index shapes. Neither codec contains the full state/Clock/Memory protocol. Caller retention pins unique evidence; exact arbitrary indefinite history is not made bounded by sharing.

## Exact reproduction commands

Working directory for original commands was `C:\Users\xarma\Projects\FAR`; Python was `C:\Python314\python.exe`. Every subprocess argv and outcome is retained in the named journals. Do not rerun orchestrators over this retained directory, because timing outputs would be replaced. Use a fresh sibling directory at the same depth; the scripts derive workspace ROOT from that position. The following PowerShell prepares such a directory without touching production or historical measurements:

```powershell
$researchSource = 'C:\Users\xarma\Projects\FAR\FAR.local-affect-detector\docs\research\provenance-feasibility-rev1'
$researchRerun = 'C:\Users\xarma\Projects\FAR\FAR.local-affect-detector\docs\research\provenance-feasibility-rerun-01'
New-Item -ItemType Directory -Path $researchRerun -ErrorAction Stop
Get-ChildItem -LiteralPath $researchSource -File | Where-Object { $_.Extension -in @('.py', '.c') } | Copy-Item -Destination $researchRerun
Set-Location -LiteralPath $researchRerun
```

Run the following sequentially with the existing environment. They may take many minutes. `build_native.py` only uses the recorded installed compiler; its load blocker is expected on this machine and must not be bypassed. Do not install dependencies or alter execution/power policies to make a run pass.

```powershell
C:\Python314\python.exe -B baseline.py
C:\Python314\python.exe -B review_sources.py
C:\Python314\python.exe -B prepare_candidate.py
C:\Python314\python.exe -B build_native.py
C:\Python314\python.exe -B test_prototypes.py
C:\Python314\python.exe -B test_layered.py
C:\Python314\python.exe -B test_dag.py
C:\Python314\python.exe -B run_production_experiments.py
C:\Python314\python.exe -B make_corpus.py
C:\Python314\python.exe -B run_components.py
C:\Python314\python.exe -B run_supplemental.py
C:\Python314\python.exe -B run_layered.py
C:\Python314\python.exe -B make_dag_corpus.py
C:\Python314\python.exe -B run_dag.py
C:\Python314\python.exe -B run_final_probes.py
C:\Python314\python.exe -B analyze.py
C:\Python314\python.exe -B graph_statistics.py
C:\Python314\python.exe -B integrity.py
```

`write_reports.py` is the retained exact report-generation source. It writes the two report names into its parent research directory; do not run it in a sibling rerun against the final retained reports. To regenerate reports safely, use a separate workspace copy with the same relative layout and a verified source baseline. `finalize.py` verifies/fingerprints this final deliverable layout; it does not rerun performance trials. Current report tables refer to this run's artifacts, not to an arbitrary later cohort.

For a single retained case, exact worker forms include:

```powershell
C:\Python314\python.exe -B production_worker.py bench production production-4ch-fresh-0 4
C:\Python314\python.exe -B production_worker.py profile-process production production-4ch-process-profile 4
C:\Python314\python.exe -B component_worker.py bench actual-positive-history actual-positive-history-bench-tree tree
C:\Python314\python.exe -B component_worker.py allocation-active history-10000 history-10000-allocation-active-tree-all tree all
C:\Python314\python.exe -B dag_worker.py dag-history
C:\Python314\python.exe -B dag_worker.py dag-history allocation dag all
```

These commands are examples for the fresh rerun only. Existing command journals are the authoritative argv for each retained run. Historical 22,181-state equivalence, 1,078 mutations, 40-second exposure/decay and terminated 240-second stress evidence were inspected and preserved, not re-executed by this task.

## Approval boundary

Resolve PRV-01 access/value requirements, then PRV-02 representation, then PRV-03 proof/resources and PRV-04 lifetime/serialization/Memory mapping, then optional PRV-05 delivery. Optional PRV-06 native research needs a permitted execution environment and a complete boundary-cost experiment. Keep the current implementation while decisions remain open. No result in this directory authorizes production changes or removes an approved exactness, cadence, timestamp, zero, uncertainty or failure guarantee.
