---
name: immersive-ux-review
description: Review checklist for any XR interaction or UI change in Cosmic Simulation XR (Quest 3 hands and passthrough, plus desktop mouse mode). Checks placement and distance, reach and arm fatigue, neck angles, text and target sizes, hover, press and sound feedback, comfort (no head-locked UI, no forced camera motion, reduced motion), seated and one-handed use, passthrough legibility, voice UX (states, captions, a non-voice path), onboarding (D-004 hint cards) and accessibility (text size 100/125/150%, captions, contrast), then rates findings on a severity scale and writes a report in a fixed template. Use it whenever someone asks to review, critique, sanity-check or sign off a panel, card, menu, gesture, pull or throw, hint card, guide or voice flow, notice, transition or layout, after any change from the xr-ui-stack skill, before a [TERM] device walkthrough (R5-P6), and whenever a change might affect comfort, reachability or legibility in the headset, even if nobody said "UX".
license: Apache-2.0 (modified)
compatibility: Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, Unity OpenXR Meta 2.6.1, XRI 3.6.0, XR Hands 1.9.0, Meta Quest 3 (Horizon OS) and Windows desktop
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "meta-quest/agentic-tools hz-immersive-designer (main, read 2026-12-06); Meta Horizon design pages: Hands, Hands best practices, MR design guideline; docs/rework/03_UIUX_SPEC.md; docs/decisions.md D-004 and D-016"
---

# Immersive UX review

A structured review of an XR interaction or UI change: what to check, the pass lines, how serious each failure is, and
the report to hand back. It reviews; it does not redesign. Fixes go back as tickets (UI work through `xr-ui-stack`).

## Rules that are never broken

1. **The spec is the yardstick.** Pass lines come from `docs/rework/03_UIUX_SPEC.md`. Where Meta's design pages and Meta's
   agent-skill heuristics disagree, the design pages win (newer, guideline text); the spec already records the choice.
2. **Say what kind of evidence each finding rests on**: *code/builder read*, *editor capture*, *desktop run*, or *headset*.
   Text size, reach, comfort and passthrough legibility are only proven on the headset; a review from code alone ends with
   the [TERM] rows that would prove it.
3. **Every action has a mouse/keyboard path and a headset path.** A hand-only or desktop-only action is at least Major.
4. **No head-locked UI** except a system-critical notice under 3 s. **No camera motion the player did not cause.**
5. **Nothing relies on colour alone, sound alone or voice alone.**
6. **Do not mark a fixture passed from a review.** A review can find failures; passes come from the fixture's method.

## Severity scale

| Level | Meaning | Examples | Action |
|---|---|---|---|
| **S1 Blocker** | harms comfort or safety, traps the player, or fails a store rule | head-locked panel; camera moved without input; no way out of a screen (VRC Functional.3); action unreachable on an input the app supports; flashing content | stop: fix before merge |
| **S2 Major** | misses a spec number or fixture, or tires or excludes players | text below 1.0°; ray target under 48 mm; primary group wider than 0.80 m; sustained raised hands; no desktop or headset path; no caption | fix in this wave |
| **S3 Minor** | works but is harder than it should be | body text at 1.2° instead of 1.5°; missing hover sound; spacing 10 mm; panel 12° below eye level | ticket, next wave |
| **S4 Polish** | taste and consistency | inconsistent corner radius; label wording; animation timing | note |

Rate by the worst credible case for a real player (seated, one hand, bright room, 30 minutes in), not the best case.

## Review order

Work top to bottom; comfort problems outrank everything below them. Detailed checks, numbers and how to measure each one:
`references/checklist.md`.

### 1. Comfort
- World-locked or summoned, never chasing the head (D-016). Lazy-follow only for notices, with a dead zone.
- No camera or world motion without player input; place switches fade or cut, with a reduced-motion option that removes
  camera moves entirely.
- Moving content (pulled bodies, scaling places) moves because the hands moved it, at the hands' speed.
- No flicker or strobing; bright full-field flashes are an S1.
- A session of 30 minutes is plausible: breaks are possible at any point; nothing is timed or reflex-heavy.

