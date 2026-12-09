# Visual Bible v2: Zombie Outbreak S1E3, "30 Days Trapped in a Shopping Mall (ANIMATED)"

Living document. Every visual decision for this episode lives here, down to pixel sizes and hex colours.
Workflow: **read → render test frames → look at them at 100% → write what is wrong in §12 → improve bible and code → repeat.**
A new version of this file (`_v2`, `_v3`…) is written after every review pass; old versions are never overwritten.

---

## 0. What went wrong in the castle episode (the reason this file exists)

Measured on `castle_s1e2_UPLOAD_1080p_v2.mp4`, frame at 452 s ("Day 15: alone"):

| Problem | Evidence | Rule that fixes it (section) |
|---|---|---|
| Half the frame is empty | top 520 px are a flat dark-blue gradient, no shapes | §3.2 detail density: no 240×240 px block may be featureless |
| Background is a repeating texture | same stone block shape ×40, no wear, no story objects | §5 environment "story props", §5.1 variation rules |
| Hero centred, static, wrong emotion | hero at x=960, expression "smile" while the line is about being alone | §4.6 expression per beat, §6 staging |
| No sense of time / place | nothing shows Day 15 (no clutter, no tally marks, no empty cans) | §5.3 "time props" escalate by day |
| Props are flat | lantern = 1 rounded rectangle, 1 fill colour | §7 props: min 3 tones + 1 highlight + 1 detail line |
| Character has no secondary detail | no hair, no clothing seams, no fold lines, no shoe detail, no contact shadow | §4.2 mandatory detail list |
| Text duplicated | "DAY 15" top-left AND centre | §9 one day label per shot |
| No foreground layer | nothing between camera and hero | §6.3 three depth layers in every wide shot |

---

## 1. Canvas, safe areas, technical

- Output 1920×1080, 24 fps, drawn at 2× (3840×2160) and downsampled with Lanczos. All pixel sizes below are **1080p pixels**.
- Text-safe: no text below y = 918 (bottom 15%: captions). Title-safe inset 60 px left/right, 40 px top.
- HUD lives in the top-right box x 1460–1880, y 50–180. Nothing important to the story is placed under it.
- Line art: outline colour `#1E1A2A` (never pure black). Outline width at character scale k=1: 5 px body, 4 px face features, 3 px clothing detail lines, 2 px texture lines.
- Grain 0.03, vignette 0.35 (night 0.5). Bloom only on light sources.

## 2. Colour script (whole episode)

| Act | Days | Mood | Ambient | Key light | Accent |
|---|---|---|---|---|---|
| 1 Normal → outbreak | 0–2 | bright, commercial | `#F2EEE6` | skylight `#FFF4DC` | store signs, saturated |
| 2 Settling in | 3–10 | warm, cosy-tense | `#D8CFC0` | emergency strip `#FFD9A0` | food-court orange `#FF8A3D` |
| 3 Power fails | 11–20 | dark, cold | `#3A4060` | torches `#FFE0A0`, moon `#9FB4FF` | zombie green rim `#6CF0A8` |
| 4 Escape | 21–30 | dawn hope | `#C8B8C8` → `#FFD8A8` | sunrise `#FFB070` | red scarf `#D7263D` pops |

Global palette rules:
- Hero's red scarf `#D7263D` is the most saturated red in every frame. No other large red area (signs use `#E5533D` or pink `#E84A8A` instead).
- Zombies: skin `#9DB59A` (lit) / `#6E8A70` (shade), clothes desaturated 40%, eyes `#E8F8D0` glow with a 6 px bloom.
- Skin tones (lit / shade / blush): hero `#F4EBDD / #D9C6AE / #F2B8A8`; Maya `#8D5A3B / #6E4329 / #A0604A`; Ray `#E8C4A6 / #C9A083 / #E89A88`; Leo `#C68A5C / #A26B42 / #D88A70`.

## 3. Detail density rules (the main fix)

