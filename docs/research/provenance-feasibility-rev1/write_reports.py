"""Generate research reports from the retained raw artifacts. No production writes."""
import json
import pickle
import statistics as st
from pathlib import Path
from common import BASE, ROOT, activate, save
activate()

def read(name):
    return json.loads((BASE/name).read_text(encoding='utf-8'))

def table(headers, rows):
    def cell(value):
        return str(value).replace('|', '\\|').replace('\n', '<br>')
    return '\n'.join(['| '+' | '.join(map(cell, headers))+' |',
                      '| '+' | '.join('---' for _ in headers)+' |']+
                     ['| '+' | '.join(map(cell,row))+' |' for row in rows])+'\n'

def num(v): return f'{v:.6f}'
def link(path, label): return f'[{label}]({(ROOT/path).as_posix()})'
S=read('research-summary.json')
P='FAR.local-affect-detector/'
IA='FAR.intellectual-artifacts/'
proposal=link(IA+'FAR.core/docs/design/FAR-audio-pain-streaming-state-implementation-proposal-rev1.md','streaming implementation proposal and approval updates')
arch=link(IA+'FAR-architecture-and-design-specification.md','consolidated FAR architecture')
contracts=link(P+'src/far_local_affect_detector/contracts.py','current state contracts')
sensory=link('FAR.contracts/src/far_contracts/sensory.py','shared sensory contracts')
detector=link(P+'src/far_local_affect_detector/detector.py','current detector implementation')
old=link(P+'docs/audit/audio-pain-detector-performance-optimization-rev1.md','previous optimization report')
memory=link('FAR.memory-core/src/far_memory_core/domain.py','Memory domain types')
snapshot=link('FAR.memory-core/src/far_memory_core/snapshot.py','Memory snapshot codec')
binding=link('FAR.thalamus/src/far_thalamus/audio_binding.py','Thalamus AudioBinding')

# Count positions, unique objects, unique values and scoped chunk identities separately.
corpus_stats=[]
for index,folder in ((read('corpus-index.json'),'corpus'),(read('dag-corpus-index.json'),'dag-corpus')):
    for item in index:
        name=item['name'];case=pickle.loads((BASE/folder/(name+'.pickle')).read_bytes());events=case['events']
        spans=[s for e in events for s in e['aggregate']]
        contributions=[s for e in events for _,v in e.get('contributors',()) for s in v]
        def value(s):
            r=s.registration
            return (r.source_id,r.session_id,r.epoch_id,r.clock_id,r.sample_rate_hz,r.channel_ids,s.chunk_id.int,s.start_frame,s.stop_frame,s.channel_ids)
        allspans=spans+contributions
        corpus_stats.append(dict(case=name,corpus=folder,versions=len(events),aggregate_positions=len(spans),contributor_positions=len(contributions),unique_input_span_objects=len({id(s) for s in allspans}),unique_input_span_values=len({value(s) for s in allspans}),scoped_chunk_identities=len({(s.registration,s.chunk_id) for s in allspans}),peak_aggregate_spans=max(map(lambda e:len(e['aggregate']),events)),parameters=item))
save('corpus-size-summary.json',corpus_stats)

fieldrows=[
('F1','id; sequence','Fresh assessment identity and per-instance ordering; not an episode, Memory UUID or causal edge.','Detector instance','Direct assessment metadata','Scalar eager; sequence ordered; persistent encoding association OPEN'),
('F2','sensor_id; detector_id','Logical source and evaluator identity, stable across this instance.','Sensor orchestration / detector configuration','Direct identity','Scalar eager; UUID value significant; cross-run registry/lifetime OPEN'),
('F3','context.registration; context.frontier_frame','Exact source/session/epoch/clock/rate/channel namespace and maximum processed evaluation frontier.','Source registration producer; detector frontier','Direct source context','Eager immutable registration; configured channel order retained; no conversion to Agent time'),
('F4','evaluated_at; detected_at','Actual aggregate assessment Clock reading; detected_at equals it iff lower bound > 0. Mechanism times are earlier separate reads.','Shared Clock owns time; detector samples it','Direct assessment/detection','Eager numeric Agent time; no source-frame inference; timeline association needed in external envelope'),
('F5','assessment; intensity; known_intensity_lower_bound; possible_intensity_upper_bound','Complete exact value vs partial/unavailable uncertainty. Partial lower bound zero is not explicit no-pain.','Detector, Gate B/C','Direct cognitive state','Eager scalars and status; zero/repeated states retained'),
('F6','mechanisms[].mechanism; channel_id; status; value','Complete configured contributor roster, independently supported values, including valid zeros.','Detector mechanism/channel lifecycle','Direct dependencies of aggregate value','Eager tuple currently; exactly one pair; public acceptance and emitter order distinguished'),
('F7','mechanisms[].evaluated_at; supported_until_frame; evidence_interval','Actual individual completion, exclusive source support bound and justified temporal mapping.','Detector + Shared Clock + admitted capture metadata','Direct contributor support','Eager metadata currently; no universal wall-clock TTL'),
('F8','source_evidence; AudioEvidenceSpan fields','Aggregate exact source ranges, channels and chunk identities for trigger and all VALID contributors, including nonwinning channels and zeros.','Detector owns selection/union; admitted source metadata owns coordinates','Direct aggregate dependencies; exposure/transient carry transitive history','Eager flat tuple required today; canonical emitter order; independent codec OPEN'),
('F9','mechanisms[].source_evidence','Exact evidence for each current VALID contribution; empty for non-VALID. Transient may include previous window.','Each mechanism; aggregate checks coverage','Direct per-contributor dependency; can include historical dependencies','Eager flat tuple today; actual contributor source order must survive any replacement'),
('F10','EXPOSURE contributor evidence / private lineage','All required nonzero retained E dependencies, including subthreshold or decayed valid-zero response until approved reset.','Exposure computation; no Thalamus ownership','Transitive exact finite-session history','Published when currently VALID/trigger requires it; no hidden epsilon expiry; unique information grows'),
('F11','chunk_ids','Exact duplicate-free UUID projection of aggregate source evidence. Does not prove raw chunk retrievability.','Detector derives projection','Derived index over aggregate dependencies','Eager tuple today; emitter sorts UUID.int; constructor enforces set equality, not sortedness'),
('F12','evidence_interval','Justified capture-time hull and uncertainty; UNSYNCHRONIZED with None Agent endpoints when any required evidence unmapped.','Detector derives from admitted temporal facts','Derived temporal summary, not exhaustive provenance','Eager small record; no invented mapping; independent codec OPEN'),
('F13','AudioPainStateBatch.states / DetectorResultBatch.signals','Operation result family, immutable ordered output; local state batch distinct from positive occurrence batch.','Synchronous detector operation','Direct collection of assessments or occurrences','Eager tuple today; no partial successful batch on failure; not a new provenance identity'),
('F14','LocalPain / LocalBliss identity, chunk_ids, detected_at, evidence_interval, source_evidence, intensity','Generic positive occurrence with [strictly positive] intensity, unlike nullable/zero streaming state.','Corresponding local detector; shared contract validates','Occurrence source dependencies','Recursively immutable evidence; no replacement for Gate B state or Memory affect node'),
]
save('field-requirements.json',[dict(code=r[0],fields=r[1],purpose=r[2],semantic_owner=r[3],evidence_kind=r[4],representation=r[5],producer='AudioPainDetector except generic LocalBliss producer not implemented here',authority='Gate B/C/D approved for state semantics; current implementation supports concrete values; independent serialization and downstream access policy OPEN',lifetime='Immutable published metadata survives close/failure/reconfiguration/destruction; raw audio retrieval is a separate unapproved guarantee',consumers='See consumer-to-field matrix; per-component access/eagerness is not established by public field existence') for r in fieldrows])

# A cell classifies the stated NEED, not merely permission to carry the field.
consumerrows=[
('Thalamus sensory routing','U','U','A*','A*','U','A*','A*','U','U','U','U','U','A*'),
('Subconsciousness','I','A*','A*','A*','U','A*','A*','U','U','U','U','U','A*'),
('Sensory Integration','I','A*','A*','A*','U','A*','A*','U','U','U','U','U','A*'),
('Global Salience','I','I','I','I','U','I','U','U','U','U','U','U','U'),
('Global affect detection','P','P','P','P','U','P','U','U','U','U','U','U','U'),
('Consciousness','I','A*','A*','A*','U','A*','A*','U','U','U','U','U','A*'),
('Experience formation','I','A*','A*','A*','U','A*','A*','U','U','U','U','U','A*'),
('Experience Manager','P','P','P','P','U','P','P','U','U','U','U','U','P'),
('Memory recording adapter (not implemented)','I','U','I','A*','U','A*','A*','U','U','U','A*','U','A*'),
('Memory current Pain/Bliss node','S','U','U','S†','U','U','U','U','U','U','S†','U','U'),
('Infrastructure observability','I','I','I','I','I','I','I','I','I','U','U','U','U'),
('Current public construction / validation','S','S','S','S','S','S','S','S','S','S','S','S','S'),
]
consumerheaders=['Consumer','1 intensity','2 uncertainty','3 identity','4 assessment time','5 values','6 source coordinates','7 aggregate exact','8 contributors exact','9 exposure exact','10 immediate all spans','11 beyond detector','12 deferred access','Transport preservation']
save('consumer-requirements.json',dict(legend=dict(A='Explicitly approved at the stated level only',S='Supported by current implementation',P='Proposed architecture',I='Inferred possible use, not a requirement',U='Unknown / not specified'),columns=consumerheaders,rows=[dict(zip(consumerheaders,r)) for r in consumerrows],notes=['A* preserves approved provenance/time/uncertainty principles or selected experience evidence, not an approved request to enumerate every LocalPainState field.','S dagger current Memory intensity/time storage is an existing different node schema, not a supported LocalPainState mapping.','No A cell establishes immediate traversal of every evidence span. Unknown is not unnecessary.']))

