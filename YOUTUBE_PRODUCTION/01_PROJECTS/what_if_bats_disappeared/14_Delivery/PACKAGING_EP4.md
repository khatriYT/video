# Episode 4 packaging: title, thumbnail, description, tags

**Status:** proposal for your review. Nothing is uploaded or published.

## 1. What the reference video does

The reference is *"What If You Were the Last Human on Earth for 3 Years? (Full Story)"* by Hardy Humans.

Its thumbnail formula:

| Element | Reference | Why it works |
|---|---|---|
| One emotional character | Worried figure (with a dog) in the foreground, left third | A face and an emotion are read before any text |
| A world that is *wrong* | Empty city street, abandoned taxis and bags | Shows the consequence; the viewer wants to know why |
| 2–3 huge words with a number | "8 BILLION" in white, "GONE" in red | Readable at phone size; the number gives scale |
| Warm, saturated light | Golden-hour street | Stands out against the dark UIs of the YouTube feed |
| Title promise | "What If …? (Full Story)" | Curiosity plus a promise of a complete narrative |

## 2. What the algorithm rewards

These points come from public guidance (sources at the end). Most figures come from marketing and tooling blogs, not from YouTube itself, so treat them as rough benchmarks.

- **Click-through rate (CTR) earns impressions; viewing time keeps them.** Half of all videos sit between 2% and 10% CTR. A clickbait thumbnail can raise CTR but lowers average view duration, and then recommendations drop. **The packaging must honestly promise what the video delivers.**
- **Retention:** an average view duration above about 50% is a good signal for a 9-minute video.
- **Session time:** videos that lead viewers into more videos are favoured. Series and playlists help, which suits *The Disappearance Files*.
- **Test & Compare:** YouTube Studio can A/B test up to 3 thumbnails. Use it (plan in section 5).

## 3. Our video: strengths and retention risks

**Strengths:**
- **A real "what if":** it already happened. White-nose syndrome killed millions of bats, so the "what if" is backed by data, which is rare in this genre.
- **A shock beat:** where bats died, insecticide use rose 31% and infant deaths rose about 8% (*Science*, 2024). This is the strongest hook, but it's sensitive, so it's stated in the description, not in thumbnail text.
- **Visuals:** the bat swarm at sunset, the white-nose close-up, the glowing x-ray wing and the cornfield all work as visual hooks.

**Retention risks (honest):**
- **The opening:** the first 53 s are the cold open. The thumbnail promise ("what if all bats disappeared") must be answered fast. The cold open delivers "it already happened" early, which is good.
- **The middle:** chapters 3–4 contain many data cards in a row. Expect a retention dip around 2:40–5:20. For a future cut: shorten the cards or intercut more 3D.
- **The narrator** is a synthetic voice. That's fine, but disclose it in the description (already done).

## 4. Title (pick + alternatives)

**Recommended:** **What If All Bats Disappeared? (It Already Happened)**
- 50 characters, so it isn't cut off on mobile.
- It keeps the channel's "What If" format and matches search ("what if bats disappeared").
- The parenthetical twist mirrors the reference's "(Full Story)" and adds a true surprise.

**Alternatives** (for Test & Compare, or a later title swap):
1. Millions of Bats Died. Then Farmers Noticed Something.
2. We Lost 90% of These Bats. Here's What Happened Next
3. What Happens When Bats Disappear? A Fungus Showed Us

Avoid: "Bats are going EXTINCT" (false; only some species collapsed) and anything that names infant deaths in the title (sensitive and easily read as sensational).

## 5. Thumbnail

