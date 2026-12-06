# R3 · Necessity cut and hygiene: keep only what the product needs

**Goal.** Remove everything the build never reaches, everything that breaks our branding or licence rules, and everything that
duplicates something else; then fix import settings so what remains is lean on the device. Done in tiers so nothing is deleted
before the code that still depends on it is gone.

| | |
|---|---|
| Lead | Principal engineer (cloud, with `asset_graph.py` proof) · terminal operator verifies in the editor |
| Depends on | R1-P1-04 (asset graph tool) for every tier; G5 for Tier B; R4-P5 for Tier C |
| Unlocks | R4-P6 (asset reorganisation on a smaller set), smaller clone, faster imports and builds |
| Exit gate | none of its own; contributes to G7 |

**Safety rule for every deletion ticket:** (1) tag `archive/pre-rework` once before the first deletion; (2) attach the
`asset_graph.py` report showing zero reachable dependants; (3) grep the codebase (Editor code included) for every deleted type
name and file name: the GUID graph cannot see C# type references, `AddComponent<T>`, `Shader.Find` or `Resources.Load` strings;
(4) the terminal compiles (`unity recompile` exit 0), opens every build scene **additively or after saving, never Single mode on a
dirty scene**, and runs the acceptance walk (FX-QA-04) — until R1-P2 exists, the existing `AppCheck` (UI 2.0 off) plus
`Ui2SelfCheck` stand in; (5) one commit per group so any group can be reverted alone.

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Tier A: zero-build-impact deletions | CC + TERM verify | M | R1-P1-04 |
| P2 | Docs and process consolidation | CC | M | — (P2-04 waits for P4) |
| P3 | Import settings | TERM + CC tooling | M | R2-P1 |
| P4 | Repository storage decision | OWNER | S | — |
| P5 | Tier B: legacy UI and HoloLens leftovers | CC + TERM verify | M | G5 (R4-P3), R4-P3-05 (licence page moved) |
| P6 | Tier C: parked rework and replaced third-party | CC + TERM verify | M | R4-P5 |

### P1 · Tier A (≈ 310 MB inside `Assets/` + 18.9 MB `Documentation/`, zero reachable dependants)
`Assets/Cosmic` (70.6 MB) is Tier C (P6), not Tier A.
| Ticket | Delete | Size | Reason |
|---|---|---|---|
| R3-P1-01 | `models/*.fbm/` (5 folders) | 76 MB | FBX texture extractions, unreferenced |
| R3-P1-02 | `Textures/uranus_normal`, `uranus_diffuse_specular`, `jupiter_diffuse_specular`, `jupiter_normal` + `materials/uranus_material`, `jupiter_material` | 120 MB | only dead materials reference them |
| R3-P1-03 | `data/nebula_volumes/nebula_volume_{orion,pillars,trumpler14,homunculus,helix,ngc1501,crab}.asset` + 7 materials | 44 MB | superseded bake (builder writes `_stars/_clouds/_dust`) |
| R3-P1-04 | duplicates: `general_normal_texture.tga`, 8 duplicated design PNGs (the `.fbm` copies go with R3-P1-01) | ~24 MB | byte-identical copies |
| R3-P1-05 | nebula card system: `shaders/nebula_card_shader` + 28 materials | small | unreachable |
| R3-P1-06 | 15 dev/prototype scenes (`development_scenes`, `nebula_scenes`, `working_scenes`, `onboarding_sprites_scene`, `projector_poi_prototype`) + scripts attached only there (`ForceTractorShaderTester`, `VisualProjector`, `Bloom`, `FreeLook`, `NebulaScenePanel`, `NebulaSky`) **+ `Editor/NebulaSceneBuilder.cs`**, which adds those components by type (it would no longer compile); drop `bloom_shader` from GraphicsSettings' always-included list | small | not in build; history keeps them |
| R3-P1-07 | `prefabs/generated_bodies/*`, `Assets/3DTile.glb`, 9 HoloLens-era FBX, 12 POI magic-window / text-card materials, holographic button materials | ~3 MB | unreachable |
| R3-P1-08 | unreachable VO and transition clips (`vo_intro_09_hololens_*`, `vo_intro_09_vr`, `vo_intro_10`, `ui_transition_to_galaxy_moving*`, `ambience_earth_close_up`) | 14.8 MB | unreachable |
| R3-P1-09 | 5 Segoe UI SDF weights + `selawkl` | 3.3 MB | unreachable; Segoe is a licence problem |
| R3-P1-10 | `Textures/app_icons/store_icons/GE_*` (14), `Documentation/` (18.9 MB) | 19.7 MB | reference-app branding (forbidden by our rules) |
| R3-P1-11 | XRI sample demo content (`HandsDemoScene`, `DemoScene`, lightmaps, climb/teleport/tutorial prefabs, 24 scripts) | 24.5 MB | unreachable; the 65 used files stay |
| R3-P1-12 | `tools/cutover/*` | small | stale (749 of 1,097 paths exist) |
| R3-P1-13 | `ProjectSettings` `preloadedAssets` (45 upstream entries incl. a scene) | — | forces startup loads; adds 3 files of reachability |
| R3-P1-14 | FlowManager editor PNGs out of runtime `Resources` | 0.1 MB | ship by mistake |
| R3-P1-15 | packages with no usage: `2d.tilemap`, `ai.navigation`, `multiplayer.center`, `2d.sprite` (verify), unused built-in modules | — | smaller build, faster import |
| R3-P1-16 | orphaned `scenes/core_systems_scene/LightingData.asset` + reflection probe copies (scene points at a missing GUID) | small | fix the lighting reference, keep one |

