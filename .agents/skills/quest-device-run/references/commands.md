# Command reference: metavr 1.11.0 and adb, for this app

Package `com.jdmaxilius.cosmicsimulationxr` is written as `$PKG` below. Global metavr options: `-d <serial>` (or env
`HZDB_DEVICE`), `--json`, `-q`, `-v`. Flags come from Meta's generated CLI reference and essentials pages, read on
6 Dec 2026; anything marked **verify** was not confirmed there and must be checked with `--help` before it goes into a
script.

"Asks" means the agent names the command and what it changes and waits for the owner's yes. `.claude/settings.json`
already forces a prompt for some of these (install, uninstall, `shell`, `adb shell`, `files push/rm`, `vrruntime set`,
`update`); the rest are on the honour system, so the rule still holds where settings do not enforce it.

## Device and connection

| Goal | metavr | adb fallback | Changes the device? |
|---|---|---|---|
| List devices | `metavr device list` | `adb devices -l` | no |
| Device details | `metavr device info <serial>`, `metavr device os`, `metavr device battery`, `metavr device controllers` | `adb shell getprop ro.build.version.incremental` (asks: `shell`) | no |
| Health check | `metavr device health-check` | — | no |
| Default device for this host | `metavr config set default-device <serial>` | — | host config: asks |
| Wi-Fi adb on | `metavr device wifi enable`, then `metavr device connect <ip>` (port 5555 default) | `adb tcpip 5555` (cable in), then `adb connect <ip>:5555` | yes: asks |
| Wi-Fi adb off | `metavr device disconnect` | `adb disconnect <ip>:5555`; `adb usb` | yes: asks |
| Reboot | `metavr device reboot` | `adb reboot` | yes: asks |
| Proximity sensor | `metavr device proximity --status` (read) / `--disable` / `--enable` | `adb shell am broadcast -a com.oculus.vrpowermanager.automation_disable` restores it (run sheet, CS-319) | setters ask |
| Test-device prep | `metavr device configure-testing setup` … `restore` | — | yes: asks |
| Runtime debug props | `metavr device vrruntime get` (read) / `set …` / `reset` | `adb shell getprop \| grep debug.oculus` (asks: `shell`) | `set`/`reset` ask |

Find the headset's IP in the headset's Wi-Fi settings, or with `adb shell ip addr show wlan0` (asks; **verify** the
interface name). Wi-Fi adb drops when the headset sleeps, so use USB for runs longer than a few minutes, and for
performance runs prefer USB with charging boost disabled (see `quest-perf-budget`).

## App lifecycle

| Goal | metavr | adb fallback | Changes the device? |
|---|---|---|---|
| Is it installed? | `metavr app list -3 -f cosmic`, `metavr app info $PKG`, `metavr app path $PKG` | `adb shell pm list packages \| findstr cosmic` (asks: `shell`) | no |
| Install / update, keep data | `metavr app install -r Builds/Quest3/CosmicSimulationXR.apk` | `adb install -r Builds/Quest3/CosmicSimulationXR.apk` | yes: asks |
| Install and grant runtime permissions | add `-g` (do **not** use on microphone-permission rows: it skips the prompt under test) | `adb install -r -g …` | yes: asks |
| Downgrade | add `--downgrade` | `adb install -r -d …` | yes: asks |
| Uninstall | `metavr app uninstall $PKG -y` (`-k` keeps data) | `adb uninstall $PKG` | yes: asks |
| Clear data (fresh-install rows without reinstalling) | `metavr app clear $PKG -y` | `adb shell pm clear $PKG` | yes: asks |
| Cold launch with crash check | `metavr app launch $PKG --cold-start --wait-for-idle --verify` (+ `--measure-launch-time`, `--verify-window <s>`, `--wait-timeout <s>`) | `adb shell am force-stop $PKG` then `adb shell monkey -p $PKG 1` | yes (force-stop): asks |
| Warm launch | `metavr app launch $PKG` | `adb shell monkey -p $PKG 1` | low; still say so |
| Which app is in front | `metavr app foreground` | `adb shell dumpsys activity activities \| findstr mResumed` (asks; **verify** the field name on Horizon OS) | no |
| Stop | `metavr app stop $PKG` | `adb shell am force-stop $PKG` | yes: asks |
| Process id | `metavr shell pidof $PKG` | `adb shell pidof $PKG` | `shell`: asks |

