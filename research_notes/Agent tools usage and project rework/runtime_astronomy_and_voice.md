# Runtime capabilities: Astronomy Engine (real positions + time scrubber) and an OpenAI Realtime voice guide (Unity 6000.6, Quest 3, IL2CPP ARM64) — as of 6 Dec 2026

Source markers: **[OPENED]** = page fetched and read; **[SNIPPET]** = search-result summary only, not opened; **[REPO]** = read in this repository. **[TRAINING]** = from model background knowledge, not verified this session (only ever used in Inferences/Gaps).

Access note for the report writer: `developers.openai.com`, `platform.openai.com` and `discussions.unity.com` all failed DNS resolution from this session (ENOTFOUND), although the brief said they were allowed. OpenAI facts below were therefore taken from the **official OpenAI Node SDK source on GitHub** (`openai/openai-node`, `src/resources/realtime/*.ts`), which is generated from OpenAI's API spec and carries the API reference doc comments verbatim. That is a primary source for field names, enums and limits, but not for prose guidance (latency tips, WebRTC-vs-WebSocket recommendations), which are marked as gaps where unconfirmed.

Current repo state, for orientation [REPO]: the guide lives in `Assets/Being/` (`Session.cs`, `Realtime.cs`, `Mic.cs`, `Voice.cs`, `BeingKeys.cs`, `BeingSettings.cs`, asmdef `Cosmic.Companion`). `Realtime.cs` opens `System.Net.WebSockets.ClientWebSocket` to `wss://api.openai.com/v1/realtime?model=<model>` with `Authorization: Bearer <key>`; `BeingSettings.model = "gpt-realtime"`; `Session.Configure()` hand-builds the GA `session.update` JSON (`type:"realtime"`, `audio/pcm` 24000 in and out, `server_vad` with `interrupt_response:false`, `noise_reduction` near/far field, transcription, 5 tools: `open_place`, `pull_body`, `send_home`, `play_sound`, `restore`); `Mic.cs` captures at the device's native rate and resamples to 24 kHz with a triangular FIR; `BeingKeys` reads a key from a serialized asset field (and env/.env only in editor/dev builds). Events are parsed with `JsonUtility`.

---

## A1. Vendoring Astronomy Engine into Unity (single file vs NuGet, IL2CPP/AOT, licence)

### Takeaway
Copy the single `astronomy.cs` source file into the project (behind its own asmdef) rather than using NuGet; it targets .NET Standard 2.0, so it is compatible with Unity 6's .NET Standard 2.1 / .NET Framework API levels, and it is plain numeric C# with no obvious AOT hazards. Ship its licence text with the app.

### Cited Findings
- The C# library is distributed two ways: NuGet package `CosineKitty.AstronomyEngine`, or "copy the source file `astronomy.cs` into your project." — [OPENED] [Astronomy Engine C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md)
- Target framework is .NET Standard 2.0 ("works with .NET Framework 4+ and .NET Core 5+"). — [OPENED] [C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md)
- Project goals: "small, fast, and accurate to within ±1 arcminute"; same engine exists in C, C#, JavaScript, Python, Kotlin/JVM; unit-tested "against NOVAS, JPL Horizons, and other reliable sources of ephemeris data." — [OPENED] [Astronomy Engine README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/README.md)
- Neither README excerpt I fetched stated the licence. — [OPENED] both READMEs above.

### Inferences
- Unity does not consume NuGet natively (it would need NuGetForUnity or manual DLL extraction); a single vendored `.cs` file is simpler, diffable, and compiled by IL2CPP from source. Suggested location: `Assets/ThirdParty/AstronomyEngine/astronomy.cs` + `CosineKitty.Astronomy.asmdef` + `LICENSE.txt`, and an entry in `Assets/_sources/CREDITS.md` (project rule).
- Because the library is pure math on `double` with structs/classes and no reflection or `System.Reflection.Emit`, IL2CPP AOT should compile it without `link.xml` entries; managed code stripping only removes unused members, which is harmless here. Verify with one device build ([TERM] ticket), not via `CompilePlayerScripts` (CLAUDE.md: that crashes the editor through the relay).
- [TRAINING] The repo is MIT-licensed (the brief also says so). Because no fetched page confirmed it, the vendoring commit should copy the actual `LICENSE` file from the repo at the pinned commit and record the commit SHA.

### Gaps
- Licence text not confirmed from a fetched page (see above).
- Exact file size of `astronomy.cs` and IL2CPP binary-size impact not measured.

---

## A2. Key APIs, supported bodies, accuracy, per-frame cost

### Takeaway
Use `Astronomy.HelioVector(Body, AstroTime)` for planet/Pluto positions, `GeoMoon` for the Moon, `JupiterMoons` for the four Galilean moons, `RotationAxis` for real spin/pole orientation, and `RotateVector(Rotation_EQJ_ECL(), v)` to get ecliptic coordinates. Accuracy (±1 arcminute) is far beyond what a scaled diorama needs; cost per frame is small but unbenchmarked, so compute only when sim time changes.

