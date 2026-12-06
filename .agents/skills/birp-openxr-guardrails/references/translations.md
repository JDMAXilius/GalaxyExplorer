# Translating URP and Meta-SDK material to this project

Part of `birp-openxr-guardrails`. Left column: what a tutorial, sample or vendor skill tells you to use. Right
column: what to do here. "Stop + flag" means there is no equivalent in this stack; write a ticket, do not improvise.
Items marked **verify** have not been confirmed on this project's versions; confirm before relying on them and
record the result in the ticket.

## Contents

1. Rendering (URP to Built-in)
2. XR provider (Meta XR Core SDK / OVR to OpenXR)
3. Input (Input Manager to Input System)
4. Interaction (Interaction SDK / XRI starter rigs to the GE layer)
5. Project settings and builds
6. Vendor agent skills known to carry these assumptions

## 1. Rendering (URP to Built-in)

| Source says | Here |
|---|---|
| `HLSLPROGRAM` + `#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"` | `CGPROGRAM` + `#include "UnityCG.cginc"`; vertex/fragment shader with the stereo macros (`stereo-shader-check`) |
| `TransformObjectToHClip(v)` | `UnityObjectToClipPos(v)` |
| `"RenderPipeline" = "UniversalPipeline"` tag, `"LightMode" = "UniversalForward"` | Drop the pipeline tag; `"LightMode" = "ForwardBase"` (or none for unlit) |
| URP Lit / Simple Lit / Unlit material | A project shader in `Assets/shaders/` (copy the closest, for example `planet_shader`, `sun_shader`, `nebula_card_shader`) |
| Shader Graph / VFX Graph asset | Hand-written vertex/fragment shader; particles via `ParticleSystem` or a `CommandBuffer.DrawProcedural` path like `CosmicWebRenderer` (stereo rules apply) |
| `ScriptableRendererFeature`, `ScriptableRenderPass`, `RenderPipelineManager.beginCameraRendering` | `Camera.AddCommandBuffer(CameraEvent.<point>, cb)` (see `OrbitalTrail`, `CosmicWebRenderer`, `Bloom`) |
| URP Volume post-processing (Bloom, Tonemapping) | `Assets/scripts/experience/Bloom.cs` (command buffer, both eyes). No post-processing package is installed |
| `OnRenderImage` effect (BiRP tutorials) | Avoid: reaches one eye on the headset here. Use a camera command buffer |
| `_CameraOpaqueTexture`, Depth Priming, Renderer Data asset | Stop + flag. `_CameraDepthTexture` exists in BiRP when the camera's `depthTextureMode` requests it; copy `nebula_card_shader`'s stereo-correct fetch |
| Application SpaceWarp, motion vectors for ASW | Stop + flag (URP-only on Quest; R8 gate) |
| Foveated rendering (SRP Foveation API, `XRDisplaySubsystem.foveatedRenderingLevel` via URP) | Stop + flag. Unity documents foveation as unsupported on Built-in except through provider plug-ins; the OpenXR "legacy" route needs the Meta Core SDK. Treat as unavailable unless a [TERM] measurement proves otherwise |
| GPU Resident Drawer, Render Graph, Forward+ | Stop + flag (SRP features) |
| Deferred rendering path | Stay forward: Built-in deferred does not support single-pass instancing |
| `Graphics.RenderMeshInstanced` / `DrawMeshInstanced` / `DrawProcedural` with `instanceCount: 2` "for VR" | Do not hardcode. Instance-multiplier behaviour on BiRP is an open [TERM] measurement (row next to CS-118) |

## 2. XR provider (Meta XR Core SDK / OVR to OpenXR)

