# Style reference v1: what we learned (2026-12-10)

**Reference:** "He Swapped Bodies With an Abusive Husband", HalfTheMan
- Watched 2026-12-10: 11:39 long, 1.84M views 7 days after its 2026-12-03 upload.
- How I studied it:
  - yt-dlp (installed at the owner's request) pulled the metadata, the captions and YouTube's storyboard frames.
  - The video stream servers (googlevideo.com) are blocked in this environment, so I could not watch the full-motion video.
  - The storyboards show one 160×90 frame every ~4.8 s, 145 frames in all.
- **Nothing from the reference is reused.** Its story, characters, names, art, music and app names stay with it. We use only general format lessons, listed below.

## 1. Story format ("wrong body, second chance")
- **0:00–0:10 hook.** The hero wakes in a stranger's life. Confusion ("Where am I?"), then an instant threat or shock line by 0:12. No intro, no logo.
- **0:20–0:40 rules.** "Parallel world / another version of me." In ~3 lines the hero learns who this body is and why everyone fears or hates it.
- **Two inner voices.**
  - The hero's first-person monologue carries most of the video.
  - The people around him also think out loud ("He's up to something", "Since when does he cook?").
  - The gap between what he does and what they believe drives the tension.
- **Small acts, big reactions:**
  - clean the house
  - buy food
  - ask permission
  - a cheap toy
  - shoes that fit
  
  Each act gets a disbelieving inner reaction, then a tiny crack of trust.
- **Hidden-talent money arc.** He brings a skill from his old life (there, songwriting), posts it online under the child's name, and it goes viral. He spends the money on the family.
- **Child beats** are the emotional peaks: hungry, scared, first "Daddy", naming the doll.
- **Physical-change montage:** he runs, quits drinking, gets a haircut, and others notice.
- **Pacing:**
  - about 2,300 words in 11.5 min (≈200 wpm)
  - lines are short, 2–8 words, and they overlap
  - no narrator voice outside the characters
- **Ending:** a turn or cliffhanger that points to a part 2.

## 2. Visual format (from the storyboard frames)
- **Rooms are low-poly 3D sets:**
  - warm practical light from floor lamps, table lamps and a big window with sun and blue shadows
  - deep saturated reds and navy blues
  - simple props: sofa, posters, kitchen, washer
- **Characters are flat 2D cutouts standing in the 3D rooms:**
  - big round heads, simple faces, bold dark outline, solid-colour clothes
  - mostly front-facing, centred, waist-up or full body
- **Shots:**
  - a cut every ~4–5 s
  - mostly medium shots of one character
  - reverse shots for dialogue
  - occasional insert close-ups: a broken bottle on the rug, a phone app screen, a list of parenting tips
- **Subtitles:**
  - every line burned in, small white text with a black outline, bottom centre
  - the subtitles are the only on-screen text
- **UI inserts:** a phone app screen full-frame (posting a song, view counter rising) and a shop interior for the money payoff.
- **Night vs day lighting** carries the mood: the dark night home at the start, then a sunny morning once things improve.

## 3. Thumbnail format
- A huge 2-word title, top-left: one word red, one word white, with a heavy black outline.
- A flat 2D hero, big, shocked, hands on head, sweat drops.
- A second panel shows "the other self": a mirror reflection with a cracked-glass line, scruffy and sinister.
- Dark teal background with a soft vignette.

## 4. How we apply it (our own versions)
- **Original story:** a bullied 17-year-old wakes up as his bully and finds the bully's home is falling apart, while the bully wakes up in *his* body. "I Woke Up as My School Bully".
- **Original 3D sets** built in Blender from scratch (a Python script):
  - the bully's flat
  - the kids' room
  - the school corridor with lockers
  - a classroom
  - the hero's own (warm, tidy) house
  - a corner shop
  - a park bench
- **Original flat-2D cast**, drawn by our own Pillow rig. Not copied: our faces use oval eyes with highlights, a nose dot and coloured hair shapes.
- **Voices:** Kokoro TTS, one distinct voice per character. Inner thoughts get a soft room echo so they read as thoughts.
- **On-screen text:** burned-in subtitles bottom centre, inside the safe area above y 918. Phone-app inserts use a fictional app.
- **Thumbnail:** a different composition. The hero holds his phone in selfie mode and the screen shows the bully's face. Text: "HIS BODY?!"

## Review log
- 2026-12-10 stills pass: door camera sat on the kitchen table (foreground blob, listener off-frame) → camera moved, `doorin` mark added (script v2). Street runner too small → mark moved to y=-6. Old plates kept as `_old`.
- 2026-12-10 watch pass on UPLOAD v1 (frame every 3 s + hook at 2 fps): framing, subtitles, inserts and end card OK. Audio -15.0 LUFS / -1.6 dBTP → v2 remux +0.5 dB = -14.5 LUFS / -1.0 dBTP. Weakest spot: the hole-in-wall insert holds ~6 s in the hook; animate it or split it in Part 2.
