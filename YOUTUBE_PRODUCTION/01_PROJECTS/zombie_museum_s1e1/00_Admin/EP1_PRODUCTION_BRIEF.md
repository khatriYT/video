# Production brief: EP1 "Ice Age: 30 Days With One Fire (ANIMATED)"

Channel: Decoded Ancestors (series "30 Days as an Ancestor", episode 1)
Script: v2 (approved by the channel owner by handing over this brief)
Files that come with this brief:

| File | What it is |
| --- | --- |
| `EP1_PRODUCTION_BRIEF.md` | This file: the style, rules, build steps and deliverables |
| `ep1_scenes.json` | Source of truth: 71 scenes, 172 shots, narration, HUD values, on-screen text, SFX, music cues, sources |
| `EP1_NARRATION_SCRIPT.md` | Clean voice-over script for text-to-speech and review |

---

## 0. Instructions for Claude Code (read first)

You are producing an original 2D animated episode from `ep1_scenes.json`. Work in this order and stop where marked.

1. Read this brief and `ep1_scenes.json` in full.
2. Check what the machine has (Python, FFmpeg, Blender, fonts, GPU). Install nothing, buy nothing and accept no paid terms without asking the owner.
3. Ask the owner which voice to use for narration (the previous episodes used a synthetic voice). Do not pick a paid service yourself.
4. Build the style frames first (section 9, step 2). **Show them to the owner and wait for approval before full animation.**
5. Animate scene by scene, caching each rendered scene so a machine reset does not lose finished work.
6. Assemble the cut, then run QC (section 11).
7. Deliver a 720p review cut. **Stop at the final-video gate.** Do not render the final master or upload anything until the owner approves.

### Ground rules (from the owner)

1. Do not invent research, statistics, tools, API access or finished actions. Every fact on screen is already sourced in `ep1_scenes.json` → `sources`. Do not add new facts.
2. Never pretend a tool or permission exists. Never expose keys or secrets.
3. Ask before installing software, buying credits, accepting paid terms or changing important settings.
4. Ask before any destructive file operation. Use versioned filenames. Never overwrite approved or final assets.
5. Original work only: no copied footage, characters, music, fonts without licences, or another channel's assets or premises.
6. Approval gates: topic ✓, script ✓, **final video ✗ (open)**.

---

## 1. Packaging

**Title (use this):** `Ice Age: 30 Days With One Fire (ANIMATED)`

Back-up titles if CTR is under 4% after 7 days:
- `Ice Age: Survive 30 Days Without Making Fire (ANIMATED)`
- `Ice Age: You Have 30 Days and Only One Fire (ANIMATED)`

What changed from v1: the thumbnail text no longer repeats the title. The title gives the setup ("one fire"); the thumbnail adds new information (how close it is to dying, what is watching, where you live).

---

## 2. Thumbnails (3 versions for YouTube Test & Compare)

Canvas 1280×720 px, sRGB, PNG. Same layout every episode of the series.

**Fixed layout (all versions):**

| Element | Position (x, y, w, h in px) | Spec |
| --- | --- | --- |
| Safe area | 70 px margin on every side | Nothing important outside it (mobile crops edges) |
| Scene art | full canvas | Hero and threat sit in the left 60% |
| Main text | x 760, y 70, w 450, h 260 | 2–3 words max, Anton or Bebas Neue (both free, OFL), 130–170 px, white fill, 12 px black stroke, soft drop shadow; danger word in ember red-orange `#FF5A1F` |
| "30 DAYS" badge | x 70, y 600, w 260, h 80 | Black rounded box `#0B0B0B` at 90%, white text 56 px |
| Bottom right | x 1050–1280, y 620–720 | Leave empty (YouTube puts the video length here) |

| Version | Text | Tests | Scene |
| --- | --- | --- | --- |
| A | **3% LEFT** | Scarcity | Extreme close-up of the hero's face lit from below by one ember cupped in his hands; blizzard in deep blue behind; the HUD FIRE meter (section 5) drawn large next to the text, almost empty and red |
| B | IT'S **WATCHING** | Threat | Hero hugging the wolf pup at a small fire inside the bone hut; two glowing yellow cat eyes in the dark doorway (eyes only, no full lion) |
| C | HOUSE OF **BONES** | Curiosity | Wide shot of the mammoth-bone dome glowing orange from inside on an empty snowy plain at blue dusk; tiny hero at the door |

**How to make them:** render the art from the episode's own character and environment assets at 2× (2560×1440) with the full lighting stack (section 3), then scale down and add text. If the code-drawn art looks flat next to the style rules, tell the owner and give them these image-generator prompts (art without text, then add text using the layout above):

