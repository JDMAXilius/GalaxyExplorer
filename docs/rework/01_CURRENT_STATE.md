# 01 · Current state: what the project holds today

*Rework programme, document 1 of 6. Measured on 6 Dec 2026 at the last project commit (`d82f5bc`, 15 Oct 2026) plus
the research commits since. Sources: `research_notes/Agent tools usage and project rework/project_inventory_and_necessity.md`
(GUID reference graph from the six build scenes) and `research_notes/Unity XR agent skills rework plan/project_state_and_gaps.md`
(code debt and open defects). Every number below is measured unless marked "inference".*

## 1. The verdict in one table

| Area | Today | Necessary for the shipped app | Verdict |
|---|---|---|---|
| Asset files under `Assets/` | 2,134 files, 2.0 GB | 1,193 files (1.65 GB) reachable from the build | 941 files (379 MB) are unreachable: delete or archive |
| C# outside samples | 349 files, 75,052 lines | about 30k runtime lines genuinely used once legacy UI goes | Restructure into feature assemblies; delete dead and parked code |
| Runtime scripts that ship | 218 files, about 39k lines | about 32k after the legacy UI (6.9k lines) is removed | Legacy UI still ships: extract its last duties, then delete |
| Editor scripts | 75 files, 27.5k lines (37% of all code) | builders still needed to regenerate content | Consolidate about 30 one-off builders; delete the ones whose output is final |
| Parked rework `Assets/Cosmic` | 292 files, 70.6 MB, 12.6k lines | none (zero reachable, gated by `COSMIC_REWORK`) | Harvest the good ideas, then delete |
| Tests and CI | Test Framework installed, zero tests, no CI | the rework cannot be done safely without them | Build a safety net first (Roadmap R1) |
| Device evidence | no measured frame rate, empty `docs/release/runs/` | every claim about Quest needs a device run | Measure first (Roadmap R2) |
| Docs | 133 files, 116 MB (`BACKLOG.md` 414 KB) | about 15 living documents | Consolidate; move design dumps out |
| Repository | 2.1 GB tree + 1.1 GB `.git`, no LFS | source art at 4096 px imported at 2048 | Decide LFS / external art store |

## 2. Visual structure today, with a necessity tag on every node

Legend: **K** keep (necessary) · **M** keep but move/rename in the target layout · **R** rework (necessary but must change) ·
**X** delete (unreachable or forbidden) · **G** delete after a gate (legacy UI cutover, rework harvest) · **?** owner decision.

