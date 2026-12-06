# Detailed checklist with pass lines and how to check

Columns: the check, the pass line, where the number comes from, and how to check it at each evidence level (code = read the
builder or component; desktop = run the desktop build or editor play mode; headset = [TERM] run on the Quest 3, recorded
with `quest-device-run`). "Spec" means `docs/rework/03_UIUX_SPEC.md`.

## Conflicts already resolved

| Topic | Meta design pages | Meta agent skill heuristics | Used here |
|---|---|---|---|
| Poke panels | about 45 cm for direct hands; about 70 cm when hands and controllers are both supported | 1.0-2.0 m UI zone, nothing nearer than 0.5 m | 0.42-0.46 m poke, about 0.7 m mixed |
| Ray panels | about 1 m, slightly below line of sight, angular scaling | 1.2-1.5 m sweet spot | 1.0 m (0.8-1.2) |
| Text | typography page returned empty | 1.0° minimum, 1.5° body | 1.5° body, 1.0° minimum, confirmed on device |
| Targets | 2.5-3° and 12 mm spacing | 48 mm ray, 64 mm hand | 48 mm ray, 64 mm poke, 12 mm spacing |
| Panel width | — | ≤ 50° | ≤ 0.80 m at 1 m (≈ 44°) |

## Comfort

| Check | Pass line | Source | How to check |
|---|---|---|---|
| UI locking | world-locked or summoned; head-locked only for a system-critical notice under 3 s | spec §2, D-016 | code: no per-frame copy of the camera pose onto a panel; headset: turn the head, the panel stays |
| Lazy follow | notices only; dead zone before moving | `Ui2NoticeAnchor` | code: follow angle set; headset: small head moves do not move it |
| Camera motion | never without input; transitions fade or cut | spec §8 (reduced motion), hz-immersive-designer | code: no camera/rig transform animation in place switches; desktop: switch places |
| Reduced motion | a setting that removes camera moves | spec §8 | code + desktop: Settings has it, transitions honour it |
| Frame rate | holds 72 fps (frame drops cause discomfort) | FX-PERF-01 | headset: `quest-perf-budget` |
| Flashing | no full-field flashes or strobing | general photosensitivity practice | desktop + headset: watch transitions and effects |
| Session length | comfortable for 30 minutes; no timed or reflex actions | spec §1, Meta hands best practices | headset: K5 30-minute run, operator notes fatigue |

The app has no artificial locomotion (the player walks in the room; content moves). If a change ever adds locomotion:
snap turn by default (30-45°), teleport available, smooth movement optional with a vignette, smooth speed ≤ about 1.4 m/s.

## Reach and posture

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Elbows | can stay near the hips for every frequent action | Meta Hands page | headset: operator does the flow with elbows tucked |
| Raised hands | never sustained above heart level | Meta hands best practices | headset: time any raised-hand step; over a few seconds is S2 |
| Rest | flows allow lowering the hands at any time | Meta hands best practices | headset: drop hands mid-flow; nothing breaks except a held grab (B6) |
| Poke distance | 0.42-0.46 m | spec §2 | code: spawn distance; headset: reach without leaning |
| Grab distance | direct 0.3-0.8 m, ray beyond | hz-immersive-designer | headset |
| Seated | everything reachable seated (about 0.6 m radius) | spec §8, VRC Tracking.1 | headset: K3 seated run |
| One hand | every action with one hand or the mouse alone | spec §8 | code: two-hand gestures have an alternative (menu, wheel); headset |

## Placement and neck

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Primary distance | 1.0 m (0.8-1.2), centre 5-10° below eye level | spec §2 | code: presenter/shell distance; headset: C1 |
| Width | ≤ 0.80 m at 1 m | FX-UI-09 | code: frame width × canvas scale |
| Critical content | within about 30° of centre gaze; about 55° neck rotation is the comfortable limit | hz-immersive-designer | code: layout; headset |
| Minimum distance | nothing nearer than 0.5 m except poke targets and held objects | hz-immersive-designer, Meta MR | code |
| Real-world occlusion | nothing placed inside or behind walls in passthrough | Meta MR guideline | headset in a small room |
| Recall | recenter, palm Dock, cue after 3 s out of view | D-016, FX-UI-07 | headset: C7, C8, G7 |
| Side wings | angled 20-25° toward the player | spec §2 | code |

