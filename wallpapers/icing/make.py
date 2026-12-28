"""One cookie as large as the screen: a rim of baked dough, dark chocolate icing, and below the clock one round flower of piped lines with a few sugar pearls. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from board import *

DAY = dict(icing=("#321C14", "#3A2118", "#2C1811"), dough=("#7C4522", "#BC783B", "#DDAA68"), tray="#24140F", WHITE="#FFF9EF", PINK="#F9A3B8", BERRY="#E0456A", MINT="#6FD0B4", LEMON="#FBD54E", SKY="#8CCBF0", LILAC="#AD8CDD", sheen="#FFE3CC", much=1.0, lamp=0)
NIGHT = dict(icing=("#150D09", "#20140E", "#1A100B"), dough=("#33201C", "#543A33", "#75564A"), tray="#0A0607", WHITE="#9C9BB8", PINK="#83587A", BERRY="#7E2E50", MINT="#3F7480", LEMON="#B98C48", SKY="#476C9C", LILAC="#5A4A8E", sheen="#C8BCD0", much=.6, lamp=1)
TAU = 2 * math.pi


class Bag:
    """A piping bag: lines with a round back, drops, and pools of icing. Everything has a color, a height and a place."""
    def __init__(self, x, y, k, c):
        h, w = x.shape; self.k, self.c, self.size, self.at = k * 2, c, (w, h), lambda q: [((u - x[0, 0]) * k * 2, (v - y[0, 0]) * k * 2) for u, v in q]; self.color, self.high, self.on = Image.new("RGB", (w * 2, h * 2)), Image.new("L", (w * 2, h * 2)), Image.new("L", (w * 2, h * 2)); self.ink, self.up, self.of = (ImageDraw.Draw(v) for v in (self.color, self.high, self.on))
    def rgb(self, v): v = self.c[v]; return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))

    def pipe(self, q, color, wide, closed=False, base=0):
        p = self.at([*q, q[0], q[1]] if closed else q); n = wide * self.k; self.ink.line(p, self.rgb(color), round(n) + 2, "curve"); self.of.line(p, 255, round(n), "curve")
        for j in range(14): s = math.sqrt(1 - (j / 14) ** 2); self.up.line(p, round(base + (j + 1) / 14 * wide * 19), max(1, round(n * s)), "curve")
        if not closed:
            for a, b in (p[0], p[-1]):
                self.ink.ellipse((a - n / 2 - 1, b - n / 2 - 1, a + n / 2 + 1, b + n / 2 + 1), self.rgb(color)); self.of.ellipse((a - n / 2, b - n / 2, a + n / 2, b + n / 2), 255)
                for j in range(14): r = n / 2 * math.sqrt(1 - (j / 14) ** 2); self.up.ellipse((a - r, b - r, a + r, b + r), round(base + (j + 1) / 14 * wide * 19))

    def pool(self, q, color, high=34):
        p = self.at(q); self.ink.polygon(p, self.rgb(color)); self.of.polygon(p, 255); self.up.polygon(p, high)


def ring(x, y, r, n=120, wave=0, m=0): return [(x + (r + wave * math.cos(m * a)) * math.cos(a - math.pi / 2), y + (r + wave * math.cos(m * a)) * math.sin(a - math.pi / 2)) for a in np.linspace(0, TAU, n + 1)[:-1]]


def swirl(x, y, r, way, turn, turns=1.45):
    """A curl that opens into a long end."""
    t = np.linspace(0, turns * TAU, 80); e = r * (.16 + .84 * (t / t[-1]) ** .9); q = [(x + p * math.cos(turn + way * s), y + p * math.sin(turn + way * s)) for p, s in zip(e, t)]; (a, b), (u, v) = q[-2:]; l = math.hypot(u - a, v - b); d, f = (u - a) / l, (v - b) / l
    return curve((q + [(u + d * s * r * 1.15 + f * way * s * s * r * .35, v + f * s * r * 1.15 - d * way * s * s * r * .35) for s in np.linspace(.12, 1, 8)])[::5])


def drop(x, y, turn, a0, a1, wide):
    """A petal between two distances from x, y."""
    t = np.linspace(0, TAU, 61)[:-1]; u = a0 + (a1 - a0) * (.5 - .5 * np.cos(t)); v = wide / 2 * np.sin(t) * np.sin(t / 2) ** .7 * 1.12; c, s = math.cos(turn), math.sin(turn); return [(x + p * c - q * s, y + p * s + q * c) for p, q in zip(u, v)]


def flower(b, x, y, r, n=8):
    """The round flower; gives the places of its pearls."""
    f = lambda j, half=0: -math.pi / 2 + (j + half) * TAU / n
    b.pool(ring(x, y, r * .945, 240, r * .05, n), "WHITE", 30); b.pool(ring(x, y, r * .86, 240, r * .045, n), "PINK", 40)
    for j in range(n): b.pool(drop(x, y, f(j), r * .24, r * .80, r * .40), "WHITE", 58)
    for j in range(n): b.pipe(drop(x, y, f(j), r * .33, r * .71, r * .24), "BERRY", r * .038, True, 58)
    b.pool(ring(x, y, r * .235), "MINT", 70); b.pipe(ring(x, y, r * .235, 90), "WHITE", r * .045, True, 60)
    return [(x, y, r * .125, "LEMON"), *[(x + r * .76 * math.cos(f(j, .5)), y + r * .76 * math.sin(f(j, .5)), r * .052, "LEMON") for j in range(n)], *[(x + r * .60 * math.cos(f(j)), y + r * .60 * math.sin(f(j)), r * .036, "SKY") for j in range(n)]]


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (abs(x[0, 0]), abs(y[0, 0])); night = i == 3; b = Bag(x, y, k, c); soft = 1.5 / k
    slow = fbm(x * .011, y * .011, 3, 4); crumb = fbm(x * .55, y * .55, 3, 6); fine = noise(x * 1.7, y * 1.7, 9)
    # ---- the tray, the dough with its rim, the icing that has run nearly to the edge
    e = rounded(x, y, W - 1.5, H - 1.5, 30) + .7 * noise(x * .09, y * .09, 2); a = np.ones(x.shape + (3,), F) * lin(c["tray"]); d = np.clip(-e, 0, 99); t = np.clip(d / 9 + .10 * slow + .07 * crumb, 0, 1); lo, mid, hi = (lin(v) for v in c["dough"]); dough = np.where((t < .45)[..., None], mix(lo, mid, t / .45), mix(mid, hi, (t - .45) / .55))
    up = 2.6 * np.sqrt(np.clip(1 - (1 - np.clip(d / 6, 0, 1)) ** 2, 0, 1)) + .30 * crumb + .12 * fine; gy, gx = np.gradient(up); lit = (gx * .6 + gy * .8) * k; dough = dough * (1 - .55 * np.clip(-lit, 0, 1))[..., None] + (np.clip(lit, 0, 1) * .16 * c["much"])[..., None]; a = mix(a, dough, cover(e, soft))
    s = rounded(x, y, W - 11, H - 11, 24) + 1.3 * noise(x * .035, y * .035, 8); q = np.clip(-s, 0, 99); a = a * (1 - .5 * np.exp(-np.clip(s, 0, 99) / 1.6) * (s > 0))[..., None]
    v = (y + H) / (2 * H); choc = np.stack([np.interp(v, (0, .42, 1), [float(lin(z)[j]) for z in c["icing"]]) for j in range(3)], -1).astype(F); choc = choc * (1 + .10 * slow)[..., None]
    up = 3.0 * np.sqrt(np.clip(1 - (1 - np.clip(q / 7, 0, 1)) ** 2, 0, 1)); gy, gx = np.gradient(blur(up, .6 * k)); lit = (gx * .6 + gy * .8) * k; choc = choc * (1 - .5 * np.clip(-lit, 0, 1))[..., None] + ((.10 * np.clip(lit, 0, 1) + .30 * np.exp(-((lit - .55) / .16) ** 2)) * c["much"])[..., None] * lin(c["sheen"])
    cy = -92 if tall else -28; glow = np.exp(-(((x + 40) * .8 + (y - cy) * 1.0) / 74 + .5 * slow) ** 2 * 1.3) * np.exp(-((y - cy) / (120 if tall else 80)) ** 2); choc = choc + (glow * .030 * c["much"])[..., None] * lin(c["sheen"]); a = mix(a, choc, cover(s, soft))
    # ---- the piped flower, small swirls beside it, sugar pearls
    if tall:
        pearls = flower(b, 0, -94, 78)
        for m in (-1, 1): b.pipe(swirl(m * 118, -48, 16, -m, math.pi * (m > 0) + 2.6 * m), "WHITE", 4.6); b.pipe(swirl(m * 118, -126, 16, m, math.pi * (m > 0) - 2.6 * m), "WHITE", 4.6); pearls += [(m * 100, -87, 4.4, "PINK"), (m * 118, -87, 6, "LEMON"), (m * 136, -87, 4.4, "MINT"), (m * 80, -28, 3.6, "SKY"), (m * 80, -152, 3.6, "SKY")]
    else:
        pearls = flower(b, 0, -28, 50)
        for m in (-1, 1):
            b.pipe(swirl(m * 88, -22, 16, -m, math.pi * (m > 0) + 2.6 * m), "WHITE", 4.6); b.pipe(swirl(m * 208, -22, 16, m, math.pi * (m < 0) - 2.6 * m), "WHITE", 4.6)
            pearls += [(m * 130, -28, 4.4, "PINK"), (m * 148, -28, 6, "LEMON"), (m * 166, -28, 4.4, "MINT"), (m * 60, -58, 3.4, "SKY"), (m * 60, 2, 3.4, "SKY"), (m * 238, -28, 4.4, "PINK")]
    small = lambda im: np.asarray(im.resize((x.shape[1], x.shape[0]), Image.BOX), F) / 255
    on, high = small(b.on), blur(small(b.high) * 13.4, .55 * k); tone = np.asarray(b.color.resize((x.shape[1], x.shape[0]), Image.BOX), F) / 255; full = small(b.color.convert("L").point(lambda v: 255 if v else 0)); tone = (tone / np.maximum(full, .02)[..., None]) ** 2.2
    def cast(a, m, far, much): o = max(1, int(far * k)); z = np.zeros_like(m); z[o:, o * 3 // 4:] = m[:-o, :-(o * 3 // 4)]; return a * (1 - much * blur(z, far * .55 * k) * (1 - m))[..., None]
    a = cast(a, on, 2.6, .60); gy, gx = np.gradient(high); lit = (gx * .6 + gy * .8) * k; sheen = lin(c["sheen"]); body = tone * (1 + .035 * slow)[..., None]; body = body * (1 - np.clip(-lit, 0, 1.3)[..., None] * np.array([.42, .50, .44], F)) + (1 - np.clip(tone, 0, 1)) * (np.clip(lit, 0, 1) * .24 * c["much"])[..., None]; body = body + (np.exp(-((lit - .72) / .20) ** 2) * .34 * c["much"])[..., None] * sheen; a = mix(a, body, on); front = on.copy()
    for u, v, r, color in pearls:
        d = np.hypot(x - u, y - v); m = cover(d - r, soft); front = np.maximum(front, m); a = a * (1 - .55 * np.exp(-(np.clip(np.hypot(x - u - r * .28, y - v - r * .40) - r * .86, 0, 99) / (r * .30)) ** 2) * (1 - m))[..., None]; z = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)); l = np.clip(-(x - u) / r * .46 - (y - v) / r * .60 + z * .66, 0, 1); q = lin(c[color]) * (.52 + .62 * l)[..., None]; q = q + ((np.exp(-(np.hypot(x - u + r * .34, y - v + r * .40) / (r * .24)) ** 2) * .85 + .10 * (1 - z) ** 2) * c["much"])[..., None] * sheen
        if c["lamp"] and color == "LEMON": q = lin("#FFC766") * (.62 + .75 * z)[..., None]; g = np.exp(-np.clip(d - r, 0, 99) / (r * 1.1)) * (1 - m); a = a * (1 + 1.5 * g[..., None] * np.array([1.2, .9, .5], F)) + (g * .07)[..., None] * lin("#FFB04E")
        a = mix(a, q, m)
    return grain(film(a), .004), blur(front, .3 * k), blur(np.where(front > .5, .8, .4).astype(F), 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Icing", "about": "One cookie as large as the screen: dark chocolate icing, a piped flower and a few sugar pearls.", "added": "2026-12-28", "tags": ["cookie", "icing", "chocolate", "flower", "day and night"]}, paint, {"tall": (390 - 176) / 780, "wide": (180 - 82) / 360}, over=1.5, jobs=2, lights=(1, 3))
