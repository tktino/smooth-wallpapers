"""Wallpapers that follow the world outside: the season, the part of the day and the weather. See docs/LIVING.md.
A place is drawn 16 times, once for each season and part of the day: place(file, view). The weather is drawn once for all
places, by weather/make.py. together() puts a place and a weather into one picture, as the launcher has to do it."""
import json, os, pathlib, subprocess, sys
import numpy as np
from kit import looped, move, path, pixels, rect, spell, stars
from paint import BAYER, F, V, Sheet, chance, fade, mix, rgb, rough, step

SEASONS, PARTS, WEATHERS = ("spring", "summer", "autumn", "winter"), ("dawn", "day", "dusk", "night"), ("clear", "cloudy", "rain", "storm", "snow", "fog")
LOOP = 60                                                        # the same for all, so any two fit together
ROOT = pathlib.Path(__file__).resolve().parent.parent
# From the horizon up, and the light of the sun or the moon
SKY = {"dawn": ("#FFD2A8", "#F2AFB4", "#93A0D6", "#5475BC"), "day": ("#CBE8F8", "#94CBF0", "#4F9BDF", "#2C74C4"), "dusk": ("#FFB868", "#E8748A", "#7A55A2", "#33306E"), "night": ("#33457E", "#1C2C62", "#0E1A44", "#070D2A")}
LIGHT = {"dawn": dict(sun=(-0.75, 0.34, 0.50), warm="#FFC09A", bright=1.00, cool="#8E9ADC", dim=0.66), "day": dict(sun=(-0.48, 0.66, 0.56), warm="#FFF2DA", bright=1.32, cool="#9CC2F2", dim=0.74),
         "dusk": dict(sun=(0.78, 0.30, 0.46), warm="#FF9E60", bright=1.06, cool="#7C6CC0", dim=0.62), "night": dict(sun=(-0.42, 0.62, 0.60), warm="#B8CEFF", bright=0.50, cool="#4458B4", dim=0.40, lift=0.72, pane=1.25)}
LAMPS = {"dawn": 0.55, "day": 0.0, "dusk": 0.9, "night": 1.0}    # how bright windows and lamps are


def heaven(part):
    return fade(list(zip((0, 0.16, 0.45, 1), SKY[part])))


def ground(part, horizon=0.56):
    return list(reversed(SKY[part])), [0, round(horizon * 0.55, 3), round(horizon * 0.84, 3), horizon]


def far_color(c, part, haze=0.0):
    """The color of something far away in this light, with the air in front of it."""
    c = np.asarray(c, F)
    k = {"dawn": V(1.05, 0.82, 0.86), "day": V(1.05, 1.08, 1.12), "dusk": V(0.95, 0.58, 0.66), "night": V(0.10, 0.14, 0.30)}[part]
    return mix(c * k, np.broadcast_to(rgb(SKY[part][1]), c.shape), np.full(c.shape[:-1], haze))


def snowy(base, n, p, much=1.0):
    """Snow on everything that looks up."""
    k = np.clip((n[:, 1] - 0.42 + 0.35 * (rough(p[:, 0] * 2.2, p[:, 2] * 2.2, p[:, 1]) - 0.5)) * 7, 0, 1) * much
    return mix(base, rgb("#EEF3FC") * (0.93 + 0.10 * rough(p[:, 0] * 5, p[:, 2] * 5))[:, None], k)


# ---- Things in the air that belong to a season
def drifting(sprites, colors, cell, at, high, count, times, sway=26, wide=340, seed=0.0, alpha=0.95):
    """Petals and leaves: each falls from below the clock, turns, and fades before it starts again."""
    out = []
    for i in range(count):
        t, x = i / count, (float(chance(i, seed, 1.0)) - 0.5) * wide
        out.append(pixels(sprites[i % len(sprites)], colors[i % len(colors)], cell, 0.72, at, (round(x, 1), 0), moves=[move("y", times, 0, high, phase=t, ease="line"), move("x", times / 2, -sway, sway, -sway, phase=float(chance(i, seed, 2.0))),
                          move("turn", times / 4, -40, 50, -40, phase=float(chance(i, seed, 3.0))), move("alpha", times, (0, 0), (0.08, alpha), (0.86, alpha), (1, 0), phase=t)]))
    return out


