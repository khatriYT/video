"""Wrong Body S1E1 builder.
python3 ep_wb.py timeline            -> wb_timed_v1.json + 12_Exports/wrong_body_s1e1_captions_v1.srt
python3 ep_wb.py stills [Sxx ...]    -> $SCRATCH/wb_stills.png (one frame per shot)
python3 ep_wb.py render [Sxx ...]    -> renders/shots/<shot>_v<V>.mp4 (skips existing; never overwrites)
python3 ep_wb.py audio               -> 10_Audio/mix/wb_mix_v1.wav (loudness-normalised)
OUTV=N python3 ep_wb.py final        -> 12_Exports/wrong_body_s1e1_UPLOAD_1080p_vN.mp4
"""
import functools
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import cast_wb as C
import inserts_wb as I

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1"))
REN = os.path.join(PROJ, "renders")
SCR = os.environ.get("SCRATCH", "/tmp")
FPS, W, H = 24, 1920, 1080
GAP_LINE, GAP_SCENE, LEAD, END_HOLD = 0.30, 0.75, 0.35, 8.0
MAXSHOT = 4.7
SHOT_V = {}                    # re-cut shots get a new version here (older files are kept)
TINT = {"night": (196, 204, 240), "dawn": (255, 236, 214), "dusk": (255, 222, 205), "day": (255, 255, 255)}
SUB_Y = 905                    # subtitle block bottom (spec: no text below y 918)


def load():
    s = json.load(open(os.path.join(PROJ, "wb_script_v1.json")))
    durs = json.load(open(os.path.join(PROJ, "10_Audio/lines_v1/durations_v1.json")))
    return s, durs


# ------------------------------------------------------------------ timeline + shots
def timeline():
    s, durs = load()
    t, n = 0.0, 0
    for sc in s["scenes"]:
        sc["t0"] = round(t, 3)
        t += LEAD
        for ln in sc["lines"]:
            n += 1
            ln["id"] = f"L{n:03d}"
            ln["t0"] = round(t, 3)
            ln["t1"] = round(t + durs[ln["id"]], 3)
            t = ln["t1"] + GAP_LINE
        t += GAP_SCENE - GAP_LINE
        sc["t1"] = round(t, 3)
    s["scenes"][-1]["t1"] = round(s["scenes"][-1]["t1"] + END_HOLD, 3)
    s["total"] = s["scenes"][-1]["t1"]
    for sc in s["scenes"]:
        sc["shots"] = shots_for(sc)
    return s


def shots_for(sc):
    """One shot per line (start at the line, end at the next line), merged while the framing stays the same."""
    L = sc["lines"]
    raw = []
    for i, ln in enumerate(L):
        a = sc["t0"] if i == 0 else ln["t0"]
        b = L[i + 1]["t0"] if i + 1 < len(L) else sc["t1"]
        ins = ln.get("insert")
        if ins in ("split_call", "flash_locker"):
            key = (ins, None)
        elif ins:
            key = ("insert", ins)
        elif ln["who"] not in sc["cast"] or ln.get("wide") or i == 0:
            key = ("wide", None)
        else:
            close = ln.get("e") in ("cry", "shock") and ln["mode"] == "t"
            key = ("close" if close else "med", ln["who"])
        raw.append([key, a, b])
    out = []
    for key, a, b in raw:
        lim = 9.0 if key[0] in ("insert", "split_call") else MAXSHOT
        if out and out[-1][0] == key and b - out[-1][1] <= lim:
            out[-1][2] = b
        else:
            out.append([key, a, b])
    # split long set shots, alternating framing
    res = []
    for key, a, b in out:
        lim = 9.0 if key[0] in ("insert", "split_call") else 5.0
        n = max(1, math.ceil((b - a) / lim))
        for k in range(n):
            kk = key
            if n > 1 and k % 2 == 1 and key[0] in ("wide", "med", "close"):
                kk = ("med", key[1]) if key[0] == "wide" and key[1] else (("wide", None) if key[0] != "wide" else key)
                if key[0] == "wide" and not key[1]:
                    who = next((w for w in sc["cast"]), None)
                    kk = ("med", who) if who else key
            res.append([kk, a + (b - a) * k / n, a + (b - a) * (k + 1) / n])
    # vary repeated medium shots of the same person: every second one goes wide
    for i in range(1, len(res)):
        if res[i][0][0] == "med" and res[i - 1][0] == res[i][0]:
            res[i][0] = ("wide", None)
    shots = []
    for i, (key, a, b) in enumerate(res):
        f0, f1 = round(a * FPS), round(b * FPS)
        if f1 > f0:
            shots.append(dict(id=f"{sc['id']}_{i + 1:02d}", kind=key[0], arg=key[1], f0=f0, f1=f1))
    return shots


