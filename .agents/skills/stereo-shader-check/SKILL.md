---
name: stereo-shader-check
description: "Makes Built-in RP shaders and draw calls correct for Single Pass Instanced stereo on Meta Quest 3 in Cosmic Simulation XR: the stereo macro set and where each goes (appdata, v2f, vert, frag) with a minimal correct vertex/fragment example, no geometry shaders, shader target at most 4.5, surface shaders, DrawProcedural and DrawMeshInstanced rules (no blind SetInstanceMultiplier), how to review a shader diff, how a stereo fault looks (one eye black, missing, doubled or offset; invisible over Link, which is Multi Pass), the static check tools/checks/stereo_macros.py, and the one-eye-at-a-time device check. Use this skill whenever creating, editing, porting or reviewing a .shader, .cginc or .hlsl file, a material's shader, a CommandBuffer, DrawProcedural, DrawMeshInstanced, Graphics.Draw*, Blit, image effect or camera setup, and whenever someone reports something visible in one eye only, missing in the headset, doubled, swimming, at the wrong depth, or fine on Link but broken on the Quest."
license: MIT
compatibility: "Unity 6000.6.0f1, Built-in RP (CGPROGRAM, UnityCG.cginc), OpenXR 1.18, Unity OpenXR Meta 2.6.1, Meta Quest 3 (Android, Vulkan, Single Pass Instanced); Windows/Link Multi Pass. XRI 3.6.0, XR Hands 1.9.0, Input System 1.20 unaffected."
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "docs/SHADER_STEREO_AUDIT.md; Assets/shaders/sun_shader.shader, nebula_card_shader.shader, cosmic_web_points_shader.shader; docs/BACKLOG.md CS-095, CS-096, CS-118; docs/rework/roadmaps/R1_VERIFICATION.md P1-02, R2_DEVICE_AND_PERFORMANCE.md P1-05, P2-01; Unity 6000.6 manual (single-pass instancing), summarised in our words."
---

# Stereo shader check (Single Pass Instanced, Built-in RP)

The shipping Quest build renders both eyes in **one pass** (Single Pass Instanced, multiview on the device). A shader
learns which eye it is drawing only through Unity's stereo macros. Without them it draws **both eyes with eye 0's
matrices**, or into one eye only. Editor Play is mono and Link is **Multi Pass**, so neither shows the fault.

## Critical rules

1. **Every custom vertex/fragment shader carries the four stereo macros** (`UNITY_VERTEX_INPUT_INSTANCE_ID`,
   `UNITY_VERTEX_OUTPUT_STEREO`, `UNITY_SETUP_INSTANCE_ID`, `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO`), in every pass.
2. **`UNITY_SETUP_INSTANCE_ID(v)` comes before any read of `unity_ObjectToWorld`, `UNITY_MATRIX_*`,
   `_WorldSpaceCameraPos` or `UnityObjectToClipPos`.** Hoist `v2f o;` to the top of `vert` if it was declared later.
3. **Eye-dependent fragment work needs the post-vertex macro**: `UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)` first in
   `frag` when it reads `_WorldSpaceCameraPos`, `_CameraDepthTexture`, a screen-space texture or any per-eye uniform.
4. **No geometry shaders** (`#pragma geometry`), **`#pragma target` at most 4.5**, forward rendering only.
5. **Surface shaders** get the macros from Unity's surface-shader generator; do not hand-patch them. Prefer a
   vertex/fragment shader for new work.
6. **`#pragma multi_compile_instancing` is not a stereo fix.** It gates GPU instancing (`INSTANCING_ON`); the stereo
   keyword (`STEREO_INSTANCING_ON`) is added by Unity itself. Do not add it "for consistency" (CS-096).
7. **`DrawProcedural` / `DrawMeshInstanced`: do NOT add `CommandBuffer.SetInstanceMultiplier` or a hardcoded
   `instanceCount: 2`.** Whether BiRP already applies the instance multiplier to an app-injected command buffer is an
   open [TERM] measurement (the CS-118 [TERM] row in `docs/BACKLOG.md`; R2-P2-01). Getting it wrong doubles the
   geometry or blanks the right eye. Until measured, procedural shaders follow `cosmic_web_points_shader` and the C#
   call stays as it is.