- A: `Detailed 2D cartoon illustration, expressive stickman with round cream head, big frightened eyes with highlights, eyebrows, fur hide cloak and red scarf, cupping one glowing ember in both hands, face lit warm orange from below, heavy blizzard in deep blue behind, mammoth-bone hut silhouette, rim light, high contrast, saturated, bold clean outlines, empty space top right, no text, 16:9`
- B: `Detailed 2D cartoon illustration, inside an Ice Age hut built from mammoth skulls, jawbones and tusks, small campfire, worried stickman in fur cloak and red scarf hugging a grey wolf pup, two large glowing yellow cat eyes in the dark doorway, warm firelight against cold blue shadows, high contrast, saturated, bold clean outlines, empty space top right, no text, 16:9`
- C: `Detailed 2D cartoon illustration, wide shot of a dome hut made of mammoth bones and tusks glowing orange from inside, alone on an endless snowy plain at blue dusk, small stickman in fur cloak and red scarf at the entrance, light snowfall, dramatic sky, high contrast, saturated, bold clean outlines, empty space top right, no text, 16:9`

**Check:** scale each to 320×180. The words must be readable and the emotion clear within 1 second. If not, cut a word or zoom in.

---

## 3. Visual style bible

Owner's direction: **2D stickman animation, colourful and detailed**: faces, eyes, hands, fingers, clothes, good lighting, consistent characters. Earlier code-drawn stickmen were rejected as **too flat**, so every frame must meet the "not flat" rules below.

### Palette

| Use | Hex |
| --- | --- |
| Night sky / deep shadow | `#0E1A33` |
| Cold mid-shadow | `#3A5A8C` |
| Snow highlight | `#DDE8F5` |
| Ember orange (key light) | `#FF7A1A` |
| Fire yellow (hot core) | `#FFC94A` |
| Hero scarf red | `#D7263D` |
| Hide / leather | `#8A5A3C` |
| Mammoth bone ivory | `#E9DFC7` |
| UI black | `#0B0B0B` |

Rule: warm light (fire) against cold surroundings (snow/night) in almost every shot. Colour tells the story: the warmer the frame, the safer the hero.

### "Not flat" rules (every shot)

1. **Shading:** at least 3 tones per shape (base, shadow, highlight) plus a coloured **rim light** from the strongest light source.
2. **Outlines:** 4–6 px at 1080p, dark blue-brown `#1B1420`, not pure black; thinner on background objects.
3. **Depth:** backgrounds in 3–5 parallax layers with atmospheric haze (far layers bluer and lighter).
4. **Texture:** subtle paper/grain texture at 3–6% opacity over the whole frame; snow has sparkle highlights.
5. **Particles:** falling snow, breath clouds in the cold, rising embers and sparks near fire, drifting smoke.
6. **Light:** fire light flickers (brightness ±8%, 6–10 Hz noise) and casts a warm gradient on nearby characters and bones.
7. **Motion:** something moves in every frame: camera drift, wind, particles, or a character's idle breathing.

### Characters

| Character | Design | Notes |
| --- | --- | --- |
| **Hero ("you")** | Stickman proportions but with volume: round cream head `#F4EBDD`, large expressive eyes with two highlights, eyebrows, small nose line, simple mouth; thick tapered limbs; hands with 4 fingers that can grip, point and cup. Fur hide cloak with stitched edges, leather belt, **red scarf** (series signature: never remove it). | Rig with at least 8 expressions: neutral, fear, wide-eyed shock, determination, exhausted, relief/joy, wince (pain), deadpan (comic). Blink every 2–5 s. |
| **Hero outfit B** | From **S39 (Day 13) onward**: fitted two-layer clothes (tight inner shirt visible at the neck and cuffs, leggings, grass-stuffed boots) under the cloak, scarf kept. | Continuity: never show outfit A after S39. |
| **Wolf pup** | Small grey pup, big ears, fluffy tail, expressive eyebrows. | Normal from S01–S53; **visibly thinner S54–S56**; recovered from S57. In the hook (Day 19 scenes) it is slightly thin. |
| **Cave lion** | Only eyes, shadow, silhouette or paw prints in this episode. Pale, maneless big cat silhouette on the fact card. | Full reveal is saved for Episode 2. |
| **Band** | 5–7 stickmen in hides with spears and packs, varied heights and hairstyles, one scout with a feather headband. | Silhouettes in flashbacks, full colour on Day 30. |

### Environments (build once, reuse)

