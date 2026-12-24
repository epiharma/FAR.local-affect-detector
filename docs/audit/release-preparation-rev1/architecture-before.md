# FAR Architecture & Design Specification

<a id="s01"></a>
## 1. Document Metadata and Status

| Field | Value |
|---|---|
| Revision | 2 |
| Status | Consolidated Draft — Pending Architectural Review |
| Consolidation date | 2026-12-07 |
| Project | FAR — Field Agent Rashulya; earlier sources use AGI PoC / GI |
| Authority | Original design documents and ADRs within retained approval boundaries, amended by the owner-approved FAR-EC-001, FAR-EC-002 and FAR-EC-008 decisions recorded in §30 |
| Assessment | Architecture update complete with explicit limitations; see [validation](#validation) |
| Change scope | Owner-approved architecture changes limited to FAR-EC-001/002/008; no implementation change, final architecture acceptance, commit or push |

This specification consolidates **42 Markdown sources: 33 design files, 6 ADRs and 3 supporting files**, plus **6 PNG diagrams and 2 Canvas files**. The brief expected 25 design documents. Recursive discovery found **29** files in `FAR.core/docs/design`, **3** in the audio design directory and **1** in the Memory design directory: **33 design files**, eight more than expected. The core directory alone is four above 25. No source establishes which historical subset the expected number refers to. All discovered revisions and copies are retained in traceability; identical content is consolidated once.

Source aliases such as [C19c] and [A02] are editorial references, **not new architectural decision IDs**. Original IDs are preserved in [the decision register](#s29). Source paths and original section titles disambiguate collisions. A source's approval of a principle does not approve every example, proposed API, numerical value, diagram detail or implementation observation in that source.

The originals include two pre-existing untracked files, [C25] and [C26]. They are included because they are present design records, not because Git status establishes architectural precedence. Nothing in this consolidation changes their status.

### Navigation

1. [Document Metadata and Status](#s01)
2. [Purpose and Scope](#s02)
3. [Research Objectives](#s03)
4. [Architectural Principles](#s04)
5. [Canonical Terminology and Definitions](#s05)
6. [High-Level System Architecture](#s06)
7. [Component Inventory and Responsibility Boundaries](#s07)
8. [Sensory Acquisition and Primary Sensory Processing](#s08)
9. [Local Salience, Pain and Bliss](#s09)
10. [Thalamus](#s10)
11. [Subconsciousness](#s11)
12. [Global Salience and Global Affect](#s12)
13. [Consciousness](#s13)
14. [Memory Architecture](#s14)
15. [Experience Formation and Memory Recording](#s15)
16. [Cognitive Scheduling](#s16)
17. [Action Planning and Execution](#s17)
18. [Cerebellum and Actuators](#s18)
19. [Shared Agent Clock and Temporal Semantics](#s19)
20. [Inter-Component Communication and Data Flow](#s20)
21. [Core Composition and Runtime Lifecycle](#s21)
22. [Configuration and Dependency Management](#s22)
23. [Persistence, Snapshots and Restoration](#s23)
24. [Concurrency and Execution Models](#s24)
25. [Failure Handling and Degradation](#s25)
26. [Observability](#s26)
27. [Physical and Distributed Deployment](#s27)
28. [Cross-Component Architectural Invariants](#s28)
29. [Architectural Decision Register](#s29)
30. [Architecture Review Register](#s30)
31. [Open Questions and Deferred Decisions](#s31)
32. [Source Traceability Matrix and Validation](#s32)

<a id="s02"></a>
## 2. Purpose and Scope

FAR explores sensory processing, learned expectations, salience, experience memory and cognitive systems. This is the central reference for design discussion, integration planning and architectural validation. It describes the current architecture under retained source decisions and the scoped owner approvals below, including six unresolved review cases and incomplete contracts. It does not assert that the full agent exists or is implementation-ready. [README]; [C03 §1][C03]; [C19c §1][C19c]; [C21 §1][C21].

All architecture/design Markdown, ADRs, supporting Markdown and diagram artifacts in `FAR.intellectual-artifacts` were considered recursively. `.git` and `.obsidian` operational metadata are outside the architectural corpus. Sibling implementation repositories and the legacy `ai-entity` documents listed in the task context are discovery context, not replacement authorities. They were not changed or used to resolve design conflicts. Implementation descriptions embedded in the design repository retain their explicitly reported status. The missing implementation files and benchmark reports linked by those descriptions remain unavailable evidence for this consolidation.

### Authority and historical treatment

The architecture owner’s 2026-12-07 update request ("Update FAR Consolidated Architecture Specification with Newly Approved Architectural Decisions") is new architectural authority for FAR-EC-001, FAR-EC-002 and FAR-EC-008. It takes precedence over incompatible historical clauses in those areas. Revision 2 applies these approvals; Revision 1’s preceding remediation was documentation-only. The original source documents remain unchanged. Current principles, superseded clauses, retired architecture, proposals and open contracts are distinguished below and in §29–§31. This does not approve the full FAR architecture.

Retained source supersessions and the new scoped owner decisions establish the following changes; file dates and filename numbering alone do not:

| Source-supported change | Architectural treatment |
|---|---|
| Core ADR-003 explicitly supersedes ADR-001’s transitional ActionMemory ownership; FAR-EC-002 retires their incompatible legacy mechanisms | Central actual action experience remains in standalone Memory; compatible experience ownership and individuality principles remain |
| Memory Revision 2 explicitly supersedes the earlier three-node architecture and candidate TTL formula; Revision 3 records its approved extensions | Four primitive types, graph-derived weight, precise temporal rules and Revision 3 contracts are consolidated in §14 |
| Memory designs explicitly supersede upstream Experience Weight as TTL | Memory owns weight/TTL; Experience Manager remains proposed |
| Audio DESIGN-002 §§10, 14–18 explicitly supersede particular earlier assumptions/open labels | Independent clocks, float32, source-specific ingestion, three output families, clarified resets/control/refusals apply within that design |
| Audio ADR-002 and updates in DESIGN-002 §18.5 / DESIGN-003 §10 explicitly replace whole-transaction refusal for candidate allocation alone | Non-blocking learning degradation; unrelated resource refusals stay atomic |
| Consciousness Revision 2 explicitly selects hybrid workspace, rejects idle exploration and withdraws a separate outcome flow | C-21–C-32 supplement retained C-01–C-20; C-11 remains Proposed |
| FAR-EC-001 approves detection time, retained evidence intervals, multi-chunk provenance, affect Memory points, unsynchronized-evidence eligibility and independent streams | Affected P/LPB/CLK temporal and provenance clauses are superseded only as listed in §29; concrete schemas and integration contracts remain open (§19, R1) |
| FAR-EC-002 explicitly retires the legacy Memory architecture and public contracts | FAR.memory-core is the sole current model; incompatible Core ADR-001/action ADR-003 clauses are retired while compatible principles remain (§14, R2) |
| FAR-EC-008 develops historical change-based Pleasure into dynamic Local Bliss | The favorable-static-state interpretation of Local Bliss in P-02/P-03 is superseded; Local Pain, Global Bliss and global decomposition are unchanged (§9, R8) |
| Acoustic implementation notes explicitly supersede their earlier remediation gate for a tested defect | Historical evidence only; no promotion to approved algorithm or production readiness |

The updated internal-state source expressly records agreed ownership (§5), while other state rules remain research proposals. Component organization explicitly complements rather than replaces Memory/Consciousness. It does not explicitly retire every older attention/escalation restriction; those differences remain visible in §30. [CADR3]; [C19b §13][C19b]; [C19c §18][C19c]; [A02 §§10–19][A02]; [AADR2]; [C21 C-23/C-32][C21]; [C26]; [C17b]; [C22 §1][C22].

### Intellectual-property boundary

The accepted project policy keeps FAR Core, original architecture/ADRs and unpublished research proprietary/private; individual components may be separately licensed only through explicit release decisions. Apache-2.0 for Memory is a **candidate**, not a granted license. Third-party rights remain applicable. Public release requires ownership/dependency review, removal of private material and credentials, review of intended history, explicit license approval and notices, and a defined release boundary. Whole-project Apache/MIT and GPL/AGPL for current Core goals were rejected; public noncommercial source-available licensing was deferred. These are source project-policy statements, not newly supplied legal advice. [CADR4 §§1–11][CADR4]; [README].

<a id="s03"></a>
## 3. Research Objectives

FAR investigates whether accumulated individual experience and contextual retrieval can produce differentiating behavior and self-representation without a predefined personality component. **Ego is an emergent property**, not a mandatory node, subgraph, EgoService or isolated module. Necessary runtime/cognitive responsibilities must survive removal of the earlier Ego implementation; no persistent information may be silently lost. This hypothesis does not demonstrate consciousness, subjective experience or stable identity. Controlled agents with different histories, identical stimuli and repeated inference are suggested experiments. [CADR2].

Other research directions are memory-grounded sensory interpretation, learned cross-sensor expectations, implicit learning surviving explicit forgetting, adaptive learned responses, compositional predictions and action plans, adaptive Pain/Bliss preferences, graph-mediated cognition, and functional autosuggestion/internal regulation. Graph activation algorithms, weighted cognitive edges and node/token analogies are **research proposals**, not mathematical equivalence to transformers or approved persistent Memory topology. Pretrained encoders may introduce external structure even where interpretation is required to use the agent's own experience. [C04]; [C07]; [C15]; [C16]; [C17b]; [C18]; [C19c §1][C19c]; [C21 C-01–C-20][C21].

The independent audio milestone is acoustic novelty/change detection, not ASR, semantic sound classification or proof of general cognition. The planning handoff reported incomplete legacy reasoning and unimplemented retention/global cognition; it was a read-only audit without runtime verification. Its implementation sequence is proposed and its historical status is not a current full-system assessment. [C08]; [A01]; [A03].

C08's proposed sequence was: inspect actual HearingOrgan/SenseOrgans output; draft neutral interfaces; build replayable minimal package/tests; compare a streaming statistical baseline with one small trainable model; evaluate novelty/false positives/adaptation/silence/gaps/background changes; integrate without blocking capture; supply README/demo/integration test; decide Memory/subconscious persistence later. The milestone excludes full global cognition/scheduler, Pain/Pleasure/TTL/LRM, autonomous execution of retrieved actions, unrelated ThoughtProcess/EvaluationModule/EventLoop rewrite and premature separate-repository relocation. The package cannot import application `core.brain` or `core.sense_organs`; later Audio extraction also excludes `brain`/`sense_organs` dependencies. [C08 §§2–5][C08]; [A01 §2][A01].

<a id="s04"></a>
## 4. Architectural Principles

| Principle | Source authority and qualification |
|---|---|
| Salience is significance/attention, not a third valence or proof of danger | C01–C03; A01; P-01 |
| Familiarity does not imply safety; novelty does not imply harm | C03 §2; C05 §1; C12 §1 |
| Pain and Bliss are independent, can coexist and contribute positively to Memory significance | P-01; Memory Revision 3 §§2,5–6 |
| Local Bliss detects favorable sensory dynamics; unchanged favorable state alone generates no new Local Bliss | FAR-EC-008; specialized detector and immutable intrinsic profile own the definition |
| Detection time, evidence time and delivery are distinct; independent streams require no global chronological delivery | FAR-EC-001; §19 |
| Observation, recollection, inference, prediction and action intention remain distinguishable | C13 §§2–5; C16 §§2–4; C21 C-18/C-32 |
| Temporal proximity and Transition are not causal proof | C01 §2.7; C16 §3; Memory §4; C-09/C-11 |
| Memory stores experience and owns topology, weights and retention; cognition owns interpretation | Memory §§1,8–12; C21 §9 |
| Thalamus is a live gateway without historical replay storage | TH-01–TH-09 |
| Subconsciousness receives one-way sensory input; Consciousness may independently inspect present/live data | TH-03–TH-05 |
| Global detection can find anomalies with all local detectors normal | C03 §2; C05 §2.5; C12 §5 |
| Global detection continues during consolidation; integrity outranks ordinary cognitive work | C06 §2 |
| Domain responsibilities communicate through injected contracts; Core composes and manages lifecycle | C22 §2.1; CORE-04–CORE-09 |
| Missing, invalid, stale, unavailable and unknown observations are explicit, not fabricated normality or silence | A02 §§3–5,10–18; C12 §4; CLK-13 |
| One authoritative agent timeline is shared; lifecycle control stays with Core | CLK-01–CLK-15 |
| Proposed/illustrative algorithms, interfaces and numerical defaults retain their status | Explicit source labels throughout |

These principles retain the original approval boundaries except for the explicit owner-approved changes above. Attention sensitivity, global affect decomposition and experience ownership remain under review in §30; temporal implementation contracts remain open.

<a id="s05"></a>
## 5. Canonical Terminology and Definitions

| Term | Canonical use and source distinction |
|---|---|
| Sensory observation / chunk | Adapter-provided fragment, identity, acquisition coordinates and health evidence; not automatically a Memory node (A02; P-07) |
| SensorySnapshot | One sensor chunk at the Subconsciousness recording point; Memory does not resegment it (Memory §2) |
| Context Snapshot | Working multimodal cognitive representation, potentially with memory/affect; not necessarily one stored SensorySnapshot (C16 §2) |
| Local baseline | Learned expected behavior for a sensor/type/channel, distinct from intrinsic danger thresholds (C03; A01) |
| Global Baseline | Learned joint-state/context expectations; revision differs from detection (C05) |
| Local / Global Salience | Local deviation versus contextual/joint mismatch; no mandatory behavioral action (C03) |
| Pain | Functional adverse signal; local intrinsic exposure and contextual global affect must remain distinguishable (P-01–P-12) |
| Bliss | Canonical positive affect term; Local Bliss detects favorable sensory dynamics under FAR-EC-008. Global Bliss retains its separate contextual semantics (§12) |
| Pleasure | Historical change-based concept developed into current dynamic Local Bliss; no separate current primitive or detector (FAR-EC-008) |
| Expected Affect | Predicted Pain/Bliss in a hypothesis, not proof of actual affect occurrence (C-04; P-12) |
| Sixth Sense | Historical conceptual label for unexplained global mismatch, not an additional component (C03/C04) |
| Situation Recognition confidence | Confidence in classification, distinct from action safety/success (C07 §2.1) |
| Learned Response Model (LRM) | Also called Learned Responses Model; learns situation-associated automatic responses, distinct from recognition/baseline (C07) |
| Attention Gate / Attention | Perception admission/focus and later sensitivity policy; independent service packaging and escalation ownership differ across sources (§30) |
| Experience Weight | Earlier upstream significance proposal; superseded as the owner of Memory weight/TTL (C14; C19–C22) |
| Memory Weight | Persistent, graph-derived significance, distinct from similarity, confidence, transient activation and workspace significance (Memory §5) |
| Workspace Significance | Dynamic cognitive priority/retention factor; not Memory Weight (C-28) |
| Memory Activation Score / Hot–Warm–Cold | Earlier discussed storage-oriented concepts; no approved tier schema in the supplied Memory revisions (C16 §3) |
| CoTemporal | Undirected pairwise shared-time relation, not transitive simultaneity (Memory §4.1) |
| Transition | Directed selected predecessor-to-successor in recorded experience, not a causal edge (Memory §4.2) |
| TTL | Remaining retention on agent logical time; Memory deadline semantics differ from still-open workspace formulae (Memory §6; C-27) |
| Action | Primitive actually dispatched command in Memory; application executable object, cognitive intention and desired outcome are distinct (CADR3; Memory §2.1; C-31) |
| Acquisition / capture time | When sensor evidence was captured, mapped to the Agent Timeline where possible; SensorySnapshot occurrence retains its actual capture interval |
| Detection time | `detected_at`: actual moment a Local Salience/Pain/Bliss detector detects the signal, obtained from the shared Agent Clock; authoritative signal timestamp (FAR-EC-001) |
| Sensory evidence interval | `started_at`, `ended_at` on a local signal describe its supporting sensory evidence, possibly across chunks and preceding detection; distinct from affect Memory occurrence points (§19) |
| Arrival / receipt / processing / write time | Distinct technical times; none may silently stand for capture or experience time (A02; CLK-11; Memory §4) |
| Run / source session / epoch / timeline | Audio emission run and independent acquisition epoch differ from persistent Agent Clock timeline UUID (A02 §19; CLK-04) |
| Baseline lifecycle event | Operational learning/control notification, distinct from sensor health and acoustic salience (A02 §12) |
| UnitOfWork | Memory graph/payload atomic boundary, not a global checkpoint protocol (Memory §11) |

<a id="s06"></a>
## 6. High-Level System Architecture

The diagram combines documented logical responsibilities. **Solid arrows are agreed flows at the stated abstraction; dashed arrows are proposed or unresolved contracts.** It does not establish a total execution order or final deployment topology. Global affect decomposition, Attention Gate versus Escalation Manager and action-recording routing remain under review (§30). [C10]; [C12–C14][C13]; [C18]; [C21]; [C22]; [C23]. Raw observations and local Salience/Pain/Bliss travel independently through Thalamus; the shared diagram path does not merge them into a chronological stream. FAR-EC-001 assigns cognitive temporal integration to the relevant Subconsciousness components.

```mermaid
flowchart TD
  S["External and internal sensors"] --> P["Primary processing: adapters and independent local detectors"]
  P -->|"Independent raw, Salience, Pain and Bliss streams"| T["Thalamus: live routing and current status"]
  T -->|"Independent delivery; no global ordering barrier"| SI["Subconsciousness: Adaptive Sensory Integration"]
  SI --> CI["Context Integration"]
  M["Memory: experience graph"] -->|"Memory Stream"| CI
  SI --> G["Global assessment"]
  CI --> G
  G -.->|"Escalation inputs and policy unresolved"| AT["Attention / escalation boundary"]
  AT --> C["Consciousness: workspaces and planning"]
  C -->|"Current status / future live observation"| T
  T -->|"Requested live data"| C
  C <-->|"Public retrieval"| M
  SR["Situation Recognition"] --> L["LRM"]
  SI -.-> SR
  CI -.-> SR
  C --> B["Cerebellum"]
  L --> B
  B --> A["Actuators"]
  A --> E["Environment and agent state"]
  E --> S
  G -.-> X["Experience Manager - Proposed"]
  B -.->|"Action recording route open"| X
  X -.->|"Public writes"| M
  Q["Hybrid Cognitive Scheduler"] -->|"Compute allocation"| C
  Q -->|"Global constraints"| SQ["Subconscious scheduler"]
```

Core owns the composition and lifecycle of enabled components. A single AgentClock supplies read-only time to consumers. Neither Core nor Thalamus becomes a generic domain broker or writes sensory data automatically to Memory. The first Core phase composes only the documented subset; the full logical diagram does not expand CORE-11. [C24]; [C25].

<a id="s07"></a>
## 7. Component Inventory and Responsibility Boundaries

| Component / target repository | Responsibility | Boundary / status |
|---|---|---|
| FAR.intellectual-artifacts | Architecture, design and ADR authority | Target polyrepo organization approved; presence is not implementation proof |
| FAR.contracts | Shared interfaces, signal/time types, interaction/control contracts | Concrete contracts may remain open |
| FAR.core | Composition, injected dependencies, configuration, lifecycle, infrastructure failures | No cognitive selection, sensory routing policy or automatic recording |
| FAR.clock | Passive authoritative logical time implementation, lifecycle and clock snapshots | Common time reference; no global delivery synchronization, scheduling, TTL management, sensor conversion or physical persistence |
| Sensor adapters | Device acquisition, conversion, source/channel identity and capture-time mapping | No device-specific API leaks into cognition; no fabricated synchronization |
| Local Salience detectors | Learned local deviation, feature extraction and supported diagnostics | No global interpretation, pain computation or action selection in Audio |
| Local Pain / Bliss detectors | Sensor-specific intrinsic raw-input affect detection; Local Bliss detects favorable sensory dynamics | Specialized, independently composed; immutable profiles and detector-defined state/aggregation; algorithms/repository boundary open |
| FAR.thalamus | Live sensor/detector integration, health/current status, bounded fan-out and operational coordination | No history store, global stream sorter/barrier, cognitive temporal integration, global assessment, learned action or cognitive escalation decision |
| FAR.subconsciousness | Sensory/context integration, global assessment/baseline work, recognition/LRM | No reverse sensory query/control path |
| FAR.attention | Attention Gate and sensitivity modulation | Final escalation/state ownership requires review |
| FAR.consciousness | Workspace relevance, hypotheses, predictions, goals/plans and intention arbitration | No direct Memory topology/TTL mutation or actuator dispatch internals |
| FAR.cognitive-scheduler | Global compute arbitration, with subconscious local scheduling | Does not interpret thoughts or arbitrate intentions semantically |
| FAR.memory-core | Sole current Memory model: experience graph, storage abstractions, public reads/writes, weight/TTL/forgetting | No cognitive reasoning, generated intentions stored as actual history, or retrospective edge edits |
| FAR.cerebellum | Command execution, feasibility/technical conflicts and bootstrap exploration | Does not decide desired-outcome achievement or independently change cognitive intent |
| Experience Manager | Proposed acquisition/typed write preparation | Provisionally inside FAR.core; final ownership and Action route open; no weight/TTL computation |
| Escalation Manager | C14 agreed stateful subconscious escalation lifecycle | Relationship to C22 Attention Gate escalation control unresolved |
| Independent robot safety controller | Physical limits/emergency stop/fail-safe enforcement | DEP-06 required for real robotics; not a new cognitive module or Phase A implementation |

Sources: [C22 §§2–4][C22], [C24 CLK-01/CLK-15][C24], [C25 CORE-05/CORE-06][C25], [C26 LPB-01–LPB-12][C26], [C14 §7][C14], [C09 DEP-06][C09]. The target repository inventory is not a mandate for one service per brain-inspired component. Attention/internal state and global affect functional boxes do not prove approved package decomposition.

```mermaid
flowchart LR
  Core["FAR.core composition"] --> Impl["Enabled component implementations and transport adapters"]
  Contracts["FAR.contracts"] -.->|"Shared ports and value types"| Impl
  Core --> Clock["One AgentClock: control capability"]
  Clock --> View["Separate read-only Clock view"]
  View --> Impl
  Impl --> Domain["Domain responsibilities stay in their components"]
```

<a id="s08"></a>
## 8. Sensory Acquisition and Primary Sensory Processing

External observations and internal telemetry are first-class streams. Examples include cameras, microphones, pressure, CPU/GPU temperature/load, RAM/VRAM, storage, power/battery, network and component health; they are examples, not a mandatory inventory. High utilization alone is not Pain. Affective Internal State is distinguishable from immutable facts such as CPU telemetry. [C12 §§1–2][C12]; [C17b §§1,5][C17b]; [C18 §1][C18].

Adapters acquire physical/virtual data, convert native device formats, supply identities, capture/receipt metadata and loss evidence, and map sensor clocks to the Agent Timeline where possible. Independent devices do not automatically share clocks. Under FAR-EC-001, unsynchronized input may support perception, detection and reaction. An unsynchronized SensorySnapshot is not temporally recordable; Pain/Bliss may be temporally eligible with valid Agent Timeline detection time, sufficient evidence and explicit unsynchronized provenance. Temporal eligibility is not automatic persistence (§15, §19). Available source-local evidence and mapping uncertainty are retained; arrival, detection and processing time never substitute for unknown capture time. [C10 §§3,7][C10]; [A02 §§10,14–15][A02]; affected [CLK-11–CLK-13][C24] and [LPB-10/LPB-14][C26] clauses are reconciled by FAR-EC-001.

Core can compose multiple independent instances of each local detector type per sensor. Mutable detector state is isolated per sensor and detector; lifecycle follows the sensor. Local Salience, Pain and Bliss independently receive raw sensor data plus necessary metadata and perform their own preprocessing. None gates or generates another. Reusable libraries are allowed; another detector's computed features cannot be a runtime prerequisite under LPB-12. Shared feature-computation optimization is deferred. This differs from downstream availability of raw and derived evidence, which remains permitted. [C25 CORE-05][C25]; [C26 LPB-01–LPB-03/LPB-11–LPB-12][C26]; [C12 §3][C12].

```mermaid
flowchart TD
  D["Sensor"] --> A["Adapter: raw chunks and metadata"]
  A --> LS["Local Salience: own preprocessing and learned baseline"]
  A --> LP["Local Pain: own preprocessing and intrinsic profile"]
  A --> LB["Local Bliss: favorable dynamics, own preprocessing and intrinsic profile"]
  A --> T["Thalamus"]
  LS --> T
  LP --> T
  LB --> T
  T -->|"Independent raw / features / Salience / Pain / Bliss / health streams"| SI["Adaptive Sensory Integration: temporal integration as required"]
  T -.->|"Baseline lifecycle consumers open"| BL["Separate operational lifecycle stream"]
```

<a id="s09"></a>
## 9. Local Salience, Pain and Bliss

### 9.1 General local salience

Baseline modeling and deviation detection are distinct responsibilities. Sensor-type models learn expectations from experience; per-sensor attention criteria remain distinct from intrinsic affect thresholds. The general Salience Detector reports significance and evidence; attention/cognition chooses investigation, monitoring, ignoring or action. Cached memory-derived expectations were originally proposed to avoid graph/LLM access on every sample. The independent Audio design explicitly learns incoming observations and persists baselines independently of central Memory; reconciling that with the general Memory-derived wording remains open (§30). [C01 §2.5][C01]; [C02]; [C03 §§2–4][C03]; [A01 §§2,4,8][A01].

### 9.2 Audio high-level requirements and scope

Approved D1–D10 require stateful raw-audio streaming, replaceable internal feature extraction, externally configurable short/medium/long windows and component weights, assessment before selective learning, provisional cold-start confidence, candidate baselines preserving old contexts, persistent learned state with explicit reset, and local discontinuity diagnostics. Live microphone is P0 validation; synthetic/recorded replay are P1 supporting evidence. Automatic window optimization/weight learning, semantic classification, global cognition and unrelated legacy reasoning repair are excluded. [A01 §§1–11][A01]; duplicate [C11].

The initial approved field-level result semantics are `timestamp`, `salience_score`, `confidence`, `is_salient`, `time_scale`, `baseline_status`, optional `features`, `acoustic_deviation`, `temporal_deviation`, `pattern_novelty`, and historical `stream_integrity_score`. Audio DESIGN-002 §18.1 explicitly renames the last component to **`stream_discontinuity_score`**. A scored discontinuity is [0,1] local unusualness, not harm. Missing history gives `None`; observed loss still emits health even without acoustic assessment. Composite use is explicit/configurable and must not manufacture a score where acoustic evidence is absent. [A01 §§5–7][A01]; [A02 §§5,18.1][A02]. These native Audio fields do not establish an agent-level `detected_at`. FAR-EC-001 requires authoritative Shared Agent Clock detection time alongside retained native evidence measurements; API exposure, integration assignment and revision timestamp policy remain open (§19).

Acoustic DESIGN-003 has a narrower approved implementation scope: appearance/disappearance, tempo changes and extreme abrupt loudness changes. Joint-pattern novelty remains a broader requirement, excluded from that change-detection implementation scope rather than silently declared complete. Exactly six change kinds are approved:

| Kind | Meaning |
|---|---|
| `sound_onset` | Newly observed acoustic activity relative to established background, possibly in selected bands |
| `sound_offset` | Cessation of an established acoustic component, including familiar background |
| `tempo_increase` / `tempo_decrease` | Confirmed acceleration/deceleration of a stable measurable impulse sequence |
| `loudness_spike` / `loudness_drop` | Extreme rapid level increase/decrease; drop need not imply silence |

Changes annotate `SalienceResult.changes`, default empty; they do not create a fourth output family. Each logical change has stable `change_id`, increasing revision and full immutable representations with phases `detected`, `completed`, `interrupted` (not `censored`). Confirmed changes publish early without waiting for full multiband grouping. A bounded window anchored to first confirmation permits compatible same-kind/direction/channel/continuity updates; membership freezes afterward. Opposite directions stay separate; grouping does not establish one physical source. Per-band timing/magnitude and every analysis window remain inspectable. [A03 §§1–3][A03].

Duration may initially be unknown. Observed termination supports completion/duration; missing or invalid evidence yields interruption with last supported boundary and unknown actual end, never invented offset/duration. Shutdown and sustained-episode completion require explicit tested treatment. Cold/recovered present activity is `observed_active`, not fabricated onset. Expected presence differs from novelty; baseline promotion does not reset a continuing episode. Strong onset may confirm rapidly; offset has separately configurable sustained confirmation. A short isolated impulse gives onset and same-ID completion without a separate offset; sustained activity can produce onset then offset. [A03 §§3–4][A03].

Loudness rise/fall configurations are independent. Relative and absolute gates, bounded horizon, pre/post activity guards, hysteresis/latching and stable rearm distinguish transitions from persistent levels. Digital dBFS/power is not physical sound-pressure calibration or Pain. Rhythm uses actual observed impulses/robust IOIs, short/long trends, direction-specific hysteresis and hybrid absolute/relative change metrics. Unsupported/ambiguous tempo is unavailable, not zero; incompatible unseparated trains report `ambiguous_impulse_sequence`. Parallel rhythm tracks are excluded from v1. Expected-next-impulse deadlines follow observed trends within bounds and freeze until new evidence; timeout alone proves neither deceleration nor offset. Merged continuous audio loses tempo without fake onset/offset; reacquisition starts a new sequence. [A03 §§5–6][A03].

Causal FFT windows anchor to source frames, not chunks; no FFT, padding or IOI spans missing evidence. Configurable bands respect Nyquist. Rate changes preserve compatible statistics provisionally, disable inaccessible bands without offsets, and reset incompatible transient state. Feature revisions/units/band compatibility are explicit. NumPy is optional DSP extra; dependency-free base infrastructure remains possible; enabling full DSP without NumPy gives a configuration error, not slow silent DFT fallback. SciPy is not required. Precise numerical algorithms/defaults remain provisional measured choices. [A03 §§7,12][A03].

Assessment, established learning and candidate learning have distinct eligibility. Evaluate pre-update state; count overlapping exposure once; transitions, strong anomalies, gaps and recovery must not contaminate established models immediately. Missing positive-weight components do not become zero or cause silent weight redistribution. Confidence reflects coverage/maturity/recovery, not measured probability unless calibrated. A nonempty changes list does not imply `is_salient`. Pattern novelty and other unimplemented fields stay explicitly unavailable. [A03 §§8–9][A03].

### 9.3 Local intrinsic affect

P-01–P-04/P-11 establish innate sensor-specific Pain/Bliss independent of experience/context. Pain concerns potentially/actually destructive exposure, including near/beyond sensor limits; Local Pain semantics are unchanged. Excessive sound/pressure and damaging temperatures are conceptual examples, not calibrated safety limits. Saturation is not necessarily damage. Intrinsic profiles do not habituate through learning. [C23 §§3–4][C23].

**FAR-EC-008 — approved dynamic Local Bliss:** Local Bliss detects favorable sensory dynamics. A continuously favorable but unchanged sensory state is not, by itself, sufficient to generate new Local Bliss. Dynamics may include movement toward an optimum, favorable sensory changes, periodic oscillations, temporal patterns and spatial-temporal patterns across sensory elements. Monotonic improvement between consecutive measurements is not required; an aggregate physical quantity may remain approximately constant.

Warming a cold surface or cooling an overheated surface toward a favorable temperature may generate Local Bliss; unchanged comfortable temperature alone does not. Gentle stroking may do so through moving pressure across tactile elements, and favorable acoustic oscillations through temporal characteristics. These examples prescribe neither algorithms nor calibration, and favorable sound is not safe at every amplitude. The specialized detector and its immutable intrinsic affect profile define favorable dynamics. No universal utility function, derivative, harmonic detector, threshold formula or cross-sensor calibration is mandated. The incompatible static-state interpretation in P-02/P-03 is superseded; historical Pleasure’s change-based semantics are developed into Bliss without restoring a separate primitive or detector. Global Bliss and global affect decomposition remain unchanged (§12).

LPB-01–LPB-04 refine this to common FAR.contracts types and specialized detectors with immutable sensor/role-specific profiles injected by Core and validated by the detector. Internal state may accumulate raw-stream context without Experience Memory. Intensity is normalized degree of affect, **not confidence or damage probability**; cross-sensor calibration is not mandatory under LPB-04 (C23 had left comparability open). Pain and Bliss coexist independently. [C26].

P-05–P-10 and LPB-05/LPB-08 retain immutable per-occurrence streams, independent Pain/Bliss evaluation, zero or multiple results, detector-defined segmentation and intensity aggregation (such as peak/mean/RMS). Emitted intensity is finite and positive in (0,1]; intensity is not confidence or damage probability. Continuing Pain at unchanged intensity remains permitted. Multiple positive Local Bliss emissions remain permitted when supported by the detected process, including favorable dynamics continuing at unchanged intensity; unchanged favorable sensory state alone is insufficient for new Local Bliss. FAR-EC-001 removes confinement to a single input chunk: state and evidence may span chunks, and detection occurs when sufficient evidence is detected. No universal operation API or mandatory triggering-chunk identifier follows. Emission density’s effect on graph reinforcement remains unresolved. [C23 §§5–6,8][C23]; retained [LPB-03/LPB-05/LPB-08][C26] clauses, amended by FAR-EC-001/008.

Approved conceptual local-signal fields under FAR-EC-001 (Python notation; not a finalized common schema or detector operation API):

```python
id: UUID
sensor_id: UUID
detector_id: UUID
chunk_ids: tuple[UUID, ...]
detected_at: AgentTimestamp  # Shared Agent Clock at actual detection
started_at: AgentTimestamp  # sensory evidence interval, where mapped
ended_at: AgentTimestamp    # sensory evidence interval, where mapped
intensity: float
```

Signal, sensor and detector identities remain required. `chunk_ids` identifies all chunks directly constituting the detected signal’s evidence, not the complete historical input or internal state. IDs are sensory message identities, not Memory node IDs or automatic graph links. The evidence interval may precede detection and span chunks; it establishes no physical causality. `detected_at` is authoritative, read from the shared Agent Clock at detection, never backdated to stimulus onset or equated with delivery or arbitrary operation completion. The interval fields are retained; outputs are not point-only. For unsynchronized evidence the concrete interval representation remains open: preserve source-local information and explicit missing mapping without fabricating Agent Timeline boundaries. Exact common schema, collection ordering, duplicates, cardinality validation, modality-specific forms, stable identities across runs and persistence of traceability remain open. These approvals supersede only the affected P-06/P-07/P-08 and LPB-03/LPB-05/LPB-06/LPB-07/LPB-10/LPB-14 clauses (§29, [R1](#conflict-time)).

Detectors must receive discontinuity information and never equate missing evidence to zero exposure; detector-specific reset, retention or physically justified decay remains to be specified. LPB-13 proposes synchronous operations returning immutable batches, potentially with delayed evidence/lifecycle emissions, external orchestration and routing. No mandatory Audio API, watermarks, revision mechanism, batch schema or one-input/one-evidence equivalence is approved. [C26 LPB-09/LPB-13][C26].

### 9.4 Historical affect formulas and central regulation

The Proposed C01 model uses absolute sensor danger and beneficial **change**, independent per-sensor `pain_threshold`, `pleasure_threshold`, `attention_threshold`, and dynamic pain sensitivity distinct from activation threshold. Its illustrative formulas remain proposals:

```text
P_i(t) = 1 if x_i(t) < L_i or x_i(t) > U_i; else 0
R_pain_i(t) = I_pain_i(t) * S_i(t)
delta_u_i(t) = u_i(x_i(t)) - u_i(x_i(t-1))
Q_i(t) = 1 if delta_u_i(t) > T_pleasure_i; else 0
```

The verbal rule says reaching the threshold triggers Pain while the illustration uses strict outside-range comparisons. Pain boundary inclusion and other unapproved numerical details remain open; Local Pain semantics are unchanged. FAR-EC-008 develops the historical beneficial-change concept into dynamic Local Bliss but does not approve this utility/difference/threshold algorithm or require monotonic improvement. First-observation handling, detector-specific pattern/intensity/scaling and adaptation details remain open within immutable profiles. P-01/LPB-04 coexistence and normalized intensity remain approved. [C01 §§2–7][C01]; [C23]; [C26]; [R8](#s30).

C17/C17b propose accumulated internal pain/pleasure/sensitivity state and central modulation, preserving original detector outputs/local baselines. A lightweight regulator may accumulate/decay without a dedicated AI/hormonal subsystem. The updated record agrees Subconsciousness autonomous updates and Attention Gate updates on conscious request; Consciousness does not write directly, and arbitrary hardware telemetry is excluded. Illustrative `clamp(baseline_pain * pain_sensitivity, 0, 1)` gives 0.2/0.5/0.8 from baseline 0.5 and coefficients 0.4/1/1.6; these are not agreed parameters. Update arbitration, feedback/double counting, persistence, pleasure rules, mandatory PoC scope and composition with later sensitivity control remain open. Relief is not automatically Bliss. [C17]; [C17b §§2–9][C17b]; [C18 §§1–2][C18].

<a id="s10"></a>
## 10. Thalamus

TH-01–TH-09 approve a live gateway coordinating sensor/local-detector lifecycles, current operational metadata, provenance-preserving event wrapping, local results, health and routing. Concrete detectors retain their algorithms. Thalamus does not evaluate global cross-sensor salience, select learned actions or make cognitive escalation decisions. [C10 §§1–4,8][C10].

Two distinct logical capabilities exist, without requiring two processes/services:

| Interface | Contract |
|---|---|
| Thalamus → Subconsciousness | Ongoing one-way feed of observations/local assessments/health needed for global processing; normal observations also available |
| Consciousness ↔ Thalamus | Enumerate current sensors/streams and supported formats/health; start/cancel bounded subscriptions to **future** observations from activation |

Subconsciousness never queries for clarifications/raw samples, retunes or commands sensors. Consciousness does not call drivers or detector internals and need not use Subconsciousness as proxy. Current observation access is read-only regarding configuration; it does not require higher resolution, new modes or retuning. Device configuration/positioning through Cerebellum is a separate proposed action boundary. [C10 §§3–4][C10]; [C18 §2][C18].

**No Thalamus history database, retrospective index, replay cache or long-term sensory memory is approved.** Bounded transport/in-flight buffers, detector-owned temporary state and minimal current metadata are allowed. A sound that ended before live subscription cannot be reconstructed by this interface. Past escalation context is limited to already received or separately authorized retained evidence; not every observation must be persisted. [C10 §§5–6][C10].

Slow/cancelled conscious observation cannot stall capture, local processing or ordinary subconscious delivery; cancellation cannot stop shared physical acquisition. Bounded backpressure and explicit loss, unsupported formats, unavailable/unknown timing and disconnection are required. Operational status cannot claim an unestablished physical root cause. TH-10–TH-12 leave common envelope, per-stream guarantees, cancellation, formats, limits, authorization and exact status semantics open. FAR-EC-001 resolves cross-stream delivery: raw, Salience, Pain and Bliss are independent; they do not wait for one another. Thalamus performs routing and bounded operational coordination, with no global temporal sorting, reordering buffer, delivery barrier or cognitive temporal integration. Existing bounded in-flight buffers and approved source-local ordering/integrity mechanisms remain allowed. [C10 §§7–10][C10]; §19.

<a id="s11"></a>
## 11. Subconsciousness

### 11.1 Independent sensory and context integration

Adaptive Sensory Integration continuously represents external environment and internal sensory state from Thalamus. It learns cross-modal relationships rather than merely joining streams. Under FAR-EC-001 raw observations, Local Salience, Local Pain and Local Bliss arrive as independent asynchronous streams; neither sensors nor these streams wait for one another. No chronological merge is required before receipt. Relevant Subconsciousness components perform temporal comparison and integration when required by their cognitive responsibilities; the shared Clock is a temporal reference, not a delivery synchronizer. Derived snapshots may be produced, but schemas, learning objectives, alignment, freshness and bounds remain open. Raw and derived streams coexist so global learning is not limited to local feature selection. Missing/stale/invalid evidence and timing/provenance/uncertainty remain explicit. Sensor baseline lifecycle events are a separate operational stream, not direct integrated-state inputs; final consumers are open. [C12 §§3–4][C12].

Context Integration is a separate subconscious responsibility receiving sensory integration plus Memory Stream. It may reuse mechanisms but does not replace sensory integration. Both outputs stay independently available. Learned sensory representations do not imply unlearned/unbiased perception. Observed, remembered and inferred origins remain distinguishable; remembered events are not new physical observations. [C13 §2][C13].

### 11.2 Memory Stream and background work

The Memory Stream combines new/changed record notifications with background historical retrieval selected by Subconsciousness. Retrieval may occur with no new sensory event. Intentional Consciousness retrieval is distinct. Memory supplies requested data without becoming a cognitive selector. Emotional significance, associations, recently processed memories, recency and random sampling are candidate selection criteria, not an approved algorithm. Ordering, notifications, access accounting, cadence and backpressure remain open; background work cannot block sensory processing. [C13 §3][C13].

Recalled affect does not automatically increase the source memory's emotional weight on every access. Emotional reassessment needs a justified policy; access-sensitive TTL and selection feedback remain separate. Implicit expectations may survive physical deletion of the episodes that taught them, while remaining adaptable to correction. Memory fragmentation does not automatically reset baseline models. [C04 §§2–6][C04]; [C05 §2.4][C05]; [C13 §5][C13].

### 11.3 Situation Recognition and LRM

Situation Recognition identifies the current situation and confidence; the classification is independent of action safety/success and continues during responses. LRM learns associations autonomously from experience, by repetition or a highly significant single occurrence, and can revise/replace learned responses. Responses include internal operations/attention as well as external actions, habits and protective/social behavior. [C07 §§1–2][C07].

A sufficiently recognized situation with an applicable response may trigger automatic action. Sharp confidence loss must permit interruption, including reclassification rather than complete ignorance. Safe-stop constraints and irreversible consequences matter; thresholds, cadence and mechanics remain open. Familiar patterns may predict harm without anomaly and may trigger learned protective responses before conscious escalation, subject to independent authorization/safety. Recognition alone is not authorization for harmful physical action. Subconsciousness can request integrity-based scheduling changes. [C07 §2.3–2.5][C07].

Continue/local recovery/escalate after interruption are **candidate outcomes**; allowing local recovery is a preference, not approved selection rules. Separate activation/continuation policies, recording recognition/response/outcomes and a stable interface before model selection are proposals. Situation Recognition's direct Thalamus, sensory integration, context integration or dual-input paths remain open. LRM pain/bliss/Memory/feedback inputs and training are not finalized. [C07 §§4–6][C07]; [C12 §8][C12]; [C13 §10][C13]; [C16 §6][C16].

<a id="s12"></a>
## 12. Global Salience and Global Affect

### 12.1 Global salience and baseline revision

Global Salience compares joint sensory/context state to learned global expectations, not a sum of local alarms. It can detect inconsistency when all local readings are normal and escalate available evidence without identifying source or cause. Sensory and contextual significance are independently evaluated; contextual interpretation must not erase a sensory anomaly. C05 explicitly assigns global detection and revision to Subconsciousness, although C15 later reopens exact placement (§30). [C03 §§2–6][C03]; [C05 §§1–3][C05]; [C13 §4][C13].

Global Baseline revision is an independent concurrent background responsibility, not a required conscious operation or the next sequential stage after detection. **Emotional shock, configurable periodic consolidation and spontaneous reflection on salient/high-weight experience mandate review, not model change.** Reflection may support partial revision; full/partial scope for shock/periodic triggers, evidence sufficiency and priorities remain open. Consciousness may investigate and create experience without performing the model update. Detection must continue during expensive revision. [C05 §2][C05]; [C06 §2][C06].

```mermaid
flowchart TD
  State["Current sensory/context state"] --> Detect["Global Salience Detection"]
  Baseline["Global Baseline"] -->|"Read"| Detect
  Detect -->|"Significant mismatch; source may be unknown"| Esc["Conscious escalation boundary"]
  Shock["Emotional shock"] --> Review["Subconscious evidence review"]
  Period["Periodic consolidation"] --> Review
  Reflect["Spontaneous reflection"] --> Review
  Memory["Accumulated experience"] --> Review
  Review --> Decision{"Update warranted?"}
  Decision -->|"No"| Keep["Retain baseline"]
  Decision -->|"Yes"| Revise["Revise; partial update possible"]
  Revise --> Baseline
```

Baseline versioning, atomic publication, per-evaluation consistency, audit provenance and resource reservations are proposed safeguards, not silently finalized synchronization/API decisions. [C05 §5][C05]; [C06 §5][C06].

### 12.2 Global affect

C12/C13 describe independent Global Pain/Pleasure/Salience components consuming both sensory and context integration; global affect is not a simple sum, may exist without local affect and may arise from memories/associations without changed sensors. Context-derived Pain is not evidence of new injury; recollection of benefit is not new physical improvement; prediction and actual adverse conditions stay distinct. [C12 §§5–7][C12]; [C13 §§4–5][C13].

P-12 approves contextual learnable Global Pain/Bliss based on combined streams and experience. It calls separate global affect detectors a **proposed final decomposition**, unlike the earlier independent-component wording. Criteria, model families, global objects/identity/time/intensity, current versus predicted or recalled affect and feedback protection remain open. There is no automatic conversion from a predicted Pain to actual Pain. §30 preserves the decomposition/status discrepancy. [C23 §§7–10][C23].

### 12.3 Escalation and attention control

C14 §7 agrees a separate stateful Escalation Manager in Subconsciousness, initially rule-based, owning identity/lifecycle/related updates. Automatic success may reduce but does not categorically eliminate conscious attention. Persistent Pain above adaptive habituation threshold requires repeated escalation at a frequency dependent on excess; deduplication must preserve legitimate repeat requests. Habituation cannot relax absolute safety; critical protective behavior is independent of attention. Rules, timing, acknowledgements and lifecycle remain open. [C14 §7][C14].

C22 §3.1 assigns working high-level escalation control to Attention Gate, with Global Salience estimating significance and Consciousness routing workspace relevance. Final reconciliation with Escalation Manager/direct global escalation is absent. Bottom-up subconscious and top-down conscious sensitivity requests are approved; Attention Gate arbitrates desired sensitivity, and each controllable detector applies admissible bounds through a shared control plane without modifying learned baselines/original sensory data or directly interfering with learning. Concrete controls, coefficient units/errors/ACKs, pain/bliss modulation and recording coupling remain open. [C22 §§3–6][C22].

The illustrative contract and formula below are **not approved API/algorithm**:

```python
class SensitivityControllable(Protocol):
    def get_sensitivity(self) -> float: ...
    def set_sensitivity(self, value: float) -> None: ...

# Illustrative for positive coefficient only:
effective_threshold = baseline_threshold / attention_coefficient
```

C15 instead limits attention modulation to Global Baseline, preserves local independence and proposes central suppression/overwrite/autosuggestion. Reversible conditioning, provenance, reference baselines, bounds and verification of original observations are candidates. Its working topology and intentional-request gate route are unresolved. Later control-plane decisions are approved, but no explicit global-only supersession reconciles their scope. No authorization to modify Audio's concrete internals follows from these examples. [C15 §§1–8][C15]; [C22 §§4–5][C22].

<a id="s13"></a>
## 13. Consciousness

### 13.1 Activation, perception and focus

Consciousness is event-driven with persistent state and no mandatory background inference. It need not terminate on a result, and may stop without one. Inactive Consciousness needs an external activation; existing processing may generate an internal escalation/new task. C-23 rejects spontaneous Memory exploration merely because compute is idle. Memory-driven subconscious escalation may activate cognition without sensor changes. Disappearance of an original escalation does not itself finish investigation. [C13 §§6–8][C13]; [C15 §§1–2][C15]; [C21 C-23][C21].

Perception supports sensory-only, contextual, combined and closed integrated-stream modes; closed sensory attention may coexist with abstract reasoning. Consciousness controls focus without stopping subconscious/Memory processing, and may intentionally retrieve Memory or current/live Thalamus data. Attention's functional responsibility does not by itself mandate a gate service. C15's later `ExecutionAllowed(problem) = AttentionActive(problem) AND ResourcesAvailable(problem)` refers to problem attention, with scheduler allocation rather than idle hardware. Its relationship to closed perceptual streams must remain distinct, not conflated (§30). [C13 §§6–8][C13]; [C15 §§2–3][C15].

C15's Adaptive Cognitive Cycle selects operations for the problem/context, not a mandatory linear pipeline. Selection, reasoning, Memory/sensory retrieval and attention management may be combined; no separate model inference for every operation or continuous polling is required. Waiting for observations/action feedback can suspend processing until evidence and permitted allocation return. Controller selection/checkpoint format remain open. [C15 §§2,6–7][C15].

### 13.2 Predictive cognition (C-01–C-08)

Multiple competing hypotheses coexist and are tested continuously by observations; no premature single interpretation is required. Predictions may compose fragments into never-experienced trajectories. Node similarity is an entry point; CoTemporal context and Transition sequences test situation compatibility. Similarity jumps are transient cognitive operations, not persistent graph edges. [C21 C-01–C-03][C21].

Hypothesis confidence (credibility), significance (historical weight-informed investigation priority) and expected affect remain independent. Historical weight does not imply confidence. The pool is resource-governed, not a fixed count; hypotheses can suspend/resume and resources redistribute. Each hypothesis has an adaptive temporal horizon and an independently adaptive traversal budget: associative/CoTemporal exploration can cost compute without advancing predicted time. Global confidence and local confidence per trajectory element support partial revision. Representations, calibration, composition reliability, pruning, budget units, cycles and stopping rules remain open; candidate fields/formulas are not approved. [C21 C-04–C-08/§3.1][C21].

### 13.3 Cognitive learning and motivation (C-09–C-20)

Predicted Pain motivates investigation of alternatives; potential Bliss independently motivates planning without threat. Absence of a Pain node, especially after forgetting, is not proof of safety. Adaptive affective balance may accept Pain for later Bliss; there is no approved scalar reward or fixed trade-off coefficient. Temporal preference adapts independently of prediction confidence. Plans persist until sufficient grounds for revision; thresholds, interruption and learning are open. [C21 C-09/C-14–C-17][C21].

Hybrid cognitive learning combines changed experience Memory with independently learned cognitive state, adapting from predicted/actual discrepancy. Imagined events and errors must not be stored as actual history. Specialized independently learned models are approved; the roster of Prediction Reliability, Associative Reliability, Affective Balance, Temporal Discounting, Plan Commitment and Resource Allocation is **Proposed**. Model families, interfaces, initial state, training/feedback/update rules are open; a model need not be neural and no LLM technology is selected. [C21 C-18/C-19][C21].

Three independently persistable categories are actual Experience Memory, Learned Cognitive State, and Active Cognitive State (hypotheses/goals/plans). Consciousness saves/restores learned state and unfinished processing; individual cognitive models are independently transferable. Coordinated snapshot atomicity, formats/versioning and missing-reference handling remain open. Experiments may vary learned models with fixed Memory, transfer/reset models or compare histories without guaranteeing behavior. [C21 C-20][C21].

### 13.4 Cognitive workspaces (C-21–C-29)

Hybrid workspaces retain local copies of retrieved experience plus original references. Copies permit ongoing computation after Memory expiration, but do not resurrect nodes or establish a second long-term experience store. Navigation via references requires live source nodes. Multiple independent workspaces logically coexist, compete for compute, suspend/resume and may exchange results or merge. Concurrency need not mean physical parallelism. Consciousness owns event relevance/routing and selective multicast; delivery to active/suspended workspaces does not grant compute or resume processing. [C21 C-21–C-25/C-29][C21].

Unused workspaces are forgotten, including temporary hypotheses/goals/plans/predictions/local copies, without deleting learned cognitive state or source Memory. Individual TTL uses Shared Agent Clock: creation initializes; actual processing/resumption with processing reinforces; incoming snapshots alone do not; suspension consumes runtime TTL; shutdown freezes it. Workspace Significance dynamically influences initial TTL/reinforcement and is separate from Memory Weight. High significance does not immortalize unused workspaces. Formula, expiry boundary, limits, merge reconciliation/TTL inheritance and handling of missing restored references remain open. [C21 C-26–C-29][C21].

```mermaid
flowchart TD
  E["External escalation"] --> R["Consciousness relevance and selective routing"]
  I["Internal escalation from existing cognition"] --> R
  R --> A["Active workspace"]
  R --> S["Suspended workspace"]
  R --> N["New workspace"]
  Q["Scheduler compute allocation"] --> A
  A -->|"Suspend"| S
  S -->|"Resume with compute and processing"| A
  S -->|"Unused TTL expires"| F["Forget workspace state and copies"]
  A <-->|"Exchange or merge"| N
```

C13's approved single actively developed thought and C-22 multiple workspaces/compute competition are both preserved. No explicit concurrency reconciliation authorizes silently dropping either constraint; see §30. Action intent arbitration and adaptive dispatch are in §§17–18. Memory API/side effects are in §14.

<a id="s14"></a>
## 14. Memory Architecture

### 14.1 Authority, scope and historical boundary

This section consolidates [Memory Revision 3][C19c], byte-identical to [the component copy][M3], amended by FAR-EC-001’s approved affect occurrence attribution and evidence preservation (§19). Revision 2 explicitly supersedes the earlier three-node architecture/candidate TTL mathematics; Revision 3 explicitly approves extensions enumerated in its revision history. **FAR.memory-core is the sole current architectural model of FAR Memory** under FAR-EC-002. Compatible standalone and centralized-experience principles remain in §14.10; the concise retirement and partial ADR supersession record is [R2](#conflict-memory-generation).

Memory records experienced sensory, affective and action history. It stores graph evidence, not necessarily interpretation, and does not infer causality or execute thought. Consumers own navigation, activation and cognitive relevance. Memory owns identity, content immutability, topology, weight, TTL, propagation, reinforcement, expiration and storage consistency. Experience Manager cannot set graph links, weight or TTL. [C19c §§1,8–12][C19c].

### 14.2 Primitive nodes and approved logical schema

| Type | Occurrence / payload | Recording condition |
|---|---|---|
| SensorySnapshot | One incoming chunk from one sensor at recording point; raw sensor fragment at its actual capture interval | Salience, Pain or Bliss; exact accompanying-chunk selection open; valid capture mapping required |
| Action | One primitive command actually dispatched by Cerebellum, per actuator | Every dispatched primitive command, independent of result |
| Pain | One occurrence point: `started_at == ended_at == detected_at`; normalized intensity [0,1]; sensory evidence interval retained in payload | Existing occurrence/experience-recording grounds; temporal eligibility per §19 is not automatic persistence |
| Bliss | One occurrence point: `started_at == ended_at == detected_at`; normalized intensity [0,1]; sensory evidence interval retained in payload | Existing occurrence/experience-recording grounds; temporal eligibility per §19 is not automatic persistence |

Each occurrence is a distinct node; affect types are not singleton vertices. Different sensors/actuators have separate nodes. Direct sensory associations are allowed; sensory memories need not include affect. Memory does not resegment chunks. No Salience, Similarity, semantic concept, belief, skill, episode, NoPain or Action.Result primitive is approved. Higher-level representations remain open. Intention is not an Action occurrence; simultaneous primitive commands can be associated through CoTemporal. Outcomes are selected ordinary SensorySnapshots, not guaranteed success or an aggregate actuator result. [C19c §§2–3][C19c]; [C21 C-10/C-12/C-32][C21].

| Field | Type / applicability | Authority |
|---|---|---|
| id | UUID, all nodes | Memory generates |
| type | NodeType, all | Input |
| started_at, ended_at | Logical graph occurrence timestamps, all; SensorySnapshot actual capture interval, Pain/Bliss detection point | Input; FAR-EC-001 attribution |
| created_at, expires_at | Logical creation/deadline, all | Memory |
| weight | Real/float, all | Memory |
| intensity | Real [0,1], Pain/Bliss | Source supplies; Memory validates |
| sensor_id | SensorySnapshot device identity | Input |
| actuator_id | Action device identity | Input |
| payload | Sensor/command fragment; Pain/Bliss retains original sensory evidence interval and explicit provenance | Input; exact affect encoding and unsynchronized interval representation remain open |
| payload_schema | Immutable payload schema identifier; concrete affect evidence encoding remains open | Input; existing sensor/action schemas retained |

Only `weight` and `expires_at` are mutable, exclusively by Memory. Original experience content and metadata are immutable; no public `update_node()` exists. Exact encoding, time precision and device identifier representation remain open, despite approved public UUID node identity. `remaining_TTL = expires_at - clock.now()`; embeddings/indexes are auxiliary rather than replacement experience payload. FAR-EC-001 fixes capture/evidence/detection attribution; concrete temporal/provenance encoding, payload integration and integer-nanosecond integration remain open in §19/§30. [C19c §2.2][C19c].

### 14.3 Acquisition and historical withdrawals

Global Salience emits Salience for **every chunk from a newly connected sensor** because absent learned baseline suffices. Separate Bootstrap and Selective recording modes are **Withdrawn**. Baseline maturity and affective accompanying-chunk selection remain open. Whether action-induced sensor changes independently trigger recording is also open; C-32 preserves existing Salience/Pain/Bliss triggers rather than recording every consequence. Persistent Similarity edges, Action.Result and historical accumulated weight surviving loss of its graph basis are withdrawn. [C19c §§3,18][C19c]; [C21 C-32][C21].

### 14.4 Temporal graph rules

Only **CoTemporal** (undirected) and **Transition** (directed) are persistent edge types. They are unweighted, have unit hop cost for weight calculations, have no independent TTL, require both live endpoints, and are mutually exclusive for a pair. Edges form only at write time involving new experience. No retrospective linking, rewiring or repair between existing nodes; no similarity edges. [C19c §4][C19c].

For `s < e`, an experience occupies half-open `[s,e)`; `s == e` is a point, not an empty interval; `s > e` is invalid. Under FAR-EC-001, the predicates use the SensorySnapshot capture interval or the Pain/Bliss occurrence point at `detected_at`; affect evidence intervals remain payload information and never substitute as graph occurrence intervals. The predicates and predecessor algorithm below are unchanged. CoTemporal applies to every eligible new-node pair sharing time:

```text
interval / interval: max(s1,s2) < min(e1,e2)
point p / interval:  s <= p < e
point / point:      p1 == p2
```

Pairwise overlap is not transitive; a connected CoTemporal component need not share one instant. A requested time slice filters timestamps, not just connectivity. Experience time, not database write time, determines edges. [C19c §4.1][C19c].

For new `v`, eligible live predecessor candidates `u` of any type must not be CoTemporal and satisfy:

```text
0 <= started_at(v) - ended_at(u) <= max_transition_gap
```

Select **all** candidates with maximal `ended_at`; type, intensity, weight and write order do not break ties. No eligible predecessor means no incoming Transition; skipped chunks are not candidates and full connectivity between time slices is not required. The maximum gap is configurable; 5 seconds is only a Proposed experimental default. Late B between persisted A and C may get A→B while A→C remains and B→C is not retrospectively added. Command/result correlation does not authorize an exception. Canonical undirected keys, physical edge identifiers/constraints and uniqueness implementation remain proposed/open. [C19c §§2.1,4.2–4.3,15][C19c].

The proposed physical edge record is `source_id`, `target_id`, `type`. The earliest Memory draft used illustrative `start_timestamp`/`end_timestamp`; the approved later logical schema uses `started_at`/`ended_at`. Neither historic spelling establishes a different time domain or approved serialization. [C19 §2.1][C19]; [C19b §4.3][C19b]; [C19c §§2.2,4.3][C19c].

```mermaid
flowchart LR
  A["Earlier Audio A"] -->|"Transition"| C["Later C already persisted"]
  A -->|"Transition on late B write"| B["Late B"]
  A ---|"CoTemporal where actual intervals overlap"| V["Video V"]
```

### 14.5 Persistent weight

Weight is global node significance independent of current thought and distinct from confidence, similarity, storage temperature, activation and Workspace Significance. All four types use the approved formula:

```text
w(v) = base_weight + Σ[I(u) * lambda^d(v,u)] for u in A_D(v)
```

`A_D(v)` contains unique live Pain/Bliss within depth D, including self at distance 0 when affective. Both valences contribute positively with validated intensity [0,1]. Distance is shortest hop count over both edge types traversed **in both directions for weight only**; stored Transition direction stays unchanged. Count each affective node once despite cycles/multiple paths. Approved initial defaults are `base_weight=1.0` uniform across types, `lambda=0.5` strictly between 0 and 1, `D=10` hops. Weight is not normalized or architecturally capped. BFS is a proposed reference implementation, not mandated. [C19c §§5.1,15][C19c].

Recalculate affected weight on **every topology mutation**, including ordinary sensory/action writes that create shortcuts and expiration of any intermediary. Weight can decrease; already granted TTL is never revoked. Retrieval frequency does not increase weight; search changes neither weight nor retention. The approved formula has no age term, but explicit absence of separate time decay is still listed Proposed. Example S1—S2—Pain with intensity 1 gives 1.25, 1.5, 2.0; after S2 expires S1 is 1.0 and Pain 2.0, with surviving deadlines unchanged. [C19c §5.2][C19c].

### 14.6 Retention and forgetting

Each node has independent finite TTL, with no intrinsic permanence, special Permanent Memory or architectural TTL cap. Additive reinforcement can preserve it for the agent lifetime. Approved formulas:

```text
initial_TTL(v)        = k_init * w(v)
retrieval_delta(v)    = k_ret * w(v)
propagation_delta(v,u)= k_prop * I(u) * lambda^d(v,u)
```

The three independent coefficients have time units. Initial TTL uses final new graph topology. **In the Proposed deadline representation**, initial `expires_at = now + initial_TTL`; reinforcement adds to the **existing deadline**, not current time. This representation qualification does not change the approved TTL formulas or additive reinforcement behavior. Proposed experimental values are 3600, 600 and 3600 seconds respectively; none is an approved release requirement. [C19c §§6.1,15][C19c].

| Operation | Weight / retention effect |
|---|---|
| New node | Compute weight; initialize its TTL |
| Topology mutation | Recompute affected weights; no automatic surviving TTL change |
| Insert Pain/Bliss | Propagate only the **new** affective contribution to existing live eligible nodes within D |
| Insert ordinary sensor/Action | May change weights; no TTL propagation |
| Search, metadata, neighbors/candidates | No weight or TTL reinforcement |
| Retrieve actual content | Add `k_ret * current_weight` to that node only; no neighbor reinforcement |
| Expire node | Remove it/incident links, recalculate surviving weights; no surviving TTL reduction, cascade or repair |

Do not repeatedly credit historical affect on every write. A new affective node receives initial TTL, not self-propagation; new batch nodes do not get duplicate propagation credit. The rule applies equally to Consciousness, LRM and other consumers. [C19c §§6,9.3,10][C19c].

At **`now >= expires_at`**, a node and its edges are absent from the logical graph even before physical GC. It cannot appear in search/read/traversal, acquire new links, contribute to weight, be reinforced or resurrected. Surviving weights reflect the live graph before public operations. Physical deletion removes incident edges but not neighboring nodes or reconnection; isolated nodes/disconnected subgraphs are valid. Fragmentation is intentional because reconnecting manufactures unrecorded relationships. [C19c §§6.2,13][C19c].

```mermaid
flowchart LR
  subgraph Before["Before B expires"]
    A --> B --> C --> D
  end
  subgraph After["After B expires: no repair"]
    A2["A isolated"]
    C2["C"] --> D2["D"]
  end
```

### 14.7 Write/read/search contracts

Approved public operation shapes (exact language bindings, errors and serialization remain open):

```python
memory.write(experience: Experience) -> NodeId
memory.write_batch(experiences: list[Experience]) -> list[NodeId]
memory.search(query: SearchQuery) -> list[SearchResult]
memory.get_metadata(node_id: NodeId) -> NodeMetadata
memory.get_neighbors(node_id: NodeId) -> list[Neighbor]
memory.retrieve(node_id: NodeId) -> MemoryNode
```

Writes are atomic. Callers supply type/experience boundaries/type-specific content; Memory generates ID, creation time, topology, weight and expiration. Node/edge creation, weight recalculation, TTL and propagation commit/rollback together; deletion and recalculation are likewise atomic. Readers never see partial topology/stale weight. [C19c §9][C19c].

Approved order-independent batch procedure: validate all; create all nodes; create CoTemporal pairs including within batch; select Transition predecessors from existing **and batch** nodes, targeting only new nodes; recompute final weights; initialize all new TTLs; propagate each new affective contribution only to nodes existing **before** batch; atomically commit. Single write may delegate to one-element batch. Order independence concerns topology/weight/TTL, not random UUID values. One consistent transaction logical time is a recommendation, not a separately approved algorithm. [C19c §9.3][C19c].

| Read contract | Content and side effects |
|---|---|
| NodeMetadata | UUID, NodeType, started_at/ended_at/created_at/expires_at, weight, optional sensor_id/actuator_id; no intensity/content |
| Neighbor | Adjacent NodeMetadata, CoTemporal/Transition, Incoming/Outgoing/Undirected relative to requested node |
| MemoryNode | Full metadata plus type-specific payload/intensity; Pain/Bliss includes intensity and retained original sensory evidence interval/provenance under FAR-EC-001; successful retrieve reinforces only that node |
| SearchResult | NodeMetadata plus similarity [0,1], or None for metadata-only search |

Exposing `payload_schema` in metadata is a recommended extension, not separately approved. Only retrieve exposes stored content in the public read API. All enforce strict expiration. No public cognitive traverse algorithm is required; consumers own graph navigation. [C19c §§10–10.1][C19c].

| SearchQuery field | Type / requirement |
|---|---|
| node_type | Required NodeType |
| payload | Optional similarity sample |
| payload_schema | Required for payload search |
| sensor_id / actuator_id | Optional UUID filters |
| time_from / time_to | Optional timestamp bounds |
| min_similarity | Optional float threshold |
| limit | Required integer maximum |

Metadata-only queries use filters. Payload search ranks by **similarity only**, not weight; consumers combine relevance/weight for activation. Search does not return stored payload, activate nodes or extend retention. Time-bound inclusion, ties/metadata order, unsupported-strategy errors and affective-content searches remain open. Registered similarity strategies select by `(node_type,payload_schema)`, not device identity; compatible devices can compare. Scores normalize [0,1]; embeddings/DSP/numerical methods are possible but concrete algorithms, registration and compatibility/versioning remain open. [C19c §§10.2–10.3][C19c].

### 14.8 Storage, indexing and expiration infrastructure

Approved logical storage separation does not mandate separate databases:

| Interface | Responsibility |
|---|---|
| GraphRepository | Nodes, metadata, edges, temporal queries and adjacency |
| PayloadRepository | Immutable content |
| SearchIndex | Derived similarity structures |
| UnitOfWork | Strong graph/payload atomic boundary |

Graph stores payload references; traversal must not load heavy audio/video. Internal weight computation can efficiently access intensity without exposing it through public metadata; its physical placement is an implementation detail. All behavior belongs to Memory Core; first adapters are in-memory. Persistent/distributed adapters remain deferred/open. [C19c §11][C19c].

```mermaid
flowchart TD
  M["Memory Core"] --> U["UnitOfWork"]
  U --> G["GraphRepository"]
  U --> P["PayloadRepository"]
  M --> I["Eventually consistent SearchIndex"]
  M --> R["Similarity strategy registry"]
  M --> C["Shared read-only Agent Clock"]
```

Graph/payload are strongly consistent; SearchIndex is eventually consistent. Committed nodes are immediately available through metadata/neighbors/retrieve, though similarity indexing lags. Index failure does not roll back experience; retry/reindex neither reinforces nor changes weight. Validate candidate liveness against graph; discard work for forgotten nodes. Index loss is not Memory loss; rebuild from live experience is supported. Task delivery, retries and stale generation handling remain open. [C19c §11.1][C19c].

A derived ExpirationQueue, initially a min-heap ordered by deadline, updates when deadlines change and rebuilds from graph metadata. Background GC calls Memory Core, not repositories. Before public operations, reflect all expiration at the operation time. Atomic batch expiration captures time/all due nodes, identifies affected survivors, removes due nodes/edges, recomputes surviving weights once on final topology, commits without changing survivor TTL, and schedules asynchronous physical payload/index cleanup. Stale heap entries cannot expire a reinforced node early. Queue synchronization/cadence/retries remain open. [C19c §13][C19c].

### 14.9 Historical TTL and cognitive graph proposals

C04/C05 preserve the historical conceptual reconstruction `base_TTL + sum(connected emotional coefficients) + access_count`, without recovered units/coefficients. C04 explicitly labels its expression **not a verified implementation formula**. No explicit C04-specific supersession relationship with Memory Revision 2 is established by the sources. This reconstruction is distinct from the initial Memory design's candidate formula below. [C04 §2.1][C04]; [C05 §4][C05].

The initial Memory design's particular functional form was **Proposed**, although additive TTL updates were approved. Memory Revision 2 §13 explicitly supersedes that candidate formula; it is retained here only as historical proposed mathematics, not as the current algorithm. [C19 §6][C19]; [C19b §13][C19b].

```text
TTL_new(v) = TTL_remaining(v) + delta(v, G)
delta(v, G) = b(v) + sum over u in A(v) of w(u) * lambda^d(v,u)
```

| Historical variable | Original meaning / units |
|---|---|
| G | Current Memory graph |
| A(v) | Eligible reachable affective nodes |
| b(v) | Base reinforcement, in time units |
| w(u) | Time-valued contribution derived from affective intensity |
| d(v,u) | Graph distance over CoTemporal and Transition; Transition is traversable in either direction for this TTL calculation without changing stored direction |
| lambda | Decay coefficient strictly between zero and one |

The historical **time-valued w(u) contribution is distinct from current graph-derived Memory Weight** in §14.5. The candidate shortest-path semantics count each affective node once, avoiding duplicate contributions through cycles. Write-driven propagation restricts the credited affective contribution to the newly inserted affective node, rather than applying the full historical sum to every existing node. Initial TTL and retrieval may need different base terms and eligibility rules; no coefficients, depth limits or exact functions were selected in that proposal. [C19 §§5.1,5.3,6][C19].

Current approved Weight and TTL formulas remain those in §§14.5–14.6. Access-sensitive reinforcement remains content-retrieval-only; it does not restore unspecified access-count arithmetic. [C19b §13][C19b]; [C19c §§5–6][C19c].

C16 proposes token-like memory nodes, learned node/edge weights, spreading activation, transient activation, valence and confidence distinctions, typed causal hypotheses and deterministic writes. These are research proposals, **not approved stored weighted edges or extra primitive types**. Similarity retrieval can begin from actual sensory fragments/references/embeddings, preserving unknown interpretation without matching experience. Co-occurring person/scream evidence does not establish source attribution. Optional LLM query construction is a proposed access tool scope, not required reasoning engine. Retrieval relevance differs from historical Memory Activation Score/tier concepts. Progressive summary-first retrieval and attention-ranked search remain proposals. [C16 §§1–8][C16]; [C19c §§2,4,10][C19c].

That research-stage logical Memory Access Layer includes discussed **TimeSeries** and **Experience Summary** without exposing physical layout to Consciousness; summary-first expansion is optional, not required for exact/sensory matching. Suggested experience producers were Thalamus, detectors, Consciousness, Subconsciousness, LRM and Action System, but write timing/ownership was explicitly open. Rule-based duplicate detection, temporal/co-occurrence links, access counters and tier maintenance were candidate mechanisms, not authorization to create causal/semantic knowledge. The human-readable `Human`/`Scream` scenario does not assume those concepts are innate. These older constructs are not silently added to Revision 3 primitives. [C16 §§2–5][C16].

Intentional, contextual and associative retrieval modes remain proposed. Candidate optimizations are asynchronous retrieval, bounded graph traversal and selective context loading; late results must not automatically restart an inactive focus. A cold storage-tier node can be highly relevant to a new snapshot, so current retrieval relevance is not equated with tier/long-term activation. [C16 §3][C16].

### 14.10 Standalone Memory and centralized experience ownership

Memory remains a standalone component with centralized experience ownership and separation from cognitive interpretation. Actual action experiences belong to this central Memory, rather than a separate action experience store. Individuality remains grounded in accumulated experience (§3). These compatible principles of [Core ADR-001][CADR1], [Core action ADR-003][CADR3] and [Core ADR-002][CADR2] remain valid under FAR-EC-002; current public contracts are those in §14.7 and the storage abstractions in §14.8. The partial supersession and retirement note is [R2](#conflict-memory-generation).

Retained component-independence requirements are independently usable packaging with local metadata/minimal dependencies, no AGI Core/utils imports, no import-time environment reads, root logging setup or clients/executors, and host-owned injected infrastructure. Memory does not close externally supplied resources; cleanup is repeat-safe and failed writes cannot claim success. Cognitive/domain conversion stays outside Memory. These compatible boundaries do not impose retired package paths, API shapes, provider pipelines or dependency/backend requirements. [CADR1]; [CADR3]; current storage boundaries in §14.8.

<a id="s15"></a>
## 15. Experience Formation and Memory Recording

Technical observations, raw training data, routine telemetry and model parameters are **not automatically cognitive experience**. Routine CPU/fan readings must not automatically become individual graph nodes. Cognitive processing/context, rather than a local anomaly threshold alone, distinguishes experience. Conscious observations/thoughts/conclusions/decisions/outcomes and selected contextual subconscious events/automatic responses are eligible in C14, but exact selection/granularity is open; no per-token/model-activation persistence follows. Later primitive Memory rules constrain what actual typed events can be written. [C14 §§2–3][C14]; [C19c §§2–3][C19c].

Formation and persistence are separate: experience may be assembled and discarded without central storage; subconscious contextual affect can be experience without conscious escalation. Incremental related graph persistence can precede an episode's completion. The overheating → global pain → recognized situation → load reduction → recovery example is illustrative, not ontology or causal proof. Identity/correlation, idempotency, partial-write consistency and uncertain attribution remain open. [C14 §§4–6][C14].

C14's historical candidate Experience Weight inputs were Pain/Pleasure intensity, salience, novelty, response outcome and conscious escalation, with preferred initial rule-based calculation potentially replaceable by learning. Weight could be reassessed as related events developed; revised-weight-to-existing-TTL mapping/caps/expiry interaction remained open. These upstream arithmetic proposals do not replace the explicitly approved later Memory weight/TTL ownership and formulas. [C14 §5][C14]; [C19c §8][C19c].

Experience Manager is **Proposed**, provisionally inside FAR.core, not an approved deployed component. Candidate functions are bounded developing-event state, collecting chunks/trigger evidence, typed single/batch input preparation and initiating public writes. Earlier weight/initial TTL computation is explicitly superseded by Memory ownership in C19–C22. Whether conscious experience and dispatched Action travel through this manager remains open. C18 agrees Subconsciousness owns central changes; the earlier separate conscious write path and later provisional Core placement are not fully reconciled (§30). [C14 §§4–5][C14]; [C18 §§1,5][C18]; [C19c §8][C19c]; [C22 §§2,3.3][C22].

```mermaid
flowchart TD
  S["Sensory evidence"] --> D["Salience / Pain / Bliss detection"]
  D -->|"Existing recording grounds"| R["Typed experience preparation - owner unresolved"]
  A["Actually dispatched primitive commands"] -->|"Record every command; route open"| R
  R --> W["Memory write / write_batch"]
  W --> T["Atomic graph, weight and TTL mutation"]
  E["Experience Manager - Proposed"] -.-> R
  C["Conscious cognitive experience"] -.->|"Encoding and write ownership open"| R
```

Action dispatch is recorded independently of outcomes. Sensory consequences use ordinary capture/perception/detection and existing triggers; not every consequence is recorded. No separate Action.Result or outcome channel is introduced. FAR-EC-001 attributes Pain/Bliss occurrence to detection time and preserves sensory evidence intervals in payloads; temporal eligibility alone does not require persistence, and no automatic causal links or extra reinforcement are introduced. Affect/chunk/detector provenance does not automatically become a Memory UUID or graph edge. [C21 C-32][C21]; [C23 §8][C23]; [C26 LPB-14][C26].

<a id="s16"></a>
## 16. Cognitive Scheduling

Approved hybrid scheduling consists of global resource arbitration plus a Subconsciousness scheduler managing its own work within global/integrity constraints. Subconsciousness is not limited to leftover compute. Integrity relevance, not conscious ownership, determines priority; critical detection/assessment/protective responses may preempt or reduce ordinary conscious work. Ordinary allocation resumes after stabilization. Heavy retrospective baseline revision does not automatically precede immediate protective action. [C06 §2][C06].

Global detection/escalation must remain operational during consolidation. Emotional shock mandates review but neither immediate heaviest update nor unconditional conscious priority. Threat classification/authority, CPU/GPU/memory/energy/latency budgets, minimum service, preemption, recovery, fairness and publication consistency remain open. Task descriptors, bounded cooperative preemption, reservations, bounded queues/backpressure, versioned baseline publication and optional independent-package interfaces are proposed engineering choices. [C06 §§2,5–6][C06].

C-24/C-30 and C22 distinguish scheduler compute allocation from Consciousness semantics: Consciousness routes workspaces/arbitrates intentions; Scheduler does not interpret thoughts. Event delivery alone neither grants compute nor resumes work. Budget units, priorities, task/checkpoint interfaces and physical placement of global arbitration remain open. Clock measures elapsed runtime, not computational effort; it is not the scheduler. [C13 §8][C13]; [C21 C-24/C-30][C21]; [C22 §3.2][C22]; [C24 CLK-03][C24]; [C09 DEP-14][C09].

<a id="s17"></a>
## 17. Action Planning and Execution

C-10 approves historical replay, composition of known actions and generation of never-performed actions. C-12 combines Desired Sensory State with affective constraints in transient desired outcomes; C-13 permits never-experienced generated outcomes, historical target selection and preservation of acceptable current states. No new goal/NoPain/plan Memory primitives follow. Concrete command generation, feasibility/outcome matching and generative algorithms remain open. [C21 C-10/C-12/C-13][C21].

C-11 **Bidirectional Cognitive Exploration remains Proposed**: forward prediction and backward search from desired outcomes through incoming Transition/CoTemporal to candidate preceding actions. Backward traversal does not reverse history or establish causality. Passive/active prediction distinction, information-seeking actions and multiple competing desired outcomes are additional unapproved proposals. Cerebellum capability descriptions/querying (schemas/parameters/availability/constraints) remain proposed; outcome planning is not delegated to Cerebellum. [C21 §4][C21].

C-30 assigns conflicts between workspace intentions/goals/plans to Consciousness, which may select one or a compromise. Cerebellum handles technical execution conflicts/physical feasibility; Scheduler handles compute. No unconditional priority between LRM and conscious action is approved. C-31 keeps full cognitive plan in Consciousness and dispatches an authorized fragment, one action or batch; single-step is a special case. Confidence, novelty, consequences and observation needs are candidate fragment criteria, not fixed rules. Consciousness can revise/cancel not-yet-executed commands within technical capabilities; Cerebellum does not alter cognitive intent. Checkpoints, cancellation, interruption and LRM/exploration arbitration remain open. [C16 §6][C16]; [C18 §6][C18]; [C21 C-30/C-31][C21].

```mermaid
flowchart TD
  H["Prediction and expected affect"] --> O["Desired sensory state and affective constraints"]
  O -.->|"C-11 Proposed backward planning"| P["Candidate actions and trajectories"]
  P --> C["Conscious intention arbitration and authorized fragment"]
  L["LRM requests"] --> B["Cerebellum: feasibility and technical arbitration"]
  C --> B
  B --> D["Actual actuator dispatch"]
  D --> S["Consequences through ordinary sensors"]
  S --> T["Thalamus and existing perception / detection"]
  T -->|"Existing attention and escalation"| H
  D -->|"Every command; route open"| M["Action recording"]
```

C-32 withdraws the separate Outcome Evaluation Flow. Consequences can be delayed arbitrarily, cross modalities or never arrive. Execution does not establish Desired Outcome achievement. Binary/continuous completion criteria, delayed attribution and Action-to-outcome correlation remain open; no exception to Memory predecessor rules or dedicated result flow is invented. [C21 C-32][C21]; [C19c §2.1][C19c].

<a id="s18"></a>
## 18. Cerebellum and Actuators

Action System is renamed **Cerebellum** by C18. Consciousness and LRM request execution; at startup Cerebellum can autonomously explore capabilities with available resources without a request for each action. Exploration remains bounded by device permissions and safety; idle compute does not authorize unsafe actions. The camera-rotation example illustrates sensory feedback without predefined semantics or causal proof. Selection, completion/restart on new device, device ownership/arbitration, interruption, command/feedback contracts and failures remain open. The bootstrap loop is illustrative, not a polling/termination algorithm. [C18 §§1–7][C18].

Physical sensor positioning/configuration is a **proposed** Cerebellum responsibility, not Attention Gate telemetry modification or a reverse subconscious sensory-control channel. Generic/species-independent input/output capability remains a design requirement in C16. Technical execution feedback proposed in C18 must be distinguished from the separate cognitive outcome flow withdrawn by C-32; no dedicated outcome schema is approved. [C16 §6][C16]; [C18 §§2–3][C18]; [C21 C-32][C21].

Real robotic actuation requires independent physical safety enforcement (DEP-06). The edge/cloud proposal calls for authorized bounded responses, fail-safe stop/inhibition and freshness/permission checks; it does not select hardware/firmware, assign semantic plan decisions to safety hardware or add robotic deployment to Core Phase A. [C09 §§2–6,10–11][C09].

<a id="s19"></a>
## 19. Shared Agent Clock and Temporal Semantics

### 19.1 Authoritative timeline and ownership (CLK-01–CLK-04)

One logical timeline per agent measures accumulated **elapsed running time**, not wall/calendar time or computational effort. A new timeline starts paused at zero with persistent UUID; pause/resume and restore retain identity. Different timeline timestamps cannot be directly compared as experience times. Process-local messages need not repeat timeline ID; cloning/cross-agent exchange remain open. Installing the same clock library in several processes does not synchronize them. [C24].

FAR.contracts owns read-only Clock/time types; FAR.clock owns implementation/lifecycle/snapshots/injectable physical source; Core owns the one instance and persistence/lifecycle; adapters own capture-time conversion. Consumers get a **separate read-only object** delegating to the same clock, not the controller under a narrower annotation. This is an API boundary, not a security sandbox. [C24 CLK-01/CLK-15][C24].

```python
AgentTimestamp = NewType("AgentTimestamp", int)  # integer nanoseconds
AgentDuration = NewType("AgentDuration", int)    # distinct semantic type

class Clock(Protocol):
    @property
    def timeline_id(self) -> UUID: ...
    def now(self) -> AgentTimestamp: ...

class ClockState(Enum):
    PAUSED = "paused"
    RUNNING = "running"

@dataclass(frozen=True)
class ClockSnapshot:
    schema_version: int
    timeline_id: UUID
    elapsed_ns: AgentTimestamp

class ClockController(Protocol):
    @property
    def state(self) -> ClockState: ...
    def start(self) -> None: ...
    def pause(self) -> None: ...
    def snapshot(self) -> ClockSnapshot: ...
    def restore(self, snapshot: ClockSnapshot) -> None: ...

class MonotonicTimeSource(Protocol):
    def now_ns(self) -> int: ...
```

Types/API shapes above are CLK-15 approved; omitted imports/construction/view access are implementation details. Nanosecond representation does not guarantee measurement accuracy. Existing float-second Memory contracts require coordinated migration; the clock document excludes implementing that migration itself. [C24 CLK-02/CLK-15][C24].

### 19.2 Lifecycle and physical source (CLK-05–CLK-10)

```mermaid
stateDiagram-v2
  [*] --> PAUSED: Create or restore
  PAUSED --> RUNNING: start
  RUNNING --> PAUSED: pause
  PAUSED --> PAUSED: pause is idempotent
  RUNNING --> RUNNING: start is idempotent
```

`now()` is frozen while paused; `snapshot()` is allowed running or paused without stopping time; restore is allowed only paused and leaves paused. Core exclusively controls transitions. Offline, paused, system sleep and hibernation do **not** advance time; ordinary running idle does. Wall-clock correction/time zones are irrelevant. Production and tests share AgentClock with SystemTimeSource or controllable ManualTimeSource; deterministic tests advance source without sleeping. A generic monotonic API alone does not prove suspend exclusion; supported-platform source policy/empirical OS validation remain open. [C24 CLK-03/CLK-05/CLK-09/CLK-10][C24].

Clock is thread-safe/passive: atomic lifecycle/restore, concurrent reads, consistent point-in-time snapshots and nondecreasing logical time within a lifecycle without restore. No background thread, event loop or polling is required. Accumulated elapsed plus physical reading minus running anchor is explanatory, not mandated lock/storage algorithm. Clock owns no timers/scheduler/TTL, sensor conversion, filesystem/database persistence or cognitive logic. [C24 CLK-08–CLK-10/§8][C24].

### 19.3 Capture, detection and delivery

| Temporal domain | Approved current semantics | Open implementation contract |
|---|---|---|
| Sensory capture / SensorySnapshot | Actual sensory capture interval, mapped to Agent Timeline where possible; no arrival/detection/processing substitution | Mapping algorithm, uncertainty propagation and unavailable representation |
| Local Salience/Pain/Bliss evidence | Retained `started_at`, `ended_at` evidence interval, possibly preceding detection and spanning chunks; no inferred causality | Concrete shared schema, modality-specific and unsynchronized interval representation |
| Local signal detection | Authoritative `detected_at` from Shared Agent Clock at actual detection; never backdated or assigned from delivery/arbitrary operation completion | Integration/API realization, including native Audio and revisions |
| Multi-chunk provenance | `chunk_ids: tuple[UUID, ...]` includes all directly constituting evidence chunks; no complete-input/state dump or mandatory triggering-chunk ID | Collection order, duplicate handling, cardinality and validation |
| Memory occurrence | SensorySnapshot capture interval; Pain/Bliss point with `started_at == ended_at == detected_at`; original evidence interval in payload | Concrete payload/provenance encoding, write ordering and late persistence |
| Audio native evidence | Exact native intervals, source-frame coordinates and revisions retained, distinct from agent-level detection time | Agent integration assignment/API and revision timestamp policy; no assumption native API already exposes it |
| Delivery / processing | Raw observations and local Salience/Pain/Bliss independently delivered; neither delivery nor processing time defines detection | Precise per-stream guarantees; cognitive integration in relevant Subconsciousness components |

These principles are approved by FAR-EC-001 and supersede only the affected historical temporal/provenance clauses of P-06/P-07/P-08, LPB-03/LPB-05/LPB-06/LPB-07/LPB-10/LPB-14 and CLK-11/CLK-12/CLK-13 (§29). They do not approve LPB-13 or a universal detector operation API. Capture time, sensory evidence interval, actual detection, delivery and processing remain distinct.

Approximate capture mapping retains explicit estimated uncertainty in nanoseconds (CLK-12); illustrative `TimestampMapping(timestamp, uncertainty_ns)` is not a finalized shared schema. Available source-local evidence is preserved when capture mapping is absent, without fabricated Agent Timeline boundaries. Unsynchronized input may support perception/detection/reaction. A valid detection timestamp is independent of valid capture mapping. Pain/Bliss are temporally recordable with valid Agent Timeline detection time, sufficient sensory evidence and explicitly unsynchronized provenance; this is temporal eligibility under existing recording decisions, not mandatory persistence. An unsynchronized SensorySnapshot remains ineligible until valid capture boundaries exist. The concrete representation and validation of unsynchronized evidence intervals remain open. Historical SYNCHRONIZED/ESTIMATED/UNSYNCHRONIZED distinctions apply to evidence mapping, without invalidating otherwise valid detection time. [C24 CLK-11–CLK-13][C24]; [C26 LPB-10/LPB-14][C26], as amended by FAR-EC-001.

```mermaid
sequenceDiagram
  participant Sensor as Sensor evidence
  participant Detector as Stateful detector
  participant Clock as Agent Clock
  participant Route as Delivery path
  Sensor->>Detector: Evidence captured at 20 to 80 ms, possibly across chunks
  Detector->>Detector: Accumulate sufficient evidence
  Detector->>Clock: Read detection time at 260 ms
  Clock-->>Detector: Detection timestamp 260 ms
  Detector->>Route: Signal with detected_at 260 ms, evidence 20 to 80 ms, chunk_ids
  Note over Sensor,Route: If recorded as Pain or Bliss, graph occurrence point 260 ms and evidence interval retained in payload
```

This develops the source LPB-14 example under FAR-EC-001; it is not a finalized protocol. Detection at 260 ms can have different CoTemporal/predecessor relationships from evidence at 20–80 ms: the unchanged graph predicates and predecessor selection use the affect occurrence point. Evidence intervals establish no physical causality, causal edge or new reinforcement rule. Native Audio measurement intervals/frame coordinates and immutable revisions are preserved; they are not silently relabeled AgentTimestamp. Audio’s agent-level detection timestamp exposure, assignment/integration mechanism and revision timestamp policy remain open, and Core Phase A still defers capture mapping. [C26]; [A02]; [A03]; [C25 CORE-11][C25].

Raw sensory observations and Local Salience/Pain/Bliss are independent asynchronous streams, without mandatory cross-stream temporal sorting, global reordering buffer, delivery barrier or chronological merge before Subconsciousness receives them. They do not wait for one another. The shared Clock supplies a common reference for comparison and integration; it does not synchronize delivery. Relevant Subconsciousness components integrate as their cognitive responsibilities require; Thalamus routes with bounded operational coordination and no cognitive temporal-integration responsibility. Approved bounded buffers and Audio source-local ordering, integrity, evidence windows and revision behavior remain valid (§20.2). Exact per-stream delivery guarantees and Memory write ordering/late-persistence implications remain open. No write-ordering mechanism or retrospective graph repair is introduced.

### 19.4 Recovery constraints

Clock snapshot contains only schema_version, timeline_id and elapsed_ns; no wall anchor, agent identity or running state is required. Restore uses a supplied valid snapshot, never estimates missing runtime from wall time. Core must restore mutually consistent state and reject startup without it; older clock plus newer experience is invalid. Durable checkpoint publication/frequency, identity mismatch/older-snapshot policies and distributed synchronization remain open. First implementation is process-local; remote proxies/partitions are deferred. [C24 CLK-06/CLK-07/CLK-14/§9][C24].

<a id="s20"></a>
## 20. Inter-Component Communication and Data Flow

### 20.1 Agent-wide logical contracts

Approved contract-based DI and transport-independent logic allow importable packages in one process or services through adapters. Concrete computational components do not depend directly on each other's implementations; Core composes and FAR.contracts defines interaction ports. Central Nerve/universal Event Bus remains under reconsideration. No broker/RPC/serialization/event-bus replacement is selected. Data Plane (observations/events) and Control Plane (sensitivity requests) remain distinct. [C15 §6][C15]; [C22 §§2.1,4][C22].

The Thalamus→Subconsciousness independent one-way streams, Consciousness↔Thalamus present/live access, Memory read/write boundaries, attention control, action authorization and compute allocation are distinct contracts. FAR-EC-001 rejects a global chronological delivery requirement; streams reach Subconsciousness independently and relevant cognitive components integrate them as needed. Shared envelope/provenance schemas, timeline identity representation, per-stream delivery/ACK, bounded fan-out, deadlines, cancellation and reconnection remain incomplete. Native Audio timing/API and revision timestamp integration, as well as Memory write ordering and late persistence, remain open. A diagram arrow does not choose synchronous calls or a network protocol. [C10]; [C13 §10][C13]; [C22]; [C26], as amended by FAR-EC-001.

### 20.2 Approved independent Audio streaming behavior

The following is specific to the Audio package, not automatically a generic FAR.contracts schema. [A02 §§1–18][A02].

| Area | Approved behavioral contract |
|---|---|
| Channels/layout | Arbitrary positive count under configured limits; planar/interleaved normalized native float32; stable IDs independent of buffer position; reordering/layout alone not anomaly/reset |
| Ownership | Synchronous `process()` borrows immutable-during-call buffers; retain no caller reference after return; copy admitted needed evidence into bounded owned storage |
| Structural errors | Wrong shape/dtype/length/duplicate identity rejects without detector mutation |
| Invalid numeric values | NaN/Inf/outside [-1,1] quarantines affected original channel block, no fine-grained salvage; valid other channels continue; invalid_audio health; not silence or learning |
| Independent sources | Each call can contain one source/nonempty channel subset; omission in another call is not loss; sources may differ in clocks/rates/arrival |
| Adapter alignment | External adapter estimates clocks/accuracy; dependent features declare accuracy needs; unknown/insufficient disables only dependent features |
| Alignment hysteresis | Configured disable threshold, stricter recovery threshold, confirmation duration; transitions emit health; retain baselines but break dependent continuity on loss |
| Partial windows | Preserve eligible separated segments where feature allows; continuous-only restarts after break; no interpolation/fake zeros |
| Coverage | Union feature-eligible observed duration / nominal duration, count overlap once; configurable min_valid_coverage [0,1], optional min_contiguous_duration; explicit unavailable reasons |
| Learning | Assessment, established learning and candidate learning are separate eligibility decisions; reasons inspectable; anomalies do not auto-train established models |
| Reordering | Bounded per-source acquisition-coordinate buffer/max_reorder_delay; no indefinite wait or retroactive change of published results |
| Duplicates/late | No double admission/learning; finalized late data excluded from windows and both learning paths; known finalized overlap trimmed precisely, new suffix admitted once |
| Conflict | Proven incompatible samples at same coordinates do not replace accepted evidence; emit conflicting_observation, retain diagnostic proof; no physical cause diagnosis |
| Bounded comparisons | comparison_retention separate from baselines; beyond proof return late_unverifiable, never fabricated equality/conflict; ambiguous boundaries not guessed |
| Rate/geometry changes | Preserve compatible per-channel baselines provisionally; disable/revalidate affected features; report health; no inferred physical microphone relocation |
| Cross-source finalization | Finite feature-specific wait horizon involving only participating sources; explicit unavailable at boundary; independent channels continue; no late rewrite or implicit wall timer |
| Output | Exactly SalienceResult, SensorHealthEvent, SensorBaselineLifecycleEvent in synchronous batch; stable event_id, emission_sequence within run_id |
| Integration delivery | At-most-once default, no durable retry/ACK/broker/watchdog inside Audio; sequence gaps do not prove final-event delivery |

Acoustic interchannel feature requirements in A02 are broader than A03's per-channel implementation scope. Optional geometry never implies physical positions if absent; unannounced relational changes are local observations, while diagnosis of moved microphones belongs downstream. Unknown synchronization alone does not reduce independent channel confidence or imply acoustic novelty. [A02 §§2–4,10–11,15,18.6][A02]; [A03 §§1,10][A03].

Candidate lifecycle has multiple similarity-associated candidates; temporal proximity alone does not merge them. Each accumulates stability/readiness independently. Promotion preserves older established models. Active/archived/reactivating states retain parameters; reactivation checks compatibility. Physical forgetting/eviction is separate and not approved. Modes are automatic or external_approval. Rejection retains learning and may be re-proposed after material evidence change or explicit request, without per-window repeat. **Candidate-ID promotion block** survives restart and prevents all promotion until explicit unblock/factory reset; similar new candidates do not inherit it. [A02 §12][A02].

Commands carry unique `command_id` and `expected_control_revision`: retained identical repeats return prior receipt with no duplicate effect/event; different-content ID gives command_id_conflict; stale revision gives stale_control_revision. Bounded receipts persist with snapshots; revision checks remain after expiry. Control state and lifecycle event apply atomically. Host authorizes callers; actor metadata is not authentication. [A02 §18.4][A02].

Candidate allocation exhaustion **alone** skips unavailable allocation/dependent learning without consuming an ID, queuing unbounded pending work, evicting/merging/reusing identities, bypassing blocks or forcing incompatible matches. Continue valid admission, time/features/assessments and eligible existing updates. Missing required model means unavailable, not normal/zero. `capacity_exhausted` health with reason `candidate_allocation_skipped`, resource `max_baselines`, first/aggregate/recovery episode rules applies. Other failures retain atomic refusal, including rollback of staged skips. Explicit administrative registration may still refuse at capacity. [AADR2]; [A02 §18.5][A02]; [A03 §10][A03].

Hard resource violations return structured Refusal and SensorHealthEvent with resource/value/limit/excess where known; first and materially worse report promptly, repeats reference resource_episode_id, bounded aggregates include count/duration/peak, end event closes known episode. Audio state/frontiers/baselines are unchanged by refusal; diagnostic/sequence state may advance. Reserved reporting capacity is bounded, not a guarantee under allocator/OS failure. Adapter/integration decides hold/drop. Rejected/dropped evidence never learns; no implicit eviction or new forgetting policy is permitted. Resource facts are not Pain/global salience/protective decisions. [A02 §§16,18.5][A02].

### 20.3 Reported implementation contract — not architectural approval

A02 §19 records a **historical contract skeleton** with single serialized caller and no acquisition devices/tasks/threads/timers. The following reported public entry points are preserved for traceability, not promoted to approved universal interfaces:

```python
SourceSpec.microphone(*, label: str, sample_rate_hz: int,
                      channel_count: int = 1) -> SourceSpec
SourceSpec.new_session(*, sample_rate_hz: int | None = None) -> SourceSpec
SourceSpec.chunk(samples: memoryview | tuple[memoryview, ...], *, first_frame: int,
                 measured_start_ns: int | None = None,
                 received_at: ClockStamp | None = None,
                 layout: Literal["interleaved", "planar"] = "interleaved",
                 channel_ids: tuple[str, ...] | None = None,
                 quality: AcquisitionQuality | None = None) -> AudioChunk

AudioSalienceDetector(config: DetectorConfig)
start_source(spec: SourceSpec) -> OutputBatch
process(observation: AudioChunk | UnavailableObservation) -> OutputBatch
advance_watermark(mark: SourceWatermark) -> OutputBatch
end_source(ref: SourceRef) -> OutputBatch
reconfigure_source(replacement: SourceSpec) -> OutputBatch
update_geometry(geometry: MicrophoneGeometry) -> OutputBatch
register_feature(spec: FeatureSpec) -> OutputBatch
update_alignment(evidence: AlignmentEvidence) -> OutputBatch
alignment_available(feature_id: str, at: ClockStamp) -> bool
feature_status(feature_id: str, at: ClockStamp) -> FeatureStatus
open_relationship_window(window: RelationshipWindow) -> OutputBatch
advance_reference_time(at: ClockStamp) -> OutputBatch
register_candidate(channels: tuple[ChannelKey, ...], *,
                   compatibility: tuple[BaselineCompatibility, ...] = ()) -> OutputBatch
report_readiness(evidence: ReadinessEvidence) -> OutputBatch
candidates() -> tuple[BaselineRecord, ...]
command(command: CandidateCommand) -> OutputBatch
save_baselines(path: Path) -> None
AudioSalienceDetector.from_baselines(path: Path, *,
                                    config: DetectorConfig) -> AudioSalienceDetector
reset_learning() -> OutputBatch
factory_reset() -> OutputBatch
close() -> OutputBatch
```

SourceRef uses source/session/epoch; half-open integer frame intervals start at normalized epoch frame zero. UUID source/channel catalogs are reused for physical identity; labels are not hardware matching. Native flat contiguous one-dimensional `f`/4-byte views and planar tuples have exact lengths; structural rejection does not advance emission sequence. Channel watermarks finalize before the mark, automatic progress subtracts reorder delay with ceiling frame conversion, and end_source finalizes admitted tail. Progress is acquisition distance, not idle wall time; adapter explicitly finishes an inactive tail. [A02 §§19.1–19.2][A02].

The implementation's conservative whole-channel conflicting-overlap quarantine including new suffix and caller-driven relationship time advancement are **Provisional**. Late old epochs are ignored as late_unverifiable rather than reinterpreted at a new rate/clock. Invalid markers are not backfilled. Alignment evidence has explicit epochs/reference mapping/validity/error; no fitting/resampling is inferred. Historical support periods use bounded boundary evidence, not unbounded report ledgers. [A02 §§19.2–19.3,19.7][A02].

OutputBatch reports salience, health, baseline_lifecycle, input_receipts, refusals, command_receipt, finalized, run_id/outcome; ordered merges existing records by cross-family sequence without second delivery. Run sequence continues across resets; restore starts a new run without replay. Resource byte accounting is 4 bytes per valid sample/invalid marker, not RSS; metadata/staging/emissions add bounded overhead. Reported 256-character and nonnegative signed-64-bit coordinate limits, per-count aggregation/worsening rules and diagnostic monotonic episode time are implementation choices. [A02 §19.4][A02].

Reported remediation identifiers **F1–F5** remain implementation corrections, not newly approved design decisions: F1 loss-end recovery boundary and conservative unknown recovery; F2 invalid duplicate/late evidence does not create a new break unless positions are admitted; F3 compatibility→reactivation→readiness→promotion events only for real changes; F4 historical alignment requires a qualified full supporting period with bounded retained evidence; F5 released relationship-window capacity closes that resource episode once. Retained receipt conflicts are detectable; expired command ID reuse with a fresh revision is not universally detectable. [A02 §19.7][A02].

### 20.4 Segmented Audio history

Audio ADR-001 accepts owned immutable native float32 blocks and interval descriptors, separate pending acquisition and finalized comparison histories, and initially sorted `bisect` descriptor indexes. Invalid markers contain no fake samples; gaps remain gaps. Block size/compaction must bound tiny slices pinning huge backing storage and be measured. Preserve source/channel identity, epochs, layouts, exact frame boundaries, reorder/watermarks, numeric equality including signed zero, original-block validation, atomic rollback, F1–F5 and existing logical byte accounting. No public API/output/snapshot schema change is authorized by the representation change. [AADR1].

The motivating historical profile reported 4,096 samples / 16,384 logical float32 bytes occupying about 1,049,077 reachable bytes in per-sample `_Sample`/dictionary storage. Earlier 48 kHz, 10 ms chunks, eight channels and 250 ms comparison retention gave about 19.85 ms median process time and 0.46× real-time throughput. These environment-specific observations motivate the accepted representation change; they neither prove a leak nor set universal budgets. Pending evidence and comparison history remain transient; feature history/raw lookback must be designed independently of learned-model persistence. [AADR1 Context/Storage responsibility boundaries][AADR1].

Sorted segment insertion/staging can be O(S), with one-frame fragmentation making descriptor count approach samples; no constant-time/history-independent claim follows. Future feature/raw lookback and baselines have independent retention. Ring buffer, unindexed chunks and custom balanced-index alternatives have documented trade-offs. Differential traces must preserve observations/order/cardinality/ownership/rollback/sharing; changing private-representation tests cannot weaken behavior. Matched before/after benchmarks cover median/p95/p99/worst, traced retained/peak/RSS/throughput and fragmentation. Targets 4× lower traced memory and 2× lower median for the specified heavy case are goals, not universal guarantees. [AADR1].

### 20.5 Additional reported Audio record details

These names preserve package-contract specificity while retaining A02 §19's implementation status. `SourceInterval` is an exact half-open frame interval; reported `max_reorder_delay_ns` and `comparison_retention_ns` operate on each lane's acquisition frontier. `buffered_sample_count` counts pending plus retained comparison entries. `StructuralInputError` occurs before any state/emission change. The adapter converts `int16`, `int24`, `float64` and other unsupported formats. Feature eligibility reasons include `insufficient_valid_coverage` and `insufficient_contiguous_duration`; the original skeleton reports `unavailable_reasons` containing `not_implemented` and unavailable model fields, rather than fabricated windows/scores. Its earlier Proposed `StreamSpec` carries stream/session/rate/channel/layout with timing open, `ChannelSpec` carries channel_id, and `AudioChunk` carries session_id/first_frame/samples; that sketch was not accepted wholesale. [A02 §§7,14,19.1–19.3][A02].

`AlignmentPolicy` uses explicit caller-selected disable/recovery bounds and confirmation; `ResourceLimits` and `ResourceReporting` values are caller supplied. `max_buffer_bytes` is logical sample/marker payload accounting, not total retained memory; `max_chunk_bytes` is a hard input limit. Historical relationship support is bounded by `max_features` and `max_relationship_windows`; later recovery cannot qualify a window spanning an earlier break, and later expiry cannot invalidate an earlier supported window. No retained proof gives unavailable, not inferred alignment. The reported opt-in window finalizes at stop_ns + wait_horizon on explicit advancement; close aborts unfinished windows without invented measurement time. [A02 §§19.3–19.4,19.7][A02]; [AADR1].

Commands reference `candidate_id`; `promotion_blocked` is independent of readiness/activity/established role. Accepted actions are approve/reject/block/unblock/archive/reactivate, with optional proposal/actor metadata. `materially_changed` with newer evidence or explicit_review=True permits reproposal. Unchanged readiness evidence returns `no_change`; revision-only changes do not fabricate lifecycle events. F3 emits `baseline_compatibility_changed` on compatibility tuple change independently of readiness/activity. Invalid/unknown/duplicate/nonfinite/inconsistent/oversized snapshots give `SnapshotError`. Exact original record definitions are attributed to absent `contracts.py`, `eligibility.py` and `__init__.py`; their contents were not independently inspected. [A02 §§19.5–19.7][A02].

F1 preserves the maximum known exclusive loss-end recovery boundary, does not recover on finalized pre-loss audio and keeps unknown-boundary status conservative until explicit evidence or a new epoch's valid observations. F2 numerically validates the original incoming block, including overlap, but ignored invalid duplicates/late data do not create new acquisition breaks. F4 retains one latest qualified period per feature plus at most one protected boundary-evidence period per pending window, releasing on finalization/reset/close. F5 closes the window-capacity episode once slots release, including admission/reset paths, independently of other resource episodes. Resource refusal episodes end only after successful state commit, not a failed private draft. Physical `suspected_geometry_change` is explicitly not diagnosed from acoustic relations. [A02 §§3,19.2,19.7][A02]; [AM audit correction][AM].

<a id="s21"></a>
## 21. Core Composition and Runtime Lifecycle

CORE-01–CORE-11 approve **Phase A: Fresh Agent Runtime**, process-local and single-use. Core is infrastructure composition/configuration/lifecycle/failure owner, not domain router, cognitive processor or experience selector. AgentClock is mandatory; other enabled components are optional subject to validated dependencies. Disabled components do not initialize. No dynamic dependency resolver/DI framework, plugins, hot swapping, runtime reconfiguration or automatic restart is introduced. [C25].

Approved startup sequence: validate dependencies/config; create fresh paused zero Clock; construct enabled components with same read-only view; prepare workers/resources/channels with acquisition closed; start Clock; enable acquisition; declare operational. Preparation is outside agent lifetime. Preparation failure releases resources without starting Clock; post-start failure cleans up and cannot expose partial operation. API compatibility/concrete dependency graph require assessment, not assumed signatures. [C25 CORE-01/CORE-04/CORE-09][C25].

Approved shutdown: stop new acquisition and admission of independent cognitive tasks where applicable; drain admitted processing/associated writes **while Clock runs**; pause Clock after drain; stop/release in reverse dependency order. Teardown is outside lifetime. Independent components need not initialize serially. Timeouts/forced cancellation/emergency shutdown and active state persistence remain open. [C25 CORE-02/CORE-09][C25].

```mermaid
stateDiagram-v2
  [*] --> CREATED
  CREATED --> INITIALIZING
  INITIALIZING --> RUNNING
  RUNNING --> STOPPING
  STOPPING --> STOPPED
  INITIALIZING --> FAILED
  RUNNING --> FAILED
  STOPPING --> FAILED
```

CREATED is uninitialized; INITIALIZING prepares/starts; RUNNING is operational; STOPPING drains/pauses/tears down; STOPPED succeeds; FAILED is terminal fatal/lifecycle failure. Component availability is separate; **no DEGRADED lifecycle state**. STOPPED and FAILED are terminal for a composition; fresh composition without restore gets a new timeline. Component restart APIs remain unchanged but agent continuation requires Phase B. Exact synchronization/health/error reporting remains open. [C25 CORE-07/CORE-08][C25].

CORE-11 scope: FAR.clock/contracts/memory-core/existing Thalamus, microphone acquisition and Audio Salience, preserving current audio routing/consumers. Memory receives Clock but no automatic sensory writes. Pain/Bliss implementations, cognitive components, Experience Manager/recording, capture mapping, distributed clock and coordinated restore remain deferred. Phase B is blocked pending design; isolated candidate restoration is Proposed. Phase A does not weaken full-architecture timestamp/retention contracts or claim end-to-end cognitive integration. [C25 CORE-05/CORE-11/open register][C25].

<a id="s22"></a>
## 22. Configuration and Dependency Management

Hybrid polyrepo target responsibilities are listed in §7. DI/contract ports/transport adapters isolate implementations; Core explicitly selects components and injects host-owned infrastructure. Detector instances/profiles are per sensor; shared learned mutable state must not cross instance boundaries. Pain/Bliss repository locations remain open. Experience Manager placement is provisional. Contract versioning and migration of earlier monorepo packages are open. [C22 §§2,6][C22]; [C25 CORE-04/CORE-05/CORE-09][C25].

Memory's **No Hardcoded Behavioral Parameters** rule requires external typed configuration, validation at initialization and tuning without code/rebuild. Runtime configuration is immutable; changes occur between runs. Recompute all weights before startup when weight parameters change, preserving granted deadlines/edges; new TTL coefficients/gap affect only future operations. Snapshot captures effective config; hot reload excluded from first implementation. [C19c §15][C19c].

| Parameter | Value / status |
|---|---|
| Memory base_weight | 1.0, Approved initial default |
| Memory affective_decay_factor | 0.5, Approved initial default |
| Memory max_propagation_depth | 10 hops, Approved initial default |
| Memory initial/retrieval/propagation TTL coefficients | 3600 / 600 / 3600 seconds, Proposed experimental defaults |
| Memory max_transition_gap | 5 seconds, Proposed experimental default |
| Audio windows/weights, alignment/coverage/reorder/comparison/resource controls | Externally configurable; concrete values subject to source-specific status |
| Intrinsic Affect Profile | Immutable per instance; learning cannot alter it; format/between-run changes open |
| Core enabled dependencies and detector selection | Approved configurability; exact schema open |

The Memory source's illustrative YAML keys/format are proposed; no key spelling is elevated into mandatory serialization. Audio algorithm settings in the experimental model are copied in the implementation appendix within §32 as **provisional** evidence. Candidate/readiness thresholds and clock source policy are not silently filled. [C19c §15][C19c]; [AM]; [C24 §9][C24]; [C26 LPB-02][C26].

Original **Proposed** `memory.yaml` illustration (the four experimental values retain Proposed status):

```yaml
memory:
  weight:
    base_weight: 1.0
    affective_decay_factor: 0.5
    max_propagation_depth: 10
  ttl:
    initial_coefficient_seconds: 3600
    retrieval_coefficient_seconds: 600
    propagation_coefficient_seconds: 3600
  graph:
    max_transition_gap_seconds: 5
```

<a id="s23"></a>
## 23. Persistence, Snapshots and Restoration

### 23.1 Memory portable snapshot — Approved

Export/full restore are first-implementation scope. Include UUIDs/types/original metadata/timestamps, payloads/intensity, edges/deadlines, effective configuration and AgentClock state. **Rebuild** weight, SearchIndex and ExpirationQueue. Export online/offline captures one consistent state without reinforcement. Restore is offline only, fully replaces Memory, validates before replacement and preserves original state on failure. Preserve identities/edges/deadlines without reapplying initial TTL, propagation, retrieval reinforcement or new links. Restore Clock and rebuild weight/queue before startup; index may rebuild asynchronously. Serialization/versioning/export isolation and coordinated clock restore remain open. Partial import/merge/surgical edits are deferred. [C19c §14][C19c].

### 23.2 Clock, cognition and agent checkpoint

Clock snapshots/consistent recovery are §19. Learned and active cognitive state (including transferable models and unfinished workspaces) have approved independent persistability, not finalized cross-component serialization/atomicity. Local copies after Memory expiration do not restore forgotten graph nodes. Core owns physical persistence but **Phase B coordinated restoration is blocked**; Memory restore or clock snapshots alone do not prove a coherent agent checkpoint. [C21 C-20/C-21][C21]; [C24 CLK-06/CLK-07][C24]; [C25 open register][C25].

### 23.3 Audio learned-state persistence and resets

Approved persistence preserves learned baselines/candidate identities, promotion blocks, bounded command receipts and guards across restart, independently of central Memory. Compatibility checks must respect feature units/revisions/sample-rate/geometry; no silent old-parameter reinterpretation. Metadata-only legacy snapshots remain readable when acoustic parameters extend versioning. Active episodes, pending annotations, impulse/rhythm continuity do not restore. Exact format/migrations are source-level implementation details, not universal architecture. [A01 §8][A01]; [A02 §§12,18.3–18.4][A02]; [A03 §8][A03].

| State | reset_learning() | factory_reset() |
|---|---|---|
| Learned established/candidate models, including archived | Clear | Clear |
| Stable source/channel catalog | Preserve | Clear |
| Candidate-ID promotion blocks/control records | Preserve | Clear |
| Control decision history/revision guards | Preserve | Clear |
| Previously saved snapshot files | Do not delete | Do not delete |

Both resets require stopped acquisition. Preserved blocked IDs do not attach to unrelated new candidates. [A02 §18.3][A02].

Reported metadata skeleton uses strict UTF-8 JSON `far-contract-metadata` v1, bounded reads/counts, rejection of duplicate/unknown/inconsistent/nonfinite fields, same-directory temporary file + flush/fsync/atomic replacement and preserved old file on oversized save. No pickle/executable payload/migration. It stores identities/control/geometry, not audio/alignment validity/active acquisition/output queues or learned acoustic parameters. The later experimental model reports v2 `far-acoustic-parameters-v1`, v1 compatibility and preservation of validated parameters when DSP disabled. These are **reported implementation details**, not conflicting approvals or evidence of current full runtime state. [A02 §19.5][A02]; [AM Bounds and snapshots][AM].

<a id="s24"></a>
## 24. Concurrency and Execution Models

| Area | Documented model / limits |
|---|---|
| Memory first implementation | Single Writer / Multiple Readers; serialize graph/weight/TTL mutations including retrieve and expiration; concurrent readers see consistent state |
| Memory retrieval/expiration | Liveness check plus deadline extension atomic; no resurrection; graph/payload atomic; index outside required synchronous transaction |
| Clock | Thread-safe passive on-demand reads; atomic lifecycle/restore; no worker required |
| Audio | Synchronous public operations with externally serialized ownership in reported skeleton; externally asynchronous source arrival; no internal capture/thread/timer broker implied |
| Sensory integration | Independent asynchronous raw, Salience, Pain and Bliss streams; no all-sensor or cross-stream barrier, global sort/reordering buffer or chronological merge before Subconsciousness; relevant cognitive integration occurs there |
| Baseline revision | Concurrent distinct review/update and ongoing global detection; publication protocol not approved |
| Consciousness | C13 single active developed thought; C-22 multiple logical workspaces with unresolved reconciliation; implementation parallelism within thought not prohibited |
| Internal State | Autonomous subconscious and requested Attention Gate writers; composition/arbitration unspecified |
| Core | Independent preparation may parallelize; admission/drain/clock boundaries stay ordered; terminal single-use runtime |

Sources: [C19c §§9,12–13][C19c], [C24], [A02 §§15,19.1][A02], [C12 §4][C12], [C05–C06][C06], [C13 §8][C13], [C21 C-22][C21], [C17b §5][C17b], [C25]. Exact locks/isolation, operation linearization, expiration queue races/retry, cognitive preemption/checkpoints, per-stream sensory delivery guarantees, Memory write ordering/late persistence, and bounded remote backpressure remain open; no undocumented queue/thread/process model is chosen. FAR-EC-001 preserves approved bounded buffers and source-local Audio ordering/windows/revisions; it adds no mandatory Memory ordering mechanism or retrospective graph repair.

<a id="s25"></a>
## 25. Failure Handling and Degradation

Core applies dependency-aware degradation, retaining unaffected capabilities only while invariants hold. Illustrative approved boundaries: a sensor loss need not stop the agent; Memory loss disables Memory capability; Thalamus loss disables sensory routing; authoritative Clock loss is fatal. Critical dependency classification and detailed cleanup/recovery policy remain open. No automatic restart/complex recovery manager is introduced in Phase A. Infrastructure failures are not automatically cognitive signals/Memory entries. [C25 CORE-03/CORE-10][C25].

Thalamus preserves shared capture/ordinary delivery under slow/cancelled conscious observations, reports explicit unavailable/loss/unsupported data and does not invent cause/history. Audio continues unaffected channels/features; health is separate from acoustics; rejected input preserves transaction state; candidate capacity limits learning alone. Memory failed writes propagate, graph/payload roll back, index loss is rebuildable, invalid restore retains original state, and strict logical expiration does not wait for cleanup. [C10 §7][C10]; [A02]; [AADR2]; [CADR1]; [C19c §§11–14][C19c].

Proposed edge/cloud degradation retains healthy local sensing/global salience/preauthorized bounded responses during cloud loss; remote Memory/Consciousness unavailable, failed escalations explicit, fresh remote authorization required for dependent actions, and stale reconnection state cannot be treated current. Offline escalation retention/reconciliation remains open and cannot become an implicit Thalamus history store. Independent physical safety survives cognition failure. These remain DEP proposal/robotics-specific requirements, not implemented Core guarantees. [C09 §6][C09].

<a id="s26"></a>
## 26. Observability

CORE-10 approves standard Python logging, read-only runtime state, component availability and infrastructure diagnostics without mandatory external monitoring. Health availability is separate from lifecycle state. Cognitive self-perception/diagnostic schemas remain open; logs do not automatically become experience. [C25].

Audio distinguishes objective health, baseline lifecycle, unavailable assessments and emission identity from subjective/global meaning. Reasons for assessment/learning refusal, source/channel/epoch/clock provenance, bounded resource episodes and controls are inspectable. At-most-once sequence tracking detects some gaps but cannot guarantee last-event delivery. Watchdog/end-to-end integrity monitoring belongs outside the Audio package. [A02 §§10–18][A02]; [AADR2].

Validation targets preserve source distinctions: live microphone P0, synthetic/recorded P1; acoustic per-kind precision/recall, decision latency and valid-hour false events; tempo availability/error; process p50/p95/p99, throughput/CPU/memory/refusals; detector/baseline adaptation/continuity. Segmented-history matched differential/performance tests and fragmentation cases remain separate. No approved numeric whole-agent latency, accuracy, resource or fairness budget exists. Candidate baseline audit metadata/version consistency remain proposed. [A01 §9][A01]; [A03 §11][A03]; [AADR1]; [C05 §5][C05]; [C09 §7][C09].

The CV summary reports 334 tests, 180,000 calls/30-minute endurance, 24.4× median-latency and 53.7× retained-memory improvements (95.9%/98.1%), and 4,518 differential checkpoints. AADR1 cites earlier 84-test/storage measurements; A03 cites a 124-test review; A02 §19 describes an earlier unimplemented acoustic skeleton. These are **historical reported observations**, not eternal architecture/test-count invariants or independently verified current performance. The source set alone does not establish production/readiness or a single latest benchmark. [CV]; [AADR1]; [A03]; [A02 §19][A02].

<a id="s27"></a>
## 27. Physical and Distributed Deployment

Logical DI/importable component composition is approved in C22; the specific robotic edge/cloud topology is **Proposed** DEP-01–DEP-05. Sensors/adapters/Thalamus/local detectors, subconscious global salience/recognition and latency-critical local scheduling can be edge-local; Consciousness and central Memory may be remote. Global scheduler arbitration and consolidation placement are open. No AWS/provider/robot/platform/container/Kubernetes/service-per-component choice is approved. [C09]; [C22 §2.1][C22].

```mermaid
flowchart TD
  subgraph Edge["PROPOSED robot / edge"]
    S["Sensors and adapters"] --> T["Thalamus and local detectors"]
    T --> U["Subconsciousness / global salience / recognition"]
    U --> Q["Local scheduling and authorized actions"]
    Q --> Safe["Independent physical safety enforcement - DEP-06 required for robotics"]
  end
  subgraph Remote["PROPOSED optional remote compute"]
    C["Consciousness"] <-->|"Retrieval / persistence"| M["Central Memory"]
  end
  U -.->|"Escalation"| C
  C -.->|"Current / live observation"| T
  T -.->|"Present / future data"| C
  C -.->|"Authorized deliberate action proposal"| Q
```

Dashed cross-host connections denote the proposed placement of existing logical flows, not selected transport. Fast protective sensing/action cannot require remote LLM/Memory in the proposed offline design. Cloud action proposals pass authorization/safety, never directly command motors. Sensory subscriptions are bounded; slow remote consumers cannot block local fast paths; raw cloud audio/video is optional. [C09 §§2–7][C09].

Distribution adds serialization/identity/order, flow control/cancellation/deadlines/delivery/reconnection, authenticated device identity/encrypted transport, observation versus actuation rights, replay protection, credentials and data retention/privacy obligations. Prefer summaries when sufficient; no region/provider is selected. Local learned state needed offline cannot depend on live remote retrieval; synchronization/persistence remain open. Profile p50/p95/p99/worst, throughput, queue depth, loss/deadlines/CPU/RAM/recovery; average RTT does not establish real-time safety. [C09 §§5–8][C09].

The proposed migration is monolith interfaces → robot edge validation → remote experiment with jitter/loss/stale messages/restarts → hardening after safety/offline/authorization contracts. CLK-14 first implementation remains process-local; a distributed diagram does not create synchronized clocks or a coordinated checkpoint protocol. [C09 §9][C09]; [C24 CLK-14][C24].

<a id="s28"></a>
## 28. Cross-Component Architectural Invariants

These obligations retain source-derived authority except for the explicit scoped owner approvals under FAR-EC-001/002/008; no new numbered decision IDs are assigned.

| Invariant | Authority / integration consequence |
|---|---|
| One authoritative timeline; separate consumer read view; no receipt/detection/processing-as-capture substitution | CLK-01/CLK-04/CLK-11–CLK-15 as amended by FAR-EC-001; actual detection and sensory evidence mapping remain separate |
| Local signals retain evidence intervals plus Shared Agent Clock `detected_at` and directly constituting multi-chunk provenance | FAR-EC-001; §9/§19; no point-only detector outputs or evidence-as-causality inference |
| Raw, Salience, Pain and Bliss streams are independent; no global sort/barrier or cognitive integration in Thalamus | FAR-EC-001; cognitive temporal integration belongs to relevant Subconsciousness components |
| Unsynchronized SensorySnapshot is not recordable; affect may be temporally eligible with valid detection time, sufficient evidence and explicit unsynchronized provenance | FAR-EC-001; eligibility is not automatic persistence; no invented capture boundaries |
| Local Bliss requires favorable sensory dynamics; unchanged favorable state alone generates no new Local Bliss | FAR-EC-008; independent Pain and Global Bliss semantics remain unchanged |
| Paused/offline/suspend time excluded; normal running idle and shutdown drain included | CLK-03/CLK-10; CORE-01/CORE-02 |
| Thalamus has no replay/history; conscious live observation is future-only and isolated | TH-05–TH-09 |
| Subconsciousness has no reverse sensor query/control channel | TH-03; DEP-08 |
| Normal/raw observations remain available; local alarms are insufficient for global joint assessment | C03 §2; C12 §§3–5 |
| Global detection survives consolidation; no unconditional conscious compute privilege | C05 §2; C06 §2 |
| Recognition confidence does not authorize safety or prove response success | C07 §§2.1–2.4 |
| Salience is not valence/danger; affect types coexist independently | C01–C03; P-01; LPB-04/LPB-11 |
| Intrinsic affect profiles cannot learn/habituate away local detection | P-11; LPB-01/LPB-02; relation to sensitivity control unresolved |
| Original observations, recalled context, predictions and actual affect remain distinguishable | C13 §§2–5; C-18; P-12 |
| Memory only records actual primitive occurrences; Action means dispatched command | Memory §§2–3; C-10/C-31/C-32 |
| Memory alone mutates topology/weight/deadlines; no retrospective linking/repair | Memory §§4–9 |
| CoTemporal is pairwise occurrence-time overlap; Transition is succession, never causal proof | Memory §4 unchanged; FAR-EC-001 uses capture interval for SensorySnapshot and detection point for Pain/Bliss, retaining affect evidence interval in payload |
| Search/metadata/neighbors do not reinforce or expose content; retrieve does | Memory §10 |
| Unique live affective shortest-path contributions; topology mutation recalculates weight without revoking TTL | Memory §§5–6 |
| Logical expiration is immediate at deadline; no resurrection, cascade or survivor rewiring | Memory §§6.2,13 |
| Graph/payload and weight/TTL mutations atomic; index eventual/rebuildable | Memory §§9,11–13 |
| Candidate allocation exhaustion does not block valid perception or silently evict identities | Audio ADR-002; A02 §18.5 |
| No fabricated silence, zero score or confident normality for missing/unavailable evidence | A02/A03; C12 §4; LPB-09 |
| Audio late/duplicate evidence cannot rewrite published results or learn twice | A02 §§15,18.2; A03 §3 |
| Workspace delivery is distinct from compute and actual-use TTL reinforcement | C-24–C-28 |
| Cognitive intent arbitration, compute allocation and technical execution have separate owners | C-30/C-31; C22 §3 |
| Action consequences return via ordinary sensory flow; no Action.Result/independent outcome flow | C-32; Memory §2.1 |
| Core composes infrastructure without domain routing/automatic recording | CORE-06/CORE-11 |
| Snapshot restore preserves history/deadlines without replaying reinforcement; agent consistency not inferred | Memory §14; CLK-07; Core Phase B |

Architectural validation must also apply the unresolved conflicts and source-specific scope restrictions in §§29–31. Passing isolated implementation tests cannot establish global invariants or resolve an unapproved contract.

<a id="s29"></a>
## 29. Architectural Decision Register

Original numbered decisions are counted once per source namespace, with identical copies/repeated revision entries linked rather than counted again. `ADR-003` in the licensing file is preserved despite its filename `ADR-004` and collision with the action ADR. Unnumbered rows use **source alias + original section**, never an invented approved decision ID. These are editorial decision groups, not a count of atomic requirements. Historical/superseded/proposed rows remain visible; an Accepted ADR may have a superseded subdecision. Source approval applies only to its stated scope. Revision 2’s FAR-EC rows reuse the owner’s existing review-case identifiers as approval anchors, not new numbered decision IDs. Original source identities and unaffected clauses remain; the supersession column records current scoped amendments. The four LPB temporal-review status cells now read Approved for resolved principles, with their concrete contracts explicitly open. Retired extraction-specific source-section rows are replaced by the concise FAR-EC-002 supersession record; this is intentional authorized retirement.

**Register totals: 327 decision groups**, including 126 original-ID entries, 198 retained source-section entries and 3 owner-approval entries using existing FAR-EC identifiers. Six obsolete extraction-specific source-section rows were intentionally removed under FAR-EC-002; no original numbered decision identity was removed.

| Status | Decision groups |
|---|---:|
| Accepted | 6 |
| Agreed | 43 |
| Approved | 174 |
| Approved — Resolved | 2 |
| Approved principles; implementation contracts open | 1 |
| Blocked | 1 |
| Deferred | 1 |
| Illustrative | 5 |
| Open | 12 |
| Proposed | 52 |
| Provisional | 3 |
| Rejected | 11 |
| Reported implementation | 4 |
| Required | 1 |
| Superseded | 6 |
| Withdrawn | 5 |

| Decision ID | Title | Status | Component | Source | Supersedes | Dependencies | Consolidated Section |
|---|---|---|---|---|---|---|---|
| D1 | Acoustic novelty, including joint-feature and temporal novelty | Approved | Local detectors / affect | [A01 D1][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D2 | Stateful streaming raw audio; feature extraction internal | Approved | Local detectors / affect | [A01 D2][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D3 | Multi-scale windows externally configurable | Approved | Local detectors / affect | [A01 D3][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D4 | Selective online baseline adaptation | Approved | Local detectors / affect | [A01 D4][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D5 | Provisional cold-start baseline with confidence | Approved | Local detectors / affect | [A01 D5][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D6 | Candidate baseline for persistent new patterns | Approved | Local detectors / affect | [A01 D6][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D7 | Composite salience score with configurable component weights | Approved | Local detectors / affect | [A01 D7][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D8 | Active-stream discontinuities are salience; separate integrity score contributes to total | Approved | Local detectors / affect | [A01 D8][A01]; identical [C11] source | Historical score name clarified by A02 §18.1; LPB-14 timing review pending | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D9 | Persistent baselines and explicit reset | Approved | Local detectors / affect | [A01 D9][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| D10 | Live microphone is primary validation; synthetic/recorded are supporting tests | Approved | Local detectors / affect | [A01 D10][A01]; identical [C11] source | — | External raw acquisition; local baseline; A02 clarifications | [§9](#s09) |
| DEP-01 | Keep logical component contracts independent of physical placement. | Proposed | Deployment | [C09 DEP-01][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-02 | Place sensors, Thalamus and local detectors on robot/edge. | Proposed | Deployment | [C09 DEP-02][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-03 | Place Subconsciousness, Global Salience and local scheduling on robot/edge. | Proposed | Deployment | [C09 DEP-03][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-04 | Permit Consciousness and centralized Memory to run in cloud. | Proposed | Deployment | [C09 DEP-04][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-05 | Keep basic sensing and bounded protective behavior operational without cloud. | Proposed | Deployment | [C09 DEP-05][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-06 | Enforce physical motion safety independently of cognitive software. | Required | Deployment | [C09 DEP-06][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-07 | Thalamus holds no observation history; Consciousness may request current status/live observations. | Approved | Deployment | [C09 DEP-07][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-08 | Subconsciousness consumes one-way sensory feed and may escalate without querying sensors. | Approved | Deployment | [C09 DEP-08][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-09 | Network transport, ordering, delivery, backpressure, deadlines and reconnection. | Open | Deployment | [C09 DEP-09][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-10 | Offline escalation handling and stale-message reconciliation. | Open | Deployment | [C09 DEP-10][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-11 | Hardware, cloud provider, operational latency and resource budgets. | Open | Deployment | [C09 DEP-11][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-12 | Local learned-state persistence and cloud Memory synchronization. | Open | Deployment | [C09 DEP-12][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-13 | Remote observation and action authorization. | Open | Deployment | [C09 DEP-13][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| DEP-14 | Placement of global scheduler arbitration and background consolidation. | Open | Deployment | [C09 DEP-14][C09] | — | TH-01–TH-09; hybrid scheduler; authorization/safety; clock distribution open | [§27](#s27) |
| TH-01 | Thalamus sits between sensory adapters/local detectors and cognitive subsystems. | Approved | Thalamus | [C10 TH-01][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-02 | Thalamus coordinates live input, local detector integration, sensor health, and sensory routing. | Approved | Thalamus | [C10 TH-02][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-03 | Subconsciousness receives one-way sensory information and never queries or controls sensors. | Approved | Thalamus | [C10 TH-03][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-04 | Subconsciousness may escalate salience/sensor-health concerns to Consciousness. | Approved | Thalamus | [C10 TH-04][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-05 | Consciousness queries Thalamus directly for current stream/sensor status and live observation. | Approved | Thalamus | [C10 TH-05][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-06 | Thalamus stores no observation history; only bounded operational buffering and current metadata are allowed. | Approved | Thalamus | [C10 TH-06][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-07 | Consciousness live observation does not block the ordinary subconscious feed. | Approved | Thalamus | [C10 TH-07][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-08 | Global salience remains in Subconsciousness; local salience stays in local detectors integrated by Thalamus. | Approved | Thalamus | [C10 TH-08][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-09 | Current Consciousness observation interface is read-only; sensor reconfiguration is outside this design. | Approved | Thalamus | [C10 TH-09][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-10 | Concrete event schema, subscriptions, backpressure and delivery guarantees. | Open | Thalamus | [C10 TH-10][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-11 | Which raw/processed observation formats Consciousness may request. | Open | Thalamus | [C10 TH-11][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| TH-12 | Precise status semantics, access control, resource limits and cancellation protocol. | Open | Thalamus | [C10 TH-12][C10] | — | Adapters and local detectors; independent consumers; no history | [§10](#s10) |
| C-01 | Concurrent Predictive Hypotheses | Approved | Consciousness | [C21 C-01][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-02 | Compositional Prediction | Approved | Consciousness | [C21 C-02][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-03 | Progressive Contextual Similarity | Approved | Consciousness | [C21 C-03][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-04 | Separation of Hypothesis Characteristics | Approved | Consciousness | [C21 C-04][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-05 | Dynamic Hypothesis Pool | Approved | Consciousness | [C21 C-05][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-06 | Adaptive Prediction Horizon | Approved | Consciousness | [C21 C-06][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-07 | Hybrid Prediction Horizon | Approved | Consciousness | [C21 C-07][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-08 | Global and Local Confidence | Approved | Consciousness | [C21 C-08][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-09 | Predictive Pain Avoidance | Approved | Planning / execution | [C21 C-09][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-10 | Generative Action Planning | Approved | Planning / execution | [C21 C-10][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-11 | Bidirectional Cognitive Exploration | Proposed | Planning / execution | [C21 C-11][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-12 | Hybrid Desired Outcome | Approved | Planning / execution | [C21 C-12][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-13 | Generative Desired Outcome | Approved | Planning / execution | [C21 C-13][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-14 | Bliss Seeking | Approved | Planning / execution | [C21 C-14][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-15 | Adaptive Affective Balance | Approved | Planning / execution | [C21 C-15][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-16 | Adaptive Temporal Discounting | Approved | Planning / execution | [C21 C-16][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-17 | Adaptive Commitment | Approved | Planning / execution | [C21 C-17][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-18 | Hybrid Cognitive Learning | Approved | Consciousness | [C21 C-18][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-19 | Modular Cognitive Models | Approved | Consciousness | [C21 C-19][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-20 | Cognitive State Persistence | Approved | Persistence / restoration | [C21 C-20][C21]; [C20] retains prior C-01–C-20 text | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§23](#s23) |
| C-21 | Hybrid Cognitive Workspace | Approved | Consciousness | [C21 C-21][C21] | C20 §7.1 workspace choice explicitly selected in Revision 2 | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-22 | Concurrent Cognitive Workspaces | Approved | Consciousness | [C21 C-22][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-23 | Event-driven Workspace Creation | Approved | Consciousness | [C21 C-23][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-24 | Consciousness-owned Workspace Routing | Approved | Consciousness | [C21 C-24][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-25 | Selective Multicast | Approved | Consciousness | [C21 C-25][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-26 | Cognitive Workspace Forgetting | Approved | Consciousness | [C21 C-26][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-27 | Activity-based Workspace TTL | Approved | Consciousness | [C21 C-27][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-28 | Significance-driven Workspace Retention | Approved | Consciousness | [C21 C-28][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-29 | Workspace Interaction and Merging | Approved | Consciousness | [C21 C-29][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§13](#s13) |
| C-30 | Action Arbitration | Approved | Planning / execution | [C21 C-30][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-31 | Adaptive Action Dispatch | Approved | Planning / execution | [C21 C-31][C21] | — | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| C-32 | Outcome Processing Through Existing Sensory Flow | Approved | Planning / execution | [C21 C-32][C21] | Separate Outcome Evaluation Flow withdrawn | Memory Revision 3; sensory/context inputs; Scheduler; Cerebellum | [§17](#s17) |
| P-01 | Independent Affective Model | Approved | Local detectors / affect | [C23 P-01][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-02 | Intrinsic Affective Sources | Approved | Local detectors / affect | [C23 P-02][C23] | FAR-EC-008 supersedes favorable-static-state Local Bliss interpretation only; innate sources and Local Pain retained | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-03 | Local Pain and Local Bliss | Approved | Local detectors / affect | [C23 P-03][C23] | FAR-EC-008: Local Bliss is favorable sensory dynamics; Local Pain, independence and intrinsic detection retained | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-04 | Local Affective Detection | Approved | Local detectors / affect | [C23 P-04][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-05 | Immutable Affective Object Stream | Approved | Local detectors / affect | [C23 P-05][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-06 | Chunk-based Affective Emission | Approved | Local detectors / affect | [C23 P-06][C23] | FAR-EC-001 removes single-chunk confinement; independent evaluation and immutable occurrence streams retained | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-07 | Affective Object Traceability | Approved | Local detectors / affect | [C23 P-07][C23] | FAR-EC-001 replaces mandatory single-chunk provenance with chunk_ids for directly constituting evidence; identities retained | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-08 | Detector-defined Temporal Boundaries | Approved | Local detectors / affect | [C23 P-08][C23] | FAR-EC-001 retains evidence intervals across chunks; authoritative detected_at and affect Memory point replace capture-based signal occurrence | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-09 | Multiple Affective Objects per Chunk | Approved | Local detectors / affect | [C23 P-09][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-10 | Detector-defined Intensity | Approved | Local detectors / affect | [C23 P-10][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-11 | Static Intrinsic Affective Profiles | Approved | Local detectors / affect | [C23 P-11][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§9](#s09) |
| P-12 | Contextual Global Affect | Approved | Global assessment / Attention | [C23 P-12][C23] | — | Intrinsic sensor profile; Memory affect occurrences; Shared Agent Clock | [§12](#s12) |
| LPB-01 | Shared contracts and specialized detectors | Approved | Local detectors / affect | [C26 LPB-01][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-02 | Immutable intrinsic affect profiles | Approved | Local detectors / affect | [C26 LPB-02][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-03 | Detector-defined internal state | Approved | Local detectors / affect | [C26 LPB-03][C26] | FAR-EC-001 permits state/evidence spanning chunks; detector-defined state remains distinct from provenance | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-04 | Normalized intensity semantics | Approved | Local detectors / affect | [C26 LPB-04][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-05 | Positive affect emission | Approved | Local detectors / affect | [C26 LPB-05][C26] | FAR-EC-001 fixes detection-time attribution; positive finite emission retained; FAR-EC-008 requires process-supported Bliss emissions | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-06 | Chunk-bound temporal boundaries | Approved | Clock / temporal contracts | [C26 LPB-06][C26] | FAR-EC-001 supersedes chunk-bound evidence and capture-based occurrence clauses; retains evidence interval, adds detected_at; concrete schema open | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§19](#s19) |
| LPB-07 | Signal identity and provenance | Approved | Local detectors / affect | [C26 LPB-07][C26] | FAR-EC-001 adds detected_at and directly constituting chunk_ids, retains evidence interval and signal/sensor/detector identity; concrete schema open | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-08 | Detector-defined intensity aggregation | Approved | Local detectors / affect | [C26 LPB-08][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-09 | Detector-defined discontinuity recovery | Approved | Local detectors / affect | [C26 LPB-09][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-10 | Explicit temporal reference | Approved | Clock / temporal contracts | [C26 LPB-10][C26] | FAR-EC-001 separates evidence synchronization from valid detection time and affect eligibility; explicit uncertainty/provenance retained | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§19](#s19) |
| LPB-11 | Independent detection | Approved | Local detectors / affect | [C26 LPB-11][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-12 | Raw data only | Approved | Local detectors / affect | [C26 LPB-12][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-13 | Synchronous operations returning result batches | Proposed | Local detectors / affect | [C26 LPB-13][C26] | — | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§9](#s09) |
| LPB-14 | Detection time semantics | Approved | Clock / temporal contracts | [C26 LPB-14][C26] | FAR-EC-001 confirms actual Shared Agent Clock detection, retained evidence, affect Memory point and independent delivery; operation/API contracts remain open | P-01–P-12; CORE-05; CLK-11–CLK-13; raw sensory input | [§19](#s19) |
| CLK-01 | Clock Ownership and Component Boundaries | Approved | Clock / temporal contracts | [C24 CLK-01][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-02 | Integer Nanosecond Time Representation | Approved | Clock / temporal contracts | [C24 CLK-02][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-03 | Monotonic Runtime | Approved | Clock / temporal contracts | [C24 CLK-03][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-04 | Timeline Identity | Approved | Clock / temporal contracts | [C24 CLK-04][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-05 | Two-state Clock Lifecycle | Approved | Clock / temporal contracts | [C24 CLK-05][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-06 | Clock Snapshot Contract | Approved | Clock / temporal contracts | [C24 CLK-06][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-07 | Snapshot-based Crash Recovery | Approved | Clock / temporal contracts | [C24 CLK-07][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-08 | Thread-safe Passive Clock | Approved | Clock / temporal contracts | [C24 CLK-08][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-09 | Injectable Monotonic Time Source | Approved | Clock / temporal contracts | [C24 CLK-09][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-10 | Suspend Time Exclusion | Approved | Clock / temporal contracts | [C24 CLK-10][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-11 | Capture Time Semantics | Approved | Clock / temporal contracts | [C24 CLK-11][C24] | FAR-EC-001: capture semantics retained for sensory evidence/SensorySnapshot; local signal authoritative time is detection | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-12 | Explicit Timestamp Mapping Uncertainty | Approved | Clock / temporal contracts | [C24 CLK-12][C24] | FAR-EC-001 retains mapping uncertainty for evidence; no blanket dependence of detection time on capture mapping | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-13 | Unsynchronized Signal Handling | Approved | Clock / temporal contracts | [C24 CLK-13][C24] | FAR-EC-001 narrows capture-boundary recording bar to SensorySnapshot; Pain/Bliss eligible with valid detection, sufficient evidence and explicit unsynchronized provenance | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-14 | Process-local Implementation Scope | Approved | Clock / temporal contracts | [C24 CLK-14][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CLK-15 | Public API Contract | Approved | Clock / temporal contracts | [C24 CLK-15][C24] | — | FAR.contracts; Core ownership and shared timeline; component APIs | [§19](#s19) |
| CORE-01 | Agent Runtime Initialization | Approved | Core runtime | [C25 CORE-01][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-02 | Graceful Shutdown | Approved | Core runtime | [C25 CORE-02][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-03 | Component Failure Handling | Approved | Core runtime | [C25 CORE-03][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-04 | Component Composition and Configuration | Approved | Core runtime | [C25 CORE-04][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-05 | Sensor-specific Detector Composition | Approved | Core runtime | [C25 CORE-05][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-06 | Communication and Routing Ownership | Approved | Core runtime | [C25 CORE-06][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-07 | Runtime Lifecycle State | Approved | Core runtime | [C25 CORE-07][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-08 | Runtime Restart Semantics | Approved | Core runtime | [C25 CORE-08][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-09 | Component Dependency Management | Approved | Core runtime | [C25 CORE-09][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-10 | Runtime Observability | Approved | Core runtime | [C25 CORE-10][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| CORE-11 | Initial Integration Scope | Approved | Core runtime | [C25 CORE-11][C25] | — | CLK-01–CLK-15; configured enabled dependencies and approved routing | [§21](#s21) |
| ADR-001 | Extract Memory into a Standalone Package | Accepted | Memory | [CADR1][CADR1] | FAR-EC-002 retires incompatible legacy architecture/contracts; standalone Memory and central experience ownership retained | Source-specific namespace; see cited ADR and component section | [§14](#s14) |
| ADR-002 | Ego as an Emergent Property of Memory | Accepted | Identity / cognition | [CADR2][CADR2] | — | Source-specific namespace; see cited ADR and component section | [§3](#s03) |
| ADR-003 | Agent Action Experiences Belong to Centralized Memory | Accepted | Memory | [CADR3][CADR3] | Core ADR-001 transitional ownership superseded; FAR-EC-002 retires incompatible legacy mechanisms/contracts, retains centralized actual action experience | Source-specific namespace; see cited ADR and component section | [§14](#s14) |
| ADR-003 | Intellectual Property and Component Licensing Strategy | Accepted | Scope / licensing | [CADR4][CADR4] | — | Source-specific namespace; see cited ADR and component section | [§2](#s02) |
| ADR-001 | Segmented Audio History Storage | Accepted | Audio / communication | [AADR1][AADR1] | — | Source-specific namespace; see cited ADR and component section | [§20](#s20) |
| ADR-002 | Non-blocking Baseline Candidate Capacity | Accepted | Audio / communication | [AADR2][AADR2] | Whole-transaction refusal for candidate allocation alone | Source-specific namespace; see cited ADR and component section | [§20](#s20) |
| C01 §2.1 | Predefined emotion labels; mapping to primitive affect unspecified | Proposed | Local detectors / affect | [C01 §2.1][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.2 | Absolute-state pain activation and individual danger boundaries | Proposed | Local detectors / affect | [C01 §2.2][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.3 | Beneficial-change pleasure | Proposed | Local detectors / affect | [C01 §2.3][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.4 | Independent asymmetric per-sensor thresholds | Proposed | Local detectors / affect | [C01 §2.4][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.5 | Memory-derived baseline salience and independent attention threshold | Proposed | Local detectors / affect | [C01 §2.5][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.6 | Pain avoidance bias and adaptive sensitivity distinct from activation threshold | Proposed | Local detectors / affect | [C01 §2.6][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.7 | Experience associates actions/context/outcomes without proving causality | Proposed | Local detectors / affect | [C01 §2.7][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §3 | Range-based pain, sensitivity multiplication and utility-delta equations | Illustrative | Local detectors / affect | [C01 §3][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C01 §2.5 proposal | Runtime projection/cache of Memory-derived expectations | Proposed | Local detectors / affect | [C01 §2.5 proposal][C01] | — | See cited source and corresponding component contract | [§9](#s09) |
| C02 Agreed Architectural Direction | Separate detector/baseline/Memory/attention responsibilities | Agreed | Local detectors / affect | [C02 Agreed Architectural Direction][C02] | — | See cited source and corresponding component contract | [§9](#s09) |
| C02 Proposed Data Flow | Local cached baseline and candidate field-level detector contract | Proposed | Local detectors / affect | [C02 Proposed Data Flow][C02] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 1 | Separate Salience Detector responsibility | Approved | Local detectors / affect | [C03 §2 item 1][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 2 | Separate baseline modeling from detection | Approved | Local detectors / affect | [C03 §2 item 2][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 3 | Dynamically learned Memory-derived baselines | Approved | Local detectors / affect | [C03 §2 item 3][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 4 | Sensor-type and joint contextual global models | Approved | Global assessment / Attention | [C03 §2 item 4][C03] | — | See cited source and corresponding component contract | [§12](#s12) |
| C03 §2 item 5 | Local per-sensor salience | Approved | Local detectors / affect | [C03 §2 item 5][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 6 | Global detection independent of local alarms | Approved | Global assessment / Attention | [C03 §2 item 6][C03] | — | See cited source and corresponding component contract | [§12](#s12) |
| C03 §2 item 7 | Escalate unexplained significant global mismatch to Consciousness | Approved | Global assessment / Attention | [C03 §2 item 7][C03] | — | See cited source and corresponding component contract | [§12](#s12) |
| C03 §2 item 8 | Candidate Subconsciousness placement / Sixth Sense name | Proposed | Global assessment / Attention | [C03 §2 item 8][C03] | — | See cited source and corresponding component contract | [§12](#s12) |
| C03 §2 item 9 | Detection does not choose behavioral actions | Approved | Local detectors / affect | [C03 §2 item 9][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C03 §2 item 10 | Danger thresholds independent of familiarity | Approved | Local detectors / affect | [C03 §2 item 10][C03] | — | See cited source and corresponding component contract | [§9](#s09) |
| C04 §2.1 | Explicit temporal experience; TTL expiration physically deletes | Agreed | Memory | [C04 §2.1][C04] | — | See cited source and corresponding component contract | [§14](#s14) |
| C04 §2.2 | Implicit learned influence survives explicit forgetting | Agreed | Subconsciousness / LRM | [C04 §2.2][C04] | — | See cited source and corresponding component contract | [§11](#s11) |
| C04 §2.3 | Cross-sensor global salience and unexplained escalation | Agreed | Subconsciousness / LRM | [C04 §2.3][C04] | — | See cited source and corresponding component contract | [§11](#s11) |
| C04 §2.1 formula | Historical additive emotional/access TTL reconstruction | Illustrative | Memory | [C04 §2.1 formula][C04] | No explicit C04-specific supersession established; historical unverified reconstruction | See cited source and corresponding component contract | [§14](#s14) |
| C05 §2.1 | Subconscious ownership of independent detection and revision | Agreed | Global assessment / Attention | [C05 §2.1][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C05 §2.2 | Mandatory shock / periodic / reflection review, not mandatory update | Agreed | Global assessment / Attention | [C05 §2.2][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C05 §2.3 | Reflection may trigger partial background revision | Agreed | Global assessment / Attention | [C05 §2.3][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C05 §2.4 | Explicit forgetting does not undo implicit learning | Agreed | Global assessment / Attention | [C05 §2.4][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C05 §2.5 | Ongoing joint-state detection and source-unknown escalation | Agreed | Global assessment / Attention | [C05 §2.5][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C05 §5 | Versioning, atomic model publication, evaluation consistency, budgets and audit metadata | Proposed | Global assessment / Attention | [C05 §5][C05] | — | See cited source and corresponding component contract | [§12](#s12) |
| C06 §2.1 | Global and subconscious-local hybrid scheduling | Approved | Scheduler | [C06 §2.1][C06] | — | See cited source and corresponding component contract | [§16](#s16) |
| C06 §2.2 | Integrity-first reprioritization without conscious privilege | Approved | Scheduler | [C06 §2.2][C06] | — | See cited source and corresponding component contract | [§16](#s16) |
| C06 §2.3 | Global detection survives baseline revision | Approved | Scheduler | [C06 §2.3][C06] | — | See cited source and corresponding component contract | [§16](#s16) |
| C06 §2.4 | Emotion affects allocation; fixed conscious precedence rejected | Approved | Scheduler | [C06 §2.4][C06] | — | See cited source and corresponding component contract | [§16](#s16) |
| C06 §5 | Task descriptors, cancellation, reservations, bounded queues and versioned publication | Proposed | Scheduler | [C06 §5][C06] | — | See cited source and corresponding component contract | [§16](#s16) |
| C07 §2.1 | Separate continuous Situation Recognition and classification confidence | Agreed | Subconsciousness / LRM | [C07 §2.1][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §2.2 | Autonomous LRM learning, including single significant event and revision | Agreed | Subconsciousness / LRM | [C07 §2.2][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §2.3 | Ongoing recognition and interruptible response on sharp confidence loss | Agreed | Subconsciousness / LRM | [C07 §2.3][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §2.4 | Learned protective response before conscious escalation with separate authorization | Agreed | Subconsciousness / LRM | [C07 §2.4][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §2.5 | Recognition / response / baseline / global salience are distinct | Agreed | Subconsciousness / LRM | [C07 §2.5][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §4 | Continue, local recovery or escalate after interrupted response | Proposed | Subconsciousness / LRM | [C07 §4][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C07 §5 | Separate confidence policies, safe stops, experience feedback and stable interfaces | Proposed | Subconsciousness / LRM | [C07 §5][C07] | — | See cited source and corresponding component contract | [§11](#s11) |
| C08 §2 | Independent neutral-contract Audio milestone before unrelated reasoning cleanup | Agreed | Local detectors / affect | [C08 §2][C08] | — | See cited source and corresponding component contract | [§9](#s09) |
| C08 §3 | Agree input/output/lifecycle before algorithms or thresholds | Agreed | Audio / communication | [C08 §3][C08] | — | See cited source and corresponding component contract | [§20](#s20) |
| C08 §4 | Eight-step engineering implementation sequence | Proposed | Local detectors / affect | [C08 §4][C08] | — | See cited source and corresponding component contract | [§9](#s09) |
| C12 §2 | External and internal sensors share sensory architecture | Agreed | Primary sensory processing | [C12 §2][C12] | — | See cited source and corresponding component contract | [§8](#s08) |
| C12 §3 | Hybrid normal/raw/features/local-assessment/health feed | Agreed | Primary sensory processing | [C12 §3][C12] | — | See cited source and corresponding component contract | [§8](#s08) |
| C12 §4 | Independent asynchronous learned Adaptive Sensory Integration | Agreed | Subconsciousness / LRM | [C12 §4][C12] | — | See cited source and corresponding component contract | [§11](#s11) |
| C12 §5 | Global affect is not local aggregation; actual vs predicted harm | Agreed | Global assessment / Attention | [C12 §5][C12] | — | See cited source and corresponding component contract | [§12](#s12) |
| C12 §6 | Integration, global expectations, recognition and LRM learn distinct responsibilities | Agreed | Subconsciousness / LRM | [C12 §6][C12] | — | See cited source and corresponding component contract | [§11](#s11) |
| C13 §2 | Independent Sensory and Context Integration with provenance | Agreed | Subconsciousness / LRM | [C13 §2][C13] | — | See cited source and corresponding component contract | [§11](#s11) |
| C13 §3 | Memory change plus historical stream, subconsciously selected | Agreed | Subconsciousness / LRM | [C13 §3][C13] | — | See cited source and corresponding component contract | [§11](#s11) |
| C13 §4 | Global assessment of sensory and contextual outputs independently | Agreed | Global assessment / Attention | [C13 §4][C13] | — | See cited source and corresponding component contract | [§12](#s12) |
| C13 §5 | Recall does not automatically reinforce emotional weight | Agreed | Subconsciousness / LRM | [C13 §5][C13] | — | See cited source and corresponding component contract | [§11](#s11) |
| C13 §6 | Sensory/contextual/combined/closed conscious perception modes | Agreed | Consciousness | [C13 §6][C13] | — | See cited source and corresponding component contract | [§13](#s13) |
| C13 §7 | Attention and conscious activity have independent lifecycles | Agreed | Consciousness | [C13 §7][C13] | — | See cited source and corresponding component contract | [§13](#s13) |
| C13 §8 | Single actively developed thought; semantic relevance belongs to Consciousness | Agreed | Consciousness | [C13 §8][C13] | — | See cited source and corresponding component contract | [§13](#s13) |
| C12 §2 decomposition | Separate local Pain/Pleasure detector packages/interfaces | Proposed | Primary sensory processing | [C12 §2 decomposition][C12] | — | See cited source and corresponding component contract | [§8](#s08) |
| C14 §3 | Technical learning data distinct from selected cognitive experience | Agreed | Experience recording | [C14 §3][C14] | — | See cited source and corresponding component contract | [§15](#s15) |
| C14 §4 | Separate subconscious Experience Manager and bounded assembly/writes | Proposed | Experience recording | [C14 §4][C14] | — | See cited source and corresponding component contract | [§15](#s15) |
| C14 §5 | Rule-based initial Experience Weight inputs/formula | Proposed | Experience recording | [C14 §5][C14] | — | See cited source and corresponding component contract | [§15](#s15) |
| C14 §5 initial TTL ownership | Use upstream Experience Weight to derive initial TTL | Superseded | Experience recording | [C14 §5 initial TTL ownership][C14] | Memory C19 §7 / C19c §8 explicitly gives weight and TTL ownership to Memory | See cited source and corresponding component contract | [§15](#s15) |
| C14 §6 | Incremental event persistence and later significance reassessment | Agreed | Experience recording | [C14 §6][C14] | — | See cited source and corresponding component contract | [§15](#s15) |
| C14 §7 | Stateful subconscious Escalation Manager and initial rule policy | Agreed | Global assessment / Attention | [C14 §7][C14] | — | See cited source and corresponding component contract | [§12](#s12) |
| C14 §7 repeated pain | Repeated escalation above adaptive habituation threshold; safety unchanged | Agreed | Global assessment / Attention | [C14 §7 repeated pain][C14] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §1/§2 | Event-driven persistent cognitive process; result not required for stopping | Agreed | Consciousness | [C15 §1/§2][C15] | — | See cited source and corresponding component contract | [§13](#s13) |
| C15 §1/§3 | Topology B functional attention mediation | Agreed | Global assessment / Attention | [C15 §1/§3][C15] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §1/§3 refinement | Global-only baseline modulation; local independence | Proposed | Global assessment / Attention | [C15 §1/§3 refinement][C15] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §4 | Autosuggestion via attention/perception feedback without dedicated model | Proposed | Global assessment / Attention | [C15 §4][C15] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §4 processing semantics | Suppression / reweighting / overwrite and original-evidence separation | Proposed | Global assessment / Attention | [C15 §4 processing semantics][C15] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §5 | Reversible global conditioning, provenance, reference baseline and feedback bounds | Proposed | Global assessment / Attention | [C15 §5][C15] | — | See cited source and corresponding component contract | [§12](#s12) |
| C15 §6 | Universal Central Nerve transport disposition | Open | Audio / communication | [C15 §6][C15] | — | See cited source and corresponding component contract | [§20](#s20) |
| C16 §1/§2 | Interpret sensory evidence using own experience; unknown if unsupported | Agreed | Memory | [C16 §1/§2][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C16 §1/§3 | Sensory snapshot/similar-node retrieval through unified access layer | Agreed | Memory | [C16 §1/§3][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C16 §1/§4 | Token-like nodes and learned weight computational substrate | Proposed | Memory | [C16 §1/§4][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C16 §3 retrieval | Optional LLM query construction, not mandatory reasoning engine | Proposed | Memory | [C16 §3 retrieval][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C16 §3 insertion | Deterministic physical insertion without inferring semantic/causal knowledge | Proposed | Memory | [C16 §3 insertion][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C16 §4 candidate mechanism | Weighted cognitive edges, spreading activation, learning/decay/inhibition | Proposed | Memory | [C16 §4 candidate mechanism][C16] | — | See cited source and corresponding component contract | [§14](#s14) |
| C17 §9 investigation | Lightweight persistent pain/pleasure regulatory state | Proposed | Local detectors / affect | [C17 §9 investigation][C17] | — | See cited source and corresponding component contract | [§9](#s09) |
| C17b §5 Agreed update ownership | Subconscious autonomous and Attention Gate requested Internal State updates | Agreed | Local detectors / affect | [C17b §5 Agreed update ownership][C17b] | Clarifies earlier open ownership in C17 §8; equations remain proposals | See cited source and corresponding component contract | [§9](#s09) |
| C17b §4 | Clamped baseline-pain times sensitivity example | Illustrative | Local detectors / affect | [C17b §4][C17b] | — | See cited source and corresponding component contract | [§9](#s09) |
| C17b §5 update policy | Accumulation, decay, bounds and writer-composition algorithm | Proposed | Local detectors / affect | [C17b §5 update policy][C17b] | — | See cited source and corresponding component contract | [§9](#s09) |
| C18 §1 rename | Rename Action System to Cerebellum | Agreed | Cerebellum | [C18 §1 rename][C18] | — | See cited source and corresponding component contract | [§18](#s18) |
| C18 §1 invocation | Consciousness and LRM invoke Cerebellum | Agreed | Cerebellum | [C18 §1 invocation][C18] | — | See cited source and corresponding component contract | [§18](#s18) |
| C18 §1 exploration | Resource-available autonomous bootstrap exploration | Agreed | Cerebellum | [C18 §1 exploration][C18] | — | See cited source and corresponding component contract | [§18](#s18) |
| C18 §1 memory | Subconsciousness owns central Memory changes through Access Layer | Agreed | Experience recording | [C18 §1 memory][C18] | — | See cited source and corresponding component contract | [§15](#s15) |
| C18 §1 affect boundary | Attention Gate modulates affective state, not hardware telemetry | Agreed | Local detectors / affect | [C18 §1 affect boundary][C18] | — | See cited source and corresponding component contract | [§9](#s09) |
| C18 §2 device boundary | Physical sensor positioning/configuration belongs to Cerebellum | Proposed | Cerebellum | [C18 §2 device boundary][C18] | — | See cited source and corresponding component contract | [§18](#s18) |
| C18 §3 feedback | Execution feedback contract and memory correlation | Proposed | Cerebellum | [C18 §3 feedback][C18] | — | See cited source and corresponding component contract | [§18](#s18) |
| C19 §2 three-node set | SensorySnapshot / Pain / Bliss as complete primitive set | Superseded | Memory | [C19 §2 three-node set][C19] | C19b §13 explicitly adds Action and replaces three-node architecture | See cited source and corresponding component contract | [§14](#s14) |
| C19 §4.2 single predecessor | Last persisted predecessor without approved max gap/tie rule | Superseded | Memory | [C19 §4.2 single predecessor][C19] | C19b §§4.2,13 precise all-ties configurable-gap rule | See cited source and corresponding component contract | [§14](#s14) |
| C19 §6 candidate TTL formula | Direct graph-dependent candidate TTL mathematics | Superseded | Memory | [C19 §6 candidate TTL formula][C19] | C19b §13 approved weight and TTL formulas | See cited source and corresponding component contract | [§14](#s14) |
| C19b §9.3 batch algorithm | Order-independent intra-batch topology and existing-only propagation | Superseded | Memory | [C19b §9.3 batch algorithm][C19b] | Proposal expressly approved by C19c §§9.3,18 | See cited source and corresponding component contract | [§14](#s14) |
| C19b §10 read proposal | Search / Retrieve / Traverse candidate interface | Superseded | Memory | [C19b §10 read proposal][C19b] | C19c §§10,18 approves four-operation read contract; consumers navigate | See cited source and corresponding component contract | [§14](#s14) |
| C19c §2 | Four primitive occurrence types and dispatched Action semantics | Approved | Memory | [C19c §2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §2.2 | UUID immutable logical node content; only weight/deadline mutable | Approved | Memory | [C19c §2.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §3 | Trigger-based sensory acquisition and all dispatched actions | Approved | Memory | [C19c §3][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §4 | Two unweighted write-time-only edge types, no repair/causal claim | Approved | Memory | [C19c §4][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §4.1 | Half-open intervals, point events and pairwise CoTemporal | Approved | Memory | [C19c §4.1][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §4.2 | All latest-ended eligible predecessors with configurable gap | Approved | Memory | [C19c §4.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §5.1 | Unique live affective shortest-path weight and 1/.5/10 defaults | Approved | Memory | [C19c §5.1][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §5.2 | Recalculate weights on every topology change; no TTL revocation | Approved | Memory | [C19c §5.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §6.1 | Initial/retrieval/new-affect TTL formulas and no repeated historical credit | Approved | Memory | [C19c §6.1][C19c] | — | See cited source and corresponding component contract; deadline representation remains Proposed (§14.6) | [§14](#s14) |
| C19c §6.2 | Strict logical expiration and no resurrection/cascade/reconnection | Approved | Memory | [C19c §6.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §7 | Shared paused/offline Agent timeline | Approved | Memory | [C19c §7][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §8 | Memory exclusively owns topology, weights and retention | Approved | Memory | [C19c §8][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §9.1/§9.2 | Atomic write/write_batch and graph mutation rollback | Approved | Memory | [C19c §9.1/§9.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §9.3 | Order-independent batch topology/final weights/TTL | Approved | Memory | [C19c §9.3][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §10/§10.1 | Metadata/neighbors/search versus content-retrieve contracts | Approved | Memory | [C19c §10/§10.1][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §10.2 | Similarity-only bounded search, no content or reinforcement | Approved | Memory | [C19c §10.2][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §10.3 | Schema-selected normalized pluggable similarity | Approved | Memory | [C19c §10.3][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §11 | Graph/Payload/Index/UnitOfWork abstractions and in-memory first adapters | Approved | Memory | [C19c §11][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §11.1 | Eventual rebuildable asynchronous index with authoritative liveness | Approved | Memory | [C19c §11.1][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §12 | Single Writer / Multiple Readers and serialized TTL mutations | Approved | Memory | [C19c §12][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §13 | Derived min-heap expiration queue; background GC invokes Memory Core | Approved | Memory | [C19c §13][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §13.1 | Atomic final-topology batch expiration | Approved | Memory | [C19c §13.1][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §14 | Consistent export/offline full restore preserving history/deadlines | Approved | Persistence / restoration | [C19c §14][C19c] | — | See cited source and corresponding component contract | [§23](#s23) |
| C19c §15 lifecycle | External typed immutable per-run behavioral configuration | Approved | Configuration / dependencies | [C19c §15 lifecycle][C19c] | — | See cited source and corresponding component contract | [§22](#s22) |
| C19c §4.3 | Canonical CoTemporal keys/physical edge schema | Proposed | Memory | [C19c §4.3][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §5.1 BFS | BFS reference algorithm and affected-node discovery | Proposed | Memory | [C19c §5.1 BFS][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §5.2 no age decay | Explicit absence of independent weight decay | Proposed | Memory | [C19c §5.2 no age decay][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §10.1 metadata extension | Expose payload_schema in public metadata | Proposed | Memory | [C19c §10.1 metadata extension][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §15 experimental defaults | 3600/600/3600-second TTL coefficients and 5-second gap | Proposed | Memory | [C19c §15 experimental defaults][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §3/§18 Separate | Separate Bootstrap / Selective acquisition modes | Withdrawn | Memory | [C19c §3/§18 Separate][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §4/§18 Persistent | Persistent Similarity edges or nodes | Withdrawn | Memory | [C19c §4/§18 Persistent][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §2.1/§18 Action.Result | Action.Result subtype | Withdrawn | Memory | [C19c §2.1/§18 Action.Result][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C19c §5.2/§18 Historical | Historical accumulated weight after loss of graph basis | Withdrawn | Memory | [C19c §5.2/§18 Historical][C19c] | — | See cited source and corresponding component contract | [§14](#s14) |
| C22 §2 | Hybrid polyrepo organization | Approved | Configuration / dependencies | [C22 §2][C22] | — | See cited source and corresponding component contract | [§22](#s22) |
| C22 §2.1 | Contract-based transport-independent injected composition | Approved | Configuration / dependencies | [C22 §2.1][C22] | — | See cited source and corresponding component contract | [§22](#s22) |
| C22 §3.1 | Attention Gate high-level escalation control boundary | Agreed | Global assessment / Attention | [C22 §3.1][C22] | — | See cited source and corresponding component contract | [§12](#s12) |
| C22 §3.3 | Experience Manager acquisition component | Proposed | Experience recording | [C22 §3.3][C22] | — | See cited source and corresponding component contract | [§15](#s15) |
| C22 §2 EM placement | Experience Manager initially inside FAR.core | Provisional | Experience recording | [C22 §2 EM placement][C22] | — | See cited source and corresponding component contract | [§15](#s15) |
| C22 §4 | Attention sensitivity Control Plane; detector-owned effective limits | Approved | Global assessment / Attention | [C22 §4][C22] | — | See cited source and corresponding component contract | [§12](#s12) |
| C22 §4.1 | Hybrid bottom-up/top-down requests and Gate arbitration | Approved | Global assessment / Attention | [C22 §4.1][C22] | — | See cited source and corresponding component contract | [§12](#s12) |
| C22 §4.2 | SensitivityControllable example methods | Illustrative | Global assessment / Attention | [C22 §4.2][C22] | — | See cited source and corresponding component contract | [§12](#s12) |
| C22 §4.3 | Threshold divided by attention coefficient example | Illustrative | Global assessment / Attention | [C22 §4.3][C22] | — | See cited source and corresponding component contract | [§12](#s12) |
| C22 §5 | Modulation coupling to experience recording | Open | Experience recording | [C22 §5][C22] | — | See cited source and corresponding component contract | [§15](#s15) |
| C21 §3.1 | Hypothesis representation fields and confidence input candidates | Proposed | Consciousness | [C21 §3.1][C21] | — | See cited source and corresponding component contract | [§13](#s13) |
| C21 C-19 roster | Six named specialized cognitive model candidates | Proposed | Consciousness | [C21 C-19 roster][C21] | — | See cited source and corresponding component contract | [§13](#s13) |
| C21 §4 additional proposals | Passive/active prediction, information-seeking actions, competing desired outcomes | Proposed | Planning / execution | [C21 §4 additional proposals][C21] | — | See cited source and corresponding component contract | [§17](#s17) |
| C21 C-10 capability contract | Cerebellum-provided capability schemas and querying | Proposed | Cerebellum | [C21 C-10 capability contract][C21] | — | See cited source and corresponding component contract | [§18](#s18) |
| C21 C-23 trigger row | Spontaneous idle Memory exploration | Rejected | Consciousness | [C21 C-23 trigger row][C21] | — | See cited source and corresponding component contract | [§13](#s13) |
| C21 C-32 separate flow | Separate Outcome Evaluation Flow | Withdrawn | Planning / execution | [C21 C-32 separate flow][C21] | — | See cited source and corresponding component contract | [§17](#s17) |
| C23 §5 Proposed interface | Full LocalPain/LocalBliss UUID/float dataclass and exclusions | Proposed | Local detectors / affect | [C23 §5 Proposed interface][C23] | — | See cited source and corresponding component contract | [§9](#s09) |
| C23 §7 decomposition | Separate final Global Pain and Global Bliss detector arrangement | Proposed | Global assessment / Attention | [C23 §7 decomposition][C23] | — | See cited source and corresponding component contract | [§12](#s12) |
| C25 Open and deferred register restoration | Isolated candidate runtime restoration | Proposed | Persistence / restoration | [C25 Open and deferred register restoration][C25] | — | See cited source and corresponding component contract | [§23](#s23) |
| C25 Purpose and boundaries Phase B | Coordinated state restoration design | Blocked | Persistence / restoration | [C25 Purpose and boundaries Phase B][C25] | — | See cited source and corresponding component contract | [§23](#s23) |
| A02 §2 | Multichannel stable identity/layout/optional geometry | Approved | Audio / communication | [A02 §2][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §3 | Independent loss/recovery and explicit geometry handling | Approved | Audio / communication | [A02 §3][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §4 | Rate-change compatibility and health without blanket discard | Approved | Audio / communication | [A02 §4][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §5 | Separate health/acoustic results and explicit discontinuities | Approved | Local detectors / affect | [A02 §5][A02] | — | See cited source and corresponding component contract | [§9](#s09) |
| A02 §10 | Externally aligned independent source clocks and feature hysteresis | Approved | Audio / communication | [A02 §10][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §11 | Feature-specific coverage/continuity and distinct learning eligibility | Approved | Audio / communication | [A02 §11][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §12 | Parallel persistent candidate lifecycle, readiness and external mode | Approved | Audio / communication | [A02 §12][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §12 rejection/block | Rejection is revisable; ID-specific durable block needs explicit lift | Approved | Audio / communication | [A02 §12 rejection/block][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §14 | Borrowed native float32; structural atomicity and invalid channel blocks | Approved | Audio / communication | [A02 §14][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §15 | Source-local asynchronous arrivals, bounded reorder/overlap/late/conflict | Approved | Audio / communication | [A02 §15][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §16 delivery | Three-family synchronous at-most-once integration delivery | Approved | Audio / communication | [A02 §16 delivery][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §16 resources | Bounded structured refusal, separate health, external flow control | Approved | Audio / communication | [A02 §16 resources][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §18.1 | stream_discontinuity_score rename and explicit missing/composite semantics | Approved | Local detectors / affect | [A02 §18.1][A02] | — | See cited source and corresponding component contract | [§9](#s09) |
| A02 §18.2 | Bounded comparison proof, late_unverifiable, exact suffix admission | Approved | Audio / communication | [A02 §18.2][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §18.3 | Separate stopped-source reset_learning and factory_reset semantics | Approved | Persistence / restoration | [A02 §18.3][A02] | — | See cited source and corresponding component contract | [§23](#s23) |
| A02 §18.4 | Revision-checked idempotent commands with bounded persisted receipts | Approved | Audio / communication | [A02 §18.4][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §18.5 | Non-blocking candidate allocation; per-refusal episode and health cadence | Approved | Audio / communication | [A02 §18.5][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §18.6 | Finite participant-specific cross-source window horizon | Approved | Audio / communication | [A02 §18.6][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §18.7 | Contract skeleton authorization without algorithmic approvals | Approved | Audio / communication | [A02 §18.7][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §7 | Original mono/single-grid API sketch not accepted wholesale | Proposed | Audio / communication | [A02 §7][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §19.2 overlap policy | Whole incoming affected-channel quarantine on proven conflict | Provisional | Audio / communication | [A02 §19.2 overlap policy][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §19.3 relationship progress | Explicit caller-driven reference-clock relationship finalization | Provisional | Audio / communication | [A02 §19.3 relationship progress][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A02 §19.1–§19.7 | Exact skeleton APIs, snapshots, bounds and remediation F1–F5 | Reported implementation | Audio / communication | [A02 §19.1–§19.7][A02] | — | See cited source and corresponding component contract | [§20](#s20) |
| A03 §2 | Exactly six acoustic change kinds with independent simultaneous evidence | Approved | Local detectors / affect | [A03 §2][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §3 | Three output families, full immutable change revisions, early anchored grouping | Approved | Local detectors / affect | [A03 §3][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §4 | Expected presence versus novelty; asymmetric confirmation and no gap fabrication | Approved | Local detectors / affect | [A03 §4][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §5 | Independent rise/drop relative-and-absolute transition gates | Approved | Local detectors / affect | [A03 §5][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §6 | Observed-IOI rhythm, ambiguity/unavailability, frozen trend deadline | Approved | Local detectors / affect | [A03 §6][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §7 | Optional NumPy DSP, causal source-frame FFT and compatible bands | Approved | Local detectors / affect | [A03 §7][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §8 | Pre-update selective learning, independent eligibility and versioned snapshots | Approved | Local detectors / affect | [A03 §8][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §9 | Available-only scores/confidence; no redistributed missing weights | Approved | Local detectors / affect | [A03 §9][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §10 | Atomic private DSP drafts, independent bounds and preserved refusal semantics | Approved | Audio / communication | [A03 §10][A03] | — | See cited source and corresponding component contract | [§20](#s20) |
| A03 §11 | Synthetic/regression/live measured validation, no unmeasured guarantees | Approved | Local detectors / affect | [A03 §11][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| A03 §12 | Provisional configurable numerical/DSP choices; no vocabulary expansion | Approved | Local detectors / affect | [A03 §12][A03] | — | See cited source and corresponding component contract | [§9](#s09) |
| AM Experimental numerical policy | DSP parameter defaults, scoring/confidence and acoustic heuristics | Reported implementation | Local detectors / affect | [AM Experimental numerical policy][AM] | — | See cited source and corresponding component contract | [§9](#s09) |
| AM remediation sections | Historical gain-edge/rhythm corrections and limited broader-validation gate | Reported implementation | Observability / validation | [AM remediation sections][AM] | — | See cited source and corresponding component contract | [§26](#s26) |
| CV entire source | Historical tests/endurance and latency/memory improvement claims | Reported implementation | Observability / validation | [CV entire source][CV] | — | See cited source and corresponding component contract | [§26](#s26) |
| CADR2 Alternatives: Retain standalone Ego | Retain standalone Ego — Artificial competing identity boundary | Rejected | Memory | [CADR2 Alternatives: Retain standalone Ego][CADR2] | — | See cited source and corresponding component contract | [§14](#s14) |
| CADR2 Alternatives: Mandatory isolated Ego graph | Mandatory isolated Ego graph — Preserves separation in another representation | Rejected | Memory | [CADR2 Alternatives: Mandatory isolated Ego graph][CADR2] | — | See cited source and corresponding component contract | [§14](#s14) |
| CADR2 Alternatives: Replacement self-model service | Replacement self-model service — Recreates removed abstraction | Rejected | Memory | [CADR2 Alternatives: Replacement self-model service][CADR2] | — | See cited source and corresponding component contract | [§14](#s14) |
| CADR4 Alternatives: Whole-project Apache-2.0 | Whole-project Apache-2.0 — Conflicts with proprietary control goals | Rejected | Scope / licensing | [CADR4 Alternatives: Whole-project Apache-2.0][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| CADR4 Alternatives: Whole-project MIT | Whole-project MIT — Permits distribution/commercial use contrary to goals | Rejected | Scope / licensing | [CADR4 Alternatives: Whole-project MIT][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| CADR4 Alternatives: GPL/AGPL for current Core goals | GPL/AGPL for current Core goals — Does not prohibit commercial use | Rejected | Scope / licensing | [CADR4 Alternatives: GPL/AGPL for current Core goals][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| AADR2 Alternatives: Refuse entire audio transaction at candidate capacity | Refuse entire audio transaction at candidate capacity — Couples perception to learning capacity | Rejected | Audio / communication | [AADR2 Alternatives: Refuse entire audio transaction at candidate capacity][AADR2] | — | See cited source and corresponding component contract | [§20](#s20) |
| AADR2 Alternatives: Increase capacity as the solution | Increase capacity as the solution — Postpones rather than removes dependency | Rejected | Audio / communication | [AADR2 Alternatives: Increase capacity as the solution][AADR2] | — | See cited source and corresponding component contract | [§20](#s20) |
| AADR2 Alternatives: Automatically evict/replace candidates | Automatically evict/replace candidates — Changes identity/retention guarantees | Rejected | Audio / communication | [AADR2 Alternatives: Automatically evict/replace candidates][AADR2] | — | See cited source and corresponding component contract | [§20](#s20) |
| AADR2 Alternatives: Disable all learning when full | Disable all learning when full — Blocks eligible existing-model updates | Rejected | Audio / communication | [AADR2 Alternatives: Disable all learning when full][AADR2] | — | See cited source and corresponding component contract | [§20](#s20) |
| CADR4 §6 source-available option | Public noncommercial source-available Core licensing | Deferred | Scope / licensing | [CADR4 §6 source-available option][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| CADR4 §4 Memory license | Apache-2.0 candidate for Memory, not granted | Proposed | Scope / licensing | [CADR4 §4 Memory license][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| CADR4 §4 future releases | Future package/dataset/model licenses and release boundaries | Open | Scope / licensing | [CADR4 §4 future releases][CADR4] | — | See cited source and corresponding component contract | [§2](#s02) |
| FAR-EC-001 | Temporal semantics | Approved principles; implementation contracts open | Cross-component temporal contracts | Owner-approved update request, §5; [R1](#conflict-time) | Only affected P/LPB/CLK temporal and provenance clauses; see rows above | §9/§14/§19/§20; schemas, Audio integration, stream guarantees, Memory ordering and emission density remain open | [§19](#s19) |
| FAR-EC-002 | Legacy Memory retirement | Approved — Resolved | Memory | Owner-approved update request, §3; [R2](#conflict-memory-generation) | Incompatible Core ADR-001 and action ADR-003 clauses retired; compatible standalone/central-experience principles retained | Sole current model FAR.memory-core; no compatibility or coexistence obligations; historical data outside scope | [§14](#s14) |
| FAR-EC-008 | Dynamic Local Bliss | Approved — Resolved | Local detectors / affect | Owner-approved update request, §4; R8 | Favorable-static-state interpretation in P-02/P-03 superseded; historical Pleasure developed into dynamic Bliss | Detector-defined dynamics/state/aggregation and immutable profile; no separate Pleasure primitive; Local Pain/Global Bliss unchanged | [§9](#s09) |

<a id="s30"></a>
## 30. Architecture Review Register

**Owner-approved status update:** FAR-EC-001’s architectural principles are resolved with implementation contracts open; FAR-EC-002 and FAR-EC-008 are resolved. The six other cases remain open without a selected solution. The owner’s 2026-12-07 update request is the new authority for these three changes; original documents were not amended. R1–R9 remain editorial navigation labels corresponding to FAR-EC-001–009, not newly numbered architectural decisions.

| Review case | Current status |
|---|---|
| FAR-EC-001 / R1 | Architectural principles resolved; implementation contracts remain open |
| FAR-EC-002 / R2 | Resolved |
| FAR-EC-003 / R3 | Open |
| FAR-EC-004 / R4 | Open |
| FAR-EC-005 / R5 | Open |
| FAR-EC-006 / R6 | Open |
| FAR-EC-007 / R7 | Open |
| FAR-EC-008 / R8 | Resolved |
| FAR-EC-009 / R9 | Open |

<a id="conflict-time"></a>
### R1 — FAR-EC-001: Temporal semantics

**Architectural principles resolved; implementation contracts remain open.** Owner approval fixes Shared Agent Clock `detected_at` at actual detection for Local Salience/Pain/Bliss, alongside retained sensory evidence intervals and directly constituting multi-chunk provenance. SensorySnapshot retains capture occurrence; Pain/Bliss Memory occurrence is a detection point, with original evidence interval in payload. Explicit unsynchronized provenance plus sufficient evidence and valid detection time can make affect temporally eligible, while an unsynchronized SensorySnapshot remains ineligible. Eligibility is not automatic persistence. Independent raw/Salience/Pain/Bliss streams require no global chronological delivery or Thalamus temporal integration (§9, §14, §19–§20). Existing graph predicates, predecessor selection, Weight/TTL, atomicity/batch, expiration/fragmentation and no-retrospective-repair rules remain unchanged.

Only the affected clauses of P-06/P-07/P-08, LPB-03/LPB-05/LPB-06/LPB-07/LPB-10/LPB-14 and CLK-11/CLK-12/CLK-13 are amended (§29). Unaffected identity, intensity, independence, detector state, immutable profiles, discontinuity handling and Clock lifecycle/persistence requirements remain approved. Audio’s native evidence intervals, frames, source-local ordering/windows and immutable revisions remain; an agent detection timestamp is not assumed already available.

**Open contracts:** concrete shared temporal/provenance schemas; unsynchronized evidence interval representation; multi-chunk collection ordering, duplicates, cardinality and provenance validation; native Audio detection-time integration/API and revision timestamp semantics; precise per-stream delivery guarantees; Memory write ordering and late-persistence implications; affect emission density and its influence on Memory reinforcement. No adapter assignment mechanism, revision policy, Memory write-ordering mechanism, retrospective graph repair or universal operation API is selected. LPB-13 remains Proposed.

<a id="conflict-memory-generation"></a>
### R2 — FAR-EC-002: Legacy Memory architecture retired

**Resolved — owner-approved retirement.** FAR.memory-core is the sole current Memory model. The historical dynamic ontology, Neo4j-oriented and LLM-integrated architecture and all legacy Memory public contracts are retired, with no backward compatibility layer, coexistence obligation or legacy API constraint. This explicitly supersedes incompatible portions of Core ADR-001 and Core action ADR-003; their compatible standalone Memory, centralized actual experience/action ownership, experience-grounded individuality and separation from cognitive interpretation remain (§3, §14.10). Retirement does not prohibit a future Neo4j or other graph-database storage adapter. Historical data migration, preservation and deletion are outside this approval. Original ADRs remain unchanged.

### R3 — Global-only attention modulation versus detector Control Plane

**Classification: approved later direction requiring reconsideration of earlier working restrictions; scope/behavioral inconsistency, not an asserted explicit supersession.** C15's latest proposed refinement limits attention modulation to Global Baseline, preserves local detector baselines/outputs, and places suppression/overwrite centrally. C17b/C18 repeat local independence/global modulation and permit regulated affective Internal State. C22 approves sensitivity control of controllable detectors, with local-audio sensitivity as an example, but says modulation does **not** change Learned Baseline or interfere directly with learning. [C15 §§1,3–6][C15]; [C17b §§1,5][C17b]; [C18 §§1–2][C18]; [C22 §§3–5][C22].

These might be reconciled by separate temporary sensitivity, global interpretation and immutable learned state, but no source approves that decomposition. Affected: FAR.attention, local/global detectors, Internal State, recording triggers, calibration and absolute safety limits. Open: which detectors are controllable; global-baseline modification versus conditioning; innate profile stability; composition and restoration of coefficients; whether escalation and recording use separate sensitivities. The example formula is not a resolution or permission to alter Audio internals.

### R4 — Escalation Manager, Attention Gate and direct Global Salience escalation

**Classification: responsibility-boundary conflict / incomplete routing.** TH-04/C03/C05 agree subconscious/global escalation to Consciousness; C13 defers exclusive source/ownership; C14 §7 explicitly agrees a stateful subconscious Escalation Manager for identity/lifecycle/repeated pain; C22 §3.1 gives Attention Gate escalation control at a working high level. C22 does not explicitly retire or delegate Escalation Manager. [C10 TH-04/TH-08][C10]; [C03 §2][C03]; [C05 §2.5][C05]; [C13 §10.1][C13]; [C14 §7][C14]; [C22 §3.1][C22].

Affected: global detector outputs, health escalation, LRM, repeat-pain requests, attention activation, workspace routing and scheduler priority. Missing: final exclusive/delegated authority, candidate inputs, acceptance/update/ACK/close identities, route through compute boundary, deduplication versus legitimate repeats. No combined new controller is invented. The diagram in §6 intentionally leaves the boundary unresolved.

### R5 — Experience write ownership and proposed manager placement

**Classification: responsibility conflict with partially explicit supersession.** C14 permits Consciousness as a separate logical experience source and leaves shared versus separate write paths open. C18 agrees Subconsciousness owns changes, with Consciousness/LRM/Cerebellum providing experience rather than independently writing semantic knowledge. C22 provisionally places proposed Experience Manager in Core while CORE-06/CORE-11 exclude Core domain selection/automatic recording. Memory explicitly supersedes upstream weight/TTL calculation, but not every experience-authoring path. [C14 §§3–5][C14]; [C18 §§1,5][C18]; [C19c §8][C19c]; [C22 §§2,3.3][C22]; [C25 CORE-06/CORE-11][C25].

Affected: experience selection, manager ownership versus package location, Action recording, conscious thoughts/conclusions and immutable primitive write contracts. Required review: logical decision owner, execution location and invocation ports, translation of conscious experience to approved primitives, correlation/batch/eligibility and whether all commands route through proposed manager. Core placement alone cannot authorize domain writes; pending manager approval cannot suspend approved Action/affect recording grounds in the target design.

### R6 — One active thought versus multiple workspaces

**Classification: incomplete concurrency reconciliation, not proven incompatibility.** C13 §8 agrees only one actively developed conscious thought, allowing parallel work within it. C-22 approves multiple independent workspaces competing for compute and suspension/resumption, without mandating physical parallelism; C-29 permits exchange/merge. A single scheduler could time-share workspaces, but no source explicitly adopts that interpretation or supersedes the earlier restriction. [C13 §8][C13]; [C21 C-22/C-29][C21].

Affected: scheduler grants, workspace active/suspended meaning, cognitive state preservation, internal escalations and intention arbitration. Distinguish problem attention from perceptual channel closure: closed integrated perception under C13 is not automatically inactive problem focus under C15. Decide legal simultaneous development/grants and state transitions; this consolidation does not select a scheduler policy.

### R7 — Approved independent global affect components versus proposed decomposition

**Classification: approval-status inconsistency / responsibility refinement needing review.** C12 §5 and C13 §4 call Global Pain, Global Pleasure and Global Salience independent components. P-12 approves contextual global affect but labels separate Global Pain/Bliss detectors a proposed final arrangement. It does not explicitly supersede the earlier independent-component decision. [C12 §§5–7][C12]; [C13 §4][C13]; [C23 §7][C23].

Affected: Subconsciousness component inventory, integrated-stream inputs, local/global representation, contracts and potential models. Keep independent signals and context/sensory provenance; review whether functional separation is approved while package/model decomposition remains proposed, or whether the earlier component boundary is being reconsidered. No final package layout or merged affect model is inferred.

### R8 — FAR-EC-008: Dynamic Local Bliss

**Resolved — owner-approved semantics.** Historical change-based Pleasure is developed into current dynamic Local Bliss, not a separate primitive or detector. Favorable dynamics include movement toward optimum and favorable temporal/spatial-temporal processes or oscillations; no monotonic stepwise improvement is required, and aggregate quantities can remain constant. Unchanged favorable state alone generates no new Local Bliss. This supersedes the incompatible static-state interpretation of P-02/P-03. Specialized detectors and immutable intrinsic profiles own algorithms, state and intensity aggregation; multiple positive emissions require support from the process. No universal utility/derivative/harmonic/threshold algorithm or cross-sensor calibration is mandated (§9). Local Pain, Global Bliss and the unresolved global decomposition case R7 are unchanged.

### R9 — Global Salience ownership reopened after explicit assignment

**Classification: later reopened question inconsistent with earlier assigned responsibility.** C03/C04 initially use candidate Subconsciousness placement; C05 §2 explicitly assigns global detection and revision to Subconsciousness. C15 §7 later asks whether GSD is independent or logically subconscious and leaves order relative to suppression/Attention Gate unresolved. C22's separate Gate/modulation boundary does not explicitly resolve ownership. [C03 §2.8][C03]; [C04 §2.3][C04]; [C05 §2.1/§2.5][C05]; [C15 §§3,7][C15]; [C22 §3][C22].

Affected: computational component responsibility, global baseline owner, detector/modulation ports, scheduling and escalation. Preserve C05's agreed ownership and mark the reopened architectural question; do not infer a newly independent repository or silently treat an earlier decision as withdrawn.

### Gaps and historical changes that are not additional contradictions

| Finding | Classification and treatment |
|---|---|
| Independent raw/Salience/Pain/Bliss delivery; reported Thalamus FIFO only preserves per-connection/native order | FAR-EC-001 resolves absence of global chronological delivery; precise per-stream guarantees and Memory write ordering/late persistence remain open |
| Audio has independent native evidence clocks/frame coordinates; Core Phase A defers shared capture mapping | FAR-EC-001 preserves native evidence/revisions; agent-level detection integration and revision timestamp policy remain open, without relabeling native time |
| ExperienceManager remains Proposed; source diagrams sometimes depict it | Proposal status preserved, not evidence of approval |
| New-sensor global salience versus provisional local Audio cold start | Different assessment scopes; no proven contradiction or implicit high-confidence local score |
| General baselines dynamically derived from central Memory versus Audio learning/persisting directly from valid incoming streams | Incomplete learning/evidence integration boundary; no explicit supersession or requirement for live central retrieval per sample is inferred |
| Fixed temporal Memory edges versus candidate weighted cognitive edges/semantic TimeSeries/Summary | Different approved/proposed stages; no approved extra edge/node types inferred; legacy architecture retirement is resolved in R2 |
| Intrinsic profile immutability versus central learned affect regulation | Can describe distinct levels; admissible sensitivity composition remains open under R3 |
| Phase A fresh runtime versus Memory portable restore and CLK-07 recovery | Deliberate phased/integration gap; Phase B remains blocked |
| Historical skeleton says acoustic algorithms unimplemented; experimental model/CV describe later implementations | Historical implementation reports; no architectural contradiction inferred from ordering alone |
| Snapshot v1 metadata versus v2 acoustic extension | Explicitly versioned implementation evolution, not competing approvals |
| Candidate capacity refusal versus accepted non-blocking ADR-002 | Explicit supersession, not unresolved conflict |
| Initial three-node Memory, one predecessor and candidate TTL formulas | Explicitly superseded by Memory Revision 2/3 |
| Bootstrap/Selective modes, Similarity edges, Action.Result, idle conscious exploration and separate outcome flow | Preserve Withdrawn/Rejected disposition; no reinstatement |
| Licensing ADR filename ADR-004 but front matter/title ADR-003; Thalamus filename 010 but title 008; sensory/context/experience filenames shifted | Identifier/traceability inconsistencies, not renumbered decisions |

<a id="s31"></a>
## 31. Open Questions and Deferred Decisions

The following register contains **103 unresolved question groups** and **8 deferred/blocked scope groups**. Each row is an editorial grouping, not a new approved decision ID or a count of every atomic unknown. Repeated questions across revisions/copies are combined. Q071/Q072’s obsolete legacy-contract questions are retired under FAR-EC-002 rather than retained as requirements. Resolved temporal principles and dynamic Local Bliss semantics are recorded in §29–§30; their remaining concrete implementation questions stay open below. Original question labels are preserved without renumbering.

| Review topic | Unresolved question or deferred scope | Source sections | Status |
|---|---|---|---|
| Q001 — Emotion | Which predefined emotion labels can coexist, and how do primitive affect and contextual state activate them? | C01 §5; [C01] | Open |
| Q002 — General baselines | How are numeric/categorical/event sensor categories and model families represented, registered, context-selected and updated from experience? | C01 §5; C02 Open Questions; C03 §7; [C01], [C02], [C03] | Open |
| Q003 — Baseline inference | What efficient projection/cache, update cadence and evidence/uncertainty contract avoids graph/LLM access on each event? | C01 §2.5/§5; C02 Open Questions; C03 §7; [C01], [C02], [C03] | Open |
| Q004 — Baseline quality | How are cold start, new types, sparse history, confidence/maturity and insufficient evidence represented across general/global models? | C01 §5; C02 Open Questions; C03 §7; C19c §16; [C01], [C02], [C03], [C19c] | Open |
| Q005 — Persistent anomalies | How are baseline drift, legitimate context shifts, persistent anomalies and normalization of harmful conditions distinguished? | C01 §5; C02 Open Questions; C03 §7; C05 §6; [C01], [C02], [C03], [C05] | Open |
| Q006 — Novelty/discomfort | What detects unfamiliar joint patterns or sub-pain discomfort beyond a numerical attention threshold, and when should attention investigate, monitor or ignore? | C01 §5; C02 Open Questions; C03 §7; [C01], [C02], [C03] | Open |
| Q007 — Signal priority | How do simultaneous local/global affect and salience combine for attention priority or deduplication without cancelling independent signals? | C01 §5; C03 §7; C23 §9; [C01], [C03], [C23] | Open |
| Q008 — Detector-specific threshold/dynamics details | Which Pain bound inclusion, first-reading, scaling and threshold-adaptation rules apply; which detector-specific favorable dynamics/patterns and intensity algorithms implement Local Bliss without a mandated universal utility formula? | C01 §§2–5; C23 P-02/P-03 as amended by FAR-EC-008; R8; [C01], [C23] | Open |
| Q009 — Affect profiles | What device/role profiles, calibration, physical-limit versus saturation relationship and external sensor replacement/reconfiguration are supported? | C23 §9; C26 follow-up 8; [C23], [C26] | Open |
| Q010 — Affect configuration | What format, validation, between-run changes and detector repository boundaries implement immutable Intrinsic Affect Profiles? | C26 LPB-01/LPB-02/follow-up 8; [C26] | Open |
| Q011 — Affect identities and provenance validation | How are detector identities stable across runs and multi-chunk evidence IDs validated for collection order, duplicates and cardinality, and retained in Memory without ID equality, extra triggering ID or new edges? | C23 §9; C26 LPB-07/follow-up 8 as amended by FAR-EC-001; [C23], [C26] | Open |
| Q012 — Affect segmentation | What segments ongoing exposure, aggregates intensity, handles cross-chunk context and determines repeated-object density/duplicate/revision semantics? | C23 §9; C26 LPB-05/LPB-08/follow-up 7; [C23], [C26] | Open |
| Q013 — Concrete signal temporal schema and Audio integration | Which concrete common/modality-specific schema implements approved detected_at, retained started_at/ended_at evidence and directly constituting chunk_ids; how is native Audio agent detection time exposed/assigned and what revision timestamp policy applies? | FAR-EC-001; C26 follow-up 1/3; CLK-11; R1; [C26], [A02], [A03] | Open |
| Q014 — Unsynchronized evidence representation | What concrete source-local interval and synchronization/uncertainty/provenance representation and validation preserve unmapped evidence without fabricated Agent Timeline boundaries, given approved affect eligibility with valid detection time and no unsynchronized SensorySnapshot recording? | FAR-EC-001; CLK-12/CLK-13; C26 follow-up 2; R1; [C24], [C26] | Open |
| Q015 — Affect operations | Is LPB-13 synchronous immutable batch output adopted; what processing/lifecycle/reset/failure/delayed-evidence contract, without assuming the full Audio API? | C26 LPB-13/follow-up 4; [C26] | Open |
| Q016 — Discontinuity | What metadata/notifying contract and physically justified reset/preservation/decay policies handle missing evidence without zero exposure? | C26 LPB-09/follow-up 6; [C26] | Open |
| Q017 — Emission retention bias | How do chunk size/emission density/local-global duplicate occurrences affect graph significance/TTL and conversion to affect Memory nodes? | C23 §8/§9; C26 follow-up 7; [C23], [C26] | Open |
| Q018 — Sensitivity scope | Which local/global/affective detectors are controllable; how do global-only baseline conditioning, central regulation and immutable intrinsic profiles coexist? | C15 §7; C17b §8; C22 §6; R3; [C15], [C17b], [C22] | Open |
| Q019 — Sensitivity protocol | What coefficient units/ranges/capabilities/ACK/errors, admissible detector bounds, policy/update/reset/restore and bottom-up/top-down arbitration apply? | C22 §6; [C22] | Open |
| Q020 — Recording modulation | Should escalation and recording use separate or shared sensitivities, and how is modulation-induced memory feedback bounded? | C22 §5/§6; [C22] | Open |
| Q021 — Perceptual mediation | What order connects GSD, Subconsciousness suppression/overwrite and Attention Gate; who owns each operation and how can intentional observation verify original evidence? | C15 §§3–7; R3/R9; [C15] | Open |
| Q022 — Autosuggestion bounds | Are global modulation effects temporary/persistent, how represented, which critical signals cannot be suppressed, and how are feedback loops/provenance/reset bounded? | C15 §5/§7; [C15] | Open |
| Q023 — Internal regulation | What fields, baseline-pain location, accumulation/decay/sensitivity/time constants/bounds/cadence and separate pleasure coefficient define regulatory state? | C17 §8; C17b §8; [C17], [C17b] | Open |
| Q024 — Regulation writers | How are autonomous subconscious and Attention Gate requested updates authorized/composed; what prevents double counting/republished-state feedback and unwanted last-write-wins? | C17b §5/§8; [C17b] | Open |
| Q025 — Regulation persistence | Is internal-state extension mandatory for the PoC, how persisted across restart/recorded, and how does it compose with attention modulation? | C17b §8; [C17b] | Open |
| Q026 — Thalamus envelope | What shared sensory event/status/subscription schemas preserve raw/sensor payload, identity, provenance, uncertainty and current availability? | TH-10–TH-12; C10 §10; C26 integration context; [C10], [C26] | Open |
| Q027 — Thalamus delivery | What bounded buffering/order/loss/backpressure/cancellation and health-report guarantees isolate live conscious subscriptions from the ordinary feed? | TH-10/TH-12; C10 §7; [C10] | Open |
| Q028 — Observation access | Which raw/processed formats are supported, and what current-status semantics, authorization and subscription duration/rate/resource limits apply? | TH-11/TH-12; C09 §7/§8; [C09] | Open |
| Q029 — Independent stream guarantees and late persistence | What precise per-stream guarantees support independent raw/Salience/Pain/Bliss delivery; what Memory write-ordering and late-persistence implications apply without global sorting, a barrier, new mandatory write ordering or retrospective graph repair? | FAR-EC-001; C26 follow-up 5/9 amended; A02 §16; [C26], [A02], [C19c] | Open |
| Q030 — Sensory representation | What learned integration representation/objectives, asynchronous updates, alignment/freshness/uncertainty, buffers and derived snapshot schemas apply? | C12 §8; C13 §10; [C12], [C13] | Open |
| Q031 — Context learning | How does Context Integration learn, reuse sensory mechanisms and persist/version representations while preserving observed/remembered/inferred provenance? | C13 §10; C12 §8; [C12], [C13] | Open |
| Q032 — Operational stream consumers | Who consumes baseline lifecycle and health events outside integration, and who retains technical learning history/raw training data without automatic graph persistence? | C12 §8; C14 §9; [C12], [C14] | Open |
| Q033 — Global state/baselines | What joint-state/temporal/context representation, sensory/context baseline separation and model ownership support global assessment? | C03 §7; C13 §10; R9; [C03], [C13] | Open |
| Q034 — Global salience evidence | What thresholds/calibration/evidence and validation detect cross-sensor mismatch without local alarms, including unknown cause? | C03 §7; C04 §5; [C03], [C04] | Open |
| Q035 — Review triggers | What constitutes emotional shock, full/partial review scope, periodic/adaptive interval and spontaneous-reflection trigger? | C05 §6; [C05] | Open |
| Q036 — Review decision | How are reflection/baseline work prioritized; what evidence warrants change; how are contradictory/forgotten-source implicit patterns corrected? | C04 §5; C05 §6; [C04], [C05] | Open |
| Q037 — Baseline consistency | Which version/publication/snapshot consistency and audit/provenance guarantees protect continuous detection during revision? | C05 §5/§6; C06 §6; [C05], [C06] | Open |
| Q038 — Global affect contract | What actual/contextual/predicted affect criteria, inputs, learnable representation, final detector decomposition and local/global identity/time/intensity objects apply? | C12 §8; C13 §10; C23 §9; R7; [C12], [C13], [C23] | Open |
| Q039 — Global affect feedback | When do predictions/associations create actual affect, how distinguish physical adverse state, and how prevent self-reinforcing recall/emotional-weight loops? | C13 §§4–5/§10; C23 §9; [C13], [C23] | Open |
| Q040 — Memory Stream | What new/change notifications, representation/order/delivery/backpressure, retrieval cadence/selection/access accounting and loop prevention apply? | C13 §3/§10; [C13] | Open |
| Q041 — Recognition inputs | Does Situation Recognition consume direct Thalamus, sensory integration, context integration or both; what situation representation and calibrated confidence apply? | C07 §6; C12 §8; C13 §10; [C07], [C12], [C13] | Open |
| Q042 — Response activation | What recognition activation/continuation thresholds, sharp-drop window and reevaluation cadence permit or interrupt an automatic response? | C07 §6; [C07] | Open |
| Q043 — Response recovery | What safe stop/irreversibility contract and competing-response inhibition/ranking select continue, local recovery, another response or conscious escalation? | C07 §§4–6; [C07] | Open |
| Q044 — Response learning | How are single/repeated experience, successful avoidance without damage, changed contexts and response weakening/replacement/retirement learned? | C07 §6; C16 §6; [C07], [C16] | Open |
| Q045 — LRM integration | How do local/global affect/recognition/context/Memory/outcomes reach LRM, and how are package boundaries, scheduler and action execution integrated? | C07 §6; C12 §8; C13 §10; C16 §6; [C07], [C12], [C13], [C16] | Open |
| Q046 — Escalation owner | How do direct global escalation, stateful Escalation Manager and Attention Gate share or supersede authority, and can affect/LRM/background work independently request attention? | C13 §10; C14 §7/§9; C22 §6; R4; [C13], [C14], [C22] | Open |
| Q047 — Escalation lifecycle | What identity/payload/urgency/ACK/coalescing/update/accept/close and active-workspace semantics govern new and repeated pain escalations? | C13 §10; C14 §7/§9; [C13], [C14] | Open |
| Q048 — Habituation timing | What adaptive pain habituation threshold and excess-dependent repeat frequency avoid both sample duplicates and suppressed legitimate attention while preserving safety? | C14 §7/§9; [C14] | Open |
| Q049 — Attention lifecycle | Who owns attention state, activation/mode selection/switching/deactivation/voluntary disengagement and distinction between perceptual closure and problem focus? | C13 §10; C15 §7; C21 §10; R6; [C13], [C15], [C21] | Open |
| Q050 — Cognitive representation | What hypotheses/trajectory timing/evidence/branching and simultaneous-event structures align observed and predicted sequences? | C21 §3.1/§10; [C21] | Open |
| Q051 — Contextual composition | What contextual compatibility/admissible associative joins/intersections, contradiction/cycle/inhibition and prediction-composition rules apply? | C16 §4/§7; C21 §10; [C16], [C21] | Open |
| Q052 — Confidence | What global/local confidence formulas/calibration, observations/context/composition support, update/rejection criteria and independent significance scoring apply? | C21 C-04/C-08/§10; [C21] | Open |
| Q053 — Hypothesis resources | What allocation/pruning/suspension/resumption and adaptive horizon/traversal-budget units/stopping rules govern dynamic hypothesis pools? | C21 C-05–C-08/§10; [C21] | Open |
| Q054 — Cognitive algorithms | What cognitive activation/exploration/learning, node/edge research parameters, update equations/decay/inhibition/cycle handling, and prediction-error attribution are selected without altering approved Memory topology? | C16 §§4,7; C21 C-18/§10; [C16], [C21] | Open |
| Q055 — Model roster | Which specialized models/interfaces/initial states/training signals/update schedules and interaction rules implement approved modular cognitive learning? | C21 C-19/§10; [C21] | Open |
| Q056 — Workspace scheduling | How are single active thought and concurrent workspaces reconciled; what resource limits, grants and interruption/checkpoint semantics apply? | C13 §8/§10; C15 §7; C21 C-22/§10; R6; [C13], [C15], [C21] | Open |
| Q057 — Workspace routing | What semantic relevance, selective multicast/resume/new-task and exchange/merge criteria/state reconciliation apply? | C21 C-24/C-25/C-29/§10; [C21] | Open |
| Q058 — Workspace retention | What significance formula, initial/reinforcement TTL, expiration boundary/cleanup, merge inheritance and optional compute priority apply? | C21 C-26–C-29/§10; [C21] | Open |
| Q059 — Cognitive restore | What learned/workspace serialization/versioning/copy limits/lifetime and missing expired-reference handling permit transfer and coordinated snapshots? | C21 C-20/C-21/§10; [C21] | Open |
| Q060 — Planning approval | Is C-11 bidirectional exploration approved, and how do novel/composite desired outcomes match historical sensory states/affective constraints without causal assumptions? | C21 C-11/C-12/C-13/§10; [C21] | Open |
| Q061 — Novel actions | How are new feasible commands generated/validated and capability descriptions/discovery supplied; what desired-outcome generation algorithms apply? | C21 C-10/C-13/§10; C18 §6; [C18], [C21] | Open |
| Q062 — Motivational learning | What affect intensity/duration/confidence/distance aggregation, adaptive trade-offs/temporal discounting and initial values guide Pain/Bliss decisions without an approved scalar reward? | C21 C-15/C-16/§10; [C21] | Open |
| Q063 — Plan commitment | What grounds/thresholds/learning replan versus abandon goals, arbitrate workspace intentions and preserve commitment? | C21 C-17/C-30/§10; [C21] | Open |
| Q064 — Dispatch contract | What authorized fragment/batch criteria, checkpoints/freshness/availability/interruption/cancellation and physical feasibility contracts link Consciousness and Cerebellum? | C21 C-31/§10; C09 §5; [C09], [C21] | Open |
| Q065 — Outcome interpretation | How are delayed/missing/cross-sensor consequences attributed and binary/continuous goal achievement evaluated within ordinary perception; how correlate Action without changing predecessor rules? | C21 C-32/§10; C19c §2.1/§16; [C19c], [C21] | Open |
| Q066 — Bootstrap exploration | How select safe permitted actions, complete/bootstrap again on new device, arbitrate LRM/conscious/exploration requests and handle device ownership/feedback/failure? | C18 §6; [C18] | Open |
| Q067 — Experience Manager | Is Experience Manager approved, where logically owned/packaged, and do conscious writes/Action recording use it or another path? | C14 §9; C18 §5; C22 §6; R5; [C14], [C18], [C22] | Open |
| Q068 — Experience eligibility | What forms/assembles/disposes unsaved events, chooses subconscious chunks/episodes and correlation/granularity, maps conscious thoughts/conclusions to primitives, and avoids persisting routine training telemetry? | C14 §§3–6/§9; C19c §16; [C14], [C19c] | Open |
| Q069 — Experience correlation | What episode identity/idempotency/retry/partial-write consistency and uncertain action/affect associations support incremental recording? | C14 §6/§9; C19c §16; [C14], [C19c] | Open |
| Q070 — Acquisition maturity | When is a new sensor baseline mature and which chunks accompany affect; do action-induced changes ever create additional approved triggers? | C19c §3/§16; [C19c] | Open |
| Q073 — Identity continuity | How preserve experiential continuity when memories are missing/revised/forgotten, validate stable versus contradictory self-representation, place former Ego transient duties and balance retrieval reuse/freshness? | CADR2 Open questions; [CADR2] | Open |
| Q074 — Memory payload/schema | What exact serialization, device IDs, payload encodings/schema compatibility, timestamp precision/range and full validation/error model apply, including Pain/Bliss detection-point occurrence with original evidence interval and provenance retained in payload? | C19c §2.2/§16; FAR-EC-001; [C19c] | Open |
| Q075 — Memory physical topology | Which canonical edge keys/constraints and affected-node discovery/BFS/incremental algorithms implement unit-cost shortest paths and atomic live weight recalculation? | C19c §4.3/§5/§16; [C19c] | Open |
| Q076 — Memory parameters | Are proposed 3600/600/3600-second TTL and 5-second gap defaults approved; what remaining config ranges and explicit no-independent-weight-decay decision apply? | C19c §5.2/§15/§16; [C19c] | Open |
| Q077 — Memory search | What time-bound/tie/metadata ordering, affective search, unsupported-strategy errors, registration and modality-specific similarity/index schemas/algorithms apply? | C19c §§10.1–10.3/§16; [C19c] | Open |
| Q078 — Memory synchronization | Which locks/snapshot isolation/linearization, retrieve-expiry race handling, stale heap protection, GC cadence, index task/retry/generation and physical cleanup policy apply? | C19c §§11–13/§16; [C19c] | Open |
| Q079 — Memory snapshots | What serialization/versioning/consistent export mechanism/coordinated clock restore validate replacement atomically without reinforcement? | C19c §14/§16; [C19c] | Open |
| Q080 — Memory load validation | What storage/latency/retention budgets and experiments address high branching, cumulative reinforcement, every-command/audio-video volume, fragmentation and predictive cognition without implicit caps? | C19 §9; C19c §17; [C19], [C19c] | Open |
| Q081 — Scheduler authority | What signals/confidence classify threats; who requests/authorizes/arbitrates global reprioritization and restoration after stabilization? | C06 §6; [C06] | Open |
| Q082 — Scheduler guarantees | What CPU/GPU/memory/energy/latency budget units, min detection/escalation service, preemption/checkpoint/resume and overload/fairness/starvation tests apply? | C06 §6; C22 §6; [C06], [C22] | Open |
| Q083 — Emotion scheduling | How do shock/pain/emotional intensity alter priority without runaway allocation or placing consolidation before protection; what remains local in a portable subconscious package? | C06 §6; [C06] | Open |
| Q084 — Core API compatibility | What current public lifecycle/dependency graph and initialization/cleanup transition synchronization support approved Phase A? | C25 Open and deferred register; [C25] | Open |
| Q085 — Core configuration/health | What exact typed config, health/availability diagnostics and critical dependency/fatal-cleanup classification apply? | C25 CORE-03/CORE-04/CORE-07/Open and deferred register; [C25] | Open |
| Q086 — Core shutdown | What graceful timeout/forced cancellation/emergency failure and active-cognitive-state persistence policies apply? | C25 CORE-02/Open and deferred register; [C25] | Open |
| Q087 — Clock platform source | Which supported-OS suspend-excluding production source and empirical validation prove sleep/hibernation exclusion? | CLK-10; C24 §9; [C24] | Open |
| Q088 — Clock API validation | What timestamp range/serialization, snapshot schema value/errors/validation and restore identity/older-snapshot policy apply beyond consistent recovery? | C24 §9; [C24] | Open |
| Q089 — Capture mapping | What hardware/ADC/sample-position mapping/uncertainty bounds, explicit unsynchronized evidence representation and uncertainty propagation apply while preserving actual SensorySnapshot capture intervals and independently valid affect detection points, without changing approved graph predicates? | CLK-11–CLK-13 amended by FAR-EC-001; C24 §9; C26 follow-up 2; [C24], [C26] | Open |
| Q090 — Recovery checkpoints | What durable frequency/atomic publication, mutually consistent component state and partial recovery policy extend Clock snapshots into Phase B agent restore? | CLK-07; C25 Phase B; [C25] | Open |
| Q091 — Cross-agent time | How do timeline cloning/cross-agent imports preserve identity without directly comparing unrelated times? | CLK-04; C24 §9; [C24] | Open |
| Q092 — Audio concrete contracts | What remaining shared versus package-specific types/errors/event fields, geometry units/transformations, source-epoch/watermark signatures and channel-membership schema are approved beyond reported §19? | A02 §§2–5,7–8,10,14–18; [A02] | Open |
| Q093 — Audio alignment | What accuracy/drift/update schemas, feature-specific disable/recovery/confirmation defaults, partial-window duration rules and common reference anchoring/explicit advancement finalize dependent windows? | A02 §§10–11,18.6; [A02] | Open |
| Q094 — Audio scoring/calibration | What availability/confidence/component normalization/composite/threshold and discontinuity scoring, multi-scale, novelty and cross-channel/geometry algorithms complete broader requirements? | A01 §§3–7; A02 §17; A03 §§7–9; [A01], [A02], [A03] | Open |
| Q095 — Audio candidate policy | What matching/creation/stability/readiness/archival/reproposal evidence/collision and resource policy avoids premature durable IDs while preserving blocks and non-blocking capacity? | A02 §12; AADR2 Out of scope; AM; [A02], [AADR2], [AM] | Open |
| Q096 — Audio operations/budgets | What numerical reordering/comparison/horizon/aggregation/worsening/diagnostic capacity and memory/latency budgets are validated; what conflict-tail salvage and caller-driven progress policy is approved? | A02 §§15–19; AADR1 Consequences; A03 §10; [A02], [A03], [AADR1] | Open |
| Q097 — Audio compatibility | What feature units/revisions/sample-rate/band/geometry/snapshot migration compatibility and persistence frequency apply beyond reported experimental choices? | A01 §8; A02 §12/§17; A03 §8; [A01], [A02], [A03] | Open |
| Q098 — Audio validation | What labelled controlled live gain/AGC trials, acceptance thresholds, broader room/noise/tempo mixtures, long-run RSS/CPU/latency and platform/Python tests establish measured behavior? | A01 §9; A03 §11; AADR1; AM; [A01], [A03], [AADR1], [AM] | Open |
| Q099 — Transport selection | Does Central Nerve remain universal, control-only or replaced; which direct/pub-sub/shared-buffer/RPC adapters and versioned FAR.contracts ports implement local/remote semantics? | C15 §6/§7; C16 §7; C18 §6; C22 §6; [C15], [C16], [C18], [C22] | Open |
| Q100 — Distributed reliability | What message identity/serialization, per-stream guarantees, delivery/backpressure/deadline/cancel/reconnect and offline escalation retention/stale reconciliation avoid a Thalamus history store, without requiring global chronological sensory delivery? | DEP-09/DEP-10; C09 §§5–6; FAR-EC-001; [C09] | Open |
| Q101 — Deployment placement | Which hardware/provider and latency/resource targets, global arbitration/consolidation location and offline learned-state persistence/central Memory sync are selected? | DEP-11/DEP-12/DEP-14;  | Open |
| Q102 — Remote authorization | What authenticated/encrypted device transport, observation/actuation rights, command freshness/replay/credentials and data retention/privacy policy protect proposed remote deployment? | DEP-13; C09 §8; [C09] | Open |
| Q103 — Robot safety | What independent actuator limits/emergency stop/fail-safe, bounded preauthorization/uncertain-action inhibition and real-hardware tests meet DEP-06? | C09 §§2–6/§9; [C09] | Open |
| Q104 — Licensing | What final Memory license/release boundary and future package/dataset/model-weight decisions, contribution/confidentiality terms or IP review are explicitly approved before release? | CADR4 §§4–6/§10; [CADR4] | Open |
| Q105 — Cognitive evaluation | What controlled environments/correctness/behavioral measures validate experience-grounded interpretation, predictive composition, learning, bias/regulation and affect without subjective-experience claims? | CADR2 Research hypothesis; C01 §7; C16 §8; C21 §10; [C01], [C16], [C21], [CADR2] | Open |
| Q106 — Phase B | Coordinated agent state restoration is blocked pending design; isolated candidate restore remains Proposed. | C25 Purpose/Open and deferred register; [C25] | Blocked |
| Q107 — Phase A exclusions | Automatic recording/Experience Manager, local Pain/Bliss implementations, cognitive integration/self-perception, audio capture mapping and runtime restart/dynamic plugins are deferred. | C25 CORE-11/Open and deferred register; [C25] | Deferred |
| Q108 — Distributed Clock | Cross-process/machine synchronization, remote proxies and network partitions are deferred from process-local implementation. | CLK-14; C24 §9; [C24] | Deferred |
| Q109 — Memory persistence backends | Persistent/distributed adapters, partial import, graph merging and surgical editing are deferred; full portable export/restore remains approved. | C19c §§11,14,16; [C19c] | Deferred |
| Q110 — Audio future features | Semantic sound understanding, automatic window/weight learning and parallel rhythm tracks are excluded from current v1 scope, not implied by broad novelty objectives. | A01 §10; A03 §§1,6; [A01], [A03] | Deferred |
| Q111 — Shared local extraction | Cross-detector shared feature-computation optimization is deferred; reuse of software libraries remains permitted. | LPB-12;  | Deferred |
| Q112 — Release/operations | Private registry/hosted CI and unspecified robotics/cloud deployment are deferred; no provider/platform is selected. | C25 Open register; C09 §11; [C09], [C25] | Deferred |
| Q113 — Historical data handling | Historical data migration, preservation and deletion are outside FAR-EC-002 approval; any future data-handling decision requires separate authority. | FAR-EC-002; R2 | Deferred |

<a id="s32"></a>
## 32. Source Traceability Matrix and Validation

### 32.1 Inventory and precedence audit

- Expected: 25 design documents. Found: **33** design files (29 Core, 3 Audio, 1 Memory), plus **6** ADRs and **3** supporting Markdown files: **42** Markdown sources. All 42 were reviewed; all **8** non-Markdown diagrams/canvases were inspected. No expected source was assumed absent solely from the mismatch.
- Duplicate evidence: C19c/M3 are byte-identical; C11/A01 are text-identical after newline normalization. Both copies have rows, while repeated decisions are counted once. Therefore 42 files contain 40 distinct Markdown texts under newline normalization.
- Discovery includes pre-existing untracked C25 and C26. They were not ignored or added to Git. No AGENTS.md guidance was discovered in the workspace/source tree or applicable ancestor paths.
- Source precedence uses explicit acceptance, partial supersession, revision summaries and proposal labels, never file order/mtime. C05's approved-looking filename does not override its Draft body. Original core licensing ID is ADR-003 despite ADR-004 filename; audio ADR-001/ADR-002 are separate namespaces from Core ADRs.
- External links in originals include absent ROADMAP/MEM/COG tracking, source code, inspection reports/commit identifiers, and benchmark reports. Their source-reported contents are preserved with attribution; their external facts are not independently validated. Sibling implementation documentation was not used to approve or resolve architecture.


Repository-relative paths below link to unchanged originals. Original section references are taken from source headings outside code fences, including headings without original numeric labels. Original IDs/title mismatches are preserved. Coverage means the source was read and its substantive architecture, limitations and status were mapped; it does not mean every item is approved, implemented, conflict-free or empirically verified. Identical sources still have separate matrix rows. Documentation-only references to absent external reports/code are not treated as verified evidence. The 42-source inventory records the unchanged historical corpus, not the complete authority set for Revision 2: the owner’s update request supplies new authority in §2 and FAR-EC-001/002/008 (§29–§30). Incompatible historical clauses are superseded or retired as marked; source files are not represented as revised. The [architecture update report](FAR-architecture-update-report-rev1.md) records the approval artifact fingerprint, baseline/final specification fingerprints, scoped propagation and validation.

| Source Document | Revision | Original Sections | Consolidated Sections | Coverage Status | Notes |
|---|---|---|---|---|---|
| [README.md](README.md) | Not stated | License | [§2](#s02), [§3](#s03); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Repository scope and proprietary policy; not implementation proof |
| [FAR.core/docs/design/DESIGN-001-emotion-pain-sensitivity.md](FAR.core/docs/design/DESIGN-001-emotion-pain-sensitivity.md) | Not stated | 1. Core Concept; 2. Design Principles; 3. Minimal Formalization — PROPOSAL, Not an Approved Algorithm; 4. Conceptual Processing Flow; 5. Open Design Questions; 6. Scope and Non-Goals; 7. Future Validation Criteria | [§4](#s04), [§5](#s05), [§9](#s09), [§15](#s15), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-002-salience_detector_design.md](FAR.core/docs/design/DESIGN-002-salience_detector_design.md) | Not stated | Purpose; Agreed Architectural Direction; Responsibility Boundaries; Proposed Data Flow; Relationship to Pain and Pleasure; Next Design Step: Interface Contract; Open Questions; Scope Guardrails | [§4](#s04), [§7](#s07), [§9](#s09); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-003-salience_detector_architecture.md](FAR.core/docs/design/DESIGN-003-salience_detector_architecture.md) | Not stated | 1. Purpose; 2. Agreed Architectural Decisions; 3. Conceptual Architecture; 4. Component Responsibilities; 5. Relationship to Primitive Valence; 6. Illustrative Scenario; 7. Open Design Questions (Not Yet Approved); 8. Scope Guardrails; 9. Suggested Next Design Decision | [§4](#s04), [§6](#s06), [§9](#s09), [§11](#s11), [§12](#s12), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-004-implicit_memory_forgetting_design.md](FAR.core/docs/design/DESIGN-004-implicit_memory_forgetting_design.md) | Not stated | 1. Purpose; 2. Confirmed design decisions; 3. Distinct mechanisms; 4. Illustrative scenario; 5. Open design questions; 6. Architecture boundaries; 7. Related design | [§11](#s11), [§14](#s14), [§15](#s15); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Historical unverified TTL reconstruction retained; no explicit C04-specific supersession established |
| [FAR.core/docs/design/DESIGN-005-global_baseline_revision_design-approved.md](FAR.core/docs/design/DESIGN-005-global_baseline_revision_design-approved.md) | Not stated | 1. Purpose; 2. Agreed Architectural Decisions; 3. Conceptual Architecture — Parallel Background Processes; 4. Existing Memory Principles Relevant to This Design; 5. Proposed Engineering Safeguards --- NOT YET APPROVED; 6. Open Design Questions; 7. Core Principle | [§11](#s11), [§12](#s12), [§16](#s16), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Filename says approved; body says Draft with agreed decisions and open questions |
| [FAR.core/docs/design/DESIGN-006-hybrid_cognitive_scheduler_design.md](FAR.core/docs/design/DESIGN-006-hybrid_cognitive_scheduler_design.md) | Not stated | 1. Purpose; 2. Approved Architectural Decisions; 3. Conceptual Architecture; 4. Example Scenarios; 5. Proposed Implementation Considerations — NOT APPROVED; 6. Open Questions; 7. Core Principle | [§12](#s12), [§16](#s16), [§24](#s24), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-007-learned-response-situation-recognition.md](FAR.core/docs/design/DESIGN-007-learned-response-situation-recognition.md) | Not stated | 1. Purpose; 2. Agreed Decisions; 3. Conceptual Data Flow; 4. Candidate Recovery Outcomes — NOT YET APPROVED; 5. Proposed Engineering Considerations — NOT YET APPROVED; 6. Open Questions; 7. Core Principle | [§11](#s11), [§16](#s16), [§18](#s18); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-008-next steps.md](FAR.core/docs/design/DESIGN-008-next%20steps.md) | Not stated | 1. Current state (from read-only Codex audit); 2. Agreed direction; 3. First task when returning; 4. Proposed implementation sequence (not yet approved); 5. Explicitly out of scope for this milestone; 6. Suggested next conversation opener | [§3](#s03), [§8](#s08), [§9](#s09), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Planning handoff; historical implementation audit, not verified runtime |
| [FAR.core/docs/design/DESIGN-009-edge-cloud-physical-deployment.md](FAR.core/docs/design/DESIGN-009-edge-cloud-physical-deployment.md) | Not stated | 1. Purpose; 2. Proposed Physical Topology; 3. Placement Responsibilities; 4. Two Execution Paths; 5. Deployment-Independent Logical Interfaces; 6. Cloud Disconnection and Degraded Operation; 7. Latency and Resource Model; 8. Security and Data Locality; 9. Migration Strategy; 10. Decision Register; 11. Non-goals; 12. Summary | [§18](#s18), [§25](#s25), [§26](#s26), [§27](#s27); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Source status and unresolved items preserved |
| [FAR.core/docs/design/DESIGN-010-thalamus-sensory-routing-and-live-observation.md](FAR.core/docs/design/DESIGN-010-thalamus-sensory-routing-and-live-observation.md) | Not stated | 1. Purpose; 2. Approved Architecture; 3. Responsibility Boundaries; 4. Two Thalamus Interfaces; 5. No Observation History in Thalamus; 6. Example Interaction; 7. Isolation and Failure Principles; 8. Decisions; 9. Non-goals; 10. Next Design Work | [§6](#s06), [§7](#s07), [§8](#s08), [§10](#s10), [§20](#s20), [§25](#s25), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Filename DESIGN-010; body title DESIGN-008; original TH IDs preserved |
| [FAR.core/docs/design/DESIGN-011-FAR_local_audio_salience_detector_v1_design.md](FAR.core/docs/design/DESIGN-011-FAR_local_audio_salience_detector_v1_design.md) | Not stated | 1. Purpose and Scope; 2. Package Boundary — Approved; 3. Streaming Input and Temporal Analysis — Approved; 4. Baseline Learning — Approved; 5. Salience Scoring — Approved; 6. Stream Discontinuity — Approved; 7. Output Contract — Approved at Field Level; 8. Persistence — Approved; 9. Validation Strategy — Approved; 10. Implementation Strategy and Non-Goals; 11. Decision Summary | [§9](#s09), [§20](#s20), [§23](#s23), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Text-identical to A01 after newline normalization |
| [FAR.core/docs/design/DESIGN-012-sensory-integration-and-global-assessment.md](FAR.core/docs/design/DESIGN-012-sensory-integration-and-global-assessment.md) | Not stated | 1. Principles; 2. Sensor sources and Thalamus; 3. Hybrid sensory feed; 4. Adaptive Sensory Integration; 5. Global assessment; 6. Separation of learning responsibilities; 7. Logical architecture; 8. Open implementation decisions; 9. Implementation status | [§6](#s06), [§8](#s08), [§11](#s11), [§12](#s12), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Filename DESIGN-012; body title DESIGN-010 |
| [FAR.core/docs/design/DESIGN-013-context-integration-memory-streams-and-conscious-attention.md](FAR.core/docs/design/DESIGN-013-context-integration-memory-streams-and-conscious-attention.md) | Not stated | 1. Purpose; 2. Independent integration components; 3. Memory Stream; 4. Global assessment; 5. Emotional significance and forgetting; 6. Conscious Attention; 7. Attention and consciousness lifecycle; 8. Conscious reasoning and scheduling; 9. Logical architecture; 10. Open decisions affecting implementation; 11. Implementation status | [§5](#s05), [§6](#s06), [§11](#s11), [§12](#s12), [§13](#s13), [§16](#s16), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Filename DESIGN-013; body title DESIGN-011 |
| [FAR.core/docs/design/DESIGN-014-experience-management-and-memory-persistence.md](FAR.core/docs/design/DESIGN-014-experience-management-and-memory-persistence.md) | Not stated | 1. Purpose; 2. Decision register; 3. Technical data versus experience; 4. Experience Manager (PROPOSED); 5. Experience Weight and TTL; 6. Incremental graph persistence; 7. Escalation decisions carried forward; 8. Current logical architecture; 9. Open implementation decisions; 10. Implementation status | [§7](#s07), [§12](#s12), [§15](#s15), [§20](#s20); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Filename DESIGN-014; body title DESIGN-012 |
| [FAR.core/docs/design/DESIGN-015-attention_consciousness_design.md](FAR.core/docs/design/DESIGN-015-attention_consciousness_design.md) | Not stated | 1. Design decisions; 2. Consciousness execution model; 3. Attention Gate and perceptual architecture; 4. Autosuggestion (self-suggestion); 5. Global baseline modulation — implementation considerations; 6. Transport and resource constraints; 7. Open design questions; 8. Acceptance criteria for the PoC (proposed) | [§9](#s09), [§12](#s12), [§13](#s13), [§20](#s20), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Working / partially agreed; topology and modulation proposals |
| [FAR.core/docs/design/DESIGN-016-memory_retrieval_graph_cognition_design.md](FAR.core/docs/design/DESIGN-016-memory_retrieval_graph_cognition_design.md) | Not stated | 1. Design direction and decision status; 2. Experience-grounded perception; 3. Memory Access Layer; 4. Memory graph as computational substrate; 5. Central memory updates and consolidation — open; 6. LRM and output devices — open; 7. Next research questions; 8. Proposed PoC validation (not agreed acceptance criteria) | [§3](#s03), [§5](#s05), [§13](#s13), [§14](#s14), [§15](#s15), [§17](#s17), [§18](#s18); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Working design / research hypotheses |
| [FAR.core/docs/design/DESIGN-017-internal_state_pain_modulation_design.md](FAR.core/docs/design/DESIGN-017-internal_state_pain_modulation_design.md) | Not stated | 1. Context and existing architecture; 2. Proposed extension: internal regulatory state; 3. Logical architecture; 4. Baseline Pain Model modulation; 5. State lifecycle and feedback; 6. Example: scream and withdrawal; 7. PoC validation proposals; 8. Open decisions; 9. Decision record | [§9](#s09), [§12](#s12), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Working regulatory-state hypothesis; compare ownership update C17b |
| [FAR.core/docs/design/DESIGN-018-cerebellum_bootstrap_exploration_design.md](FAR.core/docs/design/DESIGN-018-cerebellum_bootstrap_exploration_design.md) | Not stated | 1. Agreed architecture; 2. Responsibility boundaries; 3. Action and experience loop; 4. Bootstrap Exploration; 5. Memory updates; 6. Open design questions; 7. Proposed PoC acceptance criteria | [§7](#s07), [§15](#s15), [§17](#s17), [§18](#s18); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Working design; agreed decisions and proposed validation distinguished |
| [FAR.core/docs/design/DESIGN-017-1-internal_state_pain_modulation_design.md](FAR.core/docs/design/DESIGN-017-1-internal_state_pain_modulation_design.md) | Not stated | 1. Context and existing architecture; 2. Proposed extension: internal regulatory state; 3. Logical architecture; 4. Baseline Pain Model modulation; 5. State lifecycle and feedback; 6. Example: scream and withdrawal; 7. PoC validation proposals; 8. Open decisions; 9. Decision record | [§9](#s09), [§12](#s12), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Explicit internal-state ownership update; common content reviewed against C17 |
| [FAR.core/docs/design/DESIGN-019-FAR-memory-design.md](FAR.core/docs/design/DESIGN-019-FAR-memory-design.md) | Not stated | 1. Purpose; 2. Primitive nodes — Approved; 3. Experience acquisition — Approved; 4. Graph topology — Approved; 5. Retention and forgetting — Approved; 6. Candidate TTL mathematics — Proposed; 7. Component responsibilities; 8. Read interface — Proposed; 9. Open questions and validation targets; 10. Decision summary | [§14](#s14), [§15](#s15); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Initial Memory design; three-node architecture and candidate TTL superseded by Revision 2; historical §6 variable meanings, time units and shortest-path scope retained in §14.9 |
| [FAR.core/docs/design/DESIGN-019-1-FAR-memory-design.md](FAR.core/docs/design/DESIGN-019-1-FAR-memory-design.md) | 2 | 1. Purpose; 2. Primitive nodes — Approved; 3. Experience acquisition — Approved; 4. Graph topology — Approved; 5. Persistent node weight — Approved; 6. Retention and forgetting — Approved; 7. Shared Agent Clock — Approved; 8. Component responsibilities; 9. Write API and atomicity; 10. Read API — Proposed; 11. Implementation backlog / open decisions; 12. Suggested validation targets — not yet approved test specification; 13. Revision summary | [§14](#s14), [§19](#s19), [§23](#s23), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Explicit revision summary; batch algorithm and read API still Proposed here; §6.1 deadline representation retains its Proposed qualification |
| [FAR.core/docs/design/DESIGN-019-2-FAR-memory-design.md](FAR.core/docs/design/DESIGN-019-2-FAR-memory-design.md) | 3 | 1. Purpose; 2. Primitive nodes — Approved; 3. Experience acquisition — Approved; 4. Graph topology — Approved; 5. Persistent node weight — Approved; 6. Retention and forgetting — Approved; 7. Shared Agent Clock — Approved; 8. Component responsibilities; 9. Write API and atomicity; 10. Read API — Approved; 11. Storage architecture — Approved; 12. Transactions and concurrency — Approved; 13. Expiration and garbage collection — Approved; 14. Portable Memory Snapshot — Approved; 15. Configuration — Approved externalization and lifecycle; 16. Remaining decisions and implementation scope; 17. Suggested validation targets — not an approved test specification; 18. Revision history | [§5](#s05), [§14](#s14), [§15](#s15), [§19](#s19), [§22](#s22), [§23](#s23), [§24](#s24), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Canonical consolidated Memory revision; byte-identical M3; §6.1 deadline representation remains Proposed; background GC invokes Memory Core (§13) |
| [FAR.core/docs/design/DESIGN-020-FAR-consciousness-design.md](FAR.core/docs/design/DESIGN-020-FAR-consciousness-design.md) | 1 | 1. Purpose and scope; 2. Component boundaries; 3. Predictive cognition; 4. Planning and desired outcomes; 5. Motivation and decision behavior; 6. Cognitive learning; 7. Persistence and working state; 8. Memory integration constraints; 9. Open design register; 10. Decision index | [§13](#s13), [§17](#s17), [§23](#s23); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | 19 Approved C decisions and C-11 Proposed; workspace selection pending |
| [FAR.core/docs/design/DESIGN-021-FAR-consciousness-design-rev2.md](FAR.core/docs/design/DESIGN-021-FAR-consciousness-design-rev2.md) | 2 | 1. Purpose and scope; 2. Component boundaries; 3. Predictive cognition; 4. Planning and desired outcomes; 5. Motivation and decision behavior; 6. Cognitive learning; 7. Persistence and working state; 8. Action arbitration and execution; 9. Memory integration constraints; 10. Open design register; 11. Decision index | [§13](#s13), [§17](#s17), [§18](#s18), [§23](#s23), [§24](#s24), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | 31 Approved C decisions; C-11 Proposed; idle exploration Rejected; outcome flow Withdrawn |
| [FAR.core/docs/design/DESIGN-22-FAR-attention-and-component-architecture.md](FAR.core/docs/design/DESIGN-22-FAR-attention-and-component-architecture.md) | 1 | 1. Scope; 2. Repository and package organization — Approved; 3. Component responsibilities; 4. Attention-driven sensitivity modulation — Approved; 5. Interaction with experience recording — Open; 6. Open design register; 7. Decision register | [§7](#s07), [§12](#s12), [§15](#s15), [§16](#s16), [§20](#s20), [§22](#s22); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Complements Memory/Consciousness; Experience Manager Proposed/provisional |
| [FAR.core/docs/design/DESIGN-23-FAR-pain-bliss-design.md](FAR.core/docs/design/DESIGN-23-FAR-pain-bliss-design.md) | 1 | 1. Purpose; 2. Decision register; 3. Fundamental affective model; 4. Local detection architecture; 5. Affective object contract; 6. Emission and temporal semantics; 7. Global affect; 8. Integration with existing FAR architecture; 9. Open design register; 10. Scope and stopping point | [§5](#s05), [§9](#s09), [§12](#s12), [§15](#s15), [§19](#s19); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | P-01–P-12 identities retained; affected temporal/provenance and Local Bliss clauses amended by FAR-EC-001/008; local operation API/global decomposition not approved |
| [FAR.core/docs/design/DESIGN-24-FAR-clock-design.md](FAR.core/docs/design/DESIGN-24-FAR-clock-design.md) | 1 | 1. Purpose; 2. Ownership and representation; 3. Lifecycle and persistence; 4. Runtime implementation requirements; 5. Sensor time boundary; 6. Deployment; 7. Public API; 8. Scope exclusions; 9. Open design register; 10. Verification guidance (implementation acceptance, not new architecture decisions) | [§7](#s07), [§19](#s19), [§21](#s21), [§23](#s23), [§24](#s24), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | CLK-01–CLK-15 identities/lifecycle/API retained; affected CLK-11/12/13 clauses amended by FAR-EC-001; concrete integration/migration open |
| [FAR.core/docs/design/DESIGN-25-FAR-core-runtime-design.md](FAR.core/docs/design/DESIGN-25-FAR-core-runtime-design.md) | 1 | Purpose and boundaries; CORE-01 — Agent Runtime Initialization (Approved); CORE-02 — Graceful Shutdown (Approved); CORE-03 — Component Failure Handling (Approved); CORE-04 — Component Composition and Configuration (Approved); CORE-05 — Sensor-specific Detector Composition (Approved); CORE-06 — Communication and Routing Ownership (Approved); CORE-07 — Runtime Lifecycle State (Approved); CORE-08 — Runtime Restart Semantics (Approved); CORE-09 — Component Dependency Management (Approved); CORE-10 — Runtime Observability (Approved); CORE-11 — Initial Integration Scope (Approved); Open and deferred register; Acceptance guidance | [§7](#s07), [§8](#s08), [§19](#s19), [§21](#s21), [§22](#s22), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Pre-existing untracked file; Phase A CORE-01–CORE-11 Approved; Phase B blocked |
| [FAR.core/docs/design/DESIGN-26-FAR-local-pain-bliss-design-rev1.md](FAR.core/docs/design/DESIGN-26-FAR-local-pain-bliss-design-rev1.md) | 1 | Scope and status; Decision register; LPB-01 — Shared contracts and specialized detectors; LPB-02 — Intrinsic affect profiles; LPB-03 — Internal state; LPB-04 — Intensity; LPB-05 — Positive emission; LPB-06 — Temporal boundaries (historical decision); LPB-07 — Identity and provenance; LPB-08 — Intensity aggregation; LPB-09 — Temporal discontinuities; LPB-10 — Explicit temporal reference (historical decision); LPB-11 — Independent detection; LPB-12 — Raw data only; LPB-13 — Output contract (Proposed); LPB-14 — Detection time semantics; Integration context; Open questions and required follow-up; Document limitations | [§8](#s08), [§9](#s09), [§15](#s15), [§19](#s19), [§20](#s20), [§28](#s28); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Pre-existing untracked file; FAR-EC-001 supersedes affected temporal/provenance clauses; FAR-EC-008 governs dynamic Local Bliss; concrete contracts open; LPB-13 Proposed |
| [FAR.memory-core/docs/design/FAR-memory-design.md](FAR.memory-core/docs/design/FAR-memory-design.md) | 3 | 1. Purpose; 2. Primitive nodes — Approved; 3. Experience acquisition — Approved; 4. Graph topology — Approved; 5. Persistent node weight — Approved; 6. Retention and forgetting — Approved; 7. Shared Agent Clock — Approved; 8. Component responsibilities; 9. Write API and atomicity; 10. Read API — Approved; 11. Storage architecture — Approved; 12. Transactions and concurrency — Approved; 13. Expiration and garbage collection — Approved; 14. Portable Memory Snapshot — Approved; 15. Configuration — Approved externalization and lifecycle; 16. Remaining decisions and implementation scope; 17. Suggested validation targets — not an approved test specification; 18. Revision history | [§14](#s14), [§22](#s22), [§23](#s23), [§24](#s24); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Byte-identical C19c; separate source path covered, no duplicate decisions; same Proposed deadline representation and Memory Core GC boundary |
| [FAR.core/docs/adr/ADR-001-memory-extraction.md](FAR.core/docs/adr/ADR-001-memory-extraction.md) | Not stated | Status; Context; Decision; Alternatives considered; Consequences; Validation and acceptance criteria; Out of scope; Related roadmap items; Open follow-up decisions | [§2](#s02), [§14](#s14), [§22](#s22), [§25](#s25); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted compatible principles retained; transition superseded by action ADR-003; incompatible architecture/contracts retired by FAR-EC-002 |
| [FAR.core/docs/adr/ADR-002-ego-as-emergent-property-of-memory.md](FAR.core/docs/adr/ADR-002-ego-as-emergent-property-of-memory.md) | Not stated | Context; Decision; Architectural model; Alternatives considered; Consequences; Implementation plan; Acceptance criteria; Research hypothesis; Open questions; Scope and status | [§3](#s03), [§13](#s13), [§14](#s14); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted |
| [FAR.core/docs/adr/ADR-003-actions-in-centralized-memory.md](FAR.core/docs/adr/ADR-003-actions-in-centralized-memory.md) | Not stated | Status; Context; Decision; Implementation and limits; Consequences; Validation | [§2](#s02), [§14](#s14), [§15](#s15), [§18](#s18); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted compatible principles retained; incompatible mechanisms/contracts retired by FAR-EC-002 |
| [FAR.core/docs/adr/ADR-004-intellectual-property-and-licensing.md](FAR.core/docs/adr/ADR-004-intellectual-property-and-licensing.md) | Not stated | 1. Foundational Principle; 2. Context; 3. Decision; 4. Component Licensing Matrix; 5. Repository and Release Boundaries; 6. Alternatives Considered; 7. Consequences and Limitations; 8. Root README — Approved Policy Wording; 9. Implementation Checklist; 10. Open Decisions; 11. Status Note | [§2](#s02), [§22](#s22); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted; original internal ID ADR-003 collides with action ADR |
| [FAR.audio-salience-detector/docs/design/DESIGN-001-local-audio-salience.md](FAR.audio-salience-detector/docs/design/DESIGN-001-local-audio-salience.md) | Not stated | 1. Purpose and Scope; 2. Package Boundary — Approved; 3. Streaming Input and Temporal Analysis — Approved; 4. Baseline Learning — Approved; 5. Salience Scoring — Approved; 6. Stream Discontinuity — Approved; 7. Output Contract — Approved at Field Level; 8. Persistence — Approved; 9. Validation Strategy — Approved; 10. Implementation Strategy and Non-Goals; 11. Decision Summary | [§8](#s08), [§9](#s09), [§20](#s20), [§22](#s22), [§23](#s23), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Approved high-level requirements; text-identical C11 |
| [FAR.audio-salience-detector/docs/design/DESIGN-002-streaming-audio-api.md](FAR.audio-salience-detector/docs/design/DESIGN-002-streaming-audio-api.md) | Not stated | 1. Purpose and boundary; 2. APPROVED — Multichannel input; 3. APPROVED — Channel loss, recovery, and geometry changes; 4. APPROVED — Sample-rate change; 5. APPROVED — Separate output channels; 6. Previously approved v1 principles retained; 7. Design implications and proposed API shape — NOT YET APPROVED; 8. Questions to resolve before implementation; 9. Scope guardrails; 10. APPROVED — Independent acquisition clocks and synchronization boundaries; 11. APPROVED — Partial windows and feature-specific data eligibility; 12. APPROVED — Parallel candidate baselines and lifecycle; 13. Contract revision required before implementation; 14. APPROVED — Float32 input, borrowed buffers, and invalid-data handling; 15. APPROVED — Independent per-source ingestion, reordering, and overlap; 16. APPROVED — Event delivery, overload, and local resource diagnostics; 17. Consolidated implementation handoff and unresolved decisions; 18. APPROVED — Final API contract clarifications (2026-11-22); 19. Implemented contract skeleton — implementation details, not new approvals | [§8](#s08), [§9](#s09), [§20](#s20), [§22](#s22), [§23](#s23), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Approved behavioral §§1–18; §19 reported/provisional implementation, not new approvals |
| [FAR.audio-salience-detector/docs/design/DESIGN-003-acoustic-change-detection-APPROVED.md](FAR.audio-salience-detector/docs/design/DESIGN-003-acoustic-change-detection-APPROVED.md) | Not stated | 1. Purpose and boundaries; 2. Exactly six acoustic change kinds; 3. Approved output contract; 4. Activity, presence and cold-start behavior; 5. Loudness changes; 6. Impulses and rhythm; 7. DSP and dependency policy; 8. Baseline learning and persistence; 9. Scoring, confidence and availability; 10. Atomicity, resources and failures; 11. Verification and acceptance; 12. Implementation governance | [§8](#s08), [§9](#s09), [§20](#s20), [§22](#s22), [§23](#s23), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Approved six-kind scope; numerical/DSP choices provisional; broader novelty deferred |
| [FAR.audio-salience-detector/docs/adr/ADR-001-segmented-audio-history-storage.md](FAR.audio-salience-detector/docs/adr/ADR-001-segmented-audio-history-storage.md) | Not stated | Context; Decision; Storage responsibility boundaries; Non-negotiable behavioral invariants; Implementation guidance (not additional approvals); Alternatives considered; Migration and verification; Consequences and remaining open work | [§20](#s20), [§23](#s23), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted; measured goals/implementation observations distinguished |
| [FAR.audio-salience-detector/docs/adr/ADR-002-non-blocking-baseline-candidate-capacity.md](FAR.audio-salience-detector/docs/adr/ADR-002-non-blocking-baseline-candidate-capacity.md) | Not stated | Context; Decision; Alternatives considered; Consequences; Validation requirements; Out of scope; Related documents | [§20](#s20), [§23](#s23), [§25](#s25), [§26](#s26); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Accepted; measured goals/implementation observations distinguished |
| [FAR.audio-salience-detector/docs/acoustic-model.md](FAR.audio-salience-detector/docs/acoustic-model.md) | Not stated | Cadence, time and identity; Features, learning and scores; Bounds and snapshots; Experimental numerical policy; Validation and reproducibility; Independent audit correction (2026-11-23); Targeted gain-edge remediation (2026-11-23); Directional stochastic-presence correction (2026-11-23); Broader validation remediation (2026-11-23) | [§9](#s09), [§20](#s20), [§22](#s22), [§23](#s23), [§26](#s26), [§32](#s32); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Experimental implementation/calibration report; historical remediations, not new approvals |
| [FAR.audio-salience-detector/docs/summary-for-CV.md](FAR.audio-salience-detector/docs/summary-for-CV.md) | Not stated | Entire document (no original section headings) | [§26](#s26), [§32](#s32); [§29](#s29), [§31](#s31) | Reviewed in full; mapped | Reported historical performance/test claims only |

### 32.2 Original diagram and Canvas artifacts

All six PNGs were visually inspected; both Canvas JSON files were read, including nodes and edges. Mermaid views in §§6–8,12–15,17,19,21,27 consolidate documented flows without upgrading undated diagram sketches into architectural approvals.

| Original artifact | Source content / status | Consolidated view |
|---|---|---|
| [FAR.core/docs/diagrams/global-salience-detector-1.png](FAR.core/docs/diagrams/global-salience-detector-1.png) | Global contextual mismatch and local modality examples; conceptual runtime allocation | §§9,12 |
| [FAR.core/docs/diagrams/global-salience-detector-2.png](FAR.core/docs/diagrams/global-salience-detector-2.png) | Same visible global/local conceptual layout as -1; separate file retained | §§9,12 |
| [FAR.core/docs/diagrams/global-salience-detector-3.png](FAR.core/docs/diagrams/global-salience-detector-3.png) | Subconscious consolidation/reflection/global baseline and salience/escalation summary | §§11–12,16 |
| [FAR.core/docs/diagrams/global-salience-detector.png](FAR.core/docs/diagrams/global-salience-detector.png) | Timestamped sensor/context/action evidence, central Memory and learned joint baseline | §§12,14–15 |
| [FAR.core/docs/diagrams/memory-streams.png](FAR.core/docs/diagrams/memory-streams.png) | Independent sensory/context integration; global assessments; uncertain dotted attention routes | §§6,11–13; R4/R7 |
| [FAR.core/docs/diagrams/thalamus.png](FAR.core/docs/diagrams/thalamus.png) | Live gateway, one-way subconscious output and independent conscious observation; undated conceptual sketch | §§6,10 |
| [FAR.core/docs/diagrams/Untitled.canvas](FAR.core/docs/diagrams/Untitled.canvas) | External sensor streams/local detectors; internal CPU and Memory streams as nodes with no added edges | §§6,8,11 |
| [FAR.Saber.canvas](FAR.Saber.canvas) | Sensor/adapters/local detector family sketches; plural optional hardware examples | §§7–9 |

The two `global-salience-detector-1/-2` images have the same visible conceptual layout; neither establishes final component allocation. Their Russian caption means “Conceptual diagram, not a final allocation of runtime components.” The `global-salience-detector-3` vertical summary is read as conceptual dependencies, not a sequential requirement that expensive consolidation precede detection. `memory-streams.png` depicts sensory/context streams and dotted affect-to-attention routes; the routes remain unresolved under R4/R7. Canvas sketches depict optional microphone/pressure/video families and intrinsic detector roles, not a mandatory sensor inventory. No unlabeled image supplies an approval or supersession.

### 32.3 Experimental Audio detail preserved as implementation evidence

This subsection preserves the technical detail from [AM] without promoting it to approved algorithms or calibration. Source-frame FFT windows are half-open; measured result time refers to last observed sample on adapter clock or None if only receipt time exists. Frame/hop are ceil(seconds × sample rate), minimum 3 FFT samples / 1 hop. Bands are half-open with included Nyquist upper endpoint. Feature identity includes band/window/hop/Hann normalization/units/algorithm revision but deliberately excludes sample rate for provisional compatible mean-square reuse; FFT leakage changes still require calibration.

The experimental model is opt-in via `AcousticConfig` inside `DetectorConfig`; default infrastructure-only mode remains distinct. Each eligible full FFT frame reports a typed `AcousticWindow` in SalienceResult, retaining all frames from a larger call. `last_observed_frame` is an exclusive supported boundary; actual ending may precede confirmation. An interrupted annotation has no actual end/duration. Recommended package extra installation is DSP-specific; optional live `sounddevice` adapter does not become a detector dependency. [AM Cadence, time and identity / Validation and reproducibility][AM].

Reported power is raw mean-square PCM, RMS its root, peak absolute digital amplitude; band power is normalized one-sided Hann FFT energy divided by `N * sum(window²)` with DC/Nyquist weights. Numerical floor differs from acoustic floor. Exposure counts newly observed hop once, not overlapping whole windows; initial lookback is not extra exposure. Raw FFT still requires full contiguous evidence even if higher aggregate coverage permits partial segments. Acoustic deviation uses `u/(1+u)` for max available relative band deviation with floor; confirmed transition magnitude also contributes. Temporal deviation compares measurable rate against pre-update reference using hybrid absolute/relative denominator. Positive-weight missing component makes composite missing; confidence is minimum of contiguous observation and exposure maturity, not calibrated probability. Pattern novelty, discontinuity scoring, classification and aligned cross-source acoustics are reported unavailable in that experimental version. [AM Features, learning and scores][AM].

Reported resources separately bound ring/workspace, impulse/diagnostic history, open changes, per-call windows/revisions and parameter features; zero comparison retention is supported. Private engine/store drafts precede commit; refusal does not learn/advance frontiers or consume draft recovery diagnostics. Logical bytes are not a hard RSS cap. End/close interrupts open observations; if finalization refuses, detector remains open for smaller transactions. Metadata-only v1 and acoustic v2 compatibility, no restored transient continuity, and parameter preservation with DSP disabled are reported details. [AM Cadence, time and identity / Bounds and snapshots][AM].

All parameter values in this original table remain **provisional experimental implementation choices**, including validation bounds (finite/nonnegative, positive/coupled constraints; hop ≥1 microsecond, frame ≤10 seconds, horizon ≤1 hour), not new architecture requirements. Resource limits may reject smaller impractical configurations. The source's generic units labels are reproduced as reported; e.g. frequency bands themselves are in Hz, not a new dimensionless contract.

| Parameter | Default | Units / role |
|---|---|---|
| `bands` | low 40–400; mid 400–2000; high 2000–12000 Hz | fraction / dimensionless policy |
| `frame_seconds` | 0.02 | seconds |
| `hop_seconds` | 0.005 | seconds |
| `horizons_seconds` | (0.05, 0.25, 1.0) | seconds |
| `absolute_power_floor` | 1e-06 | PCM² |
| `numerical_power_floor` | 1e-20 | PCM² |
| `onset_ratio` | 4.0 | fraction / dimensionless policy |
| `band_onset_decline_ratio` | 0.9 | fraction / dimensionless policy |
| `stable_level_db` | 1.0 | digital power ratio (dB) |
| `offset_ratio` | 1.8 | fraction / dimensionless policy |
| `strong_peak` | 0.1 | fraction / dimensionless policy |
| `strong_confirmation_seconds` | 0.0 | seconds |
| `weak_confirmation_seconds` | 0.03 | seconds |
| `offset_confirmation_seconds` | 0.04 | seconds |
| `sustained_seconds` | 0.12 | seconds |
| `grouping_seconds` | 0.04 | seconds |
| `maturity_seconds` | 0.3 | seconds |
| `adaptation_seconds` | 10.0 | seconds |
| `learning_max_relative_error` | 0.3 | fraction / dimensionless policy |
| `spike_relative_db` | 12.0 | digital power ratio (dB) |
| `drop_relative_db` | 12.0 | digital power ratio (dB) |
| `spike_absolute_power` | 0.01 | PCM² |
| `drop_absolute_power` | 0.01 | PCM² |
| `loudness_activity_floor` | 1e-05 | fraction / dimensionless policy |
| `loudness_horizon_seconds` | 0.04 | seconds |
| `rearm_seconds` | 0.05 | seconds |
| `impulse_ratio` | 4.0 | fraction / dimensionless policy |
| `impulse_min_peak` | 0.01 | fraction / dimensionless policy |
| `impulse_separation_seconds` | 0.025 | seconds |
| `impulse_max_seconds` | 0.2 | seconds |
| `rhythm_min_intervals` | 4 | positive IOI count |
| `rhythm_horizons` | (3, 8) | IOI counts, at least 2 and within impulse bound |
| `rhythm_relative_jitter` | 0.15 | fraction / dimensionless policy |
| `rhythm_absolute_jitter_seconds` | 0.005 | seconds |
| `rhythm_band_distance` | 0.65 | fraction / dimensionless policy |
| `tempo_increase_absolute` | 0.5 | positive events/second |
| `tempo_increase_relative` | 0.15 | fraction / dimensionless policy |
| `tempo_decrease_absolute` | 0.5 | positive events/second |
| `tempo_decrease_relative` | 0.15 | fraction / dimensionless policy |
| `tempo_rearm_fraction` | 0.5 | fraction / dimensionless policy |
| `pause_multiplier` | 2.5 | fraction / dimensionless policy |
| `pause_min_seconds` | 0.15 | seconds |
| `pause_max_seconds` | 3.0 | seconds |
| `candidate_seconds` | 1.0 | seconds |
| `candidate_ready_seconds` | 2.0 | seconds |
| `candidate_relative_spread` | 0.15 | fraction / dimensionless policy |
| `score_threshold` | 0.7 | fraction / dimensionless policy |
| `acoustic_weight` | 1.0 | fraction / dimensionless policy |
| `temporal_weight` | 0.0 | fraction / dimensionless policy |
| `max_impulses` | 64 | positive integer bound |
| `max_open_changes` | 64 | positive integer bound |
| `max_windows_per_call` | 4096 | positive integer bound |
| `max_revisions_per_call` | 4096 | positive integer bound |
| `max_state_bytes` | 16777216 | positive byte reservation bound |
| `max_parameter_features` | 4096 | positive integer bound |
| `assessment_min_coverage` | 1.0 | fraction / dimensionless policy |
| `established_min_coverage` | 1.0 | fraction / dimensionless policy |
| `candidate_min_coverage` | 1.0 | fraction / dimensionless policy |
| `min_contiguous_seconds` | 0.0 | seconds |

Reported offset confirmation 20/40/80 ms produced 35/55/95 ms fixture decision delay; no broad calibration/systematic parameter search follows. Gain/AGC affects digital gates. Rhythm's single-track heuristic may miss commensurate mixtures. The shared eligibility timer can still create premature durable candidate IDs; Task 13B requires a separate decision and candidate saturation may persist until authorized reset. [AM]; [AADR2 Out of scope][AADR2].

The acoustic audit/remediation sequence remains historically qualified: band-specific `sqrt(2*band_power)` confirmation corrected a level-step defect but left five of eighteen controls failing; RMS-envelope counterfactual equalization fixed those while a noise gain step remained an expected failure; directional lower-bound presence correction made seed-785 a normal regression and explicitly changed that tested defect's gate to READY FOR BROADER VALIDATION. Broader remediation adds bounded band-share contrast, at least one causal-frame confirmation absent independent impulse evidence, contribution-end tests that resist dilution by unrelated bands, and rhythm plateau/slope/reversal checks. Transient scalars clear on breaks and are not snapshotted. Raw measurements/thresholds/schemas are not silently reinterpreted. These are reported heuristics and limited evidence; the absent benchmark reports, labelled live trials, AGC calibration, long-run RSS, broader rooms/noise/tempo mixtures and platform/Python tests cannot be independently established here. [AM audit/remediation sections][AM].

Counterfactual confirmation is unavailable for below-floor subblocks and cannot veto newly audible activity. Unsupported independent onset is reported as `common_mode_onset_ambiguous`; continued common-mode presence may be `common_mode_presence_ambiguous`. Added FFT workspace was reported as 48→80 logical bytes/sample. Directional presence preserves the gain-adjusted lower hysteresis bound without an upper exact-fit veto; it does not change ordinary silence/negative-residual offset or inactive-band confirmation. These identifiers and numbers remain attributed implementation evidence, not calibrated architectural constants. [AM remediation sections][AM].

### 32.4 Completeness and architectural fidelity review

<a id="validation"></a>
The separate review returned to the original source texts, revision summaries, decision tables, code/field contracts and open-question sections after the first consolidated draft. It checked the source inventory and every source's section coverage, then specifically rechecked status boundaries and the cross-component contracts below. The automated checks supplement this editorial review; they do not prove semantic equivalence, architectural approval or implementation behavior.

**Independent audit, remediation and architectural update (2026-12-07):** [the independent audit](FAR-architecture-consolidation-audit-rev1.md) identified FAR-AUD-001–FAR-AUD-004 and recorded FAIL — REMEDIATION REQUIRED for its baseline. [The completed remediation report](FAR-architecture-consolidation-remediation-rev1.md) documents the four documentation corrections and fingerprints; its post-remediation specification is Revision 2’s baseline. The distinct [architecture update report](FAR-architecture-update-report-rev1.md) traces the owner-approved FAR-EC-001/002/008 changes and validation. Those approvals supersede the affected historical clauses, without revising the audit or original documents. This is not an independent regression audit or final architecture acceptance. Six unrelated cases remain open; FAR-EC-001 principles are resolved with implementation contracts open, and FAR-EC-002/008 are resolved.

| Validation item | Result and evidence |
|---|---|
| Complete source discovery | PASS: 42/42 Markdown files (33 design, 6 ADR, 3 supporting), plus 8/8 diagram/Canvas artifacts. The expected-25 discrepancy is explicitly reported rather than silently filtered. |
| Full source review | PASS: all source text reviewed; identical Memory copy checked byte-for-byte, Audio copy checked after newline normalization, and original/updated Internal State texts compared directly. Separate matrix rows retain every file. |
| Source section traceability | PASS: all 405 original second-level sections, including historical/proposed/implementation/validation sections, are enumerated in the source matrix and mapped to component/register/question sections; sources without section headings use whole-document coverage. Subordinate sections were included in the review. |
| Original decision identifiers | PASS: independent comparison of original tables/headings finds 120 design decision IDs plus 6 ADR records; all 126 have matching register entries/titles/source namespaces. No original ID was renumbered; repeated copies/revision entries are linked rather than double-counted. |
| Register statuses | PASS: 327 editorial decision groups: 126 original-ID entries, 198 retained source-section groups and 3 approvals anchored to existing FAR-EC IDs. Six obsolete extraction-specific rows were intentionally retired. Four LPB temporal-review status cells now reflect approved principles with open concrete contracts; unrelated statuses, including LPB-13/C-11/Experience Manager Proposed and the unnumbered Proposed deadline representation, remain unchanged. |
| Approved architecture and invariants | REVIEWED: FAR-EC-001 changes signal/affect occurrence attribution and eligibility, retaining Memory graph predicates, predecessor selection, Weight/TTL, atomicity/batches, expiration/fragmentation and no retrospective repair. FAR-EC-008 changes only Local Bliss dynamics; Local Pain, Global Bliss and unrelated cognitive/lifecycle obligations are preserved. FAR-EC-002 intentionally retires obsolete architecture while preserving compatible principles. Six unrelated review cases remain textually unchanged. |
| Public data models and operations | REVIEWED: conceptual detected_at, retained evidence started_at/ended_at and multi-chunk chunk_ids replace affected local temporal/provenance clauses; exact common/modality-specific schema and validation remain open. Pain/Bliss Memory occurrence is a detection point with evidence retained in payload; existing Memory operation shapes and CLK-15 API are unchanged. Native Audio evidence/frames/revisions remain; agent-level detection integration is open. Retired legacy Memory APIs are removed. |
| Formulas, defaults and numerical status | REVIEWED: historical Proposed Pain/Pleasure/TTL models, approved Memory weight/TTL equations and defaults, proposed Memory experimental values/YAML, illustrative sensitivity/regulation equations and experimental Audio parameter table. Historical TTL variable meanings, time-valued contributions, eligible-node set and shortest-path/traversal scope are restored separately from current Weight; the deadline representation retains its Proposed qualifier. Current approved Weight/TTL formulas are unchanged. No numerical implementation choice was elevated to approved calibration. |
| Lifecycle, persistence and failure boundaries | REVIEWED: order-independent Memory batch/expiration, rebuildable index/queue, offline validating restore, Audio reset/control/identity/rollback, fresh single-use Core lifecycle, Clock read/control separation and consistent-recovery limits. Phase B stays blocked and automatic sensory recording stays deferred. |
| Open/proposed/rejected/withdrawn material | REVIEWED: 103 unresolved question groups plus 8 deferred/blocked scope groups. Q071/Q072’s obsolete legacy-contract questions and six extraction-specific register rows are intentionally retired by FAR-EC-002. LPB-13, C-11, Experience Manager, cognitive model roster and unfinalized APIs retain their statuses; unrelated rejected/withdrawn choices remain. Temporal implementation contracts are explicitly open in R1 and §31. |
| Contradictions and precedence | REVIEWED: FAR-EC-001 principles resolved with implementation contracts open; FAR-EC-002/008 resolved by new owner authority; FAR-EC-003/004/005/006/007/009 remain open without selected solutions. Historical TTL scope is unchanged: Memory Revision 2 supersedes the initial Memory candidate formula, with no established C04-specific supersession. Independent architectural review remains required. |
| Scoped architectural additions | REVIEWED: each substantive change is traced to the owner’s explicit FAR-EC-001/002/008 approvals in the update report. The update selects no detector algorithm, universal operation API, concrete unsynchronized schema, Audio timestamp assignment/revision mechanism, global delivery ordering, Memory write-ordering mechanism, retrospective graph repair or additional primitive/edge. No implementation change or historical data handling is authorized. |
| Focused regression and scope checks | PASS: all six unrelated review-case texts, unaffected original-ID register rows, Memory algorithms/formulas/batch/expiration, Clock lifecycle/API/recovery, Global Affect section and Audio source-local delivery/ordering/windows/revisions were compared with the post-remediation baseline. All four prior remediation corrections remain. These selected preservation checks supplement complete diff review; they are not implementation tests or an independent semantic audit. |
| Navigable Markdown | Validation recorded in the update report: 32 numbered top-level sections, unique anchors, balanced fences, defined source references and existing internal/relative link targets checked after the update. |
| Mermaid validity | All 14 consolidated diagrams syntax-checked with Mermaid 11; affected overview, sensory and timing diagrams reflect independent streams, dynamic Local Bliss and separate evidence/detection/Memory attribution. No rendered-layout or runtime-behavior claim follows. |
| Original preservation / change scope | All 50 original source/artifact SHA-256 fingerprints were rechecked against the independent audit ledger; audit and remediation report fingerprints were preserved. Only this specification was modified and the new architecture update report created by this pass. Original documents/ADRs/images, implementation files and configuration were not edited; no commit or push was performed. A concurrent external change to .obsidian/workspace.json was observed and left untouched; the update report records its baseline/observed fingerprints and this scope-verification limitation. |

Architecture-specific validation guidance from the retained original architecture remains guidance, not executed tests: information-preserving regression checks for Ego; labelled live/synthetic/recorded Audio and differential storage benchmarks; deterministic graph/TTL/concurrency/snapshot/configuration cases for Memory; manual-source exact-time/read-view tests and empirical OS suspend tests for Clock; simulated-audio fresh-runtime/failure/isolation/no-automatic-write tests for Core; proposed cognitive/affect/learning experiments. Retired legacy Memory extraction/provider/query/conversion acceptance checks impose no current obligation under FAR-EC-002. No microphone, live database, agent-runtime or physical actuator validation was performed in this specification update.

**Coverage assessment:** the original consolidation used source-section/editorial decision-group granularity. FAR-AUD-001–FAR-AUD-004’s documentation corrections remain in place; independent regression audit is pending. Revision 2 applies only the new FAR-EC-001/002/008 approvals. Authorized retirement and partial supersession are not consolidation omissions. Remaining open cases, missing external reports/code, source-count ambiguity and concrete integration contracts limit architectural consistency and implementation conclusions. **Architecture update complete with explicit limitations.** Concurrent external Obsidian metadata drift limits whole-tree preservation verification; original architectural sources and prior reports are unchanged. Independent review remains required; this is not implementation readiness or full architecture acceptance.


### 32.5 Editorial decisions and explicit limitations

The 32 top-level sections are retained. Historical source proposals remain distinguishable from current approvals; obsolete legacy Memory mechanisms are intentionally removed rather than preserved for historical completeness. Bliss is canonical, with historical change-based Pleasure developed into dynamic Local Bliss under FAR-EC-008. Source aliases and R/Q labels remain editorial navigation; the three approval entries reuse existing FAR-EC identifiers, and no new numbered decision ID was invented. Original identities are preserved; retired unnumbered groups and question gaps are explained. Unversioned sources remain “Not stated,” never assigned a revision from file order/date.

An identical Memory component copy and newline-normalized Audio copy were reviewed as duplicate evidence and counted as separate files, not duplicate decisions. Supporting implementation/acoustic/CV documents were reviewed but their observations remain attributed reports. Diagrams were reconstructed at logical responsibility level and marked for proposed/unresolved flows; they do not finalize ordering, APIs or physical deployment. The typo/ID mismatch in the accepted licensing ADR was preserved and disambiguated by path.

The expected-25 discrepancy, six open review cases, FAR-EC-001’s remaining implementation contracts and absent external ROADMAP/inspection/benchmark/code references prevent final architecture approval or an implementation-readiness claim. No source establishes full-agent validation. The consolidated architecture remains **Consolidated Draft — Pending Architectural Review**. The scoped owner-approved architecture update is ready for independent review; independent acceptance remains outstanding.

### Source link definitions

[README]: README.md
[C01]: FAR.core/docs/design/DESIGN-001-emotion-pain-sensitivity.md
[C02]: FAR.core/docs/design/DESIGN-002-salience_detector_design.md
[C03]: FAR.core/docs/design/DESIGN-003-salience_detector_architecture.md
[C04]: FAR.core/docs/design/DESIGN-004-implicit_memory_forgetting_design.md
[C05]: FAR.core/docs/design/DESIGN-005-global_baseline_revision_design-approved.md
[C06]: FAR.core/docs/design/DESIGN-006-hybrid_cognitive_scheduler_design.md
[C07]: FAR.core/docs/design/DESIGN-007-learned-response-situation-recognition.md
[C08]: FAR.core/docs/design/DESIGN-008-next%20steps.md
[C09]: FAR.core/docs/design/DESIGN-009-edge-cloud-physical-deployment.md
[C10]: FAR.core/docs/design/DESIGN-010-thalamus-sensory-routing-and-live-observation.md
[C11]: FAR.core/docs/design/DESIGN-011-FAR_local_audio_salience_detector_v1_design.md
[C12]: FAR.core/docs/design/DESIGN-012-sensory-integration-and-global-assessment.md
[C13]: FAR.core/docs/design/DESIGN-013-context-integration-memory-streams-and-conscious-attention.md
[C14]: FAR.core/docs/design/DESIGN-014-experience-management-and-memory-persistence.md
[C15]: FAR.core/docs/design/DESIGN-015-attention_consciousness_design.md
[C16]: FAR.core/docs/design/DESIGN-016-memory_retrieval_graph_cognition_design.md
[C17]: FAR.core/docs/design/DESIGN-017-internal_state_pain_modulation_design.md
[C18]: FAR.core/docs/design/DESIGN-018-cerebellum_bootstrap_exploration_design.md
[C17b]: FAR.core/docs/design/DESIGN-017-1-internal_state_pain_modulation_design.md
[C19]: FAR.core/docs/design/DESIGN-019-FAR-memory-design.md
[C19b]: FAR.core/docs/design/DESIGN-019-1-FAR-memory-design.md
[C19c]: FAR.core/docs/design/DESIGN-019-2-FAR-memory-design.md
[C20]: FAR.core/docs/design/DESIGN-020-FAR-consciousness-design.md
[C21]: FAR.core/docs/design/DESIGN-021-FAR-consciousness-design-rev2.md
[C22]: FAR.core/docs/design/DESIGN-22-FAR-attention-and-component-architecture.md
[C23]: FAR.core/docs/design/DESIGN-23-FAR-pain-bliss-design.md
[C24]: FAR.core/docs/design/DESIGN-24-FAR-clock-design.md
[C25]: FAR.core/docs/design/DESIGN-25-FAR-core-runtime-design.md
[C26]: FAR.core/docs/design/DESIGN-26-FAR-local-pain-bliss-design-rev1.md
[M3]: FAR.memory-core/docs/design/FAR-memory-design.md
[CADR1]: FAR.core/docs/adr/ADR-001-memory-extraction.md
[CADR2]: FAR.core/docs/adr/ADR-002-ego-as-emergent-property-of-memory.md
[CADR3]: FAR.core/docs/adr/ADR-003-actions-in-centralized-memory.md
[CADR4]: FAR.core/docs/adr/ADR-004-intellectual-property-and-licensing.md
[A01]: FAR.audio-salience-detector/docs/design/DESIGN-001-local-audio-salience.md
[A02]: FAR.audio-salience-detector/docs/design/DESIGN-002-streaming-audio-api.md
[A03]: FAR.audio-salience-detector/docs/design/DESIGN-003-acoustic-change-detection-APPROVED.md
[AADR1]: FAR.audio-salience-detector/docs/adr/ADR-001-segmented-audio-history-storage.md
[AADR2]: FAR.audio-salience-detector/docs/adr/ADR-002-non-blocking-baseline-candidate-capacity.md
[AM]: FAR.audio-salience-detector/docs/acoustic-model.md
[CV]: FAR.audio-salience-detector/docs/summary-for-CV.md