8. **Static check before hand-off:** `python3 -I tools/checks/stereo_macros.py` (or `tools/checks/run_all.py`).
9. **Only the device proves it**: Android build, a person closes one eye at a time in every place. `metavr`
   screenshots composite both eyes and cannot show a one-eye fault. A Link session is not evidence.

## Where each macro goes

| Macro | Goes in | Why |
|---|---|---|
| `UNITY_VERTEX_INPUT_INSTANCE_ID` | `appdata` (and `v2f` if `frag` calls `UNITY_SETUP_INSTANCE_ID(i)`) | Carries the instance/view id into the vertex stage |
| `UNITY_VERTEX_OUTPUT_STEREO` | `v2f` | Reserves the render-target slice / eye index output |
| `UNITY_SETUP_INSTANCE_ID(v)` | first statement of `vert` after `v2f o;` | Sets `unity_StereoEyeIndex`, which selects the eye's matrices |
| `UNITY_INITIALIZE_OUTPUT(v2f, o)` | `vert`, after the setup (recommended) | Zeroes the struct so no field is left undefined |
| `UNITY_TRANSFER_INSTANCE_ID(v, o)` | `vert`, only if `v2f` carries the instance id | Needed for `UNITY_SETUP_INSTANCE_ID(i)` in `frag` |
| `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o)` | `vert`, after the setup | Writes the slice index so the fragment lands in the right eye |
| `UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)` | first line of `frag`, only when `frag` is eye-dependent | Restores the eye index in the fragment stage |

## Minimal correct shader

```hlsl
Shader "CosmicSimulation/Examples/StereoUnlit"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5                       // never above 4.5; no #pragma geometry
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_ST;
            fixed4 _Color;

            struct appdata
            {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID       // 1. instance/view id in
            };

            struct v2f
            {
                float4 pos : SV_POSITION;            // SV_POSITION, not POSITION
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO           // 2. eye slice out
            };

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);          // 3. before ANY matrix or camera read
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); // 4. write the slice
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                // Add UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); here only if frag reads
                // _WorldSpaceCameraPos, _CameraDepthTexture or a screen-space texture.
                return tex2D(_MainTex, i.uv) * _Color;
            }
            ENDCG
        }
    }
}
```

In-repo references to copy from: `Assets/shaders/sun_shader.shader` (vertex-only stereo),
`Assets/shaders/nebula_card_shader.shader` (depth-texture fetch in `frag`, with `UNITY_SETUP_INSTANCE_ID(i)` and
`UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)`), `Assets/shaders/cosmic_web_points_shader.shader` (procedural draw:
`SV_VertexID` plus `UNITY_VERTEX_INPUT_INSTANCE_ID` in `appdata`). More patterns (multi-pass shaders, procedural
draws, screen-space textures, full-screen quads): [references/patterns.md](references/patterns.md).

## Reviewing a shader diff

For every changed or new `.shader` / `.cginc`, check each pass:

1. `appdata` has `UNITY_VERTEX_INPUT_INSTANCE_ID`; `v2f` has `UNITY_VERTEX_OUTPUT_STEREO` and an `SV_POSITION`.
2. `vert` starts `v2f o; UNITY_SETUP_INSTANCE_ID(v); ... UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);` and nothing
   eye-dependent is read above the setup line (watch for `mul(unity_ObjectToWorld, ...)` in a variable initialiser).
3. `frag`: does it read `_WorldSpaceCameraPos`, `_CameraDepthTexture`, `_GrabTexture`, `ComputeScreenPos` output or
   any per-eye uniform? Then `UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)` is its first line (and `v2f` carries the
   instance id if `UNITY_SETUP_INSTANCE_ID(i)` is used).
4. Screen-space textures use `UNITY_DECLARE_SCREENSPACE_TEXTURE` / `UNITY_SAMPLE_SCREENSPACE_TEXTURE`; depth uses
   `UNITY_DECLARE_DEPTH_TEXTURE` + `SAMPLE_DEPTH_TEXTURE_PROJ`.
