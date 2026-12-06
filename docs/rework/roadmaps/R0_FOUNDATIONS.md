# R0 · Foundations: agent tooling and governance

**Goal.** Give the agent crew correct rules, project-owned skills, safe permissions and real eyes on the editor and the headset,
before any code is restructured. **Why first:** every later roadmap is executed by agents; wrong guidance or blind tooling
multiplies errors (research: agents default to `UnityEngine.Input`, assume URP, and cannot see the Quest image today).

| | |
|---|---|
| Lead | AI engineer (cloud) · terminal operator for P3/P4 |
| Depends on | G0 (owner approves the programme and the skill-intake rule) |
| Unlocks | R1-P2 (scenario harness on the Unity CLI), R2-P1 (device baseline over metavr), every roadmap's agent work |
| Exit gate | **G1 Tooling ready** |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Rules, permissions, hooks | CC | M | G0 |
| P2 | Project skills | CC | M | P1 |
| P3 | Device bridge (metavr) | TERM + CC | S | P1 |
| P4 | Editor bridge (Unity CLI) | TERM + CC | M | P1 |

### P1 · Rules, permissions, hooks
- **R0-P1-01 [CC] Canonical `AGENTS.md`.** Move the binding rules from `CLAUDE.md` into `AGENTS.md` (critical rules in the first
  screen, under 32 KiB); `CLAUDE.md` becomes `@AGENTS.md` + Claude-only notes. *Why:* Codex reads `AGENTS.md`; Claude Code reads
  `CLAUDE.md` only; after compaction only the top of a file reliably survives.
- **R0-P1-02 [CC] Fix agent drift.** `unity-editor.md` (stop recreating the relay client), `unity-code.md` (`GetEntityId` rule),
  `tools/mcp/README.md` §4 (old walk). Add `quest-operator.md` (terminal-only, metavr, read-only by default).
- **R0-P1-03 [CC] `.claude/settings.json`.** Deny: force push, edits under `ProjectSettings/` outside platform tickets. Ask:
  device-mutating metavr commands (`app install`, `shell`, `vrruntime set`, `files push`). Allow: read-only metavr (`vr_docs_*`,
  `cli_help`, `device list`, `log`), `tools/checks/*`. (An unpinned `npx -y` cannot be expressed as a permission glob: a hook in
  P1-04 rejects it.)
- **R0-P1-04 [CC] Hooks.** `PreToolUse` on Edit/Write of `*.cs`: block `UnityEngine.Input`, `GetInstanceID`, `CompilePlayerScripts`
  in code (comments and strings skipped); new `FindObjectOfType`/singletons are left to the R1 budget ratchet, since 77 sites exist
  today. `PreToolUse` on Bash: reject `npx -y <pkg>` without an `@version`. `PreToolUse` on `Agent` with `subagent_type: unity-editor`: take
  `.claude/locks/editor.lock`; `SubagentStop`: release; `SessionStart`: clear stale locks. Scripts in bash with a PowerShell twin
  (the terminal runs Windows).
- **R0-P1-05 [CC] Skill-intake decision (D-017).** No live install of third-party skills/plugins; read at a pinned 40-char commit,
  rewrite in our words, record source + commit + licence in `CREDITS.md`; Apache-2.0 sources keep the copyright line and a
  "modified" note; Unity Companion License material (e.g. XRI sample files) is used inside this Unity project under its licence,
  never rewritten into our own code or redistributed outside it; Meta proprietary packages are used, not copied. Exceptions to
  "no live install": Meta `metavr` and Unity's own CLI skills (first-party vendor tools, pinned).
- **Exit:** FX-GOV-01..04 pass (hooks block a seeded bad edit; settings deny a force push; lock prevents a second editor agent;
  `AGENTS.md` imported).

### P2 · Project skills (rewritten, version-stamped)
Each skill: portable frontmatter only (`name`, `description`, `license`, `compatibility`, `metadata`), `SKILL.md` < 500 lines,
details in `references/`, description written third-person with trigger keywords first, `compatibility: Unity 6000.6.0f1 ·
OpenXR 1.18 · XRI 3.6 · BiRP`. One canonical copy in `.agents/skills/`; `.claude/skills/` generated; a check fails on drift.