### 3.1 Per-frame checklist (every rendered frame must pass)
1. **Three depth layers** in every wide and medium shot: foreground object (partly cropped by frame edge, 30–60% darker, slight blur 2 px), midground action, background with its own detail.
2. **At least 5 "story props"** visible in wide shots (§5.3), at least 2 in close shots.
3. **Light motivation**: every bright area has a visible source (lamp, window, sign, torch) or is clearly off-screen in that direction.
4. **Contact shadows** under every character and standing prop: ellipse, width = 1.1× footprint, height 0.18× width, colour `#000` at 35%, blur 6 px.
5. **No featureless block**: split the frame into a 8×4 grid of 240×270 px cells. Each cell must contain at least one edge, texture or object. Sky/ceiling cells count only if they contain clouds, beams, lights, signage, cables, stains or stars.
6. **Value structure**: subject is the brightest or highest-contrast area (squint test). Backgrounds sit 20–35% darker than the subject.

### 3.2 Texture vocabulary (2× canvas, so these read as fine detail at 1080p)
- Floor tiles: 120×120 px squares, grout 2 px `#00000022`, every 5th tile slightly different value (±4%), reflections of overhead lights as soft vertical streaks 40 px wide, 15% alpha.
- Walls: plaster noise 2–3% value, scuffs at 0–120 px above floor, posters with 1–2 torn corners.
- Glass shopfronts: base `#BFD8E0` 25% alpha, 2 diagonal highlight bands (8 px and 3 px), reflection of opposite store blurred 6 px at 12%.
- Metal: 3 tones + a sharp 2 px specular line.
- Fabric: fold lines (3 px, 25% darker), seam stitch dashes (4 px dash, 3 px gap) on hoodies/jackets.

## 4. Characters

### 4.0 Construction (all humans), at scale k = 1.0 (standing height ≈ 330 px; rig.py skeleton)
| Part | Size (px) | Notes |
|---|---|---|
| Head | ellipse 100 w × 94 h (radius 50×47) | eyes at hy−4, brows at hy−29, hair line must stay above hy−30 |
| Eyes | whites 34×40, iris 18 px, pupil 9 px, 2 highlights (6 px and 3 px, upper-left) | eyes sit at 52% of head height |
| Eyebrows | 30×7 px, tapered, colour = hair colour darkened 20% | carry most of the emotion (§4.6) |
| Nose | 10 px soft "C" line, 3 px, shade colour | new: castle had none |
| Ears | 18×26 px, inner line 2 px | visible on 3/4 view |
| Mouth | width 26–60 px by expression; inside `#5A2230`, tongue `#D46A6A`, teeth strip when open | |
| Neck | 26 px wide, 20 px tall, shade colour | |
| Torso | 96 w × 130 h, rounded rect r=26 | clothing drawn over it |
| Arms | tapered 30→22 px, length 150, elbow joint | hands: 4 fingers, 34 px palm |
| Legs | tapered 34→26 px, length 170, knee joint | shoes 56×24 px |
| Shading | 3-tone cel: lit, shade (key opposite side, 40% of form), rim 3 px | rim colour from scene key |

### 4.1 Hero "YOU" (the viewer's character)
- Role: everyday shopper who came in for a phone charger on Day 0.
- Hair: short messy, dark brown `#3B2A22`, 5 spiky tufts on top (each 18–30 px), 2 px highlight strand `#6B5040`.
- Clothes: grey hoodie `#8C93A0` (hood visible behind neck, drawstrings 2× 3 px with metal aglets), dark jeans `#334055` with seam lines and a back-pocket hint, white trainers `#F2F2F2` with grey sole line and 3 lace dashes.
- **Signature: red scarf `#D7263D`** knotted at the neck, one tail 60 px that reacts to motion (secondary animation, 2-frame lag). Must be visible in every shot of the hero.
- Accessories: shopping bag (Day 0–2), then a backpack `#3E5A4A` with a strap across the chest from Day 3. Phone in back pocket (corner sticks out 10 px).
- Progression (time shown on the body): Day 10+ hoodie sleeves pushed up; Day 15+ a plaster on the cheek (16×8 px `#E8C9A0`), stubble dots; Day 25+ scarf frayed at the end (3 notches).

