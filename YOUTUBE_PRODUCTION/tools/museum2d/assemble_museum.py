"""Assemble the museum episode: scene clips (latest version each) + loudness-normalised mix -> review / master.

python3 assemble_museum.py review   -> 12_Exports/museum_s1e1_REVIEW_720p_v1.mp4
python3 assemble_museum.py master   -> 12_Exports/museum_s1e1_MASTER_1080p_v1.mp4
Never overwrites: exits if the target exists.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get("EP", "museum")
PROJ_DIR, TIMED_F, PFX, OUTN = {"museum": ("zombie_museum_s1e1", "museum_scenes_timed_v2.json", "museum", "museum_s1e1"),
                                "castle": ("zombie_castle_s1e2", "castle_scenes_timed_v1.json", "castle",
                                           "castle_s1e2"),
                                "mall": ("zombie_mall_s1e3", "mall_scenes_timed_v2.json", "mall", "mall_s1e3"),
                                "airport": ("zombie_airport_s1e4", "airport_scenes_timed_v1.json", "airport", "airport_s1e4")}[EP]
PROJ = os.path.join(HERE, "../../01_PROJECTS", PROJ_DIR)
R = os.path.join(PROJ, "renders")
EX = os.path.join(PROJ, "12_Exports")
MIXD = os.path.join(PROJ, "10_Audio", "mix")
OUTV = os.environ.get("OUTV", "1")   # output version: new cuts get a new number, never overwrite


def latest(sid):
    vs = [f for f in os.listdir(R) if re.fullmatch(rf"{sid}_v(\d+)\.mp4", f)]
    if not vs:
        raise SystemExit(f"missing render for {sid}")
    return os.path.join(R, max(vs, key=lambda f: int(re.findall(r"_v(\d+)", f)[0])))


def run(cmd):
    print(" ".join(cmd[:6]), "...", flush=True)
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def latest_audio():
    vs = [int(m.group(1)) for f in os.listdir(MIXD) for m in [re.fullmatch(PFX + r"_premix_v(\d+)\.wav", f)] if m]
    return max(vs)


def loudnorm():
    v = latest_audio()
    out = os.path.join(MIXD, f"{PFX}_mix_v{v}.wav")
    if os.path.exists(out):
        return out
    src = os.path.join(MIXD, f"{PFX}_premix_v{v}.wav")
    p = run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f",
             "null", "-"])
    m = json.loads(p.stderr[p.stderr.rindex("{"):])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
          f"linear=true")
    run(["ffmpeg", "-y", "-hide_banner", "-i", src, "-af", af + ",aresample=48000", "-ar", "48000", out])
    return out


def shot_list_file():
    """Airport (lean disk): a concat list over the latest version of every shot, used directly as the input."""
    timed = json.load(open(os.path.join(PROJ, TIMED_F)))
    sh = os.path.join(R, "shots")
    have = os.listdir(sh)
    lst = os.path.join(R, f"{PFX}_shots_v{OUTV}.txt")
    with open(lst, "w") as fh:
        for s in timed["scenes"]:
            for e in s["shot_list"]:
                vs = [f for f in have if re.fullmatch(rf"{re.escape(e['id'])}_v(\d+)\.mp4", f)]
                if not vs:
                    raise SystemExit(f"missing shot {e['id']}")
                best = max(vs, key=lambda f: int(re.findall(r"_v(\d+)\.mp4", f)[0]))
                fh.write(f"file '{os.path.join(os.path.abspath(sh), best)}'\n")
    return lst


def video_concat():
    timed = json.load(open(os.path.join(PROJ, TIMED_F)))
    out = os.path.join(R, f"{PFX}_picture_v{OUTV}.mp4")
    lst = out + ".txt"
    with open(lst, "w") as fh:
        for s in timed["scenes"]:
            fh.write(f"file '{os.path.abspath(latest(s['id']))}'\n")
    if not os.path.exists(out):
        run(["ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    return out


def export(kind):
    os.makedirs(EX, exist_ok=True)
    lean = EP == "airport"
    pic, mix = (shot_list_file() if lean else video_concat()), loudnorm()
    pin = ["-f", "concat", "-safe", "0", "-i", pic] if lean else ["-i", pic]
    if kind == "upload":       # 1080p H.264 at a YouTube-friendly ~10 Mbps, straight from the shots
        out = os.path.join(EX, f"{OUTN}_UPLOAD_1080p_v{OUTV}.mp4")
        v = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "20", "-maxrate", "6500k",
             "-bufsize", "13M", "-g", "48", "-bf", "2"]
    elif kind == "light":
        out = os.path.join(EX, f"{OUTN}_REVIEW_480p_light_v{OUTV}.mp4")
        v = ["-vf", "scale=854:480:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30"]
    elif kind == "review":
        out = os.path.join(EX, f"{OUTN}_REVIEW_720p_v{OUTV}.mp4")
        v = ["-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]
    else:
        out = os.path.join(EX, f"{OUTN}_MASTER_1080p_v{OUTV}.mp4")
        v = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18"]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (versioned files are never overwritten)")
    run(["ffmpeg", "-hide_banner", *pin, "-i", mix, "-map", "0:v", "-map", "1:a", *v, "-pix_fmt", "yuv420p",
         "-r", "24", *(["-af", f"volume={os.environ['ATRIM']}dB"] if os.environ.get("ATRIM") else []),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out])
    print(out)


if __name__ == "__main__":
    export(sys.argv[1])
