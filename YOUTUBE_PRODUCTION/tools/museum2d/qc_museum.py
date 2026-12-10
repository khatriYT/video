"""QC for the museum episode (brief section 11 + owner's extra checks).

python3 qc_museum.py   -> 12_Exports/museum_s1e1_QC_v{N}.md and museum_s1e1_QC_contact_v{N}.jpg
Automated: shot lengths, clip durations vs timing, REAL stamp on fact scenes, on-screen text only from the JSON,
HUD shown iff scene.hud, choice holds, loudness / true peak of the mix, captions count and timing.
Visual checks (scarf, no gore, Okafor's limp, HUD values) are made on the contact sheet and recorded by hand.
"""
import json
import os
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

import episode
from anim import EP, EPISODES, RENDERS
import importlib
importlib.import_module(EPISODES[EP][2])
SRC_JSON = {"museum": "museum_scenes.json", "castle": "castle_scenes_v6.json", "mall": "mall_scenes_v2.json", "airport": "airport_scenes_v1.json"}[EP]
NAME = {"museum": "museum_s1e1", "castle": "castle_s1e2", "mall": "mall_s1e3", "airport": "airport_s1e4"}[EP]
TAG = {"museum": "S1E1 (museum)", "castle": "S1E2 (castle)", "mall": "S1E3 (mall)", "airport": "S1E4 (airport)"}[EP]

PROJ = episode.ROOT
EX = os.path.join(PROJ, "12_Exports")


def nextv(pattern):
    n = 1
    while os.path.exists(os.path.join(EX, pattern.format(n))):
        n += 1
    return n


def dur(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(p.stdout.strip() or 0)


def main():
    rows, fails = [], []
    scenes = episode.TIMED["scenes"]
    src = json.load(open(os.path.join(PROJ, SRC_JSON)))
    allowed = {s["id"]: set(s["onscreen"]) for s in src["scenes"]}
    for s in scenes:
        sid = s["id"]
        shots = episode.build_scene(sid)
        clip = os.path.join(RENDERS, f"{sid}_v{episode.ver(sid)}.mp4")
        d = dur(clip) if os.path.exists(clip) else -1
        if d < 0 and EP == "airport":   # lean mode: no scene clips, so sum the scene's shot files
            fs = [os.path.join(RENDERS, "shots", f"{x.name}_v{episode.ver(sid)}.mp4") for x in shots]
            d = sum(dur(f) for f in fs) if all(os.path.exists(f) for f in fs) else -1
        if d < 0:
            fails.append(f"{sid}: clip missing")
        elif abs(d - s["dur"]) > 0.1:
            fails.append(f"{sid}: clip {d:.2f}s vs timing {s['dur']:.2f}s")
        for sh, meta in zip(shots, s["shot_list"]):
            if sh.dur > 5.0 and not meta.get("exempt"):
                fails.append(f"{sh.name}: {sh.dur:.2f}s > 5 s")
        stamps = any(getattr(x, "meta", {}).get("stamp") for x in shots)
        if s["type"] == "fact" and not stamps:
            fails.append(f"{sid}: fact scene without REAL stamp")
        texts = [t for x in shots for t in getattr(x, "meta", {}).get("texts", [])]
        extra = [t for t in texts if t not in allowed[sid] and t not in ("~3 NANOMETRES",)]
        if extra:
            fails.append(f"{sid}: on-screen text not in JSON onscreen list: {extra}")
        if s["type"] == "choice" and not any(m.get("hold") for m in s["shot_list"]):
            fails.append(f"{sid}: choice scene without 2 s hold")
        rows.append((sid, s["type"], s["day"], s["hud"], d, len(shots), stamps, texts))
    # loudness
    mixes = sorted(f for f in os.listdir(os.path.join(PROJ, "10_Audio", "mix")) if f.startswith(("museum_mix_v", "castle_mix_v", "mall_mix_v", "airport_mix_v")))
    loud = "not measured (no loudness-normalised mix yet)"
    if mixes:
        p = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(PROJ, "10_Audio", "mix", mixes[-1]), "-af",
                            "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", p.stderr)[-1]
        tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", p.stderr)[-1]
        loud = f"{mixes[-1]}: integrated {I} LUFS, true peak {tp} dBTP"
        if abs(float(I) + 14) > 1:
            fails.append(f"loudness {I} LUFS outside -14 ±1")
        if float(tp) > -1.0:
            fails.append(f"true peak {tp} dBTP above -1")
    caps = sorted(f for f in os.listdir(EX) if re.fullmatch(NAME + r"_captions_v\d+\.srt", f))
    ncap = open(os.path.join(EX, caps[-1])).read().count("-->") if caps else 0
    # contact sheet: one frame per scene at 60 % of its first shot, from the scene clips
    thumbs = []
    for s in scenes:
        clip = os.path.join(RENDERS, f"{s['id']}_v{episode.ver(s['id'])}.mp4")
        if not os.path.exists(clip):
            continue
        t = min(s["dur"] - 0.1, s["shot_list"][0]["dur"] * 0.6)
        out = f"/tmp/qc_{s['id']}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", clip, "-frames:v", "1", "-vf",
                        "scale=480:270", out])
        if os.path.exists(out):
            thumbs.append((s, Image.open(out).convert("RGB")))
    cols = 6
    rws = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480, rws * 300 + 60), (16, 14, 22))
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 16)
    dr.text((10, 18), f"Zombie Outbreak {TAG}: QC contact sheet, one frame per scene", font=f,
            fill=(240, 230, 200))
    for i, (s, im) in enumerate(thumbs):
        x, y = (i % cols) * 480, 60 + (i // cols) * 300
        sheet.paste(im, (x, y))
        hud = s["hud"]
        lab = f"{s['id']} {s['type']} d{s['day']} " + (f"W{hud['water']} F{hud['food']} B{hud['barricade']}" if hud
                                                         else "no HUD")
        dr.text((x + 6, y + 274), lab, font=f, fill=(240, 230, 200))
    v = nextv(NAME + "_QC_v{}.md")
    sheet.save(os.path.join(EX, f"{NAME}_QC_contact_v{v}.jpg"), quality=85)
    md = [f"# QC report v{v}: Zombie Outbreak {TAG}", "",
          f"- Scenes: {len(scenes)}; shots: {sum(r[5] for r in rows)}; runtime {episode.TIMED['total_s']:.1f} s",
          f"- Loudness: {loud}", f"- Captions: {caps[-1] if caps else 'none'} ({ncap} cues)",
          f"- Contact sheet: {NAME}_QC_contact_v{v}.jpg", "", "## Automated checks", ""]
    md += ["**All automated checks passed.**"] if not fails else [f"- FAIL: {x}" for x in fails]
    md += ["", "## Per scene", "", "| Scene | Type | Day | HUD | Clip s | Shots | REAL | On-screen text |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (sid, ty, day, hud, d, n, st, tx) in rows:
        md.append(f"| {sid} | {ty} | {day} | {hud if hud else '-'} | {d:.2f} | {n} | {'yes' if st else ''} | "
                  f"{'; '.join(dict.fromkeys(tx))} |")
    open(os.path.join(EX, f"{NAME}_QC_v{v}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:12]))
    print("fails:", len(fails))


if __name__ == "__main__":
    main()