### Cited Findings (all [OPENED] [C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md) unless noted)
- `AstroVector HelioVector(Body body, AstroTime time)` — heliocentric position in EQJ, "not corrected for light travel time or aberration"; invalid body throws `InvalidBodyException`.
- `AstroVector GeoVector(Body body, AstroTime time, Aberration aberration)` — geocentric EQJ, corrected for light travel time, optional aberration.
- `Equatorial Equator(Body body, AstroTime time, Observer observer, EquatorEpoch equdate, Aberration aberration)` — topocentric RA/Dec/distance (AU); `Body.Earth` not allowed. `Equatorial` fields: `ra` (sidereal hours), `dec` (deg), `dist` (AU), `vec`.
- `Ecliptic EquatorialToEcliptic(AstroVector eqj)` — EQJ to true ecliptic of date (ECT); `Ecliptic` fields `vec`, `elat`, `elon` (deg).
- `RotationMatrix Rotation_ECL_EQJ()` (no time argument; J2000 mean ecliptic to J2000 mean equator) and `AstroVector RotateVector(RotationMatrix, AstroVector)`. (The inverse `Rotation_EQJ_ECL` exists in the library's rotation family but was not in the excerpt I read — see Gaps.)
- `JupiterMoonsInfo JupiterMoons(AstroTime time)` — fields `io`, `europa`, `ganymede`, `callisto`, each a `StateVector` (x,y,z AU; vx,vy,vz AU/day; `t`), jovicentric, EQJ.
- `AstroVector GeoMoon(AstroTime time)` — geocentric EQJ Moon position in AU. `LibrationInfo Libration(AstroTime)` gives `elon`, `elat`, `mlon`, `mlat`, `dist_km`, `diam_deg`.
- `AxisInfo RotationAxis(Body body, AstroTime time)` — north-pole `ra`, `dec`, `spin` (prime-meridian angle, deg) and `north` unit vector (J2000), per IAU WGCCRE 2015; covers Sun, Moon and planets through Pluto.
- `double PlanetOrbitalPeriod(Body body)` — mean period in days, Mercury–Pluto.
- `Body` enum: Sun, Moon, EMB, SSB, Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto, Star1–Star8 (user-defined via `DefineStar(body, ra, dec, distanceLightYears)`, usable with `HelioVector`). `Aberration { Corrected, None }`, `EquatorEpoch { J2000, OfDate }`.
- `AstroVector` fields `x,y,z` (AU), `t`; `Length()`. `StateVector` has `Position()`/`Velocity()`. `HelioState`/`BaryState` accept Pluto.
- `AstroTime`: `new AstroTime(double ut)` (days after J2000), `new AstroTime(DateTime d)`, `new AstroTime(year, month, day, hour, minute, second)` (UTC); fields `ut` (UT1/UTC days since noon 1 Jan 2000) and `tt` (Terrestrial Time days); `AddDays(days)` adjusts `ut` exactly and `tt` via the Espenak–Meeus ΔT model.
- Accuracy: "within 1 arcminute of results from NOVAS"; valid "for millennia before or after the present." — [OPENED] [README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/README.md). Some search functions have narrower validated ranges (e.g. `Seasons` validated 1800–2100, within 2 minutes). — [OPENED] C# README.
- Performance is described only as "fast"; no benchmark numbers published; the JS build is ~116 KB minified. — [OPENED] [README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/README.md)

### Inferences
- For a diorama, use `HelioVector` (geometric, no light-time) — what a "God's-eye" model should show. `GeoVector`/`Equator` are for "where in the sky from Earth" features (e.g. a sky-view overlay), not body placement.
- Per-frame budget: ~10 bodies + 4 Galilean moons + Moon ≈ 15 calls. [TRAINING] Planet positions use truncated VSOP87 series (a few hundred trig terms per body) and Pluto uses a cached numerical-integration segment table; that is microseconds-to-tens-of-microseconds per call on desktop. On Quest 3 (ARM64 IL2CPP) a whole update should still be well under 1 ms, but this must be measured ([TERM] Profiler capture). Safe pattern regardless: recompute only when `simTime` changed by more than a threshold, at most every N frames, and interpolate Unity transforms in between; never call it in per-body `Update()`s — one `EphemerisService` updates all bodies.
- Spin: drive each planet's axial rotation from `RotationAxis(...).spin` and orient its pole from `.north` so day/night and axial tilt are correct at any scrubbed date.

### Gaps
- No published per-call timing; must be profiled on device.
- `Rotation_EQJ_ECL` and `HelioState` signatures were not in the fetched excerpt (they were outside the read window); they are named in the brief and the library's rotation family, but confirm against the vendored source.

---

## A3. Coordinate frames, mapping AU to a Unity (left-handed, Y-up) scene, and the time scrubber

### Takeaway
Rotate EQJ vectors into the J2000 ecliptic (ECL) so the planets lie near a plane, then swap Y and Z when converting to Unity (ecliptic north → Unity +Y); keep all maths in `double` and apply the app's own (non-linear) distance scaling last. Drive a `double simDaysSinceJ2000` from a rate multiplier, not from `Time.time`.

### Cited Findings
- Frames used by the library: EQJ (J2000 mean equator, ignoring nutation), EQD (true equator of date), ECL (J2000 mean ecliptic), ECT (true ecliptic of date), HOR (horizontal), GAL (galactic, IAU 1958). — [OPENED] [C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md)
- `Equatorial.vec`: x → March equinox, y → June solstice, z → north; `Ecliptic.vec`: x → equinox, y 90° prograde, z perpendicular to the ecliptic, positive north. — [OPENED] same.
- Positions are returned in AU (`AstroVector.x,y,z`), velocities in AU/day. — [OPENED] same.
- `AstroTime(double ut)` takes days since J2000 and `AddDays` is exact in UT. — [OPENED] same.

### Inferences
- **Frame choice:** HelioVector returns EQJ; Earth's orbit is tilted 23.44° in EQJ. Apply `RotateVector(Rotation_EQJ_ECL(), v)` once per body (the matrix is constant — cache it) so the solar system lies flat in the scene.
- **Handedness:** Astronomy frames are right-handed. Mapping `unity = (ecl.x, ecl.z, ecl.y)` swaps two axes, which is a reflection: it turns the right-handed set into Unity's left-handed set and keeps the picture identical (seen from Unity's top view with +X right and +Z up-screen, prograde motion still runs counter-clockwise, matching the view from ecliptic north). Do NOT negate an axis instead (that mirrors the solar system).
- **Scaling:** real distances span 0.39 AU (Mercury) to ~40 AU (Pluto), so a linear map makes inner planets collapse. Options: (a) "true direction, stylised distance": use the computed heliocentric direction (or ecliptic longitude/latitude) and place the body on the app's existing artistic orbit radius — keeps the current scene layout and makes alignments/oppositions real; (b) a monotonic compressive map such as `r_scene = k * r_AU^p` (p≈0.4–0.5) or `log(1 + r/r0)`, applied to the length only; (c) linear with a scale toggle as a "true scale" teaching moment. Body radii are scaled independently. Moons: scale moon distances relative to their parent's visual radius (Galilean orbits are 0.0028–0.0126 AU — invisible at planet scale without exaggeration).
- **Precision:** compute and scale in `double`, convert to `float`/`Vector3` only for the final local position under a parent transform that sits near the origin (Quest float precision is fine at metre scale; it is not fine at raw kilometres).
- **Time scrubber model:** keep `double simUt` (days since J2000). Each frame `if (!paused) simUt += Time.unscaledDeltaTime / 86400.0 * rate;` where `rate` is real-time-multiplier (1×, 1 h/s = 3600, 1 day/s = 86400, 1 month/s, 1 yr/s); a scrubber sets `simUt` directly from a slider/dial mapped onto a date range; "Now" sets `simUt = new AstroTime(DateTime.UtcNow).ut`. Construct `new AstroTime(simUt)` once per update and pass it to every call. Show the date via the inverse (AstroTime has a ToString/`ToUtcDateTime` [TRAINING]) clamped to DateTime's 0001–9999 range. Use unscaled time so pausing `Time.timeScale` for menus does not freeze or jump the clock unexpectedly. At very high rates (e.g. 1 yr/s), the Moon (27-day period) aliases at 72 fps; cap moon-visible rates or hide fast moons' trails.
- Mouse/keyboard equivalent (project rule): scrubber as a world-space slider usable by ray, plus keys (e.g. `,`/`.` step, `[`/`]` rate, `N` now, space pause).