| Environment | States needed |
| --- | --- |
| Frozen river | Day, ice crack, hole with black water |
| Bone hut exterior (skull base, stacked jawbones, arched tusks, hides) | Damaged (hides torn), repaired, glowing at night, snowed-in (Day 20–22), lion prints circling, human footprints at door |
| Bone hut interior with hearth | Fire levels: coals / small / roaring / doused-to-ember; storm leaking in |
| Open steppe | Day, dusk, night, blizzard; nothing taller than knee-high grass |
| Ridge above camp | Dawn with distant smoke; night with signal fire |
| Fact-card backdrop | Parchment-on-dark panel for diagrams and maps |

---

## 4. Animation and editing rules (retention)

- **No shot longer than 5 s.** Each scene's audio is split across its `shots` list; re-time to the real narration.
- **Every shot has motion**: a camera move (slow push, drift, crane) or a character action. No frozen frames.
- The opening shot **S01** and the ember shot in **S49** must be the same framing (a match-cut callback). Build S01 to be reused.
- **Choice scenes** (`type: "choice"`): two option cards slide in from left and right, a ticking clock sound plays, and the cards **hold for `pause_after_s` (2 s) in silence** before the next scene; the chosen card flashes at the start of the next scene.
- **Rehook scenes** (`type: "rehook"`): cut the music to silence for the first beat, then a stinger.
- **Fact scenes** (`type: "fact"`): show the "REAL" stamp (section 6) within the first 0.5 s.
- Transitions: hard cuts by default; quick whip-pans between days; one soft dissolve only for the Day 30 pull-out.
- Day changes: the day counter ticks with a "clack" sound.

---

## 5. HUD (survival meters)

Shown in all scenes with a non-null `hud`; hidden in the outro.

| Element | Position (1920×1080) | Spec |
| --- | --- | --- |
| Day counter | top-left, x 60, y 50 | "DAY 19" in Anton 64 px, white with 6 px dark stroke; flips like a counter when the day changes |
| Meters | top-right, x 1480–1860, y 50–200 | Three horizontal bars with icons: 🔥 FIRE (orange), ❄ WARMTH (light blue), 🍖 FOOD (green-yellow). Draw the icons as simple vector shapes, not emoji glyphs. 340×28 px each, 14 px gap |
| Values | from `scene.hud` (0–100) | Animate changes over 0.6 s with ease-out; below 10% the bar turns red and pulses at heart rate |

---

## 6. Cards and graphics

- **Rules card** (S05): a dark panel with 4 slots appearing one by one; slot 4 stamped with a red X.
- **REAL stamp:** a rotated red rubber-stamp box with the word "REAL", stamped in with a short scale bounce and a "thud".
- **STORY tag** (outro): the same stamp style in blue, with the word "STORY".
- **Choice cards:** two rounded panels, 760×420 px each, letters A/B in circles, a small illustration on each, labels from `onscreen`.
- **Title sting** (S08): "ICE AGE · 30 DAYS · ONE FIRE" in series font with ember particles, 2 s.
- **On-screen text** from each scene's `onscreen` list: big, short, on screen ≥1.2 s, never in the bottom 15% (captions go there).

---

## 7. Audio

- **Narration:** from `EP1_NARRATION_SCRIPT.md`, one audio file per scene (`S01.wav`…`S71.wav`) so scenes can be re-timed. Use a synthetic voice approved by the owner, and keep the disclosure in the description. Calm, close, second person; slightly faster in danger beats, slower in the ember scenes (S48–S53).
- **Music:** cues M1–M9 in `music` fields (M1 tension drone, M2 cold travel, M3 urgency pulse, M4 wonder, M5 lonely, M6 triumph small, M7 calm, M8 dread, M9 hope build/swell). Use original music, or royalty-free tracks whose licence allows YouTube monetisation; record each track and its licence in `MUSIC_LICENSES.md`. Ask before using any paid library.
- **SFX:** from each scene's `sfx`. Fire crackle bed under every interior scene.
- **Mix:** narration −16 to −14 dB average; music ducked 10–12 dB under speech; final loudness **−14 LUFS integrated, true peak ≤ −1 dBTP**.

---

## 8. Technical specs

| Item | Value |
| --- | --- |
| Master | 1920×1080, 24 fps, H.264 High, CRF 18, yuv420p, AAC 48 kHz 192 kbps |
| Review cut | 1280×720, same frame rate, CRF 23, encoder preset veryfast |
| Runtime | about 9:30 (estimated 9:28 including the 20 s end screen); final timing follows the narration audio |
| Captions | `EP1_v1.srt` built from the narration text and audio timings |
| Chapters | written from actual scene start times (chapter = `scene.chapter`) |

---

## 9. Suggested build plan

