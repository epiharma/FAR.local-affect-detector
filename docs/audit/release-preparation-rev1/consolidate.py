"""Apply only approved Local Affect supersessions to the active consolidated specification."""
import json,hashlib,re
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];repo=ROOT/'FAR.intellectual-artifacts';p=repo/'FAR-architecture-and-design-specification.md'
before=p.read_text(encoding='utf-8');assert not (BASE/'architecture-before.md').exists()
(BASE/'architecture-before.md').write_bytes(p.read_bytes());text=before;changes=[]
authority='[Local Affect simplification D01–D15](FAR.core/docs/design/FAR-local-affect-streaming-state-simplification-design-rev1.md)'
def change(old,new,reason,classification='Resolved by an approved superseding decision'):
    global text
    assert old in text,old[:100];text=text.replace(old,new,1)
    changes.append(dict(old=old,new=new,classification=classification,authority='Local Affect simplification D01–D15',reason=reason))
def paragraph(prefix,new,reason):
    old=next(x for x in text.split('\n\n') if x.startswith(prefix));change(old,new,reason)
change('| Revision | 2 |','| Revision | 3 |','Document consolidation revision only; package versions unchanged.')
change('| Consolidation date | 2026-12-07 |','| Consolidation date | 2026-12-09 |','Current consolidation date.')
change('| Change scope | Owner-approved architecture changes limited to FAR-EC-001/002/008; no implementation change, final architecture acceptance, commit or push |','| Change scope | Approved Local Affect D01–D15 consolidated alongside retained FAR-EC-001/002/008 scope; no new cognitive decision, integration, final architecture acceptance, commit or push |','New approved information boundary supersedes conflicting local clauses only.')
marker='### Navigation'
intro=f'''### Current Local Affect authority

This revision applies {authority}, approved on 2026-12-09. Its exact supersession matrix governs local affect where older P/LPB/FAR-EC-001 clauses conflict. LocalPainState and LocalBlissState are separate shared five-field scalar contracts; computational evidence is not part of them. The original source documents, prior audits and research case study remain historical records. The original Revision 2 corpus/validation census below is retained for traceability, not a claim that later authority is absent. Current scoped consolidation findings are in [the Local Affect consolidation report](FAR-local-affect-architecture-consolidation-rev1.md). Full architecture acceptance and unrelated review questions remain open.

'''
change(marker,intro+marker,'Identify scoped authority without promoting unrelated architecture or implementation evidence.')
change('| Sensory evidence interval | `started_at`, `ended_at` on a local signal describe its supporting sensory evidence, possibly across chunks and preceding detection; distinct from affect Memory occurrence points (§19) |','| Sensory evidence interval | Capture/evidence metadata belongs to raw sensory or modality-native Salience records and selected Memory encoding where applicable; LocalPainState/LocalBlissState have no evidence-interval fields (§9.3/§19) |','Remove generalized affect evidence field requirement; preserve sensory/native Salience roles.')
change('| Local Pain / Bliss detectors | Sensor-specific intrinsic raw-input affect detection; Local Bliss detects favorable sensory dynamics | Specialized, independently composed; immutable profiles and detector-defined state/aggregation; algorithms/repository boundary open |','| Local Pain / Bliss detectors | Independent intrinsic raw-input evaluation; shared scalar states and immutable profiles | Standalone Audio Pain implemented/verified with limitations; Audio Bliss algorithm unapproved/unimplemented; Thalamus/Core integration not implemented |','Distinguish verified standalone implementation from conceptual Bliss and integration.')
start=text.index('LPB-01–LPB-04 refine this');end=text.index('### 9.4 Historical affect formulas',start)
change(text[start:end],f'''#### Current shared affect state boundary — D01–D15

{authority} replaces the old positive-occurrence/provenance publication model. Local affect represents the current sensory evaluation, identity and actual determination time. Raw observations continue independently. Pain and Bliss remain independent primitives; Bliss is never inferred as the inverse or absence of Pain. FAR-EC-008 retains its approved conceptual favorable-dynamics meaning, but does not approve any Audio Bliss algorithm, thresholds or implementation.

FAR.contracts owns distinct frozen types with identical fields:

```python
@dataclass(frozen=True)
class LocalPainState:
    id: UUID
    sensor_id: UUID
    detector_id: UUID
    detected_at: AgentTimestamp
    intensity: float | None

@dataclass(frozen=True)
class LocalBlissState:
    id: UUID
    sensor_id: UUID
    detector_id: UUID
    detected_at: AgentTimestamp
    intensity: float | None
```

UUIDs and mandatory nonnegative strict AgentTimestamp are validated. Intensity is finite in [0,1] or None. None means no currently valid contribution is available; zero means available contributions aggregate to zero, without claiming every mechanism established absence. Missing/expired terms are excluded. Audio Pain preserves LPB-40 within each channel and the approved channel maximum. Every completed mechanism/channel evaluation publishes a distinct snapshot, including repeated unchanged values, without waiting for all mechanisms/channels. No public completeness class, lower/upper bound, contributor roster, source registration/context, evidence interval, source evidence or chunk projection is published. Legacy LocalPain/LocalBliss occurrence contracts are retired. Immutable identity is not a Memory node identity or automatic causal edge.

`detected_at` is the actual Shared Agent Clock reading at aggregate determination, before allocation, mandatory for positive, zero and None states. It is not capture, stimulus onset, return or delivery time. Capture metadata stays in the independent sensory stream; no mapping is fabricated.

The shared frozen `DetectorResultBatch[T]` contains `signals: tuple[T, ...]`, where T is one of the separate shared affect-state types. Empty batch means no completed evaluation; it differs from a None-valued state. Standalone AudioPainDetector preserves synchronous start/process/notify_discontinuity/close, external call serialization and exception-based operation failures with no returned partial successful batch. A failed close supports cleanup retry without replay. No callbacks, asynchronous publication, new timer or reconfiguration operation is introduced.

Only computationally necessary bounded state is retained: approved DSP lookback/schedules, current valid values/support, transient previous features, exposure E/observed endpoint, received cursors/current registration and active gaps. No exposure lineage, evidence union/projection, lifetime notification/completed-gap ledger or historical epoch set is required. Caller-retained state history is separate. Resource/coordinate/identity/input/output bounds and fail-stop guarantees remain; exact-history fees are retired. The approved acoustic profile, six computations, schedules and exact exponential exposure integration are unchanged.

Ordering is strict and forward-only per channel. Overlap/history rejects before mutation; complete forward missing ranges are classified before cursor advance. Known gaps up to and including 150 ms freeze E across missing time, longer gaps reset E; missing time is never integrated as silence. Unknown duration resets affected temporal context/E immediately; next valid ordered input establishes the starting boundary without another recovery notification. Other channels continue independently. Active gap facts merge/idempotently repeat until valid resume, when metadata is discarded. Historical notifications/refinements reject; no retrospective repair is attempted.

An epoch transition requires SensorDiscontinuity SOURCE_RESTART or SOURCE_RECONFIGURATION with explicit previous and next AudioRegistration. In the existing AudioDiscontinuityDetails, `registration` is previous/current and `next_registration` is next; transition gap coordinates must be None. Previous must match current, next must satisfy configuration/source compatibility, and every monitored channel participates in complete reset. Unknown-epoch chunks cannot authorize transition. Reset discards DSP/schedules/contributions/E/gaps/cursors while preserving logical IDs/profile/injected Clock/lifecycle. Producer guarantees unique acquisition identities; no history is retained to detect their reuse. Initial binding remains distinct from transition. These field details implement D10–D12, not a competing discontinuity standard.

Local affect states are not Memory Pain/Bliss nodes. Memory semantics are unchanged and state-to-Memory selection, evidence acquisition/encoding and recording ownership remain OPEN (§15/Q017/Q074). No automatic recording or requirement to reconstruct retired detector evidence follows. Core composition and Thalamus sensory routing still have their original ownership boundaries; using these contracts in them is not implemented by standalone verification.

''','Replace retired active local occurrence/schema/provenance/open-operation clauses with approved scalar/forward-only contracts.')
change('### 20.2 Approved independent Audio streaming behavior','### 20.2 Approved independent Audio Salience streaming behavior','Prevent applying Audio Salience reordering/learning/receipt policies to strict ordered Audio Pain.')
paragraph('TH-01–TH-09 approve a live gateway',next(x for x in text.split('\n\n') if x.startswith('TH-01–TH-09 approve a live gateway'))+' Local affect uses the shared scalar states in §9.3; provenance-preserving wrapping does not add computational evidence to those values. Thalamus integration with these states is not claimed implemented.','Preserve routing ownership, remove implied local computational evidence wrapping.')
anchor='## 14. Memory Architecture'
change(anchor,anchor+'\n\n**Local affect boundary:** LocalPainState/LocalBlissState streams (§9.3) are distinct from stored Memory Pain/Bliss nodes. All Memory fields, temporal predicates, weight/TTL and write semantics below remain unchanged. Selecting/coalescing stream states and supplying any selected Memory evidence payload are OPEN mapping/experience-formation questions; retired local detector evidence cannot be assumed available or mandated again.', 'Preserve Memory semantics while recording unresolved mapping instead of inventing a conversion.')
start=text.index('| Local Salience/Pain/Bliss evidence |');end=text.index('### 19.4 Recovery constraints',start)
change(text[start:end],f'''| Raw / native Salience evidence | Retain justified capture/source-local timing and mapping uncertainty in their own contracts | Native Salience Agent-time integration, wire schemas and selected Memory evidence encoding remain open |
| Local affect determination | Mandatory detected_at from Shared Agent Clock for positive/zero/None state; no public capture interval or computational evidence | Exact five-field Python types and synchronous batch are settled by D01–D15; transport binding remains open |
| Source chunk identities | Retained where required by sensory/native Salience contracts | Not fields or projections of local affect states |
| Memory occurrence | Existing SensorySnapshot capture interval and Pain/Bliss detection-point semantics unchanged | State-to-Memory selection/encoding/ownership and temporal eligibility implementation remain OPEN |
| Delivery | Raw, Salience and affect states travel independently; detection is not return/delivery time | Per-stream transport/reliability and concurrent runtime integration remain open |

{authority} supersedes only local affect evidence/publication clauses of FAR-EC-001 and affected P/LPB/CLK applications. Shared Clock lifecycle, capture mapping, raw evidence uncertainty, native Audio Salience revisions, Memory graph predicates/TTL and independent streams are preserved. No capture coordinates are fabricated. A valid local detected_at is independent of capture synchronization; it does not automatically authorize Memory persistence. The required metadata and selection policy for recording a stream state remain OPEN rather than being inferred from absent provenance fields.

```mermaid
sequenceDiagram
  participant Sensor as Independent raw stream
  participant Detector as Local affect detector
  participant Clock as Shared Agent Clock
  participant Caller as Synchronous caller
  Sensor->>Detector: Ordered source-local samples
  Detector->>Detector: Complete mechanism evaluation and aggregate valid subset
  Detector->>Clock: Read actual determination time
  Clock-->>Detector: detected_at
  Detector->>Caller: Successful batch of scalar states after remaining operation work
  Note over Detector,Caller: No public computational provenance; no partial successful failure batch
```

The diagram distinguishes actual determination from successful external visibility. It selects no network protocol, Memory conversion or integration service. Core supplies a read-only Clock; the Clock does not synchronize streams. Thalamus has no cognitive temporal-integration or history-store role. Audio Salience's bounded reordering/interval/revision rules in §20.2 are specialized to Salience; Audio Pain instead follows strict per-channel ordered input and active-only recovery in §9.3. Physical acquisition and full runtime integration remain outside standalone verification.

''','Scope older temporal/provenance requirements to raw/native Salience and Memory, while applying mandatory scalar determination time to local affect.')
start=text.index('**Architectural principles resolved; implementation contracts remain open.**',text.index('### R1 —'));end=text.index('<a id="conflict-memory-generation">',start)
change(text[start:end],f'''**Approved temporal principles, with local affect scope superseded by D01–D15.** FAR-EC-001 still preserves Shared Agent Clock detection time, capture/detection/delivery distinctions, independent streams, raw/native Salience evidence and existing Memory temporal/graph/TTL rules. {authority} now fixes the local affect five-field state and synchronous operation/batch contract, removes public computational provenance/evidence intervals/chunk projections and replaces old positive-only occurrence publication with available-valid-subset scalar snapshots.

**Remaining OPEN:** native Audio Salience Agent-time integration/revision timestamps, capture mapping/uncertainty and wire schemas, per-stream guarantees, selected experience evidence encoding, state-to-Memory mapping/selection/ownership, Memory write ordering/late persistence and emission-density effects on recording. None is solved by reinstating detector lineage or automatically persisting every state. Memory Pain/Bliss semantics are unchanged. Bliss dynamics remain conceptual under FAR-EC-008, with no Audio Bliss algorithm approval or implementation. No new adapter assignment, cognitive routing decision, revision policy, retrospective graph repair or experience manager is selected.

''','Resolve closed local API issues and leave exact unresolved Memory/Salience/transport decisions OPEN.')
# Amend active register applications while retaining original IDs and source titles.
notes={
'P-05':'D03/D04/D14 replace positive occurrences with scalar state snapshots; identity/immutability preserved.',
'P-06':'D01–D05 remove chunk-bound affect publication; raw capture metadata is independent.',
'P-07':'D01–D03 preserve identity but retire affect computational traceability.',
'P-08':'D05 mandates determination time; local affect evidence intervals removed; Memory unchanged.',
'LPB-03':'D02/D08/D10 bound computational state and remove historical evidence/epoch ledgers.',
'LPB-04':'D03/D04 retain finite [0,1], add None and available-zero semantics.',
'LPB-05':'D04/D14 require every completed evaluation including zero/repeated states; positive-only retired.',
'LPB-06':'D03/D05 replace local affect intervals with mandatory detected_at.',
'LPB-07':'D01–D03 retain three identities and remove computational provenance/chunk projection.',
'LPB-10':'D05 preserves actual determination time; raw mapping remains separate, no affect interval.',
'LPB-13':'D14 settles synchronous immutable generic batch for local affect; transport integration remains open.',
'LPB-14':'D05 preserves actual Shared Clock determination for all values, no public evidence times.',
'CLK-13':'Raw unsynchronized capture rules retained; local scalar state has no provenance fields; Memory mapping OPEN.'}
lines=text.splitlines(True)
for i,line in enumerate(lines):
    cells=line.strip().split('|')
    if len(cells)>7 and cells[1].strip() in notes:
        key=cells[1].strip();old=line
        cells[3]=' Approved under D14 ' if key=='LPB-13' else ' Partially superseded for local affect '
        cells[6]=' '+notes[key]+' See §9.3 and approved simplification matrix. '
        lines[i]='|'.join(cells)+'\n';changes.append(dict(old=old,new=lines[i],classification='Resolved by an approved superseding decision',authority='D01–D15',reason='Update active application without altering historical source record.'))
