# 03 · UI/UX specification

*Rework programme, document 3 of 6. The contract Roadmap R5 builds to. Numbers come from Meta's hands and MR design
guidelines and the `hz-immersive-designer` skill (read in full, 6 Dec 2026), Apple's visionOS guidance (snippets) and the
project's own measurements. Where sources disagree, the stricter value is chosen and the conflict is noted.*

## 1. UX principles

1. **The universe is the interface.** Content first; UI appears when asked and steps back when not.
2. **Within reach, never in the way.** Panels are summoned to the player, world-locked, and never chase the head.
3. **Every action has three ways in:** hand (ray or poke), controller, mouse/keyboard. Voice is a fourth, never the only one.
4. **Always answer.** Every press gives hover, press and sound feedback within one frame; every failure gives a notice.
5. **Comfortable for 30 minutes.** Elbows low, short reaches, no sustained raised hands, readable without leaning.
6. **One look, two presentations.** Desktop and headset share panels, wording and tokens; only placement differs.

## 2. Spatial rules (headset)

| Rule | Target | Source / note |
|---|---|---|
| Primary panel distance (ray) | 1.0 m (allowed 0.8-1.2 m), centre 5-10° below eye level | Meta MR guidelines (about 1 m slightly below eye level for ray use) |
| Near panels (palm menu, poke) | 0.42-0.46 m | Meta: direct-touch band |
| Mixed hands + controller panel | about 0.7 m | Meta MR guidelines |
| Primary panel width | **≤ 0.80 m at 1 m (≈ 44° horizontal)**; side panels angled 20-25° towards the player | today's shell is 1.145 m (≈ 60°): too wide, causes head turns |
| Body text | **1.5° target** (≈ 26 mm em at 1 m; ≈ 34 px at 0.00077 m/px), confirmed on the headset | Meta skills give 1.0° minimum and 1.5° for body text; Meta's typography page returned empty, so this is checked in the R5-P6 device walkthrough |
| Secondary text (captions, units) | ≥ 1.0° minimum (≈ 17.5 mm em; ≈ 23 px) | today most text is 0.7-0.85°: below the minimum |
| Reading cards | 1.0-1.5 m, angularly scaled with h = 2·d·tan(θ/2) | Meta MR guidelines (about 1 m) and skills (1.2-1.5 m) |
| Ray targets | ≥ 48 mm at 1 m (≈ 2.75°), spacing ≥ 12 mm | skill: 48 mm ray; Meta guidelines: 22 mm minimum. 48 mm chosen |
| Poke targets | ≥ 64 mm, spacing ≥ 12 mm | skill: 64 mm hands |
| Contrast | ≥ 4.5:1 for text, opaque dark plates over passthrough, no pure white | Meta |
| Head-locked UI | never, except system-critical notices for < 3 s | skill: no head-locked UI |
| Recall | panel returns on Meta recenter, palm-up Dock, and a cue after 3 s fully out of view | D-016 |
| Draw order | 3D bodies never paint over the active panel (sorting layer + order before render queue) | existing BiRP rule |

Angular sizing: panels keep their apparent size when the player moves them (scale ∝ distance), within 0.8-1.2 m.

## 3. UIStack (one stack, four layers)

```
Notice   (non-blocking toasts: tracking lost, mic blocked, place failed)   never takes input focus
Modal    (confirmations, permission explanations, About)                   blocks layers below; owns Back
Panel    (Explore rail + Card + Compare, Guide, Settings, Help)             one active group; owns Back when no modal
HUD      (palm menu, recall cue, hint cards, guide orb state)               always available
```

- **Back** (Esc, controller B, palm "back" gesture, Back button): closes the top-most Modal, else the active Panel, else nothing.
- **Input focus:** the top layer's action map is enabled through `InputModeService`; content interaction is disabled only while a
  Modal is open.
- **Presenters:** `WorldSpacePresenter` (headset) and `ScreenSpacePresenter` (desktop) place the same panel prefabs.
- **Notices live outside the panel** (`NoticeService` + its own anchor) so they show while the shell is hidden (intro, switching).

## 4. Screens and panels

| Panel | Purpose | Headset placement | Desktop placement | Content rules |
|---|---|---|---|---|
| Explore rail | choose a place | left wing of primary group | left column | ≤ 12 tiles visible, thumbnails + name, current place highlighted |
| Body card | facts about the selected body | centre of primary group | right column | title, 3-5 key facts, narration play/stop, Compare |
| Compare | two bodies side by side | replaces card | replaces card | same facts, aligned rows, units |
| Guide | talk to the AI guide | right wing | right column tab | orb state (idle / listening / thinking / speaking), live captions, 3 suggestions, push-to-talk and stop |
| Settings | labels, text size, mic, volume, environment, comfort | modal panel | modal | every setting persisted |
| Help | gestures and shortcuts | modal panel | modal / H key | per-platform illustrations |
| Palm menu | Dock (recall), Reset, Pause, About | on palm, 0.45 m band | keyboard shortcuts | ≥ 64 mm targets |
| Time bar (R7) | scrub simulated time | below primary group | bottom bar | play/pause, rate, date, "now" |
| Hint cards | first-run gesture teaching (D-004: two cards) | near the hand, then world-locked | screen overlay | "pinch to grab", "two hands to resize"; skippable |

