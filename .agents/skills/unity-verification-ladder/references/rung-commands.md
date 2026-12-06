# Rung commands in full

Part of `unity-verification-ladder`. "Today" is the AI Assistant relay driven through `tools/mcp/` (read
`tools/mcp/README.md` first; never recreate the client in a scratchpad). "After R0-P4" is the Unity CLI 1.3.x with
`com.unity.pipeline` 1.0. CLI lines marked **verify on 6000.6** come from Unity's CLI docs (read at
`Unity-Technologies/unity-agent-plugin` commit `fa46de8`, 3 Dec 2026) and have **not** been run against this project;
the R0-P4-02 parity spike proves or corrects them, and `tools/unity/*` (R0-P4-03) wraps the ones that work. Until
then, the relay column is the only proven one.

## Contents

1. Common CLI flags and exit codes
2. Rung 1: static checks
3. Rung 2: compile
4. Rung 3: play mode
5. Rung 4: probes, walks and the console
6. Rung 5: capture
7. Rung 6: device
8. Relay failure modes and what they mean

## 1. Common CLI flags and exit codes

- Every editor call: `--project-path <repo>` (or `UNITY_PROJECT_PATH`). Without it the CLI scans every process on
  Unity 6, a second or more per call, and may hit an editor on a sibling checkout.
- Exit codes (stable across 1.x): 0 ok; 2 bad arguments (fix the command, do not retry); 6 command failed or
  compile errors; 7 network; 8 tests failed; 11 missing project, release or module; 12 no running editor answered
  (sandbox or editor closed; ask again, never read it as a compile failure); 14 timeout.
