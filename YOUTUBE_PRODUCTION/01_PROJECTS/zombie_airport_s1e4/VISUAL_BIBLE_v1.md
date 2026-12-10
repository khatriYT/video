# Visual Bible v1: Zombie Outbreak S1E4, "30 Days Trapped in an Airport"

Read this first. It applies to every frame. All sizes are at 1920×1080 (k = 1 means a person about 330 px tall).
The engine is the same as S1E3 (gfx Canvas, 2× supersample, numpy + Pillow): `rig_mall.person`, `act_mall.actor`, and plates from `envs_airport.py`.
Lessons carried over from the mall review passes (S1E3 bible v4, fixes 1–35) are marked ★.

## 1. Story on screen: rules
1. Every shot shows who, where and what changes. No empty plate holds for more than 2 s unless the narration describes the place itself.★
2. A character must appear in the first 4 s of the episode (hook).★
3. Zombies in close-ups are full rig bodies (clothes, sockets, glowing eyes), never flat discs.★
4. Night scenes: actor ambient is lifted 45 % toward #A8B0D8 so faces stay readable (`_lift`).★
5. Choice scenes: two cards with a pictogram each, and a 2 s hold. Extra timed parts never crop a card.★
6. Fact scenes: a cream card panel with a drawn diagram, the REAL stamp at y ≤ 690, and a big number or word at y = 150.
7. No text below y = 918. The HUD sits top-right (water / food / barricade), with DAY n at top-left.
8. No gore. Grabbing and lunging are fine; no bites, blood or wounds.
9. The hero always wears the red scarf (#D7263D).

## 2. Palette
| use | hex |
|---|---|
| terminal day ambient | #D4D8DE, key #FFF6E0 from the skylights |
| terminal night | #3A4262 ambient, moon/apron floodlight #9FB4FF |
| apron day sky | #7FB4E8 → #D8E8F4; tarmac #6E7278 → #4E5258; runway paint #F4F2EA |
| apron dawn | #5A5A9A → #E8A0A8 → #FFC890; sun #FFE8B0 |
| airline livery (fictional "Kestrel Air") | fuselage #F2F2F0, belly #C8CCD4, tail #1E5AA8 with a white bird mark, cheatline #E5533D |
| hi-vis | #F2782A + silver bands #D8DCE0 |
| fire engines | #E8C430 body, #2A2A30 tyres, #D7263D beacons |
| signal lamp beam | steady green #5CFF8A, red #FF4A4A |
| zombie skin | #9DB59A; eyes glow #C8FF6A |

## 3. Characters (rig_mall, k = 1 ≈ 330 px)
- **Hero (you):** grey hoodie #8C93A0, kangaroo pocket, drawstrings, red scarf with the tail swaying, jeans #334055, white trainers, green backpack (from day 3). Plaster on the cheek from day 15.
- **Captain Ines Duarte (50s):** skin #C08A64, grey bun #A8A8B0. White pilot shirt #F4F4F0 with placket, black tie, gold wings on the left chest, blue pen in the pocket, ID badge on a blue lanyard. Black epaulettes with **4 gold stripes** each. Navy trousers #1E2436, black shoes. Calm posture, often pointing or drawing plans.
- **Omar (30s):** skin #6B4430, close crop with a line-up, short beard and moustache #141012. Orange hi-vis vest with two silver bands over a navy work shirt, radio clipped left, **yellow ear defenders round the neck** (red cups). Cargo trousers #3A4050, brown work boots. Body width ×1.12. Jokey; drives things.
- **Zoe (11):** k ≈ 0.8 of the adults. Skin #A86E48, two puff bunches with yellow bobbles. Purple raincoat #7A4AB4 with hood, yellow toggles and two pockets. Blue lanyard with a clear **UNACCOMPANIED MINOR pouch** (blue card). Jeans, white trainers with pink soles. Writes **27** on her hand (day 7, again day 28).
- **Zombies:** 8 outfit templates (tracksuit, office, usher, hoodie, cardigan, polo, lanyard, jacket). Head forward, arms reaching, knees bent, one shoe missing on 1 in 4.

## 4. Places (envs_airport.py)
Each plate has 3 depth layers, a visible light source, and no featureless 240×270 cell.
1. **Departures hall** (`plate_departures(night, board)`): ceiling with long skylight strips and white steel trusses. Big departures board at the centre (x 560–1360, y 120–420), 8 rows of fictional destinations, each with a status ON TIME / DELAYED / CANCELLED in red. 6 numbered check-in desks with belts and screens, rope queue posts, luggage trolleys. Back windows with a plane tail. Floor tiles in perspective.
2. **Gate 14 lounge** (`plate_gate(day, sky, ...)`, the main camp): a full-width window (y 60–700) onto the apron, with a parked plane nose at the gate, the jet bridge, a far runway, the control tower on the right and the sky by time of day. The gate desk carries a "14" sign and a dot-matrix screen. Rows of black seats. Camp props: coats and blankets (day 1+), a barricade of seats and suitcases (day 9+), tally marks on the glass (day 9+, one per day), a crack (19+), smashed window and debris (22+).
3. **Apron / runway** (`plate_apron(kind, view)`): views are gate2 (plane with stairs), runway (big 27 painted, carts plus fuel truck across it), clear, or tower (tower close). Sky kinds: day, evening, night, dawn. Terminal on the left, tower on the right, grass verge with edge lights.
4. **Baggage hall** (`plate_baggage(lit)`): carousels, a conveyor belt diagonal, rubber flaps, suitcases of 6 colours, a tug with 3 carts, pipes and cable trays overhead, yellow/black hazard paint. When lit it is ARRIVALS (day 0); dark is torchlight.
5. **Ops room** (`plate_ops(day, night)`): the mall security room re-dressed. The map shows the airfield (runway, terminal, tower, fire station). The red route appears from day 21, the whiteboard tally from day 4.
6. **Tower cab** (`plate_tower(kind)`): windows on all sides showing the airfield below, consoles with radar screens, and the signal lamp on its hook (a pistol grip with a big lens). Kinds: night or dawn.
7. **Cockpit** (`plate_cockpit()`): windscreen with the apron outside, glareshield, 6 screens, overhead panel full of switches, two yokes, two seats, a coffee cup.
8. **Catering freezer** (`plate_catering(dark)`): stacked foil trays on rack trolleys, frost, door strips.
9. **Fire station** (`plate_firestation()`): two yellow fire engines, a key board, hoses, open doors onto the runway.
10. **Duty free** (`plate_dutyfree()`): bright shelves of bottles, chocolate and perfume.
11. **Cabin** (`plate_cabin()`): seats, overhead bins, an oval window with the sea and sunrise.

Reused from S1E3: food court, washroom, corridor (night with glow sticks), service tunnel.

## 5. Shot rules
- Max shot 4.8 s. Cameras push in 5–8 %. Action shots shake 2 px.
- Close-ups of hands and objects for key beats: the ORD tag, 27 on the hand, the orange box, the green beam.
- The hook opens on the glass close-up with full-body zombies (★ fix 35), then a reverse shot of the four survivors in the first 8 s.

## 6. Review log
(Passes are added below as the episode is rendered and watched.)

### Pass 1: stills, all 106 scenes (before the full render)
- S02a too dark → plate ap_run_n (lit runway at night). S14b crop cut the "14" sign → camera reframed. S20 REAL stamp covered the title → stamp moved to (480, 280). S87b tower cab cropped → camera lowered. S03b reframed.

### Pass 2: full watch of upload v1 (frames every 3 s, hook at 1 fps)
- Hook OK: 400 dead at the glass by 0:01, the four survivors by 0:03, runway 27 by 0:09.
- **S12a (1:36)**: the emergency alert lines ran past the phone screen ("TAY WHERE YOU AR"). Fixed: 4 shorter lines at a smaller size ("STAY WHERE / YOU ARE. / RESCUE FLIGHTS / START DAY 30"). Re-rendered as S12 v2.
- Audio: upload v1 measured −14.2 LUFS and −0.9 dBTP after AAC (spec ≤ −1). Fixed with a −0.4 dB trim on export: −14.6 LUFS, −1.3 dBTP.
- Every other shot checked: no missing art, no text below y 918, the hero's red scarf is in every shot, no gore, the fact cards show REAL stamps, the choice cards hold.
- Final cut = upload v3 (S12 fix + audio trim).