### Gaps
- `AstroTime` → `DateTime` conversion method name not confirmed from the fetched excerpt.

---

## A4. Missing moons and fill-in options

### Takeaway
Astronomy Engine models only Earth's Moon and Jupiter's four Galilean moons; everything else (Phobos, Deimos, Saturn's moons incl. Titan, Uranus's and Neptune's moons incl. Triton, Pluto's Charon) needs another source — most practically pre-baked JPL Horizons vectors or mean orbital elements.

### Cited Findings
- The only moon APIs listed are `GeoMoon`/`Libration` (Earth's Moon) and `JupiterMoons` (Io, Europa, Ganymede, Callisto); the `Body` enum has no other satellites. — [OPENED] [C# README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/source/csharp/README.md)
- The library is validated against JPL Horizons (so Horizons-sourced tables are consistent with it). — [OPENED] [README](https://raw.githubusercontent.com/cosinekitty/astronomy/master/README.md)

### Inferences
- Option 1 — **pre-baked Horizons tables** (best fidelity): an editor script fetches state vectors from the Horizons API ([TRAINING] `https://ssd.jpl.nasa.gov/api/horizons.api`, `EPHEM_TYPE=VECTORS`, `CENTER='500@<parent>'`, `REF_PLANE=ECLIPTIC`, `REF_SYSTEM=ICRF`, step e.g. 6 h for Phobos, 1 day for Titan) over the scrubber range (e.g. 1950–2100) and stores them as a compact binary/ScriptableObject; runtime does Hermite interpolation with the stored velocities. Size estimate: 150 yr × 365 d × 6 doubles ≈ 2.6 MB per moon at daily steps, less as floats; Phobos needs finer steps — so bake only the moons the app shows and limit the range. No runtime network.
- Option 2 — **mean Keplerian elements** (a, e, i, Ω, ω, M0, n, with apsidal/nodal precession rates) per moon, propagated analytically: tiny, unlimited range, accuracy degrades to degrees over decades, which is visually acceptable for a diorama.
- Option 3 — hybrid: Keplerian for small/fast moons, Horizons table for Titan/Triton/Charon.
- Pluto–Charon: Charon's orbit is tidally locked to Pluto's spin, so `RotationAxis(Body.Pluto)` spin phase can drive Charon's orbital phase.
- Mark any moon not driven by Astronomy Engine with its source in the info card/credits; log Horizons data in `Assets/_sources/CREDITS.md` (JPL data is public, credit "NASA/JPL-Caltech Solar System Dynamics").

### Gaps
- Horizons API parameters are from background knowledge (site not fetched this session); verify against ssd-api.jpl.nasa.gov docs before writing the baker.
- Which moons the app actually displays was not audited here.

---

## B1. OpenAI Realtime: current models, API status, and transport for a native Unity client

### Takeaway
The Realtime API is GA (session `type:"realtime"`, `audio/pcm` format objects, `response.output_audio.delta`), and the current models are `gpt-realtime-2.1`, `gpt-realtime-2.1-mini`, `gpt-realtime-2` and `gpt-realtime-1.5`. **The project's configured model `gpt-realtime` is deprecated with an announced shutdown of 2027-01-20 — about six weeks from today — so the model id must change now.** For a native Unity client, WebSocket remains the pragmatic transport.

### Cited Findings
- `RealtimeSessionCreateRequest.model` enum includes `gpt-realtime`, `gpt-realtime-1.5`, `gpt-realtime-2`, `gpt-realtime-2.1`, `gpt-realtime-2.1-mini`, `gpt-realtime-2025-08-28`, `gpt-realtime-mini(-2025-10-06/-2025-12-15)`, the `gpt-4o(-mini)-realtime-preview*` family and `gpt-audio-*`; marked deprecated: "gpt-realtime", "gpt-realtime-2025-08-28", "gpt-realtime-mini", "gpt-realtime-mini-2025-12-15", "gpt-audio-mini", "gpt-audio-mini-2025-12-15" (announced shutdown 2027-01-20). — [OPENED] [openai-node realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)
- `reasoning` config is "for reasoning-capable Realtime models such as `gpt-realtime-2`"; `parallel_tool_calls` is "Only supported by reasoning Realtime models such as `gpt-realtime-2`." — [OPENED] same.
- Third-party summaries say gpt-realtime-2.1 is the current flagship and the original gpt-realtime retires 20 Jan 2027. — [SNIPPET] [ecorpit.com](https://ecorpit.com/gpt-realtime-2-1-voice-agents-reasoning-cost-build-guide-2026/), [aireiter.com](https://aireiter.com/blog/openai-realtime-api-pricing)
- The GA audio format is an object `{type:"audio/pcm", rate:24000}` (or `audio/pcmu`, `audio/pcma`); the older beta flat field `input_audio_format` took `pcm16`/`g711_ulaw`/`g711_alaw`. — [OPENED] [realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)
- `output_audio_buffer.clear` is "**WebRTC/SIP Only**" — i.e. on WebSocket the client owns the playback buffer. — [OPENED] same.
- OpenAI documents three integration paths (WebRTC, WebSocket, SIP); a WebRTC guide exists at developers.openai.com/api/docs/guides/realtime-webrtc. — [SNIPPET] [search result listing](https://developers.openai.com/api/docs/guides/realtime-webrtc.md); [SNIPPET] [forasoft overview](https://www.forasoft.com/blog/article/openai-realtime-api-webrtc-sip-websockets-integration)
- Repo: the existing `session.update` already uses the GA shape (`type:"realtime"`, `audio.input.format.type:"audio/pcm"`), so no beta-to-GA migration is needed beyond the model id. — [REPO] `Assets/Being/Session.cs`, `BeingSettings.cs`

### Inferences
- **Model recommendation:** default `gpt-realtime-2.1-mini` for cost (tour-guide answers are short and tool-driven) with `gpt-realtime-2.1` selectable in `BeingSettings`; pin the model **in the backend-minted session**, not in the client (the client cannot change it later anyway — see B2). Change `BeingSettings.model` default away from `gpt-realtime` immediately ([CC] ticket, deadline 20 Jan 2027).
- **Transport:** WebRTC gives built-in jitter buffering, Opus, and server-side playback control (`output_audio_buffer.clear`), but in Unity it needs `com.unity.webrtc` ([TRAINING] supports Android ARM64; Quest support unofficial) plus SDP exchange over HTTPS — a large native dependency for a single feature. WebSocket with PCM16 at 24 kHz (≈48 KB/s up, base64 adds 33%) works fine on Quest Wi-Fi and is what the project already has. Keep WebSocket; add the missing barge-in/truncation logic (B4) yourself.

### Gaps
- OpenAI's prose guidance on which transport to use for native mobile, and the exact WebSocket URL/headers in the current GA docs, could not be read (developers.openai.com unreachable). The repo's URL `wss://api.openai.com/v1/realtime?model=` has been working in the editor per project notes.
- Whether `gpt-realtime-1.5` / `gpt-realtime-2` also have announced shutdown dates was not stated in the SDK.

---

## B2. `session.update` fields and audio formats

### Takeaway
The GA session object nests audio config under `session.audio.input` / `session.audio.output`; `turn_detection` supports `server_vad` (threshold, padding, silence, idle timeout, create/interrupt flags) and `semantic_vad` (eagerness). `model` can never be changed by `session.update`, and `voice` only before the first audio output.

### Cited Findings (all [OPENED] [openai-node realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts))
- `session.update`: "The client may send this event at any time to update any field except for `voice` and `model`." "`voice` can be updated only if there have been no other audio outputs yet."
- `instructions`: "The default system instructions (i.e. system message) prepended to model calls." `tools`, `tool_choice` (`auto`, `none`, `required`, or a specific function), `max_response_output_tokens` (per response, "inclusive of tool calls"), `speed` (1.0 default), `tracing` (null disables), `truncation` with `retention_ratio` ("Fraction of post-instruction conversation tokens to retain (0.0–1.0) when the conversation exceeds" the window), `reasoning` (reasoning models).
- `audio.input.format`: `audio/pcm` (rate 24000), `audio/pcmu`, `audio/pcma`. `audio.input.noise_reduction.type`: `near_field` | `far_field`.
- `audio.input.transcription.model` values: whisper-1, gpt-transcribe, gpt-live-transcribe, gpt-4o-mini-transcribe, gpt-4o-mini-transcribe-2025-12-15, gpt-4o-transcribe, gpt-4o-transcribe-diarize, gpt-realtime-whisper.
- `server_vad`: `threshold` (0.0–1.0, default 0.5), `prefix_padding_ms` (default 300), `silence_duration_ms` (default 500), `idle_timeout_ms` (server_vad only; triggers a response after silence), `create_response` (auto-respond on VAD stop), `interrupt_response` (whether a VAD start "cancels an ongoing response").
- `semantic_vad`: `eagerness` = `low` | `medium` | `high` | `auto` (`auto` = `medium`).
- Voices: alloy, ash, ballad, coral, echo, sage, shimmer, verse, marin, cedar, or a custom voice object `{ "id": "voice_1234" }`.

### Inferences
- Recommended session (minted server-side, B5), illustrative:
```json
{ "type": "realtime", "model": "gpt-realtime-2.1-mini",
  "output_modalities": ["audio"],
  "instructions": "<persona + guardrails; see B9>",
  "audio": {
    "input":  { "format": {"type":"audio/pcm","rate":24000},
                "noise_reduction": {"type":"near_field"},
                "transcription": {"model":"gpt-4o-mini-transcribe","language":"en"},
                "turn_detection": {"type":"semantic_vad","eagerness":"medium",
                                   "create_response":true,"interrupt_response":true} },
    "output": { "format": {"type":"audio/pcm","rate":24000}, "voice": "marin" } },
  "tools": [ ... ], "tool_choice": "auto",
  "max_response_output_tokens": 400,
  "truncation": {"type":"retention_ratio","retention_ratio":0.8} }
```
  The client then sends only per-turn context (B9) — not instructions/tools — so a modified APK cannot repurpose the session. (`truncation` object shape beyond `retention_ratio` is inferred; confirm.)
- Quest 3's headset mic is a near-field array → `near_field` is correct on device; desktop room mic → `far_field` (the repo already switches on this).
- `semantic_vad` waits for the user to finish a thought, which suits questions like "what's that red… the one with the storm?"; `server_vad` is more predictable in noisy rooms. Make it a setting; default semantic.

### Gaps
- Whether `semantic_vad` supports `create_response`/`interrupt_response` was not confirmed in the read window (it is true for `server_vad`).

---

## B3. Function-calling flow

### Takeaway
Wait for `response.function_call_arguments.done` (or the `response.done` that lists the function_call items), run the tool on Unity's main thread, send a `conversation.item.create` with a `function_call_output` item for each `call_id`, then send one `response.create` so the model speaks the result.

### Cited Findings (all [OPENED] [realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts))
- `response.function_call_arguments.done` carries `call_id`, `name`, `arguments` ("The final arguments as a JSON string") and `item_id`.
- `function_call_output` item: `type:"function_call_output"`, `call_id` (required), `output` (required string, may be empty); optional `id`, `status`.
- `response.create`: "instructs the server to create a Response, which means triggering model inference."
- `parallel_tool_calls` only on reasoning models (gpt-realtime-2 family).

### Inferences
- Skeleton (C#, main thread after `Pump()`):
```csharp
case "response.function_call_arguments.done":
    pendingCalls.Add((e.call_id, e.name, e.arguments));   // don't answer yet
    break;
case "response.done":                                     // all calls of this response are known
    if (pendingCalls.Count == 0) break;
    foreach (var c in pendingCalls) {
        string result = tools.Invoke(c.name, c.arguments); // validates + clamps; returns JSON string
        Send(new { type = "conversation.item.create",
                   item = new { type = "function_call_output", call_id = c.id, output = result } });
    }
    pendingCalls.Clear();
    Send(new { type = "response.create" });
    break;
```
- Return structured, short results (`{"ok":true,"now_showing":"Saturn","note":"rings visible"}` or `{"ok":false,"error":"unknown_body","valid":["mars","jupiter"]}`) so the model can recover by itself; never throw across the socket.
- Long actions (a 3 s fly-to): reply immediately with `{"ok":true,"status":"travelling","eta_s":3}` rather than holding the turn; optionally push a later context message ("arrived at Saturn").
- Guard against a user barge-in arriving between the call and its output: if a new response started, still send the output (the call must be closed) but skip the `response.create` if the user is talking.
- The repo already defers `response.create` while a tool is pending (`toolPending`) — keep that, but key outputs by `call_id` and support >1 call per response.

### Gaps
- Whether OpenAI recommends waiting for `response.done` versus answering on each `...arguments.done` (both work in practice) was not confirmed from prose docs.

---

## B4. Barge-in / interruption over WebSocket

### Takeaway
Full-duplex barge-in on WebSocket needs three pieces: `interrupt_response:true` (server cancels generation on `input_audio_buffer.speech_started`), the client immediately flushing its own playback queue, and `conversation.item.truncate` with the milliseconds actually played so the model's memory matches what the listener heard. Echo cancellation is the real risk on a speaker-equipped headset.

### Cited Findings (all [OPENED] [realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts))
- `input_audio_buffer.speech_started`: "Sent by the server when in `server_vad` mode to indicate that speech has been detected in the audio buffer."
- `interrupt_response`: whether a VAD start event cancels an ongoing response.
- `response.cancel` with optional `response_id` ("if not provided, will cancel an in-progress response in the default conversation").
- `conversation.item.truncate`: "Send this event to truncate a previous assistant message's audio." Fields `item_id` (assistant message only), `content_index` ("Set this to `0`"), `audio_end_ms` ("Inclusive duration up to which audio is truncated").
- `output_audio_buffer.clear` is WebRTC/SIP only. Audio arrives as `response.output_audio.delta`.
- Repo: `interrupt_response:false` today; `Session.cs` sends `response.cancel` and drops late audio tagged with the cancelled response id; there is no `conversation.item.truncate`. — [REPO] `Assets/Being/Session.cs`
- DFin's package uses "server-driven interruption handling" plus `CancelActiveResponses()` to stop playback. — [OPENED] [DFin README](https://raw.githubusercontent.com/DFin/Unity-Voice-Agent/main/README.md)

### Inferences
- Flow:
  1. Track, per assistant audio item, `item_id` and samples handed to the `AudioSource` and samples actually played (`playedSamples` from the streaming player's read position, not bytes received).
  2. On `input_audio_buffer.speech_started` while playing: stop/clear `Voice` immediately (target < 100 ms), compute `audio_end_ms = playedSamples * 1000 / 24000`, send `{"type":"conversation.item.truncate","item_id":…,"content_index":0,"audio_end_ms":…}`. With `interrupt_response:true` the server already cancels; send `response.cancel` only if `interrupt_response` is off or a response is still active (ignore `response_cancel_not_active` errors — the repo already filters cancel-related codes).
  3. Drop any further `response.output_audio.delta` for the cancelled response id (repo already does).
- **Echo / self-interruption:** with the mic open while the guide speaks, the guide's own voice can trigger VAD. Mitigations, in order: (a) use the Android voice-communication capture path with AEC if Unity's `Microphone` on Quest provides it (unknown — test); (b) `near_field` noise reduction + `semantic_vad` or a higher `threshold` (0.6–0.7) while the assistant is speaking; (c) client-side "duck gate": while playing, only forward mic frames whose RMS exceeds the expected echo level by a margin (adaptive using the known playback signal); (d) fall back to the current half-duplex mode as a setting, with a press-to-interrupt gesture (pinch/click on the guide) that runs the same truncate path — this also satisfies the desktop-equivalent rule.
- Keep the user's hand gesture/mouse click as an explicit interrupt in every mode.

### Gaps
- Whether Quest 3's Unity `Microphone` capture applies hardware/OS acoustic echo cancellation could not be established; needs an on-device test ([TERM]).
- `speech_started` behaviour under `semantic_vad` (doc wording says server_vad) not confirmed.

---

## B5. Ephemeral client secrets and a minimal token-minting backend (no key in the APK)

### Takeaway
A backend calls `POST https://api.openai.com/v1/realtime/client_secrets` with the real key and a locked session config, and returns the short-lived `ek_…` value (TTL 10–7200 s, default 600 s) to the headset; the headset uses it as its bearer for the Realtime connection. Protect the minting endpoint with Meta's Platform Integrity Attestation (and entitlement), per-user/device rate limits and an OpenAI project spend cap so it is not an open proxy.

### Cited Findings
- Endpoint `POST /realtime/client_secrets` (bearer auth). Body: `expires_after { anchor: "created_at" (only value), seconds: 10–7200, default 600 }`, optional `session` (a `RealtimeSessionCreateRequest` or transcription session). Response: `value` ("looks like `ek_1234`"), `expires_at` (epoch seconds), `session`. — [OPENED] [openai-node client-secrets.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/client-secrets.ts)
- Expiry applies to *creating* sessions; a session already started continues past it; a secret can create multiple sessions until it expires. Older docs/SDK comments said one-minute default; one forum user reported tokens unusable after ~5 min. — [SNIPPET] [OpenAI API reference: client secrets create](https://developers.openai.com/api/reference/resources/realtime/subresources/client_secrets/methods/create/), [community thread](https://community.openai.com/t/question-about-ephemeral-key-ttl-in-realtime-api/1114627)
- Meta Platform Integrity **Attestation API**: client calls `GetIntegrityToken(string challenge_nonce)` (Meta XR Platform SDK, `Platform.cs`) with a server-generated nonce; server verifies via `GET https://graph.oculus.com/platform_integrity/verify?token=<attestation_token>&access_token=<access_token>`; claims grouped as `request_details`, `app_state`, `device_state`; check timestamp, package name, signing-certificate hash and device integrity ("Basic"/"Advanced"); requires Platform SDK and Horizon OS v55+ (Unreal page says v56); tokens valid 24 h by default; never reuse nonces. One forum thread reports persistent "Invalid signature". — [SNIPPET] [Meta Attestation API docs (Unity)](https://developers.meta.com/horizon/documentation/unity/ps-attestation-api/), [Meta blog](https://developers.meta.com/vr/blog/platform-integrity-attestation-api-meta-quest-developer/), [forum](https://communityforums.atmeta.com/discussions/Questions_Discussions/meta-quest-attestation-jwt-token-always-invalid-signature/1345662)
- Repo: `BeingKeys` reads the key from a serialized asset field in all builds; the build scripts warn about a populated field and require `-allow-dev-key` for a bench build — i.e. the current release path has no way to authenticate without shipping a key. — [REPO] `Assets/Being/BeingKeys.cs`, `Assets/build_scripts/Editor/Quest3Build.cs:45`, `Unity6WindowsBuild.cs:40`

### Inferences
- **Minting function** (any of Cloudflare Workers, Vercel Functions, Supabase Edge Functions, AWS Lambda — ~40 lines). Pseudocode (TypeScript):
```ts
export default async function mint(req: Request, env: Env) {
  const { attestation, nonceId, userId } = await req.json();
  if (!(await consumeNonce(env, nonceId))) return deny(401);           // single-use, 2-min TTL
  const claims = await verifyMetaAttestation(attestation, env.META_APP_ACCESS_TOKEN);
  if (claims.app_state.package_name !== "com.jdmaxilius.cosmicsimulationxr"
      || claims.app_state.cert_hash !== env.EXPECTED_CERT_HASH
      || stale(claims.request_details.timestamp)) return deny(403);
  if (!(await rateLimit(env, userId, { perHour: 6, minutesPerDay: 30 }))) return deny(429);
  const r = await fetch("https://api.openai.com/v1/realtime/client_secrets", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ expires_after: { anchor: "created_at", seconds: 60 },
                           session: LOCKED_SESSION /* model, instructions, tools, voice, VAD */ }) });
  const { value, expires_at } = await r.json();
  return Response.json({ value, expires_at });                        // never echo the real key
}
```
  plus a `GET /nonce` route. Keep TTL short (60–120 s): the client mints right before connecting, and an open session outlives the secret.
- **Client:** `UnityWebRequest` POST to the mint URL (TLS via Unity's stack), then `ClientWebSocket` with `Authorization: Bearer ek_…` to the same `wss://api.openai.com/v1/realtime` URL. Remove the model query override from the client if the session is minted with it (or send the same value).
- **Anti-abuse layers** (no single one is sufficient): (1) Meta attestation (proves genuine signed APK on a real Quest); (2) Meta entitlement / user check ([TRAINING] `Entitlements.IsUserEntitledToApplication()` + user proof `Users.GetUserProof()` verified server-side) for store builds; (3) per-user and per-IP rate limits and a daily minutes budget enforced server-side (count minted secrets; optionally also cap session length client-side and via `max_response_output_tokens`); (4) a dedicated OpenAI **project** and key for this app with a monthly spend limit and alerts; (5) locked session config in the mint call so a stolen `ek_` can only run the tour guide, briefly. For editor/desktop dev builds, an allow-listed dev token on the backend replaces the key file.
- Desktop (non-Quest) builds cannot use Meta attestation; gate them with a dev token or disable the guide in public desktop builds.

### Gaps
- Whether a client secret can lock `instructions`/`tools` such that a later client `session.update` cannot override them is **not** established — the SDK says `session.update` may change "any field except voice and model". Assume a compromised client can change instructions/tools within the session; rely on rate limits and short TTL, and treat tool calls as untrusted input on the client too.
- Exact GA docs wording on using `ek_` with WebSocket (vs only WebRTC) could not be read; the repo's bearer-header approach is expected to work but needs a [TERM] test.
- Meta attestation availability for App Lab/sideloaded builds and the exact claim field names need confirming on the opened docs page.

---

## B6. Cost per minute and latency

### Takeaway
OpenAI bills Realtime by audio tokens; third-party figures put gpt-realtime-2.1 at $32 / $64 per 1M input/output audio tokens (≈ $0.02/min listening, ≈ $0.08/min speaking) and gpt-realtime-2.1-mini at $10 / $20 (roughly a third of that). Session length dominates cost because the whole context is re-billed (mostly as cached input) each turn.

### Cited Findings
- gpt-realtime-2.1 audio: $32 / 1M input, $0.40 cached input, $64 / 1M output; gpt-realtime-2.1-mini audio: $10 / $0.30 cached / $20. — [SNIPPET] [aireiter.com](https://aireiter.com/blog/openai-realtime-api-pricing), [forasoft (Nov 2026)](https://www.forasoft.com/blog/article/openai-realtime-api-pricing)
- Per-minute: one breakdown gives $0.0192/min to listen and $0.0768/min to speak for gpt-realtime-2.1; others give $0.04–0.10/min with caching and VAD, or $0.18–0.46/min uncached. — [SNIPPET] [synthorai.io](https://synthorai.io/blog/gpt-realtime-api-pricing/), [cekura.ai](https://www.cekura.ai/blogs/openai-realtime-api-pricing), [dograh.com](https://www.dograh.com/hub/blogs/openai-realtime-api-pricing)

### Inferences
- The $0.0192 / $0.0768 figures are consistent with ~600 input audio tokens/min and ~1,200 output audio tokens/min at the listed rates; on mini that is ≈ $0.006 / $0.024 per minute before context re-billing.
- Cost controls: short sessions (disconnect after N s idle; `idle_timeout_ms` is for prompting, not hanging up), `truncation.retention_ratio`, cap `max_response_output_tokens`, keep `instructions` stable so it caches, send compact text context rather than long knowledge dumps, and prefer mini.
- Latency tips (engineering, not from OpenAI prose): mint the secret and open the socket *before* the user speaks (e.g. when the guide appears) — TLS + WebSocket handshake to api.openai.com is several hundred ms; start playback after ~100–150 ms of buffered audio, not after the full response; send mic frames of 20–40 ms; keep `silence_duration_ms` ~400–500 ms (or semantic VAD); measure first-audio latency (the repo already records `StartLatencyMs` in `Voice.cs`).

### Gaps
- OpenAI's official pricing page could not be opened; all prices are third-party and must be checked before budgeting.
- Official audio-tokens-per-second figures not confirmed.

---

## B7. Known Unity/Android issues: ClientWebSocket under IL2CPP, TLS, Quest microphone

### Takeaway
`ClientWebSocket` works under IL2CPP but rides Unity's Mono TLS stack, which (per a Unity engineer, Unity 6000.6.2f1) hardcodes TLS 1.2 for it; that is fine for api.openai.com today but would break against a TLS 1.3-only host. Stripping can remove TLS provider types, and the Quest mic records at a native rate that must be resampled to 24 kHz.

### Cited Findings
- Unity 6000.6.2f1: `ClientWebSocket` and `UnityWebRequest` fail against a TLS 1.3-only endpoint while a .NET 8 client connects; a Unity engineer suspects Mono hardcodes TLS 1.2, "not any easy workaround", fix "needs a Mono update". — [SNIPPET] [Unity Discussions: Unity TLS 1.3 Websocket handshake](https://discussions.unity.com/t/unity-tls-1-3-websocket-handshake/1739288) (page itself unreachable from this session)
- Older Android IL2CPP failure: missing TLS provider due to stripping, fixed by preserving `Mono.Net.Security.LegacyTlsProvider` in `link.xml`; a separate report shows a WebSocket TLS handshake hang with Medium/High stripping on Mono. — [SNIPPET] [Unity Discussions: [Solved] ClientWebSocket WSS issues](https://discussions.unity.com/t/solved-clientwebsocket-wss-issues/699587), [Unity Issue Tracker](https://issuetracker.unity.com/issues/24502/player-build-hangs-in-createsessionasync-and-repeats-fatal-websocketconnect-an-error-has-occurred-during-a-tls-handshake-when-managed-stripping-level-is-medium-or-high-on-mono)
- DFin's package uses `NativeWebSocket` (endel fork) and says it works on desktop, Android, iOS and Quest; no device testing described. — [OPENED] [DFin README](https://raw.githubusercontent.com/DFin/Unity-Voice-Agent/main/README.md)
- Repo: `Mic.cs` captures at the device's real rate ("Asking a 48 kHz-only mic for 24 kHz made Unity decimate it with no…") and resamples to 24 kHz with a low-pass FIR; `Quest3ProjectSetup.cs:296` notes Unity's automatic INTERNET-permission detection does not reliably see `ClientWebSocket`. — [REPO] `Assets/Being/Mic.cs:210`, `Assets/build_scripts/Editor/Quest3ProjectSetup.cs:296`

### Inferences
- [TRAINING] NativeWebSocket uses `System.Net.WebSockets.ClientWebSocket` on non-WebGL platforms, so switching to it does not change the TLS stack — no reason to switch.
- Checklist: force `android.permission.INTERNET` and `RECORD_AUDIO` in the manifest (the setup script already handles INTERNET per its comment); request mic permission at runtime (`UnityEngine.Android.Permission.RequestUserPermission(Permission.Microphone)`); add a `link.xml` preserving `System.Net.WebSockets` and Mono TLS types if a stripped release build fails the handshake; marshal all socket callbacks to the main thread (repo already uses an inbox + `Pump()`); handle `OnApplicationPause`/headset-off (Quest suspends the app — close the socket and mic, re-mint on resume, since the server session may time out); reconnect with backoff on `WebSocketException`; set `KeepAliveInterval` (repo: 20 s).
- JSON: the repo hand-concatenates JSON and parses with `JsonUtility` (cannot express nested/optional fields well). Moving to Newtonsoft (`com.unity.nuget.newtonsoft-json`, used by both reference repos) with `JObject` (avoids AOT generic-instantiation issues) would make tool schemas and outputs safer.

### Gaps
- No source confirmed the TLS version api.openai.com negotiates or whether it will go TLS 1.3-only.
- Unity Discussions threads could not be opened (DNS); details are search summaries.

---

## B8. Reference repos: DFin/Unity-Voice-Agent and unitycoder/openai-realtime-api-for-unity

### Takeaway
DFin's MIT package (Unity 6000.2.9f1) is the better reference: borrow its `[RealtimeTool]` reflection-to-schema pattern, `[RealtimeEvent]` game-event push, and component split — but not its key handling (plain text asset, "not meant for shipping"). unitycoder's prototype (Unity 2022.3, no stated licence, push-to-talk, client VAD) is a historical reference only.

### Cited Findings
- DFin: package `com.dfin.voiceagent`; components `OpenAiRealtimeController`, `ElevenLabsRealtimeController`, `MicrophoneCapture`, `StreamingAudioPlayer`; tools discovered at runtime, advertised in `session.update`, invoked on `function_call`; game events sent as structured user messages; settings in `VoiceAgentSettings`; tested Unity 6000.2.9f1; MIT; NativeWebSocket (endel `#upm`) + Newtonsoft; `[RealtimeTool("Moves the cube to an absolute X coordinate between -1 and 1.")]` on a MonoBehaviour method with `[RealtimeToolParam]` params (required by default; strings, bools, numerics, enums); `[RealtimeEvent]` broadcasts game happenings; server-driven interruption + `CancelActiveResponses()`; API keys "stored in plain text in a serialized asset", development-only; "isn't meant for shipping and won't be maintained beyond classroom needs." — [OPENED] [DFin README](https://raw.githubusercontent.com/DFin/Unity-Voice-Agent/main/README.md)
- unitycoder: prefabs `RealtimeAPI` + `AudioController`, `RealtimeAPIWrapper` Action events; push-to-talk `StartRecording/StopRecording`; PCM16 base64 over WebSocket; client-side VAD and interruption implemented; server VAD and text input "to-do"; tested Unity 2022.3.45f1 on macOS; key pasted on the prefab; no licence or update date stated; "work in progress" prototype. — [OPENED] [unitycoder README](https://raw.githubusercontent.com/unitycoder/openai-realtime-api-for-unity/main/README.md)

### Inferences
- **Borrow (re-implement, IL2CPP-aware):** an attribute-driven tool registry — but the project rules ban `System.Reflection` only in the *relay runner*, not at runtime; still, reflection over methods under IL2CPP needs `[Preserve]` on tool methods and is harder to audit. A simpler, AOT-safe equivalent: an explicit `ToolRegistry` of `ToolDef { name, description, JObject schema, Func<JObject,string> handler }` registered in code. Either way, generate the `tools` JSON from one source of truth and use the same list in the backend's locked session.
- Borrow the "game events as structured user messages" idea for grounding (B9).
- Do not take NativeWebSocket (no TLS benefit; extra dependency) or either repo's key handling.
- unitycoder's lack of a licence means do not copy code from it.

### Gaps
- DFin's resampling/sample-rate handling and exact JSON event code were not in the README; source files not read.

---

## B9. Grounding the guide in app state; tool design; guardrails

### Takeaway
Send a compact, machine-generated "situation" message (place, visible bodies, selected body, sim date/rate, label state) as a user/system-role context item whenever it changes, keep instructions and tools fixed per session, and design a small set of verbs with enum-constrained ids that validate on the client.

### Cited Findings
- `conversation.item.create` / items and `instructions` semantics as above — [OPENED] [realtime.ts](https://raw.githubusercontent.com/openai/openai-node/master/src/resources/realtime/realtime.ts)
- DFin sends game events "back to the model as structured user messages" via `[RealtimeEvent]`. — [OPENED] [DFin README](https://raw.githubusercontent.com/DFin/Unity-Voice-Agent/main/README.md)
- Repo already has a "situation line" concept referenced in tool descriptions ("Use the id from the knowledge or the situation line"; "Ids the situation line lists as pullable here") and 5 tools. — [REPO] `Assets/Being/Session.cs`

### Inferences
- **Context message** (send with `conversation.item.create`, role `system` or `user` prefixed `[app state]`, without `response.create`), e.g. `{"place":"solar_system","sim_date":"2031-03-14","rate":"1 day/s","selected":"saturn","visible":["sun","mercury",…],"pullable":["saturn","titan"],"labels":true}`; debounce to at most one per 2 s and only on change; keep it under ~150 tokens so caching and cost stay sane.
- **Tool set** (map onto existing tools; add the new verbs from the brief):
  - `go_to_place(place_id: enum)` ← existing `open_place`.
  - `focus_body(body_id: enum)` ← existing `pull_body`; `return_body(body_id)` ← `send_home`; `reset_view()` ← `restore`.
  - `set_time(mode: enum["now","date","offset"], iso_date?: string, offset_days?: number, rate?: enum["paused","realtime","1h/s","1d/s","1mo/s","1y/s"])` — clamps to the baked ephemeris range (A4).
  - `toggle_labels(on: boolean)`, `play_sound()`.
  - `get_body_facts(body_id)` — returns facts from the app's own vetted data (the info-card text plus live values: distance from Sun/Earth at sim time from Astronomy Engine, phase, next opposition) so answers are grounded rather than recalled. Read-only tools can be answered without user-visible action.
  - Use JSON-schema `enum`s generated from the current scene so the model cannot invent ids; still validate on the client and return the valid list on failure.
- **Guardrails** in `instructions` (server-minted): stay on astronomy/the app; short spoken answers (≤ 2–3 sentences unless asked); use `get_body_facts` for numbers; say when something is a simplification (scaled distances); no personal-data collection; age-appropriate; never claim to perform actions it has no tool for; confirm before large time jumps. Client-side: rate-limit tool calls (e.g. max 3 navigation calls per response), ignore tool calls while intro is running (`ExperienceDirector.IntroRunning`, per CLAUDE.md), and never let a tool reach outside a whitelisted action set.
- Every voice action needs a hand/mouse equivalent (project rule) — the tools should call the same methods the UI uses, so the guide cannot do anything the UI can't.

### Gaps
- No OpenAI prose guidance on system- vs user-role context messages for Realtime was accessible this session.
