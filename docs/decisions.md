# Decision log

One row per decision that shapes the product or the codebase. Newest first.
A decision recorded here overrides anything older in the other documents; when
you change one, update the affected docs in the same commit.

---

## 2026-12-06 — Rework programme

### D-017 — Skill and tool intake: rewrite, pin, credit (PROPOSED, awaiting the owner)
**Decision (proposed).** No third-party agent skill, plugin or MCP server is installed live. A useful one is read at a pinned
40-character commit, grepped for injected instructions and scripts, rewritten in our own words as a project skill under
`.agents/skills/`, version-stamped (`compatibility:` Unity, OpenXR, XRI versions) and logged in `Assets/_sources/CREDITS.md` with
source, commit and licence. Apache-2.0 sources keep their copyright line and a "modified" note; Unity Companion License material is
used inside this Unity project only; proprietary packages are used, never copied. **Exceptions:** first-party vendor tools, always
pinned — Meta's `metavr` (1.11.0) and Unity's CLI and its own skills. Device-touching MCP servers are registered in local scope,
never in a committed `.mcp.json`.
**Why.** Snyk's February 2026 audit of 3,984 public skills found 13.4% with a critical issue and 76 malicious; unpinned `npx -y`
pulls whatever is newest; most packs assume URP or the Meta XR SDK, which this project does not use, so installed skills would
steer agents wrong (`reports/Agent tools usage and project rework.md`).
**Consequence.** Enforced in part by `.claude/settings.json` and `.claude/hooks/guard.mjs` (unpinned `npx -y` blocked, `metavr init`
denied). Rework R0-P2 writes the first project skills under this rule. Takes effect when the owner approves (G0).

## 2026-10-15 — Quest readiness

### D-016 — Headset UI: ray-first panels, world-locked with recall, headset paths for every desktop action
**Decision.** The owner took every recommendation in `docs/release/QUEST_VR_PLAN.md` section 5: UI 2.0 stays a
flat world-space panel reached by ray at about 1 m (no "3D UI" rebuild); it stays where it is parked, and the Meta
recenter and the palm menu bring it back, with a cue when it is out of view; the body card stays in the shell; the
labels toggle and moving or scaling scene places get headset paths; the palm menu stays and is fixed for UI 2.0.
**Why.** Meta's guidance (ray band 0.8-3 m, world-locked UI summoned back rather than chasing the head) and the
reference apps use flat panels placed well in space; the gaps found were placement and behaviour, not dimensionality.
**Consequence.** Phase 11 tickets CS-373 to CS-380 are built to these answers; CS-352 (palm menu restyle) stays open.

---

## 2026-10-14 — Code audit

### D-015 — TouchScript and the Phase 0 scene backups are deleted
**Decision.** `Assets/external/TouchScript` (vendored, 11 MB) and `Assets/scenes/_backup_original/` (the Phase 0
copies of the five original scenes) are deleted, with the `TouchManager` prefab instance that was still saved in
`core_systems_scene`. Owner's direction, 14 Oct: delete them as long as the project works; git keeps them.
**Why.** Nothing in the build used either once `ViewPivot` replaced TouchScript's camera controller (CS-353), and
the backups were the last thing referencing TouchScript.
**Consequence.** To bring either back: `git checkout a921ecf -- Assets/external/TouchScript Assets/scenes/_backup_original`
(and their `.meta` files). The relay's constant `PluginImporter` version warning went with TouchScript's Windows
touch plugins.

---

## 2026-10-06 — Meta Horizon Store track

### D-012 — Store v1: free, 13+, Quest 3 and 3S only, no Meta Platform SDK
**Owner decisions, 6 October 2026**, answering D1, D3, D4 and D5 of `docs/release/ROADMAP_META_HORIZON_STORE.md`.

- **Free for v1.** No financial account, no IAP. Price can come with a later update.
- **Age group 13+** (`TEENS_AND_ADULTS` on upload). The voice guide streams speech to OpenAI; a younger
  declaration would bring child-data rules onto that. The copy's reading age of about 12 stays a writing target.
- **Quest 3 and Quest 3S only.** Same chipset and the passthrough the app is designed around. The manifest
  declares `quest3|quest3s`; Quest 2 and Pro would each need their own performance pass first.
