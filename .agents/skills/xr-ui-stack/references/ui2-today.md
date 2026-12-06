# UI 2.0 as it is today (6 Dec 2026)

What ships now, so a change lands in the right file. Everything is under `Assets/scripts/ui2/` (namespace
`CosmicSimulation.UI2`; editor code in `CosmicSimulation.EditorTools`). UI 2.0 is on by default (`UiTheme.Enabled`).

## Editor builders (source of truth)

| File | Builds |
|---|---|
| `Editor/Ui2Builder.cs` | the shell prefab: canvas (world space, `sortingOrder = 70`, scale `Ui2Shell.MetresPerPixel`), rail, dock, groups `Navigation`, `Explore`, `Panels`, `Feedback`. Menu **Cosmic Simulation → UI 2 → Build Shell Prefab**, **Run Check**, **Turn On**, **Turn Off** |
| `Editor/Ui2Kit.cs` | the parts: `Text`, `Label`, `Panel`, `Page`, buttons, rows, switches, segments (named after the Figma components) |
| `Editor/Ui2ExploreBuilder.cs` | breadcrumb, top picker, View chip and menu, compare controls, the photo-first card |
| `Editor/Ui2PanelsBuilder.cs` | Settings, Guide, Help and lessons, the notice bar |

Positions are pixels of the approved Figma frame (1487 x 1058), measured from the parent's top-left. Output goes to
`Assets/prefabs/ui2/Resources`. Rebuilding is a [TERM] step through the editor bridge.

## Runtime

| File | Role | Notes for changes |
|---|---|---|
| `Ui2Shell.cs` | root: rail, dock, settings, one focused panel; modes Explore / Guide / Hidden; overlays Settings / Help | rides on `DockController`'s pose in the headset; `FitToScreen` on desktop; polls in `Update`/`LateUpdate` |
| `Ui2Explore.cs` (1,162 lines) | breadcrumb, picker, View chip, card (information, destination preview, compare pair), compare flow | `InvokeRepeating(Track)` and `Update`: R5-P3 splits it into Rail, Card and Compare presenters |
| `Ui2Guide.cs` | guide panel: companion state in words, transcript, suggestions, microphone and connection explanations | `Update` polling; R5-P3-02 rebuilds it on guide events |
| `GuideSuggestions.cs` | suggestion bubbles from what is in front of the player | data only |
| `Ui2Settings.cs` | sound, narration, labels, text size, microphone, Help, About, Bring menu here, Restore scene, Quit | writes the legacy preferences so both UIs agree; `Update` polling |
| `Ui2Help.cs` | three lessons (palm, pinch, two hands), run once in the headset, replayable | separate from the D-004 hint cards (`Assets/scripts/experience/HintCards.cs`) |
| `Ui2NoticeAnchor.cs` | moves the notice onto its own world-space canvas below gaze, lazy follow (CS-376) | canvas order = shell + 1 |
| `ShellTextSize.cs` | text-size setting reaching shell text, growing only inside fixed boxes (CS-377) | FX-UI-08 needs real reflow |
| `PulledDrawOrder.cs` | moves pulled bodies' materials late in the queue, under the dim layer at 3900 (CS-348) | draw-order rule |
| `UiButton.cs` | the one pressable: hover and selected looks plus a C# event; `GEButton` on the same object does the pressing | delivers presses a frame later (a press often hides its own control) |
| `UiSwitch.cs` | switch visuals | — |
| `UiTheme.cs` | colours and sizes from `docs/design/v2/tokens.json`; `TargetMm = 24`, `GapMm = 12` | 24 mm is below the 48 mm ray target in the spec |
| `CardCopy.cs` | card facts | data only |
| `Ui2SelfCheck.cs` | presses every shell control by name in play mode through `GEButton.Click`, writes `Logs/ui2_check.txt` | checks wiring, not pointing |

## Input path

Hand ray, controller ray, poke and mouse all end in `GEButton` (`Assets/scripts/XR/`), routed by `GEInteractable`,
`GEPointer` and `GEInputEvents.ExecuteHierarchy` (which walks up to the first ancestor with an enabled handler and stops).
Desktop keys: `Assets/scripts/XR/DesktopShortcuts.cs` (R, Home, C, L, P, Tab, H/F1, Esc, F2-F8, 1-9, 0, M); mouse:
`DesktopMouseInput`. The headset path for each desktop key is the parity sweep in `docs/release/QUEST_RUN_SHEET.md`
(rows N4-N14).

## Known gaps (run sheet rows)

- C5: the shell is about 1 m away and 1.15 m wide, out of poke reach; ray is the expected path.
- C7: Meta recenter does not move the shell (CS-374). C8: no cue when it is behind the player (CS-375).
- C10: a pulled body or the guide's being can draw over the shell (CS-380).
- J1: text size used to skip the shell's own text (addressed by `ShellTextSize`, CS-377; verify on device).
- N7: no headset path for labels yet (CS-378).
