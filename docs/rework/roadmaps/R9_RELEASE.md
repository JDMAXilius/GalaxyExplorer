# R9 · Release and product

**Goal.** Ship 1.0 on the Meta Horizon Store (Early Access acceptable) with our own identity, a passing VRC review and a
repeatable release process.

| | |
|---|---|
| Lead | Producer (orchestrator) with the owner · scribe for store copy |
| Depends on | G7 (UI, guide, features accepted), R2-P3 budgets met, R6-P5 privacy, R1-P4 (CI builds) for P3 |
| Exit gate | **G8 Release candidate approved** |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Product identity | OWNER + ui-figma | S | can start any time |
| P2 | Store readiness | OWNER + scribe + TERM | M | G7 |
| P3 | Release engineering | CC + TERM | S | R1-P4 |
| P4 | Launch and after | OWNER | S | G8 |

### P1 · Product identity (start early: it affects bundle id and every store asset)
- **R9-P1-01 [OWNER]** Name check: an existing Quest app "Cosmic XR" has nearly the same pitch and name; decide the final name
  before store submission. The bundle id `com.jdmaxilius.cosmicsimulationxr` is locked (CLAUDE.md, D-001a) and does not follow
  the name: a rename changes the display name, store listing and in-app copy only.
- **R9-P1-02** Logo, icons, store art from our own sources (no reference-app or Galaxy Explorer branding).

### P2 · Store readiness
- **R9-P2-01** VRC functional checklist; VRC Performance.1 current wording: refresh rate 72/80/90/96/100/120 Hz and ≥ 60 fps
  rendered (half rate allowed only with SpaceWarp motion vectors), measured with OVR Metrics over the content or 45 minutes.
- **R9-P2-02** Privacy policy (microphone, AI provider, retention), data-safety form, age rating.
- **R9-P2-03** Store listing: copy, 5+ screenshots from the headset, a 60-90 s captioned trailer.
- **R9-P2-04** Early Access decision (still must pass VRCs).

### P3 · Release engineering
- **R9-P3-01** Version scheme and changelog; release candidate checklist (acceptance walk, device pass, perf compare, VRC list).
- **R9-P3-02** Signing per `RELEASE_SIGNING.md`; keystore outside the repo; CI builds the RC from a tag.
- **Exit:** FX-REL-01 on the RC build → G8.

### P4 · Launch and after
- **R9-P4-01** Launch; feedback channel; triage cadence.
- **R9-P4-02** Steam (PC VR) per `ROADMAP_STEAM.md`, only after the Quest launch.
