#!/usr/bin/env python3
"""One size of dot for each picture. Sprites that are finer than the dot of their picture are drawn again on its grid.

  python3 tools/grid.py            all wallpapers and looks
  python3 tools/grid.py id id ...  these wallpapers

What is on the grid already stays as it is, so it can run as often as you like. kit.py does it whenever it saves."""
import json, math, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
USUAL = 5 / 3                                                    # the dot of paint.py
LEAST = 0.4                                                      # a dot is there when this much of it was covered, so thin lines stay


def dot(o):
    """The dot this picture should have: the one most of it is drawn with, or the usual one where a coarser ground lies behind a finer picture."""
    much = {}
    for n in o["layers"]:
        if n["kind"] == "pixels":
            much[n["cell"]] = much.get(n["cell"], 0) + sum(c in n["colors"] for r in n["rows"] for c in r)
    if not sum(much.values()):
        return None
    most = max(much, key=much.get)
    usual = [c for c in much if abs(c - USUAL) < 0.01]
    return usual[0] if usual and most > USUAL and sum(much[c] for c in usual) * 20 >= sum(much.values()) else most


def shares(first, size, n, m):
    """How much of each of n old pixels lies in each of m new ones. The old ones begin at `first` and are `size` wide, in new ones."""
    a = first + np.arange(n) * size
    j = np.arange(m)[:, None]
    return np.clip(np.minimum(a + size, j + 1) - np.maximum(a, j), 0, None)


def covered(at, ink, across, down):
    """How much of each new dot was covered, and the mean color there."""
    there = down @ (at >= 0).astype(float) @ across.T
    rgb = np.where((at >= 0)[..., None], ink[at], 0)
    return there, np.stack([down @ rgb[..., i] @ across.T for i in range(3)], -1) / np.maximum(there, 1e-9)[..., None]


def again(n, d):
    """The layer `n` with dots of `d` units."""
    rows, k = n["rows"], n["cell"] / d
    w, h = max(map(len, rows)), len(rows)
    names = list(n["colors"])
    ink = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in n["colors"].values()], float)
    at = np.full((h, w), -1)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in n["colors"]:
                at[y, x] = names.index(c)
    hold, off = n.get("hold", [0.5, 0.5]), n.get("off", [0, 0])
    if n.get("tile") or any(m["what"] in ("turn", "scale") for m in n.get("moves", [])):
        size = [max(1, round(w * k)), max(1, round(h * k))]      # it turns around its middle or repeats, so its shape has to stay
        across, down = shares(0, size[0] / w, w, size[0]), shares(0, size[1] / h, h, size[1])
        fix = w * k / size[0]                                    # what the rounding took away or gave, where a move sets the size
        more = {"moves": [{**m, "keys": [[a, round(v * fix, 4)] for a, v in m["keys"]]} if m["what"] == "scale" else m for m in n.get("moves", [])]} if "moves" in n else {}
    else:
        p = [off[0] / d - hold[0] * w * k, off[1] / d - hold[1] * h * k]      # pieces of one picture meet on the same grid
        a = [math.floor(v + 1e-6) for v in p]
        size = [math.ceil(p[0] - a[0] + w * k - 1e-6), math.ceil(p[1] - a[1] + h * k - 1e-6)]
        across, down = shares(p[0] - a[0], k, w, size[0]), shares(p[1] - a[1], k, h, size[1])
        more = {"off": [round(a[0] * d, 3), round(a[1] * d, 3)], "hold": [0, 0]}
    with np.errstate(all="ignore"):                              # numpy on a Mac warns about nothing here
        there, mean = covered(at, ink, across, down)
    mid = at[down.argmax(1)][:, across.argmax(1)]                # half the mean, half the pixel that covers most: eyes stay bright and edges hard
    mean = np.where((mid >= 0)[..., None], (mean + ink[mid]) / 2, mean)
    pick = ((mean[:, :, None] - ink[None, None]) ** 2).sum(-1).argmin(-1)
    on = there >= LEAST
    if not on.any():
        on = there >= there.max() - 1e-9
    blank = next(c for c in ". _" if c not in n["colors"])
    out = ["".join(names[i] if s else blank for i, s in zip(*r)) for r in zip(pick, on)]
    used = set("".join(out))
    return {**n, "rows": out, "colors": {c: v for c, v in n["colors"].items() if c in used}, "cell": d, **more}


def even(o):
    """The picture `o` with nothing finer than its dot."""
    d = dot(o)
    if not d:
        return o
    small = lambda n: n["kind"] == "pixels" and n["cell"] < d * 0.995 or n["kind"] == "scatter" and n["cell"] < d * 0.8

    def larger(n):                                               # larger stars, but as much light in all
        return again(n, d) if n["kind"] == "pixels" else {**n, "count": max(1, round(n["count"] * (n["cell"] / d) ** 2)), "cell": d}
    return {**o, "layers": [larger(n) if small(n) else n for n in o["layers"]]} if any(map(small, o["layers"])) else o


def floor(o):
    """What lies below the painted picture gets the color of the picture's lowest rows. Very tall phones see a little of it."""
    from smooth_live import Live
    W, H, layers = 180, 430, list(o["layers"])
    see = lambda l: np.asarray(Live({**o, "layers": l}).draw(W, H, o.get("still", 0)).convert("RGB"), int)
    for i, n in enumerate(o["layers"]):
        if n["kind"] != "path" or n.get("moves") or not n.get("fill") or "C" in n["d"] or len(n["d"]) > 70 or n.get("alpha", 1) < 1:
            continue
        a, b = (see([*layers[:i], {**n, "fill": c}, *layers[i + 1:]]) for c in ("#FF00FF", "#00FF00"))
        seen = (np.abs(a - b).sum(-1) > 300).mean(1)
        k = next((j for j in range(H) if seen[-1 - j] <= 0.6), H)
        if not 0 < k < 90 or seen[:-k - 3].max(initial=0) >= 0.02:
            continue
        now = see(layers)
        want = now[-k - 5:-k - 1].reshape(-1, 3).mean(0)
        if np.abs(want - now[-1].mean(0)).mean() > 6:
            layers[i] = {**n, "fill": "#%02X%02X%02X" % tuple(int(c) for c in want)}
    return {**o, "layers": layers} if any(a is not b for a, b in zip(layers, o["layers"])) else o


def ready(o):
    """Everything a live file goes through before it is saved."""
    return floor(even(o))


def tidy(f):
    text = f.read_text()
    o = json.loads(text)
    new = ready(o)
    if new is o:
        return 0
    f.write_text(json.dumps(new, separators=(",", ":")) + ("\n" if text.endswith("\n") else ""))
    return 1


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    ids = sys.argv[1:]
    files = [f for i in ids for p in ("live*.json", "scenes/*.json") for f in ROOT.glob(f"wallpapers/{i}/{p}")] if ids else [*ROOT.glob("wallpapers/*/live*.json"), *ROOT.glob("wallpapers/*/scenes/*.json"), *ROOT.glob("looks/*/scenes/*.json")]
    with ProcessPoolExecutor(6) as p:
        print(sum(p.map(tidy, files)), "of", len(files), "changed")
