"""Weather looks: a small world in 14 states and three parts of the day, for a window of 360 by 240 units. See docs/LOOKS.md."""
import json, math, os, pathlib, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import kit
from kit import *
from paint import *
from world import clouds as puffs

STATES = ("clear", "fair", "partly", "cloudy", "fog", "rain", "showers", "sleet", "snow", "storm", "hot", "frost", "wind")
PARTS = ("day", "dusk", "night")
W, H, CELL, LOOP = 216, 144, 5 / 3, 12
CLOUDS = {"clear": 0, "hot": 0, "frost": 0, "fair": 1, "wind": 1, "partly": 2, "showers": 2, "fog": 3, "cloudy": 3, "rain": 3, "sleet": 3, "snow": 3, "storm": 4}
GROUND = {"day": ("#4E9BE8", "#9AD0F6", "#DDF2FA"), "dusk": ("#4A4A98", "#D8788E", "#FFC48A"), "night": ("#0C1236", "#1E2A62", "#3E4C8C")}
MURK = {"day": ("#8496AA", "#A8B8C8", "#CBD6DE"), "dusk": ("#4E4668", "#84688A", "#C08A88"), "night": ("#0C1230", "#182148", "#2A3664")}
DARK = {"day": ("#3E4A5E", "#5A687C", "#8494A2"), "dusk": ("#282440", "#463C5C", "#705470"), "night": ("#060918", "#0E1430", "#1C2646")}
PUFF = {"day": ("#FFFFFF", "#DCE8F4", "#92B0D2"), "dusk": ("#FFD8A8", "#EC929A", "#805E9E"), "night": ("#8494C8", "#46568E", "#202C5E")}
DULL = {"day": ("#E2E8EE", "#B0BCC8", "#7E8A9A"), "dusk": ("#D0A4A0", "#8E7290", "#544A70"), "night": ("#4C5A86", "#2C3862", "#161E40")}
GRIM = {"day": ("#8D98A8", "#566176", "#30394C"), "dusk": ("#8E6A80", "#4E4262", "#2B2644"), "night": ("#38426A", "#1C2446", "#0A0E24")}
WET = ("rain", "showers", "sleet", "storm")


def over(a, b, m):
    """Picture b over a where the mask (0 to 1) says so."""
    return a * (1 - m[..., None]) + b * m[..., None]


def lone(pic, mask):
    """A cloud by itself: the strip is turned until its ends are empty."""
    i = int(np.convolve(np.tile(mask.sum(0), 2), np.ones(9), "same")[9:9 + mask.shape[1]].argmin()) + 9
    pic, mask = np.roll(pic, -i, 1), np.roll(mask, -i, 1).copy()
    k = mask.sum(0)
    for e in (range(mask.shape[1]), range(mask.shape[1] - 1, -1, -1)):   # what still touches an end goes
        for x in e:
            if k[x] < 2:
                break
            mask[:, x] = False
    on = np.where(mask.any(0))[0]
    return pic[:, on.min():on.max() + 1], mask[:, on.min():on.max() + 1]


def disc(c, x, y, r, color, soft=0.6):
    j, i = np.mgrid[0:c.shape[0], 0:c.shape[1]] + 0.5
    return over(c, np.broadcast_to(rgb8(color), c.shape), np.clip((r - np.hypot(i - x, j - y)) / soft + 0.5, 0, 1))


