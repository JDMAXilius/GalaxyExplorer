---
name: birp-openxr-guardrails
description: "Stack guardrails for Cosmic Simulation XR: Built-in Render Pipeline (no URP or HDRP APIs, Shader Graph or VFX Graph for new work, SpaceWarp, SRP foveation), OpenXR through Unity OpenXR Meta 2.6.1 without the Meta XR Core SDK (no OVRManager, OVRPlugin, OVRInput, Interaction SDK, MRUK), Input System only (never UnityEngine.Input), XRI 3.6 under the project's own GEPointer and GEInteractable layer (never a second rig), Single Pass Instanced on Quest vs Multi Pass on Link, Quest3ProjectSetup owning player settings, GetEntityId, desktop parity and editor-relay hazards. Use this skill whenever writing or reviewing C#, shaders, packages, scenes, prefabs or settings in this repo, and whenever a tutorial, sample, Asset Store item, Meta or Unity page, forum answer or another skill mentions URP, OVR, Meta XR SDK, Building Blocks, passthrough, hand tracking, controllers, XR rig, input, foveation, refresh rate, player settings or render pipeline, even if nobody asked about compatibility."
license: MIT
compatibility: "Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, Unity OpenXR Meta 2.6.1, XRI 3.6.0, XR Hands 1.9.0, Input System 1.20, AR Foundation 6.6.2, Meta Quest 3 (Android, IL2CPP ARM64, Vulkan, Single Pass Instanced); Windows/Link Multi Pass."
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "AGENTS.md; CLAUDE.md; Packages/manifest.json; docs/SHADER_STEREO_AUDIT.md; docs/rework/02_TARGET_ARCHITECTURE.md 4.4-4.5; docs/decisions.md D-012, D-017; reports/Agent tools usage and project rework.md. Written in our words."
---

# BiRP + OpenXR guardrails

The rules an agent must hold before it writes or reviews anything Unity-side in this repository. Most public Unity XR
material (tutorials, Meta's and Unity's own agent skills, samples) assumes URP, the Meta XR Core SDK or the legacy
Input Manager. **None of those three is in this project.** Following such material verbatim breaks the build, the
input path or one eye on the headset.

## Critical rules

1. **Built-in Render Pipeline.** No SRP asset exists and none may be added. No URP/HDRP APIs, includes or shaders; no
   Shader Graph or VFX Graph for new content; no Application SpaceWarp, SRP foveation, Render Graph or GPU Resident
   Drawer. A URP move is the R8 gate decision, never a drive-by fix.
2. **OpenXR, no Meta XR Core SDK.** XR runs on `com.unity.xr.openxr` 1.18.0 + `com.unity.xr.meta-openxr` 2.6.1.
   Never add `com.meta.xr.*`, `OVRManager`, `OVRCameraRig`, `OVRPlugin`, `OVRInput`, `OVRPassthroughLayer`, the Meta
   Interaction SDK, MRUK, Movement SDK, Building Blocks or the Meta Platform SDK (D-012: no entitlement check in v1).
3. **Input System only** (AGENTS.md Never 1, CS-354). Never `UnityEngine.Input` or `Input.Get*`; it throws at run
   time. Use `Keyboard.current`, `Mouse.current`, `InputAction`s. The `cs-edit` hook blocks it in `.cs` edits.
4. **One rig, our interaction layer.** XRI 3.6 drives the rig in `Assets/prefabs/xr/ge_xr_rig.prefab` (XR Origin,
   near-far interactors, `XRInputRig`). App objects are reached through `GEPointer` / `GEInteractable` /
   `GEInputEvents.ExecuteHierarchy` / `ManipulationHandler` in `Assets/scripts/XR/`. Never add a second XR Origin,
   XRI starter-assets rig, or `XRGrabInteractable`/`XRSimpleInteractable` on content.