### 4.2 Mandatory detail list (every human, every frame)
hair with tufts and a highlight · eyebrows · nose · ears (3/4 and side views) · 2-highlight eyes · clothing seams · at least 2 fold lines on torso and 1 per bent limb · pocket or zip · shoe sole line · contact shadow.

### 4.3 Maya, mall security guard (ally)
- Age ~40s, calm, practical. Navy uniform shirt `#2C3E66` with shoulder epaulettes and a yellow badge patch `#E8C440` (no real company logo), black trousers, radio on belt (24×40 px, antenna 18 px, red LED 3 px).
- Hair: black `#1A1414`, tight bun on top, 2 loose strands.
- Prop: big torch (flashlight) with a beam (§7). Keys on a ring (3 keys, 2 px lines) jangling on her belt.

### 4.4 Ray, food-court cook (ally)
- Age ~60, big friendly build (torso 1.25× wide). White cook's jacket `#F2EFE8` with double row of buttons (6 × 7 px), checked trousers (8 px checks, `#3A3A3A` on `#DDDDDD`), apron with stains.
- Hair: grey `#B8B8B8` sides, bald top with highlight, thick grey moustache 50×14 px.
- Prop: ladle or frying pan (his weapon and his tool).

### 4.5 Leo, teenage skater (ally)
- Age ~15, nervous and fast. Yellow T-shirt `#F2C230` with a simple lightning-bolt print (own design), open green checked overshirt `#3F7A4E`, black skinny jeans with ripped knee (white threads 2 px), red-and-white trainers.
- Hair: curly dark `#2A1A12`, 9 circular curls 16–22 px, headphones around neck (band 6 px, cups 24 px).
- Prop: skateboard (deck `#6A3FA0`, wheels `#E8E0C8`, 4 bolts).

### 4.6 Expressions (brows / eyes / mouth), used per story beat
| Expression | Brows | Eyes | Mouth | Extras |
|---|---|---|---|---|
| neutral | flat, 4 px above eye | open, pupils centre | small line 26 px | |
| fear | inner ends up 10 px, outer down | whites larger 1.2×, pupils 0.7× | open oval 30×22 | 2 sweat drops, body tremble ±2 px |
| determined | inner ends down 6 px | lower lids raised 4 px | flat line, corners down 3 px | |
| sad/lonely | inner ends up 6 px, eyes half-closed | pupils down 4 px | small downturned curve | shoulders drop 8 px, head tilt 6° |
| relief | brows up 6 px | eyes closed arcs | open smile 40 px | exhale puff lines |
| shock | brows up 14 px | pinpoint pupils 5 px | tall oval 24×40 | 3 "shock lines" around head |
| sly/idea | one brow up 10 px | half-lid | one-sided smile | lightbulb only if the script says "idea" |

**Rule:** the expression is chosen from the narration line of that shot, never left at default. A smile is only allowed on relief, joke or win lines.

### 4.7 Zombies
- Same construction as humans but posture: head forward 20 px, shoulders up, arms 30° forward, knees bent 10°.
- Skin as §2. Clothes are **mall shoppers and staff**: tracksuit, office shirt, cinema usher waistcoat, mall Santa is not used (too specific to the season).
- Details: torn sleeve edges (zig-zag, 6 px teeth), one missing shoe on 1 in 4, untucked shirts, lanyards. **No gore**: no blood, no wounds, no exposed bone. Mud/dust stains `#5A5040` 20% only.
- Eyes glow `#E8F8D0` with 6 px bloom; mouths open dark `#2A1A20`, no teeth detail.
- Crowd variety: 8 outfit templates × 3 body widths × 2 heights; never two identical neighbours.

## 5. Environments (all must pass §3.1)

Mall name: **"Harbour Point Shopping Centre"** (fictional). Store names are invented and generic (no real brands, no logos copied): "PhoneFix", "Bun & Bao", "Cinema 6", "Toy Planet", "SportZone", "Fresh Market", "BookNook", "Glow Pharmacy".

