# Audio Pain Detector — Independent Technical Audit, Revision 1

2026-12-09. Read-only audit of the actual working tree, including its uncommitted implementation. No production, existing test, configuration or design file was changed.

## Executive summary and separate verdicts

| Area | Verdict | Basis |
|---|---|---|
| Functional correctness | **FAILED** | Two reproducible discontinuity defects; public provenance constructors accept invalid records. Passing ordinary-input DSP checks does not cover these cases. |
| Architecture compliance | **FAILED for identified requirements; otherwise partially verified** | D2/LPB-34 contradiction rejection, LPB-47 recovery and provenance invariants have counterexamples. State cadence, independent schedules, temporal distinction and subsystem isolation pass the exercised checks. |
| Real-time readiness | **FAILED** | Four-channel average throughput falls below arrival rate in both harnesses. Mono results vary substantially; tail latency and history growth prevent a stable readiness claim. |
| Packaging readiness | **BLOCKED / NOT VERIFIED** | Source import and metadata inspection pass; setuptools, build and pytest are absent, and far-contracts is not installed as a distribution. No wheel/sdist or installed-environment test was possible under the no-install instruction. |
| Integration readiness | **NOT VERIFIED** | Core/Thalamus/Memory integration is expressly excluded. No downstream or whole-runtime latency was measured. |

The original **42 tests pass**. Fourteen additional audit checks finish with **nine passing and five failed assertions**, representing four correctness findings (two duplicate-span assertions share one finding). A private aggregation unit initially omitted registration binding; that audit fixture was corrected without weakening its assertions. Both initial results and the corrected rerun are retained. The corrected aggregation check passes; its initial setup error is not attributed to the product.

The independently reproduced no-gap 40-second exposure fixture passes twice: derived first positive frame 990,144, 125,320 snapshots and 15,175,918 published evidence references. Its maximum analytic error is 1.2468961418932167e-9. This establishes that fixture, not general discontinuity correctness or physiological validity.

## Baseline and authority

`baseline.json` records every initial staged/unstaged/untracked path, diff summary and SHA-256 for **255 files** across seven repositories. The standalone checkout has an unborn HEAD; all 16 pre-existing implementation files were untracked. An unborn HEAD is not an immutable committed implementation baseline.

| Repository | HEAD at audit start |
|---|---|
| FAR.local-affect-detector | Unborn; no commit |
| FAR.contracts | `a450a8f54d104b046177f3eb429e8edeb7e35911` |
| FAR.clock | `f87843acf00283df5fdf8c0e79523a43021d7a6d` |
| FAR.audio-salience-detector | `1d0c556777ada5bcebb6186e258160a921e26d06` |
| FAR.thalamus | `6e2c19b7547832170cfa1abe7535f7f6020fd79a` |
| FAR.core | `4fc2dfd3bdf0ff1091c314f4dca45ddf1ddea37f` |
| FAR.intellectual-artifacts | `9fd6347f5d20acef60e58dc60174d2a5359a2b18` |

Preserved changes include shared-contract additions and the modified export file, Core's three untracked runtime-composition documents, and the three untracked streaming-state design/review records. Final byte/hash and Git-state comparison is recorded in `integrity-verification.json`. Only new files beneath this audit directory are authorized additions.

Authority is the user's current audit brief, latest owner streaming-state decisions, and the subsequently approved A/B/C/D1/D2/D3/E proposal. The chat contains owner approvals and “yes, proceed”; the proposal's gate ledger and authorization update supply the per-gate scope mapping. These are distinguishable from the implementation report's assertions of success. This audit did not obtain a separately signed decision record or an external approval history. Historical “proposed”, “blocked” and “E open” passages are followed by explicit authorization updates; they are not silently treated as the current status. The withdrawn dot-generated algorithm, global grid/pool and adaptive emission are not normative.

Reviewed artifact locations are enumerated in `reviewed-artifacts.json`. In addition to this manifest, the current streaming-state design, compatibility assessment, implementation proposal and implementation-verification report were reviewed. Focused review covered normative clauses and relevant subsystem source boundaries; the older sensory audit's large historical API appendix was not independently revalidated in its entirety.

