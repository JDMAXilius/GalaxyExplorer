# Troubleshooting a Quest 3 run

Decision trees for the failures a device run meets. The build is IL2CPP, ARM64, Vulkan, ASTC
(`Assets/build_scripts/Editor/Quest3ProjectSetup.cs`), on the OpenXR runtime with no OVRPlugin. Commands marked "asks"
change the headset and need a yes first.

## Connection

**`device list` is empty**
1. Cable: a charge-only USB-C cable carries no data. Swap it.
2. Developer mode: on in the Horizon phone app for this headset.
3. On Windows, the Meta/Oculus ADB driver may be missing for a plain `adb`; metavr's embedded library usually does not
   need it (**verify** on this host).
4. Headset asleep: put it on or `metavr device wake`.

**State `unauthorized`**
- Put the headset on: an "Allow USB debugging?" dialog waits inside. Accept and tick "Always allow from this computer".
- No dialog: unplug and replug; revoke and re-grant from the headset's developer settings if offered.

**"More than one device" error, or the same headset twice**
- USB and Wi-Fi at once show as two devices. Pick one with `-d <serial>` (metavr) / `-s <serial>` (adb), or disconnect
  Wi-Fi (`metavr device disconnect`, asks). A real second headset: always pass `-d`.

**Wi-Fi adb keeps dropping**
- Expected after sleep. Reconnect (`metavr device connect <ip>`), keep the headset awake during the run, or use USB.

## App does not start

1. Installed? `metavr app list -3 -f cosmic`. If not, install (asks).
2. Launch with `--verify`. Exit 1 = crash signature; read it: `metavr adb logcat -b crash` and
   `metavr adb logcat -F "AndroidRuntime:E DEBUG:V Unity:E *:S" -n 300`.
3. What the crash says:
   - "Activity not found" or nothing launches: wrong package id. It is `com.jdmaxilius.cosmicsimulationxr`, set by
     `Quest3ProjectSetup` on every build (a Project Settings edit alone is reverted).
   - `UnsatisfiedLinkError` / `ClassNotFoundException`: ABI or packaging; the build is ARM64 only.
   - `SecurityException`: a permission missing from the manifest (written by `Quest3Manifest.cs`).
   - Native crash in `libunity.so` or `libil2cpp.so`: keep the tombstone; it becomes a [CC] row with the stack.
4. No crash, but no process: `metavr adb logcat -t ActivityManager -l W -n 300` for "Force stopping" or "Process died"
   (low-memory kill). Note the time and what was happening.
5. A channel build and a sideloaded build fight: uninstall one (CS-311).

## Black screen, frozen image or no content

1. Is the process alive and in front? `metavr app foreground`; `metavr shell pidof <package>` (asks).
2. Unity errors: `metavr log -t Unity -l E -n 300`: shader compile or missing-shader lines, `Shader.Find` returning null for
   a built-in shader nothing references (ship our own shader under Always Included), Vulkan errors.
3. XR session: look for the OpenXR loader and session lines in the `Unity` tag. Do **not** treat missing `VrApi` lines as a
   failed session; this app may not produce them.
4. Intro stalled: if nothing in the app responds at all, the intro may be running without its view scene (see
   `ExperienceDirector.IntroRunning` in `AGENTS.md`); write what the operator saw.
5. Long first-frame black: shader warm-up. Time it (run sheet A3) and report; do not guess the fix.
6. Passthrough black instead of the room: report against run sheet A2/J5; passthrough is AR Foundation with the Meta
   OpenXR feature, so OVR passthrough advice does not apply.

## Freeze or ANR

- Logcat: "Input dispatching timed out" means the main thread is blocked.
- Stack dump: `metavr shell kill -3 <pid>` then pull `/data/anr/` if readable (asks; often not readable on a retail
  headset: **verify**).
- Thermal: `metavr adb logcat -t ThermalService -l W`; battery temperature above about 40 °C is a warning sign.

## Frame drops or stutter

Hand over to `quest-perf-budget`. Before that, from logs only:
- Garbage collection spikes: `metavr adb logcat -e "GC_|clamp" -n 300` (Unity's GC lines vary: **verify** the pattern).
- Periodic drops after about ten minutes: thermal.
- A drop at every place switch: synchronous loading (run sheet L2).

## Hands and controllers

- Hands not tracked: the manifest needs the hand-tracking permission (run sheet A1 lists it); room lighting and covering
  the cameras (G4) affect tracking.
- Controllers and hands switch: G5. A pointer stuck selected after a switch is a [CC] row.

## Audio and the microphone

- No narration: check system volume (`metavr audio status`), then `Unity` errors about audio clips.
- Guide does not hear: read the `Mic:` lines (see SKILL.md). No `Mic: armed` line after permission is a FAIL for FX-MIC-01.
  "giving up" after restarts is a dead microphone. Record the device list printed in the line.
- Permission state to reproduce a first-run row: uninstall, or `metavr app clear <package> -y` (asks). Do not install with
  `-g` for microphone rows: it grants the permission and skips the prompt being tested.

## Stereo (one eye wrong)

- Never decided from a screenshot or from Link. Operator closes one eye at a time in every place (G1, N1). Report which
  place, which eye and what was missing, black, doubled or offset. Hand the shader question to `stereo-shader-check`.

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