- **No Meta Platform SDK, so no entitlement check.** VRC.Quest.Security.1 is *Recommended*, not required
  ("Apps are not required to perform a platform entitlement check"), and a free app has no revenue to protect.
  CS-235 leaves v1. Revisit if the app becomes paid.
- **Publisher is the owner as an individual.** The app record exists: "Cosmic Simulation XR", App ID
  `1436957446161428`, organization "Juan Diego Lugo" (admin identity verification, no business verification).

Consequences in the code, same day: `Quest3ProjectSetup.ConfigureStoreFeatures` limits the Meta Quest feature's
target devices and turns on the passthrough loading screen on every build; `Quest3Manifest.cs` writes the
documented device names, `excludeFromRecents` and removes `BLUETOOTH`.

### D-013 — The release keystore and its passwords never enter the repository
**CS-236, 6 October 2026.** The store build (`Quest3Build.BuildStoreApk`) reads `COSMIC_KEYSTORE_PATH`,
`COSMIC_KEYSTORE_PASS`, `COSMIC_KEYALIAS` and `COSMIC_KEYALIAS_PASS` from the process environment, refuses to
build if any is missing or the file is absent, applies the keystore to `PlayerSettings.Android` for that build
only and restores the previous values afterwards. The bench **Build APK** stays debug-signed.

Why the environment rather than Project Settings or a file: Unity serializes the keystore path and alias into
`ProjectSettings.asset`, which is committed; a password file in the project is one `git add` from public; and
the store ties the app to this signature for good, so a leak or a loss is not recoverable. The owner creates the
keystore and sets the variables by hand (`docs/release/RELEASE_SIGNING.md`); no agent session is given the
passwords.