def rgb8(h):
    """A color as the eye sees it, 0 to 1, the way finished pictures have them."""
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def heaven_(state, part, sun=(158, 34), lamp=None, seed=3):
    """The sky as a picture of W by H. lamp(c, x, y, part) may draw another sun and moon."""
    n = CLOUDS[state]
    cols = (GROUND, GROUND, GROUND, MURK, DARK)[n][part]
    if state == "hot" and part == "day":
        cols = ("#F0A04E", "#FFD080", "#FFF0BE")
    if state == "frost":
        cols = {"day": ("#7EB4E8", "#BEE0F6", "#F2FAFF"), "dusk": ("#5A5CA8", "#C898C8", "#FFD8D0"), "night": ("#0A1440", "#22407A", "#5E8CB8")}[part]
    y, x = np.mgrid[0:H, 0:W] + 0.5
    d = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    k = np.round((y / H * 1.15 + (d - 0.5) * 0.10) * 22) / 22
    c = np.stack([np.interp(k, (0, 0.55, 1), [rgb8(q)[i] for q in cols]) for i in range(3)], -1)
    if part == "night" and n < 3:
        r = np.random.RandomState(seed)
        for _ in range(60 if n < 2 else 28):
            a, b, l = int(r.rand() * W), int(r.rand() ** 1.4 * H * 0.8), r.rand()
            c[b, a] = c[b, a] * (1 - l) + np.array([1, 0.97, 0.88]) * l
    if n < 3:
        if lamp:
            c = lamp(c, *sun, part)
        elif part == "night":
            r = np.hypot(x - sun[0], y - sun[1])
            c = np.clip(c + 0.26 * np.clip(1 - r / 34, 0, 1)[..., None] ** 2 * rgb8("#BCD0FF"), 0, 1)
            moon = np.clip(12.5 - r, 0, 1) * np.clip(np.hypot(x - sun[0] + 6.5, y - sun[1] + 3.5) - 11.5, 0, 1)
            shade = 0.86 + 0.16 * rough(x * 0.35, y * 0.35)
            c = over(c, rgb8("#FFF4D0") * shade[..., None], moon)
        else:
            y1 = sun[1] + (34 if part == "dusk" else 0)
            r = np.hypot(x - sun[0], y - y1)
            c = np.clip(c + (0.62 if state == "hot" else 0.42) * np.clip(1 - r / (62 if state == "hot" else 46), 0, 1)[..., None] ** 2 * rgb8("#FFE08A"), 0, 1)
            c = disc(c, sun[0], y1, 13 if state == "hot" else 11.5, "#FFD24E" if part == "day" else "#FF9A5A")
            c = disc(c, sun[0] - 1.5, y1 - 1.5, 9.0, "#FFF0A8" if part == "day" else "#FFC27A")
    if state == "showers" and part != "night":                   # the sun comes through: a rainbow
        r = np.hypot(x - 70, (y - 150) * 1.0)
        for i, q in enumerate(("#F0605A", "#F8A24A", "#F8E05A", "#6AD07A", "#5AA8F0", "#8E70E0")):
            c = over(c, np.broadcast_to(rgb8(q), c.shape), 0.62 * ((r < 118 - i * 2.4) & (r >= 115.6 - i * 2.4)))
    return np.clip(c, 0, 1)


def cover_(state, part, seed=3):
    """Rows of clouds: a list of (picture, mask, top), each one W wide and without a seam."""
    n = CLOUDS[state]
    kinds = {0: (), 1: ((34, 2, 40, PUFF, {}),), 2: ((48, 3, 14, PUFF, {}), (30, 3, 52, PUFF, {})), 3: ((58, 4, -16, DULL, dict(full=True)),), 4: ((64, 4, -14, GRIM, dict(full=True, thick=1.5)),)}[n]
    return [(*puffs(W, h, seed + i, *col[part], many=many, **how), top) for i, (h, many, top, col, how) in enumerate(kinds)]


def lamps_(state, part):
    """How the light falls outside: arguments for a Scene."""
    n = CLOUDS[state]
    if part == "day":
        o = dict(warm="#FFF0D2", bright=1.30, cool="#A6C8F4", dim=0.80)
    elif part == "dusk":
        o = dict(warm="#FFB478", bright=1.10, cool="#9080C8", dim=0.70)
    else:
        o = dict(warm="#B4CCFF", bright=0.50, cool="#5068C8", dim=0.46)
    if n >= 3:
        o["bright"] *= 0.42 if n == 3 else 0.22
        o["dim"] *= 1.12 if n == 3 else 0.82
        o["cool"] = {"day": "#C2CEDC", "dusk": "#A08CB4", "night": "#5868B4"}[part]
    if state == "hot":
        o["bright"] *= 1.15
    return o


