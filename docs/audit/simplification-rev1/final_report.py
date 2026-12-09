"""Final current-contract report and integrity census. Never edits production."""
import json,hashlib,subprocess,statistics as st,ast,difflib,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def read(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def save(name,v):(BASE/name).write_text(json.dumps(v,indent=2,default=str),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join('---' for h in head)+' |']+['| '+' | '.join(str(v).replace('|','/') for v in r)+' |' for r in rows])+'\n'
baseline=read('baseline.json');errors=[];changed=[];removed=[];added=[];checked=0
allow={
'FAR.contracts/README.md','FAR.contracts/src/far_contracts/__init__.py','FAR.contracts/src/far_contracts/sensory.py','FAR.contracts/tests/test_sensory.py',
'FAR.local-affect-detector/README.md','FAR.local-affect-detector/benchmarks/synthetic.py',
*[f'FAR.local-affect-detector/src/far_local_affect_detector/{n}.py' for n in ('__init__','contracts','detector','profile')],
*[f'FAR.local-affect-detector/tests/{n}.py' for n in ('test_correctness_remediation','test_detector','test_numerics','test_optimization','test_safety')]}
for name,before in baseline['repos'].items():
 repo=ROOT/name
 def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True,encoding='utf-8',errors='surrogateescape')
 head=git('rev-parse','--verify','HEAD');assert (head.stdout.strip() if head.returncode==0 else None)==before['head']
 assert git('diff','--cached','--binary').stdout==before['staged']
 for path,digest in before['files'].items():
    checked+=1;p=repo/path;full=name+'/'+path
    if not p.exists():
        removed.append(full)
        if full not in allow:errors.append('unexpected removal '+full)
        if '/tests/test_' in full and not (BASE/'historical-tests'/p.name).exists():errors.append('missing archived test '+full)
        elif '/tests/test_' in full and sha(BASE/'historical-tests'/p.name)!=digest:errors.append('changed historical test '+full)
    elif sha(p)!=digest:
        changed.append(full)
        if full not in allow:errors.append('unexpected edit '+full)
 files=[x for x in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if x]
 for path in set(files)-set(before['files']):
    p=repo/path
    if not p.is_file():continue
    full=name+'/'+path;added.append(full)
    allowed=p.resolve().is_relative_to(BASE) or full in {
      'FAR.local-affect-detector/tests/test_simplified.py',
      'FAR.local-affect-detector/docs/audit/audio-pain-detector-architecture-simplification-rev1.md',
      'FAR.local-affect-detector/docs/audit/audio-pain-detector-simplified-architecture-audit-rev1.md',
      'FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md'}
    if not allowed:errors.append('out-of-scope new file '+full)
