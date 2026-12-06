# R8 · Platform decisions

**Goal.** Make the big platform choices with measured evidence, at the right moment, instead of drifting into them:
XRI version, render pipeline, Meta XR Core SDK, Unity version line.

| | |
|---|---|
| Lead | Technical director (owner) with the principal engineer |
| Depends on | R2-P1/P2 numbers, R1 safety net |
| Unlocks | R7-P5 (Meta-SDK features), long-term support horizon |
| Exit gate | **G6 Platform decided** (P2 + P3 recorded in `decisions.md`) |

## Phases

| Phase | Decision | Default recommendation | Evidence needed | Depends on |
|---|---|---|---|---|
| P1 | XRI 3.6 → 3.7 | **Upgrade** (3.7 is the last line for Unity 6; adds UI Toolkit collider auto-registration) | acceptance walk + device pass after upgrade | G3 |
| P2 | Built-in RP vs URP | **Stay on BiRP for 1.0** if every place meets FX-PERF-01 after R2-P2; otherwise URP spike | R2 numbers; URP spike: 3 representative shaders ported, SpaceWarp + foveation measured | R2-P2 |
| P3 | Meta XR Core SDK | **Not for 1.0**; spike after 1.0 for Depth API, MRUK, colocation, XR Simulator, attestation | coexistence with Unity OpenXR + XRI on a branch; build size; licence | G3 |
| P4 | Unity version line | Move to the 6.7 LTS when available on the project's packages; Unity 7 / XRI 7 / UI Toolkit world space evaluated after 1.0 | package compatibility, BiRP support window (through 6.7 LTS, at least end of 2028) | P1 |

### Why these defaults
- **BiRP:** deprecated from 6.5 but supported through the 6.7 LTS line; Meta's URP fork is reported incompatible with Unity 6.5;
  render graph reported about 20% GPU cost on Quest; porting about 70 custom shaders is real work. Switching is worth it only if
  the device says BiRP cannot hold 72 Hz, or when the 2.0 roadmap needs URP-only features (SpaceWarp, foveation, VFX Graph,
  Depth API after v209).
- **Meta SDK:** everything the app needs for 1.0 (passthrough, planes, anchors, hands) exists in Unity OpenXR Meta 2.6.1. The SDK
  brings lock-in and size for features that are not in 1.0.
- **XRI 3.7:** small, compatible, and the last version for Unity 6; doing it early avoids a forced jump later.

### Spike rules
Each spike runs on its own branch, has a written question, a time box, a device measurement and a decision entry
(`D-0xx`) whatever the outcome. A spike never merges directly; the chosen path becomes tickets.
