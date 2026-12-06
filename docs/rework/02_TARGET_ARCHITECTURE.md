# 02 · Target architecture: how the project should be

*Rework programme, document 2 of 6. The target that every roadmap builds towards. Principle: **only what is necessary** —
every file in the target tree has a reason to exist, an owner and a test or a check that proves it still works.*

## 1. Architecture principles (binding for every roadmap)

1. **One composition root, no hidden globals.** The Boot scene builds every service once. No static `Instance`, no runtime
   `Find*` (budget: zero outside `App/Boot`), no `SendMessage`, no string lookups for gameplay objects.
2. **Feature modules with one-way dependencies.** Each feature is a folder with `Runtime/`, `Editor/`, `Tests/`, each with its
   own assembly definition. Dependencies point down the layer graph (§3) and are enforced by asmdef references.
3. **Explicit app flow.** One `AppStateMachine` owns Boot → Intro → Explore ⇄ Transition → Paused. No feature decides on its own
   whether the intro is running.
4. **Events, not polling.** Services raise typed C# events; UI binds to small read-models. No UI `Update` or `InvokeRepeating`
   that asks "has anything changed?".
5. **Data is authored, state is runtime.** `ScriptableObject` definitions are read-only at runtime; runtime state lives in plain C#
   objects owned by services. Builders write definitions; nothing hand-edits generated prefabs.
6. **One input path for every device.** Hand ray, poke, controller and mouse all reach content through one pointer abstraction
   (kept from today). Every hand interaction has a mouse/keyboard equivalent.
7. **One UI, two presentations.** One set of panels on one `UIStack`; a world-space presenter in the headset and a screen-space
   presenter on the desktop.
8. **Platform truths in one place.** Player settings, refresh rate, permissions, performance levels and stereo rules live in
   `Platform/` and `Quest3ProjectSetup`; no other code branches on "is this a Quest?" without going through it.
9. **Verified or not done.** Every module ships with fixtures (`05_SPECS_AND_FIXTURES.md`). A device claim needs a device run.
10. **Our name, our art, our licences.** Third-party code lives under `ThirdParty/` with its licence; nothing from the reference
    app's branding; every asset logged in `CREDITS.md`.

## 2. Target folder layout (code, assets, docs, tooling)