def air(season, part, at, high):
    """Petals in spring, fireflies or butterflies in summer, leaves in autumn. In winter the air is still."""
    if season == "spring":
        return drifting([[".ab", "aab", "aa."], ["ab", "aa"], ["aab", ".aa"]], [{"a": a, "b": b} for a, b in ((("#F5AFC8", "#FFE0EA"), ("#FFD3E0", "#FFFFFF")) if part != "night" else (("#7A6A9C", "#A79CC8"),))], 5 / 3, at, high, 7, 15, seed=1.0)
    if season == "autumn":
        two = (("#E8742A", "#FFB04A"), ("#C8402A", "#F07A3A"), ("#E0A52E", "#FFD868")) if part != "night" else (("#5A3A48", "#8A5A5A"), ("#6A5240", "#9A7E58"))
        return drifting([["..a.b", ".aabb", "aaab.", ".aa.."], [".a.", "aab", "abb", ".b."], ["aa..", "aaab", ".abb"]], [{"a": a, "b": b} for a, b in two], 5 / 3, at, high, 7, 12, 34, seed=2.0)
    if season == "summer" and part in ("dusk", "night"):
        out = []
        for i in range(6):
            x, y = (float(chance(i, 4.0)) - 0.5) * 330, high * (0.45 + 0.5 * float(chance(i, 5.0)))
            out.append(pixels([".x.", "xox", ".x."] if i % 2 else ["o"], {"x": "#B8D850", "o": "#F6FFB0"}, 5 / 3, 0.72, at, (round(x, 1), round(y, 1)), moves=[move("x", 12, -14, 12, -14, phase=i * 0.31 % 1), move("y", 10, 8, -10, 8, phase=i * 0.53 % 1), move("alpha", (4, 5, 6)[i % 3], (0, 0), (0.25, 1), (0.5, 0.2), (0.7, 0), (1, 0), phase=i * 0.41 % 1)]))
        return out
    return []