| Ticket | Skill | Built from |
|---|---|---|
| R0-P2-01 | `skill-intake` | D-017, skill security research |
| R0-P2-02 | `birp-openxr-guardrails` | CLAUDE.md stack rules, `SHADER_STEREO_AUDIT.md`, research on URP-only features |
| R0-P2-03 | `unity-verification-ladder` | Unity CLI docs, `chongdashu/unreal-5.9-skill` pattern, existing `smoke.cs` |
| R0-P2-04 | `stereo-shader-check` | Unity SPI manual, audit, one-eye-at-a-time device check (metavr screenshots composite both eyes) |
| R0-P2-05 | `quest-device-run` | Meta `hz-vr-debug`, `hz-quest-verify-first`, metavr CLI reference |
| R0-P2-06 | `quest-perf-budget` | Meta `hz-perfetto-debug`, `hz-simpleperf-debug`, VRC Performance.1, Unity perf page |
| R0-P2-07 | `xr-ui-stack` | `03_UIUX_SPEC.md`, `ue5-ui-architecture` layer pattern |
| R0-P2-08 | `immersive-ux-review` | Meta `hz-immersive-designer`, hands and MR guidelines |
| R0-P2-09 | evals | each skill: 3 prompts, run with and without the skill in a fresh session; keep only skills that change outcomes (the research proposed six; nine are drafted here and the evals decide which survive) |

### P3 · Device bridge (metavr)
- **R0-P3-01 [TERM]** Install `metavr` 1.11.0 pinned (native Windows installer, then `metavr update --version 1.11.0`, or
  `npm i -g @meta-quest/metavr@1.11.0`); never `metavr init` in the repo and never an unpinned `npx -y metavr`. Register the MCP
  server in **local scope only** (never a committed `.mcp.json`: cloud sessions connect committed servers without asking) with
  `metavr mcp install claude-code --execute --name metavr`, run **by the owner by hand** (agents are denied `metavr mcp install`
  in settings), after a `--dry-run` review (its output has not been seen yet; if it
  does not do what is expected, register directly with `claude mcp add --scope local` pointing at the pinned binary); run it
  with `--no-telemetry`.
- **R0-P3-02 [TERM]** Smoke: `device list`, cold launch `com.jdmaxilius.cosmicsimulationxr` with verify, Unity logcat filter,
  `capture screenshot`, `perf capture --mode vr`; set `setprop debug.crcs.disable_charging_boost 1` for any measurement.
- **R0-P3-03 [CC]** `tools/quest/` wrappers + `quest-device-run` skill references the exact commands that worked.
- **Exit:** FX-DEV-01 (screenshot of the running app saved to `docs/release/runs/`), FX-DEV-02 (Perfetto trace captured).

### P4 · Editor bridge (Unity CLI)
- **R0-P4-01 [TERM]** Install Unity CLI 1.3.x; `unity pipeline install` (adds `com.unity.pipeline`); keep the relay until parity.
- **R0-P4-02 [TERM]** Parity spike on 6000.6: `unity recompile` exit codes, `editor.playmode start/stop` + frame-count wait,
  `command script run --file`, `console get --since`, `capture game_view`; document what still blocks (modal dialogs, Safe Mode).
- **R0-P4-03 [CC]** Rewrite `tools/mcp/*` as `tools/unity/*` (recompile, play, run-check, capture) on CLI commands; shell commands
  preferred over the CLI's MCP mode (Unity's own guidance).
- **R0-P4-04 [TERM]** After parity: remove the relay registration and `com.unity.ai.assistant` (pre-release, deprecated).
- **Exit:** FX-DEV-03 (game-view capture of each build scene via CLI), FX-DEV-04 (compile error reported with exit code 6).

## Risks
- Unity CLI on 6000.6 not explicitly tested by Unity → keep the relay until P4-02 passes.
- metavr MCP `run` tool reaches every subcommand → permissions by Bash rules, not MCP tool names.
- Plugin-packaged sub-agents ignore `mcpServers`/`hooks` → keep the crew as project agents, not a plugin.