```
GalaxyExplorer/  (repo; renamed when the product name is final, R9)
├── AGENTS.md                         canonical agent rules (Claude Code imports it from CLAUDE.md; Codex reads it directly)
├── CLAUDE.md                         @AGENTS.md + Claude-only notes (short)
├── README.md · LICENSE · SECURITY.md
├── .claude/
│   ├── settings.json                 permissions (deny/ask/allow), hooks, MCP enablement — checked in
│   ├── hooks/                        banned-API guard, docs-with-code reminder, editor-relay lock
│   ├── agents/                       crew (8) + quest-operator (device runs over metavr)
│   └── skills/ → generated from .agents/skills (one canonical copy, CI checks they match)
├── .agents/skills/                   PROJECT SKILLS (portable spec: name, description, license, compatibility, metadata)
│   ├── skill-intake/                 how any outside skill/tool is reviewed, pinned and credited
│   ├── birp-openxr-guardrails/       stack rules: BiRP, OpenXR without Meta SDK, Input System only, SPI stereo
│   ├── unity-verification-ladder/    compile → play → probe → capture → device, with the Unity CLI
│   ├── stereo-shader-check/          macro rules, DrawProcedural instancing (after the BiRP multiplier measurement), one-eye-at-a-time device check
│   ├── quest-device-run/             metavr recipes: install, launch, logcat, screenshot, perf capture, run sheet
│   ├── quest-perf-budget/            budgets, Perfetto reading, charging-boost and passthrough level caveats
│   ├── xr-ui-stack/                  UIStack layers, presenters, spatial sizing rules
│   ├── immersive-ux-review/          comfort/ergonomics review checklist (rewritten from Meta's hz-immersive-designer)
│   └── product-vision-discovery/     existing design-discovery skill
├── .github/workflows/                static checks on every push; Unity tests + Android build (GameCI) when licensed
├── docs/
│   ├── README.md                     index: what each document is for
│   ├── product/ GDD.md · copy/ · store/
│   ├── architecture/ OVERVIEW.md (replaces TECHNICAL_ and SYSTEM_OVERVIEW) · UIUX_SPEC.md · audits/
│   ├── decisions.md                  decision log (unchanged format)
│   ├── rework/                       this programme (00-05 + roadmaps/)
│   ├── process/ BACKLOG.md (active only) · backlog_archive/ · WORKFLOW.md
│   ├── release/ (+ runs/ filled by every device pass)
│   └── research/
├── tools/
│   ├── unity/                        Unity CLI wrappers: recompile, playmode, run-check, capture (replaces tools/mcp/)
│   ├── quest/                        metavr wrappers: run-sheet capture, perf capture, per-eye screenshots
│   ├── checks/                       static checks: banned APIs, stereo macros, Find* budget, asset reachability graph
│   └── parity/ · moons/
├── Packages/manifest.json            only used packages; vendored libraries pinned
└── Assets/
    ├── _Project/                     ALL first-party content (the leading underscore keeps it first and separate)
    │   ├── App/                      Cosmic.App — composition root, AppStateMachine, scene flow, settings persistence
    │   ├── Core/                     Cosmic.Core — events, service contracts, sim clock contract, pooling, math, logging
    │   ├── Platform/                 Cosmic.Platform — device profile (Quest/desktop), refresh rate, permissions, lifecycle
    │   │   └── Editor/               Quest3ProjectSetup, Quest3Build, Quest3Manifest, BeingKeyGuard → GuideKeyGuard
    │   ├── Input/                    Cosmic.Input — pointer abstraction (GEPointer → Pointer), interactables, desktop input,
    │   │                             XR rig glue, palm gestures, PressEdge
    │   ├── Interaction/              Cosmic.Interaction — Pull (ForceSolver family), Manipulation, placement anchors
    │   ├── Simulation/               Cosmic.Simulation — SimClock, Ephemeris (Astronomy Engine adapter), orbits, body state
    │   ├── Content/                  Cosmic.Content — body, moon, galaxy, nebula, cosmic-web runtime components
    │   ├── Places/                   Cosmic.Places — PlaceDirector (was ExperienceDirector), framing, layout, arrangement, intro
    │   ├── Environment/              Cosmic.Environment — passthrough / dimmed / space modes, ambience
    │   ├── Audio/                    Cosmic.Audio — AudioService, narration, music
    │   ├── UI/                       Cosmic.UI — UIStack, presenters, panels (Explore, Card, Compare, Guide, Settings, Help,
    │   │                             PalmMenu, Notices), theme/tokens, kit; Editor/ = UI builders
    │   ├── Guide/                    Cosmic.Guide — Realtime client, token client, mic, voice, tool registry, grounding
    │   ├── Rendering/                shaders + cginc (stereo-correct), render helpers
    │   ├── Data/                     definition assets only: Bodies/ Moons/ Places/ Nebulae/ Galaxies/ Layouts/ Settings/
    │   ├── Art/                      Textures/ Models/ Materials/ Audio/{VO,Music,Ambience,UI} Fonts/ UI/  (by domain, no loose files)
    │   ├── Prefabs/                  generated and hand-made prefabs, by feature
    │   ├── Scenes/                   Boot.unity · Core.unity · Intro.unity · Places/{Galaxy,SolarSystem,GalacticCenter}.unity
    │   ├── Authoring/                Editor-only builder inputs (system profiles, bake sources); never referenced by the build
    │   └── Tests/                    cross-feature PlayMode acceptance tests (Cosmic.Acceptance.Tests)
    ├── ThirdParty/                   vendored code with licence files, each with its own asmdef
    │   ├── AstronomyEngine/          astronomy.cs (MIT) pinned to a commit — R7
    │   ├── XRHandVisuals/            the 78 sample files the rig needs, copied out of Samples/ — R3
    │   └── (FlowManager, Layers, SpritePlayable, MRTK shader: removed by R3/R4)
    ├── Plugins/  (Roslyn analyzer DLLs with RoslynAnalyzer label)
    ├── Resources/                    minimal: only what must load by name (legal texts, UI shell if kept)
    ├── TextMesh Pro/ · XR/ · XRI/    Unity-managed
    └── _sources/CREDITS.md
```

Asset-naming rule: `<domain>_<subject>_<variant>_<type>` as today (`earth_diffuse_texture`), lowercase with underscores, no
spaces in paths (Unity recommendation). Code: PascalCase types, one type per file, namespace = assembly name.

