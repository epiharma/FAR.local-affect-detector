# Audio Pain Detector — Correctness Remediation, Revision 1

2026-12-09 · **CORRECTNESS REMEDIATION COMPLETE WITH EXPLICIT LIMITATIONS**

## Executive summary and verdicts

F01–F04 are fixed against the existing approved requirements. The original source matched the independent audit baseline, and its five failed audit assertions were reproduced before edits. All 14 primary independent checks now pass. The unmodified regression harness passes 60 checks: the original 42 plus 18 new permanent regressions. A final focused run of those 18 regressions also passes, including added reset-history and received-cursor boundary subcases.

| Area | Verdict |
|---|---|
| Confirmed F01–F04 remediation | **VERIFIED — all four fixed** |
| Functional correctness | **VERIFIED WITH EXPLICIT LIMITATIONS** for the exercised standalone scope; no new confirmed correctness defect remains open |
| Architecture compliance | **VERIFIED** for the remediated invariants and preserved streaming behavior; H01 documentary ambiguity remains outside scope |
| Real-time readiness | **FAILED** for the measured workloads; correctness success is not a throughput claim |
| Packaging readiness | **BLOCKED / NOT VERIFIED**; existing missing-tool and installed-artifact limitations remain |
| Integration readiness | **NOT VERIFIED**; integration was excluded and not attempted |

No optimization, model redesign, integration, dependency installation, commit or push occurred. No historical audit/design/benchmark artifact was overwritten.

## Baseline and reviewed authority

The new [baseline manifest](remediation-rev1/baseline.json) records initial Git status, staged state, HEADs, environment and SHA-256 hashes for **297 existing files**, including all historical audit evidence. All 255 files from the original audit baseline still matched before remediation; no intervening implementation differences were found. The standalone repository remains an unborn HEAD with an uncommitted implementation. Pre-existing changes in all repositories were preserved.

| Repository | Unchanged HEAD |
|---|---|
| FAR.local-affect-detector | Unborn |
| FAR.contracts | `a450a8f54d104b046177f3eb429e8edeb7e35911` |
| FAR.clock | `f87843acf00283df5fdf8c0e79523a43021d7a6d` |
| FAR.audio-salience-detector | `1d0c556777ada5bcebb6186e258160a921e26d06` |
| FAR.thalamus | `6e2c19b7547832170cfa1abe7535f7f6020fd79a` |
| FAR.core | `4fc2dfd3bdf0ff1091c314f4dca45ddf1ddea37f` |
| FAR.intellectual-artifacts | `9fd6347f5d20acef60e58dc60174d2a5359a2b18` |

Reviewed authority: the current remediation brief; the independent technical audit, profiling report, original implementation-verification report, isolated audit harness/results; the streaming-state design and implementation proposal including the final A/B/C/D1/D2/D3/E authorization updates; and applicable R3 LPB-34/35 and R4 LPB-47/48. Actual paths are recorded in [reviewed artifacts](remediation-rev1/reviewed-artifacts.json). Historical “proposed/blocked” passages were read with their subsequent authorization updates. Withdrawn dot-generated choices were not reinstated. H01 was neither silently resolved nor used to broaden this task.

Execution environment: Windows 11 build 26300, CPython 3.14.2, NumPy 2.4.6. Benchmark compute runs were serialized and uninstrumented, with separate warm-up. CPU power policy, temperature and background host work were not controlled; timing variability is retained.

## Defects, root causes and applied fixes

