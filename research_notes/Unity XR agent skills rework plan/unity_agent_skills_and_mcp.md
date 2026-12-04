# Unity agent skills, plugins, sub-agents and MCP servers (state as of 4 Dec 2026)

> **Verification status — read this first.** In this research session every direct page fetch failed: `unity.com`, `docs.unity3d.com` and `mixed-news.com` did not resolve (outside the session's allowed network domains), and the GitHub REST API refused all third-party repositories. **Nothing below was verified by opening the page.** Every finding comes from web-search result summaries and snippets (about 20 searches, 4 Dec 2026). The URL after each finding is the page the search engine attributed the claim to; it is where to verify, not proof that I read it. Star counts, skill counts, version numbers and dates are the items most likely to be stale or mis-summarised, and several conflict between sources (flagged inline). To verify, the session needs `github.com`, `raw.githubusercontent.com`, `unity.com`, `docs.unity.com`, `docs.unity3d.com`, `discussions.unity.com` and `developers.meta.com` allowed.
>
> Nothing was cloned, installed or executed.
>
> Target stack for the relevance notes: Unity 6000.6, Built-in Render Pipeline, Meta Quest 3, OpenXR + XR Interaction Toolkit 3, Input System only, current editor bridge = the AI Assistant relay (`%USERPROFILE%\.unity\relay\relay_win.exe --mcp`, tools `Unity_RunCommand`, `Unity_GetConsoleLogs`, `Unity_Camera_Capture`).

## 1. Which Unity-focused agent skill repositories exist and are maintained in 2026? Which target VR/XR or simulation?

### Takeaway
There is now a first-party option from both platform owners: Unity's `unity-agent-plugin` (Sept 2026, 29 to 35 skills depending on source, no XR skill reported) and Meta's `meta-quest/agentic-tools` (about 13 Quest skills plus a 40+ tool device MCP). Around them sit roughly ten community collections, of which only two target XR directly (`mirzaaghazadeh/unity-meta-quest-skills` and the `unity-xr` skill in `Nice-Wolf-Studio/unity-claude-skills`); I found none aimed at simulation or at the Built-in Render Pipeline.

### Cited Findings

**Official — Unity**
- Unity's official plugin for Claude Code launched 9 Sept 2026 with 29 skills; it bundles Unity-authored skills, the Unity CLI and live Editor control through Unity's MCP server in one install — [Unity blog](https://unity.com/blog/unity-plugin-for-claude-code); [PocketGamer.biz](https://www.pocketgamer.biz/unity-launches-official-claude-code-plugin-with-29-built-in-engine-skills/)
- Repository is `Unity-Technologies/unity-agent-plugin` ("Unity plugin for third-party agent platforms"). Claude Code install: `/plugin marketplace add Unity-Technologies/unity-agent-plugin` then `/plugin install unity@unity-agent-plugin`; it then appears as `/unity:using-unity` — [GitHub repo](https://github.com/Unity-Technologies/unity-agent-plugin)
- Codex install: `codex plugin marketplace add Unity-Technologies/unity-agent-plugin` then `codex plugin add unity@unity-agent-plugin` — [SkillsLLM](https://skillsllm.com/blog/unity-official-ai-skills-claude-code-codex); Unity's Codex post: [Unity blog](https://unity.com/blog/unity-plugin-codex)
- **Skill count conflicts:** 29 for Claude Code at launch ([Unity blog](https://unity.com/blog/unity-plugin-for-claude-code)); 31 for Codex ([DeepSeek Artifacts guide](https://deepseekartifacts.com/guides/unity-codex-plugin-tutorial)); a directory listing shows 33 ([claudeai.directory](https://www.claudeai.directory/plugins/unity)); the repo's commit history mentions a 35-skill release ([GitHub repo](https://github.com/Unity-Technologies/unity-agent-plugin)). Likely growth over time, unconfirmed.
- Reported coverage: URP, UI Toolkit, Multiplayer, LevelPlay, in-app purchases; `unity-cli` (drive a running Editor, edit scenes and assets, run C#; covers editor installs, project creation, licences, builds, tests, logs); `unity-package-management` is a separate skill because the CLI does not manage packages; `new-unity-project` — [claudeai.directory](https://www.claudeai.directory/plugins/unity); [Unity blog (Codex)](https://unity.com/blog/unity-plugin-codex); [skills.sh listing](https://www.skills.sh/unity-technologies/skills)
- The plugin supports Unity 6+ — [claudeai.directory](https://www.claudeai.directory/plugins/unity)
- **No XR:** a Mixed News article (Sept 2026) reports that neither the 31-skill Codex set nor the 29-skill Claude Code set includes an XR, VR or OpenXR skill — [Mixed News](https://mixed-news.com/en/unity-official-codex-claude-code-plugins-engine-skills/)
- Unity's skills are also listed on skills.sh as `unity-technologies/skills`; top entries by installs are `unity-cli`, `unity-package-management`, `new-unity-project` — [skills.sh](https://www.skills.sh/unity-technologies/skills)
- Unity says the CLI, MCP server and official plugin are free with no concurrency limits — [Unity AI features page](https://unity.com/features/ai)

**Official — Meta (Quest)**
- `meta-quest/agentic-tools` is an agent-skills plugin for Claude Code, GitHub Copilot CLI and Cursor with 13 skills, paired with the `hzdb` MCP server (40+ tools). Named skills include `hzdb-cli`, `hz-xr-simulator-setup`, docs search and a 3D asset library — [vr.org article](https://vr.org/articles/meta-quest-agentic-tools-hzdb-native-vr-development); README: [meta-quest/agentic-tools](https://cdn.jsdelivr.net/gh/meta-quest/agentic-tools@main/README.md)
- Unity-specific skills in that repo: `hz-unity-code-review` (Quest performance and VR pitfalls), `hz-unity-meta-core-sdk` (Meta XR Core SDK usage), `hz-unity-meta-quest-ui` (world-space canvases, VR UI), `hz-unity-meta-mixed-reality-utility-kit` — [Cursor marketplace](https://cursor.com/marketplace/skills/hz-unity-code-review); [TypingMind listing](https://www.typingmind.com/skills/meta-quest-hz-unity-meta-core-sdk); [SKILL.md path](https://github.com/meta-quest/agentic-tools/blob/main/skills/hz-unity-meta-mixed-reality-utility-kit/SKILL.md)
- Install is a marketplace add of `meta-quest/agentic-tools` plus a plugin install; the plugin name differs between sources (Meta's tutorial vs the README's `meta-vr@meta-quest`), and Anthropic's plugin directory lists it as `meta-vr` — [Meta tutorial](https://developers.meta.com/horizon/documentation/unity/unity-tutorial-ai-vr-setup/); [claude.com/plugins/meta-vr](https://claude.com/plugins/meta-vr)
- One source says `hzdb` has been renamed `metavr` (the Meta VR CLI); its skills cover device control, logs, screenshots, Perfetto traces, docs search, XR Simulator and store upload. Other sources still say `hzdb` — [mirzaaghazadeh/unity-meta-quest-skills](https://github.com/mirzaaghazadeh/unity-meta-quest-skills)
- **Meta XR Operator** lets an agent write code, build, launch in XR Simulator, screenshot to verify and iterate — [Meta blog](https://developers.meta.com/horizon/blog/meta-xr-operator-close-the-build-test-verify-loop-for-vr/). Requirements: Unity 6000.0.x or later, Meta XR Core SDK v207 or later, OpenXR Plugin (`com.unity.xr.openxr`) 1.17.0 or later, an MCP-compatible agent; Quest Link or Meta XR Simulator on Windows, Simulator on Apple Silicon macOS — [Meta getting-started](https://developers.meta.com/vr/documentation/unity/meta-xr-operator/getting-started/). It is described as an experimental component of the Meta XR Core SDK — [Meta overview](https://developers.meta.com/vr/documentation/unity/meta-xr-operator/)
- Meta's sample repos now ship agent guidance files, e.g. `oculus-samples/Unity-FirstHand/AGENTS.md` — [GitHub](https://github.com/oculus-samples/Unity-FirstHand/blob/main/AGENTS.md)

**Community skill collections**

| Repo | What it covers | Unity versions | Licence | Maturity signals found | Source |
|---|---|---|---|---|---|
| `mirzaaghazadeh/unity-meta-quest-skills` | Claude Code skill library for Quest VR games via the Unity CLI and Horizon Store shipping; vendors Meta's official skills under `skills/meta-official/` (e.g. `hz-store-submit`), a `unity-xr` skill credited to Nice-Wolf-Studio, and a `meta-xr-operator-unity` skill | Author's tested setup: Unity **6000.6.6f1**, Meta XR Core/ISDK 207.0.1, unity CLI 1.0.0-beta.13, Pipeline 0.9.1-exp.1 | not found | Two findings PRs from real Quest submissions; adopted as an upstream pack by another org | [GitHub](https://github.com/mirzaaghazadeh/unity-meta-quest-skills); [PR #2](https://github.com/mirzaaghazadeh/unity-meta-quest-skills/pull/2); [CI-Agent-Sync PR #52](https://github.com/companionintelligence/CI-Agent-Sync/pull/52) |
| `Nice-Wolf-Studio/unity-claude-skills` | Claude Code plugin covering the Unity manual; includes **`unity-xr`** (XR Interaction Toolkit, OpenXR, AR Foundation, hand tracking) and a `unity-performance` skill | Based on Unity 6.3 LTS docs; `unity-xr` pins XRI v3.3.1 and AR Foundation v6.3.3 for 6000.3 | MIT | Skill count inconsistent: 20 in the repo tagline, 35 in the body and on skills.sh, 27 in another directory | [GitHub](https://github.com/Nice-Wolf-Studio/unity-claude-skills); [skills.sh](https://www.skills.sh/nice-wolf-studio/unity-claude-skills); [unity-xr listing](https://skills.lc/Nice-Wolf-Studio/unity-claude-skills/nice-wolf-studio-unity-claude-skills-skills-unity-xr-skill-md) |
| `Besty0728/Unity-Skills` (UnitySkills) | Editor automation through a REST bridge rather than prose guidance; latest snippet says 873 REST skills across 55 categories plus 30 advisory modules; skills.sh lists 84 agent skills (UI Toolkit, shaders, physics, netcode) | Baseline 2022.3+, Unity 6 supported | MIT | Counts vary by snapshot (713 to 873) | [GitHub](https://github.com/Besty0728/Unity-Skills); [skills.sh](https://www.skills.sh/besty0728/unity-skills) |
| `JulianKerignard/Unity-Skills` | One reference skill plus about 14 workflow skills (18 on skills.sh), including Unity Perf Audit and Unity Debug; installs via `npx skills add JulianKerignard/Unity-Skills` or as a Claude Code plugin | not found | not found | Low install counts on skills.sh (30s to 40s, units unclear) | [GitHub](https://github.com/JulianKerignard/Unity-Skills/blob/main/CLAUDE.md); [skills.sh](https://www.skills.sh/juliankerignard/unity-skills) |
| `m4bwav/unity-agent` | "Evergreen" skills for driving Unity: official Unity CLI and Pipeline package, headless batchmode, MCP bridge choice, agent-safe workflow rules, UPM packages; Claude Code plugin and plain skills for Copilot, Cursor, Codex | not found | not found | not found | [GitHub](https://github.com/m4bwav/unity-agent) |
| `HaminSong/unity-dev-skills` | One-pass project setup giving agents structure and ground rules; built and tested with Claude Code | Unity 6 | not found | not found | [GitHub](https://github.com/HaminSong/unity-dev-skills) |
| `gamedev-skills/awesome-gamedev-agent-skills` | Cross-engine collection; Unity skills include `unity-scriptableobjects` and `unity-build-pipeline`; runs in Claude Code, Cursor, Kiro, Codex, Copilot, Gemini CLI | not found | not found | not found | [GitHub](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/unity/unity-build-pipeline/SKILL.md) |
| `adevra/unity-shader-agent-skills` | Seven shader skills for mobile GPUs and WebGL; `npx skills add adevra/unity-shader-agent-skills` | not found | not found | not found | [GitHub](https://github.com/adevra/unity-shader-agent-skills) |
| `tea-x-random/unity-game-skills` | Casual iOS games in Unity 6: orchestration, MCP editor control, generative assets, UI, monetisation, QA, release | Unity 6 | not found | not found | [GitHub](https://github.com/tea-x-random/unity-game-skills) |
| `Ulysses-Alv/Unity-Agent-Expert` | Per-topic skills (e.g. `unity-animation`) | Unity 6000.3 | not found | not found | [GitHub](https://github.com/Ulysses-Alv/Unity-Agent-Expert/blob/main/skills/unity-animation/SKILL.md) |
| `BillyPung/unity-cli-skill`, `ArkTarusov/unity-cli-plugin` | Community `unity-cli` skills (not Unity's official one) | not found | not found | not found | [GitHub](https://github.com/BillyPung/unity-cli-skill); [ClaudePluginHub](https://www.claudepluginhub.com/plugins/arktarusov-unity-cli) |
| `sickn33/agentic-awesome-skills` | Large general collection with a `unity-ai-game-creator` skill (Unity 6; "use Unity Profiler to find real bottlenecks before optimising") and a `unity-developer` skill | Unity 6 | not found | not found | [GitHub](https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/unity-ai-game-creator/SKILL.md) |

**Directories and marketplaces**
- skills.sh is Vercel's directory and leaderboard; ranking is by install counts collected through anonymous CLI telemetry, with all-time, Trending (24h) and Hot views — [rywalker.com research note](https://rywalker.com/research/skills-sh); [skills.sh](https://skills.sh/?amp=&amp=)
- `LinklyAI/best-skills` publishes a daily top-100 across skills.sh, ClawHub, Tencent SkillHub, GitHub and others, with CSV data — [GitHub](https://github.com/LinklyAI/best-skills)

**Sub-agent definitions**
- `wshobson/agents` includes a `unity-developer` sub-agent ("Use PROACTIVELY for Unity performance issues, game mechanics, or cross-platform builds"), installed at `~/.claude/agents/unity-developer-wshobson.md` — [vibehackers listing](https://vibehackers.io/claude-code/agents/unity-developer-wshobson)
- A separate `unity-game-developer` agent is listed in the aitmpl catalogue — [aitmpl](https://www.aitmpl.com/component/agents/game-development/unity-game-developer)
- `VoltAgent/awesome-claude-code-subagents` is a 150+ sub-agent collection; the search did not confirm a Unity agent inside it — [context-awesome listing](https://www.context-awesome.com/list/VoltAgent/awesome-claude-code-subagents)

### Inferences
- For this project the two highest-value downloads are first-party and complementary: Unity's plugin for engine and CLI knowledge, Meta's `agentic-tools` for Quest device work. Neither knows about XR Interaction Toolkit 3, which this project uses instead of Meta's Interaction SDK, so Meta's `hz-unity-*` skills will partly steer toward `OVR*`/Meta XR Core SDK APIs the project does not use.
- `mirzaaghazadeh/unity-meta-quest-skills` is the only source found that was reported tested on the project's exact editor line (6000.6.x), and the `unity-xr` skill is the only one naming XRI + OpenXR. But `unity-xr` pins XRI 3.3.1 for 6000.3, so version drift against 6000.6 should be expected.
- Unity's official skills reportedly centre on URP. No source found any skill written for the Built-in Render Pipeline, so URP-flavoured shader and rendering advice is a real mis-steer risk here.
- Community sub-agent files (wshobson, aitmpl) are generic role prompts written before Unity 6 tooling existed; the project's own `.claude/agents/` crew is already more specific, so these add little.
- Many repos had no licence, star or last-commit data in the snippets; treat "not found" as unknown, not as absent.

### Gaps
- Stars, forks, last commit, release dates and licence for most repos: the GitHub API was refused and pages could not be opened.
- The authoritative skill list in `Unity-Technologies/unity-agent-plugin` (names, count, whether any testing, profiler or shader skill exists) and its licence.
- The authoritative 13-skill list and licence of `meta-quest/agentic-tools`; the only full table surfaced came from a third-party fork (`heisejason-png/agentic-tools`).
- Whether `anthropics/skills` or Anthropic's official plugin marketplace contains anything Unity-specific beyond listing Meta's `meta-vr` plugin: nothing surfaced, which suggests not, but it was not checked directly.
- No skill repository targeting simulation (physics, scientific or digital-twin work) was found.
- Whether Unity's official skills cover 6000.6 specifics (only "Unity 6+" was found).

## 2. What does Unity officially ship for coding agents in Unity 6, and what changed in 2026?

### Takeaway
The biggest 2026 change bears directly on this project: the MCP server inside the AI Assistant package (the `~/.unity/relay` relay this project drives) is **deprecated**, replaced by the free Unity CLI, whose `unity mcp` mode is built on the new `com.unity.pipeline` package and reportedly reached 1.0 in November 2026. Around it Unity shipped an official Claude Code/Codex plugin (Sept 2026) and expanded the in-editor Assistant with Agent and Plan modes and its own Skills.

### Cited Findings
- Unity's docs state: "Unity MCP server is deprecated. Use the Unity command-line interface (CLI) instead." — [DEV Community summary quoting the docs](https://dev.to/indiebots/unitys-mcp-server-is-deprecated-what-to-use-instead-2026-3khl); docs page: [AI Assistant 2.18 manual](https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.18/manual/integration/unity-mcp-get-started.html)
- Only the server inside the AI Assistant package was deprecated; the CLI's MCP mode is fully supported and third-party MCP packages are unaffected — [Unity CLI docs: replace the in-Editor MCP server](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli); [better-design.com](https://better-design.com/blog/unity-mcp)
- How the original relay worked: bundled with `com.unity.ai.assistant`, configured in Project Settings, relay binary installed to `~/.unity/relay/` on editor start, clients launch it with `--mcp`; requires Unity 6 (6000.0) or later — [Unity blog: MCP getting started](https://unity.com/blog/unity-ai-mcp-how-to-get-started); [AI Assistant 2.6 manual](https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.6/manual/integration/unity-mcp-get-started.html)
- Tool naming differs by version: a reference lists dotted names (`Unity.RunCommand`, `Unity.GetConsoleLogs`, enabled by default) and 51 built-in tools, while other guides use the underscore form this project sees (`Unity_RunCommand`, `Unity_Camera_Capture`) — [gamedevllm.com tool reference](https://gamedevllm.com/en/unity-mcp-builtin-tools-reference-en/)
- The Unity CLI includes its own MCP server built on the Unity Pipeline package; driving a running Editor needs Unity 6.0 LTS or later, a running Editor with `com.unity.pipeline` installed, and it accepts localhost connections only — [Unity CLI docs](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)
- Status: Unity announced the CLI and the Pipeline package out of beta — [Unity: CLI 1.0 is here](https://unity.com/the-unity-cli-1.0-is-here); one guide dates 1.0.0 to 12 Nov 2026 with 1.0.1 on 16 Nov — [better-design.com](https://better-design.com/blog/unity-mcp). A September guide still describes it as beta with an experimental Pipeline package — [agmazon.com](https://agmazon.com/blog/articles/technology/202609/unity-cli-mcp-guide-en.html). Original announcement: [Unity blog: Meet the Unity CLI](https://unity.com/blog/meet-the-unity-cli); [Unity Discussions thread](https://discussions.unity.com/t/announcing-the-unity-cli-a-new-way-to-connect-your-tools-and-agents/1731104?page=5)
- Gotcha from the Discussions thread: `unity eval` and the Pipeline-based commands were development-only, registering only in development builds of the CLI (beta-era report) — [Unity Discussions](https://discussions.unity.com/t/announcing-the-unity-cli-a-new-way-to-connect-your-tools-and-agents/1731104?page=5)
- A practitioner migrated 31 custom MCP tools to the CLI and called it easier than expected; validated on CLI 1.0.0-beta.6, `com.unity.pipeline` 0.5.0-exp.1, Unity 6000.3.22f1 — [Medium (impossiblerobert)](https://impossiblerobert.medium.com/i-migrated-31-unity-mcp-tools-to-the-new-unity-cli-it-was-easier-than-i-expected-7df8d398ee4e)
- Pipeline package naming changed between pre-releases (a "Pipeline 0.9 names" findings PR) — [unity-meta-quest-skills PR #2](https://github.com/mirzaaghazadeh/unity-meta-quest-skills/pull/2)
- `hatayama/unity-ai-cli-bridge` is a community CLI bridge that calls Unity's official MCP tools from the command line (e.g. `Unity_GetConsoleLogs --json`) — [GitHub](https://github.com/hatayama/unity-ai-cli-bridge)
- In-editor Assistant: now has Ask, Agent and Plan modes, Skills, instant rollback of changes, and vision models for scene and project images — [Unity Discussions: Unity AI Beta 2026](https://discussions.unity.com/t/unity-ai-beta-2026-is-here/1703625); open beta for Unity 6 from about 1 May 2026 — [Unity Discussions](https://discussions.unity.com/t/unity-ai-s-open-beta-now-live-for-unity-6/1718560?amp=&amp=)
- Unity's own Assistant loads its Skills only in its Agent modes; external agents such as Claude Code use CLAUDE.md or their own skills, so a Unity-side SKILL.md may not be read by Claude Code — [gamedevllm.com](https://gamedevllm.com/en/unity-ai-skills-workflow-automation-en/)
- Pricing (secondary sources): Assistant included with Pro, Enterprise and Industry; Personal gets a 14-day trial then $10/month for 1,000 credits; models connected through the AI Gateway with your own key do not consume Unity credits; the CLI, MCP server and official plugins are free — [aigamer.gg guide](https://www.aigamer.gg/guides/unity-ai-mcp-claude-code); [Unity AI features page](https://unity.com/features/ai)
- Unity has dropped the "Unity AI" brand; its page now says "Unity's AI tools" — [aigamer.gg guide](https://www.aigamer.gg/guides/unity-ai-mcp-claude-code)
- A Discussions user reported Claude Code could not connect to Unity's MCP in AI Assistant 2.7 to 2.9 pre-releases and reverted to 2.6.0-pre.1 (single report) — [Unity Discussions](https://discussions.unity.com/t/cant-connect-claude-to-the-mcp/1718846)
- Version-requirement conflict for the old relay: Unity docs say 6000.0+, a third-party test on 6000.3.14f1 says 6.3 or newer — [3daistudio.com](https://www.3daistudio.com/3d-generator-ai-comparison-alternatives-guide/unity-mcp)

### Inferences
- The project's bridge (`relay_win.exe --mcp`, `Unity_RunCommand` and friends) is the deprecated path. It reportedly still works for existing projects, but new capability is going into the CLI and the official plugin's `unity-cli` skill assumes the CLI. The checked-in `tools/mcp/` tooling and the CLAUDE.md "Driving Unity" section are therefore tied to a deprecated transport; a planned migration, tested on 6000.6, is a reasonable backlog item rather than an emergency.
- Several relay limits documented in the project's CLAUDE.md (no `System.Reflection`, `ScreenCapture` refused with "User interactions are not supported for MCP tool calls", warnings reported as failures, game-view capture not working with composite entity ids) are properties of the old relay's runner. Whether the CLI's `eval`/MCP mode lifts them is not established by any source found, and must be tested, not assumed.
- Because the CLI can be invoked directly from a shell, the cloud session could in principle call it without MCP at all, which matters for the project's two-session split. This depends on a running local Editor (localhost only), so it does not remove the need for the terminal session.

### Gaps
- The CLI MCP mode's actual tool list, and whether it offers play-mode control, the Test Runner, profiler capture or game-view screenshots: the targeted search returned only third-party servers, not Unity's CLI reference.
- Whether Unity has announced an end-of-support date for the AI Assistant relay.
- Whether the CLI and `com.unity.pipeline` 1.0 are confirmed on 6000.6 specifically (only "6.0 LTS or later" and a community report on 6000.6.6f1 with beta.13 were found).
- Official Unity statement of the plugin's skill list and any roadmap for XR skills.
- Exact dates: the search summaries themselves noted inconsistent date metadata for the CLI 1.0 release.

## 3. Which community Unity MCP servers are most capable, and how do they compare with the official relay?

### Takeaway
`CoplayDev/unity-mcp` (MIT, about 16k stars, v10.3.0 in Oct 2026 per one blog) is the mature default and already covers play-mode control, async test runs, console reads and camera screenshots; `IvanMurzak/Unity-MCP` (Apache-2.0, about 4.7k stars) is the one to pick for custom tools and for agents working inside a built game. Both expose far more than the three relay tools this project uses, but the relay's `Unity_RunCommand` (arbitrary C#) is functionally a superset for anything scriptable.

### Cited Findings

**CoplayDev/unity-mcp ("MCP for Unity")**
- Most-starred community option; MIT; Python server; supports Unity 2021.3 LTS through 6.x; one source lists 47 tool entry points, another 50 tools and 24 clients; can enter, pause and stop Play mode, take camera screenshots and run tests — [StraySpark comparison](https://www.strayspark.studio/blog/best-unity-mcp-server-2026)
- Official docs say "40+ Unity Editor tools"; tools include `manage_scene` (load, save, create, get hierarchy), `read_console` (read or clear), `run_tests` (starts a test run asynchronously and returns a `job_id`), a camera group (Camera + Cinemachine presets, screenshots) and `manage_graphics` (rendering stats). No dedicated profiler tool surfaced — [README](https://raw.githubusercontent.com/CoplayDev/unity-mcp/main/README.md); [tool reference](https://coplaydev.github.io/unity-mcp/reference/tools); [CLI reference](https://coplaydev.github.io/unity-mcp/reference/cli)
- Stars: 13.3k on one directory page (likely stale); a third-party blog reports 15,976 stars as of 15 Nov 2026 and latest release v10.3.0 on 4 Oct 2026 — [mcprepository.com](https://mcprepository.com/CoplayDev/unity-mcp); [andrew.ooo](https://andrew.ooo/posts/unity-mcp-ai-game-development-bridge/)
- Also distributed on the Unity Asset Store as "MCP For Unity" — [Asset Store](https://assetstore.unity.com/packages/tools/integration/mcp-for-unity-384264)
- Coplay (the commercial sponsor) publishes its own comparison of its paid product against the open-source server — [Coplay docs](https://docs.coplay.dev/unity-mcp/coplay-comparison.md)
- Forks with near-identical descriptions exist (e.g. `czmomocha/unity-coplayDev-mcp`); confirm the owner before installing — [GitHub fork](https://github.com/czmomocha/unity-coplayDev-mcp)

**IvanMurzak/Unity-MCP**
- Self-described as "AI Skills, MCP Tools, and CLI for Unity Engine. Full AI develop and test loop"; any C# method can become a tool with one line; works inside a built game as well as the editor — [GitHub](https://github.com/IvanMurzak/Unity-MCP)
- Apache-2.0, with the RQL and Code-Exec components under a separate licence described in its FAQ — [wiki](https://github.com/IvanMurzak/Unity-MCP/wiki)
- Wiki reportedly lists 71 tools, 46 prompts and 1 resource — [StraySpark comparison](https://www.strayspark.studio/blog/best-unity-mcp-server-2026)
- About 4.7k stars and 419 forks (4,705 on the MCP Registry listing) — [GitHub MCP Registry](https://github.com/mcp/IvanMurzak/Unity-MCP); README states a Unity 2022.3 minimum; releases page showed packages published 24 Nov (year not shown), e.g. a 2.1.7 Timeline extension — [releases](https://github.com/IvanMurzak/Unity-MCP/releases)
- Has its own CLI that runs MCP tools and C# code in the Editor — [cli/README](https://github.com/IvanMurzak/Unity-MCP/blob/main/cli/README.md)
- A Japanese guide says it requires a cloud login, a factor for fully local setups (single source) — [issoh.co.jp](https://www.issoh.co.jp/tech/details/6890/)

**Others surfaced**
- `FunplayAI/funplay-unity-mcp`: `execute_code`, prompts/resources, keyboard and mouse input simulation, screenshots, play-mode automation, "performance analysis" (detail unknown) — [GitHub](https://github.com/FunplayAI/funplay-unity-mcp)
- `signal-loop/UnityCodeMcpServer`: `run_unity_tests` via `TestRunnerApi`, EditMode, PlayMode or both — [mcpservers.org](https://mcpservers.org/servers/signal-loop/unitycodemcpserver)
- `akiojin/unity-mcp-server`: ships a Claude plugin with a `unity-playmode-testing` skill — [skills.lc](https://skills.lc/akiojin/unity-mcp-server/akiojin-unity-mcp-server-claude-plugin-plugins-unity-mcp-server-skills-unity-playmode-testing-skill-md)
- `HuntNight/unity-mcp-advanced`: C# execution, automated screenshots, scene analysis, hot-reload modules — [GitHub](https://github.com/HuntNight/unity-mcp-advanced)
- `BOBWORKS-XR/CREATOR-WORKS-UNITY-MCP`: `get_console_logs`, `capture_unity_screenshot` — [Glama](https://glama.ai/mcp/servers/BOBWORKS-XR/CREATOR-WORKS-UNITY-MCP/tools/capture_unity_screenshot)
- `Codeturion/unity-api-mcp`: not an editor bridge; version-pinned Unity API lookup (2022, 2023, 6) to stop agents guessing signatures and deprecated calls — [GitHub](https://github.com/codeturion/unity-api-mcp); [PyPI](https://pypi.org/project/unity-api-mcp/)
- StraySpark's own Unity MCP server (beta): Windows only; its release page says Unity 6.0 LTS, 6.3 LTS and 6.6 have not been tested; no published benchmark — [StraySpark](https://www.strayspark.studio/blog/strayspark-unity-mcp-server-beta-verified-editing)
- Meta's unified MCP server in Meta XR Core SDK 207 supports agent runtime operations (Operator) — [Meta XR Core SDK downloads page](https://developers.meta.com/vr/downloads/package/meta-xr-core-sdk/)

**Positioning from guides**
- Guides generally recommend CoplayDev for breadth of client support and maturity, IvanMurzak for custom gameplay or testing tools exposed to the agent — [StraySpark comparison](https://www.strayspark.studio/blog/best-unity-mcp-server-2026)
- With the CLI available, one vendor blog argues MCP may not be needed at all if editor work is done by hand — [StraySpark: MCP vs CLI](https://www.strayspark.studio/blog/unity-mcp-vs-unity-cli-2026)

**Comparison against this project's relay (project facts from CLAUDE.md; server facts from the sources above)**

| Capability | AI Assistant relay (project today) | CoplayDev/unity-mcp | IvanMurzak/Unity-MCP | Meta XR Operator |
|---|---|---|---|---|
| Arbitrary C# in editor | Yes (`Unity_RunCommand`), no reflection, warnings count as failure | Not confirmed in snippets | Yes (Code-Exec, separate licence) | n/a |
| Play mode control | Only by scripting `EditorApplication.isPlaying` | Enter, pause, stop | Not confirmed | Launches app in Simulator or Link |
| Test Runner | Not exposed | `run_tests` (async `job_id`) | Claimed "full develop and test loop" | n/a |
| Console | `Unity_GetConsoleLogs` | `read_console` | Not confirmed | n/a |
| Screenshots | Scene view only in practice | Camera screenshots | Screenshot tools reported | Screenshots of the running XR app |
| Profiler | None | None found (`manage_graphics` stats only) | Not confirmed | Perfetto traces via `hzdb`/`metavr` |
| Runs inside a built game | No | No | Yes | Yes (dev build on headset) |
| Status | Deprecated | Active, v10.3.0 Oct 2026 | Active | Experimental |

### Inferences
- The three gaps the project works around today (game-view capture, test running, play-mode control without polling hacks) are exactly what CoplayDev's server advertises. Its game-view screenshot behaviour on 6000.6 through an XR rig is untested by any source found.
- IvanMurzak's runtime mode is the only thing found that could let an agent inspect state inside a Quest build, the project's blind spot for Single Pass Instanced stereo bugs that Link cannot show. No source confirms it works on Android/Quest.
- Meta XR Operator plus `hzdb`/`metavr` is the more direct route to on-device verification (screenshots, logs, Perfetto), but Operator requires Meta XR Core SDK v207+, which this OpenXR + XRI project may not have installed. Adding it is a dependency decision, not a free install. The device-side `hzdb` tools should not need the Core SDK, but that is unverified.
- The CLAUDE.md rule "only one `unity-editor` at a time" exists because the relay is a single shared connection. Running a second MCP server in the same Editor adds another channel that can trigger domain reloads under the first; treat any second bridge as subject to the same rule.
- The project's CLAUDE.md warns that `PlayerBuildInterface.CompilePlayerScripts` crashes the editor through the relay. Broad-tool servers that expose build tools make such calls easier for an agent to reach by accident.

### Gaps
- No head-to-head benchmark of the servers exists in the sources found.
- Tool-level confirmation for IvanMurzak (play mode, tests, console, profiler) and exact CoplayDev screenshot semantics (game view vs camera render).
- Whether either server is tested on 6000.6, with Input System only, or with OpenXR active.
- `CoderGamester/mcp-unity`: named in my query but nothing about it surfaced.
- No Unity-specific security advisory or CVE for any of these servers was found; that is absence of search results, not evidence of safety.

## 4. Are there skills or agents for testing, profiling, shader work, Built-in RP to URP migration, Android/Quest builds and CI?

### Takeaway
Coverage is thin and scattered: builds, Quest store submission and device debugging are served (Unity `unity-cli`, Meta's skills, `unity-meta-quest-skills`), CI has one GameCI skill, testing has one play-mode skill tied to a specific MCP server, and I found nothing for Built-in RP to URP migration or for stereo/Single Pass Instanced shader authoring.

### Cited Findings
- **CI:** a `unity-ci` skill (`bigdra50/skills`) builds GameCI pipelines, describing `game-ci/unity-test-runner@v4` for EditMode/PlayMode tests with results and coverage, and recommends pinning the Unity version — [skills.lc](https://skills.lc/bigdra50/skills/bigdra50-skills-devops-unity-ci-skill-md)
- **Testing:** `unity-playmode-testing` skill ships with `akiojin/unity-mcp-server` — [skills.lc](https://skills.lc/akiojin/unity-mcp-server/akiojin-unity-mcp-server-claude-plugin-plugins-unity-mcp-server-skills-unity-playmode-testing-skill-md); Unity's `unity-cli` skill covers running tests and reading logs — [Unity blog (Codex)](https://unity.com/blog/unity-plugin-codex); no dedicated Unity Test Framework skill surfaced in a targeted search — [search result set incl. Unity-Agent-Expert](https://github.com/Ulysses-Alv/Unity-Agent-Expert/blob/main/skills/unity-animation/SKILL.md)
- **Play-mode testing limits:** input simulation covers keyboard and mouse only, with no gamepad or touch; Reddit users quoted say an agent "can't poke at live state" so runtime bugs remain the developer's to find — [StraySpark: play-mode testing](https://www.strayspark.studio/blog/ai-agent-play-mode-testing-unity)
- **Profiling/performance:** `unity-performance` (Nice-Wolf-Studio) — [TypingMind listing](https://www.typingmind.com/skills/nice-wolf-studio-unity-performance); "Unity Perf Audit" (JulianKerignard) — [skills.sh](https://www.skills.sh/juliankerignard/unity-skills); `hz-unity-code-review` reviews for Quest performance and VR pitfalls — [Cursor marketplace](https://cursor.com/marketplace/skills/hz-unity-code-review); Perfetto traces through Meta's CLI skills — [unity-meta-quest-skills](https://github.com/mirzaaghazadeh/unity-meta-quest-skills)
- **Shaders:** `adevra/unity-shader-agent-skills`, seven skills for mobile GPUs and WebGL — [GitHub](https://github.com/adevra/unity-shader-agent-skills). A targeted search for stereo or Single Pass Instanced coverage in it returned nothing about the repo.
- **Stereo reference (not a skill):** Unity's docs say custom shaders need manual changes in every pipeline; unmodified shaders render only to the first slice (one eye); the fix is `UNITY_SETUP_INSTANCE_ID()`, `UNITY_INITIALIZE_OUTPUT(v2f, o)` and `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO()` in the vertex function; Shader Graph in the Built-in RP is an exception to automatic support; deferred rendering in Built-in RP does not support single-pass instancing — [Unity 6.6 manual](https://docs.unity.com/en-us/engine/6000.6/manual/xr/graphics/stereo-rendering/single-pass-instancing); Meta says Multiview is the default stereo mode for OpenXR on Quest — [Meta docs](https://developers.meta.com/horizon/documentation/unity/unity-single-pass/)
- **Builds:** `unity-build-pipeline` skill — [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/unity/unity-build-pipeline/SKILL.md); Unity's `unity-cli` covers builds — [Unity blog (Codex)](https://unity.com/blog/unity-plugin-codex); `m4bwav/unity-agent` covers headless batchmode — [GitHub](https://github.com/m4bwav/unity-agent)
- **Quest shipping:** `hz-store-submit` and store-upload skills, with dashboard findings from real submissions — [SKILL.md](https://github.com/mirzaaghazadeh/unity-meta-quest-skills/blob/main/skills/meta-official/hz-store-submit/SKILL.md); [PR #1](https://github.com/mirzaaghazadeh/unity-meta-quest-skills/pull/1)
- **XR Simulator:** `hz-xr-simulator-setup` — [vr.org](https://vr.org/articles/meta-quest-agentic-tools-hzdb-native-vr-development)
- **URP:** Unity's official skills include URP coverage — [claudeai.directory](https://www.claudeai.directory/plugins/unity). No result in a targeted search mentioned Built-in RP to URP migration — [search result set incl. Besty0728/Unity-Skills](https://github.com/Besty0728/Unity-Skills)

### Inferences
- The project's most distinctive risk (shaders without stereo macros breaking one eye on-device, invisible on Link) has no off-the-shelf skill. The project's own `docs/SHADER_STEREO_AUDIT.md` plus the Unity 6.6 manual page above are better source material for a project-local skill than anything downloadable.
- A project-local skill for "Built-in RP on Quest" would also guard against the URP bias of Unity's official skills.
- GameCI on a Quest project needs an Android-capable Unity licence and image; the `unity-ci` skill's applicability to 6000.6 images is unverified.
- Keyboard-and-mouse-only input simulation fits the project's desktop mouse mode, so agent-driven play-mode checks are feasible for the desktop path but not for hand interaction.

### Gaps
- The contents of `adevra/unity-shader-agent-skills` (Built-in RP vs URP, any stereo guidance): not retrievable.
- Whether Unity's official plugin has a testing, profiler or shader skill: names not confirmed.
- No skill found for the Unity Profiler's data export, Memory Profiler, or OVR Metrics.
- No skill or agent found for Built-in RP to URP migration.
- No skill found specific to XR Interaction Toolkit 3 other than `unity-xr` (pinned to XRI 3.3.1).

## 5. What do practitioners report about quality and pitfalls?

### Takeaway
Three themes recur: agents default to stale Unity APIs unless the exact editor version is pinned; anything inside the editor (serialised values, prefab overrides, post-reload compile state, play mode) is still unreliable; and third-party skills are an unvetted supply chain, with Snyk's Feb 2026 audit finding flaws in about 37% of public skills and 76 confirmed malicious ones.

### Cited Findings

**API hallucination and version drift**
- Saying "Unity 6" in CLAUDE.md still spans several LTS lines with real API differences; pin the exact editor string from `ProjectSettings/ProjectVersion.txt`. Claude Code tends to reach for the legacy static `Input` API by default (training-data skew) — [The Prompt Shelf guide](https://thepromptshelf.dev/blog/claude-code-unity-guide-2026/)
- `unity-api-mcp` exists specifically to stop agents guessing signatures, namespaces and deprecated calls; its README warns that serving the wrong API version is a known failure mode and to set the version explicitly — [GitHub](https://github.com/codeturion/unity-api-mcp)
- Skill collections pin to particular versions: Nice-Wolf-Studio to 6.3 LTS docs with XRI 3.3.1; Besty0728 to a 2022.3+ baseline — [Nice-Wolf-Studio](https://github.com/Nice-Wolf-Studio/unity-claude-skills); [Besty0728](https://github.com/Besty0728/Unity-Skills)
- Skill and tool counts in READMEs are unreliable self-descriptions: one repo says 20 skills in its tagline and 35 in its body — [Nice-Wolf-Studio](https://github.com/Nice-Wolf-Studio/unity-claude-skills)

**What works and what does not (vendor-authored; StraySpark sells a competing MCP server)**
- Works: reading and writing C#, large refactors, boilerplate, narrowing bugs from crash logs ("not always right") — [StraySpark](https://www.strayspark.studio/blog/claude-code-unity-what-works-2026)
- Weak: serialised values, prefab overrides, compile results after a domain reload, play mode — [StraySpark](https://www.strayspark.studio/blog/claude-code-unity-what-works-2026)
- Connection problems are common: Claude Code does not start servers from a project's `.mcp.json` until approved, and the project config only loads when Claude Code starts in that folder — [StraySpark: MCP not working](https://www.strayspark.studio/blog/unity-mcp-not-working-fix-connection-2026)
- Scene YAML and `.meta` files are a known trap for direct file edits — [The Prompt Shelf guide](https://thepromptshelf.dev/blog/claude-code-unity-guide-2026/)

**Churn in official tooling**
- Unity's CLI and Pipeline package changed command and tool names across pre-releases, and skills written against one beta needed corrections — [unity-meta-quest-skills PR #2](https://github.com/mirzaaghazadeh/unity-meta-quest-skills/pull/2)
- AI Assistant pre-releases 2.7 to 2.9 reportedly broke the Claude Code connection for one user — [Unity Discussions](https://discussions.unity.com/t/cant-connect-claude-to-the-mcp/1718846)

**Security of third-party skills and MCP servers**
- Snyk's ToxicSkills audit (Feb 2026) covered 3,984 skills from ClawHub and skills.sh: 36.8% (1,467) had at least one security flaw, 13.4% (534) a critical one — [Snyk](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)
- Confirmed malicious payloads numbered 76; the "1,467" in Snyk's headline is the any-flaw figure; 91% of confirmed malicious skills combined prompt injection with malicious code, typically in the SKILL.md body itself; 8 were still live at publication — [agensi.io summary](https://www.agensi.io/learn/toxicskills-clawhavoc-agent-skills-security-crisis-2026); [Snyk](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)
- 17.7% of sampled skills pull third-party content at execution time, an indirect prompt-injection path a publish-time audit misses — [llm-hacking.com](https://www.llm-hacking.com/hacks/agent-skills-supply-chain-malware.md/)
- Cloud Security Alliance published a research note on SKILL.md context poisoning as a supply-chain surface (6 May 2026) — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-skill-md-agent-context-poisoning-20260506/)
- Snyk's `mcp-scan` can check skills (`uvx mcp-scan@latest --skills`) — [rohitraj.tech guide](https://rohitraj.tech/notes/audit-agent-skills-security-claude-code-2026)
- MCP in general: OX Security (April 2026) described user-controlled input flowing into command execution in the reference SDKs' STDIO transport — [OX Security](https://www.ox.security/blog/mcp-supply-chain-advisory-rce-vulnerabilities-across-the-ai-ecosystem/); CSA says it spans all officially supported SDKs — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mcp-design-rce-protocol-attack-surface-202/); over 30 MCP CVEs were filed in Jan to Feb 2026 — [heyuan110.com](https://www.heyuan110.com/posts/ai/2026-03-10-mcp-security-2026/)
- skills.sh ranks by install telemetry, not by review — [rywalker.com](https://rywalker.com/research/skills-sh)
- Look-alike forks of popular repos exist for both major MCP servers (`czmomocha/unity-coplayDev-mcp`, `codingwatching/Unity-MCP-IvanMurzak`, `q-qp-p/IvanMurzak-Unity-MCP`) and for Meta's tools (`heisejason-png/agentic-tools`) — [fork](https://github.com/czmomocha/unity-coplayDev-mcp); [fork](https://github.com/q-qp-p/IvanMurzak-Unity-MCP); [fork](https://github.com/heisejason-png/agentic-tools)

### Inferences
- The legacy-`Input` bias is a live hazard here: the project is Input System only since CS-354 and `UnityEngine.Input` throws. Any imported skill that shows `Input.GetKey` examples would actively regress the project. Grep candidate skills for `Input.Get`, `OVR`, `GetInstanceID` and URP-only includes before adopting.
- A Unity editor bridge that executes arbitrary C# is, by design, code execution on the developer's machine. Combined with a skill that fetches remote content, a prompt injection becomes editor-level code execution with access to signing keys and the Quest device. The project's existing practice of checked-in, reviewed tooling under `tools/mcp/` is the safer pattern; third-party skills should be vendored at a pinned commit and read in full, not installed live from a marketplace.
- Install counts and star counts are popularity signals only; the Snyk findings show registries do not filter malicious content reliably.
- First-party sources (Unity, Meta) carry lower supply-chain risk but higher relevance risk for this stack (URP bias; Meta XR SDK bias).

### Gaps
- No Reddit (r/Unity3D, r/ClaudeAI) threads or YouTube write-ups were retrieved; practitioner evidence here is blogs, vendor posts and one Unity Discussions thread. The Reddit quotes are second-hand via StraySpark.
- No independent evaluation of whether any Unity skill measurably improves agent output was found.
- No reports specific to Unity 6000.6, Built-in RP, or XRI 3 with these tools.
- No Unity-specific malicious skill or compromised Unity MCP server was reported in the sources found; the security findings are ecosystem-wide.
- The 22,511-skill follow-up audit mentioned alongside ToxicSkills was not verified.
