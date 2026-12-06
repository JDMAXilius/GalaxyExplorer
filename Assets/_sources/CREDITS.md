# Asset credits and licences

Every asset that did not ship with the original Galaxy Explorer project gets a
row here: what it is, where it came from, under what licence, and what we did to
it. Add the row **in the same commit that adds the asset** (working rule in
`CLAUDE.md`).

## Licence notes

| Source | Licence | Attribution required |
|---|---|---|
| Microsoft Galaxy Explorer (the project we forked) | MIT | Yes — kept in `LICENSE` and the About panel |
| NASA (nasa.gov, images.nasa.gov, science.nasa.gov) | Public domain | Not required; we credit anyway |
| NASA/ESA Hubble (esahubble.org) | CC BY 4.0 | Yes — "NASA, ESA and <team>" |
| ESA/Webb (esawebb.org) | CC BY 4.0 | Yes |
| USGS Astrogeology | Public domain | Not required; we credit anyway |
| Solar System Scope textures | CC BY 4.0 | Yes — "Solar System Scope (solarsystemscope.com)" |
| Higgsfield generations (ours) | Owned by the account holder | No |
| Windows Speech synthesis (ours) | Owned output | No |

NASA does not endorse this app; NASA imagery is used only as imagery.

## Assets added by us

| File | What | Source | Licence | Date | Edits |
|---|---|---|---|---|---|
| `Assets/audio/vo_audio_clips/vo_destinations_audio_clips/vo_destination_moon_audio_clip.wav` | Moon narration (placeholder) | Windows Speech (Zira), script written by us | Ours | 2026-09-11 | 44.1 kHz mono, normalised on import |
| `Assets/Textures/moon_preview_icon.png` | Moon icon for the desktop bar | Rendered in-project from `moon_model.fbx` + `moon_material` | Ours (derived from the MIT project) | 2026-09-11 | 256x256, alpha, lit from upper left |
| `Assets/Textures/icons/sprite_button_help.png` | Help icon | Drawn by us (System.Drawing) | Ours | 2026-09-11 | 256x256 white line art |
| `Assets/Textures/icons/sprite_button_view.png` | Recenter icon | Drawn by us | Ours | 2026-09-11 | 256x256 |
| `Assets/Textures/icons/sprite_button_sound_on.png` | Unmuted icon | Drawn by us | Ours | 2026-09-11 | 256x256 |
| `Assets/Textures/icons/sprite_button_sound_off.png` | Muted icon | Drawn by us | Ours | 2026-09-11 | 256x256 |
| `Assets/ui/figma/ui_rounded_r{8,16,32,48,64}.png` | Nine-slice rounded plates, 1/2/4/6/8 mm | Drawn by us in Figma `qWxL0ZGiyI7aRjnQAVISoI`, page **Export - Unity** | Ours | 2026-09-11 | White only, tinted at runtime; 8 px per mm |
| `Assets/ui/figma/ui_tile_foot.png` | Dark foot under a dock tile name | Drawn by us in Figma, same page | Ours | 2026-09-11 | 32x208, transparent to 75% black |
| `Assets/ui/figma/icon_{passthrough,recenter,help,mute,close,back}.png` | Dock and control icons | Drawn by us in Figma as SVG, same page | Ours | 2026-09-11 | 128x128 white line art; SVG sources in `Assets/_sources/figma_svg/` |
| `Assets/ui/figma/icon_{reset,about}.png`, `Assets/Resources/ui/icon_dock.png` | Dock Reset and About glyphs; the palm menu's Dock glyph (CS-306) | Drawn by us: signed-distance shapes rasterised by a short Python script, 4x4 supersampled | Ours | 2026-10-14 | 128x128 white line art on transparent, 7 px stroke to match `icon_being` |
| `Assets/Textures/nebulae/helix_texture.jpg` | Helix Nebula (NGC 7293), destination `helix` | ESA/Hubble release `heic0307a` — NASA, NOAO, ESA, the Hubble Helix Nebula Team, M. Meixner (STScI), and T.A. Rector (NRAO) — https://esahubble.org/images/heic0307a/ | CC BY 4.0 | 2026-09-11 | Original 8000x8000; centre-cropped square (already square) and downscaled to 2048x2048, JPEG q92 |
| `Assets/Textures/nebulae/orion_texture.jpg` | Orion Nebula (M42), destination `orion` | ESA/Hubble release `heic0601a` — NASA, ESA, M. Robberto (STScI/ESA) and the Hubble Space Telescope Orion Treasury Project Team — https://esahubble.org/images/heic0601a/ | CC BY 4.0 | 2026-09-11 | Original 18000x18000; downscaled to 2048x2048, JPEG q92 |
| `Assets/Textures/nebulae/crab_texture.jpg` | Crab Nebula (M1), destination `crab` — clean replacement for `Assets/Textures/crab_nebula_texture.jpg` (which has a credit line burnt into the corner) | ESA/Hubble release `heic0515a` — NASA, ESA and Allison Loll/Jeff Hester (Arizona State University); acknowledgement Davide De Martin (ESA/Hubble) — https://esahubble.org/images/heic0515a/ | CC BY 4.0 | 2026-09-11 | Original 3864x3864; downscaled to 2048x2048, JPEG q92 |
| `Assets/Textures/nebulae/homunculus_texture.jpg` | Homunculus / Eta Carinae, destination `homunculus` — clean replacement for `Assets/Textures/homunculus_texture.jpg` (burnt-in credit line) | ESA/Hubble release `heic1912a` — NASA, ESA, N. Smith (University of Arizona, Tucson), and J. Morse (BoldlyGo Institute, New York) — https://esahubble.org/images/heic1912a/ | CC BY 4.0 | 2026-09-11 | Original 1779x1805 (no larger release available); centre-cropped square and downscaled to 1024x1024, JPEG q92 |
| `Assets/Textures/galaxies/deep_field_hubble_udf_texture.jpg` | Hubble Ultra Deep Field — source plate for the galaxy sprite atlas (CS-063) | ESA/Hubble release `heic0611b` — NASA, ESA, and S. Beckwith (STScI) and the HUDF Team — https://esahubble.org/images/heic0611b/ | CC BY 4.0 | 2026-09-11 | Original 6200x6200; downscaled to 2048x2048, JPEG q92 |
| `Assets/Textures/galaxies/deep_field_webb_smacs0723_texture.jpg` | Webb's First Deep Field (SMACS 0723) — second source plate for the galaxy sprite atlas | ESA/Webb release `webb-first-deep-field` — NASA, ESA, CSA, and STScI — https://esawebb.org/images/webb-first-deep-field/ | CC BY 4.0 | 2026-09-11 | Original 4537x4630; centre-cropped square and downscaled to 2048x2048, JPEG q92 |