- Shell commands are preferred over `unity mcp` (Unity's own guidance; R0-P4-03).
- Modal dialogs still block the editor: `unity command editor status` may report `blocked_by_dialog`; CLI 1.3.0 adds
  `editor.dialog list|answer|dismiss`, but `EditorUtility.DisplayDialog` is not always detected. Safe Mode still
  prevents connection; `unity status` lists its compile errors.
- Analytics are opt-out: run with `DO_NOT_TRACK=1` or `unity analytics opt-out` once.

## 2. Rung 1: static checks

```bash
python3 -I tools/checks/run_all.py          # all checks; non-zero exit = a hard failure
python3 -I tools/checks/stereo_macros.py    # shaders only (also lists DrawProcedural/DrawMeshInstanced sites as warnings)
diff -r .agents/skills .claude/skills       # skills mirror, until tools/checks/skills_mirror.py exists
```

The checks are being written in R1-P1 (CS-393): `banned_api.py`, `stereo_macros.py`, `budgets.py`,
`asset_graph.py`, `docs_links.py`, `skills_mirror.py`, run in CI by `.github/workflows/checks.yml`. If a script named
here does not exist yet, report "rung 1: run_all.py not yet in the tree" rather than skipping silently.

## 3. Rung 2: compile

Today:
```powershell
pwsh tools/mcp/compile.ps1                 # refresh, wait, report errors since the refresh
pwsh tools/mcp/compile.ps1 -ShowWarnings
pwsh tools/mcp/compile.ps1 -NoRefresh      # read the result of a compile already running
```
Exit 0 clean, 1 compiler errors, 2 timed out or relay never answered, 3 refused (Play mode; `-Force` overrides).
Progress dots: `.` busy, `_` "Unity not detected" (a domain reload, expected), `:` re-ask after a quiet answer.

After R0-P4 (**verify on 6000.6**):
```bash
unity recompile --project-path <repo> --format json            # 0 compiled, 6 errors, 12 no editor
unity recompile --project-path <repo> --strict --format json   # warnings fail too
# or, asynchronous:
unity command script recompile --project-path <repo>
unity command script recompile_status --project-path <repo>    # poll until completed / up_to_date; tolerate connection errors during the reload
```
FX-DEV-04 is the fixture: a seeded compile error must surface as exit 6 with the message.

## 4. Rung 3: play mode

Today:
```bash
node tools/mcp/umcp.js run tools/mcp/enter_play_mode.cs   # assigns EditorApplication.isPlaying = true
# isPlaying reads false on the same frame; the script polls. Wait a few seconds for the domain reload.
node tools/mcp/umcp.js run tools/mcp/leave_play_mode.cs
```
`delayCall += EnterPlaymode()` never fires through the relay (CS-119); do not write your own variant.

After R0-P4 (**verify on 6000.6**):
```bash
unity command editor set_auto_tick --enabled true --project-path <repo>   # keep an unfocused editor ticking
unity command editor.playmode start --project-path <repo>
unity command job wait --project-path <repo> -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10
unity command editor.playmode stop --project-path <repo>
```
An unfocused editor or a locked desktop can freeze at frame 1 while status still says playing: the frame-count wait
is what proves Play is real.

## 5. Rung 4: probes, walks and the console

Today, UI 2.0 off (legacy dock):
```bash
# once, before Play: menu Cosmic Simulation > UI 2 > Turn Off (applies at next Play)
node tools/mcp/umcp.js run tools/mcp/enter_play_mode.cs
node tools/mcp/umcp.js run tools/mcp/legacy/app_check.cs
cat Logs/app_check.log                                     # [APP] lines are the verdict
```
App Check also has **Cosmic Simulation > Verify > Tag Probe**. It clicks with queued Input System events and
flushes after each one; `mouse.delta` and `scroll` cannot be driven that way (right-drag spin, wheel scale and
empty-space orbit need a person at the editor).

Today, UI 2.0 on (shell):
```csharp
// tools/mcp style: fully qualified, no using directives
internal class CommandScript : IRunCommand
{
    public void Execute(ExecutionResult result)
    {
        var ok = UnityEditor.EditorApplication.ExecuteMenuItem("Cosmic Simulation/UI 2/Run Check");
        result.Log(ok ? "UI2: started; read Logs/ui2_check.txt" : "UI2: menu item missing (did Ui2Builder compile?)");
    }
}
```
The check refuses outside Play. It presses through `GEButton.Click`, so it proves wiring and state, not pointing.

Console today: `node tools/mcp/umcp.js call Unity_GetConsoleLogs '{}'` (holds 200 entries; one component logging per
frame can bury a run, which is why the walks also write to `Logs/`).

Parked rework walk: `tools/mcp/smoke.cs` only with `COSMIC_REWORK` defined (CS-334); not a check of the live app.

After R1-P2 (built on R0-P4, **verify on 6000.6**):
```bash
unity command console status --project-path <repo>                  # consoleErrors, compilationFailed
unity command console get --project-path <repo> -- --since <cursor> # take the cursor before the walk
unity command script run --project-path <repo> --file tools/unity/AcceptanceWalk.cs --entry <Class.Method>
tools/unity/run-check                                               # wraps the above; writes docs/release/runs/<date>-editor.md
```
The exact file and entry names are fixed by R1-P2-02; use what `tools/unity/` actually contains.

## 6. Rung 5: capture

Today:
```bash
# 1. a RunCommand that sets SceneView.lastActiveSceneView.pivot/rotation from Camera.main (the player's eye)
# 2. then:
node tools/mcp/umcp.js call Unity_Camera_Capture '{}'
```
`GetEntityId()` returns a composite id (`156609:6912`) that the tool's integer `cameraInstanceID` will not take, so
call it with `{}`. `ScreenCapture.CaptureScreenshot` is refused ("User interactions are not supported").

After R0-P4 (**verify on 6000.6**, and whether the game view shows anything while OpenXR is active is unknown):
```bash
unity command capture game_view --project-path <repo> --source camera --output-path Screenshots/<step>.png
unity command capture scene_view --project-path <repo> --max-resolution 512
```
FX-DEV-03: a game-view capture of every build scene via the CLI.

## 7. Rung 6: device

The `quest-operator` agent runs this on the Windows terminal machine. Commands below are from Meta's metavr docs as
read for the rework research; the ones marked (asks) are on the `ask` list in `.claude/settings.json`. Until the
`quest-device-run` skill records what worked here, confirm flags with `metavr cli-help <command>`.

```bash
metavr --version                                           # expect 1.11.0
metavr device list
metavr app install -r Builds/Quest3/CosmicSimulationXR.apk # (asks)
metavr app launch com.jdmaxilius.cosmicsimulationxr --cold-start --wait-for-idle --verify
metavr log -t Unity -l W -n 500
metavr capture screenshot -o docs/release/runs/<date>-<topic>-<place>.png --width 2048 --height 2048
metavr perf capture --app com.jdmaxilius.cosmicsimulationxr --mode vr --duration 10000 -o <name>
metavr perf analyze-trace <name> --focus frames --report-out <name>.md
```
Plain `adb` fallbacks: `adb install -r <apk>`, `adb shell monkey -p com.jdmaxilius.cosmicsimulationxr 1`,
`adb logcat -s Unity`.

Run file: `docs/release/runs/<YYYY-MM-DD>-<topic>.md`, rows from `docs/release/QUEST_RUN_SHEET.md`, verdicts per
fixture id. A Link session is Multi Pass and cannot stand in for this rung on anything stereo.

## 8. Relay failure modes and what they mean

| You see | It means | Do |
|---|---|---|
| "Unity not detected" | Domain reload in progress | Retry (`umcp.js --retries`) |
| NOT-OK with a successful log | A warning was logged | Read the text; the walks print their own verdict |
| No answer at all, editor open | A modal dialog (often an `OpenScene` save prompt) | A person clicks it; then fix the script that caused it |
| Relay never comes up after launch | Safe Mode (compile error at startup) | Read `Logs/Editor.log`, fix, relaunch |
| `Image` type errors in a RunCommand | `Image` resolves to `Unity.AI.Image` | Write `UnityEngine.UI.Image` |
| Every dock tile and tag refused, no error | Intro still running | Check `ExperienceDirector.IntroRunning`; open exactly one view scene |
