# Cosmic Simulation XR: project state, known defects and structural gaps (as of commit d82f5bc, 15 Oct 2026)

Scope: read-only audit of the local repository `/home/user/GalaxyExplorer`. Latest project commit is `d82f5bc` (2026-10-15, "CS-387 review fixes..."); the two commits above it (`2d5a92f`, `7889bde`, 2026-12-04) only add research notes. The clone is shallow (109 commits visible, `.git/shallow` present), so history before ~1 Oct 2026 is not inspectable. Sources are repo paths; "Lnnn" is a line number. All file paths are relative to the repo root. Nothing was compiled or run.

## 1. Open work and known defects (by theme)

### Takeaway
Almost nothing since early October has been verified on a Quest. The backlog holds about 98 `todo` and 21 `doing` rows, 43 rows say "not run" or "unverified", and the whole of Phase 11 (Quest readiness, CS-371 to CS-380) is "done in code, not run". The blocking device tickets (CS-372 mic diagnosis, CS-382 full device pass, CS-384 Quest wave verification) are all `todo`. There is no recorded on-device frame-rate measurement anywhere, and per-eye stereo has never been checked on the Single Pass Instanced APK.

### Cited Findings

**Backlog shape and workflow**
- Backlog workflow: claim, then `doing`, then commit `<ID>: <title>`, then `done` with a note. `blocked-term`/`blocked-cc` hand work across tracks. "Never mark `done` what you could not verify". Status values are `todo · doing · done · blocked-term · blocked-cc · dropped` — [docs/BACKLOG.md L7-L16](docs/BACKLOG.md)
- Status counts (rows parsed from the backlog tables, duplicates across sections included): done 193, todo 98, doing 21, "in review/in progress" 21 (UI 2.0 phases and Figma rows), dropped 5. By track, the open rows are TERM todo 66, TERM doing 10, CC todo 10, CC doing 9, OWNER todo 8 and CHAT todo 10. 43 rows contain "not run" or "unverified" — [docs/BACKLOG.md](docs/BACKLOG.md) (my own count with a Python parse)
- Two-session rule: the terminal session owns the editor, MCP, APK and device; the cloud session owns the C#. Neither marks the other's row done — [CLAUDE.md L13-L21](CLAUDE.md)

**Phase 11 — Quest readiness (15 Oct, all after CS-370)**
- CS-371 (Quest mic and network: headset mic by default, INTERNET forced, pause and stall recovery) is "done in code (15 Oct, cloud, not run)" — [docs/BACKLOG.md L2033](docs/BACKLOG.md)
- CS-372 [TERM] "First device microphone diagnosis" is `todo`. It needs `aapt dump badging` to show INTERNET and RECORD_AUDIO, logcat `Mic:` lines, deny or deny-twice flows, and Link device selection — [docs/BACKLOG.md L2034](docs/BACKLOG.md)
- CS-373 to CS-380 (guide without a mic, Meta recenter, menu recall cue, notices in the headset, shell text size by angle, headset paths for labels and place scaling, palm menu under UI 2.0, being and pulled bodies clear of the shell) are all "done in code (15 Oct, cloud, not run)" — [docs/BACKLOG.md L2035-L2042](docs/BACKLOG.md)
- CS-382 [TERM] "Full device pass on the updated run sheet" is `todo`. It asks for logcat with zero exceptions, one eye at a time, a 5-min OVR Metrics CSV per place, network off and on, and a controller-only pass — [docs/BACKLOG.md L2044](docs/BACKLOG.md)
- CS-384 [TERM] "Verify the Quest wave (CS-373 to CS-380)" is `todo` and needs *UI 2 > Build Shell Prefab* to be rerun first — [docs/BACKLOG.md L2045](docs/BACKLOG.md)
- CS-385: Link reported `XRSettings.isDeviceActive` false for the first seconds, so the app chose desktop mode. It was fixed with `Launch.Headset`, and editor Play now starts OpenXR only with *Play in Headset* ticked. Status "done in the editor" — [docs/BACKLOG.md L2047](docs/BACKLOG.md)
- CS-386 [CC] `todo`: "Link refuses every second editor Play". The errors are `Failed to initialize subsystem OpenXR Display`, `XR_ERROR_LAYER_LIMIT_EXCEEDED` and possibly a leaked composition layer. Acceptance is five Plays in a row reaching FOCUSED — [docs/BACKLOG.md L2048](docs/BACKLOG.md)
- CS-387 (guide transcription: invented transcripts from a desk mic at 0.0006 RMS, opened at 24 kHz on a 48 kHz device) is "done in code, owner to judge by voice". Voice accuracy and the sphere tap with hands are "Not verified" — [docs/BACKLOG.md L2049](docs/BACKLOG.md)