Import settings for the six files above are applied automatically by
`Assets/scripts/Editor/AstronomyTextureImporter.cs` — mip maps on, Read/Write
off, and ASTC 6x6 on Android — so a re-downloaded or re-cropped plate cannot
come back uncompressed and readable. Menu **Cosmic Simulation → Reimport
Astronomy Textures** forces a pass.

## Reused instead of sourced (ticket CS-005)

These rows in the old pending table are already covered by textures inherited
from the MIT project, so nothing was downloaded for them:

| Subject | Existing file | Size |
|---|---|---|
| Pillars of Creation | `Assets/Textures/pillars_texture.tga` | 1774x1751 |
| NGC 1501 | `Assets/Textures/ngc1501_texture.jpg` | 690x691 |
| Trumpler 14 | `Assets/Textures/trumpler_texture.jpg` | 1200x1200 |
| Crab Nebula (old plate, still wired into `poi_magic_window_crab_nebula_material`) | `Assets/Textures/crab_nebula_texture.jpg` | 3864x2923 |
| Homunculus (old plate, still wired into `poi_magic_window_homunculus_nebula_material`) | `Assets/Textures/homunculus_texture.jpg` | 1600x1580 |

## Pending (ticket CS-005)

| Needed for | Subject | Intended source | Note |
|---|---|---|---|
| Planet map (optional upgrade) | Moon | USGS Astrogeology LROC | Deferred. `Assets/Textures/moon_diffuse_speculare_texture.tga` is 4096x2048 but is **not** an equirectangular map — it is an atlas laid out for the custom `moon_model` UVs, with specular in the alpha channel. A USGS LROC map is not a drop-in; swapping it needs a re-UV or a re-projection plus specular repacking, which belongs with the Phase 3 material work, not with sourcing. |
| Planet map (optional upgrade) | Earth | NASA Blue Marble | Deferred for the same reason: `Assets/Textures/earth_diffude_specular_texture.tga` is a 4096x4096 atlas (not 2:1 equirect) with specular in alpha, and there are matching normal/cloud plates keyed to the same layout. |

## Sky panorama generated 13 September 2026