### D-014 — Manifest corrections go through XR Management's provider interface, not a custom AndroidManifest.xml
**6 October 2026.** Three entries Meta's release-manifest page requires are not written by the Unity packages:
`android:excludeFromRecents="true"` on the launch activity, the device names `quest3|quest3s` (the OpenXR
package writes Quest 3 as `eureka`), and the absence of `BLUETOOTH` (Unity adds it with `Microphone`; the
OpenXR package's own older code path strips it as a cert failure, the current path does not).

They are supplied by `Assets/build_scripts/Editor/Quest3Manifest.cs`, an `IAndroidManifestRequirementProvider`:
the public interface the OpenXR Meta Quest feature itself uses. A custom `Assets/Plugins/Android/AndroidManifest.xml`
was rejected because it has to restate the whole GameActivity declaration and silently goes stale when Unity
changes its template; a second `IPostGenerateGradleAndroidProject` was rejected because it would race the
package's own at the same callback order.

---

## 2026-09-12 — Phase 7 (terminal session)

### D-011 — Source bulk star and galaxy catalogues from AT-HYG and OpenNGC, and treat Gaia DR3's licence as an open question until someone confirms it in writing
**Constraint on the D-010 expansion, 12 September 2026.** The expansion needs bulk catalogue data to place stars and galaxies at real positions. Gaia is the obvious source and is the wrong first choice.

The research pass (`docs/research/scale_and_rendering.md`) reports **Gaia DR3 data as CC BY-NC 3.0 IGO - non-commercial** - and notes it is widely and wrongly assumed to be BY-SA. **This has not been independently confirmed.** The attempt was made and failed: the ESA Gaia archive page renders its terms client-side and returned nothing fetchable, and this session's web-search budget was already exhausted by the research agents. So it is recorded as unconfirmed.

Unconfirmed is enough to act on here, because the asymmetry is severe. This app is heading for a paid Meta Store listing, so a non-commercial clause on bundled data is a licensing defect that ships inside the APK and is not fixable after release. Against that, the cost of avoiding Gaia is close to zero:

- **AT-HYG** (CC BY-SA 4.0) for stars - permissive, commercial-safe, and already the right shape for a star field.
- **OpenNGC** for galaxies - and it is the better source regardless, because it hands over Hubble type, position angle, axis ratio and magnitude in a single row, which is very nearly the profile the galaxy builder now takes.

So: **do not pull Gaia bulk data into the build.** If someone later wants it, the gate is a written confirmation of the licence recorded in this file, not an assumption. Every catalogue that does get used is logged in `Assets/_sources/CREDITS.md` with its licence, per the standing rule from D-003.

### D-010 — The one-to-one contract with the reference app is lifted
**Owner decision, 12 September 2026, explicit.** "It doesn't matter if it doesn't follow the GDD... we want to expand more."

Until now the GDD's preamble bound the app to a one-to-one reproduction of the COSMIC XR reference: seven places, matching objects, matching interactions. D-002 had already added three extra Milky Way destinations within that frame. This goes further: **other galaxies, and other real planetary systems inside our own galaxy, as places the player can see and travel to.**

Why record it rather than just build it. The clause was load-bearing in both directions — it is why several tickets were closed as out of scope, and it is the sentence a future session would cite while deleting new content it did not recognise. GDD section 4.8 and this entry exist so that cannot happen quietly.

What does **not** change:

- **Truthfulness.** New places come from real published data (NASA Exoplanet Archive, ESA/Hubble, ESA/Webb, NED). Where an appearance is modelled or an artist's impression rather than measured, the copy says so. This is the reason the research phase came before any building.
- **Our own name, copy and art.** Unchanged from D-001.
- **The interaction idiom.** Expansion reuses the existing `ExperienceModule.Kind = Destination` and `ExperienceDirector.OpenDestination` path — a tag in a parent view that opens a place in front of you, which you grab and scale. It does **not** reintroduce the drill-down navigation retired in CS-087, and it does not add camera locomotion between places: flying the viewer between galaxies is both a comfort problem in VR and a different app from the one this is.
- **The Quest 3 budget.** Technical Overview section 7.4 still binds. New content that cannot hold frame rate is not shipped because it is interesting.

Consequence for the roadmap: this adds a phase beyond Phase 7 rather than reopening Phases 4 and 5, which still owe their existing tickets. The expansion is planned as its own set of tickets so the release path is not blocked by it.

### D-009 - Remove the vendored TouchScript TUIO/OSC module rather than justify it
CS-112 offered a choice: remove the module or record why it stays. **Removed.**

The deciding fact is one the privacy policy did not have. The policy said the module
"takes no action and opens no port in this build", which is true of its behaviour, and
concluded it was inert. But both libraries were marked `Android: enabled: 1` in their
`.meta` plugin settings, and `TuioInput.cs` sat under `Assets/`, so it compiled into the
app's own assembly and referenced them. The capability therefore **shipped in the APK**;
only its invocation was absent. That is precisely the shape an automated store scan
flags, and it sat against a policy whose first line promises no network connection.

Nothing was lost. The module was a closed cluster: no script inside TouchScript outside
the module referenced it, nothing in the project referenced `TuioInput`, TouchScript has
no assembly definition tying the folder in, and the only "external" GUID reference was
the folder's own `.meta`. 14 files removed; the project compiles clean.

This does not pre-empt CS-100, which asks whether TouchScript should go entirely and
Active Input Handling move to Input System only. It removes the one part of it with a
capability we would have had to explain, and leaves the touchscreen support that CS-100
is actually about.

### D-008 · The OpenXR render-mode reading was backwards; Android is Single Pass Instanced
**Finding, not a choice — recorded as a decision because it reverses one already on
record.** Android, the shipping Quest 3 build, runs **Single Pass Instanced**.
Windows/Link runs **Multi Pass**.
**Evidence.** `OpenXRSettings.RenderMode` is declared
`MultiPass = 0, SinglePassInstanced = 1` in
`Library/PackageCache/com.unity.xr.openxr@b5b77b4027be/Runtime/Settings/OpenXRRenderSettings.cs:16-27`
(field default `SinglePassInstanced`), and the settings asset,
`Assets/XR/Settings/OpenXR Package Settings.asset`, holds `m_renderMode: 1` under
`m_Name: Android` and `m_renderMode: 0` under `m_Name: Standalone` (`m_Name: WebGL` is
also `1`, moot since it does not ship). Read directly from the package cache and the
asset during a terminal session with the live editor open, not inferred from either
file's surrounding code.
**What this reverses.** A `[CC]` session on 12 Sep, with no editor available, read the
same two sources by eye and got the assignment backwards — it recorded Android as
Multi Pass and Standalone as Single Pass Instanced, and on that basis flagged
`CLAUDE.md`'s original line ("Android multiview; Windows/Link multi-pass") as wrong.
`CLAUDE.md` was right the whole time; the note correcting it was the error, and it had
propagated into `docs/BACKLOG.md`'s `[TERM]` priority queue (items 22 through 24, since
rewritten) and into CS-095's acceptance criteria (since corrected in the same file).
**Why it matters.** A missing stereo macro is a broken eye under Single Pass Instanced
and an invisible bug under Multi Pass. With the reading corrected, **Android is where a
missing macro actually breaks something**, and Windows/Link — the platform every prior
verification step aimed at — is the one where the same bug hides. Any future
close-one-eye check for a stereo-macro fix has to run against the standalone Android
build, or against Link with the render mode explicitly forced to Single Pass Instanced;
a default Link session proves nothing about what ships.
**Consequence.** CS-095 and CS-096's device-verification steps now name Android (or a
forced-SPI Link) rather than a default Link session. No shader code changes as a result
of this entry alone — CS-096's fixes were already written on the (correct) assumption
that the shipping platform was the one at risk, because that ticket's own author read
the same two sources correctly on 12 Sep, ahead of the queue note above it.

