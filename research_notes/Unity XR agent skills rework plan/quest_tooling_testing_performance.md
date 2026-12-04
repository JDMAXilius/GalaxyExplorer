# Quest / OpenXR developer tooling, agent integrations and automated verification for Unity XR apps (as of 4 Dec 2026)

**Method and evidence level.** 17 tool calls. All findings below are **snippet-only** (taken from search-engine result summaries). No page could be opened this session. `developers.meta.com`, `unity.com` and `docs.unity3d.com` are outside this cloud session's network allowlist (DNS failure). `npmjs.com` returned HTTP 403. GitHub repos (`meta-quest/agentic-tools`) are not enabled for this session's `gh` access. A report writer should treat each item as "reported by the cited page's search snippet" rather than "verified by reading the page". To get page-level verification, the user has to allow those three hosts in the session's network settings. Dates are the page date where the snippet gave one, or else the date the search ran (4 Dec 2026).

Target stack for the inferences: Unity 6000.6, Built-in RP (BiRP), OpenXR + XRI 3 + XR Hands, Android Single Pass Instanced, Quest 3 passthrough, plus a desktop mouse mode. The project's CLAUDE.md says the Windows/Link build is Multi Pass.

---

## 1. Meta agent tooling: MCP server, agent skills, AI-assistant integration for Horizon OS / Quest (2026)

### Takeaway
Yes. Meta ships an official CLI plus MCP server for AI agents. It was first called **hzdb** (Horizon Debug Bridge) and has been renamed **metavr** (Meta VR CLI); `hzdb` remains a permanent alias. It provides device management, app install/launch, files, logcat, shell, screenshots, Perfetto performance traces, Meta docs search and a 3D asset search, through 40+ MCP tools. Meta also publishes an official agent-skills plugin, **meta-quest/agentic-tools** (13 skills for Claude Code, Copilot CLI and Cursor). Meta Quest Developer Hub (MQDH) and a VS Code/Cursor extension both bundle the MCP server.

