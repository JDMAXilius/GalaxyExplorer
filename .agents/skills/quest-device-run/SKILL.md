---
name: quest-device-run
description: "Quest 3 headset runs for Cosmic Simulation XR with metavr 1.11.0 or plain adb. Installs, cold-launches with a crash check and stops com.jdmaxilius.cosmicsimulationxr; reads Unity logcat (including the voice guide's Mic lines); takes composited headset screenshots; uses Wi-Fi adb; writes the run file in docs/release/runs and maps results to fixture ids (FX-DEV, FX-MIC, FX-STEREO-01). Use it whenever a task mentions the Quest, the headset, the device, an APK, sideloading, adb, metavr or hzdb, logcat, a run sheet, a device baseline, microphone diagnosis or a one-eye check, and before any claim about what the headset does. Also use it for \"device unauthorized\", \"more than one device\", \"app does not start\" or a black screen. It covers which commands change the headset and must be confirmed first. Terminal session only: the cloud session has no headset and writes a [TERM] ticket instead."
license: Apache-2.0 (modified)
compatibility: Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, Unity OpenXR Meta 2.6.1, XRI 3.6.0, Meta Quest 3 (Horizon OS), metavr 1.11.0, Windows host
metadata:
  version: "1.0"
  verified: "2026-12-06"
  sources: "meta-quest/agentic-tools hz-vr-debug and hz-quest-verify-first (main, read 2026-12-06); Meta VR CLI docs; docs/release/QUEST_RUN_SHEET.md; research_notes/Agent tools usage and project rework/meta_metavr_agentic_tools.md"
---

# Quest device run

How the crew operates the Meta Quest 3 for this app: install, launch, watch, capture, record. The agent that uses this is
normally `quest-operator` (`.claude/agents/quest-operator.md`). Performance numbers have their own skill,
`quest-perf-budget`; per-eye shader faults have `stereo-shader-check`.

## Rules that are never broken

1. **Terminal session only.** The cloud session has no headset. There, write a **[TERM]** row in `docs/BACKLOG.md` that
   names the run sheet rows and fixture ids to prove, and stop.
2. **Pinned tool.** `metavr --version` must print `1.11.0`. Never run `metavr init`, never `npx -y metavr` without
   `@1.11.0`, never `metavr update` unless the owner asks. `hzdb` is the old name of the same binary.
3. **`device list` before anything else**, every session. With more than one device listed, every later command carries
   `-d <serial>` (metavr) or `-s <serial>` (adb).
4. **Ask before changing the headset.** Install, uninstall, clear, stop, cold launch, any `shell` or `adb shell`,
   `setprop`, file push or delete, `device vrruntime set`, proximity, Wi-Fi or boundary changes. Name the command and what it
   changes, then wait for a yes. Reading logs, listing, screenshots and docs lookups need no approval. Full table:
   `references/commands.md`.
5. **A screenshot is not a stereo verdict.** metavr's default capture composites both eyes into one image. FX-STEREO-01 is
   an operator closing one eye at a time in every place (run sheet rows G1 and N1). Report "each eye shows the same
   objects, nothing missing, black or doubled" or the exact failure. Never infer per-eye health from a PNG or from Link
   (Link is Multi Pass; the APK is Single Pass Instanced).
6. **Every run produces a run file** (`references/run-file-template.md`). Never mark a ticket done that the run did not
   prove. Every FAIL becomes a **[CC]** row quoting the run sheet row id and the evidence.
7. **Measure, do not fix.** The operator does not edit product code or project settings during a run.
8. **One device run at a time.** Do not overlap with another device session.

## Stack facts that change the advice

- Build path: **Unity 6000.6 + Unity OpenXR (Meta OpenXR feature 2.6.1) + XRI 3.6, Built-in RP, passthrough through AR
  Foundation.** There is **no Meta XR Core SDK and no OVRPlugin** in this app. Never suggest `OVRManager`, `OVRInput`,
  `OVRPlugin`, `com.meta.xr.*` packages or Interaction SDK fixes; they are not here, and adding them is an R8 decision.