| File | How it was made | Why it is not a photograph |
|---|---|---|
| `Assets/Textures/nebulae/domes/sky_crab.png` | Higgsfield, `gpt_image_2_5`, 1344 x 576. Job `11d4b6ec-0627-4ba9-9ca9-4df0f502a8f6`. Prompted as the Crab's own far reaches: rusty orange and deep red filaments in a tangled web, a blue-white synchrotron haze in one region, mostly black, stars throughout. | The sky the Crab's own volume stands in, so the object does not stop at the edge of its points. |
| `Assets/Textures/nebulae/domes/sky_teal.png`, `sky_amber.png`, `sky_starfield.png`, `sky_violet.png` | Higgsfield, `gpt_image_2_5`, 1344 x 576. Jobs `2ee6a454`, `0f46733e`, `bf95b2de`, `9b78beea`. | Four skies for the other six nebulae, chosen by what the object is: two planetary nebulae under the same teal, an eruption under warm dust, the two objects inside star clouds under a crowded field, Orion under violet dust. |
| `Assets/Textures/nebulae/domes/deep_sky_panorama.png` | Higgsfield, `gpt_image_2_5`, 1344 x 576, one prompt asking for at least 80 per cent empty black, sparse separated pinpoint stars and a single faint distant glow. Job `a29004e6-a293-41e7-9b23-268feb3ec587`. | **Generated, not observed, and it is the only part of a nebula place that is.** The gas, the dust, the stars in the volume and every colour in them come from the object's own telescope plate. No telescope has taken a full-sphere plate of the sky *around* any of these objects, so a real one cannot exist - which is exactly why the nebula's own square plate could never be the dome, and why it was being stretched across a patch of sky and washing the gas out. Shared by all seven nebulae: a starfield beyond the gas is not specific to which nebula you are standing in. |

## Narration generated 12 September 2026

The 22 original narration clips are the recorded performance inherited with Microsoft's Galaxy
Explorer under its MIT licence, and are reused unchanged. The 19 clips below did not exist and were
**synthesised**, not recorded.

| | |
|---|---|
| Tool | Higgsfield, model `seed_audio` (Seed Audio 1.0, ByteDance) |
| Voice | Preset "Holden" (`3c9d6053-6334-592c-8997-4e325286af3f`), male, middle-aged |
| Format | 24 kHz mono WAV (the originals are 44.1 kHz - see the note below) |
| Cost | about 16 credits |
| Scripts | the project's own copy, from `docs/copy/moons.md`, `docs/copy/nebulae.md` and the module panels |

**How the voice was chosen, and what it is not.** The original narrator's fundamental frequency was
measured across four of the inherited clips - earth, galactic_center, milky_way and saturn - giving a
median of about **112 Hz**, which is squarely male speech. Four male presets were then generated on the
same test line and measured the same way: Holden 102.6 Hz, Emmett 121.8 Hz, Arthur 151.9 Hz, Reid
175.2 Hz. Holden and Emmett were within 10 Hz either side and the owner chose Holden.

This is a **near match in register, not a clone**. No model was trained on the original recordings and
no attempt was made to reproduce the original performer's identity - that voice belongs to a person,
and synthesising new lines in it for a commercial release is a different act from reusing the MIT
clips. Anyone revisiting this should keep that distinction.

Clips: ganymede, callisto, io, europa, titan, mimas, iapetus, enceladus, phobos, deimos, andromeda,
cosmic_web, galaxies, helix, orion, whirlpool, pinwheel, triangulum, hd110067.

*Known gap:* the generated clips are 24 kHz against the originals' 44.1 kHz. Unity resamples on import
so they play correctly, but a careful listener on good headphones may hear the difference between an
inherited clip and a generated one. Regenerating at a higher sample rate, if the model supports it, is
the fix.

## Being greeting placeholder (16 Sep 2026)

| | |
|---|---|
| File | `Assets/audio/being/being_greeting_audio_clip.wav` |
| Tool | Higgsfield, model `seed_audio`, preset voice "Holden" (`3c9d6053-6334-592c-8997-4e325286af3f`) - the voice already chosen for the new narration clips above. Replaced the first Windows Speech (Zira) placeholder on the same day at the owner's request. |
| Format | 24 kHz 16-bit stereo WAV, trimmed to the speech (1.25-4.75 s of the 6.5 s render) with 20 ms fades |
| Line | "Hello, and welcome. What can I help you with?" |
| Cost | 0.3 credits (job `cbbbe690-dec8-49ab-99a3-293daecd7f09`) |
| Note | The owner asked for a one-to-one match of the intro narrator. That voice is a real person's recording, so it was **not** cloned - see the note on the narration clips above. Holden is the near match in register the owner already chose. |