**Input**
- CS-354 "Input System only" is done in code. CS-369 [TERM], which checks there is no `UnityEngine.Input` exception in an editor session or in device logcat, is `todo` — [docs/BACKLOG.md L2018, L1944](docs/BACKLOG.md)
- CS-353 TouchScript removal is still `doing` (stages 1-3). CS-368 verified it in the editor "except *Build APK* and CS-361's headset start (no Quest connected)" — [docs/BACKLOG.md L2017, L1943](docs/BACKLOG.md)
- These hand-tracking rows are `doing` with the device check open: CS-282, CS-283, CS-286, CS-290 (fling threshold 1.5 m/s "untuned"), CS-291 (pinch logo to skip), CS-296. CS-302 (owner's worn pass), CS-303 (tune fling and palm-curl thresholds), CS-304 (logo collider layer) and CS-321 are all `todo` — [docs/BACKLOG.md L1885-L1935](docs/BACKLOG.md)
- CS-293 Wide Motion Mode is blocked until XR Hands 1.10 and OpenXR 1.19 ship — [docs/BACKLOG.md L1896](docs/BACKLOG.md)
- CS-195 [CC] is `doing`: a P6 smoke regression in which a desktop click on the Milky Way's solar_system tag hit `body_saturn` 7.41 m behind it. The fix was "Not run" — [docs/BACKLOG.md L323](docs/BACKLOG.md)
- CS-320 measured the App Check marker click: 4 of 5 clicks travelled and one "met nothing" (38/39) — [docs/BACKLOG.md L1934](docs/BACKLOG.md)

**UI 2.0 cutover vs legacy UI**
- U2-P10 Cutover is "in progress". UI 2 is on by default (builds included), and *Turn Off* brings the old dock back. "Legacy UI code is not deleted yet: that waits for the headset walkthrough. The legacy App Check expects the old dock and fails while UI 2 is on" — [docs/BACKLOG.md U2-P10 row, ~L2103](docs/BACKLOG.md)
- U2-P0 is "in progress": "headset distance test still to do (needs the owner in the headset)". U2-P8 (Help and first use): "nothing tried on a headset". U2-P1 to P7 and U2-P9 are "in review" — [docs/BACKLOG.md U2-P0..P9 rows](docs/BACKLOG.md)
- CS-350 (extract `DockAnchor`/`Choices`) and CS-351 (delete the legacy UI, its prefabs and `AppCheck`, about 5.5k lines) are `todo` and gated on the U2-P10 walkthrough. CS-352 (palm menu restyle or retire) is an OWNER `todo` — [docs/BACKLOG.md L2014-L2016](docs/BACKLOG.md); [docs/CODE_AUDIT.md L136-L138](docs/CODE_AUDIT.md)
- The legacy and UI 2.0 stacks still run together. `Ui2Shell.LateUpdate` calls `DockController.Instance.SetVisible(false)` and `DesktopDock.Instance.SetVisible(false, remember:false)` every frame — [Assets/scripts/ui2/Ui2Shell.cs L397-L410](Assets/scripts/ui2/Ui2Shell.cs)
- `Ui2Explore` still polls with `InvokeRepeating(nameof(Track), 0.2f, 0.2f)`, with the comment "Which body is out is read off the legacy panels" — [Assets/scripts/ui2/Ui2Explore.cs L237-L238, L285](Assets/scripts/ui2/Ui2Explore.cs)
- CS-285 (App Check poke and size assertions) and CS-287 (panel grab handles) are parked until the UI 2.0 cutover — [docs/BACKLOG.md L1888, L1890](docs/BACKLOG.md)
- The Figma side: V2-005 to V2-014 are "in review"/"in progress (awaiting owner review)". CHAT-V2-001 to 010 (ChatGPT Figma review) are all `todo` — [docs/BACKLOG.md "UI Version 2.0" sections](docs/BACKLOG.md)

**The being (voice guide) and the microphone**
- Ranked hypotheses for the dead mic were: (1) the APK may lack INTERNET; (2) over Link the default device is the PC's mic; (3) the capture dies on pause; (4) "don't ask again" was unexplained; (5) VAD 0.65 too strict. Echo cancellation and VAD tuning were deliberately not done — [docs/release/QUEST_VR_PLAN.md L34-L82](docs/release/QUEST_VR_PLAN.md)
- These checks are `todo`: CS-178/179/180/181 (relay round trip, voice in on Quest, which includes "confirm `ClientWebSocket` connects on the Quest build (IL2CPP)", actions, and the device latency and frame-time pass). CS-177 is `doing` ("the feel is unproven") — [docs/BACKLOG.md L338-L346](docs/BACKLOG.md)
- The OpenAI key would ship inside the APK through `Assets/Being/Data/being_keys.asset` (gitignored, so not in this clone). "A short-lived client-secret endpoint is the proper fix and is not built" — [docs/SYSTEM_OVERVIEW.md L11](docs/SYSTEM_OVERVIEW.md); [.gitignore L71-L73](.gitignore). The decision on who pays for the minutes and where the token endpoint lives is CS-313 OWNER `todo` — [docs/BACKLOG.md L1962](docs/BACKLOG.md)
- Only voice latency has been measured, in the editor on 27 Sep: first audio 175 ms after the first chunk, and a three-sentence answer 182 ms with one rebuffer — [docs/SYSTEM_OVERVIEW.md L212](docs/SYSTEM_OVERVIEW.md)

**Stereo shaders**
- Android ships Single Pass Instanced (`m_renderMode: 1`) and Standalone/Link ships Multi Pass (`0`). A missing macro "breaks one eye on the real device" and is "invisible on Link" — [docs/SHADER_STEREO_AUDIT.md L1-L60](docs/SHADER_STEREO_AUDIT.md); [Assets/XR/Settings/OpenXR Package Settings.asset L605](Assets/XR/Settings/OpenXR%20Package%20Settings.asset)
- The audit population was 47 project shaders, of which 36 lacked macros. 25 were fixed mechanically "with no Unity editor", 8 reachable shaders were left broken, and 3 were dead — [docs/SHADER_STEREO_AUDIT.md L80-L96](docs/SHADER_STEREO_AUDIT.md)
- The 8 hard cases were the black-hole lensing disc (`_WorldSpaceCameraPos` in frag), three `spiral_stars*` and `orbital_trail` (StructuredBuffer and `CommandBuffer.DrawProcedural`), `screen_compose`, `screen_clear` and `occluder` — [docs/SHADER_STEREO_AUDIT.md L40-L52](docs/SHADER_STEREO_AUDIT.md)
- CS-095 (per-eye device check of the 25 fixes) is still `doing` ("per-eye device check still open"). CS-096 is "done (unverified — repo half; per-eye device check open)". CS-118 (instance multiplier for the `DrawProcedural` sites) is `doing`, with "one BiRP behaviour left to measure on device" — [docs/BACKLOG.md L1471, L1472, L1480](docs/BACKLOG.md)
- Current repo scan (mine): among custom shaders (`Assets/shaders` 53, `Assets/Being/Shaders` 2, `Assets/Cosmic/Shaders` 16), only `screen_compose_shader` and `screen_clear_shader` lack `UNITY_VERTEX_OUTPUT_STEREO`, and none declares `#pragma geometry` — [Assets/shaders/](Assets/shaders)
- There are four `DrawProcedural` call sites and none uses `SetInstanceMultiplier`: `DrawStars.cs:203`, `OrbitalTrail.cs:238`, `experience/NebulaVolume.cs:232` and `experience/CosmicWebRenderer.cs:430` — [Assets/scripts/DrawStars.cs L203](Assets/scripts/DrawStars.cs); [Assets/scripts/experience/CosmicWebRenderer.cs L430](Assets/scripts/experience/CosmicWebRenderer.cs)
- The audit has no checked-in tool to reproduce it: "The scan is three greps per file plus a GUID closure; there is no tool checked in" — [docs/SHADER_STEREO_AUDIT.md L204-L209](docs/SHADER_STEREO_AUDIT.md)

**Performance**
- The stated budgets are Quest 3 at 72 Hz, at least 60 fps, at most 150 draw calls, at most 400k point sprites, at most 500 instanced billboards, textures at most 2048 ASTC, one dim quad, at most 3 world canvases and no realtime shadows — [docs/TECHNICAL_OVERVIEW.md L270-L271](docs/TECHNICAL_OVERVIEW.md); [docs/SYSTEM_OVERVIEW.md L284](docs/SYSTEM_OVERVIEW.md)
- CS-081 (standalone APK, OVR Metrics ≥ 60 fps at 72 Hz), CS-082 (performance pass, Galaxies and Cosmic Web first), CS-083 (passthrough alpha audit) and CS-085 (regression matrices) are all `todo`. CS-054 (nebula overlay frame-time reading, `NEBULA_SOFT_DEPTH` prepass cost) and CS-066 (Cosmic Web frame time) are `todo` — [docs/BACKLOG.md L1466-L1470, L1304, L1346](docs/BACKLOG.md)
- No measured device frame rate or frame time appears anywhere in `docs/` (my search for fps or ms figures found only budgets and targets). The run-sheet folder `docs/release/runs/` holds only `.gitkeep`, so no filled device run sheet exists — [docs/release/runs/](docs/release/runs)
- The run sheet's performance rows (L1 72 fps per place, L2 switch hitch, L3 20-min thermal) all point to CS-224, CS-225 and CS-227, which are proposals in the testing roadmap rather than backlog rows — [docs/release/QUEST_RUN_SHEET.md L174-L180](docs/release/QUEST_RUN_SHEET.md); [docs/release/ROADMAP_QUEST_TESTING.md L298-L323](docs/release/ROADMAP_QUEST_TESTING.md)
- The testing roadmap (4 Oct) said "The app has never run as a standalone APK on a Quest." It also said "Automation is desktop-only. `AppCheck.cs` drives the editor with synthetic input; nothing runs on the device" — [docs/release/ROADMAP_QUEST_TESTING.md L18-L50](docs/release/ROADMAP_QUEST_TESTING.md). Contradicted later by CS-273 (6 Oct): "three builds installed and smoke-tested over adb with the proximity sensor overridden; the owner's worn pass ... is open" — [docs/BACKLOG.md L1876](docs/BACKLOG.md)

**Content**
- These content rows are `todo`: CS-052 (nebula layer assets), CS-053 (Sagittarius A* module), CS-063 and CS-064 (galaxy sprite atlas and Galaxies prefab), CS-067 (thumbnails), CS-071 and CS-072 (11 TTS placeholders and final voice), CS-074 (intro with hint cards), CS-075 (branding), CS-077 (missing sounds and ambience beds) and CS-191 (re-bake galaxy `StarsData`). CS-043 (extra moons) is `doing` — [docs/BACKLOG.md L1220-L1425, L319](docs/BACKLOG.md)
- Data gaps: 8 of 46 narration clips are missing, 4 experience thumbnails need artwork, and "`Ambience`: 46 unset of 46" — [docs/BACKLOG.md L530-L545](docs/BACKLOG.md)
- D-006 and D-007 (music beds and ducking) are still "awaiting owner sign-off" — [docs/decisions.md L170-L181](docs/decisions.md)

**Release**
- These release rows are owner tasks, all `todo`: CS-309 (sign the Meta Developer Distribution Agreement), CS-310 (release keystore), CS-312 (privacy policy URL), CS-313 (who pays for OpenAI and the token endpoint), CS-314 (age rating and store art), CS-257 and CS-316 (Steam). CS-311 (first signed Alpha upload), CS-315 (passthrough loading screen) and CS-255/CS-264 (Steam test and upload) are TERM `todo` — [docs/BACKLOG.md L1958-L1976](docs/BACKLOG.md)
- Store decisions taken: free, 13+, Quest 3 and 3S only, no Meta Platform SDK — [docs/decisions.md D-012](docs/decisions.md)
- The keystore lives only in env vars `COSMIC_KEYSTORE_*`, and the bench *Build APK* is debug-signed — [docs/decisions.md D-013](docs/decisions.md)
- CS-115 (verify the exported manifest permissions against the privacy policy) is `todo` — [docs/BACKLOG.md L1477](docs/BACKLOG.md)
- Housekeeping: CS-318 (`origin/quest3-port` is stale) and CS-319 (the proximity sensor is left overridden after unattended launches) are `todo` — [docs/BACKLOG.md L1983-L1984](docs/BACKLOG.md)
- The run sheet has 13 sections (A-N), about 82 rows plus the N rows added by CS-381, each tied to a ticket and with P/V columns. Known gaps it marks include N3 (scene places in the headset) and N7 (`L` labels) — [docs/release/QUEST_RUN_SHEET.md L1-L218](docs/release/QUEST_RUN_SHEET.md)

### Inferences
- The dominant defect class is no longer missing code. It is an unverified-code backlog. Since 14 Oct the cloud session has landed about 20 "done in code, not run" rows, and the terminal and device verification rows that would close them (CS-360 partial, CS-369, CS-372, CS-382, CS-384) are queued behind one human, one headset and a single relay connection.
- The stereo risk is concentrated in procedural and compute-buffer draws (stars, orbits, Cosmic Web, nebula volume) and the black-hole ray-march. These are the heaviest visual features and exactly what a Link session cannot reveal.
- The voice guide is the riskiest feature for store release: a key in the APK, an unconfirmed IL2CPP `ClientWebSocket`, and mic behaviour that differs per device.

### Gaps
- I could not find any measured Quest frame time or GPU figure, any thermal reading, or any filled run sheet. Whether these exist outside the repo is unknown.
- Whether CS-273's 6 Oct sideloaded builds ever recorded per-eye results is not stated.
- `docs/design/v2/UNITY_ROADMAP.md` and the Figma progress files were not read in depth.

## 2. Verification infrastructure

### Takeaway
There are zero automated tests, zero CI and no static-analysis gate. Verification is three editor-only play-mode harnesses driven through a Windows-only MCP relay, plus a hand-run device run sheet that has never been filled in. Unity Test Framework 1.8 is installed but unused (CS-346 `todo`).

### Cited Findings
- `com.unity.test-framework` 1.8.0 is in the manifest — [Packages/manifest.json](Packages/manifest.json). "Test Framework 1.8 (no test assemblies yet)" — [docs/SYSTEM_OVERVIEW.md L24](docs/SYSTEM_OVERVIEW.md)
- No test asmdefs exist. The only asmdefs outside the samples are `Assets/Being/Cosmic.Companion(.Editor)` and `Assets/Cosmic/Cosmic.Runtime/Editor`. `Assets/scripts` has no asmdef, so everything compiles into `Assembly-CSharp` — (my `find -name '*.asmdef'`); [docs/CODE_AUDIT.md L69, W12](docs/CODE_AUDIT.md)
- The code audit's numbers: "Automated tests (Unity Test Framework is installed) | 0". W9 says "No tests; four overlapping harnesses ... `AppCheck` fails with UI 2.0 on; `Ui2SelfCheck` ships in the player; `tools/mcp/smoke.cs` now runs the parked walk; `Cosmic/Editor/Verify.cs` (2,709 lines) re-implements the test runner" — [docs/CODE_AUDIT.md L33, L66](docs/CODE_AUDIT.md)
- CS-346 "Unity Test Framework: EditMode and PlayMode suites, run through the relay" is `todo` and depends on CS-341 (assemblies, `todo`). The planned EditMode targets are the star colour table, layout ring factor, galaxy profile conversions, version code, copy parsing, `Seed.Of`, `PlanetPOI.BodyIdOf`, the palm-pose predicate, two-hand scale maths, the narration queue, "every shader has stereo macros and no geometry stage", "build scene 0 is `main_scene`" and "every body id has data". The planned PlayMode tests are boot and skip the intro, the rail and tiles, a marker click, and palm pause via N, all run through `TestRunnerApi` — [docs/BACKLOG.md L2010](docs/BACKLOG.md); [docs/CODE_AUDIT.md L122](docs/CODE_AUDIT.md)
- `CardCopy` (static text functions) was split out in CS-348 as "the first pure functions CS-346's EditMode tests can cover" — [docs/BACKLOG.md L2012](docs/BACKLOG.md)
- No CI exists: there is no `.github/` directory, no other pipeline file and no git hooks beyond samples. There are no Roslyn analyzers, `.editorconfig` or rulesets. `Assets/csc.rsp` contains only `-nowarn:0649`, which globally suppresses the "field never assigned" warning — (my `ls`/`find`); [Assets/csc.rsp](Assets/csc.rsp)
- **AppCheck** (`Assets/scripts/Editor/AppCheck.cs`, 686 lines; menu *Cosmic Simulation/Verify/App Check*, plus *Tag Probe*) is "The app's acceptance walk, made executable". It covers boot, every legacy dock tile clicked at its screen position with real queued mouse events, the room mode each one asks for, a Milky Way destination tag click, Escape, restore, console clean, and a being walk (summon, offset, drag, brush, tap, timeout; listening skipped without a mic). It writes `Logs/app_check.log`. It must be started in play mode — [Assets/scripts/Editor/AppCheck.cs L16-L33, L55-L101, L225-L325](Assets/scripts/Editor/AppCheck.cs)
- AppCheck results on record are 38/38 (CS-300, 13 Oct, build target Android) and 39/39 with UI 2.0 off (CS-360). It fails or skips with UI 2.0 on because it drives the legacy dock — [docs/BACKLOG.md L1914, L2024](docs/BACKLOG.md)
- **Ui2SelfCheck** (`Assets/scripts/ui2/Ui2SelfCheck.cs`, 316 lines, `#if UNITY_EDITOR || DEVELOPMENT_BUILD` since CS-335) "Presses every control of the UI 2.0 shell by name ... through `GEButton.Click`, ... so it checks wiring and state, not pointing". It writes `Logs/ui2_check.txt` and is started from *Cosmic Simulation > UI 2 > Run Check*. Last recorded result is 62/62 — [Assets/scripts/ui2/Ui2SelfCheck.cs L12-L60](Assets/scripts/ui2/Ui2SelfCheck.cs); [docs/BACKLOG.md L2024](docs/BACKLOG.md)
- **tools/mcp/smoke.cs** (31 lines) now only invokes `Cosmic/Verify/P6 Run`, the parked rework's walk. It needs `COSMIC_REWORK` and the `tools/mcp/rework/p6_*.cs` setup sequence — [tools/mcp/smoke.cs L1-L31](tools/mcp/smoke.cs). The legacy walk lives on as `tools/mcp/smoke_legacy.cs` (1,037 lines) — [tools/mcp/](tools/mcp)
- The README's section 4 still describes `smoke.cs` as the legacy module walk (`Logs/smoke_report.txt`, VERDICT PASS/FAIL), with this coverage gap: "does not exercise the dock by poking it — it calls `ExperienceDirector` directly ... does not touch hand input, moons, destination tags, two-handed scaling or the passthrough toggle. It pulls one body per module" — [tools/mcp/README.md L109-L162](tools/mcp/README.md). The README's own last line says that since CS-334 `smoke.cs` is the rework walk and "The shipping app's check is `Ui2SelfCheck`..." — [tools/mcp/README.md L191](tools/mcp/README.md)
- The rework harness `Assets/Cosmic/Editor/Verify.cs` has 2,709 lines (P0-P6 menu items). Its last recorded run is `[P6] DONE 24/28` on 16 Sep — [docs/BACKLOG.md L323](docs/BACKLOG.md)
- The relay tooling is Windows-bound. `umcp.js` spawns `%USERPROFILE%\.unity\relay\relay_win.exe`, and the compile helper is `compile.ps1` (PowerShell) — [tools/mcp/umcp.js L8, L39](tools/mcp/umcp.js); [CLAUDE.md L53](CLAUDE.md). "One client at a time. The relay is a single shared connection; two clients deadlock" — [tools/mcp/README.md L31](tools/mcp/README.md)
- Relay limits: no `System.Reflection`; no asset delete or move; NOT-OK on any warning; `ScreenCapture.CaptureScreenshot` refused; `Unity_Camera_Capture` reliable only for the scene view; never `CompilePlayerScripts` (it crashes the editor) — [CLAUDE.md L54-L66](CLAUDE.md)
- Hand-only checks: the Quest run sheet (filled copies go to `docs/release/runs/`, which is empty), OVR Metrics, per-eye closing of one eye, and `aapt dump badging` — [docs/release/QUEST_RUN_SHEET.md L10-L33](docs/release/QUEST_RUN_SHEET.md)
- The UI legibility and size checks rely on the menu *Cosmic Simulation/Verify/Dump Button Sizes* (CS-278 `doing`) — [docs/BACKLOG.md L1881](docs/BACKLOG.md)
- The data parity gate `tools/parity/check_data.py` exists. Its last run (CS-134) exited 0: "1010 values, 0 losses" — [docs/BACKLOG.md L281](docs/BACKLOG.md)
- Performance budgets exist only as prose (Technical Overview §7.4). No code or test enforces draw calls, point counts or texture sizes. The run sheet asks for OVR Metrics by hand — [docs/TECHNICAL_OVERVIEW.md L270-L271](docs/TECHNICAL_OVERVIEW.md)

### Inferences
- What is checked only by hand: everything on device (stereo per eye, frame rate, thermal, mic and permission flows, passthrough look, hand-tracking feel, controller-only parity), text legibility and overlap, visual parity with Figma, and voice transcription accuracy.
- The project's de facto test harnesses are play-mode menu items with string-matched console verdicts (`[APP] PASS/FAIL`), not NUnit. A test skill would have to bridge these into UTF and `TestRunnerApi` rather than replace them overnight.
- Because the cloud session "cannot compile", every CC change is "read back as a compiler would" ([.claude/agents/unity-code.md L34-L36](.claude/agents/unity-code.md)). A headless batchmode compile and EditMode test step that could run without the Windows editor would be the highest-leverage missing piece. Whether a Unity licence and Linux editor are available to the cloud session is unknown.

### Gaps
- Whether any test was ever run through `TestRunnerApi` via the relay: no evidence found.
- Whether the owner has CI elsewhere (Unity Build Automation, local scripts): nothing in the repo.

## 3. Architecture debt: three layers, the parked rework, cutover lists, hot spots

### Takeaway
There are three code layers. (1) The inherited Galaxy Explorer scripts sit loose in `Assets/scripts/` (100 files at the root). (2) The current app is in `Assets/scripts/{XR,experience,ui2,being}` plus `Assets/Being`. (3) The parked from-scratch rework is in `Assets/Cosmic` (55 files, 12.6k lines), now compile-gated behind `COSMIC_REWORK`. The rework was meant to replace the legacy tree cleanly, under strict rules. It got through P0-P6 in the editor (P6 smoke 24/28) but never passed owner sign-off (CS-140, CS-162). The owner then made the legacy tree the product on 13 Sep. The Phase 10 audit (CS-330 to CS-359) is migrating the legacy tree towards the rework's rules in place, and is half done.

### Cited Findings
**Sizes (my `wc -l`, current tree)**
- `Assets/scripts` has 262 .cs files and 57,428 lines. Of these, `XR` has 23 files and 3,877 lines, `experience` 53 and 15,394, `ui2` 18 and 5,611, and `Editor` 43 and 17,702. `Assets/Being` has 12 files and 1,896 lines, `Assets/Cosmic` 55 and 12,616, `Assets/build_scripts` 6 and 874, and `Assets/external` (FlowManager) 6 and 1,100. 100 .cs files sit directly in `Assets/scripts/` — (my count)
- Largest runtime classes: `ui2/Ui2Explore.cs` 1,162, `experience/ExperienceDirector.cs` 1,153, `experience/DockController.cs` 1,125, `experience/HintCards.cs` 1,023, `TransitionManager.cs` 875, `solver_scripts/ForceSolver.cs` 835, `experience/UtilityWindow.cs` 674, `experience/LayoutRig.cs` 650, `experience/GalaxyField.cs` 605, `XR/ManipulationHandler.cs` 550 and `ui2/Ui2Guide.cs` 534. Largest editor classes: `NebulaVolumeBuilder` 1,412, `SolarRowBuilder` 1,382, `MoonBuilder` 1,319, `GalaxyBuilder` 925 and `UiPrefabBuilder` 878 — (my count)
- The split goals have regressed. CS-347 took `ExperienceDirector` "1,373 lines to 1,071", and it is now 1,153. CS-348 took `Ui2Explore` "1,424 lines to 1,145", and it is now 1,162 — [docs/BACKLOG.md L2011-L2012](docs/BACKLOG.md) vs current files

**Audit verdict (14 Oct)**
- "three UI stacks run at once, every system finds every other system by searching the scene, a 24k-line touch library ..., a 12.6k-line parked rework compiles into the APK, four test harnesses and no tests, and about 1,500 lines of comments that are history" — [docs/CODE_AUDIT.md L14-L20](docs/CODE_AUDIT.md)
- Problem table W1-W14 includes: three UI stacks (W1), 102 `Find*` sites (W2), polling instead of events (W3), a material leak (W4), duplicate implementations such as Restore ×6, notices ×3, Escape ×4 and mic meter ×3 (W5), god classes (W6), TouchScript (W7), the rework shipping (W8), no tests (W9), builder duplication (W10), latent bugs (W11), no assemblies (W12), comments as a diary (W13), and repo hygiene: proprietary Segoe UI font, 1.1 GB with no LFS, zips in docs (W14) — [docs/CODE_AUDIT.md L56-L71](docs/CODE_AUDIT.md)
- Rules adopted: one owner per concern via C# events; find nothing at run time (`Registry<T>`); no per-frame allocation; data not code; one-way assemblies; idempotent builders; two-line "why" comments; test what has logic; delete when replaced — [docs/CODE_AUDIT.md L73-L85](docs/CODE_AUDIT.md)
- Wave status. R0 (CS-330 to 336): done in code, not run. R1: CS-337 done, CS-338 held, CS-339 partial, CS-340 `todo`. R2: CS-341 assemblies `todo`; CS-342 Registry done in code; CS-343 and CS-344 "done in part" (no `Selection` service, no wide `Settings`); CS-345 partial; CS-346 tests `todo`. R3: CS-347 and CS-348 partial; CS-349 done in code. R4 (CS-350 to 352): `todo`. R5: CS-353 `doing`, CS-354 done in code. R6 (CS-355 to 357, one EditorKit, Rebuild All, one build entry on Build Profiles): `todo`. R7: CS-358 `doing`, CS-359 `todo` — [docs/BACKLOG.md L1988-L2026](docs/BACKLOG.md)

**Parked rework (`Assets/Cosmic`)**
- RULES.md: namespace `Cosmic`; essentially no comments; "Three singletons exist in the whole app and no more: `App`, `Director`, `Room`"; files under about 250 lines; no runtime `FindObjectOfType`; mm canvas units; stereo macros, target ≤ 4.5, no geometry shaders; every hand interaction has a desktop equivalent; nothing snaps back except a lost object after 5 s; "Every builder is idempotent"; "Every exit gate is a play-mode or device observation, not a compile"; "No prefab or scene is hand-edited, ever". Budget: 29 runtime scripts planned and 38 landed, 6 editor scripts planned and 11 landed, 16 shaders, 1 scene — [Assets/Cosmic/RULES.md L1-L56](Assets/Cosmic/RULES.md)
- History: "Phases 0–2 are committed and have never been compiled and never run" (13 Sep), after which harnesses `Cosmic/Verify/P0..P6` were built through the relay — [docs/BACKLOG.md L252-L270](docs/BACKLOG.md). The owner's direction change on 13 Sep: "the legacy `main_scene` app is the product, and the Cosmic rework stops being the shipping path". The rework's fixes are to be carried into legacy "where they apply"; "What transfers is the bug class" — [docs/BACKLOG.md L547-L553](docs/BACKLOG.md); [docs/SYSTEM_OVERVIEW.md L9](docs/SYSTEM_OVERVIEW.md)
- Open rework gates: CS-140 (P3 feel test, owner sign-off), CS-148 and CS-149 (P4 parity and device budget "every place under 13.9 ms on Quest 3"), CS-157 (P5 look vs Figma), CS-162 (P6 walkthrough on Link and Quest), CS-164 and CS-165 (P7 cutover and APK) and CS-166 (docs) are all `todo` — [docs/BACKLOG.md L287-L313](docs/BACKLOG.md)
- CS-334 gated the rework so it cannot ship: `defineConstraints: ["COSMIC_REWORK"]`, and builds refuse unless scene 0 is `main_scene` — [Assets/Cosmic/Cosmic.Runtime.asmdef](Assets/Cosmic/Cosmic.Runtime.asmdef); [docs/BACKLOG.md L1998](docs/BACKLOG.md). `COSMIC_REWORK` is not among the project's scripting define symbols (Android and Standalone: `USE_INPUT_SYSTEM_POSE_CONTROL;USE_STICK_CONTROL_THUMBSTICKS`) — [ProjectSettings/ProjectSettings.asset L756-L758](ProjectSettings/ProjectSettings.asset)
- Owner decision 1 (open): "Delete the parked rework `Assets/Cosmic`? Recommended yes, after porting `Prefs` (CS-344), the in-app licence page from `Cosmic/UI/About.cs`, and its 'lost object comes home after 5 s' rule. Frees 12.6k lines, 73 MB, and orphans 126 MB of TGAs" — [docs/CODE_AUDIT.md L164-L166](docs/CODE_AUDIT.md)
- CS-294: `Assets/Cosmic/Core/Room.cs` is "a second static passthrough owner in the rework tree" — [docs/BACKLOG.md L1897](docs/BACKLOG.md)
- The being keeps two host adapters, `Assets/scripts/being/Host.cs` (shipping) and `Assets/Cosmic/Being/Host.cs` (rework) — [docs/SYSTEM_OVERVIEW.md L210](docs/SYSTEM_OVERVIEW.md)

**tools/cutover**
- `tools/cutover/delete.txt` (1,097 paths) and `keep.txt` (1,053) are the rework's cutover inventory, generated by `inventory.py` ("Lists what the rework under Assets/Cosmic still references from the rest of Assets, and what it does not"). They feed CS-164 ("delete every path in `tools/cutover/delete.txt`") — [tools/cutover/inventory.py L1-L3](tools/cutover/inventory.py); [docs/BACKLOG.md L311](docs/BACKLOG.md)
- The list is stale: only 749 of 1,097 entries still exist (my check; DefaultPlayables, TouchScript and others were already deleted by CS-337 and CS-353). 209 `.cs` entries are under `Assets/scripts`, meaning the rework cutover would delete most of the shipping app. This list is therefore not the UI 2.0 cutover list — [tools/cutover/delete.txt](tools/cutover/delete.txt)
- The UI 2.0 cutover's delete list is CS-351: 18 scripts (DockTile, DockPopup, DesktopDock, UtilityWindow, MicrophoneRow, GalaxyBar, DesktopMenuManager, GGVMenuManager, GlobalMenuManager, ToolPanel, AboutSlate, Hyperlink, UiWorldPreview, PlanetPreviewController and their builders), 13 prefabs, `HintCards`, `SwitchNotice`'s canvas and `AppCheck`, about 5.5k lines — [docs/CODE_AUDIT.md L137](docs/CODE_AUDIT.md)

**Singletons, scene searches, polling (my scan of `Assets/scripts` and `Assets/Being`, excluding Editor)**
- 18 `static ... Instance` properties: XRInputRig, DesktopMouseInput, DesktopCameraRig, Ui2Shell, Ui2Explore, ExperienceModeManager, SingleInstance, AudioService, DesktopDock, EnvironmentController, HintCards, MusicController, DockController, AmbienceController, SwitchNotice, UtilityWindow, ExperienceDirector and Singleton. 7 classes derive from `Singleton<>`/`SingleInstance<>`. There are 12 `static event`s — (my grep)
- 77 runtime `Find*ObjectsByType` / `GameObject.Find` sites remain, against the audit's 102 and its target of "under 10". The top files are `GalaxyExplorerManager.cs` 9, `TransitionManager.cs` 8, and `GlobalMenuManager`, `DockController`, `DesktopShortcuts` and `IntroFlow` with 4 each. One obsolete `FindObjectOfType` call remains. `Registry<T>` is referenced 31 times — (my grep); [docs/CODE_AUDIT.md L29](docs/CODE_AUDIT.md)
- 99 `Update`/`LateUpdate`/`FixedUpdate` methods exist in runtime code. A brace-matched scan found no direct `Find*`, LINQ, `ToArray`, `.materials` or `Microphone.devices` inside them; calls made through helpers were not traced. Remaining polls include `Ui2Explore` `InvokeRepeating` 0.2 s, `InfoPanel.LateUpdate` (L378; the audit said it "polls `ForceSolver` every frame"), and `Update` in `Ui2Guide`, `Ui2Settings`, `Ui2Help`, `Ui2Shell` and `DockController` (L921) — [Assets/scripts/experience/InfoPanel.cs L378](Assets/scripts/experience/InfoPanel.cs); [docs/CODE_AUDIT.md L60](docs/CODE_AUDIT.md)
- There are 31 `PlayerPrefs.` calls in runtime code — (my grep)
- `Microphone.devices` is now read only in `Assets/Being/Mic.cs:61` (cached, CS-344) — [Assets/Being/Mic.cs L61](Assets/Being/Mic.cs)
- The good pattern to copy: `Assets/Being` is its own assembly behind an `IHost` interface with 1% comments; others are the ScriptableObject data model, `EnvironmentController` and `AudioService` — [docs/CODE_AUDIT.md L14-L17, L36-L50](docs/CODE_AUDIT.md)
- Builders should be idempotent and run via `PrefabUtility.LoadPrefabContents` where practical — [CLAUDE.md L47](CLAUDE.md). The audit found builders that "create in the active scene with no `finally`", and UI 2.0's `Ui2Kit` depends on legacy `UiPrefabBuilder.Font` — [docs/CODE_AUDIT.md L67](docs/CODE_AUDIT.md)
- Scene and prefab merges: `.gitattributes` sets `*.unity`, `*.prefab` and `*.asset` to `merge=binary`, which allows no automatic merges. There is no LFS (zero `lfs` entries) and `.git` is 1.1 GB — [.gitattributes](.gitattributes); (my `du`)
- CS-123: 90 dangling prefab-instance overrides in `core_systems_scene` (`todo`) — [docs/BACKLOG.md L1110](docs/BACKLOG.md)

### Inferences
- The rework was meant to fix the same things the Phase 10 audit now lists: scene searches, singletons, god classes, untestable code and hand-edited prefabs. It ran under a stricter rule set (≤ 250-line files, 3 singletons, builder-only prefabs, observation-based gates). It stalled because it never reached owner sign-off on feel and visuals (CS-140, CS-162) while the legacy app kept gaining features: hand tracking (Phase 8), UI 2.0 and the being. The repository therefore now pays for two architectures, plus a rework-era cutover list that no longer matches reality.
- The god classes are growing back after their splits (Director +82 lines, Ui2Explore +17 since the split notes). Without an automated size or complexity budget (the rework had one, in RULES.md only), the audit's targets will drift.
- Any imported "architecture" or "refactor" skill must respect the owner's choice that the legacy tree is the product. It should port bug classes, not resurrect `Assets/Cosmic`, unless the owner decides otherwise (CODE_AUDIT owner decision 1 is still open).

### Gaps
- The exact reason the rework was not simply finished (cost, the owner's feel judgement or time) is only implied. I found the 13 Sep direction change but no written rationale beyond "the legacy `main_scene` app is the product".
- I did not trace per-frame cost through helper calls, so whether hot paths still allocate is unverified.

## 4. Render pipeline and platform facts

### Takeaway
The project uses the Built-in RP (no SRP asset) on Unity 6000.6.0f1, with OpenXR 1.18 and Unity's Meta OpenXR 2.6.1. The Meta XR SDK (`com.meta.xr.*`) is not used. Android builds are IL2CPP, ARM64, Vulkan and Single Pass Instanced. No code requests a refresh rate, target frame rate or foveation level, so the app runs at the runtime default (72 Hz per the docs' budget). There are no recorded profiling numbers.

### Cited Findings
- Editor `m_EditorVersion: 6000.6.0f1` — [ProjectSettings/ProjectVersion.txt L1](ProjectSettings/ProjectVersion.txt)
- Built-in RP: `m_CustomRenderPipeline: {fileID: 0}` — [ProjectSettings/GraphicsSettings.asset L56](ProjectSettings/GraphicsSettings.asset); `customRenderPipeline: {fileID: 0}` — [ProjectSettings/QualitySettings.asset L51](ProjectSettings/QualitySettings.asset). The stack is "Built-in Render Pipeline, Gamma, forward, 4× MSAA, no post stack" — [docs/SYSTEM_OVERVIEW.md L19](docs/SYSTEM_OVERVIEW.md)
- Packages: inputsystem 1.20.0, xr.interaction.toolkit 3.6.0, xr.hands 1.9.0, xr.openxr 1.18.0, xr.meta-openxr 2.6.1, xr.arfoundation 6.6.2, xr.management 4.7.0, test-framework 1.8.0, shadergraph 17.6.0, ugui 2.6.0, timeline 6.6.0, ai.assistant 2.19.0-pre.2 (the MCP relay) and ai.navigation 2.0.14. There is no `com.meta.xr.*` and no URP — [Packages/manifest.json](Packages/manifest.json)
- Enabled OpenXR features (parsed from the asset). Android: ARCamera, ARSession, DisplayUtilities, HandInteractionProfile, HandTracking, MetaHandTrackingAim, MetaQuestFeature, MetaQuestTouchPlus, OculusTouch, OpenXRCompositionLayers and OpenXRLifeCycle. Standalone: ARCamera, ARSession, HTCVive, HandInteraction, HandTracking, MetaHandTrackingAim, MetaQuestTouchPlus, MicrosoftMotionController, OculusTouch, CompositionLayers, LifeCycle and ValveIndex. 58 features are disabled — [Assets/XR/Settings/OpenXR Package Settings.asset](Assets/XR/Settings/OpenXR%20Package%20Settings.asset)
- Android render settings: `m_renderMode: 1` (SPI), `m_latencyOptimization: 1`, `m_depthSubmissionMode: 0` (no depth submission), `m_optimizeBufferDiscards: 1`, `m_symmetricProjection: 0`, `m_foveatedRenderingApi: 1`. Standalone: `m_renderMode: 0` (multi-pass) — [Assets/XR/Settings/OpenXR Package Settings.asset L605-L617](Assets/XR/Settings/OpenXR%20Package%20Settings.asset)
- Android player settings are written by code: IL2CPP, ARM64, min API 32, target API 34 ("Meta store requirement"), ASTC, Vulkan only, INTERNET forced, package `com.jdmaxilius.cosmicsimulationxr`, `AppVersion = "0.9.0"` — [Assets/build_scripts/Editor/Quest3ProjectSetup.cs L27, L39, L284-L299](Assets/build_scripts/Editor/Quest3ProjectSetup.cs)
- No `Application.targetFrameRate`, `RequestDisplayRefreshRate`/`TryGetDisplayRefreshRate` or foveation-level calls appear in `Assets/scripts`, `Assets/Being` or `Assets/build_scripts` (my grep; the only hits for the broader pattern were `Launch.cs`, `LegalNotices.cs` and the build scripts, on `XRDisplaySubsystem` and other terms). DisplayUtilities is enabled but unused for refresh selection — (my grep)
- The budget is stated as "Quest 3, 72 Hz, ≥ 60 fps" — [docs/TECHNICAL_OVERVIEW.md L270](docs/TECHNICAL_OVERVIEW.md). The testing roadmap targets E3 "72 fps in every scene; never below 60 for more than one second; stale frames ≈ 0; no thermal throttle in 20 min" — [docs/release/ROADMAP_QUEST_TESTING.md L51](docs/release/ROADMAP_QUEST_TESTING.md). The rework's P4 device budget was "every place under 13.9 ms" (72 Hz) — [docs/BACKLOG.md L296](docs/BACKLOG.md)
- Runtime cost notes: the Cosmic Web is rebuilt at run time "over several frames at 3 ms each" with 120,000 points — [docs/TECHNICAL_OVERVIEW.md L265](docs/TECHNICAL_OVERVIEW.md); [docs/SYSTEM_OVERVIEW.md L270](docs/SYSTEM_OVERVIEW.md). The nebula `NEBULA_SOFT_DEPTH` prepass cost is unmeasured — [docs/BACKLOG.md L1304](docs/BACKLOG.md)
- D-008: the OpenXR render-mode reading was backwards, and Android is Single Pass Instanced — [docs/decisions.md L133](docs/decisions.md)
- A later possibility is the shell on an OpenXR composition layer for sharper text, at the cost of depth sorting — [docs/release/QUEST_VR_PLAN.md L112-L113](docs/release/QUEST_VR_PLAN.md)
- Profiling numbers on record: none for the device. The only measured numbers are the voice latencies (175 ms and 182 ms, editor), the App Check, Ui2SelfCheck and P6 pass counts, and the material count of 1,239 staying flat across 12 pull-and-returns (CS-330 check) — [docs/SYSTEM_OVERVIEW.md L212](docs/SYSTEM_OVERVIEW.md); [docs/BACKLOG.md L2024](docs/BACKLOG.md)

### Inferences
- With Built-in RP, SPI, depth submission off and no explicit refresh-rate or foveation control, standard Quest performance levers are unexercised in code. These include requesting 72/90/120 Hz, fixed or dynamic foveation level, Application SpaceWarp (which needs motion vectors and has no BiRP support in Unity's path) and depth submission for reprojection. Any performance skill would need to work within BiRP-specific constraints.
- The project uses Unity's vendor-neutral OpenXR + Meta OpenXR stack, not Meta's own SDK (Building Blocks, OVRManager and similar). Skills written for the Meta XR SDK would not map directly.

### Gaps
- I did not read QualitySettings in detail (MSAA per platform, shadow settings) beyond the SYSTEM_OVERVIEW summary.
- Whether the foveation API value `1` corresponds to a particular API (e.g. SRP Foveation vs legacy) was not checked against the package enum.

## 5. Agent workflow assets already present and conventions any imported skill must respect

### Takeaway
The repo ships 8 Claude Code sub-agents and exactly one skill, `product-vision-discovery`, mirrored for Codex in `.agents/skills`. There are no skills for testing, performance or profiling, shaders and stereo, device runs (adb, OVR Metrics, logcat), builds and release, or code review beyond the `verifier` agent. There is no `.claude/settings.json` and there are no hooks. Imported skills would have to respect a strong local workflow: two tracks, a single relay, a verifier gate, the `<ID>: <title>` commit format, never marking unverified work done, credits logging, and "our name, copy and art only".

### Cited Findings
- Agents (`.claude/agents/`, 29-42 lines each): `orchestrator` (opus, plans waves from the backlog, dispatches), `unity-code` (opus, the [CC] track), `unity-editor` (opus, the [TERM] track, "Only ever run ONE of these at a time"), `scene-builder` (opus, builder scripts not hand assembly), `ui-figma` (sonnet, Figma file plus export), `asset-smith` (sonnet, "Reuse before sourcing before generating"), `verifier` (opus, adversarial diff review, read-only) and `scribe` (sonnet, docs and commit messages) — [.claude/agents/*.md frontmatter](.claude/agents); [CLAUDE.md L23-L39](CLAUDE.md)
- The agents' tool lists name `PowerShell`, and `unity-editor` still says "Client: `node <scratchpad>/umcp.js` ... Recreate them from `CLAUDE.md` if the scratchpad is empty". This conflicts with CLAUDE.md's "now checked in at `tools/mcp/` ... Stop recreating it in a scratchpad" — [.claude/agents/unity-editor.md L14](.claude/agents/unity-editor.md) vs [CLAUDE.md L53](CLAUDE.md) (documentation drift)
- `unity-code.md` says "`Object.GetInstanceID()` does not compile in 6000.6". CLAUDE.md says it is obsolete and the runner treats the warning as an error, so use `GetEntityId()` — [.claude/agents/unity-code.md L30](.claude/agents/unity-code.md); [CLAUDE.md L64](CLAUDE.md)
- The verifier's checklist covers wrong serialized reference types, `Awake` not having run, positioning the parent, metre constants on a mm canvas, `Shader.Find` on built-ins, text overflow, runtime-leaked material values, and "A ticket marked `done` that was not verified". It also checks stereo macros and target ≤ 4.5, desktop parity, "why" comments, and nothing snapping back — [.claude/agents/verifier.md L12-L31](.claude/agents/verifier.md)
- The only skill: `product-vision-discovery` (SKILL.md plus `references/templates.md` and `project-example.md`), in both `.claude/skills/` and `.agents/skills/` (Codex). Its purpose is visual brainstorming and UI/UX narrowing before implementation — [.claude/skills/product-vision-discovery/SKILL.md L1-L8](.claude/skills/product-vision-discovery/SKILL.md); [CLAUDE.md L74-L78](CLAUDE.md)
- The editor tooling is checked in at `tools/mcp/` (`umcp.js` list/call/run, `compile.ps1`, `enter_play_mode.cs`, `leave_play_mode.cs`, `smoke.cs`, `smoke_legacy.cs`, `rig_hand_look.cs`, `legacy/app_check.cs` and `rework/p0..p6_*.cs`) — [tools/mcp/README.md](tools/mcp/README.md); [CLAUDE.md L53](CLAUDE.md)
- Conventions from CLAUDE.md:
  - Pick work from `docs/BACKLOG.md` and update the relevant doc in the same commit as a behaviour change. Commit per task group on `quest3-port` with a plain-language message, and "Push to `main` only when asked"; the backlog says "Never push; the owner pushes".
  - "Reuse before sourcing before generating. Log every downloaded/generated asset in `Assets/_sources/CREDITS.md`".
  - "Our name, copy and art only: never use the reference app's name, logo, artwork or text".
  - "Keep desktop mode working; every hand interaction gets a mouse/keyboard equivalent".
  - "Don't commit `Builds/`, `.utmp/`, user settings. Revert runtime-leaked material values".
  - Run `verifier` over the combined diff before committing a wave, and use only one `unity-editor` at a time.
  - Sources: [CLAUDE.md L4-L50](CLAUDE.md); [docs/BACKLOG.md L9-L15](docs/BACKLOG.md)
- Device and editor hazards encoded as rules:
  - Never `OpenScene` in Single mode with a dirty scene (a modal blocks the relay).
  - Enter Play with `isPlaying = true`, since `EnterPlaymode()` via delayCall never fires.
  - Never edit scripts during Play.
  - Never write `UnityEngine.Input` (Input System only).
  - Change identity in `Quest3ProjectSetup` constants, because builds overwrite player settings.
  - All custom shaders need stereo macros, no geometry shaders and target ≤ 4.5.
  - Sources: [CLAUDE.md L55-L72](CLAUDE.md)
- Code-style rules from the audit: two-line "why" comments, no history in code, `Registry<T>` instead of `Find*`, and no per-frame allocation — [docs/CODE_AUDIT.md L73-L85](docs/CODE_AUDIT.md). Separately, RULES.md applies to `Assets/Cosmic` only — [Assets/Cosmic/RULES.md](Assets/Cosmic/RULES.md)
- Commit message format in practice: `CS-387 review fixes: ...`, `CS-385: ...`, `D-016: ...`, and `Merge main (...)` — [git log --oneline -60]
- The required attribution trailers are set by the session environment, not by repo files (no repo file defines them) — (observation)
- Licence and credits: the project is a fork of Microsoft Galaxy Explorer (MIT); `License.txt` is at the root. `Quest3ProjectSetup` ships `Assets/Resources/legal/galaxy_explorer_license.txt` and a project notice, and CS-117 adds an in-app licence page — [Assets/build_scripts/Editor/Quest3ProjectSetup.cs L49-L59](Assets/build_scripts/Editor/Quest3ProjectSetup.cs); [docs/BACKLOG.md L1479](docs/BACKLOG.md). D-011 treats the Gaia DR3 licence as an open question — [docs/decisions.md L84](docs/decisions.md)
- Secrets policy: the keystore exists only in the environment (D-013); `being_keys.asset` and `.env` are gitignored; and "Build Store APK" refuses when a key is in `being_keys.asset` (CS-299, CS-322) — [.gitignore L71-L73](.gitignore); [docs/decisions.md L56](docs/decisions.md); [docs/BACKLOG.md L1936](docs/BACKLOG.md). No secrets were found tracked in git (my `git ls-files` check for keys, `.env` and keystores)
- Other AI tools already in the loop: the Figma MCP (the UI 2.0 transfer), Higgsfield MCP (images and voice), Blender MCP, ChatGPT (CHAT-V2 Figma review track) and Codex (`.agents/skills`) — [docs/SYSTEM_OVERVIEW.md L29](docs/SYSTEM_OVERVIEW.md); [docs/BACKLOG.md CHAT-V2 rows](docs/BACKLOG.md)

### Inferences
- Missing skill areas that map to the documented gaps:
  - A Unity testing skill (UTF EditMode/PlayMode via `TestRunnerApi` through the relay, or batchmode). This matches CS-346 and audit W9.
  - A Quest device-run and performance skill (adb install, the `logcat -G 16M` filter, OVR Metrics CSV capture, per-eye checklist, proximity-sensor `automation_disable`). This matches CS-382, CS-224 and CS-319.
  - A shader and stereo audit skill (an automated version of the audit's "three greps per file plus a GUID closure"). This matches SHADER_STEREO_AUDIT §7 and the CS-346 shader-macro test.
  - A build and release skill (Configure Project, then Build APK or Build Store APK, then `apksigner`, then `ovr-platform-util`).
  - A Unity-YAML-aware code review or simplify skill aligned with the CODE_AUDIT rules.
  - CI (none exists; any CI skill needs a Unity licence and a runner).
- An imported skill must:
  - Write [CC]/[TERM] rows rather than silently doing the other track's work.
  - Never drive the relay in parallel.
  - Never claim device verification it cannot do.
  - Use the `<ID>: <title>` commit form and update docs in the same commit.
  - Log assets in CREDITS.md.
  - Avoid Meta-XR-SDK-specific (OVR*) or URP-specific advice unless the owner changes the stack.
  - Keep a desktop equivalent for every hand action.
- The Windows-bound relay (relay_win.exe, PowerShell) means cloud and Linux sessions cannot execute editor steps today. Skills that assume a local editor will only run in the terminal track.

### Gaps
- Not checked: any user-level or global Claude settings or hooks outside the repo, and whether the `.claude/skills` mirror is kept in sync automatically with `.agents/skills`.
- `docs/design/v2/CLAUDE_CODE_TICKETS.md` (CC-U2-* tickets referenced in the backlog) was not read.