# ------------------------------------------------------------------ assets
@functools.lru_cache(maxsize=64)
def plate(st, cam, tod, blur=False):
    p = os.path.join(REN, "plates", f"{st}_{cam}_{tod}_v1.png")
    im = Image.open(p).convert("RGB")
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(3.5))
    return im


@functools.lru_cache(maxsize=64)
def marks(st, cam, tod):
    return json.load(open(os.path.join(REN, "plates", f"{st}_{cam}_{tod}_v1.json")))


@functools.lru_cache(maxsize=400)
def env_levels(lid):
    a, sr = sf.read(os.path.join(PROJ, f"10_Audio/lines_v1/{lid}_v1.wav"))
    if a.ndim > 1:
        a = a.mean(1)
    hop = sr // FPS
    r = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)] or [0])
    ref = np.percentile(r, 90) + 1e-6
    return [0 if v < ref * 0.22 else (0.5 if v < ref * 0.6 else 1.0) for v in r / 1.0]


@functools.lru_cache(maxsize=3000)
def sprite_sized(name, pose, expr, mouth, blink, h, tod):
    sp = C.sprite(name, pose, expr, mouth, blink)
    w = max(1, int(sp.width * h / sp.height))
    sp = sp.resize((w, int(h)), Image.LANCZOS)
    if tod != "day":
        rgb, a = sp.convert("RGB"), sp.getchannel("A")
        rgb = ImageChops.multiply(rgb, Image.new("RGB", sp.size, TINT[tod]))
        sp = rgb.convert("RGBA")
        sp.putalpha(a)
    return sp