# ---- What falls. Each is a list of layers that come back to where they were after LOOP seconds
def falls(kind, much, box_=(0, 0, 360, 240), part="day", depth=0.6, slant=0.18, size=1.0):
    """kind: rain, sleet, snow; much: 0 to 2. box_: where it can be seen, in units from the upper left corner."""
    x0, y0, x1, y1 = box_
    r = np.random.RandomState(11 + much)
    many = {"rain": (26, 46, 74), "sleet": (26, 42, 60), "snow": (24, 44, 72)}[kind][much]
    many = max(5, round(many * (x1 - x0) * (y1 - y0) / 86400 * (1.0 if x1 - x0 > 300 else 2.6)))
    ink = {"day": ("#FFFFFF", "#4E86C4" if kind != "snow" else "#FFFFFF"), "dusk": ("#FFEADC", "#D8C8EC"), "night": ("#E4ECFF", "#9CB4EC")}[part]
    out = []
    if x1 - x0 > 300:                                            # many: some share a sprite, so there are never too many layers
        groups = {"rain": 9, "sleet": 10, "snow": 10}[kind]
        each, wide, high = math.ceil(many / groups), 200, 42
        for i in range(groups):
            ice, near_ = kind == "snow" or kind == "sleet" and i % 2, i % 4 >= 2
            g = [["."] * wide for _ in range(high)]
            for j in range(each):
                a, b = int((j + r.rand()) / each * (wide - 6)), int(r.rand() * (high - 14))
                if ice:
                    dots_ = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)] if near_ and j % 2 else [(0, 0), (1, 0), (0, 1), (1, 1)] if near_ or j % 2 else [(0, 0)]
                else:
                    long = (4, 6, 9)[much] + 3 * near_
                    lean = 4 if slant > 0.25 else 2 if slant else 0
                    dots_ = [(lean - round(lean * q / long), q) for q in range(long)]
                for u, v in dots_:
                    g[b + v][a + u] = "x"
            p = round((i * 0.618034) % 1, 3)
            every = LOOP / (2 if near_ else 1) if kind == "snow" else LOOP / 4 if ice else LOOP / (16 if near_ else 12)
            far = 0 if ice else (y1 - y0) * slant
            x = -30 + (i * 0.382 % 1) * 70
            moves = [move("y", every, y0 - high * CELL, y1, phase=p, ease="line")]
            moves.append(move("x", every, -8, 8, -8, phase=round(i * 0.29 % 1, 2)) if ice else move("x", every, far / 2, -far / 2, phase=p, ease="line"))
            out.append(pixels(["".join(q) for q in g], {"x": ink[0] if ice or near_ else ink[1]}, CELL, depth, (0, 0), (round(x, 1), 0), (0, 0), alpha=0.95 if ice else 0.8 if near_ else 0.55, moves=moves))
        return out
    fades = lambda every, p: move("alpha", every, (0, 0), (0.1, 1), (0.86, 1), (1, 0), phase=p, ease="line")      # it starts and ends inside the picture, so softly
    for i in range(many):
        ice = kind == "snow" or kind == "sleet" and i % 2
        near_ = r.rand()
        x, p = x0 + (i + r.rand()) / many * (x1 - x0), round(float((i * 0.618034 + r.rand() * 0.1) % 1), 3)
        if ice:
            every = LOOP / (2 if near_ > 0.5 else 1) if kind == "snow" else LOOP / 4
            rows = [".x.", "xxx", ".x."] if near_ > 0.72 else ["xx", "xx"] if near_ > 0.35 else ["x"]
            sway = 5 + 6 * r.rand()
            moves = [move("y", every, y0 - 6, y1 + 6, phase=p, ease="line"), move("x", every, -sway, sway, -sway, phase=round(float(r.rand()), 3)), fades(every, p)]
            out.append(pixels(rows, {"x": ink[0]}, CELL * size, depth, (0, 0), (round(x, 1), 0), alpha=0.95, moves=moves))
        else:
            every = LOOP / (16 if near_ > 0.5 else 12)
            long = (4, 6, 9)[much] + (3 if near_ > 0.5 else 0)
            rows = ["." * (2 - round(2 * j / long)) + "x" + "." * round(2 * j / long) for j in range(long)] if slant else ["x"] * long
            far = (y1 - y0) * slant
            moves = [move("y", every, y0 - 12, y1 + 12, phase=p, ease="line"), move("x", every, far / 2, -far / 2, phase=p, ease="line"), fades(every, p)]
            out.append(pixels(rows, {"x": ink[1] if near_ < 0.5 else ink[0]}, CELL * size, depth, (0, 0), (round(x, 1), 0), alpha=0.55 if near_ < 0.5 else 0.8, moves=moves))
    return out


