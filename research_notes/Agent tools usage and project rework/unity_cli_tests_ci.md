# Unity 2026 agent tooling, automated tests and CI for a Unity 6000.6 BiRP XR app

Scope: replacing the deprecated AI Assistant MCP relay (`relay_win.exe --mcp`, `Unity_RunCommand` / `Unity_GetConsoleLogs` / `Unity_Camera_Capture`, `com.unity.ai.assistant` 2.19.0-pre.2) with the Unity CLI, and building a test + CI layer for this project (Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, XRI 3.6.0, XR Hands 1.9.0, Input System 1.20, Android IL2CPP ARM64 Vulkan, zero tests today). Research date 6 Dec 2026.

Source markers: **[OPENED]** = I read the primary page or file itself (curl/pandoc, or a read-only `git clone` into the scratchpad). **[SNIPPET]** = only a search-result summary or a third-party page summarised by a fetch tool. **[REPO]** = a fact read from this project's own files. Nothing was installed or run against Unity.

Main primary corpus: `Unity-Technologies/unity-agent-plugin` cloned read-only at commit `fa46de8` (3 Dec 2026). Its `unity-cli` skill (metadata version 1.3.0) and `unity-pipeline` skill are Unity's own, versioned CLI documentation, more detailed than docs.unity.com.

---

## 1. Unity CLI: what it is, install, version, MCP mode, editor control, and migration from the relay

### Takeaway
The Unity CLI (`unity`, 1.0.0 on 12 Nov 2026, now 1.3.0 on 3 Dec 2026) plus the `com.unity.pipeline` package (1.0) replaces the relay. It drives a running Editor over a loopback-only HTTP server: `unity command script eval|run` for C#, `editor.playmode start|stop`, `test run`, `console get|status`, and `capture game_view|scene_view`. `unity mcp` gives MCP clients the same surface. It removes most of this project's relay workarounds: game-view capture works, warnings don't fail a call by default, domain reloads are expected and polled, and no reflection ban is documented. Two limits remain: modal dialogs still block the main thread, and Safe Mode still prevents connection.

### Cited Findings

**What it is, status, versions**
- Unity's deprecation page: "Unity has deprecated the MCP server component of the in-editor AI assistant package `com.unity.ai.assistant`… The `unity mcp` command in the Unity CLI replaces the in-Editor server. The Unity CLI includes its own MCP server, built on the Unity Pipeline package. It uses the same protocol." It adds that the CLI's MCP mode "is not part of the deprecation. It remains fully supported", and that third-party GitHub MCP packages are unaffected. [OPENED] — [Unity CLI docs: Replace the in-Editor MCP server](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)
- The same page says `unity command` and `unity eval` "drive the Editor directly, without MCP in between. They're faster and use fewer tokens than MCP. Use these commands if your agent can run shell commands." [OPENED] — [same page](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)
- Capabilities from that page:
  - **Editor versions:** "The CLI manages any Editor version. To drive a running Editor through the Unity Pipeline package, use Unity 6.0 LTS or later."
  - **Network:** "the local pipeline server accepts connections on localhost only."
  - **Licensing:** "The CLI is free and separate from Unity AI."
  - **CI:** without any agent it installs Editors, manages projects, runs headless builds and runs test suites, so it is "usable as a continuous integration (CI) tool on its own".
  - **Coexistence:** "Versions 2.13 and later of the in-editor AI assistant package fix a conflict between the CLI and the in-editor AI assistant package."

  [OPENED] — [same page](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)