## 3. Assembly graph (dependencies point down)

```mermaid
graph TD
  App[Cosmic.App<br/>composition root, AppStateMachine]
  UI[Cosmic.UI]
  Guide[Cosmic.Guide]
  Places[Cosmic.Places]
  Interaction[Cosmic.Interaction]
  Content[Cosmic.Content]
  Env[Cosmic.Environment]
  Input[Cosmic.Input]
  Sim[Cosmic.Simulation]
  Audio[Cosmic.Audio]
  Render[Cosmic.Rendering]
  Platform[Cosmic.Platform]
  Core[Cosmic.Core]
  Astro[ThirdParty.AstronomyEngine]
  App --> UI & Guide & Places & Env & Platform
  UI --> Places & Interaction & Audio & Core
  Guide --> Core
  Places --> Interaction & Content & Audio & Env
  Interaction --> Input
  Content --> Sim & Render
  Env --> Platform
  Input --> Platform
  Sim --> Core & Astro
  Audio --> Core
  Render --> Core
  Platform --> Core
```

- The diagram shows the main edges; asmdef references are not transitive, so the actual rule is: **an assembly may reference any
  assembly in a lower layer, never one in the same or a higher layer** (layers top to bottom: App · UI, Guide · Places ·
  Interaction, Content, Environment · Input, Simulation, Audio, Rendering · Platform · Core). FX-ARC-04 checks that rule.
- `Cosmic.Guide` depends only on `Core`: it drives the app through `IAppCommands` (go to place, focus body, set time, toggle
  labels) and reads `IAppContext` (current place, selected body, sim time), both declared in `Core` and implemented in `App`.
  This replaces today's `IHost` with the same intent and a tested contract.
- Every runtime assembly has `Cosmic.<X>.Tests.EditMode` and, where it touches scenes, `Cosmic.<X>.Tests.PlayMode`.
- **Migration step 0** (R4-P1): before the split, all runtime code moves into one `Cosmic.Game` assembly plus `Cosmic.Game.Editor`.
  That alone makes it testable (test assemblies can reference it). The layered split then happens feature by feature.

## 4. Runtime architecture

### 4.1 Boot and composition

- `Boot.unity` (build index 0) holds one `AppRoot` that creates the services and the `AppStateMachine`, then loads `Core.unity`
  additively (camera rig, XR origin, UI root, audio) and the Intro.
- **Recommendation: a hand-written composition root** (about 200 lines: `AppRoot` constructs plain C# services with constructor
  injection and hands them to scene components through one `Initialize(...)` call per component). It is the "less is more"
  option: no library, nothing hidden, easy for agents to follow. **VContainer (MIT)** is the alternative if the wiring grows past
  what one file can hold; it supports parent scopes for additive scenes (`LifetimeScope.EnqueueParent`), but its IL2CPP/Quest
  behaviour (code stripping, `link.xml`) is unverified for this project and would need a spike.
- Plain C# services (no MonoBehaviour) wherever no scene object is needed: `SimClock`, `PlaceCatalog`, `SettingsStore`,
  `GuideSession`, `AudioService`, `SelectionModel`. MonoBehaviours receive services through injection, never by looking them up.

### 4.2 App state machine

```mermaid
stateDiagram-v2
  [*] --> Boot
  Boot --> Intro : services ready
  Boot --> Explore : quick-start (desktop dev / returning user)
  Intro --> Explore : Earth placed + first place loaded
  Intro --> Explore : intro failure or timeout (notice, fall back to the galaxy)
  Explore --> Transition : go to place
  Transition --> Explore : place framed
  Transition --> Explore : failure or timeout (notice shown, previous place kept)
  Explore --> Paused : palm pause / headset off / app focus lost
  Intro --> Paused : headset off / focus lost
  Transition --> Paused : headset off / focus lost (load continues)
  Paused --> Explore : resume
  Paused --> Intro : resume during intro
```

Every state change raises `AppStateChanged`; UI, audio, guide and input listen. Every state that waits on something (Intro,
Transition) has a failure and a timeout edge, so the app can never stay in a state where nothing responds (today's
`IntroRunning` stall).

### 4.3 Core services and their events

