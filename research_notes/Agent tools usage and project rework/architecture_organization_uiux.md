# Unity 6 XR app: architecture, organisation and UI/UX best practice (2025-2026)

Research date: 6 Dec 2026. Scope: informing a full rework of a ~75k-line Unity 6000.6 BiRP project (OpenXR + XRI 3.6 + XR Hands, Quest 3 + desktop mouse mode, uGUI world-space panels, custom pointer layer, ScriptableObject content, many static singletons and `FindObjectOfType` calls).

**Source access note (read first).** These hosts returned DNS failure (`ENOTFOUND`) from this session even though the brief listed them as allowed: unity.com, docs.unity3d.com, docs.unity.com, discussions.unity.com, developers.meta.com. So nothing on those sites could be opened. Claims from them are **[SNIPPET]**: search-engine summaries of the page, not checked against the full text. Pages that were opened in full are marked **[OPENED]**. They were fetched through raw.githubusercontent.com, and two of them come from needle-mirror, an unofficial GitHub mirror of the published UPM package contents. Re-check the [SNIPPET] items once those hosts actually resolve.

---

## 1. Project organisation: folders, naming, asmdefs, third-party isolation, internal packages

### Takeaway
Unity's official position is that no folder structure is mandated. What matters is to document your naming and folder conventions, keep your own assets apart from third-party ones, avoid spaces in paths, and use assembly definitions to split code into separately compiled units with a one-way dependency graph. Feature-first layout with per-feature Runtime/Editor/Tests asmdefs is a practitioner convention that Unity's asmdef mechanics support, but no Unity page in this research mandates it.

