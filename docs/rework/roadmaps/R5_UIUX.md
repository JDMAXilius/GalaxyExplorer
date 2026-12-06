# R5 · UI/UX 2.x

**Goal.** Deliver `03_UIUX_SPEC.md`: one `UIStack`, two presenters, comfortable spatial sizing, every action on every input,
proper onboarding and accessibility. Builds on UI 2.0 (kept: its panels, tokens and builders), not a new UI.

| | |
|---|---|
| Lead | Principal engineer + `ui-figma` · terminal operator for device walkthroughs |
| Depends on | R4-P2 (services, `NoticeService`, `SelectionModel`), R4-P3 (legacy gone from the path) |
| Unlocks | R6-P4 (guide panel), R7-P1 (time bar), R9-P2 (store screenshots) |
| Exit gate | **G7u UI accepted on device** (P6) |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | UIStack, presenters, input modes | CC | M | R4-P2 |
| P2 | Spatial redesign to spec | ui-figma + CC | L | P1 |
| P3 | Panels rebuilt on read-models | CC | L | P1 |
| P4 | Palm menu and recall | CC + TERM | S | P1 |
| P5 | Onboarding on the new stack | CC | S | P3 |
| P6 | Accessibility and comfort review on device | TERM + OWNER | M | P2-P5 |

### P1 · UIStack, presenters, input modes
- **R5-P1-01** `UIStack` (HUD, Panel, Modal, Notice) with one Back for Esc / B / palm gesture / Back button.
- **R5-P1-02** `WorldSpacePresenter` (summon in front, world-locked, recenter-aware, angular scaling 0.8-1.2 m) and
  `ScreenSpacePresenter`; `Ui2Shell` becomes the root view, no platform branching inside panels.
- **R5-P1-03** `InputModeService`: action map per layer; content input disabled only under a Modal.
- **Exit:** FX-UI-04 (Back on four inputs), FX-UI-05 (notices while hidden), FX-UI-10 (no polling).

### P2 · Spatial redesign to spec
- **R5-P2-01 [ui-figma]** Figma update: primary group ≤ 0.80 m at 1 m, side wings angled 20-25°, body text 1.5°, minimum 1.0°,
  targets 48 mm (ray) / 64 mm (poke), contrast ≥ 4.5:1; tokens exported.
- **R5-P2-02** Builders regenerate the shell from the new tokens; text-size setting scales every panel (100/125/150%).
  Fix the two unit facts found while writing the `xr-ui-stack` skill: `UiTheme.TargetMm` is 24 (spec: 48 mm ray, 64 mm poke),
  and its comment says one canvas unit is one millimetre while the UI 2.0 shell uses 0.77 mm per Figma pixel
  (`Ui2Shell.MetresPerPixel`) — one convention, documented in the theme.
- **R5-P2-03** Replace the 13,662-px POI text-card images with live TMP text from body definitions (sharp, localisable, smaller).
- **R5-P2-04** Open font family replacing Segoe UI (owner picks), SDF assets regenerated.
- **Exit:** FX-UI-02, FX-UI-03, FX-UI-08, FX-UI-09.

### P3 · Panels rebuilt on read-models
- **R5-P3-01** Rail, Card, Compare presenters (from the `Ui2Explore` split) bound to `PlaceCatalog` + `SelectionModel`.
- **R5-P3-02** Guide panel: orb states (idle, listening, thinking, speaking, offline, blocked), live captions, suggestions, typed
  path, stop/interrupt.
- **R5-P3-03** Settings complete: labels, text size, microphone (Automatic + list + meter), volume, environment, comfort (seated,
  reduced motion); all persisted by `SettingsStore`.
- **R5-P3-04** Help per platform (hand, controller, desktop) generated from the interaction map.
- **Exit:** FX-UI-06 (card within a frame of `SelectionChanged`), FX-UI-01 (every control on every input).

### P4 · Palm menu and recall
- **R5-P4-01** Palm menu restyled on the UI kit (CS-352), 0.45 m band, 64 mm targets: Dock, Reset, Pause, About.
- **R5-P4-02** Recall cue and recenter behaviour verified on device (CS-374/375 follow-up).
- **Exit:** FX-UI-07.

### P5 · Onboarding on the new stack (D-004 kept)
- **R5-P5-01** Keep D-004: the original intro, then the two hint cards ("pinch to grab", "two hands to resize"), then the galaxy.
  Re-implement the cards on the UIStack HUD layer (replacing the 1,024-line `HintCards`, deleted in R3-P5) and remove the
  HoloLens-era onboarding timelines that D-004 no longer uses. A three-step flow with a guide step is only built if the owner
  supersedes D-004 (decision #13).
- **R5-P5-02** Returning-user path: last place, no hints; "replay hints" in Help.
- **Exit:** FX-UX-01 (first run completes on hands, controller and mouse), FX-UX-02 (skippable at every step).

### P6 · Accessibility and comfort review on device
- **R5-P6-01** `immersive-ux-review` checklist walkthrough on Quest 3: reach, neck angles, arm fatigue over 30 minutes, seated mode.
- **R5-P6-02** Text and target sizes measured from headset screenshots against the spec; adjust tokens.
- **R5-P6-03 [OWNER]** Sign-off → G7u.
