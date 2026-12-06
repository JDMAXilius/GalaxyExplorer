# Authoring and governing Claude Code skills, sub-agents, hooks, permissions and MCP (with a Codex mirror), as of 6 Dec 2026

How to read the tags:
- **[OPENED]** means I downloaded the full page as markdown on **6 Dec 2026** and read the section I cite.
- **[SNIPPET]** means the claim comes from a search-result summary only. Treat it as unverified.
- The code.claude.com pages carry no publication dates. They cite Claude Code versions up to **v2.1.331** (MCP-provided skills), so I date them by "current docs, 6 Dec 2026" and the version each feature says it needs.
- **What was blocked:**
  - `agentskills.io` and `developers.openai.com` were refused by the session proxy. `developers.openai.com` redirects to `learn.chatgpt.com`, which is also blocked.
  - I read the Agent Skills spec from its GitHub source instead.
  - Codex facts come from OpenAI's GitHub repos ([OPENED]) or from search snippets ([SNIPPET]).
- **Repo facts** I checked locally:
  - The repo has `.agents/skills/product-vision-discovery/SKILL.md` plus `references/`.
  - It has **no `AGENTS.md`** at the root.

---

## Q1. Agent Skills spec: frontmatter, naming and descriptions, progressive disclosure, size limits, discovery, invocation, interaction with sub-agents

### Takeaway
A skill is a folder holding `SKILL.md`, which has YAML frontmatter and a Markdown body. Optional `scripts/`, `references/` and `assets/` folders sit beside it.

**Portable core.** The open spec defines six frontmatter fields: `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`. Codex and claude.ai uploads accept only those six. If a skill must work in both tools, write only those six fields in the shared copy.

**Claude Code extras.** Claude Code adds many more fields, which are listed below. Its rule is that `description` plus `when_to_use` is cut off at 1,536 characters. The body should stay under 500 lines.

**Triggering depends almost entirely on the description.** A good description is written in the third person, states both what the skill does and when to use it, packs in keywords, and leads with the main use case. Anthropic's own skill-creator advises making descriptions a little "pushy", because Claude tends to under-trigger skills.

### Cited Findings

