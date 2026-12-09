"""Record current authority, source/dependency review and exact test migration."""
import ast,json,re,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
request=Path('C:/Users/xarma/.codex/attachments/4ab216d8-d75f-404a-8aac-084c814eb761/Pasted text.txt').read_text(encoding='utf-8-sig')
decisions=request.split('## 2. Authoritative Design Decisions',1)[1].split('## 3. Mandatory Source Review',1)[0]
review=[];titles={}
for path in (ROOT/'FAR.intellectual-artifacts').rglob('*.md'):
    if path.name.startswith(('DESIGN-23','DESIGN-24','DESIGN-26','DESIGN-27','DESIGN-28','DESIGN-29','FAR-local-pain-streaming','FAR-audio-pain-streaming','FAR-architecture-and')):
        text=path.read_text(encoding='utf-8');review.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        for n,title in re.findall(r'\| LPB-(\d+) \| ([^|]+) \|',text):titles[int(n)]=title.strip()
for path in (ROOT/'FAR.local-affect-detector/docs').rglob('*.md'):
    if path.parent.name in ('audit','research') or path.name=='implementation-verification.md':
        text=path.read_text(encoding='utf-8');review.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(BASE/'source-review.json').write_text(json.dumps(review,indent=2))
partial={3:'Private state retained only for computation; historical evidence forbidden.',4:'Unit magnitude preserved; None/zero scalar availability semantics replace positive occurrence restriction.',5:'Identity/repetition preserved; positive-only/chunk-trigger restrictions superseded.',7:'State/sensor/detector identity preserved; computational provenance removed.',10:'Actual Shared Clock detection time preserved; affect capture/evidence reference removed. Raw capture time unchanged.',13:'Synchronous immutable operation batches preserved; family becomes shared scalar state.',15:'Shared temporal primitives preserved; affect evidence intervals removed.',17:'Detector-owned gap recovery preserved; explicit acquisition transition added via existing notification.',18:'Detected and notified gaps retained; historical refinement/dedup removed.',19:'Actual terminal fragment evaluation retained; no provenance replay.',23:'Operation serialization/lifecycle preserved; scalar batch surface replaces local state batch.',24:'Technical batch/cognitive separation retained with shared generic batch.',31:'Typed source-local evidence remains available as shared sensory metadata; affect dependency publication retired.',32:'Generic discontinuity envelope preserved; previous/next registration variant added; active-only gap semantics.',36:'Immutable modality sensory representation retained; affect becomes scalar state.',37:'Strict shared capture-time validation retained; affect hull/uncertainty aggregation removed.',44:'Power response formula preserved; positive-only output clause superseded.',46:'Adaptive/change/positive suppression superseded by every-evaluation zero/repeated states; actual detection time retained.',47:'150ms boundary/freeze/reset preserved; history/refinement ownership superseded; unknown immediate reset/resume.',48:'Shared sensory/Clock/error/lifecycle primitives preserved; old local occurrences/provenance batches replaced.',49:'Standalone scope/DSP verification retained; exact historical evidence acceptance superseded by bounded computational-state checks.'}
superseded={6:'Affect chunk-bound intervals replaced by one mandatory actual determination timestamp.'}
rows=[]
for n in range(1,50):
    status='PARTIALLY SUPERSEDED' if n in partial else 'SUPERSEDED' if n in superseded else 'PRESERVED'
    note=partial.get(n,superseded.get(n,'Preserved as amended by later approved streaming Gates; no new cognitive integration or Bliss algorithm.'))
    rows.append((f'LPB-{n:02}',titles.get(n,'Earlier approved requirement'),status,note))
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for h in headers)+' |']+['| '+' | '.join(str(x).replace('|','/') for x in r)+' |' for r in rows])
matrix=table(['Requirement','Historical subject','Classification','Exact scope'],rows)+ '\n\n'+table(['Gate','Classification','Preserved / superseded scope'],[
('A','PRESERVED','Every evaluation progressive synchronous publication; no coalescing.'),('B','PARTIALLY SUPERSEDED','Frozen state identity/actual Clock kept; all fields replaced by exact five-field shared scalar shape.'),('C','PARTIALLY SUPERSEDED','Validity, support, LPB40/channel max kept; unknown bounds/completeness replaced by valid-subset scalar.'),('D1','SUPERSEDED','Mandatory exact exposure lineage and finite-history retention removed; numerical E integration/recovery retained under Gate E.'),('D2','PARTIALLY SUPERSEDED','Anchored active-gap qualification and F01/F02 contradiction safety kept; lifetime aliases/notification ledger retired.'),('D3','PARTIALLY SUPERSEDED','UNSYNCHRONIZED initial raw capture scope kept; no affect evidence interval or context.'),('E','PRESERVED','Six contributors, intrinsic numerical profile, windows/hops, exact exposure ODE and RT targets remain unchanged.'),('Memory state mapping','DEFERRED','Local states are not Memory Pain/Bliss; no conversion or schema change.'),('Bliss detection / downstream integration','NOT APPLICABLE','Contracts only; algorithms and runtime integration expressly excluded.')])
design='''# FAR local affect streaming state simplification — revision 1

Status: APPROVED owner decisions 01–15, supplied 2026-12-09. This revision supersedes only the clauses identified below. Historical documents/evidence remain unchanged. No withdrawn numerical proposal is revived. Consolidated architecture text remains historical pending consolidation against this explicit supersession record; no downstream implementation is authorized.

## Motivation and authority

Cognitive affect carries the current sensory evaluation result, identity and actual detection time. Raw sensory data remains independent. Computational provenance, explanatory history and public mechanism details are removed. Numerical pain computation and the intrinsic profile are preserved. The following owner decisions are reproduced as supplied; they take precedence over older LPB/Gate clauses.

'''+decisions+'''
## Exact implementation contract

FAR.contracts owns separate frozen LocalPainState and LocalBlissState, each exactly `(id: UUID, sensor_id: UUID, detector_id: UUID, detected_at: AgentTimestamp, intensity: float | None)`. Strict nonnegative integer timestamps reject bool/float/None. Numerical intensities reject bool/nonfinite/out-of-unit values; None is available only as unknown state. UUIDs are validated on construction. No affect discriminator is added. DetectorResultBatch[T] has exactly immutable `signals: tuple[T,...]`; runtime validation requires a homogeneous Pain or Bliss family, consistent with one T. Empty batch is no completed evaluation; a None-valued state is an actual completed assessment without any valid contribution.

AudioPainDetector preserves constructor configuration and start/process/notify_discontinuity/close synchronous lifecycle. Each returns DetectorResultBatch[LocalPainState]. No separate reconfiguration/reset/poll/timer/callback is added. Every completed evaluation emits a new identity and a Shared Clock reading at aggregate determination, before allocation. Include only supported contributions, integrate each channel by LPB40 and take channel maximum. No valid values means None; an available zero means zero, without waiting for other channels/mechanisms. Mechanism timestamps/roster remain private and are not published.

## Computational state and resource ownership

Per-channel state is a bounded sample lookback, received cursor, run origin, six schedule steps, transient previous (level, midpoint), exposure scalar and last observed endpoint, current valid contribution values/support endpoints and active gap coordinates/reset classification. LEVEL/FREQUENCY/CONCENTRATION/SHARPNESS retain only approved raw windows; TRANSIENT adds previous feature values; EXPOSURE retains current E and observed integration endpoint. Exact window/hop/profile code is preserved. No raw source UUID index, evidence tuple, lineage, union, chunk projection, lifetime notification ledger or historical epoch set is retained. The immutable current registration replaces its predecessor on transition. Producer guarantees unique epochs; the detector cannot detect reuse without forbidden history.

Resource limits retain max_channels/input duration/raw lookback/states per operation/logical bytes/identity UTF8/integer bits/frequency knots. Remove only max_retained_chunk_records/max_retained_source_spans/max_discontinuity_ids/max_batch_span_references, whose targets no longer exist. Logical charging includes raw list elements at 64 bytes, lane reserves at4096 plus32 integer widths, private contributions at512 plus2 integer widths, output states at512 plus configured integer width, fixed32768, current Unicode registration charge, FFT scratch96*fft+64*window. Allocation failure after mutation remains fail-stop. Limits are logical admission bounds, not RSS. Caller-retained output history is separate. Bounded owner metadata does not promise infinite numeric coordinate width; explicit integer limits remain.

## Forward-only source and active gaps

Received cursors are per channel and differ from maximum completed evaluation frontier. Reject overlap/reordering before mutation. Classify the entire forward missing range before cursor advance. Do not fabricate samples or integrate missing time. Actual valid exposure terminal fragments are finalized before ordinary gap recovery. Known gaps up to and including150ms freeze exposure across missing time, longer gaps reset it; DSP windows always restart. Unknown duration resets affected E/context immediately, and next valid ordered input establishes its origin. Other channels continue independently.

An active gap begins on a known/unknown notification, invalid samples or implicit missing range. Adjacent/overlapping ranges merge while unavailable; their total length determines recovery. Repeating already-known active facts is idempotent without lifetime ID storage. Clearing unavailable on the next valid region clears gap coordinates. Once resumed, old notifications/refinements reject even if another gap is active. Future notification anchors beyond received cursor reject. All channel checks finish before mutation. F01/F02 remain mandatory.

## Explicit acquisition transitions

Use the existing AudioDiscontinuityDetails: `registration` is previous; optional `next_registration` is next. SensorDiscontinuity SOURCE_RESTART/SOURCE_RECONFIGURATION require next_registration, and all other reasons prohibit it. For this transition variant all start_frame/stop_frame/gap_anchor_frame must be None: gap coordinates would be contradictory metadata. Ordinary known/unknown gap variants preserve their original strict coordinate rules. A transition identifies all monitored channels, previous exactly matches current, next is compatible and has a different acquisition identity for the same source. Initial source binds on first permitted observation; a transition requires an existing binding. An unknown-epoch chunk cannot authorize a transition. Stale previous or incompatible next rejects before mutation. `_bind(next)` resets all computational state without finalizing/transferring old exposure; logical IDs/profile/Clock/lifecycle persist. No retired epoch history is kept.

## Historical supersession matrix

'''+matrix+'''

## Acceptance and exclusions

All15 decisions, strict scalar constructors, private valid-subset aggregation/cadence, original numerical functions, current source ordering/active gaps/authorized epochs, F01/F02 atomicity, fail-stop/cleanup retry and resource bounds require current tests and independent review. Required experiments include full40s exposure/decay, complete240000-frame five-phase stress with declared finite budget, sustained bounded-state checkpoints, repeated gaps/epochs, fresh three-repeat CPU/wall timing, tail/process/delivery latency, profiling and allocation evidence. RTF alone is not concurrent-runtime readiness.

No Bliss algorithm, global affect/salience, Thalamus/Core/Memory integration, Memory schema/mapping, asynchronous publication, native backend, persistent provenance, history service, acquisition, dependency installation, commit or push is authorized. Packaging may use already available tools in isolation; absence of tools is reported rather than installed.
'''
target=ROOT/'FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md';target.write_text(design,encoding='utf-8')
(BASE/'supersession.json').write_text(json.dumps([dict(zip(('requirement','subject','classification','scope'),r)) for r in rows],indent=2))
# Search all actual dependencies, retaining references by category rather than treating docs as runtime.
pattern=re.compile(r'\b(LocalPain|LocalBliss|LocalPainState|LocalBlissState|AudioPainStateBatch|DetectorResultBatch|MechanismContribution|AudioEvaluationContext|AudioEvidenceSpan|EvidenceInterval|SensorDiscontinuity|AudioDiscontinuityDetails|max_retained_chunk_records|max_discontinuity_ids)\b')
deps=[]
for repo in ('FAR.contracts','FAR.local-affect-detector','FAR.clock','FAR.audio-salience-detector','FAR.thalamus','FAR.core','FAR.memory-core','FAR.intellectual-artifacts'):
 for path in (ROOT/repo).rglob('*'):
    rel=path.relative_to(ROOT);parts=set(path.parts)
    if not path.is_file() or path.suffix not in ('.py','.md') or parts&{'.git','.venv','__pycache__','packaging'}:continue
    text=path.read_text(encoding='utf-8',errors='replace')
    hits=[dict(line=i,text=line.strip()) for i,line in enumerate(text.splitlines(),1) if pattern.search(line)]
    if hits:
        category='production' if 'src' in parts else 'tests' if 'tests' in parts else 'research prototype' if 'research' in parts else 'historical audit' if 'audit' in parts else 'documentation'
        deps.append(dict(path=str(rel),category=category,hits=hits))