Source aliases below resolve as follows:

- **D**: `src/far_local_affect_detector/detector.py`.
- **L**: `src/far_local_affect_detector/contracts.py`.
- **P**: `src/far_local_affect_detector/profile.py`.
- **S**: `src/far_local_affect_detector/_spectral.py`.
- **C**: sibling `FAR.contracts/src/far_contracts/sensory.py`.
- **Proposal**: sibling intellectual-artifacts `FAR.core/docs/design/FAR-audio-pain-streaming-state-implementation-proposal-rev1.md`.
- **R1/R2/R3/R4**: DESIGN-26 local-pain-bliss R1, DESIGN-26 local-affect R2, DESIGN-27 R3, DESIGN-28 R4 respectively.

`source-index.json` supplies exact class/function line ranges. Test identifiers refer to existing tests under `tests/` or the explicit check names in `independent-tests.json`; none of the existing tests was edited.

## Requirement → implementation → evidence matrix

| Approved requirement / authority | Implementation and evidence | Observed verdict / limitation |
|---|---|---|
| A; streaming-state design; Proposal §2: every completed path/channel evaluation, zeros, repeats, no suppression/coalescing | D:247–300,347–357; `test_zero_and_repeated_states`; audit `independent_counts_all_rates_1_2_4_channels` | **COMPLIANT** in exercised runs. Exact independently enumerated counts, including same-endpoint ties. No event/filter predicates found. |
| B; superseding R1 LPB-05 and R4 LPB-46; distinguish state from positive occurrence | L:18–76; C:106–143,297–309; `test_occurrences_remain_strictly_positive` | **COMPLIANT** for the separate record families and zero/None rules. Positive-only occurrence emission is **NOT APPLICABLE** to this state stream. |
| C; R3 LPB-39/40: valid-subset complement, channel maximum, six contributors | D:247–345; `test_independent_schedule_features_and_aggregate`; audit `independent_complement_channelmax_and_unknown` | **COMPLIANT** for exercised numerical values, .2/.3→.44, independent .5 channel max, incomplete upper bound 1. Correlation is a model limitation accepted in C, not a coding error. |
| C; Proposal §4: independent readiness and next-boundary validity | D:302–357; `test_cadence_changes_are_independent`, `test_expired_lagged_channel_is_not_made_current` | **COMPLIANT** internally. No universal DSP hop or slow-path readiness barrier. Public visibility still waits for synchronous return. |
| C: no retrospective revision, no missing/unknown-as-zero | Frozen L records, D:308–345,395–424; partition/immutability audit and existing zero/partial tests | **COMPLIANT** on tested paths. Incomplete lower bound zero remains intensity None. No spontaneous timer output is promised. |
| B; LPB-14; Proposal:143–148: separate mechanism, assessment, positive detection, capture and delivery times | D:123–129,298–300,330–344; existing delayed-allocation test; audit instrumented clock and delivery probe | **COMPLIANT** for measured boundaries. Clock read precedes UUID/state construction; evidence union precedes assessment read. Detection is not early external delivery. |
| E: rational scheduling / large coordinates | D:266,302–306,354–355,434–440; existing large-coordinate test; fractional audit | **COMPLIANT** in exercised cases. Integer midpoint subtraction avoids large-coordinate float cancellation. Long-run drift proof follows the exact integer formula; exhaustive coordinate/rate combinations remain **UNVERIFIED**. |
| D3; LPB-10/15/37; Clock design: unmapped evidence must not fabricate capture bounds | D:177–178,299,343,527–528; C EvidenceInterval validator; existing mapped rejection test | **COMPLIANT** for initial UNSYNCHRONIZED scope. Mapped capture support is **EXPLICITLY DEFERRED**, not a failed feature. |
| D1; LPB-07/31/48: exact direct dependencies, trigger, zero-state evidence | D:221–245,277–279,330–344; multi-chunk containment test and long exposure replay | Detector output **COMPLIANT** in sampled runs; public record validation **NON-COMPLIANT** in F03/F04. No proof covering every admissible input. |
| D1: finite exact exposure history, no eviction/epsilon/cap reset | D:275–279,359–393; underflow/lineage-cap tests; 40 s replay | **COMPLIANT** in tested limits. Mathematical indefinite exact history is **NOT APPLICABLE** to the approved finite-session promise. Full one-frame stress is **UNVERIFIED**. |
| D2; LPB-09/18/32/47/48: certified anchors, aliases, reject contradictions before mutation | D:395–432,518–583; existing alias/unsafe-late tests; new gap reproductions | **NON-COMPLIANT**, F01/F02. Ordinary anchored repeats and tested historical aliases work; open-gap contradictions and forward coverage do not. |
| E; LPB-47: ≤150 ms freeze, long/unknown reset; no window crossing | D:395–424,442–491; equality/reason tests | **PARTIALLY COMPLIANT**. Ordinary short/equality/long/unknown/restart/reconfiguration cases pass; F01 leaves exposure across an unaccounted long hole. |
| LPB-16/17/19/33/34/35; Proposal §7: lifecycle, preflight, fail-stop, no partial failed batch | D:149–219,493–516,518–608; existing lifecycle/fault/cap/cleanup tests and audit fault injection | **PARTIALLY COMPLIANT**: normal cells and postmutation failures pass; contradiction admission F02 violates pre-mutation rejection. No public reset/retry worker. |
| LPB-01/11/12/21: independent raw-input DSP, no cognitive/Salience/Clock-runtime dependency | Imports, package metadata, isolated `-I` subprocess; inspected existing Clock/Audio/Thalamus/Core boundaries | Runtime boundary **COMPLIANT**. No workers, routing, Memory access or learned threshold updates found. Installation readiness is separate. |
| LPB-02/22/43; E: immutable typed intrinsic profile/configuration | P frozen classes and cross-field validation; literal fixture audit; existing malformed-profile tests | Numerical fixture **COMPLIANT**. Required explicit-profile/factory wording versus optional constructor defaults is a documented **UNVERIFIED** admission-policy discrepancy, H01. |
| LPB-04/08/38/41/42/44: digital units, five feature groups, six paths, approved power responses | P; D:247–296; direct DFT test, common-band all-rate tests and existing feature oracle | **COMPLIANT** for tested digital computation. Physical calibration and physiological validity are **EXPLICITLY DEFERRED**. |
| LPB-45; E: exact nonoverlapping exposure, actual durations, terminal/gap tails | D:271–279,354–355,434–440; fractional contiguous cover, underflow, tail and long analytic checks | No-gap/cell mechanics **COMPLIANT**. General recovery remains **PARTIALLY COMPLIANT** due F01/F02. |
| LPB-20: UUID identity and immutable historical records | D:59–109,333–345; frozen records, historical output/fault tests | **COMPLIANT** on tested construction and lifetime. Producer UUID/source honesty remains an input obligation. |
| LPB-23/24: synchronous operations return immutable batches | D:493–608; L:71–76; measured return boundary | **COMPLIANT** with approved batch API. Early caller visibility would require a new contract; it is not supplied by an internal timestamp. |
| LPB-25–27/29/30/36: shared envelope, immutable PCM and detector-private storage | C:18–109; D:165–207,442–513; existing/new layout and immutability tests | **COMPLIANT** in exercised layouts/subsets/invalid runs. Borrowed views point at immutable bytes; owned raw samples are lists. |
| LPB-28; LPB-49 exclusion: Thalamus/raw/affect fan-out and Core/Memory integration | Existing source inspected without running routes | **EXPLICITLY DEFERRED / NOT APPLICABLE** to standalone delivery; no integration readiness asserted. |
| E resource limits, LPB-49 bounded state and performance acceptance | D:46–50,359–393; low-cap tests, trace/RSS, matrix and stress evidence | Capacities/fail-stop **COMPLIANT** on tested boundaries; exact peak bound **UNVERIFIED**. Four-channel performance **NON-COMPLIANT** with target (F05). |
| Preserve original shared Clock/time/sensitivity API | Unchanged baseline source hashes and additive exports; five shared tests plus original Clock test | **COMPLIANT** on inspected interfaces; full pre-existing pytest suites remain **UNVERIFIED** because pytest is missing. |