## Text, targets, contrast

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Body text | 1.5° at the default distance | spec §2, FX-UI-02 | code: font size × canvas scale vs h = 2·d·tan(θ/2) (`xr-ui-stack` references/spatial-math.md); headset: 2048 px screenshot measure (R5-P6-02) |
| Smallest text | ≥ 1.0° | spec §2 | same |
| Ray targets | ≥ 48 mm at 1 m | FX-UI-03 | code: rect size × canvas scale |
| Poke targets | ≥ 64 mm | FX-UI-03 | code |
| Spacing | ≥ 12 mm | FX-UI-03 | code |
| Contrast | ≥ 4.5:1 text vs plate; no pure white | spec §2, §8 | code: compute from `UiTheme` colours (WCAG relative luminance) |
| Weight | Regular or heavier for body | spec §9 | code |
| Text size | 100/125/150% reaches every panel and reflows | FX-UI-08 | desktop screenshots at 150%; headset J1 |

## Feedback

| Check | Pass line | Source | How to check |
|---|---|---|---|
| States | idle, hover (glow + 1.05), pressed (0.95 + click), disabled (50%, silent), focused | spec §7 | code: `UiButton` looks; desktop: hover and click |
| Latency | response within one frame; card within one frame of `SelectionChanged` | spec §1, FX-UI-06 | PlayMode test |
| Haptics | controller press only; hands rely on sound and visuals | spec §7 | code |
| Loading | > 0.5 s shows progress; > 10 s notice with retry | spec §7 | desktop: slow path |
| Audio | spatial sources near their visual; every audio cue has a visual twin | hz-immersive-designer | code + headset |
| Failures | every failure produces a notice; notices visible while the shell is hidden | spec §1, FX-UI-05 | desktop: C6, C9 |

## Inputs

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Four inputs | ray, poke, controller, mouse for every control | FX-UI-01 | code: control built on `UiButton`/`GEButton`; headset N2 controller-only pass |
| Desktop keys | per spec §5 interaction map; `DesktopShortcuts` | spec §5 | desktop M3 |
| Headset path per desktop key | per run sheet parity sweep N4-N14 | D-016 | headset |
| Back | Esc, Back button, B, palm gesture close the top layer only | FX-UI-04 | desktop: Esc; headset: B, palm |
| System gesture | palm-up pinch never presses app UI | VRC Input.8 | headset G9 |
| Input switch | hands ↔ controllers without stuck selection | VRC Input.7 | headset G5 |

## Passthrough

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Plates | opaque dark plate (#181D24 family) behind all text | spec §2, §9 | code |
| Room modes | passthrough, dimmed, full dark each look intended; no black rectangles or hard haloes | run sheet J5 | headset bright and dim rooms (J5, J6) |
| Hands | real hands occlude bodies in passthrough | run sheet G3 | headset |

## Voice (guide)

| Check | Pass line | Source | How to check |
|---|---|---|---|
| States | idle, listening, thinking, speaking, offline, blocked; colour + motion + caption | spec §4, §7 | code: `Ui2Guide`; desktop |
| Captions | every utterance and all narration | spec §8 | desktop + headset I3 |
| Non-voice path | suggestions and typed path cover every guide action | spec §8 | code: `GuideSuggestions` |
| Mic denied | plain explanation, non-voice path, how to re-enable; second deny has its own wording | spec §6, FX-MIC-02 | headset I1, I2, I12 |
| Interrupt | speak or press stop; cancelled answer does not resume | run sheet I7 | headset |
| Echo | never answers its own voice | run sheet I6 | headset |

## Onboarding and accessibility

| Check | Pass line | Source | How to check |
|---|---|---|---|
| Hint cards | exactly two after the intro: "pinch to grab", "two hands to resize" | D-004 | code + desktop |
| Skippable | every step | FX-UX-02 | editor walk |
| All inputs | first run completes on hands, controller and mouse | FX-UX-01 | headset + desktop |
| Show, not tell | gesture animation or demo | Meta MR guideline | code / capture |
| Colour | never the only signal | spec §8 | code |
| Settings | text size, captions, seated, reduced motion, mic, volume present and persisted | spec §4, §8 | desktop |

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
