# R6 · Voice guide 2.0

**Goal.** Keep the guide alive past the `gpt-realtime` shutdown, get the API key out of the APK, and grow the guide's existing
five tools (`open_place`, `pull_body`, `send_home`, `play_sound`, `restore` in `Session.cs`) into a tested command surface,
interruptible like a person. **Deadline:** OpenAI's shutdown
of `gpt-realtime` is announced for **2027-01-20**; P0 must ship before then.

| | |
|---|---|
| Lead | AI engineer (cloud) · terminal operator for device checks · owner for CS-313 |
| Depends on | nothing for P0; owner decision CS-313 for P1 (supersedes its follow-ups CS-231 to CS-233); R4-P2 (`IAppCommands`) for P2 |
| Unlocks | R7-P4 (guided tours), R9-P2 (privacy disclosure) |
| Exit gate | **G7g Guide accepted** (P4) |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P0 | Model migration hotfix | CC + TERM | S | — (urgent) |
| P1 | Token service, no key in the APK | OWNER + CC | M | CS-313 decision |
| P2 | Tools: the guide drives the app | CC | M | R4-P2 |
| P3 | Barge-in | CC + TERM | M | P0 |
| P4 | Captions, states, grounding | CC | S | R5-P3 |
| P5 | Privacy and store disclosure | OWNER + scribe | S | P1 |

### P0 · Model migration hotfix (now)
- **R6-P0-01 [CC]** Change `model` in the serialized `Assets/Being/Data/being_settings.asset` (`model: gpt-realtime`, which
  overrides the C# default) **and** the default in `BeingSettings.cs`: → `gpt-realtime-2.1-mini` (about a third of the cost),
  `gpt-realtime-2.1` selectable. The session already uses the GA format (`type: "realtime"`, `audio/pcm` 24 kHz), so only the id
  changes. Note: `voice` can only change before the first audio output; `model` never mid-session.
- **R6-P0-02 [TERM]** Desktop and Quest check: greeting, one question round-trip, logcat `Mic:` lines; APK built before 2027-01-20.
- **Exit:** FX-VO-00 (the serialized asset, not only the C# default, names a supported model) + a desktop and Quest round-trip.

### P1 · Token service (owner decision CS-313: who pays, where it runs)
- **R6-P1-01** Minimal serverless endpoint calls `POST /v1/realtime/client_secrets` with `expires_after {anchor: created_at,
  seconds: 60-120}` and a locked session config (model, instructions, tools); returns `ek_…` + `expires_at`.
- **R6-P1-02** Abuse controls: dedicated OpenAI project with a spend cap, per-device rate limits, Meta Platform Integrity
  attestation (`GetIntegrityToken(nonce)` verified server-side at `graph.oculus.com/platform_integrity/verify`; needs Horizon OS
  v55+ and the Meta Platform SDK, which would reverse D-012: **owner decision** whether to add it or start with rate limits only).
- **R6-P1-03 [CC]** App `TokenClient`; `GuideKeyGuard` (was `BeingKeyGuard`) blocks any build that contains a key.
- **Open question to test:** whether a client `session.update` can override instructions/tools minted into the secret.
- **Exit:** FX-VO-01 (APK contains no key; build guard proves it), FX-VO-02 (session opens with an ephemeral token on Quest).

### P2 · Tools: the guide drives the app
- **R6-P2-01** Explicit, AOT-safe tool registry (pattern from `DFin/Unity-Voice-Agent`, MIT, rewritten; no reflection scanning).
- **R6-P2-02** Move the five existing tools (`open_place`, `pull_body`, `send_home`, `play_sound`, `restore`) onto `IAppCommands`
  with tests, then add `toggle_labels`, `get_body_facts`, `set_time` (after R7-P1) and `start_tour` (after R7-P4).
- **R6-P2-03** Function-call loop: collect `response.function_call_arguments.done`; on `response.done` send one
  `conversation.item.create {type: function_call_output}` per call, then one `response.create`.
- **R6-P2-04** Grounding: on `PlaceChanged`/`SelectionChanged` send a short context item (place, selected body, sim time).
- **Exit:** FX-VO-03 ("take me to the Milky Way" switches place within 2 s of the end of speech), FX-VO-04 (tool errors produce a
  spoken apology, not a hang).

### P3 · Barge-in
- **R6-P3-01** `turn_detection.interrupt_response: true`; on `input_audio_buffer.speech_started` clear local playback at once and
  send `conversation.item.truncate {item_id, content_index: 0, audio_end_ms}` with the milliseconds actually played.
- **R6-P3-02 [TERM]** Echo test on Quest 3 speakers (does the guide hear itself?). Fallback if it does: keep half-duplex, add
  press-to-interrupt (pinch/click on the orb).
- **Exit:** FX-VO-05 (speaking over the guide stops it within 300 ms and the next answer does not repeat the cut-off text).

### P4 · Captions, states, grounding
- **R6-P4-01** Live captions for user and guide in the Guide panel (R5-P3-02); transcripts replace late lines in place.
- **R6-P4-02** States for offline, token failure, mic blocked, rate-limited; each with a clear next action.
- **Exit:** FX-VO-06 (every state reachable and worded), FX-UI-01 for the guide panel.

### P5 · Privacy and store disclosure
- **R6-P5-01** Privacy policy section: microphone, audio sent to OpenAI, retention, no account; in-app disclosure before first use.
- **R6-P5-02** Store data-safety answers (→ R9-P2).
- **Exit:** privacy policy published and linked from Settings > About; disclosure shown before the first microphone use (FX-VO-07).

## Risks
- Echo on Quest speakers without an echo-cancelling capture path → half-duplex fallback.
- Mono's `ClientWebSocket` reportedly hardcodes TLS 1.2 (a forum snippet about 6000.6.2f1; **verify** on 6000.6.0f1): fine for
  api.openai.com, matters if the token host is TLS 1.3-only.
- Pricing is third-party reported (about $0.019/min listening, $0.077/min speaking on 2.1) → confirm on OpenAI's page.
