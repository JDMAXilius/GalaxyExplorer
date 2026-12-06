# Spatial math for headset UI

## The two formulas

- Size from angle: **h = 2 · d · tan(θ / 2)** (h and d in the same unit, θ in degrees of visual angle).
- Angle from size: **θ = 2 · atan(h / (2 · d))**.

Text angle is measured on the **em height** (TMP font size on a uGUI canvas is the em height in canvas units). Cap height
is roughly 0.7 em for most UI fonts, so an em-based 1.5° reads as about 1.05° cap height.

## Text and target sizes by distance (millimetres)

| Angle | 0.45 m | 0.70 m | 0.80 m | 1.00 m | 1.20 m | 1.50 m | Used for |
|---|---|---|---|---|---|---|---|
| 1.0° | 7.9 | 12.2 | 14.0 | 17.5 | 20.9 | 26.2 | minimum text (captions, units) |
| 1.5° | 11.8 | 18.3 | 20.9 | 26.2 | 31.4 | 39.3 | body text |
| 2.75° | 21.6 | 33.6 | 38.4 | 48.0 | 57.6 | 72.0 | ray target (48 mm at 1 m) |
| 3.0° | 23.6 | 36.7 | 41.9 | 52.4 | 62.8 | 78.6 | Meta's 2.5-3° target guidance, upper end |

Poke targets are a fixed **64 mm** (they are touched, so their physical size matters, not their angle); at the 0.45 m palm
band that is about 8°. Spacing between any two targets is at least **12 mm** physical.

## Widths

| Width at 1 m | Horizontal angle | Note |
|---|---|---|
| 0.80 m | 43.6° | primary group limit (FX-UI-09) |
| 1.145 m | 59.6° | today's UI 2.0 shell: too wide, forces head turns |

Keep critical content within about 30° of straight ahead; about 55° of neck rotation is the comfortable limit.

## Canvas conversions

Read the canvas's real scale before converting (`RectTransform.lossyScale`).

| Canvas | Metres per unit | 1.0° at 1 m | 1.5° at 1 m | 48 mm | 64 mm | 12 mm | 0.80 m |
|---|---|---|---|---|---|---|---|
| mm convention (legacy prefabs, `UiTheme`) | 0.001 | 17.5 u | 26.2 u | 48 u | 64 u | 12 u | 800 u |
| UI 2.0 shell (`Ui2Shell.MetresPerPixel`) | 0.00077 | 22.7 px | 34.0 px | 62.3 px | 83.1 px | 15.6 px | 1039 px |

The shell's design frame is 1487 x 1058 px, which is 1.145 x 0.815 m at 0.00077 m/px.

## Angular scaling

A panel that keeps its apparent size when moved scales linearly with distance:

```
scale(d) = scaleAtReference * (d / referenceDistance)     // reference 1.0 m; clamp d to 0.8-1.2 m for the primary panel
```

Everything on the panel then keeps its angle, so a panel that meets the angles at 1 m meets them anywhere in the band.
Poke panels are the exception: they are not angularly scaled, because their targets must stay 64 mm physical.

## Text size setting

100 / 125 / 150% multiplies the target angle (1.5° body becomes 1.875° and 2.25°). Layout must reflow: a fixed text box
that only auto-sizes inside itself (today's `ShellTextSize`) cannot grow past its box, which is why FX-UI-08 requires
reflow without clipping in every panel.

## Placement heights

- Primary panel centre 5-10° below eye level: at 1 m that is 87-176 mm below the eyes.
- Seated mode frames panels for a seated eye height; no action may need standing.
- Near (poke) panels sit low enough that elbows stay near the hips; arms extended forward and up tire within minutes.

## Worked example

A new caption on the 1 m primary panel in the UI 2.0 shell: minimum 1.0° → 17.5 mm em → 17.5 / 0.77 ≈ **23 px** font size
in the builder. A button on the same panel for ray use: 48 mm → **62 px** square at least, with **16 px** gaps. If the
button must also be poked (palm menu at 0.45 m on a mm canvas): **64 units** square, 12-unit gaps.