## Settings gear icon (16 Sep 2026)

| | |
|---|---|
| File | `Assets/ui/figma/icon_settings.png` |
| Tool | Drawn in code (Python, Pillow): an eight-tooth white gear on transparent, 128 × 128, supersampled 4× |
| Licence | Original to this project. No SVG source yet; add one to `Assets/_sources/figma_svg/` when the Figma file gets the icon. |

## Being cues (27 Sep 2026)

| | |
|---|---|
| Files | `Assets/Being/Audio/being_listen.wav`, `Assets/Being/Audio/being_close.wav` |
| Tool | None. Written by `Assets/Being/Editor/BeingPrefab.cs` (`Cue`) on the first **Build Being**: a soft sine note with a second harmonic, 6 ms attack and a linear decay - E5 then A5 for the listening chime, one D6 blip for the closing tick. 24 kHz 16-bit mono WAV. |
| Note | Regenerate by deleting the files and building again. No licence to carry. |

## Triton and Charon (27 Sep 2026)

| File | What | Source | Licence | Edits |
|---|---|---|---|---|
| `Assets/Textures/moons/triton_texture.jpg` | Triton global map, Neptune's moon | USGS Astrogeology, *Triton Voyager 2 Global Color Mosaic 600m* (NASA/JPL/USGS), 1024 px sample - https://astrogeology.usgs.gov/search/map/triton_voyager_2_global_color_mosaic_600m | Public domain (USGS asks that authors be cited) | The 38.5 % never imaged by Voyager 2 filled with the map's own mean surface colour, feathered at the edge |
| `Assets/Textures/moons/charon_texture.jpg` | Charon global map, Pluto's moon | USGS Astrogeology, *Charon New Horizons LORRI MVIC Global Mosaic 300m* (NASA/JHUAPL/SwRI/USGS), 1024 px sample - https://astrogeology.usgs.gov/search/map/charon_new_horizons_lorri_mvic_global_mosaic_300m | Public domain (cite authors) | The 34.9 % in polar night during the flyby filled with the map's mean grey, feathered |
| `Assets/audio/vo_audio_clips/vo_destinations_audio_clips/vo_destination_triton_audio_clip.wav`, `..._charon_audio_clip.wav` | Narration for the two moons | Higgsfield `seed_audio`, preset voice Holden (as the other synthesised narration), script from `docs/copy/moons.md`; jobs `2198d6e5-0578-4f51-a6e6-69064c4c10c0`, `798e01af-3861-416a-9e89-b6e5f6867142` | Ours | 24 kHz mono, trimmed to the speech with 20 ms fades; about 1.8 credits |

The unimaged areas are shown as a flat tone because no spacecraft has photographed them; they are not invented terrain.

## The rest of the moons (27 Sep 2026)

| Files | What | Source | Licence |
|---|---|---|---|
| `Assets/Textures/moons/{rhea,dione,tethys}_texture.jpg` | Rhea, Dione, Tethys global maps | USGS Astrogeology: *Rhea Cassini-Voyager Global Mosaic 417m*, *Dione Cassini-Voyager Global Mosaic 154m*, *Tethys Cassini Global Mosaic 293m* (NASA/JPL/Space Science Institute/USGS), full-map previews at 1024 x 512 | Public domain (cite authors) |
| `Assets/Textures/moons/{miranda,ariel,umbriel,titania,oberon,proteus,nereid,styx,nix,kerberos,hydra}_texture.jpg` | **Generated** surfaces for moons no spacecraft has mapped whole | `tools/moons/make_moon_maps.py`: a height field built on the sphere (craters, rift valleys, Miranda's coronae, Umbriel's Wunda ring), shaded like a mosaic, coloured with each moon's measured albedo and tint | Ours |
| `Assets/audio/vo_audio_clips/vo_destinations_audio_clips/vo_destination_<id>_audio_clip.wav` for the fourteen | Narration | Higgsfield `seed_audio`, preset Holden, script from `docs/copy/moons.md`; about 12.6 credits | Ours |

**The generated maps are not observations.** Voyager 2 imaged only the southern halves of the Uranian moons, a few
frames of Proteus and a single dot for Nereid; New Horizons resolved Pluto's four small moons as a handful of
pixels. The character of each map follows what is known (brightness, colour, cratering, the named features) but
every crater and valley is placed at random. Pluto's small moons are irregular, and are shaped by `Assets/scripts/Editor/MoonShapes.cs` to their measured New Horizons axes (Nix 50 x 33 x 31 km, Hydra 51 x 36 x 31, Kerberos 19 x 10 x 9 as two lobes, Styx 16 x 9 x 8); the lumps on them are invented.