### 5.1 Variation rules
- No texture tile repeats without variation: every 3rd–5th element (tile, panel, light) changes value ±4% or has a defect (crack, stain, missing bulb).
- Every shopfront has: sign box (backlit, letters in Inter Display Black, 2 px inner glow), glass with reflections, 4–8 products visible inside, a door with handle, a floor mat.

### 5.2 Locations
| Key | Where | Fixed detail list |
|---|---|---|
| atrium | 2-storey main hall | glass skylight with 6×3 panes and steel ribs; escalators crossing (steps as 10 px stripes, glass side panels, black handrails); fountain with coin glints; planters with 3-tone leaves; balcony railing with 40 px glass panels; hanging banners "SALE" / "Summer"; directory board |
| foodcourt | food court | 5 counters with menus (4 lines of fake text as 3 px bars + prices); trays, napkin dispensers, 6 tables with chairs; drink fridge with bottles in rows (cap colours); kitchen pass with hanging ladles |
| cinema | Cinema 6 lobby & screen 3 | popcorn machine (glass box, kernels as 3 px dots), poster frames with invented film titles, carpet pattern (diamond 40 px), red seats rows, projector beam with dust |
| toystore | Toy Planet | shelves of boxes (colour blocks with window windows), plush rack, bikes, a giant teddy (story prop) |
| sports | SportZone | bats, helmets, bikes on wall racks, trampoline, mannequins (used as zombie decoys) |
| market | Fresh Market (supermarket) | aisles with shelves 5 levels, price tags 2 px, freezer cases with frost gradient, trolleys |
| service | back corridors & loading dock | pipes, cable trays, fire doors with push bars, roll-up shutter, pallets, fluorescent tubes (1 flickering) |
| roof | car-park roof / helipad | parked cars (simple 3-tone), painted bay lines, skyline of the town, sky with 3 cloud layers, sunrise gradient |
| security | security office | wall of CCTV monitors (12 screens, each a tiny live shot), desk with logbook, key cabinet, radio charger |

### 5.3 Time props (escalating, so every shot shows how long they've been there)
- Day 3+: sleeping bags and pillows from the bedding store in the security office.
- Day 5+: tally marks on a whiteboard (one per day, crossed every 5).
- Day 8+: shopping trolleys roped together as a barricade, mannequins pushed against glass.
- Day 12+ (power cut): torches, candles from the gift shop, emergency strip lights only.
- Day 15+: empty cans pyramid, rainwater buckets under the skylight.
- Day 20+: barricade gets bigger, hand-painted signs ("NO EXIT", "SAFE ZONE").
- Day 25+: escape map drawn on a big sheet, route in red marker.

## 6. Staging and camera

### 6.1 Rule of thirds
- Subject's eyes on a third line (x ≈ 640 or 1280, y ≈ 360). The centre is allowed only for symmetry shots (title, confrontations).
### 6.2 Shot grammar per narration beat
| Beat | Shot | Lens feel |
|---|---|---|
| establishing a place | wide, camera slowly dollying 2–4% | hero small (k 0.5–0.7) |
| a decision / emotion | medium close-up, k 1.6–2.2, slight push-in | face fills 20% of frame |
| threat | low angle on zombies or over-the-shoulder from behind hero | foreground silhouettes |
| fact (REAL stamp) | illustrated card inside the world (whiteboard, screen, poster) | stamp at y ≤ 690 |
| time passing | same framing, different props (§5.3) | cross-dissolve 8 frames |
### 6.3 Depth
- Foreground objects: cropped by the frame edge, darker and blurred, parallax speed 1.3× camera.
- Midground: 1.0×. Background: 0.6×. Sky: 0.2×.

## 7. Props (minimum 3 tones + highlight + detail line)
- Torch: body cylinder 3 tones, rubber grip rings (4 lines), glass lens with highlight, beam = soft cone 15% + core 30%, dust particles inside the beam.
- Radio: speaker grille dots, antenna with ball tip, LED.
- Shopping trolley: wire grid 2 px, 4 wheels, red handle (use `#E5533D`, not the scarf red).
- Food: cans (label band + rim ellipse), noodle cups, water bottles (cap + label + 1 highlight).

