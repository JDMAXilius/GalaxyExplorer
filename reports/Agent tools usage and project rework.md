# Replace the relay, pin every tool, prune

Cosmic Simulation XR should do six things in this order. First, change the voice guide's model id before **OpenAI shuts down `gpt-realtime` on 2027-01-20**, which is 45 days from this report, and stop the API key from ever shipping in an APK. Second, replace the deprecated AI Assistant relay with the **Unity CLI 1.3.0 plus `com.unity.pipeline` 1.0**. Third, install Meta's **`metavr` 1.11.0** at a pinned version for the headset loop. Fourth, write a small set of the project's own skills, with hooks behind every rule that must never break. Fifth, give the code an assembly so tests can exist at all. Sixth, delete what the build never touches.

Most of the tooling questions are now settled by documents the researchers actually opened. The Unity CLI's own skill docs show it lifts most of the relay limits that CLAUDE.md works around: game-view capture, plain C# evaluation, asset delete and move, play-mode control, and warnings that no longer fail a call. Modal dialogs and Safe Mode still block it. Meta's docs show that `metavr` drives install, launch, logcat, headset screenshots and Perfetto traces without the Meta XR Core SDK. They also show that **passthrough caps Quest 3 at CPU level 3 and GPU level 2**, and that a USB cable inflates clocks during profiling unless the charging boost is turned off.

The inventory explains why "necessary only" is a real goal. **Only 1,193 of the 2,134 non-meta files under `Assets/` are reachable from the build.** The other **941 files (378.7 MB) are not**, and about 380 MB of those could go with zero effect on the player. Of 349 project C# files, **75 are editor-only and hold 37% of the non-sample code**. Another 41 are the gated rework, which never compiles. The legacy UI that the backlog plans to delete is still attached and shipping.

The professional-practice answer is conservative. Keep uGUI with TextMeshPro and a single `XRUIInputModule`. Add one composition root. Split the code into feature assemblies. Run the top-level app flow as an explicit state machine.

Evidence is uneven. The inventory was measured locally. The Unity CLI and Meta findings rest on opened primary pages. The OpenAI facts come from OpenAI's generated SDK source, because OpenAI's docs host did not resolve. Most architecture and UI-practice claims are search snippets, because Unity's and Meta's documentation hosts failed DNS for that one researcher, even though other researchers reached them.

## One deadline is 45 days out and two exposures are live

The roadmap has to start with items that have dates or open risk, not with the most interesting work. **`BeingSettings.model` defaults to `"gpt-realtime"`** ([BeingSettings.cs](../Assets/Being/BeingSettings.cs)). OpenAI's generated API types list that id as deprecated, with an **announced shutdown of 2027-01-20**. The current models are `gpt-realtime-2.1`, `gpt-realtime-2.1-mini`, `gpt-realtime-2` and `gpt-realtime-1.5` ([openai-node realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)).

The fix is small, because `Session.Configure()` already sends the GA session shape (`type:"realtime"`, `audio/pcm` format objects). Only the model id has to move. It still needs a device check before the cut-off.

The second exposure is older and worse. `BeingKeys` reads the OpenAI key from a serialized asset in every build. The build scripts can only warn about it and demand `-allow-dev-key` for a bench build ([Quest3Build.cs](../Assets/build_scripts/Editor/Quest3Build.cs); [BeingKeys.cs](../Assets/Being/BeingKeys.cs)). Until a token-minting backend exists, there is no way to ship the guide without shipping the key.

| Item | Evidence | Action | Track | By |
|---|---|---|---|---|
| `gpt-realtime` shutdown | Deprecated, shutdown 2027-01-20 ([realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)) | Default to `gpt-realtime-2.1-mini`, with `gpt-realtime-2.1` selectable. Pin the model in the server-minted session. | [CC] edit, then [TERM] device check | Mid-January 2027 at the latest |
| API key ships in the APK | `BeingKeys` serialized field ([BeingKeys.cs](../Assets/Being/BeingKeys.cs)) | Build the `POST /v1/realtime/client_secrets` mint endpoint ([client-secrets.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/client-secrets.ts)). The client then fetches a short-lived `ek_…` before it connects. | [CC] backend and client, owner decides hosting and billing | Before any public build |
| Deprecated editor bridge | Unity deprecated the AI Assistant's MCP server. `unity mcp` replaces it and "remains fully supported" ([Unity CLI docs](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)). The manifest pins `com.unity.ai.assistant` 2.19.0-pre.2 ([manifest.json](../Packages/manifest.json)). | Spike the CLI, port `tools/mcp/`, then remove the relay and the package | [TERM] spike, [CC] port | Next wave |
| Unpinned `npx -y metavr` | Meta's own `.mcp.json` launches the latest release every time ([agentic-tools .mcp.json](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/.mcp.json)). A malicious MCP server once turned bad only in its 16th version ([The Register](https://www.theregister.com/2025/09/29/postmark_mcp_server_code_hijacked/)). | Pin `metavr@1.11.0` before the first install | [TERM] | Before first install |
| Legacy UI still ships | Every legacy UI class is reachable through `core_systems_scene` ([inventory audit](../research_notes/Agent%20tools%20usage%20and%20project%20rework/project_inventory_and_necessity.md)) | Run the U2-P10 headset walkthrough, then CS-350 and CS-351 | Both | After the device pass |

There is also a planning horizon, not an emergency. **XRI 3.7.0 (16 Oct 2026) is the last XRI line for Unity 6000.x.** 7.0.0-pre.1 raised the minimum to Unity 7000.0, and all of its samples are now URP-only ([XRI changelog](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)). The project's 3.6.0 can move to 3.7 cheaply. Any move to XRI 7 is really a Unity 7 and URP migration, and should be planned as one.

## The Unity CLI removes six of the relay's eight limits

### Install once per machine, then once per project

