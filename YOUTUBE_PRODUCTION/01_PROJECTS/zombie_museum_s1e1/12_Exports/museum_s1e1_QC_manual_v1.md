# QC manual checks v1: Zombie Outbreak S1E1 (museum)

Checked on `museum_s1e1_QC_contact_v1.jpg` (one frame per scene) and the shot stills made during the build.
Automated results are in `museum_s1e1_QC_v1.md` (all passed: clip durations, shot length <= 5 s, REAL stamps on
fact scenes, on-screen text from the JSON, choice holds, -14.2 LUFS / -1.5 dBTP, 153 caption cues).

| Check | Result | Where |
| --- | --- | --- |
| Red scarf in every hero shot | Pass | the scarf is drawn by the rig on every hero, incl. armour (S02, S29-S34, S41, S58, S61) |
| No gore; cut away from hits | Pass | S28 glass burst = shards only; S42 = shadow + one thud outside the door; no hits shown |
| Okafor limps | Pass | limp walk S06, S20, S28, S45; knee gives out S43; rubs knee S36 |
| HUD matches scene.hud | Pass | values per scene printed under each thumbnail; eases from previous values over 0.6 s; red pulse < 10% (S48 water 8, S56-S58 barricade 5/0) |
| HUD hidden where hud is null | Pass | S59-S62 |
| REAL stamp on fact scenes | Pass | S10, S15, S17, S30, S31, S40 |
| Choice scenes: A/B cards + 2 s silence | Pass | S14, S21, S44, S52 end on a 2 s card hold with ticking clock; music and narration silent |
| Re-hooks: music cut then stinger | Pass | S19, S37, S50, S59, S60 |
| No text in the bottom 15% | Pass | enforced in code (Overlay.text asserts y <= 918) |
| Day counter | Pass | top left, from scene.day |

## Known limits (honest notes)
- Character "voices" in the SFX lists (shout, groan, grunts, kids shouting, Priya cheers) are simple synthesised
  vocal sounds, not acted lines; "Priya cheers" is a bright chime.
- Some signage/labels on screen are props, not facts: MUSEUM CAFÉ, GIFT SHOP, EXIT, FRAGILE, FIRE SHUTTER,
  MEDIEVAL HALL, BISCUITS, RICE, I LOVE HISTORY (T-shirt from the JSON), receipt maths in S25 (300 ÷ 3 ÷ 30 ≈ 3,
  as the narration says), bar labels NO ARMOUR / ARMOUR and STEEL / OBSIDIAN on fact cards.
- "~3 NANOMETRES" in S40 comes from the JSON shot description (label), not the onscreen list.
- Runtime is 7:50 (narration is faster than the 9:03 estimate).
- The spec 720p review file (CRF 23) is 718 MB because of the film grain; a lighter copy is provided for viewing.