### Cited Findings
- Unity's "Best practices for organizing your Unity project" page draws on the free e-book *Version control and project organization best practices for game developers*. It says to "Document your naming conventions and folder structure" and to "Keep your internal assets separate from third-party ones." — [SNIPPET] [Unity how-to: organizing your project](https://unity.com/how-to/organizing-your-project)
- The same page says there is no set folder structure, and its examples split the project by asset type. It recommends against spaces in file and folder names, because "Unity's command line tools have issues with path names that include spaces". It also advises against extra root-level folders and recommends keeping content inside `Assets`. — [SNIPPET] [Unity how-to: organizing your project](https://unity.com/how-to/organizing-your-project)
- On empty folders: "a user can easily commit the .meta file for an empty folder, but the folder itself won't end up under version control." — [SNIPPET] [Unity how-to: organizing your project](https://unity.com/how-to/organizing-your-project)
- Asmdef setup per the Unity 6 manual: "create a folder for each desired assembly and move the scripts that should belong to each assembly into the relevant folder. Then create Assembly Definition assets". Child folders join the parent assembly "unless the child folder has its own Assembly Definition or Assembly Reference asset." — [SNIPPET] [Unity 6.6 Manual: Introduction to assemblies](https://docs.unity3d.com/Manual/assembly-definitions-intro.html)
- An Assembly Reference (`.asmref`) puts scripts in a non-child folder into an existing assembly. The manual's example is pooling every `Editor` folder in the project into one assembly. Caveat: once a folder has an asmdef, its `Editor` subfolders are no longer compiled into the predefined Editor assembly, so they need their own Editor-only asmdef. — [SNIPPET] [Unity 6.6 Manual: Introduction to assemblies](https://docs.unity3d.com/Manual/assembly-definitions-intro.html)
- The manual's recommended way to edit asmdefs is through the Unity Editor (Inspector) rather than hand-editing the JSON, because the Editor validates changes. — [SNIPPET] [Unity 6.6 Manual: Introduction to assemblies](https://docs.unity3d.com/Manual/assembly-definitions-intro.html)
- A Unity Discussions thread titled "Folder Structure (Large Project)" exists, but its content could not be opened. — [SNIPPET, title only] [discussions.unity.com](https://discussions.unity.com/t/folder-structure-large-project/1547818)

### Inferences
These are reasoning from Unity's asmdef mechanics and common practice, not quoted guidance.
- **Recommended target layout for this project:** a single `Assets/_Project/` root, or `Assets/Cosmic/`, which already exists. Inside it, organise by feature, for example `Core/`, `XR/Input/`, `UI/`, `Experiences/<Scene>/`, `Content/`, `Audio/`, `Simulation/`. Each code-bearing feature gets `Runtime/`, `Editor/` and `Tests/` subfolders with an asmdef each. Third-party code stays in its own root folders (`Assets/ThirdParty/` or vendor folders) and is never edited in place. The `_` prefix sorts the folder first and makes the ownership line obvious, which is the point of Unity's "keep internal assets separate" advice.
- **Dependency direction:** `Core` (interfaces, events, data types, no `UnityEngine.XR` dependency) ← `Content` (ScriptableObject definitions) ← `XR.Input` / `Simulation` / `Audio` ← `UI` ← `Experiences` ← `App` (bootstrap, composition root). `Editor` asmdefs reference their Runtime asmdef and set Platforms = Editor. `Tests` asmdefs reference the Runtime assembly plus the test framework. Unity does not allow cyclic asmdef references, so the graph forces the layering to be real.
- **Compile-time win:** the main gain is that editing a leaf assembly (for example one experience) does not recompile `Core` or the third-party code. That matters here because every iteration goes through `compile.ps1` and a relay domain reload.
- **Embedded packages** (`Packages/com.jdmaxilius.<module>/` with a `package.json`) suit modules with a stable API that could be reused, such as the pointer/input layer or the editor MCP tooling. They also enforce that the module cannot see `Assets/`. Don't package churny gameplay code: packages add friction (immutable when installed from git, and separate versioning).
- Prefer Version Defines and Define Constraints in asmdefs over sprinkling `#if` across code. For this project, a `COSMIC_REWORK`-style flag could become an asmdef define constraint on a whole Rework assembly instead of per-file guards.

### Gaps
- The text of the newer Unity e-books *Create a C# style guide* and *Level up your code with design patterns and SOLID* could not be opened (unity.com unreachable), so their exact naming rules (PascalCase, `m_`/`_` prefixes, and so on) are not quoted here.
- No Unity source found that endorses feature-first over type-first for large projects. Unity's own page uses type-based examples while saying any structure is fine.

---

## 2. Runtime architecture: DI vs service location, ScriptableObject architecture, bootstrapping, replacing singletons and Find*, app-flow state machines, event-driven UI

### Takeaway
For a 2026 Unity XR app, the two credible paths are a hand-rolled composition root with a small service registry, or VContainer (still actively released, at v1.19.0). Either is combined with Unity's officially promoted ScriptableObject patterns (event channels, runtime sets, data containers) and a bootstrap scene that loads content scenes additively. UI Toolkit runtime data binding exists in Unity 6, but its performance evidence is mixed. A uGUI project gets most of the benefit from a plain MVP/presenter split.

### Cited Findings
- VContainer describes itself as an "extra fast" DI library for Unity. Its claims are "Basically 5-10x faster than Zenject" and zero allocation on resolve, except for spawned instances. The benchmarks are shown only as images. — [OPENED] [VContainer README](https://raw.githubusercontent.com/hadashiA/VContainer/master/README.md)
- VContainer features: nested `LifetimeScope`s, which can be created asynchronously or from prefabs; entry points via `RegisterEntryPoint<T>()` with `IStartable`/`IAsyncStartable` (UniTask), plus Start/Update-timed entry points; constructor, method, property and field injection; keyed registrations; an optional SourceGenerator "accelerated mode"; an editor diagnostics window; and ECS integration (beta). The install example pins v1.19.0, and the README states Unity 2018.4+ support. — [OPENED] [VContainer README](https://raw.githubusercontent.com/hadashiA/VContainer/master/README.md)
- Additively loaded scenes are parented to an existing scope with `LifetimeScope.EnqueueParent(...)`, and `LifetimeScope.Enqueue(...)` adds extra registrations to the next scope created. That maps directly onto a persistent bootstrap scene plus additive experience scenes. — [OPENED] [VContainer README](https://raw.githubusercontent.com/hadashiA/VContainer/master/README.md)
- Unity's official ScriptableObject architecture sample, PaddleGameSO, accompanies the e-book *Create modular game architecture in Unity with ScriptableObjects*. It demonstrates **data containers**, **delegate objects** (interchangeable logic in an SO), **event channels** (communication without direct references), **SO-based enums**, and **runtime sets**, which track objects across scenes "without a singleton". It starts from a `Bootloader_Scene`. The README itself cautions that adapting the patterns to production "will likely require additional tools and support" and that the sample favours clarity over compactness. — [OPENED] [PaddleGameSO README](https://raw.githubusercontent.com/UnityTechnologies/PaddleGameSO/main/README.md)
- UI Toolkit runtime binding: by default, property bags are generated "using reflection the first time a type is accessed". The `[CreateProperty]` attribute moves that work to compile time, and struct data sources reduce allocations. — [SNIPPET] [Unity 6.0 Manual: UI Toolkit for advanced developers, data binding](https://docs.unity3d.com/cn/current/Manual/best-practice-guides/ui-toolkit-for-advanced-unity-developers/data-binding.html)
- Forum reports on runtime binding performance are mixed. One user saw no gains across binding modes and update triggers. Unity staff said they fixed a slowdown when "pushing change notifications that were not consumed by any binding". — [SNIPPET] [Discussions: UI Toolkit Runtime Bindings performance](https://discussions.unity.com/t/ui-toolkit-runtime-bindings-performance/1593988)

### Inferences
- **DI choice for this project:** VContainer is the lowest-risk off-the-shelf container. It is maintained, fast, allocation-free on resolve, and its scene-parenting API fits additive scenes. Zenject/Extenject is widely regarded as stagnant, but I could not verify its maintenance status (see Gaps). The alternative is a ~200-line hand-written composition root: one `AppRoot` MonoBehaviour in a persistent Bootstrap scene builds plain C# services, then passes them to scene-level "installers" through an interface registry. That avoids a third-party dependency and is easy for AI agents to read. With many static singletons the migration path is the same either way, and step 3 is where the two options differ:
  1. Wrap each singleton behind an interface (`IAudioService`, `IExperienceDirector`, ...).
  2. Make the static `Instance` getter delegate to the registry, as a temporary shim.
  3. Move consumers to constructor or `[Inject]` injection (VContainer) or an explicit `Construct(...)` call from the installer (hand-rolled).
  4. Delete the shim.
- **Replacing `FindObjectOfType`:** use registration on `OnEnable`/`OnDisable` into a runtime set (an SO runtime set or a service-held list), or serialised references wired by the scene installer. `Object.FindObjectOfType` is already obsolete in Unity 6 in favour of `FindFirstObjectByType`/`FindAnyObjectByType` (knowledge, not re-verified here). Either way, ban Find* outside editor tools with an analyzer or a grep check in CI.
- **SO event channels: trade-offs.** They decouple scenes and are designer-friendly. But they hide control flow: call sites are found by searching assets, not code. They also carry runtime state across play sessions in the editor unless it is reset, and they invite "event spaghetti". Use them for cross-scene, low-frequency signals (experience changed, narration started). Use plain C# events or interfaces inside a feature.
- **App flow:** an explicit state machine for the top-level flow (Boot → Intro → Hub → Experience(n) → Transition), with each state owning scene load/unload and input-mode switching, replaces the implicit flags. This project's known `ExperienceDirector.IntroRunning` stall is exactly the failure mode an explicit state machine with timeouts and logging prevents.
- **Event-driven UI with uGUI:** MVP. The presenter is plain C#, subscribes to service events and pushes into the view. The view is a MonoBehaviour holding uGUI/TMP references and raising intent events. This keeps desktop and XR views as two thin views over one presenter (see §5).

### Gaps
- Could not open Zenject/Extenject or Reflex sources. The Reflex README URL returned 404, so there is no sourced 2026 status or benchmark for those two.
- The *Level up your code with design patterns and SOLID* e-book (service locator vs singleton discussion) could not be opened.

---

## 3. Content pipeline: Addressables vs Resources vs direct references, Android import settings, unused-asset detection, Project Auditor

### Takeaway
Meta's official guidance is ASTC texture compression, mipmaps on for in-world textures, downsizing Asset Store textures, and Optimize Mesh Data. Project Auditor is now a released, actively developed package (3.2.0, 30 Oct 2026; minimum Unity 6000.0) that audits code, assets, settings, shaders and build reports, and now also has Upgrade, Migrate to URP and Migrate to CoreCLR pages. No sourced Quest-specific Addressables guidance was found.

### Cited Findings
- Meta recommends ASTC as the global texture compression setting: it "provides the best balance between quality and file size". Keep mipmaps on for in-game textures. Asset Store textures "often come at resolutions which are wasteful for standalone". — [SNIPPET] [Meta: Unity best practices intro](https://developers.meta.com/horizon/documentation/unity/unity-best-practices-intro/); [Meta Tech Note: Unity Settings for Mobile VR](https://developers.meta.com/horizon/blog/tech-note-unity-settings-for-mobile-vr/)
- Optimize Mesh Data "removes vertex data from meshes that aren't referenced by materials", which can reduce APK size. — [SNIPPET] [Meta Tech Note: Unity Settings for Mobile VR](https://developers.meta.com/horizon/blog/tech-note-unity-settings-for-mobile-vr/)
- Project Auditor version history: 1.0.0 (5 Feb 2025, first full release); 1.0.2 (30 Jul 2025, NormalMap texture check, Domain Reload analyzer extended); 1.1.0 (25 Feb 2026, rules loaded from a separate `project-auditor-rules` package); 2.0.0 (15 Apr 2026, Obsolete API view); 3.0.x (Aug 2026, AnimationClip and Precompiled Assembly analyzers, analyzers moved to the Rules package, **minimum Unity 6000.0**); 3.1.0/3.1.1 (Sep 2026); **3.2.0 (30 Oct 2026): Upgrade page, "Migrate to URP" and "Migrate to CoreCLR" pages**. — [OPENED] [Project Auditor CHANGELOG via needle-mirror](https://raw.githubusercontent.com/needle-mirror/com.unity.project-auditor/master/CHANGELOG.md)
- What Project Auditor checks:
  - **Code:** allocations and boxing, MonoBehaviour hot paths, empty MonoBehaviour methods, `String.Concat`, params-array allocations, obsolete API, and a Roslyn Domain Reload analyzer (static state and delegate deregistration in `OnDisable`).
  - **Assets:** textures (mip streaming, solid-colour textures, anisotropy, NormalMap type), AudioClips, Meshes, Materials, Animation and Animator, plus a **Resources-folder audit**.
  - **Settings:** project, IL2CPP, SRP/URP.
  - **Shaders:** variant auditing, SRP Batcher compatibility, compiler messages, Player.log variant parsing, fog-variant stripping.
  - **Build Report:** size and steps, saved after each build.

  — [OPENED] [Project Auditor CHANGELOG via needle-mirror](https://raw.githubusercontent.com/needle-mirror/com.unity.project-auditor/master/CHANGELOG.md)
- The changelog does not say Project Auditor became part of the editor core. It is still described as a package. — [OPENED] same source

### Inferences
- **Addressables vs Resources vs direct refs for Quest:** for a single-APK app of this size with no DLC or remote content, direct serialized references plus additive scenes are simplest. Everything referenced from scenes in the build is included, and unreferenced assets are stripped automatically. That is the cheapest "unused asset removal" there is. `Resources/` defeats stripping: everything in it ships. Project Auditor's Resources audit and the Build Report make that visible, so drain `Resources/` first. Addressables pay off only if you need memory-controlled loading of large experience content (load or unload a whole experience's textures and audio), an APK over 1 GB with OBB/asset packs, or remote updates. Its cost is a build step, group management and async loading everywhere.
- **Import presets:** use Unity Presets plus an `AssetPostprocessor` per folder to enforce Android settings. For example: ASTC 6x6 for colour (4x4 for UI and normal maps), max size by folder, mipmaps on for world textures and off for UI, sprites in atlases. For audio: Vorbis, *Compressed In Memory* for SFX, *Streaming* for long narration and music, mono for spatialized clips. These are common-practice values, not Meta-quoted (see Gaps).
- **Unused-asset detection workflow:** do a release build and read the Build Report (Project Auditor Build Report view) for what actually ships. Compare it against `AssetDatabase.GetDependencies` from the build scenes to list unreferenced assets. Move suspected-unused assets into a quarantine folder, outside build scenes and Resources, rather than deleting them. Delete after a release cycle.
- Project Auditor's new "Migrate to URP" page is a signal that BiRP's future is limited (see §4 XRI note). Plan the rework so a later URP switch touches only materials and shaders, not architecture.

### Gaps
- No Meta- or Unity-sourced guidance found on Vorbis vs ADPCM or on load types for Quest. The search found none, and Google VR guidance only notes that decompression and streaming cost CPU.
- No sourced Quest-specific Addressables guidance or size thresholds.
- The Meta Draw Calls page with per-headset targets was referenced but not opened. A third-party page (skills.sh) lists numbers that could not be validated, so they are omitted.

---

## 4. XR UI technology in Unity 6: uGUI + XRI vs UI Toolkit world space; text; samples

### Takeaway
UI Toolkit world-space panels arrived in Unity 6.2. XRI support grew release by release: poke and near-far interaction in 3.2 (Jun 2025), the ray interactor in 3.4 (Feb 2026), hover and scroll in 3.5, and auto-registered colliders in 3.7 (Oct 2026). Unity's newest UI comparison pages now recommend UI Toolkit for world-space and VR UI, where the 6.2 page still recommended uGUI. For an existing uGUI + TMP project on BiRP with custom shaders, uGUI remains the lower-risk choice for this rework. UI Toolkit world space is worth a pilot for text-heavy panels. XRI's next major version (7.0) requires Unity 7000.0 and drops BiRP from its samples.

### Cited Findings
- XRI UI Toolkit world-space history (all from the package changelog):

  | Version (date) | Change |
  |---|---|
  | 3.2.0-pre.1 (28 Apr 2025) | "Added pre-release support for UI Toolkit interaction for world-space based UI documents", requires Unity 6.2+ |
  | 3.4.0 (3 Feb 2026) | "Added UI Toolkit world-space support to `XRRayInteractor` for Unity 6.2.0 and newer", plus z-depth poke for UITK Buttons/Toggles |
  | 3.5.0-pre.1 (16 Mar 2026) | UITK hover enter/exit events, UI scroll input on Ray and Near-Far interactors |
  | 3.7.0-pre.1 (3 Sep 2026) | dynamically created UITK colliders auto-registered when `XRUIToolkitManager` is present |
  | 7.0.0-pre.1 (14 Nov 2026) | `PanelRenderer` support for world-space UITK panels |

  — [OPENED] [XRI CHANGELOG via needle-mirror](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)
- XRI version line: 3.6.0 (6 Aug 2026), 3.6.1 (24 Aug 2026), **3.7.0 (16 Oct 2026)**, 7.0.0-pre.1 (14 Nov 2026). 3.5.1 raised the minimum editor to 6000.0 LTS. 7.0.0-pre.1 changed the minimum Unity version from 6000.0 to **7000.0**. — [OPENED] [XRI CHANGELOG](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)
- XRI 7.0.0-pre.1: "All samples have been updated to only support the Universal Render Pipeline." The `MaterialPipelineHandler` and its `BiRP_Fresnel` shader were removed. — [OPENED] [XRI CHANGELOG](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)
- `XRUIInputModule` changes:

  | Version | Change |
  |---|---|
  | 3.1.0 | initialises to the Input System when the project uses it; `activeInputMode` deprecated |
  | 3.4.0 | Non Tracked Scroll Delta Multiplier |
  | 3.5.0-pre.1 | touchscreen and mouse actions gated by `enableTouchInput`/`enableMouseInput` |
  | 3.5.1 | "Logs a warning and disables conflicting input modules such as `InputSystemUIInputModule`" |

  The 3.5.1 change is directly relevant to a desktop-mouse plus XR dual setup: use **one** `XRUIInputModule` with mouse input enabled, not two modules. — [OPENED] [XRI CHANGELOG](https://raw.githubusercontent.com/needle-mirror/com.unity.xr.interaction.toolkit/master/CHANGELOG.md)
- `TrackedDeviceGraphicRaycaster` fixes: raycaster-to-interactor mapping by sorting order (3.2.0-pre.1), and poke selection evaluated against the wrong UI target (3.4.0). — [OPENED] same source
- Spatial Keyboard sample: added in 3.0.2 (May 2024); 10-key numpad in 3.4.0-pre.1; **hand support in 3.7.0-pre.1** (depends on the Hands Interaction Demo sample). World Space UI sample (UITK + uGUI demo scene): documented in 3.2.0; Input Field examples added in 3.5.1. — [OPENED] same source
- Setup per XRI docs: a basic UITK world panel needs a Collider and a UI Document. Ray input needs an `XRUIToolkitManager` in the scene. Poke needs `XRSimpleInteractable` + `XRPokeFilter`. The docs warn that `WorldSpacePanel_Auto` (auto box collider) can conflict with `XRGrabInteractable`. Over Link in the Editor, input to UITK objects may appear not to work. — [SNIPPET] [XRI 3.4 manual: UI Toolkit world space support](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.4/manual/ui-world-space-ui-toolkit-support.html); [XRI 3.4: World Space UI sample](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.4/manual/samples-world-space-ui.html)
- An issue-tracker entry reports UITK world panels becoming non-interactive when the program loses focus. — [SNIPPET] [Unity Issue Tracker](https://issuetracker.unity.com/issues/21436/world-space-ui-toolkit-panels-are-not-interactive-when-the-program-loses-focus)
- World-space UITK requires enabling "Enable World Space Rendering" in Project Settings → UI Toolkit, then choosing the World Space render mode in Panel Settings. Screen-space and world-space panels can coexist via different Panel Settings. — [SNIPPET, alpha-tester forum report] [Discussions: UI Toolkit development status Feb 2025](https://discussions.unity.com/t/ui-toolkit-development-status-and-next-milestones-february-2025/1607740?page=4)
- Unity has a dedicated guide, "Create World Space UI with UI Toolkit in Unity 6.2". — [SNIPPET, title] [unity.com resource](https://unity.com/en/resources/how-to-create-world-space-ui-toolkit)
- Unity's UI comparison pages disagree by version:
  - 6.2 page: uGUI is the runtime recommendation for world-space and VR, and uGUI "might be better" when UITK lacks a needed feature or older content must be reused.
  - 6.6/6.7 pages: **UI Toolkit** is recommended for world-space UI and VR; data binding is UITK-only; custom materials and shaders are listed as supported by both.

  — [SNIPPET] [Unity 6.2 Manual: UI system comparison](https://docs.unity3d.com/6000.2/Documentation/Manual/UI-system-compare.html); contradicted or updated by [Unity 6.7 Manual: Comparison of UI systems](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/ui-system-compare)
- The current manual has a "World space panel input configuration" page under Unity 6.6 (6000.6). — [SNIPPET, title] [Unity Manual 6000.6](https://docs.unity3d.com/Manual/ui-systems/world-space-panel-input-configuration.html)

### Inferences
- **Decision for this rework:** keep uGUI + TextMeshPro + `TrackedDeviceGraphicRaycaster` + a single `XRUIInputModule` as the production path.
  - The project already has uGUI panels, a custom pointer layer and custom BiRP shaders.
  - XRI's UITK path is still moving (7.0 changes the panel component API: `uiDocument` → `panelComponent`).
  - Link-in-editor UITK input is flaky, which hurts this project's relay-driven verification loop.

  Revisit UITK when the project moves to Unity 7 / XRI 7 / URP together.
- **Custom pointer layer:** the rework should consider deleting the custom `GEPointer`/`GEInputEvents` layer in favour of XRI interactors + `XRUIInputModule` for UI, and XRI interactables for 3D objects. Keep only a thin adapter for the desktop mouse, which `XRUIInputModule` mouse input plus a camera-ray interactor can largely cover. The trade-off is migration cost against no longer owning bespoke input routing.
- **Text:** TMP SDF stays the text solution for uGUI. Size text by **angular size**, not points. Compute world height from distance d and target angle θ as h = 2·d·tan(θ/2). Bake this into a `PanelScaler` component so panels keep a constant apparent size at any spawn distance; visionOS does this natively (§5).
- **Version pinning:** XRI 3.7.x is the last line that supports Unity 6000.x according to the 7.0 min-version change. Plan to upgrade 3.6 → 3.7 (hand support in the Spatial Keyboard, auto collider registration) and treat 7.x as a Unity 7 migration item.

### Gaps
- MRTK3 UX components status in 2026: not researched successfully. No sourced information here.
- Could not open the XRI 3.6/3.7 manual pages to confirm current UITK limitations (for example input fields and nested scroll views on hands).
- No source found on whether Unity's BiRP is formally deprecated in 6.x. The XRI 7 samples dropping BiRP and Project Auditor's "Migrate to URP" page are indirect signals only.

---

## 5. XR UX guidelines: distance, angular size, follow vs world-locked, hand menus, feedback, comfort, accessibility, dual desktop/XR

### Takeaway
Meta and Apple broadly agree on these points:
- Reading content goes at about 1 m or further, slightly below eye level.
- Touch-first UI goes at about 42–46 cm.
- Targets are about 2.5–3° of visual angle with at least 12 mm spacing.
- Menus should not stay pinned to a moving wrist.
- Content should keep a consistent apparent (angular) size.
- Contrast should be at least 4.5:1.

### Cited Findings
- Meta hands guidance:
  - To encourage touch, "Position UI between 42cm and 46cm from the user", and "One distance does not fit all bodies."
  - Target size of about 2.5°–3° for both direct touch and ray casting, with a minimum spacing of 12 mm between adjacent interactables.
  - "Avoid anchoring menus to the user's hand or wrist": a wrist-following menu moves while the other hand tries to poke it. Spawning from the wrist is acceptable if the menu becomes static and world-positioned once it appears.

  — [SNIPPET] [Meta: Hands UI best practices](https://developers.meta.com/horizon/design/hands-ui-best-practices/)
- Meta suggests content at about 1 m, slightly below eye level. Gaze targets should be at least 3.0° of visual angle. The MR design guideline recommends **angular scaling** for information such as dialogs so it stays readable at any distance. — [SNIPPET] [Meta: MR design guideline](https://developers.meta.com/horizon/design/mr-design-guideline/); [Meta: Eyes best practices](https://developers.meta.com/horizon/design/eyes-best-practices/)
- Meta panel defaults: 1024dp × 640dp, minimum 384dp × 500dp. The panel page was reportedly updated in March 2026. Horizon OS panel sizing calls for larger fonts and higher contrast than on mobile. — [SNIPPET] [Meta: Panels](https://developers.meta.com/horizon/design/panels/); [Meta: Horizon OS panel sizing](https://developers.meta.com/horizon/essentials/horizon-os-panel-sizing/)
- Text: at least 14px for readable text, 18px or more for comfortable reading, and contrast of at least 4.5:1 for regular text. This is in Meta's Android-apps design requirements, i.e. 2D panel apps. — [SNIPPET] [Meta: Design requirements (Android apps)](https://developers.meta.com/horizon/documentation/android-apps/design-requirements)
- Meta has dedicated Comfort, Accessibility and Typography guideline pages. Their content was not retrieved. — [SNIPPET, titles] [Meta: Comfort](https://developers.meta.com/horizon/design/comfort/); [Meta: Accessibility](https://developers.meta.com/horizon/design/accessibility/); [Meta: Typography](https://developers.meta.com/vr/design/styles_typography/)
- Meta publishes an LLM-oriented index of its design docs. It is useful for agents once the host is reachable. — [SNIPPET, title] [Meta design llms.txt](https://developers.meta.com/horizon/llmstxt/design/llms.txt)
- Apple visionOS:
  - Visual comfort is "paramount".
  - Place content for reading or long engagement at least one metre away.
  - visionOS "automatically increases a window's scale as it moves away" so apparent size stays constant.
  - Changing focus depth often causes eye strain.

  — [SNIPPET] [Apple HIG: Spatial layout](https://developer.apple.com/design/human-interface-guidelines/spatial-layout.md); [Apple HIG: Designing for visionOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-visionos.md); [WWDC23 10073](https://developer.apple.com/videos/play/wwdc2023/10073/)

### Inferences
- **Placement policy for this app:**
  - **Info cards and reading panels:** world-locked, about 1.0–1.5 m, slightly below eye level, angularly scaled.
  - **Dock and hand menu:** spawned at the palm or wrist on a gesture, then left static in world space, per Meta. Not continuously wrist-attached.
  - **Notifications and hint cards:** lazy-follow with a dead zone, re-centring only when they leave about a 30–40° cone. The tuning values are practice, not sourced. XRI ships a `LazyFollow` component (knowledge, not re-verified in this session).
  - **Touch targets:** at least 2.5–3° and 12 mm spacing. On a 1 m panel, 3° ≈ 52 mm.
- **Feedback stack per interactable:** hover state (visual), press state (visual + depth for poke), audio click, and controller haptics. With hands there is no haptics, so make visual and audio feedback carry the weight. Use XRI affordance or state components, or one shared `InteractableFeedback` component, rather than per-button scripts.
- **Dual desktop/XR presentation:** one presenter and model, two layouts or presentation profiles (world-space canvas in XR, screen-space overlay or HUD in desktop), selected by an `IPresentationMode` service at boot. Every hand interaction maps to a mouse/keyboard action through Input System action maps, which matches this project's rule.
- **Accessibility:** captions for narration, which this app already has as VO clips. A text-scale setting that multiplies the angular-size target. Everything reachable one-handed and seated. Avoid UI that needs head turns above ±30–35° horizontally (practice, not sourced).

### Gaps
- No sourced lazy-follow tuning values (dead zones, lag) from Meta or Apple.
- Meta Comfort, Accessibility and Typography page contents not retrieved. The text-size numbers above come from the Android-panel-app requirements and may not map one-to-one to custom world-space UI.

---

## 6. Performance architecture for Quest: update budgeting, GC, Burst/Jobs, draw calls with BiRP, instancing, LOD, profiling cadence

### Takeaway
Unity's current manual endorses a custom update manager only once per-frame callbacks number in the hundreds or thousands, and only after profiling. Meta's guidance is to reduce state changes, share materials and atlas textures, and use ASTC. Project Auditor (§3) now provides automated checks for code allocations, hot paths and domain-reload hazards.

### Cited Findings
- The Unity Manual's "Using a custom update manager" page:
  - There is "a small but significant overhead to invoking managed-code callbacks from native code".
  - A custom update manager "can be beneficial when the number of MonoBehaviour instances with per-frame update callbacks reaches the hundreds or thousands".
  - It is "not a one-size-fits-all solution": profile first.

  — [SNIPPET] [Unity 6.6 Manual: events per frame optimization](https://docs.unity.com/en-us/engine/6000.6/manual/scripting/managing-update-order/events-per-frame-optimization)
- The origin is Valentin Simonov's "10000 Update() calls" (Unity blog, 23 Dec 2015). It measured the native-to-managed call cost and found that iterating an array beats a `List<>` in the manager loop. — [SNIPPET] [Unity blog: 10000 Update() calls](https://unity.com/blog/engine-platform/10000-update-calls)
- Anecdotal forum measurement for 10,000 updates: about 0.3–0.4 ms with a manager vs 4.4–5.2 ms without. Another thread found that per-item `if` checks in the manager loop erode the benefit. — [SNIPPET, community, unverified] [Discussions: 50k Update conundrum](https://discussions.unity.com/t/should-i-use-an-update-manager-the-50k-update-conundrum/765661); [Discussions: update call performance tests](https://discussions.unity.com/t/a-lot-of-update-call-performance-test-results-why-unity-not-using-array/1542201)
- Meta: draw-call cost is often dominated by state changes between draws. Reduce material and texture switches, be batch-friendly, share materials and use atlases. Per-headset draw-call targets are on Meta's "Draw Calls on Meta Quest" page. — [SNIPPET] [Meta: Unity mobile performance intro](https://developers.meta.com/horizon/documentation/unity/unity-mobile-performance-intro/); [Meta: Unity best practices intro](https://developers.meta.com/horizon/documentation/unity/unity-best-practices-intro/)
- Meta's Mobile VR tech note recommends spatialized audio and setting DSP Buffer Size to "Good latency". — [SNIPPET] [Meta Tech Note: Unity Settings for Mobile VR](https://developers.meta.com/horizon/blog/tech-note-unity-settings-for-mobile-vr/)
- Project Auditor code checks cover allocation, boxing, `String.Concat`, params arrays, empty MonoBehaviour methods, MonoBehaviour hot-path and critical-context analysis, and a Domain Reload Roslyn analyzer covering static fields and properties and delegate deregistration. — [OPENED] [Project Auditor CHANGELOG](https://raw.githubusercontent.com/needle-mirror/com.unity.project-auditor/master/CHANGELOG.md)

### Inferences
- **For this project:** a simulation with many orbiting bodies is the classic case for one `SimulationTicker` that advances all orbit/rotation state in a single loop over structs. Move to `IJobParallelForTransform` + Burst only if profiling shows the main thread is bound by that loop. On Quest 3, the GPU and fill rate (passthrough plus transparent galaxy particles) is more likely the limit than C# update cost.
- **Static singletons and Enter Play Mode Options:** if domain reload is disabled for faster iteration, every static field needs explicit reset. Project Auditor's Domain Reload analyzer flags these. That is another argument for DI or scoped services over statics.
- **BiRP draw calls:** use GPU instancing on shared materials for repeated bodies and labels, static batching for static scenery, SDF text atlases shared across TMP labels, and atlased UI sprites (one canvas material). Split dynamic canvases from static ones, because a uGUI canvas rebuild is triggered by any child change. Stereo: Single Pass Instanced on Android requires stereo macros in every custom shader (already in this project's CLAUDE.md).
- **Profiling cadence:** run Project Auditor on every PR or wave (it is cheap and static). Run the Profiler on device (development build, autoconnect) at each milestone using a fixed walk-through. Take a Memory Profiler snapshot before and after each experience switch to catch leaks across additive scene loads. Track build size through Build Report snapshots.

### Gaps
- Exact Meta per-headset draw-call and triangle budgets for Quest 3 not retrieved; the Meta page was unreachable.
- No sourced 2026 Unity guidance on Burst/Jobs specifically for XR simulation workloads.
- Custom update manager figures beyond the Unity manual's qualitative statement are anecdotal forum data.