```
GalaxyExplorer/                                    2.1 GB working tree, 1.1 GB .git, shallow clone
├── CLAUDE.md                                      R  becomes thin; canonical rules move to AGENTS.md
├── README.md · SECURITY.md · License.txt          K
├── GalaxyExplorer.slnx                            M  rename with the product
├── .claude/
│   ├── agents/ (8)                                R  fix drift (unity-editor still says "recreate the relay client")
│   └── skills/product-vision-discovery/           M  byte-duplicate of .agents/skills copy: make one canonical
├── .agents/skills/product-vision-discovery/       K  canonical portable copy (Codex reads it; Claude Code does not)
├── Documentation/ (53 files, 18.9 MB)             X  upstream Galaxy Explorer docs; uses the reference app's name (forbidden)
├── docs/ (133 files, 116 MB)
│   ├── BACKLOG.md (414 KB, 2,107 lines)           R  split: active backlog + archive of closed phases
│   ├── TECHNICAL_OVERVIEW.md · SYSTEM_OVERVIEW.md R  overlap: merge into architecture/OVERVIEW.md
│   ├── COSMIC_SIMULATION_XR_ROADMAP.md            R  superseded by docs/rework/ roadmaps
│   ├── GDD.md · decisions.md · COSMIC_BEING.md    K
│   ├── CODE_AUDIT.md · SHADER_STEREO_AUDIT.md     M  move under architecture/audits/
│   ├── ROADMAP_HAND_TRACKING.md · SIMULATION_GUIDE.md  M  historical; archive
│   ├── release/ (6 docs + empty runs/)            K  runs/ finally gets filled by R2
│   ├── design/ (98 files, 115 MB: zips, 73 images, 8 duplicated)  X/M  keep specs and tokens; images to LFS or external
│   ├── research/ · copy/ · store/ · ui/           K
├── tools/
│   ├── mcp/ (relay client, compile.ps1, smoke.cs) R  replaced by Unity CLI wrappers (R0)
│   ├── mcp/rework/ (30 files)                     G  belongs to the parked rework
│   ├── cutover/delete.txt · keep.txt              X  stale: 749 of 1,097 paths still exist
│   └── parity/ · moons/                           K
├── research_notes/ · reports/                     K  research record
├── Packages/manifest.json                         R  remove unused packages (§5)
├── ProjectSettings/                               R  drop 45 upstream preloadedAssets; explicit refresh rate
└── Assets/ (2,134 files, 2.0 GB)
    ├── scenes/ (25 .unity)
    │   ├── main_scene · core_systems_scene        R  becomes Boot + Core (App state machine)
    │   ├── intro_scenes/intro_earth_placement     K
    │   ├── view_scenes/ galaxy · solar_system · galactic_center   K
    │   ├── development_scenes/ (4) · nebula_scenes/ (7) · working_scenes/ (2)  X  not in build; archive by git tag
    │   └── onboarding_sprites_scene · projector_poi_prototype      X
    ├── scripts/ (263 files)                       → all R/M: becomes Assets/_Project/<Feature>/Runtime
    │   ├── (root, 100 .cs, 11.3k lines)           R  inherited core: 86 attached, 9 code-live, 5 dead
    │   │     dead: ForceTractorShaderTester, VisualProjector, GEGameObjectExtensions, LegalNotices*(after About port)
    │   │     MouseInputEventRouter (empty; CS-369: 18 components on 15 prefabs)  G  strip from prefabs, delete
    │   ├── XR/ (23, 3.9k)                         M  → Input + Interaction (GEPointer layer, desktop trio, PressEdge)
    │   ├── experience/ (53, 15.4k)                R  → Places, Content, Environment, UI; legacy dock classes G
    │   │     ExperienceDirector 1,153 lines · DockController 1,125 · growing back after splits
    │   ├── ui2/ (14 runtime + 4 editor)           R  → UI (Ui2Explore 1,162 lines; still polls legacy panels every 0.2 s)
    │   ├── menu_scripts/ (6)                      G  menu managers are legacy; HandMenu → UI.PalmMenu
    │   ├── solver_scripts/ (4, ForceSolver 836)   M  → Interaction.Pull
    │   ├── AudioService/ (6) · Pools/ (2)         M  → Audio, Core
    │   ├── intro_scripts/ (4 + editor)            M  → Places.Intro
    │   ├── being/Host.cs                          M  → Guide adapter
    │   └── Editor/ (43, 17.7k)                    R  ~30 builders: consolidate or retire after final bake
    ├── Being/ (Cosmic.Companion, 12 .cs)          R  → Guide (Realtime 2.x, tokens, tools, barge-in)
    ├── Cosmic/ (292 files, 70.6 MB, 12.6k lines, gated)  G  harvest rules/patterns, then delete
    ├── build_scripts/Editor/ (6)                  M  → Platform/Editor (Quest3ProjectSetup stays the single source of player settings)
    ├── prefabs/ (84)                              R  legacy UI prefabs G; poi_* K; generated_bodies/ (7) X
    ├── data/ (103, 153 MB)                        M  → Data/ ; 7 unsuffixed nebula volumes (44 MB) X
    ├── scriptable_objects/ (StarsData 23 MB, AudioServiceProfile, hint_cards)  M
    ├── shaders/ (54 + 6 cginc)                    M  → Rendering/Shaders; nebula_card_shader X; 2 shaders still lack stereo macros
    ├── materials/ (238)                           M  65 unreachable X (nebula cards, poi magic window, holographic buttons)
    ├── Textures/ (188, 1.1 GB)                    R  41 loose 4096-px TGAs; 4 dead uranus/jupiter TGAs (120 MB) X;
    │                                                 duplicate general_normal_texture X; text cards 13,662 px wide R
    ├── models/ (71, 249 MB)                       M  5 .fbm extraction folders (76 MB) X; 9 HoloLens-era FBX X
    ├── audio/ (120, 288 MB)                       R  imports: all Vorbis q1.0, 76 Decompress-On-Load, VO sources 32-bit float
    ├── ui/ (photos, thumbnails, figma)            M  → Art/UI
    ├── Fonts/ (11 SDF)                            R  5 Segoe weights + selawkl X (licence); seguisb in use ?
    ├── animations/ · animation_controllers/ · timelines/ (3 HL2 onboarding)  G  HL2-era onboarding
    ├── external/FlowManager/                      G  upstream intro flow; replaced by App state machine; editor PNGs ship by mistake
    ├── Packages/Layers.1.0.7285/ (LayerCompositor) G  in every build scene; .gitignore'd but force-tracked
    ├── SpritePlayable/                            G  only serves HL2 onboarding timelines
    ├── third_party/mrtk_assets/                   ?  MRTK Standard shader used by 15 live materials: port or keep
    ├── Samples/XR Interaction Toolkit (328, 29 MB) R  only 65 files used (hand visuals); demo scenes X
    ├── Samples/XR Hands (23)                      R  13 used
    ├── TextMesh Pro/ · XR/ · XRI/ · Resources/    K  Unity-managed
    ├── _sources/CREDITS.md                        K
    ├── 3DTile.glb (2.3 MB, unreferenced)          X
    └── csc.rsp (-nowarn:0649, global suppression)  K  review whether the suppression is still wanted
```