text=''.join(lines)
questions={
'Q011':'Stable logical sensor/detector identity across runs and state-to-Memory identity/selection remain OPEN; computational provenance collection validation is retired for local affect.',
'Q012':'Local Pain cadence/valid-subset aggregation and repeated states are settled by D04/D14. Episode selection/coalescing and recording-density effects remain OPEN.',
'Q013':'The local affect Python state schema is finalized in §9.3. Native Audio Salience Agent-time/revision integration and cross-process transport schemas remain OPEN.',
'Q014':'Raw/native Salience capture mapping and selected Memory evidence encoding remain OPEN. Local affect publishes only detected_at, with no computational evidence interval.',
'Q015':'D14 settles synchronous immutable DetectorResultBatch and Audio Pain start/process/notify_discontinuity/close. Downstream transport bindings remain OPEN.',
'Q016':'D08–D13 settle Audio Pain strict ordering, active gaps,150ms/unknown recovery and explicit epoch reset. Other modalities and downstream interfaces remain OPEN.'}
lines=text.splitlines(True)
for i,line in enumerate(lines):
    key=next((k for k in questions if line.startswith('| '+k+' ')),None)
    if key:
        cells=line.strip().split('|');cells[2]=' '+questions[key]+' ';cells[3]=' Approved simplification D01–D15; retained sensory/Memory boundaries ';lines[i]='|'.join(cells)+'\n';changes.append(dict(old=line,new=lines[i],classification='Resolved by an approved superseding decision; residual question OPEN',authority='D01–D15',reason='Do not present settled affect fields/cadence as still undecided.'))
text=''.join(lines)
change('## 29. Architectural Decision Register','## 29. Architectural Decision Register\n\nCurrent Local Affect applications are amended by D01–D15 (§9.3 and its approved49-LPB/Gate supersession matrix). Original source IDs/titles remain for history; unchanged historical source approval does not reinstate superseded local evidence or positive-only clauses. No new architecture decision ID is assigned.','State register supersession scope explicitly.')
change('<a id="validation"></a>','<a id="validation"></a>\n\n**Historical Revision 2 validation snapshot:** The census/status statements below describe that consolidation pass. Current Local Affect corrections and open-boundary findings are verified in the [scoped consolidation report](FAR-local-affect-architecture-consolidation-rev1.md); later D01–D15 govern current local state contracts.','Preserve historical validation evidence without presenting old schema claims as current.')
p.write_text(text,encoding='utf-8')
save=lambda n,v:(BASE/n).write_text(json.dumps(v,indent=2),encoding='utf-8')
save('documentation-changes.json',dict(document=str(p.relative_to(ROOT)),before_sha256=hashlib.sha256((BASE/'architecture-before.md').read_bytes()).hexdigest(),after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),changes=changes))
print('Consolidated approved local affect scope:',len(changes),'recorded changes')