`--verify` exit codes: 0 = no crash signature in the window, 1 = a FATAL EXCEPTION, ANR or native crash attributed to the
package. There is no `--reinstall` flag; `-r` is the replace flag.

## Logs

| Goal | Command | Changes the device? |
|---|---|---|
| Bigger ring buffer (before the run) | `adb logcat -G 16M` | yes (log setting): asks |
| Last N Unity warnings and errors | `metavr log -t Unity -l W -n 500` | no |
| Stream the app and crashes | `metavr adb logcat -F "Unity:V il2cpp:V AndroidRuntime:E DEBUG:V *:S" -f` | no |
| Stream one process | `metavr adb logcat --pid <pid> -f` | no |
| Microphone lines (FX-MIC) | `adb logcat -s Unity AudioRecord AudioFlinger`; or `metavr adb logcat -t Unity -e "Mic:" -f` (**verify** combining `-t` and `-e`) | no |
| Crash buffer, tombstones | `metavr adb logcat -b crash` | no |
| Process deaths, low-memory kills | `metavr adb logcat -t ActivityManager -l W -n 300` | no |
| Thermal notices | `metavr adb logcat -t ThermalService -l W -n 200` | no |
| VrApi frame lines (may be absent on OpenXR) | `metavr adb logcat -t VrApi -n 200` | no |
| Save to a file | `metavr adb logcat -F "…" -n 0 > Logs/quest/<date>-<topic>/logcat.txt` | no |
| Clear the buffer | `metavr adb logcat -C` / `metavr log -c` | yes (destroys evidence): asks |

Other `adb logcat` options under metavr: `-n/--lines` (default 100, 0 = all), `-l/--level V|D|I|W|E|F`,
`--out-format brief|long|process|raw|tag|thread|threadtime|time`, `-b main|system|crash|radio|events|all|default`,
`-e/--regex`. Unity logs under the tags `Unity` and `il2cpp` (this project builds IL2CPP for Android). A non-development
build still logs `Debug.Log` lines under `Unity` unless stack traces or logging were turned off in Player settings.

## Screenshots and files

| Goal | Command | Changes the device? |
|---|---|---|
| What the wearer sees (both eyes composited, passthrough, system UI) | `metavr capture screenshot -o <file>.png` (default 1024 x 1024, method `metacam`) | no |
| Larger, for measuring text and targets | add `--width 2048 --height 2048` | no |
| Only the 2D Android surface | `--method screencap` | no |
| List files | `metavr files ls -d <serial> /sdcard/` | no |
| Pull files (videos, OVR Metrics CSV) | `metavr files pull -d <serial> <device-path> <host-dir>` | no |
| Push, delete, mkdir | `metavr files push/rm/mkdir -d <serial> …` | yes: asks |

`metavr files` ignores the configured default device; always pass `-d`.

## Docs and help (read-only, no approval)

```
metavr docs search "<question>" -c UNITY          # categories: ALL UNITY UNREAL SPATIAL_SDK ANDROID NATIVE WEB RESOURCES DESIGN POLICY
metavr docs fetch documentation/unity/ts-adb.md   # full page as Markdown
metavr <group> --help                             # real flags for a group
metavr --markdown-help                            # the whole CLI as Markdown
```

Over MCP (only if the terminal registered the server in local scope): `vr_docs_search`, `vr_docs_get_page` and
`cli_help` are allowed without a prompt; `device`, `app`, `files`, `run` (a catch-all that reaches every subcommand) and
`vrruntime_*` always ask, because each mixes reads with writes. Prefer the CLI: its permissions are per verb.

## Never

- `metavr init` (installs skills and plugins for every agent, asks for sign-in and telemetry; denied in settings).
- `npx -y metavr` without `@1.11.0`, or any unpinned `npx -y` (a hook rejects it).
- `metavr update` without the owner (and it only works for the native install; npm installs print a note and exit 0).
- `metavr mcp install project` or any committed `.mcp.json` (cloud sessions would load it without asking).
- Vendoring the metavr binary (Meta Platform Technologies SDK License, proprietary).

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
