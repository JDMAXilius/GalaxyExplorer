# Run file template

Path: `docs/release/runs/<YYYY-MM-DD>-<topic>.md` (topic in lowercase-hyphen: `baseline`, `mic-diagnosis`,
`wave-verify`, `stereo-pass`). Screenshots go in `docs/release/runs/<YYYY-MM-DD>-<topic>/` as small PNGs (metavr default
1024 x 1024). Full logcat and Perfetto traces stay out of git under `Logs/quest/<YYYY-MM-DD>-<topic>/` (the `Logs/` folder
and `*.log` are git-ignored); the run file carries excerpts and summaries.

`docs/release/QUEST_RUN_SHEET.md` suggests the older name `<yyyy-mm-dd>_<version>_<what>.md` for a full sheet copy. New runs
use the dash form above and put the version in the header.

Copy from the line below.

---

~~~markdown
# <YYYY-MM-DD> · <topic>

| Field | Value |
|---|---|
| Ticket(s) | <e.g. CS-382, R2-P1-01> |
| Tester | <operator> · agent `quest-operator` |
| Build | <Build APK / Build Store APK>, AppVersion <x.y.z>, commit `<short sha>`, Development Build <yes/no> |
| APK SHA-256 | `<hash>` |
| Install | sideload `metavr app install -r` / channel <Alpha/RC>; fresh install <yes/no> |
| Headset | Quest 3 / 3S, serial <last 4>, Horizon OS <build from `metavr device os`> |
| metavr | 1.11.0 (`metavr --version`) |
| Room | bright / dim; standing / seated; play area <m x m> |
| Input | hands / Touch Plus / both |
| Voice guide | key present (bench) / token endpoint / none |
| Charging boost | disabled (`debug.crcs.disable_charging_boost 1`) / n/a |
| Passthrough | on (CPU capped L3, GPU L2) / off |

## What was run

<One paragraph: which run sheet sections and rows, in what order, anything skipped and why.>

## Results by row

| Id | P | V | Notes |
|---|---|---|---|
| A2 | ok | ok | Room visible through loading |
| I10 | FAIL | — | `Mic: armed 'Android camcorder' at 48000 Hz …` (wrong device) |

## Per place (fill when the ticket measures; numbers from `quest-perf-budget`)

| Place | Avg fps | Min fps | Frame p50 / p95 (ms) | GPU % | CPU % | Stale % | Draw calls | Tris | One-eye check |
|---|---|---|---|---|---|---|---|---|---|
| Intro | | | | | | | | | |
| Solar System | | | | | | | | | |
| Milky Way | | | | | | | | | |
| Sagittarius A* | | | | | | | | | |
| Nebula (<which>) | | | | | | | | | |
| Galaxies | | | | | | | | | |
| Cosmic Web | | | | | | | | | |

## Screenshots

- `<YYYY-MM-DD>-<topic>/<place>.png` — <what it shows> (composited image: not a stereo check)

## Log excerpts

```text
<verbatim lines: Mic:, exceptions, crash signatures, launch time from --measure-launch-time>
```

## Verdicts by fixture

| Fixture | Verdict | Evidence |
|---|---|---|
| FX-DEV-01 | pass / fail / not run | <screenshot path> |
| FX-MIC-01 | | <Mic line> |
| FX-STEREO-01 | | "each eye shows the same objects, nothing missing, black or doubled" in <places>; or the failure |

## Defects opened

| New [CC] row | From row | One line |
|---|---|---|
| CS-<n> | I10 | Guide arms the camcorder preset instead of Android audio input |

## Restored after the run

- [ ] app stopped · [ ] proximity restored (`automation_disable`) · [ ] charging boost prop cleared · [ ] `vrruntime reset`
  if used · [ ] OVR Metrics overlay off
~~~

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
