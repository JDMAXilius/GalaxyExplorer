# Cosmic Simulation XR — Claude Code guide

@AGENTS.md

The rules above are canonical for every agent. This file adds only what is specific to Claude Code.

## The crew (`.claude/agents/`)

Work is dispatched to specialists rather than done one file at a time. For anything spanning more than one ticket or track, hand
the goal to **`orchestrator`** and let it plan waves.

| Agent | Owns |
|---|---|
| `orchestrator` | Plans a wave from the backlog and the rework roadmaps, and dispatches the rest in parallel |
| `unity-code` | C# runtime and editor scripts — the [CC] track |
| `unity-editor` | The live editor through the editor bridge — the [TERM] track |
| `quest-operator` | The Quest 3 over `metavr`/adb: installs, launches, logs, screenshots, performance captures — [TERM] |
| `scene-builder` | The content of an experience: bodies, orbits, labels, overlays |
| `ui-figma` | Figma design and the export pipeline into `Assets/ui/` |
| `asset-smith` | Imagery, textures, audio, and the credits log |
| `verifier` | Adversarial review of a diff before it is committed |
| `scribe` | Backlog notes, docs, decisions, commit messages |

Two rules: **only one `unity-editor` at a time** (a `PreToolUse` hook takes a lock in `.claude/locks/` and a `SubagentStop` hook
releases it), and **run `verifier` over the combined diff** before committing a wave. Everything else parallelises; dispatch a
wave as several `Agent` calls in one message. Keep the crew as project agents, not a plugin: plugin agents ignore `hooks` and
`mcpServers`.

## Settings and hooks (`.claude/settings.json`, `.claude/hooks/guard.mjs`)

- Hooks run with Node (`node .claude/hooks/guard.mjs <mode>`), so they work in the cloud and on the Windows terminal alike.
- `PreToolUse` on Edit/Write of `.cs`: blocks `UnityEngine.Input`/legacy `Input.*`, `GetInstanceID(`, `CompilePlayerScripts`
  and `SendMessage`-style calls that the edit introduces (the file is checked as it would be after the edit; comments and strings
  ignored, code inside interpolation braces checked). Same rules as `tools/checks/banned_api.py`.
- `PreToolUse` on Bash and PowerShell: blocks an unpinned package runner call (`npx -y <package>` without an exact version;
  heredoc bodies and commit messages are ignored); before `git commit`, refuses staged `Builds/`, `.utmp/`, user-settings,
  `.env` or key files and reminds you when C# changed without a doc.
- The editor lock is released on `SubagentStop`, on a failed or refused launch, and at session start/resume.
- Permissions: device-changing `metavr`/`adb` commands and pushes to `main` ask first; read-only `metavr` and `tools/checks` are
  allowed; `metavr init`, `metavr mcp install` (the owner registers the server by hand, R0-P3), `metavr skills` and force-pushes
  are denied; `being_keys.asset`, `.env` and
  `Builds/` are denied to the Read/Edit tools (not to the shell: rules are guardrails, not a sandbox).
- Register MCP servers that touch a device in **local** scope only (`claude mcp add --scope local …`), never in a committed
  `.mcp.json`: cloud sessions connect committed servers without asking.
