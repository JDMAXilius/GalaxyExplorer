# 04 · Orchestration: how the roadmaps run together

*Rework programme, document 4 of 6. Owner: producer (the `orchestrator` agent, with the owner as approver). This file decides
**order**; the roadmaps decide **content**. When the two disagree, the roadmap's "Depends on" field wins and this file is fixed.*

## 1. Roles

| Role | Who | Owns |
|---|---|---|
| Technical director / product owner | the owner | gates G0, G5, G6, G7, G8; product decisions; device walkthroughs |
| Principal engineer | cloud session lead (`unity-code` + `verifier`) | architecture (R4), quality (R1), necessity cut (R3) |
| AI engineer | cloud session (`orchestrator`, skills author) | agent tooling (R0), voice guide (R6) |
| Producer | `orchestrator` + `scribe` | this file, waves, backlog rows, gate evidence |
| Terminal operator | terminal session (`unity-editor`, `quest-operator`) | editor validation, device runs, builds, [TERM] tickets |
| Design | `ui-figma`, `asset-smith`, `scene-builder` | R5 visuals, R7 content, credits |

Rules unchanged: the cloud writes code and [TERM] tickets; the terminal owns the editor and the device and writes [CC] tickets;
neither marks the other's ticket done; **one `unity-editor` at a time**, so every terminal stream in a wave runs one after another
through that single editor connection (device work over metavr/adb can overlap with editor-free cloud work); `verifier` over every
wave's combined diff; scenes opened additively or after saving, never Single mode on a dirty scene.

## 2. Dependency graph (phase level)

```mermaid
graph LR
  G0((G0 approve)) --> R0P1[R0-P1 rules/hooks]
  R6P0[R6-P0 model hotfix<br/>deadline 2027-01-20]
  R0P1 --> R0P2[R0-P2 skills]
  R0P1 --> R0P3[R0-P3 metavr]
  R0P1 --> R0P4[R0-P4 Unity CLI]
  R0P1 --> R1P1[R1-P1 static checks + CI]
  R0P3 --> G1((G1 tooling))
  R0P4 --> G1
  R2P1[R2-P1 device baseline<br/>adb + OVR Metrics now, metavr later] --> G2((G2 baseline))
  R0P3 -.improves.-> R2P1
  R1P1 --> R3P1[R3-P1 Tier A cut]
  R0P4 --> R1P2[R1-P2 scenario harness]
  G1 --> R4P1[R4-P1 skeleton + Cosmic.Game]
  R1P2 --> R4P1
  R4P1 --> R1P3[R1-P3 tests]
  R4P1 --> R4P2[R4-P2 composition root + app flow]
  R1P1 --> G3((G3 safety net))
  R1P2 --> G3
  R1P3 --> G3
  G2 --> R2P2[R2-P2 perf + stereo fixes]
  R2P2 --> G4p((G4p perf at target))
  R2P2 --> R2P3[R2-P3 budgets]
  R4P2 --> R4P3[R4-P3 legacy extraction + licence page]
  R4P3 --> G5((G5 cutover walkthrough))
  G5 --> R3P5[R3-P5 Tier B cut]
  R4P2 --> R4P4[R4-P4 layered split]
  G3 --> R4P4
  R4P4 --> R4P5[R4-P5 harvest + builders]
  R4P5 --> R3P6[R3-P6 Tier C cut]
  R4P4 --> R4P6[R4-P6 asset reorg]
  R3P1 --> R4P6
  R3P4{{R3-P4 storage decision}} --> R3P2d[R3-P2-04 design assets]
  R4P2 --> R5P1[R5-P1 UIStack]
  R4P3 --> R5P1
  R5P1 --> R5P2[R5-P2 spatial redesign] & R5P3[R5-P3 panels] & R5P4[R5-P4 palm menu]
  R5P3 --> R5P5[R5-P5 hint cards on new stack]
  R5P2 & R5P4 & R5P5 --> R5P6[R5-P6 device review]
  CS313{{CS-313 decision}} --> R6P1[R6-P1 token service]
  R6P0 --> R6P3[R6-P3 barge-in]
  R4P2 --> R6P2[R6-P2 guide tools]
  R5P3 --> R6P4[R6-P4 captions/states]
  R6P1 --> R6P5[R6-P5 privacy]
  R4P4 --> R7P1[R7-P1 ephemeris + sim clock]
  R5P1 --> R7P1
  R4P4 --> R7P3[R7-P3 room-aware MR]
  R7P1 --> R7P4[R7-P4 tours]
  R6P2 --> R7P4
  R2P3 --> R7P6[R7-P6 signature visuals]
  R2P2 --> R8P2{R8-P2 pipeline gate}
  G3 --> R8P1[R8-P1 XRI 3.7]
  G3 --> R8P3{R8-P3 Meta SDK spike}
  R8P2 & R8P3 --> G6((G6 platform decided))
  R5P6 & R6P1 & R6P3 & R6P4 & R7P3 & R7P4 & R2P3 & G4p --> G7((G7 feature complete))
  R1P1 --> R1P4[R1-P4 Unity in CI]
  R1P3 --> R1P4
  R1P4 --> R9P3[R9-P3 release engineering]
  G7 --> R9P2[R9-P2 store readiness]
  R6P5 --> R9P2
  R9P2 & R9P3 --> G8((G8 RC approved))
```

