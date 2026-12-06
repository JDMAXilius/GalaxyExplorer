# Meta Quest developer agent tooling (metavr / hzdb CLI and MCP server, meta-quest/agentic-tools skills), as of 6 Dec 2026

How these notes were made: every source below was **[OPENED]**, meaning its full text was downloaded with curl on 6 Dec 2026. Nothing was installed or run. No claim rests on a search snippet, so no **[SNIPPET]** tags appear. GitHub pages were read through raw.githubusercontent.com on the `main` branch. npm metadata came from the registry JSON (`registry.npmjs.org/@meta-quest%2fmetavr`, which backs the www.npmjs.com page). Meta's docs were read as their machine-readable `.md` versions (`developers.meta.com/horizon/<path>.md` and `developers.meta.com/vr/llmstxt/essentials/<page>.md`). Only `meta-quest/agentic-tools` was used. No fork was consulted.

Project context the notes are written for: Unity 6000.6, OpenXR, no Meta XR Core SDK, Built-in RP, Single Pass Instanced on Android, package `com.jdmaxilius.cosmicsimulationxr`, APK at `Builds/Quest3/CosmicSimulationXR.apk`, Windows host, passthrough MR plus hands.

---

## 1. Installing metavr/hzdb: options, version pinning, and what `mcp install claude-code` writes

### Takeaway
`hzdb` has been renamed `metavr` (Meta VR CLI). The current release is **1.11.0, published 3 Dec 2026**, and three npm names all resolve to it: `@meta-quest/metavr` (the real package), `@meta-quest/hzdb` (a compatibility shim) and the unscoped `metavr` (an official alias). There are three other install routes: a native installer that updates itself, the Meta VR Developer Hub bundle, and the VS Code extension bundle. To pin a version, name it on npx (`npx -y metavr@1.11.0 …`) or use `metavr update --version <V>`. Both the repo's `.mcp.json` and Meta's docs use unpinned `npx -y metavr`, which pulls the newest release on every launch.

