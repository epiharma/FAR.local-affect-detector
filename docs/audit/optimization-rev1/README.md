# Performance optimization evidence — revision 1

Run from `C:\Users\xarma\Projects\FAR` with the recorded Python 3.14.2 / NumPy 2.4.6 environment. No installation or hardware acquisition is needed. All scripts use `-B` and sibling source paths. Do not execute historical audit scripts as their main entry points: their default output directories contain protected evidence. The wrappers here preload the selected source and redirect audit outputs.

```powershell
python -B FAR.local-affect-detector/tests/run_tests.py
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/verify.py independent after reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/verify.py equivalence before reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/verify.py equivalence after reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/verify.py long_exposure after reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/constructor_oracle.py before reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/constructor_oracle.py after reproduction
```

`baseline-source/` is the isolated correctness-remediated reference; its original fingerprints and seven repository states are in `baseline.json`. Accepted phase snapshots and their individual command logs are in `opt01-source/`, `opt02-source/`, `opt04-source/`, `opt05-source/`, `opt03b-source/` and matching result directories. OPT-02/03 were evaluated together. No later phase began before the prior phase gate completed.

`phase_runner.py LABEL` executes full regression, the 14 independent checks, exact comparison against the baseline ten-fixture digest, three original-harness mono/four-channel runs, CPU profiles and allocation tracing, serially. It records source fingerprints only if all steps succeed. It operates on current production source, so **do not use it to reconstruct an earlier implementation phase** without selecting that phase's source snapshot in a separate environment. `accepted.json` records the source actually measured.

```powershell
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py primary reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py sustained reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py matrix reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py irregular reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py delivery reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py edges reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py allocations reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py visits reproduction
python -B FAR.local-affect-detector/docs/audit/optimization-rev1/final_experiments.py stress reproduction
```

The stress command reads the predeclared `stress-plan.json` (240 s budget; complete five-second, 240,000-frame target). It must never be treated as passing unless all frames complete without failure. Timings for cProfile, tracemalloc, line tracing and delivery wrappers are instrumented experiments, not uninstrumented throughput.

`final_runner.py` contains the exact serial command sequence used for final experiments and stores each subprocess result. `paired.py` alternates fresh corrected-baseline/current processes, three repetitions each for mono and four channels, with a separate 100 ms warm-up in each process. Running it again would overwrite its paired results; use a copy with a new output directory for reproduction. `worker.py profile LABEL` and `worker.py allocation LABEL` similarly write the named result directory. Select `baseline` for the archived corrected source; other labels select current source.

`random_equivalence.py before` and `random_equivalence.py after` run the ten semantic fixtures at 500 ms each with a fixed seed and irregular partitions of 1/37/48/240/480/960/4800 frames. They preserve exact values and order in digest comparison; generated assessment UUIDs and actual clock readings are checked by semantics rather than byte equality. These commands write `random/`; copy the harness with a new output directory to avoid overwriting the retained evidence.

`verify_integrity.py` checks all 338 initial files, HEADs, staging, new-file scope, public frozen fields/signatures/decorators, and final production identity against the last accepted phase. `production-changes.patch`, `final-source.json` and `integrity-verification.json` are generated outputs. `evidence-manifest.json` fingerprints the finished evidence tree, excluding itself.

The final delivered measurements are in **`final03b/`, `final03b-experiments/`, `final03b-random/`, `final03b-post/`, `final03b-paired/` and `final03b-fragmented/`**. Earlier `final/`, `final-experiments/`, `random/`, `post/` and `paired/` measurements precede OPT-03b and are preserved. `pre-opt03b-*` captures the preliminary summary/report/verification. `complete_final.py` records the final 69-test regression command and invokes the full final/post runners serially. Do not rerun it in place over retained evidence; invoke the individual tools with a new result label. `final_runner.py LABEL` and `post_runner.py LABEL` support a distinct directory label. The stress budget is predeclared for each complete-target attempt using the same unchanged plan.

`fragmented_comparison.py` compares the accepted OPT-05 and OPT-03b snapshots in three fresh-process repetitions each, alternating order and warming with 100 ms of coarse silence before 30 ms of positive one-frame input. This measures the retirement refinement separately from the primary one-second/10 ms workload. It writes `final03b-fragmented/`; use a copy with a new output directory to reproduce without overwriting it.

Benchmark counts are processing-operation outputs, matching the original benchmark convention. Final partial states from `close()` are tested separately by regressions and semantic fixtures. Published evidence-reference cardinality counts flat tuple positions, not unique objects, CPU reference visits or bytes. `reference-visits.json` separately counts executed union/coverage loop bodies using line tracing.