## 8. Animation
- Characters on twos (12 fps poses) on a 24 fps camera. Breathing: torso scale ±1.5% at 0.25 Hz. Blinks every 2–5 s (3 frames).
- Secondary motion: scarf tail, hair tufts, bag straps, keys: 2-frame lag, ±6° swing.
- Walk cycle 12 poses, contact shadow follows the feet.
- Zombie shamble: irregular 0.7–1.1 s cycle, head bob ±6 px, arm sway ±8°.

## 9. Text on screen
- One day label per shot, top-left (60, 50), Inter Display Black 72 px, white with 6 px dark stroke. No centre "DAY X" card unless the scene is a day-change title.
- Fact text inside the world (whiteboard/screen) or on a card; REAL stamp as before, stamp centre y ≤ 690.

## 10. Story-on-screen rule
For every narration line, the frame must **show** what the line says. Checklist per shot in the timed JSON: `shows` field = 1 sentence describing the visible action that matches the line. If nothing in the frame matches the line, the shot fails review.

## 11. Review loop
1. Render 4 style frames (atrium wide, food-court medium, power-cut night with torch, zombie crowd vs barricade).
2. View each at 100% crop (four 960×540 quarters) and full frame.
3. Score against §3.1 (6 checks) and §4.2 (11 items) and §10. Write each failure in §12 with frame, area, fix.
4. Fix code, bump bible version, repeat until 0 failures. Then the same loop on a 30 s test scene with motion.
5. Final: watch the finished episode as frames sampled every 2 s (contact sheets of 48 frames) and fix failures before delivery.

## 11b. Code map (where each part of this bible lives)
| Bible section | Code |
|---|---|
| §4 characters | `tools/museum2d/rig_mall.py` (`person`, `hair`, `ears`, `nose_cheeks`, `zface`, `limb2` folds) on top of `rig.py` skeleton/hands/face |
| §4.6 expressions | `rig.face` (+ new `sad`), `rig_mall.FACE_MAP` (`lonely`→sad, `sly`→determined) |
| §5 environments | `tools/museum2d/envs_mall.py`: `plate_atrium(day, night)`, `plate_foodcourt(day, night)`, `plate_entrance(day, night, zombies)` |
| §5.3 time props | `trolley`, `mannequin`, `tally_board`, `barricade(level)`, shutters (`shopfront(shutter=)`), cans pyramid & empty fridge (food court day ≥ 15), dead ceiling panel (day ≥ 12) |
| §7 props | `torch_prop` (beam + dust), `ladle` (styleframes_mall) |
| lighting actors into a plate | `styleframes_mall.compose`: actor layer × `anim.lightmap_array(plate light)`, FX layer on top un-darkened |

## 12. Review log

### Pass 1: character line-up (2026-12-09)
| # | Found | Fix (done) |
|---|---|---|
| 1 | Hair cap drawn after the face hid brows and the top of the eyes on 4 of 5 characters, so expressions were lost | hair moved up (cap centre hy−38, ry 16; tufts from hy−46), hair drawn **before** the face |
| 2 | All fold lines, highlights and zombie clothes rendered near-black | colour bug: `gfx.mix` returns 0–1 floats but `gfx.C` expects 0–255 → added `_mx()`/`_hex()` helpers; **rule: always pass hex strings to paint/flat** |
| 3 | Ray's side hair read as earmuffs | sides 7×15 px at hx±46 |
| 4 | Zombies stood upright and smiled | default zombie pose (lean 14°, head 10°, arms 66–78° forward, bent knees) + `zface` (sunken sockets, glowing eyes, brow ridge, slack mouth, no teeth/gore) |
| 5 | "sad" used the exhausted open mouth → read as shock | new `sad` expression in rig.face: inner brows up, eyes 0.7, downturned mouth |