**Text (2 words max):** **"90% GONE"**, with "90%" in white and "GONE" in red (#E03A2E), a heavy black outline and a soft drop shadow. It's true: three species fell more than 90%.
- Alternatives for A/B testing: **"IT HAPPENED"** or **"NO BATS?"**

**Layout:**
- left 40%: the white-nose bat close-up, emotional and facing the viewer;
- right: an empty dusk cornfield with a crop-sprayer plane, the consequence;
- top right: the big text.
- Keep the bottom-right corner clear, because the video length badge covers it.

**Style: 2D stickman** (like the reference's flat, simple look). Original design: round-headed white stickman with a red scarf, plus a cartoon bat. Nothing is copied from the reference's character.

**Ready-made files** (in `14_Delivery/thumbnails/`, 1280×720 PNG):
- `thumb_A_90pct_gone.png`: **"90% GONE"** (recommended)
- `thumb_B_it_happened.png`: **"IT HAPPENED"**
- `thumb_C_no_bats.png`: **"NO BATS?"**

Upload all three to YouTube's Test & Compare.

### Prompt for an AI image generator (if you want to redo it in another tool)
```
YouTube thumbnail, 16:9, flat 2D stickman cartoon style, thick black outlines, simple shapes.
Left: a cute brown cartoon bat face with huge worried eyes and a white fuzzy fungus patch on its
nose and muzzle, pointed ears, folded purple wings. Next to it a white round-headed stickman with a
red scarf, a worried face, thin black stick body and limbs. Background: an empty golden farm field at
sunset, purple-to-orange sky, big pale sun, a small red barn and white silo far away, a few dead
stalks. High saturation, strong contrast. Leave the top-right area empty for big text.
No text, no logos, no watermark.
```
Then add the text in an editor: "90%" in white and "GONE" in red (#E6301F), with a thick black outline.

## 6. Description (paste-ready)

```
What if every bat disappeared? We don't have to imagine it — a fungus already ran the experiment.

Since 2006, white-nose syndrome has killed millions of bats in North America. Three species fell by more than 90% in under ten years. Then scientists noticed what changed in the places where the bats died.

In this episode of The Disappearance Files:
🦇 why bats are the night shift that protects our crops
🌽 what happened to farms when the bats vanished
🌵 the bats behind tequila, durian and regrowing forests
⚠️ are bats dangerous — and why killing them backfires

Every claim is sourced below. Estimates and debated points are labelled on screen.

⏱️ Chapters
0:00 Cold open
0:53 The night shift
1:41 The white nose
2:42 The experiment nobody wanted
3:52 The bug hunters
5:25 The night gardeners
6:56 Aren't bats dangerous?
7:49 A world without bats

📚 Sources
(see the full list in YOUTUBE_UPLOAD_DRAFT.md — paste it here)

🎬 Original 3D animation made for this channel. Narration: synthetic voice. Music and sound effects: original.

#bats #whatif #nature #science #animals
```

**Pinned comment idea:** "Bats eat bugs worth billions of dollars to farmers every year. What animal should *The Disappearance Files* cover next? 👇" This invites comments, which help engagement.

## 7. Tags

The video and title drive search much more than tags do, so keep them focused:

```
what if all bats disappeared, what if bats disappeared, bats, white-nose syndrome, bat extinction,
what if, what would happen if, animals disappeared, ecology documentary, pest control bats,
bats and farming, bats pollination, tequila bats, agave bats, bracken cave, bats eat mosquitoes,
3d animation documentary, science explained, nature documentary, the disappearance files
```

**Hashtags** (the first three show above the title): #bats #whatif #nature

## 8. Upload checklist

- [ ] Upload the 1080p master (`12_Exports/what_if_all_bats_disappeared_REVIEW.mp4`) with the `.srt` subtitles.
- [ ] Set the altered or synthetic content disclosure if YouTube asks: the narration is a synthetic voice and the visuals are animation, not real footage.
- [ ] Add an end screen (the last 12 s are the end card) linking the vultures episode and a playlist.
- [ ] Run Test & Compare with the three thumbnails in `14_Delivery/thumbnails/`.
- [ ] After 48 h, check CTR and average view duration. If CTR is under 4% with good retention, try alternative title 1.

## Sources (research for this plan)
- Reference video metadata: YouTube oEmbed for `wqMaepNXeBc` (Hardy Humans)
- [Hootsuite: How the YouTube algorithm works](https://blog.hootsuite.com/youtube-algorithm/)
- [Dataslayer: YouTube algorithm 2025](https://www.dataslayer.ai/blog/youtube-algorithm-2025-how-to-get-your-videos-recommended)
- [vidIQ: Understanding the YouTube algorithm](https://vidiq.com/fr/blog/post/understanding-youtube-algorithm/)
- [DreamHost: YouTube SEO strategy](https://www.dreamhost.com/blog/youtube-seo-strategy/)
- [Backstage: YouTube algorithm explained](https://www.backstage.com/magazine/article/youtube-algorithm-explained-76072/)