## UI 2.0 sprites (13 Oct 2026)

Drawn in code for this project with Python Pillow (no third-party artwork), white on transparent, tinted at run time:

- `Assets/ui/figma/ui_rounded_r64_fill.png` — rounded rectangle with transparent corners, nine-sliced. The older `ui_rounded_r64.png` has opaque dark corners and is left as it is for the legacy UI.
- `Assets/ui/figma/ui_rounded_r64_ring.png` — rounded outline ring, nine-sliced.
- `Assets/ui/figma/ui_rounded_r64_glow.png` — blurred ring for the selected-state halo, drawn in code, nine-sliced.
- `Assets/ui/figma/v2_companion.png` — the companion orb for the dock's Guide item, cut out of the owner-approved UI 2.0 concept image `docs/design/v2/screens/08-design-system.png` (image-generated artwork from the design package). Concept art, to be replaced by a final product asset.

## UI 2.0 icons and pictures (13 Oct 2026, second pass)

- `Assets/ui/figma/v2_icon_*.png` — the icon set of the project's own Figma file (`dx6MxAxPqZ9QBSRJqCCVev`, page V2 / 02 Components, `Icon/Glyph` plus the dock, gear and wave glyphs), exported as SVG and rasterised white on transparent. They were drawn for this project; the gear path follows the Lucide gear (ISC licence), as recorded in `docs/design/v2/FIGMA_PROGRESS.md`. These replace the first-pass `icon_explore`, `icon_room`, `icon_play` and `icon_compare`, which are removed.
- `Assets/ui/figma/icon_pause.png`, `icon_dot.png`, `v2_dock_selected.png` — drawn in code with Python Pillow: the pause glyph, the round knob and selection dot, and the fading outline of the dock's selected Explore item.
- `Assets/ui/figma/v2_context_*.png` (four rail pictures), `Assets/ui/photos/tile_*.png` (eight picker tiles), `Assets/ui/photos/card_andromeda.png`, `card_earth.png`, `card_orion.png`, `lesson_*.png` (three lesson illustrations) — cut out of the owner-approved UI 2.0 concept images in `docs/design/v2/screens/` (image-generated for this project; the same images the Figma screens use as fills). Illustrations, not observations.
- `Assets/ui/photos/{sun,mercury,venus,earth,mars,jupiter,saturn,uranus,neptune,pluto}.png` — renders of the app's own bodies, taken in play mode with a temporary camera and composited over a generated star field. Used where the design has no picture of a body.
- `Assets/ui/photos/{ariel,charon,dione,hydra,kerberos,miranda,nereid,nix,oberon,proteus,rhea,styx,tethys,titania,triton,umbriel}.png` — spheres rendered in Python from the moon maps in `Assets/Textures/moons/` (sources and licences listed above; the generated maps stay generated).
- `Assets/ui/photos/{crab,helix,homunculus,orion,pillars,ngc1501,trumpler14}.png` — centre crops of the nebula images already in `Assets/Textures/` (sources and licences as listed for those files).

## New place pictures (14 Oct 2026)

Generated by the owner with ChatGPT image generation on 14 Oct 2026 (eight images, about 1615 x 974), replacing the earlier place pictures in place (same file names and `.meta`, so every reference and import setting is kept). Center-cropped to each old file's aspect ratio and resized with Python Pillow; the rail pictures are cut into the old round disk and keep the old soft shadow. Illustrations, not observations.

| Image | Became |
|---|---|
| Cosmic web (purple and blue filaments) | `Assets/ui/thumbnails/cosmic_web.png`, `Assets/ui/figma/v2_context_cosmic_web.png` |
| Field of many galaxies | `Assets/ui/thumbnails/galaxies.png`, `Assets/ui/figma/v2_context_galaxies.png` |
| The Sun and the planets in a straight row | `Assets/ui/thumbnails/solar_system_planets.png` |
| The Sun with planets on orbit lines and an asteroid belt | `Assets/ui/thumbnails/solar_system.png`, `Assets/ui/figma/v2_context_solar_system.png` |
| Andromeda with two companions | `Assets/ui/thumbnails/andromeda.png`, `Assets/ui/photos/card_andromeda.png`, `Assets/ui/photos/tile_andromeda.png` |
| Whirlpool with its companion | `Assets/ui/photos/tile_whirlpool.png` |
| Pinwheel, face-on | `Assets/ui/photos/tile_pinwheel.png` |
| Triangulum, loose patchy spiral | `Assets/ui/photos/tile_triangulum.png` |