@functools.lru_cache(maxsize=400)
def subtitle(text, thought):
    f = I.font("bold", 46)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        if len(cur + " " + w_) > 44 and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    im = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (226, 236, 255) if thought else (255, 255, 255)
    for i, ln in enumerate(lines[-2:]):
        y = 140 - 12 - (len(lines[-2:]) - 1 - i) * 58
        d.text((W // 2, y), ln, font=f, fill=col, anchor="ms", stroke_width=6, stroke_fill=(16, 14, 24))
    return im


@functools.lru_cache(maxsize=40)
def chip(text):
    f = I.font("black", 44)
    w = int(f.getlength(text)) + 60
    im = Image.new("RGBA", (w, 76), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 75], 18, fill=(20, 18, 30, 210))
    d.text((w // 2, 40), text, font=f, fill=(255, 214, 92), anchor="mm")
    return im


# ------------------------------------------------------------------ per-frame state
def scene_states(sc):
    """For each line index: (expr, pose) per cast member as the line plays (persisting within the scene)."""
    ex = {w: "neutral" for w in sc["cast"]}
    po = {w: "idle" for w in sc["cast"]}
    out = []
    for ln in sc["lines"]:
        w = ln["who"]
        if ln.get("e"):
            ex[w] = ln["e"]
        if ln.get("pose"):
            po[w] = ln["pose"]
        out.append((dict(ex), dict(po)))
    return out


def line_at(sc, t):
    cur = None
    for i, ln in enumerate(sc["lines"]):
        if ln["t0"] - 0.05 <= t:
            cur = i
    return cur


def char_state(sc, states, who, t):
    i = line_at(sc, t)
    ex, po = ("neutral", "idle") if i is None else (states[i][0].get(who, "neutral"), states[i][1].get(who, "idle"))
    mouth = 0
    if i is not None:
        ln = sc["lines"][i]
        if ln["who"] == who and ln["mode"] == "s" and ln["t0"] <= t < ln["t1"]:
            lv = env_levels(ln["id"])
            mouth = lv[min(len(lv) - 1, int((t - ln["t0"]) * FPS))]
    ph = (hash(who) % 97) / 97 * 3.3
    blink = ((t + ph) % 3.9) < 0.12 and ex not in ("pain",)
    return C.WHO2BODY[who], po, ex, mouth, blink


def draw_cast(fr, sc, states, t, st, cam, tod, x0, y0, sc_, who_list=None):
    mk = marks(st, cam, tod)
    order = sorted([w for w in sc["cast"] if (who_list is None or w in who_list)], key=lambda w: mk[sc["cast"][w]]["y"])
    d = ImageDraw.Draw(fr, "RGBA")
    for w in order:
        m = mk[sc["cast"][w]]
        body, po, ex, mouth, blink = char_state(sc, states, w, t)
        hpx = (C.CAST[body]["H"] + 0.12) * m["ppm"] * sc_
        bob = math.sin(t * 2 * math.pi / 3.2 + hash(w) % 7) * 2.0 * sc_
        X, Y = (m["x"] - x0) * sc_, (m["y"] - y0) * sc_
        d.ellipse([X - hpx * 0.2, Y - hpx * 0.018, X + hpx * 0.2, Y + hpx * 0.018], fill=(0, 0, 0, 70))
        sp = sprite_sized(body, po, ex, mouth, blink, int(hpx), tod)
        fr.paste(sp, (int(X - sp.width / 2), int(Y - sp.height + bob + 0.03 * m["ppm"] * sc_)), sp)


def crop_for(sc, shot, st, cam, tod, u):
    PW, PH = 2304, 1296
    kind = shot["kind"]
    if kind == "wide":
        z = 1.0 + 0.035 * u
        cw = PW / z
        cx, cy = PW / 2, PH / 2
    else:
        z = (1.45 if kind == "med" else 1.9) + 0.05 * u
        cw = PW / z
        m = marks(st, cam, tod)[sc["cast"][shot["arg"]]]
        body = C.WHO2BODY[shot["arg"]]
        head_top = m["y"] - m["ppm"] * (C.CAST[body]["H"] + 0.06)
        cx = m["x"]
        cy = head_top + cw * 9 / 16 * (0.5 - 0.08)
    ch = cw * 9 / 16
    x0 = min(max(cx - cw / 2, 0), PW - cw)
    y0 = min(max(cy - ch / 2, 0), PH - ch)
    return x0, y0, cw, ch


def frame(sc, states, shot, f):
    t = f / FPS
    u = (f - shot["f0"]) / max(1, shot["f1"] - shot["f0"] - 1)
    st, cam, tod = sc["set"], sc["cam"], sc["tod"]
    kind = shot["kind"]
    if kind == "insert":
        lu = (f - shot["f0"]) / max(1, shot["f1"] - shot["f0"])
        fr = I.draw(shot["arg"], lu).convert("RGB")
    elif kind == "split_call":
        fr = Image.new("RGB", (W, H))
        for side, (pst, pcam, who) in enumerate((("owen_room", "desk", "COLE"), ("flat", "couch", "OWEN"))):
            pl = plate(pst, pcam, "night", True)
            m = marks(pst, pcam, "night")
            mk = m["desk" if who == "COLE" else "couch"]
            cw = 2304 / 2.0
            x0 = min(max(mk["x"] - cw / 4, 0), 2304 - cw / 2)
            y0 = min(max(mk["y"] - mk["ppm"] * 1.6 - 80, 0), 1296 - cw * 9 / 16)
            half = pl.resize((W // 2, H), Image.BILINEAR, box=(x0, y0, x0 + cw / 2, y0 + cw * 9 / 16))
            sub = {"cast": {who: "desk" if who == "COLE" else "couch"}, "lines": sc["lines"]}
            stt = [({who: (ln.get("e") or "worried")}, {who: "phone"}) for ln in sc["lines"]]
            hf = half.copy()
            draw_cast_sub(hf, sub, stt, t, pst, pcam, "night", x0, y0, (W // 2) / (cw / 2), who)
            fr.paste(hf, (side * W // 2, 0))
        ImageDraw.Draw(fr).rectangle([W // 2 - 4, 0, W // 2 + 4, H], fill=(16, 14, 24))
    elif kind == "flash_locker":
        pl = plate("corridor", "lockers", "day")
        fr = pl.resize((W, H), Image.BILINEAR)
        mk = marks("corridor", "lockers", "day")
        sc_ = W / 2304
        for who, mark, pose, ex in (("COLE", "locker", "shock", "scared"), ("OWEN", "right", "point", "angry")):
            m = mk[mark]
            body = "slim" if who == "COLE" else "big"
            hpx = (C.CAST[body]["H"] + 0.12) * m["ppm"] * sc_
            sp = sprite_sized(body, pose, ex, 0, False, int(hpx), "day")
            fr.paste(sp, (int(m["x"] * sc_ - sp.width / 2), int(m["y"] * sc_ - sp.height)), sp)
        g = fr.convert("L")
        fr = Image.merge("RGB", [g.point(lambda v: min(255, v * 1.08 + 18)), g, g.point(lambda v: v * 0.82)])
        if f - shot["f0"] < 3:
            fr = Image.blend(fr, Image.new("RGB", (W, H), "white"), 0.8)
    else:
        x0, y0, cw, ch = crop_for(sc, shot, st, cam, tod, u)
        pl = plate(st, cam, tod, kind != "wide")
        fr = pl.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        draw_cast(fr, sc, states, t, st, cam, tod, x0, y0, W / cw)
    # subtitle
    i = line_at(sc, t)
    if i is not None:
        ln = sc["lines"][i]
        if ln["t0"] <= t < ln["t1"] + 0.2 and ln["text"].strip(" .") and ln.get("insert") != "end_card":
            s_ = subtitle(ln["text"], ln["mode"] == "t")
            if kind == "insert":
                bb = s_.getchannel("A").getbbox()
                if bb:
                    ImageDraw.Draw(fr, "RGBA").rounded_rectangle(
                        [bb[0] - 24, SUB_Y - 140 + 12 + bb[1] - 12, bb[2] + 24, SUB_Y - 140 + 12 + bb[3] + 12], 16,
                        fill=(10, 10, 18, 200))
            fr.paste(s_, (0, SUB_Y - 140 + 12), s_)
    if sc.get("title") and t - sc["t0"] < 2.6:
        c = chip(sc["title"])
        a = min(1.0, (t - sc["t0"]) / 0.25, (2.6 - (t - sc["t0"])) / 0.3)
        if a > 0:
            cc = c.copy()
            cc.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
            fr.paste(cc, (60, 50), cc)
    return fr


def draw_cast_sub(fr, sub, stt, t, st, cam, tod, x0, y0, sc_, who):
    m = marks(st, cam, tod)[sub["cast"][who]]
    i = line_at(sub, t)
    ex = "worried" if i is None else (sub["lines"][i].get("e") if sub["lines"][i]["who"] == who and sub["lines"][i].get("e") else "worried")
    mouth = 0
    if i is not None:
        ln = sub["lines"][i]
        if ln["who"] == who and ln["mode"] == "s" and ln["t0"] <= t < ln["t1"]:
            lv = env_levels(ln["id"])
            mouth = lv[min(len(lv) - 1, int((t - ln["t0"]) * FPS))]
    body = C.WHO2BODY[who]
    hpx = (C.CAST[body]["H"] + 0.12) * m["ppm"] * sc_
    sp = sprite_sized(body, "phone", ex, mouth, ((t + hash(who) % 5) % 3.9) < 0.12, int(hpx), tod)
    X, Y = (m["x"] - x0) * sc_, (m["y"] - y0) * sc_
    fr.paste(sp, (int(X - sp.width / 2), int(Y - sp.height)), sp)


# ------------------------------------------------------------------ render
def shot_path(shot):
    return os.path.join(REN, "shots", f"{shot['id']}_v{SHOT_V.get(shot['id'], 1)}.mp4")


def render_shot(args):
    sc, shot = args
    out = shot_path(shot)
    if os.path.exists(out):
        return out
    states = scene_states(sc)
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(shot["f0"], shot["f1"]):
        p.stdin.write(frame(sc, states, shot, f).tobytes())
    p.stdin.close()
    p.wait()
    os.rename(tmp, out)
    return out


def all_shots(s, only=None):
    return [(sc, sh) for sc in s["scenes"] if not only or sc["id"] in only for sh in sc["shots"]]


def cmd_render(only):
    s = timeline()
    os.makedirs(os.path.join(REN, "shots"), exist_ok=True)
    jobs = all_shots(s, only)
    jobs.sort(key=lambda j: -(j[1]["f1"] - j[1]["f0"]))
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        for i, out in enumerate(pool.imap_unordered(render_shot, jobs)):
            if i % 20 == 0:
                print(i, "/", len(jobs), os.path.basename(out), flush=True)
    print("done", len(jobs))


def cmd_stills(only):
    s = timeline()
    jobs = all_shots(s, only)
    tiles = []
    for sc, sh in jobs:
        f = (sh["f0"] + sh["f1"]) // 2
        tiles.append((sh["id"], frame(sc, scene_states(sc), sh, f).resize((480, 270))))
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (480 * cols, 290 * rows), (0, 0, 0))
    d = ImageDraw.Draw(sheet)
    for i, (sid, t) in enumerate(tiles):
        x, y = (i % cols) * 480, (i // cols) * 290
        sheet.paste(t, (x, y))
        d.text((x + 4, y + 272), sid, fill="white")
    out = os.path.join(SCR, f"wb_stills_{(only or ['all'])[0]}.png")
    sheet.save(out)
    print(out, len(tiles))


def srt(s):
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"
    out, n = [], 0
    for sc in s["scenes"]:
        for ln in sc["lines"]:
            if not ln["text"].strip(" ."):
                continue
            n += 1
            out += [str(n), f"{ts(ln['t0'])} --> {ts(ln['t1'] + 0.2)}", ln["text"], ""]
    return "\n".join(out)


def cmd_timeline():
    s = timeline()
    p = os.path.join(PROJ, "wb_timed_v1.json")
    json.dump(s, open(p, "w"), indent=1)
    os.makedirs(os.path.join(PROJ, "12_Exports"), exist_ok=True)
    cp = os.path.join(PROJ, "12_Exports/wrong_body_s1e1_captions_v1.srt")
    open(cp, "w").write(srt(s))
    nsh = sum(len(sc["shots"]) for sc in s["scenes"])
    longest = max((sh["f1"] - sh["f0"]) / FPS for sc in s["scenes"] for sh in sc["shots"] if sh["kind"] not in ("insert", "split_call"))
    print("total", round(s["total"], 1), "s; shots", nsh, "; longest set shot", round(longest, 2), "s")


if __name__ == "__main__":
    c = sys.argv[1]
    args = sys.argv[2:]
    if c == "timeline":
        cmd_timeline()
    elif c == "stills":
        cmd_stills(args)
    elif c == "render":
        cmd_render(args)
    elif c == "audio":
        import audio_wb
        audio_wb.build(timeline())
    elif c == "final":
        import audio_wb
        audio_wb.final(timeline(), int(os.environ.get("OUTV", 1)))
