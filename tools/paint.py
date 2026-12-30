"""Bitmap pictures from small 3D models: real light, shadow, texture and mirrors, turned into pixels of few colors.
A scene gives parts(x, y, z), which yields (distance, material) for everything in it, and surface(p, n, m), which says
what each material looks like. picture() draws it; Sheet turns the result into `pixels` layers for live.json.
Metres; x to the right, y up, z to the viewer. Colors inside are linear, 0 to 1."""
import math
import numpy as np
from PIL import Image
import kit
from kit import pixels

F = np.float32
V = lambda *a: np.array(a, F)
SIGNS = [chr(c) for c in range(33, 127) if chr(c) not in '."\\']
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def chance(a, b=0, c=0):
    return np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453))[0]


def noise(x, y, z=0.0):
    """Smooth and without a pattern, 0 to 1."""
    x, y, z = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, y, z)))
    i, j, k = np.floor(x), np.floor(y), np.floor(z)
    u, v, w = (t * t * (3 - 2 * t) for t in (x - i, y - j, z - k))
    at = lambda a, b, c: chance(i + a, j + b, k + c)
    flat = lambda c: (at(0, 0, c) * (1 - u) + at(1, 0, c) * u) * (1 - v) + (at(0, 1, c) * (1 - u) + at(1, 1, c) * u) * v
    return flat(0) * (1 - w) + flat(1) * w


def rough(x, y, z=0.0, times=4):
    """Noise in several sizes: clouds, stone, earth."""
    out, a = 0.0, 0.5
    for i in range(times):
        out, a = out + a * noise(x * 2 ** i + i * 7.3, y * 2 ** i + i * 3.1, z * 2 ** i), a / 2
    return out / (1 - 0.5 ** times)


# ---- Distances to shapes, negative inside
def box(x, y, z, a, b, c, soft=0.0):
    p, q, r = np.abs(x) - a + soft, np.abs(y) - b + soft, np.abs(z) - c + soft
    return np.sqrt(np.maximum(p, 0) ** 2 + np.maximum(q, 0) ** 2 + np.maximum(r, 0) ** 2) + np.minimum(np.maximum(p, np.maximum(q, r)), 0) - soft


def tube(r, y, wide, half, soft=0.0):
    """Upright, r is the distance from its axis."""
    a, b = r - wide + soft, np.abs(y) - half + soft
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - soft


def ball(x, y, z, a, b=None, c=None):
    if b is None:
        return np.sqrt(x * x + y * y + z * z) - a
    c = a if c is None else c
    k0 = np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2)
    k1 = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2 + (z / c ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def stick(x, y, z, p, q, a, b=None):
    """From p to q, a thick there and b thick here."""
    b = a if b is None else b
    d = np.subtract(q, p)
    t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / float(np.dot(d, d)), 0, 1)
    return np.sqrt((x - p[0] - d[0] * t) ** 2 + (y - p[1] - d[1] * t) ** 2 + (z - p[2] - d[2] * t) ** 2) - (a + (b - a) * t)


def turned(r, y, line, soft=True):
    """What comes off a lathe: line is a list of (height, radius)."""
    h, w = zip(*line)
    if soft:
        # round corners: the line through the points, bent smoothly
        k = np.linspace(0, len(line) - 1, len(line) * 12)
        i = np.clip(k.astype(int), 0, len(line) - 2)
        q = np.array([line[0], *line, line[-1]], float)
        f = (k - i)[:, None]
        p0, p1, p2, p3 = q[i], q[i + 1], q[i + 2], q[i + 3]
        c = 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
        h, w = np.maximum.accumulate(c[:, 0]), np.maximum(c[:, 1], 0)
    return np.maximum(r - np.interp(y, h, w), np.maximum(h[0] - y, y - h[-1])) * 0.7