| Source says | Here |
|---|---|
| `OVRManager`, `OVRCameraRig`, Building Blocks "Camera Rig" | The existing rig `Assets/prefabs/xr/ge_xr_rig.prefab` (XR Origin, Camera Offset, main camera with `TrackedPoseDriver`) |
| `OVRPassthroughLayer`, "Passthrough" Building Block | `ExperienceModeManager` toggles AR Foundation's `ARCameraManager` + `ARSession` with Unity OpenXR Meta's passthrough; camera clear to transparent black |
| `OVRInput.Get(...)` | Input System actions / XRI input readers bound to OpenXR interaction profiles |
| `OVRHand`, `OVRSkeleton`, Interaction SDK hand pose | XR Hands 1.9.0 (`XRHandSubsystem`, `XRHandShape`, gestures), as `XRInputRig` and `PalmPause` already do |
| `OVRManager.display.displayFrequency`, `OVRPlugin.systemDisplayFrequenciesAvailable` | **verify**: Unity OpenXR Meta display utilities (`TryRequestDisplayRefreshRate`), ticket R2-P2-02. Nothing requests a rate today |
| `OVRManager.cpuLevel` / `gpuLevel`, `suggestedCpuPerfLevel` | Not available without `OVRPlugin`. Development only: `metavr device vrruntime set --cpu-level N --gpu-level N` (asks), then `vrruntime reset` |
| `OVRManager.foveatedRenderingLevel` | Stop + flag (see rendering) |
| MRUK, Scene API rooms, Spatial Anchors via Core SDK | Stop + flag. AR Foundation planes/anchors via meta-openxr exist but are unused; adopting them is a design decision |
| Meta Platform SDK (entitlement, achievements, users) | Not in v1 (D-012) |
| Meta XR Simulator | Not available (needs the Core SDK). Desktop mode plus editor play mode is our simulator; the headset is the truth |
| `OVRPlugin` stereo mode "Multiview" | Android here is Single Pass Instanced (multiview under the hood), set in `Assets/XR/Settings/OpenXR Package Settings.asset` and by `Quest3ProjectSetup` |

## 3. Input (Input Manager to Input System)

| Source says | Here |
|---|---|
| `Input.GetKeyDown(KeyCode.Space)` | `Keyboard.current.spaceKey.wasPressedThisFrame` (null-check `Keyboard.current`) |
| `Input.GetMouseButton(0)`, `Input.mousePosition` | `Mouse.current.leftButton.isPressed`, `Mouse.current.position.ReadValue()` |
| `Input.GetAxis("Mouse ScrollWheel")` | `Mouse.current.scroll.ReadValue().y` |
| `Input.GetAxis("Horizontal")` | an `InputAction` with a 2D composite, or `Keyboard.current.aKey/dKey` |
| `StandaloneInputModule` | `XRUIInputModule` (on the rig) / `InputSystemUIInputModule` |
| Queued input that "does nothing" in an unfocused editor | Flush after queueing (see the comment block in `Assets/scripts/Editor/AppCheck.cs`); some keys need "down now, up last frame" handling like `DesktopShortcuts.Pressed` |

## 4. Interaction (Interaction SDK / XRI starter rigs to the GE layer)

| Source says | Here |
|---|---|
| Drop in the XRI Starter Assets "XR Origin (XR Rig)" prefab | Never: extend `ge_xr_rig` instead |
| `XRGrabInteractable` on a planet | `GEInteractable` + `ForceSolver` (Root, Dwell, Attraction, Free, Manipulation) + `ManipulationHandler` |
| `XRSimpleInteractable` button | `GEButton` / `GEInteractable` with `GEInputEvents.ExecuteHierarchy` bubbling |
| Interaction SDK poke / ray / grab | XRI near-far interactors already on the rig, routed by `GEPointer`; poke via `PokeSupport` |
| Hand menu from a sample | `PalmPause` and the existing palm menu (CS-352) |
| Desktop has no equivalent | Add one: `DesktopMouseInput` click/drag, `DesktopShortcuts` key, `DesktopCameraRig` orbit/pan/zoom |

## 5. Project settings and builds

| Source says | Here |
|---|---|
| "Edit Project Settings > Player > ..." | Change the constant in `Assets/build_scripts/Editor/Quest3ProjectSetup.cs`; `ConfigureProject()` rewrites player settings on every build |
| "Run Meta's Project Setup Tool" | Not installed (Core SDK). Menu **Cosmic Simulation > Quest 3 > Configure Project** is ours |
| Edit `AndroidManifest.xml` | `Assets/build_scripts/Editor/Quest3Manifest.cs` through XR Management's manifest provider (D-014) |
| Keystore in Project Settings | Environment variables only, store build only (D-013) |
| Switch Active Input Handling to "Both" | Never (CS-354) |

## 6. Vendor agent skills known to carry these assumptions

Read on 6 Dec 2026 for the rework research; listed so nobody installs them by reflex.
- `meta-quest/agentic-tools` (34 skills, Apache-2.0): Unity skills mostly assume OVR, Interaction SDK, MRUK,
  Movement SDK or URP; `hz-unity-code-review` requires URP. Five are worth rewriting (R0-P2-05..08) via
  `skill-intake`.
- `Unity-Technologies/unity-agent-plugin` (Unity Companion License): its `create-xr` skill's Quest graphics step
  requires URP.