---

## 2026-09-12 — Phase 6

### D-007 · Music ducks under narration — **awaiting owner sign-off**
**Decision (provisional).** While `VOManager` is speaking, music drops to 55 % of
its level over 0.35 s and comes back the same way.
**Why.** GDD §9 says nothing about ducking; it separates the two layers by
mastering alone (−16 LUFS music against −14 narration, 2 dB apart). Two dB is
not much room, and the narration plays from a spatial pooled source at the
camera while the bed is flat 2D, so the bed is the thing that blurs consonants.
The duck is one multiplier on our own two sources — nothing touches the
narration itself — and setting `narrationDuck` to 1 on the component turns it
off entirely.

### D-006 · Which music bed belongs to which room state — **awaiting owner sign-off**
**Decision (provisional).** GDD §9 asks for one ambient track per environment
mode and names the three tracks the project owns, but not which is which. There
are four modes, so one track is used twice:

| Room state | Bed |
|---|---|
| Passthrough | `background_music_audio_clip` |
| Dimmed | `bgm_system_audio_clip` |
| Black halo | `bgm_galaxy_audio_clip` |
| Full black | `bgm_galaxy_audio_clip` |

**Why.** `background_music` is the neutral bed the app has always played, which
suits the state where the player's own room is the backdrop. The dimmed state
covers the solar system, the planets row and Andromeda — the places you are
looking *at* something — and the two dark states put you *in* deep space, so
they share the galaxy bed. Sharing also means opening a nebula inside the Milky
Way map does not change the music under the map.
**Consequence.** The mapping lives in `ExperienceWiring.MusicTracks` and is
written into `MusicController.tracks` in the boot scene; changing it is an
inspector edit, or a one-line edit plus re-running *Install Runtime Systems*.
Levels (0.35 on every track) still need a listening pass against the GDD's
−16 LUFS target.

---

## 2026-09-11 — Phase 0 kick-off decisions

### D-005 · Phase 4 runs before Phase 5
**Decision.** Build the Milky Way destinations, nebula overlays and the black hole
(Phase 4) before Andromeda, Galaxies and Cosmic Web (Phase 5).
**Why.** Phase 4 is mostly re-composition of assets we already own, so it lands
sooner and exercises the overlay and environment systems that Phase 5 depends on.

### D-004 · Keep the original intro, add two hint cards
**Decision.** The original Galaxy Explorer intro stays: logo, Earth-pin placement
(which anchors content in the room), then the galaxy. Two one-time hint cards
follow placement — "pinch to grab" and "two hands to resize" — styled like the
intro's own prompts. No separate onboarding sequence.
**Why.** The intro is finished, narrated content that also performs the room
anchoring; replacing it with cards would throw away work and a good first
impression. The hints cover the two gestures the reference app teaches.
**Supersedes.** The three-card onboarding proposed in the roadmap v1.0.