| Finding | Before | Remediation | Final verdict |
|---|---|---|---|
| **F01 — P1** | After valid [0,480), notifying [10000,10048) skipped [480,10000), advanced the cursor and preserved exposure across an unaccounted long hole | A notification beginning beyond an established affected channel's received-sample cursor is rejected with DetectorInputError before mutation. No future buffering or speculative classification was added | **FIXED**, independent reproduction now rejects; full-state atomicity and subsequent valid processing verified |
| **F02 — P1** | Refining [480,528) to [480,1200) after using valid [528,1008) was accepted if a different gap had made the lane unavailable | Remove current-availability exemptions from historical coverage extension and late unknown-upgrade checks. Once the cursor has advanced past stored coverage, unsupported new facts reject regardless of availability/reset/raw retention | **FIXED**, available/unavailable, other-gap, reset, trimming, alias and retired-epoch cases verified |
| **F03 — P2** | A state constructor accepted a VALID contributor from a foreign epoch, or evidence not represented in aggregate coverage | Validate every contributor span against the state registration and aggregate evidence. An exact span is sufficient; otherwise verify same-chunk/channel interval coverage, including merged, adjacent and overlapping ranges without holes | **FIXED**, foreign source/epoch/metadata, wrong channel, missing chunk/range/projection, complete/partial and valid merged cases verified |
| **F04 — P2** | Identical aggregate/contributor/positive occurrence spans could survive projection checks because projection sets erase duplication | Reject duplicates in LocalPainState, MechanismContribution, LocalPain and LocalBliss. Generic occurrence evidence uses an equality fallback when hashing is unsupported. Input is rejected, never silently deduplicated | **FIXED**, hashable audio and immutable unhashable generic evidence verified; legitimate overlap/sharing preserved |

### F01/F02 admission details

The guard uses each affected channel's **received-sample cursor**, not the aggregate's last completed DSP endpoint. Valid received tails may await their own evaluation; notifying exactly at that cursor remains allowed and finalizes only actual supported exposure fragments. A future report on one monitored channel rejects the whole operation before any other channel is modified.

A channel without an established source observation has no earlier admitted interval/exposure to skip. Existing first-observation behavior is preserved: source frame zero is not assumed to be the beginning of every stream. A first notification may establish that initial source boundary, just as a first audio chunk may start at a nonzero frame. Once established, the cursor restriction applies. Epoch changes retain their existing processing/binding rules; no new out-of-order domain was added.

F02 uses the existing lifetime gap ledger and cursors. Covered aliases remain idempotent. Current-gap coverage can refine safely while no samples beyond its end have been admitted; an unknown upgrade may reset that same gap once. If later progress makes a refinement unverifiable, it rejects conservatively. A newer open gap, zero exposure, a prior reset or trimmed raw history cannot disable this check. Already known retired-epoch aliases remain accepted; unsupported new historical facts remain rejected. No additional history or eviction policy was required.

The 150 ms boundary is unchanged: at 48 kHz, 7,200 missing frames freeze and 7,248 reset. Adjacent known gaps use their existing canonical combined duration, including exactly 150 ms followed by a further interval that makes the episode long.

### F03/F04 validation details

All contributor evidence must use the state's exact registration, which includes source/session/epoch, clock, rate and registered channel identities. Existing contributor channel attribution checks remain in force. Coverage from another chunk or channel cannot satisfy a dependency at matching numeric coordinates. The existing aggregate chunk-ID projection check remains required.

The interval walk is a constructor correctness check required by F03, not a range-based storage/extraction optimization. It does not change, merge, reorder, cache or retain the caller's evidence. It supports canonical merged evidence, separate adjacent/overlapping ranges and aggregate spans containing multiple registered channels. Missing coverage or a one-frame hole is rejected. Aggregate evidence may still include the triggering measurement beyond currently valid contributors, as required for late/expired-trigger snapshots.

Duplicate enforcement is per evidence collection, not across different contributors. Multiple paths may reference the same immutable span. Distinct or overlapping spans from one chunk remain valid. Generic occurrence evidence is not required to provide a hash or an audio-specific key. Its equality fallback preserves the existing generic modality interface. Positive-only LocalPain/LocalBliss intensity semantics and all public fields/signatures are unchanged.

## Exact source changes

| Production file | Current affected ranges |
|---|---|
| `src/far_local_affect_detector/detector.py` | `notify_discontinuity`, 518–587; new frontier guard and two historical checks around 547–557 |
| `src/far_local_affect_detector/contracts.py` | `_validate_state`, 78–148; `_evidence_is_covered`, 151–171 |
| sibling `FAR.contracts/src/far_contracts/sensory.py` | occurrence uniqueness call in `_validate`, 305; `_validate_unique_evidence`, 313–323 |