1. **Pipeline:** a Python 2D vector renderer (e.g. skia-python or pycairo) with jointed, rigged characters and layered environments, assembled with FFmpeg. Blender Grease Pencil is also fine if it is already installed. Choose one, say which, and ask before installing anything.
2. **Style frames (gate):** render 4 stills at 1080p: S01 (ember close-up), S19 (bone hut build), S40 (halfway, outfit B, snow), S67 (band around the fire). Send them to the owner. **Wait for approval.**
3. **Assets:** hero rig (outfit A and B, 8 expressions, hand poses), pup rig (normal/thin), band, environments and states, HUD, cards.
4. **Narration:** generate per-scene audio, measure each duration, and write it back into a timing file (do not edit `ep1_scenes.json` in place; save `ep1_scenes_timed_v1.json`).
5. **Animate** scene by scene; cache renders as `renders/S##_v1.mp4`; re-render only changed scenes.
6. **Assemble** with music, SFX and captions; run QC; export the 720p review cut.
7. Commit code, timing files and docs to the repo; keep large frame folders out of git.

---

## 10. Deliverables and file names

Folder: `YOUTUBE_PRODUCTION/01_PROJECTS/ep1_ice_age_one_fire/`

| File | Path |
| --- | --- |
| Style frames | `07_StyleFrames/ep1_styleframe_S01_v1.png` (…S19, S40, S67) |
| Review cut | `12_Exports/ep1_ice_age_one_fire_review_720p_v1.mp4` |
| Master (after approval only) | `12_Exports/ep1_ice_age_one_fire_master_1080p_v1.mp4` |
| Captions | `12_Exports/ep1_ice_age_one_fire_v1.srt` |
| Chapters | `12_Exports/ep1_chapters_v1.txt` |
| Thumbnails | `13_Thumbnails/ep1_thumb_A_3pct_v1.png`, `ep1_thumb_B_watching_v1.png`, `ep1_thumb_C_bones_v1.png` |
| QC sheet | `12_Exports/ep1_qc_contactsheet_v1.png` (one frame per scene) |
| Music licences | `14_Delivery/MUSIC_LICENSES.md` |

A new version gets `_v2`, `_v3`… Never overwrite an earlier version.

---

## 11. QC checklist (run before showing the owner)

- [ ] Runtime is within ±30 s of the narration total plus the end screen; no gaps or overlaps between scenes
- [ ] No shot is held longer than 5 s, and every shot has motion
- [ ] The first 5 seconds show the ember, "DAY 19" and the FIRE meter at 3%
- [ ] Every choice scene holds 2 s of silence on the cards
- [ ] Each fact scene shows the REAL stamp, and its narration matches `sources`
- [ ] Continuity: red scarf always on; outfit B from S39; thin pup S54–S56; hut damage states follow the story
- [ ] S49 matches the S01 framing exactly
- [ ] HUD values match `scene.hud`; the HUD is hidden in the outro
- [ ] No text or faces outside the safe margins; no on-screen text in the bottom 15%
- [ ] Captions are in sync (spot-check 5 scenes)
- [ ] Loudness −14 LUFS ±1, true peak ≤ −1 dBTP
- [ ] Contact sheet reviewed for flat-looking frames (missing rim light, shading or texture)
- [ ] Nothing copied from another channel; all music licences recorded

---

## 12. Upload kit (for the owner; Claude Code does not upload)

**Description:**

```
Your fire stones are at the bottom of a frozen river. Now one fire has to last 30 days.

18,000 years ago, on the treeless steppe of what is now Ukraine, people survived the coldest part of the last Ice Age in houses built from mammoth bones. This is the story of one of them.

🔥 How fire was made with pyrite and flint
🦴 Why Ice Age people burned bones instead of wood
🪡 The bone needle that beat frostbite
🦁 The cave lions that hunted the mammoth steppe

[chapters from ep1_chapters_v1.txt]

The hero and his story are fiction; the setting and the archaeology are real.
Sources: [paste from ep1_scenes.json → sources]

Narration uses a synthetic voice. Animation is original.

#iceage #survival #animated
```

**Tags:** ice age survival, 30 days ice age, ice age animated, what if you lived in the ice age, mammoth bone house, mezhyrich, how did ice age humans survive, ice age fire, prehistoric survival story, stickman survival, cave lion, 30 days as an ancestor, decoded ancestors

**Shorts (vertical 1080×1920, under 60 s, cut from the finished scenes):**
1. "You lost the only way to make fire." S09–S17
2. "No trees. What do you burn?" S26–S31
3. "The most underrated Ice Age invention." S33–S39

Post them one a day for the three days after the long video.
