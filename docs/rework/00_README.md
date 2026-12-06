# Cosmic Simulation XR · Rework programme

*Started 6 Dec 2026 (cloud session). Status: **proposed — waiting for G0 (owner approval)**. Research behind it:
`reports/Agent tools usage and project rework.md` and `reports/Unity XR agent skills rework plan.md`, with their notes in
`research_notes/`.*

## 1. What this is

A complete, staged rework of the project so that it contains **only what is necessary**, is built on a professional
architecture, is verified on the real headset, and then goes beyond the current feature set. It does **not** rewrite the app
from scratch: the parked `Assets/Cosmic` rewrite showed the cost of a parallel rebuild. Every phase keeps the app shippable.

## 2. How to read it

| Doc | Answers |
|---|---|
| [01_CURRENT_STATE.md](01_CURRENT_STATE.md) | What the project holds today, as a tagged tree (keep / move / rework / delete / gated) with measured numbers |
| [02_TARGET_ARCHITECTURE.md](02_TARGET_ARCHITECTURE.md) | How it should be: principles, folder layout, assembly graph, runtime architecture, current → target mapping |
| [03_UIUX_SPEC.md](03_UIUX_SPEC.md) | The UI/UX contract: spatial rules, UIStack, panels, interaction map, flows, accessibility |
| [04_ORCHESTRATION.md](04_ORCHESTRATION.md) | Roles, dependency graph, waves, critical path, gates, how tickets enter the backlog |
| [05_SPECS_AND_FIXTURES.md](05_SPECS_AND_FIXTURES.md) | Every check the gates rely on, with method and pass criterion |
| [roadmaps/](roadmaps/) | Ten roadmaps (R0-R9), each in phases with tickets, sizes, dependencies and exit fixtures |

## 3. The findings that shaped it

- **The bottleneck is verification, not knowledge.** Zero tests, no CI, no measured frame rate, 43 backlog rows "not run".
- **A third of the content is unnecessary.** 941 of 2,134 asset files (379 MB) are never reached by the build; the parked rework
  (12.6k lines) and the legacy UI (6.9k runtime lines, still shipping) are the largest code to remove.
- **One assembly, global state, implicit flow.** Everything compiles into `Assembly-CSharp` (so nothing can be tested), 18
  singletons, 77 runtime `Find*` calls, god classes growing back, three UI stacks running at once.
- **Two clocks are ticking.** OpenAI shuts down the guide's model (`gpt-realtime`) on **2027-01-20**; Unity deprecated the editor
  relay every terminal task uses.
- **Vendors moved.** Unity CLI 1.3 replaces the relay; Meta's `metavr` 1.11 gives agents the headset; both are pinned, first-party
  tools. Everything else is rewritten as our own version-stamped skills, never installed live.

## 4. The ten roadmaps

| Id | Roadmap | Goal in one line | Needs first | Size |
|---|---|---|---|---|
| [R0](roadmaps/R0_FOUNDATIONS.md) | Foundations | correct rules, own skills, hooks, metavr + Unity CLI | G0 | M |
| [R1](roadmaps/R1_VERIFICATION.md) | Verification | static checks, scenario walk, tests, CI | R0 | L |
| [R2](roadmaps/R2_DEVICE_AND_PERFORMANCE.md) | Device truth | measured baseline on Quest 3, then stereo/perf fixes and budgets | — (metavr improves it) | L |
| [R3](roadmaps/R3_NECESSITY_CUT.md) | Necessity cut | delete the unreachable and forbidden in three tiers; imports; docs | R1-P1 | M |
| [R4](roadmaps/R4_ARCHITECTURE.md) | Architecture | composition root, app state machine, feature assemblies, legacy extraction | R0, R1-P2 | XL |
| [R5](roadmaps/R5_UIUX.md) | UI/UX 2.x | UIStack, spatial redesign, panels on read-models, onboarding, accessibility | R4-P2/P3 | L |
| [R6](roadmaps/R6_VOICE_GUIDE.md) | Voice guide 2.0 | model hotfix now; tokens; tools; barge-in; captions | none for P0 | M |
| [R7](roadmaps/R7_SIMULATION_NEXT_LEVEL.md) | Simulation | real ephemeris + time, real sky, room-aware MR, tours, signature visuals | R4-P4, R2 | L |
| [R8](roadmaps/R8_PLATFORM_DECISIONS.md) | Platform decisions | XRI 3.7, BiRP vs URP, Meta SDK, Unity line — with evidence | R2, R1 | S |
| [R9](roadmaps/R9_RELEASE.md) | Release | identity, store readiness, release engineering | G7 | M |

Order and parallelism: see `04_ORCHESTRATION.md` (waves W0-W7, gates G0-G8, critical path through R0 → R1 → R4 → R5 → R9).

## 5. Decisions needed from the owner

| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| 1 | Approve this programme (G0) | approve | W0 |
| 2 | Skill-intake rule (D-017): no live third-party installs except pinned first-party tools | approve | W0 |
| 3 | Install `metavr` 1.11.0 on the terminal machine | approve | W1 |
| 4 | CS-313: who pays for voice minutes and where the token endpoint runs | small serverless endpoint, dedicated OpenAI project with a spend cap | W2 |
| 5 | Meta Platform attestation for the token endpoint (adds the Meta Platform SDK, reversing D-012) or rate limits only | start with rate limits; revisit attestation before public launch | W2 |
| 6 | Repository storage: LFS for new binaries + external store for > 2048 px sources, no history rewrite | approve | W2 |
| 7 | Composition root: hand-written (about 200 lines) or VContainer | hand-written; VContainer only if the wiring outgrows one file (needs an IL2CPP spike) | W2 |
| 8 | CI licence and runner for Unity tests/builds | Personal licence + a self-hosted Windows runner (2.1 GB tree, no LFS; a `unityci/editor` image for 6000.6.0f1 with Android is unconfirmed) | W3 |
| 9 | Product name (an existing Quest app "Cosmic XR" has nearly the same name and pitch) | decide before store work | W1-W5 |
| 10 | Font family replacing Segoe UI | an open font with 4 weights | W5 |
| 11 | Star catalogue (AT-HYG, CC BY-SA share-alike on derived data) vs current star data | decide at R7-P2 | W6 |
| 12 | BiRP vs URP, Meta SDK — by the R8 gates | stay on BiRP and OpenXR for 1.0 unless the numbers say otherwise | W5 |
| 13 | Supersede D-004 (two hint cards, no separate onboarding) with a guided first run? | keep D-004 for 1.0 | W5 |

## 6. Programme health (updated every wave)

| Date | Wave | Unreachable assets | Singletons | Runtime `Find*` | Tests | Device baseline | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-06 | — | 941 files / 379 MB | 18 | 77 | 0 | none | programme proposed (audit counts) |
| 2026-12-06 | W0/W1 | 941 files (632 first-party, 354 MB) | 21 | 75 | 0 (6 check self-tests) | none | `tools/checks` measured; CS-388 voice fix, R0-P1, R0-P2, R1-P1 landed in code on the owner's "continue" (6 Dec), ahead of a formal G0 (CS-390 still open) |

## 7. Urgent, independent of approval

- **R6-P0 model id change** before 2027-01-20 (the serialized settings asset + a device check + an APK).
- The owner's "continue" on 6 Dec 2026 started W0/W1 cloud work (CS-388, CS-391, CS-393, CS-394: rules, hooks, checks, skills —
  tooling only, no product behaviour beyond the model id). Everything that restructures or deletes product code or assets still
  waits for a formal G0 (CS-390) and its decisions.
