# R2 · Device truth and performance

**Goal.** Replace "done in code, not run" with measured facts on a Meta Quest 3, then fix what the numbers show and keep
them fixed. **Why early:** the render-pipeline and Meta-SDK decisions (R8), the necessity of every optimisation, and 43
unverified backlog rows all depend on device numbers that do not exist yet.

| | |
|---|---|
| Lead | Terminal operator (`quest-operator`) · principal engineer for fixes |
| Depends on | R0-P3 (metavr) |
| Unlocks | G2 (baseline), R8-P2 (pipeline gate), R3-P3 priorities, R7 performance headroom |
| Exit gates | **G2 Baseline measured** (P1) · **G4p Performance at target** (P2) |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Baseline device pass | TERM | M | R0-P3 |
| P2 | Fix what the numbers show | CC + TERM | L | P1 |
| P3 | Budgets enforced | CC + TERM | S | P2, R1-P5 |

### P1 · Baseline device pass
Measurement protocol (from Meta's docs): USB charging boost disabled (`setprop debug.crcs.disable_charging_boost 1`), note that
passthrough caps Quest 3 at CPU level 3 / GPU level 2, Development Build only for custom Perfetto markers, 10 minutes per place.
- **R2-P1-01** Full `QUEST_RUN_SHEET.md` pass (CS-382) with logcat saved per run.
- **R2-P1-02** Microphone diagnosis (CS-372): device list, permission flows (allow, deny, deny twice, re-enable), pause mid-listen.
- **R2-P1-03** Quest wave verification (CS-384, needs the UI 2 shell prefab rebuilt first).
- **R2-P1-04** Per place (Intro, Solar System, Milky Way, Sagittarius A*, nebulae, galaxies, Cosmic Web): OVR Metrics CSV (fps,
  frame time, GPU/CPU utilisation, stale frames), one Perfetto trace, draw calls and triangles from the Unity profiler.
- **R2-P1-05** Per-eye screenshots of every place (stereo truth; only the device shows Single Pass Instanced output).
- **R2-P1-06** Link investigation CS-386 (every second editor Play fails).
- **Deliverable:** `docs/release/runs/<date>-baseline.md` with a table per place; becomes the reference for G2.
- **Exit:** FX-DEV-05 baseline file committed with all places measured.

### P2 · Fix what the numbers show
- **R2-P2-01 Stereo:** stereo macros in `screen_compose_shader` and `screen_clear_shader`; `SetInstanceMultiplier` at the four
  `DrawProcedural` sites (CS-118); per-eye check of the 25 earlier fixes (CS-095).
- **R2-P2-02 Refresh rate:** request the display refresh rate explicitly through the XR display subsystem (72 Hz baseline; 90 Hz
  only where P1 shows headroom); log the granted rate at start.
- **R2-P2-03 Performance levels:** confirm how to set CPU/GPU levels without OVRPlugin (OpenXR performance settings extension via
  Unity OpenXR, if available; else rely on defaults); dev-only `setprop` for experiments.
- **R2-P2-04 Per-place budget fixes** ordered by the worst place: draw calls (Meta: 200-300 busy, up to 700-1000 light scenes),
  triangles (1.3-1.8 M), overdraw in nebulae and the galaxy, texture memory (Android overrides, R3-P3).
- **R2-P2-05 Foveation decision input:** what `m_foveatedRenderingApi: 1` does on BiRP; the URP-only features list for R8.
- **R2-P2-06** CS-195 click-through and any functional failure found in P1, each as its own ticket.
- **Exit:** FX-PERF-01 (every place ≥ 72 fps rendered, p95 frame time ≤ 13.9 ms, 10-minute run, passthrough on),
  FX-STEREO-01 (per-eye screenshots match for every place), FX-MIC-01..03.

### P3 · Budgets enforced
- **R2-P3-01** `docs/release/PERF_BUDGET.md`: per-place budgets for fps, frame time, draw calls, triangles, texture memory, APK size.
- **R2-P3-02** `tools/quest/perf-capture` + `perf compare` against the last baseline on every release candidate; a regression
  over 10% blocks the candidate.
- **R2-P3-03** 30-minute thermal/comfort run (VRC Performance.2 is retired, but sustained clocks still matter for passthrough).

## Risks
- VrApi FPS log lines may not appear for an OpenXR app → rely on OVR Metrics and Perfetto.
- If BiRP cannot reach 72 Hz in some place after P2 → R8-P2 URP spike is pulled forward.