architecture=f'''# FAR provenance architecture assessment — revision 1

Research date: 2026-12-09 (Europe/Warsaw). Status: **RESEARCH COMPLETE WITH EXPLICIT LIMITS; all new decisions OPEN or PROPOSED.** Production implementation is unchanged. This document and the [performance report](audio-pain-detector-performance-feasibility-rev1.md) are complementary.

## Executive assessment

Exact evidence availability is an approved producer guarantee. Immediate downstream enumeration of every span is not established by the reviewed cognitive or Memory architecture. The concrete Gate B API nevertheless requires eager Python tuples and validates their contents at publication. Replacing those fields with a root changes that API even if later enumeration returns exactly the same spans.

The strongest isolated prototype preserves original contributor order and canonical aggregate evidence through immutable dependency roots. On a detector-derived positive-history trace, evidence updates were about {S['dependency_dags'][4]['representations']['flat']['update_per_trace']/S['dependency_dags'][4]['representations']['dag']['update_per_trace']:.1f}× faster, while full aggregate access was substantially slower. It is a conditional improvement for consumers that seldom enumerate full evidence, not an end-to-end detector speedup. Ordinary persistent maps alone performed poorly on several real short-window traces. A root that references whole exposure versions handles validity transitions better than repeatedly deleting and restoring every history group.

Retain the current implementation as the production reference (candidate F) while the owner resolves consumer access and representation requirements. If deferred access is acceptable, a self-contained immutable graph is the best-supported next research direction. This does not approve a new contract, a provenance service, a native rewrite, a delivery protocol or integration.

## Authority and current implementation

The controlling sources are the {arch} (especially §§6, 9–15, 19/30), the approved temporal principles in the streaming-state design, and the final A/B/C/D1/D2/D3/E authorization updates in the {proposal}. Earlier BLOCKED text is read with those updates. DESIGN-27 LPB-29–40 and DESIGN-28 LPB-41–49 explain numerical/provenance foundations; their occurrence-only cadence does not override the later state stream. Withdrawn dot-generated numerical choices are not authority.

The [source review index](provenance-feasibility-rev1/source-review.json) records 26 reviewed document/code entries, fingerprints, historical mutation/phase records and 12 raw previous profiles. The six required historical reports/README and the existing 309-file optimization manifest were reviewed and verified. Existing accepted changes already include range indexing, canonical union/projection reuse, specialized validation, heap scheduling and scalar-key retirement. This assessment does not propose repeating them.

The {contracts}, {sensory} and {detector} are the actual current boundary. Every completed evaluation emits a distinct historical assessment, including explicit zero and repeated states. Independent mechanism schedules, progressive processing, completeness, actual timestamps, exact source dependencies, synchronous failure atomicity and approved finite-session exposure behavior remain the reference. `LocalPainState` is not generic positive `LocalPain`, and neither is a Memory `Pain` node.

The current source is fingerprint-identical to the end of the previous optimization phase. This task's baseline found the standalone repository **has HEAD `3ca205ad48b2e6677ce12de1b82596ef65d46ed4`**; its earlier unborn status is historical, not assumed current. All ten current repositories and staged/unstaged/untracked state were captured before experiments. See [baseline](provenance-feasibility-rev1/baseline.json).

### Current exact evidence meaning

An `AudioEvidenceSpan` contains a chunk UUID, complete immutable registration, half-open source frame range and channel tuple. Equality of chunk UUID alone is insufficient: source/session/epoch/rate/clock/channel scope must agree before scalar keys can be used. Source coordinates remain exact even when there is no justified Agent-time mapping. `registration.clock_id` names a source clock, not the Agent timeline UUID.

The aggregate includes the triggering evidence and all currently VALID contributor dependencies, including valid zeros and nonwinning channels. A valid-but-lagged evaluation can trigger an assessment without becoming a currently valid numerical term. Transient evidence can include previous-window dependencies. Exposure evidence can include the complete nonzero retained E lineage even while its response is zero. Non-VALID records expose no current numeric value/evidence; private history may remain for later permitted computation. Neither completeness nor provenance is an invitation to manufacture numeric zero from missing data.

Production `_union` enumerates canonical groups/ranges and reuses an existing immutable collection when possible. A public constructor accepts more forms than the emitter normally produces: distinct overlapping/adjacent spans and different tuple orders can be valid if duplicate, projection, scope and coverage invariants hold. It does not generally require canonical tuple order. Contributor evidence can be in source order. A replacement must specify whether it preserves original ordered values, canonical set semantics, or both. Default structural equality/hash of a tree is not current tuple value equality.

One documentary ambiguity remains **OPEN**: proposal §3.4 describes mechanism-enum then channel roster order, while current `_snapshot` builds channel then mechanism order. Processing tie order is a separate rule. This research preserves the actual emitter order and does not silently fix it or classify it as a new confirmed numerical defect.

## Field purpose, owner and guarantees

The following inventory covers every state field and the relevant shared/batch families. F1–F14 are report labels, not new fields or contracts.

{table(['Code','Fields','Purpose','Semantic owner / producer boundary','Direct or transitive','Eagerness / order / encoding'],fieldrows)}

For all published evidence-bearing records, Gate B approves frozen nested metadata with no release handle or writable audio view, valid after processing/close and never retrospectively changed. The actual immutable object graph also remains intact after detector failure, epoch reconfiguration, contribution expiry, reset, cache eviction and destruction if the caller retains it. That follows from immutable ownership and is exercised in the prototypes; it is not a promise that raw PCM or a live source can later be retrieved. No span owns raw samples. Source/Clock orchestration owns registration/timeline creation; the detector owns evidence selection and its current active indexes; callers own the lifetime of retained outputs. The Thalamus is not the owner of the historical evidence database.

Each field is eagerly present under the current API. No inspected approval requires every nested span to be read immediately by each consumer. Independent persistent serialization of these records has no approved complete codec/schema. A future codec must carry source scope, schema version, association integrity and Agent timeline context; `LocalPainState` currently contains numeric Agent timestamps without an explicit AgentTimelineUUID field. This task adds no field. A source-frame-only state cannot be converted into a synchronized Memory interval by guessing timestamps.

## Consumer requirements and lifecycle

Approved conceptual flow preserves parallel raw/local sensory streams through Thalamus to Subconsciousness/Sensory Integration. It does not chronologically merge independent streams into a single cognitive occurrence or make local alarms equal global salience. Core's legacy Brain/Ego/Consciousness/Subconsciousness execution path has been removed; the inspected runtime-composition document is a gated proposal and predates completion of the standalone detector. Searches found no current LocalPainState binding in Core or Thalamus. This establishes an integration gap, not permission to remove fields.

The {binding} is an **Audio Salience** adapter and uses `dataclasses.asdict` to detach native events. Generic Thalamus transport can carry opaque values, but that adapter is not proof of a pain-state field requirement. Applying recursive flattening to a new graph would discard sharing. A dedicated adapter/codec would need approval before claiming cross-process benefits. The [multi-stream boundary](../../../FAR.thalamus/docs/multi-stream.md) excludes cognitive interpretation and historical replay storage from Thalamus.

The matrix classifies the stated need, not merely whether a component could receive a field. **A** explicitly approved; **S** supported by current implementation; **P** proposed; **I** inferred possible use, not a requirement; **U** unknown. **A*** is an approved principle (preserve provenance/time/uncertainty or selected experience evidence), not approval for every exact field/access pattern of this new state. **S†** refers to the current different Memory node schema. Columns 1–12 are the requested consumer questions; identity maps F1/F2, timing F4/F7/F12, values F5/F6, source context F3, exact evidence F8–F11.

{table(consumerheaders,consumerrows)}

No A entry establishes immediate traversal of every span. Nor does U mean the evidence is unnecessary. The published contract validator currently needs complete flat evidence to establish duplicates, projection and contributor coverage; that is an actual eager consumer in the production path. Incremental proofs may reduce repeated checks only if they preserve public construction acceptance and cannot trust an attacker-controlled handle or mutable cache entry.

Sensory Integration is approved to preserve raw/local distinctions, provenance, uncertainty and time in representations; its detailed schemas, freshness rules, evidence access schedules and bounds remain open. Global Salience may use local signals as evidence but does not reduce to summing them. Global affect decomposition is proposed. Consciousness may receive bounded live subscriptions and retain local workspace experience copies beyond Memory eviction; that does not mandate saving every local assessment forever.

Experience formation and persistence are separate. Experience Manager is proposed; placement/write ownership remains unresolved. The {memory} currently supports versioned payload bytes for SensorySnapshot/Action, but Pain/Bliss contain only interval/intensity fields. The {snapshot} rejects additional Pain/Bliss payload keys. Consolidated §14/15 / FAR-EC-001 requires selected affect occurrence detection/evidence to be retained in payload, while its concrete encoding and mapping from this stream are open. This is a future architecture versus present schema gap. No automatic LocalPainState→Memory Pain conversion, event coalescing, arbitrary source-time mapping or change to Memory semantics is implemented here.

Infrastructure observability could inspect values, contributor states or evidence and retains current contract diagnostics; no approved observability requirement to materialize every history span per evaluation was found. Consumer-access scenarios in the experiments are hypotheses to compare, not measured cognitive traces.

## Current complexity and lower bounds

Use C channels, M mechanisms per channel (currently six), R completed evaluations, W source frames in a window, K distinct contributing chunks, S spans in a particular aggregate, H retained exposure-history spans. Let L be retained source index runs, t overlapping runs for a window, S_m one contributor's spans, N = trigger input positions + sum(S_m over included contributors), q changed chunk/channel groups, and D the number of drain boundaries. These auxiliary symbols prevent conflating frames, spans and chunks. Typical hash lookup bounds assume nonadversarial hash behavior; arbitrary collision worst cases can be worse.

{table(['Operation','Current optimized work','Space / sharing consequence'],[
('Source-window extraction','O(log L + t) range lookup plus typed output construction/validation; t can be O(W) with one-frame chunks. DSP is separately O(W) or FFT O(W log W).','O(t) new tuple references/spans when required. Indexed source metadata already avoids an all-retained-run scan.'),
('Contribution replacement','One lifecycle slot plus current evidence/record construction O(S_m) and validation; unchanged other immutable records reused.','Only changed record/window need be new; full public state roster still O(CM) refs.'),
('Expiration','Check support per roster O(CM) in snapshot path; replace expired records with empty current evidence.','Dropping current reference is O(1); final reference reclamation can be linear. Private E history can survive current contribution expiry.'),
('Aggregate union','Visit N input positions, bucket by channel/chunk, sort groups/intervals and merge. Conservative O(N log N); output size S.','O(N+S) scratch/references; existing exact tuple reuse can avoid an output copy but not all discovery/validation.'),
('Chunk projection','O(S + K log K) for emitter sorted UUID projection, with existing reuse.','O(K) references when rebuilt; same chunk across channels projects once.'),
('State validation','Duplicate/projection/scope/roster passes O(S + sum S_m + CM); actual lower-bound recomputation scans the whole VALID roster once per channel, O(C²M). Missing exact keys invoke indexed coverage with per-group sorts/scans.','Scratch keys/sets O(S+sum S_m+CM); no claim each constructor always performs worst fallback.'),
('Coverage fallback','Aggregate indexed by requested chunk/channel subsets, ranges sorted, then required coverage scanned; worst many subset patterns/ranges causes repeated work.','Rejects holes and foreign scope; scalar-key hit already avoids fallback.'),
('Snapshot publication','Bounds/roster O(CM), union/projection/validation above, UUID/Clock/scalars, batch append.','New header per evaluation; unchanged immutable nested records/tuples may be shared.'),
('Scheduling / resource checks','Heap is rebuilt at each drain boundary: O(D CM + R log(CM)), or O(CM + R_d log(CM)) within one drain with R_d evaluations. Per-evaluation accounting scans contributor slots O(CM), using len(tuple) O(1).','A one-frame input can cause many drains with no completed evaluation. Current output/reference fees remain logical bounds, not a heap profiler.'),
('Exposure extension','Flat lineage union considers old H plus current t and sorting/merging; no constant-time append guarantee.','New lineage tuples can share span objects; caller-held prior tuples retain duplicated references.'),
('Exposure reset','O(1) removal/replacement of the active reference; destruction can reclaim O(H) if otherwise unreferenced.','Old published versions remain valid and continue retaining their graph.'),
('Historical caller retention','Headers/rosters O(RCM), plus tuple references actually allocated across versions, plus unique evidence objects.','Not R times a deep copy: original spans/registrations/contributions/identical collections already share.'),
])}

Active producer storage includes O(CW) owned lookback samples, O(L) retained source runs (summed across lanes), current contributor tuple references/records, exact H history and chunk/epoch/gap/dedup metadata. These terms have separately enforced finite limits; W alone does not bound H or caller-retained outputs. Actual byte bounds also depend on identifier/integer widths and Python/container overhead.

For a *new* flat tuple of S elements, initializing S reference slots costs Ω(S) visits/writes and storage (about 8S reference bytes on this 64-bit interpreter before tuple header). This is not a copy of S complete span objects, and retaining the exact same tuple is O(1). Frozen public dataclass construction still rechecks invariants when called, even if its inputs share immutable objects. An internal certificate can avoid redundant internal work but cannot bypass a public validator without maintaining equivalent acceptance, rejection and resource guarantees.

For common chunks shared by C channels, K can stay fixed while S grows roughly C K. R also grows roughly C M for fixed duration, so repeated aggregate-position work can approach quadratic channel scaling. This is a workload relation, not a universal formula: independent source updates, lag, range merging and reuse alter it.

The [size artifact](provenance-feasibility-rev1/corpus-size-summary.json) distinguishes published aggregate/contributor *positions*, unique input span object identities, unique scoped span values and scoped chunk identities. Graph artifacts additionally count unique nodes/collection versions/leaf tuples. Published positions are not actual complete CPU traversals or allocations. Profiler counts establish real calls; tracemalloc measures additional tracked allocations; `process_memory` is process working set. Full JSON bytes are measured encoded output, not copied Python heap bytes. No metric is substituted for another.

Exact H distinct historical dependencies have an information lower bound that grows with H (and identifier/coordinate width). Structural sharing can remove repeated reference storage, revalidation and copies, but cannot make arbitrary indefinite exact history bounded under a fixed finite memory limit. Current D1 is finite-session retain-until-approved-reset-or-explicit-resource-failure. Caller-retained old versions can grow even after active reset. External storage moves bytes, lifetime, availability, fault and backpressure obligations; it is neither free memory nor authorization for a new subsystem. Epsilon eviction, unapproved summarization and evidence truncation remain excluded.

## Candidate representations and lifetime

### A — same API, further Python work

Remaining plausible work includes immutable object/coverage certificates internal to a construction, caching unchanged projection/roster portions, dirty-group union updates and carefully bounded source indexes. The existing state validator also recomputes each channel bound by rescanning the entire VALID roster; grouping valid values in one pass could remove its O(C²M) scan without changing mathematics, subject to exact acceptance/numeric tests. Scalar evidence keys already exist; any broader source-scoped key reuse must add to that work rather than repeat it. Each candidate must account for arbitrary valid public input forms, foreign scope, duplicates, coverage holes, cache invalidation, zero/unknown distinctions and failure atomicity. The existing public tuple boundary still imposes output construction when values change and validation remains measurable.

An isolated A1 retirement variant deletes obsolete `_chunks` keys in place instead of recreating its dictionary each trim. It passed the unchanged 69 regression checks, 14 independent checks and exact 3,573-state fixture comparison. Fresh median CPU improved modestly (mono 0.65625→0.640625 s; four-channel 4.0625→3.78125 s). Wall differences are noisier. A private capacity probe reveals the cost: after deleting all 10,000 entries, the variant retains a 294,992-byte dictionary whereas production shrinks to 64 bytes; logical chunk fees then count zero keys. This representation-level probe is not an admitted sensor trajectory and does not prove a whole limit violation, but it does invalidate any assumption that live-key fees automatically cover retained capacity. Bounded compaction/capacity charging needs proof before production consideration. A1 is not ready to adopt.

### B — native internals, same API

Native interval/index kernels can preserve the Python boundary, provided they accept the same coordinate domain or fall back exactly. A fixed uint64 backend cannot silently narrow arbitrary Python integer frames. Python references/tuples/dataclasses/UUIDs, boundary conversions and public validation remain unless an explicit equivalent implementation handles them. Exact kernel speed is not an end-to-end prediction. Native feasibility, build/load evidence, GIL and conditional Amdahl bounds are in the performance report. No language choice is approved.

### C — exact persistent collections

The research implements three structures: a scoped immutable AVL group map; a bounded overlay chain that compacts into a new exact base after 64 nonempty updates; and an immutable dependency DAG combining ordered contributor leaves with an indexed persistent exposure root. Supported factories check scope, channel/range/order/duplicate invariants; no unchecked public identifier is benchmarked against a validated state.

For the AVL, changing q groups costs roughly O(q log K) copied path nodes plus group interval validation. Lookup is O(log K) plus range query; arbitrary multi-channel subset coverage uses exact fallback. In-order full enumeration/materialization and chunk projection remain O(S) or more for sorted projection. Persistent union of many changed groups is not O(1). All retained versions pin reachable unique nodes, typically O(K + updates·log K) plus changed leaves in the simple append case. Deletion frees only unreachable nodes; caller versions are independent.

The overlay pays O(q) new layer data between checkpoints; query searches bounded depth plus base, while compaction costs O(K + accumulated changes). Older caller versions retain their own bases/layers. Checkpoint spikes and overwritten-value retention matter even if median handles are cheap. Its depth limit is a research representation parameter, not a new approved FAR limit.

For the dependency DAG, each version checks/composes O(CM) root references, validates changed ordered window leaves in O(t), and updates q exposure groups in approximately O(q log K) path work plus per-group ranges. Including/excluding an existing exposure root is O(1) per contributor; it does not inspect H. This does not make all version creation constant-time. A selected query visits children until a covering root is found (indexed exposure O(log K) plus ranges; flat window leaf O(S_m)); cross-child coverage can require complete materialization. Canonical union on demand still visits all included positions and sorts/merges; no O(S)-only bound is claimed for arbitrary overlapping children. Chunk projection/full serialization pay their full output costs. Old versions share reachable children/nodes but independently pin their unique changes.

Naive canonical group-diff corpora exposed a genuine modeling limitation: aggregate history disappears when EXPOSURE expires and returns at its later evaluation, without deleting private lineage. In the nonchronological-ID positive-history trace, 42 of 155 snapshots exclude a still-nonempty history. The final DAG toggles inclusion of a whole immutable root instead of deleting/reinserting H groups. It updates that root from the real exposure current-window input, preserves original contributor tuple order, includes trigger dependencies and computes canonical aggregate evidence on demand. It avoids history reconstruction when no new evidence arrives, but ordinary short-window leaf construction and metadata checks still cost work.

The earlier map corpus used monotonic chunk UUIDs and canonical group edits derived offline from complete production states. Derivation costs are recorded, not treated as free producer work. These experiments demonstrate collection behavior, not arbitrary contributor-order compatibility. The later DAG corpus uses a collision-free nonchronological UUID permutation and asserts both exact ordered contributor tuples and canonical aggregate equality. New root structural equality/hash, public constructor acceptance for noncanonical forms and complete state serialization still need explicit design; prototype equality alone does not establish a replacement public contract.

### D — separate cognitive header and exact evidence

A state header can hold a self-contained immutable root, compact direct evidence plus immutable dependencies, or an associated evidence record. A self-contained reachable graph can preserve availability after the producer dies without a global resolver. A UUID into a mutable detector cache cannot promise that lifetime merely by being immutable. Separate records require an immutable association key plus source/epoch/schema/timeline scope and atomic publication of a complete dependency closure. State identity, provenance-version identity, chunk identity and Memory identity are different namespaces.

Under current synchronous semantics, a successful batch exposes fully valid evidence. Letting a consumer act before evidence exists, returning a partial graph, or resolving asynchronously changes availability/atomicity and is **OPEN**, not an optimization detail. Missing/corrupt dependencies must fail explicitly; they cannot mean empty evidence or zero pain. An external resolver would require retention/pins, deletion policy, transaction/rollback, outages, crash recovery, quotas/backpressure, authorization and distributed consistency. No such service is implemented or recommended by default.

The prototypes use frozen object graphs with no mutable owner lookup. AVL and DAG JSON envelopes restore self-contained exact evidence, reject missing/foreign references and preserve large integers as decimal strings. AVL checkpoints share unique tree nodes across roots. The DAG codec shares leaf/aggregate identities but serializes each distinct exposure index as a full leaf; restore preserves evidence values/order but not index shape/query performance. Neither codec is an approved full state wire format or a durability service. A production schema needs limits, robust parser tests, timeline association, migrations and resource charging.

### E — public incremental delivery

Internal path sharing does not require public deltas. A public version/delta protocol adds parent dependency ordering, identity, atomic version assembly, replay/checkpoints, missing-parent recovery and consumer retention obligations. The offline evidence-map delta prototype accepts identical duplicates idempotently; rejects conflicting duplicates, missing/out-of-order parents; and restarts from a complete checkpoint. It does not model state header IDs/timestamps, transport acknowledgements, live late registration, durable storage or failure transactions. An unchanged evidence delta must never suppress a distinct approved zero/repeated assessment.

A late consumer needs an exact checkpoint and a retained suffix; a restarted consumer needs either its accepted parent or a fresh checkpoint. Missing deltas cannot silently yield a state. Producer/consumer retention, acknowledgements, checkpoint cadence, bound exhaustion and restart behavior must be specified. Thalamus's existing bounded live routing does not supply a historical replay database. Public E is a separate architecture decision even if C uses similar internal edits.

### F — preserve the reference and experimental limitations

F requires no representation/delivery migration and preserves all approved semantics. It retains measurable throughput, one-frame and finite-history limits. F is the present production posture during decision making, not approval to call it generally real-time ready.

### Lifetime and failure comparison

{table(['Transition','Current tuples / self-contained frozen research graph','Mutable resolver / public delta implication'],[
('close / detector destruction','Caller references preserve all metadata; no owner method required. Graph-only lifetime tested, including actual owner close/destruction.','Handle alone insufficient; durable or pinned backing closure required.'),
('fail-stop','Already returned values remain unchanged; current failed operation returns no partial successful batch.','Stage all changes before publication; failure cannot expose half a version. Native exceptions need same rollback/fail-stop translation.'),
('epoch / source reconfiguration','New registration/root; old roots retain old scope; no cross-epoch scalar-key union.','Namespace every dependency and checkpoint; reject stale or foreign parents.'),
('contribution expiry / exposure reset','Change which roots are current; old snapshots retain exact previous evidence. Reclamation depends on remaining references.','Expiry cannot delete evidence still promised to downstream versions.'),
('cache eviction','Self-contained outputs do not depend on cache; dropping cache only removes reuse.','Evicting authoritative resolver backing breaks availability without pins/approved retention.'),
('downstream historical retention','Caller pays its retained unique graph and version headers; producer active-history budget is separate.','Storage ownership, quotas, restart and backpressure must be explicit.'),
('cross-process transfer','Serialize a validated, versioned closed graph and timeline/source context. Pointer identity does not cross processes.','Ordering, deduplication, checkpoint consistency, wire validation and missing data policy required.'),
])}

## Decision comparison

Candidates can compose (for example C with native indexing, D with self-contained C), but their cost savings must not be added as independent speedups. The following comparison has no arbitrary scores.

{table(['Dimension','A Python / current API','B Native / current API','C Persistent exact','D Header + evidence','E Public deltas','F Preserve current'],[
('Measured evidence','A1 modest CPU gain, capacity caveat','NumPy bridge slower; custom DLL blocked','AVL/overlay mixed; DAG faster updates, slower full access','Self-contained graph/codec component only','Offline strict replay tests only','Current detector reproduced'),
('RT feasibility','Four-channel not reached','Uncertain; no custom measured RT','Conditional on access; no detector RT proof','Uncertain; header timing alone insufficient','Uncertain; delivery protocol unmeasured','Four-channel target unmet here'),
('CPU','Can trim redundancy; flat boundary remains','Kernel gains offset by Python/boundary costs','Incremental updates; query/enumeration deferred','Can decouple work only if semantics approved','Sender edits + receiver reconstruction/checkpoints','Known union/validation/container load'),
('Memory','Bound caches/capacity; refs still grow','Native buffers plus Python objects possible','Shared refs, added indexes, unique H remains','Graph pins or owned durable backing','Checkpoints, deltas and unacked versions','Current active fees and caller tuples'),
('Channels','R and aggregate size still scale','Lower constants; same data scaling','Root composition may avoid repeated cross-channel copying','Header still O(CM) if full roster','More independent updates/dependency order','Common workload can approach C² position work'),
('History','Flat lineage/validation still H-dependent','Lower constants, Ω(unique H)','Avoid repeated H copies; never bounded unique H','Separate retention owner; no deletion by implication','Exact replay history / checkpoints grow','Finite-session approved policy'),
('Exactness / public API','Unchanged acceptance required','Unchanged domain/errors required','New root type/equality/order must be approved','New association/availability contract','New reconstruction/transport semantics','Unchanged exact tuples'),
('Ownership / lifetime','Current immutable output owners','RAII/refcount/pins; no borrowed mutable memory','Self-contained versions survive owner; callers pin graph','Must choose graph vs resolver and guarantee closure','Producer/consumer retention responsibilities new','Existing self-contained values'),
('Failure atomicity','Keep operation fail-stop/no partial batch','Translate native errors; stage mutations','Incremental path errors and lazy allocations need policy','Atomic header+closure or new pending semantics','Atomic reconstructed version; gap failure explicit','Existing synchronous batch behavior'),
('Consumer complexity','Unchanged tuple use','Unchanged tuple use','Queries/iterators/materialization choices','Association retrieval and missing behavior','Parent tracking, buffering, restart/recovery','Current eager evidence available'),
('Serialization','No new production codec','Python wire shape still needed','Graph schema/checkpoint can share; full JSON pays S','Versioned closed envelope + timeline','Checkpoint + ordered delta schema','Flat tuples still require future codec'),
('Distributed deployment','Current integration open','ABI/platform support; no transport solved','Graph transfer loses pointer identity; validate closure','Distributed availability/retention/fault policy','Replay/late join/ordering/new state transactions','No new distribution decisions'),
('Implementation / maintenance','Moderate proof burden, local bounds','High boundary/ABI/error/thread burden','High correctness/index/resource burden','High schema/lifecycle burden','High protocol/recovery burden','Low new implementation; experimental limits persist'),
('Packaging','No new dependency assumed','Wheels/toolchain/platform/App Control concerns','Pure Python prototype; public schema migration','Codec and bindings new','Protocol and transport implementations new','No packaging remediation in this task'),
('Regression risk','Gap/coverage/duplicates/resource regressions','All A risks + overflow/ownership/native crash','Order/equality/coverage/pins/reclamation','Missing/misassociated/unavailable evidence','Missing/duplicate/reordered delta; suppressed states','Known limitations remain visible'),
('Approval required','Separate implementation authorization; no semantic waiver','Native experiment execution environment and implementation approval','New representation/API + proof/resource policy','Association/lifetime/atomicity/timeline/schema','Delivery/recovery/retention/callback semantics','No new architecture; no RT readiness claim'),
])}

## Proposed architecture decision register

No entry below is APPROVED. Required order is PRV-01 → PRV-02 → PRV-03/04 → PRV-05. PRV-06 can proceed as separately authorized research after measured cost targets are agreed; it does not depend on adopting C/D/E. Keep F during all decisions. A production implementation request must name the accepted decisions and validation scope.

### PRV-01 — consumer evidence access and observable value semantics — OPEN

**Current behavior:** Gate B publishes all flat fields atomically on every completed evaluation. **Problem/evidence:** eager union/validation dominates current CPU; no implemented cognitive consumer establishes all-span-per-state traversal. **Alternatives:** require immediate complete enumeration; require exact immutable availability with selected/deferred reads; split consumer profiles explicitly. Clarify contributor/roster order, arbitrary valid noncanonical tuples, tuple equality/hash and public constructor acceptance before replacing them. **Tradeoff:** simpler flat access vs lower update work with more expensive queries. **Required guarantees:** retain exact scope, trigger/zero/nonwinning/transient/exposure dependencies, cadence, times, completeness and no retrospective mutation. **Affected:** detector/contracts, future Thalamus/Core/Memory adapters, diagnostics. **Migration:** inventory actual consumers and codecs, preserve reference comparisons, no coercion of current types. **Validation:** access traces or explicit owner requirements; adversarial constructor/oracle tests; specify latency bounds by access pattern. **Recommendation (PROPOSED):** approve requirements first; investigate deferred exact roots only if full eager reads are unnecessary. **Uncertainty:** actual future cognitive workloads and ordering ambiguity remain unresolved.

### PRV-02 — evidence value representation and association — OPEN

**Current behavior:** nested exact tuples, no resolver, no external evidence identity. **Problem:** repeated historical materialization and cross-channel unions; isolated DAG update savings accompanied by full-read regressions. **Alternatives:** keep tuples; approved persistent ordered collections; header plus self-contained immutable dependency root; separately associated immutable records; resolver-backed IDs. **Tradeoff:** update/caller memory vs query cost, schema and ownership complexity. **Required guarantees:** exact canonical aggregate plus preserved contributor dependencies/order; validated closed immutable graph; source/epoch/channel qualification; no mutable backing required after publication. **Affected:** state/contracts/serialization and future bindings. **Migration:** version a new API explicitly; provide an exact current-tuple adapter and coexistence period; do not smuggle a lazy root into strict tuple fields or generic LocalPain. **Validation:** compare entire states with unchanged validators and mutation acceptance; query/codec/lifetime adversaries including huge coordinates. **Recommendation (PROPOSED):** self-contained typed roots as next research candidate if PRV-01 permits; avoid a new centralized service absent separate need. **Uncertainty:** production equality/hash, arbitrary accepted input forms and complete wire schema are not designed.

### PRV-03 — proof, failure and resource accounting — OPEN

**Current behavior:** checked public constructors, current logical byte fees, D1 finite exact history with explicit fail-stop limits; no partial successful batch. **Problem:** root construction can skip repeated visits but adds nodes/pins and later allocations; A1 retains uncharged dictionary capacity after key removal in the isolated probe. **Alternatives:** preserve all eager checks; reusable immutable proof certificates with equivalent public validation; independently bounded caches/compaction; resource charges for graph nodes/retained capacity/in-flight versions. **Tradeoff:** CPU vs proof complexity and conservative limits; reclamation and checkpoint spikes may affect latency. **Required guarantees:** remedial F01–F04 admission/coverage/duplicate correctness remains, no hidden loss, exception atomicity, public caller inputs still checked, explicit lazy-materialization failure behavior. **Affected:** detector/contracts, native boundary if selected, callers retaining versions. **Migration:** recalibrate charges without silently raising approved semantic limits; separate active producer, published batch and caller retention budgets. **Validation:** exhaustive adversaries plus graph/live-capacity bounds, fail injection, retained-old-version stress, full public adapters. **Recommendation (PROPOSED):** require a resource proof and failure contract before any A1 or root adoption. **Uncertainty:** end-to-end active limits and worst-case latency of a production graph are unmeasured.

### PRV-04 — durable/cross-process evidence ownership and Memory mapping — OPEN

**Current behavior:** immutable in-process metadata; no complete state codec, LocalPainState binding or approved stream-to-Memory conversion. **Problem:** current Memory Pain schema lacks evidence payload despite future selected-occurrence requirements; recursive AS flattening would lose graph sharing. **Alternatives:** self-contained versioned envelopes; explicit selected occurrence adapter; owner-pinned storage only if separately justified. **Tradeoff:** duplicated wire data vs shared checkpoint complexity, durability and availability cost. **Required guarantees:** schema/source/epoch/Agent-timeline association, exact evidence closure, independent retained validity after producer loss, no fabricated capture times, preserve Memory Pain semantics. **Affected:** Clock orchestration, bindings, Experience formation/proposed Manager, Memory. **Migration:** explicit schema/version conversion; no state ID→Memory ID reinterpretation; no automatic recording of all states. **Validation:** cross-process round trips, restart/loss/corrupt closure, unmapped time, schema evolution and retained evidence tests. **Recommendation (PROPOSED):** settle ownership and selected-recording mapping before integration; keep Thalamus transport-only. **Uncertainty:** Manager placement, concrete affect payload format and durability/retention policy remain owner decisions.

### PRV-05 — synchronous versus incremental external delivery — OPEN

**Current behavior:** all results become externally visible after a successful operation; no callback/iterator/public delta/replay API. **Problem:** early internal positives wait for remaining work in large input batches; measured delay greatly exceeds batch tuple validation alone. **Alternatives:** retain batch; smaller input operations where admission policy already permits; separately approve callbacks, iterators or atomic version deltas. **Tradeoff:** earlier external visibility vs rollback, reentrancy, lifetime, partial-operation and recovery complexity. **Required guarantees:** no lost zero/repeated states, actual timestamps, source support rules, explicit operation-failure prefix/transaction policy, checkpoint/restart/late-join behavior if deltas. **Affected:** detector callers and future routing/subscriptions, not a new cognitive role for Thalamus. **Migration:** explicit alternative API/protocol; no silent change to process return atomicity. **Validation:** failure after early positive, consumer exceptions/cancellation, missing/conflicting/out-of-order deltas, restart, backpressure and exact snapshot consistency. **Recommendation (PROPOSED):** resolve representation first and measure realistic caller chunking; do not adopt E based on cheap internal roots. **Uncertainty:** external latency requirement and allowed failure visibility are unspecified.

### PRV-06 — bounded native follow-up — OPEN

**Current behavior:** Python public objects with NumPy DSP; no custom native extension. **Problem:** selected pure loops are a fraction of cost; existing NumPy union bridge lost to conversion/materialization overhead; the compiled C prototype could not load under App Control. **Alternatives:** retain Python; permitted isolated C++/Rust/extension study with complete boundary costs; native indexing with Python adapters; combine later with approved root model. **Tradeoff:** lower loop constants vs ABI/platform/GIL/ownership/packaging maintenance. **Required guarantees:** full integer/scope domain or exact fallback, no unchecked public object fabrication, deterministic error translation and operation atomicity. **Affected:** detector/contracts build and execution environment. **Migration:** independently authorized execution environment and source-compatible packaging plan; no installs or policy changes inferred from this report. **Validation:** loaded-kernel differential correctness, packing/kernel/public-output timing, simultaneous detectors, failures, large values, supported-platform wheels. **Recommendation (PROPOSED):** no language migration decision now; native follow-up only after target fractions and environment approval are explicit. **Uncertainty:** custom native performance is unknown, not disproved by NumPy or the policy block.

## Cross-component applicability

Immutable ownership, exact source scopes, cheap version association, duplicate/coverage correctness, graph retention, full-enumeration lower bounds and explicit serialization are modality-independent concerns. The Audio Salience Detector currently has its own SourceRef/DataSpan/native revision relationships; it is not already this pain contract. Future visual evidence could require spatial regions/frame transforms; tactile evidence different sampling/channel geometry; Local Bliss remains a distinct occurrence family. Global Salience/proposed global affect/Sensory Integration may combine unlike evidence and need typed dependency edges, uncertainty and timeline context. Memory stores selected experiences with its own lifetime and schema.

A reusable immutable collection or codec pattern could be shared after common invariants are demonstrated. That does not justify a universal evidence record, centralized runtime ownership, provenance service or cognitive computation inside Thalamus. Prefer specialized typed scope keys/semantics until multiple real consumers demonstrate a stable shared contract. No cross-component integration is performed in this research.

## Completion and approval boundary

This assessment supplies source-based authority/consumer matrices, exact component prototypes, costs by access pattern, complexity/resource/lifetime analysis and ordered proposed decisions. Actual future consumer traces, a complete new state contract/codec, permitted custom-native timing and a production detector using roots are unavailable. These limits prevent production-readiness or general real-time claims; they do not justify weakening exactness. All new choices remain OPEN/PROPOSED. **The authorized task ends here; production changes require explicit architecture-owner approval.**
'''