### D-003 · Original narration reused; new clips are TTS until Phase 6
**Decision.** The 22 recorded narration clips in the project are used as they are.
The 11 clips the new content needs (Andromeda, Cosmic Web, Galaxies, Helix,
Orion, and six moons) get Windows Speech placeholders now, and a natural voice
chosen to sit close to the original narrator at Phase 6.
**Why.** The recorded voice is the best asset we have and costs nothing. Only the
gaps need filling, and nothing downstream blocks on how they are voiced.

### D-002 · The three extra Milky Way destinations stay on
**Decision.** Pillars of Creation, NGC 1501 and Trumpler 14 ship alongside the six
destinations the reference shows (Helix, Crab, Solar System, Galactic Center,
Homunculus, Orion). Nine in total.
**Why.** They are finished content with professional narration already in the
project. Hiding them for strict parity would remove value for no gain.
**Trade-off.** The Milky Way map differs from the reference by three labels; the
GDD records this as intentional.

### D-001a · The rename lives in the build script, not just Project Settings
**Found 11 Sep 2026, after the first build.** `Quest3ProjectSetup.ConfigureProject()` runs at the start of every
build and sets the Android package id from its own constant, so the first
renamed APK still shipped as `com.jdmaxilius.galaxyexplorer` under the new
name. The constant is now `com.jdmaxilius.cosmicsimulationxr`, and the editor
menus moved from "Galaxy Explorer" to "Cosmic Simulation" with the APK renamed
to `CosmicSimulationXR.apk`.
**Rule.** Identity and player settings are owned by `Quest3ProjectSetup`. Change
them there; Project Settings alone will be overwritten by the next build.

**Extended 12 Sep 2026 (CS-113) — the version number too.** The store-readiness
audit found no version constant anywhere: `bundleVersion` sat at the inherited
`1.0` and `AndroidBundleVersionCode` at `1`, owned by nothing and reverted by
nothing, which is exactly the shape of the bug above waiting to happen again.
`Quest3ProjectSetup.AppVersion` is now the single constant, written to
`PlayerSettings.bundleVersion` on every `ConfigureProject()` (and by
`Unity6WindowsBuild`, which does not call it, so the desktop build shows the
same number). **Starting version `0.9.0`**: the app is content-complete but has
never been submitted, and roadmap phases 6-7 are unfinished, so `1.0.0` is
reserved for the first build that actually goes to the Meta store. Bump the
patch for a fix and the minor when a roadmap phase lands.
The Android version code is **derived** from that string —
`major * 10000 + minor * 100 + patch`, so `0.9.0` is `900` and `1.0.0` is
`10000` — rather than kept as a second number, because Meta refuses an upload
whose code has not increased and two hand-maintained numbers drift. The
consequence is that minor and patch must stay below 100, and that re-uploading
a build without bumping `AppVersion` will be rejected, which is correct.
`Application.version` is what runtime code reads; the constant is editor-only.

### D-001 · Renamed to Cosmic Simulation XR
**Decision.** Product name "Cosmic Simulation XR"; bundle id
`com.jdmaxilius.cosmicsimulationxr` (was `com.jdmaxilius.galaxyexplorer`).
**Why.** The identity should match the product before any store listing exists;
renaming later is disruptive.
**Consequence.** A new build installs alongside the old Galaxy Explorer build on
the headset rather than over it. Uninstall the old one to avoid confusion.

---

## Earlier (during the Quest 3 port)

| Date | Decision | Why |
|---|---|---|
| 2026-09-11 | Remove MRTK v2, build a thin XRI layer in `Assets/scripts/XR` | MRTK 2.x has no Unity 6 support; MRTK3's XRI3 line is pre-release |
| 2026-09-11 | OpenXR + Unity OpenXR: Meta, staying on the Built-in Render Pipeline | 43 custom BiRP shaders; URP would mean rewriting all of them |
| 2026-09-11 | Passthrough by default with a VR toggle | Matches the original HoloLens intent and the reference app |
| 2026-09-11 | Keep a desktop mouse/keyboard mode | Lets the app be tested and demonstrated without a headset |
| 2026-09-11 | Work on branch `quest3-port`, mirror to `main` | One line of history; `main` is what other machines and cloud sessions pull |
