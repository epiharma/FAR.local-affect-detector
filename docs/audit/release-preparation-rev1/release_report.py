"""Finalize packaging/consolidation evidence and a review-only exact commit plan."""
import json,hashlib,subprocess,re,statistics as st,ast
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];IA=ROOT/'FAR.intellectual-artifacts'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n):return json.loads((BASE/n).read_text(encoding='utf-8'))
def save(n,v):(BASE/n).write_text(json.dumps(v,indent=2,default=str),encoding='utf-8')
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join('---' for _ in head)+' |']+['| '+' | '.join(str(v).replace('|','/') for v in r)+' |' for r in rows])+'\n'
def polish(s):
    for a,b in [('23top-level','23 top-level'),('15passing','15 passing'),('23testcase','23 testcase'),('is38','is 38'),('The23','The 23'),('complete24-contract','complete 24-contract'),('All20','All 20'),('all12production','all 12 production'),('All12production','All 12 production'),('10Python','10 Python'),('2py.typed','2 py.typed'),('contains5generated','contains 5 generated'),('in3alternating','in 3 alternating'),('3alternating','3 alternating'),('CPython3.14.2','CPython 3.14.2'),('Windowsx64','Windows x64'),('NumPy2.4.6','NumPy 2.4.6'),('pytest9.2.0','pytest 9.2.0'),('Pytest9.2','Pytest 9.2'),('pytest9.2','pytest 9.2'),('within240s','within 240 s'),('The240s','The 240 s'),('The40s','The 40 s'),('every240000frame','every 240,000 frame'),('2wheel+2sdist','2 wheel + 2 sdist'),('3repetitions','3 repetitions'),('1528pre-existing','1,528 pre-existing'),('across10repos','across 10 repos')]:s=s.replace(a,b)
    return s
baseline=read('baseline.json');errors=[];modified=[];added=[];count=0
allowed_modified={'FAR.intellectual-artifacts/FAR-architecture-and-design-specification.md'}
report_path=ROOT/'FAR.local-affect-detector/docs/audit/audio-pain-detector-packaging-and-release-preparation-rev1.md'
consolidation_path=IA/'FAR-local-affect-architecture-consolidation-rev1.md'
repo_states={}
for name,before in baseline['repos'].items():
 repo=ROOT/name
 def git(*args):return subprocess.run(['git','--no-optional-locks','-C',str(repo),*args],capture_output=True,text=True,encoding='utf-8',errors='surrogateescape')
 head=git('rev-parse','--verify','HEAD');actual=head.stdout.strip() if head.returncode==0 else None
 assert actual==before['head'];assert git('diff','--cached','--binary').stdout==before['staged']
 for path,digest in before['files'].items():
    count+=1;p=repo/path;full=name+'/'+path
    if not p.is_file():errors.append('preexisting file deleted: '+full)
    elif sha(p)!=digest:
        modified.append(full)
        if full not in allowed_modified:errors.append('unauthorized edit: '+full)
 files=[x for x in git('ls-files','--cached','--others','--exclude-standard','-z').stdout.split('\0') if x]
 for path in set(files)-set(before['files']):
    p=repo/path
    if not p.is_file():continue
    added.append(name+'/'+path)
    if not p.resolve().is_relative_to(BASE) and p.resolve() not in (report_path,consolidation_path):errors.append('out-of-scope new file '+str(p))
 repo_states[name]=dict(head=actual,staging_preserved=True,status=git('status','--porcelain=v1','--untracked-files=all').stdout)
