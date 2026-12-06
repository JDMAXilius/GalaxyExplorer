---
name: quest-perf-budget
description: Quest 3 performance measurement and budgeting for Cosmic Simulation XR (Built-in RP, OpenXR, passthrough). Covers the capture protocol (charging boost off, passthrough clock caps, Development Build only for markers, 10 minutes per place), OVR Metrics Tool CSV, metavr perf capture --mode vr, perf analyze-trace, perf compare, reading a Perfetto trace (frame timing, GPU- or CPU-bound, stale frames), Meta's draw-call and triangle budgets, VRC.Quest.Performance.1, the FX-PERF-01 target (72 fps, p95 13.9 ms, passthrough on) and Built-in RP fixes when over budget. Use it whenever a task mentions fps, frame time, frame drops, stutter, hitching, GPU or CPU bound, draw calls, SetPass, batching, triangles, overdraw, thermal throttling, Perfetto, simpleperf, OVR Metrics, a perf baseline, a budget or PERF_BUDGET.md, and before claiming any change made the app faster or slower. Device steps run in the terminal session; analysis and fixes can run anywhere.
license: Apache-2.0 (modified)
compatibility: Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, Unity OpenXR Meta 2.6.1, XRI 3.6.0, Meta Quest 3 (Horizon OS), metavr 1.11.0
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "meta-quest/agentic-tools hz-perfetto-debug and hz-simpleperf-debug (main, read 2026-12-06); Meta CPU and GPU levels, OVR Metrics Tool, Unity performance and VRC.Quest.Performance.1 pages; docs/rework/roadmaps/R2_DEVICE_AND_PERFORMANCE.md"
---

# Quest performance budget

How to get honest frame numbers from a Quest 3 for this app, what the numbers must be, and what to change in a Built-in
Render Pipeline project when a place is over budget. Device mechanics (install, launch, logs, the run file) are in
`quest-device-run`; this skill adds the measurement.

## Rules that are never broken

1. **Charging boost off before any number.** A USB or AC connection raises the GPU ceiling to 640 MHz and the CPU to
   2.21 GHz while the reported level stays the same, so cabled numbers look better than the player's. Run
   `adb shell setprop debug.crcs.disable_charging_boost 1` (asks: it changes the device), or unplug and use Wi-Fi adb.
   Clear it afterwards with `adb shell setprop debug.crcs.disable_charging_boost ""`.
2. **Passthrough caps the clocks.** With passthrough on, Quest 3 is held to **CPU level 3 and GPU level 2** (GPU 3 while the
   boundary is visible). This app runs in passthrough by default, so its budget is the capped one. Write "passthrough on,
   CPU L3 / GPU L2" next to every passthrough number, and say which Room mode (passthrough, dimmed, full dark) was measured.
3. **Budget numbers come from the build players get.** A Development Build adds overhead but is the only way custom
   `ProfilerMarker`s reach Perfetto. Take budget numbers from a non-development APK and use a Development Build only to
   find where the time goes. Write which one in the run file.
4. **10 minutes per place** for an FX-PERF verdict. Thermal effects appear after about ten minutes; a 30-second look is
   a quick read (run sheet L1), not a verdict.
5. **No SpaceWarp.** Application SpaceWarp needs per-object motion vectors, which Unity provides in URP, not in the Built-in
   RP. Half-rate rendering is therefore not available to this app: every place must render at the full refresh rate.
6. **Compare like with like.** Same build type, same Room mode, same place, same charging-boost state, same refresh rate.
   A before/after pair that differs in any of these is not a comparison.
7. **Do not pin levels in the shipped app.** `metavr device vrruntime set --cpu-level … --gpu-level …` and
   `setprop debug.oculus.cpuLevel/gpuLevel` are for experiments only (asks; reset afterwards). There is no OVRPlugin
   here, so the app runs at the runtime default (SustainedHigh) unless R2-P2-03 finds an OpenXR way.

## Targets