def haze(part, tops=((30, 0.55), (74, 0.7), (112, 0.85)), depth=0.7, seed=4):
    """Fog in soft banks: scattered pixels, no edges. tops: (first row, how thick)."""
    col = {"day": ("#E4EBF0", "#F4F8FA"), "dusk": ("#D8B8C0", "#F0D4CC"), "night": ("#46548A", "#6474AC")}[part]
    y, x = np.mgrid[0:H, 0:W]
    a = x / W * 2 * math.pi
    d = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    out = []
    for i, (top, thick) in enumerate(tops):
        n = rough(np.cos(a) * 2.2 + 9 * i + seed, np.sin(a) * 2.2, y * 0.045 + i, 4)
        k = np.clip(1 - np.abs(y - top - 18) / 30, 0, 1) ** 0.7
        v = np.clip(k * (0.35 + 1.5 * (n - 0.25)), 0, 1) * thick
        for s, (cut, c) in enumerate(((0.16, col[0]), (0.30, col[0]), (0.44, col[1]), (0.58, col[1]))):
            on = v + (d - 0.5) * 0.07 > cut
            ys = np.where(on.any(1))[0]
            if not len(ys):
                continue
            rows = ["".join("x" if q else "." for q in r) for r in on[ys.min():ys.max() + 1]]
            far = 16 - 7 * i
            k = math.ceil(far / CELL) + 1                        # a little longer than the window, so its ends never show
            rows = [r[-k:] + r + r[:k] for r in rows]
            out.append(pixels(rows, {"x": c}, CELL, depth, (0, 0), (-k * CELL, ys.min() * CELL), (0, 0), alpha=0.30, moves=[move("x", LOOP, -far, far, -far, phase=round(0.31 * i, 2))]))
    return out


def steam(x, y, every=6, phase=0.0, color="#FFFFFF", depth=0.6, alpha=0.6):
    """A thread of steam in the pixels of the picture."""
    g = [["."] * 11 for _ in range(26)]
    for j in range(26):
        a = 5 + 3.2 * math.sin(j * 0.42) * (1 - j / 40)
        for i in range(11):
            if abs(i - a) < 1.5 - 0.5 * abs(j - 13) / 13 and ((i + j) % 2 or abs(j - 13) < 8):
                g[j][i] = "x"
    return pixels(["".join(r) for r in g], {"x": color}, CELL, depth, (0, 0), (x, y), (0.5, 1), moves=[move("alpha", every, (0, 0), (0.3, alpha), (1, 0), phase=phase), move("y", every, 6, -16, phase=phase, ease="line")])


def flash(color="#E8EEFF", depth=0.55):
    """The sky is bright for a moment, twice in twelve seconds and never more often."""
    return [path(rect(-600, -400, 1200, 800), color, depth, (0.5, 0.5), alpha=0.34, moves=[move("alpha", LOOP, (0, 0), (0.250, 0), (0.256, 1), (0.275, 0.2), (0.285, 0), (0.70, 0), (0.706, 0.8), (0.73, 0), (1, 0), ease="line")])]


def bolt(x, y, k=1.0, depth=0.12):
    pts = [(4, 0), (-9, 22), (-1, 21), (-9, 48), (13, 15), (4, 16), (12, 0)]
    d = poly([(a * k, b * k) for a, b in pts])
    seen = [move("alpha", LOOP, (0, 0), (0.2475, 0), (0.2495, 1), (0.30, 1), (0.302, 0), (0.698, 0), (0.70, 1), (0.74, 1), (0.742, 0), (1, 0), ease="step")]
    g = [["."] * 24 for _ in range(50)]
    im = Image.new("L", (24, 50))
    ImageDraw.Draw(im).polygon([(12 + a, b) for a, b in pts], fill=255)
    a = np.array(im) > 0
    rows = ["".join("y" if a[j, i] and not (a[j, max(0, i - 1)] and a[j, min(23, i + 1)]) else "w" if a[j, i] else "." for i in range(24)) for j in range(50)]
    return [pixels(rows, {"y": "#FFC83E", "w": "#FFF8D0"}, CELL * k, depth, (0, 0), (x, y), (0.5, 0), moves=seen)]


def view(scene, eye, to, scale, still, sky, front=None, back=None, sharp=3):
    """A Scene over the sky picture."""
    p, a, _ = scene.picture(W, H, eye, to, scale, still, sharp, back)
    return p, a