This matrix covers applicable LPB-01–49 by grouped clauses. Historical superseded start/end/chunk occurrence schemas (LPB-06/07/10) are not competing state requirements. No Memory node change or state-to-occurrence conversion was found.

## DSP and numerical audit

| Path | Independent assessment |
|---|---|
| LEVEL, 6/2 ms | Rectangular RMS, reference amplitude 1, safe -240 dBFS floor; approved response (-15,-4.5,1.6). No peak double contribution. |
| FREQUENCY, 48/12 ms | Positive-frequency gain interpolation in log2 Hz; excess `(10^(g/10)-1)` power, own-window level gate. Flat zero-gain response is zero. Default knots and gates match the new proposal, not withdrawn DESIGN-29 values. |
| CONCENTRATION, 80/20 ms | Inclusive ±150 Hz bin neighborhoods; clipped physical bandwidth correction and same-window gate. Empty/no-power observed silence becomes zero; missing context remains nonnumeric. Finite-bin concentration is an experimental digital feature. |
| TRANSIENT, 1.5/.5 ms | Crest and positive RMS-level rise over exact midpoint separation, within-feature max then peak/transformed gates. Prior evidence is included; gaps clear the prior window. First full window has no rise predecessor. |
| SHARPNESS, 16/4 ms | Fixed 3–12 kHz ramp over observed 100 Hz–min(18 kHz,Nyquist) energy, level gated. It is not standardized DIN/acum sharpness. |
| EXPOSURE, 4/4 ms | Actual consecutive frame cells, analytic constant-load exponential step. Valid tail uses actual remaining frames once; missing intervals are not inserted as silence. Recovery counterexamples are separately registered. |