5. No `#pragma geometry`; `#pragma target` absent or at most 4.5; no `multi_compile_instancing` added "for stereo".
6. C# side: any new `DrawProcedural`, `DrawProceduralIndirect`, `DrawMeshInstanced*`, `RenderMeshInstanced`,
   `Blit` or `OnRenderImage`? `OnRenderImage` reaches one eye here (see `Assets/scripts/experience/Bloom.cs`); use a
   camera `CommandBuffer`. Draw-call instancing follows rule 7.
7. Run `python3 -I tools/checks/stereo_macros.py`, then write the [TERM] device row (below). Mark the change
   *done in code, not run*.

## How a stereo fault shows

| Symptom (in the headset, Android build) | Usual cause |
|---|---|
| Object visible in the left eye only; right eye black or missing it | `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO` missing, or a procedural draw with no right-eye instance |
| Object in both eyes but flat, at the wrong depth, swims when the head turns | `UNITY_SETUP_INSTANCE_ID` missing or placed after a matrix read: both eyes use eye 0's matrices |
| Effect doubled, ghosted or offset in one eye | Instance count doubled on a multiview path, or a screen-space texture sampled without the stereo macros |
| Depth-tested fade, soft particle or ray-march wrong in one eye | `frag` reads depth or camera position without `UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX` |
| Hole punched in the wrong place in one eye | Depth-only (`ColorMask 0`) shader missing macros (the old `occlusion_shader` case) |
| Image effect in one eye only | `OnRenderImage` or a 2D `RenderTexture` blit |
| Looks perfect in the editor and on Link | Expected even when broken: editor is mono, Link is Multi Pass |

## The static check

`tools/checks/stereo_macros.py` (rework R1-P1-02, being built under CS-393) fails on any `.shader` with a vertex stage
that lacks `UNITY_VERTEX_OUTPUT_STEREO` or `UNITY_SETUP_INSTANCE_ID`, on `#pragma geometry`, and on `#pragma target`
above 4.5. It lists C# `DrawProcedural*` / `DrawMeshInstanced*` sites as **warnings only** until the CS-118 [TERM]
measurement settles the rule. Today it is expected to fail on exactly two files:

- `Assets/shaders/screen_compose_shader.shader` and `Assets/shaders/screen_clear_shader.shader` (the galaxy
  render-to-texture compose chain). Their fix is ticket **R2-P2-01**. The backlog note records that the chain is off
  whenever a headset is active and that `screen_clear_shader`'s material key is no longer declared in
  `SpiralGalaxy.cs`; decide "add macros" vs "delete as dead" in that ticket, not as a drive-by.

Four C# sites will show as warnings: `DrawStars.cs`, `OrbitalTrail.cs`, `experience/CosmicWebRenderer.cs`,
`experience/NebulaVolume.cs`.

## The device check ([TERM], `quest-operator`)

1. Build the Android APK (**Cosmic Simulation > Quest 3 > Build APK**); install and cold-launch it.
2. In every place the change can appear (run sheet row N1 in `docs/release/QUEST_RUN_SHEET.md`: Cosmic Web,
   Galaxies, Milky Way, a nebula, Solar System, Sagittarius A*, plus hands row G1), the person in the headset closes
   the **left** eye, then the **right**.
3. Pass line: each eye alone shows everything both eyes show (bodies, orbit lines, star clouds, labels, the shell,
   hands and rays), nothing missing, black, doubled or offset. Fail: write the place and exactly what vanished in
   which eye.
4. Record it in `docs/release/runs/<YYYY-MM-DD>-stereo.md`. A composited `metavr capture screenshot` may illustrate
   the run but is not the evidence.

[TERM] row template for the cloud session:

```markdown
| CS-### | TERM | Verify <ID> stereo on the Android build: compile clean; one eye at a time in <places>; pass = each eye shows <objects>, nothing missing/black/doubled | <ID> | todo |
```
