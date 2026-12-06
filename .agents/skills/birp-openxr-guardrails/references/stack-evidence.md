# Where each guardrail comes from

Part of `birp-openxr-guardrails`. Use this when someone asks "says who?" or when a rule seems out of date: check the
cited file, and if the file has changed, update the skill (bump `metadata.version`, set `verified`).

| Rule | Evidence in the repo | Enforced by |
|---|---|---|
| Built-in RP | No SRP asset in `ProjectSettings/GraphicsSettings.asset`; no `com.unity.render-pipelines.*` in `Packages/manifest.json`; `docs/rework/02_TARGET_ARCHITECTURE.md` 4.5 ("Built-in RP until the R8 gate decides otherwise") | Review; R8 gate |
| URP-only features unavailable (SpaceWarp, SRP foveation, VFX Graph, GPU Resident Drawer) | `research_notes/Unity XR agent skills rework plan/quest_tooling_testing_performance.md` section 4; `next_level_xr_space_apps.md` | Review |
| OpenXR + Unity OpenXR Meta, no Core SDK | `Packages/manifest.json`: `com.unity.xr.openxr` 1.18.0, `com.unity.xr.meta-openxr` 2.6.1, no `com.meta.xr.*`; D-012 (no Meta Platform SDK) | Review; `tools/checks` banned-API list (R1-P1-01) |
| Input System only | AGENTS.md Never 1; CS-354 (Active Input Handling = Input System only; `UnityEngine.Input` throws) | `.claude/hooks/guard.mjs cs-edit`; `tools/checks/banned_api.py` (R1-P1-01) |
| One rig, GE layer | `Assets/prefabs/xr/ge_xr_rig.prefab`; `Assets/scripts/XR/` (`GEPointer`, `GEInteractable`, `GEInputEvents`, `ManipulationHandler`, `XRInputRig`); `docs/TECHNICAL_OVERVIEW.md` boot flow; target architecture 4.4 keeps `Pointer`/`Interactable` | Review |
| SPI on Android, Multi Pass on Link | `Assets/XR/Settings/OpenXR Package Settings.asset` (`m_renderMode: 1` Android, `0` Standalone); enum in the OpenXR package `OpenXRRenderSettings.cs`; `docs/SHADER_STEREO_AUDIT.md` section 1 | `tools/checks/stereo_macros.py` (R1-P1-02); device one-eye check |
| Shader target at most 4.5, no geometry shaders | AGENTS.md "Always"; CLAUDE.md Build | `tools/checks/stereo_macros.py` |
| `Quest3ProjectSetup` owns player settings | `Assets/build_scripts/Editor/Quest3ProjectSetup.cs` (`AndroidPackageId = "com.jdmaxilius.cosmicsimulationxr"`, `ConfigureProject()` on menu **Cosmic Simulation > Quest 3 > Configure Project** and before every build in `Quest3Build.cs`) | `.claude/settings.json` asks before `Edit(./ProjectSettings/**)` |
| `GetEntityId()` | AGENTS.md Never 3; `tools/mcp/README.md` runner limits | `guard.mjs cs-edit` |
| `CompilePlayerScripts` never through the relay | AGENTS.md Never 2 (editor crash, 14 Oct 2026) | `guard.mjs cs-edit` |
| `OpenScene` Single mode | AGENTS.md Never 4 (modal blocks the relay) | Review |
| `isPlaying = true`, poll | AGENTS.md "Driving Unity"; `tools/mcp/enter_play_mode.cs` | Use the checked-in script |
| One `unity-editor` | AGENTS.md Never 6 | `guard.mjs editor-lock` (`.claude/locks/unity-editor.lock`) |
| Desktop parity | AGENTS.md "Always" | Review; acceptance walk (FX-ACC, R1-P2) |
| `OnRenderImage` reaches one eye | Class comment in `Assets/scripts/experience/Bloom.cs` | Review |
| `multi_compile_instancing` is not a stereo fix | Comment in `Assets/shaders/sun_shader.shader`; audit section 4e; CS-096 | Review |
| `SetInstanceMultiplier` pending | `docs/BACKLOG.md` CS-118 [TERM] row and the 12 Sep research note; R2-P2-01 | `stereo_macros.py` warns only |
| No new singletons / `Find*` | R1-P1-03 budget ratchet (18 singletons, 77 `Find*` at the start of the rework) | `tools/checks/budgets.py` |

Versions in `compatibility` were read from `Packages/manifest.json` and `ProjectSettings/ProjectVersion.txt` on
6 Dec 2026. When any of them changes, re-check this table and the translation table.
