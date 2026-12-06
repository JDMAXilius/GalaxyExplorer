# Cosmic Simulation XR — rules for every coding agent

Canonical agent rules for this repository (Claude Code imports this file from `CLAUDE.md`; OpenAI Codex and other agents read it
directly). Keep critical rules at the top: after context compaction only the start of a file reliably survives.

## Never (enforced by hooks where possible, see `.claude/settings.json`)

1. **Never write `UnityEngine.Input`** or legacy `Input.Get*` calls. Active Input Handling is Input System only (CS-354); the old
   API throws. Use the Input System (`Keyboard.current`, `Mouse.current`, actions).
2. **Never call `PlayerBuildInterface.CompilePlayerScripts` through the editor relay** — it hard-crashes the editor (14 Oct 2026).
   Check a player-only `#if` by reading it, or with a real build.
3. **Never use `Object.GetInstanceID()`** (obsolete in 6000.6; the relay treats the warning as an error). Use `GetEntityId()`.
4. **Never `EditorSceneManager.OpenScene` in Single mode** when a scene may be dirty (the modal blocks the relay). Use
   `OpenSceneMode.Additive` or save first.
5. **Never edit scripts during Play mode**; confirm `isPlaying == false` first.
6. **Never run two `unity-editor` agents at once**: the editor connection is single and two deadlock.
7. **Never mark the other track's ticket done**, and never mark done what was not verified.
8. **Never ship an API key** in a build or in git (`Assets/Being/Data/being_keys.asset` is git-ignored; a build guard checks).
9. **Never use the reference app's name, logo, artwork or text**; our name, copy and art only.
10. **Never commit** `Builds/`, `.utmp/`, user settings, or runtime-leaked material values (revert `Assets/materials/` after Play).
11. **Never install a third-party skill, plugin or MCP server live**: follow the skill-intake rule (D-017 — proposed; the working
    rule until the owner decides) — read at a pinned commit, rewrite in our words, credit it. Exceptions: Meta `metavr` and
    Unity's own CLI tooling, pinned.
12. **Never push to `main`** unless the owner asks. Never force-push.

## Always

- Keep desktop mode working; every hand interaction gets a mouse/keyboard equivalent.
- Custom shaders: stereo macros, no geometry shaders, shader target ≤ 4.5 (Android is Single Pass Instanced; Link is Multi Pass, so a
  Link session cannot show a one-eye fault).
- Update the relevant doc in the same commit as any behaviour change (`docs/GDD.md` for behaviour, architecture docs for structure).
- Reuse before sourcing before generating; log every downloaded/generated asset in `Assets/_sources/CREDITS.md`.
- Run the `verifier` (or an equivalent adversarial review) over the combined diff before committing a wave.
- Commit per task group with `<ID>: <title>` and a plain-language body, on the working branch (`quest3-port` in the terminal
  session; the cloud session uses the branch it is given).
- Change player identity and build settings in `Quest3ProjectSetup` (it rewrites player settings from its constants on every build).

## Project

Unity 6000.6 (Built-in RP) mixed-reality app for Meta Quest 3 (hands, passthrough) with a desktop mouse mode. Forked from
Microsoft's Galaxy Explorer (MIT). Branch `quest3-port`, mirrored on `main` at github.com/JDMAXilius/GalaxyExplorer.

## Read these first

1. `docs/rework/00_README.md` — the rework programme (proposed 6 Dec 2026): current state, target architecture, UI/UX spec,
   ten roadmaps, orchestration and fixtures. New work is planned there.
2. `docs/BACKLOG.md` — the ticket queue. **Start here to pick work.** Two tracks: **[CC]** tickets can be done in the repo alone;
   **[TERM]** tickets need the live Unity editor, the Quest, or the Figma/Higgsfield MCPs. Workflow at the top of that file
   (claim → do → verify → commit `<ID>: <title>` → mark done with notes).
3. `docs/GDD.md` — the design contract (every scene, object, interaction, UI, audio).
4. `docs/TECHNICAL_OVERVIEW.md` — architecture, systems, pipelines, tooling, asset inventory.
5. `docs/COSMIC_SIMULATION_XR_ROADMAP.md` — the original phased plan (superseded for new work by `docs/rework/`).

## Who does which half (owner's direction, 14 Sep 2026)

The two tracks are two sessions, and they hand work to each other as tickets in `docs/BACKLOG.md`.

- **The terminal session owns the editor.** Everything through the editor bridge: running the builders, prefab and asset work,
  play-mode runs, captures, APKs, the device. It writes **[CC]** tickets for anything that needs real code and does not write
  the framework itself.
- **The cloud session owns the code.** Framework, architecture and C# under `Assets/scripts/` and `Assets/Cosmic/` (and
  `Assets/_Project/` once the rework creates it). It writes **[TERM]** tickets for anything that has to be built, run or seen.

A finding from a play-mode run becomes a [CC] row, and a [CC] row that lands becomes a [TERM] row to verify.

## Decisions locked (11 Sep 2026)

Bundle id `com.jdmaxilius.cosmicsimulationxr`; the three extra Milky Way destinations (Pillars, NGC 1501, Trumpler 14) stay on;
reuse the 22 original narration clips, TTS placeholders for the 11 new ones, natural voice at Phase 6; keep the original intro and
add two hint cards (D-004); Phase 4 before Phase 5. Later decisions: `docs/decisions.md`.

## Working rules

- Edit prefabs through reproducible `PrefabUtility.LoadPrefabContents` scripts when practical.
- Revert runtime-leaked material values before committing.

## Driving Unity (editor bridge)

