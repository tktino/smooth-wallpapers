"""Brushed brass and steel for icons, the same hand as the wallpaper Behind the Dial: plates with bevels, turned parts, wheels that fit together, screws, springs, engraving. Units: an icon is 108. Needs numpy and Pillow."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from craft import *
from render import noise, fbm
from PIL import Image, ImageDraw

BRASS, GOLD, STEEL, IRON, COPPER, BLUE, RUBY = "#C4913A", "#E0B45E", "#C9D3DE", "#39434F", "#B06A40", "#3E64C0", "#B01430"
LX, LY = -.55, -.835                                       # the light comes from the upper left
ANG = lambda a: math.radians(a)
def at(x, y, r, a): return x + r * math.sin(ANG(a)), y - r * math.cos(ANG(a))
def ring(x, y, r, n=140): return [at(x, y, r, 360 / n * i) for i in range(n)]
def arc(x, y, r, a, b, n=40, ry=None): return [(x + r * math.sin(ANG(a + (b - a) * i / n)), y - (ry or r) * math.cos(ANG(a + (b - a) * i / n))) for i in range(n + 1)]
def box(l, t, r, b, c=0.): return [(l + c, t), (r - c, t), (r, t + c), (r, b - c), (r - c, b), (l + c, b), (l, b - c), (l, t + c)] if c else [(l, t), (r, t), (r, b), (l, b)]
def bend(*p, n=14):
    """A smooth line through the points."""
    p = [p[0], *p, p[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n): t = i / n; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [p[-1]]


def teeth(x, y, n, z, turn=0.):
    """The outline of a wheel: n teeth of the module z, one of them at the angle turn."""
    R, p = n * z / 2, 360 / n; return [at(x, y, r, turn + p * (i + f)) for i in range(n) for f, r in ((-.5, R - 1.2 * z), (-.31, R - 1.2 * z), (-.27, R - .5 * z), (-.21, R + .25 * z), (-.12, R + .92 * z), (0, R + 1.0 * z), (.12, R + .92 * z), (.21, R + .25 * z), (.27, R - .5 * z), (.31, R - 1.2 * z))]


def next_to(w, n, way):
    """Where a wheel of n teeth stands that is driven by the wheel w in the direction way, turned so that the teeth go into each other."""
    x, y, m, z, t = w; u, v = at(x, y, z * (m + n) / 2, way); f = ((way - t) / (360 / m)) % 1; return u, v, n, z, way + 180 + (f - .5) * 360 / n


DIGITS = {"0": [arc(.5, .5, .36, 0, 360, 24, .48)], "1": [[(.26, .22), (.55, .02), (.55, .98)]], "2": [arc(.5, .29, .33, -80, 120, 14, .27) + [(.16, .97), (.86, .97)]], "3": [arc(.48, .27, .30, -70, 180, 14, .25), arc(.48, .74, .35, 0, 250, 16, .24)], "4": [[(.66, .98), (.66, .02), (.12, .70), (.90, .70)]], "5": [[(.80, .03), (.26, .03), (.22, .45)] + arc(.48, .67, .34, -30, 230, 16, .30)], "6": [bend((.72, .04), (.30, .35), (.17, .68)), arc(.5, .69, .33, 0, 360, 20, .29)], "7": [[(.14, .03), (.86, .03), (.40, .98)]], "8": [arc(.5, .26, .28, 0, 360, 20, .24), arc(.5, .74, .34, 0, 360, 20, .24)], "9": [arc(.5, .31, .33, 0, 360, 20, .29), bend((.83, .32), (.70, .65), (.28, .96))]}


class Bench:
    def __init__(s, n, more=10.):
        s.k = n / 108; s.n = round(n * (108 + 2 * more) / 108); g = (np.arange(s.n, dtype=F) + .5) / s.k - more; s.o = more; s.x, s.y = np.meshgrid(g, g); s.a = np.zeros((s.n, s.n, 3), F); s.m = np.zeros((s.n, s.n), F); s.seed = 1; s.log = []

    def next(s): s.seed += 1; return s.seed

    def part(s, pts, pad=4.):
        p = np.array(pts, F); lo, hi = p.min(0) - pad, p.max(0) + pad; q = [int(np.clip((v + s.o) * s.k, 0, s.n)) for v in (*lo, *hi)]; return np.s_[q[1]:max(q[3], q[1] + 3), q[0]:max(q[2], q[0] + 3)]

    def mask(s, here, shapes=(), cut=(), lines=(), soft=0., ends=True):
        h, w = s.x[here].shape; x0, y0 = s.x[here][0, 0], s.y[here][0, 0]; z = 3; im = Image.new("L", (w * z, h * z)); d = ImageDraw.Draw(im); q = lambda p: [((u - x0) * s.k * z + 1, (v - y0) * s.k * z + 1) for u, v in p]
        for p in shapes: d.polygon(q(p), fill=255)
        for p, wide in lines:
            e = q(p); d.line(e, fill=255, width=max(1, round(wide * s.k * z)), joint="curve"); r = wide * s.k * z / 2
            if ends:
                for u, v in (e[0], e[-1]): d.ellipse((u - r, v - r, u + r, v + r), fill=255)
        for p in cut: d.polygon(q(p), fill=0)
        m = np.asarray(im.resize((w, h), Image.BOX), F) / 255; return s.round(m, soft) if soft else m

    def round(s, m, soft):
        g = soft * s.k; p = int(g * 3) + 2; return np.clip((blur(np.pad(m, p, mode="edge"), g)[p:-p, p:-p] - .5) * g * 2.2 + .5, 0, 1)

    def shade(s, here, m, lift):
        """The shadow a piece throws on what lies under it."""
        for l, st in ((lift, .55), (lift * .35, .45)):
            d = max(1, round(3 * l * s.k)); z = blur(np.pad(m, d), .55 * l * s.k); z = np.roll(z, (round(-LY * l * s.k), round(-LX * l * s.k)), (0, 1))[d:-d, d:-d]; s.a[here] *= (1 - st * z)[..., None]

    def put(s, here, m, c): s.a[here] = s.a[here] * (1 - m[..., None]) + np.clip(c, 0, 1.2) * m[..., None]; s.m[here] = m + s.m[here] * (1 - m)

    def lay(s, here, m, base, grain=None, lift=1.6, bevel=1.3, gloss=1., wear=1.):
        """A flat piece of metal: its shadow, its brushed face, and an edge that catches the light. grain: ("ring", x, y) or ("line", angle[, width of the waves])."""
        k, sd = s.k, s.next(); X, Y = s.x[here], s.y[here]; s.shade(here, m, lift); p = 8; H = blur(np.pad(m, p, mode="edge"), bevel * k * .42)[p:-p, p:-p]; gy, gx = np.gradient(H); e = -(gx * LX + gy * LY) * bevel * k * 1.7; rim = np.clip(np.hypot(gx, gy) * bevel * k * 1.25, 0, 1)
        if grain and grain[0] == "ring": cx, cy = grain[1:3]; r = np.hypot(X - cx, Y - cy); t = np.arctan2(X - cx, -(Y - cy)); an = (.5 + .5 * np.cos(2 * (t + .75))) ** 2.2 + .22 * (.5 + .5 * np.cos(4 * (t - .35))) ** 5; g = noise(r * 3.6, r * 0 + sd, sd) * .6 + noise(r * 8, t * 3, sd + 1) * .4
        elif grain and grain[0] == "pearl": z = grain[1]; row = np.floor(Y / (z * .80)); u, v = ((X + (row % 2) * z * .5) / z) % 1 - .5, (Y / (z * .80)) % 1 - .5; q = np.hypot(u, v * .8); an = .46 + .17 * np.cos(2 * (np.arctan2(u, -v * .8) + .7)) * np.clip(q * 5, 0, 1) - .10 * np.clip((q - .36) / .12, 0, 1); g = noise(np.hypot(u, v * .8) * 22, row, sd)
        elif grain: q = ANG(grain[1]); u, v = X * math.sin(q) - Y * math.cos(q), X * math.cos(q) + Y * math.sin(q); an = .54 + .22 * np.sin(u * .07 + sd); g = noise(v * 5.5, u * .12, sd); an = an + (.34 * (((v / grain[2]) % 1) - .5) if len(grain) > 2 else 0)
        else: an = .5; g = 0
        old = fbm(X * .06, Y * .06, 4, sd + 5) * wear; spots = np.clip(noise(X * .3, Y * .3, sd + 7) - .4, 0, 1) * wear; b = lin(base); f = (.56 + .62 * an if b.min() > .5 else .30 + .90 * an) + .085 * g + .10 * old; c = b * np.clip(f, .05, 3)[..., None]; c = mix(c, c * np.array((.62, .50, .40), F), np.clip(.45 * spots + .18 * old, 0, .6)); hot = mix(b, np.ones(3, F), .55); c = c + hot * (gloss * .62 * np.clip(an - .45, 0, 1) ** 2 * np.ones_like(X))[..., None]
        s.put(here, m, c * (1 - .62 * np.clip(-e, 0, 1) - .10 * rim)[..., None] + hot * (gloss * np.clip(e, 0, 1.2) ** 1.4)[..., None]); return s

    def solid(s, here, m, nx, ny, base, g=0., lift=1.6, gloss=1., enamel=False):
        """A body with a rounded surface; nx, ny: the way it faces."""
        q = np.clip(np.hypot(nx, ny), 1e-4, None); f = np.minimum(1, .995 / q); nx, ny = nx * f, ny * f; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); L = -(nx * .50 + ny * .62) * -1; L = nx * -.46 + ny * -.62 + nz * .63; s.shade(here, m, lift); b = lin(base); hot = mix(b, np.ones(3, F), .9 if enamel else .62); lo = nx * .5 + ny * .7
        if enamel: c = b * (.20 + .95 * np.clip(L, 0, 1) + .12 * np.clip(lo, 0, 1) ** 3)[..., None] + (.85 * gloss * np.clip((L - .955) / .035, 0, 1) + .10 * np.clip(L, 0, 1) ** 8)[..., None]
        else: c = b * ((.10 + 1.05 * np.clip(L, 0, 1) ** 1.5 if b.min() < .5 else .05 + .72 * step(.40, .62, L) + .40 * np.clip(L, 0, 1) ** 3 - .30 * np.exp(-((L - .83) / .035) ** 2) + .42 * np.exp(-((lo - .74) / .10) ** 2)) + .30 * np.exp(-((lo - .80) / .13) ** 2) - (.16 if b.min() < .5 else .02) * np.exp(-((L - .42) / .12) ** 2) + .07 * g)[..., None] + hot * (gloss * (.75 * np.clip(L, 0, 1) ** 14))[..., None]
        s.put(here, m, np.clip(c, 0, 1.2)); return s

    def lathe(s, x0, y0, x1, y1, prof, base=BRASS, lift=1.6, gloss=1., enamel=False, knurl=0, fine=1.):
        """A turned part along the line: prof = (place in units, radius), ...; the same place twice makes a step. knurl: number of ridges around it."""
        long = math.dist((x0, y0), (x1, y1)); dx, dy = (x1 - x0) / long, (y1 - y0) / long; big = max(r for _, r in prof); here = s.part([(x0 + dx * p[0][0] * t + a * big, y0 + b * big) for p in (prof,) for t in (0,) for a in (-1, 1) for b in (-1, 1)] + [(x0 + dx * p + a * big, y0 + dy * p + b * big) for p, _ in prof for a in (-1, 1) for b in (-1, 1)])
        X, Y = s.x[here] - x0, s.y[here] - y0; u, v = X * dx + Y * dy, -X * dy + Y * dx; ts, rs = [], []
        for i, (t, r) in enumerate(prof): ts.append(t + i * 1e-4); rs.append(r)
        r = np.interp(u, ts, rs).astype(F); m = s.mask(here, [[(x0 + dx * t - dy * r_ * e, y0 + dy * t + dx * r_ * e) for t, r_ in q] for q, e in ()] or [[(x0 + dx * t - dy * r_, y0 + dy * t + dx * r_) for t, r_ in prof] + [(x0 + dx * t + dy * r_, y0 + dy * t - dx * r_) for t, r_ in prof[::-1]]])
        q = np.clip(v / np.maximum(r, .1), -1, 1); sl = np.interp(u, ts, np.clip(np.gradient(np.array(rs), np.array(ts)), -3, 3)).astype(F); d = .5; sl = np.clip((np.interp(u + d, ts, rs) - np.interp(u - d, ts, rs)) / (2 * d), -2.5, 2.5).astype(F); w = 1 / np.sqrt(1 + sl * sl); sd = s.next(); th = np.arcsin(q)
        if knurl: q = np.clip(q + .55 * np.cos(q) * np.sin(th * knurl / 1.0), -1, 1)
        nv, nu = q * w, -sl * w; g = noise(u * 6 * fine, u * 0 + sd, sd) * (0 if enamel else .75); return s.solid(here, m, nu * dx - nv * dy, nu * dy + nv * dx, base, g, lift, gloss, enamel)

    def rod(s, x0, y0, x1, y1, w, base=STEEL, lift=1.2, **k): long = math.dist((x0, y0), (x1, y1)); e = min(w * .18, long * .2); return s.lathe(x0, y0, x1, y1, [(0, w / 2 - e), (e, w / 2), (long - e, w / 2), (long, w / 2 - e)], base, lift, **k)

    def ball(s, x, y, r, base=BRASS, lift=1.8, gloss=1., enamel=False): here = s.part([(x - r, y - r), (x + r, y + r)]); return s.solid(here, s.mask(here, [ring(x, y, r)]), (s.x[here] - x) / r, (s.y[here] - y) / r, base, 0, lift, gloss, enamel)

    def tube(s, pts, w, base=STEEL, lift=1.5, enamel=False, taper=None):
        """A bent bar of round section."""
        q = []; [q.append(p) for p in pts if not q or math.dist(p, q[-1]) > .15]; here = s.part(q, w + 3); X, Y = s.x[here], s.y[here]; best = np.full(X.shape, 1e9, F); nx = np.zeros(X.shape, F); ny = np.zeros(X.shape, F); n = len(q) - 1
        for i, ((a, b), (c, d)) in enumerate(zip(q, q[1:])):
            e, f = c - a, d - b; t = np.clip(((X - a) * e + (Y - b) * f) / (e * e + f * f), 0, 1); h = w / 2 * (1 if not taper else 1 + (taper - 1) * (i + t) / n); u, v = (X - a - e * t) / h, (Y - b - f * t) / h; z = np.hypot(u, v) - 1; z = z * h; o = z < best; best = np.where(o, z, best); nx = np.where(o, u, nx); ny = np.where(o, v, ny)
        return s.solid(here, np.clip(.5 - best * s.k, 0, 1), nx, ny, base, 0 if enamel else 5.5 * np.exp(-((nx * LX + ny * LY - .42) / .20) ** 2), lift, 1., enamel)

    def plate(s, pts, base=BRASS, grain=("line", 38), cut=(), lift=2., bevel=1.7, soft=.9, gloss=1.): here = s.part(pts); return s.lay(here, s.mask(here, [pts], cut, soft=soft), base, grain, lift, bevel, gloss)

    def bar(s, pts, w, base=STEEL, lift=1.6, bevel=1.4, grain=("line", 90)): here = s.part(pts, w + 3); return s.lay(here, s.mask(here, lines=[(pts, w)]), base, grain, lift, bevel)

    def disc(s, x, y, r, base=BRASS, hole=0., lift=1.6, bevel=1.4, gloss=1.): here = s.part([(x - r, y - r), (x + r, y + r)]); return s.lay(here, s.mask(here, [ring(x, y, r)], [ring(x, y, hole)] if hole else ()), base, ("ring", x, y), lift, bevel, gloss)

    def dish(s, x, y, r, base=BRASS, lift=2.):
        """A bell seen from above: a flat rim, a high dome."""
        here = s.part([(x - r, y - r), (x + r, y + r)]); X, Y = (s.x[here] - x) / r, (s.y[here] - y) / r; q = np.hypot(X, Y); f = np.interp(q, [0, .20, .42, .62, .80, .87, .90, 1], [0, .10, .34, .62, .88, .30, .10, .45]).astype(F) / np.maximum(q, 1e-3); return s.solid(here, s.mask(here, [ring(x, y, r)]), X * f, Y * f, base, noise(q * r * 5, q * 0, s.next()) * .9, lift)

    def grave(s, *lines, wide=.9, deep=.80, ink=None):
        """Lines cut into the metal: dark, with a lit lower edge."""
        here = s.part([p for l in lines for p in l], 3); m = s.mask(here, lines=[(l, wide) for l in lines]) * (s.m[here] > .5); d = max(1, round(.28 * s.k)); e = np.clip(np.roll(m, (d, d), (0, 1)) - m, 0, 1) * (s.m[here] > .5); s.a[here] = s.a[here] * (1 - deep * m)[..., None] + (lin(ink) * m[..., None] if ink else 0); s.a[here] *= (1 + .55 * e)[..., None]; return s

    def digit(s, c, x, y, w, h, wide=1.6, deep=.85, ink=None): return s.grave(*[[(x + (u - .5) * w, y + (v - .5) * h) for u, v in l] for l in DIGITS[c]], wide=wide, deep=deep, ink=ink)

    def dark(s, pts, deep=.8, soft=1.):
        """An opening that goes down into the dark."""
        here = s.part(pts); m = s.mask(here, [pts]); s.a[here] *= (1 - deep * m)[..., None]; return s

    def wheel(s, w, base=BRASS, arms=5, hub=.22, rim=.76, wide=.10, lift=2.):
        x, y, n, z, t = w; R = n * z / 2; o = teeth(*w); here = s.part(o); m = s.mask(here, [o]); s.log.append(w)
        if arms: m = s.spokes(here, m, x, y, R, arms, hub, rim, wide, t)
        s.lay(here, m, base, ("ring", x, y), lift, min(1.6, .55 * z)); q = [ring(x, y, R - 2.4 * z) + ring(x, y, R - 2.4 * z)[:2]]; return s.grave(*q, wide=.5, deep=.5) if R * (1 - rim) > 2.6 * z or not arms and R > 4 * z else s

    def spokes(s, here, m, x, y, R, arms, hub, rim, wide, t):
        hole = s.mask(here, [ring(x, y, R * rim)], [ring(x, y, R * hub)]); X, Y = s.x[here] - x, s.y[here] - y; bars = np.zeros(m.shape, F)
        for i in range(arms): q = ANG(t + 360 / arms * i); u, v = X * math.sin(q) - Y * math.cos(q), np.abs(X * math.cos(q) + Y * math.sin(q)); half = R * wide * (1.25 - .55 * np.clip(u / R / rim, 0, 1)); bars = np.maximum(bars, np.clip(.5 - np.maximum(v - half, -u) * s.k, 0, 1))
        return m * (1 - s.round(hole * (1 - bars), max(.5, R * .022)))

    def reel(s, x, y, r, base=BRASS, arms=6, hub=.24, rim=.80, wide=.10, t=0., lift=2., bevel=1.6): here = s.part([(x - r, y - r), (x + r, y + r)]); return s.lay(here, s.spokes(here, s.mask(here, [ring(x, y, r)]), x, y, r, arms, hub, rim, wide, t), base, ("ring", x, y), lift, bevel)

    def edge_on(s, x, y, r, h, n, base=BRASS, lift=1.6):
        """A toothed wheel seen from the side: the teeth crowd toward the ends."""
        s.lathe(x, y - h / 2, x, y + h / 2, [(0, r - .8), (.8, r), (h - .8, r), (h, r - .8)], base, lift)
        for i in range(n):
            a = -90 + 180 * (i + .5) / n; u = x + r * math.sin(ANG(a)); wide = max(.35, r * math.cos(ANG(a)) * math.pi / n * .52); s.grave([(u, y - h / 2 + .9), (u, y + h / 2 - .9)], wide=wide, deep=.72)
        return s

    def screw(s, x, y, r=3., a=35., base=BLUE):
        s.disc(x, y, r * 1.25, "#3A2A18", 0, .3, .5, .3); s.disc(x, y, r, base, 0, .6, r * .38, 1.2); here = s.part(ring(x, y, r)); m = s.mask(here, lines=[((at(x, y, r * .95, a), at(x, y, r * .95, a + 180)), r * .30)], ends=False); s.a[here] *= (1 - .86 * m)[..., None]; e = np.roll(m, (max(1, round(.09 * r * s.k)),) * 2, (0, 1)) * (1 - m); s.a[here] += (e * .25)[..., None] * lin(base); return s

    def rivets(s, pts, r=1.3, base=GOLD): [s.ball(x, y, r, base, .8) for x, y in pts]; return s

    def ruby(s, x, y, r=2.6):
        """A red stone that carries an axle, set in gold."""
        s.disc(x, y, r * 1.6, GOLD, 0, 1., .9); here = s.part(ring(x, y, r)); X, Y = (s.x[here] - x) / r, (s.y[here] - y) / r; q = np.hypot(X, Y); d = X * -LX + Y * -LY; c = lin(RUBY) * (.45 + 1.2 * np.clip(d * .8 + .1, 0, 1) ** 1.5)[..., None] + np.array((1., .55, .5), F) * (.9 * np.exp(-((X + .4) ** 2 + (Y + .5) ** 2) / .06))[..., None]; s.put(here, s.mask(here, [ring(x, y, r)]), c); return s.disc(x, y, r * .34, STEEL, 0, .3, .5)

    def helix(s, x0, y0, x1, y1, r, turns, w=2., base="#8FA3C4"):
        """A spring of round wire: the back of each turn first, then the front."""
        long = math.dist((x0, y0), (x1, y1)); dx, dy = (x1 - x0) / long, (y1 - y0) / long; p = long / turns
        for back in (1, 0):
            for i in range(turns): f = i * p + (p * .5 if back else 0); q = [(x0 + dx * (f + p * .5 * t) - dy * r * c, y0 + dy * (f + p * .5 * t) + dx * r * c) for t in np.linspace(0, 1, 9) for c in (math.cos(math.pi * t) * (-1 if back else 1),)]; s.tube(q, w * (.8 if back else 1), IRON if back else base, .8)
        return s

    def spiral(s, x, y, r0, r1, turns, wide=1.2, base=BLUE): return s.bar([at(x, y, r0 + (r1 - r0) * t, 360 * turns * t) for t in np.linspace(0, 1, int(turns * 50))], wide, base, 1., .9, ("ring", x, y))

    def coil(s, x0, y0, x1, y1, r, n=12):
        """Copper wire wound between two flanges."""
        long = math.dist((x0, y0), (x1, y1)); f = 2.2; p = (long - 2 * f) / n; s.lathe(x0, y0, x1, y1, [(0, r + 2.5), (f, r + 2.5), (f, r)] + [(f + p * (i + t), r - e) for i in range(n) for t, e in ((0, .8), (.25, .15), (.5, 0), (.75, .15), (1, .8))] + [(long - f, r), (long - f, r + 2.5), (long, r + 2.5)], COPPER); dx, dy = (x1 - x0) / long, (y1 - y0) / long; [s.lathe(x0 + dx * q, y0 + dy * q, x0 + dx * (q + f), y0 + dy * (q + f), [(0, r + 2), (.4, r + 2.5), (f - .4, r + 2.5), (f, r + 2)], IRON) for q in (0, long - f)]; return s

    def key(s, x, y, size=1., a=0., base=BRASS):
        """The key that winds it: a stem and two wings with holes. It points in the direction a."""
        q = lambda r, d: at(x, y, r * size, a + d); s.rod(*q(0, 0), *q(13, 0), 4.6 * size, STEEL); c = q(18, 0); w = [at(*c, 10.5 * size, a + 90 * m) for m in (-1, 1)]; o = [p for m in (-1, 1) for p in ()]; here = s.part(ring(*c, 21 * size)); X, Y = s.x[here], s.y[here]; m = np.zeros(X.shape, F)
        m = s.mask(here, [ring(*e, 8.4 * size) for e in w] + [ring(*c, 5.2 * size)]); m = s.round(m, 1.2 * size); m = m * (1 - s.mask(here, [ring(*e, 3.5 * size) for e in w])); return s.lay(here, m, base, ("line", a), 1.8, 1.8)

    def picture(s, px, fill=.945):
        A = np.maximum(s.m, 1e-4)[..., None]; c = np.clip(s.a / A, 0, 1) ** (1 / 2.2); im = Image.fromarray((np.dstack([c, s.m]) * 255 + .5).astype(np.uint8), "RGBA").convert("RGBa"); l, t, r, b = Image.fromarray((s.m > .3).astype(np.uint8) * 255).getbbox(); side = max(max(r - l, b - t) / fill, 100 * s.k); x, y = (l + r) / 2, (t + b) / 2; f = 2 if px > 200 else 4
        return im.transform((px * f, px * f), Image.AFFINE, (side / px / f, 0, x - side / 2, 0, side / px / f, y - side / 2), Image.BICUBIC).resize((px, px), Image.BOX if f == 2 else Image.LANCZOS).convert("RGBA")