Milky Way card picture (14 Oct 2026): at the owner's request `Assets/ui/thumbnails/milky_way.png` (dock thumbnail and UI 2.0 card) is now the rail picture `Assets/ui/figma/v2_context_milky_way.png`, set at 236 px on black at 440x248. Same source as that rail picture (cut from the UI 2.0 concept images).

Milky Way and Galactic Center pictures (14 Oct 2026, replacing the rail-picture stand-in above): generated by the owner with ChatGPT image generation. A tilted barred spiral is `Assets/ui/thumbnails/milky_way.png` (centre crop to 440x248); a black hole with its disc and two orbiting stars, on transparency, is `Assets/ui/thumbnails/sagittarius_a.png` (fitted whole on black at 440x248). Both are the dock thumbnail and the UI 2.0 card picture for their place. Illustrations, not observations.

`Assets/ui/figma/v2_icon_action.png` (14 Oct 2026): a pointer with click rays, drawn for this project with Pillow in the v2 icon style (white 96 px line, tinted at run time). Marks a guide suggestion that does something rather than asks.

## Agent skills adapted from Meta's agentic-tools (6 Dec 2026, rework R0-P2-05, -06, -08)

Project skills under `.agents/skills/` (mirrored byte for byte in `.claude/skills/`) that rewrite skills from
[meta-quest/agentic-tools](https://github.com/meta-quest/agentic-tools) (Apache-2.0, Copyright 2025 Meta Platforms, Inc. per its licence file; the
repository has no NOTICE file). Rewritten in our own words for this project's stack (Unity 6000.6 Built-in RP, Unity
OpenXR with the Meta OpenXR feature 2.6.1, no Meta XR Core SDK); no text copied verbatim. Each `SKILL.md` carries
`license: Apache-2.0 (modified)` and an Attribution section. The sources were read on the `main` branch on 6 Dec 2026
for the research note `research_notes/Agent tools usage and project rework/meta_metavr_agentic_tools.md`. Pinned on 6 Dec 2026
(D-017) to commit `3a8553d10a5a1bd1bf9beaaa950243fbbed3b9ea` (the repository HEAD when pinned; the reading may predate it by
hours, so re-check the three source skills against that commit at the next review). The Apache-2.0 licence text from that commit
ships in each adapted skill as `LICENSE-APACHE-2.0.txt` (§4(a)); the licence file reads "Copyright 2025 Meta Platforms, Inc.".

| File | What | Source | Licence | Date | Edits |
|---|---|---|---|---|---|
| `.agents/skills/quest-device-run/` (`SKILL.md`, `references/*.md`) | Operating the Quest 3 for this app with metavr 1.11.0 and adb | `skills/hz-vr-debug`, `skills/hz-quest-verify-first` (main, read 2026-12-06) | Apache-2.0 (modified) | 2026-12-06 | Rewritten: package, APK path, Unity `Mic:` lines, mutating-command table, run-file template, fixture mapping, OpenXR-without-OVRPlugin notes; Unreal, FMOD and Spatial SDK branches dropped |
| `.agents/skills/quest-perf-budget/` (`SKILL.md`, `references/*.md`) | Performance protocol, budgets and Built-in RP fixes | `skills/hz-perfetto-debug`, `skills/hz-simpleperf-debug` (main, read 2026-12-06) | Apache-2.0 (modified) | 2026-12-06 | Rewritten: charging-boost and passthrough-cap protocol, FX-PERF-01, VRC.Quest.Performance.1, Meta Unity budgets, SRP-only markers removed, SpaceWarp marked unavailable, BiRP fix list |
| `.agents/skills/immersive-ux-review/` (`SKILL.md`, `references/*.md`) | XR UX review checklist, severity scale, output template | `skills/hz-immersive-designer` (main, read 2026-12-06), plus Meta's Hands, Hands best practices and MR design guideline pages | Apache-2.0 (modified) | 2026-12-06 | Rewritten: numbers resolved against `docs/rework/03_UIUX_SPEC.md` (design pages over skill heuristics), project rules (desktop parity, D-004, D-016, voice guide) added |

`.agents/skills/xr-ui-stack/` (R0-P2-07) is written from the project's own spec and code, not adapted from a third-party
skill; it is MIT like the rest of the project.