The audit direct DFT uses a complex exponential matrix, not production FFT or NumPy FFT as its oracle (seed 59, N=117/128, tolerance 1e-13). It verifies Hann/Parseval normalization with FFT extension. Existing independent scalar/spectral oracles were inspected: they compute their own reductions and integration, but often read parameters/schedules from the production profile. The new literal-fixture and count checks close that circularity for the approved defaults. They do not prove every configurable profile.

Rates 8/16/24/44.1/48/96 kHz and 1/2/4 channels were checked for exact counts and zero semantics. Stereo randomized planar/interleaved order/partition tests use seed 20261209 and partition seeds 100–104, including NaN and a transient. Existing tests also exercise infinity, full level, weak spectra, positive bursts, concentration spread, sharpness and large coordinates. Exhaustive rate × profile × Nyquist/frequency-boundary/leakage combinations, three channels and long randomized traces were **NOT EXECUTED**. The all-rate common-band evidence is narrower than complete rate invariance.

At 48 kHz one second has independently derived path counts: LEVEL 498, FREQUENCY 80, CONCENTRATION 47, TRANSIENT 1,998, SHARPNESS 247, EXPOSURE 250; sum 3,120. Four channels give 12,480. For 40 seconds the analogous sum is 125,320. These expectations use literal approved ns schedules and integer enumeration, independent of `_due`.

For exposure, `S=(18/35)^1.1` and `E(t)=.1*35*S*(1-exp(-t/35))` until 30 seconds; the next 10 seconds multiply E(30) by `exp(-(t-30)/35)`. The crossing is derived by solving E=.75, then choosing the first own 4 ms boundary strictly above onset. Both replays produce frame 990,144 (20.628 s). Fragmented 44.1 kHz coverage is contiguous and totals exactly 4,410 frames including the terminal tail.

RMS, DFT normalization and the linear ODE have mathematical meaning. Gain knots, gates, six-way integration, exposure k/tau and recovery are experimental affect-model assumptions. Correlated frequency, concentration and sharpness responses can reinforce each other under approved C. The implementation uses the approved complement, not a claim of independent probabilities. Changing that model would require architecture-owner approval; it is not an audit fix.

