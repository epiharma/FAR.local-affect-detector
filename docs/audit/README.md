# Independent audit evidence — 2026-12-09

Start with:

- [Technical audit](audio-pain-detector-independent-technical-audit-rev1.md).
- [Performance report](audio-pain-detector-performance-profiling-rev1.md).

All artifacts are new. No production/source/configuration/existing test or historical design file was edited. No dependencies were installed and no remediation was implemented.

## Commands

Execution used `C:/Users/xarma/Projects/FAR`, `C:/Python314/python.exe` and `-B`. Benchmark compute jobs were serialized. The original test harness output was captured into `existing-tests.log`; its exit status is in `existing-tests-result.json`. The test/mode commands below are the executed CLI entry points. The clock-control and sample-edge code was executed through `python -B -` on stdin and then persisted as the equivalent reproduction scripts listed last.

```powershell
python -B FAR.local-affect-detector/tests/run_tests.py
python -B FAR.local-affect-detector/docs/audit/audit_harness.py baseline
python -B FAR.local-affect-detector/docs/audit/audit_harness.py correctness
python -B FAR.local-affect-detector/docs/audit/audit_harness.py matrix
python -B FAR.local-affect-detector/docs/audit/audit_harness.py latency
python -B FAR.local-affect-detector/docs/audit/audit_harness.py profiles
python -B FAR.local-affect-detector/docs/audit/audit_harness.py stress --budget 120
python -B FAR.local-affect-detector/docs/audit/clock_control.py
python -B FAR.local-affect-detector/docs/audit/sample_edges.py
```

To repeat without overwriting this evidence, first copy the audit harness/scripts to another sibling directory under `docs/`, preserving their depth relative to the repository. They write new results beside themselves. The original `benchmarks/results-2026-12-09.json` is never an output target.

`correctness` deliberately records rejected assertions rather than aborting the whole audit: **exit 0 means the audit harness completed, not that the detector passed every assertion**. Read `independent-tests.json`: nine PASS, five FAIL. The five failures correspond to F01/F02/F03 and two F04 reproductions. The initial result/log are retained; its additional failure was an incorrectly unbound private-unit setup, corrected by publicly binding input before the aggregation unit test. The assertions were not weakened.

`stress` is the original five-second waveform, not a shortened substitute: 1 s zero, 1 s weak 1 kHz, 1 s .8 constant, 1 s weak and 1 s zero. The documented proposal stress caps are used. The recorded attempt is NOT COMPLETED at 120 s; no full pass is claimed. Other matrix cases use exactly the durations in their JSON.

The recorded stress attempt never reached even the weak phase. Its measured harness (`audit_harness-measured.py`) specified the future weak sine as -70 dBFS peak rather than RMS. The reproduction harness corrects that unexecuted segment to -70 dBFS RMS with sqrt(2). This does not change any sample in the measured all-zero prefix, but the corrected full waveform was **not rerun or certified**. This distinction is retained rather than calling an unexecuted future phase a pass.

## Artifact map

| Artifact | Meaning |
|---|---|
| `baseline.json` | Seven repository HEADs/status/diffs, 255 initial hashes, interpreter/package environment |
| `hardware.json` | Read-only CPU registry identification and logical count |
| `reviewed-artifacts.json`, `source-index.json` | Actual design paths and class/function line ranges |
| `existing-tests.log`, `existing-tests-result.json` | Original 42-test run |
| `packaging-and-test-inventory.json` | Metadata, tools, isolated import outcome, test/assertion inventory; not an installation test |
| `independent-tests*.json`, `correctness*.log` | New independent checks, including retained initial setup mistake |
| `sample-edge-probes.json` | Ten additional zero/near-zero/full-scale/nonfinite/out-of-range probes |
| `baseline-reproduction.json` | Three mono, three four-channel, three traced and two independent 40 s replays |
| `benchmark-matrix.json`, `benchmark-matrix.csv` | Representative workload/partition/channel/history measurements |
| `delivery-latency.json` | Internal assessment versus caller access and isolated batch-validator time |
| `cpu-profiles.json`, `*.pstats`, `profile-analysis.json` | cProfile raw data, all function self/cumulative statistics and explicitly disjoint category summary |
| `original-clock-control.json`, `original-clock-mono.pstats` | Additional original-Clock benchmark/profile control |
| `allocations.json` | Tracemalloc live differences/peak, not total allocation churn |
| `five-second-one-frame-stress.json` | Budget, exact waveform progress, approved stress overrides and non-completion outcome |
| `pipeline-status.json`, per-mode logs | Executed mode commands, exit status, wall times and raw output |
| `integrity-verification.json` | Final hash/HEAD/staging and new-path restriction verification |
| `evidence-manifest.json` | Hashes of delivered audit artifacts, excluding itself |

Profiler configuration is `cProfile.Profile()` with default wall timer, functions sorted by self time, plus separate pstats cumulative views. NumPy rfft cumulative time includes native FFT execution. `profile-analysis.json` groups disjoint self frames; cumulative rows overlap. Tracemalloc starts after construction and snapshots before/after a separate .2 s positive workload; released result batches are not retained. The audit Clock records reads, which is separately identified audit memory.

Working-set values come from the original benchmark's Windows `GetProcessMemoryInfo` probe and include the whole warm process. The independent matrix does not sample RSS or enable allocation tracing per case; those fields are **NOT MEASURED**, not zero. CPU/latency/retained metadata are measured there. Native allocation event counts and exhaustive memory-bound proofs are outside the evidence.

Seeds: main invalid stereo waveform 20261209; partitions 100–104; direct DFT seed 59; the existing one-frame/irregular test uses seed 9. Clock control uses the real AgentClock/ManualTimeSource; the independent audit uses its instrumented read-only Clock protocol implementation. The two harnesses have materially different observed absolute times; these differences are retained, not normalized away.
