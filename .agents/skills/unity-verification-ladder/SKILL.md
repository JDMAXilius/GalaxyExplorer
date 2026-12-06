---
name: unity-verification-ladder
description: "Definition of done for any Unity change in Cosmic Simulation XR, as a seven-rung ladder: static checks (python3 -I tools/checks/run_all.py), compile, play mode, probe or acceptance walk (AppCheck, Ui2SelfCheck), capture, Quest device run, and an honest report of what was and was not proven. Gives the command for each rung today (editor relay, tools/mcp) and after rework R0-P4 (Unity CLI), says which rungs the cloud session can climb and which must become a [TERM] ticket. Use this skill whenever finishing, verifying, testing, reviewing or marking done any change to C#, shaders, prefabs, scenes, packages or settings, whenever writing a backlog note, commit message, run file or hand-off that claims something works, and whenever someone asks 'is it done', 'did you test it', 'does it compile' or 'can we ship this', even for a one-line fix."
license: MIT
compatibility: "Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, XRI 3.6.0, XR Hands 1.9.0, Input System 1.20, Meta Quest 3 (Android, Single Pass Instanced). Today: AI Assistant relay (com.unity.ai.assistant 2.19.0-pre.2) via tools/mcp. Later: Unity CLI 1.3.x + com.unity.pipeline 1.0 (not yet proven on 6000.6), metavr 1.11.0."
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "AGENTS.md; tools/mcp/README.md; docs/rework/roadmaps/R0_FOUNDATIONS.md P4, R1_VERIFICATION.md P1-P2; docs/rework/05_SPECS_AND_FIXTURES.md; research_notes unity_cli_tests_ci.md section 1 (Unity CLI docs read at unity-agent-plugin fa46de8); ladder pattern idea from chongdashu/unreal-5.9-skill (no text copied)."
---

# Unity verification ladder

A change is done when the highest rung it needs has been climbed **and the report says which rungs were climbed**.
Climb in order; a lower rung failing stops the climb.

## Critical rules

1. **Never mark done what was not proven** (AGENTS.md Never 7). "Compiles by reading" is rung 1, not rung 2.
   A [CC] row that lands by reading is written as *done in code, not run*, and a [TERM] row is opened to verify it.
2. **The cloud session climbs rung 1 and reads; nothing else.** It has no editor, no Unity CLI and no headset. Rungs
   2-6 are a **[TERM] ticket** with the exact commands and pass lines (template below). Never claim them from the
   cloud.
3. **Read the verdict text, not the transport status.** The relay answers NOT-OK on any logged warning; App Check and
   `Ui2SelfCheck` write their own verdicts to `Logs/`. The Unity CLI's exit code 12 means "no editor answered", never
   "compile failed".
4. **Editor and Link cannot prove stereo.** Editor play mode is mono and Link is Multi Pass; only the Android build
   (Single Pass Instanced) on the headset, one eye at a time, proves a shader or draw-call change (rung 6,
   `stereo-shader-check`).
5. **Never edit scripts during Play** (AGENTS.md Never 5); confirm `isPlaying == false` before rung 2.
6. **One editor driver at a time** (AGENTS.md Never 6): rungs 2-5 run in the single `unity-editor` agent or the
   terminal's main session.
