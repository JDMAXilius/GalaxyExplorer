# R7 · Simulation and next-level content

**Goal.** Take the app from a beautiful tour to a real simulation: true positions in time, a real sky, room-aware placement,
guided tours, and signature visuals — each only when the device budget allows it.

| | |
|---|---|
| Lead | Principal engineer + `scene-builder` · `asset-smith` for data and credits |
| Depends on | R4-P4 (`Cosmic.Simulation`, `Cosmic.Content`), R2-P3 (budgets), R5-P1 (UI for the time bar, needed by P1-05) |
| Unlocks | R6-P2 `set_time`/`start_tour` tools, R9 store story |
| Exit gate | **G7s Features complete** |

## Phases

| Phase | Name | Track | Size | Depends on |
|---|---|---|---|---|
| P1 | Sim clock and real ephemeris | CC + TERM | M | R4-P4 |
| P2 | Real star field | CC + asset-smith | M | P1, licence decision |
| P3 | Room-aware mixed reality | CC + TERM | M | R4-P4 |
| P4 | Guided tours | CC + scene-builder | M | P1, R6-P2 |
| P5 | Gated extras (after R8) | CC + TERM | L | R8-P3 |
| P6 | Signature visuals | CC + TERM | M | R2-P3 |
| P7 | Content completion (existing debt) | asset-smith + scene-builder + OWNER | M | can start any time |

### P1 · Sim clock and real ephemeris
- **R7-P1-01** Vendor `astronomy.cs` (Astronomy Engine, MIT) at a pinned commit into `ThirdParty/AstronomyEngine` with its own
  asmdef and `LICENSE`; log in `CREDITS.md`.
- **R7-P1-02** `SimClock` (double days since J2000, rate, pause, "now") advancing on unscaled time × rate; `SimTimeChanged` throttled.
- **R7-P1-03** `Ephemeris` service: `HelioVector` (EQJ, AU) → rotate once to ecliptic → Unity `(x, z, y)` (axis swap, no negation)
  → app distance compression last. Recompute only when sim time changes.
- **R7-P1-04** Moons not covered (only the Moon and the Galilean moons are): pre-baked JPL Horizons tables or Keplerian elements
  for Phobos, Deimos, Titan, Triton, Charon and the others in `Data/Moons`.
- **R7-P1-05** Time bar (R5) + keys `[` `]` + guide tool `set_time`; IL2CPP device profile of the per-frame cost.
- **Exit:** FX-SIM-01 (planet directions match JPL Horizons vectors to < 1 arcminute), FX-SIM-02 (scrubbing a year in 10 s holds
  the frame budget), FX-SIM-03 (baked moons within table tolerance).

### P2 · Real star field
- **R7-P2-01 [OWNER]** Licence decision: AT-HYG (CC BY-SA, share-alike on the derived dataset) vs keeping the current `StarsData`.
- **R7-P2-02** Instanced point-sprite star field from the chosen catalogue subset (magnitude cut for Quest), stereo-correct shader.
- **R7-P2-03** Optional constellation lines and names (labels toggle).
- **Exit:** star field holds FX-PERF-01 in every place it appears; credits entry with the catalogue licence.

### P3 · Room-aware mixed reality
- **R7-P3-01** Plane detection through AR Foundation + Unity OpenXR Meta (no Meta SDK): place the Solar System on a detected table
  or floor; fallback to the current placement.
- **R7-P3-02** Persistent anchor for the chosen placement between sessions (OpenXR Meta anchors; **verify** persistence on
  Unity OpenXR Meta 2.6.1). Plane detection needs Meta's scene-data permission: request it with an explanation, add it to the
  privacy disclosure (R6-P5), and keep the current placement when it is refused.
- **R7-P3-03** Passthrough boundary handling as today (boundary hidden while passthrough is on).
- **Exit:** FX-SIM-04 (placement persists across restarts) and placement still works with the permission refused.

### P4 · Guided tours
- **R7-P4-01** `TourDefinition` data: steps (place, focus, sim time, narration clip or guide prompt, duration).
- **R7-P4-02** Tour player through `IAppCommands`; three authored tours (Solar System basics, our galaxy, a day in the sky).
- **R7-P4-03** Guide tool `start_tour` and narration via the guide when online, recorded VO when offline.
- **Exit:** each tour completes on hands, controller and mouse with and without the network.

### P5 · Gated extras (only if R8-P3 adopts the Meta XR Core SDK)
Depth API occlusion with hand removal; colocated classroom mode (shared spatial anchors, Bluetooth discovery); MR Utility Kit
scene understanding; kiosk mode (also possible without the SDK).

### P6 · Signature visuals (budget-gated)
- **R7-P6-01** Sagittarius A* lensing as an impostor shader (own implementation; reference repos have no licence).
- **R7-P6-02** Nebula quality tiers (raymarch steps) chosen from the device budget.
- **Exit:** FX-PERF-01 and FX-STEREO-01 in the affected places.

### P7 · Content completion (existing backlog debt)
- **R7-P7-01** Narration: the 8 of 46 missing clips; the 11 TTS placeholders replaced by a natural voice (D-003, Phase 6 plan).
- **R7-P7-02** Thumbnails for every rail tile; the 46 unset ambience entries filled or removed.
- **R7-P7-03 [OWNER]** Sign-off of the open content decisions (D-006, D-007) and CS-043.
- **R7-P7-04** Every new or regenerated asset logged in `Assets/_sources/CREDITS.md`.
- **Exit:** FX-CNT-01.

## Risks
- Real scale vs readable scale: positions are real, distances compressed; the UI must say so (copy in R5).
- Catalogue licence (share-alike) affects only the derived star dataset, not the app code: decide before shipping it.