(BASE.parent/'FAR-provenance-architecture-assessment-rev1.md').write_text(architecture,encoding='utf-8')

# Performance tables are built from raw, reproducible measurements.
fresh=[]
for candidate,label in (('production','Current optimized'),('a','Isolated A1')):
    for ch in ('1','2','4'):
        if ch not in S['fresh'][candidate]:continue
        r=S['fresh'][candidate][ch]
        fresh.append((label,ch,r['n'],num(r['wall_median']),f"{r['wall_min']:.3f}–{r['wall_max']:.3f}",num(r['cpu_median']),f"{r['cpu_min']:.6f}–{r['cpu_max']:.6f}",r['states'],r['references']))
categories={r['category']:{} for p in S['profiles'] for r in p['categories']}
for p in S['profiles']:
    for r in p['categories']:categories[r['category']][p['channels']]=r
profiletable=table(['Disjoint self category','Mono CPU s','Mono %','Four CPU s','Four %'],[(k,num(v[1]['self_seconds']),f"{100*v[1]['share']:.2f}",num(v[4]['self_seconds']),f"{100*v[4]['share']:.2f}") for k,v in categories.items()])
edgerows=[]
for ch in (1,4):
    p=next(x for x in S['profiles'] if x['channels']==ch)
    for e in p['selected_call_edges']:
        if (e['caller'],e['callee']) in [('AudioPainDetector._drain','AudioPainDetector._evaluate'),('AudioPainDetector._evaluate','AudioPainDetector._snapshot'),('AudioPainDetector._snapshot','LocalPainState.__init__'),('AudioPainDetector._snapshot','AudioPainDetector._union'),('_validate_state','_validate_coverage'),('AudioPainDetector._evaluate','AudioPainDetector._spans'),('AudioPainDetector._drain','AudioPainDetector._check_limits')]:
            edgerows.append((ch,e['caller']+' → '+e['callee'],e['calls'],num(e['cumulative'])))