## 3. Code today: how it is wired

- **One assembly does almost everything.** Everything outside `Assets/Being` and the gated `Assets/Cosmic` compiles into
  `Assembly-CSharp`. Test assemblies cannot reference `Assembly-CSharp`, which is why no tests exist (`unity_cli_tests_ci.md` §3).
- **Global state:** 18 static `Instance` singletons, 77 runtime `FindObjectOfType`/`Find*` sites (the October audit targeted
  under 10), 99 `Update`-family methods.
- **Three UI stacks run at once:** legacy dock, desktop HUD, UI 2.0 shell. `Ui2Shell.LateUpdate` hides the legacy docks every
  frame and `Ui2Explore` polls legacy panels on a 0.2 s `InvokeRepeating`.
- **God classes growing back:** `Ui2Explore` 1,162, `ExperienceDirector` 1,153, `DockController` 1,125, `HintCards` 1,024 lines.
- **App flow is implicit:** intro, switching and pause are flags spread across `IntroGate`, `ExperienceDirector`, `TransitionManager`
  and `FlowManager`. CLAUDE.md documents a silent stall (`ExperienceDirector.IntroRunning`) caused by exactly this.
- **Good parts worth keeping:** the one-path input layer (`GEPointer`/`GEInteractable`), the `ForceSolver` state machine,
  `ScriptableObject` content, the builders-as-source-of-truth discipline, `Quest3ProjectSetup`, the `IHost` boundary around the guide.

## 4. Platform today

| Item | Value |
|---|---|
| Unity | 6000.6.0f1, Built-in Render Pipeline (deprecated from Unity 6.5, supported through the 6.7 LTS line) |
| XR | OpenXR 1.18, Unity OpenXR Meta 2.6.1, XRI 3.6.0 (3.7.0 released), XR Hands 1.9.0, AR Foundation 6.6.2 (drives passthrough) |
| Input | Input System 1.20.0 only (`UnityEngine.Input` throws) |
| Android | IL2CPP, ARM64, Vulkan, API 32-34, Single Pass Instanced; Link is Multi Pass |
| Frame rate | nothing requests a refresh rate or foveation level; documented budget 72 Hz, ≥ 60 fps, ≤ 150 draw calls |
| Guide | OpenAI Realtime over raw WebSocket, model `gpt-realtime` (**shutdown announced for 2027-01-20**); key would ship in the APK (CS-313 open) |
| Editor automation | Windows relay from `com.unity.ai.assistant 2.19.0-pre.2`, now **deprecated** in favour of the Unity CLI |

## 5. Packages

| Package | Status | Verdict |
|---|---|---|
| inputsystem, ugui/TMP, XR Management, OpenXR, Meta OpenXR, XR Hands, XRI, AR Foundation | used | K (XRI → 3.7.x in R8) |
| timeline | only the 3 HL2 onboarding timelines | G with the HL2 onboarding |
| shadergraph | one sample hand-visual graph | K while hand visuals use it |
| ai.assistant 2.19.0-pre.2 | provides the deprecated relay | X after the Unity CLI migration (R0) |
| test-framework (built in) | unused today | K, becomes central (R1) |
| 2d.tilemap, ai.navigation, multiplayer.center, 2d.sprite (probably), many built-in modules | no usage found | X |

## 6. Open defects that the rework must close (from the backlog)

- Quest readiness CS-371 to CS-380: done in code, **never run on the device** (CS-372, CS-382, CS-384 todo).
- CS-386: over Link every second editor Play fails with OpenXR errors.
- Stereo: `screen_compose_shader`, `screen_clear_shader` lack macros; four `DrawProcedural` sites lack `SetInstanceMultiplier`
  (CS-118); per-eye check CS-095 open.
- UI 2.0 cutover U2-P10 in progress; CS-350/CS-351 (extract and delete legacy UI) waiting.
- Guide: key in APK (CS-313), IL2CPP WebSocket unconfirmed (CS-179), barge-in incomplete, model retiring.
- 98 `todo`, 21 `doing`, 43 rows "not run" or "unverified".