- Unity blog "The Unity CLI 1.0 is here!" is dated **Nov 17, 2026**. It says: "On July 15, 2026, we brought Unity to the terminal. Today at Unite Tokyo, the Unity CLI and the Pipeline package (com.unity.pipeline) are out of beta." Other claims in the post:
  - Recent Unity Hub releases install the CLI.
  - "commands, flags and output stay compatible across 1.x releases", with deprecation warnings before anything is removed.
  - `unity setup` installs the official plugin for Claude Code, Codex, Grok Build or Antigravity.
  - `unity projects create` adds the Pipeline package to new projects.

  [OPENED] — [Unity blog](https://unity.com/the-unity-cli-1.0-is-here)
- The skill's CHANGELOG dates the releases: CLI `1.0.0` (2026-11-12), `1.0.1` (2026-11-16), `1.1.0` (2026-11-25), `1.2.0` (2026-12-02), `1.3.0` (2026-12-03). The blog date (17 Nov) is the announcement, five days after the 1.0.0 tag. [OPENED] — [unity-cli CHANGELOG.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md)
- Pipeline docs: "com.unity.pipeline lets a client — CLI, CI, or an agent — drive a running Unity Editor (or a development Player) over a local HTTP API by executing registered commands." The published docs are `@1.0`. [OPENED] — [Pipeline 1.0 manual](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html)

**Install**
- Install commands:
  - macOS/Linux: `curl -fsSL https://unity.com/install.sh | bash`
  - Windows: `irm https://unity.com/install.ps1 | iex`
  - Verify: `which unity && unity --version`
  - Keep current: `unity self-update --check --format json`

  The skill says: "Always use the latest version of the Unity CLI." [OPENED] — [unity-cli SKILL (unity-cli.md)](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)
- Per project, run `unity pipeline install [--project-path P]`. It adds `com.unity.pipeline` from the Unity registry to `Packages/manifest.json`, and since CLI 1.1.0 also installs the `unity-pipeline` agent skill (`--no-skill` opts out). `unity pipeline editors --format json` lists reachable Editors and their Pipeline status. `unity pipeline list-versions` lists published versions. [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md); [CHANGELOG 1.1.0](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md)
- An Editor that is already open picks up a newly added package only on its next refresh, usually when its window regains focus. Until then `unity status` reports `STATUS_PIPELINE_LOAD_PENDING`. Known bad range: "On Unity 6000.5.0 to 6000.5.2 the package can't start its server at all". [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)

**Connectivity and localhost**
- Connectivity covers "the loopback-only HTTP servers, their port ranges, the port descriptor file used for discovery, and the bearer-token authentication every request must carry".
  - Editor server: ports 7800-7849. Runtime (dev Player) server: 7900-7949.
  - Editor descriptor: `Library/Pipeline/.unity-pipeline-port`.
  - Server control: Window > Pipeline > Start/Stop Server; on 6.3+ there is also a toolbar toggle.

  [OPENED] — [Pipeline: Connectivity](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/connectivity.html); [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- `unity mcp` no longer accepts `--instance <host:port>`, because "talking to an Editor requires that Editor's per-instance auth token". Always target with `--project-path` or `UNITY_PROJECT_PATH`. [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- Sandboxed agents: a restrictive sandbox can hide a running Editor. On Windows a separate restricted account can't read the discovery file; on macOS a network sandbox can block loopback. Read exit `12` as "ask again once the sandbox allows loopback", never as a compile failure. [OPENED] — [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md); [CHANGELOG](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md)

**Driving the Editor (the commands that replace the relay tools)**
- Always pass `--caller plugin --skill <name>` and `--project-path <project>`. Without `--project-path`, on Unity 6 (6000.x) the CLI scans every process, "a second or more on each call". [OPENED] — [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- Live round-trip: "roughly 200–600 ms with no script recompile and no domain reload". [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- Command reference:
  - **Run C#:** `unity command script eval "<code>"` or `script eval --file AgentScripts/X.cs` (supports `using`, top-level code and `await`; `--dry-run` compiles only; `--auto-import`; `--internals` "Compile so Unity's internal APIs are callable", Editor only).
  - **Bulk building:** `unity command script run --file AgentScripts/Build.cs --entry Build.All [--args '[..]']` compiles one project `.cs` in memory, with "No domain reload, no code carried through the protocol"; iterating costs under about 2 s. Builder files should live **outside `Assets/`**.
  - **Errors:** a failed eval exits 6 with `errorCode` `COMPILATION_ERROR` | `RUNTIME_EXCEPTION` | `TIMEOUT` | `INVALID_COMMAND_ARGS`. Runtime exceptions come back with `file:line` mapped to source.

  [OPENED] — [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md); [Pipeline: script commands](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/scripts.html)
- **Play mode:**
  - `unity command editor.playmode start|pause|stop` and `editor.playmode set_run_in_background`.
  - `unity command editor set_auto_tick --enabled true` keeps an unfocused Editor ticking.
  - Prove frames are advancing with `unity command job wait -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10`. The recipe warns: "an unfocused Editor or a locked desktop can freeze at frame 1 while `unity status` still reports it as playing".

  [OPENED] — [playmode-verification-loop.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/playmode-verification-loop.md)
- **Compile:**
  - `unity command script recompile` then poll `script recompile_status` until `completed` or `up_to_date`, and "Tolerate connection errors while the domain reload is in flight — that is expected."
  - `unity recompile [--strict]` exits 0 compiled, 6 errors, 12 Editor unreachable. "Warnings do not fail by default… `--strict` makes them fail." It "cannot report errors that put the Editor into Safe Mode."

  [OPENED] — [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md); [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md)
- **Console:**
  - `unity command console status` reports `groundTruth.consoleErrors` and `compilationFailed`.
  - `unity command console get --level error`, or `console get -- --since <cursor>`, reads entries.
  - Take a cursor before the first operation. "Never run `console clear`: it also deletes the user's own entries."

  [OPENED] — [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)
- **Capture:**
  - `unity command capture game_view --output-path Screenshots/x.png` writes "what the Game window shows, incl. overlay UI".
  - `capture scene_view --max-resolution 512` returns an inline image.
  - `capture editor_window --window Inspector` captures an Editor window.
  - `source=screen` (default for game_view) reads the game view render target. `source=camera` renders a named camera off-screen and "works without a Game view window".
  - `editor_window` and `scene_view --source screen` fail in batchmode.
  - A `screen` capture on a locked Windows session came back "a solid cyan image with no error"; use `--source camera` when the machine may be locked.

  [OPENED] — [Pipeline: capture commands](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/capture.html); [playmode-verification-loop.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/playmode-verification-loop.md)
- **Tests in a running Editor:**
  - `unity command test list --mode editor|playmode|all`.
  - `unity command test run --mode editor --filter MyFixture.MyTest`; `--async-tests true` plus `test status` for long runs or any run that may reload the domain.
  - "Tests run on a failed compile use the last assemblies that built."

  [OPENED] — [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- **Other command groups in Pipeline 1.0:**
  - `scene`, `gameobject`, `component`, `prefab` (incl. `prefab save_contents` "Edit a prefab in an isolated stage and save"), `asset`, `material`, `lighting`.
  - `build run|status`, `build.target switch`, `build list_profiles`.
  - `settings.player get|set`, `package add|remove`, `editor invoke_menu`, `editor quit`, `diagnostics get_performance`, `diagnostics run_audit` (Project Auditor).
  - `diagnostics profiler_record|profiler_summary|profiler_frame|profiler_markers` (Profiler capture and analysis).
  - `job batch` (several commands in one transactional request).

  [OPENED] — [Pipeline 1.0 command index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html)
- **Modal dialogs** still block: "A stuck command may mean a modal dialog is open… `status: "blocked_by_dialog"`… it can't be clicked over CLI. Some dialogs (`EditorUtility.DisplayDialog`) aren't detected yet." [OPENED] — [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md). CLI 1.3.0 adds `unity command editor dialog` / `editor.dialog list|answer|dismiss` for answering an open modal. [OPENED] — [unity-cli.md command table](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md); [CHANGELOG 1.3.0](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md)
- **Safe Mode:** "C# compile errors boot the Editor into Safe Mode, where the Pipeline package doesn't load". `unity status` reports Safe Mode and lists the compile errors (`safeMode.compileErrors`). [OPENED] — [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)
- **Runtime (dev Player) server:** "Experimental… currently targets desktop (Windows, macOS, Linux) Player builds; other platforms are not officially supported yet."
  - `runtime simulate_key` and `runtime simulate_pointer` (Input System), `console write` and `runtime set_time_scale` hit the Runtime server, "which does not run in the Editor".
  - Method reload (`[MethodReload]`, `script.methodreload reload_player`) works "including IL2CPP" through an IL interpreter.

  [OPENED] — [Pipeline: Runtime setup](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/runtime-setup.html); [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- **Exit codes** (stable): 0 ok; 2 bad arguments (fix the command line, don't retry); 6 command failed or no Editor (don't rewrite the command); 7 network; 8 tests failed; 11 missing project, release or module; 12 no running Editor answers; 14 timeout. [OPENED] — [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md); [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- **Analytics** are opt-out: "a user who never chose is opted in". Turn off with `unity analytics opt-out` or `DO_NOT_TRACK=1`. [OPENED] — [diagnostics-maintenance.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/diagnostics-maintenance.md)

**MCP mode and its tool list**
- `unity mcp` is a stdio MCP server built into the binary. It "exposes the commands of a connected Unity Editor as MCP tools… The server starts even when no Editor is running". It declares `tools/list_changed`, so tools appear once an Editor connects. Until then the list holds a single `unity-cli-status` tool. [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- **Tool naming:** one tool per Editor command, named by the full command with spaces and dots as `_` (`script_eval`, `test_run`, `capture_game_view`, `editor_playmode_start`, `console_get`). With `--tool-groups` (which `unity mcp configure` writes) there is one tool per group: about 180 commands become about 40 tools, under the tool limits of VS Code (128), Windsurf (100) and Cursor (40). `script_eval` and `exec` "stay their own tools, so approving a group never approves running C#".
  - **Job tools:** `job_start` / `job_status` / `job_wait` / `job_cancel` are always present with an Editor; `job_wait` waits at most 45 s.
  - **Offline CLI tools:** `--cli-tools` adds six read-only tools that run with no Editor: `unity-status`, `unity-editors-list`, `unity-projects-list`, `unity-projects-info`, `unity-releases`, `unity-doctor`.

  [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- **Filters:** `--tools "script.eval,capture.*"`, `--exclude-tools`, `--exclude-tool-groups "scene,editor.*"`, and `--exclude-annotations destructive` ("hides every command that deletes or overwrites data or runs code"). A hidden call "never reaches the Editor". [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- **Capture over MCP:** if the Editor can't respond (for example a modal is open), `capture_game_view` / `capture_scene_view` return an error. They fall back to an OS screenshot only when `UNITY_MCP_DESKTOP_FALLBACK=1` is set. [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- **Unity's own guidance:** "When you can run shell commands, use `unity command` and the rest of this CLI, not the Unity MCP server. The CLI reaches more than the server's tools. MCP is for clients that have no shell." [OPENED] — [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)

**Migration path from the relay (official)**
- Official steps:
  1. Install the CLI.
  2. `unity pipeline install`.
  3. `unity mcp configure <client>`.
  4. `unity mcp configure --list`.
  5. `unity skill install <agent-name>`.

  [OPENED] — [Unity CLI docs](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)
- `unity mcp configure` finds a legacy entry by its relay command (`~/.unity/relay/`, usually key `unity-mcp`). It asks to remove it, or removes it without asking under `--replace-legacy`. "For `claude-code`… it never edits Claude Code's config: it prints the `claude mcp remove` command for each legacy entry it finds in `~/.claude.json`." [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)
- **Tool mapping, verbatim:** "The legacy tool names (`Unity.ManageGameObject`, `Unity.RunCommand`, ...) have no aliases":
  - `Unity.RunCommand` → `script eval`
  - `Unity.ReadConsole` → `console get`
  - `Unity.ManageEditor` → `editor status` and `editor.playmode start|pause|stop`
  - `Unity.ManageScene` → `scene create|open|save|get_hierarchy`
  - `Unity.ManageScript` → `script create`, `asset read_text|write_text`, `script recompile`
  - No Pipeline replacement: script text-edit tools, file search, "the Profiler summary tools" and AI Assistant generators. Use the agent's own file tools, then `script recompile`.

  [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md). (The Pipeline 1.0 index nonetheless lists `diagnostics profiler_*` commands, so the "no Profiler replacement" line refers to the legacy tools' exact shape — [Pipeline 1.0 index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html).)
- **Claude Code plugin:** `unity setup claude` installs Unity's Claude Code plugin and the skills into `~/.claude/skills`. "The plugin itself is thin: a bootstrap skill and a session hook that keeps the skills current." [OPENED] — [integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md). The plugin's `hooks/hooks.json` adds a `SessionStart` context line telling the agent to "always load the using-unity skill first". [OPENED] — [hooks.json](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/hooks/hooks.json)
- **Worktrees:** use "One Editor per worktree". Pin every Editor call with `--project-path` or `UNITY_PROJECT_PATH`, and never drive an Editor open on a sibling checkout. [OPENED] — [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)

**Relay-limit comparison (this project's CLAUDE.md lists each relay limit)**

| Relay limit (from CLAUDE.md) | Under CLI + Pipeline 1.0 | Source |
|---|---|---|
| RunCommand must be an `IRunCommand` class; no `System.Reflection` | `script eval` takes plain C# (statements, `using`, `await`) or a file. `script run` runs any static entry point. `--internals` exposes internal APIs. No reflection ban is documented. Unity's own `create-xr` skill tells agents "Do NOT use reflection", but that is a style rule, not a runner block. | [OPENED] [scripts.html](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/scripts.html); [create-xr.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/create-xr/create-xr.md) |
| No asset delete/move | `asset delete` (needs confirm), `asset move`, `asset copy`, `asset rename` exist | [OPENED] [Pipeline index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html) |
| NOT-OK on any logged warning | eval fails only on `COMPILATION_ERROR` / `RUNTIME_EXCEPTION` / `TIMEOUT` / `INVALID_COMMAND_ARGS`. `recompile` warnings fail only with `--strict`. | [OPENED] [unity-pipeline](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md); [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md) |
| "Unity not detected" on domain reload | Documented and handled: async `script recompile` + `recompile_status`, `unity status --until-ready`, exit 12 means retry | same |
| Scene-view-only capture; `ScreenCapture.CaptureScreenshot` refused | `capture game_view` (screen or camera source), `scene_view`, `editor_window` | [OPENED] [capture.html](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/capture.html) |
| `delayCall += EnterPlaymode()` never fires; poll `isPlaying` | `editor.playmode start` + `job wait` on `Time.frameCount` | [OPENED] [playmode-verification-loop.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/playmode-verification-loop.md) |
| Modal dialog blocks the relay | **Still a limit.** `editor status` reports `blocked_by_dialog`. 1.3.0 can answer some dialogs; `DisplayDialog` is not always detected. | [OPENED] [unity-pipeline](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md) |
| Safe Mode: relay never comes up | **Still a limit**, but `unity status` now reports the Safe Mode compile errors | [OPENED] [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md) |
| `PlayerBuildInterface.CompilePlayerScripts` crashes the editor | Not addressed. `build run` / `unity build` exist; nothing found about this API. | — |

**This project's current state [REPO]**
- `Packages/manifest.json` has `com.unity.ai.assistant` 2.19.0-pre.2. 2.19 is above the 2.13 threshold, so the two can coexist while migrating.
- There is no `com.unity.pipeline` yet.
- Editor is `6000.6.0f1` (`ProjectSettings/ProjectVersion.txt`).
- `tools/mcp/` holds `umcp.js`, `compile.ps1`, `smoke.cs`, `enter_play_mode.cs`, `leave_play_mode.cs`. These are relay-specific (`IRunCommand`).

### Inferences
- **Mapping for `tools/mcp/`:**

  | Today | Under the CLI |
  |---|---|
  | `umcp.js call Unity_RunCommand` | `unity command script eval --file` |
  | `smoke.cs` (`IRunCommand.Execute`) | Rewrite as `public static class Smoke { public static object Run() {…} }` and call `unity command script run --file tools/mcp/smoke.cs --entry Smoke.Run`. `tools/mcp/` is already outside `Assets/`, which is what the builder pattern wants. |
  | `compile.ps1` | `unity recompile --project-path <repo> --format json` (exit 0/6/12) |
  | `enter_play_mode.cs` / `leave_play_mode.cs` | `unity command editor.playmode start|stop` + `job wait` on `Time.frameCount` |
  | `Unity_GetConsoleLogs` | `console status` + `console get --since <cursor>` |
  | `Unity_Camera_Capture({})` | `capture game_view --source camera --output-path …` |

- **Stereo capture:** `capture game_view` captures one composited game view. Nothing found says it captures both eyes, so it cannot verify Single Pass Instanced stereo. CLAUDE.md's rule that a Link or Editor session cannot verify stereo still stands.
- **Device control:** the Runtime server is desktop-only, so the CLI cannot drive the Quest APK itself. Device-side automation stays with Meta's tools (hzdb/metavr, covered in the earlier note) or with a UTF Player run (§3).
- **6000.6 support:** the Pipeline docs explicitly describe 6000.6-specific behaviour (`UNITY_INCLUDE_INSTRUMENTATION` "From Unity 6000.6"; Multiplayer Roles "6000.6+"). The only known-broken range is 6000.5.0 to 6000.5.2. Together these strongly imply 6000.6 is supported. Unity's stated floor is "6.0 LTS or later".
- **MCP or shell?** Claude Code can run shell commands, so Unity's own guidance points to `unity command` over `unity mcp` for this project. Keep `unity mcp --tool-groups --exclude-annotations destructive` only if a no-shell client needs it.

### Gaps
- No Unity statement found that names 6000.6 as tested or certified for Pipeline 1.0. Support is inferred (see above).
- Not verified whether the `script eval` sandbox technically blocks `System.Reflection`. The docs neither state a block nor show a reflection example; only the `--internals` option is documented.
- Behaviour of `PlayerBuildInterface.CompilePlayerScripts` under the CLI is unknown.
- Whether `unity command capture game_view` works while OpenXR is active in Play mode (XR display versus game view) was not found.

---

## 2. unity-agent-plugin: actual skill list, the 29/31/33/35 discrepancy, relevance to BiRP/XR, licence

### Takeaway
The repo index lists **35 skills** today (plugin `0.1.10-beta`, commit `fa46de8`, 3 Dec 2026), all reached through one entry skill, `using-unity`. The 29/31/33/35 counts are snapshots of a list that keeps changing: skills get added, merged and renamed. A **`create-xr` skill now exists** (added 13 Nov 2026), so earlier "no XR skill" reports are out of date, but its Quest-graphics step requires URP. There is no dedicated testing, profiling or C#-conventions skill. The plugin is licensed under the **Unity Companion License**, not MIT.

### Cited Findings
- README: "The plugin installs one skill, `using-unity`, which lists them all; the agent reads only the skill your request needs." [OPENED] — [README.md (raw)](https://raw.githubusercontent.com/Unity-Technologies/unity-agent-plugin/main/README.md)
- `using-unity/SKILL.md` header reads "Index (35 skills, A to Z)". The full list:
  - `build-gtk`, `build-live-game`, `build-multiplayer-game`
  - `configure-2d-pixel-perfect`, `craft-game-floors`, `create-2d-physics`, `create-tile-palette-or-rule-tiles`, `create-ui`, `create-xr`
  - `fix-3d-physics-collisions`, `generate-editor-search-query`
  - `implement-in-app-purchases`, `import-and-optimize-cad-models`, `initialize-ai-navigation`, `instrument-game-telemetry`
  - `levelplay-unity-integration`, `localize-unity-project`, `manage-sprite-atlas`, `migrate-birp-to-urp`, `new-unity-project`
  - `optimize-audio`, `optimize-text-mesh-pro`, `optimize-web`, `project-auditor-fixes`, `route-audio-to-mixer-groups`
  - `setup-vivox-voice-chat`, `shader-graph-create-custom-node`, `sprite-editor`, `sprite-segment-3x3grid`, `transform-cli`
  - `unity-cli`, `unity-package-management`, `unity-pipeline`, `urp-postprocessing`, `validate-urp-render-graph-renderer-feature`

  [OPENED] — [using-unity/SKILL.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/SKILL.md)
- Commit history (git log of the clone):
  - "publish 35 skills" — 16 Nov 2026
  - "publish 33 skills" — 19 Nov 2026
  - "publish 1 skill (create-xr)" — 13 Nov 2026
  - "publish 9 skills (build-live-game, create-ui, create-xr, +6)" — 3 Dec 2026
  - The plugin was bumped to "0.1.9-beta" on 4 Nov 2026.

  `plugin.json` now says `"version": "0.1.10-beta"`. [OPENED] — [repo commits](https://github.com/Unity-Technologies/unity-agent-plugin/commits/main); [plugin.json](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/plugin.json)
- Skills were retired and renamed in CLI 1.3.0:
  - `ui`, `ui-imgui`, `ui-ugui`, `ui-uitk` → `create-ui`
  - `2d-pixel-perfect` → `configure-2d-pixel-perfect`
  - `asset-transformer-toolkit` → `import-and-optimize-cad-models`
  - `audio-setup-mixers` → `route-audio-to-mixer-groups`

  This explains count changes over time. [OPENED] — [unity-cli CHANGELOG 1.3.0](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md)
- Earlier counts in the press: 29 at the Claude Code launch (Sept 2026) and 31 for Codex. A Mixed News article said neither included an XR skill. [SNIPPET, from earlier research note] — [Unity blog](https://unity.com/blog/unity-plugin-for-claude-code); [Mixed News](https://mixed-news.com/en/unity-official-codex-claude-code-plugins-engine-skills/)
- **Licence:** `LICENSE.md` reads "Unity Agent Plugin © 2026 Unity Technologies. Licensed under the Unity Companion License for Unity-dependent projects". `plugin.json` says `"license": "LicenseRef-Unity-Companion-License"`. [OPENED] — [LICENSE.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/LICENSE.md)
- **create-xr:**
  - Frontmatter: `required_editor_version: ">=6000.1"`.
  - Goal: "the project builds for the target device(s) with XR enabled… with working controllers (or hands)".
  - Procedures: setup (packages incl. XRI, build profile, OpenXR); Quest graphics (Single Pass Instanced, foveation, a Quest URP asset); rig.
  - The graphics script stops on `no active UniversalRenderPipelineAsset`: "Stop this procedure — tell the user URP is required, and continue to the rig".
  - Rules: "Do NOT edit `Packages/manifest.json`, `.unity`, `.prefab`, `.asset`, or `.meta` files directly", "Do NOT write C# files into the project — C# runs only through `eval`", "Do NOT use reflection or non-public APIs".
  - It ships Pipeline dependency shims for versions 0.9, 0.10 and 1.0, and per-version scripts for `com.unity.xr.hands/1.9`, `com.unity.xr.openxr/1.19` and `unity-cli/1.0.0`.

  [OPENED] — [create-xr.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/create-xr/create-xr.md); [meta-graphics-setup.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/create-xr/references/meta-graphics-setup.md); [scripts/dependency tree](https://github.com/Unity-Technologies/unity-agent-plugin/tree/main/skills/using-unity/references/create-xr/scripts/dependency)
- **project-auditor-fixes:** "Runs a Project Auditor scan… and fixes the reported issues in small, reviewable batches", using `unity command` and `script eval`. It is not tied to any render pipeline. [OPENED] — [project-auditor-fixes.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/project-auditor-fixes/project-auditor-fixes.md)
- **create-ui** carries a `uitk-testing.md` reference using the UI Test Framework package (`com.unity.ui.test-framework`), which runs UI Toolkit UI in Test Runner tests. That applies to UI Toolkit, not uGUI. [OPENED] — [uitk-testing.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/create-ui/references/uitk-testing.md)

### Inferences
- **Useful for this BiRP/XR project:**
  - `unity-cli`, `unity-pipeline` and `unity-package-management`: core tooling.
  - `project-auditor-fixes`: static audit, works with any pipeline.
  - `fix-3d-physics-collisions`: relevant to the force-pull and collider work.
  - `generate-editor-search-query`.
  - `optimize-audio` and `route-audio-to-mixer-groups`: AudioService and VO.
  - `optimize-text-mesh-pro`: worldspace labels.
  - `create-ui`: its uGUI path.
  - `create-xr`: only its setup and diagnosis knowledge. Its graphics step needs URP. Its rig procedure would add an XRI rig, but this project already has a custom rig (`XRInputRig`, `GEPointer`), so do not run the rig step blindly.
  - `migrate-birp-to-urp` exists if a URP move is ever chosen.
- **Not useful:** the URP-only skills (`urp-postprocessing`, `validate-urp-render-graph-renderer-feature`), plus the multiplayer, live-ops, IAP, LevelPlay, 2D and CAD skills.
- **Testing:** no plugin skill covers Unity Test Framework authoring. Test running is covered by `unity-cli` (`unity test`) and `unity-pipeline` (`test run`). This project needs its own testing skill or agent rules.
- **Licence:** the Unity Companion License permits use with Unity-dependent projects. Copying the skills' text into this repo would need checking against that licence; installing them through `unity setup claude` avoids vendoring.

### Gaps
- The full Unity Companion License terms were not re-read for redistribution of the skill text.
- No primary statement from Unity explains the count changes. The explanation is inferred from commit messages and the retire/rename changelog.

---

## 3. Unity Test Framework on 6000.6: assemblies, command line, results, `[UnityTest]`, MonoBehaviours and scenes, performance package

### Takeaway
On 6000.6 the Test Framework is a **built-in package, `com.unity.test-framework` 1.8.0**, and its guide now lives in the Unity Manual. Edit mode tests need an Editor-only asmdef referencing NUnit. Play mode tests need their own asmdef and **cannot reference `Assembly-CSharp`**. That matters because this project's `Assets/scripts/` has no asmdef, so its code is untestable until it is moved into one. Run tests with `-runTests -batchmode -testPlatform EditMode|PlayMode|<BuildTarget> -testResults x.xml` (NUnit3 XML), or with the CLI's `unity test`, which adds JUnit, sharding, affected-tests and clean exit codes. Performance testing resolves to built-in `com.unity.test-framework.performance` **6.6.0** in this project.

### Cited Findings
- **Version:** the 1.8 package page says "The user guide for Unity Test Framework in Unity 6.2+ is in the Unity Manual". The changelog's latest entry is `[1.8.0] - 2026-04-10`. 1.5.1 says "Move com.unity.test-framework to Unity source code - now it's an embedded package". [OPENED] — [UTF 1.8 index](https://docs.unity3d.com/Packages/com.unity.test-framework@1.8/manual/index.html); [UTF changelog](https://docs.unity3d.com/Packages/com.unity.test-framework@1.8/changelog/CHANGELOG.html)
- **1.8.0 changes relevant to CI:**
  - Play mode test players accept `-playmodeTestsStartDelaySeconds` and `-playmodeTestsExitHoldSeconds`, so a profiler can attach.
  - `-testSettingsFile`'s `scriptingBackend` is now honoured by EditMode runs.
  - Several retry/repeat and large-run performance fixes.

  [OPENED] — [UTF changelog](https://docs.unity3d.com/Packages/com.unity.test-framework@1.8/changelog/CHANGELOG.html)
- **Lockfile [REPO]:** `Packages/packages-lock.json` resolves `com.unity.test-framework` **1.8.0, source builtin**, `com.unity.test-framework.performance` **6.6.0, source builtin**, and `com.unity.ext.nunit` 2.1.0 builtin. `com.unity.collections` 6.6.0 depends on test-framework.performance. — `Packages/packages-lock.json`
- **Edit mode tests:** "only run in the Unity Editor and have access to Editor code and runtime application code… run in the EditorApplication.update callback loop. You can't run coroutines in Edit mode tests." The asmdef must reference `nunit.framework.dll` and have Editor as its only platform (`"includePlatforms": ["Editor"]`). You can enter and exit Play mode from an Edit mode test. [OPENED] — [Edit mode and Play mode tests (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/getting-started/edit-mode-vs-play-mode-tests)
- **Play mode tests:** they can run in a Player or in the Editor, and "run as coroutines if marked with the `[UnityTest]` attribute". Requirements:
  - "Tests must have their own assembly definition with a reference to `nunit.framework.dll`."
  - "Test scripts must be in a folder alongside the .asmdef file."
  - "The test assembly must reference any additional assemblies containing code you want to test."
  - "Your test assembly can't reference the predefined `Assembly-Csharp.dll` assembly. You must move code you want to test into a custom assembly."
  - Example asmdef fields: `"references":["NewAssembly"]`, `"optionalUnityReferences":["TestAssemblies"]`, `"includePlatforms":[]`.

  [OPENED] — [same page](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/getting-started/edit-mode-vs-play-mode-tests)
- **Recommendation:** "Use the NUnit `[Test]` attribute instead of the `[UnityTest]` unless" you need Editor yield instructions in Edit mode, or need to skip frames or wait in Play mode. [OPENED] — [same page](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/getting-started/edit-mode-vs-play-mode-tests)
- **Creating a test assembly:** use Window > General > Test Runner > "Create a new Test Assembly Folder", or Assets > Create > Testing > Test Assembly Folder. The generated asmdef references `nunit.framework.dll`, `UnityEngine.TestRunner` and `UnityEditor.TestRunner`: "This combination of references is what identifies an assembly as a test assembly. The `UnityEditor.TestRunner` reference is only available for Edit mode tests." Selecting Any Platform lets Play mode tests run on standalone Players. [OPENED] — [Create a test assembly (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/getting-started/workflow-create-test-assembly)
- **Command-line arguments:**
  - `-runTests`, `-testPlatform` (EditMode, PlayMode, "Any value from the BuildTarget" enum), `-testResults` (NUnit XML; default is the project root).
  - `-testFilter` (semicolon list or regex; `!` negation), `-testCategory`, `-assemblyNames`.
  - `-repeat`, `-retry`, `-randomOrderSeed`, `-orderedTestListFile`.
  - `-runSynchronously` (Edit mode only; filters out `[UnityTest]`).
  - `-playerHeartbeatTimeout` (default 10 min), `-testSettingsFile`.
  - "The Editor's regular `-quit` command-line argument is not supported while tests are running."
  - `TestSettings.json` keys include `scriptingBackend`, `architecture` (ARM64 = 2), `playerGraphicsAPI`, `androidBuildAppBundle`, and `featureFlags`.

  [OPENED] — [Command-line reference (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/reference-command-line)
- **Example invocation:** `Unity.exe -runTests -batchmode -projectPath PATH -testResults C:\temp\results.xml -testPlatform PS4`. [OPENED] — [Run tests from the command line (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/running-tests/run-tests-from-command-line)
- **Player runs:** a Play mode run on a target platform builds a Player and reports results back to the Editor. "both must be on the same network. If Unity can't instantiate the connection… Running tests on platforms with arguments, in this state, does not provide XML test results." [OPENED] — [Run Play mode tests in a Player (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/running-tests/workflow-run-playmode-test-standalone)
- **Async tests:** `[Test] public async Task …` is supported. "any failing log messages will first be evaluated after the async test has completed." [OPENED] — [Asynchronous tests (6000.6)](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/writing-tests/reference-async-tests)
- **CLI `unity test`:**
  - Wraps `-runTests -testPlatform <mode> -testResults <path> -testFilter <pattern>` and "runs the tests directly via the editor command line — no pipeline package or server is involved".
  - Options: `--mode EditMode|PlayMode`, `--output`, `--report-format nunit|junit|nunit,junit`, `--filter`, `--coverage` (needs `com.unity.testtools.codecoverage`), `--shard N/M`, `--affected --since <ref>`, `--rerun-failed`, `--timeout`, `--format github`.
  - Exit codes: 0 pass, **8** tests failed, **6** no verdict (compile error, licence, crash), **14** timeout.
  - It refuses a project already open in an Editor (exit 6). In that case use the Pipeline's `test run` in the open Editor.

  [OPENED] — [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md)
- **Cheapest-test rule from Unity's skill:** "EditMode before PlayMode… Run the full suite on the final code before you hand the work back… Never re-run a suite on code that has not changed." [OPENED] — [same](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md)
- **Performance Testing package:** "extends Unity Test Framework with performance testing capabilities… measurements/samples of Unity profiler markers, and other custom metrics, in the Unity Editor and built players". Add a reference to `Unity.PerformanceTesting` in the asmdef; tests use `[Test, Performance]`. Notes:
  - "When tests are run with Unity Test Framework, a development player is always built."
  - Tips: one Quality level, VSync off, HW reporting off.
  - "When loading scenes in IPrebuildSetup you have to use LoadSceneMode.Additive."
  - The page's install step says version 3.0.3. The 3.2 changelog's latest entry is `[3.2.1] - 2026-03-12`, which switched to the ProfilerRecorder API.

  [OPENED] — [Performance Testing 3.2 manual](https://docs.unity3d.com/Packages/com.unity.test-framework.performance@3.2/manual/index.html); [changelog](https://docs.unity3d.com/Packages/com.unity.test-framework.performance@3.2/changelog/CHANGELOG.html). The project lockfile instead resolves a builtin 6.6.0 [REPO], so the package docs' version table (up to 2023.2) is stale.
- **Code Coverage package:** generates an HTML report of the lines PlayMode and EditMode tests executed. [OPENED] — [Code Coverage 1.3 manual](https://docs.unity3d.com/Packages/com.unity.testtools.codecoverage@1.3/manual/index.html)
- **Project asmdefs [REPO]:**
  - Existing asmdefs: `Assets/Cosmic/Cosmic.Runtime.asmdef` (`defineConstraints: ["COSMIC_REWORK"]`, `autoReferenced: false`, references XRI, XR Hands, Input System, TMP, XR CoreUtils, OpenXR, ARFoundation, UGUI, Cosmic.Companion), `Assets/Cosmic/Editor/Cosmic.Editor.asmdef`, `Assets/Being/Cosmic.Companion.asmdef`, `Assets/Being/Editor/Cosmic.Companion.Editor.asmdef`.
  - `Assets/scripts/**` (GEInteractable, GEPointer, ForceSolver, PlanetInfoCard and others) has no asmdef, so it compiles into `Assembly-CSharp`.

### Inferences
- **Move code into an assembly first.** To test the legacy input routing and force-pull (`Assets/scripts/XR`, `solver_scripts`), the code must move into an asmdef (for example `GalaxyExplorer.Runtime`). Otherwise tests can only reach it indirectly through scenes. That is a code-structure ticket for the [CC] track, and it can ripple through every script that references those types.
- **Test asmdefs that reference `Cosmic.Runtime`** must carry the same `COSMIC_REWORK` define constraint, or be built where that define is set. Otherwise the referenced assembly is excluded and the test assembly fails to compile.
- **Edit mode test asmdef skeleton** (derived from the docs above; untested):
  ```json
  {
    "name": "Cosmic.Tests.EditMode",
    "references": ["Cosmic.Runtime", "UnityEngine.TestRunner", "UnityEditor.TestRunner",
                   "Unity.InputSystem", "Unity.InputSystem.TestFramework"],
    "includePlatforms": ["Editor"],
    "precompiledReferences": ["nunit.framework.dll"],
    "overrideReferences": true,
    "defineConstraints": ["UNITY_INCLUDE_TESTS", "COSMIC_REWORK"],
    "autoReferenced": false
  }
  ```
  A Play mode test asmdef is the same shape with `"includePlatforms": []`, without `UnityEditor.TestRunner`, and with tests in the same folder. `UNITY_INCLUDE_TESTS` is the define the Test Runner's generated asmdefs use, so test code stays out of normal player builds. I did not find a 6000.6 manual sentence stating that; it comes from the generated template and is **unverified on 6000.6**. Check it against a Test-Runner-generated asmdef.
- **MonoBehaviour and scene test pattern** (standard UTF usage, assembled from the documented pieces):
  ```csharp
  public class DockTests {
    [UnityTest] public IEnumerator Dock_SelectsTile_SwitchesExperience() {
      yield return SceneManager.LoadSceneAsync("Assets/Cosmic/Scenes/X.unity", LoadSceneMode.Additive); // scene must be in Build Profile, or load via EditorSceneManager.LoadSceneInPlayMode in editor
      var dock = Object.FindFirstObjectByType<Dock>();
      Assert.That(dock, Is.Not.Null);
      yield return null; // one frame
    }
  }
  ```
  For pure logic (orbit maths, `ExperienceDirector` state machine guards such as `IntroRunning`), use plain `[Test]` Edit mode tests, which are fastest. A test that catches the CLAUDE.md "ExperienceDirector refuses every Switch" trap is a good first candidate.
- **Commands for this project:** use `unity test <repo> --mode EditMode --report-format nunit,junit --output <outside-repo>/editmode.xml` in CI and locally, with the Editor closed. Use `unity command test run --mode editor --async-tests true` against the open Editor from the agent session.

### Gaps
- The 6000.6 manual pages for the `UNITY_INCLUDE_TESTS` define and for loading scenes in tests (`EditorSceneManager.LoadSceneInPlayMode`) were not opened. Treat those parts of the skeleton as unverified.
- Whether the builtin `com.unity.test-framework.performance` 6.6.0 has a different API from 3.2.x was not checked; no 6.6 docs page was found.
- Running PlayMode tests on the Quest as an Android Player (`-testPlatform Android`) with OpenXR active is not documented for XR. The network-connection caveat above applies.

---

## 4. Input System and XR testing: `InputTestFixture`, simulating mouse/keyboard and XR devices, the XRI 3.x simulator, testing interactables without a headset

### Takeaway
Input System 1.20 has a documented headless test harness: `InputTestFixture` in `Unity.InputSystem.TestFramework`, enabled by adding `"testables": ["com.unity.inputsystem"]` to the manifest. It gives each test an isolated input system with `AddDevice<T>()`, `Press`/`Release`/`Set`/`Trigger`, and `QueueEvent`. XRI 3.6's **XR Interaction Simulator** is an interactive, keyboard-driven Play-mode tool (a sample prefab), not a test API. The XRI devices it uses, `XRSimulatedHMD` and `XRSimulatedController`, are ordinary Input System devices, so tests can add and drive them under `InputTestFixture`.

### Cited Findings
- **Setup:** "In the Packages/manifest.json file… com.unity.inputsystem must be listed in testables" (`"testables": ["com.unity.inputsystem"]`). The asmdef references `nunit.framework.dll`, `UnityEngine.TestRunner`, `UnityEditor.TestRunner`, `Unity.InputSystem` and `Unity.InputSystem.TestFramework`. [OPENED] — [Input System 1.20: Set up test assemblies](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/set-up-test-assemblies.html)
- **What the fixture does:** "Use InputTestFixture to create an isolated version of the Input System for tests… a blank, default-initialized version… doesn't have any pre-existing Input Devices." Notes:
  - "InputTestFixture will not have custom registrations performed from Unity startup code such as [InitializeOnLoad] or [RuntimeInitializeOnLoadMethod]. Layouts needed during tests have to be manually registered."
  - Override `Setup()` and `TearDown()` rather than adding NUnit `[SetUp]`/`[TearDown]`, which "will cause the methods in InputTestFixture to not be called".
  - Alternatively, own an instance and call `input.Setup()` / `input.TearDown()`.
  - State is automatically restored after each test.

  [OPENED] — [Set up test fixtures](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/set-up-test-fixtures.html)
- **Writing tests:** use `InputSystem.AddDevice<Gamepad|Keyboard|Mouse>()`. "the easiest way is to use the Press(button), Release(button), PressAndRelease(button), Set(control,value), and Trigger(action) helper methods". Other tools:
  - `runtime.currentTime` and `runtime.advanceTimeEachDynamicUpdate` control time.
  - `InputActionTrace` records action events.
  - Raw events: `StateEvent.From(device, out eventPtr)`, `WriteValueIntoEvent`, `InputSystem.QueueEvent`, `InputSystem.Update()`.
  - Custom layouts via `InputSystem.RegisterLayout(json)`.

  [OPENED] — [Write tests](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/write-tests.html)
- **XRI simulator (overview):** "a runtime utility that is included as part of the Samples add-on… lets you simulate user interaction and inputs from plain key presses… to drive the XR headset, controller devices or hands in the scene."
  - It "doesn't directly manipulate the camera or controllers… but instead drives them indirectly through simulated input".
  - It needs an XR Origin and the simulator prefab. The prefab can be auto-instantiated through Project Settings > XR Plug-in Management > XR Interaction Toolkit > "Use XR Interaction Simulator in scenes".
  - "primarily designed as an Editor-only testing tool".
  - Keys: Tab cycles FPS/device mode; `[`, `]` select controllers; pressing twice toggles hand mode.

  [OPENED] — [XRI 3.6: XR Interaction Simulator overview](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/manual/xr-interaction-simulator-overview.html)
- **XRI simulator (component):** "handles mouse and keyboard input from the user and uses it to drive simulated XR controllers and an XR head mounted display". The XR Origin "must read the position and rotation of the HMD and controllers by using Input System actions (such as… TrackedPoseDriver)… XR input subsystem device methods… will not work". It has a Device Lifecycle Manager and a Hand Playback Manager. [OPENED] — [XRI 3.6: XR Interaction Simulator component](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/manual/xr-interaction-simulator.html)
- **Simulated device classes:**
  - `XRSimulatedController`: "An input device representing a simulated XR handed controller". Inheritance InputDevice → TrackedDevice → XRController.
  - `XRSimulatedHMD`: "An input device representing a simulated XR head mounted display". Inheritance … → XRHMD.
  - Both live in `UnityEngine.XR.Interaction.Toolkit.Inputs.Simulation`.

  [OPENED] — [XRSimulatedController API](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/api/UnityEngine.XR.Interaction.Toolkit.Inputs.Simulation.XRSimulatedController.html); [XRSimulatedHMD API](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/api/UnityEngine.XR.Interaction.Toolkit.Inputs.Simulation.XRSimulatedHMD.html)
- **Through the CLI:** the Pipeline has `runtime simulate_key` and `runtime simulate_pointer` (Input System), but they are Runtime-server (desktop dev Player) commands. [OPENED] — [Pipeline index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html); [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)
- **This project [REPO]:**
  - `Packages/manifest.json` has no `testables`.
  - XRI 3.6.0 samples imported: `Starter Assets` and `Hands Interaction Demo`. There is no `XR Interaction Simulator` sample folder.
  - XR Hands 1.9.0 `HandVisualizer` sample.
  - The code uses XRI in `Assets/scripts/XR/{GEInteractable,GEPointer,XRInputRig,PokeSupport}.cs` and `Assets/Cosmic/UI/Dock.cs`.
  - CLAUDE.md documents synthetic mouse and keyboard through `InputSystem.QueueStateEvent(Mouse.current, new MouseState{…})`.

### Inferences
- **Desktop-mode tests (Play mode, `InputTestFixture` subclass)** are the strongest first layer:
  - Add `Mouse`/`Keyboard`, `Set(mouse.position, …)`, `Press(mouse.leftButton)`.
  - Then yield a frame and assert that `DesktopMouseInput` and `GEPointer` routed a click to a `GEInteractable` (dock tile, card).
  - This turns the current manual relay synthetic-input checks into repeatable tests, and covers the "every hand interaction gets a mouse/keyboard equivalent" rule.
- **XR controller and HMD tests** (unverified pattern):
  - In an `InputTestFixture` test, `var hmd = InputSystem.AddDevice<XRSimulatedHMD>(); var right = InputSystem.AddDevice<XRSimulatedController>();` (the right-hand usage must be set, for example `InputSystem.SetDeviceUsage(right, CommonUsages.RightHand)`).
  - Then `Set(right.devicePosition, …)` and `Set(right.deviceRotation, …)`, and press trigger or grip controls, so that the rig's `TrackedPoseDriver` and XRI input readers see them.
  - This is consistent with the docs (they are InputDevices, and the simulator drives the rig only through Input System actions), but no official sample of it was found.
- **Hands:** XR Hands pinch and poke come through `XRHandSubsystem`, not Input System devices. Headless hand tests probably need either the simulator's Hand Playback Manager or a test-side fake. No documented API for injecting hand joints in tests was found.
- **Interactive manual checks:** import the XR Interaction Simulator sample for in-Editor checks without a headset. Keep it out of builds; the docs say remove the prefab before device builds, or keep "Instantiate In Editor Only" on.

### Gaps
- No official Unity sample or doc of automated tests driving XRI interactables (select/hover/poke) through `XRSimulatedController` under `InputTestFixture`.
- No documented XR Hands 1.9 test-injection API was found. The XR Hands docs were not opened in this pass.
- Whether OpenXR, with no runtime present in batchmode or CI, interferes with Play mode tests that load the XR rig scene is unknown. A plan should include a test that disables XR loaders or runs without XR initialisation.

---

## 5. Graphics regression tests and Single Pass Instanced stereo

### Takeaway
Unity's **Graphics Test Framework** (`com.unity.testframework.graphics`, still **experimental**, latest 8.9.1-exp.1, Oct 2024) provides `ImageAssert.AreEqual` and scene-driven reference-image tests. It supports Android through async reference loading, and its test filters know about XR SDKs and stereo modes. Nothing found shows a way to exercise Single Pass Instanced stereo in Editor tests without a headset, so stereo correctness stays an on-device check.

### Cited Findings
- "Use the Graphics Test Framework package to create automated tests for rendering outputs - tests that render an image and compare it to a 'known good' reference image. The package uses features from the Unity Test Framework and NUnit." [OPENED] — [Graphics Test Framework 8.9 manual](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/manual/index.html)
- **Setup:** add the Engine and Editor `TestTools.Graphics` asmdefs to the test asmdef. `ImageAssert.AreEqual()` compares two images, has a camera overload that captures the camera output, and takes an optional sensitivity setting (per-pixel threshold plus allowed bad-pixel fraction) because "it's common for there to be small differences between images due to changes in hardware, driver version". [OPENED] — [same](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/manual/index.html)
- **Scene-based tests:** `[UnityTest][UseGraphicsTestCases] IEnumerator DoTest(GraphicsTestCase testCase)` with an `IPrebuildSetup` calling `UnityEditor.TestTools.Graphics.SetupGraphicsTestCases.Setup()`. Each scene in the build list becomes a test case. `[CodeBasedGraphicsTest("Assets/ReferenceImages", "Assets/ActualImages")]` covers code-based tests. [OPENED] — [same](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/manual/index.html)
- **Reference images:**
  - Stored as `ReferenceImages/ColorSpace/Platform/GraphicsAPI`; `ReferenceImagesBase` holds images shared across platforms.
  - First run: generate actual images, then promote them. TestResults.xml embeds the rendered images.
  - On Android and WebGL, reference bundles must be loaded asynchronously in `[UnitySetUp]` (`#if UNITY_WEBGL || UNITY_ANDROID`).
  - Test Filter ScriptableObjects can target "any vr configuration… leave the XR SDK field blank but check all stereo rendering modes".

  [OPENED] — [same](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/manual/index.html)
- **Changelog:** latest is `[8.9.1-exp.1] - 2024-10-10`; every listed version carries an `-exp` suffix. [OPENED] — [GTF changelog](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/changelog/CHANGELOG.html)
- **Pipeline capture is not a stereo check:** `capture game_view` captures the game view render target or a single camera. [OPENED] — [Pipeline capture](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/capture.html)
- **Stereo modes (CLAUDE.md [REPO], citing the OpenXR package source):** Android ships Single Pass Instanced; Windows/Link uses Multi Pass. Shaders without stereo macros break one eye on device, and this is invisible on Link.

### Inferences
- **Usable with care.** GTF is the right tool for catching BiRP shader and material regressions in the Editor or on desktop (planet shaders, orbit lines, labels). It is experimental with no release since Oct 2024, so pin its version and expect API drift.
- **Device stereo coverage.** Run GTF scene tests as an Android Player test run (`-testPlatform Android`) on the Quest, with XR enabled. That could exercise Single Pass Instanced rendering for real, but whether GTF captures both eye slices or only the mirror view is undocumented.
- **Cheap static check.** A low-cost alternative for the stereo-macro class of bug is a text check in CI or an Edit mode test: scan every custom `.shader` for `UNITY_VERTEX_OUTPUT_STEREO` / `UNITY_SETUP_INSTANCE_ID` / `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO`, and for geometry shaders and `#pragma target` above 4.5. This catches the CLAUDE.md failure without a device.

### Gaps
- No Unity documentation found on running Single Pass Instanced stereo in Editor batchmode without an XR runtime. The status of the old Mock HMD package (`com.unity.xr.mock-hmd`) could not be confirmed; its docs URL only redirected.
- GTF behaviour on 6000.6 is not documented: its docs predate Unity 6.6.

---

## 6. GameCI: versions, a Unity 6 Android workflow on GitHub Actions, licensing, images, caching, cost, self-hosted runners, minimal YAML

### Takeaway
Current tags (from `git ls-remote`):
- **`game-ci/unity-builder` v6.0.0** and **`game-ci/unity-test-runner` v4.4.0**, both tagged 29 Aug 2026. Both are now "thin wrappers" invoking `game-ci/cli`.
- The docs examples still mostly show `@v4`, but document v6 differences: cache paths, and a `dockerShm` default of 1025m because **Unity 6.6+ requests 1 GiB of shared memory**.

Licensing:
- Personal: `UNITY_LICENSE` (.ulf contents) + `UNITY_EMAIL` + `UNITY_PASSWORD`.
- Pro: `UNITY_SERIAL` + email + password.
- A floating server: `unityLicensingServer`.

Unity's own alternative is `unity ci init --target Android`, which generates a CLI-native GitHub Actions workflow. Its `--container` mode requires Unity 6000.7 and StandaloneLinux64, so it does not fit this project.

### Cited Findings
- **Tags and dates:**
  - `game-ci/unity-builder` tags include `v5`, `v5.0.0`, `v5.0.1`, `v6`, `v6.0.0`.
  - `game-ci/unity-test-runner` tags top out at `v4.4.0`.
  - Both tag commits are dated 2026-08-29 with message "Thin wrapper: invoke game-ci/cli as a subprocess".
  - Both `action.yml` files have `unityVersion: default 'auto'` and `cliVersion: default 'latest'`. test-runner inputs include `testMode`, `coverageEnabled`, `artifactsPath`, `githubToken`, `checkName`, `customParameters`, `unityLicensingServer` and `customImage`.

  [OPENED via git ls-remote / shallow clone] — [unity-builder repo](https://github.com/game-ci/unity-builder); [unity-test-runner repo](https://github.com/game-ci/unity-test-runner)
- **Quick start:**
  - `actions/checkout@v4` with `lfs: true`.
  - `actions/cache@v3` on `Library`, key `Library-${{ hashFiles('Assets/**','Packages/**','ProjectSettings/**') }}`.
  - `game-ci/unity-test-runner@v4` (env `UNITY_LICENSE`, `UNITY_EMAIL`, `UNITY_PASSWORD`; `githubToken`).
  - `game-ci/unity-builder@v4` (`targetPlatform`).
  - `actions/upload-artifact@v4`.

  [OPENED] — [GameCI: Getting started](https://game.ci/docs/github/getting-started/)
- **Activation:**
  - Personal: activate in Unity Hub (Preferences > Licenses > Add > Get a free personal license), find `Unity_lic.ulf` (Windows `C:\ProgramData\Unity\Unity_lic.ulf`), and store `UNITY_LICENSE`, `UNITY_EMAIL` and `UNITY_PASSWORD` as secrets. "Licenses are not tied to a specific Unity version or platform." Sign out of Hub afterwards so the local machine doesn't keep a Personal seat.
  - Pro: `UNITY_SERIAL`, `UNITY_EMAIL`, `UNITY_PASSWORD`, and return the local seat first.
  - License server: `unityLicensingServer: <url>`.

  [OPENED] — [GameCI: Activation](https://game.ci/docs/github/activation/)
- **Test runner:** "By default, the test runner will run both playmode and editmode tests." Pro uses `UNITY_SERIAL`. Private scoped registries use `UPM_REGISTRY_TOKEN` + `scopedRegistryUrl`. [OPENED] — [GameCI: Test runner](https://game.ci/docs/github/test-runner/)
- **Builder:**
  - Library caching "could speed up your build by more than 50%".
  - Incremental build cache (libIL2CPP and similar): v4/v5 path `${{ runner.temp }}/_github_home/.cache/unity3d/bee`; "From unity-builder@v6… use `~/.cache/unity3d/bee`".
  - "Mono vs IL2CPP is configured in Unity Player Settings… not through a unity-builder scriptingBackend input."
  - IL2CPP and platform-SDK targets "require a compatible host".

  [OPENED] — [GameCI: Builder](https://game.ci/docs/github/builder/)
- **Builder Android options:**
  - `androidExportType` (`androidPackage` apk default | `androidAppBundle` | `androidStudioProject`).
  - `androidKeystoreName`, `androidKeystoreBase64`, `androidKeystorePass`, `androidKeyaliasName`, `androidKeyaliasPass`. Custom Keystore must be enabled in Player settings; "The default build script overrides the other keystore settings".
  - `androidVersionCode`, `androidTargetSdkVersion`, `androidSymbolType`.
  - `buildMethod` for a custom static build method.
  - The matrix example runs `jlumbroso/free-disk-space` before Android builds on `ubuntu-latest`.

  [OPENED] — [GameCI: Builder](https://game.ci/docs/github/builder/)
- **Shared memory:** "Unity 6.6 and newer request 1 GiB of shared memory and fail with Insufficient shared memory available against Docker's much smaller default, so GameCI passes 1025m unless you specify otherwise." Docker builds don't inherit workflow env; use `GAME_CI_DOCKER_ENV`. Every option can also be set as `GAME_CI_<UPPER_SNAKE>`. [OPENED] — [GameCI: Builder](https://game.ci/docs/github/builder/)
- **Docs version selector:** the GameCI docs site labels "v4 (current)". The docker versions page renders client-side, so I could not read the 6000.x image list. [OPENED] — [GameCI: Docker versions](https://game.ci/docs/docker/versions/)
- **Unity's CLI-native CI:**
  - `unity ci init [--target Android] [--shards n] [--dry-run]` writes `.github/workflows/unity.yml`.
  - The workflow installs the CLI, restores the Editor download cache and `Library/`, installs the Editor from `ProjectVersion.txt` (with the Android module for `--target Android`), activates a licence, runs `unity doctor --ci`, runs tests with JUnit output, builds, uploads, and returns the seat "even when the job failed".
  - Secrets: `UNITY_SERVICE_ACCOUNT_ID`, `UNITY_SERVICE_ACCOUNT_SECRET`, `UNITY_LICENSE_SERIAL`. "service-account auth covers Unity *services*, not the editor licence, and `unity license activate --personal` is rejected outright for a service account". The generated step activates from a serial, with an offline `.ulf` alternative commented out.
  - `--container` uses Unity's `unity/editor-base` image on a self-hosted Linux x64 runner, floating licence server only, and exits 2 for "a project older than Unity 6000.7… or any target but StandaloneLinux64".

  [OPENED] — [diagnostics-maintenance.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/diagnostics-maintenance.md)
- **`unity doctor --ci`:** a preflight with exit 0 ok, 6 definitive failure (no licence, Editor missing, low disk), 7 service unreachable (retry). [OPENED] — [same](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/diagnostics-maintenance.md)
- **`unity build`:** `unity build <proj> --profile "<Build Profile>" --output …` or `--execute-method Ns.Class.Method`. "Non-desktop targets need `--profile` or `--execute-method`." Build Profiles are "the supported way to build partner or package-provided platforms, such as Meta Quest". The CLI judges success from the build log verdict, because "a real Editor exits `0` from a player build its own log reports as failed". [OPENED] — [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md)
- **This project [REPO, CLAUDE.md]:** the build entry point is menu *Cosmic Simulation → Quest 3 → Build APK*. `Quest3ProjectSetup.ConfigureProject()` "runs first on every build and writes player settings from its own constants", with output `Builds/Quest3/CosmicSimulationXR.apk`.

### Inferences
- **Minimal GameCI workflow for this repo** (derived from the documented inputs; untested). `Quest3Build.BuildApk` is a placeholder for the static method behind the existing menu item:
  ```yaml
  name: ci
  on: [push, pull_request]
  jobs:
    test:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
          with: { lfs: true }
        - uses: actions/cache@v4
          with:
            path: Library
            key: Library-test-${{ hashFiles('Assets/**', 'Packages/**', 'ProjectSettings/**') }}
            restore-keys: Library-test-
        - uses: game-ci/unity-test-runner@v4.4.0
          env:
            UNITY_LICENSE: ${{ secrets.UNITY_LICENSE }}   # Personal; Pro: UNITY_SERIAL instead
            UNITY_EMAIL: ${{ secrets.UNITY_EMAIL }}
            UNITY_PASSWORD: ${{ secrets.UNITY_PASSWORD }}
          with:
            testMode: editmode            # add a playmode job once XR-safe Play mode tests exist
            githubToken: ${{ secrets.GITHUB_TOKEN }}
            artifactsPath: test-results
        - uses: actions/upload-artifact@v4
          if: always()
          with: { name: test-results, path: test-results }
    android:
      needs: test
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
          with: { lfs: true }
        - uses: jlumbroso/free-disk-space@v1.3.1   # docs reference this action for Android
        - uses: actions/cache@v4
          with:
            path: Library
            key: Library-Android-${{ hashFiles('Assets/**', 'Packages/**', 'ProjectSettings/**') }}
            restore-keys: Library-Android-
        - uses: game-ci/unity-builder@v6.0.0
          env:
            UNITY_LICENSE: ${{ secrets.UNITY_LICENSE }}
            UNITY_EMAIL: ${{ secrets.UNITY_EMAIL }}
            UNITY_PASSWORD: ${{ secrets.UNITY_PASSWORD }}
          with:
            targetPlatform: Android
            buildMethod: Quest3Build.BuildApk   # placeholder: wrap the existing menu build in a static method
            androidExportType: androidPackage
        - uses: actions/upload-artifact@v4
          with: { name: quest-apk, path: build/Android }
  ```
  The `free-disk-space` version tag is my placeholder: the docs page shows the action, but the version text was obfuscated in the scraped page.
- **Points that matter here:**
  - The project uses `Quest3ProjectSetup.ConfigureProject()` to write player settings, so a custom `buildMethod` reusing that path is safer than GameCI's default build script, which would also override keystore settings.
  - **Any `COSMIC_REWORK` scripting define must be present in the project's saved Player settings**, or `Cosmic.Runtime` and its tests vanish in CI.
  - CLAUDE.md says Active Input Handling is "Input System only", so the old Android input-handling modal won't block unattended builds.
- **GameCI or `unity ci init`?** Both work on 6000.6.
  - GameCI runs inside its `unityci/editor` Docker images on hosted Ubuntu runners.
  - `unity ci init --target Android` installs the Editor on the host runner, wants a serial or `.ulf`, and adds `doctor --ci`, JUnit and sharding.
  - With a Personal licence, GameCI's `.ulf` path is the documented one. The CLI workflow documents serial activation, with `.ulf` only as a commented alternative.
- **Hosted versus self-hosted.** A Windows self-hosted runner on the owner's PC (which already has the Editor, Android module and the Quest attached) could also run device-side checks. GitHub-hosted Ubuntu can only run Editor tests and produce the APK.

### Gaps
- **Which `unityci/editor` image tags exist for 6000.6.0f1 with the Android module** could not be read (the versions page is client-rendered). The builder doc's "Unity 6.6 and newer" shared-memory note implies 6.6 images are in use.
- **Build time and cost:** no figures found for Unity 6 Android IL2CPP builds on GitHub-hosted runners (minutes, disk, money). GitHub Actions pricing was not researched.
- The pinned version of `jlumbroso/free-disk-space` used in GameCI's docs was not legible in the scraped page.
- Whether `game-ci/unity-test-runner` v4.4.0 handles 6.6's shared-memory requirement the way builder v6 does was not confirmed.

---

## 7. Static analysis: Roslyn analyzers in Unity, rule sets, Microsoft.Unity.Analyzers, banning `UnityEngine.Input`

### Takeaway
Unity 6000.6 runs Roslyn analyzers that you drop into `Assets/` as DLLs labelled **`RoslynAnalyzer`**. Each analyzer's scope follows asmdef boundaries. Severities are tuned with `Default.ruleset` or per-asmdef `.ruleset` files, and analyzers read `.additionalfile` files named `Name.[Analyzer].additionalfile`. Microsoft.Unity.Analyzers ships inside the Visual Studio and VS Code Unity tooling, which covers the IDE only; it is not in Unity's compile by default. To ban `UnityEngine.Input` in Unity's own compile, the practical route is the third-party **BannedApiAnalyzers.Unity** fork, which reads `BannedSymbols.BannedApiAnalyzers.Unity.additionalfile`.

### Cited Findings
- **Analyzers in Unity:** "Both analyzers and source generators are imported as managed plugins to your Unity project." Note: "Roslyn analyzers are only compatible with the IDEs that Unity supports." [OPENED] — [Unity 6000.6: Code analysis and source generation](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers)
- **Install steps:**
  1. Copy the analyzer `.dll`s (from the NuGet package's `analyzers/dotnet/cs`) into `Assets/`.
  2. In the Plugin Inspector, untick Any Platform and untick Editor and Standalone.
  3. Add the asset label `RoslynAnalyzer` (case-sensitive).

  "Unity recognizes the `RoslynAnalyzer` label… Unity recompiles scripts within the scope of the analyzer." Diagnostics appear in the Console, for example `warning EPC12`. [OPENED] — [Install and use an existing analyzer](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers/install-existing-analyzer)
- **Scope:**
  - An analyzer at the `Assets` root applies to the predefined assemblies (`Assembly-CSharp` and similar).
  - An analyzer in an asmdef folder applies to that assembly "and to any other assembly that references it".
  - `Default.ruleset` in `Assets/` applies to all assemblies.
  - `Assembly-CSharp.ruleset` and the other predefined names override it at the root.
  - A `.ruleset` placed next to an `.asmdef` overrides it for that assembly.
  - Rule syntax: `<Rule Id="ERP021" Action="Error" />`.

  [OPENED] — [Analyzer scope and rule set files](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers/analyzer-scope-and-diagnostics)
- **Additional files:** "files must be named according to the format `Filename.[Analyzer Name].additionalfile`… The `[Analyzer Name]` component is case-sensitive… The `Filename` component must not contain a period." [OPENED] — [Additional files for Roslyn analyzers](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers/additional-files)
- **Microsoft.Unity.Analyzers:** "adding Unity-specific diagnostics or by removing general C# diagnostics that do not apply to Unity projects". "For Visual Studio these analyzers ship in the box (Game development with Unity workload). For Visual Studio Code, please use our official Unity extension". It is also on NuGet. "Starting with Visual Studio Tools for Unity 4.3.2.0, we ship and automatically include this set of analyzers/suppressors in all projects generated by Unity (using `<Analyzer Include="..." />`)", meaning the generated `.csproj` used by the IDE. [OPENED] — [Microsoft.Unity.Analyzers README](https://raw.githubusercontent.com/microsoft/Microsoft.Unity.Analyzers/main/README.md)
- **BannedApiAnalyzers.Unity:**
  - Version 1.0.2, updated 6 Jul 2026, MIT, by Koji Hasegawa (nowsprinting).
  - "a Unity-focused fork of Microsoft.CodeAnalysis.BannedApiAnalyzers… uses Unity additional files instead of BannedSymbols.txt".
  - Install through NuGetForUnity or OpenUPM (`openupm add org.nuget.BannedApiAnalyzers.Unity`, then add `BannedApiAnalyzers.Unity_Unity` to the asmdef references).
  - Files are named `BannedSymbols.BannedApiAnalyzers.Unity.additionalfile` under `Assets/`, one entry per line as `{DocCommentId};[Description]`, for example `T:N.BannedType;Don't use BannedType`.
  - Rule RS0030 "Do not use banned APIs" is a Warning by default.

  [SNIPPET — NuGet page summarised by fetch tool] — [NuGet: BannedApiAnalyzers.Unity](https://www.nuget.org/packages/BannedApiAnalyzers.Unity)
- **csc.rsp:** a Unity bug report says `csc.rsp` `-additionalfile` files are not treated as dependencies and don't trigger recompiles. Unity points to the `.additionalfile` workflow as the supported route. [SNIPPET] — [Unity Issue Tracker](https://issuetracker.unity3d.com/issues/csc-dot-rsp-additionalfile-files-are-not-treated-as-dependencies-and-are-not-reloaded-when-the-file-contents-change)
- **Project Auditor:** the Pipeline's `diagnostics run_audit` / `audit_status` run a Project Auditor scan to CSV. [OPENED] — [Pipeline index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html)
- **This project [REPO, CLAUDE.md]:** "Active Input Handling is Input System only since CS-354… never write `UnityEngine.Input` (it throws)". `Object.GetInstanceID()` is obsolete in 6000.6; use `GetEntityId()`.

### Inferences
- **Banned-symbols file.** `Assets/BannedSymbols.BannedApiAnalyzers.Unity.additionalfile` containing `T:UnityEngine.Input;Input System only (CS-354) — use UnityEngine.InputSystem`, plus `M:UnityEngine.Object.GetInstanceID;Obsolete in 6000.6 — use GetEntityId()`. Promote RS0030 to Error in `Default.ruleset`. Any code that writes `UnityEngine.Input` then fails to compile in the Editor, in `unity recompile`, and in CI.
  - Because analyzer scope follows asmdefs, an OpenUPM install needs the reference added to each asmdef. Legacy `Assembly-CSharp` code is covered only by an analyzer DLL placed at the `Assets` root.
- **Simpler fallback.** If a third-party analyzer is unwanted, a CI `grep -rn "UnityEngine\.Input\b\|[^.]Input\.Get" Assets/scripts Assets/Cosmic`, or an Edit mode test that scans source text, gives the same guard with no dependency.
- **Microsoft.Unity.Analyzers** is already active in the IDE through VS/VSCode tooling. To enforce its rules in Unity's own compile and CI, its NuGet DLL would have to be added with the `RoslynAnalyzer` label. That is optional, and the ruleset needs tuning first.

### Gaps
- BannedApiAnalyzers.Unity was only seen through a NuGet summary. Its GitHub README and behaviour on Unity 6000.6 were not opened. It is a single-maintainer third-party package.
- Not verified whether Unity's `RoslynAnalyzer` pipeline passes `.ruleset` severities through to `unity recompile --strict` or CI the same way the Editor console shows them.
- `.editorconfig` / `.globalconfig` support in Unity's compile (as opposed to the IDE) was not confirmed in the 6000.6 manual pages opened.