| Service | Owns | Key events |
|---|---|---|
| `PlaceDirector` | loading, framing and switching places | `PlaceChanging`, `PlaceChanged`, `PlaceFailed` |
| `SelectionModel` | the pulled/selected body | `SelectionChanged` |
| `SimClock` | simulated time, rate, pause | `SimTimeChanged` (throttled) |
| `Ephemeris` | positions from Astronomy Engine + baked moon tables | — (pull model, called on `SimTimeChanged`) |
| `EnvironmentService` | passthrough / dimmed / space | `EnvironmentChanged` |
| `SettingsStore` | persisted settings (labels, text size, mic, volume) | `SettingChanged` |
| `GuideSession` | Realtime connection, tools, transcripts | `GuideStateChanged`, `TranscriptAppended` |
| `DeviceProfile` | Quest vs desktop, refresh rate, permissions | `RecenterRequested`, `FocusChanged` |
| `NoticeService` | user-facing notices independent of the shell | `NoticeRaised` |

### 4.4 Interaction

Kept: `Pointer` (was `GEPointer`) and `Interactable` (was `GEInteractable`) with hierarchy bubbling; `Pull` (was `ForceSolver`,
same five states) publishing to `SelectionModel` instead of a static event; `Manipulation` (was `ManipulationHandler`).
New: an `InputModeService` that owns the active action maps per UI layer (Unity's equivalent of input mapping contexts).

### 4.5 Rendering rules

Built-in RP until the R8 gate decides otherwise. Every shader: stereo macros, no geometry shaders, shader model ≤ 4.5.
Every `DrawProcedural`/`DrawMeshInstanced` path: correct instancing for Single Pass Instanced — whether BiRP already applies the
multiplier is measured first (the open [TERM] row next to CS-118); adding `SetInstanceMultiplier` blindly could double the
instance count. A static check in `tools/checks` fails the build on a shader without macros and only warns on draw-call sites
until that measurement exists.

### 4.6 Content pipeline

- Definitions in `Data/` (ScriptableObjects). Builders in `<Feature>/Editor` read `Authoring/` inputs and write `Prefabs/` and
  `Data/`. A builder is either **retired** after a final bake (its output becomes source) or **kept** and covered by an EditMode
  test that rebuilds into a temp folder and diffs.
- Direct references and additive scenes stay. Addressables are **not** needed while the APK stays well under the store limit
  (last build ≈ 112 MB); revisit only if size or load time demand it.
- Import policy (R3): Android override on every texture (ASTC 6×6, max 2048, hero 4096 desktop only), music Streaming, VO mono
  16-bit Vorbis, UI SFX Decompress On Load, no source file above 4096 px in `Assets/`.

## 5. UI architecture (detail in `03_UIUX_SPEC.md`)

- **Technology: uGUI + TextMeshPro, kept.** UI Toolkit world space is maturing in XRI 3.4-3.7 and Unity recommends it for VR in
  6.6+, but XRI 7 (Unity 7) changes its API again. Re-evaluate together with the Unity 7 / URP move (R8), not before.
- **One `UIStack`** with layers HUD → Panel → Modal → Notice. The top layer owns input and Back (Esc, B button, palm gesture).
- **Presenters:** `WorldSpacePresenter` (headset: summoned in front, world-locked, recenter-aware) and `ScreenSpacePresenter`
  (desktop). Panels never know which one shows them.
- **View-models:** each panel binds to a read-model fed by service events (MVP). No panel reaches into another panel.
- **Generated, not hand-edited:** the UI builders stay the source of truth, rebuilt from tokens.

## 6. Agent and tooling architecture

| Layer | Target |
|---|---|
| Rules | `AGENTS.md` canonical; `CLAUDE.md` imports it; Codex reads it. Critical rules at the top (survive compaction). |
| Skills | 9 project skills in `.agents/skills` (§2), portable frontmatter, version-stamped (`compatibility: Unity 6000.6.0f1, OpenXR 1.18, XRI 3.6`) |
| Permissions | `.claude/settings.json`: deny `git push --force`, deny edits to `ProjectSettings/` outside `Quest3ProjectSetup` tickets, ask for device-mutating metavr commands, allow read-only metavr and docs tools |
| Hooks | `PreToolUse` on Edit/Write of `.cs`: block `UnityEngine.Input`, `GetInstanceID`, `CompilePlayerScripts`; `PreToolUse` on `Agent` with `unity-editor`: take a lock; `SubagentStop`: release; `SessionStart`: clear stale locks |
| Editor bridge | Unity CLI 1.3.x + `com.unity.pipeline` (shell commands preferred over MCP; `unity command test run` against the open editor, `unity test` only in CI); `tools/unity/` wrappers |
| Device bridge | `metavr` 1.11.0 pinned, terminal session only, through `quest-operator` |
| Checks | `tools/checks/` runnable in the cloud session: banned APIs, stereo macros, Find* budget, asset graph, docs links |
| CI | GitHub Actions: static checks always; GameCI tests and Android build once a Unity licence secret exists |

## 7. Current → target mapping (where everything goes)

| Today | Target | Action |
|---|---|---|
| `scripts/XR/GEPointer`, `GEInteractable`, `GEInputEvents`, `GEButton`, `PressEdge` | `Input/Runtime` | move, rename `GE*` prefix |
| `scripts/XR/DesktopMouseInput`, `DesktopCameraRig`, `DesktopShortcuts` | `Input/Runtime/Desktop` | move |
| `scripts/XR/XRInputRig`, `PalmPause`, `HandLook`, `PokeSupport` | `Input/Runtime/XR` | move |
| `scripts/XR/ManipulationHandler`, `ManipulationPointerRouter`, `solver_scripts/*` | `Interaction/Runtime` | move; static `StateChanged` → `SelectionModel` |
| `experience/ExperienceDirector`, `IntroGate`, `ContentFramer`, `LayoutRig`, `Arrangement`, `FreePlacement*`, `ViewPivot` | `Places/Runtime` | split director into `PlaceDirector` + `AppStateMachine` states |
| `experience/Galaxy*`, `Nebula*`, `CosmicWeb*`, `MoonOrbit`, `MoonLabel`, `BlackHalo`, `StarColor` | `Content/Runtime` | move (Editor-only helpers to `Content/Editor`) |
| `experience/EnvironmentController`, `AmbienceController`, `MusicController`, `Mute` | `Environment`, `Audio` | move |
| `ui2/*` | `UI/Runtime` | split `Ui2Explore` into Rail, Card, Compare presenters; remove legacy polling |
| `menu_scripts/HandMenu` | `UI/Runtime/PalmMenu` | restyle on the UI kit (CS-352) |
| legacy dock, desktop dock, utility window, info panel, galaxy bar, label button, hint cards, switch notice, menu managers, about slate | — | extract remaining duties (CS-350), then delete (CS-351) |
| `Being/*` + `scripts/being/Host` | `Guide/Runtime` + `App` adapter | Realtime 2.x, token client, tool registry |
| root scripts (`GalaxyExplorerManager`, `ViewLoader`, `TransitionManager`, `IntroFlow`, …) | `App`, `Places`, `Content` | fold into AppStateMachine / PlaceDirector; delete what the new flow replaces |
| `build_scripts/Editor/*` | `Platform/Editor` | move |
| `scripts/Editor/*` builders | `<Feature>/Editor` | consolidate (one builder per content type); retire finished ones |
| `data/*`, `scriptable_objects/*` | `Data/*` | move; superseded assets deleted |
| `Textures`, `models`, `materials`, `audio`, `Fonts`, `ui` | `Art/*` | move by domain; delete unreachable |
| `shaders/*` | `Rendering/Shaders` | move; fix last two shaders |
| `scenes/main_scene` + `core_systems_scene` | `Scenes/Boot` + `Scenes/Core` | rebuild around `AppRoot` |
| `external/FlowManager`, `Packages/Layers`, `SpritePlayable`, `timelines/*HL2*` | — | replaced by `AppStateMachine` and the new onboarding |
| `Cosmic/*` | — | harvest (RULES.md principles, Verify walk ideas), then delete |
| `tools/mcp/*` | `tools/unity/*` | rewrite on Unity CLI |

Moves are done with `.meta` files alongside (GUIDs preserved), so script and asset references survive. **Verify, do not
assume:** serialized UnityEvents store assembly-qualified type names (e.g. `prefabs/menu_managers.prefab` holds
`m_TargetAssemblyTypeName: DesktopMenuManager, Assembly-CSharp` four times) and break when a type leaves `Assembly-CSharp`;
each move wave includes a YAML scan for `, Assembly-CSharp` and a fix-up. About 201 hard-coded `"Assets/…"` paths in 49 editor
files also need updating with the asset moves (R4-P6). The terminal session validates each move wave in the editor (compile,
open every build scene additively, run the acceptance walk).
