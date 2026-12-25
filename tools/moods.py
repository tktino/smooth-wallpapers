#!/usr/bin/env python3
"""Day and night for every live wallpaper. Each make.py draws its picture in the light it was made for; this draws the other one.

  python3 tools/moods.py               what is missing or older than its make.py
  python3 tools/moods.py id id ...     these, again
  python3 tools/moods.py --draft id    quick and rough, to look at

`light` in wallpaper.json says which one the make.py draws: "day" or "night". What is not there yet is measured and written
down once; correct it by hand where it is wrong. `one light` in it as true leaves a wallpaper out, where two make no sense.
Scenes from paint.py are lit again by the sun or the moon. Flat drawings get their colors changed. What shines by itself
stays as it is: see shining() in kit.py."""
import json, os, pathlib, re, runpy, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent


def own(d):
    """The light a wallpaper was made for."""
    f = d / "wallpaper.json"
    o = json.loads(f.read_text())
    if "light" not in o:
        from PIL import Image
        im = Image.open(d / "preview/tall.webp").convert("L")
        w, h = im.size
        mean = lambda b: sum(i * n for i, n in enumerate(im.crop(b).histogram())) / ((b[2] - b[0]) * (b[3] - b[1]))
        o["light"] = "night" if mean((0, 0, w, h * 3 // 10)) * 0.6 + mean((0, 0, w, h)) * 0.4 < 78 else "day"
        f.write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
    return o["light"], o.get("one light", False)


def draw(name, mood, draft):
    """In a process of its own: the make.py with the other light."""
    sys.path.insert(0, str(ROOT / "tools"))
    import kit
    f = ROOT / "wallpapers" / name / "make.py"
    text = f.read_text()

    def wall(m):                                                 # the plain wall over a room, which pictures fade into
        return m[1] + kit.plaster(m[2])
    text = re.sub(r'^(WALL = ")(#[0-9A-Fa-f]{6})', wall, text, flags=re.M)
    if draft:
        import paint
        full = paint.Scene.picture
        paint.Scene.picture = lambda self, w, h, eye, to, scale, still=(.5, .5), sharp=3, back=None: full(self, w, h, eye, to, scale, still, 1, back)
    sys.argv = [str(f)]
    exec(compile(text, str(f), "exec"), {"__name__": "__main__", "__file__": str(f)})


def main():
    if os.environ.get("MOOD"):
        return draw(sys.argv[1], os.environ["MOOD"], "--draft" in sys.argv)
    ids = [a for a in sys.argv[1:] if a[0] != "-"]
    todo = []
    for f in sorted(ROOT.glob("wallpapers/*/make.py")):
        d = f.parent
        if not (d / "live.json").exists() or ids and d.name not in ids:
            continue
        light, one = own(d)
        other = "day" if light == "night" else "night"
        out = d / f"live-{other}.json"
        if not one and (ids or not out.exists() or out.stat().st_mtime < f.stat().st_mtime):
            todo.append((d.name, other))

    def run(job):
        r = subprocess.run([sys.executable, __file__, job[0], *[a for a in sys.argv[1:] if a[0] == "-"]], env={**os.environ, "MOOD": job[1]}, capture_output=True, text=True)
        print((r.stdout.strip().splitlines() or [""])[-1] if not r.returncode else f"{job[0]}: {r.stderr.strip().splitlines()[-1]}", flush=True)
        return r.returncode
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        if any(pool.map(run, todo)):
            sys.exit(1)


main()