- Generic Quest advice often assumes VrApi. This app runs on the OpenXR runtime, so **`VrApi` FPS lines in logcat may be
  absent**. Read frame rate from OVR Metrics or a Perfetto trace instead (`quest-perf-budget`).
- Package `com.jdmaxilius.cosmicsimulationxr`. APK `Builds/Quest3/CosmicSimulationXR.apk`, built by
  **Cosmic Simulation → Quest 3 → Build APK** (never committed; settings deny agents reading `Builds/`, so install it by path
  without opening it).
- metavr carries its own adb library; a separate `adb` is only the fallback.

## Verify before you claim (hard gate)

Before stating anything about Quest behaviour, a flag or a Horizon OS rule:

1. Look it up: `metavr docs search "<question>" -c UNITY` and, for exact wording, `metavr docs fetch <path>.md`. Quote the
   page, do not paraphrase a truncated snippet.
2. Check the real device: `metavr device list`, then `metavr device info <serial>` and `metavr app list -3 -f cosmic`.
3. Check the flag: `metavr <group> --help`, or `metavr --markdown-help`. Never invent a flag. (`metavr cli-help` appears in
   `.claude/settings.json` but its CLI form is unconfirmed: **verify**.)
4. An OpenXR extension that is listed is not proof it works on Quest's runtime. The editor menu **Cosmic Simulation → Quest
   3 → List OpenXR Features** shows what the build enables; the device shows what runs.

## The run, step by step

### 0. Preflight (read-only)

```
metavr --version                       # must be 1.11.0
metavr device list                     # exactly one device, state "device"
metavr device info <serial>            # model, OS build
metavr device battery                  # low battery throttles: charge above ~50% before measuring
metavr app list -3 -f cosmic           # is a copy already installed?
```