## Confirmed findings register

### F01 — P1: future notification silently skips an unclassified missing interval

- Requirement: LPB-09/18/47, Proposal §7, E's 150 ms policy and no invented continuity.
- Location: D:533–550 and 570–575; `_gap` D:395–424.
- Reproduce: `audit_harness.py correctness`, check `forward_notification_accounts_for_entire_missing_interval`. At 48 kHz process .2-amplitude frames [0,480), notify [10000,10048), then valid silence [10048,10240).
- Expected: reject a notification that cannot safely advance the source cursor, or account for all missing [480,10048) before accepting the resumed input. That observed hole exceeds 150 ms and must reset exposure. Do not silently discard future pre-gap input positions.
- Observed: cursor advances to 10048 using only the notified 48-frame duration. Exposure becomes 0.0008755447018108886 after the valid tail and remains 0.0008754446452768782 after resumed silence, instead of reset zero. Frames [480,10000) are neither admitted nor classified; later delivery there is considered reordered.
- Impact: wrong recovery state across a long discontinuity; acceptance/preflight policy loses source continuity information. High retained exposure can affect future Pain.
- Recommendation: validate notification/frontier ordering and normalize the entire discontinuity before mutation. Add the failing case as a regression. No new affect-model decision is needed for conservative rejection; supporting future ordered notifications would need an explicit lateness/buffering contract.

### F02 — P1: a different open gap disables rejection of an old contradictory refinement

- Requirement: D2/LPB-34, Proposal:279: contradictions with used valid evidence reject before mutation.
- Location: D:547–553, particularly `and not lane.unavailable`; recovery D:570–575.
- Reproduce: process [0,480); notify [480,528); process valid [528,1008); notify another gap [1008,1056); then refine the first gap to [480,1200).
- Expected: DetectorInputError before mutation because [528,1008) was used as valid evidence, regardless of current channel availability.
- Observed: refinement is accepted while the newer gap has made `lane.unavailable=True`. Existing tests cover the analogous contradiction only while the lane is available.
- Impact: contradictory source history enters the recovery ledger and can invalidate the reasoning behind retained exposure/provenance.
- Recommendation: validate coverage against used evidence independently of current availability, retaining bounded history sufficient for the supported domain or rejecting refinements that cannot be checked. Restoring D2 requires no new architecture decision; widening supported lateness/history would require review.

### F03 — P2: LocalPainState constructor does not establish contributor provenance consistency

- Requirement: B/D3, Proposal:141–146: direct dependencies must be represented in the state and belong to its source context.
- Location: L `_validate_state` (78–137), MechanismContribution validation followed by LocalPainState checks; implementation union D:330–344.
- Reproduce: take a valid state; replace one VALID contribution's span registration with a foreign epoch; replace that contribution in the state without changing aggregate evidence. `state_contract_rejects_foreign_contribution_provenance` records acceptance.
- Expected: reject foreign contributor registration or missing direct contribution evidence.
- Observed: each aggregate span is checked against context, but each contribution's evidence is checked only for channel/type. No cross-check joins those invariants.
- Impact: a normally constructed public record may be internally inconsistent. This is a constructor-validation defect; this audit did **not** observe detector-generated foreign-epoch output.
- Recommendation: validate contribution registration and coverage/projection consistency against the aggregate, including merged intervals. Keep public validation strong if later optimizing trusted internal construction. No new architectural rule is required.

### F04 — P2: identical duplicate evidence spans are accepted by public constructors

- Requirement: LPB-48:123 and Proposal:141 explicitly exclude identical duplicate spans.
- Location: L:78–137 and C:297–309.
- Reproduce: append an existing span to `LocalPainState.source_evidence` using dataclasses.replace; separately construct LocalPain with `(span,span)` and one matching chunk ID. Both audit rejection assertions fail.
- Expected: ValueError for duplicate source spans.
- Observed: set-based chunk projection checks discard duplication information and both records are accepted.
- Impact: validated public records can contain duplicate attribution and unnecessary references. Normal detector `_union` deduplicates sampled generated outputs, so this is not evidence that every emitted state is duplicated.
- Recommendation: enforce uniqueness in state/contribution and occurrence validation as applicable; preserve generic modality constraints. No architecture-owner decision is needed to enforce the existing invariant.