### Pass 2: plates (atrium, food court, entrance)
| # | Found | Fix (done) |
|---|---|---|
| 6 | Hanging banners covered three store signs | banners 62 px wide, hung in the gaps between stores |
| 7 | Upper stores drew 3 shelves into a 200 px tall store → goods leaked under the balcony | shelf count fits the store height |
| 8 | All store interiors identical white | interior tinted 8% with the sign colour |
| 9 | Night entrance: upper glass featureless (fails §3.1-5), barricade unreadable, too dark | skyline with lit windows, car park + cars + bay lines + puddle glow, tape X from day 4, planks from day 8, tables on their side as shields, solid trolleys, ambient raised to #5A6084, tally board 1.15× |
| 10 | Mannequin base crashed when rotated | base drawn as polygon |

### Pass 3: style frames SF1–SF4
| # | Frame | Found | Fix (done) |
|---|---|---|---|
| 11 | SF1 | Maya's radio arm covered her face; hero stood on the fountain rim | arm to the side of the head (150°), hero moved to x 590 |
| 12 | SF2 | Ray raised his ladle like a weapon on a sad beat; hero waved instead of pointing at the cans | **angle rule: positive arm angle = toward screen-right**; hero armR 95° at the cans, Ray holds the ladle down, head tilted |
| 13 | SF3 | Zombies behind glass were a jumble; glow eyes 180 px above the real heads | zombies 1.45–1.6× behind the glass under a 50% outside-dark layer; eye glows placed from the returned head joint; hands flat on the glass; arms kept inside the door frames |
| 14 | SF2/SF4 | Leo's arms crossed awkwardly | relaxed poses |

**Result after pass 3:** all four frames pass §3.1 (depth layers, ≥5 story props in wides, motivated light, contact shadows, no empty cells, subject readable), §4.2 detail list and §10 (each frame shows its beat).

### Open items from pass 3: status
- Secondary motion (§8): **done**. Scarf tail sway in rig_mall (`sway`, ±14 px × scale, driven by `wobble` + movement).
- Walk/shamble cycles: **done**. `act_mall.py` drives rig_mall through act.py's motion system; zombies are mirrored per facing (arms reach the way they walk).
- Remaining locations: **done** (pass 4 below). The sports store was dropped: no scene in script v2 uses it.

### Pass 4: eleven new location plates (2026-12-09)
Built in envs_mall.py: security office (12 CCTV monitors, map with the roof circled, red route from day 25, whiteboard tally, key cabinet, steel door, desk with logbook/radio/mug, sleeping bags from day 4, dead screens from day 12), upper corridor (one-point perspective, 6 named stores, shutters half down from day 12, red floor arrows from day 10, glow sticks from day 12), Fresh Market aisle (5-level shelves, 14 tins per level with labels and price tags, emptying by day 10/16, freezer end, torn boxes from day 16), service corridor (pipes, fire doors, pallets, loading-dock shutter), car-park ramp (night/dawn, abandoned cars, painted arrows), roof (day/rain/night/dawn sky, town skyline with lit windows, AC units, hatch, buckets + paddling pool, yellow H, helicopter), cinema lobby (4 invented film posters, popcorn machine with kernels, diamond carpet, SCREEN 3 doorway) and screen 3 (tiered seats, aisle lights, projector haze), Toy Planet (4 shelf bays of boxed toys, RC-car wall, bikes, giant teddy), washroom (tiles, mirror, sink, hand dryer), helicopter cabin (seats with belts, headsets, round window onto the town and the H).

| # | Found | Fix (done) |
|---|---|---|
| 15 | Corridor (day): ceiling light bloom blew out the vanishing point to white | light strips blur 6 / alpha 0.35, plate bloom threshold 0.92 |
| 16 | Corridor (night) unreadable | ambient #5A6084, green glow-stick light pool |
| 17 | Ramp: black wedges beside the ramp below the horizon | distant car-park deck + skyline fill behind the ramp walls; sun glow smaller |
| 18 | Cinema lobby: SCREEN 3 doorway covered the 4th poster | doorway moved to x 1260–1380, posters re-spaced |
| 19 | Helicopter window: square sky corners outside the round frame | sky, sun and town drawn inside the ellipse only |