The exact before/after patch is [production-changes.patch](remediation-rev1/production-changes.patch). The retained pre-edit package snapshot is under `remediation-rev1/baseline-source/`. No other pre-existing file changed. The profile, schedules, DSP helpers, exposure formula, `_spans`, `_union`, `_drain`, buffer representation, resource limits, package configuration and dependency declarations are unchanged. Public validation is exercised for every newly generated record; no trusted-constructor bypass was introduced.

## Permanent regression tests

Added `tests/test_correctness_remediation.py`: **18 test methods with additional subcases**.

| Area | Coverage |
|---|---|
| F01 | Exact future-notification reproduction; preserve all state; valid processing after rejection; correct inferred long-hole reset; current cursor versus completed DSP frontier; future unknown anchor; short/equality/long/adjacent gaps; channel subsets/different frontiers; initial observation and epoch transitions |
| F02 | Exact contradiction both available and unavailable; different open gap; raw trimming; prior long-gap reset and zero exposure; safe current-gap extension/unknown upgrade; repeated/conflicting IDs; covered historical aliases; retired epochs; channel independence; valid resume |
| F03 | Foreign epoch/source/session/rate; channel attribution; missing chunk, wrong projection and partial coverage; valid canonical/adjacent/overlapping intervals; invalid hole; multiple contributors sharing data; multi-channel aggregate coverage; complete/incomplete zero/positive states; immutable originals |
| F04 | Duplicate state, contributor, Pain and Bliss spans; distinct same-chunk and overlapping intervals; generic frozen evidence whose hash raises TypeError; equal duplicate generic values rejected without altering valid inputs |
| Lifecycle/resource | Postmutation DSP fault remains fail-stop; earlier output unchanged; repeated cleanup; bounded notification capacity and retained-ID idempotence |

Rejected input atomicity is checked by serializing the complete detector instance state before/after. This includes registration, received cursors and context frontier, buffers, schedules, current contributions, exposure and lineage, notification/key ledgers, counters, Clock read count and lifecycle. No field mutation or Clock read is allowed on these rejected reports.

## Verification results

| Check | Before | After |
|---|---|---|
| Original regression cases | 42/42 pass | All same 42 case IDs still pass within the unmodified harness |
| New permanent cases | Absent | 18/18 pass; unmodified harness total **60/60** |
| Independent primary audit | 9 pass, 5 failed assertions representing F01–F04 | **14/14 pass**, original expected-behavior assertions unchanged |
| Final targeted rerun | — | **18/18 pass**, including additional reset/cursor subcases |
| Numerical equivalence | Captured pre-edit package source | **10/10 fixtures exactly equivalent** in compared semantic fields |
| 40 s analytic exposure/decay | Historical audit matches | **PASS**, independently derived onset/count and full final provenance |

Historical audit files were not invoked with their original output directory. Their correctness function was loaded in a fresh process and redirected to `remediation-rev1/before-independent/` or `independent-after/`; the function and assertions were not edited. Baseline failures and fixed results are separate artifacts. Logs, exact subprocess arguments and summary checks are stored with the evidence.

### Numerical equivalence

The pre-edit source snapshot is loaded in a separate Python process, avoiding accidental reuse of corrected modules. Ten fixtures compare **3,573 states**: silence, high level, moderate stimulation, stereo mixed audio, stereo NaN/Inf runs, 44.1 kHz fractional timing, a short transient, valid gaps, source coordinates at 2^80, and an epoch change. Partitions include 37, 441, 480 and whole-4,800-frame blocks, with planar/interleaved layouts.

SHA-256 digests of canonical semantic records match exactly before/after: sequence and evaluation order, source context/endpoints, completeness/intensity bounds, every mechanism's status/value/support endpoint, chunk projection and exact evidence coordinates/channel attribution. Generated state UUIDs and actual Clock values are excluded from equality. Separate assertions check the timestamp/detection relationships, monotonic evaluation chronology, unmapped capture status and unchanged historical records. There is no floating tolerance used to hide a valid-input numerical change.

These are representative finite fixtures, not a proof over every configurable profile. Existing partition/cadence, common-band all-rate, per-feature and independent scalar tests also continue to pass.