def bigger(l, k=1.5):
    """Drawn in a window of 360 by 240, kept for one of 540 by 360: a launcher counts 360 units along the shorter side."""
    l = dict(l)
    for a in ("cell", "width"):
        if a in l:
            l[a] = round(l[a] * k, 4)
    if "off" in l:
        l["off"] = [round(v * k, 2) for v in l["off"]]
    if "d" in l:
        l["d"] = re.sub(r"-?\d+\.?\d*", lambda m: f"{float(m[0]) * k:.1f}".rstrip("0").rstrip("."), l["d"])
    if "moves" in l:
        l["moves"] = [{**m, "keys": [[a, round(v * k, 2)] for a, v in m["keys"]]} if m["what"] in ("x", "y") else m for m in l["moves"]]
    return l


def slim(layers, most=60, margin=6):
    """The same picture in less room: dots that something solid always covers are left out, and a sprite with much empty ground becomes several tight ones."""
    plain = lambda l: "_tag" not in l and l["kind"] == "pixels" and not l.get("tile") and l.get("at") == [0, 0] and l.get("hold") == [0, 0] and not any(m["what"] in ("scale", "turn") for m in l.get("moves", []))
    fixed = lambda l: plain(l) and not l.get("moves")
    cells = lambda l: np.array([list(r.ljust(max(map(len, l["rows"])), ".")) for r in l["rows"]])
    work = [[l, cells(l), 0, 0] if plain(l) else [l, None, 0, 0] for l in layers]
    for i, (l, a, _, _) in enumerate(work):
        if a is None:
            continue
        a[~np.isin(a, list(l["colors"]))] = "."
        if not fixed(l):
            continue
        c, hidden = l["cell"], np.zeros(a.shape, bool)
        for m, b, _, _ in work[i + 1:]:
            if b is None or not fixed(m) or m["cell"] != c or m.get("alpha", 1) not in (None, 1, 1.0):
                continue
            u, v = (m["off"][0] - l["off"][0]) / c, (m["off"][1] - l["off"][1]) / c
            if abs(u - round(u)) > 1e-3 or abs(v - round(v)) > 1e-3:
                continue
            on = np.pad(np.isin(b, [k for k, x in m["colors"].items() if len(x) == 7]), 1)
            for _ in range(margin):                               # a tilt may shift layers a little, so never right up to the edge
                on = on & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
            on, u, v = on[1:-1, 1:-1], round(u), round(v)
            y0, y1, x0, x1 = max(0, v), min(a.shape[0], v + b.shape[0]), max(0, u), min(a.shape[1], u + b.shape[1])
            if y1 > y0 and x1 > x0:
                hidden[y0:y1, x0:x1] |= on[y0 - v:y1 - v, x0 - u:x1 - u]
        a[hidden] = "."

    # Sprites that stand still, with nothing that moves between them, become one.
    letters = [chr(c) for c in [*range(48, 58), *range(65, 91), *range(97, 123), *range(161, 383)] if c != 173]
    solid = lambda l: fixed(l) and l.get("alpha", 1) in (None, 1, 1.0) and all(len(x) == 7 for x in l["colors"].values())
    j = 0
    while j < len(work):
        l, b = work[j][:2]
        for i in range(j - 1, -1, -1) if b is not None and solid(l) else ():
            m, a = work[i][:2]
            if a is None or not solid(m) or m["cell"] != l["cell"]:
                break
            c = m["cell"]
            u, v = (l["off"][0] - m["off"][0]) / c, (l["off"][1] - m["off"][1]) / c
            if abs(u - round(u)) > 1e-3 or abs(v - round(v)) > 1e-3:
                break
            u, v = round(u), round(v)
            x0, y0, x1, y1 = min(0, u), min(0, v), max(a.shape[1], u + b.shape[1]), max(a.shape[0], v + b.shape[0])
            colors = sorted({m["colors"][k] for k in np.unique(a) if k != "."} | {l["colors"][k] for k in np.unique(b) if k != "."})
            if x1 - x0 <= 256 and y1 - y0 <= 256 and len(colors) <= len(letters):
                of, both = dict(zip(colors, letters)), np.full((y1 - y0, x1 - x0), ".")
                for q, pic, x, y in ((m, a, -x0, -y0), (l, b, u - x0, v - y0)):
                    part = both[y:y + pic.shape[0], x:x + pic.shape[1]]
                    for k in np.unique(pic):
                        if k != ".":
                            part[pic == k] = of[q["colors"][k]]
                work[i] = [{**m, "colors": {k: c_ for c_, k in of.items()}, "off": [m["off"][0] + x0 * c, m["off"][1] + y0 * c]}, both, 0, 0]
                del work[j]
                j -= 1
                break
            if u < a.shape[1] and u + b.shape[1] > 0 and v < a.shape[0] and v + b.shape[0] > 0:
                break                                             # they overlap, so the order matters
        j += 1

    def tight(a, x, y):
        on = a != "."
        if not on.any():
            return None
        r, q = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
        return a[r[0]:r[-1] + 1, q[0]:q[-1] + 1], x + int(q[0]), y + int(r[0])

    def best(l, a):
        """The cut that saves the most, in bytes."""
        extra = len(json.dumps({k: v for k, v in l.items() if k != "rows"}, separators=(",", ":"))) + 14
        size = lambda b: 0 if b is None else b[0].shape[0] * (b[0].shape[1] + 3)
        whole, top = size((a, 0, 0)), (0, None)
        for axis in (0, 1):
            for k in range(1, a.shape[axis]):
                two = (a[:k], a[k:]) if axis == 0 else (a[:, :k], a[:, k:])
                gain = whole - size(tight(two[0], 0, 0)) - size(tight(two[1], 0, 0)) - extra
                if gain > top[0]:
                    top = gain, (axis, k)
        return top
    out = []
    for l, a, _, _ in work:
        t_ = None if a is None else tight(a, 0, 0)
        if a is None:
            out.append([l, None, 0, 0, (0, None)])
        elif t_:
            out.append([l, *t_, best(l, t_[0])])
    while len(out) < most:
        i = max(range(len(out)), key=lambda i: out[i][4][0])
        l, a, x, y, (gain, cut) = out[i]
        if gain < 100:
            break
        axis, k = cut
        two = (tight(a[:k], x, y), tight(a[k:], x, y + k)) if axis == 0 else (tight(a[:, :k], x, y), tight(a[:, k:], x + k, y))
        out[i:i + 1] = [[l, *b, best(l, b[0])] for b in two if b]
    done = []
    for l, a, x, y, _ in out:
        if a is not None:
            used = set(a.ravel())
            l = {**l, "rows": ["".join(r) for r in a], "colors": {k: v for k, v in l["colors"].items() if k in used}, "off": [round(l["off"][0] + x * l["cell"], 2), round(l["off"][1] + y * l["cell"], 2)]}
        done.append(spell(l))
    return done