### 2. Reach, posture and fatigue
- Elbows can stay near the hips; no interaction needs hands above the heart for more than a moment.
- Poke targets at 0.42-0.46 m; ray panels at about 1 m; a panel for hands and controllers at about 0.7 m.
- Direct grab within about 0.3-0.8 m; anything farther uses the ray.
- Seated reach (about 0.6 m radius) covers every action; nothing requires standing, crouching or turning around.
- One hand (or the mouse alone) can do everything; two-hand gestures have a one-hand or menu alternative.

### 3. Placement, distance and neck
- Primary panel 1.0 m (0.8-1.2), centre 5-10° below eye level; reading cards 1.0-1.5 m, angularly scaled.
- Primary group ≤ 0.80 m wide at 1 m (≈ 44°); critical content within about 30° of straight ahead.
- Nothing nearer than 0.5 m except poke targets and held objects.
- Content stays in front of real walls and furniture in passthrough; nothing placed inside a wall.
- Recall works: Meta recenter, palm Dock, cue after 3 s out of view (FX-UI-07).

### 4. Text and targets
- Body text 1.5°, nothing below 1.0° at the default distance (FX-UI-02), on the canvas's real scale.
- Ray targets ≥ 48 mm, poke ≥ 64 mm, spacing ≥ 12 mm (FX-UI-03).
- Contrast ≥ 4.5:1 on opaque dark plates; no pure white; Regular weight or heavier for body text.
- Text size 150% reflows without clipping (FX-UI-08).

### 5. Feedback
- Every control: idle, hover (glow, 1.05 scale), pressed (0.95 scale + click sound), disabled (50% alpha, silent), focused.
- Response within one frame; loading over 0.5 s shows progress; over 10 s, a notice with retry.
- Hands get **no haptics**: visuals and sound carry the press. Controller presses add a short haptic pulse.
- Spatial audio comes from near its visual source; every audio cue has a visual equivalent.
- Every failure gives a notice; notices show even while the shell is hidden (FX-UI-05).

### 6. Inputs and parity
- Ray, poke, controller and mouse reach every control (FX-UI-01); desktop keys per the spec's interaction map.
- Back closes the top layer on Esc, Back button, controller B and the palm gesture (FX-UI-04); it never quits.
- The system gesture (palm-up pinch) never presses anything in the app (VRC Input.8).
- Hands and controllers switch mid-session without a stuck selection (VRC Input.7).

### 7. Passthrough legibility
- Opaque dark plates behind all text; no thin text directly over the room; check in a bright and a dim room (J5, J6).
- Glows and transparent overlays do not hide the room or the player's hands; real hands occlude bodies in passthrough.

### 8. Voice UX (the guide)
- States visible as colour **and** motion **and** caption: idle, listening, thinking, speaking, offline, blocked.
- Live captions for every guide utterance and all narration.
- A non-voice path for everything the guide can do (suggestions, typed path, buttons).
- Microphone denied or unavailable: the panel says so in plain words, offers the non-voice path and how to re-enable.
- Interrupt by speaking or pressing stop; a cancelled answer never resumes. Tool actions are announced in the caption.

### 9. Onboarding (D-004)
- First run: original intro → "pinch to grab" → "two hands to resize" → the galaxy. Two cards, no more.
- Each card skippable, shown once, replayable from Help; works on hands, controller and mouse (FX-UX-01, FX-UX-02).
- Gestures are shown (animation or demo), not only described.

### 10. Accessibility
- Text size 100/125/150% reaches every panel.
- Captions on; information never by colour alone (about 8% of men have a colour-vision deficiency).
- Seated mode, one-handed use, reduced motion, non-voice path: each present and reachable from Settings.

## Output

Use `references/output-template.md`. One finding per row: id, severity, area, what was seen, the rule and its number,
evidence type, suggested fix, the ticket track ([CC] code, [TERM] device check). End with the [TERM] rows needed to close
the review on the headset, and a one-line verdict: **Blocked** (any S1), **Changes needed** (any S2), or **OK with notes**.

## Attribution

Adapted from meta-quest/agentic-tools hz-immersive-designer (Apache-2.0, © Meta Platforms, Inc.; licence text in LICENSE-APACHE-2.0.txt); rewritten and
modified for Cosmic Simulation XR, with additions from Meta's hands and mixed-reality design guidelines.
