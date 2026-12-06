# Reading a Perfetto trace and an OVR Metrics CSV

Written for this app: Unity 6000.6, IL2CPP, Vulkan, Built-in RP, OpenXR runtime, Single Pass Instanced on Android.

## metavr perf commands

| Command | Use |
|---|---|
| `metavr perf capture --app <pkg> --mode vr --duration 10000 -o <name>` | frame-focused capture; modes `standard`, `gpu`, `cpu`, `memory`, `lightweight`, `full`, `vr`/`xr`, `custom` |
| `… --mode custom --gpu-render-stage --gpu-metrics --cpu-scheduling --xr-runtime` | choose the data sources yourself |
| `… --launch` | force-stop and launch the app once tracing started (cold-start capture; asks) |
| `metavr perf traces` | list captured sessions |
| `metavr perf load <name>` | parse check only; every analysis command loads the trace itself |
| `metavr perf context <name>` | processes, threads, what is in the trace |
| `metavr perf analyze-trace <name> --app <pkg> --focus frames --report-out <file>.md` | frame summary; `--focus overview\|gpu\|cpu\|frames\|threads`, `--json-out <file>` |
| `metavr perf query <name> "<SQL>"` | run SQL against the trace |
| `metavr perf thread-state <name> <utid>` | where one thread spent its time |
| `metavr perf gpu-counters <name>` | GPU counters; under 20 samples it returns placeholder numbers |
| `metavr perf compare <before> <after>` | before/after diff for release candidates |
| `metavr perf open <name>` | serve to ui.perfetto.dev (gives up after 3 minutes idle) |
| `metavr perf memory-snapshot --app <pkg> -o <dir> --label <label>` | memory snapshot (e.g. before and after a place switch) |

The exact positional form of `perf query`, `perf thread-state` and `perf compare` comes from Meta's skill text and the
CLI reference; check `metavr perf <cmd> --help` before scripting (**verify**). Traces over 10 s run to 100 MB and more;
keep them under `Logs/quest/` and out of git.

Capture length by question: frame timing 2-5 s (10 s used here to get enough frames for a p95), stutter 5-10 s, startup
10-20 s with `--launch`, thermal 30-60 s with `--mode lightweight`.

## Validate first

- Duration at least 2 s, ideally 3-5 s or more. Slice count in the thousands. Fewer than 1000 slices or under 1 s: capture
  again.
- The app process is in the trace: names start `com.jdmaxilius` (exclude `com.oculus%`, `/system%`, `com.android%`).
- App trace events (atrace) are always on; custom `ProfilerMarker`s appear only from a Development Build.

## Unity markers in this pipeline

| Marker | Meaning |
|---|---|
| `PlayerLoop` | one main-thread frame; the frame boundary for Unity |
| `Update.ScriptRunBehaviourUpdate`, `PreLateUpdate…`, `LateUpdate` | script time |
| `PostLateUpdate.FinishRendering`, `Camera.Render` | Built-in RP rendering submission |
| `PhaseSync`, `Gfx.WaitForPresent`, `xrWaitFrame` | waiting for the runtime or GPU: **idle, not cost** (1-4 ms is normal) |
| `xrBeginFrame` → `xrEndFrame` | the app's render window as the OpenXR runtime sees it |
| `BatchRenderer.Flush` | batching work |
| `RenderPipelineManager.DoRenderLoop` | **absent here**: SRP/URP only |

Threads: `UnityMain` (may show truncated, e.g. `UnityMai`), `UnityGfx` (render thread), `Job.Worker N`, GPU completion.
Join on `utid`/`upid`, never raw `tid`/`pid`. Timestamps and durations are nanoseconds. Counters are instantaneous
samples, not averages.

## SQL that answers the common questions

Marker names and table layout follow the standard Perfetto trace processor; confirm on the first trace of a build before
trusting the output (**verify**).

Main-thread frame work (ms) for the app:

```sql
SELECT s.ts, s.dur / 1e6 AS ms
FROM slice s
JOIN thread_track tt ON s.track_id = tt.id
JOIN thread t USING (utid)
JOIN process p USING (upid)
WHERE p.name LIKE 'com.jdmaxilius%' AND s.name = 'PlayerLoop'
ORDER BY s.ts;
```

Frame interval (start to start; this is what fps and the p95 in FX-PERF-01 are about):

```sql
WITH f AS (
  SELECT s.ts FROM slice s
  JOIN thread_track tt ON s.track_id = tt.id JOIN thread t USING (utid) JOIN process p USING (upid)
  WHERE p.name LIKE 'com.jdmaxilius%' AND s.name = 'PlayerLoop'
),
d AS (SELECT (LEAD(ts) OVER (ORDER BY ts) - ts) / 1e6 AS ms FROM f)
SELECT ms FROM d WHERE ms IS NOT NULL ORDER BY ms
LIMIT 1 OFFSET (SELECT CAST(COUNT(*) * 0.95 AS INT) FROM d WHERE ms IS NOT NULL);
```

Swap `0.95` for `0.5` to get p50. Classify frames against the 72 Hz budget: over 13.9 ms is a missed frame; Meta's skill
uses DROPPED above 11.1 ms (the 90 Hz budget), SEVERE above 13.9 ms and CRITICAL above 16.7 ms.

Most expensive slices on the main thread:

```sql
SELECT s.name, COUNT(*) AS calls, SUM(s.dur) / 1e6 AS total_ms, MAX(s.dur) / 1e6 AS max_ms
FROM slice s
JOIN thread_track tt ON s.track_id = tt.id JOIN thread t USING (utid) JOIN process p USING (upid)
WHERE p.name LIKE 'com.jdmaxilius%' AND t.name LIKE 'UnityMa%'
GROUP BY s.name ORDER BY total_ms DESC LIMIT 25;
```

High-frequency small calls (death by a thousand cuts): add `HAVING calls > 1000` and filter `s.dur < 100000` (100 µs).

## GPU questions

- Use `--mode gpu` or `--mode custom --gpu-render-stage`. One eye-buffer surface pass per frame is expected with Single
  Pass Instanced; two per frame suggests multi-pass rendering somewhere.
- High SetPass or many small render stages: batching has failed (shared materials, instancing).
- Correlate `surface#0` passes with eye-buffer resolution and MSAA before blaming shaders.
- Deeper per-draw cost: RenderDoc Meta Fork on a Development Build (Horizon OS v207+); Tile Timeline and per-draw counters.

## OVR Metrics CSV

Files land in `/sdcard/Android/data/com.oculus.ovrmonitormetricsservice/files/CapturedMetrics/`, one row per sample
(about one per second). The Basic preset covers battery, CPU and GPU level, average fps, stale frames, CPU and GPU
utilisation and app GPU time; Advanced adds foveation, early frames, eye-buffer size, compositor GPU time, SpaceWarp fps
and maximum consecutive stale frames. Column names vary by tool version: read the header row and map them; do not assume
(**verify** on the first CSV). Individual HUD stats toggle with
`… -a com.oculus.ovrmonitormetricsservice.ENABLE_STAT --es stat <name>` (examples: `average_frame_rate`, `cpu_level`,
`gpu_level`, `gpu_frequency_MHz`, `battery_temperature_celcius`, `display_refresh_rate`). The app UI opens with
`adb shell am start omms://app`. A CSV gives per-second fps, not per-frame times: take p95 frame time from Perfetto.

From the CSV report: average fps, minimum fps and where it happened, % of samples below 72 and below 60, stale-frame %,
CPU/GPU level held (expect ≤ 3/2 with passthrough), GPU frequency, battery temperature at the end.

## Logcat clues

- `VrApi` FPS lines may not exist for an OpenXR app; their absence is not a fault.
- Thermal: `metavr adb logcat -t ThermalService -l W`; performance falling after about ten minutes is the classic sign.
- GPU frequency now: `adb shell cat /sys/class/kgsl/kgsl-3d0/devfreq/cur_freq` (asks: `shell`).

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