| Measure | Target | Source |
|---|---|---|
| **FX-PERF-01** | every place ≥ 72 fps rendered, **p95 frame time ≤ 13.9 ms**, over 10 minutes, passthrough on, charging boost off | project (`05_SPECS_AND_FIXTURES.md`) |
| Store floor, VRC.Quest.Performance.1 | an allowed refresh rate (72, 80, 90, 96, 100 or 120 Hz; 96-120 not on every device) and **at least 60 fps rendered**; half the refresh rate only with Application SpaceWarp and motion vectors (not available here); loading screens and full-screen fades exempt; tested with OVR Metrics over the content or 45 minutes, whichever is shorter | Meta VRC page, 25 Nov 2026 |
| Meta's Unity guidance | interactive apps at least 72 fps | Meta Unity performance page |
| Refresh rate | **72 Hz** baseline (13.9 ms budget); 90 Hz (11.1 ms) only where a place shows headroom (R2-P2-02); 120 Hz = 8.3 ms | R2 |
| Draw calls, Quest 3 | **200-300** for a busy simulation, 400-600 medium, **700-1000** light | Meta Unity performance page |
| Triangles, Quest 3 | **1.3-1.8 million** | same |
| Stale frames | < 5% good, > 10% serious, > 25% critical | hz-perfetto-debug |
| Main thread | < 80% of the frame budget; > 95% critical | hz-perfetto-debug |
| GPU utilisation | < 85%; > 95% critical | hz-perfetto-debug |
| Frame time std dev | < 1 ms; > 2 ms warning | hz-perfetto-debug |

**Conflicting draw-call numbers.** Meta's agent skill hz-perfetto-debug flags draw calls above 200 as a warning (target
under 100), while Meta's Unity performance page budgets 200-300 for a busy Quest 3 scene. Use the performance page as the
budget and treat 200 as an early alarm: above 200, look at batching before the place grows further. Per-place budgets
land in `docs/release/PERF_BUDGET.md` (R2-P3-01); once it exists it wins over this table.

The thermal VRC (Performance.2) was retired in October 2024, but sustained clocks still matter (R2-P3-03, 30-minute run).

## Protocol for one place

Terminal session, one device. Every step that changes the headset asks first.

1. **Once per headset:** install OVR Metrics Tool from the store. Install it **before** launching the app; installing it
   while the app runs force-closes the app. Optionally fetch the trace processor ahead of time: `metavr tools install
   perfetto` (asks: host install).
2. **Prepare:** battery above about 50%; `adb logcat -G 16M`; `adb shell setprop debug.crcs.disable_charging_boost 1`.
3. **OVR Metrics CSV on** (and the HUD only if a person is watching; the overlay can disturb rendering and input, so turn
   it off before filing a bug):
   ```
   adb shell am broadcast -n com.oculus.ovrmonitormetricsservice/.SettingsBroadcastReceiver -a com.oculus.ovrmonitormetricsservice.ENABLE_CSV
   adb shell am broadcast -n com.oculus.ovrmonitormetricsservice/.SettingsBroadcastReceiver -a com.oculus.ovrmonitormetricsservice.ENABLE_OVERLAY
   ```
4. **Cold launch:** `metavr app launch com.jdmaxilius.cosmicsimulationxr --cold-start --wait-for-idle --verify`.
5. **Go to the place** and leave it running in its normal state for 10 minutes (bodies orbiting, labels as default, the
   shell open as a player would have it). Note what is on screen.
6. **Perfetto at minutes 1, 5 and 9** (10 s each; `-o` names must be unique, a reused name overwrites):
   ```
   metavr perf capture --app com.jdmaxilius.cosmicsimulationxr --mode vr --duration 10000 -o <date>-<place>-m1
   ```
   Add `--gpu-render-stage --xr-runtime` with `--mode custom` when GPU passes are the question.
7. **Pull the CSV** (from `/sdcard/Android/data/com.oculus.ovrmonitormetricsservice/files/CapturedMetrics/`):
   ```
   metavr files pull -d <serial> /sdcard/Android/data/com.oculus.ovrmonitormetricsservice/files/CapturedMetrics/ Logs/quest/<date>-perf/
   ```
8. **Analyse** each trace:
   ```
   metavr perf analyze-trace <date>-<place>-m1 --app com.jdmaxilius.cosmicsimulationxr --focus frames --report-out Logs/quest/<date>-perf/<place>-m1.md
   ```
   `--focus` also takes `overview`, `gpu`, `cpu`, `threads`; `--json-out <file>` for numbers a script can read.
9. **Record** in the run file: average and minimum fps and stale-frame % from the CSV over the 10 minutes; p50 and p95
   frame time across the three traces; GPU and CPU utilisation; CPU/GPU level seen; draw calls and triangles from the
   Unity Profiler on a Development Build (or RenderDoc) if the ticket asks for them.
