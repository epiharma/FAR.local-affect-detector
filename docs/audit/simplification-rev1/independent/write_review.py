"""Independent reviewer report, confined to the independent evidence directory."""
import json
import statistics
import re
from pathlib import Path
HERE=Path(__file__).resolve().parent
result=json.loads((HERE/'results.json').read_text())
static=json.loads((HERE/'static-review.json').read_text())
resource=json.loads((HERE/'resource-probe.json').read_text())
long=json.loads((HERE.parent/'long-exposure.json').read_text())
stress=json.loads((HERE.parent/'stress.json').read_text())
recovery=json.loads((HERE.parent/'repeated-recovery.json').read_text())
design=HERE.parents[4]/'FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md'
design_text=design.read_text(encoding='utf-8')
assert len(set(re.findall(r'\| LPB-(\d\d) \|',design_text)))==49
assert len(re.findall(r'^### Decision \d\d ',design_text,re.M))==15
assert stress['completed_frames']==240000 and stress['states']==15653
assert long['completed_frames']==1920000 and long['states']==125320 and long['exposure_onset']==990144 and long['exposure_error']<1.3e-9
assert recovery['epochs']==500 and recovery['known_gaps']==1500 and recovery['unknown_gaps']==500
bench=[]
for ch in (1,2,4):
    groups={kind:[json.loads((HERE.parent/f'bench-{kind}-{ch}-{i}.json').read_text()) for i in range(3)] for kind in ('baseline','current')}
    assert all(r['clock']=='AgentClock(ManualTimeSource)' for group in groups.values() for r in group)
    current=statistics.median(r['wall'] for r in groups['current']);baseline=statistics.median(r['wall'] for r in groups['baseline'])
    bench.append((ch,baseline,current,baseline/current,statistics.median(r['latency_ms']['p99'] for r in groups['current'])))