### F05 — P2: measured real-time target remains unmet

- Requirement: approved E's throughput target, independently assessed from functional fidelity.
- Location: D:221–245,308–377; L/C repeated validation; measured evidence in the profiling report.
- Reproduction: baseline, matrix and profiles modes with the recorded workload parameters.
- Expected: four-channel processing average at least real time, with tolerable tails.
- Observed: full repeated original-harness four-channel runs take 16.61–18.29 seconds per second of audio; the independent-clock matrix takes 5.73 seconds. Neither meets the target. Timing differences between harnesses/host states are not presented as an optimization speedup.
- Impact: sustained backlog in a serialized streaming caller. The full five-second one-frame fixture does not finish within the audit wall budget.
- Recommendation: fix correctness first, then profile-guided internal work; do not change output cadence or model parameters. Internal optimizations need remediation authorization, not a new affect architecture. Semantic relaxation would require owner approval.

### F06 — P4: installed packaging and historical performance reproducibility remain unverified

No installed far-contracts distribution or build/pytest tools are available. The exact dev pin is satisfiable by an appropriately built local/shared package of that version, but index availability and resolver/install behavior were not tested. Source checkouts on sys.path are not a wheel-install test. Historical benchmark JSON lacks a complete matching source fingerprint and controlled hardware/power state, so this audit cannot assign its timing difference solely to a code regression. Recommended next work is an authorized build/install test and benchmark source/environment manifests; no dependencies were installed here.

### F07 — P4: historical “traversals” metric overstates what was instrumented

The original benchmark `refs` counter sums tuple lengths for each state's aggregate evidence and each contribution's evidence. It does not instrument the number of span visits, physical copies, unique allocations or independent objects. Thus 15,175,918 is reproduced as **published/transitively referenced evidence cardinality summed across snapshots**, not verified as exactly that many CPU traversals. Reused immutable contributions are counted again in later snapshots. The actual union/validation loops perform additional work measured separately by cProfile. Requirement affected: evidence-based profiling and unambiguous metrics; source: `benchmarks/synthetic.py` reference-count expression and the original implementation report's “traverses” wording. Reproduce with baseline mode. Expected: label the metric as reference cardinality; observed: historical prose calls it traversals. Impact: potential misinterpretation of CPU/allocation complexity, not a detector arithmetic defect. Recommendation: retain the raw count with a precise label and separately instrument visits if needed. No architecture decision is required.

### H01 — P3 documentary ambiguity (UNVERIFIED), not a confirmed numerical defect

Proposal:153–155 requires profile/limits arguments and §5.3 says all parameters are required with an explicit fixture factory. D:59–64 accepts None/defaults and silently constructs the approved fixture; P supplies nested defaults. The fixture numbers themselves match. The later implementation README explicitly documents omission defaults, but that is an implementation claim, not independent evidence that the earlier admission wording was amended. Obtain the exact Gate E scope if this distinction matters, or reconcile it in an authorized API/documentation change. This ambiguity does not justify changing thresholds or blocking ordinary internal performance work.

## Provenance, resource, lifecycle and test assessment

The numerical exposure state is O(channels), but its mandated exact attribution grows with distinct contributing chunks. `_spans` scans per-frame UUID references; `_union` hashes/sorts immutable spans, merges overlaps by constructing new span records, and rebuilds tuples. Each snapshot rebuilds a projection and validates a roster. These implementation choices are measured costs, not all unavoidable consequences of exact evidence. Flat public tuples/projections can impose linear materialization costs when content changes; internal caching/sharing cannot make arbitrary indefinite exact history bounded.