def melt(a, b, k):
    """Joins two shapes softly."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def spin(x, y, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return x * c + y * s, y * c - x * s


class Scene:
    """boxes: (low corner, high corner) around all there is, to look for things only there. sky(directions) gives colors.
    lamps: (place, color, reach). ground: the height of still water, or None."""

    def __init__(self, parts, surface, boxes, sky, sun=(-0.45, 0.42, 0.79), warm="#FFD39A", bright=1.1, cool="#7078C8", dim=0.6, lamps=(), water=None, deep="#0E2348", steps=110, ripple=1.0, airy=(), lift=None, pane=1.0):
        self.lift, self.pane = lift, pane                        # a clear night: dark tones raised, hue kept, panes brighter; what a lamp lights stays as it is
        self.parts, self.surface, self.boxes, self.sky, self.lamps, self.water, self.steps, self.ripple = parts, surface, boxes, sky, lamps, water, steps, ripple
        self.airy = airy                                         # materials that throw no shadow: flags, strings
        self.sun = V(*sun) / np.linalg.norm(sun)
        if kit.MOOD == "night":                                  # the moon stands where the sun was
            warm, bright, cool, dim, deep = "#B4CCFF", 0.62, "#4460CC", 0.40, "#04102C"
            self.sky = nightly(sky)
        elif kit.MOOD == "day":
            warm, bright, cool, dim, deep = "#FFF0D2", max(bright, 1.25), "#A6C8F4", 0.85, "#1C5A86"
            self.sky, self.lamps = nightly(sky), [(a, c, r * 0.35) for a, c, r in lamps]
        self.warm, self.cool, self.deep = rgb(warm) * bright, rgb(cool) * dim, rgb(deep)

    def dist(self, p, solid=False):
        d = None
        for v, m in self.parts(p[:, 0], p[:, 1], p[:, 2]):
            if solid and m in self.airy:
                continue
            d = v if d is None else np.minimum(d, v)
        return d

    def what(self, p):
        best = None
        for v, m in self.parts(p[:, 0], p[:, 1], p[:, 2]):
            if best is None:
                best, mat = np.array(v), np.full(len(p), m)
            else:
                c = v < best
                best, mat = np.where(c, v, best), np.where(c, m, mat)
        return mat

    def march(self, o, d):
        out = np.full(len(o), np.inf, F)
        for lo, hi in self.boxes:
            with np.errstate(divide="ignore", invalid="ignore"):
                a, b = (V(*lo) - o) / d, (V(*hi) - o) / d
            a, b = np.nanmax(np.minimum(a, b), 1), np.nanmin(np.maximum(a, b), 1)
            a = np.maximum(a, 0.02)
            i = np.where((b > a) & (a < out))[0]
            t, end = a[i].astype(F), b[i]
            for _ in range(self.steps):
                if not len(i):
                    break
                s = self.dist(o[i] + d[i] * t[:, None])
                hit = s < 0.0004 * t + 0.0008
                out[i[hit]] = np.minimum(out[i[hit]], t[hit])
                t = t + np.maximum(s, 0.002) * 0.93
                go = ~hit & (t < end)
                i, t, end = i[go], t[go], end[go]
        return out

    def light(self, p, d, h):
        """The color of points that were hit; h is about the size of a pixel there."""
        n = np.stack([self.dist(p + V(*v) * h) - self.dist(p - V(*v) * h) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        s = self.surface(p, n, self.what(p))
        base = np.broadcast_to(s["base"], p.shape)
        get = lambda k, v: np.broadcast_to(np.asarray(s.get(k, v), F), (len(p),))
        metal, gloss, bump, thin = get("metal", 0), get("gloss", 0), get("bump", 0), get("thin", 0)
        e = (0.03 + 0.07 * metal)
        m = n + np.stack([np.sin(bump * 2.4) * e * 2.2, bump * e * 1.6, np.cos(bump * 2.4) * e], 1) * (np.abs(bump) > 0)[:, None]
        m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
        r = d - 2 * (d * m).sum(1, keepdims=True) * m
        size = s.get("size", 1.0)
        occ = np.ones(len(p), F)
        for a in (0.12, 0.35, 0.8):
            occ -= np.clip(a * size - self.dist(p + n * a * size, True), 0, a * size) / (a * size) * 0.30
        occ = np.clip(occ, 0.12, 1)
        shade, t = np.ones(len(p), F), np.full(len(p), 0.06 * size, F)
        for _ in range(18):
            q = self.dist(p + n * 0.03 * size + self.sun * t[:, None], True)
            shade, t = np.minimum(shade, np.clip(7 * q / t, 0, 1)), t + np.clip(q, 0.05 * size, 0.7 * size)
        side = (m * self.sun).sum(1)
        lam = np.clip(side, 0, 1) * (0.2 + 0.8 * shade) + thin * np.clip(0.5 - side * 0.5, 0, 1) * 0.6
        fill = np.clip(0.55 + 0.45 * m[:, 1], 0, 1) * occ
        c = base * (self.warm * lam[:, None] + self.cool * fill[:, None])
        spec = np.clip((r * self.sun).sum(1), 0, 1)
        shine = np.zeros_like(c)
        unlit = c.sum(1)
        for at, color, reach in self.lamps:
            to = V(*at) - p
            far = np.linalg.norm(to, axis=1) + 1e-6
            to = to / far[:, None]
            c = c + base * rgb(color) * (np.clip(0.25 + 0.75 * (m * to).sum(1), 0, 1) * occ / (1 + (far / reach) ** 2) * 1.6)[:, None]
            q = np.clip((r * to).sum(1), 0, 1)
            shine += rgb(color) * ((q ** 60 * 5 + q ** 9 * 1.1) / (1 + (far / reach / 1.6) ** 2) * occ)[:, None]
        up = np.where((r[:, 1] > 0)[:, None], self.sky(np.abs(r)), rgb("#6A4A34") * 0.6)
        c = c * (1 - 0.6 * metal[:, None]) + base * up * (metal * occ)[:, None] + self.warm * (metal * spec ** 24 * 0.9 * shade + metal * spec ** 5 * 0.12 + gloss * spec ** 40 * 0.8)[:, None] + up * (gloss * 0.12 * occ)[:, None]
        c = c + shine * (base * metal[:, None] * 1.5 + (gloss * 0.35)[:, None])
        if self.lift:                                            # less, the more of the light on a thing is a lamp's: all of it stays where half is
            most, of = np.clip(c.max(1), 1e-4, None), np.clip(2 * (1 - unlit / np.clip((c + shine).sum(1), 1e-4, None)), 0, 1)
            c = c * np.where(most < 1, most ** ((self.lift - 1) * (1 - of)), 1)[:, None]
        c = c * get("tint", 1)[:, None]
        if "emit" in s:
            glow = s["emit"]
            c = np.where((glow.sum(1) > 0)[:, None], glow * self.pane, c)
        return c

    def look(self, o, d, px):
        t = self.march(o, d)
        if self.water is not None:
            t = np.where((d[:, 1] < 0) & (o[:, 1] + d[:, 1] * np.where(np.isfinite(t), t, 0) < self.water), np.inf, t)
        c, a = np.zeros((len(o), 3), F), np.isfinite(t).astype(F)
        for i in np.array_split(np.where(a > 0)[0], max(1, int(a.sum()) // 100000)):
            if len(i):
                c[i] = self.light(o[i] + d[i] * t[i, None], d[i], px)
        return c, a

    def picture(self, wide, high, eye, to, scale, still=(0.5, 0.5), sharp=3, back=None):
        """wide x high pixels. scale: pixels a metre at the distance of `to`, which stands at the share `still` of the
        picture. Upright lines stay upright. back(o, d) may give (color, cover) for what is far away.
        Returns colors for the eye, cover and the share of water."""
        global LIT
        LIT = True
        if back and kit.MOOD:
            plain = back
            back = lambda o, d: moody(*plain(o, d))
        s, eye, to = sharp, V(*eye), V(*to)
        x, y = np.meshgrid((np.arange(wide * s) + 0.5) / s - wide * still[0], high * still[1] - (np.arange(high * s) + 0.5) / s)
        fw = to - eye
        rise, fw[1] = float(fw[1]), 0
        far = float(np.linalg.norm(fw))
        fw /= far
        rt = V(-fw[2], 0, fw[0])
        d = (fw * far + rt * (x.ravel() / scale)[:, None] + V(0, 1, 0) * (y.ravel() / scale + rise)[:, None]).astype(F)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        o = np.broadcast_to(eye, d.shape).astype(F)
        px = 0.35 / scale

        def see(o, d):
            c, a = self.look(o, d, px)
            if back:
                i = np.where(a == 0)[0]
                bc, ba = back(o[i], d[i])
                c[i], a[i] = bc * np.asarray(ba, F)[:, None], ba
            return c, a
        c, a = see(o, d)
        wet = np.zeros(len(o), bool)
        if self.water is not None:
            wet = (a == 0) & (d[:, 1] < -1e-5)
            i = np.where(wet)[0]
            p = o[i] + d[i] * ((self.water - o[i, 1]) / d[i, 1])[:, None]
            r = d[i] * V(1, -1, 1)
            w = (np.sin(p[:, 2] * 2.6 + np.sin(p[:, 0] * 0.55) * 1.6) * 0.5 + np.sin(p[:, 2] * 5.3 + p[:, 0] * 0.8) * 0.3) * self.ripple
            r[:, 0] += w * 0.006
            r[:, 1] = np.abs(r[:, 1] + w * 0.012)
            r /= np.linalg.norm(r, axis=1, keepdims=True)
            p[:, 1] = self.water + 0.004
            q, k = see(p.astype(F), r.astype(F))
            q = q + self.sky(r) * (1 - k)[:, None]
            c[i] = q * (0.42 + 0.5 * np.exp(-np.abs(d[i, 1]) * 5))[:, None] * V(0.86, 0.92, 1) + self.deep * 0.5
            a[i] = 1
        c = np.clip(c, 0, None)
        c = np.clip(c * (1 + c / 6) / (1 + c * 0.62), 0, 1) ** (1 / 2.2)
        part = lambda v: v.reshape(high, s, wide, s, -1)
        cover = part(a).mean((1, 3))
        return part(c * a[:, None]).mean((1, 3)) / np.maximum(cover, 1e-6), cover[..., 0], part(wet.astype(F)).mean((1, 3))[..., 0]


LIT = False                                                      # has a Scene been drawn? Then the sheets have their light from it


def nightly(sky):
    """A sky for kit.MOOD, with a little of the one that was asked for."""
    at, cs = [a for a, _ in kit.SKIES[kit.MOOD]], np.array([c for _, c in kit.SKIES[kit.MOOD]], F)
    return lambda d: np.stack([np.interp(1 - np.clip(d[:, 1], 0, 1), at, cs[:, k]) for k in range(3)], 1).astype(F) * 0.75 + moody(sky(d), None)[0] * 0.25


def moody(c, on):
    """What is far away in the light of kit.MOOD. Lights stay as bright as they are at night."""
    c = np.asarray(c, F)
    l = (c * V(0.21, 0.72, 0.07)).sum(-1, keepdims=True)
    if kit.MOOD == "night":
        return (c + (l - c) * 0.30) * V(0.10, 0.15, 0.36) + V(0.002, 0.004, 0.014), on
    return np.minimum((c + (l - c) * 0.10) * V(3.4, 3.1, 2.3) + V(0.05, 0.08, 0.10), 1.6), on


def fade(stops):
    """A sky from the horizon (0) to straight up (1)."""
    at, cs = [a for a, _ in stops], np.array([rgb(c) for _, c in stops])
    return lambda d: np.stack([np.interp(np.clip(d[:, 1], 0, 1), at, cs[:, k]) for k in range(3)], 1).astype(F)


class Sheet:
    """All pictures of a wallpaper share one palette. add them, then cut layers out of them."""

    def __init__(self, pics, colors=88, keep=()):
        """pics: (picture, mask) pairs. keep: colors that must not get lost, as #RRGGBB."""
        v = np.concatenate([p[m] for p, m in pics])
        v = np.resize(v, (math.ceil(len(v) / 256) * 256, 3))
        q = Image.fromarray((np.clip(v, 0, 1) * 255).astype("uint8").reshape(-1, 256, 3)).quantize(colors - len(keep), Image.Quantize.MEDIANCUT, kmeans=4)
        pal = np.array(q.getpalette()[:(colors - len(keep)) * 3]).reshape(-1, 3)
        self.pal = np.concatenate([pal, np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in keep]).reshape(-1, 3)])
        self.ink = {SIGNS[i]: "#%02X%02X%02X" % tuple(int(x) for x in c) for i, c in enumerate(self.pal)}

    def rows(self, pic, mask, dither=0.02):
        h, w = mask.shape
        v = (pic + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * dither) * 255
        k = np.array([0.55, 0.77, 0.4])
        near = np.array([(((r[:, None] - self.pal[None]) * k) ** 2).sum(-1).argmin(1) for r in v])
        return ["".join(SIGNS[c] if m else "." for c, m in zip(a, b)) for a, b in zip(near, mask)]

    def cut(self, rows, cell, depth, at, off=(0, 0), hold=(0.5, 0.5), most=180, lap=1, **more):
        """Sprites that are narrow enough, without empty edges. `off` is where the point `hold` of the whole goes.
        lap: how many pixels they share; 0 for see-through ones, where the shared ones would show."""
        w, h, out = max(map(len, rows)), len(rows), []
        for a0 in range(0, w, most):
            for b0 in range(0, h, 250):
                a, b = max(0, a0 - lap), max(0, b0 - lap)
                part = [r[a:a0 + most] for r in rows[b:b0 + 250]]
                full = [i for i, r in enumerate(part) if set(r) - {"."}]
                if not full:
                    continue
                part = part[full[0]:full[-1] + 1]
                left = min(len(r) - len(r.lstrip(".")) for r in part if set(r) - {"."})
                part = [r[left:].rstrip(".") or "." for r in part]
                wide = max(map(len, part))
                used = set("".join(part)) - {"."}
                out.append(pixels([r.ljust(wide, ".") for r in part], {k: v for k, v in self.ink.items() if k in used}, cell, depth, at, (off[0] + (a + left - w * hold[0]) * cell, off[1] + (b + full[0] - h * hold[1]) * cell), (0, 0), **more))
        return kit.shining(out, "lit") if LIT else out

    def tile(self, rows, cell, depth, at, off=(0, 0), hold=(0.5, 0.5), **more):
        used = set("".join(rows)) - {"."}
        out = [pixels(rows, {k: v for k, v in self.ink.items() if k in used}, cell, depth, at, off, hold, tile=True, **more)]
        return kit.shining(out, "lit") if LIT else out