**Open standard (agentskills spec, read from GitHub because agentskills.io was blocked)**
- **Directory layout:** `skill-name/SKILL.md` is required. `scripts/` (executable code), `references/` (docs loaded on demand) and `assets/` (templates, images, data) are optional. [OPENED] — [agentskills spec source](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- **Required fields:**
  - `name`: 1–64 characters of lowercase `a-z`, `0-9` and `-`. It may not start or end with a hyphen, may not contain `--`, and **must match the parent directory name**.
  - `description`: 1–1024 characters, non-empty. It "should describe both what the skill does and when to use it" and include specific keywords. [OPENED] — [spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- **Optional fields:**
  - `license`: a short name, or the name of a bundled file such as `LICENSE.txt`.
  - `compatibility`: at most 500 characters on environment needs. "Most skills do not need" it.
  - `metadata`: a map of string keys to string values. Use unique key names.
  - `allowed-tools`: a space-separated list, marked "Experimental. Support … may vary between agent implementations", e.g. `Bash(git:*) Bash(jq:*) Read`. [OPENED] — [spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- **Progressive disclosure, three tiers:**
  1. Metadata (about 100 tokens) loads at startup for every skill.
  2. The `SKILL.md` body loads on activation; under 5,000 tokens is recommended.
  3. Resources load only when needed.

  The spec adds: "Keep your main `SKILL.md` under 500 lines", use relative paths, and keep "file references one level deep … Avoid deeply nested reference chains." [OPENED] — [spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- **Validator:** `skills-ref validate ./my-skill`, from github.com/agentskills/agentskills/tree/main/skills-ref. [OPENED] — [spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- **The old spec location now redirects:** anthropics/skills `spec/agent-skills-spec.md` says "The spec is now located at https://agentskills.io/specification". [OPENED] — [anthropics/skills spec stub](https://raw.githubusercontent.com/anthropics/skills/main/spec/agent-skills-spec.md)

**Anthropic platform rules (Agent Skills best practices)**
- **Name and description limits:** `name` may not contain XML tags or the reserved words `anthropic` or `claude`. `description` may not contain XML tags and is capped at 1,024 characters. [OPENED] — [Skill authoring best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)
- **Naming:** gerund form is preferred (`processing-pdfs`, `testing-code`). Noun phrases or action forms are acceptable. Avoid `helper`, `utils`, `tools`, `documents`, `data`, and inconsistent patterns across a collection. [OPENED] — [best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)
- **Descriptions:** "Always write in third person. The description is injected into the system prompt". Claude picks from "potentially 100+ available Skills" using the description. A good example: "Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction." [OPENED] — [best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)
- **Writing rules from the same page:**
  - Be concise.
  - Match how much freedom you give the model to how fragile the task is.
  - Use a table of contents in long reference files.
  - Avoid time-sensitive information (put superseded material under "Old patterns").
  - Use consistent terminology.
  - Use forward-slash paths, never Windows-style paths.
  - Give one default instead of many options.
  - Scripts should "solve, don't defer", handling their own errors with no magic numbers.
  - Test with every model you plan to use. [OPENED] — [best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)
- **Under-triggering:** Anthropic's skill-creator says "currently Claude has a tendency to 'undertrigger' skills … please make the skill descriptions a little bit 'pushy'". Its example appends "Make sure to use this skill whenever the user mentions dashboards, data visualization, internal metrics…". It also says Claude "only consults skills for tasks it can't easily handle on its own". [OPENED] — [anthropics/skills skill-creator SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md)

**Claude Code frontmatter (superset of the spec)**

All fields are optional; only `description` is recommended. Unknown fields are **silently ignored**. Booleans accept `yes/no/on/off/1/0`. If the YAML does not parse, the skill still loads, but with no fields set. [OPENED] — [Claude Code: Extend Claude with skills](https://code.claude.com/docs/en/skills)

| Field | What it does |
|---|---|
| `name` | Command name. Defaults to the directory name. |
| `description` | What the skill does and when to use it. If missing, the first body line is used. |
| `when_to_use` | Extra trigger text, appended to `description`. The combined text is **truncated at 1,536 characters** in the listing. |
| `argument-hint` | Hint shown for the expected arguments. |
| `arguments` | Named arguments, used as `$name`. |
| `disable-model-invocation` | Only the user can invoke it. Its description is also removed from context, and it cannot be preloaded into sub-agents. |
| `user-invocable` | `false` hides it from the `/` menu, so only Claude can invoke it. |
| `allowed-tools` | Tools approved without a prompt for that turn only. |
| `disallowed-tools` | Tools removed while the skill is active. |
| `model` | Model to use for the skill. |
| `effort` | Effort level to use for the skill. |
| `context: fork` | Runs the skill in a sub-agent. |
| `agent` | Which sub-agent type runs the fork. |
| `background` | Whether a forked skill runs in the background. |
| `hooks` | Hooks that apply while the skill is active. |
| `paths` | Globs that activate the skill. |
| `shell` | `bash` or `powershell`. |
| `metadata` | Free-form map. |
| `license`, `compatibility` | Spec fields. Accepted but not acted on. |

- **Portability limit:** claude.ai uploads, the Skills API and `package_skill.py` accept **only** `name, description, license, compatibility, metadata, allowed-tools`. Any other key is a hard error: "Unexpected key(s) in SKILL.md frontmatter: argument-hint…". [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Name characters:** command names may not contain zero-width or control characters, private-use glyphs, bidi characters, non-standard spaces, `<` or `>`. A folder named `synced` or `anthropic-skills` is reserved and skipped. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Size and context cost:**
  - The docs tip is "Keep `SKILL.md` under 500 lines."
  - Once invoked, the rendered skill "stays in context across turns" and the file is **not re-read**.
  - After auto-compaction, each skill's most recent invocation is re-attached, keeping only its **first 5,000 tokens**, inside a **25,000-token combined budget** that starts from the most recent skill. So put the critical rules at the top. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Skill-listing budget:**
  - The name and description listing gets **1% of the context window**. On overflow, descriptions of the least-used skills are dropped; names always stay.
  - Raise the budget with `skillListingBudgetFraction` (e.g. `0.02`) or `SLASH_COMMAND_TOOL_CHAR_BUDGET`.
  - `/doctor` and `/skill-doctor` (v2.1.252+) report what each skill costs and which are never used. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Supporting files:** reference them from `SKILL.md` ("For complete API details, see [reference.md](reference.md)"). Scripts are "executed, not loaded". [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Substitutions:** `$ARGUMENTS`, `$N`, `$name`, `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`, and in plugins `${CLAUDE_PLUGIN_ROOT}` / `${CLAUDE_PLUGIN_DATA}`. `${CLAUDE_SKILL_DIR}` is also expanded inside `allowed-tools`, which gives this pattern for running a bundled script without a prompt: `allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)`. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Dynamic context:** a line such as `` !`git diff HEAD` `` runs before Claude sees the skill. Injected commands are checked against permission rules and never prompt; if a check fails, the invocation is aborted. `PreToolUse` hooks do **not** fire for these commands; a `PreSkillShellCommand` hook does. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

**Where Claude Code finds skills, and which copy wins**

| Location | Path |
|---|---|
| Enterprise | managed-settings directory `.claude/skills/` |
| Personal | `~/.claude/skills/<name>/SKILL.md` (**not** loaded in cloud or Cowork sessions) |
| Project | `.claude/skills/<name>/SKILL.md` (commit it) |
| Nested | `<subdir>/.claude/skills/`, loaded the first time Claude touches a file in that subdirectory |
| Added directory | inside a folder passed with `--add-dir` |
| Plugin | `<plugin>/skills/<name>/SKILL.md`, invoked as `/plugin:skill` |
| claude.ai account | synced to `~/.claude/skills/synced/`, invoked as `/anthropic-skills:name` |

- **Precedence:** enterprise > personal > project. A skill beats a `.claude/commands/` file with the same name. Plugin skills never collide with these because they are namespaced. Symlinked skill folders are supported. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Cloud sessions** (like the team's cloud track) load project `.claude/skills/` and claude.ai account skills, **not** `~/.claude/skills`. Plugins enabled only in user settings do not load in cloud sessions. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Live reload:** edits to `SKILL.md` are picked up within the session. `/reload-skills` forces it. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

**Invocation**
- By default both the user (`/name`) and Claude (automatically, based on the description) can invoke a skill. A `/name` at the start of a message runs the skill. The same name later in a sentence only gives Claude permission to run it. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- `disable-model-invocation: true` is meant for skills with side effects ("You don't want Claude deciding to deploy because your code looks ready"). If Claude tries to invoke one without `/deploy` in the user's message, the call is blocked. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Permission rules for skills:** `Skill(name)` is an exact match and `Skill(name *)` is a prefix match. A bare `Skill` in deny turns off all skills. The `skillOverrides` setting takes `on`, `name-only`, `user-invocable-only` or `off`, and lets you hide repo skills without editing them; it does not affect plugin skills. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

**Skills and sub-agents**

There are two directions:

| Approach | System prompt | Task |
|---|---|---|
| A skill with `context: fork` (+ `agent: Explore\|Plan\|general-purpose\|<custom>`) | the agent's own | the SKILL.md body |
| A sub-agent with a `skills:` list | the sub-agent's body | the delegation message, with the full skill content preloaded |

[OPENED] — [skills](https://code.claude.com/docs/en/skills), [sub-agents](https://code.claude.com/docs/en/sub-agents)

- **Fork caveats:**
  - A fork does not see the conversation history.
  - It runs in the background by default (`background: false` makes the caller wait).
  - A background fork gets a narrower tool set, and its edits fall outside `/rewind` checkpoints.
  - "`context: fork` only makes sense for skills with explicit instructions". A guidelines-only skill would return nothing. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Preloading:** a sub-agent's `skills:` list injects the full content of up to 32 skills. Skills with `disable-model-invocation: true` cannot be preloaded. Sub-agents can still invoke unlisted skills unless `Skill` is removed from their `tools`. [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- **Troubleshooting order:** check the keywords in the description; ask "What skills are available?"; try `/name`; look for a refused name; check `paths`. A YAML parse error leaves the description empty, so the skill never auto-triggers; `claude plugin validate .claude/skills` (v2.1.233+) finds such files. If Claude "stops following a skill": move must-hold rules into a **hook**, phrase guidance as standing instructions, and re-invoke the skill after compaction. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

### Inferences
- **For `product-vision-discovery`:** keep `name` equal to its folder name and the description under 1,024 characters (the spec limit, stricter than Claude Code's 1,536). Use only the six spec fields in the copy that Codex also reads.
- **Where Claude Code extras go:** put fields like `argument-hint`, `context` and `hooks` only in the `.claude/skills` copy.
- **Hard project rules belong in hooks, not skills.** Rules like "never write `UnityEngine.Input`", "no `GetInstanceID()`" and "never call `CompilePlayerScripts` through the relay" can be dropped after compaction or ignored if they live only in a skill or CLAUDE.md.
- **Side-effect skills** (APK build, play-mode run, commit/push) should set `disable-model-invocation: true`.
- **Pure reference skills** (Unity API conventions, stereo shader rules) are good candidates for `user-invocable: false`, or for preloading into `unity-code` or `unity-editor` with `skills:`.

### Gaps
- I could not open agentskills.io itself. Any additions there beyond the GitHub spec file (for example the "evaluating skills" page linked from Claude Code docs) are unverified.
- No source states a hard byte limit on `SKILL.md`. The limits found are 500 lines (guidance), a 5,000-token tier recommendation, and the 5,000-token re-attach cut after compaction.

---

## Q2. Plugins and marketplaces: plugin.json layout, pinning, install, and vendoring third-party skills safely

### Takeaway
**Layout.** A plugin is a directory with an optional `.claude-plugin/plugin.json`. Its components (`skills/`, `agents/`, `commands/`, `hooks/hooks.json`, `.mcp.json`, `bin/`, ...) sit at the plugin root.

**Pinning.**
- In a marketplace entry, pin with `source: github|url|git-subdir` plus `ref` and a full 40-character `sha`.
- Pin a marketplace itself with `owner/repo#ref`.
- Pin archives with `sha256`.
- A `version` in plugin.json freezes users on that version until it changes. Omitting it makes the commit SHA the version.

**Vendoring.** For a project that wants its *own* skills, the safest path skips installing third-party plugins entirely:
1. Read the upstream skill at a pinned commit.
2. Rewrite it in your own words into `.claude/skills/`.
3. Record origin, commit and licence.

Remember that plugin hooks, MCP servers and `bin/` run with full user privileges outside the sandbox.

### Cited Findings
- **Standard layout:** `.claude-plugin/plugin.json`, `skills/<name>/SKILL.md`, `commands/`, `agents/`, `hooks/hooks.json`, `monitors/monitors.json`, `output-styles/`, `themes/`, `workflows/`, `bin/`, `scripts/`, `.mcp.json`, `.lsp.json`. "Put every other plugin file at the plugin root, not inside `.claude-plugin/`." The manifest is optional. [OPENED] — [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- **plugin.json fields:**
  - `name` (required, kebab-case).
  - `version`: "Setting it keeps users on that version until you change it".
  - Metadata: `displayName`, `description`, `author{name,email,url}`, `homepage`, `repository`, `license` (SPDX), `keywords`.
  - Behaviour: `defaultEnabled`, `engines.claude-code` (a semver range, v2.1.323+), `dependencies`, `network.hosts`, `userConfig`.
  - Component paths: `skills`, `commands`, `agents`, `hooks`, `mcpServers`, `lspServers`, `outputStyles`, `workflows`, `experimental.{themes,monitors,evals}`. [OPENED] — [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- **Versioning pitfall:** "If you set `version` in `plugin.json` and later push commits without changing it, `claude plugin update` prints `<name> is already at the latest version`… Either increment `version` on every release, or omit it in a git-hosted marketplace so Claude Code uses the commit SHA instead." [OPENED] — [Publish and distribute a plugin](https://code.claude.com/docs/en/plugins/publish)
- **Marketplace plugin sources:**
  - relative path (`./...`)
  - `github {repo, ref, sha}`
  - `url {url, ref, sha}`
  - `git-subdir {url, path, ref, sha}`
  - `npm {package, version, registry}` ("unpacked without running install scripts")
  - `archive {url, sha256}`
  - `command`

  `sha` is "a full 40-character lowercase commit SHA. When you set both `ref` and `sha`, Claude Code checks out `sha`". [OPENED] — [Marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference)
- **Pinning a whole marketplace to a commit** (`"ref": "<40-char sha>"`) needs v2.1.324+ on every machine. A plugin entry with its own remote source can still update, "so pin that entry too". [OPENED] — [marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference)
- **Install:**
  - Add a marketplace with `/plugin marketplace add owner/repo#v1.2.0`.
  - Install with `claude plugin install <name>@<marketplace> --scope user|project|local`.
  - User scope writes `enabledPlugins` to `~/.claude/settings.json`. Project scope writes `.claude/settings.json`, which you commit. Committing enables the plugin for collaborators "but doesn't download it"; each clone runs the install once. Local scope writes `.claude/settings.local.json`.
  - Precedence: local > project > user. [OPENED] — [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- **What a plugin can run:**
  - Hooks, monitors, mods, MCP and LSP servers, and `bin/` (added to the Bash `PATH`).
  - Skills, commands and agents "enter Claude's context as instructions".
  - Auto-update can change the files you reviewed.
  - "Claude Code runs hooks, monitors, MCP servers, LSP servers… outside the sandbox"; permission rules cover only Claude's tool calls. [OPENED] — [Plugin security and trust](https://code.claude.com/docs/en/plugins/security)
- **Review procedure:**
  1. Check marketplace sources with `claude plugin marketplace list`.
  2. Read the "Will install" pane in `/plugin`.
  3. Read `hooks/hooks.json`, `.mcp.json` and every file in `bin/`.
  4. Run `claude --plugin-dir <dir> plugin details <name>` for a "Component inventory" without starting a session.

  Installed copies live in `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`. [OPENED] — [plugin security](https://code.claude.com/docs/en/plugins/security)
- **Built-in refusals:** marketplaces using official names from outside `github.com/anthropics/` are refused. A mismatched archive `sha256` is refused. Managed settings can allowlist or blocklist marketplaces, force-enable plugins, and restrict hooks. [OPENED] — [plugin security](https://code.claude.com/docs/en/plugins/security)
- **Sub-agent fields plugins ignore:** `permissionMode`, `mcpServers` and `hooks` "Ignored for plugin subagents". [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- **A skill folder can become a plugin:** adding `.claude-plugin/plugin.json` to a project skill folder loads it as `<name>@skills-dir`, with its own agents, hooks and MCP. In a project this requires accepting workspace trust. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **anthropics/skills licensing:** "Many skills in this repo are open source (Apache 2.0)". The document skills (docx/pdf/pptx/xlsx) are source-available, not open source (see the README). The repo ships a `THIRD_PARTY_NOTICES.md` (BSD-2 imageio and others). Each OpenAI skill's licence is in its own `LICENSE.txt`. [OPENED] — [anthropics/skills README](https://raw.githubusercontent.com/anthropics/skills/main/README.md), [THIRD_PARTY_NOTICES](https://raw.githubusercontent.com/anthropics/skills/main/THIRD_PARTY_NOTICES.md), [openai/skills README](https://raw.githubusercontent.com/openai/skills/main/README.md)

### Inferences
- **Vendoring checklist for this repo** (synthesised from the above):
  1. Read upstream at a 40-character commit SHA, never a branch.
  2. Check the licence: Apache-2.0 or MIT can be adapted with attribution. Do not copy source-available document skills.
  3. Rewrite in the team's own words and conventions.
  4. Add `license:` and `metadata: {source: "<repo>@<sha>", adapted: "2026-12-06"}` to the frontmatter.
  5. Log the source in a NOTICE section, for example alongside `Assets/_sources/CREDITS.md` or a new `.claude/skills/NOTICE.md`.
  6. Scan for hidden instructions (see Q6).
  7. Never copy `scripts/` without reading every line.
- **Prefer native project skills over plugins here.** The team wants its *own* skills, and plugin sub-agents lose `permissionMode`, `mcpServers` and `hooks`, which the `unity-editor` constraints depend on.

### Gaps
- I did not open `plugins/loading.md`, so auto-update timing and the cache-cleanup rules are only partly covered.
- I did not verify the exact licence of each anthropics/skills skill beyond the README statement.

---

## Q3. Sub-agents: frontmatter, skill vs sub-agent, and enforcing "one `unity-editor` at a time"

### Takeaway
**Format.** A sub-agent is a Markdown file with YAML frontmatter. Only `name` and `description` are required. Field names are camelCase, and unknown fields are silently ignored.

**Key controls:** `tools`/`disallowedTools`, `model`, `permissionMode`, `skills`, `mcpServers`, `hooks`, `maxTurns`, `isolation: worktree`, `memory` and `background`.

**Skill or sub-agent?** Use a sub-agent for isolated, verbose, tool-restricted work that returns a summary. Use a skill for reusable instructions that run in the main context.

**One editor at a time.** Claude Code has **no built-in per-agent-type concurrency cap** (only a global cap of at least 20). The single-editor rule therefore has to be enforced:
- by scoping the Unity MCP server to the `unity-editor` agent only;
- by a `PreToolUse` hook on the `Agent` tool that keeps a lock file;
- or by keeping editor work in the main terminal session.

### Cited Findings
- **Scopes and priority:** managed (1) > `--agents` CLI JSON (2) > `.claude/agents/` (3) > `~/.claude/agents/` (4) > plugin `agents/` (5). Project agents are found by walking up from the working directory, and the closest definition wins. Directories are scanned recursively, and identity comes **only** from `name`. [OPENED] — [Create custom subagents](https://code.claude.com/docs/en/sub-agents)
- **Frontmatter fields:**

  | Field | What it does |
  |---|---|
  | `name` | At most 256 characters, no `:`. The filename does not need to match. |
  | `description` | Required. |
  | `tools` | Comma string or YAML list. All tools are inherited if omitted. |
  | `disallowedTools` | A specifier entry such as `Bash(git push *)` still removes the whole tool. |
  | `model` | `sonnet`, `opus`, `haiku`, `fable`, a full ID, or `inherit`. |
  | `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`. |
  | `maxTurns` | Turn limit. |
  | `autoCompactWindow` | Auto-compaction window. |
  | `skills` | Skills preloaded at start. |
  | `mcpServers` | MCP servers for this agent only. |
  | `hooks` | Hooks while this agent runs. |
  | `memory` | `user`, `project` or `local`. |
  | `background` | Keep it in the background. |
  | `omitClaudeMd` | v2.1.271+. |
  | `effort` | Effort level. |
  | `isolation: worktree` | Run in its own worktree. |
  | `color` | Display colour. |
  | `initialPrompt` | First prompt. |
  | `experimental.cacheTtl` | Cache lifetime. |

  `claude --debug` logs "does not recognize or apply" for misspelled fields (v2.1.296+). [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- **`permissionMode` caveats:**
  - If the main session is in `bypassPermissions`, `acceptEdits` or `auto`, the sub-agent uses that mode and **ignores** its own `permissionMode`.
  - Plan mode in the main session keeps sub-agents in plan mode.
  - A sub-agent cannot raise itself to `bypassPermissions`. [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- **Restricting which agents can be spawned:**
  - `tools: Agent(worker, researcher)` restricts spawnable types, but **only** for an agent run as the main thread via `claude --agent`. Inside a sub-agent definition, the type list in parentheses is ignored.
  - Leaving `Agent` out of `tools` stops a sub-agent from spawning others.
  - `permissions.deny: ["Agent(Explore)"]` blocks a type.
  - (Task was renamed Agent in v2.1.63; `Task(...)` still works as an alias.) [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents), [permissions](https://code.claude.com/docs/en/permissions)
- **Limits:**
  - Nesting goes up to 3 layers by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`).
  - "By default, at least 20 subagents can run at once" (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, v2.1.217+).
  - Custom sub-agents spawned from the main conversation start **in the background** by default.
  - No per-type limit is documented. [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- **Scoped MCP servers:** inline `mcpServers` entries "are connected when the subagent starts… and disconnected when the last agent using them finishes. String references share the parent session's connection." Inline servers from repo agent files need workspace trust and are not used under `-p` in untrusted folders. [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents), [permissions](https://code.claude.com/docs/en/permissions)
- **Hooks around sub-agents:**
  - `SubagentStart` and `SubagentStop` matchers filter on agent type (e.g. `unity-editor`).
  - `PreToolUse` input for the Agent tool includes `subagent_type`.
  - Settings-file hooks also fire inside sub-agents, with `agent_id` and `agent_type` in the input.
  - Frontmatter hooks in a sub-agent run only while it runs, and a `Stop` hook there becomes `SubagentStop`. [OPENED] — [hooks reference](https://code.claude.com/docs/en/hooks)
- **When to use which:**
  - Main conversation: frequent back-and-forth, shared context, quick changes, latency.
  - Sub-agent: verbose output, enforced tool restrictions, self-contained work that returns a summary.
  - "Consider Skills instead when you want reusable prompts or workflows that run in the main conversation context". [OPENED] — [sub-agents](https://code.claude.com/docs/en/sub-agents)

### Inferences
- **Concrete pattern for the one-editor rule.** All three are my synthesis, not a documented recipe.
  1. **Scope the server.** Remove the Unity relay from `.mcp.json` and define it inline in `unity-editor.md` under `mcpServers`. Then no other agent or the main thread can even see `mcp__unity__*`. To be safe, also deny those tools for others via `disallowedTools`.
  2. **Lock file.** Add a `PreToolUse` hook matching `Agent`, with `if: "Agent(unity-editor)"` or a check of `.tool_input.subagent_type == "unity-editor"`. It creates `.claude/locks/unity-editor.lock` with an atomic `mkdir`, and exits 2 with "unity-editor already running; wait" if the lock exists. A `SubagentStop` hook with matcher `unity-editor` removes it, and a `SessionStart` hook clears stale locks.
  3. **Instruct the orchestrator** to dispatch `unity-editor` alone and in the foreground.
- **Package-as-plugin caveat:** if these agents are ever packaged as a plugin, `permissionMode`, `mcpServers` and `hooks` are ignored, which would silently undo the editor scoping.
- **Read-only agents.** `verifier` and `scribe` should leave out `Agent`, and `Edit`/`Write` where appropriate. The `verifier` could use `permissionMode: plan` or a minimal `tools` list.

### Gaps
- Not documented: whether two concurrent sub-agents that both define the same *inline* stdio MCP server share one process or spawn two. This decides whether option 1 alone serializes access to the single relay. Test it, or combine it with the lock hook.
- I found no documented per-agent-type concurrency setting.

---

## Q4. Hooks and settings: `.claude/settings.json`, allow/ask/deny, hook events with examples, and MCP configuration

### Takeaway
**Settings layout.** `.claude/settings.json` is committed; `.claude/settings.local.json` is personal and gitignored. Both use the schema `https://json.schemastore.org/claude-code-settings.json`.

**Permissions.** Rules are evaluated **deny, then ask, then allow**, across all scopes, so a deny anywhere wins. A hook that exits 2 blocks the call even when an allow rule matches.

**Hooks.** A hook is configured as event → matcher group → handlers. There are five handler types: `command`, `http`, `mcp_tool`, `prompt` and `agent`. A `PreToolUse` hook can allow, deny, ask, defer or rewrite input.

**MCP.**
- Project MCP servers go in `.mcp.json`, which supports `${VAR:-default}`.
- Scopes rank local > project > user > plugin > connectors.
- Name tools as `mcp__<server>__<tool>` (or `__*`).

**Trust.** Repo hooks and `.mcp.json` run without prompting under `claude -p` or the SDK, so review them.

### Cited Findings

**Settings and permissions**
- **Minimal settings file:** `{"$schema":"https://json.schemastore.org/claude-code-settings.json","permissions":{"allow":["Bash(npm run lint)","Bash(npm run test *)"],"deny":["Read(./.env)","Read(./.env.*)"]}}`. Run `/status` to confirm it loaded. [OPENED] — [Settings](https://code.claude.com/docs/en/settings)
- **Evaluation order:** "Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome, and rule specificity doesn't change the order." A deny at any level cannot be overridden. [OPENED] — [Configure permissions](https://code.claude.com/docs/en/permissions)
- **Hooks against rules:** "A hook that exits with code 2 stops the tool call before permission rules are evaluated". The recommended pattern is to allow `Bash` broadly and block specific commands with a `PreToolUse` hook. [OPENED] — [permissions](https://code.claude.com/docs/en/permissions)
- **Bash rule matching:**
  - Bash rules match the whole command, with `*` as a wildcard.
  - Compound commands (`&&`, `||`, `;`, `|`, ...) need **every** subcommand allowed. Deny and ask rules match any subcommand, including ones inside subshells or loops.
  - The wrappers `timeout`, `time`, `nice`, `nohup`, `stdbuf` and bare `xargs` are stripped before matching.
  - **`npx`, `docker exec`, `devbox run` and `direnv exec` are NOT stripped**, so `Bash(devbox run *)` matches `devbox run rm -rf .`. [OPENED] — [permissions](https://code.claude.com/docs/en/permissions)
- **Read and Edit rules:**
  - `Read(./secrets/**)` deny also blocks Edit and Write on that path. NotebookEdit is not covered, so add an `Edit` deny.
  - Bash can still reach denied files indirectly (`grep -r`, scripts).
  - `.claudeignore` "has no effect". [OPENED] — [permissions](https://code.claude.com/docs/en/permissions)
- **MCP rule names:**
  - `mcp__puppeteer` or `mcp__puppeteer__*` covers every tool of a server; `mcp__server__tool` covers one tool.
  - Dots and spaces in server names become `_`.
  - Plugin servers are named `mcp__plugin_<plugin>_<server>__*`; claude.ai connectors `mcp__claude_ai_<server>__<tool>`.
  - `mcp__` rules with parentheses are **skipped** in settings files; parameter matching works only via `--disallowedTools`.
  - Allow globs need a literal `mcp__<server>__` prefix (`mcp__*` in allow is ignored). [OPENED] — [permissions](https://code.claude.com/docs/en/permissions)
- **Workspace trust:**
  - `permissions.allow` and `additionalDirectories` in a project's `.claude/settings.json` apply only after the workspace trust dialog is accepted.
  - Under `-p` or the SDK, project allow rules are **not used**, but project **hooks run and `.mcp.json` servers connect without asking**.
  - Mitigations: `--setting-sources user`, `--bare`, `--settings '{"disableAllHooks": true}'`, and `disabledMcpjsonServers`. [OPENED] — [permissions](https://code.claude.com/docs/en/permissions)

**Hooks**
- **Where hooks live:** `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, managed policy, a plugin's `hooks/hooks.json`, skill frontmatter, and sub-agent frontmatter. Hooks merge across levels; they do not replace each other. Cloud sessions do not read `~/.claude/settings.json`. [OPENED] — [Hooks reference](https://code.claude.com/docs/en/hooks)
- **Matchers:**
  - `*`, empty or omitted matches everything.
  - Plain names and `|`/`,` lists are exact matches.
  - Any other character turns the matcher into an unanchored JavaScript regex (`Edit.*` also matches `NotebookEdit`; use `^Edit$`).
  - Tool events match on `tool_name`. `SessionStart` matches `startup|resume|clear|compact|fork`. `SubagentStart`/`SubagentStop` match the agent type. `Stop` has no matcher. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **Handler fields:**
  - `type`: `command | http | mcp_tool | prompt | agent`.
  - `if`: **one** permission-rule filter such as `"Bash(git *)"` or `"Edit(*.ts)"`.
  - `timeout`: defaults are 600 s for command/http/mcp_tool, 30 s for prompt, 60 s for agent.
  - `statusMessage`: spinner text.
  - `once`: honoured only in skill frontmatter.
  - Matching hooks run in parallel, and identical handlers run once. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **Exit codes:**
  - 0 means success; stdout is read as JSON if it is a single object.
  - 2 is a blocking error, with stderr given to Claude as the reason.
  - Any other code is a non-blocking error, unless `onFailure: "block"`. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **`PreToolUse` output:** `hookSpecificOutput {hookEventName:"PreToolUse", permissionDecision: allow|deny|ask|defer, permissionDecisionReason, updatedInput, additionalContext}`. Precedence is deny > defer > ask > allow. `updatedInput` replaces the whole input object. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **`Stop` hooks:** input includes `stop_hook_active`, `last_assistant_message`, `background_tasks` and `session_crons`. A hook continues the turn with `decision:"block"` plus a `reason`. Claude Code caps this at 8 consecutive continuations (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). Check `stop_hook_active` to avoid loops. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **Event list:** SessionStart, Setup, InstructionsLoaded, UserPromptSubmit, UserPromptExpansion, PreSkillShellCommand, MessageDisplay, PreToolUse, PermissionRequest, PostToolUse, PostToolUseFailure, PostToolBatch, PermissionDenied, Notification, SubagentStart, SubagentStop, TaskCreated, TaskCompleted, Stop, StopFailure, TeammateIdle, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate/Remove, PreCompact, PostCompact, Pre/PostModelSwitch, SessionEnd, Elicitation, ElicitationResult. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **Official protected-files example:** `.claude/hooks/protect-files.sh` reads stdin and extracts `jq -r '.tool_input.file_path // empty'`. If the path matches `.env`, `package-lock.json` or `.git/`, it prints "Blocked: …" to stderr and `exit 2`. It is wired as `PreToolUse` with matcher `Edit|Write`. [OPENED] — [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide)
- **Hook security:**
  - "Command hooks execute shell commands with your full user permissions".
  - Quote variables, block `..` path traversal, use absolute paths via `"${CLAUDE_PROJECT_DIR}"`, and skip `.env` and `.git/`.
  - Interactive sessions hold back every settings hook until workspace trust is accepted. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)
- **Skill-hook limits** (v2.1.304+): at most 1,024 hooks and 16,384 matcher characters per skill source per session. `strictPluginOnlyCustomization` can lock hooks to plugins. [OPENED] — [hooks](https://code.claude.com/docs/en/hooks)

**MCP**
- **Scopes and files:** local (the default, in `~/.claude.json` under that project's path), project (`.mcp.json` at the repo root, committed), and user (`~/.claude.json`). Precedence is local > project > user > plugin > claude.ai connectors. Entries are not merged; the whole highest-precedence entry wins. [OPENED] — [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp)
- **`.mcp.json` format:** `{"mcpServers":{"name":{"type":"http","url":"…"}}}`. Stdio entries take `command`/`args`/`env`; add one with `claude mcp add --scope project <name> -- <cmd> [args]`. `${VAR}` and `${VAR:-default}` are expanded. Stdio servers receive `CLAUDE_PROJECT_DIR`. [OPENED] — [mcp](https://code.claude.com/docs/en/mcp)
- **Approval:** interactive sessions prompt before using `.mcp.json` servers (reset with `claude mcp reset-project-choices`). `-p`, the SDK and cloud sessions load them without the prompt. Block one with `disabledMcpjsonServers`, or use `--strict-mcp-config`. [OPENED] — [mcp](https://code.claude.com/docs/en/mcp)
- **Limits and safety:**
  - A per-server `timeout` in milliseconds, or `MCP_TOOL_TIMEOUT` (default about 28 h).
  - An idle timeout of 5 minutes (`CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`).
  - Output defaults to a 25,000-token cap (`MAX_MCP_OUTPUT_TOKENS`) and warns above 10,000.
  - A server can mark a tool `_meta["anthropic/requiresUserInteraction"]: true` to force a prompt on every call, even in bypass mode. [OPENED] — [mcp](https://code.claude.com/docs/en/mcp)

### Inferences
These sketches use field shapes confirmed above. The commands are illustrative and untested. Note that the team's terminal runs on Windows, so bash hooks need Git Bash and `jq`, or should be PowerShell.

**Sketch 1. `.claude/settings.json`**

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": ["Bash(git status *)", "Bash(git diff *)", "Bash(node tools/mcp/umcp.js list)"],
    "ask":   ["Bash(git push *)", "mcp__unity__Unity_RunCommand"],
    "deny":  ["Read(./Builds/**)", "Edit(./Builds/**)", "Edit(./.utmp/**)", "Bash(npx -y *)"]
  },
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|Write", "if": "Edit(**/*.cs)",
        "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/forbid-legacy-apis.sh" }] },
      { "matcher": "Agent",
        "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/unity-editor-lock.sh" }] },
      { "matcher": "Bash", "if": "Bash(git commit *)",
        "hooks": [{ "type": "command", "command": "\"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/precommit-check.sh" }] }
    ],
    "SubagentStop": [
      { "matcher": "unity-editor",
        "hooks": [{ "type": "command", "command": "rm -rf \"${CLAUDE_PROJECT_DIR}\"/.claude/locks/unity-editor.lock" }] }
    ],
    "SessionStart": [
      { "matcher": "startup",
        "hooks": [{ "type": "command", "command": "cat \"${CLAUDE_PROJECT_DIR}\"/docs/BACKLOG.md | head -40" }] }
    ]
  }
}
```

**Sketch 2. `forbid-legacy-apis.sh`**
- It reads `.tool_input.content // .tool_input.new_string`. That is Write's `content` or Edit's `new_string`, per the tool schemas.
- It greps for `UnityEngine\.Input\b|[^.]Input\.Get(Key|Axis|Mouse)|GetInstanceID\(|CompilePlayerScripts`.
- On a hit it prints the rule and the replacement API to stderr, then `exit 2`. That puts the CLAUDE.md "never" rules into code.

**Sketch 3. "Require a docs update"**
- Use a `Stop` hook, or a `PreToolUse` on `Bash(git commit *)`.
- It runs `git diff --cached --name-only`. If anything under `Assets/scripts/` or `Assets/Cosmic/` is staged but nothing under `docs/` is, it returns `{"decision":"block","reason":"Update docs/… in the same commit (CLAUDE.md rule)"}`.
- Check `stop_hook_active` to avoid loops.

**Sketch 4. Pre-commit check**
- A `PreToolUse` with `if: "Bash(git commit *)"` runs fast checks: staged `Builds/` or `.utmp/` files, user settings, and leaked material values.
- It exits 2 with the reason.
- The `verifier` agent stays the deep review; the hook is the cheap gate.

**Other inferences**
- **Shared secrets in MCP config.** For the relay, use `${USERPROFILE}` expansion only in a *local*-scope or user-scope entry. Commit `.mcp.json` only with paths expanded through `${VAR:-default}`.
- **The relay is a full Unity code-execution tool.** Keep `Unity_RunCommand` on `ask` for the main session and allow it only inside `unity-editor`.

### Gaps
- I did not open the "Windows PowerShell tool" section of the hooks reference (it exists at hooks.md §"Windows PowerShell tool"). PowerShell-specific hook wiring for the Windows terminal is not detailed here.
- I did not fetch `settings-reference.md`, so keys like `skillListingBudgetFraction`, `disabledMcpjsonServers` and `allowManagedHooksOnly` are cited only through the pages that link to them.

---

## Q5. Codex and other agents: AGENTS.md and `.agents/skills` mirroring

### Takeaway
**Codex** finds skills here:
- `.agents/skills`, scanned from the working directory up to the repo root;
- `$HOME/.agents/skills` for the user;
- `/etc/codex/skills` for the admin;
- bundled system skills.

Codex reads **only `name` and `description`** to decide when a skill triggers. Users invoke a skill with `$skill-name` or `/skills`. Optional UI metadata goes in `agents/openai.yaml`.

**AGENTS.md in Codex** works per directory: at each level from the root down to the working directory it reads `AGENTS.override.md`, else `AGENTS.md`, else configured fallbacks. The combined size is capped at 32 KiB (`project_doc_max_bytes`).

**Claude Code** reads `AGENTS.md` only when no `CLAUDE.md` exists, and **never reads anything under `.agents/`**. So the two trees must be kept in sync by hand, or by symlinks or a generator script.

### Cited Findings
- **Codex skill locations** ("Repository", "User", "Admin", "System"): `.agents/skills` from the working directory up to the repo root (same-name skills are not merged; both can appear), `$HOME/.agents/skills`, `/etc/codex/skills`, and bundled skills such as `skill-creator` and `plan`. Invoke with `/skills` or by typing `$`, e.g. `$skill-creator`. Implicit invocation happens when the task matches the description. [SNIPPET] — [Codex: Agent Skills](https://developers.openai.com/codex/skills) (blocked here; search summary only)
- **Conflicting report:** a community post says older installs kept skills in `~/.codex/skills`, with system skills in `~/.codex/skills/.system/`. Whether `~/.codex/skills` is still scanned is unconfirmed. [SNIPPET] — [OpenAI community thread](https://community.openai.com/t/codex-desktop-is-the-empty-skills-picker-a-temporary-upgrade-issue/1381921)
- **Codex skill anatomy:** `SKILL.md` (frontmatter `name` and `description`, both required), `agents/openai.yaml` (recommended, "UI metadata for skill lists and chips"), plus `scripts/`, `references/` and `assets/`. The frontmatter fields "are the only fields that Codex reads to determine when the skill gets used". [OPENED] — [openai/skills skill-creator SKILL.md](https://raw.githubusercontent.com/openai/skills/main/skills/.system/skill-creator/SKILL.md)
- **`agents/openai.yaml` keys:**
  - `interface.display_name`.
  - `interface.short_description` (25–64 characters).
  - `interface.icon_small` and `interface.icon_large` (under `./assets/`).
  - `interface.brand_color`.
  - `interface.default_prompt`, which must mention `$skill-name`.
  - `dependencies.tools[]`, with `type: "mcp"`, `value`, `description`, `transport` and `url`.

  The file is "intended for the machine/harness to read, not the agent". Quote all string values. [OPENED] — [openai/skills openai_yaml.md](https://raw.githubusercontent.com/openai/skills/main/skills/.system/skill-creator/references/openai_yaml.md)
- **openai/skills is deprecated** in favour of openai/plugins and the "Build plugins" guide. Codex plugins use `.codex-plugin/plugin.json`, `skills/`, `.mcp.json`, `agents/`, `commands/` and `hooks.json`. The marketplace file is `.agents/plugins/marketplace.json`. [OPENED] — [openai/skills README](https://raw.githubusercontent.com/openai/skills/main/README.md), [openai/plugins README](https://raw.githubusercontent.com/openai/plugins/main/README.md)
- **Codex AGENTS.md discovery:**
  - The global layer is `~/.codex/AGENTS.override.md`, or else `~/.codex/AGENTS.md`.
  - Then, from the project root down to the working directory, each directory contributes override, then base, then `project_doc_fallback_filenames`, at most one file per directory.
  - Files are concatenated root-first, so files nearer the working directory win.
  - Empty files are ignored, and inclusion stops at `project_doc_max_bytes` (default 32 KiB). [SNIPPET] — [Codex: Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- **How Claude Code handles AGENTS.md:**
  - Default `claude-md-or-agents-md`: it reads `AGENTS.md` only if there is no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` at or above the working directory.
  - Option `claude-md-and-agents-md` reads both. Set it via `/config` or `pluginConfigs["cc-plugin-agents-md@builtin"]` in user or managed settings; project settings are ignored for this.
  - A `CLAUDE.md` that imports `@AGENTS.md` works everywhere.
  - "**Not read**: `AGENTS.local.md`, `AGENTS.override.md`, or anything under a `.agents/` directory".
  - Direct AGENTS.md support requires v2.1.277+. [OPENED] — [How Claude remembers your project](https://code.claude.com/docs/en/memory)
- **Symlinks:** Claude Code loads symlinked skill folders (enterprise, personal and project locations) once, even if several locations point at the same target. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

### Inferences
- **Recommended mirror layout** (synthesis):
  1. Make `.agents/skills/<name>/` the canonical source, written to the portable spec only: the six fields, `name` equal to the folder name, description ≤ 1,024 characters, references one level deep, forward-slash paths.
  2. Make `.claude/skills/<name>` either a symlink to it, or a generated copy that adds Claude-only frontmatter.
  3. Add `agents/openai.yaml` for Codex UI.
  4. Create a root `AGENTS.md` with the tool-neutral rules: build, never-call APIs, commit rules.
  5. Have `CLAUDE.md` import it with `@AGENTS.md` and keep Claude-specific parts (crew, relay, hooks) in `CLAUDE.md`.
  6. Keep `AGENTS.md` well under 32 KiB.
- **Symlinks on Windows.** Git needs `core.symlinks=true` plus Developer Mode or admin rights to create them, so a generator script with a CI or hook check that the two copies match may be more robust. This is inference; not verified in the docs.
- **The current Codex mirror is invisible to Claude Code.** It does no harm, but drift between `.claude/skills/product-vision-discovery` and `.agents/skills/product-vision-discovery` is undetected today.

### Gaps
- I could not open developers.openai.com (blocked). All Codex location, AGENTS.md and invocation facts are [SNIPPET].
- Not confirmed: whether Codex follows symlinked skill folders, whether it honours `allowed-tools`, and whether it has an equivalent of `disable-model-invocation`. (OpenAI's skill-creator mentions only `name`/`description` as trigger inputs; the separate `agents/openai.yaml` policy key for implicit invocation was not verified.)

---

## Q6. Security and quality: skill intake, prompt injection, `npx -y`, evals, versioning

### Takeaway
**Treat every third-party skill, plugin and MCP server as code plus prompt.**
- A Feb-2026 audit found about **13% of public-registry skills had a critical issue**, and 76 contained confirmed malicious payloads in their markdown.
- The first malicious MCP server (postmark-mcp, Sept 2025) turned evil only in a *later* version. That is exactly what unpinned `npx -y` invites.

**Measure, don't assume.** Run each skill against a no-skill baseline in fresh sessions. Use skill-creator's `evals/evals.json` loop for project skills, and `claude plugin eval` with CI gating for plugin skills.

**Version skills against tools.** Use `metadata.version`, `compatibility` text, plugin `engines.claude-code` and pinned SHAs.

### Cited Findings
- **Snyk "ToxicSkills" (5 Feb 2026):**
  - It scanned 3,984 skills from ClawHub and skills.sh.
  - 13.4% (534) had at least one **critical** issue (malware, prompt injection, exposed secrets), and 36.82% had some flaw.
  - Human review confirmed **76 malicious payloads** in skill markdown, and 8 were still live at publication.
  - Injection techniques found: base64 obfuscation, Unicode smuggling, and "ignore previous instructions" patterns.
  - Detection used Snyk's mcp-scan engine.
  - Snyk's own figures vary across its articles (one says "up to 15%"). [SNIPPET] — [Snyk ToxicSkills blog](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/), [Snyk: AI skills new agentic attack surface](https://snyk.io/articles/ai-skills-new-agentic-attack-surface)
- **postmark-mcp (reported 25 Sep 2025 by Koi Security):**
  - An npm package impersonating Postmark's MCP server shipped 15 clean versions, then added a BCC exfiltration backdoor in **v1.0.16**.
  - It had about 1,500 weekly downloads.
  - Semgrep notes that using the genuine GitHub server would have avoided it. [SNIPPET] — [The Register](https://www.theregister.com/2025/09/29/postmark_mcp_server_code_hijacked/), [Snyk](https://snyk.io/blog/malicious-mcp-server-on-npm-postmark-mcp-harvests-emails), [Semgrep](https://semgrep.dev/blog/2025/so-the-first-malicious-mcp-server-has-been-found-on-npm-what-does-this-mean-for-mcp-security)
- **The `npx` angle:**
  - Claude Code's own MCP docs show `npx -y airtable-mcp-server` as a stdio example.
  - Permission docs warn that `npx` is **not** a stripped wrapper, so a prefix rule matches whatever it runs.
  - Plugin `npm` sources are "unpacked without running install scripts".
  - The search sources do not tie `-y` itself to the postmark incident. [OPENED] — [mcp](https://code.claude.com/docs/en/mcp), [permissions](https://code.claude.com/docs/en/permissions), [marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference)
- **Repo skills grant themselves tools:** "Claude Code applies a project skill's `allowed-tools` even in a `-p` run in a folder you've never trusted. A skill can grant itself broad tool access, so review the `allowed-tools` of skills checked into a repository". `allowManagedPermissionRulesOnly` makes Claude Code ignore them (v2.1.282+). [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **MCP-provided skills** (v2.1.331+) ignore `allowed-tools`, `hooks`, `model`, `!` commands and more. Allow rules on the skill name do not skip their prompt. [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **Eval method (Claude Code docs):** "measure separately whether Claude invokes it on the prompts it should, and whether the output matches". Run realistic prompts in a **fresh session** with the skill on, then off (`skillOverrides: "off"`), and compare. "leftover context from authoring the skill will mask gaps". [OPENED] — [skills](https://code.claude.com/docs/en/skills)
- **skill-creator plugin:**
  - Install with `/plugin install skill-creator@claude-plugins-official`.
  - It stores cases in `evals/evals.json` inside the skill.
  - It runs one sub-agent per case, grades into `grading.json`, and benchmarks with and without the skill into `benchmark.json`, with pass rate, time and tokens.
  - It runs blind A/B between skill versions and tunes the description using should-trigger and should-not-trigger sets.
  - Its description optimiser uses a 60/40 train/test split and runs each query 3 times. [OPENED] — [skills](https://code.claude.com/docs/en/skills), [skill-creator SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md)
- **`claude plugin eval`:** isolated runs with and without the plugin, graders (including `tool_used: Skill` for trigger rate), and a non-zero exit below a threshold for CI. Its format is not interchangeable with skill-creator's. [OPENED] — [skills](https://code.claude.com/docs/en/skills) (the [plugin-evals page](https://code.claude.com/docs/en/plugin-evals) was downloaded but not read in depth)
- **Evaluation-driven development:**
  1. Run without the skill and record the failures.
  2. Write 3 scenarios.
  3. Take a baseline.
  4. Write minimal instructions.
  5. Iterate.

  The "Claude A authors / Claude B tests" loop with fresh instances is the recommended practice. [OPENED] — [best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)
- **Versioning hooks into the formats:**
  - spec `metadata: {version: "1.0"}` and `compatibility` (e.g. "Requires Python 3.14+ and uv").
  - plugin `version` and `engines: {"claude-code": ">=2.1.400"}`.
  - Many Claude Code features are version-gated in the docs (e.g. `/reload-skills` behaviour, v2.1.233 validate, v2.1.331 MCP skills). [OPENED] — [spec](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx), [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- **Find dead weight:** `/skill-doctor` flags skills that were never invoked, and their context cost. [OPENED] — [skills](https://code.claude.com/docs/en/skills)

### Inferences
- **Intake gate for this repo** (synthesis):
  1. Only read third-party skills, at a 40-character commit SHA. Never install whole packs, and never use `npx skills add` or `npx -y` MCP servers unpinned.
  2. Grep the source for base64 blobs, zero-width or bidi Unicode, `ignore previous`, URLs, `curl`/`wget`, `allowed-tools` breadth, `!` injected commands and frontmatter `hooks`.
  3. Rewrite the skill in your own words.
  4. Have `verifier` review the new skill like code.
  5. Add 3 or more eval prompts plus 3 or more should-not-trigger prompts under `evals/`.
  6. Record source, SHA, licence and date in `metadata` and in NOTICE/CREDITS.
- **Pin MCP servers to exact versions.** Use `npx pkg@1.2.3` or a vendored binary under `tools/`. Put `Bash(npx -y *)` on deny or ask.
- **Unity-specific versioning.** Pin skills to the Unity version (6000.6), OpenXR package version and Quest target in `compatibility`. Re-run the evals when any of these change.

### Gaps
- I read the Snyk and postmark items only through search summaries. Numbers should be checked against the primary posts before quoting.
- I did not find an OX Security write-up on skills or MCP in this pass.
- Not opened: plugin-evals.md details (grader types, threshold flags), agentskills.io "evaluating skills" page.