def middle(layers):
    """Counted from the middle of the window, so that a place that is narrower or lower loses as much on both sides. The 0.6
    keeps every sprite off the edge between two dots, where some would go one way and some the other."""
    return [{**l, "at": [0.5, 0.5], "off": [round(l["off"][0] - 269.4, 2), round(l["off"][1] - 179.4, 2)]} if l.get("at") == [0, 0] else l for l in layers]


PLAIN = [chr(c) for c in [*range(48, 58), *range(65, 91), *range(97, 123), *range(33, 48), *range(58, 65), *range(91, 97), *range(123, 127)] if chr(c) not in '".\\']


def short(l):
    """Letters of one byte for the colors that are seen most, others take two."""
    if l["kind"] != "pixels" or all(k.isascii() for k in l["colors"]):
        return l
    text = "".join(l["rows"])
    order = sorted(l["colors"], key=lambda k: -text.count(k))
    of = dict(zip(order, PLAIN + [chr(c) for c in range(161, 383) if c != 173]))
    swap = str.maketrans(of)
    return spell({**l, "rows": [r.translate(swap) for r in l["rows"]], "colors": {of[k]: l["colors"][k] for k in order}})


def edged(o):
    """The first dots stand 0.6 inside the window (see middle), and some launchers round that to a bare line. So what stands
    still there gets one more row above and one more column on the left, and the ground has the colors of the picture."""
    top, left, low = -179.4, -269.4, None
    for i, l in enumerate(o["layers"]):
        if l["kind"] != "pixels" or l.get("moves") or l.get("at") != [0.5, 0.5]:
            continue
        rows, (x, y), c = list(l["rows"]), l["off"], l["cell"]
        wide = max(map(len, rows))
        if abs(y - top) < 0.05:
            if abs(x - left) < 0.05 and low is None:
                inks = [l["colors"][k] for k in rows[0] if k in l["colors"]]
                low = max(sorted(set(inks)), key=inks.count) if inks else None
            rows, y = [rows[0]] + rows, round(y - c, 2)
        if abs(x - left) < 0.05:
            rows, x = [r[:1] + r for r in (q.ljust(wide, ".") for q in rows)], round(x - c, 2)
        o["layers"][i] = {**l, "rows": rows, "off": [x, y]}
    o["layers"] = [short(l) for l in o["layers"]]
    if low:
        o["ground"] = {**o["ground"], "colors": [low, low]}
    return o


