# 05 · Specs and fixtures catalogue

*Rework programme, document 5 of 6. Every gate and ticket points at fixture ids here. A fixture is a named, repeatable check
with a method and a pass criterion. Methods: **S** static check (`tools/checks`, runs in cloud and CI) · **E** EditMode test ·
**P** PlayMode test (mouse and keyboard only: hand input cannot be injected in tests) · **W** editor scenario walk (Unity CLI) ·
**D** device run (metavr/adb, recorded in `docs/release/runs/`) · **CI** GitHub Actions job · **O** owner review.*

## Governance and tooling (R0)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-GOV-01 | Hook blocks an edit adding `UnityEngine.Input` / `GetInstanceID` / `CompilePlayerScripts` | S (seeded edit) | edit refused with the rule named |
| FX-GOV-02 | Settings deny `git push --force` and unpinned `npx -y` | S | denied |
| FX-GOV-03 | Second `unity-editor` agent refused while the lock is held; stale lock cleared at session start | S | refused / cleared |
| FX-GOV-04 | `CLAUDE.md` imports `AGENTS.md`; `.claude/skills` is regenerated from `.agents/skills` (same body; Claude-only frontmatter allowed) | S | in sync |
| FX-DEV-01 | Headset screenshot of the running app via metavr | D | PNG in runs/ |
| FX-DEV-02 | Perfetto trace captured with charging boost disabled | D | trace + summary in runs/ |
| FX-DEV-03 | Game-view capture of every build scene via Unity CLI | W | 6 PNGs |
| FX-DEV-04 | Compile error surfaces as CLI exit code 6 with the message | W | exit 6 |
| FX-DEV-05 | Baseline file with every place measured | D | file committed |

## Quality (R1)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-QA-01 | CI fails on a seeded banned API | S | red |
| FX-QA-02 | CI fails on a seeded shader without stereo macros / with `#pragma geometry` | S | red |
| FX-QA-03 | Budget ratchet rejects a new singleton or runtime `Find*` | S | red |
| FX-QA-04 | Acceptance walk passes with UI 2.0: the baseline set, plus every target scenario whose phase has landed | W | all active scenarios + captures |
| FX-QA-05 | ≥ 40 tests green in < 5 min | E + P | green |
| FX-QA-06 | CI builds an APK artifact and a test report | CI | artifacts present |

### Acceptance walk (FX-ACC, run by `tools/unity/run-check`)
The **baseline set** runs on today's app and is what FX-QA-04 requires from R1-P2 onwards. **Target scenarios** join the walk
when the phase that makes them possible lands; from then on they are part of FX-QA-04 too.

| Id | Scenario | Set |
|---|---|---|
| FX-ACC-01 | Boot reaches Explore (quick-start) with no errors in the console | baseline |
| FX-ACC-02 | Intro: place Earth with the mouse, first place loads | baseline |
| FX-ACC-03 | Rail: every place loads and frames in front of the camera | baseline |
| FX-ACC-04 | Pull a planet with the mouse; card opens; spin; scale; release returns it | baseline |
| FX-ACC-05 | Pull a moon; card shows the moon; planet stays | baseline |
| FX-ACC-06 | Compare two bodies | baseline |
| FX-ACC-07 | Settings: labels toggle, environment modes (text size 150% joins with R5-P2) | baseline |
| FX-ACC-08 | Back closes Modal then Panel (Esc) | target: R5-P1 |
| FX-ACC-09 | Failed place load shows a notice and keeps the previous place | target: R4-P2 |
| FX-ACC-10 | Reset restores the arrangement | baseline |
| FX-ACC-11 | Help opens per platform | baseline |
| FX-ACC-12 | Guide panel states without a network (offline state shown, suggestions visible) | target: R6-P4 |