# ---- Clouds: mist in a box, with light that has to find its way through it. Around a cylinder, so left fits right
def clouds(wide, high, seed, light, body, shade, many=4, big=0.5, side=-0.6, thick=1.0, full=False, steps=26):
    """(picture, mask), `wide` pixels long without a seam. full: a closed cover with no gaps."""
    r = np.random.RandomState(int(seed * 100) + 7)
    base, R = high * 0.20, wide / 6.28319
    lobes = []
    for i in range(many):
        cx, w, tall = (i + 0.25 + 0.5 * r.rand()) * wide / many, wide / many * (0.26 + 0.36 * r.rand()), high * big * (0.75 + 0.5 * r.rand())
        lobes.append((cx, 0.0, w, tall * 0.55))
        for _ in range(4):
            a = r.rand() * 1.5 - 0.75
            lobes.append((cx + a * w, (r.rand() - 0.5) * 8, w * (0.26 + 0.24 * r.rand()), tall * (0.75 + 0.45 * r.rand()) * (1 - 0.55 * a * a)))
    deep = high * 0.42

    def dense(x, y, z):
        g = x / R
        q = R + z
        n = rough(q * np.cos(g) * 0.085 + 50, q * np.sin(g) * 0.085 + 50, y * 0.085 + seed, 5)
        h = np.maximum(y - base, 0), np.maximum(base - y, 0)
        s = np.full(x.shape, -9.0, F)
        for cx, cz, w, tall in lobes:
            dx = (x - cx + wide / 2) % wide - wide / 2
            s = np.maximum(s, 1 - (dx / w) ** 2 - ((z - cz) / (deep * 0.8)) ** 2 - (h[0] / tall) ** 2 - (h[1] / (high * 0.075)) ** 2)
        if full:
            s = np.maximum(s, 0.75 - (z / deep) ** 2 - ((y - high * 0.42) / (high * 0.40)) ** 2 * 1.1)
        return np.clip(s * 0.95 + (n - 0.5) * 3.1 - 0.12, 0, 1) * np.clip(s * 4 + 0.6, 0, 1)

    x, y = np.meshgrid(np.arange(wide) + 0.5, high - np.arange(high) - 0.5)
    x, y = x.ravel().astype(F), y.ravel().astype(F)
    sun = np.array([side * 0.62, 0.72, 0.42]) / np.linalg.norm([side * 0.62, 0.72, 0.42])
    left, color, dz = np.ones(len(x), F), np.zeros(len(x), F), 2 * deep / steps
    for i in range(steps):
        z = deep - (i + 0.5) * dz
        go = np.where(left > 0.03)[0]
        q = dense(x[go], y[go], np.full(len(go), z, F))
        on = q > 0.01
        go, q = go[on], q[on]
        if not len(go):
            continue
        dark = np.zeros(len(go), F)
        for k in (2.0, 5.0, 10.0, 17.0):
            dark += dense(x[go] + sun[0] * k, y[go] + sun[1] * k, z + sun[2] * k) * k * 0.62
        got = np.exp(-dark * 0.21 * thick) * 0.88 + 0.14 * np.clip((y[go] - base) / (high * big), 0, 1)
        a = 1 - np.exp(-q * dz * 0.42 * thick)
        color[go] += left[go] * a * got
        left[go] *= 1 - a
    a = 1 - left
    lit = np.clip(color / np.maximum(a, 1e-4) * 1.08 - 0.08, 0, 1)
    c = np.where((lit < 0.5)[:, None], mix(rgb(shade), rgb(body), lit * 2), mix(rgb(body), rgb(light), lit * 2 - 1)) ** (1 / 2.2)
    d = np.tile(BAYER, (high // 4 + 1, wide // 4 + 1))[:high, :wide]
    on = a.reshape(high, wide) + d * 0.75 > 0.5
    # a tuft that lost its cloud goes: grow what is big (the sides belong together) as far as there is cloud near it
    thick_ = a.reshape(high, wide) > 0.12
    left = {(int(j), int(i)) for j, i in zip(*np.where(thick_))}
    while left:
        part = [left.pop()]
        for j, i in part:
            for q in ((j + 1, i), (j - 1, i), (j, (i + 1) % wide), (j, (i - 1) % wide)):
                if q in left:
                    left.remove(q)
                    part.append(q)
        if len(part) < 400:
            for j, i in part:
                on[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = False
    return c.reshape(high, wide, 3), on


# ---- A place in all its lights
def place(file, view):
    """view(season, part) gives (layers, how many of the first ones are the sky). Without arguments: all 16, side by side."""
    d = pathlib.Path(file).resolve().parent
    args = [a for a in sys.argv[1:] if a[0] != "-"]
    if len(args) == 2:
        season, part = args
        layers, sky = view(season, part)
        layers = [{k: v for k, v in l.items() if k[0] != "_"} for l in looped(layers, LOOP)]
        if part == "night" and sky == 0:
            s = [{k: v for k, v in l.items() if k[0] != "_"} for l in looped(stars(130, 8, 0.6), LOOP)]
            layers, sky = s + layers, len(s)
        colors, at = ground(part)
        from grid import ready
        text = json.dumps(ready({"format": 1, "loop": LOOP, "fps": 30, "clock": 1.0, "still": 7, "sky": sky, "ground": {"colors": colors, "at": at}, "layers": [spell(l) for l in layers]}), separators=(",", ":")) + "\n"
        print(f"{d.name} {season} {part}: {len(layers)} layers, {len(text) // 1024} KB" + (" - TOO MUCH, 40 layers and 200 KB at most" if len(layers) > 40 or len(text) > 200 * 1024 else ""))
        (d / "scenes").mkdir(exist_ok=True)
        (d / "scenes" / f"{season}-{part}.json").write_text(text)
        return
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(s, p) for s in SEASONS for p in PARTS if not args or s in args or p in args]
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        bad = list(pool.map(lambda j: subprocess.run([sys.executable, str(file), *j, *[a for a in sys.argv[1:] if a[0] == "-"]]).returncode, jobs))
    if any(bad):
        sys.exit(1)
    # What launchers show that do not know about all this
    (d / "live.json").write_text(json.dumps(together(json.loads((d / "scenes/summer-day.json").read_text()), weather("clear", "day")), separators=(",", ":")) + "\n")


def weather(kind, part):
    return json.loads((ROOT / "weather" / f"{kind}-{part}.json").read_text())


def together(place_, weather_):
    """The sky of the place, what the weather puts behind it, the place, and what the weather puts before it."""
    k = place_["sky"]
    stay = place_["layers"][:k] if weather_.get("stars", True) else []
    o = {a: b for a, b in place_.items() if a != "sky"}
    o["ground"] = weather_.get("ground", place_["ground"])
    o["layers"] = stay + weather_["back"] + place_["layers"][k:] + weather_["front"]
    return o


# ---- What grows, and how it looks in every season
GRASS = {"spring": ("#5FAE42", "#93CC5C"), "summer": ("#4A9236", "#7DB64C"), "autumn": ("#8A8238", "#BFA552"), "winter": ("#6C7058", "#8C8A70")}
LEAVES = {"spring": ("#6DB648", "#9AD45C", "#B9E47C"), "summer": ("#2F7434", "#478F3C", "#6BAE4A"), "autumn": ("#C2432A", "#E27A2C", "#EDB83E"), "winter": ("#6C5A48", "#7C6A52", "#8C7A5E")}
BLOSSOM = ("#F2A0BE", "#FBC6D8", "#FFE6EE")
FIR = ("#1F5238", "#2F6B44", "#47875A")
_near = lambda d, most: np.maximum(d, most)


class Tree:
    """A tree that stands at (x, z). Bare in winter, then one sees its twigs. kind: round, tall or fir."""

    def __init__(self, x, z, size=1.0, seed=0, kind="round", season="summer", blossom=False, ground=0.0, spread=1.0):
        from paint import ball, stick
        self.x, self.z, self.s, self.kind, self.season, self.blossom, self.g = x, z, size, kind, season, blossom, ground
        r = np.random.RandomState(seed + 3)
        self.twigs, self.heads = [], []
        if kind == "fir":
            return
        tall, flat = (1.7, 0.75) if kind == "round" else (2.0, 1.5)
        top = np.array([r.rand() * 0.24 - 0.12, tall, r.rand() * 0.2 - 0.1])
        self.twigs.append((np.zeros(3), top, 0.17, 0.10))
        for i in range(6):
            a, h = i * 2.4 + r.rand() * 0.8, 0.55 + 0.45 * i / 5
            p = top * h
            q = p + np.array([math_cos(a) * 0.95 * spread, 0.62 * flat + 0.25 * r.rand(), math_sin(a) * 0.95 * spread]) * (1.05 - 0.4 * h + 0.25 * r.rand())
            self.twigs.append((p, q, 0.075, 0.045))
            for j in range(3):
                b = a + (j - 1) * 0.95 + (r.rand() - 0.5) * 0.5
                e = q + np.array([math_cos(b) * 0.60 * spread, 0.42 * flat + 0.32 * r.rand(), math_sin(b) * 0.60 * spread]) * (0.75 + 0.45 * r.rand())
                self.twigs.append((p * 0.15 + q * 0.85, e, 0.040, 0.020))
                self.heads.append((e, 0.40 + 0.14 * r.rand()))
                if season == "winter":
                    for k in range(3):
                        c = b + (k - 1) * 0.8 + (r.rand() - 0.5) * 0.6
                        self.twigs.append((q * 0.4 + e * 0.6, e + np.array([math_cos(c) * 0.42, 0.24 + 0.34 * r.rand(), math_sin(c) * 0.42]), 0.020, 0.010))
            self.heads.append((q, 0.42))
        self.twigs.append((top, top + np.array([0.12, 0.85 * flat, 0.05]), 0.085, 0.035))
        if season == "winter":
            for k in range(8):
                c, h = k * 2.4, 0.25 + 0.075 * k
                p = top + np.array([0.12, 0.85 * flat, 0.05]) * h
                self.twigs.append((p, p + np.array([math_cos(c) * 0.55, 0.42 + 0.25 * r.rand(), math_sin(c) * 0.55]), 0.032, 0.010))
        self.heads.append((top + [0, 0.9 * flat, 0], 0.5))
        far = max(np.linalg.norm(e - [0, tall, 0]) for _, e, _, _ in self.twigs)
        self.mid, self.far = tall, far + 0.62

    def local(self, x, y, z):
        return (x - self.x) / self.s, (y - self.g) / self.s, (z - self.z) / self.s

    def _there(self, x, y, z, what):
        """Only looks closely where the tree is near."""
        out = np.maximum(np.sqrt(x * x + (y - self.mid) ** 2 + z * z) - self.far, 0.22).astype(F)
        i = np.where(out < 0.5)
        if len(i[0]):
            out[i] = what(x[i], y[i], z[i])
        return out

    def wood(self, x, y, z):
        from paint import stick
        x, y, z = self.local(x, y, z)
        if self.kind == "fir":
            return np.maximum(np.hypot(x, z) - 0.10, np.abs(y - 0.3) - 0.4) * self.s

        def f(x, y, z):
            d = None
            for p, q, a, b in self.twigs if self.season == "winter" else self.twigs[:7] + self.twigs[-1:]:
                e = stick(x, y, z, p, q, a, b)
                d = e if d is None else np.minimum(d, e)
            return d
        return self._there(x, y, z, f) * self.s

    def leaf(self, x, y, z):
        from paint import ball
        x, y, z = self.local(x, y, z)
        if self.kind == "fir":
            r, a = np.hypot(x, z), np.arctan2(z, x)
            d = np.maximum(r - 1.15, 0.3)
            i = np.where((r < 1.4) & (y > -0.4) & (y < 3.9))
            if len(i[0]):
                r, a, y = r[i], a[i], y[i]
                e = None
                for k in range(6):
                    h, w = 0.42 + k * 0.50, 1.02 - k * 0.165
                    t = (y - h) / 0.95
                    c = np.maximum(r - w * (1 - np.clip(t, 0, 1.1)) * (0.86 + 0.14 * np.sin(a * (9 - k) + k * 2)) , (h - 0.10 * r / w * 1.2 - y)) * 0.62
                    e = c if e is None else np.minimum(e, c)
                d[i] = e
            return d * self.s
        if self.season == "winter":
            return np.full(x.shape, 99.0, F)

        def f(x, y, z):
            d = None
            for p, q in self.heads:
                e = ball(x - p[0], y - p[1], z - p[2], q)
                d = e if d is None else np.minimum(d, e)
            return d + 0.24 * (rough(x * 3.4, y * 3.4, z * 3.4, 3) - 0.5) + 0.05 * np.sin(x * 21) * np.sin(y * 19) * np.sin(z * 23)
        return self._there(x, y, z, f) * self.s * 0.72

    def paint(self, p, n):
        """The colors of its leaves."""
        x, y, z = p.T
        a, b, c = FIR if self.kind == "fir" else BLOSSOM if self.blossom and self.season == "spring" else LEAVES[self.season]
        k = np.clip(0.5 * rough(x * 7, y * 7, z * 7, 2) + 0.5 * chance(np.floor(x * 13), np.floor(y * 13), np.floor(z * 13)), 0, 1)
        return np.where((k < 0.5)[:, None], mix(rgb(a), rgb(b), k * 2), mix(rgb(b), rgb(c), k * 2 - 1))


def math_cos(a):
    return float(np.cos(a))


def math_sin(a):
    return float(np.sin(a))


def together_trees(trees, what, x, y, z):
    d = None
    for t in trees:
        e = getattr(t, what)(x, y, z)
        d = e if d is None else np.minimum(d, e)
    return d


def leaf_colors(trees, p, n):
    """Every leaf gets the colors of the tree it is on."""
    who, best = np.zeros(len(p), int), np.full(len(p), np.inf)
    for i, t in enumerate(trees):
        d = np.hypot(p[:, 0] - t.x, p[:, 2] - t.z) / t.s
        who, best = np.where(d < best, i, who), np.minimum(d, best)
    out = np.zeros(p.shape, F)
    for i, t in enumerate(trees):
        on = who == i
        if on.any():
            out[on] = t.paint(p[on], n[on])
    return out


def meadow(season, p, n, flowers=0.10):
    """Grass with blades, patches and what blooms or lies in it."""
    x, _, z = p.T
    a, b = GRASS[season]
    c = mix(rgb(a), rgb(b), np.clip(1.5 * rough(x * 0.9, z * 0.9, 1.0) - 0.25, 0, 1)) * (0.78 + 0.34 * chance(np.floor(x * 14), np.floor(z * 7)) * rough(x * 6, z * 3) * 1.6)[:, None]
    fine = np.where(z > 4.5, 2.2, 1.0)                            # near ones would look like tiles
    u, w = x * 7 * fine, z * 4.5 * fine
    i, j = np.floor(u), np.floor(w)
    k = chance(i, j, 3.0) * np.where(z > 4.5, 1.7, 1.0)
    k = np.where(np.hypot(u - i - 0.5, (w - j - 0.5) * 1.1) < 0.46, k, 9.0)
    colors = {"spring": ("#FFFFFF", "#FFE14A", "#F47AB0", "#B78CF0"), "summer": ("#FFF6D0", "#F25A4A", "#FFD23A", "#6C8CF0"), "autumn": ("#E27A2C", "#C2432A", "#EDB83E", "#9A5A30"), "winter": ("#8C8A70",) * 4}[season]
    much = flowers * (1.5 if season in ("spring", "autumn") else 1) * np.clip(2.6 * rough(x * 0.5, z * 0.5, 7.0) - 0.7, 0.1, 1.6)
    c = np.where((k < much)[:, None], np.stack([rgb(q) for q in colors])[(k * 997 % 4).astype(int) % 4], c)
    return snowy(c, n, p) if season == "winter" else c


def ridges(season, part, rows, down=-999.0):
    """Hills far away for the `back` of a picture. rows: (height, how much it varies, width, seed, haze, kind) from far to near; kind: rock, wood or field.
    down: where they end; 0 lets still water reflect them."""
    from paint import far_away, layer
    def back(o, d):
        x, y, ok = far_away(d)
        pics = []
        for top, high, wide, seed, haze, kind in rows:
            line = top + high * (rough(x / wide + seed, seed * 1.7, times=5) - 0.5) * 2
            on = ok & (y < line) & (y > down)
            f = lambda q: rough((q + y * 0.4) / wide * 3 + seed, y / high * 0.9, seed, 5)
            lit = np.clip(0.5 + (f(x + 0.3) - f(x - 0.3)) * 5.0 * (1 if LIGHT[part]["sun"][0] < 0 else -1), 0, 1)
            if kind == "rock":
                c = mix(rgb("#5E6A84"), rgb("#A9B2C2"), lit)
                cap = np.clip((y - line + high * {"winter": 3.0, "spring": 0.9, "summer": 0.35, "autumn": 0.6}[season] + high * 1.2 * (rough(x * 0.8, y * 0.8, seed) - 0.5)) * 3 / high, 0, 1)
                c = mix(c, mix(rgb("#B9C6E0"), rgb("#FFFFFF"), lit), cap)
            else:
                a, b = GRASS[season] if kind == "field" else (LEAVES[season][0], LEAVES[season][1])
                c = mix(rgb(a), rgb(b), 0.55 * lit + 0.45 * rough(x * (0.5 if kind == "field" else 2.6), y * (1.5 if kind == "field" else 2.6), seed)) * (0.72 + 0.45 * chance(np.floor(x * 2.2), np.floor(y * 2.6), seed) * (kind == "wood") + 0.2 * (kind == "field"))[:, None]
                if season == "winter":
                    c = mix(c, rgb("#EDF2FC"), np.clip(0.62 + 0.8 * (lit - 0.5) if kind == "field" else 0.30 + 0.7 * (rough(x * 2, y * 2, seed) - 0.4), 0, 1))
            pics.append((far_color(c, part, haze), on))
        return layer(pics)
    return back


def smoke(at, off, cell, part, wind=26, high=62, n=5, every=10, depth=0.6):
    """From a chimney: puffs that grow, lean with the wind and get thin."""
    c = {"dawn": "#F2DCDC", "day": "#F4F6F8", "dusk": "#D8B4BC", "night": "#6A78A8"}[part]
    puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
    return [pixels(puff, {"x": c}, cell, depth, at, off, moves=[move("y", every, 0, -high, phase=i / n, ease="line"), move("x", every, (0, 0), (0.4, wind * 0.25), (1, wind), phase=i / n, ease="line"), move("scale", every, 0.35, 1.7, phase=i / n, ease="line"), move("alpha", every, (0, 0), (0.12, 0.62), (0.6, 0.35), (1, 0), phase=i / n)]) for i in range(n)]


SHARP = 1 if "--draft" in sys.argv else 3