def save(d, state, part, layers, colors=("#808080", "#808080")):
    """layers: what draw() gives, or (layers, things) where something answers a finger. Things then have `off`: the layers that rest meanwhile,
    which come on top, or a list of `_tag`s of layers. with_: the `_tag` of a layer that moves and takes the thing along."""
    from grid import ready
    layers, things = layers if isinstance(layers, tuple) else (layers, {})
    big = lambda ls: [bigger({k: v for k, v in l.items() if k[0] != "_" or k == "_tag"}) for l in ls]
    own = [l for t in things.values() for l in t["off"] if isinstance(l, dict)]
    o = {"format": 1, "loop": LOOP, "fps": 30, "clock": 1.0, "still": 3.55, "ground": {"colors": list(colors), "at": [0, 1]}, "layers": slim(big(layers), 60 - len(own)) + [spell(l) for l in big(own)]}
    tags = [l.pop("_tag", None) for l in o["layers"]]
    at, all_ = {}, []
    for l, g in zip(o["layers"], tags):                          # where the marks stood
        if l["kind"] == "mark":
            at[g] = len(all_) - 1
        else:
            all_.append((l, g))
    o["layers"], tags = [l for l, _ in all_], [g for _, g in all_]
    n = len(all_) - len(own)
    o["layers"] = middle(o["layers"])
    o = edged(o)
    (d / "scenes").mkdir(exist_ok=True)
    text = json.dumps(ready(o), separators=(",", ":"), ensure_ascii=False) + "\n"
    (d / "scenes" / f"{state}-{part}.json").write_text(text)
    say = ""
    if things:
        for t in things.values():
            mine = sum(isinstance(l, dict) for l in t["off"])
            t["off"], n = [i for i, g in enumerate(tags) if g and g in [l for l in t["off"] if isinstance(l, str)]] + list(range(n, n + mine)), n + mine
            if t.get("with"):
                t["with"] = tags.index(t["with"])
            if t.get("over"):
                t["over"] = at[t["over"]]
            x, y, w, h = (v * CELL * 1.5 for v in t["box"])
            t["at"], t["box"] = [0.5, 0.5], [round(v, 1) for v in (x - 270, y - 180, w, h)]
            for a in t["answers"]:
                a["layers"] = middle([spell(l) for l in big(a["layers"])])
        (d / "touch").mkdir(exist_ok=True)
        touch = json.dumps({"format": 1, "things": {k: {a: t[a] for a in ("say", "at", "box", "with", "over", "off", "answers") if t.get(a) is not None} for k, t in things.items()}}, separators=(",", ":"), ensure_ascii=False) + "\n"
        (d / "touch" / f"{state}-{part}.json").write_text(touch)
        say = f", touch {len(touch.encode()) // 1024} KB"
    print(f"{d.name} {state} {part}: {len(o['layers'])} layers, {len(text) // 1024} KB{say}", flush=True)


def flat(sheet, pic, mask, depth, **more):
    """A picture of the whole window as layers."""
    return sheet.cut(sheet.rows(pic, mask, 0.02), CELL, depth, (0, 0), (0, 0), (0, 0), **more)


def drift(sheet, rows_of, depth, way=1, alpha=1.0):
    """Clouds that go once around in the loop: far too fast for a sky, so they only sway."""
    out = []
    for i, (pic, mask, top) in enumerate(rows_of):
        far = 5 * (1 + i) * way
        k = math.ceil(abs(far) / CELL) + 1
        r = [q[-k:] + q + q[:k] for q in sheet.rows(pic, mask, 0.03)]
        out += sheet.cut(r, CELL, depth, (0, 0), (-k * CELL, top * CELL), (0, 0), lap=0, alpha=alpha, moves=[move("x", LOOP, -far, far, -far, phase=0.3 * i)])
    return out