### Cited Findings
- Meta's docs page "Enable AI tools with MCP for Meta Horizon OS developers" describes hzdb as a combined CLI and MCP server that connects AI assistants and developers to Quest tools. Every tool the MCP server offers can also be run from the command line, with or without an agent. — [Meta docs: ts-mqdh-mcp (web)](https://developers.meta.com/horizon/documentation/web/ts-mqdh-mcp/); also a native/android copy: [Meta docs: ts-mqdh-mcp (native)](https://developers.meta.com/horizon/documentation/native/android/ts-mqdh-mcp/) (snippet-only, undated in snippet)
- Launch command: `npx -y @meta-quest/hzdb mcp server`. **MQDH bundles the MCP server and has a settings UI for connecting your AI agent.** The same doc warns that an `npm error 404 Not Found` means the package may not be published yet. — [Meta docs: ts-mqdh-mcp](https://developers.meta.com/horizon/documentation/web/ts-mqdh-mcp/) (snippet-only)
- The npm package `@meta-quest/hzdb` lists device management, app control, file operations, log viewing, shell access, performance tracing, documentation search and asset search, with "40+ tools" in the MCP server. — [npm @meta-quest/hzdb](https://www.npmjs.com/package/@meta-quest/hzdb) (snippet-only; direct fetch got 403)
- One-line registration for Claude Code: `npx -y @meta-quest/hzdb mcp install claude-code`. — [skills.lc: hzdb-cli skill (mirror of meta-quest/agentic-tools)](https://skills.lc/meta-quest/agentic-tools/meta-quest-agentic-tools-skills-hzdb-cli-skill-md) (snippet-only, third-party mirror)
- **Rename:** "Meta VR CLI was formerly named Horizon Debug Bridge (hzdb)". The `hzdb` command still works as an alias and the `@meta-quest/hzdb` npm package still works, and Meta describes both as permanent. The listed command groups are `metavr device | app | capture | files | log | shell | perf | docs | asset | adb | mcp`. — [Meta VR CLI overview](https://developers.meta.com/vr/essentials/metavr-overview/); package [npm @meta-quest/metavr](https://www.npmjs.com/package/@meta-quest/metavr) (snippet-only; search summary put the newest sources at about 24–71 days old, i.e. roughly Sep–Nov 2026)
- A VS Code/Cursor extension, "Meta VR" (`meta.meta-vr-dev`), bundles the CLI and registers its MCP server. Its changelog says it replaced the bundled hzdb CLI with metavr. — [VS Marketplace: Meta VR](https://marketplace.visualstudio.com/items?itemName=meta.meta-vr-dev); [Socket analysis](https://socket.dev/vscode/package/meta.meta-vr-dev) (snippet-only)
- **Agent skills:** `meta-quest/agentic-tools` is an agent-skills plugin for Claude Code, GitHub Copilot CLI and Cursor with 13 skills for Meta Quest development. Install with `/plugin marketplace add meta-quest/agentic-tools` and then a plugin install step. — [GitHub meta-quest/agentic-tools](https://github.com/meta-quest/agentic-tools); forks [heisejason-png/agentic-tools](https://github.com/heisejason-png/agentic-tools), [darktable/agentic-tools](https://github.com/darktable/agentic-tools) (snippet-only)
- Skill names seen in mirrors include `hzdb-cli`, `hz-vr-debug`, `hz-perfetto-debug` and an hzdb perf skill. — [skills.lc hz-vr-debug](https://skills.lc/meta-quest/agentic-tools/meta-quest-agentic-tools-skills-hz-vr-debug-skill-md); [skills.lc hzdb-cli](https://skills.lc/meta-quest/agentic-tools/meta-quest-agentic-tools-skills-hzdb-cli-skill-md) (snippet-only)
- Concrete commands: `hzdb log` is a shortcut for `adb logcat`, and `hzdb adb logcat` handles streaming, regex and multi-tag filtering. `hzdb capture screenshot -o <file>` saves a headset screenshot. `perf capture` records a Perfetto trace. — search summary of [meta-quest/agentic-tools](https://github.com/meta-quest/agentic-tools) and [skills.lc](https://skills.lc/meta-quest/agentic-tools/meta-quest-agentic-tools-skills-hzdb-cli-skill-md) (snippet-only)
- Meta's own sample repo `oculus-samples/Unity-FirstHand` now has an `AGENTS.md`, so Meta's Unity samples are being prepared for coding agents. — [Unity-FirstHand AGENTS.md](https://github.com/oculus-samples/Unity-FirstHand/blob/main/AGENTS.md) (snippet-only; contents not read)
- Meta's Spatial SDK docs include an "AI tooling overview" page. — [Meta: AI tooling overview (Spatial SDK)](https://developers.meta.com/horizon/documentation/spatial-sdk/ts-ai-tooling-overview/) (snippet-only; contents not read)
- Meta's developer blog post "Build faster and earn more: helping VR developers succeed on Meta Quest" appeared in the results for this query. — [Meta blog](https://developers.meta.com/horizon/blog/build-faster-and-earn-more-helping-VR-developers-succeed-on-meta-quest/) (snippet-only; exact content about AI tooling not visible)
- Community workflows:
  - `meta-quest-agent-workflow` (GeorgeFejer91 / MesmerPrism) offers "ADB, hzdb, screenshots, watchdogs, and validation" scripts. It recommends that app lifecycle, file mutation, device settings, shell commands, network forwarding and Perfetto capture each get an explicit operator decision before they run. — [GeorgeFejer91/meta-quest-agent-workflow](https://github.com/GeorgeFejer91/meta-quest-agent-workflow); [MesmerPrism/meta-quest-agent-workflow](https://github.com/MesmerPrism/meta-quest-agent-workflow)
  - Another guide routes every device-side action (install, launch, logs, screenshot, capture, manifest inspection) through hzdb rather than raw adb. — [Agentic XR Development workflow guide](https://educatian.github.io/agentic-xr-workflow/)
  - `mirzaaghazadeh/unity-meta-quest-skills` is a Claude Code skill library for Unity Quest games that covers the Unity CLI and Horizon Store shipping. — [GitHub](https://github.com/mirzaaghazadeh/unity-meta-quest-skills)
  - All three are snippet-only and unofficial.
- Press and blog coverage says the MCP server lets an assistant deploy builds to a Quest, capture performance traces, search Meta's docs and walk through store submission. — [vr.org article](https://vr.org/articles/meta-quest-agentic-tools-hzdb-native-vr-development); [vr.org toolkit 2026](https://vr.org/vr-game-development); [Medium, D. Murcia](https://medium.com/@danielmurcia_59254/building-xr-games-for-meta-quest-with-ai-agents-claude-antigravity-and-the-agentic-tools-nobody-ea6185144868); [note.com gyokuto15](https://note.com/gyokuto15/n/n3f26b1d8477a?hl=en) (secondary; snippet-only)
- Caution: aggregator sites label this a "Meta Horizon OS MCP" and call it "the only official path". Meta's own pages don't use that label. Unrelated "Meta MCP" articles cover the Ads, Graph API and WhatsApp APIs, not Quest. — [navoto.com](https://navoto.com/meta-mcp-integrations/) (shown only to flag the naming confusion)

### Inferences
- For this project, metavr/hzdb fills the Quest-side gap in the existing tooling. The Unity MCP relay drives the editor, while metavr MCP would handle the headset: install the APK, launch it, tail logcat, take headset screenshots and record Perfetto traces. Both would live in the [TERM] track.
- The headset screenshot capability matters here. The relay cannot use `ScreenCapture.CaptureScreenshot` and only captures the scene view (CLAUDE.md). `metavr capture screenshot` from the device would be the only agent-accessible way to see the real **Android SPI** composited image, both eyes plus passthrough. That is the build CLAUDE.md says a Link session cannot verify.
- `metavr docs` search is a way to ground agents in current Meta docs. That matters because Meta's doc hosts may be unreachable from cloud sessions, as they were here.
- Because the community guides recommend operator gating for app lifecycle, shell, settings and perf capture, mirroring that in `.claude` permissions would be sensible: allow read-only log and screenshot actions, ask before install, shell and settings changes.

### Gaps
- I could not open any page, so these are unverified: the exact MCP tool list, whether screen recording (video) exists as well as screenshots, the minimum Horizon OS and MQDH versions, the rename date, and whether metavr was announced at Connect 2026.
- I couldn't confirm the names and count of the 13 skills in `meta-quest/agentic-tools`, or whether any skill is Unity-specific or Unity-OpenXR-specific.
- I found nothing on an Immersive Web SDK–specific agent tool beyond the web copy of the MCP doc page.

---

## 2. Headset-free verification: XR Interaction Simulator, XR Device Simulator, Meta XR Simulator, stereo bugs

### Takeaway
XRI 3.x's **XR Interaction Simulator** replaces the XR Device Simulator. In XRI ≥ 3.5 plus XR Hands ≥ 1.8 it adds **hand simulation** (poke, pinch, grab), so input logic can be exercised in the editor without a headset. **Meta XR Simulator v83+** is now a standalone OpenXR runtime (Windows and macOS) and the Unity package is deprecated, but it is documented to work with apps built on **Meta Core SDK v83+**. Support for a pure Unity OpenXR app without the Core SDK is unconfirmed. No simulator was found that reproduces Android Single Pass Instanced / multiview, so Android stereo bugs still need a device or a real build.

### Cited Findings
- XRI docs flag a newer successor to the XR Device Simulator: "A newer simulator called XR Interaction Simulator is now available." — [XRI 3.3: XR Device Simulator](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.3/manual/xr-device-simulator.html); [XRI 3.1: XR Interaction Simulator](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.1/manual/xr-interaction-simulator.html) (snippet-only)
- Hands Simulation ships in the XR Interaction Simulator from **XRI 3.5** and **XR Hands 1.8**, bringing "full hand tracking development experience to the Unity Editor so you can iterate without a headset". — [Unity blog: Hand tracking tools (XR Hand Capture & Simulation)](https://activation.unity3d.com/blog/hand-tracking-tools-for-unity-xr) (snippet-only; promotional)
- Hand pose bindings for poke, pinch, grab and others are set in the "XR Device Hand Controls" asset. Pressing a bracket key twice switches between Controller and Hand mode. — [XRI 3.1 XR Interaction Simulator overview](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.1/manual/xr-interaction-simulator-overview.html) (snippet-only)
- The older XR Device Simulator drove a controller and HMD from mouse and keyboard and was "primarily designed as an Editor-only testing tool". It shipped hand-expression captures for simulated hands. — [XRI 3.0 XR Device Simulator overview](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.0/manual/xr-device-simulator-overview.html); [XRI 3.0 samples](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.0/manual/samples-xr-device-simulator.html) (snippet-only)
- **Meta XR Simulator v83** is a major update. It ships as a standalone installer for Windows and macOS, the Unity package is no longer needed, and it "works with any OpenXR app built on Meta Core SDK v83 or later". Older Core SDK versions may not work. The `meta.xr.simulator` package is deprecated as of v83. — [Meta XR Simulator (Windows) 83.0 download notes](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/83.0/); [Meta XR Simulator overview (native)](https://developers.meta.com/horizon/documentation/native/xrsim-intro/) (snippet-only)
- Only one OpenXR runtime can be active, so activating XR Simulator deactivates others such as Quest Link. v83 adds a rebuilt UI, a synthetic environment selector that replaces the old external SES tool, and better MR room support. 83.2 fixes a Windows auto-update bug. — [Meta XR Simulator 83.0](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/83.0/); [Mac ARM 83.2](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-mac-arm/83.2/?view=full_width); [Meta Q4 developer recap](https://developers.meta.com/vr/blog/q4-developer-recap-whats-new-across-meta-horizon-os/) (snippet-only)
- **Superseded guidance (pre-v83 docs):** the menu and toolbar controls came from the Core SDK, and projects without the Core SDK should use "global activation" instead. In non-Core projects the "Deactivate" menu item didn't work properly, which only mattered on macOS with another OpenXR runtime. One page suggested removing `com.meta.xr.simulator` and using the simulator's toggle to make it the active OpenXR runtime. macOS needs Apple Silicon, Unity OpenXR Plugin ≥ 1.13.0 and Meta XR SDK ≥ v66. — [Meta: unity-simulate-xrsim](https://developers.meta.com/horizon/documentation/unity/unity-simulate-xrsim/); [Meta: xrsim-getting-started](https://developers.meta.com/horizon/documentation/unity/xrsim-getting-started/) (snippet-only)
- Unity's OpenXR plugin manual has a foveated-rendering support reference for 6000.6. It is relevant here only because stereo and foveation features are pipeline-dependent; see §4. — [Unity 6000.6 foveated rendering support reference](https://docs.unity.com/en-us/engine/6000.6/manual/xr/graphics/foveated-rendering/support) (snippet-only)

### Inferences
- **Recommended no-headset stack for this project:**
  - (1) XR Interaction Simulator with Hands Simulation, after upgrading to XRI ≥ 3.5 and XR Hands ≥ 1.8, to drive poke, pinch and grab through the real XRI interactors in Play mode.
  - (2) The existing desktop mouse mode as a second path.
  - (3) Unity Test Framework tests that queue Input System events, which the project already does through the relay (CLAUDE.md).
- **Meta XR Simulator is probably not usable as-is.** The project runs Unity OpenXR without the Meta XR Core SDK (inferred from CLAUDE.md's stack), and v83's notes tie compatibility to Core SDK v83+. Pre-v83 docs say non-Core projects could use "global activation" as a generic OpenXR runtime, so it may still load. That needs one test on the Windows machine. It would also force a single active runtime, displacing Link while it runs.
- **Stereo SPI/multiview bugs cannot be caught headset-free with confidence.** Any simulator runs the Windows/Standalone OpenXR settings, which this project stores as Multi Pass (`m_renderMode: 0`, per CLAUDE.md), not Android SPI. Partial mitigations:
  - (a) Temporarily set the Standalone render mode to Single Pass Instanced and run under Meta XR Simulator or Link. This exercises `UNITY_VERTEX_INPUT_INSTANCE_ID`/`UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX` paths on D3D11, but the result is not identical to Vulkan/GLES multiview on Android.
  - (b) A static shader lint that checks every custom shader for the stereo macros (the `docs/SHADER_STEREO_AUDIT.md` approach).
  - (c) A device capture through `metavr capture screenshot`, which captures the composited frame, to check both eyes.
  - All three are my inference, not sourced.

### Gaps
- No source confirmed whether Meta XR Simulator v83+ runs a Unity OpenXR app that has no Meta Core SDK. No source said whether the simulator supports SPI on D3D, or whether it simulates passthrough for non-Core apps.
- No source documented the XR Interaction Simulator's limits, such as whether it covers XR Hands gestures beyond poke, pinch and grab, or whether it works in batchmode or headless CI.
- The current XRI and XR Hands versions shipping with 6000.6 weren't confirmed.

---

## 3. Automated testing: Unity Test Framework for XR, Input System fixtures, graphics tests, on-device runs, GameCI

### Takeaway
GameCI supports Unity 6 Android builds and edit- and play-mode test runs on GitHub Actions. `unity-builder` reached v6, though its docs still show v4. Nothing in the results covered XR-specific play-mode testing, graphics/screenshot tests for XR, or open-source Quest projects with real test suites. Those parts of the answer rest on background knowledge, flagged below.

### Cited Findings
- The GitHub Marketplace lists `game-ci/unity-builder` **v6.0.0** as latest, while the GameCI docs still say "Version: v4 (current)" and show `@v4` in examples, with some snippets referencing `@v6`. — [Marketplace: unity-builder](https://github.com/marketplace/actions/unity-builder); [GameCI Builder docs](https://game.ci/docs/github/builder/) (snippet-only; docs and Marketplace disagree)
- Android builds run on Ubuntu runners. If you only need an APK, `unity-builder` produces one. There is also a Google Play deployment guide. — [game-ci/unity-actions](https://github.com/game-ci/unity-actions); [GameCI getting started](https://game.ci/docs/github/getting-started/); [GameCI Android deployment](https://game.ci/docs/github/deployment/android/) (snippet-only)
- `game-ci/unity-test-runner` supports edit mode, play mode and "all" modes. A typical workflow runs a test job (`unity-test-runner@v4`, secrets `UNITY_LICENSE`/`UNITY_EMAIL`/`UNITY_PASSWORD`) and then a dependent build job. — [Schmiggolas GameCI guide (2024)](https://schmiggolas.dev/posts/2024/gameci/); [DeepWiki: supported actions](https://deepwiki.com/game-ci/unity-actions/1.1-supported-actions-and-platforms) (snippet-only)
- A Unity 6 migration example moves to `unity-builder@v6`, pins the CLI version and uses account login (`UNITY_EMAIL`/`UNITY_PASSWORD`) instead of a `.ulf` licence file. — [tkada/gameci_sample PR #1](https://github.com/tkada/gameci_sample/pull/1) (snippet-only; single unofficial example)
- GameCI also offers a remote builder for larger builds. — [GameCI remote builder](https://game.ci/docs/github/remote-builder) (snippet-only)

### Inferences
These come from background knowledge and were not verified this session. A report writer should label them that way or drop them.
- The Input System package ships an `InputTestFixture` for play- and edit-mode tests. It adds virtual devices (`InputSystem.AddDevice<Mouse>()`, XR controllers and HMD) and queues state events. That is the same mechanism the project already uses through the relay, so moving those relay "smoke walks" into UTF `[UnityTest]` play-mode tests would make them CI-runnable.
- Unity has a Graphics Test Framework (`com.unity.testframework.graphics`) for image-comparison tests with reference images per platform/API. Used against a desktop camera it could guard non-stereo visuals. It won't validate Android SPI unless run on-device.
- UTF can build a player with tests and run it on a connected Android device: Test Runner's "Run on player", or `-runTests -testPlatform Android` from the command line. Results return over the network or adb. For Quest that needs a tethered headset and a self-hosted runner, which GameCI's Ubuntu runners cannot provide.
- Practical split for this repo:
  - CI (GameCI) runs compile, edit-mode tests, desktop play-mode tests with simulated input, a shader stereo-macro lint, and the Android APK build.
  - The [TERM] session runs on-device checks through metavr/hzdb: install, launch, logcat errors, screenshots and Perfetto.

### Gaps
- I found no open-source Quest/Unity project with a substantial automated XR test suite. Searches returned none. `oculus-samples` repos weren't confirmed to ship tests.
- I didn't confirm whether XRI or XR Hands ship test helpers (simulated hand input in tests), or whether the XR Interaction Simulator runs under `-batchmode`.
- I didn't confirm GameCI support for Unity 6000.6 specifically, or Docker image availability for 6000.6 with Android modules.

---

## 4. Quest 3 performance: BiRP vs URP in Unity 6, ASW / foveation / GPU Resident Drawer, Meta tools, VRC requirements

### Takeaway
BiRP's **deprecation formally began in Unity 6.5**. It stays available through the **Unity 6.7 LTS** lifecycle, with support at least to **end of 2028** (2029 for Enterprise/Industry), and no removal version has been announced. On Quest, Unity's SRP foveated-rendering path and Application SpaceWarp are URP features. BiRP gets foveation only through Meta's legacy Core SDK path. Store performance requirement: a **72 Hz** minimum refresh rate, with a rendering floor of **60 fps**, or **30 fps with Application SpaceWarp**, and 120 Hz is allowed. The VRC page was updated **19 Aug 2026**.

### Cited Findings
- **BiRP deprecation:**
  - Unity's "Render Pipelines strategy for 2026" says the formal deprecation of BiRP starts in **6.5**. BiRP remains in **6.7 LTS**, supported at least through **end of 2028** (2029 for Enterprise/Industry). — [Unity: Render Pipelines strategy for 2026](https://unity.com/topics/render-pipelines-strategy-for-2026); [gamedev.net: Unity 6.5 released](https://gamedev.net/news/3972-unity-65-released/); [80.lv](https://80.lv/articles/unity-unveils-2026-render-pipelines-strategy/) (snippet-only)
  - The 6.5 manual's BiRP→URP upgrade guide repeats the 6.7 LTS guarantee. — [Unity 6000.5 manual: upgrading from BiRP](https://docs.unity3d.com/6000.5/Documentation/Manual/urp/upgrading-from-birp.html) (snippet-only)
  - No official removal version. Forum posts speculate about removal in a later "Unity Next" and say Unity will watch usage first. — [Unity Discussions: Unified Rendering](https://discussions.unity.com/t/unified-rendering/1519264/270); [Unified renderer after 6](https://discussions.unity.com/t/unified-renderer-coming-to-unity-next-gen-after-6/1522190) (forum; informal)
  - The 6000.6 manual still has a "Using the Built-In Render Pipeline" page and a "choose a render pipeline" landing page. — [Unity 6000.6 BiRP page](https://docs.unity.com/en-us/engine/6000.6/manual/render-pipelines/built-in-render-pipeline.md); [6000.6 choose a pipeline](https://docs.unity3d.com/6000.6/Documentation/Manual/choose-a-render-pipeline-landing.html) (snippet-only)
- **Foveated rendering:**
  - Unity's manual: "Unity does not support foveated rendering in projects using the Built-In Rendering Pipeline", except through provider plug-ins (OpenXR, Oculus). — [Unity 6000.1 manual: Foveated rendering](https://docs.unity3d.com/6000.1/Documentation/Manual/xr-foveated-rendering.html) (snippet-only)
  - The OpenXR plugin offers two methods. The **SRP API** method is URP. The **Legacy** method uses the Meta Core XR SDK and supports only Quest devices. An older OpenXR doc said the Meta legacy API supported 2022.3 + BiRP. Current OpenXR docs add that in Unity 6.5+ BiRP is deprecated and will be made obsolete. — [OpenXR 1.17: Foveated rendering](https://docs.unity3d.com/Packages/com.unity.xr.openxr@1.17/manual/features/foveatedrendering.html); [OpenXR 1.12](https://docs.unity3d.com/Packages/com.unity.xr.openxr@1.12/manual/features/foveatedrendering.html); [Unity Discussions: OpenXR foveated rendering in Unity 6](https://discussions.unity.com/t/openxr-foveated-rendering-in-unity-6/948834) (snippet-only)
- **Application SpaceWarp:** forum reports say Unity planned URP SpaceWarp in Unity 6 for Quest. Users report it working with both the Oculus XR plugin and OpenXR, but native OpenXR needs the latest URP and "more steps". I found nothing showing ASW on BiRP. — [Unity Discussions: ASW and Unity 6 native support](https://discussions.unity.com/t/application-space-warp-and-unity-6-native-support/1548888); [Oculus ASW on Unity 6](https://discussions.unity.com/t/oculus-application-spacewarp-on-unity-6/369450) (forum; snippet-only)
- **VRC performance:**
  - The Meta Horizon Store VRC guidelines page was updated **19 Aug 2026** and lists VRC.Quest.Performance.1 ("run at the specified refresh rates"). — [Meta VRC guidelines](https://developers.meta.com/vr/resources/publish-quest-req/?device=QUEST) (snippet-only; numbers not visible)
  - The VRC.Quest.Performance.1 page allows a minimum **rendering rate of 60 fps, or 30 fps with Application SpaceWarp**. The **minimum refresh rate of 72 Hz** (60 Hz on Quest 2) is unchanged, and **120 Hz** is allowed. — [VRC.Quest.Performance.1](https://developers.meta.com/vr/resources/vrc-quest-performance-1/) (snippet-only; the search showed the page as ~408 days old, ~Oct 2025, so it may predate the Aug 2026 update)
  - **Conflict:** Meta's "Common VRC failures" page still says the app "must display graphics … at 72 frames per second". This is probably older wording or a refresh-rate framing. — [Common VRC failures](https://developers.meta.com/horizon/resources/publish-common-vrc-failures/) (snippet-only)
- Third-party Quest publishing guides cite 72 fps as the minimum, which is secondary and older. — [Amebous Labs](https://amebouslabs.com/finalization-optimization-publishing-your-vr-apps-and-games/); [StraySpark 2026 UE5 guide](https://www.strayspark.studio/blog/vr-game-development-meta-quest-ue5-2026)
- **Meta perf tooling reachable by agents:** metavr/hzdb `perf capture` records **Perfetto** traces, and the `hz-perfetto-debug` skill analyses them (see §1). — [meta-quest/agentic-tools](https://github.com/meta-quest/agentic-tools); [Meta VR CLI overview](https://developers.meta.com/vr/essentials/metavr-overview/) (snippet-only)

### Inferences
- **For this project (BiRP + OpenXR, no Core SDK):**
  - SRP foveated rendering, URP Application SpaceWarp and the GPU Resident Drawer (a URP/HDRP feature, from background knowledge) are all unavailable.
  - The project must hit 72 Hz natively with no ASW fallback, because the 30 fps ASW floor needs URP motion vectors.
  - BiRP is supported through 6.7 LTS (end of 2028), so staying on BiRP is safe for this release cycle. A URP migration is the path to ASW and foveation and should be a roadmap decision rather than a fix ticket.
- Whether OpenXR's foveation "Legacy" method works without the Meta Core SDK is unclear. The snippet says it "uses the Meta Core XR SDK". Treat it as not available to this project unless verified.
- **Meta tools not covered by these results** (background knowledge only, unverified here): OVR Metrics Tool (on-device HUD and CSV of FPS, GPU/CPU utilisation, stale frames), RenderDoc Meta Fork for Quest GPU captures, and Meta Quest Runtime Optimizer.

### Gaps
- I couldn't read the current (19 Aug 2026) VRC page for exact Performance/Functional/Security/Input requirements, so it's unconfirmed whether the 60/30 fps rule still stands, what the passthrough and hand-tracking functional VRCs are, or any new 2026 VRCs (for example, target API level).
- Unconfirmed: Meta's current Unity performance guidance page, and the status of OVR Metrics Tool, RenderDoc Meta Fork and Quest Runtime Optimizer in 2026.
- Unconfirmed: whether Unity 6.x added any SpaceWarp support for BiRP; none was found.

---

## 5. OpenXR (com.unity.xr.meta-openxr) vs Meta XR Core SDK: Quest features

### Takeaway
Unity's `com.unity.xr.meta-openxr` (2.x, with a 2.5 prerelease in Feb 2026) gives AR Foundation access to Quest passthrough (rebuilt on XR Composition Layers in 2.2), planes, meshing, anchors (shared anchors since 2.2), and boundary-visibility suppression. **MR Utility Kit** sits on Meta's Scene API, which belongs to the Meta XR Core SDK stack, so MRUK means adopting Meta's SDK. Hand tracking is available through Unity's XR Hands on OpenXR. I found no conclusive sources on composition layers beyond passthrough, or on microphone/voice.

### Cited Findings
- **Planes:** the meta-openxr 2.5 API describes the plane subsystem as "built with the OpenXR Meta Mobile SDK". Planes come from bounded2d or room-mesh components in the Scene Model. — [meta-openxr 2.5 API: UnityEngine.XR.OpenXR.Features.Meta](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.5//api/UnityEngine.XR.OpenXR.Features.Meta.html) (snippet-only)
- **Anchors:** AR Foundation anchor support via OpenXR for Quest. **Shared anchors** between colocated users were added in **2.2**. — [meta-openxr 2.2 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.2/changelog/CHANGELOG.html) (snippet-only)
- **Meshing:** a Meshing subsystem was added in 2.2, and the feature table lists "Generate meshes of the environment". — [meta-openxr 2.2 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.2/changelog/CHANGELOG.html); [meta-openxr 2.5 manual](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.5/manual/index.html) (snippet-only)
- **Passthrough:** re-implemented in 2.2 on the **XR Composition Layers** package for more control over compositing. — [meta-openxr 2.2 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.2/changelog/CHANGELOG.html) (snippet-only)
- **Boundary:** the 2.5 architecture page lists `XR_META_boundary_visibility`, which suppresses the boundary while passthrough is on. — [meta-openxr 2.5 architecture](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.5/manual/architecture.html) (snippet-only)
- **Version state:** the 2.5 changelog entry found is a **prerelease dated 2026-02-03** and mentions deprecated AR Foundation 6.4/6.5 APIs. — [needle-mirror changelog](https://github.com/needle-mirror/com.unity.xr.meta-openxr/blob/master/CHANGELOG.md); [DeepWiki](https://deepwiki.com/needle-mirror/com.unity.xr.meta-openxr) (snippet-only)
- **Meta XR Core SDK** is described as the base layer: rendering, tracking, platform integration, passthrough, anchors and Scene. **MRUK** is "a set of utilities on top of Scene API" for spatially-aware apps. The latest MRUK UPM is **v209.0, updated 9 Nov 2026**. Its notes say Scene Model V2 (HiFi Scene) support was disabled and Scene V1 always loads. — [Meta XR MR Utility Kit (UPM)](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/); [Asset Store: Meta MR Utility Kit](https://assetstore.unity.com/packages/tools/integration/meta-mr-utility-kit-272450); [Asset Store: Meta XR Core SDK](https://assetstore.unity.com/packages/tools/integration/meta-xr-core-sdk-269169) (snippet-only)
- Meta's docs have a "Unity and OpenXR compatibility" page and a "unity-openxr" page, which cover how Meta's SDK coexists with Unity OpenXR. — [Meta: unity-and-openxr-compatibility](https://developers.meta.com/vr/documentation/unity/unity-and-openxr-compatibility); [Meta: unity-openxr](https://developers.meta.com/horizon/documentation/unity/unity-openxr/) (snippet-only; contents not visible)
- An Asset Store review reports Meta's tooling asking for a newer OpenXR plugin than Package Manager offered, which points to version-alignment friction when mixing Meta SDK and Unity OpenXR. — [Asset Store: Meta XR SDK](https://assetstore.unity.com/packages/sdk/meta-xr-sdk-9022845) (single user review)
- Meta also publishes a separate native `Meta-OpenXR-SDK` (headers and samples) with versioned releases (v83 and later). — [GitHub meta-quest/Meta-OpenXR-SDK releases](https://github.com/meta-quest/Meta-OpenXR-SDK/releases) (snippet-only)

### Inferences
- **Feature split for this project** (sourced where cited above, otherwise inference):

| Feature | With Unity OpenXR + meta-openxr (no Meta SDK) | Needs Meta XR Core SDK or MRUK |
|---|---|---|
| Passthrough | Available (on Composition Layers since 2.2) | |
| Planes, meshing, anchors, shared anchors, boundary suppression | Available through AR Foundation | |
| Hand tracking | Available through XR Hands (background knowledge) | |
| MRUK room helpers | | Yes |
| Meta XR Simulator v83+ | | Core SDK v83+ |
| OpenXR "Legacy" foveation | | Yes |
| Interaction SDK and Voice SDK | | Yes, Meta packages (background knowledge, unverified) |

- Microphone capture on Android uses Unity's `Microphone` API plus the `RECORD_AUDIO` permission, independent of either SDK (background knowledge; unverified).
- The 2026 trend: Meta's own tooling (simulator, foveation legacy path, MRUK) increasingly assumes the Core SDK, while Unity's OpenXR path assumes URP for performance features. A BiRP, no-Core-SDK project sits outside both vendors' "happy path". This is the single most important structural finding for planning.

### Gaps
- No authoritative 2026 side-by-side feature matrix (Meta's "unity-and-openxr-compatibility" page) could be read.
- Unconfirmed: the latest stable (non-prerelease) meta-openxr version for 6000.6, Quest 3 bounding-box and occlusion (depth) support in meta-openxr, composition layers other than passthrough (quad/cylinder via XR Composition Layers), and microphone/voice specifics.
- Unconfirmed: whether Meta Core SDK and Unity OpenXR Meta can coexist in one project in 2026 without conflicts. Only an anecdotal review was found.