### P2 · Docs and process consolidation
- **R3-P2-01** `docs/README.md` index; merge `TECHNICAL_OVERVIEW.md` + `SYSTEM_OVERVIEW.md` → `docs/architecture/OVERVIEW.md`.
- **R3-P2-02** Split `BACKLOG.md` (414 KB): active phases stay; closed phases move to `docs/process/backlog_archive/`.
- **R3-P2-03** Archive superseded plans (`COSMIC_SIMULATION_XR_ROADMAP.md`, `ROADMAP_HAND_TRACKING.md`, `SIMULATION_GUIDE.md`) under
  `docs/archive/` with a pointer to `docs/rework/`.
- **R3-P2-04** `docs/design/`: keep specs, tokens and the current screens; move zips and exploration images to the art store
  decided in P4; one copy of the product-vision skill (`.agents/skills`).
- **R3-P2-05** Slim `CLAUDE.md` once `AGENTS.md` exists (R0-P1-01).

### P3 · Import settings (biggest lever for APK size and memory)
- **R3-P3-01** Android override on every texture: ASTC 6×6 (normals 5×5 if banding), max 2048, hero 4096 desktop only;
  mipmaps on for 3D, off for UI. 43 large textures have none today.
- **R3-P3-02** POI text cards (13,662 px wide, imported blurry at 2048): replaced by live UI text in R5-P2; until then split.
- **R3-P3-03** Audio: music Streaming; VO force-to-mono, Vorbis ~0.5-0.7, Compressed In Memory; UI SFX Decompress On Load;
  re-export VO sources from 32-bit float to 16-bit.
- **R3-P3-04** Models: read/write off, mesh compression where safe, no embedded materials.
- **R3-P3-05** An EditMode test that fails on a texture without an Android override or a music clip not Streaming.
- **Exit (all tiers):** `asset_graph.py` reports zero unreachable first-party files outside `Authoring/`; FX-QA-04 green after each
  tier; APK size recorded in the run file.

### P4 · Repository storage (owner decision)
Options: (a) Git LFS for new binaries from now on (no history rewrite); (b) source art > 2048 px kept outside the repo (art store)
and only import-size copies inside `Assets/`; (c) LFS migration with history rewrite (fast clones, but force-push to a shared
`main` and every clone re-fetches). **Recommendation: (a) + (b)**, no history rewrite.

### P5 · Tier B (after the legacy UI extraction and the owner's headset walkthrough, G5)
- **R3-P5-01** Legacy UI code: `DockController`, `DesktopDock`, `DockPopup`, `DockTile`, `GalaxyBar`, `UtilityWindow`,
  `MicrophoneRow`, `InfoPanel`, `LabelButton`, `HintCards`, `HintCardSet`, `SwitchNotice`, menu managers, `ToolPanel`,
  `UiWorldPreview`, `PlanetPreviewController`, `AboutSlate`, `Hyperlink` (≈ 6.9k lines) + their 13+ prefabs.
- **R3-P5-02** Editor side: `AppCheck`, `DesktopDockBuilder`, `GalaxyBarBuilder`, `HintCardBuilder`, `LegacyMenuCleanup`,
  `UiPrefabBuilder` (after `Ui2Kit` stops using its font) ≈ 2.6k lines.
- **R3-P5-03** `MouseInputEventRouter` stripped from 16 prefabs, then deleted (CS-369).
- **R3-P5-04** HoloLens-era onboarding: 3 timelines, `onboarding_*_hl2` prefabs, `SpritePlayable`, `timeline` package if unused.
- **R3-P5-05** Re-run `asset_graph.py`: delete everything that became unreachable.

### P6 · Tier C (after harvest and replacements)
- **R3-P6-01** `Assets/Cosmic` (292 files) and `tools/mcp/rework/` after R4-P5 harvests what is worth keeping.
- **R3-P6-02** `external/FlowManager` and `Assets/Packages/Layers` once `AppStateMachine` replaces them (R4-P2).
- **R3-P6-03** `third_party/mrtk_assets` once its 15 materials use a project shader (port in R4-P6).
- **R3-P6-04** Copy the 78 used sample files into `ThirdParty/XRHandVisuals/`, then remove the package samples.
