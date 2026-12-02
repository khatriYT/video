# Handoff: everything about my YouTube project (for a new Claude chat)

Paste or upload this file at the start of a new chat. It is self-contained. "I" below is me, the channel owner.

---

## 1. Who I am and my goal
- I run a YouTube channel, **Decoded Ancestors** (https://youtube.com/@decodedancestors), publishing animated explainer and story videos. A spin-off documentary series I produced is called **"The Disappearance Files"** ("What if X disappeared?").
- Goal: **grow the channel and get videos to go viral**, with better thumbnails, hooks, audience retention, writing style and stats.
- I understand no one can guarantee views. I want Claude to study how other small channels grow and improve mine.
- Style I want: **2D stickman animation** (thumbnails, and I like the look of faceless stickman channels), colourful, detailed.
- Reference video I gave: https://youtu.be/wqMaepNXeBc ("What If You Were the Last Human on Earth for 3 Years? (Full Story)" by Hardy Humans).
- Reference small channel for fast growth: https://www.youtube.com/@SimpleEventsYT

## 2. Ground rules I set for the production work
1. Do not invent research, statistics, tools, API access or finished actions. Cite sources.
2. Never pretend a tool or permission exists. Never expose keys or secrets.
3. Do not install software, buy credits, accept paid terms or change important settings without asking.
4. Ask before any destructive file operation. Use versioned filenames. Never overwrite approved or final assets.
5. Original creative work only: no copied footage, scripts, characters or assets.
6. Approval gates: **topic, script, final video**. Do not pass a gate without my approval.

## 3. Production history (what was made)
### Episode 3: vultures (v2)
- Researched, scripted, narrated and rendered. First version was only still images; I asked for **real animation, moving characters, better characters, colours and detailed backgrounds**. That was rebuilt (rigged characters, animated scenes, detailed environments).
- **Status: finished and waiting for my approval.**

### Episode 4: bats (v3, current)
- I asked Claude to pick the next topic and to make the video much higher quality: **colourful environments, detailed characters (face, eyes, hands, fingers, clothes, skin), good lighting and consistency, and to inspect and fix weak models/textures/lighting before rendering**.
- Topic: **"What If All Bats Disappeared?"** (a fungus, white-nose syndrome, already ran the experiment).
- Result: **66 scenes, 558.5 s (9:18)**, narration + original music + sound effects, 1920×1080 at 24 fps, loudness about −15 LUFS. Made as original 3D (Blender, procedural characters and environments) in a cloud sandbox with no GPU.
- **Delivered:** a 720p review video was sent to me in chat. The 1080p master, subtitles (.srt), chapters and QC contact sheet are on GitHub (repo `khatriYT/video`, branch `ccr-82bff6bd-fiyrgo`, folder `YOUTUBE_PRODUCTION/01_PROJECTS/what_if_bats_disappeared/12_Exports/`).
- **Status:** I uploaded it to my channel with the title "We Lost 90% of These Bats. Here's What Happened Next". Script and final-video approval gates for Episode 4 are still formally open.
- A first automatic export was only 3:44 (three scenes were incomplete after a machine restart). That was fixed and re-exported at the full 9:18.

### Verified facts used in the bats episode (all with sources in the project)
White-nose fungus first photographed Feb 2006 near Albany NY; three species fell >90% in under 10 years (USGS); over 40 US states affected; economist Eyal Frank's *Science* study: where bats died, insecticide use +31%, infant deaths from internal causes about +8% (about 1,334 extra, 245 counties, 2006–2017; an estimate); about $27 billion in farm losses (estimate); bats' pest control worth $3.7bn to ~$53bn a year in North America (central ~$22.9bn, estimate); Bracken Cave 15–20 million free-tailed bats; corn netting test in Illinois: ~60% more earworms and 56% more damaged kernels; 500+ plant species rely on bats; lesser long-nosed bat recovery (fewer than 1,000 in 1988 to about 200,000); culling vampire bats in Peru didn't reduce rabies; wind-turbine curtailment cuts bat deaths about 60%.

### Honest limits noted
- Pip (the host character) does not lip-sync. Narrator is a synthetic voice (disclosed).
- Camera moves are 2D moves over 3D plates. Character animation is real 3D.

## 4. Packaging I was given for the bats video
- Recommended title: "What If All Bats Disappeared? (It Already Happened)". Alternatives: "Millions of Bats Died. Then Farmers Noticed Something." and "We Lost 90% of These Bats. Here's What Happened Next" (the one I used).
- Thumbnail: text **"90% GONE"** (90% white, GONE red with black outline). Variants **"IT HAPPENED"** and **"NO BATS?"**. Layout: worried bat with white fuzzy nose on the left, worried stickman with a red scarf next to it, empty golden field at sunset, top-right clear for text. I used a more detailed AI-generated version for my upload. The coded stickman thumbnails Claude drew were too flat, so a detailed image-generator prompt was given.
- Description structure: one-line hook, 4 emoji bullets, chapters, sources, synthetic-voice and animation disclosure, hashtags `#bats #whatif #nature`.
- Chapters: 0:00 Cold open, 0:53 The night shift, 1:41 The white nose, 2:42 The experiment nobody wanted, 3:52 The bug hunters, 5:25 The night gardeners, 6:56 Aren't bats dangerous?, 7:49 A world without bats.
- Tags: what if all bats disappeared, bats, white-nose syndrome, bat extinction, what would happen if, animals disappeared, ecology documentary, pest control bats, bats and farming, bats pollination, tequila bats, bracken cave, bats eat mosquitoes, 3d animation documentary, science explained, nature documentary, the disappearance files.

## 5. What research found about YouTube and the reference channel
- Algorithm guidance (from marketing and tool blogs, not YouTube itself): click-through rate (CTR) earns impressions; viewing time keeps them. Typical CTR range 2–10%; 4–6% healthy, 7%+ strong. Average view duration above about 50% is a good sign. Clickbait raises CTR but lowers retention, which reduces recommendations. Series and playlists help. Use Studio's Test & Compare to test up to 3 thumbnails.
- Hardy Humans reference thumbnail: one emotional stickman and a dog in front of an empty city, 2–3 huge words with a number ("8 BILLION GONE"), warm saturated colours.
- **SimpleEventsYT** (checked 2 Dec 2026): **731 subscribers, 2 videos** (7 and 12 days old): "Zombie Outbreak: 30 Days on a Self-Sustaining Train (ANIMATED)" and "…On A Floating House (ANIMATED)" (12–14 min). Description is generic ("help me reach 1,000 subscribers"), so the zombie series is what took off. View counts were not retrievable.
- Related small channels (third-party stats): Beanie Survives (top video "Zombie Outbreak: 30 Days Trapped On The 30th Floor", about 3.0M views); IfverseTales (about 4M-view video, 45–60K subs, unverified); The Stickman Survives (same format, about 10 subs, so the format alone isn't enough).
- Why such videos can break out (hypotheses): scenario-style titles (series prefix + number + odd setting + "(ANIMATED)"), thumbnails that tell a story in one frame with 2–3 words and a "30 DAYS" badge, day-by-day plots that hold viewers, series that carry viewers to the next episode, high search demand and small-channel competition.

## 6. Analysis of my channel (public data, 2 Dec 2026)
- **5 subscribers, 17 videos** (oldest about 2 months), about **974 total views across 15 videos with visible counts, median 16**. Best: "The Oldest Tattoos On Earth Were A Medical Record" (345), "Surviving 365 Days in a Secret Underground Bunker" (220), "Could You Survive 40 Days on the 32nd Floor?" (183).
- Content spread across 4+ formats: zombie-style survival stories (bunker, 32nd floor, tsunami), "what if we lost X" ecology (vultures, bees, mosquitoes, bats), ancient-human history (tattoos, burials, love, Ice Age), one-offs (Antarctica, eating bugs). **7 videos in 8 days.**
- **My Studio data (given by me): CTR is 2–3% on all videos, and the audience drops at about 40 seconds.**
- Diagnosis: (1) no single channel promise, so subscribers from one kind of video don't watch the others; (2) CTR at the bottom of the normal range (packaging shows topics, not dangers or questions); (3) the first 40 seconds deliver branding/background instead of the payoff (in the bats video: at 0:31–0:54 comes "paid a price nobody expected", then "Welcome to The Disappearance Files…", then a fact list); (4) the thumbnails are well made but change style every video; (5) the "32nd floor" videos are close to another channel's famous "30th floor" premise: use the format with original premises; (6) ecology "what if" topics compete with giant channels.

## 7. The recommended growth plan (summary; full version in GROWTH_PLAN_decodedancestors.md)
- **One series for 60 days: "30 Days as [an ancestor]"**, animated stickman survival. Title pattern: `[Era]: 30 Days [odd constraint] (ANIMATED)`.
- First episodes: Ice Age with one fire; Ancient Egypt lost in the desert with one water jar; Stone Age island of predators; Bronze Age flood; Medieval plague walled town; Viking winter without sun; Rome after the aqueduct breaks; sabre-tooth hunt; desert sandstorm; Polynesian canoe voyage.
- **Thumbnail template:** one scared person, one big threat, 2–4 words about the danger, "30 DAYS" badge, same font and layout every time, test 3 versions.
- **First 40 seconds:** 0–5 s worst moment; 5–15 s the rules; 15–30 s Day 1 goes wrong; 30–45 s open question; then a new picture or event every 3–5 s. No channel welcome in the first minute. Re-hook at 30%, 50%, 80%.
- **Cadence:** 1 long episode a week plus 3 Shorts per episode. Stop mixing formats for 60 days.
- **Targets:** CTR 5%+, 70% still watching at 30 s, average view duration 45%+. After 5 episodes keep the series if two reach 1,000+ views or CTR above 5%; otherwise change the hook idea, not the template.
- **Don't:** copy others' scenarios, mislead with titles, buy views, or post several videos a day.

## 8. What I plan to give Claude next (for deeper analysis)
- I will **not** share my login. Instead I will provide YouTube Studio screenshots or exports for my 3 best and 3 worst videos: audience retention graph, impressions and CTR, traffic sources; channel-level audience and returning-viewer data; a 90-day CSV export; the first 60 seconds of each script; and title/thumbnail screenshots.

## 9. Open items / what I want next
1. Write the full script (9–10 min, with sources) for episode 1 of the "30 Days as an Ancestor" series with a 40-second hook.
2. Design the series thumbnail template and 3 test versions.
3. Rebuild the bats video's first 60 seconds (hook first, shocking number early, no channel welcome, no fact list) as a new versioned cut.
4. Review my Studio numbers once provided and rewrite hooks and pacing.
5. Approve (or request changes to) the Episode 4 script and final video, and the Episode 3 vultures video.

## 10. Where the files live
- Repo: `khatriYT/video`, branch `ccr-82bff6bd-fiyrgo`, folder `YOUTUBE_PRODUCTION/`.
  - `01_PROJECTS/what_if_bats_disappeared/` (script, storyboard, research, 3D look-dev log, exports, delivery drafts)
  - `01_PROJECTS/what_if_bats_disappeared/14_Delivery/PACKAGING_EP4.md` (title, thumbnail, description, tags)
  - `CHANNEL_ANALYSIS_decodedancestors.md` and `GROWTH_PLAN_decodedancestors.md`
- The cloud machine used for rendering can be reset after long inactivity. Code and documents are on GitHub; large rendered frames are not.