## 5. Interaction map (every action, every input)

| Action | Hand | Controller | Mouse / keyboard | Voice (guide) |
|---|---|---|---|---|
| Point / hover | ray from hand | ray | cursor | — |
| Press UI | pinch (ray) or poke | trigger | left click | — |
| Pull a body | pinch-hold on body | trigger-hold | left-press on body | "show me Saturn" (focus) |
| Spin a pulled body | rotate hand | rotate controller | right-drag | — |
| Scale a pulled body | two-hand pinch spread | both triggers spread | wheel | — |
| Throw / return | release with motion / open hand | release | release / R | "put it back" |
| Move or scale a place | two-hand grab | grip both | right-drag (rotate), wheel (scale), middle-drag (pan) | — |
| Go to a place | rail tile | rail tile | rail tile / number keys | "take me to the Milky Way" |
| Recall the panel | palm up → Dock | menu button | Home | — |
| Back | palm back gesture / Back | B | Esc | "close that" |
| Pause | palm pause | menu (long) | N | — |
| Labels on/off | Settings switch | Settings switch | L | "show labels" |
| Help | Help in Settings | same | H / F1 | "what can I do?" |
| Show/hide the guide | orb / palm menu | orb | C (existing) | — |
| Passthrough preview | Settings > environment | same | P (existing, desktop preview) | "turn the room off" |
| Show/hide the panel | palm Dock | menu button | Tab (existing) | — |
| Place hotkeys | — | — | 1-9, 0, M (existing) | — |
| Time scrub (R7) | time bar | time bar | [ ] keys, bar (pause key chosen in R7; Space stays with the hint cards) | "show the sky on my birthday" |

## 6. Key flows

1. **First run (D-004, locked 11 Sep 2026):** Boot → the original intro (place Earth in the room, hands or mouse) → hint card
   "pinch to grab" → hint card "two hands to resize" → the galaxy. No separate onboarding. (Changing this needs the owner to
   supersede D-004: decision #13 in `00_README.md`.)
2. **Returning user:** Boot → last place, panel summoned, no hints.
3. **Explore a body:** point → hover glow + label → pull → card opens (event, not polling) → narration optional → throw back →
   card stays until closed or another body is pulled.
4. **Switch place:** tile → transition (panel hidden, notices still visible) → place framed in front → panel returns.
5. **Ask the guide:** press orb or say the wake action → listening state with live caption → guide answers with voice and caption →
   if it calls a tool (go to place, focus body) the app acts and the caption says so → interrupt by speaking or pressing stop.
6. **Microphone denied:** guide panel shows suggestions and a typed path; Settings explains how to enable it in the headset settings.

## 7. Feedback and states

- Every control: idle, hover (glow + 1.05 scale), pressed (0.95 scale + click sound), disabled (50% alpha, no sound), focused.
- Haptics on controller press; hands rely on sound + visual (no haptics).
- Loading longer than 0.5 s shows progress; longer than 10 s shows a notice with a retry.
- Guide orb states are colour + motion + caption, never colour alone.

## 8. Accessibility

- Text size: 100 / 125 / 150%, applies to every panel (today the setting does not reach the shell).
- Captions for all narration and every guide utterance (transcripts are already available from the Realtime session).
- Seated mode: panels and places framed for a seated eye height; no action needs standing.
- One-handed: every action reachable with one hand or the mouse alone.
- Reduced motion: no camera moves during transitions; fades instead.
- Non-voice path for everything the guide can do.
- Contrast ≥ 4.5:1; information never by colour alone.

## 9. Visual language

Tokens (colour, type scale, spacing, radius) live in one theme asset generated from the Figma tokens (`docs/design/v2/*tokens*`)
and are applied by the UI builders. Dark opaque plates (#181D24 family) over passthrough, one accent colour, Regular weight or
heavier for body text. Fonts: replace Segoe UI (licence) with an open font family covering the type scale (owner choice).

Every behaviour change from this spec updates `docs/GDD.md` (the design contract) in the same commit.

## 10. UI acceptance fixtures (detail in `05_SPECS_AND_FIXTURES.md`)

FX-UI-01 every control reachable by ray, poke, controller and mouse · FX-UI-02 no text below 1.0° and body text at 1.5° at default distance ·
FX-UI-03 targets ≥ 48 mm (ray) / 64 mm (poke) · FX-UI-04 Back closes the top layer on all four inputs · FX-UI-05 notices visible
while the shell is hidden · FX-UI-06 card opens within one frame of `SelectionChanged` · FX-UI-07 panel recalls on recenter and
palm Dock · FX-UI-08 text size 150% reflows without clipping · FX-UI-09 primary group ≤ 44° wide at 1 m · FX-UI-10 no UI
`Update` polling (static check).