### Long exposure

The existing fixture was rerun: 30 s at -27 dBFS RMS, 1 kHz with the approved flat frequency override, then 10 s valid silence, using 250 ms input chunks. An observer checks the final returned state without changing the detector or benchmark source.

- Independently derive `S=(18/35)^1.1`, `E(t)=.1*35*S*(1-exp(-t/35))`, and subsequent silence decay.
- Solve E=.75, then select the first own 4 ms boundary strictly above onset: **990,144 frames = 20.628 s**.
- Enumerate literal approved per-mechanism schedules: **125,320 states**, unchanged.
- Maximum analytic absolute error: **1.2468961418932167e-9**, below the established 1.3e-9 bound.
- All **160 input chunk IDs** remain represented in the final evidence; every final span is contained in its original chunk's frame interval and uses the current registration. Peak exposure spans/chunk records are both 160.
- Published evidence-reference cardinality is **15,175,918**. This is a tuple-length sum across states/contributors, not a measured traversal/allocation count.

This verifies the exact finite-session fixture and provenance retention. It does not establish indefinite-history success or complete the five-second one-frame performance stress workload.

## Failure atomicity and resource implications

Both gap guards execute before notification admission, fragment evaluation, recovery or cursor changes. Historical safety uses already bounded retained metadata; there is no new history store, relaxed cap, unsafe eviction or provenance truncation. Postmutation failures retain the existing FAILED/no-partial-batch behavior. Earlier immutable outputs remain valid; existing cleanup-failure/retry tests still pass.

Constructor validation now does more work and creates temporary uniqueness/coverage collections bounded by the supplied evidence size. These do not become detector-retained history or alter published evidence. Hashable audio evidence uses its existing hash/equality semantics; unhashable generic evidence requires pairwise equality checks, potentially quadratic for that generic case. No performance guarantee is inferred from this fallback. The existing logical resource charges and limits are unchanged; as before, they are admission accounting, not an OS memory reservation or an exhaustive allocator bound. Low-cap/failure tests and the approved 40-second finite session succeed with the expected outcomes.

## Correctness-verified performance baseline

Representative uninstrumented runs use the original benchmark, real AgentClock/ManualTimeSource, one second of silence and 10 ms chunks. Three runs per channel configuration follow a separate warm-up. No tracing/profiling/optimization is enabled. RTF = audio duration / wall time.

| Channels | Wall min / median / max, s | Median run p50 / p95 / p99 process latency, ms | Median RTF |
|---|---|---|---:|
| 1 | 2.777 / 2.790 / 2.818 | 27.58 / 35.09 / 36.63 | .3585 |
| 4 | 21.100 / 21.266 / 21.929 | 216.93 / 249.26 / 261.40 | .0470 |

Output counts remain 3,120 mono / 12,480 four-channel, and published evidence-reference cardinalities remain 82,285 / 1,283,746. New validation was not weakened to offset its cost. These measurements do not meet real-time throughput. Historical measurements have uncontrolled environment/harness differences; no speedup or precise causal regression percentage is claimed. The 40-second verification took about 133 s in its observed run, including the final-state observer; it is not substituted for the uninstrumented baseline above.

## Repository integrity and remaining limits

The final integrity manifest verifies the **three authorized production modifications** and preservation of the other **294 baseline files**, unchanged HEADs/staging, and absence of unexpected new paths. Original tests, all historical audit/benchmark evidence, FAR.intellectual-artifacts, Core, Thalamus, Clock and Audio Salience remain unchanged. No Memory or sensor integration was accessed or implemented. New files are limited to the permanent test, this report and isolated remediation evidence.

Remaining limitations are separate from the fixed defects: F05 real-time performance, packaging/build and supported-version validation, integration, the full five-second one-frame positive-history stress fixture, physical calibration and indefinite exact history remain unverified/unready or explicitly outside scope. H01 profile-admission ambiguity is unchanged and outside this remediation. No new confirmed correctness defect was found in the executed checks; no claim is made of exhaustive correctness for all future inputs.

The task ends here. Any subsequent performance optimization requires explicit authorization.
