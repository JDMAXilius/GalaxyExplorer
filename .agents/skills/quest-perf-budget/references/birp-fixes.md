# Over budget in the Built-in Render Pipeline: what to change

Ordered by what usually pays most on Quest 3 for this app (passthrough, transparent galaxy and nebula layers, many bodies
and labels). Pick from the measured bottleneck, not from this list's order. Each change is a [CC] ticket with the place,
the number before and the expected effect; the [TERM] re-measure uses the same protocol.

Things that are **not available** here and must not be proposed as fixes: Application SpaceWarp (URP motion vectors),
the SRP Batcher, URP's render-scale and foveation features, `OVRManager` performance levels. Moving to URP is decision
R8-P2, pulled forward only if a place cannot reach 72 Hz after this list.

## GPU-bound

| Fix | Check before | Watch out |
|---|---|---|
| Cut overdraw in nebulae and the galaxy: fewer stacked transparent layers, smaller quads trimmed to the visible sprite, lower particle counts close to the eye | Frame Debugger draw list; RenderDoc per-draw cost on a Development Build | Visual sign-off: overlays carry the look of the place |
| Cutout instead of blending where edges allow | the shader's blend mode | alpha-to-coverage needs MSAA |
| Cheaper fragment shaders on large surfaces (no per-pixel loops, fewer texture samples, half precision where safe) | shader source | every custom shader keeps the stereo macros and `#pragma target` ≤ 4.5, no geometry stage |
| Texture memory and bandwidth: ASTC 6x6, max 2048 on Android, mipmaps on for in-world textures; run **Cosmic Simulation → Quest 3 → Apply Android Asset Overrides** | Inspector Android tab per texture | UI sprites seen face-on at a fixed distance may keep mipmaps off |
| Eye-buffer resolution scale, foveation level | R2-P2-05 decision first | decision, not a quick fix; `m_foveatedRenderingApi: 1` behaviour on BiRP is unconfirmed |
| Refresh rate 90 → 72 | R2-P2-02 | 72 Hz is already the baseline |

## Draw calls and SetPass (CPU render cost)

| Fix | How |
|---|---|
| Share materials | assign `sharedMaterial`; never touch `renderer.material` at run time (it clones the material and breaks batching); per-object colour through `MaterialPropertyBlock` with instanced properties |
| GPU instancing for repeated meshes (bodies of one kind, markers, label quads) | material "Enable GPU Instancing"; custom shaders add `#pragma multi_compile_instancing` and `UNITY_VERTEX_INPUT_INSTANCE_ID` / `UNITY_SETUP_INSTANCE_ID` (already required for Single Pass Instanced) |
| Static batching for scenery that never moves | mark Static; it raises memory, so not for large unique meshes |
| One TMP font asset and material for all labels | label count × materials is a common SetPass leak |
| Atlas UI sprites | a canvas draws in as few batches as it has materials and textures |
| Split canvases | static and dynamic parts on separate canvases; any child change rebuilds its whole canvas |
| `raycastTarget` off | on every graphic that is not pressable (also cuts raycast cost) |
| Fewer cameras | each extra camera re-renders its layers |

The Built-in RP's dynamic batching only helps very small meshes and costs CPU; measure before enabling it.

## Triangles

- LOD groups or lower-tessellation meshes for bodies that are small on screen; orbit lines with fewer segments when far.
- Count with the Unity Profiler's Rendering module on a Development Build, per place.

## CPU (main thread)

| Fix | How |
|---|---|
| Fewer per-frame callbacks | hundreds of objects each with `Update`: move to one ticker iterating an array of structs; Burst/Jobs only if a profile says the loop is the cost |
| No allocation per frame | Profiler GC Alloc column; no LINQ, string building or boxing in hot paths |
| No runtime `Find*` or `GetComponent` in loops | cache references; the R1 budget ratchet blocks new runtime `Find*` |
| UI polling | event-driven read-models (FX-UI-10); `Update` in UI panels today is a known target |
| Physics | fewer active colliders and rigidbodies in places that do not need them |
| Scene switch hitch (run sheet L2) | load asynchronously; prewarm shaders used on arrival |

## Memory and leaks

`metavr perf memory-snapshot --app com.jdmaxilius.cosmicsimulationxr -o Logs/quest/<date>-mem --label before-<place>`
before and after a place switch, and the Unity Memory Profiler on a Development Build; growth across repeated switches is
a leak across additive scene loads.

## After any fix

Re-run the place with the same protocol and compare: `metavr perf compare <before> <after>`. Report the number, not the
intent.

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