bench_table='\n'.join(['| Channels | Baseline median s | Final median s | Speedup | Final median run p99 ms |','| --- | --- | --- | --- | --- |']+['| '+str(ch)+' | '+f'{b:.6f} | {c:.6f} | {speed:.2f}× | {p99:.3f} |' for ch,b,c,speed,p99 in bench])
assert result['passed'] and static['passed']
rows=[
(1,'COMPLIANT','Shared five-field LocalPainState has no computational evidence fields.','test_exact_contracts_ownership_and_retirement; source review'),
(2,'COMPLIANT','Lane retains samples, scalar exposure/previous transient context, schedules and one active gap. No chunk/provenance/lineage containers or union methods.','test_no_provenance_or_lifetime_state; test_many_active_gap_and_epoch_cycles_are_bounded; source proof'),
(3,'COMPLIANT','Exact id,sensor_id,detector_id,detected_at,intensity fields; None or finite unit intensity.','test_exact_contracts_ownership_and_retirement; test_public_validation'),
(4,'COMPLIANT','Per-channel LPB40 over valid subset and cross-channel max; None iff no valid term, zero remains numeric.','test_explicit_lpb40_subset_and_expiry_oracle; test_partial_zero_repeated_cadence_and_timestamp; test_unavailable_lagged_snapshot_has_actual_timestamp'),
(5,'COMPLIANT','One _now read after aggregate determination, before UUID/state allocation; mandatory for None/zero/positive.','test_partial_zero_repeated_cadence_and_timestamp; test_unavailable_lagged_snapshot_has_actual_timestamp; source order'),
(6,'COMPLIANT','Two distinct frozen shared state classes, same fields; no Bliss algorithm.','test_exact_contracts_ownership_and_retirement; source scope'),
(7,'COMPLIANT','Legacy affect exports/types/batch removed; unrelated shared sensory types retained. Memory not part of implementation.','test_exact_contracts_ownership_and_retirement; static imports; final repository integrity needs parent evidence'),
(8,'COMPLIANT','Only per-lane active gap retained, cleared when valid samples resume; repeated active facts idempotent and historical facts reject.','test_active_gap_idempotence_and_historical_rejection; test_future_notification_and_historical_refinement_atomicity; cycle probe'),
(9,'COMPLIANT','Preflight compares per-channel received cursor; missing range classified before new samples; no reorder wait/buffer.','test_received_cursor_rejection_atomicity; test_future_notification_and_historical_refinement_atomicity; source review'),
(10,'COMPLIANT','Transition _bind replaces lanes/current contributions/frontier without transferring exposure or completing old fragments.','test_explicit_transition_complete_reset; test_many_active_gap_and_epoch_cycles_are_bounded; source review'),
(11,'COMPLIANT','Unknown epoch chunk rejects; only restart/reconfiguration typed transition can bind next.','test_unknown_epoch_chunk_rejected_atomicity; test_explicit_transition_complete_reset; shared reason validation'),
(12,'COMPLIANT','registration=previous and optional next_registration typed variant; same physical source/new acquisition identity; previous must match current; no old epoch set.','test_explicit_transition_complete_reset; test_transition_rejects_nonoperative_gap_coordinates; source review'),
(13,'COMPLIANT','Unknown gap resets affected exposure/context; next forward valid samples resume; other channels unchanged.','test_unknown_reset_resume_independent_channel; test_unavailable_lagged_snapshot_has_actual_timestamp'),
(14,'COMPLIANT','Shared frozen homogeneous affect batch; synchronous operation/no partial successful failure result, distinct empty/None states.','test_public_validation; test_output_resource_failure_no_partial_batch; test_cleanup_failure_retry; source methods'),
(15,'COMPLIANT','Standalone refactor, unchanged DSP, approved design15+LPB49/Gates, complete exposure/stress and sustained/repeated recovery experiments verified/source-data reviewed. Readiness limitations and final repository integrity remain separate verdicts.','static-review.json; long-exposure.json; stress.json; repeated-recovery.json; final18 AgentClock timing trials; source/design review'),
]
(HERE/'traceability.json').write_text(json.dumps([dict(decision=n,status=s,implementation=i,evidence=e) for n,s,i,e in rows],indent=2),encoding='utf-8')
table='\n'.join(['| Decision | Status | Implementation / proof | Independent evidence |','| --- | --- | --- | --- |']+['| '+str(n)+' | '+s+' | '+i+' | '+e+' |' for n,s,i,e in rows])
doc=f'''# Independent reviewer technical assessment — simplified local affect

Review date: 2026-12-09. Reviewer is a separate agent execution context that did not implement the production refactor. Reviewer writes are confined to `simplification-rev1/independent/`. This is a targeted independent technical review, not certification or proof of full runtime readiness.

## Independent execution and source evidence

`audit.py` passed **{result['tests']} tests**, with no failures/errors, in {result['wall']:.3f} s wall / {result['cpu']:.6f} s CPU including setup/recording. See [results.json](results.json), which fingerprints the reviewed production sources. Contract invariants, schedule-count formula, LPB40 values and short exposure ODE expectations were authored by the reviewer rather than imported from implementation-side tests. The Clock test double records actual calls; None, zero, positive and repeated states are checked. Injected cleanup failure and operation output exhaustion confirm fail-stop/no successful partial batch and cleanup retry. Input rejections compare serialized internal state before/after.

`static_review.py` independently compares baseline/current numerical source. [static-review.json](static-review.json) confirms byte-identical `_spectral.py`, AST-identical intrinsic profile classes (resource-limits class excluded because its approved fields changed), identical `_due` and `_drain`, and identical numerical `_evaluate` AST after explicitly removing evidence/lineage bookkeeping, old separate mechanism Clock read and old record/output construction. The transient previous tuple drops only its third evidence member. This does not substitute for numerical execution; it strengthens the preserved-formula claim alongside independent LPB40 and ODE probes.

No old audit check is silently counted as a new passing test. A previous version of the reviewer's valid-transition fixture supplied the former gap anchor and failed construction after the implementation introduced a strict previous/next-only transition variant. That fixture result is retained in [results-before-transition-fixture-update.json](results-before-transition-fixture-update.json). The current fixture matches the new typed representation and includes an independent rejection test for all supplied gap coordinates. These were fixture compatibility failures, distinct from production runtime regressions.

## Requirement traceability

Statuses classify the named implementation property and cited evidence, not all downstream readiness. Decision 15 now has complete experiment/source/data review: the required five-second stress and40-second exposure runs complete, repeated recovery is bounded in the supplied observations, and standalone performance has been measured. Final whole-repository integrity remains a separate parent verification requirement. Earlier evidence/exposure-history/completeness requirements are superseded by the user's 15 decisions, not failed new requirements.

{table}

## Findings register

**SA-01 — resolved during review: ignored transition coordinates.** The initial refactor accepted a restart transition with current previous-registration identity but a populated historical range `[0,1)` after received cursor 480. Transition code ignored those supplied coordinates. Reviewer reported this as a D08/D12 safety concern. The implementation now uses an explicit typed variant: `next_registration != None` requires `start_frame`, `stop_frame` and `gap_anchor_frame` all None. This selects only the approved previous/next identities for transitions and rejects contradictory unused coordinates rather than silently accepting them. Independent regression `test_transition_rejects_nonoperative_gap_coordinates` passes. It does not impose invented frame synchronization across lagged channels.

No remaining confirmed functional defect was identified in the independently reviewed paths. That statement is limited to these source checks and adversarial executions; it is not an inference that all requirements are satisfied because tests pass.

## Final representation-aware resource review

Final production resource fees reserve 512 bytes plus configured integer width per output state, including UUID/UUID integer, scalar/header and list/tuple reference arrays; contribution and lane charges include private integer widths. Current immutable registration Unicode storage is charged and validated before resetting/binding. Reviewer reran all tests and AST comparisons on the strengthened formula.

The independent [resource-probe.json](resource-probe.json) supplies four representative cases: one/four channels, 128/2048-bit limits, 121/1025-bit source coordinates, and a 192-UTF8-byte Unicode source identity. The logical charge is 725,660–943,908 bytes versus 23,762–93,982 shallow reachable owned graph/batch bytes. The measurement traverses each identity once and includes UUID integer values. Clock/profile/configuration/PCM are externally owned and excluded; native scratch, allocator fragmentation, type internals and process RSS are not measured by this traversal. The formula separately reserves scratch. This supports representative conservative charging and source-level fixed container bounds, not a universal allocator/RSS proof.

## Bounded-state argument

For configured channels C≤4 and six mechanisms M, `_values` has at most CM entries and each lane has M schedule counters, scalar exposure, a two-scalar transient predecessor and one active gap. Valid resume drops active gap fields. `_bind` replaces epoch-specific lanes/values/frontier; it does not append old registrations. Forty reviewer-controlled unknown-gap/reconfiguration cycles preserve fixed container cardinalities and do not accumulate UUIDs or epochs.

After trimming, raw lookback is bounded by the configured source-frame lookback; temporary ingestion adds at most one bounded input slice before trim. Input duration/rate/channel/identity/integer bounds and output-state limits remain checked, with explicit resource errors. Source cursors, counters and Clock readings are bounded by configured integer width in the accepted input regime; exact numerically indefinite operation is not claimed. A caller retaining every returned scalar state can grow memory independently of detector ownership. Reviewer cycle probes establish finite observations, and fixed-shape source establishes the structural bound; neither proves allocator-specific RSS or every extreme configured byte limit. Those require the parent's resource/working-set evidence and fee rationale.

## Full fixtures reviewed, not independently re-executed

The reviewer inspected the implementation harness and retained complete records. `verify.py` uses the approved five-second stress sequence: one second silence, one second 1 kHz RMS -70 dBFS, one second constant .8, one second RMS -70 dBFS, one second silence. Its weak sine peak uses `sqrt(2)*10**(-70/20)`. [../stress.json](../stress.json) records {stress['completed_frames']:,} frames, {stress['states']:,} evaluations, {stress['wall']:.3f} s wall / {stress['cpu']:.6f} s CPU under a predeclared 240-second budget. The sequence and completed count match the original workload; full stress completion does **not** mean one-frame real-time readiness (RTF={stress['rtf']:.6f}).

[../long-exposure.json](../long-exposure.json) records {long['completed_frames']:,} frames / 40 seconds, {long['states']:,} evaluations, exposure-only onset frame {long['exposure_onset']:,} and max independently formulated analytic absolute error {long['exposure_error']:.17g}. The source formula uses 30 seconds -27 dBFS RMS 1 kHz under the flat frequency override, then ten seconds valid silence, with the original 250 ms partition. These are implementation-side long executions independently source/data reviewed, not a second reviewer execution. Reviewer separately executes the short constant-input analytic ODE test.

## Explicit readiness limits

Functional scalar/public ownership, strict forward ordering, active-gap recovery, explicit transitions, timestamps, lifetime immutability and tested fail-stop behavior pass targeted independent verification. Numerical source preservation and tested analytic behavior are supported. Final whole-repository integrity remains the parent's final verification. Integration remains explicitly excluded; this review authorizes no Core/Thalamus/Memory/Bliss work. No full runtime readiness or packaging readiness is inferred from source imports or the passing independent tests.

## Final implementation-side evidence reviewed independently

The final18 timing trials use actual AgentClock(ManualTimeSource) consistently for baseline/current, after the earlier incrementing-Clock cohort was preserved separately. There are three interleaved separate-process trials per implementation/channel. The reviewer recomputed these medians from the retained raw JSON, rather than copying the implementation report:

{bench_table}

All three measured median aggregate throughputs exceed one second of audio per processing second in this cohort. Four-channel final p99 is approximately16 ms for10 ms input, with only about11% median throughput headroom. The results therefore support the measured standalone average/median targets, but do not establish sufficiently bounded tail latency, concurrent FAR runtime headroom or one-frame real-time readiness. The complete one-frame workload is still slower than acquisition. Updated CPU `profile.json` uses process_time_ns and labels its simpler incrementing structural Clock; its instrumented fractions are separate from the actual AgentClock timing cohort, not identical runtime latency predictions.

The reviewer inspected final repeated-recovery evidence:500 authorized epochs,1,500 known gaps including short/equality/long cases,500 unknown gaps, repeated active notifications and fixed retained-state checkpoints. This complements the independent40-cycle test and source-level fixed-container proof. Caller-visible delivery uses actual AgentClock for10/100/250 ms chunks and remains synchronous. Detection-to-return delays remain observable and are not represented as acquisition or onset times.

The authoritative new design reproduces all15 approved decisions and includes49 LPB rows plus Gate A/B/C/D1/D2/D3/E supersession scopes. It preserves numerical profiles and Memory/raw-sensory ownership and explicitly defers consolidated historical text rather than rewriting old authority. The parent test migration and excluded-repository integrity checks remain separately linked evidence. Packaging attempts for both authorized packages are blocked by `BackendUnavailable: Cannot import setuptools.build_meta`; no build/install readiness is claimed and no missing dependency was installed. Memory, Thalamus, Core, Audio Salience and Bliss algorithms remain excluded.

**Final independent audit verdict:** targeted independent verification PASS with explicit readiness limitations. All15 approved architectural implementation decisions have cited source/test or independently reviewed experiment evidence. Standalone throughput has improved substantially, but tail latency, one-frame throughput and packaging prevent a release/full-runtime readiness claim. Overall task acceptance and unauthorized-change absence require the parent's final integrity manifest/report.

## Reproduction

From `C:\\Users\\xarma\\Projects\\FAR`, using the existing interpreter only:

```powershell
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/audit.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/static_review.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/resource_probe.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/write_review.py
```

Rerun these after any final production source change; `results.json` and `static-review.json` fingerprints scope the current evidence. No dependencies are installed and no OS policy is changed.
'''
(HERE/'independent-review.md').write_text(doc,encoding='utf-8')
print('Independent review and15-decision traceability written')
