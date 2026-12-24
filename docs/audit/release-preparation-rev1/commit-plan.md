# Proposed commit plan — review only

No git add, commit, push, tag or publication has been performed. Existing HEADs/staging remain unchanged. The verified FAR.contracts foundation is still dirty from preceding authorized work; review it before committing. The detector refactor/design/case study are already committed in their current HEADs and are not replayed. Keep generated binaries and environments local.

## 1. FAR.contracts

Suggested message: `feat(contracts): add sensory envelopes and scalar affect states`

Dependencies: Existing contracts HEAD a450a8f54d104b046177f3eb429e8edeb7e35911.

Breaking/API scope: Retires experimental LocalPain/LocalBliss occurrence interfaces in favor of scalar states; incorporates pre-existing sensory foundation, not changes authored by packaging task.

All5paths were dirty/untracked before this task; exact inclusion is proposed for owner review, not assumed newly authored or staged.

Exact intended paths:

- README.md
- src/far_contracts/__init__.py
- src/far_contracts/detector.py
- src/far_contracts/sensory.py
- tests/test_sensory.py

Evidence: 24installed contract tests, 23detector/20audit probes, verified contracts wheel/sdist.

## 2. FAR.intellectual-artifacts

Suggested message: `docs(architecture): consolidate approved scalar local affect boundary`

Dependencies: Existing approved simplification design already in HEAD 3854e9d1a93f4ff1874a026402f074f3da5dab88; Contract semantics in proposed commit1.

Breaking/API scope: Documentation reflects already approved local interface retirement; no new cognitive decision.



Exact intended paths:

- FAR-architecture-and-design-specification.md
- FAR-local-affect-architecture-consolidation-rev1.md

Evidence: documentation-changes/conflicts JSON, unchanged historical/case-study hashes.

## 3. FAR.local-affect-detector

Suggested message: `test(release): verify isolated wheel and sdist installations`

Dependencies: Proposed FAR.contracts commit1; Architecture clarification commit2; Simplified detector already committed at 0e6a84fc35258707050dd75b83f84b9fb537b0c8.

Breaking/API scope: No new runtime API or algorithm change; evidence applies to existing simplified code.

Exact text-only paths listed. No generated binary distributions are proposed or staged.

Exact intended paths:

- docs/audit/audio-pain-detector-packaging-and-release-preparation-rev1.md
- docs/audit/release-preparation-rev1/.gitignore
- docs/audit/release-preparation-rev1/README.md
- docs/audit/release-preparation-rev1/approved-network-commands.json
- docs/audit/release-preparation-rev1/architecture-before.md
- docs/audit/release-preparation-rev1/artifact-hashes.json
- docs/audit/release-preparation-rev1/artifact-verification.json
- docs/audit/release-preparation-rev1/baseline.json
- docs/audit/release-preparation-rev1/baseline.py
- docs/audit/release-preparation-rev1/bootstrap-commands.json
- docs/audit/release-preparation-rev1/bootstrap.py
- docs/audit/release-preparation-rev1/build-FAR.contracts.log
- docs/audit/release-preparation-rev1/build-FAR.local-affect-detector.log
- docs/audit/release-preparation-rev1/build-commands.json
- docs/audit/release-preparation-rev1/build-freeze.log
- docs/audit/release-preparation-rev1/build-install-report-approved-network.json
- docs/audit/release-preparation-rev1/build-results.json
- docs/audit/release-preparation-rev1/build_verify.py
- docs/audit/release-preparation-rev1/commit-plan.json
- docs/audit/release-preparation-rev1/commit-plan.md
- docs/audit/release-preparation-rev1/consolidate.py
- docs/audit/release-preparation-rev1/consolidation_addendum.py
- docs/audit/release-preparation-rev1/create-build-env.log
- docs/audit/release-preparation-rev1/create-installed.log
- docs/audit/release-preparation-rev1/create-sdist-build.log
- docs/audit/release-preparation-rev1/create-sdist-installed.log
- docs/audit/release-preparation-rev1/dependency-plan.md
- docs/audit/release-preparation-rev1/diagnostic-commands.json
- docs/audit/release-preparation-rev1/diagnostic-installed-0.json
- docs/audit/release-preparation-rev1/diagnostic-installed-0.log
- docs/audit/release-preparation-rev1/diagnostic-installed-1.json
- docs/audit/release-preparation-rev1/diagnostic-installed-1.log
- docs/audit/release-preparation-rev1/diagnostic-installed-2.json
- docs/audit/release-preparation-rev1/diagnostic-installed-2.log
- docs/audit/release-preparation-rev1/diagnostic-source-0.json
- docs/audit/release-preparation-rev1/diagnostic-source-0.log
- docs/audit/release-preparation-rev1/diagnostic-source-1.json
- docs/audit/release-preparation-rev1/diagnostic-source-1.log
- docs/audit/release-preparation-rev1/diagnostic-source-2.json
- docs/audit/release-preparation-rev1/diagnostic-source-2.log
- docs/audit/release-preparation-rev1/distribution-inspection.json
- docs/audit/release-preparation-rev1/documentation-changes.json
- docs/audit/release-preparation-rev1/documentation-conflicts.json
- docs/audit/release-preparation-rev1/environment-inventory.json
- docs/audit/release-preparation-rev1/evidence-manifest.json
- docs/audit/release-preparation-rev1/final-fingerprints.json
- docs/audit/release-preparation-rev1/harness-adaptations.json
- docs/audit/release-preparation-rev1/historical-manifest-verification.json
- docs/audit/release-preparation-rev1/initial-source-verification.json
- docs/audit/release-preparation-rev1/install-build-tools.log
- docs/audit/release-preparation-rev1/install-installed-dependencies.log
- docs/audit/release-preparation-rev1/install-sdist-build-dependencies.log
- docs/audit/release-preparation-rev1/install-sdist-installed-dependencies.log
- docs/audit/release-preparation-rev1/installed-commands.json
- docs/audit/release-preparation-rev1/installed-contracts-report.json
- docs/audit/release-preparation-rev1/installed-contracts.log
- docs/audit/release-preparation-rev1/installed-dependency-report.json
- docs/audit/release-preparation-rev1/installed-detector-report.json
- docs/audit/release-preparation-rev1/installed-detector.log
- docs/audit/release-preparation-rev1/installed-freeze.log
- docs/audit/release-preparation-rev1/installed-independent.log
- docs/audit/release-preparation-rev1/installed-long.log
- docs/audit/release-preparation-rev1/installed-pip-check.log
- docs/audit/release-preparation-rev1/installed-production-hashes.json
- docs/audit/release-preparation-rev1/installed-public-smoke.log
- docs/audit/release-preparation-rev1/installed-results.json
- docs/audit/release-preparation-rev1/installed-stress.log
- docs/audit/release-preparation-rev1/installed-throughput-1.log
- docs/audit/release-preparation-rev1/installed-throughput-2.log
- docs/audit/release-preparation-rev1/installed-throughput-4.log
- docs/audit/release-preparation-rev1/installed_suite.py
- docs/audit/release-preparation-rev1/integrity-verification.json
- docs/audit/release-preparation-rev1/inventory.py
- docs/audit/release-preparation-rev1/normalize_test_counts.py
- docs/audit/release-preparation-rev1/prepare_runtime.py
- docs/audit/release-preparation-rev1/public_smoke.py
- docs/audit/release-preparation-rev1/python-support.json
- docs/audit/release-preparation-rev1/rebuild-far_contracts-0.1.0.dev0.tar.gz.log
- docs/audit/release-preparation-rev1/rebuild-far_local_affect_detector-0.1.0.dev0.tar.gz.log
- docs/audit/release-preparation-rev1/rebuilt-inspection.json
- docs/audit/release-preparation-rev1/release_report.py
- docs/audit/release-preparation-rev1/research-case-study-verification.json
- docs/audit/release-preparation-rev1/run_installed.py
- docs/audit/release-preparation-rev1/runtime-results/installed/contracts.json
- docs/audit/release-preparation-rev1/runtime-results/installed/contracts.xml
- docs/audit/release-preparation-rev1/runtime-results/installed/detector.json
- docs/audit/release-preparation-rev1/runtime-results/installed/detector.xml
- docs/audit/release-preparation-rev1/runtime-results/installed/independent.json
- docs/audit/release-preparation-rev1/runtime-results/installed/independent.xml
- docs/audit/release-preparation-rev1/runtime-results/installed/long-exposure.json
- docs/audit/release-preparation-rev1/runtime-results/installed/public-smoke.json
- docs/audit/release-preparation-rev1/runtime-results/installed/stress-plan.json
- docs/audit/release-preparation-rev1/runtime-results/installed/stress.json
- docs/audit/release-preparation-rev1/runtime-results/installed/throughput-1.json
- docs/audit/release-preparation-rev1/runtime-results/installed/throughput-2.json
- docs/audit/release-preparation-rev1/runtime-results/installed/throughput-4.json
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/contracts.json
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/contracts.xml
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/detector.json
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/detector.xml
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/independent.json
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/independent.xml
- docs/audit/release-preparation-rev1/runtime-results/sdist-installed/public-smoke.json
- docs/audit/release-preparation-rev1/runtime-tests/examples/reference_detector.py
- docs/audit/release-preparation-rev1/runtime-tests/runtime_fixture.py
- docs/audit/release-preparation-rev1/runtime-tests/test_clock.py
- docs/audit/release-preparation-rev1/runtime-tests/test_independent.py
- docs/audit/release-preparation-rev1/runtime-tests/test_sensitivity.py
- docs/audit/release-preparation-rev1/runtime-tests/test_sensory.py
- docs/audit/release-preparation-rev1/runtime-tests/test_simplified.py
- docs/audit/release-preparation-rev1/sdist-build-dependency-report.json
- docs/audit/release-preparation-rev1/sdist-build-freeze.log
- docs/audit/release-preparation-rev1/sdist-install-far_contracts-0.1.0.dev0-py3-none-any.whl.log
- docs/audit/release-preparation-rev1/sdist-install-far_local_affect_detector-0.1.0.dev0-py3-none-any.whl.log
- docs/audit/release-preparation-rev1/sdist-installed-contracts.log
- docs/audit/release-preparation-rev1/sdist-installed-dependency-report.json
- docs/audit/release-preparation-rev1/sdist-installed-detector.log
- docs/audit/release-preparation-rev1/sdist-installed-freeze.log
- docs/audit/release-preparation-rev1/sdist-installed-independent.log
- docs/audit/release-preparation-rev1/sdist-installed-public-smoke.log
- docs/audit/release-preparation-rev1/sdist-pip-check.log
- docs/audit/release-preparation-rev1/sdist-reproducibility.json
- docs/audit/release-preparation-rev1/seal.py
- docs/audit/release-preparation-rev1/source-review.json
- docs/audit/release-preparation-rev1/throughput-summary.json
- docs/audit/release-preparation-rev1/throughput_diagnostic.py
- docs/audit/release-preparation-rev1/verification-notes.json

Evidence: 2wheel+2sdist builds, 2sdist rebuilt wheels, installed24/23/20 suites in2envs, full40s and240000frame fixtures, fresh integrity baseline.