# ---- Light that lives: flames and the soft shine around them, in the same pixels as the picture
def tongue(lean, tall, wide, w=17, h=24):
    g = [["."] * w for _ in range(h)]
    for y in range(h):
        t = (h - 1 - y) / tall
        if t > 1:
            continue
        r = wide * math.sin(math.pi * min(1, t * 0.86 + 0.14)) ** 0.8 * (1 - t * 0.35)
        for x in range(w):
            e = abs(x - w // 2 - lean * t * t * 3) / max(r, 0.2)
            if e < 1:
                g[y][x] = "r" if e > 0.78 or t > 0.9 else "o" if e > 0.5 or t > 0.68 else "y" if e > 0.26 or t < 0.12 else "w"
    return ["".join(r) for r in g]


def burning(at, off, cell, size=1.0, phase=0.0, depth=0.7, every=1.0):
    """A flame of four pictures; off is its foot."""
    from kit import frames
    pics = [tongue(l, t * size, 5.0 * size ** 0.8, h=round(22 * size) + 1) for l, t in ((0, 19), (0.8, 17), (0.2, 21), (-0.8, 18))]
    return frames(pics, {"r": "#E8622A", "o": "#FF9A32", "y": "#FFD25A", "w": "#FFF6D2"}, cell, every, depth, at, off, (0.5, 1), phase=phase, _glow="fire")


def halo(at, places, color="#FFB45A", most=0.32, alpha=(0.7, 1, 0.78, 0.95, 0.7), every=3, depth=0.29, cell=3.0, levels=5):
    """The light in the air around places (x, y, how far): thin layers whose edges are scattered, so that no ring shows."""
    from kit import move
    x0, x1 = min(p[0] - p[2] for p in places), max(p[0] + p[2] for p in places)
    y0, y1 = min(p[1] - p[2] for p in places), max(p[1] + p[2] for p in places)
    w, h = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1
    x, y = np.meshgrid(x0 + (np.arange(w) + 0.5) * cell, y0 + (np.arange(h) + 0.5) * cell)
    v = 1 - np.prod([1 - np.clip(1 - np.hypot(x - a, y - b) / r, 0, 1) ** 2 * 0.8 for a, b, r in places], 0)
    d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    out = []
    for k in range(levels):
        on = v * levels + d > k + 0.5
        ys, xs = np.where(on)
        if len(ys):
            part = on[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            out.append(pixels(["".join("x" if c else "." for c in r) for r in part], {"x": color}, cell, depth, at, (x0 + xs.min() * cell, y0 + ys.min() * cell), (0, 0), alpha=round(most / levels * 1.4, 3), moves=[move("alpha", every, *alpha)]))
    return kit.shining(out, "halo")


def town(far=60.0, tall=(3, 9), wide=5.0, wall="#2A2A58", lit="#FFC56E", share=0.35, dome=0.25, mist="#4A4478", seed=0.0):
    """Houses at night, a good way behind: for the `back` of picture()."""
    def back(o, d):
        with np.errstate(divide="ignore", invalid="ignore"):
            b = (-far - o[:, 2]) / d[:, 2]
        x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
        c, a = np.zeros((len(o), 3), F), np.zeros(len(o), F)
        low = y < tall[0]                                        # no sky between the houses
        c[low], a[low] = rgb(mist) * 0.8, 1
        for row in (2, 1, 0):                                    # from the back to the front
            w = wide * (1 + 0.15 * row)
            u = x / w + row * 0.37 + seed
            i = np.floor(u)
            high = tall[0] + (tall[1] - tall[0]) * chance(i, row, seed) * (0.6 + 0.35 * row) + row * tall[0] * 0.5
            f = (u - i - 0.5) * w
            half = w * (0.36 + 0.14 * chance(i, row, 2.0))
            on = (np.abs(f) < half) & (y < high)
            q = (y - high) / (half * 0.75)
            on |= (chance(i, row, 5.0) < dome) & (q >= 0) & (q < 1) & (np.abs(f) < half * 0.75 * np.sqrt(np.clip(1 - q * q, 0, 1)))
            g = w / 7
            j, k = np.floor(f / g), np.floor(y / (g * 1.35))
            win = (np.abs(f / g - j - 0.5) < 0.26) & (np.abs(y / (g * 1.35) - k - 0.5) < 0.3) & (chance(j + i * 9, k, row + 1) < share) & (y < high - g * 0.7) & (np.abs(f) < half - g * 0.5)
            col = mix(rgb(wall), rgb(mist), np.full(len(o), row * 0.33)) * (0.75 + 0.5 * chance(i, 3.0, row))[:, None] * np.where(f > half * 0.35, 0.72, 1)[:, None]
            col = np.where(win[:, None], rgb(lit) * (0.5 + 0.6 * chance(j, k, i))[:, None], col)
            c[on], a[on] = col[on], 1
        return c, a
    return back


# ---- Shorter ways to say what most pictures need
class Shot:
    """One view of a scene. The point (0, floor, 0) stands at `at` on the screen, up and down are pixels above and below it,
    scale is pixels a metre there. spot() tells where a point in space is, in units from `at`."""

    def __init__(self, at, eye, floor, scale, up, down, wide=486, cell=5 / 3):
        self.at, self.eye, self.floor, self.scale, self.up, self.down, self.wide, self.cell = at, eye, floor, scale, up, down, wide, cell
        self.hold = (0.5, up / (up + down))

    def take(self, scene, back=None, sharp=3):
        return scene.picture(self.wide, self.up + self.down, self.eye, (0, self.floor, 0), self.scale, self.hold, sharp, back)

    def spot(self, x, y, z=0.0):
        s, e = self.scale * self.cell, self.eye[2]
        return (x - self.eye[0]) * e / (e - z) * s + self.eye[0] * s, -((y - self.eye[1]) * e / (e - z) + self.eye[1] - self.floor) * s

    def cut(self, sheet, rows, depth, **more):
        return sheet.cut(rows, self.cell, depth, self.at, (0, 0), self.hold, **more)

    def islands(self, sheet, rows, depth, near=8, **more):
        """Cuts a picture that is mostly empty: parts that do not touch become sprites of their own."""
        w = max(map(len, rows))
        a = np.array([[c != "." for c in r.ljust(w, ".")] for r in rows])
        h, w2 = a.shape[0] // near + 1, w // near + 1
        b = np.zeros((h * near, w2 * near), bool)
        b[:a.shape[0], :w] = a
        b = b.reshape(h, near, w2, near).any((1, 3))
        name, out = np.zeros((h, w2), int), []
        for j, i in zip(*np.where(b)):
            if name[j, i]:
                continue
            todo, k = [(j, i)], name.max() + 1
            name[j, i] = k
            while todo:
                p, q = todo.pop()
                for u in range(max(0, p - 1), min(h, p + 2)):
                    for v in range(max(0, q - 1), min(w2, q + 2)):
                        if b[u, v] and not name[u, v]:
                            name[u, v] = k
                            todo.append((u, v))
        for k in range(1, name.max() + 1):
            on = (name == k).repeat(near, 0).repeat(near, 1)
            out += self.cut(sheet, ["".join(c if on[j, i] else "." for i, c in enumerate(r)) for j, r in enumerate(rows)], depth, **more)
        return out

    def water(self, sheet, rows, first, cuts, depth=0.25, times=(6, 4, 8, 6, 12, 8), sway=0.35):
        """The water below row `first`, in strips that move a little against each other."""
        blank, out = "." * self.wide, []
        cuts = [first, *[first + c for c in cuts if first + c < len(rows)], len(rows)]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            from kit import move
            far = 0.5 + sway * i
            out += self.cut(sheet, [blank] * (a - 1) + rows[a - 1:b] + [blank] * (len(rows) - b), depth, moves=[move("x", times[i % len(times)], -far, far, -far, phase=i * 0.37 % 1)])
        return out

    def under(self, color, depth=0.2, start=None):
        """A plain color below the picture (or from pixel `start` below `at` on)."""
        from kit import path, rect
        return path(rect(-2000, (self.down if start is None else start) * self.cell - 2, 4000, 2500), color, depth, self.at)


def far_away(d):
    """Directions as places on a far wall: x and y in hundredths of its distance, and what looks that way."""
    ok = d[:, 2] < -1e-4
    z = np.where(ok, -d[:, 2], 1)
    return d[:, 0] / z * 100, np.where(ok, d[:, 1] / z * 100, -999), ok


def layer(pics):
    """Puts (color, cover) pictures of a `back` over each other, the nearest last."""
    c, a = np.zeros((len(pics[0][1]), 3), F), np.zeros(len(pics[0][1]), F)
    for col, on in pics:
        on = np.asarray(on, bool)
        c[on], a[on] = np.broadcast_to(col, c.shape)[on], 1
    return c, a


def mountains(x, y, top, high, wide, seed, light="#F2F6FF", shade="#7C8FC4", rock="#5A6288", mist="#B9B4D8", snow=0.35):
    """Folded mountains with snow and a lit side: (color, cover)."""
    line = top - high * np.abs(rough(x / wide + seed, seed * 3.0, times=5) - 0.5) * 2.2
    def fold(x, y):
        return np.abs(rough((x + y * 0.25) / wide * 2.3 + seed, y / high * 1.1 + seed, times=5) - 0.5)
    slope = (fold(x + 0.25, y) - fold(x - 0.25, y)) * wide
    lit = np.clip(0.5 + slope * 1.1, 0, 1)
    down = (line - y) / high
    col = mix(rgb(shade), rgb(light), lit)
    bare = np.clip((down - snow + (rough(x / wide * 6, y / high * 6, seed) - 0.5) * 0.9) * 4, 0, 1)
    col = mix(col, rgb(rock) * (0.6 + 0.8 * lit)[:, None], bare * 0.85)
    return mix(col, rgb(mist), np.clip(1.15 - y / (top * 0.75), 0, 0.9)), y < line


def lotus(x, y, z, size=1.0, open_=1.0):
    """An open lotus: distances to its petals, and to its heart."""
    x, y, z = x / size, y / size, z / size
    r, a = np.hypot(x, z), np.arctan2(z, x)
    d = None
    for k, (many, lean, long, wide, base) in enumerate(((6, 14, 1.0, 0.34, 0.02), (5, 36, 0.98, 0.35, 0.05), (4, 58, 0.90, 0.33, 0.08), (3, 76, 0.74, 0.27, 0.10))):
        lean = 90 - (90 - lean) * open_
        w = 6.28319 / many
        for s in (0, 1):
            b = a + (k * 0.31 + s * 0.5) * w
            b = (b - np.round(b / w) * w) * np.maximum(r, 0.02)
            u, v = spin(r - 0.06, y - base - s * 0.03, lean + s * 7)
            q = np.clip(u / long, 0, 1)
            v = v - 0.20 * q * q * long
            half = wide * np.sin(3.14159 * np.clip(q * 0.92 + 0.08, 0, 1) ** 0.85) ** 0.75
            e = np.maximum(np.maximum(np.abs(b) - half, np.abs(v - b * b * 1.1) - 0.022), np.maximum(u - long, -u)) * 0.5
            d = e if d is None else np.minimum(d, e)
    return d * size, turned(r, y, [(0.0, 0.1), (0.2, 0.13), (0.34, 0.2), (0.38, 0.19)]) * size


def petals(p, size=1.0, inner="#FFF1EC", tip="#E8609A"):
    """Colors for lotus(): pale at the heart, pink at the tips, with fine veins. p is measured from its middle."""
    x, y, z = (p / size).T
    r, a = np.hypot(x, z), np.arctan2(z, x)
    q = np.clip(np.sqrt(r * r + y * y) * 1.15 - 0.22, 0, 1)
    return mix(rgb(inner), rgb(tip), q ** 1.3) * (0.93 + 0.07 * np.sin(a * 90))[:, None]