conditiontable=table(['Channels','Condition','n','Median wall s','Median CPU s','GC collections per run'],[(r['channels'],r['condition'],r['summary']['n'],num(r['summary']['wall_median']),num(r['summary']['cpu_median']),r['gc_collections']) for r in S['conditions']])
dagtable=table(['Trace','Versions','Flat update wall/CPU s','DAG update wall/CPU s','Full aggregate flat/DAG s','Public adapter flat/DAG s'],[(r['case'],r['definition']['events'],f"{r['representations']['flat']['update_per_trace']:.6f} / {r['representations']['flat']['cpu_per_trace']:.6f}",f"{r['representations']['dag']['update_per_trace']:.6f} / {r['representations']['dag']['cpu_per_trace']:.6f}",f"{r['representations']['flat']['full_materialize_and_visit_wall']:.6f} / {r['representations']['dag']['full_materialize_and_visit_wall']:.6f}",f"{r['representations']['flat']['public_adapter_wall']:.6f} / {r['representations']['dag']['public_adapter_wall']:.6f}") for r in S['dependency_dags']])
sizetable=table(['Trace','Updates/versions','Aggregate positions','Contributor positions','Unique input objects / values','Scoped chunks','Peak aggregate S'],[(r['case'],r['versions'],r['aggregate_positions'],r['contributor_positions'],str(r['unique_input_span_objects'])+' / '+str(r['unique_input_span_values']),r['scoped_chunk_identities'],r['peak_aggregate_spans']) for r in corpus_stats if r['corpus']=='dag-corpus'])
accesstable=table(['Case / representation','Scalar wall/CPU s','Selected coverage wall/CPU s','All contributors wall/CPU s','Full evidence JSON wall/CPU s','JSON bytes'],[(r['case']+' / '+kind,f"{v['scalar_read_wall']:.6f} / {v['scalar_read_cpu']:.6f}",f"{v['selected_query_wall']:.6f} / {v['selected_query_cpu']:.6f}",f"{v['contributors_visit_wall']:.6f} / {v['contributors_visit_cpu']:.6f}",f"{v['full_evidence_json_wall']:.6f} / {v['full_evidence_json_cpu']:.6f}",v['full_evidence_json_bytes']) for r in S['dependency_dags'] if r['case'] in ('dag-4ch-10ms','dag-history','dag-one-frame') for kind,v in r['representations'].items()])
memrows=[]
for name in ('dag-4ch-10ms','dag-history','dag-one-frame'):
    for kind in ('flat','dag'):
        for retention in ('last','all'):
            r=read(f'dag-results/{name}-{kind}-{retention}-allocation.json')
            memrows.append((name,kind,retention,*r['traced_current_peak']))
