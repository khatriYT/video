"""Re-time museum_scenes.json to the real narration -> museum_scenes_timed_v2.json.

scene = LEAD + narration + TAIL (+ pause_after_s of silence). The scene time is split across its shots
(equal shares, the choice-card shot also carries the 2 s silent hold). Any shot longer than MAX_SHOT is split
into parts (a, b, ...) that render as different camera set-ups, so no shot exceeds 5 s.
The end-screen hold (S62 pause) is exempt: it is a static end screen by design.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get("EP", "museum")
CFG = {"museum": ("zombie_museum_s1e1", "museum_scenes.json", "museum_scenes_timed_v2.json"),
       "castle": ("zombie_castle_s1e2", "castle_scenes_v6.json", "castle_scenes_timed_v1.json"),
       "mall": ("zombie_mall_s1e3", "mall_scenes_v2.json", "mall_scenes_timed_v2.json"),
       "airport": ("zombie_airport_s1e4", "airport_scenes_v1.json", "airport_scenes_timed_v1.json")}[EP]
PROJ = os.path.join(HERE, "../../01_PROJECTS", CFG[0])
LEAD, TAIL, MAX_SHOT = 0.2, (0.75 if os.environ.get("EP") in ("castle", "mall", "airport") else 0.45), 4.8
PRE = {"S01": 1.0} if EP == "museum" else {"S01": 0.6}   # S01 opens on a black screen with the visor clank before the first word


def build():
    src = json.load(open(os.path.join(PROJ, CFG[1])))
    nd = {"castle": "10_Audio/narration_v7", "mall": "10_Audio/narration_v1", "airport": "10_Audio/narration_v1"}.get(EP, "10_Audio/narration")
    durs = json.load(open(os.path.join(PROJ, nd, "narration_durations_v1.json")))
    t = 0.0
    out = []
    last_id = src["scenes"][-1]["id"]   # the end-screen scene (its pause is the exempt 20 s hold)
    for s in src["scenes"]:
        sid = s["id"]
        narr = durs[sid]
        lead = LEAD + PRE.get(sid, 0)
        speak = lead + narr + TAIL
        pause = s.get("pause_after_s", 0.0) or 0.0
        if EP in ("mall", "airport") and sid == last_id and pause == 0.0:
            pause = 20.0       # same 20 s end-screen hold as the castle episode (script v2 left it at 0)
        n = len(s["shots"])
        shares = [speak / n] * n
        if s["type"] == "choice":
            pass                          # silent hold on the A/B cards is added below as its own shot
        elif sid == last_id:
            pass                          # end screen added below as its own exempt shot
        else:
            shares[-1] += pause
        shots = []
        st = t
        for i, (desc, d) in enumerate(zip(s["shots"], shares)):
            parts = max(1, math.ceil(d / MAX_SHOT))
            for p in range(parts):
                shots.append(dict(id=f"{sid}_{i + 1}{'abcdefgh'[p] if parts > 1 else ''}", shot=i + 1, part=p,
                                  parts=parts, desc=desc, start=round(st, 3), dur=round(d / parts, 3)))
                st += d / parts
        if s["type"] == "choice" and pause:
            shots.append(dict(id=f"{sid}_hold", shot=len(s["shots"]) + 1, part=0, parts=1,
                              desc="Choice cards hold: ticking clock, music and narration silent",
                              start=round(st, 3), dur=pause, hold=True))
            st += pause
        if sid == last_id:
            shots.append(dict(id=f"{sid}_end", shot=len(s["shots"]) + 1, part=0, parts=1, desc="End screen (exempt hold)",
                              start=round(st, 3), dur=pause, exempt=True))
            st += pause
        sc = dict(s)
        sc.update(start=round(t, 3), narration_s=narr, narration_offset=round(lead, 3), dur=round(st - t, 3),
                  audio=f"{nd}/{sid}_v1.wav", shot_list=shots)
        out.append(sc)
        t = st
    res = dict(src)
    res.pop("scenes")
    res.update(voice="am_fenrir (Kokoro v1.0, local)", total_s=round(t, 3), scenes=out)
    p = os.path.join(PROJ, CFG[2])
    json.dump(res, open(p, "w"), indent=1, ensure_ascii=False)
    return res


if __name__ == "__main__":
    r = build()
    nshots = sum(len(s["shot_list"]) for s in r["scenes"])
    longest = max(sh["dur"] for s in r["scenes"] for sh in s["shot_list"] if not sh.get("exempt"))
    print("total", round(r["total_s"], 1), "s =", f"{int(r['total_s'] // 60)}:{r['total_s'] % 60:04.1f}",
          "| shots", nshots, "| longest", longest)