- Today: the AI Assistant relay (`%USERPROFILE%\.unity\relay\relay_win.exe --mcp --project-path <repo>`; tools `Unity_RunCommand`,
  `Unity_GetConsoleLogs`, `Unity_Camera_Capture`), deprecated by Unity in favour of the **Unity CLI** (migration: rework R0-P4).
  The checked-in tooling is at **`tools/mcp/`** (outside `Assets/`, so Unity never compiles it): `umcp.js` (`list`,
  `call <tool> <json>`, `run <file.cs>`), `compile.ps1` (refresh + wait + errors from `Logs/Editor.log`), `smoke.cs` (the parked
  rework walk; needs `COSMIC_REWORK` since CS-334), `enter_play_mode.cs` / `leave_play_mode.cs`, and a README. Read
  `tools/mcp/README.md` first; do not recreate the client in a scratchpad.
- RunCommand code: `internal class CommandScript : IRunCommand { public void Execute(ExecutionResult result) { … } }`.
- Runner limits: no `System.Reflection`, no asset delete/move (use project menu items + `EditorApplication.ExecuteMenuItem`);
  NOT-OK is reported on any logged warning even when the command succeeded; "Unity not detected" = domain reload, retry; `Image`
  resolves to `Unity.AI.Image` — write `UnityEngine.UI.Image`.
- Startup log: after licensing, Unity moves its log to the project's `Logs/Editor.log`; `%LOCALAPPDATA%\Unity\Editor\Editor.log`
  stops growing there, so it looks hung when it is importing. A compile error at startup opens **Safe Mode**, where the relay
  never comes up.
- **Entering Play: assign `EditorApplication.isPlaying = true`** and poll (it reads false on the same frame). `delayCall +=
  EnterPlaymode()` never fires through the relay. `tools/mcp/enter_play_mode.cs` does this correctly.
- `PlayFromViewScene` quick-starts (skipping the intro) when exactly one *view* scene is open. If nothing in the app responds,
  check `ExperienceDirector.IntroRunning` first.
- Synthetic input: `InputSystem.QueueStateEvent(Mouse.current, new MouseState{position=…}.WithButton(MouseButton.Left,true))`,
  `KeyboardState(Key.X)`.
- `Unity_Camera_Capture` only reliably captures the **scene view** (call it with `{}`); `GetEntityId()` returns a composite id it
  will not take. The relay refuses `ScreenCapture.CaptureScreenshot` ("User interactions are not supported"): frame the scene view
  at the player's eye (`SceneView.pivot`/`rotation` from `Camera.main`) and capture that. The scene view does not use the game
  camera's clear colour, so a passthrough build captures against the editor's light background, not black.

## Build

Menu **Cosmic Simulation → Quest 3**: *Configure Project*, *Build APK* (→ `Builds/Quest3/CosmicSimulationXR.apk`), *List OpenXR
Features*, *Apply Android Asset Overrides*. `Quest3ProjectSetup.ConfigureProject()` runs first on every build and writes player
settings from its own constants. Stereo mode (confirmed 12 Sep 2026): Android is Single Pass Instanced, Windows/Link is Multi Pass
(`docs/SHADER_STEREO_AUDIT.md`).

## Key code

- Input routing: `Assets/scripts/XR/` (`GEInteractable`, `GEPointer`, `GEInputEvents.ExecuteHierarchy`, `ManipulationHandler`,
  `DesktopMouseInput`, `XRInputRig`).
- Force-pull: `Assets/scripts/solver_scripts/ForceSolver.cs` (Root → Dwell → Attraction → Free → Manipulation),
  `PlanetForceSolver`, `MoonForceSolver`.
- Cards: `PlanetInfoCard` on every `poi_<body>_prefab`; UI 2.0 under `Assets/scripts/ui2/`; desktop HUD `DesktopMenuManager`
  (legacy); passthrough/VR
  `ExperienceModeManager`; audio `AudioService` + `VOManager`; the guide in `Assets/Being/` (`Cosmic.Companion`).
- Body prefab pattern and moon pattern: Technical Overview §6.

## Skills

Project skills live in **`.agents/skills/`** (canonical, portable frontmatter: `name`, `description`, `license`, `compatibility`,
`metadata`); `.claude/skills/` is a copy kept in sync and checked by `tools/checks/skills_mirror.py`. Codex invokes them as
`$name`; Claude Code as `/name` or automatically from the description.

| Skill | Use it when |
|---|---|
| `birp-openxr-guardrails` | writing or reviewing anything in this repo, and whenever a source assumes URP, OVR or the Meta XR SDK |
| `unity-verification-ladder` | finishing or claiming any change works (the definition of done, rung by rung) |
| `stereo-shader-check` | touching a shader, a draw call, or anything seen in one eye only |
| `skill-intake` | anyone proposes an outside skill, plugin, MCP server, package or sample (D-017) |
| `quest-device-run` | anything on the headset: install, launch, logcat, screenshots, run files (terminal only) |
| `quest-perf-budget` | fps, frame time, draw calls, Perfetto, OVR Metrics, budgets |
| `xr-ui-stack` | any UI change: panels, cards, buttons, text, Back, the UI 2.0 builders |
| `immersive-ux-review` | reviewing an interaction or UI change for comfort, reach, legibility and accessibility |
| `product-vision-discovery` | visual brainstorming and iterative narrowing before implementation |

Three skills are adapted from Meta's `agentic-tools` (Apache-2.0; licence text inside each skill, credits in
`Assets/_sources/CREDITS.md`). The rest are the project's own (MIT).