expected=json.loads((ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/final-source.json').read_text());assert all(sha(ROOT/k)==v for k,v in expected.items())
assert not errors,errors
save('integrity-verification.json',dict(passed=True,baseline_files=count,modified=sorted(modified),added=sorted(added),production_and_package_metadata_unchanged=True,all_previous_evidence_unchanged=True,excluded_repositories_unchanged=True,heads_and_staging_preserved=True,global_package_check='environment-inventory.json: original host NumPy and absence of build/test tools unchanged',new_environments='four dedicated prefixes outside repositories',errors=errors,repos=repo_states,scope=baseline['scope']))
save('final-fingerprints.json',dict(production=expected,changed_documentation={str(IA/'FAR-architecture-and-design-specification.md'):sha(IA/'FAR-architecture-and-design-specification.md')},metadata={str(ROOT/r/'pyproject.toml'):sha(ROOT/r/'pyproject.toml') for r in ('FAR.contracts','FAR.local-affect-detector')}))
assert read('build-results.json')['passed'] and read('installed-results.json')['passed']
inventory=read('environment-inventory.json');inspect=read('distribution-inspection.json');rebuild=read('rebuilt-inspection.json');changes=read('documentation-changes.json')
tests=[]
for env in ('installed','sdist-installed'):
 for group in ('contracts','detector','independent'):
    r=read(f'runtime-results/{env}/{group}.json');assert r['passed'] and not any(r['counts'][k] for k in ('failures','errors','skipped'))
    tests.append((env,group,r['counts']['tests'],0,0))
long=read('runtime-results/installed/long-exposure.json');stress=read('runtime-results/installed/stress.json')
assert long['completed_frames']==1920000 and long['states']==125320 and long['exposure_onset']==990144 and long['exposure_error']<1.3e-9
assert stress['completed_frames']==240000 and stress['states']==15653 and stress['wall']<240
equivalent=[]
for w in (x for x in inspect if x['artifact'].endswith('.whl')):
    other=next(x for x in rebuild if x['name']==w['name']);key=next(k for k in w['files'] if k.endswith('/METADATA'))
    assert w['files'][key]==other['files'][key]
    equivalent.append(dict(name=w['name'],production_files_equal=True,metadata_equal=True,requires_dist_equal=w['requires_dist']==other['requires_dist'],archive_equal=w['sha256']==other['sha256']))
save('sdist-reproducibility.json',dict(passed=True,comparisons=equivalent,criterion='equal production content, metadata, dependencies and installed runtime tests; byte-identical zip archive not required'))
case=IA/'FAR.core/docs/research/case-studies/FAR-research-case-study-001-architecture-driven-simplification.md'
case_text=case.read_text(encoding='utf-8');refs=sorted(set(re.findall(r'`((?:FAR\.[^`\n]+)\.(?:md|json))`',case_text)))
case_refs=[dict(path=x,exists=(ROOT/x).is_file()) for x in refs];assert all(x['exists'] for x in case_refs)
assert sha(case)==baseline['repos']['FAR.intellectual-artifacts']['files'][str(case.relative_to(IA)).replace('\\','/')]
save('research-case-study-verification.json',dict(available=True,correct_location=True,unchanged=True,sha256=sha(case),references=case_refs,classification='historical retrospective research, not architecture authority; older packaging blocker is an as-of-case-study observation'))
review_paths=[IA/'FAR-architecture-and-design-specification.md',IA/'FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md',IA/'FAR.core/docs/design/DESIGN-24-FAR-clock-design.md',ROOT/'FAR.local-affect-detector/docs/audit/audio-pain-detector-architecture-simplification-rev1.md',ROOT/'FAR.local-affect-detector/docs/audit/audio-pain-detector-simplified-architecture-audit-rev1.md',ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/README.md',ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/independent/independent-review.md',ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/test-migration.json',ROOT/'FAR.local-affect-detector/docs/audit/simplification-rev1/integrity-verification.json',case]
review_paths+=list((IA/'FAR.core/docs/design').glob('DESIGN-2[6789]*.md'))
save('source-review.json',[dict(path=str(p.relative_to(ROOT)),exists=p.is_file(),sha256=sha(p)) for p in review_paths])
open_questions=[
dict(classification='OPEN architecture question',documents=['main specification §14/§15/Q017/Q074','simplification D03/D07'],passages=['Memory payload: Pain/Bliss retains original sensory evidence interval and explicit provenance','LocalPainState/LocalBlissState contain only id,sensor_id,detector_id,detected_at,intensity'],reason='Objects are distinct. Selection, evidence acquisition, encoding and ownership for stored affect are not supplied by the scalar stream. D07 preserves Memory semantics and leaves mapping OPEN.',resolution='Explicit boundary only; no automatic recording or restored local evidence.'),
dict(classification='OPEN architecture question',documents=['main specification §19/§20/Q013/Q029'],passages=['Native Audio agent detection-time integration and revision policy remain open','Local scalar Python contracts and synchronous operations are fixed by D01–D15'],reason='Local contract approval does not choose Salience adapters, wire formats, transport reliability or global synchronization.',resolution='Preserve OPEN status and no integration claim.'),
dict(classification='Historical and intentionally preserved',documents=['DESIGN-24 CLK-11/CLK-13','DESIGN-23/26/27/28','simplification design supersession matrix'],passages=['Local Salience/Pain/Bliss intervals use actual capture time mapped to the agent timeline','Original positive occurrence/provenance and lifecycle-history descriptions'],reason='Historical source approval is scoped by later FAR-EC-001 and D01–D15; source revisions are not rewritten.',resolution='Current application clarified in active specification; Clock/raw/Memory rules preserved.'),
dict(classification='Implementation detail consistent with approved requirements',documents=['shared AudioDiscontinuityDetails','simplification D10–D12'],passages=['registration is previous/current; next_registration is next; transition gap coordinates must be None'],reason='Existing typed envelope implements approved explicit previous/next authority without a competing standard.',resolution='Documented; production unchanged.'),
dict(classification='Requires architecture-owner decision',documents=['main specification Q017/Q074 and global review cases R3–R9'],passages=['State-to-Memory selection and representation, recording density and ownership remain OPEN','Unrelated global affect, attention and experience-manager decisions remain open'],reason='No existing simplification approval selects those downstream cognitive policies.',resolution='Not resolved or implemented in release preparation.')]
save('documentation-conflicts.json',dict(resolved_changes=changes['changes'],remaining_and_historical=open_questions))
consolidation='''# Local Affect architecture consolidation — revision 1

Date: 2026-12-09. Status: **approved decisions consolidated within scope; unrelated architecture remains OPEN.** No new architecture decision or downstream implementation is introduced.

## Authority and reviewed material

The [15 approved simplification decisions](FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md) supersede only the affected historical local affect information, occurrence, provenance and retention clauses. The implementation/audit reports, independent reviewer evidence, test migration and final fingerprints were reviewed as implementation evidence, not new authority. The [active architecture specification](FAR-architecture-and-design-specification.md), historical Local Affect revisions, Shared Agent Clock design and available research case study were reviewed. Exact paths/hashes are in [source-review.json](../FAR.local-affect-detector/docs/audit/release-preparation-rev1/source-review.json).

## Current documentation changes

Only the active consolidated specification is edited, to documentation revision3. The new design and all historical design/audit/research revisions are preserved. The original active specification is captured byte-exactly as architecture-before.md; detailed old/new passages and authority for each of the '''+str(len(changes['changes']))+''' edits are in [documentation-changes.json](../FAR.local-affect-detector/docs/audit/release-preparation-rev1/documentation-changes.json).

| Area | Approved reconciliation |
| --- | --- |
| Authority/status | Add existing D01–D15 authority, retain full-architecture draft status and distinguish original Revision2 census/validation from current scope. No package version change. |
| §9.3 local information boundary | Replace old positive occurrences/evidence fields with separate shared frozen five-field LocalPainState/LocalBlissState and generic immutable signals batch. |
| Availability/cadence | None=no valid contribution; zero=available valid terms aggregate to zero; exclude expired/missing terms. Every completed evaluation emits a distinct snapshot, including repeated values. No public completeness/bounds/roster. |
| Temporal semantics | Mandatory actual Shared Agent Clock determination time, including None/zero. Capture/delivery/object allocation are distinct; no fabricated capture mapping. |
| Computation/retention | Bounded DSP context/current support/E/cursors/registration/active gap state. Remove active requirements for explanatory lineage/unions/projections/lifetime ledgers/epoch history. Preserve approved numerical model. |
| Gaps and epochs | Per-channel forward ordering; historical/future contradictions reject; active facts idempotent until resume.150ms numerical recovery preserved; unknown gap resets/resumes. Explicit previous/next authorized transition resets complete epoch state; producer owns uniqueness. |
| Raw/Salience/Clock | Retain raw capture uncertainty and specialized Audio Salience evidence/reordering/revision rules. Those are not Audio Pain policies or local affect publication fields. Clock remains passive injected time. |
| Thalamus/Core | Shared scalar states replace old occurrence references at the conceptual boundary. No router, cognitive temporal integration, history store, Core binding or implemented integration is claimed. |
| Memory/experience | Stored Pain/Bliss remain independent existing nodes. No schema/TTL/graph/write change; stream selection/mapping/evidence encoding and ownership remain OPEN. |
| Bliss | Preserve approved conceptual favorable dynamics, separate Bliss state contract, independence from Pain. No inverse/absence-of-Pain rule and no Audio Bliss algorithm or implementation. |
| Registers | Amend affected P/LPB/CLK applications and Q011–Q016 scopes; retain original IDs and unrelated statuses. Historical source titles do not restore superseded requirements. |

## Conflict classifications and unresolved boundaries

Resolved conflicts are classified **Resolved by an approved superseding decision**. Original source documents and validation snapshots are **Historical and intentionally preserved**. Previous/next field choices are **Implementation detail consistent with approved requirements**. Exact conflicting passages and residual classifications are retained in [documentation-conflicts.json](../FAR.local-affect-detector/docs/audit/release-preparation-rev1/documentation-conflicts.json).

The Memory clause “Pain/Bliss retains original sensory evidence interval and explicit provenance” concerns selected stored experience payload, while D03 gives a scalar stream with none of those fields. This is not permission to change Memory or to demand detector lineage again. Selection, external evidence acquisition/encoding and ownership remain an **OPEN architecture question** requiring an owner decision before mapping implementation. No automatic recording policy is selected. Q017/Q074 preserve this boundary explicitly.

Native Audio Salience Agent-time integration, wire schemas/per-stream reliability, Memory write ordering/late persistence, other modalities, global affect decomposition, attention/state arbitration and Experience Manager placement remain OPEN. These approvals do not resolve R3–R9. Bliss algorithm/profile parameters remain unapproved. No decision is invented to remove those open questions.

## Historical research case study

The requested case study is already present at [the requested location](FAR.core/docs/research/case-studies/FAR-research-case-study-001-architecture-driven-simplification.md). It is byte-identical to baseline and its repository file references resolve. It distinguishes historical optimization cohorts, final paired measurements, reviewer executions versus reviewed implementation-side long runs, and retrospectively formulated hypotheses. Its packaging-blocked statement describes the earlier case-study stage; current packaging results are in the new release report. It is not rewritten or promoted to architecture authority, preregistered research or universal proof that simplification outperforms optimization.

## Validation and stopping boundary

Current local contracts are reflected in the active narrative, temporal table/diagram, component boundaries and scoped registers. Historical source/review files remain unchanged. No Memory, Clock, Thalamus, Core or Audio Salience code is modified. Packaging/installed tests and integrity are recorded in [the release report](../FAR.local-affect-detector/docs/audit/audio-pain-detector-packaging-and-release-preparation-rev1.md). Further cognitive decisions/integration require separate explicit authorization.
'''
consolidation_path.write_text(polish(consolidation),encoding='utf-8')
build_rows=[]
for env in ('build','sdist-build'):
 for pkg in inventory['isolated'][env]['packages']:build_rows.append((env,pkg['name'],pkg['version']))
distribution_rows=[(Path(x['artifact']).name,x['name'],x['version'],x['requires_python'],len(x['files']),x['sha256']) for x in inspect]
diagnostic={kind:[read(f'diagnostic-{kind}-{i}.json') for i in range(3)] for kind in ('source','installed')}
smoke=[read(f'runtime-results/installed/throughput-{ch}.json') for ch in (1,2,4)]
save('throughput-summary.json',dict(initial_smoke=smoke,diagnostic={kind:dict(n=3,wall_median=st.median(r['wall'] for r in rows),cpu_median=st.median(r['cpu'] for r in rows),wall_range=[min(r['wall'] for r in rows),max(r['wall'] for r in rows)]) for kind,rows in diagnostic.items()},interpretation='No material packaging-specific difference in same-env diagnostic; initial slower cohort retained. Environmental cause unresolved. Not a new historical speedup/real-time guarantee.'))
summary='''# Audio Pain Detector packaging and release preparation — revision 1

Date: 2026-12-09. Overall verdict: **RELEASE PREPARATION COMPLETE WITH EXPLICIT LIMITATIONS.** Both packages build/install, installed tests and mandatory numerical/stress fixtures pass, sdists independently rebuild equivalent production content, approved Local Affect documentation is consolidated, and a review-only commit plan is supplied. No production algorithm/configuration/dependency/version changes, staging, commit, tag, publication or push occurred.

## Initial blocker, isolation and resolution

Both projects already declared setuptools.build_meta and setuptools>=77 correctly. Host CPython3.14.2 lacked setuptools/build/wheel/pytest; the backend was absent, not a package source defect. Existing versions/names/Python>=3.11 and detector dependencies far-contracts==0.1.0.dev0/numpy>=1.26 remain unchanged. No new packaging framework or source correction was necessary.

The first normal sandboxed pip retrieval failed DNS resolution(getaddrinfo11001). An approved normal-network retry succeeded using cached dependency wheels. No application-control, network/security policy or OS setting was bypassed/changed. Dependencies were installed only in four new dedicated venvs under `C:/Users/xarma/Projects/FAR/.verification-envs/release-preparation-rev1`: build, installed, sdist-build, sdist-installed. All disable system-site-packages and user-site access. System Python retains its original NumPy2.4.6 and still has no setuptools/build/wheel/pytest; existing development environments are untouched. Installation reports, exact commands, pyvenv.cfg, package inventories and normal dependency sources are retained. The dependency-resolution plan was written before installation.

Build dependencies are separate from runtime/test dependencies. Both runtime envs install NumPy2.4.6, pytest9.2.0 and required test transitives from the local wheelhouse. No Ruff/MyPy or unrelated development tooling is installed. FAR.contracts is installed by exact locally verified wheel path, then the detector wheel with --no-deps; no public-index FAR name is queried. pip check passes. Test-only deterministic Clock injection requires no FAR.clock/Core/Thalamus/Memory installation. Actual commands used no editable install.

'''+table(['Build environment','Distribution','Exact version'],build_rows)+'''
## Builds and artifact inspection

Both wheel and sdist builds run from isolated snapshots of actual Git-visible project files, including historical directories so distribution inclusion is assessed against the real project layout. The release evidence directory and Git/ignored caches are excluded from snapshots. No original project build tree/metadata is modified. Build logs are in build-commands.json and named log files; artifact hashes/member listings/metadata are in distribution-inspection.json.

'''+table(['Artifact','Distribution','Version','Requires-Python','Files','SHA-256'],distribution_rows)+'''
Wheel production payloads include the expected package modules and py.typed. FAR.contracts has no mandatory runtime dependency; build/pytest/Ruff/MyPy entries are optional dev extras. The detector requires exactly the existing private contracts version and NumPy range, with no excluded FAR runtime dependencies. Inspection found no included historical audits/research, credentials/private-key markers, local configuration, compiled caches or machine-specific paths. Standard sdist egg-info/dist-info/license/README/configuration and applicable current test files are distinguished from unintended development evidence. No generated distribution is staged or proposed for source control; the evidence directory ignores dist/rebuilt/wheelhouse and copied build trees.

## Installed imports and regression inventory

All verification uses Python -I from clean venvs and non-source working directories. Production import guards require far_contracts/far_local_affect_detector/NumPy under that venv prefix and reject checkout src paths. Tests are copied unchanged; the reference sensitivity example is a separately copied test-only helper, not a production dependency. The prior fixture/audit copies remove only checkout sys.path insertions and add installed-path guards. Original historical harnesses/evidence are immutable; adaptation diffs are retained.

'''+table(['Wheel environment','Suite','Tests','Failures','Errors'],tests)+'''
The current detector inventory is23top-level tests, matching the prior suite. Pytest9.2 additionally reports15passing unittest subtests: the raw XML tests attribute is38, while23testcase nodes and terminal output establish23top-level tests. The23 include current detector regressions plus shared sensory/time checks; the complete24-contract suite additionally exercises parametrized sensitivity tests. These overlap and are not summed as unique coverage. All20 reviewer-authored runtime audit probes execute against each installed artifact set. This task executes those probes; it does not claim a new independent reviewer context. Earlier static source-inspection probes remain separately classified historical/static evidence. No static source read is disguised as an installed-runtime test.

Installed module paths, sys.path, cwd, versions, JUnit counts and module hashes are retained for each suite. All12production payload files(10Python modules+2py.typed markers) in each installed env match the simplification fingerprints. The older fingerprint index also contains5generated source egg-info files; those are not installed production modules and become regenerated dist-info metadata. They remain unchanged in the original checkout; rebuilt metadata is checked separately.

## Installed public API and full numerical fixtures

The public-only smoke passes constructor/Clock/start/initial binding, zero/positive/lagged-None states, mandatory timestamps, immutable typed batch shape, known gaps, unknown reset/resume, explicit previous/next acquisition transition, preserved logical identity/Clock and close. No production private state is needed by that smoke. Runtime regression/audit probes cover strict fields/retired exports/LPB40/validity/cadence/per-channel ordering/historical rejection/reset/lifecycle/failure/resources.

'''+table(['Installed fixture','Frames','Evaluations','Wall / CPU seconds','Result'],[
('40s exposure/decay',long['completed_frames'],long['states'],f"{long['wall']:.6f} / {long['cpu']:.6f}",f"PASS; onset{long['exposure_onset']} (20.628s), max error{long['exposure_error']:.12g}"),
('5s one-frame stress',stress['completed_frames'],stress['states'],f"{stress['wall']:.6f} / {stress['cpu']:.6f}",'PASS; full fixture within240s budget')])+'''
The40s input remains30sRMS-27dBFS1kHz with approved flat frequency override plus10s valid silence,250ms partitions. Exposure onset is distinguished from aggregate positives. The analytic expectation and threshold/onset derivation are unchanged; error is below1.3e-9. Stress submits every240000frame individually with1s zero,1s correctly RMS-normalized weak1kHz,1s constant0.8,1s weak sinusoid,1s zero. The240s budget is declared before the run; unrelated resource defaults are unchanged. Output/checkpoint/CPU/wall/latency/retained-state evidence is complete. Successful completion is not acquisition-rate readiness. Fixtures use a contract-compliant deterministic Clock, with production import/source hashes recorded from installed files.

## Sdist independent buildability

Each generated sdist is inspected and extracted safely in a separate clean build environment with only recorded build tools. Both rebuild wheels successfully without the original source checkout or private runtime dependencies in the build env. Rebuilt wheels install into a second clean runtime env, where the complete24/23/20 suites and public API smoke pass. Production payload bytes, METADATA contents, names/versions/Requires-Python/dependencies and exports match the original wheel builds. Zip archive hashes differ; deterministic archive bytes are not an approved requirement. Full numerical/stress fixtures run once against original installed wheels; the rebuilt artifacts have identical production bytes and repeat runtime regressions, rather than a falsely claimed second fullstress execution. See sdist-reproducibility.json.

## Installed throughput smoke and investigation

This task makes no new historical speedup claim. The earlier controlled paired results0.197555/0.348261/0.889965s and2.60×/3.65×/3.93× remain applicable historical evidence for unchanged production. The new one-shot installed smoke uses1second48kHz silence in10mschunks, consistent warm-up and deterministic Clock; its results are separate:

'''+table(['Channels','Wall s','CPU s','RTF','p50/p95/p99/max ms'],[(r['channels'],f"{r['wall']:.6f}",f"{r['cpu']:.6f}",f"{r['rtf']:.3f}",'/'.join(f"{r['latency_ms'][k]:.3f}" for k in ('p50','p95','p99','max'))) for r in smoke])+'''
The initial smoke is substantially slower than the historical cohort. Investigation compared current checkout versus installed modules in the same isolated interpreter/NumPy environment,3alternating fresh-process repeats of identical four-channel input:

'''+table(['Diagnostic','n','Median wall s','Median CPU s','Wall min–max'],[(kind,3,f"{st.median(r['wall'] for r in rows):.6f}",f"{st.median(r['cpu'] for r in rows):.6f}",f"{min(r['wall'] for r in rows):.6f}–{max(r['wall'] for r in rows):.6f}") for kind,rows in diagnostic.items()])+'''
No material packaging-specific difference is demonstrated by the same-env diagnostic; production hashes and dependency versions agree. The cause of the slower initial cohort remains unresolved. It is not assigned to a thermal/power/background cause without measurements. No algorithm, scheduling, profile, resource, power or priority change was made. These diagnostic cohorts are not combined into a speedup or unrestricted real-time claim.

Known limitations remain: historical four-channel average target was met with modest headroom; p99 may exceed10ms, one-frame processing is slower than acquisition, synchronous batch return delays visibility, full concurrent FAR runtime readiness is unverified and physical acquisition remains excluded. The initial installed smoke also illustrates that throughput is not stable across all observations.

## Architecture consolidation and research preservation

The [consolidation report](../../../FAR.intellectual-artifacts/FAR-local-affect-architecture-consolidation-rev1.md) records exact approved changes and remaining questions. Active specification revision3 reflects separate shared five-field scalar contracts, None/zero/available subset, actual determination time, bounded computational state, forward-only active gaps, explicit epoch authority, shared batch and independent raw streams. Older source revisions/audits remain unchanged; affected source IDs are scoped rather than wholesale retired. Audio Salience and Clock/raw evidence rules are not confused with Pain's simplified boundary. No Thalamus/Core/Memory integration or Bliss algorithm is claimed.

Memory Pain/Bliss semantics remain unchanged. Stream-to-Memory selection/ownership/evidence encoding, experience formation/Manager placement, native Salience Agent-time integration, transport/wire/reliability and unrelated global review questions remain OPEN. No automatic mapping or new cognitive decision is invented. The optional case study exists in the requested location, is byte-identical and has valid file references; its old packaging limitation remains a historical observation rather than active authority or new reproduction.

## Exact change scope and version-control plan

No production Python, package metadata/dependency declaration, package version, current regression source or historical audit/research file is changed. Only the active architecture specification is modified, and new release evidence/reports plus the consolidation report are added. Four dedicated envs are created outside source repositories. The initial contracts working tree already had5uncommitted prerequisite files; these are preserved and identified separately for owner review. The detector simplification and design/case study are already in the current repository HEADs; no attempt is made to recommit them as new work.

[Proposed commit plan](release-preparation-rev1/commit-plan.md) and commit-plan.json provide repository-specific messages, exact intended paths, dependencies/breaking interfaces and evidence. Suggested order is contracts prerequisites → scoped architecture consolidation → detector release verification evidence. No staging, commit, tag, package publication or push occurs. Binary distributions/dependency wheels/envs/copied build trees are kept locally and explicitly excluded from the plan.

## Separate readiness verdicts

'''+table(['Area','Verdict'],[
('Architecture compliance','Approved D01–D15 retained; no redesign'),('Source implementation','VERIFIED UNCHANGED against simplification fingerprints'),('Packaging','PASS wheel+sdist builds/installations and independent sdist rebuild on tested platform'),('Installed runtime correctness','PASS24contracts/23current/20audit probes in each clean runtime env; public smokes'),('Numerical correctness','PASS full installed40s analytic fixture and full5s stress'),('Resource boundedness','Existing structural proof applies to identical code; installed resource tests/stress retention pass; not an OS reservation'),('Standalone real-time readiness','QUALIFIED: historical representative target met; new smoke variable, tail/headroom/one-frame/concurrent-runtime limits remain'),('Architecture documentation consistency','Scoped local contradictions resolved; historical revisions and unresolved Memory/global/interface questions explicit'),('Version-control finalization','Review-only exact plan ready; prerequisite dirty contracts require owner review; no stage/commit'),('Downstream integration','NOT IMPLEMENTED / OUT OF SCOPE; state-to-Memory remains OPEN')])+'''
Packaging is verified on CPython3.14.2/Windowsx64 with NumPy2.4.6. Source syntax remains compatible with declared Python>=3.11; other supported interpreter/platform combinations are not executed here. No unrestricted production/public-release readiness is claimed.

## Integrity and artifacts

Fresh baseline covers1528pre-existing files across10repos, exact HEADs/staging/status, environment, metadata and source fingerprints. Integrity verifies all pre-existing files unchanged except the explicitly authorized active architecture document. Excluded repositories, original simplification evidence, case study, historical design/audit/research and existing user changes are preserved. HEADs/staging remain unchanged. Host build/test packages remain absent and original host NumPy remains2.4.6. All installations target newly created isolated envs; no existing development environment or OS/security/power setting is modified.

See [evidence README](release-preparation-rev1/README.md), [artifact inspection](release-preparation-rev1/distribution-inspection.json), [installed paths/hashes](release-preparation-rev1/installed-production-hashes.json), [integrity](release-preparation-rev1/integrity-verification.json) and the final evidence manifest. This task ends with owner review materials; no Bliss design or downstream work is started.
'''
report_path.write_text(polish(summary),encoding='utf-8')
# Exact commit paths: never propose generated binaries or copied build projects.
exclude={'dist','rebuilt','wheelhouse','projects','extracted','source','__pycache__'}
paths=[]
for p in BASE.rglob('*'):
    if not p.is_file() or set(p.relative_to(BASE).parts)&exclude:continue
    if p.suffix not in ('.py','.md','.json','.log','.xml') and p.name!='.gitignore':continue
    if p.name=='runtime_fixture.py' and 'runtime-results' in p.parts:continue
    paths.append(str(p.relative_to(ROOT/'FAR.local-affect-detector')).replace('\\','/'))
paths += ['docs/audit/audio-pain-detector-packaging-and-release-preparation-rev1.md',*['docs/audit/release-preparation-rev1/'+n for n in ('README.md','commit-plan.md','commit-plan.json','evidence-manifest.json','artifact-verification.json')]]
plan=[dict(order=1,repository='FAR.contracts',message='feat(contracts): add sensory envelopes and scalar affect states',paths=['README.md','src/far_contracts/__init__.py','src/far_contracts/detector.py','src/far_contracts/sensory.py','tests/test_sensory.py'],dependencies=['Existing contracts HEAD '+baseline['repos']['FAR.contracts']['head']],breaking='Retires experimental LocalPain/LocalBliss occurrence interfaces in favor of scalar states; incorporates pre-existing sensory foundation, not changes authored by packaging task.',evidence=['24installed contract tests','23detector/20audit probes','verified contracts wheel/sdist'],note='All5paths were dirty/untracked before this task; exact inclusion is proposed for owner review, not assumed newly authored or staged.'),
dict(order=2,repository='FAR.intellectual-artifacts',message='docs(architecture): consolidate approved scalar local affect boundary',paths=['FAR-architecture-and-design-specification.md','FAR-local-affect-architecture-consolidation-rev1.md'],dependencies=['Existing approved simplification design already in HEAD '+baseline['repos']['FAR.intellectual-artifacts']['head'],'Contract semantics in proposed commit1'],breaking='Documentation reflects already approved local interface retirement; no new cognitive decision.',evidence=['documentation-changes/conflicts JSON','unchanged historical/case-study hashes']),
dict(order=3,repository='FAR.local-affect-detector',message='test(release): verify isolated wheel and sdist installations',paths=sorted(set(paths)),dependencies=['Proposed FAR.contracts commit1','Architecture clarification commit2','Simplified detector already committed at '+baseline['repos']['FAR.local-affect-detector']['head']],breaking='No new runtime API or algorithm change; evidence applies to existing simplified code.',evidence=['2wheel+2sdist builds','2sdist rebuilt wheels','installed24/23/20 suites in2envs','full40s and240000frame fixtures','fresh integrity baseline'],excluded=['dist/','rebuilt/','wheelhouse/','projects/','extracted/','source/','all dedicated venvs','unrelated repository changes'],note='Exact text-only paths listed. No generated binary distributions are proposed or staged.')]
save('commit-plan.json',dict(proposed_only=True,staging_executed=False,commits=plan,versions_tags_publication='not authorized and not performed',other_dirty_repositories='baseline status retained; not included'))
body='# Proposed commit plan — review only\n\nNo git add, commit, push, tag or publication has been performed. Existing HEADs/staging remain unchanged. The verified FAR.contracts foundation is still dirty from preceding authorized work; review it before committing. The detector refactor/design/case study are already committed in their current HEADs and are not replayed. Keep generated binaries and environments local.\n\n'
for c in plan:
    body+=f"## {c['order']}. {c['repository']}\n\nSuggested message: `{c['message']}`\n\nDependencies: {'; '.join(c['dependencies'])}.\n\nBreaking/API scope: {c['breaking']}\n\n{c.get('note','')}\n\nExact intended paths:\n\n"+'\n'.join('- '+x for x in c['paths'])+'\n\nEvidence: '+', '.join(c['evidence'])+'.\n\n'
(BASE/'commit-plan.md').write_text(body,encoding='utf-8')
readme='''# Release preparation evidence — revision1

Packaging/consolidation only. Production source and metadata/dependencies/versions are unchanged. Both wheels/sdists build; clean installed and rebuilt-sdist runtime tests pass. No editable installs, global package changes, source-path fallback, commit/push/tag/publication, Bliss algorithm or downstream integration.

## Evidence map

- baseline.json/source, initial-source-verification.json: fresh10repo/1528file baseline, HEAD/staging/status/environment and simplification fingerprints. The original fingerprint index includes source egg-info; installed payload comparison intentionally excludes generated metadata.
- dependency-plan.md, bootstrap-commands.json, install-build-tools.log: plan before install and initial sandbox DNS failure. build-install-report-approved-network.json records the successful approved normal-network installation. Subsequent build/installed env dependencies resolve offline from wheelhouse. Environment-inventory.json records all exact versions and isolated pyvenv.cfg/host checks.
- build-commands.json and logs: isolated project snapshots,2wheel+2sdist builds, installs,2independent sdist wheel rebuilds and pip check. distribution-inspection.json/rebuilt-inspection.json list every member/hash/metadata. sdist-reproducibility.json compares content/metadata/dependencies, not zip timestamps.
- installed-commands.json/runtime-results: Python-I noneditable installed24contract/23current/20reviewer-authored probes for each artifact set; JUnit files, sys.path/cwd/versions/import hashes. Public API smokes pass. Current detector tests are23top-level plus15passing subtests; pytest9.2 raw aggregateXML38 is not38distinct tests. The copied sensitivity example is test-only.
- harness-adaptations.json/runtime-tests: copies of current tests and historical fixture/audit code with only checkout source-path insertions removed and installed-path guards added. Original historical files are unchanged. Independent runtime probe bodies remain reviewer-authored; current packaging agent executes them, not a newly independent reviewer.
- installed-production-hashes.json: all12production payload files match original audit in both clean runtime envs. python-support.json: declared>=3.11/static syntax, installed execution3.14.2Windowsx64 only.
- runtime-results/installed/long-exposure.json and stress.json: full1920000frame/125320evaluation analytic exposure and full240000individual-frame/15653evaluation stress within declared240s budget. No threshold/cadence/resource changes. Rebuilt wheels have identical production bytes and repeat regressions/smoke; a second fullstress execution is not claimed.
- throughput-summary.json, diagnostic-*.json: one-shot installed1/2/4channel smoke separate from historical paired measurements; same-env3pair source/installed diagnostic after initial slower observations. No packaging-specific material difference found; environmental cause remains unresolved.
- architecture-before.md, documentation-changes.json, documentation-conflicts.json, source-review.json: exact active-document changes and approved authority; historical sources stay immutable. State-to-Memory/global/interface questions remain OPEN. Optionalcase study exists unchanged and references resolve.
- commit-plan.md/json: exact repository paths/messages/dependencies, proposed only. dist/rebuilt/wheelhouse/projects/extracted/source and all venvs are excluded from source-control plan and locally ignored. Built artifacts remain available locally.
- integrity-verification.json/final-fingerprints.json/evidence-manifest.json: all previous files preserved except authorized active architecture document; production/metadata/HEAD/staging unchanged. Manifest excludes itself.

## Reproduction

Existing interpreter C:/Python314/python.exe3.14.2; build backend setuptools.build_meta remains declared>=77. Exact tools: setuptools84.2.1,build1.6.1,wheel0.48.0,packaging26.4,pyproject_hooks1.3.3,colorama0.4.6; runtime/test NumPy2.4.6,pytest9.2.0 and recorded transitives. venv pip25.3. New prefixes are outside source repos at C:/Users/xarma/Projects/FAR/.verification-envs/release-preparation-rev1/{build,installed,sdist-build,sdist-installed}; include-system-site-packages=false. No existing environment is reused.

Do not rerun creation/consolidation scripts over this sealed evidence. Use a separate workspace copy/fresh sibling evidence and fresh env prefixes at the same relative depth, with the recorded baseline production hashes. Build_verify.py snapshots Git-visible files except its own evidence directory; prepare_runtime.py adapts copies only; run_installed.py uses installed modules and writes per-env results. Scripts derive workspace ROOT by directory depth. Normal retrieval initially failed sandbox DNS; approved normal-network provisioning succeeded without changing policy. The local wheelhouse allows subsequent offline installations. Pin versions/hashes from reports when retrieving dependencies again.

Core command forms (full argv/cwd/returncodes are in journals):

```powershell
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/build_verify.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/prepare_runtime.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/run_installed.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/throughput_diagnostic.py
C:\\Python314\\python.exe -B FAR.local-affect-detector/docs/audit/release-preparation-rev1/inventory.py
```

Individual runtime commands use the selected venv Scripts/python.exe -I installed_suite.py ENV GROUP, or the guarded runtime_fixture.py long/stress/bench. Installed-I tests never add workspace production src. Throughput_diagnostic.py intentionally adds source paths only for its separately labeled source comparison; those runs are not installed-import verification. Actual Clock is a contract-compliant deterministic test Clock; no extra FAR implementation dependency is hidden.

Consolidate.py and consolidation_addendum.py record only previously approved documentation supersessions; release_report.py creates reports/plan/integrity and seal.py fingerprints final evidence. Original design/audit/research documents are never rewritten to retrofit results. No public-release or all-platform/concurrent-runtime readiness is claimed.
'''
(BASE/'README.md').write_text(polish(readme),encoding='utf-8')
save('verification-notes.json',dict(production_defects_found=[],harness_events=['Initial sandbox pip DNS failure resolved by approved normal retrieval.','Consolidation addendum required explicit UTF8 reading on Windows; no partial document write occurred on that failed attempt.','Inventory compares original host with normal user-site visibility, because baseline NumPy is user-installed; isolated venvs exclude it.','Generated source egg-info in old fingerprint index is not installed module payload; dist-info metadata is compared separately.','Pytest9.2 aggregate XML counts15successful unittest subtests in addition to23top-level detector tests; corrected parsing preserves raw logs/XML.'],historical_reports_rewritten=False,current_test_inventory=dict(contracts=24,detector=23,detector_subtests=15,independent=20)))
print('Release/consolidation reports and proposed commit plan written; integrity PASS',count,'files')
