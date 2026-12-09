# Scalar local affect simplification evidence — revision1

Owner decisions01–15 authorize the migration. Historical artifacts are preserved. Production source is changed only in FAR.contracts and FAR.local-affect-detector; intellectual-artifacts adds only the new design. No dependencies installed, OS settings changed, native implementation, downstream integration, commit or push.

Baseline: baseline.json/source contains the initial ten HEADs/staging/status/file hashes, environment and frozen optimized packages. Final-source.json/final-source/diffs contain final source and baseline changes. Integrity-verification.json lists exact modified/removed/added paths and verifies every pre-existing file outside the authorized set, plus archived removed tests and historical optimization manifest. Ignored build/cache/dependency/Git internals are excluded from that census.

Current23regressions are in tests/test_simplified.py plus preserved/migrated shared sensory/time tests. Fiveoldmodules are archived byte-identically in historical-tests; test-migration.json records original assertions/authority/replacement evidence. Baseline69pass was executed before migration; baseline14independent checks ran from frozen source into independent-tests.json. These old API checks are not claimed compatible with new contracts.

verify.py selects frozen packages with argument baseline and current otherwise. equivalence-baseline/current.json are exact18case records including10577evaluations/scalars. Only selected one-frame differential inputs are .03s; mandatory stress is all240000frames across the exact five phases with240s budget. Long fixture is full30sRMS-27dBFS1kHz+10ssilence with original250mspartition. long-exposure.json/stress.json include source/CPU/wall/latency/checkpoints; final versions passed. Scripts were improved during execution; final source fingerprints and independent review identify final code. Earlier stress/long trial timings must not be mixed with final timings.

Final bench-*.json uses actual AgentClock(ManualTimeSource) and3fresh-process interleaved repetitions per old/new/channel. Earlier counter-clock/initialAgentClock cohorts are retained separately. commands.json records argv/log/returncodes. profile.json/current.pstats is process-only process_time_ns profiling, with disjoint categories in cpu-categories.json. Timer quantization/profiler overhead are material. sustained.json separates traced silence from untraced other10s workloads; harness latency/checkpoint storage and caller input/Clock are not detector-owned history. repeated-recovery.json contains500cycles/2000gaps/500epochs and shallow owner/RSS checkpoints. delivery.json uses actual AgentClock and distinguishes detection determination from successful batch return. Packaging attempts use copied projects, no build isolation/dependencies/index/install; exact missingbackend traces remain.

Independent review files live under independent/, with20tests/static/resource probes/source fingerprints and an independent reviewer report. The reviewer did not implement production or reuse implementation-side expected outputs. It reviewed the long/stress/performance records rather than re-executing all long trials. See separate readiness verdicts in the two parent reports; packaging/integration/globalRT readiness are not inferred.

## Commands

Original cwd C:/Users/xarma/Projects/FAR, existing C:/Python314/python.exe3.14.2,NumPy2.4.6. Use -B. Do not rerun migrate.py or baseline.py over the completed evidence. For reproduction copy this evidence directory to a fresh sibling under docs/audit at the same depth, preserve source/ and scripts, and run from that copy. Script outputs replace its own named files, so retain cohorts separately. Production must remain the fingerprinted final source; full historical reports remain immutable. No installs/policy changes are required or permitted.

```powershell
C:\Python314\python.exe -B FAR.local-affect-detector/tests/run_tests.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py baseline-check baseline
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py equivalence baseline
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py equivalence
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py long
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py stress
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/run_verification.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/extra_checks.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/audit.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/static_review.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/resource_probe.py
```

For fresh sibling reruns replace the directory segment in those commands. run_verification.py lists every fresh worker command in commands.json and includes already-installed-tool packaging attempts. document.py creates the approved design/matrices and scans dependencies; final_report.py builds reports and checks integrity. Their report destinations are the authoritative parent paths: regenerate those only in a separate workspace copy. evidence-manifest.json fingerprints the deliverables after all reports/reviewer files are finalized and excludes itself.
