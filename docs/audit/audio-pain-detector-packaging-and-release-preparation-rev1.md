# Audio Pain Detector packaging and release preparation — revision 1

Date: 2026-12-09. Overall verdict: **RELEASE PREPARATION COMPLETE WITH EXPLICIT LIMITATIONS.** Both packages build/install, installed tests and mandatory numerical/stress fixtures pass, sdists independently rebuild equivalent production content, approved Local Affect documentation is consolidated, and a review-only commit plan is supplied. No production algorithm/configuration/dependency/version changes, staging, commit, tag, publication or push occurred.

## Initial blocker, isolation and resolution

Both projects already declared setuptools.build_meta and setuptools>=77 correctly. Host CPython 3.14.2 lacked setuptools/build/wheel/pytest; the backend was absent, not a package source defect. Existing versions/names/Python>=3.11 and detector dependencies far-contracts==0.1.0.dev0/numpy>=1.26 remain unchanged. No new packaging framework or source correction was necessary.

The first normal sandboxed pip retrieval failed DNS resolution(getaddrinfo11001). An approved normal-network retry succeeded using cached dependency wheels. No application-control, network/security policy or OS setting was bypassed/changed. Dependencies were installed only in four new dedicated venvs under `C:/Users/xarma/Projects/FAR/.verification-envs/release-preparation-rev1`: build, installed, sdist-build, sdist-installed. All disable system-site-packages and user-site access. System Python retains its original NumPy 2.4.6 and still has no setuptools/build/wheel/pytest; existing development environments are untouched. Installation reports, exact commands, pyvenv.cfg, package inventories and normal dependency sources are retained. The dependency-resolution plan was written before installation.

Build dependencies are separate from runtime/test dependencies. Both runtime envs install NumPy 2.4.6, pytest 9.2.0 and required test transitives from the local wheelhouse. No Ruff/MyPy or unrelated development tooling is installed. FAR.contracts is installed by exact locally verified wheel path, then the detector wheel with --no-deps; no public-index FAR name is queried. pip check passes. Test-only deterministic Clock injection requires no FAR.clock/Core/Thalamus/Memory installation. Actual commands used no editable install.

| Build environment | Distribution | Exact version |
| --- | --- | --- |
| build | build | 1.6.1 |
| build | colorama | 0.4.6 |
| build | packaging | 26.4 |
| build | pip | 25.3 |
| build | pyproject_hooks | 1.3.3 |
| build | setuptools | 84.2.1 |
| build | wheel | 0.48.0 |
| sdist-build | build | 1.6.1 |
| sdist-build | colorama | 0.4.6 |
| sdist-build | packaging | 26.4 |
| sdist-build | pip | 25.3 |
| sdist-build | pyproject_hooks | 1.3.3 |
| sdist-build | setuptools | 84.2.1 |
| sdist-build | wheel | 0.48.0 |

## Builds and artifact inspection

Both wheel and sdist builds run from isolated snapshots of actual Git-visible project files, including historical directories so distribution inclusion is assessed against the real project layout. The release evidence directory and Git/ignored caches are excluded from snapshots. No original project build tree/metadata is modified. Build logs are in build-commands.json and named log files; artifact hashes/member listings/metadata are in distribution-inspection.json.

| Artifact | Distribution | Version | Requires-Python | Files | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| far_contracts-0.1.0.dev0-py3-none-any.whl | far-contracts | 0.1.0.dev0 | >=3.11 | 11 | 01bcef2fefd4d65c77cc0eedd2a4b85e68427a590afec2cde5fcf927de39ee84 |
| far_contracts-0.1.0.dev0.tar.gz | far-contracts | 0.1.0.dev0 | >=3.11 | 22 | b720ad80d2387e395f3d0535adeb9ddf22f323cdbe5d53595bfbdd2db1cf7e5d |
| far_local_affect_detector-0.1.0.dev0-py3-none-any.whl | far-local-affect-detector | 0.1.0.dev0 | >=3.11 | 10 | dbcbe64f2d8e5e798962852b7f69f0c7bc6f406c63187d76ef3cb2a9322fb172 |
| far_local_affect_detector-0.1.0.dev0.tar.gz | far-local-affect-detector | 0.1.0.dev0 | >=3.11 | 16 | fdc0a11a57aca5d7dc06f4fd8f0361bf784f94ad367ea00f6dbea788340023ac |

Wheel production payloads include the expected package modules and py.typed. FAR.contracts has no mandatory runtime dependency; build/pytest/Ruff/MyPy entries are optional dev extras. The detector requires exactly the existing private contracts version and NumPy range, with no excluded FAR runtime dependencies. Inspection found no included historical audits/research, credentials/private-key markers, local configuration, compiled caches or machine-specific paths. Standard sdist egg-info/dist-info/license/README/configuration and applicable current test files are distinguished from unintended development evidence. No generated distribution is staged or proposed for source control; the evidence directory ignores dist/rebuilt/wheelhouse and copied build trees.

## Installed imports and regression inventory