10. **Restore:** clear the charging-boost prop, turn the OVR Metrics overlay off, `metavr device vrruntime reset` if
    anything was set.

Release candidates: `metavr perf compare <last-baseline> <new>`; more than 10% worse on any place blocks the candidate
(FX-PERF-03, R2-P3-02).

## Reading the numbers

Detail, SQL and Unity markers: `references/reading-traces.md`.

- **Trace valid?** At least 2 s and thousands of slices; under 1 s or under 1000 slices means capture again.
- **Frame interval vs frame work.** fps comes from the interval between frames. The work is the main-thread `PlayerLoop`
  minus the wait for the runtime (`xrWaitFrame` / `PhaseSync`, normally 1-4 ms of idle; never report that wait as cost).
- **GPU-bound:** app GPU time near or above the budget (13.9 ms at 72 Hz) while the main thread has slack. Look at
  overdraw, fill, shader cost, resolution.
- **CPU-bound:** `PlayerLoop` work near the budget, the render thread waiting on the main thread, GPU idle. Look at
  scripts, physics, canvas rebuilds, garbage collection.
- **Stale frames:** the compositor reused the previous frame. A stale rate above 10% is serious even if average fps looks
  fine; check the worst consecutive run in OVR Metrics' Advanced preset.
- **Spiky, not slow:** frame-time standard deviation above 2 ms. Look for GC, synchronous loads, scene switches, thermal.
- Built-in RP has **no `RenderPipelineManager.DoRenderLoop` marker**: that is SRP. Expect `Camera.Render` and
  `PostLateUpdate.FinishRendering`. On Android (Single Pass Instanced) one eye-buffer pass per frame is normal; two passes
  suggest something is rendering multi-pass.

## When a place is over budget (Built-in RP)

Work from the measured bottleneck, worst place first (R2-P2-04). Full list with checks: `references/birp-fixes.md`.

- **Draw calls / SetPass:** share materials (`sharedMaterial`, never `renderer.material` at run time, which clones);
  GPU instancing on repeated bodies, labels and markers (custom shaders need `#pragma multi_compile_instancing` and the
  instancing macros, which are the same macros Single Pass Instanced needs); static batching for static scenery; one TMP
  font atlas and material across labels; atlas UI sprites so a canvas draws with one material.
- **Canvases:** split static and dynamic canvases (any child change rebuilds its canvas); `raycastTarget` off on
  everything not pressable; no layout groups on canvases that change every frame.
- **Overdraw** (likely worst in the nebulae and the galaxy): fewer and smaller transparent layers, tighter quads around
  sprites, cutout where blending is not needed, no full-screen transparent quads beyond the Room dim layer.
- **Textures:** ASTC (project policy ASTC 6x6, max 2048 on Android), mipmaps on in-world textures, **Cosmic Simulation →
  Quest 3 → Apply Android Asset Overrides** to apply the policy.
- **Triangles:** LOD or lower tessellation for distant bodies and orbit lines.
- **CPU:** fewer per-frame `Update` callbacks on many objects (one ticker over structs where hundreds exist), no
  per-frame allocations, no runtime `Find*`.
- Foveation, refresh rate and eye-buffer resolution are decisions (R2-P2-02, R2-P2-05), not quick fixes: measure, then
  propose them as tickets.

Every fix is a [CC] row; every [CC] fix that lands becomes a [TERM] re-measure with the same protocol.

## simpleperf (CPU hotspots, small)

`metavr perf simpleperf classify --app com.jdmaxilius.cosmicsimulationxr --duration 10` sorts a CPU problem into CPU-,
memory- or I/O-bound; `record` (default 4000 Hz) finds hot functions. It needs a debuggable build or `<profileable
android:shell="true" />` in the manifest (written by `Quest3Manifest.cs`; adding it is a [CC] change), and the device must
expose PMU counters. Whether a Unity Development Build is debuggable enough for simpleperf here: **verify**. IL2CPP frames
show mangled C++ names.

## Attribution

Adapted from meta-quest/agentic-tools hz-perfetto-debug and hz-simpleperf-debug (Apache-2.0, © Meta Platforms, Inc.;
licence text in LICENSE-APACHE-2.0.txt); rewritten and modified for Cosmic Simulation XR.