memorytable=table(['Trace','Representation','Retained versions','Additional current bytes','Additional peak bytes'],memrows)
graphrows=read('dag-graph-statistics.json')['rows']
graphtable=table(['Trace','Representation','Retention','New-vs-input shallow bytes','Direct span reference slots','Unique Span objects'],[(r['case'],r['kind'],r['retention'],r['new_vs_input_shallow_bytes'],r['direct_span_reference_slots'],r['unique_span_objects']) for r in graphrows if r['case'] in ('dag-4ch-10ms','dag-history','dag-one-frame')])
microrows=read('inline-component-probes.json')['rows']
microtable=table(['Source-derived operation','Calls per trial','Spans / roster size','Median wall s','Median CPU s'],[(k,next(x['calls'] for x in microrows if x['operation']==k),str(next(x['spans'] for x in microrows if x['operation']==k))+' / '+str(next(x['mechanisms'] for x in microrows if x['operation']==k)),num(st.median(x['wall'] for x in microrows if x['operation']==k)),num(st.median(x['cpu'] for x in microrows if x['operation']==k))) for k in dict.fromkeys(x['operation'] for x in microrows)])
pairedrows=[]
for name in ('actual-4ch-10ms','actual-positive-history','actual-one-frame','history-10000','history-10000-repeated'):
    rows=read(f'components/{name}-three-way-paired.json')
    for kind in ('flat','tree','layer'):
        group=[r for r in rows if r['representation']==kind]
        pairedrows.append((name,kind,len(group),num(st.median(r['setup_wall'] for r in group)),num(st.median(r['update_wall'] for r in group)),num(st.median(r['update_cpu'] for r in group)),num(st.median(r['update_latency_us']['p95'] for r in group))))