(BASE/'dependencies.json').write_text(json.dumps(deps,indent=2))
# Exact old assertion text, line and target retained for every migrated local test.
migration=[]
for path in (BASE/'historical-tests').glob('test*.py'):
    text=path.read_text();tree=ast.parse(text)
    for node in ast.walk(tree):
      if isinstance(node,ast.FunctionDef) and node.name.startswith('test'):
        for a in ast.walk(node):
          if isinstance(a,ast.Assert) or isinstance(a,ast.Call) and isinstance(a.func,ast.Attribute) and a.func.attr.startswith('assert'):
            old=ast.get_source_segment(text,a)
            retired=bool(re.search(r'lineage|evidence|chunk_ids|\.mechanisms|assessment|lower_bound|upper_bound|_chunks|_gaps|_epochs|_notifications|AudioPainStateBatch|LocalPain\(|LocalBliss\(|_union|_spans|provenance|context|evaluated_at',old or ''))
            migration.append(dict(file=path.name,test=node.name,line=a.lineno,old_assertion=old,status='SUPERSEDED' if retired else 'PRESERVED INTENT / REPLACED ASSERTION',authority='D01–14' if retired else 'D15 preserves DSP/lifecycle/ordering',new_assertion='test_simplified.py + independent/audit.py + verify.py equivalence/long/stress',reason='Public computational provenance, old completeness, implicit epochs and historical ledgers retired; current tests use scalar/active state.' if retired else 'Original computational/safety behavior checked against frozen baseline or independent oracle under new public shape.'))
migration.extend([
 dict(file='FAR.contracts/tests/test_sensory.py',test='test_occurrences_remain_strictly_positive',old_assertion='for value in (0,-1,True,math.nan,math.inf): with self.assertRaises(ValueError): replace(p,intensity=value)',status='PARTIALLY SUPERSEDED',authority='D03/D04/D07',new_assertion='test_scalar_affect_states_allow_zero_and_none: zero/None accepted; -1/bool/NaN/infinity still rejected',reason='Zero is now a valid scalar state, not an invalid positive occurrence; unrelated invalid-value guards preserved.'),
 dict(file='FAR.contracts/tests/test_sensory.py',test='test_occurrences_remain_strictly_positive',old_assertion='with self.assertRaises(ValueError): replace(p,chunk_ids=(uuid4(),))',status='SUPERSEDED',authority='D01/D03/D07',new_assertion='test_exact_shared_shapes + retired exports absence + shared scalar batch validation',reason='chunk_ids and occurrence provenance are removed; the state has exactly the five approved fields.')])
(BASE/'test-migration.json').write_text(json.dumps(migration,indent=2))
print('Design, authority review, dependency index and assertion migration written')
