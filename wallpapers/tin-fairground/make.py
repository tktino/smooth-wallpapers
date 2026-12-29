"""A fair of printed tin: big wheel, tent and merry-go-round on a green hill, by day under clouds of tin, by night with its lamps lit. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
from craft import *
from render import SCENE
from two import both, fine
from PIL import Image
import tintoys as T
from tintoys import Tin, disc, pic, rounded, smooth, star, RED, SUN, CREAM, LEAF, TEAL, NAVY, ORANGE, SKY, TIN, KEY, WHITE

LAMP = np.array((1.0, .70, .30), F)


def wheel():
    """The big wheel, and where its lamps are."""
    X, Y, R = 54, 46, 42; ring = lambda r, n=80: [(X + r * math.sin(a), Y - r * math.cos(a)) for a in np.arange(n) * math.tau / n]; around = np.arange(12) * math.tau / 12
    o = [Tin(NAVY, lines=[([(X, Y), (X + s * 27, 104)], 5)], press=2.5, wear=.5) for s in (-1, 1)]
    o += [Tin(CREAM, lines=[([(X, Y), (X + R * math.sin(a), Y - R * math.cos(a))], 1.5)], press=.8, wear=0) for a in around]
    o += [Tin(RED, disc(X, Y, R + 2.4), cut=[disc(X, Y, R - 2.2)], press=2, wear=.7), Tin(RED, disc(X, Y, 25), cut=[disc(X, Y, 23)], press=1, wear=0)]
    for i, a in enumerate(around):
        u, v = X + R * math.sin(a), Y - R * math.cos(a); o += [Tin((SUN, TEAL, ORANGE, SKY)[i % 4], smooth((u - 5, v + 3, 1), (u + 5, v + 3, 1), (u + 3.6, v + 9), (u - 3.6, v + 9)), press=1.8, wear=.3), Tin((NAVY, RED)[i % 2], smooth((u - 5.4, v - 1, 1), (u, v - 5), (u + 5.4, v - 1, 1)), press=1.6, wear=.3)]
    return o + [Tin(SUN, disc(X, Y, 8), press=3.4, wear=.5, prints=pic(RED, star(X, Y, 5.6, 2.5), .8), rivets=[(X, Y, 1.6)]), Tin(LEAF, rounded(16, 101, 92, 107, 2), press=2.4, wear=.8)], [(x, y, 1.) for x, y in ring(R, 36)] + [(x, y, .7) for x, y in ring(24, 18)] + [(X, Y, 2.2)]


def tent():
    x = np.linspace(8, 100, 10); return T.tickets(), [(u, 51, .8) for u in x] + [(54 + s * u, v, .55) for s in (-1, 1) for u, v in ((6, 25), (13, 34), (26, 41), (39, 46))] + [(54, 88, 5.)]


def ride():
    return T.meetings(), [(u, 31, .8) for u in np.linspace(6, 102, 9)] + [(54, 60, 4.)]


def booth():
    """A stall with a striped awning."""
    return [Tin(TEAL, [(12, 60), (96, 60), (96, 104), (12, 104)], press=3, wear=.8, prints=[(CREAM, [(12, 97), (96, 97)], 2), *pic("#4A2632", rounded(20, 64, 88, 82, 1), 1.2)]), *[Tin(c, disc(x, 78, 5.4), press=5, wear=.2) for x, c in ((30, RED), (42, SUN), (54, ORANGE), (66, RED), (78, SUN))], Tin(SUN, [(8, 82), (100, 82), (100, 88), (8, 88)], press=2, wear=.8), Tin(CREAM, [(16, 36), (92, 36), (104, 58), (4, 58)], press=3, wear=.8, prints=[(RED, [(54 + a * .76, 34), (54 + b * .76, 34), (54 + b, 60), (54 + a, 60)]) for a, b in ((-50, -30), (-10, 10), (30, 50))]), *[Tin((RED, CREAM)[i % 2], smooth((4 + i * 20, 57, 1), (24 + i * 20, 57, 1), (22 + i * 20, 63), (14 + i * 20, 66), (6 + i * 20, 63)), press=2, wear=.5) for i in range(5)]], [(u, 58, .8) for u in np.linspace(8, 100, 7)] + [(54, 73, 3.)]


def cloud(seed):
    q = (((4, 60), (0, 48), (10, 38), (24, 38), (30, 22), (48, 16), (62, 28), (76, 24), (90, 34), (92, 42), (106, 48), (104, 60)), ((2, 60), (6, 46), (22, 44), (34, 28), (52, 32), (60, 42), (76, 34), (92, 42), (98, 52), (108, 60)))[seed % 2]
    return [Tin(WHITE, smooth((q[0][0], 60, 1), *q[1:-1], (q[-1][0], 60, 1)), press=9, wear=.7, prints=[("#C5DCE8", [(-4, 55), (112, 55)], 5)])]


class Fair:
    def __init__(s, name, over, night):
        w, h = SCENE[name]; s.k, s.night = over, night; s.W, s.H = round(w * over), round(h * over); s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(F); s.x /= over; s.y /= over; s.a = np.zeros((s.H, s.W, 3), F); s.front = np.zeros((s.H, s.W), F); s.near = np.zeros((s.H, s.W), F); s.lamps = []

    def put(s, rows, cx, foot, wide, seed, near, front=True, tone=None, lamps=(), shade=.4):
        """Tin parts, as wide as wanted, with the shade they throw."""
        p = np.concatenate([r.reach() for r in rows]); lo, hi = p.min(0), p.max(0); z = 100 / max(hi - lo); M = 54 - (lo + hi) / 2 * z; q = T.paint(rows, seed).convert("RGBA"); b = q.getbbox(); q = q.crop(b); f = wide * s.k / q.width; q = np.asarray(q.convert("RGBa").resize((round(q.width * f), round(q.height * f)), Image.LANCZOS), F) / 255
        x0, y0 = round(cx * s.k - q.shape[1] / 2), round(foot * s.k - q.shape[0]); G = round(14 * s.k); q = np.pad(q, ((G, G), (G, G), (0, 0))); x0 -= G; y0 -= G; l, t, r, u = max(0, x0), max(0, y0), min(s.W, x0 + q.shape[1]), min(s.H, y0 + q.shape[0]); q = q[t - y0:u - y0, l - x0:r - x0]; m = q[..., 3]; c = np.clip(q[..., :3] / np.maximum(m, 1e-3)[..., None], 0, 1) ** 2.2; here = np.s_[t:u, l:r]
        sh = blur(np.roll(m, (round(6 * s.k), round(4 * s.k)), (0, 1)), 3 * s.k); s.a[here] *= (1 - shade * sh * (1 - m))[..., None]
        if tone is not None: c = c * np.array(tone, F)
        s.a[here] = mix(s.a[here], c, m); s.near[here] = mix(s.near[here], np.full(m.shape, near, F), m)
        if front: s.front[here] = np.maximum(s.front[here], m)
        o = 864 / 108
        for u_, v_, r_ in lamps: s.lamps.append((((u_ * z + M[0]) * o - b[0]) * f / s.k + (x0 + G) / s.k, ((v_ * z + M[1]) * o - b[1]) * f / s.k + (y0 + G) / s.k, r_ * wide / 400))

    def hill(s, line, color, low, near, seed, stripe=None):
        """One pressed sheet of green: a rounded edge that catches the light, a printed line beside it, and little else."""
        x = s.x[0]; e = np.interp(x, *zip(*line)) if len(line) < 3 else np.interp(x, np.linspace(line[0][0], line[-1][0], 400), curve(line)); d = s.y - e[None, :]; d = d / np.sqrt(1 + np.gradient(e, x) ** 2)[None, :]; m = np.clip(d * s.k + .5, 0, 1)
        shade = np.exp(-np.clip(-d, 0, None) / 9) * (d < 0) * .42; s.a *= (1 - shade)[..., None]
        t = np.clip(d / 900, 0, 1) ** .8; c = mix(lin(color), lin(low), t); c = c * (1 + .035 * noise(s.x * .006, s.y * .006, seed) + .012 * noise(s.x * .5, s.y * .5, seed + 1))[..., None]
        c = c * (1 + .55 * np.exp(-((d - 5) / 3.2) ** 2) - .35 * np.exp(-(d / 1.6) ** 2) + .10 * np.exp(-d / 60))[..., None]
        if stripe: c = mix(c, lin(stripe), .75 * np.clip(1.8 - np.abs(d - 19), 0, 1))
        worn = np.clip((noise(s.x * .05, s.y * .05, seed + 3) + .5 * noise(s.x * .2, s.y * .2, seed + 4) - .80) * 6, 0, 1) * np.exp(-np.clip(d, 0, None) / 5); c = mix(c, lin("#A9AFB0"), worn * .8)
        s.a = mix(s.a, c * (np.array((.105, .15, .25), F) if s.night else 1), m); s.front = np.maximum(s.front, m); s.near = mix(s.near, np.full(m.shape, near, F), m)

    def light(s):
        """The lamps: small glass bulbs by day, burning by night, each with its soft glow."""
        for x, y, r in s.lamps:
            big = r > 1.9; rad = 2.4 * min(r, 1.0); g = (46 if big else 13) * max(r / (4 if big else 1), .5); q = round(4.5 * g * s.k); X, Y = round(x * s.k), round(y * s.k); here = np.s_[max(0, Y - q):Y + q, max(0, X - q):X + q]; d = np.hypot(s.x[here] - x, s.y[here] - y)
            if s.night: s.a[here] += LAMP * ((.34 if big else .26) * np.exp(-(d / g) ** 2 * 1.4) + (0 if big else .05) * np.exp(-(d / g / 2.4) ** 2))[..., None]
            if not big: m = cover(d - rad, 1 / s.k); s.a[here] = mix(s.a[here], np.array((1., .90, .62), F) if s.night else lin("#FFF1C4"), m)


def curve(line):
    """Heights along a soft line through the points."""
    p = np.array(line, F); x = np.linspace(p[0, 0], p[-1, 0], 400); y = np.interp(x, p[:, 0], p[:, 1])
    for _ in range(3): y = np.convolve(np.pad(y, 30, mode="reflect", reflect_type="odd"), np.ones(61) / 61, "valid")
    return y


def paint(name, i, over):
    night, tall = i == 3, name == "tall"; s = Fair(name, over, night); w, h = SCENE[name]; move = 40 if tall else 0; base = (1105 if tall else 800) + move; v = np.clip(s.y / base, 0, 1); dim = (.17, .21, .36) if night else None
    stops = [(0, "#081022"), (.55, "#0F1D3A"), (1, "#22406A")] if night else [(0, "#2469A6"), (.60, "#2E7AB2"), (.80, "#5AA3CC"), (1, "#A9D6E2")]
    s.a[:] = np.stack([np.interp(v, [t for t, _ in stops], [lin(c)[j] for _, c in stops]) for j in range(3)], -1); s.a *= (1 - .10 * ((s.x - w / 2) / (w / 2)) ** 2 + .010 * noise(s.x * .4, s.y * .4, 3))[..., None]
    if night:
        g = np.random.default_rng(8)
        for _ in range(26 if tall else 40):
            x, y, r = g.uniform(20, w - 20), g.uniform(30, base * .72), g.uniform(1.0, 2.0)
            if h * .085 < y < h * .27 and .08 * w < x < .92 * w: continue
            m = cover(np.hypot(s.x - x, s.y - y) - r, 1 / over); s.a = mix(s.a, lin("#C9D4EE"), m * .8)
    clouds = ((130, 835, 250, 0), (560, 770, 190, 1), (1010, 745, 210, 0)) if tall else ((150, 560, 330, 0), (640, 520, 250, 1), (1420, 500, 270, 0), (2030, 560, 330, 1))
    for x, y, wd, k in clouds: s.put(cloud(k), x, y + move, wd, 11 + k, .12, False, (.045, .065, .13) if night else (.93, .97, 1.), shade=.18)
    if tall:
        s.hill([(-60, 1055), (200, 1025), (560, 1050), (860, 1015), (1150, 1040)], "#4F9A78", "#3F8567", .3, 21)
        s.put(wheel()[0], 745, 1102, 400, 7, .42, tone=dim, lamps=wheel()[1]); s.put(tent()[0], 235, 1112, 330, 4, .45, tone=dim, lamps=tent()[1]); s.put(ride()[0], 478, 1132, 236, 6, .5, tone=dim, lamps=ride()[1]); s.put(booth()[0], 975, 1130, 160, 9, .5, tone=dim, lamps=booth()[1])
        s.hill([(-60, 1122), (260, 1106), (640, 1126), (900, 1118), (1150, 1090)], "#3F8E50", "#337A45", .6, 22, "#7DB35A"); s.hill([(-60, 1480), (300, 1540), (700, 1460), (1150, 1380)], "#378148", "#2D6C3D", .75, 23); s.hill([(-60, 1970), (400, 1890), (800, 1950), (1150, 2030)], "#2F7241", "#255C34", .9, 24)
    else:
        s.hill([(-60, 720), (400, 690), (1000, 715), (1600, 680), (2260, 720)], "#4F9A78", "#3F8567", .3, 21)
        for f, x, y, wd, k, n in ((tent, 420, 772, 280, 4, .45), (booth, 760, 775, 144, 9, .48), (wheel, 1110, 768, 328, 7, .42), (ride, 1470, 778, 224, 6, .5), (booth, 1760, 770, 136, 5, .48)): s.put(f()[0], x, y, wd, k, n, tone=dim, lamps=f()[1])
        s.hill([(-60, 760), (500, 752), (1100, 770), (1650, 756), (2260, 740)], "#3F8E50", "#337A45", .6, 22, "#7DB35A"); s.hill([(-60, 1010), (600, 1050), (1400, 980), (2260, 930)], "#378148", "#2D6C3D", .75, 23); s.hill([(-60, 1260), (700, 1200), (1500, 1240), (2260, 1290)], "#2F7241", "#255C34", .9, 24)
    s.light(); return np.clip(fine(np.clip(s.a, 0, 1), .005), 0, 1), np.clip(s.front, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Tin Fairground", "added": "2026-12-28", "about": "A fair of printed tin on a green hill: big wheel, striped tent, merry-go-round. Clouds of tin by day, burning lamps by night.", "tags": ["tin", "toys", "fair", "ferris wheel", "circus", "vintage", "colorful", "green", "day and night"]}, paint, {"tall": .2475, "wide": .262}, over=1.5, jobs=3, quality=92)
