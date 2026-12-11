# She Fell From the Sky: visual bible v1

A true story in about 38 s (1080×1920, 30 fps). Every narrated or on-screen claim maps to `facts_v1.json` (F1–F7).
Sets, clothes, weather, the plane design and the rescue staging are illustration.

## Look (the "high graphics" upgrade over Shorts 1–2)
- **Plates:** native vertical Blender EEVEE plates at 1242×2208 (15% overscan for camera moves). They use volumetrics, god rays, bloom and AgX Punchy, with separate fg layers for parallax. Script: `tools/shorts/sets_jk.py`, `plates_jk.sh`.
- **Cast:** the same flat 2D cast language, now lit like the plate:
  - cel shadow on the side away from the key light
  - rim light in the key colour
  - ambient tint
  - soft contact shadow on the ground
- **Camera:** every shot moves (push-in, pan or tumble). Fg layers move 2–3× faster than bg layers. Fg layers get a slight blur (depth of field).
- **Finish on every frame:**
  - per-act grade (lift/gain/saturation)
  - bloom on highlights
  - vignette
  - fine animated grain (σ≈3)
- **Particles:**
  - rain, which streaks upward while she falls (she falls faster than the rain)
  - cloud puffs, debris, sparks, smoke, mist, light motes, fireflies, butterflies
- **Typography:** Inter (OFL).
  - Hook title: white Inter-Black with "10,000 FT" in yellow #FFD640.
  - Glass name tags: dark translucent panel with a yellow accent bar.
  - Karaoke captions at y≈1470: current word in a yellow box with dark text, at most 3 words per chunk.

## Palette per act
| Act | Lines | Key / ambient | Grade |
|---|---|---|---|
| Storm & fall | L0, L2–L4 | moon blue #9DB0E0, lightning #E9F2FF | cool, crushed blacks, high contrast |
| Cabin | L1b | warm tungsten #FFC98A | warm mids, soft |
| Dawn canopy | L5a | peach #FFC27A, mist | warm haze, lifted blacks |
| Jungle | L5b–L7 | gold shafts #FFE2A8, green fill | green-teal shadows, gold highlights |
| Rescue | L8 | lantern #FFB347, dusk sky | orange/teal |
| Today | L9–L10 | clean daylight #FFF4DD | bright, saturated greens |

## Cast
- **juliane:** 17, long blond-brown hair, cream dress.
- **maria:** her mother, bun, round glasses, blue.
- **hans:** father, memory inset only, sepia.
- **juliane_old:** today, grey long hair, glasses, olive cardigan.

## Shot list (t = narration timeline; anchors are words)
| # | Shot | Line | Plate(s) | Action / graphics |
|---|---|---|---|---|
| 1 | hook_fall | L0 | storm_dark/lit + seat_bg/fg | Seat row tumbling, Juliane strapped in, hair flying. Rain streaks upward, cloud puffs rush past, 2 lightning flickers. Altimeter HUD counts down. Title "SHE FELL / 10,000 FT", then "…AND SURVIVED" on *survived* |
| 2 | date | L1 → *Juliane* | storm_dark + plane_dark | Plane cruising, glass card "CHRISTMAS EVE · 1971". Route LIMA ●—✈—● PUCALLPA with the plane icon moving (F1) |
| 3 | cabin | L1 *Juliane* → end | cabin_bg + sprites + cabin_fg | Juliane (window) + mother, heads over the seat row. Tags "JULIANE KOEPCKE, 17" and "HER MOTHER". Windows flicker at the end |
| 4 | strike | L2 | storm + plane dark→lit | Fractal bolt hits the wing on *lightning*: white flash, shake, plates flip to lit |
| 5 | breakup | L3 | storm_lit + plane_lit split | Fuselage splits at mid. Halves drift and spin, fire glow, smoke, debris, sparks |
| 6 | fall | L4 | storm + seat row | Closer tumble, seat belt drawn, HUD to 0 |
| 7 | landing | L5 → *Alone* | canopy_dawn | Push-in to the empty seat row on a crown. Mist drifts, birds, fg depth blur |
| 8 | alone | *Alone* → L6 | jungle_bank_bg/fg | Small Juliane under huge trees. "ALONE" fades in wide-spaced. Light-shaft shimmer, motes |
| 9 | father | L6 | jungle_mid | Memory inset (sepia circle) with hans: "FOLLOW THE WATER." / "IT LEADS TO PEOPLE." (F4). Dotted arrow runs downstream along the stream marks |
| 10 | montage | L7 | jungle_bank, jungle_mid | Walk (bank) → wade (knee-deep, ripples) → swim (head above water). DAY counter 1→11 (F5) |
| 11 | rescue | L8 → *only* | river_dusk | Lantern and shelter. Two figures arrive on *rescued* (generic silhouettes, see not_used). Fireflies |
| 12 | survivor | *only* → L9 | river_dusk darkened | Card "THE ONLY SURVIVOR" + "Her mother did not survive." (F6) |
| 13 | protect | L9 | canopy_day | Aerial push over the river. "TODAY" pops on *Today*; green shield + leaf on *protects* (F7) |
| 14 | station | L10 → end | station_day | juliane_old at the lodge. Tag "JULIANE KOEPCKE (DILLER)" / "biologist · runs a rainforest research station" (F7). Butterflies. End card "COULD YOU SURVIVE / 11 DAYS?" |

## Audio (`audio_jk.py`)
- **Narrator:** Kokoro am_michael at 1.06.
- **Beds (original synthesised cues):** Z1 dread (fall/storm), Z4 tense (cabin), Z5 lonely (jungle), Z7 relief (rescue), Z6 warm (today).
- **SFX (synthesised):** rain, wind rush, thunder cracks synced to the bolt and flickers, cabin engine hum, debris/metal, jungle birds/insects/stream, lantern, shimmer on the cards.
- **Master:** duck the music under the voice. Two-pass loudnorm to −14 LUFS, TP ≤ −1.5 dBTP.

## QC
Stills contact sheet per shot at 70% of each shot. Check:
- no clipped heads, no text under the captions, nothing within 120 px of the bottom
- facts only from F1–F7
- loudness measured, not assumed
