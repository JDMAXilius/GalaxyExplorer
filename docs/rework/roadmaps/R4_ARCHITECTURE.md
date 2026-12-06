# R4 · Architecture and code rework

**Goal.** Move from one big `Assembly-CSharp` with global state and implicit flow to the feature-module architecture of
`02_TARGET_ARCHITECTURE.md`: composition root, explicit app state machine, event-driven services, one-way assembly graph.
Incremental: the app keeps working after every phase; nothing is rewritten from scratch (the parked `Assets/Cosmic` rewrite
showed the cost of a parallel rebuild).

| | |
|---|---|
| Lead | Principal engineer (cloud) · terminal operator validates every move wave |
| Depends on | G1 (tooling), R1-P2 (scenario harness) before P1; R1-P3 grows alongside |
| Unlocks | R5 (UI on the UIStack), R6-P2 (guide tools through `IAppCommands`), R7 (simulation services), R3-P5/P6 |
| Exit gates | **G5 Legacy UI cutover** (P3, owner headset walkthrough); P4-P6 exits (FX-ARC-04..06) feed G7 |
| Existing backlog rows absorbed | CS-341 (assemblies) → R4-P1/P4; CS-347/CS-348 splits → R4-P4; CS-350 → R4-P3; CS-355 to CS-357 (builder consolidation) → R4-P5 |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Skeleton and assembly step 0 | CC + TERM | M | G1, R1-P2 |
| P2 | Composition root and app flow | CC | L | P1 |
| P3 | Legacy UI extraction (CS-350) | CC → OWNER | M | P2 |
| P4 | Layered split and god-class decomposition | CC | L | P2, R1-P3 |
| P5 | Rework harvest and builder consolidation | CC | M | P4 |
| P6 | Asset and scene reorganisation | TERM + CC | M | R3-P1, P4 |

### P1 · Skeleton and assembly step 0
- **R4-P1-01 [CC]** Create `Assets/_Project/<Feature>/{Runtime,Editor,Tests}` folders (empty, with READMEs stating ownership).
- **R4-P1-02 [CC]** Third-party asmdefs (`ThirdParty.FlowManager`, `ThirdParty.Layers`, `ThirdParty.SpritePlayable`) so nothing
  first-party has to stay in `Assembly-CSharp`.
- **R4-P1-03 [CC]** Move runtime scripts (with `.meta`) into `_Project/Game/Runtime` grouped by target feature sub-folders; one
  `Cosmic.Game` asmdef + `Cosmic.Game.Editor`. GUIDs are preserved, so script references survive; **verify** the serialized
  UnityEvent type names (`m_TargetAssemblyTypeName: …, Assembly-CSharp`, e.g. four in `prefabs/menu_managers.prefab`): scan
  all YAML for `, Assembly-CSharp` and rewrite to the new assembly in the same commit.
- **R4-P1-04 [TERM]** Validate: `unity recompile` exit 0, open every build scene additively, acceptance walk (FX-QA-04), Android build.
- **R4-P1-05 [CC]** Composition-root decision (#7): hand-written root by default; a VContainer spike (IL2CPP build on Quest with
  `link.xml`) only if the owner prefers the library.
- **Exit:** FX-ARC-01 (no first-party script left in `Assembly-CSharp`), FX-QA-04 still green.

### P2 · Composition root and app flow
- **R4-P2-01** `Boot.unity` + `AppRoot`; `Core.unity` (rig, XR origin, UI root, audio) loaded additively.
- **R4-P2-02** `AppStateMachine` (Boot → Intro → Explore ⇄ Transition → Paused) replacing `IntroGate` flags, `FlowManager` stages,
  `TransitionManager` and the intro half of `ExperienceDirector`. Fixes the `IntroRunning` stall class by construction.
- **R4-P2-03** Services: `PlaceDirector` (switch/frame/arrange half of `ExperienceDirector`), `SelectionModel` (replaces
  `ForceSolver.StateChanged` static), `SettingsStore`, `NoticeService`, `DeviceProfile`, `EnvironmentService`.