pairedtable=table(['Group-edit corpus','Representation','n','Setup wall s','Update wall s','Update CPU s','Median run p95 update μs'],pairedrows)
nativerows=[]
for r in S['native_exact']:
    a=[x for x in r['rows'] if x['kind']=='python'];b=[x for x in r['rows'] if x['kind']=='numpy']
    nativerows.append((r['case'],r['updates'],num(st.median(x['wall'] for x in a)),num(st.median(x['wall'] for x in b)),num(st.median(x['cpu'] for x in a)),num(st.median(x['cpu'] for x in b))))
native_table=table(['Actual trigger/VALID union inputs','Unions','Python median wall s','NumPy bridge median wall s','Python CPU s','NumPy CPU s'],nativerows)
amdahl_table=table(['Channels','Narrow self p','1/(1-p)','Broad optimistic p','1/(1-p)'],[(p['channels'],f"{p['amdahl']['narrow_python_self_fraction']:.4f}",f"{p['amdahl']['narrow_zero_cost_ceiling']:.3f}",f"{p['amdahl']['broad_optimistic_fraction']:.4f}",f"{p['amdahl']['broad_zero_cost_ceiling']:.3f}") for p in S['profiles']])
delivery=read('runs/production-delivery/delivery-latency.json')
deliverytable=table(['Input ms at 48 kHz','States','First positive endpoint','Entry → internal positive ms','Positive → caller access ms','Total process ms','Batch validator ms'],[(r['block_frames']/48,r['states'],r['first_positive_endpoint'],r['internal_positive_after_entry_ms'],r['positive_to_caller_access_ms'],r['process_wall_ms'],r['batch_validator_ms']) for r in delivery])