5. **Stereo: Android is Single Pass Instanced, Windows/Link is Multi Pass** (`Assets/XR/Settings/OpenXR Package
   Settings.asset`, `m_renderMode` 1 vs 0). Every custom shader carries the stereo macros, no geometry shaders,
   `#pragma target` at most 4.5. A Link session cannot show a one-eye fault. Use `stereo-shader-check`.
6. **`Quest3ProjectSetup` owns player settings.** `Assets/build_scripts/Editor/Quest3ProjectSetup.cs`
   `ConfigureProject()` runs first on every build and rewrites bundle id, SDK levels, graphics API and XR features
   from its constants. Change identity and build settings there, not only in Project Settings (edits under
   `ProjectSettings/` ask for approval).
7. **`GetEntityId()`, never `GetInstanceID()`** (AGENTS.md Never 3; obsolete in 6000.6, the relay treats the warning
   as an error, the hook blocks it).
8. **Desktop parity.** Every hand or controller interaction gets a mouse/keyboard equivalent
   (`DesktopMouseInput`, `DesktopShortcuts`, `DesktopCameraRig` in `Assets/scripts/XR/`). Desktop mode must keep
   working after every change.
9. **Editor-relay hazards** (terminal track): never `PlayerBuildInterface.CompilePlayerScripts` through the relay (it
   crashes the editor); never `EditorSceneManager.OpenScene` in Single mode on a possibly dirty scene (use
   `OpenSceneMode.Additive`); enter Play by assigning `EditorApplication.isPlaying = true` and polling; never edit
   scripts during Play; one `unity-editor` agent at a time.
10. **When outside material assumes URP or the Meta SDK: stop, translate, or flag.** Never paste it in and hope.

## The stack, as installed

| Layer | What this project uses (`Packages/manifest.json`) | Not in the project |
|---|---|---|
| Editor | Unity 6000.6.0f1 | |
| Rendering | Built-in RP, forward; `CGPROGRAM` vertex/fragment shaders with `UnityCG.cginc` | URP, HDRP, SRP asset |
| XR provider | OpenXR 1.18.0, Unity OpenXR Meta 2.6.1, XR Management 4.7.0 | Oculus XR Plugin, `com.meta.xr.*` |
| Passthrough / MR | AR Foundation 6.6.2 `ARCameraManager` toggled by `ExperienceModeManager` | `OVRPassthroughLayer`, MRUK |
| Hands | XR Hands 1.9.0 (`XRHandSubsystem` in `XRInputRig`) | Interaction SDK hands |
| Interaction | XRI 3.6.0 near-far interactors on `ge_xr_rig` + the GE layer | Second rig, Interaction SDK |
| Input | Input System 1.20.0, Active Input Handling = Input System only | Input Manager (`UnityEngine.Input`) |
| UI | uGUI + TextMeshPro, `XRUIInputModule` | UI Toolkit world space (re-evaluated at R8) |
| Android | IL2CPP, ARM64, Vulkan, Single Pass Instanced | |
| Installed but not for new work | Shader Graph 17.6.0 (only an XRI sample hand visual used it) | |

## Stop, translate, or flag

Run this whenever a tutorial, doc page, forum answer, sample, package or another agent skill is the source of what you
are about to write.

1. **Classify each step.** Is it pipeline-neutral C# (works anywhere), BiRP-translatable (a URP idea with a Built-in
   equivalent), OpenXR-translatable (an OVR call with an OpenXR/XRI/XR Hands equivalent), or bound to something we do
   not have (SpaceWarp, SRP foveation, MRUK scene model, Meta Platform SDK)?
2. **Translate** the translatable steps using [references/translations.md](references/translations.md). Say in the
   change description that you translated, and from what.
3. **Stop** on a bound step. Do not install the missing SDK or pipeline to make the tutorial work. Do not write a
   partial shim that pretends to provide it.
4. **Flag** it: write the gap as a ticket row in `docs/BACKLOG.md` ([CC] for code, [TERM] for anything that needs the
   editor or headset to measure), or as a note for the R8 pipeline gate if only URP or the Core SDK can provide it.