### Pass 5: whole-episode stills (one frame per shot, 241 shots)
| # | Found | Fix (done) |
|---|---|---|
| 20 | Characters in all night scenes nearly black (atrium, corridor, cinema, ramp) → fails §3.1 "subject readable" | night actor ambient lifted 45% toward #A8B0D8 (`_lift` in mall_common) |
| 21 | Food court day 16+: actors darker than the bright plate | matched actor light #B0ACC0 |
| 22 | S09 character cards showed the name twice (caption + card) | card shows the portrait only; the caption carries the name |
| 23 | S11 "DAY 30" caption appeared over the atrium before the phone was readable | caption only on the phone close-up |
| 24 | S12 REAL stamp covered the thermometer | stamp moved to the panel's top-left (y 330 ≤ 690) |
| 25 | S29 four tally marks too small to read | second shot is a whiteboard close-up (3×) over the softened office |
| 26 | S77 mirror covered Leo's head | mirror held at chest height, flash ray from there |
| 27 | S84 Ray stood in front of the four bowls (the beat is "his bowl is the smallest") | Ray moved right, bowls clear |
| 28 | S105 passengers sat below the helicopter seats | sit line y 700, scale 1.3 |
| 29 | End screen had a 0 s hold (script v2 left pause at 0) | 20 s end-screen hold in timing (same as castle) → timed_v2, runtime 14:46 |

### Pass 6: watch of REVIEW_720p_v1 (one frame every 2 s, 443 frames, 13 contact sheets)
Automated QC on v1: 0 fails, mix −14.1 LUFS / −1.5 dBTP, 885.8 s, 245 caption cues.

| # | Found (time) | Fix |
|---|---|---|
| 30 | S50 blackout (7:00): 8 s of near-black, the torch beam showed only faint lines | beam lights a shop shutter whose slats fade with distance from the beam; the shutter rattles at 1.2–2.2 s; a tap drips at the left; heartbeat pulse at the frame edges (matches the narration: tap, shutter, heartbeat) |
| 31 | S63 choice (8:43): the extra timed part pushed in and cropped card B; S23/S97 had the same rule | extra parts of a choice scene reuse the settled two-card layout (never cropped) |
| 32 | S22 roof in the rain (3:03): empty plate, yet the line is "Leo points up" | Leo added, pointing up into the rain |
| 33 | S77 (10:33): second shot was an empty sky for 4.5 s | Leo from behind with the mirror raised and the flash glinting, push-in |
| 34 | S87 ramp (11:47): empty dark ramp for 3.7 s | hero (torch) and Leo at the foot of the ramp, looking up at the blocked lanes |

Accepted as they are (checked in motion):
- S15/S16 monitor close-ups have no actor: the narration describes the screens, and the screens carry it.
- S27 town crowds are small but read as moving crowds at 1080p; the hero's back shot follows.
- S73 crack on black reads as glass splitting (white branching lines, sound carries it); 4.8 s, kept.
- S59 phone on black (Day 15): a short dark beat after the dead monitors; kept.
- S107 end screen: the empty frame and red bar are deliberate slots for YouTube end-screen elements (20 s).

Re-cut scenes rendered as _v2 (S22, S23, S50, S63, S77, S87, S97); v1 files kept. New picture → mall_picture_v2, review → REVIEW_720p_v2.

### Pass 7: owner note "first 10 seconds not look good" (on REVIEW v2)
| # | Found | Fix |
|---|---|---|
| 35 | S01/S02 hook: zombies were flat grey circles with a dash mouth and rake hands; one huge see-through tape X over the frame; murky; S02 faces floated on pure black; no survivors until 16 s | New `glass_wall` FX: full rig zombies (clothes, open mouths, glowing eyes) in two ranks pressed on the glass, palms up; glass tint, diagonal reflections, palm smudges, thin opaque tape X per pane, steel door frames. S01_1a close-up through glass (+"300"); S01_1b the four survivors from behind facing the barricade; S02_1a crack grows on the glass over the zombies (shake); S02_1b reverse shot through the cracked glass: four frightened faces, dark palms on the glass. Rendered S01_v2/S02_v2 → REVIEW_720p_v3. |