The CLI reached 1.0.0 on 12 Nov 2026 and **1.3.0 on 3 Dec 2026**. Unity says commands, flags and output "stay compatible across 1.x releases", and that deprecations are announced before anything is removed ([unity-cli CHANGELOG](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/CHANGELOG.md); [Unity blog](https://unity.com/the-unity-cli-1.0-is-here)).

The CLI is free and separate from Unity AI. It drives an open Editor through a **loopback-only** HTTP server on ports 7800–7849. Every request carries a per-instance bearer token, and the descriptor file is `Library/Pipeline/.unity-pipeline-port` ([Pipeline connectivity](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/connectivity.html)). Unity's stated floor is "6.0 LTS or later", and the only known broken range is 6000.5.0 to 6000.5.2. No page names 6000.6 as certified, but the Pipeline docs describe behaviour that applies from 6000.6, so support is a strong inference rather than a stated fact ([integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)).

```powershell
irm https://unity.com/install.ps1 | iex           # Windows terminal machine (macOS/Linux: curl -fsSL https://unity.com/install.sh | bash)
unity --version                                     # expect 1.3.0 or later
unity self-update --check --format json
unity analytics opt-out                             # analytics are opt-out: "a user who never chose is opted in"
unity pipeline install --project-path <repo>        # adds com.unity.pipeline to Packages/manifest.json and the unity-pipeline skill (--no-skill to skip)
unity status --project-path <repo>                  # STATUS_PIPELINE_LOAD_PENDING until the open Editor refreshes
```

These commands come from the CLI skill and Unity's migration page ([unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md); [diagnostics-maintenance.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/diagnostics-maintenance.md)). The official migration order is: install the CLI, run `unity pipeline install`, run `unity mcp configure <client>`, run `unity mcp configure --list`, then run `unity skill install <agent>` ([Unity CLI docs](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)).

For Claude Code, `unity mcp configure` never edits `~/.claude.json` itself. It only prints the `claude mcp remove` command for each legacy relay entry it finds. The AI Assistant package fixed its conflict with the CLI in version 2.13, so the project's 2.19 can coexist with the CLI during the switch ([integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)).

### Use `unity command`, not `unity mcp`, because the agents have a shell

Unity's own guidance is direct: "When you can run shell commands, use `unity command` … not the Unity MCP server. The CLI reaches more than the server's tools. MCP is for clients that have no shell" ([unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)). A live round trip takes **about 200–600 ms**, with no recompile and no domain reload ([integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)).

Every call should pass `--project-path`, because without it the CLI scans every process on each call ([unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md)). Calls from inside a skill should also pass `--caller plugin --skill <name>`.

The `tools/mcp/` kit maps onto the CLI as follows. The mapping comes from the documented commands; none of it has been run on this project yet.

| Today (relay) | Unity CLI replacement |
|---|---|
| `umcp.js call Unity_RunCommand` with an `IRunCommand` class | `unity command script eval "<code>"` or `script eval --file X.cs` (supports `using`, top-level code and `await`; `--dry-run` only compiles) |
| `smoke.cs` | Rewrite as `public static class Smoke { public static object Run() {…} }`. Run it with `unity command script run --file tools/mcp/smoke.cs --entry Smoke.Run`, which builds in memory with no domain reload. Builder files should live outside `Assets/`, which `tools/mcp/` already is. |
| `compile.ps1` | `unity recompile --project-path <repo> --format json`. Exit 0 means compiled, 6 means errors, 12 means no Editor answered. `--strict` makes warnings fail. |
| `enter_play_mode.cs` / `leave_play_mode.cs` | `unity command editor.playmode start|stop`, then `unity command job wait -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10` |
| `Unity_GetConsoleLogs` | Take a cursor first, then `unity command console status` and `console get --level error` / `console get -- --since <cursor>`. **Never run `console clear`**, because it also deletes the user's own entries. |
| `Unity_Camera_Capture({})` (scene view only) | `unity command capture game_view --source camera --output-path Screenshots/x.png`. The camera source also works when the machine is locked, where a screen capture came back solid cyan. |

Sources for the table: [unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md); [playmode-verification-loop.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/playmode-verification-loop.md); [Pipeline capture](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/commands/capture.html).

The exit codes are stable, and agents should be told to obey them literally:

| Code | Meaning | What the agent does |
|---|---|---|
| 2 | Bad arguments | Fix the command line; never retry as-is |
| 6 | Command failed | Do not rewrite the command |
| 7 | Network | Retry |
| 8 | Tests failed | Read the results |
| 11 | Missing project or module | Fix the setup |
| 12 | No running Editor answered | Ask again once the sandbox allows loopback; this is not a compile failure |
| 14 | Timeout | Treat as no verdict |

Source: [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md).

Against the relay limits CLAUDE.md lists, six disappear:

- **`IRunCommand` and the reflection ban.** No reflection ban is documented, and `--internals` exposes internal APIs.
- **No asset delete or move.** `asset delete|move|copy|rename` now exist.
- **Any logged warning reports NOT-OK.** Calls fail only on compile errors, runtime exceptions, timeouts and bad arguments.
- **"Unity not detected" during a domain reload.** This is documented and handled: poll `script recompile_status` and tolerate connection errors meanwhile.
- **Scene-view-only capture.** `capture game_view` is available.
- **`delayCall` never fires.** `editor.playmode start` replaces it.

Two limits remain. A modal dialog still blocks the main thread, although 1.3.0 adds `editor.dialog list|answer|dismiss` and `EditorUtility.DisplayDialog` is not always detected. Safe Mode still prevents connection, although `unity status` now lists its compile errors ([unity-pipeline skill](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-pipeline/unity-pipeline.md); [unity-cli.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/unity-cli.md)).

Four things are not answered at all:

- Whether `PlayerBuildInterface.CompilePlayerScripts` still crashes the Editor.
- Whether `capture game_view` works while OpenXR owns the display in Play mode.
- Whether a single composited game view can ever show a broken second eye. It cannot by construction, so stereo stays a headset check.
- How to drive the Quest APK. The Pipeline's Runtime server targets desktop players only, so the device side stays with `metavr` ([Pipeline runtime setup](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/runtime-setup.html)).

If a no-shell client ever needs MCP, register `unity mcp --project-path <repo> --tool-groups --exclude-annotations destructive`. With `--tool-groups`, about 180 commands collapse to about 40 tools. `script_eval` stays its own tool, "so approving a group never approves running C#". `--exclude-annotations destructive` hides every command that deletes, overwrites or runs code ([integration-advanced.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/integration-advanced.md)).

The recommended permission split for the terminal session's `.claude/settings.json` follows from those annotations. This is a synthesis from the docs; Unity does not publish a recipe for it.

| Rule | Commands |
|---|---|
| **Allow** | `Bash(unity status *)`, `Bash(unity recompile *)`, `Bash(unity command console get *)`, `Bash(unity command console status *)`, `Bash(unity command capture *)`, `Bash(unity command test *)`, `Bash(unity command job wait *)` |
| **Ask** | `Bash(unity command script *)` (arbitrary C#), `Bash(unity command asset delete *)`, `Bash(unity command package *)`, `Bash(unity command editor invoke_menu *)`, `Bash(unity build *)` |
| **Deny** | `Bash(unity command console clear*)` |

### Unity's 35 official skills: install the CLI pieces, read the rest

At commit `fa46de8` (3 Dec 2026), the plugin is `0.1.10-beta` and its index lists **35 skills**, all reached through one entry skill, `using-unity`. The earlier counts of 29, 31 and 33 were snapshots of a list that keeps being added to, merged and renamed. It is licensed under the **Unity Companion License, not MIT** ([using-unity SKILL.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/SKILL.md); [LICENSE.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/LICENSE.md)).

A **`create-xr` skill was added on 13 Nov 2026**, so any claim that there is "no XR skill" is out of date. But its Quest graphics step stops with "tell the user URP is required" when it finds no URP asset. Its rules also forbid editing `.unity`, `.prefab`, `.asset` or `.meta` files and writing C# files into the project ([create-xr.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/create-xr/create-xr.md)). Both of those collide with this project's Built-in RP and its builder scripts.

The useful skills for this stack are:

- `unity-cli`, `unity-pipeline` and `unity-package-management`;
- `project-auditor-fixes`, which works with any pipeline;
- `optimize-audio` and `route-audio-to-mixer-groups`;
- `optimize-text-mesh-pro`;
- `fix-3d-physics-collisions`;
- the uGUI path of `create-ui`.

The URP-only, multiplayer, 2D, IAP and CAD skills are irrelevant. No plugin skill covers writing Unity Test Framework tests, so the project needs its own testing skill.

`unity setup claude` installs the skills into `~/.claude/skills`. It also adds a `SessionStart` hook telling the agent to "always load the using-unity skill first" ([hooks.json](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/hooks/hooks.json)). Cloud sessions do not load `~/.claude/skills` or user-scope plugins ([Claude Code skills](https://code.claude.com/docs/en/skills)), so this would only ever reach the terminal track. That hook would also compete with the project's own skills. The cleaner path is to install only what `unity pipeline install` adds (the `unity-pipeline` skill). Read the rest at a pinned commit, and do not copy its text into the repo without checking the Companion License.

### Tests need an assembly before they need a framework

On 6000.6 the Test Framework is the built-in `com.unity.test-framework` **1.8.0**. The lockfile also resolves built-in `com.unity.test-framework.performance` 6.6.0 and `com.unity.ext.nunit` 2.1.0 ([UTF changelog](https://docs.unity3d.com/Packages/com.unity.test-framework@1.8/changelog/CHANGELOG.html); [packages-lock.json](../Packages/packages-lock.json)).

The blocking fact is structural. The manual says a test assembly **"can't reference the predefined `Assembly-Csharp.dll` assembly. You must move code you want to test into a custom assembly"** ([Edit mode vs Play mode tests, 6000.6](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/getting-started/edit-mode-vs-play-mode-tests)). Everything under `Assets/scripts/` (`GEInteractable`, `GEPointer`, `ForceSolver`, `PlanetInfoCard`) has no asmdef. So the first testing ticket is a [CC] restructure into, for example, a `GalaxyExplorer.Runtime` assembly with an Editor asmdef beside it. That change ripples through every script that references those types.

Any test assembly that references `Cosmic.Runtime` must carry the same `COSMIC_REWORK` define constraint. Otherwise the referenced assembly is excluded and the test assembly fails to compile.

The skeleton below is assembled from the documented pieces and has not been compiled. Check `UNITY_INCLUDE_TESTS` against a Test-Runner-generated asmdef before relying on it.

```json
{
  "name": "GalaxyExplorer.Tests.EditMode",
  "references": ["GalaxyExplorer.Runtime", "UnityEngine.TestRunner", "UnityEditor.TestRunner",
                 "Unity.InputSystem", "Unity.InputSystem.TestFramework"],
  "includePlatforms": ["Editor"],
  "precompiledReferences": ["nunit.framework.dll"],
  "overrideReferences": true,
  "defineConstraints": ["UNITY_INCLUDE_TESTS"],
  "autoReferenced": false
}
```

A Play mode assembly has the same shape, with `"includePlatforms": []`, no `UnityEditor.TestRunner`, and its tests in the same folder.

Input System 1.20 provides a headless harness. Add `"testables": ["com.unity.inputsystem"]` to `Packages/manifest.json`, which today has none. Then subclass `InputTestFixture`. It gives each test a blank input system with no devices. Override its `Setup()` and `TearDown()` rather than adding NUnit `[SetUp]`, which would stop the fixture's own methods from running. Expect no `[InitializeOnLoad]` or `[RuntimeInitializeOnLoadMethod]` registrations inside the fixture. Drive input with `AddDevice<Mouse>()`, `Press`, `Release`, `Set` and `Trigger` ([set up test assemblies](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/set-up-test-assemblies.html); [set up test fixtures](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/set-up-test-fixtures.html); [write tests](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.20/manual/write-tests.html)).

That turns CLAUDE.md's manual `QueueStateEvent` checks into repeatable desktop-mode tests. A mouse click should be routed through `DesktopMouseInput` and `GEPointer` to a `GEInteractable`.

XRI's `XRSimulatedHMD` and `XRSimulatedController` are ordinary Input System devices, so the same fixture can plausibly drive the rig ([XRSimulatedController API](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/api/UnityEngine.XR.Interaction.Toolkit.Inputs.Simulation.XRSimulatedController.html)). No official sample does this, though. XR Hands data arrives through `XRHandSubsystem`, which has no documented test-injection API. The XR Interaction Simulator is an interactive, keyboard-driven sample prefab, not a test API ([XRI simulator overview](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.6/manual/xr-interaction-simulator-overview.html)).

The cheapest high-value first tests are three Edit mode tests: one for the `ExperienceDirector.IntroRunning` guard that silently refused every switch, one that checks build scene 0, and one that scans every custom `.shader` for `UNITY_VERTEX_OUTPUT_STEREO`, `UNITY_SETUP_INSTANCE_ID`, geometry shaders and a `#pragma target` above 4.5. That static scan catches the one-eye failure class without a headset.

Unity's Graphics Test Framework (`ImageAssert.AreEqual`, reference images per colour space, platform and API) is still **experimental at 8.9.1-exp.1 from October 2024**. If it is used at all, pin it ([GTF manual](https://docs.unity3d.com/Packages/com.unity.testframework.graphics@8.9/manual/index.html)).

There are two ways to run tests:

| Where | Command | Notes |
|---|---|---|
| Editor closed (CI and local) | `unity test <repo> --mode EditMode --report-format nunit,junit --output <outside-repo>/editmode.xml` | It refuses a project that is already open (exit 6). It adds `--shard N/M`, `--affected --since <ref>`, `--rerun-failed`, `--format github` and `--coverage`. Exit 0 means pass, 8 means tests failed, 6 means no verdict, 14 means timeout. |
| Editor open (agent session) | `unity command test run --mode editor --async-tests true`, then `test status` | |

Source: [build-run-test.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/build-run-test.md).

The raw Editor form is `-runTests -batchmode -projectPath P -testPlatform EditMode -testResults x.xml`. The regular `-quit` argument is not supported during a test run ([command-line reference](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/test-framework-introduction/reference-command-line)). Unity's own testing rule is worth copying verbatim into the testing skill: "EditMode before PlayMode… Never re-run a suite on code that has not changed."

### GameCI works on 6000.6 if the build goes through the project's own method

Both GameCI actions are thin wrappers around `game-ci/cli`:

- **`game-ci/unity-builder` is at v6.0.0**, tagged 29 Aug 2026 ([unity-builder](https://github.com/game-ci/unity-builder)).
- **`game-ci/unity-test-runner` is at v4.4.0**, tagged the same day ([unity-test-runner](https://github.com/game-ci/unity-test-runner)).

Three facts from the GameCI docs matter here ([GameCI builder](https://game.ci/docs/github/builder/); [activation](https://game.ci/docs/github/activation/)):

- Unity 6.6 requests **1 GiB of shared memory**, so the builder passes `dockerShm` 1025m by default.
- From builder v6 the incremental cache path is `~/.cache/unity3d/bee`.
- A Personal licence needs the `UNITY_LICENSE` (`.ulf` contents), `UNITY_EMAIL` and `UNITY_PASSWORD` secrets.

Build through a custom `buildMethod` that wraps the existing Quest 3 build, rather than GameCI's default script. The default script "overrides the other keystore settings", and `Quest3ProjectSetup.ConfigureProject()` must keep writing player settings from its own constants. The minimal workflow below is derived from the documented inputs but has not been run. The `buildMethod` name is a placeholder for a static wrapper that has to be written.

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { lfs: true }
      - uses: actions/cache@v4
        with: { path: Library, key: "Library-test-${{ hashFiles('Assets/**','Packages/**','ProjectSettings/**') }}" }
      - uses: game-ci/unity-test-runner@v4.4.0
        env: { UNITY_LICENSE: "${{ secrets.UNITY_LICENSE }}", UNITY_EMAIL: "${{ secrets.UNITY_EMAIL }}", UNITY_PASSWORD: "${{ secrets.UNITY_PASSWORD }}" }
        with: { testMode: editmode, githubToken: "${{ secrets.GITHUB_TOKEN }}", artifactsPath: test-results }
  android:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { lfs: true }
      - uses: game-ci/unity-builder@v6.0.0
        env: { UNITY_LICENSE: "${{ secrets.UNITY_LICENSE }}", UNITY_EMAIL: "${{ secrets.UNITY_EMAIL }}", UNITY_PASSWORD: "${{ secrets.UNITY_PASSWORD }}" }
        with: { targetPlatform: Android, buildMethod: Quest3Build.BuildApkCi, androidExportType: androidPackage }
```

Unity's alternative, `unity ci init --target Android`, writes a CLI-native workflow. It runs `unity doctor --ci`, produces JUnit output, supports sharding and returns the seat even when a job fails. It documents serial activation, with an offline `.ulf` only as a commented-out alternative. Its `--container` mode refuses any project older than 6000.7 and any target other than StandaloneLinux64, so it does not fit here ([diagnostics-maintenance.md](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/references/unity-cli/references/diagnostics-maintenance.md)).

Three things remain unknown: whether a `unityci/editor` image exists for 6000.6.0f1 with the Android module (the versions page renders client-side), the minutes and cost of a hosted IL2CPP build, and whether test-runner v4.4.0 handles the shared-memory requirement. With a 2.1 GB working tree and no LFS ([.gitattributes](../.gitattributes)), checkout time alone argues for a self-hosted Windows runner on the owner's PC. That machine already has the Editor and the headset.

### Turn CLAUDE.md's "never" APIs into compile errors

Unity 6000.6 runs Roslyn analyzers that are dropped into `Assets/` as DLLs with the case-sensitive `RoslynAnalyzer` label. An analyzer at the `Assets` root covers `Assembly-CSharp`. One in an asmdef folder covers that assembly and every assembly that references it. Severities come from `Default.ruleset`, or from a `.ruleset` file next to an asmdef ([install an analyzer](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers/install-existing-analyzer); [analyzer scope](https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/roslyn-analyzers/analyzer-scope-and-diagnostics)).

The practical ban mechanism is the third-party **BannedApiAnalyzers.Unity 1.0.2** (MIT), which is installable via OpenUPM. It reads `Assets/BannedSymbols.BannedApiAnalyzers.Unity.additionalfile`, one `{DocCommentId};[Description]` per line ([NuGet](https://www.nuget.org/packages/BannedApiAnalyzers.Unity); this was seen as a snippet only). The project's file would ban two symbols:

- `T:UnityEngine.Input;Input System only (CS-354)`
- `M:UnityEngine.Object.GetInstanceID;Obsolete in 6000.6 — use GetEntityId()`

Rule RS0030 is then promoted to Error. If a single-maintainer analyzer is unwanted, a CI grep or an Edit mode source scan gives the same guard with no dependency. Project Auditor now runs from the CLI as `unity command diagnostics run_audit` ([Pipeline index](https://docs.unity3d.com/Packages/com.unity.pipeline@1.0/manual/index.html)). It is at **3.2.0 (30 Oct 2026)**, with a minimum of Unity 6000.0 ([Project Auditor changelog](https://raw.githubusercontent.com/needle-mirror/com.unity.project-auditor/master/CHANGELOG.md)).

## `metavr` closes the headset loop without the Meta SDK

### Pin 1.11.0, skip `init`, keep the server out of the cloud session

`hzdb` is now **`metavr`**, the Meta VR CLI. Both the old command and the `@meta-quest/hzdb` package remain permanent aliases ([metavr overview](https://developers.meta.com/vr/llmstxt/essentials/metavr-overview.md)). The current release is **1.11.0, published 3 Dec 2026**. Three npm names resolve to it, and all three are Meta-maintained:

- `@meta-quest/metavr` is the real package.
- `@meta-quest/hzdb` is a compatibility shim.
- The unscoped `metavr` is an official alias, not a squatter.

The npm package carries the proprietary **"Meta Platform Technologies SDK License"**. It downloads a platform binary from Meta's CDN on first run, and `win32-x64` is supported ([npm @meta-quest/metavr](https://www.npmjs.com/package/@meta-quest/metavr); [registry: metavr](https://registry.npmjs.org/metavr)). Never vendor that binary.

On the Windows terminal machine, use the native installer and pin the version:

```powershell
iwr -useb https://developers.meta.com/vr/install-cli/windows/ | iex   # installs to %USERPROFILE%\.metavr\bin
metavr update --version 1.11.0                                         # works only for the native binary; npm installs print a note and exit 0 unchanged
metavr --version
metavr mcp install claude-code --dry-run                               # prints the registration command; edits nothing without --execute
```

Sources: [Install Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md); [Troubleshoot](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md); [metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md).

Do not run `metavr init` in the repo. It walks through seven steps that install the metavr skill and agent plugins for every detected agent, offer a Meta sign-in and ask for telemetry consent. If the MCP server is wanted, register exactly one entry. The server reports itself as `hzdb`, and the VS Code extension and the Developer Hub each register their own server, which makes the agent see "two of everything" ([Meta VR CLI in other tools](https://developers.meta.com/vr/llmstxt/essentials/metavr-other-tools.md)).

The server should run pinned and quiet:

```json
{ "mcpServers": { "metavr": { "command": "npx",
  "args": ["-y", "metavr@1.11.0", "mcp", "server", "--no-telemetry", "--disable-perf-tools"] } } }
```

Leave `--disable-perf-tools` off if the agent should run Perfetto through MCP. Pinning through npx should pin the binary, because the alias depends on the exact `@meta-quest/metavr` version. The docs do not state that the CDN binary matches the npm version, so confirm it with `metavr --version`.

Put this entry in **local scope** on the terminal machine, or inline in the `unity-editor` agent's `mcpServers`, rather than in a committed `.mcp.json`. Cloud sessions and `-p` runs load project `.mcp.json` servers without asking ([Claude Code MCP](https://code.claude.com/docs/en/mcp)), and the cloud session has no headset to talk to. The repository currently has no `.mcp.json` and no `.claude/settings.json`, which makes this a clean starting point.

### Approve by verb, because the MCP tools are coarse

Over MCP, `metavr` exposes a handful of broad tools: `vr_docs_search`, `vr_docs_get_page`, `device`, `app`, `files`, `cli_help`, `tapedeck`, `vrruntime_*` actions, and **`run`, a catch-all that reaches any subcommand** ([hz-quest-verify-first](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-quest-verify-first/SKILL.md)). Because `device`, `app` and `files` each mix reads with writes, allow only `mcp__metavr__vr_docs_search`, `mcp__metavr__vr_docs_get_page` and `mcp__metavr__cli_help` without a prompt. Everything else goes on `ask`.

For device work the CLI gives finer control than MCP. The rules would be:

- **Allow:** `Bash(metavr device list*)`, `Bash(metavr device info *)`, `Bash(metavr log *)`, `Bash(metavr capture screenshot *)`, `Bash(metavr perf analyze-trace *)` and `Bash(metavr docs *)`.
- **Ask:** `Bash(metavr app install *)`, `Bash(metavr shell *)`, `Bash(metavr adb shell *)` and `Bash(metavr device vrruntime set *)`.

Claude Code skips `mcp__` rules with parentheses in settings files, and an allow glob needs a literal `mcp__<server>__` prefix ([permissions](https://code.claude.com/docs/en/permissions)).

| Goal | Command (package substituted) | Mutates? |
|---|---|---|
| Install, then crash-checked cold launch | `metavr app install -r Builds/Quest3/CosmicSimulationXR.apk`, then `metavr app launch com.jdmaxilius.cosmicsimulationxr --cold-start --wait-for-idle --verify` (exits 1 on FATAL EXCEPTION, ANR or a native crash) | Yes |
| Unity logs | `metavr log -t Unity -l W -n 500`; streaming: `metavr adb logcat -F "Unity:V AndroidRuntime:E DEBUG:V *:S" -f`; tombstones: `metavr adb logcat -b crash` | No |
| Composited headset image | `metavr capture screenshot -o shot.png --width 2048 --height 2048` (metacam: "both eye views composited", including passthrough) | No |
| Video | No command is documented. Record on the headset, then `metavr files pull /sdcard/Oculus/VideoShots/ ./videos/` | No |
| Frame trace | `metavr perf capture --app com.jdmaxilius.cosmicsimulationxr --mode vr --duration 10000 -o baseline`, then `metavr perf analyze-trace baseline --focus frames --report-out baseline.md`, then `metavr perf compare baseline after` | Low |
| Pin clocks (development only) | `metavr device vrruntime set --cpu-level 4 --gpu-level 2`, then `metavr device vrruntime reset` | Yes |

Sources: [metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md); [screenshots-video.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-vr-debug/references/screenshots-video.md); [Work with devices](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md).

None of these workflows needs Meta SDK code in the app. They run over the CLI's embedded adb, and Perfetto picks up the ATrace markers that Unity emits. Two gaps follow from having no Core SDK:

- **In-app CPU/GPU level hints** are documented only through `OVRPlugin` ([CPU and GPU levels](https://developers.meta.com/horizon/documentation/unity/os-cpu-gpu-levels.md)). An OpenXR-only app relies on the runtime default (SustainedHigh) or on external `vrruntime` settings during development.
- **VrApi FPS log lines** may be absent for an OpenXR app. Read frame timing from OVR Metrics or from Perfetto's `xrBeginFrame`→`xrEndFrame` instead.

### Budget for passthrough clocks, not the cable

The store rule is **VRC.Quest.Performance.1**:

- Interactive apps run at **72, 80, 90, 96, 100 or 120 Hz**.
- They render at **at least 60 fps**, or at **half the refresh rate with Application SpaceWarp** (36 fps at 72 Hz, with motion vectors).
- Loading screens and fades are exempt.
- The test runs OVR Metrics for the length of the content or 45 minutes, whichever is shorter.

The thermal VRC (Performance.2) was retired on 2024-10-16 ([VRC.Quest.Performance.1](https://developers.meta.com/horizon/resources/vrc-quest-performance-1.md); [VRC.Quest.Performance.2](https://developers.meta.com/horizon/resources/vrc-quest-performance-2.md)). Meta's Unity performance page is stricter: "Interactive applications must achieve a minimum of 72 FPS." It sets Quest 3 budgets of **200–300 draw calls for busy simulations** (400–600 medium, 700–1,000 light) and **1.3–1.8 million triangles** ([Unity performance](https://developers.meta.com/horizon/documentation/unity/unity-perf.md)). Target 72 Hz (13.9 ms), treat 60 fps as the hard floor, and treat 90 Hz as a stretch goal.

Two facts change how this app must be profiled ([CPU and GPU levels](https://developers.meta.com/horizon/documentation/unity/os-cpu-gpu-levels.md)):

- **With passthrough on, Quest 3 caps the CPU at level 3 and the GPU at level 2.** Showing the boundary raises the GPU cap to 3.
- **USB or AC power enables a charging boost** that raises the GPU ceiling to 640 MHz and the CPU to 2.21 GHz, and "the reported level does not change."

So profile with `adb shell setprop debug.crcs.disable_charging_boost 1`, or unplug and use Wi-Fi adb. Wi-Fi adb drops when the headset sleeps, so it is worse for long sessions.

Install OVR Metrics before launching the app, because installing it while the app runs force-closes the app. Enable its CSV log with `adb shell am broadcast -n com.oculus.ovrmonitormetricsservice/.SettingsBroadcastReceiver -a com.oculus.ovrmonitormetricsservice.ENABLE_CSV` ([OVR Metrics Tool](https://developers.meta.com/horizon/documentation/unity/ts-ovrmetricstool.md)). Thermal problems typically appear "after ten minutes of play" ([power management](https://developers.meta.com/horizon/documentation/native/android/mobile-power-overview.md)).

### Rewrite five of Meta's 34 skills; skip the SDK-bound ones

`meta-quest/agentic-tools` lists **34 skills**, all Apache-2.0, in a plugin named `meta-vr` 2.0.0. The repo has **no NOTICE file** ([README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md); [plugin.json](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/.claude-plugin/plugin.json)). The Unity skills mostly assume OVR, Interaction SDK, MRUK, Movement SDK or URP. `hz-unity-code-review` says the project "must use the Universal Render Pipeline" ([hz-unity-code-review](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-unity-code-review/SKILL.md)).

Five skills are worth rewriting as project skills:

- **`hz-quest-verify-first`.** Keep its hard gates: docs search before any claim, `device list` before any adb, and `cli_help` instead of invented flags. Fix the build path as "Unity + OpenXR, no Meta XR SDK", and forbid `OVR*` and `com.meta.xr.*` advice.
- **`hz-vr-debug`.** Keep its crash, ANR, black-screen and frame-drop trees. Add the `il2cpp` log tag and the project's package id, drop the Unreal and FMOD branches, and add a per-eye stereo check.
- **`hz-perfetto-debug`.** Drop the SRP-only `RenderPipelineManager.DoRenderLoop` marker, and expect a single Single Pass Instanced pass.
- **`hz-simpleperf-debug`.** It needs `<profileable android:shell="true"/>` or a debuggable build.
- **`hz-immersive-designer`.** Keep the checklist, but resolve its distance and text numbers against Meta's design pages (see the UI section).

Meta's skills declare `allowed-tools: Bash(metavr:*), Bash(hzdb:*), Bash(npx:*)`, and `Bash(npx:*)` effectively approves any npm package. The rewrites must narrow it.

Apache-2.0 §4 applies to any rewrite that copies or adapts text. Ship the licence beside the derived files, mark each file as modified (for example "Adapted from meta-quest/agentic-tools skills/hz-vr-debug, Apache-2.0, © 2026 Meta Platforms, Inc.; modified"), and keep the attribution. There is no NOTICE file to carry over.

## Project-owned skills only hold if hooks enforce them

### Write to the portable six fields and generate the Claude copy

The open Agent Skills spec defines six frontmatter fields: `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` ([agentskills spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)). The other rules are:

- `name` is 1–64 lowercase characters and must match its folder.
- `description` is at most 1,024 characters and must say what the skill does and when to use it.
- The body should stay under 500 lines, with references one level deep.

claude.ai uploads and the Skills API reject any other key as a hard error. Claude Code accepts a superset (`when_to_use`, `disable-model-invocation`, `user-invocable`, `context: fork`, `skills`, `hooks`, `paths`, and more) and silently ignores unknown keys ([Claude Code skills](https://code.claude.com/docs/en/skills)). Anthropic's skill-creator warns that Claude "has a tendency to 'undertrigger' skills", so descriptions should be written in the third person and slightly "pushy" ([skill-creator](https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md)).

After auto-compaction, only the **first 5,000 tokens** of each invoked skill are re-attached, inside a 25,000-token combined budget. The skill listing gets 1% of the context window. So the rules that matter most go at the top of the body, and the skill set stays small ([Claude Code skills](https://code.claude.com/docs/en/skills)).

Codex scans `.agents/skills` and reads only `name` and `description` when deciding whether to trigger a skill. Claude Code **never reads anything under `.agents/`**, and it reads `AGENTS.md` only when no `CLAUDE.md` exists ([Claude Code memory](https://code.claude.com/docs/en/memory); [openai/skills skill-creator](https://raw.githubusercontent.com/openai/skills/main/skills/.system/skill-creator/SKILL.md)). Today the `product-vision-discovery` skill exists three times, as two byte-identical folders plus a zip, with nothing to detect drift. The repo also has no `AGENTS.md`.

The mirror layout should work like this:

1. Make `.agents/skills/<name>/` canonical, written to the six portable fields.
2. Generate `.claude/skills/<name>/` from it, adding the Claude-only fields. A CI or hook check should confirm the two copies match, because Windows symlinks need Developer Mode.
3. Put the tool-neutral rules in a root `AGENTS.md` under Codex's 32 KiB cap. Have `CLAUDE.md` import it with `@AGENTS.md`.

| Proposed skill | Source material | Kind | Invocation |
|---|---|---|---|
| `birp-openxr-stack` | CLAUDE.md stack facts, stereo rules, banned APIs, the URP and OVR bias of vendor skills | Reference | Preloaded into `unity-code` and `unity-editor` via `skills:`; `user-invocable: false` |
| `driving-unity-cli` | The mapping table and exit codes above, the Pipeline skill | Procedure | Model-invocable, terminal track |
| `testing-unity` | UTF 1.8, `InputTestFixture`, the asmdef rules, "EditMode before PlayMode" | Procedure | Model-invocable, both tracks |
| `quest-device-run` | Rewritten `hz-vr-debug`, `hz-perfetto-debug` and `hz-quest-verify-first`, plus OVR Metrics | Side effects | `disable-model-invocation: true` |
| `spatial-ui-review` | Rewritten `hz-immersive-designer` and Meta's design pages | Checklist | Model-invocable |
| `skill-intake` | The gate below | Procedure | Model-invocable |

### Hooks carry the rules, permissions carry the blast radius

Claude Code evaluates permission rules **deny, then ask, then allow**, across all scopes. A hook that exits 2 blocks the call before any rule is consulted. Compound shell commands need every sub-command allowed. `npx`, `docker exec` and `devbox run` are **not** stripped as wrappers, so `Bash(npx *)` matches whatever npx runs ([permissions](https://code.claude.com/docs/en/permissions)).

Under `-p` and the SDK, project allow rules are ignored, but **project hooks run and `.mcp.json` servers connect without asking**. Plugin hooks, MCP servers and `bin/` run outside the sandbox with full user rights ([plugin security](https://code.claude.com/docs/en/plugins/security)). A skill or CLAUDE.md line can be dropped after compaction. A hook cannot. So every CLAUDE.md "never" belongs in a hook.

There is **no per-agent-type concurrency cap**, only a global default of at least 20 sub-agents ([sub-agents](https://code.claude.com/docs/en/sub-agents)). The "one `unity-editor` at a time" rule therefore needs three things:

- **A lock hook on the `Agent` tool.** The `PreToolUse` input includes `subagent_type`. An atomic `mkdir` creates `.claude/locks/unity-editor.lock`; the hook exits 2 if the lock already exists. A `SubagentStop` hook with matcher `unity-editor` removes the lock, and a `SessionStart` hook clears stale locks.
- **A Bash hook for `unity command *`.** Settings hooks see `agent_type` inside sub-agents, so this hook can refuse the call when the caller is neither `unity-editor` nor the main terminal session.
- **An orchestrator rule** to dispatch `unity-editor` alone and in the foreground.

Per-agent `disallowedTools` cannot do the job. A specifier entry such as `Bash(unity *)` removes the whole Bash tool ([sub-agents](https://code.claude.com/docs/en/sub-agents)).

Do not package the crew as a plugin. Plugin sub-agents ignore `permissionMode`, `mcpServers` and `hooks`, which would silently undo the editor scoping. The settings sketch below uses field shapes confirmed in the hooks reference. The scripts are still to be written; on Windows they need Git Bash with `jq`, or PowerShell.

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": ["Bash(git status *)", "Bash(git diff *)", "Bash(unity status *)", "Bash(unity recompile *)",
              "Bash(unity command console get *)", "Bash(unity command capture *)", "Bash(metavr device list*)",
              "Bash(metavr log *)", "Bash(metavr capture screenshot *)", "mcp__metavr__vr_docs_search"],
    "ask":   ["Bash(git push *)", "Bash(unity command script *)", "Bash(unity build *)",
              "Bash(metavr app install *)", "Bash(metavr shell *)", "mcp__metavr__run", "mcp__metavr__device"],
    "deny":  ["Edit(./Builds/**)", "Edit(./.utmp/**)", "Bash(npx -y *)", "Bash(unity command console clear*)"]
  },
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|Write", "if": "Edit(**/*.cs)",
        "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/forbid-legacy-apis.sh" }] },
      { "matcher": "Agent", "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/unity-editor-lock.sh" }] },
      { "matcher": "Bash", "if": "Bash(git commit *)",
        "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/precommit-check.sh" }] }
    ],
    "SubagentStop": [{ "matcher": "unity-editor",
      "hooks": [{ "type": "command", "command": "rm -rf \"${CLAUDE_PROJECT_DIR}\"/.claude/locks/unity-editor.lock" }] }]
  }
}
```

Each hook script has one job:

- **`forbid-legacy-apis`** greps `.tool_input.content // .tool_input.new_string` for `UnityEngine\.Input\b`, `Input\.Get(Key|Axis|Mouse)`, `GetInstanceID\(` and `CompilePlayerScripts`.
- **`precommit-check`** blocks staged `Builds/`, `.utmp/` and user settings files. It also blocks a commit that touches `Assets/scripts/` or `Assets/Cosmic/` without touching `docs/`, which enforces CLAUDE.md's rule that docs change in the same commit as behaviour.

Exit-2 semantics, the `if` filter and the matcher syntax all come from the [hooks reference](https://code.claude.com/docs/en/hooks). A `Stop` hook that blocks must check `stop_hook_active` to avoid loops.

### Intake: read at a SHA, rewrite, evaluate

The supply-chain evidence argues for reading third-party skills, never installing them. Snyk's February 2026 scan of 3,984 public skills found **13.4% with a critical issue and 76 confirmed malicious payloads** hidden in skill markdown ([Snyk ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/); snippet only). The project-skill rule is just as relevant: "Claude Code applies a project skill's `allowed-tools` even in a `-p` run in a folder you've never trusted" ([Claude Code skills](https://code.claude.com/docs/en/skills)).

The intake gate has seven steps:

1. Read upstream at a full 40-character commit SHA.
2. Check the licence. Apache-2.0 and MIT can be adapted with attribution. The Unity Companion License needs a check first. Anthropic's document skills are source-available and should not be copied.
3. Grep for base64 blobs, zero-width or bidirectional Unicode, "ignore previous", `curl`/`wget`, broad `allowed-tools`, `!` command injection and frontmatter `hooks`.
4. Rewrite the skill in the project's own words.
5. Have `verifier` review it like code.
6. Add at least three should-trigger and three should-not-trigger prompts under `evals/`.
7. Record the source, SHA, licence and date in `metadata` and in a credits file.

Measure each skill in a fresh session with the skill on, then with it off (`skillOverrides: "off"`), because "leftover context from authoring the skill will mask gaps" ([Claude Code skills](https://code.claude.com/docs/en/skills)). Each skill's `compatibility` line should name what it was verified against: Unity 6000.6.0f1, OpenXR 1.18.0, XRI 3.6.0, Input System 1.20.0, Unity CLI 1.3.0 and metavr 1.11.0. Re-run the evals whenever one of them changes.

## Real time and a talking guide each need one small service

### Astronomy Engine: vendor one file, rotate once, swap two axes

Astronomy Engine ships as a single `astronomy.cs` targeting .NET Standard 2.0, or as NuGet `CosineKitty.AstronomyEngine`. It claims accuracy "within 1 arcminute of results from NOVAS" for millennia either side of the present ([C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md); [README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/README.md)). Unity does not consume NuGet natively, so vendor the single file at a pinned commit:

- `Assets/ThirdParty/AstronomyEngine/astronomy.cs`, with its own asmdef;
- the repo's actual `LICENSE` file, because no fetched page in this round confirmed its terms;
- an entry in `Assets/_sources/CREDITS.md`.

The library is plain double-precision maths with no reflection, so IL2CPP should compile it without `link.xml`. Confirm that with one device build, not with `CompilePlayerScripts`.

The core calls are listed in the [C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md). Confirm `Rotation_EQJ_ECL` and the `AstroTime`→`DateTime` method against the vendored source, because they fell outside the excerpt that was read.

| Purpose | Call |
|---|---|
| Planets and Pluto (geometric, which suits a god's-eye diorama) | `HelioVector(Body, AstroTime)` |
| Earth's Moon | `GeoMoon` |
| Galilean moons | `JupiterMoons` |
| Real spin and pole orientation (IAU 2015) | `RotationAxis(Body, AstroTime)` (`spin`, `north`) |
| Time | `new AstroTime(DateTime)` and `AddDays` |

The scene mapping follows from the frames. `HelioVector` returns J2000 equatorial coordinates (EQJ), in which Earth's orbit is tilted 23.44°. Rotate once into the ecliptic with a cached `RotateVector(Rotation_EQJ_ECL(), v)`. Then map to Unity as `(ecl.x, ecl.z, ecl.y)`. That swap of two axes turns the right-handed set into Unity's left-handed one and keeps prograde motion counter-clockwise seen from ecliptic north. **Never negate an axis instead**, because that mirrors the solar system.

Keep everything in `double` and apply the app's stylised distance scaling last, to the length only. The simplest choice keeps today's layout: real direction on the existing artistic orbit radius, so alignments and oppositions become real. Run one `EphemerisService` that recomputes only when sim time changes, never in per-body `Update()` calls. With about 15 calls per update the cost should be well under a millisecond on Quest, but nobody has measured it yet.

Drive the clock from a `double simUt` in days since J2000:

```csharp
simUt += Time.unscaledDeltaTime / 86400.0 * rate;
```

Rate steps of 1×, 1 h/s, 1 day/s, 1 month/s and 1 yr/s cover the useful range, and "Now" sets the clock from `DateTime.UtcNow`. Keyboard equivalents satisfy the desktop rule: `,` and `.` to step, `[` and `]` to change rate, `N` for now, and space to pause. At 1 yr/s the Moon's 27-day orbit aliases at 72 fps, so hide fast moons' trails or cap the rate while moons are visible.

The library models only Earth's Moon and the four Galilean moons. Phobos, Titan, Triton, Charon and the rest need either a baked JPL Horizons table, interpolated with Hermite splines from stored velocities, or mean Keplerian elements. The Horizons API parameters in the notes come from background knowledge and must be checked before anyone writes a baker.

### Realtime: keep WebSocket, add truncation, mint short secrets

The GA session nests audio under `session.audio.input` and `session.audio.output`. **`session.update` can change "any field except for `voice` and `model`"**, and `voice` can change only before the first audio output ([realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)). The model is therefore fixed at session creation, which is a good reason to set it in the server-minted session.

The session below is illustrative. Field names come from the SDK types; the shape of the `truncation` object beyond `retention_ratio`, and whether `semantic_vad` accepts `interrupt_response`, are unconfirmed.

```json
{ "type": "realtime", "model": "gpt-realtime-2.1-mini", "output_modalities": ["audio"],
  "instructions": "<persona and guardrails>",
  "audio": {
    "input":  { "format": {"type":"audio/pcm","rate":24000}, "noise_reduction": {"type":"near_field"},
                "transcription": {"model":"gpt-4o-mini-transcribe","language":"en"},
                "turn_detection": {"type":"semantic_vad","eagerness":"medium","create_response":true,"interrupt_response":true} },
    "output": { "format": {"type":"audio/pcm","rate":24000}, "voice": "marin" } },
  "tools": [], "tool_choice": "auto", "max_response_output_tokens": 400,
  "truncation": {"type":"retention_ratio","retention_ratio":0.8} }
```

Function calls should be closed in batches:

1. Collect each `response.function_call_arguments.done` event (`call_id`, `name`, `arguments`).
2. On `response.done`, run each tool on Unity's main thread.
3. Send one `conversation.item.create` per call, carrying `{type:"function_call_output", call_id, output}`.
4. Send a single `response.create`.

`parallel_tool_calls` works only on reasoning models such as `gpt-realtime-2` ([realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)). Return short structured results that the model can recover from, such as `{"ok":false,"error":"unknown_body","valid":[…]}`. Reply to slow actions immediately with `{"status":"travelling","eta_s":3}`.

Today `Session.cs` sends `interrupt_response:false`, which makes the guide half-duplex, and it never sends `conversation.item.truncate` ([Session.cs](../Assets/Being/Session.cs)). Real barge-in over WebSocket needs three pieces, because `output_audio_buffer.clear` is "WebRTC/SIP Only":

- the server cancels generation on `input_audio_buffer.speech_started`;
- the client flushes its own playback queue within about 100 ms;
- the client sends `conversation.item.truncate` with `item_id`, `content_index: 0` and `audio_end_ms` computed from the samples actually played, so the model's memory matches what the user heard.

The open risk is echo. The guide's own voice through the headset speakers can trigger voice detection. Whether Unity's `Microphone` on Quest 3 applies acoustic echo cancellation is unknown and needs a [TERM] test. Keep a press-to-interrupt gesture and a mouse click that both run the same truncate path, and keep half-duplex mode as a setting.

The token service mints `POST https://api.openai.com/v1/realtime/client_secrets` with `expires_after { anchor:"created_at", seconds }` (10–7200 seconds, default 600) and a locked `session`. It returns an `ek_…` value and an `expires_at` ([client-secrets.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/client-secrets.ts)). Mint with a 60–120 s TTL right before connecting, because a session that has already started outlives its secret.

Protect the endpoint in layers:

- Meta's Platform Integrity Attestation (`GetIntegrityToken(nonce)`, verified server-side against `graph.oculus.com/platform_integrity/verify`) for store builds ([Meta attestation docs](https://developers.meta.com/horizon/documentation/unity/ps-attestation-api/); snippet only);
- single-use nonces;
- per-user rate limits and a daily minutes budget;
- a dedicated OpenAI project with a spend cap.

Because a client can still `session.update` its instructions and tools, treat every tool call as untrusted input. Validate ids against enums, rate-limit navigation, and ignore tool calls while `ExperienceDirector.IntroRunning` is true. Desktop builds cannot attest, so gate them with an allow-listed dev token or disable the guide there.

Budget about **$0.0192 per minute listening and $0.0768 per minute speaking on `gpt-realtime-2.1`**, from $32 and $64 per million input and output audio tokens. Mini costs roughly a third of that, at $10 and $20 per million ([aireiter](https://aireiter.com/blog/openai-realtime-api-pricing); [synthorai](https://synthorai.io/blog/gpt-realtime-api-pricing/)). These are third-party figures; OpenAI's own pricing page was not reachable. Session length dominates cost, because the whole context is re-billed each turn.

Stay on WebSocket. WebRTC would add `com.unity.webrtc` and an SDP exchange for one feature, and NativeWebSocket wraps the same `ClientWebSocket` stack, so it brings no TLS benefit. Four Android points apply to `ClientWebSocket`:

- A Unity engineer reportedly said Mono hardcodes **TLS 1.2** for it in 6000.6.2f1. That is fine for api.openai.com today but would break against a TLS 1.3-only host ([Unity Discussions](https://discussions.unity.com/t/unity-tls-1-3-websocket-handshake/1739288); snippet only).
- If a stripped build fails the handshake, preserve the WebSocket and TLS types in `link.xml`.
- Force the `INTERNET` and `RECORD_AUDIO` permissions.
- Close the socket and mic on `OnApplicationPause`, and mint a new secret on resume.

Move from hand-built JSON plus `JsonUtility` to Newtonsoft `JObject`. DFin's MIT `Unity-Voice-Agent` is the better pattern source: a tool registry and game events sent as structured user messages ([DFin README](https://raw.githubusercontent.com/DFin/Unity-Voice-Agent/main/README.md)). Use an explicit, AOT-safe `ToolRegistry` rather than its reflection scan. Do not copy from `unitycoder/openai-realtime-api-for-unity`, which states no licence.

The tool set should map one-to-one onto UI methods, so the guide can never do what the UI cannot:

- `go_to_place`, `focus_body`, `return_body` and `reset_view` (renames of today's five tools);
- `set_time`, clamped to the baked ephemeris range;
- `toggle_labels`;
- `get_body_facts`, which returns card text plus live Astronomy Engine values.

## Professional practice: one input module, one composition root, feature assemblies

### Organisation and runtime architecture

Unity mandates no folder structure. Its guidance is to document conventions, keep internal assets apart from third-party ones, and avoid spaces in paths, because "Unity's command line tools have issues with path names that include spaces" ([Unity how-to](https://unity.com/how-to/organizing-your-project); snippet only). That last point matters for a CLI-driven pipeline.

Asmdefs give a one-way dependency graph, and Unity refuses cycles. A feature-first layout under one owned root suits this project, with `Runtime/`, `Editor/` and `Tests/` asmdefs per feature, and works with those mechanics ([Unity Manual: assemblies](https://docs.unity3d.com/Manual/assembly-definitions-intro.html); snippet only). The layers would run Core ← Content ← XR.Input, Simulation and Audio ← UI ← Experiences ← App. Third-party code goes in `Assets/ThirdParty/`.

A rework assembly is better gated by an asmdef define constraint than by per-file `#if`, which the project already does with `COSMIC_REWORK`. Embedded packages suit stable modules such as the pointer layer. They do not suit churny gameplay code.

For wiring, the two credible options are a hand-written composition root of about 200 lines and **VContainer v1.19.0**. VContainer claims to be "5–10x faster than Zenject" and allocation-free on resolve. It supports `LifetimeScope.EnqueueParent` for additively loaded scenes, which matches a persistent bootstrap plus experience scenes ([VContainer README](https://raw.githubusercontent.com/hadashiA/VContainer/master/README.md)).

Either way, migrate the static singletons in four steps:

1. Put each behind an interface.
2. Make `Instance` delegate to the registry, as a temporary shim.
3. Inject the interface into each consumer.
4. Delete the shim.

Unity's PaddleGameSO sample shows ScriptableObject event channels, runtime sets "without a singleton", and a bootloader scene. It also cautions that production use "will likely require additional tools and support" ([PaddleGameSO](https://raw.githubusercontent.com/UnityTechnologies/PaddleGameSO/main/README.md)). Use SO channels only for cross-scene, low-frequency signals such as "experience changed". Inside a feature, plain C# events are easier to follow.

The top-level flow (Boot → Intro → Hub → Experience → Transition) should be an explicit state machine with timeouts and logging. The `IntroRunning` stall, where every switch was refused with no error, is the textbook failure that such a machine prevents. UI follows MVP: a plain C# presenter with two thin views, a world-space canvas in XR and a screen-space HUD on desktop, selected at boot.

### Content pipeline

For a single APK with no downloadable content, direct serialized references plus additive scenes are the simplest pipeline. Unreferenced assets are stripped for free. Everything in `Resources/` ships regardless, so drain it first. Addressables pay off only for memory-managed experience loading, an APK over 1 GB, or remote updates.

Meta recommends ASTC, mipmaps on for in-world textures, and Optimize Mesh Data ([Meta tech note](https://developers.meta.com/horizon/blog/tech-note-unity-settings-for-mobile-vr/); snippet only). Enforce Android import settings with Presets plus a per-folder `AssetPostprocessor`, rather than by hand.

### UI technology

**Keep uGUI with TMP, `TrackedDeviceGraphicRaycaster` and exactly one `XRUIInputModule`** for this rework. Since XRI 3.5.1, the module "disables conflicting input modules such as `InputSystemUIInputModule`" ([XRI changelog](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)). So desktop mouse and XR share one module with mouse input enabled.

UI Toolkit world-space panels are maturing release by release:

| XRI version | UI Toolkit world-space change |
|---|---|
| 3.2 | Pre-release support |
| 3.4 | Ray interactor support |
| 3.5 | Hover and scroll |
| 3.7 | Auto-registered colliders |
| 7.0 | Changes the panel component API |

Unity's 6.6 and 6.7 comparison pages now recommend UI Toolkit for world-space and VR UI, where the 6.2 page recommended uGUI ([Unity 6.7 Manual: UI comparison](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/ui-system-compare); snippet only). That makes UI Toolkit a pilot candidate for text-heavy panels, and a migration item for the Unity 7, XRI 7 and URP step. It is not something to do now.

Whether the project should delete the bespoke `GEPointer`/`GEInputEvents` layer in favour of XRI interactors, plus a camera-ray interactor for the mouse, is a real trade-off between migration cost and owning input routing. The owner should decide it with tests in place.

### UX numbers, with the conflicts resolved

The sources disagree on distances and sizes, and Meta's design pages should win over Meta's own agent skills. They are more recent, they are guideline text rather than heuristics, and they were opened in full.

| Decision | Meta design pages | Agentic skills | Use in this app |
|---|---|---|---|
| Hand-poked panels (dock, hint cards) | "around 45 cm" for direct hands; "around 70 cm" if hands and controllers are both supported ([MR design guideline](https://developers.meta.com/horizon/design/mr-design-guideline.md)) | 1.0–2.0 m, nothing nearer than 0.5 m (`hz-immersive-designer`); 1.5–3 m (`hz-unity-meta-quest-ui`) | 0.45–0.7 m, slightly below the eyes, elbows at the hips ([Hands](https://developers.meta.com/horizon/design/hands.md)) |
| Reading cards (`PlanetInfoCard`) | "roughly 1 meter … slightly below the user's line of sight", with angular scaling | 1.2–1.5 m sweet spot | About 1–1.5 m, ray-targetable, angularly scaled using h = 2·d·tan(θ/2) |
| Text | Not retrieved (the typography page returned empty) | ≥1.0° (17.5 mm at 1 m); 1.5° for body text | 1.5° body text, 1.0° minimum, checked on the headset |
| Targets | 2.5–3° with 12 mm spacing ([Hands UI best practices](https://developers.meta.com/horizon/design/hands-ui-best-practices/); snippet) | ≥64 mm for hand poke and pinch, ≥48 mm for ray, 5 cm gaps | 64 mm for poke and 48 mm for ray (on a 1 m panel, 3° ≈ 52 mm) |
| Menus | "Avoid anchoring menus to the user's hand or wrist"; spawning from the wrist is fine if the menu then stays static | No head-locked HUD | Palm-spawned, then world-locked. Notifications lazy-follow with a dead zone. |
| Feedback and comfort | Ray plus audio cues "when physical touch is absent"; no hands above heart level; rest periods ([Hands best practices](https://developers.meta.com/horizon/design/hands-best-practices.md)) | Contrast ≥4.5:1, captions, seated reach of 0.6 m | Hover, press and release states plus an audio click on every interactable. Captions for all narration. |

### Performance architecture

A custom update manager helps only "when the number of MonoBehaviour instances with per-frame update callbacks reaches the hundreds or thousands", and only after profiling ([Unity 6.6 Manual](https://docs.unity.com/en-us/engine/6000.6/manual/scripting/managing-update-order/events-per-frame-optimization); snippet). On Quest 3, with passthrough clocks and transparent galaxy particles, the GPU and fill rate are a likelier limit. So one `SimulationTicker` over structs is enough, and Burst is warranted only if a profile says so.

Split static from dynamic canvases. Instance shared materials. Take a Memory Profiler snapshot around each experience switch to catch leaks across additive loads. Run Project Auditor on every wave, including its Domain Reload analyzer, which flags static state that breaks if domain reload is disabled.

## Nearly half the files in `Assets/` never reach the build

### Assets: 941 unreachable files, about 380 MB removable with zero build impact

The inventory built a GUID reference graph from three sets of roots:

- the six enabled build scenes;
- the 25 files in non-Editor `Resources/` folders;
- the 55 assets referenced from `ProjectSettings`.

The working tree is **2.1 GB with no LFS, and `.git` adds 1.1 GB**. Forty-seven TGAs alone take **956 MB** ([inventory audit](../research_notes/Agent%20tools%20usage%20and%20project%20rework/project_inventory_and_necessity.md); [EditorBuildSettings.asset](../ProjectSettings/EditorBuildSettings.asset)).

| Measure | Reachable | Unreachable |
|---|---|---|
| Non-meta files under `Assets/` | **1,193 (1,651.8 MB)** | **941 (378.7 MB)** |
| Textures | 270 / 1,047.6 MB | 78 / 231.5 MB |
| Data assets | 151 / 142.9 MB | 138 / 116.2 MB |
| Prefabs | 100 | 132 |
| Scenes | 6 | 19 |
| `Assets/Cosmic` (parked rework) | **0** | 292 / 70.6 MB |
| XRI sample | 65 / 4.7 MB | 263 / 24.5 MB |

The safe deletions are listed below. They change nothing in the build, and together they come to roughly 380 MB.

| Candidate | Size | Notes |
|---|---|---|
| `Assets/Cosmic` | 70.6 MB | Rework runtime and editor code, 55 prefabs, 73 materials, 18 shaders. Needs owner decision CODE_AUDIT 1. |
| Uranus and Jupiter TGAs plus their 2 dead materials | 120 MB | — |
| Five `.fbm` FBX texture extractions | 76 MB | Two are byte-identical to files in `Textures/` |
| Seven unsuffixed `nebula_volume_*.asset` files | 44 MB | Superseded bake; the builder now writes `_stars`, `_clouds` and `_dust` |
| XRI demo content | 24.5 MB | — |
| Unreachable VO, transition and ambience clips | 14.8 MB | Includes the HoloLens intro lines |
| `general_normal_texture.tga` | 8 MB | Duplicate of `generic_normal` |
| Five Segoe UI and one Selawik SDF assets | 3.3 MB | Segoe is also a licensing problem |
| `3DTile.glb` | 2.3 MB | No importer exists for it |
| 16 non-build scenes | — | — |
| The 28-material nebula card system | — | — |
| `GE_*` store icons | — | The reference app's branding, against CLAUDE.md |

Three caveats apply. The graph cannot see shader `#include`s, string-loaded assets or package assets. Builder inputs such as `data/systems/*.asset` show as unreachable but are needed to re-run the builders, so move them to an explicit `Authoring/` area. And because the clone is shallow, past blobs in `.git` cannot be attributed.

Smaller findings follow the same pattern:

- **`preloadedAssets` lists 45 objects, including a scene asset.** It adds only 3 files (2.2 MB) to reachability, but forces those objects to load at startup ([ProjectSettings.asset](../ProjectSettings/ProjectSettings.asset)).
- **`bloom_shader` is always included** although its only user lives in non-build scenes ([GraphicsSettings.asset](../ProjectSettings/GraphicsSettings.asset)).
- **FlowManager's editor-only PNGs ship**, because they sit in a non-Editor `Resources` folder.
- **`core_systems_scene` points its lighting data at a GUID that no file defines** ([core_systems_scene.unity](../Assets/scenes/core_systems_scene.unity)).
- **`csc.rsp` holds `-nowarn:064971`**, which looks like a malformed `-nowarn:0649`.
- **`.gitignore` ignores `Assets/Packages/` while `Layers` is force-tracked there** ([.gitignore](../.gitignore)).

The larger lever for APK size and memory is import settings, not deletion. **44 reachable textures have sources above 2048 px, and 43 of them have no Android override.** The `poi_text_card_*` sources are **13,662×2048** and import at a 2048 cap, which leaves the text blurry. They should become UI text or be split. All 120 audio clips use Vorbis at quality 1.0, 76 use Decompress On Load (including two music beds of about 21.7 MB each), none forces mono, and 114 have no Android override. The VO sources are 32-bit float. Set the Android overrides deliberately, stream the music beds, and re-export the VO at 16-bit. The last recorded APK was about 112 MB ([TECHNICAL_OVERVIEW.md](../docs/TECHNICAL_OVERVIEW.md)).

### Scripts: about 30k lines of runtime code earn their keep

The 349 project C# files (75,052 lines) classify as follows ([inventory audit](../research_notes/Agent%20tools%20usage%20and%20project%20rework/project_inventory_and_necessity.md)):

| Class | Files | Lines | Verdict |
|---|---|---|---|
| Attached to a reachable scene, prefab or asset | 163 | 30,176 | Necessary, minus the legacy UI |
| Used only from other live code | 47 | 7,650 | Probably live; name matching over-counts |
| `RuntimeInitializeOnLoadMethod` entry points | 8 | 1,363 | Necessary |
| Editor-only | 75 | **27,517 (37%)** | Per builder: freeze the output or consolidate (CS-355 to CS-357) |
| Gated rework (`COSMIC_REWORK`) | 41 | 6,444 | Delete with `Assets/Cosmic` |
| Attached only in unreachable scenes or assets | 8 | 1,007 | Delete with the dev scenes |
| Referenced only by dead or editor code | 5 | 839 | Delete, or move to `Editor/` |
| No references at all | 2 | 56 | Delete |

The **legacy UI scheduled for deletion is attached and shipping**: about 6.9k runtime lines plus 2,637 editor lines. Its coupling hubs are `InfoPanel` (19 inbound users) and `DockController` (16). So CS-350's extraction of `DockAnchor`, `Choices` and the font dependency is the real work, and CS-351's deletion is the easy part ([BACKLOG.md](../docs/BACKLOG.md)). `MouseInputEventRouter` is an empty class still attached to 16 prefabs, waiting on CS-369.

Subtracting the legacy UI and the HL2-era onboarding from the live set leaves **roughly 30k lines of genuinely used runtime code**. Its high-value cores are `Assets/Being`, the ScriptableObject data model, `EnvironmentController` and `AudioService`.

The detector has blind spots. It does not see reflection, `SendMessage`, UnityEvent string bindings or Animator events. Treat "code-live" as possibly live, not proven.

### Packages, docs and tooling

**10 of the 18 non-module packages are required by the shipping app**:

- Input System, uGUI with TMP, XR Management, OpenXR, Meta OpenXR, XR Hands and XRI;
- AR Foundation, for passthrough;
- Timeline, only while the three HL2 onboarding timelines remain;
- Shader Graph, only while the reachable XRI-sample hand visual remains.

**Four have no usage at all:** `2d.sprite`, `2d.tilemap`, `ai.navigation` and `multiplayer.center` ([manifest.json](../Packages/manifest.json)). Removal is safe once the Sprite Editor question is settled in the Editor. `test-framework` is unused today but becomes required with CS-346. The `com.unity.ai.assistant` 2.19.0-pre.2 pre-release should be removed after the CLI migration, since it also hijacks `Image` resolution. The additions are `com.unity.pipeline`, the Input System `testables` entry, and optionally Newtonsoft JSON, Code Coverage and Project Auditor. Several built-in modules are unused (Terrain, Cloth, Vehicles, Wind, Video, Analytics and others) and can be disabled for editor hygiene, though engine stripping makes the size gain small.

Documentation has the same shape as the assets. `docs/` is 116 MB, of which **115 MB is `docs/design` images and zips**, with eight PNGs duplicated byte for byte. `BACKLOG.md` alone is **414,538 bytes and 2,107 lines**. The upstream `Documentation/` folder (18.9 MB) carries the reference app's name, against the CLAUDE.md rule. `tools/cutover/delete.txt` is stale: 749 of its 1,097 paths still exist, and it belongs to the parked rework, not the UI cutover. `tools/mcp/rework/` holds 30 rework scripts.

A necessary-only document set would be: one architecture doc (merging `TECHNICAL_OVERVIEW`, `SYSTEM_OVERVIEW` and `CODE_AUDIT`), the GDD, one roadmap, an active backlog with its done rows archived, `decisions.md`, the copy sources that `CopyImporter.cs` turns into data, the release run sheet, and the store and legal texts. Session research (`research_notes/`, `reports/`) needs an owner decision on whether it lives in the repo at all.

## Where the sources disagree, and how much weight each claim bears

Several contradictions are live, and the roadmap should record which side it took:

| Topic | Side A | Side B | Resolution |
|---|---|---|---|
| Unity plugin scope | 29, 31 or 33 skills; "no XR skill" (2026 press) | 35 skills and a `create-xr` skill at `fa46de8` ([using-unity](https://github.com/Unity-Technologies/unity-agent-plugin/blob/main/skills/using-unity/SKILL.md)) | The repo is the authority, and `create-xr` is URP-bound |
| Store frame floor | 72 fps minimum ([Meta Unity perf](https://developers.meta.com/horizon/documentation/unity/unity-perf.md)) | 60 fps, or half the refresh rate with AppSW ([VRC.Quest.Performance.1](https://developers.meta.com/horizon/resources/vrc-quest-performance-1.md)) | 60 is the store floor, 72 the target. "30 with ASW" is only true at 60 Hz |
| Draw-call budget | <100 target, >200 warning (`hz-perfetto-debug`) | 200–300 for a busy simulation on Quest 3 (Meta perf page) | Use Meta's page; treat the skill bands as alarms |
| Panel distance and text size | 45 cm, 70 cm or 1 m (Meta design pages) | 1.0–2.0 m or 1.5–3 m; text 1° or 1.5° (Meta's skills) | Design pages win; see the UX table |
| UI system for VR | uGUI (6.2 Manual) | UI Toolkit (6.6 and 6.7 Manuals) | Keep uGUI for this release; pilot UI Toolkit later |
| metavr install | `/vr/install-cli/`, Node 18+ (Meta docs) | `/horizon/install-cli/`, Node 16+ (repo README) | Use the Meta docs page, which is newer |
| agentic-tools plugin id | `meta-vr@meta-vr` (README and marketplace.json) | `meta-vr@meta-quest` (Meta page) | Moot if the skills are rewritten rather than installed |
| Ephemeral key TTL | Default 600 s, range 10–7200 (SDK) | One minute (older docs); unusable after ~5 min (forum) | Set the TTL explicitly to 60–120 s |
| Profiler via CLI | "No Pipeline replacement" for the Profiler tools | `diagnostics profiler_*` commands exist | The first refers only to the legacy tools' exact shape |
| Codex skill path | `.agents/skills` | `~/.codex/skills` on older installs | Use `.agents/skills` |
| `ai.assistant` package | Must stay for the relay workflow (inventory) | Retire it once the CLI works | Keep it until the spike passes, then remove it |
| Snyk malicious-skill rate | 13.4% critical | "Up to 15%" | Snippet-only; cite as about 13% |

Evidence strength varies by research thread, and host access itself was inconsistent. The same documentation hosts resolved for some researchers and failed DNS for others.

| Thread | How it was sourced | Strength |
|---|---|---|
| Project inventory | Measured locally with scripts over a shallow clone (116 commits) | **Strong** for counts and sizes. It is blind to reflection and string loading, and there is no build report. |
| Unity CLI, tests, CI | Primary: `unity-agent-plugin` cloned at `fa46de8`, docs.unity.com and docs.unity3d.com pages opened, GameCI tags via `git ls-remote` | **Strong.** 6000.6 support is inferred. BannedApiAnalyzers is snippet-only. Nothing was run. |
| Meta metavr and agentic-tools | Every source opened, including Meta `.md` pages and npm registry JSON | **Strong** for commands and policy. The full MCP tool list and the exact `mcp install` output were not seen. |
| Skills, hooks, permissions, MCP | code.claude.com and the GitHub spec opened. agentskills.io and developers.openai.com were blocked, so Codex facts are snippets. | **Strong** for Claude Code, **weak** for Codex |
| Astronomy and voice | Astronomy Engine READMEs and openai-node SDK source opened. developers.openai.com, platform.openai.com and discussions.unity.com failed DNS. | **Strong** for API fields. Pricing, attestation and the TLS issue are snippets; the licence was not confirmed this round. |
| Architecture and UI/UX | unity.com, docs.unity3d.com, docs.unity.com, discussions.unity.com and developers.meta.com failed DNS for this researcher. Only GitHub sources opened (VContainer, PaddleGameSO, XRI and Project Auditor changelogs via the needle-mirror). | **Mixed.** Changelog facts are strong. Unity guidance and the Meta UX numbers in this thread are snippets, partly rescued by the Meta thread's opened design pages. |

The items that cannot be settled by reading are all spikes, and all [TERM]:

- the CLI on 6000.6.0f1, with play mode, game-view capture under OpenXR, and `CompilePlayerScripts`;
- `metavr` against the current APK;
- the Quest microphone's echo cancellation;
- `ek_` bearer authentication over WebSocket;
- the Astronomy Engine per-frame cost on device;
- whether a `unityci/editor` 6000.6 Android image exists.

## Conclusion

The tooling has converged faster than the project has. Both vendors now publish versioned, agent-oriented CLIs (Unity CLI 1.3.0 and `metavr` 1.11.0) whose docs answer most of the questions this project used to settle by trial and error through a fragile relay. That moves the bottleneck from "can an agent see and drive the Editor and headset" to "will the project let it check its own work". The answers to that second question are still missing: an asmdef so tests can compile, a hook so the rules survive compaction, a pinned version so tomorrow's `npx` is today's, and a CI job so "done in code" means something. Those are cheap, mostly [CC], and they make every later wave cheaper.

The necessity numbers point the same way. The shipping app is roughly 30k lines of runtime code and about 1.65 GB of reachable source assets, sitting inside a repository that also carries a parked rework, a still-shipping legacy UI, 27.5k lines of builders, and 380 MB of files the build never touches. The voice deadline is the only date on the board. Everything else is a choice between carrying that weight into the next phase or cutting it first, and the measured graph now makes cutting it a low-risk, mechanical job rather than an act of faith.
