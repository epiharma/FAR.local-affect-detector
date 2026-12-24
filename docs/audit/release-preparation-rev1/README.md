# Release preparation evidence — revision1

Packaging/consolidation only. Production source and metadata/dependencies/versions are unchanged. Both wheels/sdists build; clean installed and rebuilt-sdist runtime tests pass. No editable installs, global package changes, source-path fallback, commit/push/tag/publication, Bliss algorithm or downstream integration.

## Evidence map

- baseline.json/source, initial-source-verification.json: fresh10repo/1528file baseline, HEAD/staging/status/environment and simplification fingerprints. The original fingerprint index includes source egg-info; installed payload comparison intentionally excludes generated metadata.
- dependency-plan.md, bootstrap-commands.json, install-build-tools.log: plan before install and initial sandbox DNS failure. build-install-report-approved-network.json records the successful approved normal-network installation. Subsequent build/installed env dependencies resolve offline from wheelhouse. Environment-inventory.json records all exact versions and isolated pyvenv.cfg/host checks.
- build-commands.json and logs: isolated project snapshots,2 wheel + 2 sdist builds, installs,2independent sdist wheel rebuilds and pip check. distribution-inspection.json/rebuilt-inspection.json list every member/hash/metadata. sdist-reproducibility.json compares content/metadata/dependencies, not zip timestamps.
- installed-commands.json/runtime-results: Python-I noneditable installed24contract/23current/20reviewer-authored probes for each artifact set; JUnit files, sys.path/cwd/versions/import hashes. Public API smokes pass. Current detector tests are23 top-level plus15 passing subtests; pytest 9.2 raw aggregateXML38 is not38distinct tests. The copied sensitivity example is test-only.
- harness-adaptations.json/runtime-tests: copies of current tests and historical fixture/audit code with only checkout source-path insertions removed and installed-path guards added. Original historical files are unchanged. Independent runtime probe bodies remain reviewer-authored; current packaging agent executes them, not a newly independent reviewer.
- installed-production-hashes.json: all 12 production payload files match original audit in both clean runtime envs. python-support.json: declared>=3.11/static syntax, installed execution3.14.2Windows x64 only.
- runtime-results/installed/long-exposure.json and stress.json: full1920000frame/125320evaluation analytic exposure and full240000individual-frame/15653evaluation stress within declared240s budget. No threshold/cadence/resource changes. Rebuilt wheels have identical production bytes and repeat regressions/smoke; a second fullstress execution is not claimed.
- throughput-summary.json, diagnostic-*.json: one-shot installed1/2/4channel smoke separate from historical paired measurements; same-env3pair source/installed diagnostic after initial slower observations. No packaging-specific material difference found; environmental cause remains unresolved.
- architecture-before.md, documentation-changes.json, documentation-conflicts.json, source-review.json: exact active-document changes and approved authority; historical sources stay immutable. State-to-Memory/global/interface questions remain OPEN. Optionalcase study exists unchanged and references resolve.
- commit-plan.md/json: exact repository paths/messages/dependencies, proposed only. dist/rebuilt/wheelhouse/projects/extracted/source and all venvs are excluded from source-control plan and locally ignored. Built artifacts remain available locally.
- integrity-verification.json/final-fingerprints.json/evidence-manifest.json: all previous files preserved except authorized active architecture document; production/metadata/HEAD/staging unchanged. Manifest excludes itself.

## Reproduction

Existing interpreter C:/Python314/python.exe3.14.2; build backend setuptools.build_meta remains declared>=77. Exact tools: setuptools84.2.1,build1.6.1,wheel0.48.0,packaging26.4,pyproject_hooks1.3.3,colorama0.4.6; runtime/test NumPy 2.4.6,pytest 9.2.0 and recorded transitives. venv pip25.3. New prefixes are outside source repos at C:/Users/xarma/Projects/FAR/.verification-envs/release-preparation-rev1/{build,installed,sdist-build,sdist-installed}; include-system-site-packages=false. No existing environment is reused.

Do not rerun creation/consolidation scripts over this sealed evidence. Use a separate workspace copy/fresh sibling evidence and fresh env prefixes at the same relative depth, with the recorded baseline production hashes. Build_verify.py snapshots Git-visible files except its own evidence directory; prepare_runtime.py adapts copies only; run_installed.py uses installed modules and writes per-env results. Scripts derive workspace ROOT by directory depth. Normal retrieval initially failed sandbox DNS; approved normal-network provisioning succeeded without changing policy. The local wheelhouse allows subsequent offline installations. Pin versions/hashes from reports when retrieving dependencies again.

Core command forms (full argv/cwd/returncodes are in journals):

```powershell
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/build_verify.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/prepare_runtime.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/run_installed.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/throughput_diagnostic.py
C:\Python314\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/inventory.py
```

Individual runtime commands use the selected venv Scripts/python.exe -I installed_suite.py ENV GROUP, or the guarded runtime_fixture.py long/stress/bench. Installed-I tests never add workspace production src. Throughput_diagnostic.py intentionally adds source paths only for its separately labeled source comparison; those runs are not installed-import verification. Actual Clock is a contract-compliant deterministic test Clock; no extra FAR implementation dependency is hidden.

Consolidate.py and consolidation_addendum.py record only previously approved documentation supersessions; release_report.py creates reports/plan/integrity and seal.py fingerprints final evidence. Original design/audit/research documents are never rewritten to retrofit results. No public-release or all-platform/concurrent-runtime readiness is claimed.