All verification uses Python -I from clean venvs and non-source working directories. Production import guards require far_contracts/far_local_affect_detector/NumPy under that venv prefix and reject checkout src paths. Tests are copied unchanged; the reference sensitivity example is a separately copied test-only helper, not a production dependency. The prior fixture/audit copies remove only checkout sys.path insertions and add installed-path guards. Original historical harnesses/evidence are immutable; adaptation diffs are retained.

| Wheel environment | Suite | Tests | Failures | Errors |
| --- | --- | --- | --- | --- |
| installed | contracts | 24 | 0 | 0 |
| installed | detector | 23 | 0 | 0 |
| installed | independent | 20 | 0 | 0 |
| sdist-installed | contracts | 24 | 0 | 0 |
| sdist-installed | detector | 23 | 0 | 0 |
| sdist-installed | independent | 20 | 0 | 0 |

The current detector inventory is23 top-level tests, matching the prior suite. Pytest 9.2 additionally reports15 passing unittest subtests: the raw XML tests attribute is 38, while23 testcase nodes and terminal output establish23 top-level tests. The 23 include current detector regressions plus shared sensory/time checks; the complete 24-contract suite additionally exercises parametrized sensitivity tests. These overlap and are not summed as unique coverage. All 20 reviewer-authored runtime audit probes execute against each installed artifact set. This task executes those probes; it does not claim a new independent reviewer context. Earlier static source-inspection probes remain separately classified historical/static evidence. No static source read is disguised as an installed-runtime test.

Installed module paths, sys.path, cwd, versions, JUnit counts and module hashes are retained for each suite. All 12 production payload files(10 Python modules+2 py.typed markers) in each installed env match the simplification fingerprints. The older fingerprint index also contains 5 generated source egg-info files; those are not installed production modules and become regenerated dist-info metadata. They remain unchanged in the original checkout; rebuilt metadata is checked separately.

## Installed public API and full numerical fixtures

The public-only smoke passes constructor/Clock/start/initial binding, zero/positive/lagged-None states, mandatory timestamps, immutable typed batch shape, known gaps, unknown reset/resume, explicit previous/next acquisition transition, preserved logical identity/Clock and close. No production private state is needed by that smoke. Runtime regression/audit probes cover strict fields/retired exports/LPB40/validity/cadence/per-channel ordering/historical rejection/reset/lifecycle/failure/resources.

| Installed fixture | Frames | Evaluations | Wall / CPU seconds | Result |
| --- | --- | --- | --- | --- |
| 40s exposure/decay | 1920000 | 125320 | 19.996457 / 19.546875 | PASS; onset990144 (20.628s), max error1.24689614189e-09 |
| 5s one-frame stress | 240000 | 15653 | 97.129382 / 95.828125 | PASS; full fixture within 240 s budget |

The 40 s input remains30sRMS-27dBFS1kHz with approved flat frequency override plus10s valid silence,250ms partitions. Exposure onset is distinguished from aggregate positives. The analytic expectation and threshold/onset derivation are unchanged; error is below1.3e-9. Stress submits every 240,000 frame individually with1s zero,1s correctly RMS-normalized weak1kHz,1s constant0.8,1s weak sinusoid,1s zero. The 240 s budget is declared before the run; unrelated resource defaults are unchanged. Output/checkpoint/CPU/wall/latency/retained-state evidence is complete. Successful completion is not acquisition-rate readiness. Fixtures use a contract-compliant deterministic Clock, with production import/source hashes recorded from installed files.

## Sdist independent buildability

Each generated sdist is inspected and extracted safely in a separate clean build environment with only recorded build tools. Both rebuild wheels successfully without the original source checkout or private runtime dependencies in the build env. Rebuilt wheels install into a second clean runtime env, where the complete24/23/20 suites and public API smoke pass. Production payload bytes, METADATA contents, names/versions/Requires-Python/dependencies and exports match the original wheel builds. Zip archive hashes differ; deterministic archive bytes are not an approved requirement. Full numerical/stress fixtures run once against original installed wheels; the rebuilt artifacts have identical production bytes and repeat runtime regressions, rather than a falsely claimed second fullstress execution. See sdist-reproducibility.json.

## Installed throughput smoke and investigation

This task makes no new historical speedup claim. The earlier controlled paired results0.197555/0.348261/0.889965s and2.60×/3.65×/3.93× remain applicable historical evidence for unchanged production. The new one-shot installed smoke uses1second48kHz silence in10mschunks, consistent warm-up and deterministic Clock; its results are separate:

| Channels | Wall s | CPU s | RTF | p50/p95/p99/max ms |
| --- | --- | --- | --- | --- |
| 1 | 0.519221 | 0.500000 | 1.926 | 5.207/6.602/7.306/8.338 |
| 2 | 1.077909 | 1.046875 | 0.928 | 10.361/13.556/14.136/14.489 |
| 4 | 2.287140 | 2.265625 | 0.437 | 23.284/28.279/30.048/31.414 |

The initial smoke is substantially slower than the historical cohort. Investigation compared current checkout versus installed modules in the same isolated interpreter/NumPy environment,3 alternating fresh-process repeats of identical four-channel input:

| Diagnostic | n | Median wall s | Median CPU s | Wall min–max |
| --- | --- | --- | --- | --- |
| source | 3 | 0.747304 | 0.703125 | 0.729178–0.897363 |
| installed | 3 | 0.728893 | 0.718750 | 0.699731–0.862640 |

No material packaging-specific difference is demonstrated by the same-env diagnostic; production hashes and dependency versions agree. The cause of the slower initial cohort remains unresolved. It is not assigned to a thermal/power/background cause without measurements. No algorithm, scheduling, profile, resource, power or priority change was made. These diagnostic cohorts are not combined into a speedup or unrestricted real-time claim.

Known limitations remain: historical four-channel average target was met with modest headroom; p99 may exceed10ms, one-frame processing is slower than acquisition, synchronous batch return delays visibility, full concurrent FAR runtime readiness is unverified and physical acquisition remains excluded. The initial installed smoke also illustrates that throughput is not stable across all observations.

## Architecture consolidation and research preservation

The [consolidation report](../../../FAR.intellectual-artifacts/FAR-local-affect-architecture-consolidation-rev1.md) records exact approved changes and remaining questions. Active specification revision3 reflects separate shared five-field scalar contracts, None/zero/available subset, actual determination time, bounded computational state, forward-only active gaps, explicit epoch authority, shared batch and independent raw streams. Older source revisions/audits remain unchanged; affected source IDs are scoped rather than wholesale retired. Audio Salience and Clock/raw evidence rules are not confused with Pain's simplified boundary. No Thalamus/Core/Memory integration or Bliss algorithm is claimed.

Memory Pain/Bliss semantics remain unchanged. Stream-to-Memory selection/ownership/evidence encoding, experience formation/Manager placement, native Salience Agent-time integration, transport/wire/reliability and unrelated global review questions remain OPEN. No automatic mapping or new cognitive decision is invented. The optional case study exists in the requested location, is byte-identical and has valid file references; its old packaging limitation remains a historical observation rather than active authority or new reproduction.

## Exact change scope and version-control plan

No production Python, package metadata/dependency declaration, package version, current regression source or historical audit/research file is changed. Only the active architecture specification is modified, and new release evidence/reports plus the consolidation report are added. Four dedicated envs are created outside source repositories. The initial contracts working tree already had5uncommitted prerequisite files; these are preserved and identified separately for owner review. The detector simplification and design/case study are already in the current repository HEADs; no attempt is made to recommit them as new work.

[Proposed commit plan](release-preparation-rev1/commit-plan.md) and commit-plan.json provide repository-specific messages, exact intended paths, dependencies/breaking interfaces and evidence. Suggested order is contracts prerequisites → scoped architecture consolidation → detector release verification evidence. No staging, commit, tag, package publication or push occurs. Binary distributions/dependency wheels/envs/copied build trees are kept locally and explicitly excluded from the plan.

## Separate readiness verdicts

| Area | Verdict |
| --- | --- |
| Architecture compliance | Approved D01–D15 retained; no redesign |
| Source implementation | VERIFIED UNCHANGED against simplification fingerprints |
| Packaging | PASS wheel+sdist builds/installations and independent sdist rebuild on tested platform |
| Installed runtime correctness | PASS24contracts/23current/20audit probes in each clean runtime env; public smokes |
| Numerical correctness | PASS full installed40s analytic fixture and full5s stress |
| Resource boundedness | Existing structural proof applies to identical code; installed resource tests/stress retention pass; not an OS reservation |
| Standalone real-time readiness | QUALIFIED: historical representative target met; new smoke variable, tail/headroom/one-frame/concurrent-runtime limits remain |
| Architecture documentation consistency | Scoped local contradictions resolved; historical revisions and unresolved Memory/global/interface questions explicit |
| Version-control finalization | Review-only exact plan ready; prerequisite dirty contracts require owner review; no stage/commit |
| Downstream integration | NOT IMPLEMENTED / OUT OF SCOPE; state-to-Memory remains OPEN |

Packaging is verified on CPython 3.14.2/Windows x64 with NumPy 2.4.6. Source syntax remains compatible with declared Python>=3.11; other supported interpreter/platform combinations are not executed here. No unrestricted production/public-release readiness is claimed.

## Integrity and artifacts

Fresh baseline covers1,528 pre-existing files across 10 repos, exact HEADs/staging/status, environment, metadata and source fingerprints. Integrity verifies all pre-existing files unchanged except the explicitly authorized active architecture document. Excluded repositories, original simplification evidence, case study, historical design/audit/research and existing user changes are preserved. HEADs/staging remain unchanged. Host build/test packages remain absent and original host NumPy remains2.4.6. All installations target newly created isolated envs; no existing development environment or OS/security/power setting is modified.

See [evidence README](release-preparation-rev1/README.md), [artifact inspection](release-preparation-rev1/distribution-inspection.json), [installed paths/hashes](release-preparation-rev1/installed-production-hashes.json), [integrity](release-preparation-rev1/integrity-verification.json) and the final evidence manifest. This task ends with owner review materials; no Bliss design or downstream work is started.