def run(file, draw):
    """draw(state, part) gives layers. Without arguments: all of them, side by side."""
    d = pathlib.Path(file).resolve().parent
    if len(sys.argv) > 2:
        save(d, *sys.argv[1:3], draw(*sys.argv[1:3]))
        return
    from concurrent.futures import ThreadPoolExecutor
    want = sys.argv[1:]
    jobs = [(s, p) for s in STATES for p in PARTS if not want or s in want or p in want]
    with ThreadPoolExecutor(8) as pool:
        bad = [j for j, r in zip(jobs, pool.map(lambda j: subprocess.run([sys.executable, str(file), *j]).returncode, jobs)) if r]
    if bad:
        print("WRONG", bad)
        sys.exit(1)


# ---- python3 tools/looks.py: looks at every file of every look, and writes looks/looks.json
def check(f):
    import build
    build.wrong.clear()
    name, text = f"{f.parent.parent.name} {f.stem}", f.read_text()
    o = json.loads(text)
    build.need(len(text) <= 256 * 1024, f"{name}: {len(text) // 1024} KB, 256 at most")
    build.need(len(o["layers"]) <= 64, f"{name}: {len(o['layers'])} layers, 64 at most")
    build.SEAMS = [(271, 181), (181, 181)]                       # a look is shown on a card or in a square, never on a whole phone
    build.check_loop(name, o)
    t = f.parent.parent / "touch" / f.name
    if t.exists():
        import touch
        touch.check(o, t, f"{name} touch", build.wrong)
    return name, list(build.wrong)


if __name__ == "__main__":
    import hashlib
    from concurrent.futures import ProcessPoolExecutor
    root = pathlib.Path(__file__).resolve().parents[1]
    about = json.loads((root / "looks" / "about.json").read_text())
    files = [root / "looks" / a["id"] / "scenes" / f"{s}-{p}.json" for a in about for s in STATES for p in PARTS]
    wrong = [f"missing: {f.relative_to(root)}" for f in files if not f.exists()]
    for a in about:
        room = sum(f.stat().st_size for f in files if f.exists() and f.parent.parent.name == a["id"])
        if room > 4_000_000:
            wrong.append(f"{a['id']}: {room / 1e6:.2f} MB, 4 at most: the launcher fetches a look whole")
        near = {f.stem for f in (root / "looks" / a["id"] / "touch").glob("*.json")}
        if near and len(near) != len(STATES) * len(PARTS):
            wrong.append(f"{a['id']}: {len(near)} files in touch, one for each scene or none")
    print(*[f"WRONG {w}" for w in wrong], sep="\n", end="\n" * bool(wrong))
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        for name, w in pool.map(check, [f for f in files if f.exists()]):
            if w:
                print(f"WRONG {w[0]}" + f" (and {len(w) - 1} more)" * (len(w) > 1), flush=True)
            wrong += w
    if wrong:
        sys.exit(1)
    entry = lambda f: {"path": str(f.relative_to(root)), "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
    from smooth_live import Live
    for a in about:
        look = root / "looks" / a["id"]
        o = json.loads((look / "scenes" / "fair-day.json").read_text())
        im = Live(o).draw(1080, 720, o["still"]).convert("RGB").resize((360, 240), Image.LANCZOS)
        if not (look / "preview.webp").exists() or np.abs(np.asarray(Image.open(look / "preview.webp").convert("RGB"), float) - np.asarray(im, float)).mean() > 4:
            im.save(look / "preview.webp", "WEBP", quality=88, method=6)
        a["preview"] = entry(look / "preview.webp")
        a["bytes"] = sum(f.stat().st_size for f in files if f.parent.parent.name == a["id"])
        a["scenes"] = [{"state": s, "part": p, "live": entry(look / "scenes" / f"{s}-{p}.json")} for s in STATES for p in PARTS]
        if (look / "touch").exists():
            for x in a["scenes"]:
                x["touch"] = entry(look / "touch" / f"{x['state']}-{x['part']}.json")
            a["touch"] = sum(x["touch"]["bytes"] for x in a["scenes"])
            assert a["touch"] <= 6_000_000, f"{a['id']}: {a['touch'] / 1e6:.1f} MB of answers, 6 at most"
    (root / "looks" / "looks.json").write_text(json.dumps({"format": 1, "looks": about}, indent=1) + "\n")
    print(f"{len(about)} looks, {len(files)} scenes, all fine")
