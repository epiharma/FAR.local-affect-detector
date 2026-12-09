"""Record reviewed authority, implementation and historical-evidence context."""
import hashlib
import json
import pstats
from common import BASE,ROOT,save
paths=[
('FAR.local-affect-detector/docs/implementation-verification.md','historical implementation verification'),
('FAR.local-affect-detector/docs/audit/audio-pain-detector-independent-technical-audit-rev1.md','historical independent audit'),
('FAR.local-affect-detector/docs/audit/audio-pain-detector-performance-profiling-rev1.md','historical pre-remediation profile'),
('FAR.local-affect-detector/docs/audit/audio-pain-detector-correctness-remediation-rev1.md','historical correctness remediation'),
('FAR.local-affect-detector/docs/audit/audio-pain-detector-performance-optimization-rev1.md','latest optimization report'),
('FAR.local-affect-detector/docs/audit/optimization-rev1/README.md','latest evidence methodology'),
('FAR.intellectual-artifacts/FAR.core/docs/design/FAR-local-pain-streaming-state-design-rev1.md','approved temporal/state principles; withdrawn numerical choices distinguished'),
('FAR.intellectual-artifacts/FAR.core/docs/design/FAR-audio-pain-streaming-state-implementation-proposal-rev1.md','A/B/C/D1/D2/D3/E approval updates supersede earlier blocked sections'),
('FAR.intellectual-artifacts/FAR.core/docs/design/FAR-audio-pain-streaming-state-compatibility-assessment-rev1.md','compatibility and integration exclusions'),
('FAR.intellectual-artifacts/FAR.core/docs/design/DESIGN-27-FAR-local-affect-detectors-design-rev3.md','LPB-29–40'),
('FAR.intellectual-artifacts/FAR.core/docs/design/DESIGN-28-FAR-local-affect-detectors-design-rev4.md','LPB-41–49; event-cadence clauses superseded by later state stream'),
('FAR.intellectual-artifacts/FAR-architecture-and-design-specification.md','consolidated architecture and FAR-EC authority; later streaming gates specialize producer'),
('FAR.intellectual-artifacts/FAR-architecture-consolidation-remediation-rev1.md','authority/conflict remediation context'),
('FAR.thalamus/docs/multi-stream.md','implemented transport scope'),
('FAR.thalamus/src/far_thalamus/audio_binding.py','actual AS-only asdict adapter'),
('FAR.thalamus/src/far_thalamus/feed.py','opaque bounded transport and failure prefix'),
('FAR.core/docs/cleanup.md','removed legacy cognitive path'),
('FAR.core/docs/runtime-composition.md','gated proposal, not current full runtime'),
('FAR.memory-core/src/far_memory_core/domain.py','actual Memory types; Pain/Bliss omit provenance payload'),
('FAR.memory-core/src/far_memory_core/snapshot.py','actual serialization schema'),
('FAR.memory-core/src/far_memory_core/memory.py','actual write/write_batch boundary'),
('FAR.audio-salience-detector/src/far_audio_salience/contracts.py','modality-native provenance and revisions'),
('FAR.clock/src/far_clock/clock.py','actual Clock owner/view implementation'),
('FAR.local-affect-detector/src/far_local_affect_detector/detector.py','current production'),
('FAR.local-affect-detector/src/far_local_affect_detector/contracts.py','current production'),
('FAR.contracts/src/far_contracts/sensory.py','current shared contracts'),
]
rows=[]
for path,role in paths:
    p=ROOT/path
    if not p.exists():
        # Record the actual package layout, never invent a reviewed file.
        rows.append(dict(path=path,role=role,exists=False));continue
    text=p.read_text(encoding='utf-8');rows.append(dict(path=path,role=role,exists=True,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),lines=len(text.splitlines()),headings=[dict(line=i,text=line) for i,line in enumerate(text.splitlines(),1) if line.startswith('#')]))
old=ROOT/'FAR.local-affect-detector/docs/audit/optimization-rev1'
historical={}
for name in ('performance-summary.json','final-verification.json','opt04/constructor-before.json','opt04/constructor-after.json','final-source.json','final03b/long-exposure.json','final03b-experiments/five-second-one-frame-stress.json','stress-plan.json','integrity-verification.json'):
    value=json.loads((old/name).read_text());historical[name]=dict(sha256=hashlib.sha256((old/name).read_bytes()).hexdigest(),type=type(value).__name__)
assert json.loads((old/'opt04/constructor-before.json').read_text())==json.loads((old/'opt04/constructor-after.json').read_text())
profiles=[]
for phase in ('baseline','opt01','opt02','opt04','opt05','opt03b'):
    for channel in (1,4):
        path=old/phase/f'{channel}ch.pstats';s=pstats.Stats(str(path));profiles.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),total_profiled_elapsed_self=s.total_tt,total_calls=s.total_calls))
save('source-review.json',dict(documents=rows,historical_evidence=historical,historical_profiles=profiles,constructor_mutations=1078,constructor_acceptance_equal=True,authority_note='No withdrawn numerical proposal is treated as current approval. New research choices remain PROPOSED/OPEN.'))
print('Recorded',len(rows),'source/document entries and',len(profiles),'historical pstats profiles')
