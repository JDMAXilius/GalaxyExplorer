# R1 · Verification and quality: the safety net

**Goal.** Make every later change provable: static checks anyone (cloud or terminal) can run, a scenario harness in the real
editor, unit and PlayMode tests, and CI. **Why before the restructure:** R4 moves and splits most of the code; without a net,
regressions surface only on the headset weeks later.

| | |
|---|---|
| Lead | Principal engineer (cloud) · terminal operator for P2/P4 |
| Depends on | R0-P1 (hooks), R0-P4 (Unity CLI) for P2; R4-P1 (`Cosmic.Game` assembly) for P3 |
| Unlocks | R4-P2 onwards (refactors land behind tests), R3-P5 (legacy deletion proven safe), R8-P1 (XRI upgrade) |
| Exit gate | **G3 Safety net** (P1 + P2 + P3 green) |
| Existing backlog rows absorbed | CS-341 (assemblies) → R4-P1 then R1-P3; CS-346 (test suites) → R1-P3 |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Static checks + CI skeleton | CC | M | R0-P1 |
| P2 | Scenario harness on the Unity CLI | CC + TERM | M | R0-P4 |
| P3 | Test assemblies and first tests | CC (+TERM runs) | L | R4-P1 |
| P4 | Unity in CI (GameCI) | OWNER + TERM | M | P3, licence decision |
| P5 | Performance regression capture | CC + TERM | S | R2-P1, P3 |

### P1 · Static checks + CI skeleton (runs without Unity)
- **R1-P1-01** `tools/checks/banned_api.py` (code only; comments and strings skipped): `UnityEngine.Input`, `GetInstanceID`,
  `CompilePlayerScripts`, `SendMessage`. Hard failures from day one.
- **R1-P1-02** `tools/checks/stereo_macros.py`: every `.shader` with a vertex stage has `UNITY_VERTEX_OUTPUT_STEREO` and
  `UNITY_SETUP_INSTANCE_ID`; no `#pragma geometry`; `#pragma target` ≤ 4.5 (hard failures). C# `DrawProcedural*`/
  `DrawMeshInstanced*` call sites are listed as **warnings only** until the [TERM] measurement of whether BiRP already applies the
  instance multiplier (the row next to CS-118) settles the rule.
- **R1-P1-03** `tools/checks/budgets.py`: ratchet counters (singletons, runtime `Find*`, `Resources.Load` outside an allowlist,
  `Update` methods, file length > 600 lines, UI polling). Today's counts, measured by the tool on 6 Dec 2026 (21 singletons — the audit's 18 missed `Singleton<T>` subclasses and digit-named classes — 75 runtime `Find*`, 99 `Update` methods, 9 files over 600 lines), are the ceiling; a change may
  lower, never raise them; R4 drives them to their targets.
- **R1-P1-04** `tools/checks/asset_graph.py`: the GUID reachability graph from the research (build scenes + Resources +
  ProjectSettings roots) turned into a tool: lists unreachable files, simulates a deletion ("what else dies if I remove X").
- **R1-P1-05** `tools/checks/docs_links.py` + skill mirror check (`.agents/skills` = `.claude/skills`).
- **R1-P1-06** `.github/workflows/checks.yml`: runs all of the above on every push (Python only, minutes, free).
- **Exit:** FX-QA-01 (CI red on a seeded banned API), FX-QA-02 (CI red on a seeded shader without macros), FX-QA-03 (budget
  ratchet rejects a new singleton).

### P2 · Scenario harness on the Unity CLI
- **R1-P2-01 [CC]** Port the acceptance walk to UI 2.0 (AppCheck clicks the legacy dock and fails with UI 2.0 on; `Ui2SelfCheck`
  only presses buttons programmatically). New `AcceptanceWalk` drives real pointer events through `DesktopMouseInput` and
  covers the FX-ACC baseline set (`05_SPECS_AND_FIXTURES.md`); target scenarios are added by the phases that enable them.
- **R1-P2-02 [CC]** `tools/unity/run-check` runs a walk via `unity command script run --file … --entry …`, collects the
  console since a cursor, captures the game view per step, writes `docs/release/runs/<date>-editor.md`.
- **R1-P2-03 [TERM]** First run on 6000.6; record pass/fail; fix harness issues only (no product fixes here).
- **Exit:** FX-QA-04 (the baseline set passes on the current app with UI 2.0 on, with captures).

### P3 · Test assemblies and first tests
- **R1-P3-01** Test asmdefs per assembly (`*.Tests.EditMode`, `*.Tests.PlayMode`), `UNITY_INCLUDE_TESTS` constraint;
  `"testables": ["com.unity.inputsystem"]` in the manifest; reference `Unity.InputSystem.TestFramework`.
- **R1-P3-02 EditMode:** Pull state machine transitions; `SimClock`; `UIStack` Back rules; Guide event parsing (recorded Realtime
  frames, no network); `Quest3ProjectSetup` constants; shader macro test (same as P1-02, inside Unity).
- **R1-P3-03 PlayMode:** `InputTestFixture` mouse pull/spin/scale; place switch via `PlaceDirector`; notice shown on failed load;
  panel opens on `SelectionChanged`.
- **R1-P3-04** `tools/unity/test` uses `unity command test run` against the open editor in the terminal session (`unity test`
  refuses a project that is already open, exit 6); `unity test` (JUnit output, exit 8 on failure) is for CI only.
- **Exit:** FX-QA-05 (≥ 40 tests, all green, < 5 min locally), coverage of every service in `02_TARGET_ARCHITECTURE.md` §4.3.

### P4 · Unity in CI
- **Decision (OWNER):** Unity licence for CI (Personal `.ulf` + email/password, or Pro serial) and runner (GitHub-hosted Ubuntu
  with 1 GiB shared memory, or a self-hosted Windows runner on the terminal machine).
- **R1-P4-00** Verify a `unityci/editor` image exists for 6000.6.0f1 with the Android module (unconfirmed); otherwise use the
  self-hosted Windows runner with the installed editor.
- **R1-P4-01** `game-ci/unity-test-runner@v4.4.0` EditMode + PlayMode on push.
- **R1-P4-02** `game-ci/unity-builder@v6.0.0` Android build nightly with a custom `buildMethod` that calls
  `Quest3ProjectSetup.ConfigureProject()` (GameCI's default build script overrides keystore settings).
- **Exit:** FX-QA-06 (CI produces a signed-debug APK artifact and test report).

### P5 · Performance regression capture
- **R1-P5-01** Performance Testing package micro-benchmarks for hot paths (pointer raycast, ephemeris update, star field update).
- **R1-P5-02** Device capture per release candidate through `tools/quest/perf-capture` (R2), compared with `perf compare`.
- **Exit:** FX-PERF-03 wired into the release-candidate checklist.

## Risks
- OpenXR may interfere with batch-mode PlayMode tests → run PlayMode tests with XR disabled; XR paths covered by device runs.
- Single Pass Instanced cannot be exercised in editor tests → static check + per-eye device screenshots (R2) instead.
