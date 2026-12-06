# Cosmic Simulation XR: file and asset inventory, reference graph and necessity classification (HEAD a780366, 6 Dec 2026)

Scope and method. This is a read-only audit of `/home/user/GalaxyExplorer`. The clone is shallow: 116 commits are visible and the oldest is `71c0b27` (2026-10-06), so "last changed 2026-10-06" means "on or before 6 Oct". Nothing was compiled and Unity was not run. All measurements come from Python scripts run with `python3 -I`, kept outside the repo in the session scratchpad: `tree.py`, `graph.py` (GUID graph and reachability), `scripts.py` (C# classification), `assets.py`, `tex.py` and `dup.py`. Paths are relative to the repo root. **Measured** means a script or command produced the number. **Inference** means it is my reading of those numbers. This builds on `research_notes/Unity XR agent skills rework plan/project_state_and_gaps.md`, which covers code debt, open defects, tests and agent assets, and does not repeat it.

How the reachability model works (applies to every section). Every `*.meta` under `Assets/` gives one `guid → path` mapping (all non-meta files are mapped). An edge runs from file A to file B when A, or A's `.meta`, contains `guid: <B>`, or an asmdef contains `GUID:<B>`. The roots are:
- the 6 **enabled** scenes in `ProjectSettings/EditorBuildSettings.asset`;
- every file in a non-Editor `Resources/` folder (25 files);
- every asset referenced from `ProjectSettings/*.asset`, which comes to 55:
  - 46 from `ProjectSettings.asset`: the VR splash plus 45 `preloadedAssets`;
  - 6 from `GraphicsSettings.asset`: always-included shaders and the preloaded shader-variant collection;
  - 3 XR config objects from `EditorBuildSettings.asset`.

Reachable means transitively reachable from those roots.

## 1. Visual structure: tree, counts, sizes, largest files

### Takeaway
The working tree is 2.1 GB in 2,426 non-meta files (4,843 tracked files including metas), and `.git` adds 1.1 GB. `Assets/` is 2.0 GB. Of that, 1.1 GB is 41 loose `.tga`/`.png`/`.jpg` planet textures at the root of `Assets/Textures`: 47 TGAs account for 956 MB on their own. Audio is 288 MB, models 249 MB, and baked point and volume data 153 MB (`data/`) plus 71 MB (`Cosmic/`). Code is about 2 MB. Documentation is 135 MB, of which 115 MB is design images and zips.

### Cited Findings
- Totals (measured with `du`, `git ls-files | wc -l` and `tree.py`). Repo excluding `.git`: 2.2 GB on disk, 2,426 non-meta files. `.git`: 1.1 GB. 4,843 tracked files. `git rev-parse --is-shallow-repository` returns `true`. No LFS is configured: `.gitattributes` marks binaries as `binary` but has no `filter=lfs` entries — [.gitattributes](.gitattributes)
- Tree, with file counts excluding `.meta` and `du`-style sizes. Under `Assets/`, only subfolders of 200 KB or more are shown below the second level. Source: `tree.py`.
```
Assets/  [2134 files, 2.0G]
  Textures/  [188 files, 1.1G]   (71 loose files at root = ~1.1G; 41 .tga; subfolders below)
    poi_text_card_textures/ [22, 20.7M]  poi_content_textures/ [15, 18.6M]  nebulae/ [16, 8.1M]
    galaxies/ [6, 3.8M]  poi_ui_textures/ [13, 3.5M]  moons/ [16, 1.7M]  app_icons/ [15, 0.8M]  about_slate_textures/ [1, 0.4M]
  audio/  [120 files, 287.8M]
    vo_audio_clips/ [73, 144.9M]  ambience_audio_clips/ [12, 66.5M]  music_audio_clips/ [3, 65.0M]
    ui_audio_clips/ [24, 9.3M]  sfx_audio_clips/ [3, 1.7M]  being/ [1, 0.3M]
  models/  [71 files, 248.6M]
    jupiter_planet_cloud_model.fbm/ [1, 64.0M]  callisto_jupiter_moon_model.fbm/ [1, 3.9M]  asteroids_baked_meshes/ [3, 3.4M]
    titan_saturn_moon_model.fbm/ [1, 2.9M]  jupiter_planet_model.fbm/ [1, 2.7M]  phobos_mars_moon_model.fbm/ [1, 2.6M]
    intro_models/ [4, 1.2M]  moon_shapes/ [4, 0.2M]   (+ ~42 FBX at root incl. jupiter_planet_cloud_model.fbx 88.2M)
  data/  [103 files, 153.3M]   nebula_volumes/ [28, 137.2M]  nebula_fields/ [7, 16.0M]  (+ moons/27, bodies/17, experiences/11, destinations/7, layouts/4, systems/2 small .asset)
  Cosmic/  [292 files, 70.6M]  Data/ [91, 68.7M]  Prefabs/ [130, 1.3M]  Editor/ [15, 0.3M]  (+ Shaders 18, Content 11, UI 9, Core 6, Interaction 4, Audio 2, Being 1, Util 1, Scenes 1, Input 1)
  Samples/  [351 files, 31.1M]  XR Interaction Toolkit/ [328, 29.2M]  XR Hands/ [23, 1.9M]
  scriptable_objects/  [17 files, 23.1M]  star_data_scriptabe_objects/ [15, 23.1M]
  ui/  [105 files, 13.8M]  photos/ [47, 12.2M]  thumbnails/ [7, 1.2M]  figma/ [51, 0.4M]
  prefabs/  [84 files, 9.9M]  poi_prefabs/ [18, 4.3M]  ui2/ [1, 1.7M]  experiences/ [8, 1.6M]  ui/ [9, 0.6M]
  scenes/  [48 files, 6.1M]  view_scenes/ [11, 2.4M]  intro_scenes/ [4, 1.5M]  development_scenes/ [9, 1.0M]  nebula_scenes/ [7, 0.2M]  working_scenes/ [5, 0.2M]  core_systems_scene/ [2, 0.2M]
  Fonts/  [11 files, 6.0M]
  TextMesh Pro/  [37 files, 2.8M]  Resources/ [9, 2.2M]
  scripts/  [263 files, 2.2M]  Editor/ [43, 0.8M]  experience/ [53, 0.6M]  ui2/ [18, 0.2M]  (+ XR 23, AudioService 6, menu_scripts 6, intro_scripts 5, solver_scripts 4, Pools 2, being 1, controller_tracking_scripts 1, root 100 .cs)
  Being/  [25 files, 2.0M]  Data/ [6, 1.9M]
  third_party/mrtk_assets/  [13 files, 0.6M]
  materials/ [238, 0.6M]  animations/ [43, 0.4M]  shaders/ [60, 0.2M]  external/FlowManager [~14, 0.2M]  timelines [3]  animation_controllers [~10]
  XR/ [6]  XRI/ [4]  Resources/ [4]  Packages/Layers.1.0.7285 [3 .cs]  SpritePlayable/ [5 .cs]  build_scripts/ [6 .cs]  _sources/ [7]  Plugins/Editor/Dummy.txt
  3DTile.glb (2.3M, at Assets root)   csc.rsp
docs/  [133 files, 116.0M]  design/ [98, 115.0M]  research/ [5, 0.17M]  release/ [7, 0.12M]  copy/ [7]  store/ [4]  ui/ [1]  + 11 top-level .md
Documentation/  [53 files, 18.9M]  Images/ [43, 18.8M]  + 10 .md (original upstream docs)
tools/  [47 files, 0.34M]  mcp/ [42, 0.18M] (incl. rework/ 30 files)  cutover/ [3, 0.14M]  parity/ [1]  moons/ [1]
.claude/  [11 files, 44K]  agents/ [8]  skills/product-vision-discovery/ [3]
.agents/  [3 files, 22K]  skills/product-vision-discovery/ [3]
research_notes/ [5 files, 0.2M]   reports/ [1 file, 36K]   ProjectSettings/ [29 files, 76K]   Packages/ [2 files, 19K]
```
- The 40 largest files, measured. R means reachable from a build root; `-` means an unreachable Assets file; `n/a` means outside `Assets`. In MB:
  - **88.2 R** `Assets/models/jupiter_planet_cloud_model.fbx`
  - **64.0 −** `models/jupiter_planet_cloud_model.fbm/jupiter_planet_texture_animation_build03.png`
  - **64.0 R** each: `Textures/jupiter_planet_cloud_texture.png`, `earth_normal_emissive_texture.tga`, `earth_diffude_specular_texture.tga`, `earth_clous_normal_alpha_texture.tga`, `clouds_noise_alpha_texture.tga`
  - **32.6 / 32.1 R**: `sagittarius_a_black_hole_ray_marching_accretion_disc_2/1_highres.png`
  - **32.0 R** each: venus normal, diffuse and cloud; sun diffuse; saturn diffuse; pluto normal and diffuse; neptune normal and diffuse; moon diffuse; mercury normal and diffuse; mars normal and diffuse; jupiter_clouds_diffuse_alpha
  - **32.0 −** each: `uranus_normal_texture.tga`, `uranus_diffuse_specular_texture.tga`, `jupiter_diffuse_specular_texture.tga`
  - **24.0 R** `moon_normal_texture.tga`; **24.0 −** `jupiter_normal_texture.tga`
  - **22.8 R** `audio/ambience_audio_clips/ambience_earth_audio_clip.wav`
  - **21.8 / 21.6 / 21.6 R**: `music_audio_clips/bgm_system`, `background_music`, `bgm_galaxy`
  - **16.0 R** `sagittarius_a_..._disc_3_skewed_highres.tga`
  - **15.0 n/a** `docs/design/v2/downloads/Cosmic-UI-V2-Handoff.zip`
  - **12.0 R** `sagittarius_a_black_hole_glow_card_texture.tga`
  - **9.4 −** `ambience_earth_close_up_audio_clip.wav`
  - **8.9 R** `pillars_texture.tga`
  - **8.5 R** `vo_destination_sagittarius_a_audio_clip.wav`
  - **8.4 R** `data/nebula_volumes/nebula_volume_pillars_stars.asset`

  Source: `q1.py`.
- Planet textures are authored at 4096×4096 or 4096×2048, but their import `maxTextureSize` is 2048 for every one except two, which have a 4096 Default and a 2048 Android override. So the repository's size is the cost of the *source* files, not of the build. The last recorded APK was "~112 MB" — [docs/TECHNICAL_OVERVIEW.md L326](docs/TECHNICAL_OVERVIEW.md); `tex.py`.

### Inferences
- About 90% of repository bytes are binary source art that git stores without LFS: 1.1 GB of `.git` for 116 visible commits. A clean "only what is necessary" rework could:
  - drop or downscale the source TGAs: 4096 sources imported at a 2048 cap are wasted bytes unless desktop wants 4096;
  - move source art to LFS or an external store;
  - delete the 115 MB `docs/design` image and zip dump.

  Together those would cut the clone by roughly half.
- Code is a rounding error in size, and its necessity is about maintainability. Sections 3 and 4 below separate the two.

### Gaps
- `.git` history size per path is not measurable in a shallow clone. Past blobs of deleted assets (for example DefaultPlayables and TouchScript) may sit in the 1.1 GB, or may sit before the shallow boundary.

## 2. Reference graph: what the build actually reaches

### Takeaway
1,193 of the 2,134 non-meta files under `Assets/` (1,651.8 MB) are reachable from the build roots. 941 files (378.7 MB) are not. The six build scenes alone reach 1,056 files. Most unreachable bytes fall into five groups:
- the parked rework `Assets/Cosmic` (292 files, 70.6 MB, zero reachable);
- dead source textures (4 uranus/jupiter TGAs, 120 MB, plus FBX `.fbm` extractions, 76 MB);
- 7 superseded nebula volume assets (44 MB);
- unused XRI sample content (24.5 MB);
- development and working scenes.

### Cited Findings
- Build list: scene 0 is `Assets/Cosmic/Scenes/main.unity` with `enabled: 0`. The enabled scenes are `scenes/main_scene`, `scenes/core_systems_scene`, `scenes/intro_scenes/intro_earth_placement_scene`, `scenes/view_scenes/galaxy_view_scene`, `solar_system_view_scene` and `galactic_center_view_scene` — [ProjectSettings/EditorBuildSettings.asset](ProjectSettings/EditorBuildSettings.asset)
- `preloadedAssets` in `ProjectSettings.asset` lists 45 objects, an upstream legacy:
  - 13 `poi_*_prefab`s;
  - about 25 planet and LOD FBX files;
  - asteroid meshes;
  - 2 materials;
  - `stars_small_atlas.tga`;
  - 2 POI text-card PNGs;
  - `milky_way_prefab`;
  - the **scene asset** `solar_system_view_scene.unity`.

  Removing `preloadedAssets` from the roots changes reachability by only 3 files (2.2 MB): `poi_text_card_pillars_texture.png`, `sun_lod1_model.fbx` and `asteroid_belt_baked_0_mesh.asset`. Everything else is reached from scenes anyway — [ProjectSettings/ProjectSettings.asset L153-L198](ProjectSettings/ProjectSettings.asset); measured.
- `GraphicsSettings` always-included shaders: `PreloadedShadersContent.shadervariants`, `bloom_shader`, `cosmic_web_points_shader`, `environment_tint_shader`, `nebula_field_shader` and `nebula_star_shader` — [ProjectSettings/GraphicsSettings.asset](ProjectSettings/GraphicsSettings.asset). `bloom_shader` is only looked up by `Bloom.cs` through `Shader.Find`, and `Bloom.cs` is attached only in the non-build `scenes/nebula_scenes/*` (measured; see §3).
- Reachable versus unreachable by **type** (n, MB, measured):

| type | reachable | unreachable |
|---|---|---|
| texture | 270 / 1047.6 | 78 / 231.5 |
| audio | 114 / 274.0 | 11 / 14.8 |
| data asset (`.asset`) | 151 / 142.9 | 138 / 116.2 |
| model | 55 / 170.6 | 43 / 6.2 (excl. `.fbm` textures) |
| prefab | 100 / 10.2 | 132 / 3.1 |
| scene | 6 / 3.2 | 19 / 2.5 |
| script (.cs) | 177 / 1.1 | 221 / 2.1 (scripts compile regardless — see §3) |
| shader (.shader/.cginc/.hlsl/.shadergraph) | 63 / 0.4 | 59 / 0.9 |
| material | 195 / 0.6 | 183 / 0.4 |
| animation/controller | 43 / 0.4 | 13 / 0.1 |
| timeline | 3 / 0.1 | 0 |
| font file | 1 / 0.3 | 0 |
| presets, asmdefs, svg, md, webm, nuspec, rsp | ~16 small | ~33 small |

- Reachable versus unreachable by **folder** (n / MB, measured, main rows):

| folder | reachable | unreachable |
|---|---|---|
| `Textures` (root) | 55 / 981.8 | 6 / 129.0 |
| `models` | 42 / 167.3 | 1 / 0.1 |
| `models/*.fbm` (5 folders) | 0 | 5 / 76.1 |
| `audio/vo_audio_clips` | 69 / 141.6 | 4 / 3.4 |
| `audio/ambience_audio_clips` | 11 / 57.1 | 1 / 9.4 |
| `audio/music_audio_clips` | 3 / 65.0 | 0 |
| `data/nebula_volumes` | 21 / 93.1 | 7 / 44.1 |
| `data/nebula_fields` | 7 / 16.0 | 0 |
| `Cosmic/*` (all) | **0** | 292 / 70.6 |
| `Samples/XR Interaction Toolkit` | 65 / 4.7 | 263 / 24.5 |
| `Samples/XR Hands` | 13 / 1.9 | 10 / 0.1 |
| `scriptable_objects` (StarsData) | 17 / 23.1 | 0 |
| `Textures/poi_text_card_textures` | 16 / 13.9 | 6 / 6.8 |
| `ui/photos` | 46 / 12.1 | 1 / 0.1 |
| `Fonts` | 5 / 2.7 | 6 / 3.3 |
| `TextMesh Pro` | 15 / 2.6 | 22 / 0.2 |
| `Textures/app_icons` | 1 / 0.0 | 14 / 0.8 |
| `materials` | 173 / 0.5 | 65 / 0.1 |
| `shaders` | 53 / 0.2 | 7 / 0.0 |
| `third_party/mrtk_assets` | 12 / 0.6 | 1 / 0.0 |
| `external/FlowManager` | 6 / 0.1 | 8 / 0.0 |
| `scenes/development_scenes` | 0 | 9 / 1.0 |
| `scenes/nebula_scenes` | 0 | 7 / 0.2 |
| `scenes/working_scenes` | 0 | 5 / 0.2 |
| `prefabs/generated_bodies` | 0 | 7 / 0.0 |
| `Assets` root (`3DTile.glb`, `csc.rsp`) | 0 | 2 / 2.3 |

- Unreachable files of 300 KB or more, outside Samples and Cosmic (measured):
  - `models/jupiter_planet_cloud_model.fbm/jupiter_planet_texture_animation_build03.png` (64 MB). No inbound refs; it is an FBX embedded-texture extraction.
  - `Textures/uranus_normal`, `uranus_diffuse_specular`, `jupiter_diffuse_specular` (32 MB each) and `jupiter_normal` (24 MB) `.tga`. Their only referrers are the unreachable `materials/uranus_material.mat`, `materials/jupiter_material.mat` and `Cosmic/Prefabs/materials/planet_uranus|planet_jupiter.mat`.
  - `audio/ambience_audio_clips/ambience_earth_close_up_audio_clip.wav` (9.4 MB).
  - `Textures/general_normal_texture.tga` (8 MB). This is a byte-identical duplicate of the reachable `generic_normal_texture.tga`.
  - `data/nebula_volumes/nebula_volume_{orion,pillars,trumpler14,homunculus,helix,ngc1501,crab}.asset` (6.3 MB each, 44.1 MB). They have zero inbound GUID refs. The current builder writes `nebula_volume_{id}_{role}.asset` (`_stars`, `_clouds`, `_dust`), so these unsuffixed files are a superseded bake — [Assets/scripts/Editor/NebulaVolumeBuilder.cs L852](Assets/scripts/Editor/NebulaVolumeBuilder.cs).
  - `models/{callisto,titan,jupiter_planet,phobos}*.fbm/*.jpg` (12 MB in total). Two are byte-identical to reachable copies in `Textures/`.
  - `Assets/3DTile.glb` (2.3 MB). No refs, and the manifest has no glTF importer.
  - 6 POI text-card PNGs (6.8 MB).
  - `Textures/nebulae/crab_texture.jpg` (1.2 MB) and `intro_logo_clouds_texture.tga` (1 MB).
  - Upstream HoloLens VO and transition clips: `vo_intro_09_hololens_one`, `vo_intro_09_hololens_two`, `vo_intro_09_vr`, `vo_intro_10`, `ui_transition_to_galaxy_moving(_intro)` (4.6 MB).
  - 6 font SDF assets (3.3 MB): 5 Segoe UI weights (`segoeui`, `segoeuib`, `segoeuil`, `segoeuisl`, `seguibl`) and `selawkl`. Only `seguisb SDF` and 4 Selawik weights are reachable.
  - `Textures/app_icons/store_icons/GE_*` (14 files). These are the original app's store icons.
- Resources roots (always shipped, 25 files):
  - `Resources/{hands/hand_occluder_material.mat, legal/*.txt ×2, ui/icon_dock.png}`
  - `prefabs/ui2/Resources/ui2_shell.prefab` (1.7 MB)
  - `scriptable_objects/Resources/{AudioServiceProfile,hint_cards}.asset`
  - TMP Resources (LiberationSans SDF, EmojiOne, the style sheet, TMP Settings)
  - XR and XRI runtime settings
  - **`external/FlowManager/Resources/*.png` ×5**, which only editor windows load (`FlowEditorWindow.cs` L93-95, `FlowStageEditor.cs` L147-229) but which sit in a non-Editor `Resources` folder and so ship — `q1.py`; [Assets/external/FlowManager/Editor/FlowEditorWindow.cs](Assets/external/FlowManager/Editor/FlowEditorWindow.cs)
- Runtime loading by name or path (outside Editor folders and Samples):
  - `Resources.Load` in `Ui2Shell.cs` L107 (`ui2_shell`), `HandLook.cs` L144, `HandMenu.cs` L116, `AudioService.cs` L32, `HintCardSet.cs` L81, `LegalNotices.cs` L54 and `Cosmic/UI/About.cs` L85-86;
  - `Shader.Find` in `Bloom.cs`, `EnvironmentController.cs` L191, `NebulaStar.cs`, `NebulaField.cs`;
  - `SceneManager.LoadSceneAsync` by name in `ViewLoader.cs` L86 and `LayerCompositor.cs` L204.

  No Addressables and no AssetBundles — grep over `Assets/**/*.cs`.
- Scene lighting: `core_systems_scene.unity` points `m_LightingDataAsset` at GUID `b67e5922…`, which no `.meta` in the repo defines. The local `scenes/core_systems_scene/LightingData.asset` has a different GUID (`23f3c904…`), so the local lighting file and its `ReflectionProbe-0.exr` are orphaned — [Assets/scenes/core_systems_scene.unity L96](Assets/scenes/core_systems_scene.unity); measured.
- Unresolved GUIDs: 233 distinct GUIDs referenced from assets have no `.meta` in `Assets/`. They are package scripts and assets plus built-in resources (`0000000000000000f000…`, `…e000…`). There is no `Library/` folder, so they cannot be attributed to a package by GUID — measured.

### Inferences
- **Necessary, by reachability:** the 6 build scenes and their transitive closure (about 1,190 files). Within that closure, a large part exists only to serve the legacy UI fallback (see §3). Deleting the legacy stack (CS-351) would make a further set of prefabs, materials and sprites unreachable; I did not compute that set (see Gaps).
- **Not necessary for the player** (delete candidates that change nothing in the build, low risk):
  - `Assets/Cosmic` (70.6 MB), once the owner decides, CODE_AUDIT decision 1;
  - the 4 uranus/jupiter TGAs plus their 2 dead materials (120 MB);
  - the 5 `.fbm` folders (76 MB);
  - the 7 unsuffixed nebula volume assets plus 7 `materials/nebula_volumes/*.mat` (44 MB);
  - `general_normal_texture.tga`;
  - `3DTile.glb`;
  - 28 `materials/nebulae/nebula_*_card_N.mat` plus `shaders/nebula_card_shader.shader` (the old nebula card system, unreachable);
  - unreachable XRI demo content (`HandsDemoScene`, `DemoScene`, lightmaps; about 24.5 MB);
  - the 16 non-build scenes under `scenes/development_scenes`, `nebula_scenes`, `working_scenes`, `onboarding_sprites_scene` and `projector_poi_prototype`;
  - `prefabs/generated_bodies/*` (7);
  - unreachable VO, transition and ambience clips (14.8 MB);
  - the 5 unreachable Segoe and 1 Selawik SDF assets (Segoe is also a licensing problem; CODE_AUDIT W14);
  - `store_icons/GE_*`, the original app's branding, against the "our name and art only" rule in CLAUDE.md.

  Together that is roughly 380 MB of the 2 GB, with zero build impact.
- **Needed at edit time but not in the build:** `data/systems/{solar_system,hd110067}.asset` (`SystemProfile`) and `Cosmic/Data/Generated/*` (while the rework exists) are builder inputs. A rework should keep build-time inputs in an explicit `Authoring/` area rather than mixing them with runtime data.
- `preloadedAssets` (45 entries including a scene) is upstream residue. It adds almost nothing to reachability (3 files, 2.2 MB) but forces those objects to load at startup. It is a safe clean-up candidate (inference: the original HoloLens app used it for warm-up).
- The always-included `bloom_shader` appears unnecessary (its only runtime user, `Bloom`, lives in non-build scenes). The always-included `environment_tint` and `nebula_*` shaders are justified by `Shader.Find` callers.

### Gaps
- The GUID graph cannot see:
  - shader `#include` dependencies (cginc files show as unreachable but are needed by reachable shaders);
  - assets that code creates or loads by string outside `Resources`;
  - built-in or package assets.

  Assets referenced only by editor tooling through `AssetDatabase.LoadAssetAtPath` (builders and `Verify.cs`) correctly show as unreachable for the player, but they are needed to re-run builders.
- A `.meta` file's own GUID references count as edges, for example FBX `externalObjects` and MonoImporter default references. Script default references are editor-only, so this may slightly over-count what is reachable.
- I did not run a "what becomes unreachable after deleting the legacy UI prefabs" simulation. It is easy with the same graph: drop the 13 prefabs from `core_systems_scene`'s edges and recompute.

## 3. Scripts: referenced, code-only, editor-only, gated, dead

### Takeaway
There are 398 C# files in `Assets/`: 349 outside Samples (75,052 lines) and 49 in Samples (7,540 lines). Of the 349:

| Class | Files | Lines |
|---|---|---|
| Attached to a reachable scene, prefab or asset | 163 | 30,176 |
| Used only from other live code | 47 | 7,650 |
| `RuntimeInitializeOnLoadMethod` entry points | 8 | 1,363 |
| Editor-only | 75 | 27,517 |
| Parked rework runtime, compiled only with `COSMIC_REWORK` | 41 | 6,444 |
| Attached only in unreachable scenes or assets | 8 | 1,007 |
| Referenced only by dead or editor code | 5 | 839 |
| No references at all | 2 | 56 |

The legacy UI scheduled for deletion (CS-350/351) is **still attached and shipping**: every one of its classes is reachable through `core_systems_scene.unity`. Its runtime part is about 6.9k lines and its editor part about 2.6k.

### Cited Findings
- Method (measured, `scripts.py`):
  - A script is "attached" when a reachable YAML asset references its GUID, as `m_Script` does.
  - "Code-live" is a fixpoint. It is seeded from the attached and entry-point scripts. A shipping file joins it when a live file uses one of its declared type names as an identifier, with comments and strings stripped.
  - "Editor" means the file is under an `Editor/` folder or starts with `#if UNITY_EDITOR`.
  - "Rework" means the file is under `Assets/Cosmic` and not in an Editor folder. `Cosmic.Runtime.asmdef` has `defineConstraints: ["COSMIC_REWORK"]`, and the symbol is not defined — [Assets/Cosmic/Cosmic.Runtime.asmdef](Assets/Cosmic/Cosmic.Runtime.asmdef); prior audit §3.
- Assemblies (measured with `find -name '*.asmdef'`):
  - `Cosmic.Companion` and `Cosmic.Companion.Editor` (`Assets/Being`);
  - `Cosmic.Runtime` (gated) and `Cosmic.Editor`;
  - 5 sample asmdefs.

  Everything else compiles into Assembly-CSharp and Assembly-CSharp-Editor. `Assets/csc.rsp` contains `-nowarn:064971`, which looks like a malformed `-nowarn:0649` (inference).
- Per-folder classification. Codes: A attached-live, C code-live, S entry point, E editor, R gated rework, U attached only in unreachable assets, D referenced only by dead or editor code, N no references. The number after the code is the line count. Source: `scripts_list.txt`.
  - **`scripts/` root (100 files, 11,340 lines):** 86 A, 9 C (`AudioHelper`, `DrawStars`, `Placement`, `PointOfInterest`, `PosVel`, `SingleInstance`, `Singleton`, `StarVertDescriptor`, `SunBrightnessAdjust`), and these exceptions:
    - U `ForceTractorShaderTester` (115 lines; only in `development_scenes/tractor_beam_scene`)
    - U `VisualProjector` (19 lines; only in `projector_poi_prototype.unity`)
    - D `LegalNoticeText` (85 lines) and `LegalNotices` (70 lines), whose only users are rework files `Cosmic/Core/Director.cs` and `Cosmic/UI/Toast.cs`
    - N `GEGameObjectExtensions` (21 lines)
  - **`scripts/XR` (23 files, 3,900 lines):** 11 A, 9 C, 2 S (`Launch`, `PalmPause`), and N `GEUnityExtensions` (35 lines).
  - **`scripts/experience` (53 files, 15,447 lines):** 33 A, 10 C, 3 S (`MenuRecallCue`, `Mute`, `UiEventSystemInstaller`), and these exceptions:
    - U `Bloom` (160 lines), `FreeLook` (87), `NebulaScenePanel` (109) and `NebulaSky` (156): attached only in `scenes/nebula_scenes/*`; their only other user is `Editor/NebulaSceneBuilder.cs`
    - U `SystemProfile` (257 lines): attached only to the unreachable `data/systems/*.asset` (builder input)
    - D `NebulaOverlay` (182 lines; used only by two editor builders)
    - D `StarColor` (185 lines; used by `SystemProfile` and editor builders)
  - **`scripts/ui2` (14 runtime + 4 editor):** 7 A, 5 C, 1 S (`UiTheme`), and D `Ui2SelfCheck` (317 lines). Only `ui2/Editor/Ui2Builder.cs` names it, and `ui2_shell.prefab` does not attach it.
  - **`scripts/menu_scripts` (6 files, 1,009 lines):** all A (`DesktopMenuManager`, `ExperienceModeButton`, `GGVMenuManager`, `GlobalMenuManager`, `HandMenu`, `HandMenuManager`).
  - **`scripts/solver_scripts` (4 files, 1,241 lines):** all A. `ForceSolver` alone is 836 lines.
  - **`scripts/AudioService` (6 files):** 2 A, 1 S, 3 C. **`scripts/Pools` (2):** C. **`scripts/being/Host` (321 lines):** C. **`scripts/intro_scripts` (4 A plus 1 E).** **`scripts/controller_tracking_scripts`:** 1 A.
  - **`scripts/Editor` (43 files, 17,745 lines):** all E. The largest are `NebulaVolumeBuilder` (1,413), `SolarRowBuilder` (1,383), `MoonBuilder` (1,320), `GalaxyBuilder` (926), `UiPrefabBuilder` (879), `AtmosphereShellBuilder` (766), `GenericBodyBuilder` (703), `AppCheck` (687) and `GalaxyProfile` (660). About 30 of them are "builders" that write prefabs, materials and data assets.
  - **`Assets/Being` (12 files, 1,908 lines):** 5 A, 4 C, 1 S (`Mic`), 2 E. It is its own assembly.
  - **`Assets/Cosmic` (55 .cs, 12,671 lines):** 41 R runtime (Audio 2, Being 1, Content 11, Core 6, Data 7, Interaction 4, UI 9, Util 1) and 14 E (6,227 lines, `Verify.cs` 2,710 alone). **Zero** Cosmic prefabs, materials or data assets are reachable.
  - **`build_scripts/Editor` (6 files, 880 lines):** all E (`Quest3ProjectSetup` 473, `Quest3Build`, `Quest3Manifest`, `Unity6WindowsBuild`, `BuildScenes`, `BeingKeyGuard`).
  - **Third-party code:**
    - `external/FlowManager`: `FlowManager` A (attached through `prefabs/flow_manager_prefab.prefab` in `core_systems_scene`), `FlowStage` C, `PlaySoundEffectFromList` U (only its own `FlowManager.prefab`, which is unreachable), and 3 editor windows.
    - `Assets/Packages/Layers.1.0.7285`: `LayerCompositor` A, attached in **all 5** non-main build scenes and `main_scene`; `SceneField` C; 1 editor file.
    - `SpritePlayable`: 2 A (through the 3 onboarding `.playable` timelines), 2 C, 1 E.
    - Samples: 14 A (`HandVisualizer` and friends through `prefabs/xr/ge_xr_rig.prefab`), 24 U, 5 N.
- Legacy UI classes (attachment chain measured with a BFS from the build scenes). They are all attached-live, which means they ship today:

| Class | Lines | Attached via | Inbound code users |
|---|---|---|---|
| `DockController` | 1,126 | `prefabs/ui/dock_prefab` ← `core_systems_scene` | 16 files |
| `DesktopDock` | 388 | `desktop_dock_prefab` ← `core_systems_scene` | 6 |
| `DockPopup` | 242 | `dock_popup_prefab`, `desktop_dock_prefab`, `core_systems_scene` | 7 |
| `DockTile` | 167 | `dock_tile_prefab`, `desktop_dock_tile_prefab` | 10 |
| `GalaxyBar` | 115 | `galaxy_bar_prefab` ← `core_systems_scene` | 3 |
| `UtilityWindow` | 675 | `utility_window_prefab` ← `dock_prefab` | 2 |
| `MicrophoneRow` | 247 | `utility_window_prefab` | 1 |
| `InfoPanel` | 467 | `info_panel_prefab` ← `core_systems_scene` (+7 unreachable refs) | **19** |
| `LabelButton` | 270 | `label_button_prefab`, `galaxies_content_prefab` | 3 |
| `HintCards` | 1,024 | code-live (no prefab) | 8 |
| `HintCardSet` | 84 | `scriptable_objects/Resources/hint_cards.asset` | 2 |
| `SwitchNotice` | 489 | code-live | 6 |
| `DesktopMenuManager` / `GGVMenuManager` / `GlobalMenuManager` | 240 / 178 / 223 | `prefabs/menu_managers.prefab` ← `core_systems_scene` | 4 / 2 / 2 |
| `HandMenu` / `HandMenuManager` | 243 / 67 | `hand_menu_left/right_prefab` ← `core_systems_scene` | 1 / – |
| `ToolPanel`, `UiWorldPreview`, `PlanetPreviewController` | 115 / 171 / 132 | `menu_managers.prefab` | 1 / 0 / 3 |
| `AboutSlate`, `Hyperlink` | 196 / 61 | `about_slate_prefab`, `link_prefab` | 2 / 0 |
| `MouseInputEventRouter` | 13 (empty class) | **16 prefabs**, incl. every `poi_*_prefab` and `link_prefab` | 0 |

  Editor side: `AppCheck` (687 lines), `DesktopDockBuilder` (460), `GalaxyBarBuilder` (206), `HintCardBuilder` (220), `LegacyMenuCleanup` (185) and `UiPrefabBuilder` (879). That is 2,637 lines, and `UiPrefabBuilder.Font` is still used by `Ui2Kit` per CS-350 — [docs/BACKLOG.md L2014-L2016](docs/BACKLOG.md); measured.
- `MouseInputEventRouter`'s own comment reads: "Empty… Kept until CS-369 strips it from prefabs" — [Assets/scripts/MouseInputEventRouter.cs](Assets/scripts/MouseInputEventRouter.cs)
- CS-350 reads "Extract `DockAnchor` and `Choices`; move `beingPrefab` and the mute hook; `Ui2Kit` off `UiPrefabBuilder.Font`" (todo). CS-351 reads "Delete the legacy UI, its prefabs and `AppCheck`" (todo, depends on CS-350). U2-P10 reads: "Legacy UI code is not deleted yet: that waits for the headset walkthrough" — [docs/BACKLOG.md L2014-L2015, L2107](docs/BACKLOG.md)
- The legacy prefabs in `Assets/prefabs/ui/` are `desktop_dock_prefab`, `desktop_dock_tile_prefab`, `dock_popup_prefab`, `dock_prefab`, `dock_tile_prefab`, `galaxy_bar_prefab`, `info_panel_prefab`, `label_button_prefab` and `utility_window_prefab`, all reachable. Also reachable are `prefabs/menu_managers`, `hand_menu_{left,right}_prefab`, `hand_menu_offset`, `about_slate_prefabs/{about_slate,link}_prefab` and the 3 `onboarding_*_hl2_prefab` with their HL2-era timelines — measured.

### Inferences
- **Necessary runtime core**, by evidence: the 163 attached plus 47 code-live plus 8 entry-point shipping scripts, about 39k lines. Subtracting the legacy UI (about 6.9k runtime lines) and the HL2-era onboarding and menus leaves roughly 30k lines of genuinely used runtime code. Inside that, the high-value parts the prior audit names are `Assets/Being`, the ScriptableObject data model, `EnvironmentController` and `AudioService`.
- **Deletable with no player impact:**
  - the 2 no-ref extension classes;
  - the 5 dead or editor-only-referenced files: `LegalNotices*` once `About` is ported, `Ui2SelfCheck` unless kept as a debug tool, and `NebulaOverlay` and `StarColor` (move these to Editor if builders need them);
  - the 8 attached-only-in-unreachable-scenes scripts, together with their dev scenes;
  - the gated `Assets/Cosmic` runtime (6.4k lines) and its 6.2k-line editor half;
  - `tools/mcp/rework/*`.
- **Deletable only after the cutover gate:** the legacy UI list above. `InfoPanel` (19 users) and `DockController` (16 users) are the coupling hubs, so CS-350's extraction is the real work, not the deletion.
- **Editor code is 27.5k lines (37% of non-sample code)** and outweighs the 39k runtime lines in ownership cost. About 30 one-off "builder" classes regenerate content. A "necessary only" rework should decide per builder whether its output is now the source of truth, in which case the builder is deleted after a final bake, or whether it must stay re-runnable, in which case it should be consolidated as CS-355 to CS-357 plan.
- The name-based liveness probably over-counts "code-live", because common identifiers produce false positives. Treat C as "possibly live", not as proven.

### Gaps
- Reflection, `SendMessage`, `AddComponent(string)`, UnityEvent string method bindings and Animator events are not detected. A script reached only that way would be misclassified as D or N.
- Per-method dead code inside live classes (for example the legacy branches inside `Ui2Shell.LateUpdate` that hide the old dock every frame) was not measured.

## 4. Assets: unused, duplicates, oversized textures, audio import, third-party folders

### Takeaway
Shaders are mostly needed: 53 of 54 project `.shader` files in `Assets/shaders` are reachable; `nebula_card_shader` is dead. Unreachable content is concentrated in a few big groups (§2). There are 17 duplicate groups (27.5 MB wasted). 44 reachable textures have sources above 2048 px, imported at 2048, and 43 of them have no Android override. Audio is imported as Vorbis at quality 1.0 with no force-to-mono, and most clips use Decompress On Load. `third_party/mrtk_assets` is used (its Standard shader through 15 live materials). `external/FlowManager` is used, by the intro flow prefab. The XRI and Hands samples are used only for hand visuals in the rig (78 of 351 files).

### Cited Findings
- Shaders (measured, `assets.py`):
  - **Project `shaders/`:** 53 of 54 `.shader` files are reachable, the 6 `cginc/` includes are needed by include, and `nebula_card_shader.shader` has 28 referring materials, none of them reachable.
  - **Hand-written shaders:** all except `screen_clear_shader` and `screen_compose_shader` contain stereo macros, and no `#pragma geometry` was found anywhere.
  - **`Assets/Cosmic/Shaders`:** 18 shaders plus 2 cginc, all unreachable.
  - **TextMesh Pro:** 5 of 19 shader files are referenced (SDF, SDF-Mobile, SDF Overlay, Sprite; the SSD and SpaceWarp variants are unused).
  - **`third_party/mrtk_assets/.../MixedRealityStandard.shader`:** 19 referring materials, 15 of them live, for example `materials/hand_menu_materials/*`, `poi_line_material`, `intro_logo_galaxy_material`.
  - **Shader-graph use:** the project has none of its own; one XRI-sample `.shadergraph` is reachable through the rig's hand visuals.
- The prior audit of stereo macros counted "47 project shaders, of which 36 lacked macros… 25 were fixed… 8 reachable shaders were left broken" — [docs/SHADER_STEREO_AUDIT.md L80-L96](docs/SHADER_STEREO_AUDIT.md). My grep finds stereo macros in nearly every project shader now. The macro-presence check is regex-based and does not verify correctness.
- Materials: 140 of the unreachable non-sample materials are:
  - 73 under `Cosmic/Prefabs/materials`, plus `Cosmic/Prefabs/room_dim.mat`;
  - 28 `materials/nebulae/nebula_*_card_{0..3}`;
  - 7 `materials/nebula_volumes/*`;
  - 12 `materials/poi_materials/poi_magic_window_*` / `poi_text_card_*`;
  - 3 `holographic_button_*`;
  - 3 `ui_button_card_materials/*`;
  - 3 intro logo materials;
  - `jupiter_material`, `uranus_material`, `phobos_mars_moon_material`, `projector_material`, `sun_glow_card_material`, `sun_lens_flare_card_material`, `tractor_beam_material`, `default_MRTK_material`, and one material under `Textures/poi_content_textures/Materials`.

  Source: measured.
- Prefabs: 64 unreachable non-sample prefabs. That is all 55 under `Cosmic/Prefabs`, plus `external/FlowManager/Prefabs/FlowManager.prefab` and `prefabs/generated_bodies/poi_hd110067_{b..g,star}_prefab` (7) — measured.
- Models: 9 unreachable FBX files: `ui_button_card_models/*` (8 HoloLens-era button cards), `galaxy_magic_window_model`, `force_pull_tractor_beam_model`, `intro_logo_model` and `poi_projector_cone_model_closed`. `Assets/3DTile.glb` is unreferenced — measured.
- Scenes: 25 `.unity` files. 6 are in the build. 1 is `Cosmic/Scenes/main.unity` (disabled). 3 are sample scenes. The other 15 are dev, test and prototype scenes:
  - `development_scenes`: 4 (`hand_menu`, `placement_ring` at 760 KB, `solar_system_prefab`, `tractor_beam`)
  - `nebula_scenes`: 7
  - `working_scenes`: 2
  - `onboarding_sprites_scene`: 1
  - `projector_poi_prototype`: 1

  Source: measured.
- Duplicates (MD5 over files of 20 KB or more, whole repo): 17 groups, 27.5 MB redundant.
  - `Textures/generic_normal_texture.tga` = `Textures/general_normal_texture.tga` (8 MB);
  - `Textures/jupiter_planet_diff_texture.jpg` = `models/jupiter_planet_model.fbm/jupiter_planet_texture.jpg` (2.7 MB);
  - 8 pairs `docs/design/v2/explorations/exec-*.png` = `docs/design/v2/screens/0N-*.png` (about 15.7 MB);
  - `ReflectionProbe-0.exr` copied across 9 scene folders.

  Small identical text files are also duplicated: `.claude/skills/product-vision-discovery/*` = `.agents/skills/product-vision-discovery/*` (3 files with identical sizes and dates), and the same skill again as `docs/design/downloads/product-vision-discovery.zip` — `dup.py`; file listing.
- Texture sizes (PNG IHDR, TGA header and JPEG SOF parsed; `.meta` platform settings parsed; `tex.py`):
  - 44 reachable textures have a source side above 2048 px. 43 of them have no Android override, so they fall back to the Default `maxTextureSize: 2048`.
  - Only 40 of 315 non-sample textures carry any Android override. Two TGAs (`mars_normal`, `jupiter_normal`) have a Default of 4096 and an Android override of 2048 (format 50, ASTC).
  - Examples: the earth, cloud-noise and jupiter-cloud sources are 4096×4096; most planet maps are 4096×2048.
  - **`poi_text_card_*_texture.png` sources are 13,662×2048**, imported at a 2048 cap, which is about 2048×307 on the long side (inference: blurry text).
  - `jupiter_planet_diff_texture.jpg` is 5402×2702; `galaxy_logo_texture.png` is 3000×3000; `crab_nebula_texture.jpg` is 3864×2923.
  - The docs' stated policy is "max 2048 (hero 4096 desktop / 2048 Android), ASTC 6×6 Android" — [docs/TECHNICAL_OVERVIEW.md L306](docs/TECHNICAL_OVERVIEW.md)
- Audio import (`dup.py`, from `.meta` and WAV headers; 120 files in `Assets/audio`):

| Import setting | Clips |
|---|---|
| Decompress On Load + Vorbis | 76 |
| Streaming + Vorbis | 30 |
| Compressed In Memory + Vorbis | 4 |
| No Android override | 114 |
| `forceToMono` on | 0 |

  - Every clip has `quality: 1`.
  - Source formats: 36 are 1-channel 44.1 kHz **32-bit float** (the VO), 32 are 1-ch 48 kHz 16-bit, 21 are 2-ch 24 kHz, 16 are 1-ch 24 kHz (the TTS placeholders), and 4 are 2-ch 48 kHz.
  - Large music beds stay on Decompress On Load: `bgm_system` (21.8 MB, 2-ch 48 kHz) and `bgm_galaxy` (21.6 MB). `background_music` and `ambience_earth` are Streaming.
- Third-party folders:
  - `third_party/mrtk_assets` (13 files, 0.65 MB): 12 reachable. The MRTK Standard shader is used by 15 live materials and a HolographicButton material is used in the intro scene.
  - `external/FlowManager` (14 files): `FlowManager.cs` runs through `prefabs/flow_manager_prefab.prefab` ← `core_systems_scene` (it is the upstream intro and stage flow). Its own sample prefab and `PlaySoundEffectFromList` are unused, and its editor PNGs ship through `Resources`.
  - `Samples/XR Interaction Toolkit/3.6.0` (328 files, 29.2 MB): 65 reachable (4.7 MB). They are the Quest and AndroidXR hand visuals and `PinchPointStabilized` referenced by `prefabs/xr/ge_xr_rig.prefab`, plus their meshes, materials and one shadergraph. `HandsDemoScene` (1 MB), its lightmaps (8 MB EXR), `DemoScene`, the climb, teleport and tutorial-video prefabs and 24 scripts are unreachable.
  - `Samples/XR Hands/1.9.0` (23 files): 13 reachable (`HandVisualizer.cs`, `Joint`/`VelocityPrefab`).
  - `Assets/Packages/Layers.1.0.7285` (3 .cs): `LayerCompositor` is attached in every build scene. Note that `.gitignore` ignores `/Assets/Packages/` yet the files are tracked (force-added), so any new file there would silently stay untracked — [.gitignore](.gitignore); `git ls-files Assets/Packages`.
  - `SpritePlayable` (5 .cs) serves 3 HL2-era onboarding timelines (`timelines/onboarding_*HL2_*_timeline.playable`), which are in turn used by `prefabs/onboarding_prefabs/onboarding_*_hl2_prefab` — measured.
- Fonts: `Assets/Fonts` holds 11 SDF assets (Segoe UI ×6, Selawik ×5). Reachable are `seguisb SDF` and 4 Selawik weights (`selawk`, `selawksl`, `selawkb`, `selawksb`). The other 5 Segoe weights and `selawkl` are unreachable. The prior audit flags "proprietary Segoe UI font" (CODE_AUDIT W14) — measured; [docs/CODE_AUDIT.md L56-L71](docs/CODE_AUDIT.md)

### Inferences
- **Keep:**
  - every reachable shader in `Assets/shaders` and its cginc;
  - the 5 used TMP shaders (the other TMP shaders are harmless package essentials, but deletable);
  - the MRTK Standard shader, or port its 15 materials to a project shader and delete `third_party`;
  - the XRI and Hands sample hand-visual subset;
  - FlowManager only while the upstream intro flow stays.
- **Delete or replace candidates:**
  - the unreachable sample content (about 24.6 MB): copy the 78 used files into a project folder, or keep the package samples but delete the demo scenes;
  - the nebula-card generation;
  - HL2-era assets: `ui_button_card_*`, `onboarding_*_hl2`, `vo_intro_09_hololens_*`, `GE_*` store icons, the `Documentation/` folder;
  - the FlowManager editor `Resources` PNGs, which belong under an `Editor/` path;
  - Segoe UI assets, at least `seguisb` (licensing);
  - `general_normal_texture.tga` and all `.fbm` folders.
- **Import-settings rework** (the biggest lever for APK size and memory, not repo size):
  - set Android overrides deliberately for the 44 large textures;
  - fix the 13,662-px text cards: re-author them as UI text, or split them;
  - convert the music beds to Streaming;
  - consider force-to-mono plus lower Vorbis quality for VO;
  - re-export the 32-bit float VO sources as 16-bit, or store sources outside `Assets`.

### Gaps
- I did not measure the real per-asset build size, because there is no build report (`Library/` is absent and no `Editor.log` build report is in the repo). Imported sizes after compression are unknown.
- I did not check model import settings (read/write enabled, mesh compression, embedded materials) beyond reachability.

## 5. Documentation, tooling and agent-asset sprawl

### Takeaway
`docs/` is 133 files and 116 MB. About 115 MB of it is `docs/design/` (73 images plus two zips totalling 22 MB). The control documents are large and overlapping: `BACKLOG.md` alone is 414 KB and 2,107 lines. The upstream `Documentation/` folder (18.9 MB of Galaxy Explorer and HoloLens docs and screenshots) is unchanged since the shallow boundary. `tools/cutover/{delete,keep}.txt` and `tools/mcp/rework/*` belong to the parked rework and are stale. `.claude/skills` and `.agents/skills` are byte-duplicates.

### Cited Findings
- Docs, with bytes, lines and last commit (git log -1). A date of 2026-10-06 means "on or before" because of the shallow clone.
  - **Control documents:**

| File | Bytes | Lines | Last commit |
|---|---|---|---|
| `docs/BACKLOG.md` | 414,538 | 2,107 | 10-15 |
| `docs/TECHNICAL_OVERVIEW.md` | 77,760 | 430 | 10-15 |
| `docs/GDD.md` | 39,466 | 463 | 10-15 |
| `docs/COSMIC_SIMULATION_XR_ROADMAP.md` | 30,096 | 430 | 10-14 |
| `docs/SYSTEM_OVERVIEW.md` | 29,703 | 320 | 10-15 |
| `docs/ROADMAP_HAND_TRACKING.md` | 28,872 | 456 | 10-06 |
| `docs/SIMULATION_GUIDE.md` | 23,982 | 345 | 10-06 |
| `docs/SHADER_STEREO_AUDIT.md` | 21,810 | 278 | 10-14 |
| `docs/decisions.md` | 20,656 | 289 | 10-15 |
| `docs/CODE_AUDIT.md` | 20,024 | 180 | 10-14 |
| `docs/COSMIC_BEING.md` | 11,202 | 129 | 10-15 |

  - `docs/release/`: `ROADMAP_META_HORIZON_STORE.md` (31,992 bytes, 10-06), `ROADMAP_QUEST_TESTING.md` (29,412, 10-15), `ROADMAP_STEAM.md` (22,340, 10-06), `QUEST_RUN_SHEET.md` (21,027, 10-15), `QUEST_VR_PLAN.md` (11,943, 10-15), `RELEASE_SIGNING.md` and `runs/.gitkeep`.
  - `docs/research/`: 5 files, 172 KB, all 10-06 (`scale_and_rendering.md` is 79 KB).
  - `docs/copy/`: 7 files, 10-06 except `ui.md` (10-14).
  - `docs/store/`: 4 files, 10-06.
  - `docs/ui/spec.md`: 10-06.
  - `docs/design/v2/`: about 20 md and json files from 10-13 and 10-14:
    - ticket files: `CHATGPT_HANDOFF`, `CHATGPT_IMAGE_TICKETS`, `CHATGPT_REVIEW_PROGRESS`, `CHATGPT_REVIEW_TICKETS`, `CLAUDE_CODE_TICKETS` (10-15), `FIGMA_PROGRESS`, `FIGMA_TICKETS`, `TERMINAL_HANDOFF`, `UNITY_ROADMAP`;
    - specs and tokens;
    - `downloads/Cosmic-UI-V2-Handoff.zip` (15.8 MB) and `downloads/ChatGPT-image-tickets.zip` (6.4 MB);
    - 73 images, 8 of which are byte-duplicated between `explorations/` and `screens/`.
  - Also: `docs/design/downloads/product-vision-discovery.zip` (22 KB) and `docs/design/PRODUCT_VISION_SKILL.md`.

  Source: the `git log` listing.
- `Documentation/` holds 10 upstream `.md` files (`ApplicationFlow`, `AudioSystem`, `BuildingGalaxyExplorer`, `ForceGrabInteraction`, `GalacticCenter`, `Galaxy`, `IntroFlow`, `MenuSystem`, `PointsOfInterest`, `SolarSystem`) and 43 images (`ge_app_*`, `ge_unity_*`, `hl2_*`), all last changed on or before 2026-10-06. The file names carry the reference app's name — listing; CLAUDE.md rule "never use the reference app's name, logo, artwork or text" — [CLAUDE.md](CLAUDE.md)
- `tools/`:
  - `mcp/` (umcp.js 576 lines, compile.ps1 342, README 191, `enter_play_mode.cs`/`leave_play_mode.cs`, `smoke.cs` 31, **`smoke_legacy.cs` 1,037**, `rig_hand_look.cs` 219, `legacy/app_check.cs`);
  - **`mcp/rework/` (30 files: `p0`–`p6` setup, run and teardown scripts plus a 621-line README) for the parked rework**;
  - `cutover/delete.txt` (1,097 lines), `keep.txt` (1,053) and `inventory.py`;
  - `parity/check_data.py` (412);
  - `moons/make_moon_maps.py` (230).

  Source: listing.
- `tools/cutover/delete.txt` is stale. 749 of its 1,097 entries still exist (re-measured, matching the prior audit). Its first entries are already-deleted `Assets/DefaultPlayables/...`. It is the rework cutover list consumed by CS-164 ("delete every path in `tools/cutover/delete.txt`"), not the UI 2.0 cutover — [docs/BACKLOG.md L311](docs/BACKLOG.md); measured.
- Agent assets:
  - `.claude/agents/*.md`: 8 files, 21.7 KB, 29–42 lines each.
  - `.claude/skills/product-vision-discovery/` (SKILL.md 14,201 bytes plus 2 references) is identical in size, lines and date to `.agents/skills/product-vision-discovery/` (the Codex copy, per CLAUDE.md), and is shipped a third time as `docs/design/downloads/product-vision-discovery.zip`.
  - Session outputs: `research_notes/` (5 files, 200 KB) and `reports/` (1 file, 36 KB).

  Source: listing; [CLAUDE.md](CLAUDE.md)

### Inferences
- **Overlap clusters** (by title and role; contents not diffed line by line):
  1. *Architecture:* `TECHNICAL_OVERVIEW` (78 KB), `SYSTEM_OVERVIEW` (30 KB), `CODE_AUDIT` (20 KB) and the upstream `Documentation/*`.
  2. *Plans:* `COSMIC_SIMULATION_XR_ROADMAP`, `ROADMAP_HAND_TRACKING`, `release/ROADMAP_{META_HORIZON_STORE,QUEST_TESTING,STEAM}`, `design/v2/UNITY_ROADMAP` and `QUEST_VR_PLAN`.
  3. *Tickets:* `BACKLOG.md` and the parallel queues `design/v2/{CHATGPT_*,FIGMA_*,CLAUDE_CODE_TICKETS,TERMINAL_HANDOFF}.md`.
  4. *Copy:* `docs/copy/*.md`, which `CopyImporter.cs` turns into data. These are the source of truth, so they are necessary.

  A "necessary only" doc set would be roughly: one architecture doc, one design contract (GDD), one roadmap, one active backlog with an archive split out of the 414 KB file, the decisions log, the copy sources, the release run sheet and the store and legal docs.
- **Stale or deletable:**
  - `tools/cutover/*`, `tools/mcp/rework/*` and `tools/mcp/smoke.cs`, which go with the rework;
  - `smoke_legacy.cs` and `legacy/app_check.cs` once AppCheck is gone;
  - `Documentation/` (upstream and branded);
  - the `docs/design/v2/downloads/*.zip` files and the duplicated exploration PNGs;
  - `docs/research/*` (10-06, background research; archive candidates);
  - the `.agents/` duplicate. Keep one canonical skill and generate the other, or symlink it.
- `research_notes/` and `reports/` are new sprawl created by research sessions (including this one). The rework should decide whether they live in the repo.

### Gaps
- I did not diff overlapping docs for contradictions; only sizes, titles and dates were compared. Last-modified dates before 6 Oct are unknowable in this shallow clone.

## 6. Packages/manifest.json: used or not

### Takeaway
Of the 18 non-module packages:
- **10 are required by the shipping app:** inputsystem, ugui (with TMP), xr.management, openxr, meta-openxr, xr.hands, xr.interaction.toolkit, arfoundation (passthrough), timeline (3 onboarding timelines) and shadergraph (one reachable XRI-sample hand-visual graph).
- **3 are editor or dev tooling:** ai.assistant (the MCP relay), ide.rider and ide.visualstudio.
- **1 is installed but unused:** test-framework (no tests).
- **4 have no usage found:** 2d.sprite, 2d.tilemap, ai.navigation and multiplayer.center.

Many built-in modules are also enabled with no usage.

### Cited Findings
- Manifest (18 packages plus 37 `com.unity.modules.*`): 2d.sprite 1.0.0, 2d.tilemap 1.0.0, ai.assistant **2.19.0-pre.2**, ai.navigation 2.0.14, ide.rider 3.0.38, ide.visualstudio 2.0.26, inputsystem 1.20.0, multiplayer.center 2.0.1, shadergraph 17.6.0, test-framework 1.8.0, timeline 6.6.0, ugui 2.6.0, xr.arfoundation 6.6.2, xr.hands 1.9.0, xr.interaction.toolkit 3.6.0, xr.management 4.7.0, xr.meta-openxr 2.6.1, xr.openxr 1.18.0 — [Packages/manifest.json](Packages/manifest.json)
- Usage evidence (grep over `Assets/**/*.cs` outside Samples, plus `m_EditorClassIdentifier` counts in the build scenes and live prefabs):
  - **inputsystem:** 17 files.
  - **XRI:** 12 files (`GEInteractable`, `GEPointer`, `PokeSupport`, `XRInputRig`, `ButtonSizeDump`, plus 7 rework files). Serialized components include 112 `XRPokeFilter` (UI 2.0 shell), `XRUIInputModule` and `XRInteractionManager` in `core_systems_scene`.
  - **XR Hands:** `XRInputRig.cs` and `Quest3ProjectSetup.cs`.
  - **OpenXR:** `ExperienceModeManager.cs` and the build scripts.
  - **XR Management:** `XR/Launch.cs`.
  - **AR Foundation:** an `ARSession` in `prefabs/xr/ge_xr_rig.prefab` and an `ARCameraManager` in `core_systems_scene.unity`, used by `ExperienceModeManager` for passthrough (L26-L73).
  - **Timeline:** `SpritePlayable/*` plus 3 `.playable` assets.
  - **ugui and TMP:** 632 `TextMeshProUGUI` and 531 `Image` components serialized.
  - **shadergraph:** no project graphs; 1 sample graph is reachable through the rig.
- No code or asset usage was found for any of these:
  - `Unity.AI.Navigation`/NavMesh, `UnityEngine.Tilemaps`, `UnityEngine.U2D`/SpriteAtlas, `Unity.Multiplayer`, NUnit or `UnityEngine.TestTools`;
  - the built-in modules for Terrain, Cloth, WheelCollider (vehicles), WindZone, 2D physics, Analytics, UIElements, Accessibility, AdaptivePerformance and AssetBundle;
  - `UnityEngine.Video`, which appears only in 4 Sample scripts.

  Source: the grep table.
- AI Assistant: no code references `Unity.AI.*`. CLAUDE.md says the relay tools `Unity_RunCommand`, `Unity_GetConsoleLogs` and `Unity_Camera_Capture` are driven through `relay_win.exe`, and warns that "`Image` resolves to `Unity.AI.Image`", which shows the package injects types into the editor namespace — [CLAUDE.md](CLAUDE.md)
- Test Framework: "Test Framework 1.8 (no test assemblies yet)", and CS-346 is todo — prior audit §2, citing [docs/SYSTEM_OVERVIEW.md L24](docs/SYSTEM_OVERVIEW.md)
- Networking: `System.Net.WebSockets` is used by `Being/Realtime.cs` (the companion's realtime voice), and `UnityWebRequest` only by `build_scripts/Editor/Quest3ProjectSetup.cs` — grep.

### Inferences
- **Required:** inputsystem, ugui, xr.management, openxr, meta-openxr, xr.hands, XRI, AR Foundation (passthrough, and the `XRSimulationRuntimeSettings`/`SimulationLoader` assets come from it).
- **Conditionally required:**
  - timeline, only while the HL2 onboarding timelines stay;
  - shadergraph, only while the XRI sample hand visuals stay. On Built-in RP that also pulls the Built-in shader-graph target.
- **Tooling:** ai.assistant must stay for the [TERM] workflow (the relay), but it is a pre-release package that pollutes type resolution; pin it and document it. ide.* are harmless.
- **Remove candidates:** 2d.sprite (inference: possibly kept for the Sprite Editor on UI sprites; low value), 2d.tilemap, ai.navigation and multiplayer.center. Also remove test-framework, unless CS-346 lands. Also remove the unused built-in modules (cloth, terrain, terrainphysics, vehicles, wind, tilemap, physics2d and physicscore2d if truly unused, umbra, unityanalytics, vectorgraphics, video, tetgen, accessibility, adaptiveperformance, ai). Their effect on player size is small because of engine stripping, but they reduce editor surface and import noise.

### Gaps
- There is no `Library/PackageCache`, so I could not attribute the 233 unresolved GUIDs to packages. Package assets used only by GUID, for example XRI default input actions, could therefore be under-counted.
- Whether 2D Sprite is needed for sprite slicing of `ui/figma` sprites was not verified; that needs the editor.
