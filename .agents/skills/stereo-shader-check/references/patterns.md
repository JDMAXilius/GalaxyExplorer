# Stereo patterns beyond the minimal shader

Part of `stereo-shader-check`. Each pattern names the file in this repo that already does it correctly; copy from
the file, not from memory.

## Contents

1. Fragment stage reads depth or the camera (soft edges, ray-marches)
2. Procedural draws from a StructuredBuffer (`SV_VertexID`)
3. Multi-pass shaders
4. Full-screen quads and clears
5. Screen-space textures
6. Shaders that only write depth
7. GPU instancing vs stereo instancing
8. The draw-call multiplier question (CS-118)
9. Render modes, and why Link proves nothing

## 1. Fragment stage reads depth or the camera

Reference: `Assets/shaders/nebula_card_shader.shader`.

```hlsl
struct v2f
{
    float4 pos : SV_POSITION;
    float4 screenPos : TEXCOORD0;
    UNITY_VERTEX_INPUT_INSTANCE_ID        // frag will call UNITY_SETUP_INSTANCE_ID(i)
    UNITY_VERTEX_OUTPUT_STEREO
};

UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);

v2f vert (appdata v)
{
    v2f o;
    UNITY_SETUP_INSTANCE_ID(v);
    UNITY_INITIALIZE_OUTPUT(v2f, o);
    UNITY_TRANSFER_INSTANCE_ID(v, o);
    UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    o.pos = UnityObjectToClipPos(v.vertex);
    o.screenPos = ComputeScreenPos(o.pos);
    return o;
}

fixed4 frag (v2f i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i);
    UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);   // before the depth fetch
    float raw = SAMPLE_DEPTH_TEXTURE_PROJ(_CameraDepthTexture, UNITY_PROJ_COORD(i.screenPos));
    ...
}
```

The highest-risk case in the app was `black_hole_gravitational_lensing_disc_optimized_shader`: it ray-marches from
`_WorldSpaceCameraPos` per pixel, so a missing post-vertex macro gives a plausible but wrong image rather than an
obviously broken one. Treat every per-pixel camera read the same way.

## 2. Procedural draws from a StructuredBuffer

Reference: `Assets/shaders/cosmic_web_points_shader.shader` (drawn by `experience/CosmicWebRenderer.cs`).

There is no mesh, so the only real vertex input is `SV_VertexID`. The instance id still goes in `appdata`, because
that is where `UNITY_SETUP_INSTANCE_ID` looks for it under single-pass instanced:

```hlsl
struct appdata
{
    uint vid : SV_VertexID;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
// vert: UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_OUTPUT(v2f, o);
//       UNITY_TRANSFER_INSTANCE_ID(v, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
// then expand the quad from v.vid / 6 and the buffer.
```

The same shape applies to the star layers (`spiral_stars_*_shader`, quads from `cginc/StarQuad.cginc`, drawn by
`DrawStars.cs`), the orbit trails (`orbital_trail_shader`, `OrbitalTrail.cs`) and the nebula volume
(`CosmicSimulation/NebulaVolume`, drawn by `experience/NebulaVolume.cs`). Those shaders carry the macros today; the
open question is the C# instance count (section 8).

## 3. Multi-pass shaders

Every `Pass` is compiled separately: each pass needs its own `appdata`/`v2f` macros and its own setup lines.
Reference: `Assets/shaders/hand_outline_shader.shader` (a `ColorMask 0` depth prepass, then the blended rim pass,
both with the full set).

## 4. Full-screen quads and clears

A screen-aligned quad written straight in clip space (`o.vertex = float4(v.vertex.xy, 1, 1)`) has no parallax to get
wrong, but under single-pass instanced it still has to land in **both** slices, so it still needs
`UNITY_VERTEX_OUTPUT_STEREO` + `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO`. Watch the output semantic: a `v2f` that
declares `float4 vertex : POSITION` instead of `SV_POSITION` must be changed in the same editor-verified step (the
old `occluder_shader` case).

The two open offenders are of this family: `screen_compose_shader` (four passes, only pass 0 has a caller, through
two `CommandBuffer.Blit` calls in the galaxy chain) and `screen_clear_shader` (material key no longer declared in
`SpiralGalaxy.cs`). The chain is skipped while a headset is active. R2-P2-01 decides: macros in both, or deletion of
what is dead, with a reachability check (`tools/checks/asset_graph.py` once it exists) before deleting.

## 5. Screen-space textures

Under single-pass instanced a camera-sized texture is a texture **array** (one slice per eye). Declare and sample it
with `UNITY_DECLARE_SCREENSPACE_TEXTURE(_Tex)` and `UNITY_SAMPLE_SCREENSPACE_TEXTURE(_Tex, uv)` after
`UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i)`. A plain `sampler2D` reads slice 0 in both eyes. For blits from C#, use
a camera `CommandBuffer` (as `Assets/scripts/experience/Bloom.cs` does), never `OnRenderImage`, which reaches one eye
on the headset in this project.

## 6. Shaders that only write depth

`ColorMask 0` shaders write nothing visible but do write depth. Without the macros they write the left eye's depth
into the right eye and punch holes in the wrong place there (`occlusion_shader` before the September fix). Give them
the full set like any other shader.

## 7. GPU instancing vs stereo instancing

| | GPU instancing | Stereo instancing |
|---|---|---|
| Keyword | `INSTANCING_ON` | `STEREO_INSTANCING_ON` (and `STEREO_MULTIVIEW_ON` on Android) |
| Enabled by | `#pragma multi_compile_instancing` + the material's GPU-instancing flag | Unity, automatically, from the XR render mode |
| Needed for stereo | No | Yes (via the macros) |

`TMP_SDF-Mobile.shader` ships the full macro set with no `multi_compile_instancing` and renders in both eyes.
Adding the pragma costs a variant per pass and, where `v2f` declares the instance id without
`UNITY_TRANSFER_INSTANCE_ID`, produces a partly initialised output in the `INSTANCING_ON` variant.

## 8. The draw-call multiplier question (CS-118)

What is known (research note in `docs/BACKLOG.md`, 12 Sep 2026):
- On Android the shipping build is multiview: the driver instantiates the draw per view, so `instanceCount` 1 is
  correct there and a hardcoded 2 would double the geometry on the platform that ships.
- Under true single-pass instanced (a Link session forced away from its Multi Pass default) the count must be
  doubled, because the eye is derived from the instance id; at count 1 the right eye gets nothing.
- `CommandBuffer.SetInstanceMultiplier` is the documented mechanism; URP calls it automatically. Whether BiRP applies
  it to an app-injected command buffer at a `CameraEvent` has **not** been measured.

So: do not add `SetInstanceMultiplier`, do not gate on `XRSettings.stereoRenderingMode`, do not hardcode a count.
The [TERM] measurement decides; R2-P2-01 applies the result to all four sites at once. If a change you are making
touches one of those sites, leave the instance count exactly as it is and say so in the report.

## 9. Render modes, and why Link proves nothing

`Assets/XR/Settings/OpenXR Package Settings.asset` stores `m_renderMode: 1` (Single Pass Instanced) for Android and
`0` (Multi Pass) for Standalone; the enum is `MultiPass = 0, SinglePassInstanced = 1` in the OpenXR package's
`OpenXRRenderSettings.cs`. In Multi Pass each eye gets its own draw, so a shader with no macros renders correctly over
Link and hands back a false all-clear. Desktop and editor Play are mono. The only valid stereo evidence is the
Android build in the headset, one eye at a time.