### Cited Findings
- **Rename.** "Meta VR CLI was formerly named Horizon Debug Bridge (`hzdb`). The `hzdb` command still works as an alias. The `@meta-quest/hzdb` npm package still works too. Both are permanent." — [Meta VR CLI overview (last_updated 2026-10-22)](https://developers.meta.com/vr/llmstxt/essentials/metavr-overview.md) [OPENED]
- **npm packages and versions.**
  - `@meta-quest/metavr`: latest `1.11.0` (2026-12-03T23:11Z). Earlier versions: 1.3.1, 1.3.2, 1.8.0 (2026-09-24), 1.8.1 (2026-10-01), 1.10.0 (2026-10-28). Binary `bin/metavr.js`, `engines.node >=16`. **Licence field: "Meta Platform Technologies SDK License"** (not Apache). Maintainers include `fb` (opensource+npm@fb.com) and Meta staff. — [npm @meta-quest/metavr](https://www.npmjs.com/package/@meta-quest/metavr) (registry JSON) [OPENED]
  - The README says it supports `darwin-arm64`, `darwin-x64`, `linux-x64` and `win32-x64`, and that "The binary for your platform is downloaded on first run from Meta's CDN." It also says the legacy `hzdb` command keeps working via `@meta-quest/hzdb`. — [npm @meta-quest/metavr README](https://www.npmjs.com/package/@meta-quest/metavr) [OPENED]
  - `@meta-quest/hzdb`: latest `1.11.0`. Its description is "Compatibility shim … Installs and re-exports @meta-quest/metavr". It depends on `@meta-quest/metavr: 1.11.0` and exposes bin `hzdb`. The package was first published as 0.99.0 on 2026-03-07, and 1.0.0 followed on 2026-03-09. — [npm @meta-quest/hzdb](https://www.npmjs.com/package/@meta-quest/hzdb) [OPENED]
  - Unscoped `metavr`: latest `1.11.0`, described as "Unscoped alias for @meta-quest/metavr". It depends on `@meta-quest/metavr: 1.11.0`, is maintained by `fb` and a Meta engineer, and was created 2026-06-08. So `npx -y metavr` is official, not a squatter. — [registry.npmjs.org/metavr](https://registry.npmjs.org/metavr) [OPENED]
- **Native installer.**
  - Official doc commands: `curl -fsSL https://developers.meta.com/vr/install-cli/ | sh` and `iwr -useb https://developers.meta.com/vr/install-cli/windows/ | iex`.
  - Install location: `~/.metavr/bin` on macOS/Linux, or `%USERPROFILE%\.metavr\bin` on Windows. `METAVR_HOME` changes the location and `METAVR_NO_PATH` skips the PATH edits.
  - The doc prefers `npx metavr@latest init`. A global npm install (`npm install -g metavr`) "does not update itself", so update it with `npm update -g metavr`.
  - Its prerequisite is **Node.js 18+** for npm.
  - All of the above: [Install Meta VR CLI (last_updated 2026-11-12)](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md) [OPENED]
  - **Contradiction:** the repo README uses `https://developers.meta.com/horizon/install-cli/` and says Node **16+**. — [agentic-tools README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
- **Updating and pinning.**
  - "`metavr update` … Add `--version <V>` to install a specific version, `--dry-run` to preview the update, or `--force` to reinstall." This works only for the native-installer binary. On a package-manager install it prints a note and **exits 0 without changing anything**. — [Install Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md) and [Troubleshoot Meta VR CLI (2026-11-03)](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md) [OPENED]
  - In the generated reference, `update --force` also "proceed[s] even if self-update signature verification fails (skips the Sparkle signature check)". — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - hz-quest-verify-first notes that "`npx` always pulls the latest published version". — [hz-quest-verify-first SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-quest-verify-first/SKILL.md) [OPENED]
- **Bundled distributions.**
  - Meta VR Plugin for Android Studio: bundles the CLI in its terminal tab and registers no MCP server.
  - Meta Horizon extension for VS Code (`meta.meta-vr-dev`): bundles the CLI, registers the MCP server (in Cursor too) and ships chat skills.
  - Meta VR Developer Hub (MVDH, formerly MQDH): bundles the CLI and "separately bundles its own MCP server".
  - The agentic-tools plugin "runs the CLI through `npx`, so it bundles no binary".
  - The page warns that several surfaces can register duplicate MCP servers.
  - All of the above: [Meta VR CLI in other tools (2026-11-03)](https://developers.meta.com/vr/llmstxt/essentials/metavr-other-tools.md) [OPENED]
- **`metavr init`.**
  - "Walks through seven steps in order: it installs the metavr skill for AI agents, configures the MCP server, installs agent plugins, offers an optional Meta sign-in, asks for telemetry consent, checks developer tools, and shows next steps."
  - Flags: `-y/--no-prompt`, `--all-agents`, `--no-auth`, `--claude-code`, `--cursor`, `--gemini`, `--copilot`, `--codex`, `--opencode`. The generated reference adds `--muse-code`, `--web`, `--web-port`, `--web-no-open`, `--tui` and `--guided`.
  - Sources: [Install Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md) and [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - `metavr skills install` installs into `~/.agents/skills`, with `--agent claude_code` to also link into that agent's directory. Other flags: `--all`, `--force`, `--skills-source <tar.gz|dir>` (offline), and `list/status/update/remove`. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **`metavr mcp install claude-code`.**
  - Its help text is "Show command to install into Claude Code CLI". Options: `--dry-run`, `--name <NAME>` (default `metavr`), `--force`, `--executable <path>` (auto-detected), `-y/--confirm`, and `--execute` ("Execute the installation command directly").
  - By default it **prints a command rather than editing files**, and only runs it with `--execute`.
  - `mcp install project` "creates mcp.json or .mcp.json" in `-p/--project` (default cwd). It also takes `--dotfile` and `--command-type`.
  - Other targets: muse-code, android-studio, cursor, claude-desktop, vscode, vscode-insiders, codex, zed, windsurf, antigravity, gemini-cli, open-code, lm-studio.
  - Sources: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **MCP server flags.**
  - `metavr mcp server` takes `--transport` (stdio only), `--log-level` (`HZDB_LOG_LEVEL`), `--log-output stderr|file|none`, `--log-file` (`HZDB_LOG_PATH`), `--debug`, `--meta-wand-token`, **`--no-telemetry`**, `--enable-full-docs`, **`--disable-perf-tools`**, and `--update`. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **Repo MCP config.** `.mcp.json` is `{"mcpServers":{"metavr":{"command":"npx","args":["-y","metavr","mcp","server"]}}}`. — [agentic-tools .mcp.json](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/.mcp.json) [OPENED]
- **Server self-name.** "The name you register is `metavr`, but the server still reports its own internal name as `hzdb`." Duplicate servers make the agent list "two of everything", so keep one entry. Restart the agent after an install. — [Troubleshoot Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md) [OPENED]
- **Auth and telemetry.**
  - Sign-in is optional ("Auth is never required to use metavr") but unlocks Store commands.
  - `METAVR_TOKEN` (legacy `HZDB_TOKEN`) is for scripts. Tokens are kept in the OS credential store under the service name "Meta VR CLI".
  - `metavr auth status` **always exits 0**.
  - Other commands: `metavr telemetry status|enable|disable|consent|about`.
  - Sources: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) and [Troubleshoot Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md) [OPENED]
- **Gated commands.** "Some commands ship inside the binary but stay switched off for an account until Meta enables them. While one is off, it is removed from the help output completely." — [Troubleshoot Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md) [OPENED]
- **Agent-guidance header.** Every Meta docs `.md` page carries this: "Explain what installation changes and get the user's permission before installing software or changing system configuration. Ask before destructive actions." — e.g. [VRC.Quest.Performance.1](https://developers.meta.com/horizon/resources/vrc-quest-performance-1.md) [OPENED]

### Inferences
- **Recommended setup for this project (terminal session, Windows).**
  - Install the native binary to `%USERPROFILE%\.metavr\bin` and pin it with `metavr update --version 1.11.0`. Alternatively, use npx with an explicit version.
  - Register the MCP server by hand, or run `metavr mcp install claude-code --dry-run` first and inspect the printed command.
  - Avoid `metavr init` in the repo: it installs skills and plugins for every detected agent and asks for sign-in and telemetry.
  - Add `--no-telemetry` and consider `--disable-perf-tools` to the server args, unless perf tools are wanted.
- **Pinning through npm.** `npx -y metavr@1.11.0 mcp server` should pin the binary because the alias depends on the exact `@meta-quest/metavr` version. The docs do not say outright that the binary downloaded from the CDN matches the npm version, so check it with `metavr --version`.
- **Claude Code tool names.** With the server registered as `metavr`, Claude Code would name its tools `mcp__metavr__<tool>` (standard Claude Code naming). Check this against the live tool list.

### Gaps
- `mcp install claude-code` was not run, so the exact `claude mcp add …` line it prints is unknown. Neither is it known whether it targets user or project scope.
- No page enumerates all "40+" MCP tools. See §2 for the names I could confirm.

---

## 2. Full command list, MCP tool names, project recipes, and which operations change the device

### Takeaway
metavr's top-level groups are init, auth, adb, app, asset, audio, capture, casting, config, device, docs, doctor, files, input, log, mcp, perf, shell, skills, ssim, store, tapedeck, telemetry, tools, ui, unity, update, window, xroperator, xrsim and vrc-local. Over MCP it exposes a few broad tools: `vr_docs_search`, `vr_docs_get_page`, `device`, `app`, `files`, `run` (a catch-all for any subcommand), `cli_help`, `tapedeck`, and `vrruntime_*` actions. Everything below was taken from the generated reference `docs/metavr-cli.md` and Meta's essentials pages. Screenshots are first-class. A **video/screen-record command is not documented** despite the capture group's description.

### Cited Findings
- **Global options.** `-d, --device <DEVICE>` (or env `HZDB_DEVICE`), `--format`, `--json`, `--color`, `--markdown-help`, `--caller`, `-v`, `-q`. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - Default device: `metavr config set default-device <SERIAL>`.
  - "`metavr files` commands skip the default. Pass `-d`."
  - "An interactive shell is not supported, so each call runs one command."
  - "You do not need a separate `adb` install. The CLI has its own embedded device-communication library."
  - The last four points: [Work with devices and apps (2026-08-28)](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
- **Group list.** The README's quick-reference table lists all groups above, including `casting` ("Start or stop headset casting") and `vrc-local` ("store-listing-check, perf-check, perf-agent, renderdoc-agent, perfetto-agent"). — [agentic-tools README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
  - The generated `docs/metavr-cli.md` has **no sections** for `casting` or `vrc-local`. That fits them being account-gated or absent from public builds.
- **adb** (low-level): devices, connect, disconnect, shell, pull, push, install, uninstall, reboot, logcat, forward, reverse, root, getprop, setprop, tcpip, usb, version.
  - `adb logcat` flags:
    - `-n/--lines` (default 100; 0 means all)
    - `-t/--tag`
    - `-l/--level V|D|I|W|E|F`
    - `-F/--filter "Unity:W ActivityManager:I *:S"`
    - `--out-format brief|long|process|raw|tag|thread|threadtime|time`
    - `-b/--buffer main|system|crash|radio|events|all|default`
    - `--pid`
    - `-e/--regex`
    - `-C/--clear`
    - `-f/--follow`
  - Source: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **log** (shortcut): `-n/--lines` (100), `-t/--tag`, `-l/--level`, `-c/--clear`. — same source [OPENED]
- **app**: install, uninstall, list, launch, stop, clear, info, path, foreground, travel-test.
  - `install <APK>`: `-t/--allow-test`, `-g/--grant-permissions`, `-r/--replace` (keeps data; "There is no `--reinstall` flag"), `--downgrade`.
  - `uninstall <PKG>`: `-k/--keep-data`, `-y/--yes` (required when stdin is not a TTY).
  - `clear <PKG> -y`.
  - `launch <PKG>`:
    - `-a/--activity`
    - `--cold-start` (force-stop first)
    - `--wait-for-idle` with `--wait-timeout` (default 15 s)
    - `--measure-launch-time`
    - `--verify` (scans logcat for "FATAL EXCEPTION, ANR, or native crash signatures attributable to this package. Exits with status 1 if a crash signal is found") with `--verify-window` (default 3 s)
  - `stop <PKG>` force-stops. `list` takes `-3`, `-s`, `-a` and `-f <substr>`.
  - Sources: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) and [Work with devices and apps](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
- **capture**: the only documented subcommand is `screenshot`.
  - Flags: `-o/--output` (default `screenshot_<timestamp>.png`), `--width` (1024), `--height` (1024), `--method metacam|screencap` (default metacam). — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - metacam "Captures what the user sees inside the headset, including both eye views composited together. Includes VR overlays, passthrough, and system UI." screencap captures only the 2D Android surface.
  - Headset-recorded videos live in `/sdcard/Oculus/VideoShots/` and can be pulled with `metavr files pull`.
  - The last two points: [hz-vr-debug references/screenshots-video.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-vr-debug/references/screenshots-video.md) [OPENED]
- **files**: `ls [PATH]` (default `/sdcard/`, `-a`), `pull`, `push`, `rm` (`-y`, `-r`), `mkdir` (`-p`, default true). — [Work with devices and apps](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
- **device**:
  - Reads and connection: `list`, `info <ID>`, `connect <ip[:port]>` (port defaults to 5555), `disconnect`, `wake`, `wait`, `battery`, `controllers`, `os`, `health-check`.
  - Device state changes:
    - `reboot`
    - `configure-testing setup|restore` ("disable animations, stay awake")
    - `fov-sim enable|disable` (Meta VR Glasses field of view)
    - `proximity --enable|--disable|--status|--duration-ms`
    - `get-property` and `set-property --disable-guardian --disable-dialogs --disable-autosleep --set-proximity-close --pin` (MQST)
    - `browser`
    - `panel-stream`
    - `boundary` (`--enable/--disable`)
    - `wifi enable|disable|status`
    - `network-impairment on|off|status`
    - `setup scan|connect|dev-mode|interactive` (over BLE)
  - **`vrruntime get|reset|set`**. It "Mirrors MQDH's 'VrRuntime Debug' tool: write per-field `debug.oculus.*` sysprops". `set` flags:
    - `--cpu-level 0-5` and `--gpu-level 0-5` (0 means the runtime chooses)
    - `--foveation-level 0-4`, `--dynamic-foveation`, `--gfr-mode`, `--subsampled-layout`
    - `--asw-mode 0-3`, `--swap-interval 0-3`
    - `--dyn-res-scaler`, `--local-dimming`, `--color-space`
    - `--layer-filter`, `--layer-auto-filter`
    - `--sysprop-debug`
  - Source: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **perf**: capture, context, gpu-counters, analyze-trace, hex-to-datetime, load, open, query, memory-snapshot, simpleperf (classify|record|kernel-overhead), start, stop, thread-state, compare, traces.
  - `capture` flags:
    - `-m/--mode standard|gpu|cpu|memory|lightweight|full|vr/xr|custom`
    - `--duration <ms>` (5000)
    - `--app <pkg>` (auto-detected otherwise)
    - `-o/--output <name>`
    - `--launch` ("Force-stop and launch --app once tracing has started, capturing its cold start")
    - custom-mode toggles: `--gpu-render-stage`, `--gpu-metrics`, `--cpu-scheduling`, `--xr-runtime`, `--vulkan-layer`, `--extended-scheduling`
  - `analyze-trace [SESSION]` flags: `--app`, `--focus overview|gpu|cpu|frames|threads`, `--json-out`, `--report-out`, `--asw` ("budget it at two vsyncs").
  - `memory-snapshot --app <pkg> -o <dir> --label`.
  - `simpleperf *` flags: `--app`, `--duration` (10 s), and for `record`, `--frequency` (4000 Hz).
  - Source: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - Prerequisites:
    - The device needs the `perfetto` binary.
    - The host trace processor downloads on first analysis; run `metavr tools install perfetto` to fetch it ahead of time.
    - "Re-using an `--output` name overwrites the earlier trace."
    - Every analysis command loads the trace itself, so `perf load` is only a parse check.
    - `gpu-counters` with fewer than 20 samples "returns placeholder numbers".
    - `perf open` serves the trace to ui.perfetto.dev and gives up after 3 minutes idle.
    - simpleperf "needs … a debuggable build or add `<profileable android:shell="true" />` inside `<application>`", and the device must expose PMU counters.
  - Prerequisites source: [Profile and debug performance (last_updated 2026-12-03)](https://developers.meta.com/vr/llmstxt/essentials/metavr-performance.md) [OPENED]
- **docs**: `search <query> -c ALL|UNITY|UNREAL|SPATIAL_SDK|ANDROID|NATIVE|WEB|RESOURCES|DESIGN|POLICY`, `fetch <url|path.md>`, `api-search`, `api-details`, `api-stats`. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **Other groups.**
  - `ui`: actions, dump, list, exists (exits 1 if the element is missing), select, scroll-to-find, swipe, tap (`--text/--id/--content-desc/--coords/--exact/--index`), type (`--clear/--submit`), wait (ms, default 10000, `--absent`).
  - `input key <name|code> --count`.
  - `audio status|set 0-15|mute|unmute`.
  - `window list|focus`.
  - `unity editors list|releases|install|add-modules` and `unity projects list|status|open|close`.
  - `tools list|info|install|update|uninstall|launch`.
  - `ssim` (SpatialSim).
  - `xrsim` (Meta XR Simulator: runtime, app, device, env, input, layer, and `record` MP4).
  - `store dist apps|channels|upload|copy-build` and `store test-user list|create`.
  - `xroperator readme|status|detect|call|enable|disable` (an "on-device Agentic XR layer" and its MCP tools).
  - `tapedeck` (OpenXR API-layer record/replay to a VRS file): verify, doctor, bundle-apk, verify-apk, install, uninstall, record, stop, replay, list, pull. "Requires a userdebug build … for install / record / replay / pull; `verify` and `list` work read-only on `user` builds."
  - Sources: [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) and [Work with devices and apps](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
  - The troubleshooting page says the bundled-layer path `metavr tapedeck bundle-apk --in app.apk --out app-tapedeck.apk` "needs no special access". — [Troubleshoot Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-troubleshooting.md) [OPENED]
- **MCP tool names confirmed in Meta's own text.**
  - From hz-quest-verify-first:
    - `vr_docs_search(query, scope="auto"|unity|unreal|spatial_sdk|android|native|web|policy|distribution|design, mode="verify")`
    - `vr_docs_get_page` (on the returned `canonical_url`/`doc_path`)
    - `device(action="list"|"info", target=…)`, covering list, info, connect, reboot, battery, controllers, proximity
    - `app(action="list"|"info"|install|uninstall|launch|stop|clear, package=…)`
    - `files` (ls, push, pull, rm, mkdir)
    - `run(subcommand=[…])`, the "catch-all for any metavr subcommand without a dedicated tool (perf, ovrmetrics, ui, audio, casting, window, unity, sideload, asset, config, …). Its JSON Schema is generated from clap"
    - `cli_help(topic=…)`
    - Source: [hz-quest-verify-first SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-quest-verify-first/SKILL.md) [OPENED]
  - Also: a `tapedeck` MCP tool with a `doctor` action, and "MCP `vrruntime_*` actions". — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
  - Meta's own connection test is to ask the agent to use `vr_docs_search`. — [Install Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md) [OPENED]
- **Docs conventions.** Meta docs pages accept a `.md` suffix (`metavr docs fetch` takes "Short path: documentation/unity/ts-adb.md"), which is how this research read them. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]
- **GPU frequency and clock pinning.**
  - Read the GPU frequency with `adb shell cat /sys/class/kgsl/kgsl-3d0/devfreq/cur_freq`.
  - Pin clocks for profiling with `adb shell setprop debug.oculus.gpuLevel 2` and `debug.oculus.cpuLevel 4`, and clear them with `""`. "Use it only for development and profiling, never in a shipped app."
  - Source: [CPU and GPU levels (last_updated 2026-11-30)](https://developers.meta.com/horizon/documentation/unity/os-cpu-gpu-levels.md) [OPENED]

### Project recipes (commands are from the sources above; the package name is substituted)
| Goal | Command | Changes the device? |
|---|---|---|
| See devices | `metavr device list` / `metavr device info <serial>` / `metavr device os` / `metavr device battery` | no |
| Install the build | `metavr app install -r Builds/Quest3/CosmicSimulationXR.apk` | **yes** |
| Launch, cold, wait and crash-check | `metavr app launch com.jdmaxilius.cosmicsimulationxr --cold-start --wait-for-idle --verify` | yes (it force-stops the app) |
| Stop | `metavr app stop com.jdmaxilius.cosmicsimulationxr` | yes (force-stop) |
| Foreground check | `metavr app foreground` | no |
| Unity logs | `metavr log -t Unity -l W -n 500`; streaming: `metavr adb logcat -F "Unity:V AndroidRuntime:E DEBUG:V *:S" -f`; one process: `metavr adb logcat --pid <pid> -f` (get the pid with `metavr shell pidof com.jdmaxilius.cosmicsimulationxr`); crash buffer: `metavr adb logcat -b crash` | no (`-C`/`-c` clear the buffer) |
| Headset screenshot | `metavr capture screenshot -o shot.png --width 2048 --height 2048` (metacam includes passthrough) | no |
| Headset video | No metavr command is documented. Record on the headset, then `metavr files pull /sdcard/Oculus/VideoShots/ ./videos/` | no |
| Perfetto trace | `metavr perf capture --app com.jdmaxilius.cosmicsimulationxr --mode vr --duration 10000 -o baseline` → `metavr perf analyze-trace baseline --app com.jdmaxilius.cosmicsimulationxr --focus frames --report-out baseline.md` → `metavr perf compare baseline after` | low (runs perfetto on the device; `--launch` force-stops) |
| CPU/GPU levels | `metavr device vrruntime get` (read); OVR Metrics CSV (see §6); `metavr shell cat /sys/class/kgsl/kgsl-3d0/devfreq/cur_freq` | no |
| Pin levels (dev only) | `metavr device vrruntime set --cpu-level 4 --gpu-level 2` → afterwards `metavr device vrruntime reset` | **yes** |
| Test-device prep | `metavr device health-check`; `metavr device configure-testing setup` … `restore` | setup/restore: **yes** |
| Doc lookup | `metavr docs search "<q>" -c UNITY`; `metavr docs fetch documentation/unity/<page>.md` | no |

### Inferences
- **Treat as needing approval** because they mutate the device or host:
  - App lifecycle: `app install/uninstall/clear/stop/launch --cold-start`.
  - Raw access: `shell` and `adb shell` (arbitrary), `adb push/install/uninstall/setprop/root/reboot/tcpip/usb/forward/reverse`, `files push/rm/mkdir`.
  - Device settings: all `device` setters (`reboot, connect/disconnect, wifi, boundary, proximity, set-property, vrruntime set/reset, configure-testing, network-impairment, setup dev-mode, fov-sim, panel-stream, browser`).
  - Input and UI: `audio set/mute`, `input key`, `ui tap/type/swipe/select/scroll-to-find`.
  - Account, store and tooling: `store *`, `tapedeck install/record/replay/bundle-apk`, `tools install/update`, `unity editors install`, `update`, `skills install/update/remove`, `mcp install`, `init`, `config set/reset`, `auth login/logout`, `telemetry *`.
- **Read-only:** `device list/info/battery/os/controllers/health-check/get-property/vrruntime get/wifi status`, `app list/info/path/foreground`, `log`/`adb logcat` (without clear), `capture screenshot`, `files ls/pull`, `docs *`, `doctor`, `perf traces/load/query/analyze-trace/context/thread-state/gpu-counters/compare`, `window *`, `cli_help`.
- **MCP granularity is coarse.** `run` can reach any subcommand, and `device`/`app`/`files` mix reads and writes. So allow only `vr_docs_search`, `vr_docs_get_page` and `cli_help` without prompting, and require approval for `device`, `app`, `files`, `run`, `tapedeck` and `vrruntime_*`. Or skip MCP for device actions and drive the CLI with per-command Bash allow rules (e.g. allow `Bash(metavr device list:*)`, `Bash(metavr log:*)`, `Bash(metavr capture screenshot:*)`, `Bash(metavr perf analyze-trace:*)`; ask for `Bash(metavr app install:*)` and `Bash(metavr shell:*)`).
- **Tighten `allowed-tools`.** Meta's skills declare `allowed-tools: Bash(metavr:*), Bash(hzdb:*), Bash(npx:*)`. `Bash(npx:*)` effectively allows any npm package, which is too broad for project-owned rewrites.

### Gaps
- No CLI or MCP screen-recording command is documented (`capture` lists only `screenshot`; `casting` is undocumented). Whether `metavr shell screenrecord` works on Quest 3 was not verified.
- The full MCP tool list (the claimed "40+" tools) and each tool's argument schema were not seen. The terminal session should run `cli_help()` and list the server's tools once it is connected.
- The README mentions an `ovrmetrics` subcommand under `run`, but the generated reference has no `ovrmetrics` section. It may be gated.

---

## 3. Does metavr need the Meta XR Core SDK in the app? Windows, Quest Link, USB and wireless adb

### Takeaway
None of the documented metavr device, app, log, screenshot or Perfetto workflows needs Meta XR SDK code in the app. They work over (embedded) adb against any APK, and Perfetto picks up Unity's ATrace markers. Two things are different:
- **Setting CPU/GPU levels from inside the app** is documented only through `OVRPlugin` (Core SDK). From outside the app, `metavr device vrruntime set` or `setprop debug.oculus.*` do the same for development.
- **Some agentic-tools Unity skills assume the Core SDK, ISDK or URP** (see §4).

Windows is a supported host (`win32-x64`, PowerShell installer). Wi-Fi adb is first-class. Nothing documents Quest Link specifically.

### Cited Findings
- "You do not need a separate `adb` install. The CLI has its own embedded device-communication library and uses it by default." Wi-Fi: `metavr device wifi enable` then `metavr device connect 192.168.1.10` (port 5555). — [Work with devices and apps](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
- Supported platforms include `win32-x64`. — [npm @meta-quest/metavr](https://www.npmjs.com/package/@meta-quest/metavr) [OPENED]
- Windows installer: `iwr -useb …/install-cli/windows/ | iex`, installing to `%USERPROFILE%\.metavr\bin`. — [Install Meta VR CLI](https://developers.meta.com/vr/llmstxt/essentials/metavr-install.md) [OPENED]
- "When the same device is simultaneously connected by Wi-Fi and USB, ADB will show the device as two devices", so commands must target one. — [Meta ADB doc for Unity](https://developers.meta.com/horizon/documentation/unity/ts-adb.md) [OPENED]
  - metavr's version of this: "A command exits with an error when more than one device is connected … Pass `-d <DEVICE>`." — [Work with devices and apps](https://developers.meta.com/vr/llmstxt/essentials/metavr-devices-and-apps.md) [OPENED]
- hz-vr-debug: "WiFi ADB connections … drop after the device sleeps … USB is more reliable for sustained debugging sessions." — [hz-vr-debug SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-vr-debug/SKILL.md) [OPENED]
- **CPU/GPU levels from the app.** The engine table lists Unity as `OVRPlugin::suggestedCpuPerfLevel` / `suggestedGpuPerfLevel`, with no OpenXR-plugin entry. "Apps default to `SustainedHigh` when no ProcessorPerformanceLevel is set." — [CPU and GPU levels](https://developers.meta.com/horizon/documentation/unity/os-cpu-gpu-levels.md) [OPENED]
- **Engine markers.** "Commercial game engines such as Unity and Unreal Engine only emit ATrace instrumentation." Build with **Development Build** so custom `ProfilerMarker`s emit, and add the bundle id to ATrace Apps (in MVDH). — [Perfetto guide for Unity (2026-11-10)](https://developers.meta.com/horizon/documentation/unity/ts-perfettoguide.md) [OPENED]
  - metavr's capture reference lists "App trace events (atrace): Always on". — [hz-perfetto-debug references/capturing-traces.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/references/capturing-traces.md) [OPENED]
- **RenderDoc Meta Fork.** "Apps used with this tool must be development builds." It supports OpenGL and Vulkan. GPU tile data needs Horizon OS v207+. Installers exist for Windows and Mac. — [RenderDoc Meta Fork (2026-11-10)](https://developers.meta.com/horizon/documentation/unity/ts-renderdoc-for-oculus.md) [OPENED]
- **Tapedeck** is an OpenXR API layer (`libXrApiLayer_META_tapedeck.so`) loaded inside the target app. It is engine- and SDK-agnostic by construction. — [docs/metavr-cli.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/docs/metavr-cli.md) [OPENED]

### Inferences
- **For this project:** device control, install/launch/stop, logs, metacam screenshots, Perfetto (frame timing via `xrWaitFrame/xrBeginFrame/xrEndFrame` and Unity `PlayerLoop`), simpleperf (with the `profileable` manifest flag or a debuggable build), OVR Metrics, and RenderDoc (development build) should all work without the Core SDK. That rests on how the tools work, not on an explicit Meta statement about Unity OpenXR apps without the SDK.
- **Runtime performance hints without OVRPlugin** would have to come from Unity's OpenXR plugin (e.g. an XR_EXT_performance_settings feature). This is not verified here and should be checked in the package source before relying on it.
- **Quest Link:** a Link session runs the app on the PC, so on-device package commands (`app launch`, `perf capture --app`, `--verify`) don't apply to a Link run. metavr's value is for the Android APK. USB adb normally coexists with a Link cable session; Meta's docs did not confirm this here. As CLAUDE.md already notes, Link uses Multi Pass, so stereo verification needs the APK anyway.

### Gaps
- No Meta page found that addresses metavr together with Quest Link.
- `hz-xr-simulator-install-and-configure` was not opened, so whether the Meta XR Simulator works with a Unity OpenXR (no Core SDK) project is unconfirmed.

---

## 4. agentic-tools: the skill inventory, licence and NOTICE obligations, and which skills assume the Core SDK or URP

### Takeaway
The README's generated table lists **34 skills**, all `license: Apache-2.0` in their frontmatter. The repo LICENSE is Apache 2.0, and the README states "Copyright (c) 2026 Meta Platforms, Inc.". **There is no NOTICE file** (404). The `metavr` binary itself is under the proprietary "Meta Platform Technologies SDK License".

Only five skills are broadly useful for this project as-is or after a rewrite: hz-quest-verify-first, hz-vr-debug, hz-perfetto-debug, hz-simpleperf-debug and hz-immersive-designer. metavr-cli is useful as a reference. The Unity-specific skills mostly assume the Meta XR SDKs (OVR/ISDK/MRUK/Movement) and/or URP.

### Cited Findings
- Plugin facts:
  - The plugin is named `meta-vr`, version **2.0.0**, licence Apache-2.0. — [.claude-plugin/plugin.json](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/.claude-plugin/plugin.json) [OPENED]
  - The marketplace is also named `meta-vr`. — [.claude-plugin/marketplace.json](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/.claude-plugin/marketplace.json) [OPENED]
  - So the README's Claude Code install, `/plugin marketplace add meta-quest/agentic-tools` then `/plugin install meta-vr@meta-vr`, matches. — [README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
  - **Contradicted** by Meta's page, which says `/plugin install meta-vr@meta-quest`. — [Meta VR CLI in other tools](https://developers.meta.com/vr/llmstxt/essentials/metavr-other-tools.md) [OPENED]
- Other install routes: `gh skill install meta-quest/agentic-tools [skill] --agent claude-code --scope user`, `npx skills add meta-quest/agentic-tools`, `npx ctx7@latest skills install /meta-quest/agentic-tools …`. — [README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
- "PRs are not merged directly into this repo. Instead, they are pulled into a private fork … and then mirrored back." — [README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
- LICENSE is Apache License 2.0. NOTICE returned HTTP 404. — [LICENSE](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/LICENSE) [OPENED]
- **Skill list** (purposes paraphrased from each README description). Source for all rows: [README skills table](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]

| Skill | Purpose | Assumes Meta XR SDK / URP / non-Unity? | Use for this project |
|---|---|---|---|
| `metavr-cli` | Full CLI reference: install, commands, MCP mode, screenshots, perf | No | Reference |
| `hz-quest-verify-first` | Mandatory gate: verify Quest claims via `vr_docs_search` and the user's real devices before answering | No (its Unity route points to Core SDK skills) | **Rewrite** |
| `hz-vr-debug` | Logs, screenshots, crash/ANR/black-screen/frame-drop decision trees | No (some VrApi/OVR references) | **Rewrite** |
| `hz-perfetto-debug` | Perfetto capture and SQL analysis, frame targets, Unity markers | No | **Rewrite** |
| `hz-simpleperf-debug` | CPU-, memory- or I/O-bound classification and hotspots | No | Rewrite (small) |
| `hz-immersive-designer` | Comfort, interaction, spatial layout and accessibility review checklist | No | **Rewrite** |
| `hz-unity-meta-quest-ui` | World-space canvas, TMP, sizing; uses `unity command` CLI, `OVRQuickActionsAPI.AddOVRInteractionRig()`, ISDK `PointableCanvas` | **OVR + ISDK**, unity-cli | Lift the sizing tables only |
| `hz-unity-code-review` | Unity VR perf review; says "must use the Universal Render Pipeline (URP) … Built-in Render Pipeline is not recommended"; OVRInput/OVRHand | **URP + OVR** | Adapt only the parts that fit Built-in RP |
| `hz-unity-meta-core-sdk` | OVRManager, OVRCameraRig, passthrough, etc., via unity-cli | **Core SDK** | No |
| `hz-unity-meta-mixed-reality-utility-kit` | MRUK scene API | **MRUK/Core** | No |
| `hz-unity-meta-movement-sdk-retargeting`, `hz-unity-face-tracking` | Movement SDK | **Meta SDKs** | No |
| `hz-unity-passthrough-camera-access` | PCA camera frames | Meta PCA API | No |
| `hz-unity-platform-sdk`, `hz-platform-sdk`, `hz-psdk-integration` | Horizon Platform SDK (achievements, IAP, entitlements…) | Platform SDK | No |
| `hz-unity-sdk-upgrade`, `hz-api-upgrade` | Meta XR SDK version migration | Meta XR SDK | No |
| `hz-unity-device-readiness` | Audits OVRInput use and FoV for Meta VR Glasses | OVR/ISDK | Maybe the FoV/head-locked-UI idea |
| `hz-unity-project-analyzer` | Keeps `.agent-docs/` up to date | Unity, generic | Optional |
| `hz-unity-fbx-import`, `hz-unity-placement`, `hz-unity-tmp-resources` | FBX paths, bounds-based placement, TMP essentials | Generic Unity | Optional |
| `hz-xr-simulator-control`, `hz-xr-simulator-install-and-configure` | Meta XR Simulator via `metavr xrsim` | Simulator (Meta XR) | Unverified for OpenXR-only |
| `hz-new-project-creation` | Scaffolding per build path | — | No |
| `hz-store-submit` | Store readiness, assets, upload, tracking | — | Later (Phase 6) |
| `hz-store-pwa`, `hz-iwsdk-webxr` | WebXR/PWA | Web | No |
| `hz-spatial-sdk`, `hz-metavrx-layout-sdk`, `hz-metavrx-ui-set`, `hz-android-2d-porting` | Kotlin/Android paths | Android | No |
| `portal` | Meta Portal devices | — | No |

- hz-quest-verify-first's related-skills section names `hz-react-native-expo`, and `hz-immersive-designer` names `hz-panel-designer`. **Neither appears in the README table**, which suggests they are unpublished or gated. — [hz-quest-verify-first SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-quest-verify-first/SKILL.md) [OPENED]
- There is **no standalone VRC skill**. VRC/store checks sit in `hz-store-submit` and the (gated/undocumented) `metavr vrc-local` group (`store-listing-check, perf-check, perf-agent, renderdoc-agent, perfetto-agent`). — [README](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/README.md) [OPENED]
- Evidence for the URP/OVR column:
  - `hz-unity-code-review` contains 5 URP and 3 OVR references, quoted above. — [hz-unity-code-review SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-unity-code-review/SKILL.md) [OPENED]
  - `hz-unity-meta-quest-ui` uses `Oculus.Interaction.OVR.Editor.QuickActions` and `PointableCanvas`. — [hz-unity-meta-quest-ui SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-unity-meta-quest-ui/SKILL.md) [OPENED]

### Inferences
- **Apache-2.0 §4 obligations for project-owned rewrites that copy or adapt text:**
  - (a) ship a copy of the Apache 2.0 licence with the derived skill files (e.g. `LICENSE-APACHE` next to them, or an included reference)
  - (b) add a prominent notice in each modified file saying it was changed (e.g. "Adapted from meta-quest/agentic-tools skills/hz-vr-debug (Apache-2.0, © 2026 Meta Platforms, Inc.); modified")
  - (c) keep the copyright and attribution notices
  - (d) no NOTICE file needs carrying over, because none exists
  - Logging the source in `Assets/_sources/CREDITS.md`, or a skills credits file, fits the project's rules.
  - The same applies if only the structure, thresholds or checklists are reused without copying wording, though attribution is still good practice.
- **Do not vendor or redistribute the `metavr` binary.** It is under the proprietary Meta Platform Technologies SDK License. Have each machine install it.

### Gaps
- The text of the "Meta Platform Technologies SDK License" for the binary was not opened.
- Only the SKILL.md files of the skills listed in §5, plus hz-unity-meta-quest-ui, hz-unity-code-review, hz-simpleperf-debug and hz-xr-simulator-control, were downloaded. The other SDK assumptions are inferred from README descriptions.

---

## 5. What hz-vr-debug, hz-perfetto-debug, hz-quest-verify-first and hz-immersive-designer contain (enough to rewrite them)

### Takeaway
- hz-vr-debug is a command crib plus symptom decision trees.
- hz-perfetto-debug is a capture → validate → SQL analysis workflow with frame budgets and Unity-specific pitfalls.
- hz-quest-verify-first is a hard gate: classify the build path, verify with docs search, check the real devices, use `cli_help`, never guess.
- hz-immersive-designer is a design-review checklist with numeric pass/fail thresholds, several of which disagree with Meta's own design pages (see §7).

### Cited Findings

**hz-vr-debug** — [SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-vr-debug/SKILL.md) [OPENED]
- Prerequisites: metavr, a USB-C *data* cable, developer mode (turned on in the Horizon phone app), and accepting the "Allow USB debugging" prompt.
- Quick start: `device list` → `app list` → `log` → `capture screenshot`.
- Workflow:
  1. Connect and verify (`device list/info`; low battery can cause throttling).
  2. Identify the package.
  3. **Start `metavr adb logcat --follow` before reproducing.**
  4. Screenshot.
  5. Scan for `FATAL EXCEPTION`, `native crash`/`SIGABRT`/`SIGSEGV`, `ANR`, `OOM`/`OutOfMemoryError`.
  6. Iterate: `app stop` → `app launch` → `log --tag Unity --level W`.
- **Decision trees.**
  - *Crash on launch:*
    - "Activity not found" means a wrong package.
    - `ClassNotFoundException` points to the ABI; check `getprop ro.product.cpu.abi` is `arm64-v8a`.
    - `SecurityException` means a missing manifest permission.
    - A native crash in libunity.so suggests an engine/SDK mismatch.
    - Use `logcat --buffer crash` for tombstones (`addr2line`/`ndk-stack`).
    - If nothing shows, check `ActivityManager` W for "Force stopping"/"Process died" (the OOM killer).
  - *ANR/freeze:* "Input dispatching timed out" means the main thread is blocked. Dump stacks with `shell kill -3 <pid>` and pull `/data/anr/traces.txt`. Check whether render-loop FPS lines (VrApi) stop. A battery temperature above 40 °C suggests thermal.
  - *Black screen:*
    - `shell pidof <pkg>` empty means a silent crash.
    - No VrApi output means the XR session never started.
    - Shader warmup can cause seconds of black screen, so prewarm.
    - Check `Unity` E for Vulkan/GLES errors. "Vulkan is preferred on Quest 3."
  - *Frame drops:*
    - Check FPS via `logcat --tag VrApi | grep FPS`.
    - GPU time above **13.8 ms (72 Hz) / 11.1 ms (90 Hz)** means GPU-bound.
    - Periodic drops: look for GC (`--regex "GC_|clamp"`), `ThermalService` W, or synchronous asset loads.
    - Scene-specific: more than 100 draw calls, unculled geometry, expensive shaders, overdraw, uncompressed textures.
  - *Tracking:* hand tracking needs the `com.oculus.permission.HAND_TRACKING` manifest permission, and `com.oculus.handtracking.frequency` HIGH if needed. Check lighting and occlusion (the camera FOV is about 110°).
  - *Audio:* check the output device, FMOD/Wwise initialisation, buffer underruns from CPU overload, and the listener on the head.
- **Gotchas:**
  - The logcat ring buffer evicts fast.
  - Charge-only cables don't carry data.
  - Wi-Fi adb drops when the device sleeps.
  - Release (non-debuggable) builds suppress logs.
  - Unity uses the tags `Unity`, `il2cpp` and `mono`.
  - The OVR Metrics overlay can interfere with rendering or input, so disable it before filing bugs.
- Common permissions: HAND_TRACKING, `com.oculus.permission.USE_SCENE`, RECORD_AUDIO, CAMERA.
- References: logcat-filtering.md, screenshots-video.md, common-issues.md.

**hz-perfetto-debug** — [SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/SKILL.md) [OPENED]
- Frame budgets: 120 Hz = 8.3 ms, 90 Hz = 11.1 ms, 72 Hz = 13.9 ms (the default), and 60 Hz = 16.7 ms (media only). "Stale frames above 10% … serious."
- Workflow: `perf capture` (auto-detects the foreground app; CPU scheduling and GPU metrics on by default; add `--gpu-render-stage` and `--xr-runtime`) → `perf traces` → `perf load` → `perf context` → `perf query <id> "<SQL>"` → `perf thread-state <id> <utid>` → `perf gpu-counters` (needs at least 20 frames).
- **Detailed steps:**
  1. Validate the trace: at least 2 s (ideally 3–5 s) and thousands of slices. Fewer than 1000 slices or under 1 s means recapture.
  2. Find the app process (exclude `com.oculus%`, `/system%`, `com.android%`).
  3. Identify the engine by markers (Unity: `PlayerLoop`, `UnityMain`, `PhaseSync`, `PostLateUpdate.FinishRendering`).
  4. Find the key threads: UnityMain, UnityGfx, GPU completion, Job.Worker.
  5. Find frame boundaries (Unity `PlayerLoop`; OpenXR `xrWaitFrame`→`xrEndFrame`).
  6. Find the most expensive functions per thread (SQL `GROUP BY name ORDER BY total_ms`).
  7. Find high-frequency calls (`dur<100µs`, `calls>1000`).
  8. Analyse GPU render passes.
- **Targets table:**

  | Metric | Target | Warning | Critical |
  |---|---|---|---|
  | Frame time at 90 Hz | <11.1 ms | — | >16.7 ms |
  | Stale frames | <5% | >10% | >25% |
  | Main thread | <80% of budget | — | >95% |
  | GPU | <85% | — | >95% |
  | Frame std dev | <1 ms | >2 ms | >4 ms |
  | Draw calls | <100 | >200 | >500 |

- **Pitfalls:**
  - Do NOT flag PhaseSync or `xrWaitFrame` idle time; 1–4 ms is normal.
  - Join on `utid`/`upid`, not `tid`/`pid`.
  - Timestamps are in nanoseconds.
  - Names may be truncated (`UnityMai`).
  - Counters are instantaneous samples.
  - `surface#0` passes need correlating with resolution and MSAA.
  - Two render passes per frame suggests multi-pass.
  - High SetPass counts mean batching failures.
  - IL2CPP shows mangled names.
- Capture-duration guide: frame timing 2–5 s, stutter 5–10 s, thermal 30–60 s, startup 10–20 s; traces over 10 s are 100 MB+. — [references/capturing-traces.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/references/capturing-traces.md) [OPENED]
- Frame-timing reference:
  - Unity markers: `PlayerLoop`, `Update`, `LateUpdate`, `PostLateUpdate.FinishRendering`, `PhaseSync`, `Gfx.WaitForPresent`, `Camera.Render`, `RenderPipelineManager.DoRenderLoop` (SRP/URP only), `BatchRenderer.Flush`.
  - App render time is `xrBeginFrame`→`xrEndFrame`.
  - SQL classifies frames as DROPPED (>11.1 ms), SEVERE (>13.9 ms) or CRITICAL (>16.7 ms).
  - Source: [references/frame-timing.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/references/frame-timing.md) [OPENED]

**hz-quest-verify-first** — [SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-quest-verify-first/SKILL.md) [OPENED]
- "This skill is a hard gate."
- Triggers:
  - The topic is Quest/Horizon OS/OpenXR on Quest, hands, passthrough or anchors.
  - The repo has `com.meta.xr.*`, `com.oculus.*` or `.meta` files.
  - Any Meta SDK API or manifest entitlement is about to be recommended.
  - Store or VRC questions.
  - Writing adb commands.
  - Claims about what is installed on the device.
- **Flow:**
  1. Classify the build path (Spatial SDK > Unity > Unreal > Native OpenXR > WebXR > Standard Android) and route to the matching skills.
  2. `vr_docs_search(query, scope, mode="verify")`, or `metavr docs search`. For exact wording use `vr_docs_get_page` / `metavr docs fetch`: "**Never paraphrase a truncated snippet when correctness matters.**"
  3. Check the real environment: `device(action="list")` "ALWAYS start here", then `device info`, `app list/info`, `run(["config","show"])`.
  4. `cli_help(topic)` / `metavr --markdown-help`: "Do not invent flags."
- Failure modes it targets:
  - Deprecated OVR APIs that compile but do nothing.
  - Manifest entitlements that get rejected.
  - Guessed package names.
  - Stale Unity menu paths.
  - Renamed Spatial SDK classes.
  - Passthrough/anchor setup changes.
  - **OpenXR extensions listed but unsupported on Quest's runtime.**
  - Targeting the wrong device.
  - Stale store-policy claims.
- Anti-patterns: answering from memory; using adb without `device list`; searching the open web when the Meta docs are one call away.
- Presentation: cite with a "verified just now via vr_docs_search" note and give the canonical URL.
- Fallback: if MCP is absent, use the CLI and tell the user once about `metavr mcp install`.

**hz-immersive-designer** — [SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-immersive-designer/SKILL.md) [OPENED]
- Principles: comfort first, presence, intuitive interaction, accessibility.
- **Checklist thresholds:**
  - **Locomotion:** snap turn by default, plus teleport and vignette; no camera movement without user input; stable horizon; at least 72 Hz (90 Hz recommended on Quest 3, 120 Hz for fast content); breaks every 20–30 min; smooth locomotion ≤1.4 m/s without vignette and >3 m/s only with aggressive FOV restriction; snap turn 30–45°; smooth turn 60–90°/s.
  - **Viewing:**
    - Primary UI at **1.0–2.0 m**.
    - **Text ≥1.0° of arc**, about **17.5 mm at 1 m**.
    - Critical content within **30°** of centre gaze; 55° is the limit of comfortable neck rotation.
    - Nothing closer than **0.5 m**.
    - Curve panels wider than 0.6 m.
    - Panels ≤50° wide (about 1.4 m at 1.5 m).
  - **Interaction:**
    - Targets **≥48×48 mm for ray, ≥64×64 mm for hand poke/pinch**.
    - Hover, press and release states.
    - Haptic pulse 0.1–0.3 s.
    - Undo for destructive actions.
    - Direct grab within **0.3–0.8 m**; ray or distance grab beyond that.
  - **Feedback:** spatial audio within 15° of its visual source; loading states shown.
  - **Accessibility:** seated reach about a 0.6 m radius; one-handed use; don't rely on colour alone; contrast ≥4.5:1; captions; comfort modes; adjustable text.
  - **MR:** plausible blending, respect the boundary, anchor drift ≤1–2 cm.
- Gotchas:
  - Text too small ("validate on device, not in editor").
  - UI at 0.3–0.5 m.
  - Smooth locomotion with no options (30–40% of users get sick).
  - Seated users ignored.
  - Colour-only feedback (about 8% of males).
  - **Head-locked HUD (use world- or body-locked UI with lag).**
  - Audio cues with no visual equivalent.
  - No LOD beyond 20 m.
- Review order: comfort → interaction → layout → accessibility → the full session → prioritise by severity.
- Reference: spatial-layout.md gives depth zones. <0.5 m: avoid. 0.5–1.0 m: held objects. **1.0–2.0 m: UI (1.2–1.5 m is the sweet spot)**. 2–5 m: mid. >5 m: environment. It also says body text should be about **1.5°** (about 4 cm character height at 1.5 m). — [references/spatial-layout.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-immersive-designer/references/spatial-layout.md) [OPENED]

### Inferences
- **Rewrite hz-vr-debug for this project:**
  - Replace generic package examples with `com.jdmaxilius.cosmicsimulationxr`.
  - Add the IL2CPP tag `il2cpp`.
  - Drop the Unreal, FMOD and Spatial branches.
  - Treat "VrApi FPS lines" as possibly absent on an OpenXR app and verify on device; use OVR Metrics or Perfetto `xrEndFrame` instead.
  - Add a stereo check, since the one-eye-broken failure is invisible on Link (see CLAUDE.md).
- **Rewrite hz-perfetto-debug for this project:**
  - Drop the `RenderPipelineManager.DoRenderLoop` expectation, which is SRP-only; this project is Built-in RP.
  - Expect a single SPI pass per eye pair on Android.
  - Use `--mode vr` and `analyze-trace --focus frames`.
  - Remove Unreal.
- **Rewrite hz-quest-verify-first for this project:**
  - Fix the build path as "Unity + OpenXR, no Meta XR SDK".
  - Forbid recommending `OVR*`/`com.meta.xr.*` APIs unless the decision log changes.
  - Keep the docs-verify and `device list` gates.
- **Rewrite hz-immersive-designer for this project:** keep the checklist, but resolve the conflicts listed in §7 in favour of Meta's design pages, plus project-specific rules (desktop mouse equivalents, passthrough MR).

### Gaps
- The skills' supporting references were not all read: hz-vr-debug common-issues.md; hz-perfetto-debug analyzing-traces.md, gpu-analysis.md and sql-queries.md; hz-immersive-designer accessibility.md (comfort-guidelines.md and interaction-patterns.md were downloaded but not quoted). The rewrite agent should fetch them if it wants the SQL library.

---

## 6. Performance workflow on Quest 3: OVR Metrics, Perfetto, RenderDoc, frame targets, CPU/GPU levels, thermal, and the VRC wording

### Takeaway
The store floor is VRC.Quest.Performance.1:
- interactive apps at **72/80/90/96/100/120 Hz**
- rendering at **≥60 fps**, or **half the refresh rate with Application SpaceWarp** (motion vectors required)
- exemptions for loading screens and fades, and for streaming or recording
- tested with OVR Metrics over the length of the content or 45 minutes, whichever is shorter

The thermal-throttling VRC (Performance.2) was retired in 2024. Meta's recommended loop is OVR Metrics (HUD/CSV) → Perfetto (via MVDH or `metavr perf`) → simpleperf and RenderDoc Meta Fork for depth.

**Quest 3 passthrough caps the CPU at level 3 and the GPU at level 2**, and **a USB connection enables a charging boost that inflates clocks during profiling**. Both matter for this passthrough app.

### Cited Findings
- **VRC.Quest.Performance.1** (last_updated 2026-11-25), quoted:
  - "The app must run at an allowed refresh rate and maintain a rendering rate (fps) of at least 60 fps."
  - "Interactive applications must use a refresh rate of 72 Hz, 80 Hz, 90 Hz, 96 Hz, 100 Hz or 120 Hz. (96 Hz, 100 Hz, and 120 Hz not available on all devices)."
  - "Media applications may use a refresh of 60 Hz on devices that support 60 Hz."
  - Required for immersive apps, recommended for panel apps.
  - Exceptions: loading screens or full-screen fades. "Slightly lower" rate while streaming or recording. AppSW: "a rendering rate (fps) of half the refresh rate (such as … 36 fps for 72 Hz)", provided the app generates motion vectors.
  - Test steps: "Use the app for the length of the content or 45 minutes, whichever is shorter. Launch the OVR Metrics tool and select the log file … Observe the FPS graph to determine if extended periods of rendering rate below 60 fps are present."
  - The transcript adds: "we recommend your app performs at 72 frames per second or better", and "We always have this tool running when we're testing."
  - Revision history: 96/100 Hz added 2025-10-22, loading/fade exemption 2025-09-02, 120 Hz 2024-10-29, floor lowered to 60 fps 2024-08-07.
  - Source: [VRC.Quest.Performance.1](https://developers.meta.com/horizon/resources/vrc-quest-performance-1.md) [OPENED]
- **VRC.Quest.Performance.2** is retired: "2024-10-16: VRC retired. Apps are no longer run for 45 minutes to test for thermal throttling events." — [VRC.Quest.Performance.2](https://developers.meta.com/horizon/resources/vrc-quest-performance-2.md) [OPENED]
- **Meta's Unity perf page:**
  - "Interactive applications must achieve a minimum of 72 FPS." This is **stricter than the VRC's 60 fps floor**; treat the VRC as the store rule and 72 as the target.
  - Quest 3/3S draw calls: **200–300 busy / 400–600 medium / 700–1000 light simulation**.
  - Quest 3/3S triangles: **1.3m–1.8m**.
  - Tiled-GPU notes: triangles spanning tiles cost more; keep position data in its own vertex stream.
  - Source: [Unity performance (Meta)](https://developers.meta.com/horizon/documentation/unity/unity-perf.md) [OPENED]
  - This **contradicts** hz-perfetto-debug's "<100 target, >200 warning, >500 critical" draw-call bands. — [hz-perfetto-debug](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/SKILL.md) [OPENED]
- **OVR Metrics Tool** (last_updated 2026-11-25):
  - Install it from the Horizon Store. **"Install OVR Metrics Tool before launching the app you want to monitor"**; installing while the app runs force-closes the app.
  - Launch: `adb shell am start omms://app`.
  - Report (CSV) mode: `adb shell am broadcast -n com.oculus.ovrmonitormetricsservice/.SettingsBroadcastReceiver -a com.oculus.ovrmonitormetricsservice.ENABLE_CSV`. CSVs land in `/sdcard/Android/data/com.oculus.ovrmonitormetricsservice/files/CapturedMetrics/`.
  - HUD: `…ENABLE_OVERLAY`, with optional `--eb headlocked`, `--ef pitch|yaw|scale|distance`. `ENABLE_GRAPH|ENABLE_STAT --es stat <name>` toggles individual metrics, e.g. `average_frame_rate`, `cpu_level`, `gpu_level`, `gpu_frequency_MHz`, `battery_temperature_celcius`, `display_refresh_rate`.
  - The Basic preset covers battery, CPU and GPU level, average FPS, stale frames, CPU and GPU utilisation, and app GPU time. Advanced adds foveation, early frames, eye-buffer size, Timewarp GPU time, VrShell+Boundary GPU time, SpaceWarp FPS and max consecutive stale frames.
  - The extra GPU stats need `ovrgpuprofiler`.
  - Source: [OVR Metrics Tool](https://developers.meta.com/horizon/documentation/unity/ts-ovrmetricstool.md) [OPENED]
- **Perfetto for Unity (MVDH):**
  - The engine emits only ATrace, so add the package to ATrace Apps.
  - Use a Development Build so `ProfilerMarker`s show.
  - Enable GPU Render Stage Trace and "high precision" for per-surface GPU work.
  - Callstack sampling (`traced_perf`, v51+) produces flame graphs.
  - Source: [Perfetto guide for Unity](https://developers.meta.com/horizon/documentation/unity/ts-perfettoguide.md) [OPENED]
  - The metavr equivalents are `perf capture --mode vr|gpu|custom --gpu-render-stage --xr-runtime` and `analyze-trace`. — [Profile and debug performance](https://developers.meta.com/vr/llmstxt/essentials/metavr-performance.md) [OPENED]
- **RenderDoc Meta Fork:**
  - Tile Timeline (render stages per tile).
  - Performance Counter Viewer (up to 48 metrics per draw).
  - Vulkan shader stats via `KHR_pipeline_executable_properties`.
  - Vulkan validation.
  - Quest 3 is XR2 Gen 2; requires Horizon OS v207+ and development builds.
  - Source: [RenderDoc Meta Fork](https://developers.meta.com/horizon/documentation/unity/ts-renderdoc-for-oculus.md) [OPENED]
- **CPU/GPU levels:**
  - Choose "the lowest CPU and GPU levels that allow your application to run consistently at its target frame rate."
  - Levels by ProcessorPerformanceLevel:

    | Level | CPU | GPU |
    |---|---|---|
    | PowerSavings | 0–4 | 0–4 |
    | SustainedLow | 2–4 | 1–4 |
    | SustainedHigh (the default) | 4 | 3–5 |
    | Boost | 4 to device max | 3–5 |

  - **Quest 3/3S runtime caps:**
    - "Passthrough is on … CPU capped at level 3, GPU capped at level 2."
    - Passthrough with the boundary visible raises the GPU cap to 3.
    - **USB/AC power with charging boost raises the GPU ceiling to 640 MHz and the CPU ceiling to 2.21 GHz, and "The reported level does not change."**
    - Thermal throttling lowers ceilings, disables the charging boost and the CPU Boost hint, and under severe throttling drops the maximum by one level.
    - Hand tracking does not change limits.
  - Disable the charging boost while cabled with `adb shell setprop debug.crcs.disable_charging_boost 1` (clear with `""`).
  - Profile using the OVR Metrics Tool, MVDH Performance Analyzer, or VrApi log stats.
  - Source: [CPU and GPU levels](https://developers.meta.com/horizon/documentation/unity/os-cpu-gpu-levels.md) [OPENED]
- **Thermal:** "A typical manifestation is poor app performance after ten minutes of play. If you filter logcat output for 'thermal', you will see various notifications." — [Power management (native)](https://developers.meta.com/horizon/documentation/native/android/mobile-power-overview.md) [OPENED]
  - hz-vr-debug suggests `metavr adb logcat --tag ThermalService --level W` and a battery temperature above 40 °C as a warning. — [hz-vr-debug](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-vr-debug/SKILL.md) [OPENED]
- **Frame budgets** (from the agentic skill): 72 Hz = 13.9 ms, 90 Hz = 11.1 ms, 120 Hz = 8.3 ms. Missing a deadline means a stale frame or reprojection. PhaseSync is normal idle time. — [hz-perfetto-debug](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-perfetto-debug/SKILL.md) [OPENED]

### Inferences
- **Suggested on-device perf pass for this app (terminal session):**
  1. Install OVR Metrics once.
  2. Disable the charging boost, or unplug and use Wi-Fi adb.
  3. `metavr app launch … --cold-start --wait-for-idle --verify`.
  4. Enable the OVR Metrics CSV and HUD via broadcast.
  5. Run the guided tour.
  6. `metavr perf capture --app com.jdmaxilius.cosmicsimulationxr --mode vr --duration 10000 -o <scene>`.
  7. `metavr perf analyze-trace <scene> --focus frames --report-out`.
  8. Pull the CSV with `metavr files pull …CapturedMetrics/`.
  9. Compare before and after with `metavr perf compare`.
- **Budget planning** should assume passthrough-capped clocks (CPU 3, GPU 2) on Quest 3. Profiling while cabled without disabling the charging boost will flatter GPU numbers.
- **Target 72 Hz** (13.9 ms) first, as both Meta perf pages and the immersive skill call it the minimum or default. Treat 90 Hz as a stretch goal. The VRC 60 fps floor is the hard store line.

### Gaps
- How Unity OpenXR (without OVRPlugin) chooses the display refresh rate and sets performance-level hints was not verified in Meta docs.
- Whether VrApi logcat FPS lines appear for an OpenXR-runtime Unity app on current Horizon OS is unverified.
- The OVR Metrics "Definition guide" (`ts-ovrstats`) and best-practices pages were not opened.

---

## 7. Comfort and UX guidance for world-space UI (from hz-immersive-designer and Meta's hands and MR design guidelines)

### Takeaway
Meta's own design pages put interactive 2D content much closer than the agentic skill does:
- about **45 cm for direct hand interaction**
- about **70 cm when both hands and controllers are supported**, with grab/move affordances
- about **1 m, slightly below line of sight**, for indirect or ray use, with angular scaling as content moves away

The skill's 1.0–2.0 m UI zone and the Unity-UI skill's 1.5–3 m range suit far, ray-driven panels. Hands guidance stresses neutral posture, no sustained hands-above-heart, rest periods, poke when near and ray when far, and visual and audio feedback in place of touch.

### Cited Findings
- **Meta MR design guidelines** (last_updated 2025-10-07):
  - "We recommend placing objects at a roughly 1 meter distance slightly below the user's line of sight."
  - "Do not place virtual objects behind walls, or other physical objects."
  - "Place the window at around 45 cm away from the user for optimal direct hand interaction … the window can be placed around 1 meter from the user" for indirect use. "If an app supports both hand and controllers, display it around 70 cm from the user and provide a manipulation UI that allows the user to grab, move, and place the window."
  - "Angular scaling could be applied to the window which can automatically scale up or down depending on the distance from the user, to keep the legibility and target size."
  - "Design support for ray-casting from hands."
  - "Provide an animation, video, or mirror to assist visual learning" of gestures. Terminology: "selecting something with hands is typically a pinch from distance, and a grab or press close up."
  - Source: [MR design guidelines](https://developers.meta.com/horizon/design/mr-design-guideline.md) [OPENED]
- **Meta hands design** (last_updated 2026-09-14):
  - "Users should be able to interact with the system while keeping the arms close to the body and the elbows in line with the hips."
  - Interaction types: Ray, Gaze plus pinch, Poke, Grab, and poses.
  - Source: [Hands](https://developers.meta.com/horizon/design/hands.md) [OPENED]
- **Meta hands best practices** (2026-09-14):
  - Design hands-first rather than adapting a controller design.
  - "Push buttons, if they are close, and only resort to raycast, if it is farther away."
  - Use a clean index–thumb pinch.
  - Visual rays and audio cues give feedback "when physical touch is absent".
  - "Incorporate rest periods … Avoid time-based or reflex-heavy events … Avoid requiring hands to be held above heart level or excessive reaching."
  - Source: [Hands best practices](https://developers.meta.com/horizon/design/hands-best-practices.md) [OPENED]
- **hz-immersive-designer thresholds** (see §5):
  - UI at 1.0–2.0 m; nothing nearer than 0.5 m.
  - Text ≥1° (17.5 mm at 1 m).
  - Critical content within 30°; panels ≤50° wide; curve panels over 0.6 m.
  - Targets ≥48 mm (ray) and ≥64 mm (hand).
  - Direct grab within 0.3–0.8 m.
  - No head-locked HUD; contrast ≥4.5:1; seated reach 0.6 m.
  - Source: [hz-immersive-designer](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-immersive-designer/SKILL.md) [OPENED]
  - Its spatial-layout reference gives 1.2–1.5 m as the sweet spot and 1.5° body text. — [spatial-layout.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-immersive-designer/references/spatial-layout.md) [OPENED]
- **hz-unity-meta-quest-ui:**
  - World Space canvases only; scale 0.001 (1 unit = 1 mm); remove CanvasScaler.
  - "Place 1.5-3m from user. Never closer than 0.5m. Max 5m."
  - Children at scale 1 and z = 0.
  - Minimum element sizes: standard button 30×12 cm, toggle 12×12 cm.
  - At least 5 cm spacing.
  - Minimum TMP font: 32 pt at 1.5 m, 36 at 2 m, 40 at 2.5 m, 48 at 3 m (at 0.001 scale).
  - No auto-size and no legacy Text.
  - Off-white rather than pure white; contrast ≥4.5:1, preferably 7:1.
  - Opaque backgrounds are cheaper than transparent ones.
  - Source: [hz-unity-meta-quest-ui SKILL.md](https://raw.githubusercontent.com/meta-quest/agentic-tools/main/skills/hz-unity-meta-quest-ui/SKILL.md) [OPENED]
- **OVR Metrics HUD:** "Lock Overlay To Head is enabled by default. Disabling this … can be unpredictable and is not recommended." This concerns a system debug overlay, not app UI. — [OVR Metrics Tool](https://developers.meta.com/horizon/documentation/unity/ts-ovrmetricstool.md) [OPENED]

### Inferences
- **Checklist for this app's world-space cards and dock** (combines the above; check numbers on device):
  - **Placement.** Hand-poked panels (the dock, hint cards) at about 0.45–0.7 m, slightly below eye level, with elbows-at-hips reach. Info cards read at a distance (e.g. `PlanetInfoCard`) at about 1 m or more, ray-targetable, with distance-based angular scaling. Nothing nearer than 0.5 m except poke targets; Meta's own 45 cm guidance shows poke UI is exempt from the 0.5 m rule.
  - **No head-locked UI.** Use body-locked UI with lazy follow.
  - **Text.** At least 1° of arc; prefer about 1.5° for body text.
  - **Targets.** At least 64 mm for hand poke/pinch and 48 mm for ray; at least 5 cm gaps.
  - **Feedback.** Hover, press and release states on every interactive element, plus an audio cue in place of haptics, since hands give no haptic feedback.
  - **Posture.** No sustained raised-hand interactions. No time-pressure interactions.
  - **Content.** Show gestures with a demo animation (the project's hint cards). Keep content in front of physical surfaces (MR). Contrast ≥4.5:1 and don't rely on colour alone.
  - **Desktop parity.** Every hand action keeps a mouse equivalent (a project rule).
- **Resolve the skill conflicts** (1.0° vs 1.5° text; 1.0–2.0 m vs 1.5–3 m vs 45–100 cm placement) explicitly in the project-owned skill. Cite Meta's design pages as the more authoritative and more recent source, and tag the agentic-skill numbers as heuristics.

### Gaps
- Meta's touch/poke and ray-casting usage pages (`/design/raycasting_usage/`, `/design/touch_usage/`) and the text/typography page were not opened; `design/text-fonts.md` returned an empty response. So Meta's official minimum font and target sizes are not in these notes. The agentic-skill numbers above are Meta-authored skills, not official design-guideline text.