5. If the source is an agent skill or plugin, it also goes through `skill-intake` (D-017) before anything from it
   lands.

## Hard bans at a glance (code review)

```bash
# run from the repo root over the files you touched; any hit needs a reason or a fix
git diff --name-only | grep -E '\.(cs|shader|cginc|hlsl|asmdef|json)$' | xargs -r grep -nE \
 'UnityEngine\.Input\b|\bInput\.Get(Key|Axis|Button|Mouse)|GetInstanceID\(|CompilePlayerScripts|OVR[A-Z][A-Za-z]+|com\.meta\.xr|Oculus\.Interaction|MRUK|UnityEngine\.Rendering\.Universal|UniversalRenderPipeline|render-pipelines\.universal|RenderPipelineManager|ScriptableRenderPass|#pragma geometry|OpenSceneMode\.Single'
```

`python3 -I tools/checks/run_all.py` runs the repository's own static checks (banned APIs, stereo macros, budgets)
once rework R1-P1 lands them; prefer it to the grep above when it exists.

## Things that look harmless and are not

- **`FindObjectOfType` / new singletons.** 77 `Find*` sites and 18 singletons exist; the R1 budget ratchet lets the
  count fall, never rise. Pass references or use the existing service instead.
- **`#pragma multi_compile_instancing` "for stereo".** It gates GPU instancing (`INSTANCING_ON`), not stereo
  (`STEREO_INSTANCING_ON` is added by Unity itself). Do not add it to make shaders "consistent" (CS-096).
- **`CommandBuffer.SetInstanceMultiplier` or a hardcoded `instanceCount: 2`** on `DrawProcedural`. Whether BiRP already
  applies the multiplier is an open [TERM] measurement (the row next to CS-118). Do not add either blindly.
- **`OnRenderImage` image effects.** In this project an effect hung off `OnRenderImage` reaches one eye on the headset;
  a camera `CommandBuffer` reaches both (see the class comment in `Assets/scripts/experience/Bloom.cs`). A 2D
  `RenderTexture` cannot feed a stereo eye texture either, which is why `DrawStars` skips its downscaled target when a
  headset is active.
- **Deferred rendering.** Built-in deferred does not support single-pass instancing; stay forward.
- **Refresh rate and CPU/GPU levels.** No code requests a refresh rate today. The OpenXR Meta display-utilities route
  must be verified (R2-P2-02) before use. In-app CPU/GPU level hints are documented only through `OVRPlugin`, so they
  are not available here; development-only clocks go through `metavr device vrruntime set` (asks for approval).
- **`UnityEngine.Image` in relay scripts.** `Image` resolves to `Unity.AI.Image` in the runner; write
  `UnityEngine.UI.Image`.
- **Secrets.** `Assets/Being/Data/being_keys.asset` is git-ignored and never read into a build log, a doc or a commit
  (AGENTS.md Never 8).

More detail and the evidence behind each rule: [references/translations.md](references/translations.md) and
[references/stack-evidence.md](references/stack-evidence.md).

## Before you hand off

- [ ] No URP/HDRP, OVR, Meta SDK or `UnityEngine.Input` symbol introduced (grep above, or `tools/checks/run_all.py`)
- [ ] New or changed shader: stereo macros, no geometry stage, target at most 4.5 (`stereo-shader-check`)
- [ ] New interaction: works on hands, controllers and mouse/keyboard; goes through the GE layer, not a new rig
- [ ] Player/build setting change made in `Quest3ProjectSetup`, not only in `ProjectSettings/`
- [ ] Anything taken from outside material is translated (and said so) or flagged as a ticket
- [ ] The doc that describes the behaviour (`docs/GDD.md`, `docs/TECHNICAL_OVERVIEW.md`) is updated in the same change
- [ ] What could not be verified in this session is listed for a [TERM] ticket (`unity-verification-ladder`)