old=ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1';m=json.loads((old/'evidence-manifest.json').read_text());assert all(sha(old/k)==v for k,v in m['files'].items())
assert sha(old.parent/'audio-pain-detector-performance-optimization-rev1.md')==m['report_sha256']
assert not errors,errors
save('integrity-verification.json',dict(passed=True,baseline_files=checked,unchanged_outside_authorized_set=True,heads_and_staging_preserved=True,modified=sorted(changed),removed=sorted(removed),added=sorted(added),historical_optimization_files_verified=len(m['files']),errors=errors,scope=baseline['scope']))
fingerprints={str(p.relative_to(ROOT)):sha(p) for repo in ('FAR.contracts','FAR.local-affect-detector') for p in (ROOT/repo/'src').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
save('final-source.json',fingerprints)
for repo,pkg in (('FAR.contracts','far_contracts'),('FAR.local-affect-detector','far_local_affect_detector')):
    shutil.copytree(ROOT/repo/'src'/pkg,BASE/'final-source'/pkg,dirs_exist_ok=True)
    for p in (BASE/'source'/pkg).glob('*.py'):
        current=ROOT/repo/'src'/pkg/p.name
        if p.read_bytes()!=current.read_bytes():
            target=BASE/'diffs'/pkg/(p.name+'.diff');target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(''.join(difflib.unified_diff(p.read_text().splitlines(True),current.read_text().splitlines(True),fromfile='baseline/'+pkg+'/'+p.name,tofile='current/'+pkg+'/'+p.name)))
a=read('equivalence-baseline.json');b=read('equivalence-current.json');assert a==b
assert len(read('independent-tests.json'))==14 and all(x['status']=='PASS' for x in read('independent-tests.json'))
log=(BASE/'current-regressions.log').read_text();assert 'Ran 23 tests' in log and log.rstrip().endswith('OK')
save('test-results.json',dict(baseline_regressions=dict(tests=69,passed=True,wall_seconds=44.324,source='executed before migration; tool session90734'),baseline_independent=dict(tests=14,passed=True),current_regressions=dict(tests=23,passed=True,log='current-regressions.log'),equivalence=dict(cases=len(a['cases']),evaluations=sum(x['evaluations'] for x in a['cases']),scalar_states=len(a['scalars']),exact=True),known_harness_events=['First regression run: retired occurrence test needed migration; gap-boundary fixture needed valid terminal-fragment decay in expectation. Both corrected without changing numerical code.','Initial .1s four-channel one-frame differential fixture hit frozen baseline default logical capacity; selected differential one-frame cases use .03s on both sides. Mandatory full5s candidate stress was never shortened.']))
long=read('long-exposure.json');stress=read('stress.json');assert long['states']==125320 and long['exposure_onset']==990144 and long['exposure_error']<1.3e-9
assert stress['completed_frames']==240000 and stress['states']==15653
perf=[];perf_rows=[]
for ch in (1,2,4):
 groups={kind:[read(f'bench-{kind}-{ch}-{i}.json') for i in range(3)] for kind in ('baseline','current')}
 med={kind:st.median(r['wall'] for r in rows) for kind,rows in groups.items()}
 for kind,rows in groups.items():
    result=dict(channels=ch,implementation=kind,n=3,wall_median=med[kind],wall_min=min(r['wall'] for r in rows),wall_max=max(r['wall'] for r in rows),cpu_median=st.median(r['cpu'] for r in rows),rtf=1/med[kind],latency_ms={k:st.median(r['latency_ms'][k] for r in rows) for k in ('p50','p95','p99','max')},states=rows[0]['states'],speedup_vs_baseline=med['baseline']/med[kind])
    perf.append(result);perf_rows.append((ch,kind,f"{result['wall_median']:.6f}",f"{result['wall_min']:.3f}–{result['wall_max']:.3f}",f"{result['cpu_median']:.6f}",f"{result['rtf']:.3f}",f"{result['latency_ms']['p50']:.3f}/{result['latency_ms']['p95']:.3f}/{result['latency_ms']['p99']:.3f}/{result['latency_ms']['max']:.3f}",result['states'],f"{result['speedup_vs_baseline']:.2f}×"))
save('performance-summary.json',perf)
resources=[(n,'Obsolete due to D01–14' if n in ('max_retained_chunk_records','max_retained_source_spans','max_discontinuity_ids','max_batch_span_references') else 'Implementation-specific charging adjustment' if n=='max_logical_state_bytes' else 'Still required') for n in ('max_channels','max_input_duration_ns','max_raw_lookback_duration_ns','max_retained_chunk_records','max_retained_source_spans','max_discontinuity_ids','max_states_per_operation','max_batch_span_references','max_logical_state_bytes','max_identity_utf8_bytes','max_integer_bits','max_frequency_knots')]
save('resource-limit-migration.json',[dict(field=n,classification=c) for n,c in resources])
profile=read('profile.json');cats={}
def category(e):
    f=e['file'].replace('\\','/');n=e['name']
    if n in ('_check_limits','_resource','_registration_size'):return 'Resource accounting'
    if n in ('_drain','_due'):return 'Scheduling'
    if n=='_snapshot':return 'Scalar aggregation/validity'
    if n=='_evaluate' or '/numpy/' in f or '/_spectral.py' in f or 'numpy.' in n or 'math.' in n:return 'DSP/window extraction/math'
    if n in ('_now','now') or '/far_clock/' in f:return 'Clock reads'
    if '/uuid.py' in f or 'urandom' in n:return 'UUID generation'
    if '/far_contracts/' in f or '/dataclasses.py' in f:return 'Shared public validation/input shape support'
    if n=='__init__' and f=='<string>':return 'Immutable record construction'
    if n in ('_preflight','_registration_preflight'):return 'Input validation'
    if n in ('_ingest_slice','_trim','_gap','_fragment'):return 'Sample ingestion/continuity'
    if n=='process':return 'Process/batch assembly self'
    return 'Shared containers/hash/support'
for e in profile['entries']:
    k=category(e);cats[k]=cats.get(k,0)+e['self']
assert abs(sum(cats.values())-profile['total_self'])<1e-8
assert not any(e['name'] in ('_union','_spans','_span_key','_validate_coverage','_index_source') for e in profile['entries'])
save('cpu-categories.json',dict(timer='process_time_ns; process calls only',total_self=profile['total_self'],categories=cats,retired_operations_executed=False))
sustained=read('sustained.json');recovery=read('repeated-recovery.json');delivery=read('delivery.json')
design=ROOT/'FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md'
matrix='\n'.join(line for line in design.read_text().splitlines() if line.startswith('|'))
decision_rows=[('01–03','COMPLIANT','Shared five-field scalar contracts; no public/private explanatory provenance.','contract shapes; source audit; test_simplified'),('04–05','COMPLIANT','Available valid subset, None/zero distinction and mandatory actual Clock determination time.','10577 expected scalars; independent LPB40/None/Clock probes'),('06–07','COMPLIANT','Distinct shared Pain/Bliss types; legacy occurrence interfaces removed; no Bliss algorithm.','strict field/export tests; dependencies.json'),('08–09','COMPLIANT','Per-channel received cursor; active-only gap idempotence; historical/future contradictions reject atomically.','F01/F02 regressions; independent gaps/ordering'),('10–12','COMPLIANT','Explicit previous/next-only transition; complete reset without fragment transfer/history.','transition regressions; independent reset;500epochs'),('13','COMPLIANT','Immediate affected reset for unknown gap and forward resume.','independent channel reset;500unknown gaps'),('14','COMPLIANT','Shared frozen homogeneous signals batch, synchronous/no partial failure batch.','batch/resource/cleanup tests'),('15','COMPLIANT','Standalone simplification, complete mandatory fixtures, measured resources/performance/audit.','23 regressions;20 independent probes; full long/stress; packaging blocked')]
sections='''# Audio Pain Detector architecture simplification — revision 1

Overall verdict: **ARCHITECTURE SIMPLIFICATION IMPLEMENTED WITH EXPLICIT LIMITATIONS.** All15 owner decisions are implemented; the acoustic numerical path is preserved. Packaging could not be verified because the existing environment cannot import setuptools.build_meta. No installation, OS changes, native dependency, integration, commit or push occurred.

## Authority and architectural change

The [new authoritative design](../../../FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md) reproduces the15 approved decisions and scopes supersession of all49 LPB requirements and Gates A/B/C/D1/D2/D3/E. Numerical/profile/window/hop/exposure/lifecycle/Clock/raw sensory/Memory semantics remain preserved. Affective completeness bounds and computational evidence are superseded. Consolidation of older architecture prose is explicitly pending; the new supersession record governs. Previous research decisions are not treated as blockers against these new approvals.

'''+table(['Decisions','Status','Implementation','Evidence'],decision_rows)+'''
## Public contracts and dependencies

FAR.contracts owns separate frozen LocalPainState/LocalBlissState with exactly id/sensor_id/detector_id/detected_at/intensity. Strict UUID/nonnegative integer timestamp and finite [0,1] or None validation reject bool/NaN/infinity. DetectorResultBatch[T] contains only a homogeneous immutable signals tuple. No compatibility alias is kept for LocalPain,LocalBliss or AudioPainStateBatch. LocalPainState is no longer defined/exported by the detector package. LocalBlissState does not implement a Bliss detector. None means no valid contribution; zero means available measurements aggregate to zero; other unavailable mechanisms do not block progress. LPB40 and channel maximum remain unchanged. Actual Shared Clock sampling occurs after aggregate determination, before UUID/state allocation, for every value including None/zero.

AudioDiscontinuityDetails.registration is previous/current and next_registration optionally supplies next. Restart/reconfiguration require next; other reasons prohibit it. Transitions prohibit all gap coordinates, identify every monitored channel, match current previous exactly and validate compatible next before reset. This rejects contradictory unused coordinates rather than silently ignoring them. Initial binding is not an implicit reconfiguration; unknown-epoch chunks reject. Producer epoch uniqueness is an explicit assumption, with no history retained to verify it. Clock/logical IDs/profile/lifecycle persist; all epoch computations reset without old terminal-fragment transfer.

[Dependency index](simplification-rev1/dependencies.json) classifies production/test/documentation/research/historical references across all required repos. No excluded production repository imports a retired local affect interface. Shared EvidenceInterval, AudioEvidenceSpan, SensorDiscontinuity and raw sensory schemas remain because their roles are independent; only the approved transition variant and affect types changed. Memory Pain/Bliss and all excluded repositories are byte-identical to baseline. New state-to-Memory mapping remains OPEN/outside scope. Source imports/exports passed; packaging is separately limited below.

## Removed structures and resource proof

Removed exposure lineage, range/source evidence indexes, union/projection/cache/coverage/duplicate processing, public contribution/context/completeness records, historical chunk records, notification ledger, completed-gap map, epoch set and output reference accounting. Private _Contribution retains only value and support endpoint; six _MechanismId identities remain private. All six DSP/profile class ASTs and spectral source are preserved. No disabled alternative implementation remains.

Per-channel owner state is bounded by lookback samples, six schedule steps/contribution slots, transient previous(level,midpoint), exposure scalar/observed endpoint, current cursor/run and one active gap. Active gap facts merge until valid resume, when coordinates clear. Known<=150ms gaps freeze E across missing time, longer gaps reset E, unknown gaps immediately reset affected state. Actual valid exposure terminal fragments are finalized for ordinary gaps. No samples span a missing range. Every received missing frame range is classified before cursor advance; received cursor is separate from completed evaluation frontier. Admission checks across channels precede mutation; postmutation failures fail-stop and return no partial successful batch. Cleanup retry remains available without replay.

Only four obsolete resource-limit fields were removed: max_retained_chunk_records/max_retained_source_spans/max_discontinuity_ids/max_batch_span_references. All unrelated defaults remain. Logical charges cover samples64each, fixed32768, FFT scratch96*fft+64*window, lane4096+32integer widths, private contribution512+2widths, output512+width, and cached current-registration Unicode storage. Integer reserve32+4*ceil((max_integer_bits+64)/30) covers configured widths plus arithmetic slack. Registration size1024+sum(128+4*len(identity)) is checked pre-reset. No live-key dictionary-capacity issue from research A1 is carried forward. The independent resource probe compares representative graph+batch shallow bytes for1/4channels and128/2048-bit limits; it is not a universal allocator/RSS proof. Allocator fragmentation, borrowed Clock/profile/caller PCM and returned caller history are separate. Fixed cardinality plus explicit byte/coordinate/input limits establish structural bounds; finite measurements alone do not prove infinite operation.

'''+table(['Original limit','Classification'],resources)+'''

## Test migration and numerical verification

The actual optimized baseline passed69 regressions in44.324s and14 independent checks before/using its isolated frozen source. Historical broader22181state/1078mutation records remain unchanged and are not passed off as new scalar equality tests. The new current suite passes23 top-level tests, including all six supported rates with1/2/4channels, strict contracts, LPB40/None/zero/expiry, planar/irregular partitions, gaps/unknowns/epochs, fail-stop/resources/lifecycle. The independent reviewer executes20 additional probes plus static and resource checks.

Five original detector test modules are moved byte-identically into simplification-rev1/historical-tests. They are historical assertions, not falsely reported passing under an incompatible API. [Test migration register](simplification-rev1/test-migration.json) records each old assertion, location, retirement authority and replacement evidence; the shared strictly-positive occurrence test is replaced by scalar zero/None checks while unrelated sensory/time/sensitivity tests remain. Evidence/lineage/old bounds/implicit epochs/lifetime aliases are retired by D01–14. Preserved numerical/safety intent is checked by the new suite, isolated baseline comparison and reviewer oracles. Top-level test counts differ because architecture-specific assertions are replaced, not because69 old tests were claimed compatible.

An initial .1-second four-channel one-frame differential case hit the old detector's default logical resource limit. Final differential one-frame cases are explicitly .03seconds on both implementations, with no relaxed old limits; other cases are .1seconds. This selected18-case comparison is separate from the mandatory full5-second stress. The exact baseline/current records match for10577 evaluations and10577 scalar states across mono/stereo/four silence, positive, mixed, invalid, one-frame and irregular input. Records include evaluation order/boundaries, individual response v,RMS,level,peak,E and expected new scalar derived independently from old currently VALID roster. Clock identities/state UUIDs/full oldpublic metadata are intentionally not compared. Old incomplete numerical lower bounds become scalar values; no valid roster becomes None. Static review independently confirms unchanged _spectral bytes, intrinsic profile ASTs, preserved numerical _evaluate AST after documented evidence/time/record removal, and identical _due/_drain schedules/order. The initial gap-boundary test expectation was corrected to include valid terminal-fragment decay; numerical production code was not changed to fit it.

## Complete mandatory fixtures

'''+table(['Fixture','Frames / evaluations','Outcome','Wall / CPU seconds','Independent expected result'],[
('40s exposure/decay',f"{long['completed_frames']} / {long['states']}",'PASS',f"{long['wall']:.6f} / {long['cpu']:.6f}",f"onset990144 (20.628s); max analytic error{long['exposure_error']:.12g}"),
('5s one-frame stress',f"{stress['completed_frames']} / {stress['states']}",'PASS complete',f"{stress['wall']:.6f} / {stress['cpu']:.6f}",'240000frame full five-phase input; no resource failure')])+'''
The40s fixture uses30s RMS-27dBFS1kHz with flat frequency override followed by10s valid silence,250ms partitions. Analytic E(t)=3.5*(18/35)^1.1*(1-exp(-min(t,30)/35))*exp(-max(t-30,0)/35). Solving the approved onset threshold and rounding to exposure schedule gives990144; this is exposure onset, not first aggregate pain. Total evaluations125320 are schedule-derived. Error must remain below1.3e-9; no historical160chunk/reference requirement applies.

The stress plan declares240s budget before execution. Exact phases are1s zero,1s1kHz RMS-70dBFS with sqrt(2) normalization,1s constant0.8,1s weak sinusoid,1s zero, all240000 individual frames. Candidate uses unchanged unrelated default limits; retired provenance fields no longer need oversized stress overrides. Result records exact processed frames, output count, CPU/wall, latency and retained checkpoints. Completion is not real-time: stress RTF is '''+f"{stress['rtf']:.3f}"+'''.

## Sustained bounded-state evidence

'''+table(['10s workload','Wall / CPU s','RTF','Output count','Final samples / contribution slots','Allocation trace'],[(r['kind'],f"{r['wall']:.3f} / {r['cpu']:.3f}",f"{r['rtf']:.3f}",r['states'],f"{r['retained']['raw']} / {r['retained']['values']}",str(r['traced_current_peak']) if r['traced_current_peak'] else 'not traced') for r in sustained])+'''
One-second checkpoints, long exposure accumulation/decay and stress checkpoints record retained samples, slots, current registration and active gap count. Additional500cycles execute1500known gaps (short/equality/long),500unknown gaps and500authorized epoch transitions, with working-set and owner-shallow checkpoints. There is no lifetime-growth collection; reset drops old epoch state. Shallow owner size is diagnostic, excludes runtime/class internals and is not equivalent to RSS. Traced silence includes harness latency/checkpoint arrays; these increasing harness arrays are not detector-owned history. Each workload discards returned batches. The injected test CounterClock does not retain read history. Borrowed Clock-owned internals in other tests remain caller-owned.

## Fresh paired performance

Final cohort: one second48kHz silence,10ms chunks,0.1s consistent mono warm-up, separate processes,3repetitions per implementation/channel, interleaved old/current ordering, same actual AgentClock(ManualTimeSource). Every run records source fingerprints and exact resource configuration. Timings include input chunk creation/waveform helper work in the processing loop; baseline and candidate are identical in that respect. CPU/wall are separate. Earlier counter-clock and initial AgentClock cohorts are preserved in named subdirectories and are not merged. Earlier cohorts overlapped expensive research activity; final paired cohort ran after it. Source-only private resource charges were strengthened before finaltimings. Working-set/environment variation remains possible; no OS/power/priority setting was changed.

'''+table(['Channels','Version','Median wall s','Wall min–max','Median CPU s','RTF','p50/p95/p99/max ms (median per-run)','States','Wall speedup'],perf_rows)+'''
Applicable Gate E target is mono median process latency below10ms for10ms input and four-channel aggregate throughput at least real-time. These representative final silence measurements meet those standalone targets. Stereo also exceedsRTF1. Four-channel per-process tails can exceed10ms and available average headroom is limited; burst backlog is possible even when average throughput catches up. No CPU reservation, concurrent FAR runtime, sensor acquisition, absolute scheduling deadline or full integration readiness is proved. One-frame stress is explicitly slower than real-time. Sustained10s workloads above establish their own throughput, not a full-runtime guarantee.

The workstation baseline metadata records Python3.14.2/NumPy2.4.6/Windows11build26300/CoreUltra7 155U,14logicalCPUs/GILenabled. Historical feasibility timings0.859/3.721/7.900 came from a different cohort; source-paired new baseline is used for speedup. Old/new CPU-time differences and wide historical wall spreads prevent attributing timing changes to a specific thermal/power/background cause. No such cause is claimed.

## Final process CPU breakdown

The current profile uses process_time_ns and wraps only process calls; self categories are disjoint and sum exactly to the profile total. Small intervals can quantize to15.625ms; profiler overhead is substantial. These are diagnostic instrumented CPU fractions, not unbiased uninstrumented timing. DSP/window/scalar math, aggregation/validity, scheduling, ingestion, UUID/Clock, public validation, batch assembly and resources remain. Retired provenance operations are absent, not merely cheaper.

'''+table(['Disjoint category','CPU self s','Share'],[(k,f'{v:.6f}',f'{100*v/profile["total_self"]:.2f}%') for k,v in sorted(cats.items(),key=lambda x:-x[1])])+'''
Raw per-function cumulative edges/times are in profile.json/current.pstats and overlap; they are not added as totals. Immutable generated constructor frames may merge in pstats. Batch tuple construction is inline process self/shared containers; generic batch validation is shared-public validation. Clock profile uses an incrementing structural Clock; actual AgentClock overhead is included in paired throughput/delivery, so this fraction is not a measurement of AgentClock locks. Exact _union/_spans/_span_key/_validate_coverage/_index_source calls are asserted absent. No native/persistent implementation was introduced.

## Caller-visible delivery

'''+table(['Input ms','States','Total process ms','Positive snapshot→caller ms','detected_at→Clock after return ms'],[(r['input_ms'],r['states'],f"{r['wall_ms']:.4f}",f"{r['positive_snapshot_return_to_caller_ms']:.4f}",f"{r['detected_at_to_clock_after_return_ms']:.4f}") for r in delivery])+'''
These are representative single instrumented actual AgentClock measurements, with input already in memory. Positive detection is earlier than successful batch return because remaining evaluations still run. The same-timebase Clock-after-return difference includes a small extra read delay. No acquisition/delivery-network latency is claimed. Synchronous visibility/operation failure atomicity remains; no callback, iterator or partial delivery was added.

## Packaging, audit and readiness

Both isolated copied projects were attempted with pip wheel --no-build-isolation --no-deps --no-index. Existing setuptools.build_meta is unavailable; exact BackendUnavailable traces are retained. Wheel/sdist/installed-distribution readiness is UNVERIFIED/BLOCKED, with no missing dependency installed and no package metadata/dependency change. Source imports, separate public state types and retired export absence pass. No installed-package readiness is inferred from source tests.

The [independent reviewer](simplification-rev1/independent/independent-review.md) did not implement the refactor and derived20 own probes and static/resource checks. The reviewer found transition coordinates could initially be silently ignored; SA-01 was fixed by the strict previous/next-only variant and rerun. No remaining confirmed functional defect was found in the reviewed paths. Long/stress records were independently source/data reviewed, not independently re-executed; their implementation-side executions are distinguished. Reviewer source fingerprints identify the tested final production code.

'''+table(['Readiness dimension','Verdict'],[
('Architecture implementation','IMPLEMENTED: D01–15 with explicit scope/readiness limits'),('Functional correctness','VERIFIED by current23 regressions + independent20 probes for tested requirements'),('Numerical correctness','VERIFIED preserved path/static proof +10577 differential evaluations + analytic40s'),('Resource boundedness','STRUCTURAL/EMPIRICAL evidence; logical fees and representative graph checks; no universal RSS guarantee'),('Stress verification','PASS complete240000frames under declared240s budget'),('Real-time readiness','Representative standalone silence targets met; tails/one-frame/concurrent runtime remain limitations'),('Independent audit','Independent targeted audit passed; long/performance executions source/data reviewed, not independently rerun'),('Packaging readiness','BLOCKED: missing setuptools.build_meta; wheel/sdist/install unverified'),('Integration readiness','NOT IMPLEMENTED / OUT OF SCOPE; Memory mapping OPEN')])+'''
## Repository integrity and reproducibility

Baseline1314pre-existing files/ten repository HEADs and staging were recorded. [Integrity verification](simplification-rev1/integrity-verification.json) checks every file outside the exact authorized change set, and confirms byte-identical archived removed tests. All prior audit/research/design evidence is preserved, including309optimization evidence files and report. Exact modified/removed/added paths are machine-readable. Changed source diff and final source copies/fingerprints are retained. No excluded repository was modified. Ignore/build/cache/Git internals remain outside the file census as declared at capture.

See [evidence README](simplification-rev1/README.md) for reproduction commands, archived test migration, environment and source fingerprints. This concludes standalone work. Downstream integration requires separate explicit owner authorization.
'''
audit_dir=ROOT/'FAR.local-affect-detector/docs/audit'
(audit_dir/'audio-pain-detector-architecture-simplification-rev1.md').write_text(sections,encoding='utf-8')
audit='''# Audio Pain Detector simplified architecture technical audit — revision 1

Overall: **ARCHITECTURE SIMPLIFICATION IMPLEMENTED WITH EXPLICIT LIMITATIONS.**

This report combines the [independent reviewer execution](simplification-rev1/independent/independent-review.md) with separately identified implementation-side long/performance evidence. The reviewer did not implement production. Its20tests, static spectral/profile/numerical/schedule comparison and resource probes are independently executed; full40s/stress and paired throughput are implementation-side executions independently source/data reviewed. See reviewer fingerprints/results/traceability. Passing tests alone is not the basis for structural compliance.

## Decision → implementation → evidence

'''+table(['Decision','Status','Implementation','Evidence'],decision_rows)+'''
## Requirement traceability and limitations

'''+table(['Requirement','Classification','Basis'],[
('Exact5field shared Pain/Bliss, strict finite/UUID/time/frozen/homogeneous batch','COMPLIANT','Constructor/exports tests and independent exact shape/mutation checks'),('Every evaluation progressive scalar/None/zero/repeated/actual time','COMPLIANT','18cases10577expected states, allrates cadence/LPB40/lagged None/time probes'),('No computational provenance or lifetime metadata','COMPLIANT','Source absence, profile absence, immutable scalar types; no disabled alternative path'),('Numerical feature/profile/ODE/cadence/order preservation','COMPLIANT','Independent AST/byte comparisons, differential values, complete analytic fixture'),('Received cursor, F01/F02 contradictions, rejection atomicity','COMPLIANT','Independent future/historical/active-gap/channel tests and implementation regressions'),('Explicit authorized reset/unknown resume/150ms','COMPLIANT','Strict transition variant, epoch/short/equality/long/unknown tests'),('Bounded owner resources and repeated discontinuities/epochs','COMPLIANT','Fixed cardinalities/source inspection,500cycles, resource charges, representative shallow ownership probes; RSS not guaranteed'),('Full40s exposure/decay and5s one-frame fixture','COMPLIANT','Complete counts/onset/error, full240000frames/15653states under240sbudget'),('Standalone benchmark/latency/CPU verification','COMPLIANT measured scope','ThreeactualClockpaired repetitions/channel, tails/sustained/profile/delivery; no global deadline guarantee'),('Historical lineage/coverage/positive-only occurrence assertions','SUPERSEDED','Owner D01–14; precise supersession/test assertion registers'),('Memory recording and downstream integration','EXPLICITLY DEFERRED','No excluded runtime edits; mapping remains OPEN'),('Wheel/sdist/installation verification','UNVERIFIED','Existing setuptools.build_meta unavailable; no install authorization inferred'),('Concurrent runtime / physical acquisition / calibrated interpretation','UNVERIFIED','Standalone synthetic experiment only'),('Repository boundaries/history preservation','COMPLIANT','1314file census, exact authorized paths, HEAD/staging unchanged,309old manifest verified')])+'''
## Findings register

SA-01: Initial transition branch accepted irrelevant source gap coordinates. Resolved by rejecting coordinates whenever next_registration is present; only explicit previous/next acquisition identities authorize reset. Independently rerun.

SA-02: Existing build backend unavailable. Packaging remains blocked; source imports do not substitute for wheel/sdist/install tests.

SA-03: General real-time readiness remains limited. The representative silence targets are met in final paired cohort, but four-channel tails exceed10ms in some calls, headroom is modest and one-frame stress runs slower than real-time. No concurrent FAR runtime proof.

Verification harness corrections are not production numerical defects: the old positive-occurrence test was migrated; the gap expectation was corrected for actual terminal-fragment decay; a default-capacity failure in the old differential .1s four-channel one-frame fixture led to explicitly selected .03s differential cases on both sides. Mandatory5s candidate stress remained complete. Earlier incompatible audits are preserved and are not reported passing under the new contract.

See the [implementation/verification report](audio-pain-detector-architecture-simplification-rev1.md) for all measurements, resource formula, migration context and separate readiness verdicts. No known unresolved functional defect was found in tested paths; that is not proof of exhaustive correctness or release readiness.
'''
(audit_dir/'audio-pain-detector-simplified-architecture-audit-rev1.md').write_text(audit,encoding='utf-8')
readme='''# Scalar local affect simplification evidence — revision1

Owner decisions01–15 authorize the migration. Historical artifacts are preserved. Production source is changed only in FAR.contracts and FAR.local-affect-detector; intellectual-artifacts adds only the new design. No dependencies installed, OS settings changed, native implementation, downstream integration, commit or push.

Baseline: baseline.json/source contains the initial ten HEADs/staging/status/file hashes, environment and frozen optimized packages. Final-source.json/final-source/diffs contain final source and baseline changes. Integrity-verification.json lists exact modified/removed/added paths and verifies every pre-existing file outside the authorized set, plus archived removed tests and historical optimization manifest. Ignored build/cache/dependency/Git internals are excluded from that census.

Current23regressions are in tests/test_simplified.py plus preserved/migrated shared sensory/time tests. Fiveoldmodules are archived byte-identically in historical-tests; test-migration.json records original assertions/authority/replacement evidence. Baseline69pass was executed before migration; baseline14independent checks ran from frozen source into independent-tests.json. These old API checks are not claimed compatible with new contracts.

verify.py selects frozen packages with argument baseline and current otherwise. equivalence-baseline/current.json are exact18case records including10577evaluations/scalars. Only selected one-frame differential inputs are .03s; mandatory stress is all240000frames across the exact five phases with240s budget. Long fixture is full30sRMS-27dBFS1kHz+10ssilence with original250mspartition. long-exposure.json/stress.json include source/CPU/wall/latency/checkpoints; final versions passed. Scripts were improved during execution; final source fingerprints and independent review identify final code. Earlier stress/long trial timings must not be mixed with final timings.

Final bench-*.json uses actual AgentClock(ManualTimeSource) and3fresh-process interleaved repetitions per old/new/channel. Earlier counter-clock/initialAgentClock cohorts are retained separately. commands.json records argv/log/returncodes. profile.json/current.pstats is process-only process_time_ns profiling, with disjoint categories in cpu-categories.json. Timer quantization/profiler overhead are material. sustained.json separates traced silence from untraced other10s workloads; harness latency/checkpoint storage and caller input/Clock are not detector-owned history. repeated-recovery.json contains500cycles/2000gaps/500epochs and shallow owner/RSS checkpoints. delivery.json uses actual AgentClock and distinguishes detection determination from successful batch return. Packaging attempts use copied projects, no build isolation/dependencies/index/install; exact missingbackend traces remain.

Independent review files live under independent/, with20tests/static/resource probes/source fingerprints and an independent reviewer report. The reviewer did not implement production or reuse implementation-side expected outputs. It reviewed the long/stress/performance records rather than re-executing all long trials. See separate readiness verdicts in the two parent reports; packaging/integration/globalRT readiness are not inferred.

## Commands

Original cwd C:/Users/xarma/Projects/FAR, existing C:/Python314/python.exe3.14.2,NumPy2.4.6. Use -B. Do not rerun migrate.py or baseline.py over the completed evidence. For reproduction copy this evidence directory to a fresh sibling under docs/audit at the same depth, preserve source/ and scripts, and run from that copy. Script outputs replace its own named files, so retain cohorts separately. Production must remain the fingerprinted final source; full historical reports remain immutable. No installs/policy changes are required or permitted.

```powershell
C:\\Python314\\python.exe -B FAR.local-affect-detector/tests/run_tests.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py baseline-check baseline
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py equivalence baseline
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py equivalence
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py long
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/verify.py stress
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/run_verification.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/extra_checks.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/audit.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/static_review.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/simplification-rev1/independent/resource_probe.py
```

For fresh sibling reruns replace the directory segment in those commands. run_verification.py lists every fresh worker command in commands.json and includes already-installed-tool packaging attempts. document.py creates the approved design/matrices and scans dependencies; final_report.py builds reports and checks integrity. Their report destinations are the authoritative parent paths: regenerate those only in a separate workspace copy. evidence-manifest.json fingerprints the deliverables after all reports/reviewer files are finalized and excludes itself.
'''
(BASE/'README.md').write_text(readme,encoding='utf-8')
print('Reports/integrity PASS;',checked,'baseline files;',len(changed),'modified;',len(removed),'archived test removals;',len(a['scalars']),'exact scalar states')
