"""Wallpapers in two lights, day (1) and night (3), on top of craft.py: a fine grain, and scene() that saves only these two."""
import json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
from craft import *
from craft import finish


def fine(a, much=.006, seed=1):
    """Fine grain over the finished picture, so that wide soft shades do not break into rings."""
    r = np.random.default_rng(seed).normal(0, much, a.shape[:2]).astype(F)
    return np.clip(np.clip(a, 0, 1) ** (1 / 2.2) + r[..., None], 0, 1) ** 2.2


def both(file, about, paint, peak, over=1.5, jobs=2, quality=88):
    """As scene() in craft.py. "quick <folder> [wide] [1] [3]" only looks."""
    here = pathlib.Path(file).resolve().parent
    if "quick" in sys.argv:
        name = "wide" if "wide" in sys.argv else "tall"
        for i in [int(v) for v in sys.argv[3:] if v.isdigit()] or [1, 3]: show(paint(name, i, 1.0)[0]).save(pathlib.Path(sys.argv[2]) / f"{here.name}-{name}-{i}.png")
        return
    o = {"id": here.name, "name": about["name"], "kind": "scene", "category": "made-by-hand", **about, "lights": [{"at": i, "tall": f"tall-{i}.webp", "wide": f"wide-{i}.webp", "frontTall": f"front-tall-{i}.webp", "frontWide": f"front-wide-{i}.webp"} for i in (1, 3)],
         "peak": {k: [.5, round(v, 4)] for k, v in peak.items()}, "depthTall": "depth-tall.webp", "depthWide": "depth-wide.webp", "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers"}
    with ProcessPoolExecutor(jobs) as pool: list(pool.map(finish, [(here, paint, n, i, peak[n], over, quality) for n in ("tall", "wide") for i in (1, 3)]))
    (here / "wallpaper.json").write_text(json.dumps(o, indent=2) + "\n"); print(here.name, o["peak"])