Record the Horizon OS version (`metavr device os`) and the APK's SHA-256 (`Get-FileHash
Builds/Quest3/CosmicSimulationXR.apk` in PowerShell, `sha256sum` elsewhere) in the run file header.

### 1. Make the log survive the session (ask first: it changes a device setting)

The default logcat buffer loses the app's lines within minutes (CS-302).

```
adb logcat -G 16M                      # per run sheet; metavr form: metavr adb logcat has no -G flag documented: verify
```

### 2. Install (ask first)

```
metavr app install -r Builds/Quest3/CosmicSimulationXR.apk
```

`-r` keeps app data, so a **fresh-install** row (I1, I2, I12, J7) needs `metavr app uninstall
com.jdmaxilius.cosmicsimulationxr -y` first. Uninstall any store-channel copy before sideloading, and the reverse
(CS-311). Install OVR Metrics before launching the app if this run measures performance: installing it while the app runs
force-closes the app.

### 3. Cold launch with a crash check (ask first: it force-stops the app)

```
metavr app launch com.jdmaxilius.cosmicsimulationxr --cold-start --wait-for-idle --verify --measure-launch-time
```

`--verify` scans logcat for a FATAL EXCEPTION, an ANR or a native crash in this package and exits 1 if it finds one
(default window 3 s; raise with `--verify-window`). Exit 0 is not "the app works": it only means no crash signature in the
window. Then confirm it is in front: `metavr app foreground`.

Fallback: `adb shell am force-stop com.jdmaxilius.cosmicsimulationxr` then `adb shell monkey -p
com.jdmaxilius.cosmicsimulationxr 1`.

### 4. Watch the log (start before reproducing anything)

```
metavr adb logcat -F "Unity:V il2cpp:V AndroidRuntime:E DEBUG:V *:S" -f        # app + crashes, streaming
metavr log -t Unity -l W -n 500                                                   # last warnings and errors
metavr adb logcat -b crash                                                        # tombstones after a crash
```

The voice guide's microphone (FX-MIC-*, run sheet I10-I14, J7) logs from `Assets/Being/Mic.cs`:

| Line | Means |
|---|---|
| `Mic: armed '<device>' at <N> Hz (sent at <R>), near\|far field; devices: <list>` | capture started; FX-MIC-01 wants `<device>` = `Android audio input` |
| `Mic: '<device>' did not start; devices: <list>` | capture failed to open |
| `Mic: '<device>' stopped delivering samples; restarting it (<n>/<max>).` | a stall was caught and restarted (fine on I11) |
| `Mic: no samples from '<device>' after <max> restarts; giving up until it is armed again.` | dead microphone: a FAIL |

```
adb logcat -s Unity AudioRecord AudioFlinger          # the run sheet's filter (I10)
metavr adb logcat -t Unity -e "Mic:" -f               # only the Mic lines (combining -t and -e: verify)
```

Copy each `Mic:` line verbatim, with N and the device list, into the run file.

### 5. Headset screenshot (read-only)

```
metavr capture screenshot -o docs/release/runs/<date>-<topic>/<place>.png
```

Default method `metacam`, 1024 x 1024: what the wearer sees, both eyes composited, with passthrough and system UI. Keep
the default size for committed evidence; use `--width 2048 --height 2048` only when measuring text or targets (R5-P6-02),
and keep those out of git. `--method screencap` captures only the 2D Android surface (useless for the immersive view). There
is **no documented video command**: record on the headset, then `metavr files pull -d <serial>
/sdcard/Oculus/VideoShots/ <dir>` (`files` commands ignore the default device and need `-d`).

### 6. Walk the run sheet

Copy the rows the ticket names from `docs/release/QUEST_RUN_SHEET.md`, mark P and V columns `ok`, `FAIL`, `skip` or
`n/a`, and write what was seen. Rows marked *(known gap)* are expected to fail; note the day one passes.

### 7. Stop and restore (ask first)

```
metavr app stop com.jdmaxilius.cosmicsimulationxr
adb shell am broadcast -a com.oculus.vrpowermanager.automation_disable    # if the proximity sensor was overridden (CS-319)
adb shell setprop debug.crcs.disable_charging_boost ""                    # if a perf run set it
metavr device vrruntime reset                                             # if anything was set with vrruntime
```

Save the full log to `Logs/quest/<date>-<topic>/logcat.txt` (git-ignored) and paste the relevant excerpts into the run file.

## Mapping results to fixtures

| Fixture | Evidence the run file must hold | Run sheet rows |
|---|---|---|
| FX-DEV-01 | a metavr screenshot of the running app in `docs/release/runs/` | any place |
| FX-DEV-02 | a Perfetto trace taken with charging boost disabled, plus its summary (see `quest-perf-budget`) | L1 |
| FX-DEV-05 | the baseline file, every place measured | all places |
| FX-MIC-01 | the `Mic: armed` line naming `Android audio input` and its rate | I10, J7 |
| FX-MIC-02 | the wording seen after deny, deny twice and re-enable | I1, I2, I12 |
| FX-MIC-03 | capture resumes after headset off/on and the system menu; restart line allowed | I11 |
| FX-STEREO-01 | operator one-eye pass per place, sentence per place | G1, N1 |

A fixture passes only if every place or row it covers passed in this run. "Not run" is a verdict too; write it.

## When something goes wrong

Short version below; decision trees in `references/troubleshooting.md`.

- **`unauthorized`** in `device list`: put the headset on and accept "Allow USB debugging" (tick "always allow"); check
  developer mode is on in the Horizon phone app; try a data cable, not a charge-only one.
- **More than one device**: USB plus Wi-Fi shows the same headset twice. Pass `-d <serial>`, or
  `metavr config set default-device <serial>` (ask first: it changes host config).
- **App does not start**: `metavr app list -3 -f cosmic` (installed?), `--verify` exit code, `metavr adb logcat -b crash`,
  then `ActivityManager` lines. An empty `metavr shell pidof com.jdmaxilius.cosmicsimulationxr` (ask first: `shell`) means it
  died.
- **Black screen with the app running**: look for Unity errors about shaders or graphics, and for the XR session starting.
  Missing `VrApi` lines alone prove nothing here.
- **Wi-Fi adb drops**: it disconnects when the headset sleeps. Use USB for long runs; see `references/commands.md`.

## Attribution

Adapted from meta-quest/agentic-tools hz-vr-debug and hz-quest-verify-first (Apache-2.0, © Meta Platforms, Inc.; licence text in LICENSE-APACHE-2.0.txt);
rewritten and modified for Cosmic Simulation XR.