## Device and performance (R2)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-PERF-01 | Every place ≥ 72 fps rendered, p95 frame time ≤ 13.9 ms over 10 minutes, passthrough on, charging boost off | D | all places pass |
| FX-PERF-02 | Draw calls / triangles per place within `PERF_BUDGET.md` | D | within budget |
| FX-PERF-03 | RC perf compare against last baseline ≤ 10% regression | D | pass |
| FX-STEREO-01 | One eye at a time on the headset, every place: each eye shows the same objects, with nothing missing, black or doubled (the eyes differ by parallax, so not "identical") | D (operator) | pass |
| FX-MIC-01 | Headset microphone chosen by default; `Mic:` log lines show device and rate | D | pass |
| FX-MIC-02 | Deny / deny twice / re-enable flows show the right wording | D | pass |
| FX-MIC-03 | Pause mid-listen and resume: capture restarts | D | pass |

## Architecture (R4)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-ARC-01 | No first-party script in `Assembly-CSharp` | S | 0 |
| FX-ARC-02 | App state machine: every transition incl. failure returns to a responsive state | E + P | green |
| FX-ARC-03 | ≤ 3 static singletons; 0 runtime `Find*` outside Boot | S | met |
| FX-ARC-04 | asmdef graph has no upward reference (target §3) | S | met |
| FX-ARC-05 | No runtime file > 600 lines | S | met |
| FX-ARC-06 | No first-party asset outside `Assets/_Project/` | S | met |

## UI/UX (R5)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-UI-01 | Every control reachable by ray, poke, controller and mouse | P (mouse) + D (hands, poke, controller) | all |
| FX-UI-02 | No text below 1.0°, body text 1.5° at default distance | S (token check) + D | met |
| FX-UI-03 | Targets ≥ 48 mm ray / 64 mm poke, spacing ≥ 12 mm | S + D | met |
| FX-UI-04 | Back closes the top layer on Esc, B, palm gesture, Back button | P (Esc, Back button) + D (B, palm) | all |
| FX-UI-05 | Notices visible while the shell is hidden | P | visible |
| FX-UI-06 | Card opens within one frame of `SelectionChanged` | P | ≤ 1 frame |
| FX-UI-07 | Panel recalls on recenter and palm Dock; cue after 3 s out of view | D | pass |
| FX-UI-08 | Text size 150% reflows without clipping in every panel | P (screenshots) | no clipping |
| FX-UI-09 | Primary group ≤ 0.80 m wide at 1 m | S | met |
| FX-UI-10 | No UI `Update`/`InvokeRepeating` polling | S | 0 |
| FX-UX-01 | First run completes on hands, controller and mouse | D + W | pass |
| FX-UX-02 | Onboarding skippable at every step | W | pass |

## Voice guide (R6)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-VO-00 | Model id is a supported Realtime model (not `gpt-realtime`) | S | pass |
| FX-VO-01 | APK contains no API key (build guard + string scan of the APK) | S + CI | none |
| FX-VO-02 | Session opens with an ephemeral token on Quest | D | pass |
| FX-VO-03 | "Take me to the Milky Way" switches place within 2 s of end of speech | D | pass |
| FX-VO-04 | A failing tool produces a spoken apology, no hang | E (fake socket) | pass |
| FX-VO-05 | Speaking over the guide stops playback within 300 ms; next answer does not repeat cut text | D | pass |
| FX-VO-06 | Offline, token failure, mic blocked, rate-limited states shown and worded | P | all |
| FX-VO-07 | Privacy disclosure shown before the first microphone use; policy linked from Settings > About | W + D | pass |

## Content and release (R7-P7, R9)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-CNT-01 | Every place and body has its narration clip, thumbnail and ambience entry (no empty references) | S + E | none missing |
| FX-REL-01 | RC checklist complete: FX-QA-04, device pass, FX-PERF-03, VRC list, MIT notice visible in About | O | all ticked |

## Simulation (R7)

| Id | Fixture | Method | Pass |
|---|---|---|---|
| FX-SIM-01 | Planet directions match JPL Horizons vectors (independent of the library) to < 1 arcminute at 5 reference dates | E | pass |
| FX-SIM-02 | Scrubbing one year in 10 s holds FX-PERF-01 | D | pass |
| FX-SIM-03 | Moons outside Astronomy Engine follow baked tables within table tolerance | E | pass |
| FX-SIM-04 | Placement on a detected table persists across restarts | D | pass |
