"""The works of a large old clock, seen from behind its dial: wheels that drive each other, a balance with its blue spring, red bearings, the lower half in shadow. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE
from two import both, fine
from PIL import Image, ImageDraw

DAY = dict(plate=("#43382E", "#64533F"), light=1.0, tint=(1.04, 1.0, .93), dark=.27)
NIGHT = dict(plate=("#171412", "#2A231D"), light=.40, tint=(.98, .97, 1.02), dark=.22)
BRASS, GOLD, STEEL, COPPER, BLUE, RUBY = "#C4913A", "#DDB05A", "#A3ACB4", "#A8663E", "#3E64C0", "#B01430"
LX, LY = -.55, -.835                                       # the light comes from the upper left


def ease(a, b, x): return step(a, b, x).astype(F)
def at(x, y, r, a): q = math.radians(a); return x + r * math.sin(q), y - r * math.cos(q)
def ring(x, y, r, n=160): return [at(x, y, r, 360 / n * i) for i in range(n)]


def teeth(x, y, n, z, turn):
    """The outline of a wheel: n teeth of the module z, one of them at the angle turn."""
    R, p = n * z / 2, 360 / n; return [at(x, y, r, turn + p * (i + f)) for i in range(n) for f, r in ((-.5, R - 1.2 * z), (-.31, R - 1.2 * z), (-.27, R - .5 * z), (-.21, R + .25 * z), (-.12, R + .92 * z), (0, R + 1.0 * z), (.12, R + .92 * z), (.21, R + .25 * z), (.27, R - .5 * z), (.31, R - 1.2 * z))]


def next_to(w, n, way):
    """Where a wheel of n teeth stands that is driven by the wheel w in the direction way, and how it is turned so that the teeth go into each other."""
    x, y, m, z, t = w; u, v = at(x, y, z * (m + n) / 2, way); f = ((way - t) / (360 / m)) % 1; return u, v, n, z, way + 180 + (f - .5) * 360 / n


class Works:
    def __init__(s, x, y, k): s.x, s.y, s.k = x, y, k; s.a = np.zeros(x.shape + (3,), F); s.front = np.zeros(x.shape, F); s.near = np.full(x.shape, .1, F)

    def part(s, l, t, r, b):
        h, w = s.x.shape; q = [int(np.clip(v * s.k + m / 2, 0, m)) for v, m in ((l, w), (t, h), (r, w), (b, h))]; return np.s_[q[1]:q[3], q[0]:q[2]] if q[2] - q[0] > 2 and q[3] - q[1] > 2 else None

    def mask(s, here, shapes=(), cut=(), lines=(), soft=0.):
        """Coverage of filled outlines, less the cut ones, and of lines (points, width). soft: radius that rounds the corners."""
        h, w = s.x[here].shape; x0, y0 = s.x[here][0, 0], s.y[here][0, 0]; im = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(im); q = lambda p: [((u - x0) * s.k * 2 + 1, (v - y0) * s.k * 2 + 1) for u, v in p]
        for p in shapes: d.polygon(q(p), fill=255)
        for p, wide in lines:
            e = q(p); d.line(e, fill=255, width=max(1, round(wide * s.k * 2)), joint="curve"); r = wide * s.k
            for u, v in (e[0], e[-1]): d.ellipse((u - r, v - r, u + r, v + r), fill=255)
        for p in cut: d.polygon(q(p), fill=0)
        m = np.asarray(im.resize((w, h), Image.BOX), F) / 255
        if soft: g = soft * s.k; m = np.clip((blur(np.pad(m, 8, mode="edge"), g)[8:-8, 8:-8] - .5) * g * 2.2 + .5, 0, 1)
        return m

    def lay(s, here, m, base, grain=None, lift=2., bevel=1.3, gloss=1., seed=0, near=.5, front=True, wear=1., shine=0.):
        """A piece of metal: the shade it throws, its brushed face, and an edge that catches the light."""
        k = s.k; X, Y = s.x[here], s.y[here]
        for l, st in ((lift, .62), (lift * .3, .45)):
            d = max(1, round(3 * l * k)); z = blur(np.pad(m, d), .55 * l * k); z = np.roll(z, (round(-LY * l * k), round(-LX * l * k)), (0, 1))[d:-d, d:-d]; s.a[here] *= (1 - st * z)[..., None]
        p = 6; H = blur(np.pad(m, p, mode="edge"), bevel * k * .42)[p:-p, p:-p]; gy, gx = np.gradient(H); e = -(gx * LX + gy * LY) * bevel * k * 1.7; rim = np.clip(np.hypot(gx, gy) * bevel * k * 1.25, 0, 1)
        if grain and grain[0] == "ring":
            cx, cy = grain[1:3]; r = np.hypot(X - cx, Y - cy); t = np.arctan2(X - cx, -(Y - cy)); an = (.5 + .5 * np.cos(2 * (t + .75))) ** 2.2 + .22 * (.5 + .5 * np.cos(4 * (t - .35))) ** 5; g = noise(r * 2.4, r * 0 + seed, seed) * .6 + noise(r * 6, t * 3, seed + 1) * .4
        elif grain and grain[0] == "line": q = math.radians(grain[1]); u, v = X * math.sin(q) - Y * math.cos(q), X * math.cos(q) + Y * math.sin(q); an = .42 + .22 * np.sin(u * .045 + seed); g = noise(v * 4.5, u * .10, seed); an = an + (.34 * (((v / grain[2]) % 1) - .5) if len(grain) > 2 else 0)
        else: an = .45; g = 0
        old = fbm(X * .035, Y * .035, 4, seed + 5) * wear; spots = np.clip(noise(X * .22, Y * .22, seed + 7) - .35, 0, 1) * wear; b = lin(base); f = .24 + .86 * an + .085 * g + .10 * old
        c = b * np.clip(f, .05, 3)[..., None]; c = mix(c, c * np.array((.62, .50, .40), F), np.clip(.55 * spots + .22 * old, 0, .7)); hot = mix(b, np.ones(3, F), .55); c = c + hot * (gloss * .62 * np.clip(an - .45, 0, 1) ** 2)[..., None] + shine
        c = c * (1 - .62 * np.clip(-e, 0, 1) - .10 * rim)[..., None] + hot * (gloss * 1.0 * np.clip(e, 0, 1.2) ** 1.4)[..., None]; s.a[here] = mix(s.a[here], c, m)
        if front: s.front[here] = np.maximum(s.front[here], m)
        s.near[here] = mix(s.near[here], np.full(m.shape, near, F), m)

    def wheel(s, w, base, arms=6, hub=.17, rim=.80, wide=.085, seed=0, lift=2.4, near=.5, front=True, step_=True):
        x, y, n, z, t = w; R = n * z / 2; here = s.part(x - R - 2 * z, y - R - 2 * z, x + R + 2 * z, y + R + 2 * z)
        if here is None: return
        m = s.mask(here, [teeth(*w)])
        if arms:
            hole = s.mask(here, [ring(x, y, R * rim)], [ring(x, y, R * hub)]); X, Y = s.x[here] - x, s.y[here] - y; r = np.hypot(X, Y); bars = np.zeros(m.shape, F)
            for i in range(arms): q = math.radians(t + 360 / arms * i + 8); u, v = X * math.sin(q) - Y * math.cos(q), np.abs(X * math.cos(q) + Y * math.sin(q)); half = R * wide * (1.25 - .62 * np.clip(u / R / rim, 0, 1) + .9 * np.clip(u / R / rim - .82, 0, 1)); bars = np.maximum(bars, cover(np.maximum(v - half, -u), 1.2 / s.k))
            g = max(.8, R * .020) * s.k; hole = np.clip((blur(hole * (1 - bars), g) - .5) * g * 2.2 + .5, 0, 1); m = m * (1 - hole)
        s.lay(here, m, base, ("ring", x, y), lift, min(1.4, .42 * z), 1., seed, near, front)
        if step_:                                          # the rim is turned a little lower than the teeth, the hub stands higher
            for r, wd in ((R - 2.5 * z, .5), (R * rim + .035 * R, .35)):
                q = s.mask(here, lines=[(ring(x, y, r) + ring(x, y, r)[:2], wd)]) * m; s.a[here] *= (1 - .55 * q)[..., None]; q2 = np.roll(q, (round(.4 * s.k), round(.26 * s.k)), (0, 1)) * m; s.a[here] = s.a[here] + (q2 * .16)[..., None] * lin(base)

    def disc(s, x, y, r, base, lift=1.4, bevel=1.2, seed=0, near=.6, hole=0, front=True, gloss=1., grain=True):
        here = s.part(x - r - 9, y - r - 9, x + r + 9, y + r + 9)
        if here is not None: s.lay(here, s.mask(here, [ring(x, y, r)], [ring(x, y, hole)] if hole else ()), base, ("ring", x, y) if grain else None, lift, bevel, gloss, seed, near, front, .5)

    def screw(s, x, y, r, a, base=BLUE, near=.7, front=True):
        s.disc(x, y, r * 1.28, "#3A2A18", .3, .5, 1, near, front=front, gloss=.3); s.disc(x, y, r, base, .7, r * .38, 2, near, front=front, gloss=1.2); here = s.part(x - r - 3, y - r - 3, x + r + 3, y + r + 3)
        if here is None: return
        p, q = at(x, y, r * .98, a), at(x, y, r * .98, a + 180); m = s.mask(here, lines=[((p, q), r * .24)]) * s.mask(here, [ring(x, y, r * .97)]); s.a[here] *= (1 - .86 * m)[..., None]; e = np.roll(m, (max(1, round(.07 * r * s.k)),) * 2, (0, 1)) * (1 - m); s.a[here] += (e * .22)[..., None] * lin(base)

    def ruby(s, x, y, r, near=.75, front=True):
        """A red stone that carries an axle: set in gold, lit through from the upper left."""
        s.disc(x, y, r * 1.55, GOLD, 1.0, .9, 3, near, front=front); here = s.part(x - r - 2, y - r - 2, x + r + 2, y + r + 2)
        if here is None: return
        X, Y = (s.x[here] - x) / r, (s.y[here] - y) / r; q = np.hypot(X, Y); m = cover((q - 1) * r, 1.2 / s.k); d = X * -LX + Y * -LY; c = lin(RUBY) * (.42 + 1.1 * np.clip(d * .8 + .1, 0, 1) ** 1.5 * (1 - .4 * q))[..., None]; c = c + np.array((1., .55, .50), F) * (.9 * np.exp(-((X + .42) ** 2 + (Y + .55) ** 2) / .035) + .30 * np.exp(-((q - .80) / .07) ** 2) * np.clip(d, 0, 1))[..., None]; c = c * (1 - .7 * np.exp(-((q - 1) / .10) ** 2))[..., None]
        s.a[here] = mix(s.a[here], np.clip(c, 0, 1), m); s.disc(x, y, r * .34, STEEL, .3, .5, 4, near, front=front)

    def spring(s, x, y, r0, r1, turns, wide, base=BLUE, near=.75, lift=1.2, front=True, end=None):
        q = [at(x, y, r0 + (r1 - r0) * t, 360 * turns * t) for t in np.linspace(0, 1, int(turns * 70))] + (end or []); here = s.part(x - r1 - 12, y - r1 - 12, x + r1 + 12, y + r1 + 12)
        if here is not None: s.lay(here, s.mask(here, lines=[(q, wide)]), base, ("ring", x, y), lift, wide * .8, 1.6, 5, near, front, 0)

    def balance(s, x, y, r, turn, near=.78, front=True):
        """The wheel that swings to and fro: a rim with small screws, two arms, and the spring as fine as a hair."""
        here = s.part(x - r - 14, y - r - 14, x + r + 14, y + r + 14)
        if here is None: return
        for i in range(16):
            a = turn + 11 + 22.5 * i; p, q = at(x, y, r - 1, a), at(x, y, r + 3.6, a); s.lay(here, s.mask(here, lines=[((p, q), 2.6)]), GOLD, ("line", a + 90), 1.6, 1.0, 1.1, i, near, front, 0)
        m = np.maximum(s.mask(here, [ring(x, y, r)], [ring(x, y, r * .86)]), np.maximum(s.mask(here, [ring(x, y, r * .20)]), s.mask(here, lines=[((at(x, y, r * .92, turn), at(x, y, r * .92, turn + 180)), r * .11)]))); g = .9 * s.k; m = np.clip((blur(m, g) - .5) * g * 2.2 + .5, 0, 1); s.lay(here, m, "#F0CF86", ("ring", x, y), 6.5, 1.6, 1.3, 8, near, front, .4)
        s.spring(x, y, r * .16, r * .74, 5.5, 1.15, "#4C7BEA", near=near, front=front, lift=1.4)

    def bridge(s, pts, wides, base=BRASS, stripe=7., lift=4., near=.72, seed=9, front=True):
        """A plate that holds bearings: a rounded shape around the points, with the broad brushed waves of a good clock."""
        p = np.array(pts, F); w = max(wides) + 14; here = s.part(p[:, 0].min() - w, p[:, 1].min() - w, p[:, 0].max() + w, p[:, 1].max() + w)
        if here is None: return
        m = np.zeros(s.x[here].shape, F)
        for (a, b), ra, rb in zip(zip(pts, pts[1:]), wides, wides[1:]):
            for t in np.linspace(0, 1, 40): r = ra + (rb - ra) * t - 5.5 * math.sin(math.pi * t) * (min(ra, rb) > 9); u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; m = np.maximum(m, cover(np.hypot(s.x[here] - u, s.y[here] - v) - r, 1.2 / s.k))
        g = 1.6 * s.k; m = np.clip((blur(np.pad(m, 9, mode="edge"), g)[9:-9, 9:-9] - .5) * g * 2.2 + .5, 0, 1); s.lay(here, m, base, ("line", 38, stripe), lift, 2.0, 1.1, seed, near, front, .6)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); s = Works(x, y, k); ox, oy = (0, 0) if tall else (40, 100)
    # ---- The back plate: bronze, dabbed all over with small brushed rounds, worn
    z = 11.; row = np.floor(y / (z * .82)); u, v = ((x + (row % 2) * z * .5) / z) % 1 - .5, (y / (z * .82)) % 1 - .5; rr, th = np.hypot(u, v * .82), np.arctan2(u, -v); pearl = (.5 + .5 * np.cos(2 * (th + .7))) ** 2 - .4 + .25 * noise(rr * 26, row, 40); low = ease(-H * .50, H * .05, y); soft = fbm(x * .007, y * .007, 4, 41)
    s.a[:] = mix(lin(c["plate"][0]), lin(c["plate"][1]), np.clip(.42 + .34 * soft - .25 * (y / H), 0, 1)) * (1 + (.055 + .17 * low) * pearl + .03 * noise(x * .5, y * 3.2, 42))[..., None]
    # ---- Far back, in the dark: the large wheels that carry the weight
    far = (-70, 205, 54, 5.4, 3) if tall else (-205, 118, 44, 5.4, 3); s.wheel(far, BRASS, 6, seed=60, lift=5, near=.2, front=False); f2 = next_to(far, 22, 74)
    if tall: s.wheel(f2, STEEL, 5, seed=61, lift=4, near=.2, front=False); s.screw(*f2[:2], 7, 20, STEEL, .2, False)
    s.disc(*far[:2], 20, GOLD, 3, seed=62, near=.2, front=False); s.ruby(*far[:2], 7, .2, False)
    if not tall: f3 = (246, 96, 40, 4.6, 0); s.wheel(f3, COPPER, 5, seed=63, lift=5, near=.2, front=False); s.disc(*f3[:2], 15, GOLD, 3, seed=64, near=.2, front=False); s.ruby(*f3[:2], 6, .2, False)
    back = (s.near > .15).astype(F); back = blur(back, .3 * k); s.a *= (1 - ((.62 if i == 1 else .66) if tall else (.45 if i == 1 else .55)) * back)[..., None]
    # ---- The train: every wheel here is driven by the one before
    g1 = (36 + ox, -57 + oy, 72, 3.3, 0); g2 = next_to(g1, 28, 257); g3 = next_to(g2, 20, 6); s.wheel(g3, COPPER, 5, seed=71, lift=3.4, near=.42); s.wheel(g2, STEEL, 5, seed=72, lift=3.6, near=.45); s.wheel(g1, BRASS, 6, seed=73, lift=5.5, near=.5)
    q = (*g1[:2], 14, 3.3, 10); s.disc(*g1[:2], 27, GOLD, 2.4, 1.6, 74, .55); s.wheel(q, STEEL, 0, seed=75, lift=3, near=.58, step_=False); s.ruby(*g1[:2], 8.4)
    for gw, r in ((g2, 5.4), (g3, 4.6)): s.disc(*gw[:2], r * 2.3, GOLD, 1.8, 1.2, 76, .5); s.ruby(*gw[:2], r)
    # ---- The balance under its bridge
    bx, by = 110 + ox, -5 + oy; s.balance(bx, by, 44, 62); s.bridge([(bx, by), (bx + 36, by + 30), (bx + 66, by + 58)], [10, 13, 24], STEEL); s.ruby(bx, by, 5.4, .85); s.screw(bx + 41, by + 35, 5.4, 35, near=.85)
    # ---- The light falls in through the dial from the upper left; the lower half stays in shadow
    a = s.a; d = (y - (24 + oy)) + .34 * (x - ox); shade = ease(-62, 62, d + 5 * noise(x * .012, y * .012, 50)); a = a * (c["light"] * np.array(c["tint"], F)) if i == 1 else np.where(s.front[..., None] > 0, mix(a, a * c["light"] * np.array(c["tint"], F), s.front), a)
    a = a * (1 - (1 - c["dark"]) * shade)[..., None]; far_ = np.hypot(x / W * .8, y / H); a = a * (1 - .30 * ease(.6, 1.3, far_))[..., None]
    if i == 1: warm = np.exp(-(((x + W * .55) / (W * 1.2)) ** 2 + ((y + H * .25) / (H * .42)) ** 2)); a = a * (1 + .16 * warm)[..., None]
    else: lamp = np.exp(-(((x - 10 - ox) / 150) ** 2 + ((y + 80 - oy) / 105) ** 2)); a = a * (.66 + .80 * lamp * np.clip(s.front + .15, 0, 1))[..., None]
    return np.clip(fine(np.clip(a, 0, 1), .005), 0, 1), np.clip(s.front, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Behind the Dial", "added": "2026-12-28", "about": "The works of a large old clock, seen from behind: brass and steel wheels that drive each other, a balance with its blue spring, red bearings, half in shadow.", "tags": ["clockwork", "gears", "clock", "brass", "mechanical", "vintage", "steampunk", "dark", "day and night"]}, paint, {"tall": .2703, "wide": .2803}, over=1.5, jobs=2, quality=92)