The logical-byte formula is an explicit admission charge, not process RSS or a proven OS reservation. Tracemalloc live deltas, temporary peaks and whole-process working sets are reported separately. AuditClock's retained read log is audit instrumentation, not detector-owned state. Measurements do not prove a conservative bound for all possible profiles/identity patterns. A failing evaluation can allocate before the cap check. Small-cap tests verify explicit failure/no returned partial batch; they do not prove every resource cross-product.

Existing lifecycle tests and new fault injection verify postmutation DSP failure, terminal/cleanup retry and unchanged earlier outputs. They are useful evidence but rely on private monkeypatches; not every constructor/allocator/Clock failure point is injected. Same-instance concurrent calls are outside the contract; separate instances were exercised concurrently. Source restart/reconfiguration, source unavailability with known duration, ordinary aliases and epoch reuse are exercised. New unsupported facts for a retired registration are rejected; already known historical aliases remain idempotent.

The 42-test discovery is deliberate: 36 detector tests, five new shared tests and one original Clock function. It excludes other pre-existing pytest suites and Clock runtime tests. `packaging-and-test-inventory.json` records test-function/assertion counts and skip markers. No skips occurred in the 42-run. A unittest case count is not a branch-coverage measurement; no coverage package was installed. Assertions using private fields are stronger for numerical state inspection but weaker evidence of a stable public contract. Metamorphic equivalence alone can reproduce the same bug on both sides; the literal count/DFT/analytic and adversarial gap tests supply independent expectations.

The full proposed five-second one-frame positive-history fixture is **NOT EXECUTED TO COMPLETION**. It was attempted with the proposal's documented stress limits and stopped after 120.006 seconds, at 12,664 of 240,000 frames (0.263833 seconds of audio), 809 snapshots, no resource exception. It never reached the positive-history phase beginning at two seconds. Its initial-silence cost must not be attributed to exposure lineage. It is not reported as a successful shortened substitute. See the profiling report for the measured window-provenance cost and explicitly omitted cases.

## Packaging and compatibility assessment

For stress reproduction fidelity, the measured harness copy is retained as `audit_harness-measured.py`. Its unexecuted future weak segment initially used peak rather than RMS normalization. The reproduction harness corrects that segment to the specified -70 dBFS RMS. Every sample in the measured all-zero prefix is identical; the corrected complete waveform was not rerun or certified. This is separate from the successful, correctly RMS-normalized 40-second exposure fixture.

The project is `far-local-affect-detector==0.1.0.dev0`, Python ≥3.11, with setuptools' `src` discovery and `far_local_affect_detector/py.typed` package data. The build backend requires setuptools≥77. Runtime declarations are `far-contracts==0.1.0.dev0` and NumPy≥1.26. The actual environment executes CPython 3.14.2/NumPy 2.4.6; Python 3.11 grammar parsing is not runtime compatibility, and the declared NumPy minimum was not executed.

The isolated subprocess supplies only shared-contract source, local detector source and the NumPy installation path. It imports, starts and closes successfully without importing far_clock runtime, Core, Thalamus, Audio Salience or Memory. This establishes source-level dependency isolation, not wheel correctness. Metadata and marker/discovery configuration appear structurally consistent, but no wheel/sdist, clean installation, resolver or public export/type-checker test of installed artifacts was performed. The exact blockers are absent setuptools/build/pytest and no installed far-contracts distribution; no installation or network resolver probe was authorized or attempted. A matching local far-contracts artifact could satisfy the dev pin, but availability in the intended index/environment is **UNVERIFIED**. Version equality alone does not fingerprint these uncommitted API additions.

The final evidence includes ten additional public sample-edge probes: ±0, the smallest positive float32 subnormal, ±full scale, NaN, ±infinity and ±1.01. All pass their independent expected zero/saturation/unavailable semantics. They supplement the 14 primary audit checks rather than changing the 42-test count.

## Remediation boundary

This task ends with evidence. No defect was fixed and no optimization implemented. F01–F04 can be addressed against already approved invariants in a later authorized task. New approval is needed only for changes to public delivery/representation, the intrinsic model/cadence, unrestricted lateness or indefinite-history promises—not merely because an internal data structure is slow.