- **R4-P2-04** Remove static singletons and runtime `Find*` service by service; the R1 ratchet must reach ≤ 3 singletons
  (`AppRoot` + two Unity-imposed) and 0 runtime `Find*` outside Boot.
- **R4-P2-05** `IAppCommands` / `IAppContext` in `Core`, implemented in `App`; the guide's `IHost` adapter switches to them.
- **Exit:** FX-ARC-02 (app flow test: every state transition including failure), FX-ARC-03 (singleton/Find budgets met).

### P3 · Legacy UI extraction (CS-350) → G5
- **R4-P3-01** Extract `DockAnchor` and `Choices`; move `beingPrefab` and the mute hook; `Ui2Kit` off `UiPrefabBuilder.Font`.
- **R4-P3-02** Move every duty `InfoPanel` (19 users) and `DockController` (16 users) still provide to services or UI 2.0.
- **R4-P3-03** Remove `Ui2Shell.LateUpdate` legacy hiding and `Ui2Explore`'s 0.2 s legacy poll.
- **R4-P3-05** Move the MIT licence / legal notices page (CS-117: `AboutSlate`, `LegalNotices`, `LegalNoticeText`) into the
  UI 2.0 Settings > About page. The inherited MIT notice must stay visible in the app; R3-P5 cannot delete `AboutSlate` before this.
- **R4-P3-04 [OWNER]** Headset walkthrough of UI 2.0 with legacy disabled → **G5**; then R3-P5 deletes the legacy stack.

### P4 · Layered split and decomposition
- **R4-P4-01** Carve assemblies in dependency order: Core → Platform → Audio/Rendering/Simulation → Input → Interaction/Content/
  Environment → Places → UI/Guide → App. Each split lands with its test assemblies.
- **R4-P4-02** Decompose `Ui2Explore` (1,162) into Rail, Card, Compare presenters; `ExperienceDirector` (1,153) fully replaced by
  `PlaceDirector` + states; `ForceSolver` (836) split into state machine + motion; no runtime file > 600 lines.
- **R4-P4-03** Rename the `GE*` layer (`GEPointer` → `Pointer`, `GEInteractable` → `Interactable`) with prefab-safe renames.
- **Exit:** FX-ARC-04 (asmdef graph matches §3 of the target; a check fails on an upward reference), FX-ARC-05 (file length budget).

### P5 · Rework harvest and builder consolidation
- **R4-P5-01** Harvest from `Assets/Cosmic`: `RULES.md` principles into `AGENTS.md`; `Verify.cs` walk ideas into the acceptance
  harness; any component that is better than its live counterpart (reviewed case by case). Then R3-P6 deletes it.
- **R4-P5-02** Builders: one builder per content type (bodies, moons, nebulae, galaxies, UI); retire builders whose output is now
  final (decision per builder recorded); kept builders get a rebuild-and-diff EditMode test.
- **R4-P5-03** Root inherited scripts: fold into the new modules or delete when the new flow replaces them (e.g. `ViewLoader`,
  `GalaxyExplorerManager`, `IntroFlow`).

### P6 · Asset and scene reorganisation
- **R4-P6-01 [TERM]** Move art, data, prefabs and scenes into `_Project/Art|Data|Prefabs|Scenes` with Unity's own move (GUIDs kept).
- **R4-P6-02** Scenes renamed `Boot`, `Core`, `Intro`, `Places/*`; build list updated by `Quest3ProjectSetup`; update the
  about 201 hard-coded `"Assets/…"` paths in 49 editor files (builders, checks) in the same waves.
- **R4-P6-03** Port the 15 MRTK Standard materials to a project shader (stereo-correct), enabling R3-P6-03.
- **Exit:** FX-ARC-06 (no first-party asset outside `_Project/`), full acceptance walk + Android build green.

## Risks
- Prefab references to renamed scripts: rename via Unity (or keep the `.meta` GUID) — never delete and re-create a script file.
- Big-bang temptation: every phase must keep the app shippable; the terminal validates each wave before the next starts.