performance=f'''# Audio Pain Detector performance feasibility — revision 1

Research date: 2026-12-09 (Europe/Warsaw). Status: **research evidence, not production readiness or architecture approval**. See the [architecture assessment](FAR-provenance-architecture-assessment-rev1.md) for field/consumer authority, complexity, lifecycle, A–F comparison and OPEN decisions.

## Verdicts

{table(['Question','Verdict','Evidence / uncertainty'],[
('Current-contract real-time','NOT DEMONSTRATED generally; four-channel target unmet on this workstation','One-second fresh median wall mono 0.859 s, stereo 3.721 s, four 7.900 s; mono throughput alone does not prove per-chunk latency/headroom. Finite workload is not proved intrinsically impossible.'),
('Further Python optimization','FEASIBLE locally; sufficient headroom UNPROVEN','A1 modest CPU reduction with dictionary-capacity proof issue; flat tuple/validation costs remain.'),
('Native implementation','CUSTOM NATIVE PERFORMANCE INCONCLUSIVE','C compiled/linked; App Control blocked DLL load (4551). Existing NumPy exact union bridge was slower. No language migration conclusion.'),
('Persistent exact provenance','COMPONENT FEASIBILITY DEMONSTRATED; RT CONDITIONAL/UNVERIFIED','Exact immutable graphs/lifetime/serialization and faster update cases; full reads/public adapters can lose. No production root detector.'),
('Alternative delivery','ARCHITECTURAL FEASIBILITY CONDITIONAL; PERFORMANCE UNVERIFIED','Offline delta reconstruction only; callbacks/iterators not implemented. Current successful batch atomicity would need explicit policy.'),
('Research evidence','COMPLETE FOR DECISION SUPPORT WITH LIMITS','New production checks, current profiles, repeated comparisons and exact prototypes supplied. No actual cognitive access traces, custom loaded-native timing, production new contract, full long-session rerun or platform packaging claim.'),
])}

## Preservation, authority and environment

The {old} and its full 309-file evidence manifest were verified; current source fingerprints match its final-source record. Earlier primary 1.560/4.542/7.407 s and paired final 0.413/2.806 s are distinct measurement cohorts, not one baseline. The prior 22,181-state equivalence, 1,078 constructor mutations, full 40-second exposure/decay, and 240-second terminated stress attempt are reviewed historical observations. They are not represented as newly rerun here. Raw phase profiles for baseline/opt01/opt02/opt04/opt05/opt03b were parsed and fingerprinted in [source-review.json](provenance-feasibility-rev1/source-review.json).

All experiments use the already installed `C:\\Python314\\python.exe`, Python 3.14.2 64-bit, NumPy 2.4.6, Windows 11 build 26300, Intel Core Ultra 7 155U, 14 logical CPUs, GIL enabled. `-B` avoids bytecode writes. Source copies/candidate code, compiled files, test output and all new measurements reside only in `docs/research/provenance-feasibility-rev1`. No dependencies were installed; production/test/design/configuration/history files, power settings, priorities and affinity were not changed. No acquisition, packaging remediation, integration, commit or push occurred.

The [baseline](provenance-feasibility-rev1/baseline.json) records exact HEADs, staged/unstaged binary diffs, status and SHA-256 for 844 pre-existing tracked and nonignored untracked files across ten repositories. The standalone repository has a current committed HEAD; its historical unborn status was checked, not assumed. [Integrity verification](provenance-feasibility-rev1/integrity-verification.json) verifies all 844 remain unchanged, HEAD/diffs unchanged, new files confined to the authorized research paths and the historical optimization manifest intact. Ignored dependency/build/cache trees and Git internals are explicitly outside that file-hash census. The research [manifest](provenance-feasibility-rev1/evidence-manifest.json) fingerprints the new deliverables/artifacts separately.

## Reproduced optimized baseline and A1

Current detector and isolated A1 each pass **69 existing regression checks, 14 independent checks and exact equality across 10 fixtures / 3,573 states** against retained canonical pre-optimization fixture results. The historical broader 22,181-state/mutation/long-exposure evidence remains intact. A recovered initial equivalence harness `NameError` is retained in first-attempt logs; the corrected harness reran successfully. Do not interpret that one harness failure as a production failure or claim all raw command return codes are zero.

The uninstrumented benchmark is unchanged `benchmarks/synthetic.py`: 1 second, 48 kHz silence, 10 ms chunks, identical profile/limits. Fresh runs use a 0.1-second mono warm-up, then new detector instances; three separate processes per candidate/channel, alternating candidate order across rounds. Stereo current is three separate runs. Bench wall time covers its processing loop; measured process CPU surrounds the whole `run` call including small setup/close work, so it is not an exactly identical interval. Both are retained independently. A1 changes only the isolated metadata-retirement dictionary update; production stays unchanged.

{table(['Implementation','Channels','n','Median wall s','Wall min–max s','Median CPU s','CPU min–max s','States','Aggregate span positions'],fresh)}

The four-channel current median needs approximately 7.90× wall throughput and 4.06× measured process-CPU reduction to finish this workload in one second on this machine, ignoring residual waits. The latter is a workload observation, not an invariant architecture ceiling. Mono median throughput is below one second, but its slowest trial is 4.680 s; no stable real-time headroom is established. Per-process p50/p95/p99 chunk timings and telemetry remain in each raw `bench.json`.

A1 mono/four median CPU speedups are about {S['fresh']['production']['1']['cpu_median']/S['fresh']['a']['1']['cpu_median']:.3f}× / {S['fresh']['production']['4']['cpu_median']/S['fresh']['a']['4']['cpu_median']:.3f}×; wall medians improve more but cannot be attributed entirely to code under observed environmental variability. The 0.03-second positive one-frame fixture gave current median wall/CPU {S['fresh']['production']['fragmented']['wall_median']:.6f}/{S['fresh']['production']['fragmented']['cpu_median']:.6f} s and A1 {S['fresh']['a']['fragmented']['wall_median']:.6f}/{S['fresh']['a']['fragmented']['cpu_median']:.6f} s: CPU improved while wall median worsened. This is why CPU and order-interleaved repeats matter.

The A1 dictionary-capacity probe is a material limitation: 10,000 private metadata keys → zero live keys leaves production at 64 dictionary bytes, A1 at 294,992 bytes, both with zero live-key chunk charge. It is a representation-level retirement experiment, not an admitted sensor resource trajectory or proof of a whole-bound violation. A bounded compaction/capacity charge argument is required before adoption; semantic checks alone do not prove resource equivalence.

## Workstation variability assessment

Fresh current mono wall spread is 0.800–4.680 s against CPU 0.594–0.750 s; four wall 5.162–7.934 against CPU 3.984–4.156. CPU/wall gaps and changing whole-machine busy fractions support the presence of environmental wait/contention variability. They do not identify a scheduler, process, thermal or frequency cause. Kernel GetSystemTimes before/after, process affinity, power-information fields and raw observations are in [system-observations.json](provenance-feasibility-rev1/system-observations.json) and each timing record.

{conditiontable}

Cold means no warm-up; long-lived means repeated `run` calls in one warmed process, each with a fresh detector; GC-off is an exploratory child-process Python toggle restored afterward. It is not an OS setting change. GC collections are zero in all these timed runs, so cyclic collection is not a supported explanation for their gaps. This does not eliminate allocation/refcount or allocator-cache costs. Silent workloads retain at most ten chunks and no exposure lineage in raw results, which argues against growing exposure history explaining those trials. No isolated allocator-state intervention or proof of a process-lifetime cause is available. Warm-up does not consistently improve wall time.

The active policy is `HP Optimized (Modern Standby)` GUID `fb5220ff-7e1a-47aa-9a42-50ffbf45c673`. Affinity mask `16383` spans all 14 logical processors. Registry nominal ~MHz is 2688; ProcessorInformation reports heterogeneous nominal/limit/current fields (often 1700/1200/700). Those snapshots are advisory power-manager data, not a continuous actual-core/turbo/thermal trace. Microsoft defines CurrentMhz using maximum MHz and throttle and documents the query interface; no power setting was written. [Processor power fields](https://learn.microsoft.com/en-us/windows/win32/power/processor-power-information-str), [CallNtPowerInformation](https://learn.microsoft.com/en-us/windows/win32/api/powerbase/nf-powerbase-callntpowerinformation).

Win32_Processor CIM access was denied; the attempted Processor Performance counter returned `c0000bb8`; no per-trial temperature, actual core residency or process-level scheduling trace is available. Background execution, core selection, throttling or blocking remain plausible, **unconfirmed** explanations. No particular background process or thermal policy is blamed.

Comparisons therefore use identical retained input, separate processes where feasible, consistent warm-up, interleaved candidate order, three repeats, CPU and wall separately, and uninstrumented timing separate from cProfile/tracemalloc. Report medians plus ranges; do not combine historical/new cohorts or use the fastest sample as a guarantee. Short component CPU intervals quantize to 0 or 0.015625 s on this setup; zero is below measurement granularity, not free work. Ten fresh-owner trace replays were used for DAG update timing to reduce that issue. More repeats cannot remove the missing hardware/scheduler observability, so speedup confidence remains workload-specific.

## Current CPU attribution

These are **new latest-source profiles**, not the original pre-optimization breakdown. The primary attribution wraps only `AudioPainDetector.process` calls with cProfile using `process_time_ns`; mono total self CPU is 3.062500 s, four 30.734375 s. Profiling overhead is very large relative to uninstrumented timing, especially with millions of small Python calls and the coarse observed CPU tick. Fractions are diagnostic and conditional, not unbiased native speed estimates. Separate elapsed-timer whole-benchmark profiles are retained for comparison, not mixed into this table.

Each profiler entry belongs to exactly one category in `analyze.py`; self times sum exactly to the profile total. Hash/equality is classified before generic validation, and numeric math/locks are separated from shared containers. Generated dataclass ctor code identity is retained by `getstats`; raw pstats can merge `<string>:2` constructors. An inherited Enum `__hash__` code object was labeled `AssessmentStatus.__hash__` by the identity map; it is shared Enum code, not proof all such calls hash that one enum. Category conclusions use file/code identity, not that label.

{profiletable}

Relevant cumulative **call edges** below explain where descendant work occurs. They overlap; they must never be added to the disjoint self table or to each other as total costs.

{table(['Channels','Call edge','Calls','Inclusive CPU s'],edgerows)}

State construction/coverage, union grouping/sorting, mixed snapshot logic and shared container work remain large. Range indexing and retirement/heap changes substantially reduced formerly repeated full-window scans, recursive hash/field validation and scheduling overhead; current window-extraction self share is small on regular chunks, but one-frame output size remains large. DSP/NumPy alone is 2.54% four-channel self, so FFT migration is not the supported first target. Mechanism self contains both arithmetic and exposure bookkeeping; shared math includes LPB calculations, so no claim all remaining nonmetadata time is FFT.

### Finer component attribution without double counting

Chunk projection, duplicate-key set creation, roster tuple, actual list→tuple allocation, complete checked public-state clone and checked Span construction are separately timed in [inline component probes](provenance-feasibility-rev1/inline-component-probes.json). Projection/roster/bounds are inline in `_snapshot`, duplicate detection inside validators, tuple materialization inside union/extraction and output assembly, and exposure lineage maintenance inside `_evaluate` plus `_union`. There is no independent profiler frame for each inline expression. Their microprobe totals overlap full constructor costs and are **not added** to whole-detector self time. Batch construction is retained as a separate delivery probe below; output accounting is in the resource category.

{microtable}

[Positive union sites](provenance-feasibility-rev1/positive-union-sites.json) measures direct callsites after three seconds of positive preload and 0.05 seconds observed audio, separating exposure, transient and aggregate paths. Counts of union input/output positions measure repeated published positions, not all CPU visits. Inclusive callsite timers overlap descendants. This complements the silent baseline without falsely assigning zero-lineage results to positive exposure. Detailed raw entries/edges and allocations remain linked in the evidence README.

## Native feasibility under current contracts

Existing tool discovery found MSVC 14.44.35207 x64 `cl.exe`/`link.exe`; rustc/cargo/clang/gcc/cmake/ninja were absent from PATH. `vswhere` marks BuildTools incomplete/nonlaunchable, but direct compilation and linking of `native_union.c` succeeded. The pure scalar scoped uint64 interval heapsort/merge prototype used no CRT/Python API. Windows rejected DLL loading with **`OSError(22, 'An Application Control policy has blocked this file', None, 4551, None)`**. [Build/load record](provenance-feasibility-rev1/native-build.json). No custom C execution, correctness result or speedup exists, and no policy bypass, installation or OS change was attempted. This is an execution-policy blocker, not evidence that native interval processing is intrinsically infeasible.

An independent prototype using the already installed NumPy native kernels includes scope checking, Python-object→uint64 packing, sorting/segmented merge and checked public Span construction. Large coordinates and excessively skewed/padded layouts fall back to the original exact Python union; no approved coordinate domain is narrowed. Forty seeded random comparisons and huge-coordinate tests passed. Actual trigger + VALID-contribution inputs from the later nonchronological traces also match exactly. Packing, kernel and checked-output microtimes are retained separately in `components/*-native.json`; complete boundary trials are:

{native_table}

The tested array bridge is slower for all five selected real input sets; moving its inner interval loop into native code does not repay conversion and object costs. This is evidence against this bridge, not against custom native indexing, a retained native representation or a better batched extension. A C uint64 kernel would also need exact big-int fallback and translated errors. Preserving public tuples means final Python references, UUIDs, Span/State constructors and coverage checks remain unless equivalently reimplemented; returning an unchecked scalar ID is not a same-contract comparison.

For a measured fraction p accelerated by factor a, conditional CPU speedup is `1 / ((1-p) + p/a)`. The zero-cost ceilings below use current instrumented **self** categories only. Narrow p includes canonical union, exact extraction/index, coverage and scalar-key frames but excludes shared child builtins, so it is not the total native-eligible fraction. Broad p adds all validation, construction, hashing, snapshot, shared containers and trim, implausibly assuming even required Python reference/object work disappears. It is an intentionally optimistic scenario, not an attainable implementation bound.

{amdahl_table}

These scenarios bracket assumptions, not guaranteed true native p. They cannot be applied directly to noisy wall time, or interpreted as measured 1.41×/5.73× native speedups. A small isolated kernel cannot automatically capture the broad category. Four-channel CPU is about 4.06 seconds per second of audio in fresh uninstrumented runs; native feasibility depends on a sufficiently large actually removable fraction, low conversion cost and retained Python/public work. No data here establishes that.

The installed interpreter has the GIL enabled. Native access to Python objects requires the appropriate attached thread state/GIL; a pure owned-buffer section can release it. `ctypes.CDLL` releases the GIL around foreign calls, but that alone does not make Python construction parallel or the detector thread-safe. [Python C API threading](https://docs.python.org/3.14/c-api/threads.html), [ctypes calling conventions](https://docs.python.org/3.14/library/ctypes.html). Independent detectors might overlap native sections only with independent mutable state and thread-safe buffers; actual parallel scaling is unmeasured.

A viable extension must define ownership (owned immutable buffers or explicit pins, never trimmed borrowed arrays), refcounts, allocator/free pairing, integer overflow/fallback, channel/source scope, exception translation, allocation/error atomicity, thread safety/reentrancy and fail-stop propagation. Stage native mutations before publishing any successful batch. Rust borrow checking or C++ RAII can help internal memory discipline but does not settle FAR semantics or Python lifetime. Platform wheels, ABI/build isolation, compiler policy, maintenance and tests remain material burdens. No packaging remediation or language decision is authorized.

## Persistent provenance experiments

### Semantic workload and measurement scope

Fourteen canonical group-edit corpora include actual mono/stereo/four-channel 10 ms positive input, seeded irregular chunks, positive one-frame 0.03 s, three-second positive preload plus 0.05 s observations, lagged channels, gap/epoch reset and synthetic H=100/1,000/10,000 histories with append/repeated snapshots. `make_corpus.py` records original capture/derivation costs. Update edits are derived offline from full validated states and **are not free work available in the existing producer**. Monotonic UUIDs in that initial cohort also make contributor order happen to match canonical order; it is not a general compatibility proof.

The final nine dependency-DAG traces use actual snapshot trigger/current-evaluation evidence, real private exposure lineages and collision-free nonchronological UUIDs. They do not replace DSP, schedules, model arithmetic, Clock or public state computation. IDs/times are read-only trace inputs. Update measurements compare two evidence engines over identical inputs: a flat reference repeats real exposure union and aggregate union; the DAG updates ordered leaves/exposure paths and composes typed roots. Both validate/construct representation data. Separate public adapters rebuild entire current public states with original constructors and assert complete value equality, preserving original unchanged contributor records where possible. That adapter still pays all required checks; this is not a checked state versus unchecked handle comparison.

{sizetable}

Unique input object identities include production objects retained by the trace; equal span values can be represented by different objects. Values are fully source/epoch/channel scoped. Neither column is a count of prototype allocations. Each trace produces the listed number of logical versions regardless of sharing; identical collection roots may be reused without suppressing a state header.

### AVL / bounded overlays: useful and negative evidence

Three-way paired runs use a rotating order across three repeats. Setup is separate from updates. CPU zeros reflect timer granularity.

{pairedtable}

Large append-only histories favor path sharing; real short-window/expiry workloads can favor flat arrays or overlays and can make AVL expensive. The first map design treats history exclusion/reinclusion as many edits, although private lineage is unchanged. This motivated the DAG refinement rather than a universal tree recommendation. Complete raw query, enumeration, contributor, projection, JSON, graph, percentile and allocation metrics for all three representations are retained in `components/` and summarized in [research-summary.json](provenance-feasibility-rev1/research-summary.json).

For synthetic H=10,000 / 64 append versions, the tree graph retains 10,882 unique nodes and 10,000 unique input Span objects for 637,984 aggregate positions. This shows reference/path sharing, not bounded unique history. Initial tree construction is separately measured and much more expensive than accepting an existing flat tuple. The repeated-history workload reuses entire versions on unchanged edits; neither comparator assumes every snapshot must copy.

### Dependency DAG: exact ordered contributors and whole-root validity

Each new root includes the trigger plus exactly currently VALID contributors, reusing whole exposure versions across expiry/reinclusion. Frozen contributor leaves preserve their original tuple order; aggregate enumeration uses the original exact canonical `_union`. In the positive-history trace 42 of 155 states exclude an existing private exposure history. This case is common enough to matter when selecting an update model.

The following are medians of three alternating trials. Update wall/CPU are **per trace**, normalized from ten fresh-owner replays; base-history setup is excluded and separately retained. Other columns measure one retained final trace. Do not sum medians from different trials as an exact end-to-end run.

{dagtable}

The history case improves evidence-update wall about 11.0× (0.084911→0.007694 s), but full aggregate materialization/visit goes 0.005202→0.117069 s and full public-state adapter 0.091523→0.221783 s. Four-channel update improves about 1.71×, while full aggregate access becomes roughly 26× slower in this prototype. The representation moves work to access and can add repeated traversal overhead; it is not unconditional total-work elimination.

{accesstable}

Scalar reads use original state intensity/context identically; they demonstrate that a scalar-only consumer need not traverse evidence, not that the DAG accelerated state production. Selected coverage tests one known-present span per state and includes exact child/fallback logic. It is not a full arbitrary query distribution or proof of bounded worst-case latency. Full contributor scans preserve order and visit each contributor's exact evidence. Full-evidence JSON serializes aggregate provenance/source registration, not the complete assessment/contributor header; equal encoded bytes establish equivalent evidence payload size only. Full JSON remains proportional to complete output evidence for all versions even when internal roots share.

### Retention, allocations, serialization and restoration

These traced measurements retain an **active producer plus last/all published representation graphs** after construction. Input corpus, its original public states and common evidence leaves were loaded before tracemalloc and are excluded. Values below are additional allocations in a component replay, not whole detector memory or the unique-information lower bound.

{memorytable}

The replay's setup, percentile/result bookkeeping and first-use library allocation are also inside this tracing interval; these figures are not pure graph byte counts. To separate them, [dag-graph-statistics.json](provenance-feasibility-rev1/dag-graph-statistics.json) traverses only published aggregate/contributor graph closures and sums `sys.getsizeof` once per object identity. It excludes owner caches/state headers/Clock/PCM/harness and treats UUID/Enum/string/int as leaves. New-vs-input subtracts all objects reachable from the identical preloaded input trace. Direct span slots count only unique nonempty tuples whose elements are Span objects; tree edges/root references are counted separately by type, not mislabeled as Span slots. Shallow graph bytes omit allocator fragmentation and UUID/runtime internals and are not peak allocation/RSS.

{graphtable}

For the retained history trace, the DAG reduces new-vs-input published graph bytes (290,744→132,736) and direct Span tuple slots (35,155→548). For the one-frame trace it reduces Span slots but adds more index/node overhead (450,864→673,688 new shallow bytes). Four-channel graph bytes are slightly higher. Reduced reference duplication therefore does not guarantee reduced total memory for every workload. Full all-type counts, root references and reachable common leaves for all nine traces are retained in the artifact.

Separate `components/*-allocation-*.json` measurements explicitly destroy producer owners before measuring retained published graphs; `*-allocation-active-*.json` includes active owners. Those scopes are labeled and must not be mixed. `graph` counters distinguish nodes, collection versions, leaves and referenced unique Span objects. Allocation-mode update times are instrumented and are not compared as throughput against untraced runs.

For each tree corpus, self-contained multi-version checkpoint/restore wall time and bytes are in `components/*-bench-tree.json`; DAG counterparts are in `dag-results/*-bench.json`. The tree codec shares indexed nodes across roots; the DAG codec shares immutable leaves/aggregates but expands each distinct exposure Version to a full leaf and restores exact evidence without the same tree index. It is not an optimized equal-query-cost transport or a full state codec. Independent evidence JSON bytes, shared graph checkpoint bytes and heap allocations are different measurements.

Reset/expiry/cache loss/owner destruction tests show old immutable values survive; caller retention pins reachable nodes. Unique H still grows; active reset can drop a root cheaply but cannot free objects retained by historical callers. Later full access can allocate and fail; any production lazy API must specify that failure and charge cached materializations. The prototypes do not establish current resource-limit equivalence or production parser hardening.

### Correctness coverage and limits

Sixteen isolated unit cases passed: eleven initial persistent/native/delta cases, two overlay cases and three DAG cases. They include seeded 240-update tree and 260-update overlay comparisons, integer-grid coverage oracles, duplicates, overlapping/adjacent ranges, one-frame holes, foreign registration/epoch/channel, compound channel subset coverage, coordinates beyond uint64 (including 2**100), reset/discontinuity, immutable historical retention, corruption/missing-reference rejection, offline delta restart/idempotence, and actual detector close/failure/epoch/destruction lifetimes. Every component replay checks all historical versions; DAG also checks exact original contributor order and complete validated public-state adapters. These are research tests, not replacements or modifications to the existing test suite.

No full 40-second/240-second stress rerun is claimed here; the earlier verified source-identical evidence is retained. The bounded one-frame traces expose representation scaling without pretending the historical full stress reached positive history. Native custom code was not executed. New public root equality/hash and noncanonical constructor acceptance, whole-detector root overhead, full state wire semantics, cross-process failure recovery and future cognitive access traces remain unresolved.

## Synchronous detection and external visibility

The prior instrumented positive-to-return figures (approximately 2.3/196.4/519.0 ms for 10/100/250 ms input) come from monkeypatch observation of actual `_snapshot` completion within `process`, with the complete input already in memory. They are processing delays, not physical acquisition/detection latency. Repeating the same retained harness on current source gives:

{deliverytable}

These are representative single instrumented measurements, not distributions. The first positive source endpoint is frame 288 (6 ms) for each. After that internal positive, later independent evaluations, evidence unions/validation, scheduling and output accounting continue before `process` returns. The new profile places most four-channel evaluation time in snapshots and their descendants; it does not identify a disjoint per-latency-interval fraction. Batch validation itself is only 0.013–0.158 ms here, far below the positive-to-return delay. No evidence supports blaming batch tuple construction alone.

Faster provenance/state work can shorten synchronous completion and backlog. It does not make an early internal positive externally visible before return under the current API. Callbacks/iterators/incremental publication would change operation visibility, reentrancy, cancellation, consumer exceptions and failure atomicity: a later failed operation could no longer retract already observed assessments. Public deltas additionally need exact reconstruction/recovery. These are PRV-05 decisions; none is implemented. Smaller permitted input operations can change processing latency but do not alter acquisition buffering already incurred or authorize cadence suppression.

## Performance ceiling and next evidence

Current flat tuples impose Ω(S) reference initialization when new S-element evidence must be materialized, and the present validator visits evidence/roster fields. Identical immutable tuple/record reuse already exists. There is no proof that every state makes a full deep copy or that every validation pass is unavoidable. More incremental internal proof/caching may reduce constants, but typed source-window leaves for one-frame inputs and public output conversion still cost work. A self-contained immutable source-run index/window slice could be a future research option; it is **not implemented** and could not safely borrow the mutable trimmed source index.

Measured A1 does not close four-channel headroom. Theoretical native fractions are too assumption-dependent to approve migration. Persistent graphs preserve exact semantics at the component level and improve update cost in useful cases; a consumer enumerating all evidence for every state reinstates linear work and this prototype often loses. If PRV-01 establishes selected/deferred access, follow-up should build a separately approved typed root contract and complete validated producer comparison, including real limits and access distributions, before any RT claim.

The architecture report compares all A–F dimensions and orders owner decisions: **PRV-01 access/value requirements → PRV-02 representation → PRV-03 proof/resources and PRV-04 ownership/serialization/Memory → PRV-05 delivery**. PRV-06 native follow-up is optional and separately authorized. Preserve F meanwhile. Exact arbitrary indefinite history cannot become bounded through sharing; changing retention or adding storage needs explicit approval.

## Evidence completeness and completion boundary

Reproduction scripts, source copies/fingerprints, raw logs/profiles, timing CPU/wall/latency distributions, input sizes, graph/position counts, resource scopes, native blocker and integrity records are in the [evidence README](provenance-feasibility-rev1/README.md). The root [research summary](provenance-feasibility-rev1/research-summary.json) is derived from raw artifacts; no prototype was imported by production. All required research questions have a supported finding or explicit uncertainty classification. This completes research decision support, **not an implementation approval or production-readiness declaration**. Further production work waits for explicit architecture-owner approval.
'''
(BASE.parent/'audio-pain-detector-performance-feasibility-rev1.md').write_text(performance,encoding='utf-8')
print('Wrote architecture/performance reports and field/consumer/size evidence')
