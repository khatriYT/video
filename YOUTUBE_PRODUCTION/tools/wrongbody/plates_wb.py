"""Render every (set, cam, tod) plate the script needs. Skips existing files (never overwritten).
PREVIEW=1 -> small previews in $SCRATCH/prev. Otherwise -> 01_PROJECTS/wrong_body_s1e1/renders/plates/<set>_<cam>_<tod>_v1.png + .json"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1")
prev = os.environ.get("PREVIEW") == "1"
od = os.path.join(os.environ.get("SCRATCH", "/tmp"), "prev") if prev else os.path.join(PROJ, "renders/plates")
os.makedirs(od, exist_ok=True)
V = os.environ.get("PV", "1")
s = json.load(open(os.path.join(PROJ, "wb_script_v1.json")))
combos = sorted({(x["set"], x["cam"], x["tod"]) for x in s["scenes"]})
only = set(sys.argv[1:])
env = dict(os.environ, **({"PW": "960", "PH": "540"} if prev else {}))
for st, cam, tod in combos:
    if only and st not in only:
        continue
    out = os.path.join(od, f"{st}_{cam}_{tod}_v{V}.png")
    if os.path.exists(out):
        continue
    t = time.time()
    p = subprocess.run(["blender", "-b", "-P", os.path.join(HERE, "sets_wb.py"), "--", st, cam, tod, out,
                        out[:-4] + ".json"], capture_output=True, text=True, env=env)
    ok = os.path.exists(out)
    print(st, cam, tod, "OK" if ok else "FAIL", round(time.time() - t), "s", flush=True)
    if not ok:
        print(p.stdout[-1500:], p.stderr[-1500:])