7. **Never `console clear`** (it deletes the user's own entries) and never `CompilePlayerScripts` through the relay.

## Which rungs a change needs

| Change | Highest rung required |
|---|---|
| Docs, backlog, skills, tools outside `Assets/` | 1 |
| C# logic with no scene/visual effect (data, parsing, editor tool) | 2, plus an EditMode test once R1-P3 exists |
| Runtime behaviour, UI, input, scene or prefab wiring | 4 (walk), 5 if anything visible changed |
| Shader, material, `CommandBuffer` / `DrawProcedural`, camera, XR settings | 6 (device, one eye at a time) |
| Hand, controller or passthrough behaviour; performance | 6 |
| Player settings, packages, `Quest3ProjectSetup`, manifest | 2, then an APK build and 6 |

## The ladder

| Rung | Proves | Today (relay, `tools/mcp/`) | After R0-P4 (Unity CLI) | Who |
|---|---|---|---|---|
| 1 Static | Banned APIs, stereo macros, budgets, docs links, skills mirror | `python3 -I tools/checks/run_all.py` | same | cloud + terminal |
| 2 Compile | The editor compiles with zero `error CS` | `pwsh tools/mcp/compile.ps1` (exit 0 clean, 1 errors, 2 timeout/no relay, 3 refused in Play) | `unity recompile --project-path <repo> --format json` (exit 0 / 6 errors / 12 no editor); `--strict` fails on warnings. *verify on 6000.6* | terminal |
| 3 Play | The app boots in editor Play | `node tools/mcp/umcp.js run tools/mcp/enter_play_mode.cs` (assigns `isPlaying = true`, then poll) | `unity command editor.playmode start` + `unity command job wait -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10`. *verify on 6000.6* | terminal |
| 4 Probe / walk | Real clicks do the right thing; console clean | App Check (UI 2.0 off) + `Ui2SelfCheck` (UI 2.0 on); console via `Unity_GetConsoleLogs` | `tools/unity/run-check` acceptance walk (R1-P2, FX-ACC baseline); `unity command console get --since <cursor>` | terminal |
| 5 Capture | It looks right on screen | `node tools/mcp/umcp.js call Unity_Camera_Capture '{}'` (scene view only) | `unity command capture game_view --source camera --output-path <file>.png`. *verify on 6000.6 with OpenXR active* | terminal |
| 6 Device | It works on the Quest, both eyes | `quest-operator`: APK, install, launch, logcat, one eye at a time, run file | same (the CLI does not drive the headset) | terminal + person |
| 7 Report | What was verified vs not | backlog note / run file / commit body | same | everyone |

Full commands, flags and failure modes for each rung: [references/rung-commands.md](references/rung-commands.md).

### Rung 1 · Static checks (cloud can climb)

- `python3 -I tools/checks/run_all.py` from the repo root. `tools/checks/` is being built by R1-P1 (CS-393); if
  `run_all.py` is not there yet, say so in the report and run the interim checks: the grep in
  `birp-openxr-guardrails` ("Hard bans at a glance") over the touched files, and
  `diff -r .agents/skills .claude/skills` for skill changes.
- Rung 1 also covers *reading*: re-read the diff as a compiler would (types, `using`s, `#if` symbols such as
  `UNITY_EDITOR`, `DEVELOPMENT_BUILD`, `COSMIC_REWORK`), and check every serialized field rename has a
  `FormerlySerializedAs`. Reading is evidence of intent, not of compilation.

### Rung 2 · Compile (terminal)

- Today: `pwsh tools/mcp/compile.ps1`. It refuses in Play, refreshes, waits out the domain reload and reports only the
  `error CS####` lines written since the refresh. `-ShowWarnings` lists warnings too.
- A compile error **at editor startup** opens Safe Mode, where the relay never comes up: read `Logs/Editor.log`.
  Under the CLI, `unity status` lists `safeMode.compileErrors`; `unity recompile` cannot report a Safe Mode error.
- Player-only `#if` branches (`UNITY_ANDROID && !UNITY_EDITOR`) are not compiled by the editor. Check them by
  reading or with a real APK build, never with `PlayerBuildInterface.CompilePlayerScripts` (crashes the editor).

### Rung 3 · Play (terminal)

- Open `main_scene`, or **exactly one view scene** so `PlayFromViewScene` quick-starts past the intro. Save anything
  dirty first; never `OpenScene` in Single mode on a dirty scene (use `OpenSceneMode.Additive`).
- If nothing responds after boot, check `ExperienceDirector.IntroRunning` first: a stalled intro makes
  `ExperienceDirector.Switch` refuse everything silently.
- Leave with `node tools/mcp/umcp.js run tools/mcp/leave_play_mode.cs` (later `unity command editor.playmode stop`).
- After Play, revert runtime-leaked material values under `Assets/materials/` before committing (AGENTS.md Never 10).

### Rung 4 · Probe / walk (terminal)

- **UI 2.0 off** (menu **Cosmic Simulation > UI 2 > Turn Off**, takes effect at the next Play): enter Play, then
  `node tools/mcp/umcp.js run tools/mcp/legacy/app_check.cs`; the verdict is the `[APP]` lines in
  `Logs/app_check.log` (last full pass recorded: 39/39, CS-366).
- **UI 2.0 on** (**Turn On**, then Play): `EditorApplication.ExecuteMenuItem("Cosmic Simulation/UI 2/Run Check")`
  through a small RunCommand script, hands off the mouse; the verdict is `Logs/ui2_check.txt` (last recorded: 62/62,
  CS-360). It presses buttons by name, so it proves wiring, not pointing.
- Read the console after the walk: any error, exception or assert during the run is a failure, whatever the walk said.
- After R1-P2: `tools/unity/run-check` runs the `AcceptanceWalk` through real pointer events, takes a console cursor
  first, captures each step and writes `docs/release/runs/<date>-editor.md` (FX-QA-04).

### Rung 5 · Capture (terminal)

- Today only the **scene view** captures reliably. Frame it at the player's eye (`SceneView.pivot` / `rotation` from
  `Camera.main`) and call `Unity_Camera_Capture` with `{}`. `ScreenCapture.CaptureScreenshot` is refused by the relay.
  The scene view does not use the game camera's clear colour, so passthrough content shows on the editor's light
  background.