## 3. Waves (what runs at the same time)

| Wave | Cloud track (CC) | Terminal track (TERM, one editor at a time) | Owner | Exit |
|---|---|---|---|---|
| **W0 · now** | R6-P0-01 model id (serialized asset + default); R0-P1 drafted as a proposal | R6-P0-02 verify + APK before 2027-01-20 | approve programme (G0), D-017, metavr install | G0; voice hotfix shipped |
| **W1 · tooling + truth** | R0-P1 lands, R0-P2 skills; R1-P1 static checks + CI; R3-P1 Tier A tickets (graph-proven, grep-proven); R3-P2 docs (except P2-04) | in order: R2-P1 baseline (adb + OVR Metrics) → R0-P3 metavr → R0-P4 Unity CLI → R3-P1 verification (AppCheck UI2-off + Ui2SelfCheck) | R9-P1 name decision starts; CS-313 decision | G1, G2 |
| **W2 · safety net + skeleton** | R1-P2 harness; R4-P1 skeleton + `Cosmic.Game`; R6-P1 token client | in order: R1-P2 first run → R4-P1 validation → R3-P3 imports | storage decision (R3-P4); composition root (#7) | FX-QA-04 baseline green |
| **W3 · core rework** | R4-P2 composition root + app flow; R1-P3 tests; R2-P2 code fixes; R6-P2 tools; R6-P3 barge-in | in order: R2-P2 measurements and verification → R8-P1 XRI 3.7 → echo test | — | G3, G4p |
| **W4 · cutover + split** | R4-P3 legacy extraction + licence page; R4-P4 layered split; R5-P1 UIStack | R4 wave validations | **G5 headset walkthrough** | G5 |
| **W5 · clean + UI** | R3-P5 Tier B cut; R4-P5 harvest; R5-P2/P3/P4; R7-P1 ephemeris; R2-P3 budgets | R4-P6 asset reorg; R8-P2 / R8-P3 spikes only if needed | font; star catalogue; D-004 (#13) | G6 |
| **W6 · features** | R3-P6 Tier C; R5-P5; R6-P4; R6-P5; R7-P2/P3/P4/P6/P7; R1-P4 CI | device passes per feature; R5-P6 review | UI sign-off | G7 |
| **W7 · ship** | R9-P3 release engineering; fixes | R9-P2 store run; RC builds | **G8** | 1.0 |

Waves are sequential in their gates, not in calendar weeks; a wave closes when its exit gates have evidence.

## 4. Critical path

```
G0 → R0-P1 → R0-P4 Unity CLI → R1-P2 harness → R4-P1 skeleton → R4-P2 app flow → R4-P3 extraction → G5 walkthrough
   → R5-P1 UIStack → R5-P2/P3 → R5-P6 device review → G7 → R9-P2 store → G8
```
R4-P4 (layered split, after R4-P2 + G3) runs beside the UI work and gates R7-P1, not R5.
Parallel deadline track: **R6-P0 before 2027-01-20** (independent of everything else).
Parallel truth track: R2-P1 → G2 → R2-P2 → G4p, and R2-P2 → R8-P2 (decides whether URP joins the critical path).

## 5. Gates (evidence required)

| Gate | Name | Evidence | Approver |
|---|---|---|---|
| G0 | Programme approved | owner accepts `docs/rework/` and the decisions in `00_README.md` §5 | owner |
| G1 | Tooling ready | FX-GOV-01..04, FX-DEV-01..04 | AI engineer |
| G2 | Baseline measured | `docs/release/runs/<date>-baseline.md` with every place (FX-DEV-05) | terminal + owner |
| G3 | Safety net | FX-QA-01..05 green | principal engineer |
| G4p | Performance at target | FX-PERF-01, FX-STEREO-01 | terminal + owner |
| G5 | Legacy UI cutover | owner headset walkthrough with legacy disabled; FX-QA-04 green; licence page moved (R4-P3-05) | owner |
| G6 | Platform decided | R8 decisions recorded with measurements | owner |
| G7 | Feature complete | R5-P6 sign-off; FX-VO-01..07; FX-SIM-01..04; FX-CNT-01; FX-PERF-02; G4p | owner |
| G8 | Release candidate | FX-REL-01 + VRC pass on the RC build | owner |

## 6. How work enters the backlog

1. A roadmap ticket (`R4-P2-03`) becomes a backlog row when its wave opens: `| CS-4xx | R4-P2-03 … | [CC] | todo |`, with the
   roadmap id kept in the title so both documents stay linked.
2. **Existing rows are mapped, not duplicated.** Before opening a new row, search the backlog: CS-341 and CS-346 (assemblies,
   tests) → R4-P1/R1-P3; CS-347/CS-348 → R4-P4; CS-350/CS-351 → R4-P3/R3-P5; CS-352 → R5-P4; CS-355 to CS-357 → R4-P5;
   CS-369 → R3-P5-03; CS-313 and its follow-ups CS-231 to CS-233 → R6-P1; CS-372, CS-382, CS-384 → R2-P1; CS-386 → R2-P1-06 +
   R2-P2-07; CS-095 / CS-118 → R2-P2-01. The existing row keeps its id and gains the roadmap id in its notes; a superseded row is
   marked so, with a pointer.
3. Every row carries a **ticket spec** (template below) and the fixture ids it must pass.
4. The wave closes only when every row is `done` with notes and its gate has evidence.

### Ticket spec template
```
Ticket: CS-4xx (R4-P2-03) — <title>
Context: why, with links to the roadmap and the current-state finding
Scope: what changes (files/folders/assets)
Out of scope: what must not change
Contract: public API / events / data added or changed
Fixtures: FX-… that must pass (and how: static / EditMode / PlayMode / editor walk / device)
Docs: which docs change in the same commit (GDD.md for behaviour, architecture docs for structure)
Rollback: how to revert (one commit, tag, or feature flag)
Track: [CC] / [TERM] / [OWNER]; follow-up [TERM] verification ticket if CC
```

## 7. Cadence

- **Per wave:** orchestrator plans → agents in parallel → `verifier` on the combined diff → commit `<ID>: <title>` → [TERM] rows
  for verification → terminal validates → gate evidence in `docs/release/runs/`.
- **Per gate:** a short gate note in `docs/rework/gates/Gn.md` (evidence links, decision, date).
- **Programme health (each wave):** budgets from `tools/checks/budgets.py` (singletons, `Find*`, file lengths, unreachable
  assets, test count) recorded in a one-line table in `docs/rework/00_README.md` §6.