- After R0-P4: `capture game_view`; prefer `--source camera` (a `screen` capture on a locked Windows session came
  back solid cyan with no error). A game-view capture is one composited image: **not a stereo check**.

### Rung 6 · Device (terminal + a person in the headset)

- Build: menu **Cosmic Simulation > Quest 3 > Build APK** (`Builds/Quest3/CosmicSimulationXR.apk`, never committed).
- Run by the `quest-operator` agent with `metavr` 1.11.0 pinned (commands in the references; the `quest-device-run`
  skill, R0-P2-05, will hold the commands proven on this machine). Package `com.jdmaxilius.cosmicsimulationxr`.
- Every run writes `docs/release/runs/<YYYY-MM-DD>-<topic>.md`: build id and APK hash, headset OS, what was run, a
  row per place, screenshots beside it, logcat excerpts, a verdict per fixture id (`docs/rework/05_SPECS_AND_FIXTURES.md`).
- Stereo: the operator closes one eye at a time in every place (run sheet row N1 in
  `docs/release/QUEST_RUN_SHEET.md`); `metavr capture screenshot` composites both eyes and cannot show a one-eye fault.
- Performance numbers only with `setprop debug.crcs.disable_charging_boost 1`; say "passthrough: CPU level 3, GPU
  level 2 cap" next to every passthrough number.

### Rung 7 · Report (everyone)

Write it where the work is recorded (backlog note, run file, commit body):

```text
Verified: rung 1 (run_all.py clean), rung 2 (compile.ps1 exit 0), rung 4 (App Check 39/39, UI 2.0 off).
Not verified: rung 5 (no capture taken), rung 6 (no device run) -> CS-### [TERM] opened.
Known gaps: right-drag spin untestable with queued events (reads mouse.delta).
```

- Name the rung, the command and the number it printed. "Looks fine" is not a result.
- A skipped rung is listed with the reason and the ticket that will climb it.
- A defect found while climbing becomes a [CC] row with the evidence (terminal) or a [TERM] row (cloud).

## [TERM] hand-off template (cloud session)

```markdown
| CS-### | TERM | Verify <ID> (<one-line change>): rung 2 `pwsh tools/mcp/compile.ps1` exit 0; rung 3 open <scene>, enter Play; rung 4 <App Check | Ui2SelfCheck | named steps> with pass line <...>; rung 5 capture <what, from where>; rung 6 <places, one eye at a time> | <ID> | todo |
```

Give each rung a pass line a stranger could judge ("the Saturn card opens within 2 s of the click, console clean"),
not "check it works".
