"""Folded Paper: each thing folded from one or a few sheets of strong paper. There are only straight creases and flat planes. A plane is told which way it looks and how steeply, and the light does the rest:
planes that look up to the left are bright, those that look away are deep. Sheets lie on each other with a small gap, so each throws a soft shadow. Where a corner is turned, the pale back shows."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw

RED, CORAL, ORANGE, YELLOW, LIME, GREEN, TEAL, SKY, BLUE, NAVY, PURPLE, PINK, WHITE, KRAFT, BROWN = "#E4353B", "#FF7B5E", "#F8921E", "#FFC925", "#A3CE3A", "#2BA562", "#0E9F9B", "#62BDF2", "#2366D4", "#24376F", "#7C4AC6", "#F4699D", "#FCF7EB", "#DBA25F", "#8C5433"
LAMP = np.array([-.52, -.62, .74]); LAMP = LAMP / np.linalg.norm(LAMP)
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
lin = lambda c: rgb(c) ** 2.2
P = lambda s: s if not isinstance(s, str) else [tuple(float(v) for v in q.split(",")) for q in s.split()]
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
at = lambda x, y, r, a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
pale = lambda c, k=.68: "#%02X%02X%02X" % tuple(int(round(255 * v)) for v in rgb(c) * (1 - k) + rgb(WHITE) * k)
mid = lambda a, b, t=.5: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def turned(s, deg, x=54, y=54, k=1, X=0, Y=0):
    c, n = math.cos(math.radians(deg)) * k, math.sin(math.radians(deg)) * k; return [(x + (a - x) * c - (b - y) * n + X, y + (a - x) * n + (b - y) * c + Y) for a, b in P(s)]


def ngon(x, y, r, n, a=0, ry=None):
    return [(x + r * math.cos(math.radians(a + 360 * i / n)), y + (ry or r) * math.sin(math.radians(a + 360 * i / n))) for i in range(n)]


def cut(q, a, b):
    """The part of a sheet on the left of the line from a to b."""
    s = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); out = []
    for i, p in enumerate(q):
        o = q[i - 1]; u, v = s(o), s(p)
        if u * v < 0: t = u / (u - v); out.append((o[0] + (p[0] - o[0]) * t, o[1] + (p[1] - o[1]) * t))
        if v >= 0: out.append(p)
    return out


# ---- a sheet is dict(color, faces=[(points, looks to, how steep, color or None)], lift, print)
def sheet(c, faces, lift=2., **k):
    return dict(color=c, faces=[(P(f[0]), *(tuple(f[1:]) + (0, 0, None)[len(f) - 1:])) for f in faces], lift=lift, **k)


def flat(c, q, to=0, steep=0, **k):
    return sheet(c, [(q, to, steep)], **k)


def creased(c, q, *lines, steep=.42, valley=False, **k):
    """Folded along lines, one after the other. Each plane leans away from its crease, or toward it in a valley."""
    parts = [(P(q), 0, 0)]
    for l in lines:
        a, b = P(l) if isinstance(l, str) else l; n = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); new = []
        for f, *_ in parts:
            for u, v, w in ((a, b, n + 90), (b, a, n - 90)):
                h = cut(f, u, v)
                if len(h) > 2: new.append((h, w + (180 if valley else 0), steep))
        parts = new
    return sheet(c, parts, **k)


def pleats(c, q, lines, steep=.5, start=0, colors=None, **k):
    """Back and forth: between neighboring lines the planes look one way, then the other."""
    q = P(q); L = [P(l) if isinstance(l, str) else l for l in lines]; F = []
    for i in range(len(L) + 1):
        h = q
        if i: h = cut(h, *L[i - 1][::-1])
        if i < len(L): h = cut(h, *L[i])
        a, b = L[min(i, len(L) - 1)]; n = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if len(h) > 2: F.append((h, n + (90 if (i + start) % 2 else -90), steep, colors[i % len(colors)] if colors else None))
    return sheet(c, F, **k)


def fan(c, ring, top, steep=.45, hollow=False, colors=None, **k):
    """All planes meet in one point, that stands up, or lies deep."""
    r = P(ring); F = []
    for i in range(len(r)): a, b = r[i], r[(i + 1) % len(r)]; m = mid(a, b); F.append(([a, b, top], math.degrees(math.atan2(m[1] - top[1], m[0] - top[0])) + (180 if hollow else 0), steep, colors[i % len(colors)] if colors else None))
    return sheet(c, F, **k)


def band(c, outer, inner, steep=.5, hollow=False, colors=None, **k):
    """A frame of planes between two rings."""
    a, b = P(outer), P(inner); F = []; n = len(a)
    for i in range(n):
        q = [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]; m, w = mid(q[0], q[1]), mid(q[2], q[3]); F.append((q, math.degrees(math.atan2(m[1] - w[1], m[0] - w[0])) + (180 if hollow else 0), steep, colors[i % len(colors)] if colors else None))
    return sheet(c, F, **k)


def strip(c, points, w, steep=.26, back=False, **k):
    """A strip that is folded over at every corner."""
    p = [np.array(v, float) for v in P(points)]; F = []; n = [np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)) for a, b in zip(p, p[1:])]; e = []
    for i in range(len(p)):
        if i in (0, len(p) - 1): m = n[0 if i == 0 else -1]; e.append(m * w / 2)
        else: m = n[i - 1] + n[i]; m = m / np.hypot(*m); e.append(m * w / 2 / max(.35, float(m @ n[i])))
    for i in range(len(p) - 1): F.append(([tuple(p[i] + e[i]), tuple(p[i + 1] + e[i + 1]), tuple(p[i + 1] - e[i + 1]), tuple(p[i] - e[i])], -90 if i % 2 == 0 else 60, steep * (1 if i % 2 else .6), pale(c) if back and i % 2 else None))
    return sheet(c, F, **k)


def concertina(c, points, w, steep=.6, **k):
    """A strip pleated all the way: its line goes through the points, every plane looks the other way."""
    p = P(points); return sheet(c, [([p[i], p[i + 1], (p[i + 1][0], p[i + 1][1] + w), (p[i][0], p[i][1] + w)], 200 if i % 2 else 340, steep) for i in range(len(p) - 1)], **k)


def blur(a, r):
    r = max(1, int(round(r)))
    for _ in range(3):
        for x in (0, 1):
            q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); n = 2 * r + 1; a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])) / n
    return a.astype(np.float32)


def noise(g, H, W, r):
    a = g.normal(0, 1, (H, W)).astype(np.float32); f = np.fft.rfftfreq(W)[None] ** 2 + np.fft.fftfreq(H)[:, None] ** 2; a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r) ** 2 * f), (H, W)).astype(np.float32); return a / a.std()


class Table:
    """What the sheets are laid on: picture, what is covered, and shadow. K pixels to a unit."""
    def __init__(self, W, H, K, seed, ground=None):
        self.W, self.H, self.K = W, H, K; g = np.random.default_rng(seed); self.g = g; self.pic = ground if ground is not None else np.full((H, W, 3), .5, np.float32); self.whole = np.zeros((H, W), np.float32); self.shade = np.zeros((H, W), np.float32); self.lamp = np.zeros((H, W), np.float32)
        a, b = noise(g, H, W, .55), noise(g, H, W, 1.6); self.grain = .55 * a + .45 * b; s = noise(g, H, W, 2.2); self.tooth = (np.roll(s, 1, 0) - s) * 1.0 + (np.roll(s, 1, 1) - s) * .8; self.wave = noise(g, H, W, 9 * K)
        t = g.normal(0, 1, (H, W)).astype(np.float32); self.fiber = np.clip(blur(t, 1) * 3 - 2.9, 0, 1)

    def mask(self, q, A, grow=0.):
        """A polygon with clean edges, in its own small window."""
        p = np.array([(A[0] * x + A[1], A[0] * y + A[2]) for x, y in q]) * self.K; x0, y0 = np.floor(p.min(0) - 4).astype(int); x1, y1 = np.ceil(p.max(0) + 4).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.W), min(y1, self.H)
        if x1 <= x0 or y1 <= y0: return None
        s = 4; im = Image.new("L", ((x1 - x0) * s, (y1 - y0) * s)); d = ImageDraw.Draw(im); v = [((x - x0) * s, (y - y0) * s) for x, y in p]; d.polygon(v, 255)
        if grow: d.line(v + v[:2], 255, int(grow * s * 2))
        return (slice(y0, y1), slice(x0, x1)), np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255

    def lay(self, s, A):
        K = self.K * A[0]; H, W = self.H, self.W; m = np.zeros((H, W), np.float32); X = Y = None
        for q, *_ in s["faces"]:
            r = self.mask(q, A, .6)
            if r: m[r[0]] = np.maximum(m[r[0]], r[1])
        ys, xs = np.nonzero(m > 0)
        if not len(ys): return
        pad = int(9 * K + 3 * s["lift"] * K); w = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad)), slice(max(0, xs.min() - pad), min(W, xs.max() + pad))); mm = m[w]
        def moved(dx, dy): dx, dy = int(round(dx * K)), int(round(dy * K)); q = np.zeros_like(mm); q[max(0, dy):, max(0, dx):] = mm[:mm.shape[0] - max(0, dy), :mm.shape[1] - max(0, dx)]; return q
        u = s["lift"]; soft = np.maximum(blur(moved(u * .55, u * .72), .34 * u * K) * .50, blur(moved(.35, .5), .5 * K) * .42) * s.get("shadow", 1); self.pic[w] *= (1 - soft * (1 - .12))[..., None]; self.lamp[w] *= 1 - soft; self.shade[w] = np.maximum(self.shade[w], soft)
        for q, to, steep, c in s["faces"]:
            r = self.mask(q, A, .75)
            if not r: continue
            z, a = r; t = math.radians(to); n = np.array([steep * math.cos(t), steep * math.sin(t), 1.]); n = n / np.linalg.norm(n); e = max(0., float(n @ LAMP)); col = np.broadcast_to(lin(c or s["color"]), a.shape + (3,)).copy(); yy, xx = np.mgrid[z[0].start:z[0].stop, z[1].start:z[1].stop].astype(np.float32); xx, yy = (xx / self.K - A[1]) / A[0], (yy / self.K - A[2]) / A[0]
            if s.get("print") and not c: col = self.printed(s["print"], col, xx, yy, to, steep, K)
            mx, my = np.mean([v[0] for v in q]), np.mean([v[1] for v in q]); R = max(6., max(math.dist(v, (mx, my)) for v in q)); along = ((xx - mx) * math.cos(t) + (yy - my) * math.sin(t)) / R; bend = -.055 * along * (1 if steep else 0) - .03 * ((xx - mx) * .5 + (yy - my) * .7) / R
            light = .20 + 1.12 * e + bend + .010 * self.wave[z]; white = float(lin(c or s["color"]).min()) ** .8; light = light + white * .45 * (1 - min(light.mean(), 1)); light = light * (1 + .016 * self.grain[z] + .032 * self.tooth[z]); v = col * light[..., None]; v = v * (1 - white * np.clip(1 - light, 0, 1)[..., None] * np.array([-.02, .10, .22])); over = np.clip(light - 1.07, 0, 1)[..., None]; v = v + (1 - col) * over * .42; v = v + (self.fiber[z] * .05)[..., None] * (1 - v)
            # the worn line of a crease: light on the side of the lamp, deep on the other
            p = np.array(q); area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
            for i in range(len(p)):
                a_, b_ = p[i - 1], p[i]; l = math.hypot(*(b_ - a_))
                if l < 1: continue
                nx, ny = (b_[1] - a_[1]) / l, -(b_[0] - a_[0]) / l; nx, ny = (nx, ny) if area > 0 else (-nx, -ny); d = -((xx - a_[0]) * nx + (yy - a_[1]) * ny); side = -(nx * .62 + ny * .78); go = ((xx - a_[0]) * (b_[0] - a_[0]) + (yy - a_[1]) * (b_[1] - a_[1])) / l; near = (np.maximum(d, 0) + np.maximum(-d - .8, 0) * 9 + np.maximum(np.maximum(-go, go - l) - .3, 0) * 5) * s.get('fine', 1); f = np.exp(-near / .30) * .30 * side * s.get('crease', 1); v = v + np.maximum(f, 0)[..., None] * (1.05 - v) * .9 if side > 0 else v * (1 + f * .9)[..., None]
                v = v * (1 - .10 * s.get('crease', 1) * np.exp(-near / 1.5) * (side < 0))[..., None]
            if s.get("lamp"): self.lamp[z] = self.lamp[z] * (1 - a) + a * s["lamp"]
            else: self.lamp[z] *= 1 - a
            self.pic[z] = self.pic[z] * (1 - a[..., None]) + np.clip(v, 0, 1.15) * a[..., None]; self.whole[z] = np.maximum(self.whole[z], a)

    def printed(self, p, col, x, y, to, steep, K):
        """Our own small patterns. They turn with the plane, as they do on a folded sheet."""
        kind, c, size = p; a = math.radians(round(to) * .5 if steep else 0) + .3; u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); f = 1.5 / K
        if kind == "dots": o = np.floor(v / size) % 2 * .5; q = np.hypot((u / size + o) % 1 - .5, v / size % 1 - .5) * size; m = step(size * .24 + f, size * .24 - f, q)
        elif kind == "stripes": q = np.abs(u / size % 1 - .5) * size; m = step(size * .22 + f, size * .22 - f, q)
        elif kind == "steps": q = np.abs((v + np.abs(u / size % 1 - .5) * size) / (size * .8) % 1 - .5) * size * .8; m = step(size * .16 + f, size * .16 - f, q)          # small mountains, row on row
        else: q = np.minimum(np.maximum(np.abs(u / size % 1 - .5) * 3.2, np.abs(v / size % 1 - .5)), np.maximum(np.abs(v / size % 1 - .5) * 3.2, np.abs(u / size % 1 - .5))) * size; m = step(size * .30 + f, size * .30 - f, q)       # small crosses, slanting
        return col * (1 - m[..., None]) + lin(c) * m[..., None]


M = 864


@lru_cache(4)
def made(job):
    S = THINGS[job]; p = np.array([v for s in S for f in s["faces"] for v in f[0]]); lo, hi = p.min(0), p.max(0); z = 97 / max(hi - lo); m = (lo + hi) / 2; T = Table(M, M, M / 108, sum(map(ord, job)) + 5)
    for s in S: T.lay(s, (z, 53.2 - m[0] * z, 52.8 - m[1] * z))
    a = T.whole; f = T.shade * .8; alpha = a + f * (1 - a); out = np.clip(T.pic, 0, 1) ** (1 / 2.2) * (a / np.maximum(alpha, 1e-3))[..., None]; return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    return made(job).resize((px, px), Image.LANCZOS)


_t = lambda s, d=-14: turned(s, d, 54, 40)
def _seal(c, x, y, r): return fan(c, ngon(x, y, r, 6, 15), (x, y), .4, lift=.8)
def _drop(c, x, y, k=1): return creased(c, [(x, y - 11 * k), (x + 6.5 * k, y + 3 * k), (x, y + 9 * k), (x - 6.5 * k, y + 3 * k)], [(x, y - 20), (x, y + 20)], steep=.6, lift=1.2)
def _land(c, *q): return [flat(c, v, a, s, lift=.7) for v, a, s in q]
THINGS = dict(
    phone=[concertina(YELLOW, [(-4, 70)] + [(1 + 7.4 * i, 79 + 1.9 * i + (0 if i % 2 else 7)) for i in range(15)], 12, lift=2),
           sheet(RED, [(_t("-4,34 6,14 26,18 26,38"), 205, .5), (_t("6,14 22,6 34,20 26,18"), 240, .35), (_t("22,6 86,6 74,20 34,20"), 268, .34), (_t("26,18 34,20 74,20 82,18 82,34 26,34"), 90, .22), (_t("86,6 102,14 82,18 74,20"), 300, .3), (_t("102,14 112,34 82,38 82,18"), 340, .5)], lift=3.4),
           *[sheet(RED, [(_t(q), *w) for q, w in f], lift=2.4) for f in ((("-4,34 8,30 10,54 -9,54", (190, .4)), ("8,30 24,32 28,54 10,54", (275, .12)), ("24,32 28,36 37,54 28,54", (10, .5))), (("80,36 84,32 80,54 71,54", (190, .4)), ("84,32 100,30 98,54 80,54", (275, .12)), ("100,30 112,34 117,54 98,54", (10, .5))))],
           *[creased(NAVY, _t(q), _t(l), steep=.3, lift=1.4) for q, l in (("-11,53 39,53 32,63 -4,63", "14,40 14,80"), ("69,53 119,53 112,63 76,63", "94,40 94,80"))]],
    messages=[sheet(SKY, [("54,46 72,0 86,26", 200, .35), ("54,46 86,26 82,50", 330, .3)], lift=1), sheet(BLUE, [("78,44 114,30 96,52", 280, .25), ("78,44 96,52 114,68 82,64", 60, .4)], lift=1.5), sheet(BLUE, [("16,32 36,28 82,44 58,60", 270, .3), ("16,32 58,60 44,70 24,56", 200, .22), ("58,60 82,44 90,62 44,70", 70, .5)], lift=2.5), flat(YELLOW, "8,20 6,33 -9,28", 200, .15, lift=1.4), sheet(BLUE, [("40,36 16,42 5,26 18,12", 215, .3), ("40,36 18,12 33,16", 330, .3)], lift=2), flat(WHITE, "14,20 19,18.4 21,23 16,25", lift=.2, shadow=.4), flat(NAVY, "16,20.6 18.8,19.8 19.6,22.6 16.9,23.4", lift=.1, shadow=0),
              sheet(SKY, [("40,40 34,-12 60,20", 205, .28), ("40,40 60,20 78,50", 290, .20), ("34,-12 52,-8 70,24 60,20", 300, .12, pale(SKY, .38)), ("60,20 70,24 86,48 78,50", 330, .14, pale(SKY, .38))], lift=3.2),
              sheet("#FFE39C", [(turned("-24,32 18,32 18,60 -24,60", -6, -4, 30), 0, 0)], lift=2.6), sheet("#FFE39C", [(turned("-24,32 -3,49 18,32", -6, -4, 30), 270, .28)], lift=1.0), _seal(RED, *turned([(-3, 48)], -6, -4, 30)[0], 6)],
    mail=[flat(ORANGE, "6,46 54,4 102,46", 270, .12, lift=2, print=("steps", RED, 9)), flat("#93CFF5", "17,22 91,22 91,80 17,80", 270, .05, lift=1.5), *[flat(BLUE, f"26,{y} {x},{y} {x},{y + 4.4} 26,{y + 4.4}", lift=.3, shadow=.5) for y, x in ((30, 66), (39, 80))], flat(YELLOW, "6,46 6,102 58,74", 180, .32, lift=2), flat(YELLOW, "102,46 102,102 50,74", 0, .30, lift=2), sheet(YELLOW, [("6,102 50,67 54,64.5 54,102", 262, .16), ("102,102 58,67 54,64.5 54,102", 282, .10)], lift=2.6)],
    camera=[creased(BROWN, "30,20 36,6 72,6 78,20 70,20 66,13 42,13 38,20", "54,0 54,30", steep=.3, lift=1.5), sheet(TEAL, [("4,26 14,16 94,16 104,26", 270, .5), ("4,26 104,26 104,90 4,90", 0, 0), ("4,90 104,90 94,100 14,100", 90, .55)], lift=3), flat(YELLOW, "82,30 98,30 98,42 82,42", 270, .2, lift=1), flat(CORAL, "10,30 24,30 24,38 10,38", 270, .2, lift=1),
            *[band(c, ngon(54, 60, r, 8, 22.5), ngon(54, 60, r - 5.2, 8, 22.5), .62, hollow=i % 2 == 1, lift=1.6 if i == 0 else .3, shadow=1 if i == 0 else .3) for i, (r, c) in enumerate(((35, ORANGE), (29.8, ORANGE), (24.6, YELLOW), (19.4, YELLOW)))], fan(NAVY, ngon(54, 60, 14.2, 8, 22.5), (54, 60), .4, hollow=True, lift=.4), flat(SKY, "47,53 54,50 53,58 48,60", 230, .5, lift=.2, shadow=0)],
    browser=[creased(KRAFT, "34,104 44,92 64,92 74,104", "54,80 54,110", steep=.4, lift=2), strip(KRAFT, [at(50, 48, 46, a) for a in (-62, -30, 0, 30, 60, 90, 118)], 6.5, steep=.5, lift=2), flat(BROWN, "49,86 59,86 60,94 48,94", 0, .2, lift=1),
             band(BLUE, ngon(48, 48, 41, 12, 15), ngon(48, 48, 24, 12, 15), .62, lift=3), fan(BLUE, ngon(48, 48, 24, 12, 15), (48, 48), .24, lift=0, shadow=0),
             *_land(GREEN, ("18,24 38,12 46,20 34,34", 235, .35), ("18,24 34,34 26,46 12,42", 190, .5), ("34,34 46,20 44,32", 330, .2)), *_land(LIME, ("50,40 66,30 82,40 74,54", 300, .25), ("50,40 74,54 64,74 56,62", 200, .2), ("74,54 82,40 82,56 64,74", 20, .55)), *_land(GREEN, ("22,62 36,58 42,70 30,76", 200, .35))],
    photos=[sheet(RED, [("-4,24 34,14 34,84 -4,94", 200, .30)], lift=2.5), sheet(RED, [("34,14 72,24 72,94 34,84", 340, .42)], lift=2.5), sheet(RED, [("72,24 110,14 110,84 72,94", 200, .30)], lift=2.5), flat(SKY, "2,31 28,24 28,77 2,84", 200, .25, lift=.4), flat(YELLOW, "40,24 66,31 66,84 40,77", 340, .3, lift=.4), flat(PINK, "78,31 104,24 104,77 78,84", 200, .25, lift=.4),
            sheet(GREEN, [("2,84 2,68 15,42 17,80", 200, .4), ("17,80 15,42 28,62 28,77", 20, .45)], lift=.8), sheet(WHITE, [("15,42 10,52 14,55 15.6,53", 200, .3), ("15,42 21,52 18,56 15.6,53", 10, .3)], lift=.2, shadow=.4), creased(GREEN, "51.5,56 54.5,57 54.5,80 51.5,79", "53,40 53,90", lift=.4), *[flat(c, turned("0,0 7,-5 14,0 7,5", a, 0, 0, 1, 53, 50), a, .45, lift=.4) for a, c in ((-90, RED), (-18, RED), (54, RED), (126, RED), (198, RED))], fan(WHITE, ngon(53, 50, 4, 6), (53, 50), .4, lift=.5),
            sheet(BLUE, [("81,66 101,61 97,71 86,74", 90, .3)], lift=.6), sheet(WHITE, [("90,62 90,34 81,62", 200, .3), ("91.5,61.5 91.5,38 100,58", 20, .3)], lift=.6)],
    calendar=[sheet(PURPLE, [("80,14 104,96 92,100 72,20", 10, .65)], lift=2), sheet("#FFE8B4", [("16,14 80,14 92,100 4,100", 265, .06)], lift=3), sheet(PURPLE, [("16,14 80,14 83,36 13,36", 270, .26)], lift=1.2), sheet(pale(PURPLE), [("92,100 73,100 89.4,82", 320, .35)], lift=1.4), *[strip(YELLOW, [(x, 24), (x - 1, 6), (x + 6, 6), (x + 6, 22)], 4, lift=1) for x in (30, 60)], strip(RED, "27,52 68,52 44,91", 12.5, steep=.32, lift=1.6)],
    music=[sheet(BROWN, [("49,56 46,4 54,4 54,56", 185, .4), ("54,56 54,4 62,4 59,56", 0, .4)], lift=2), sheet(KRAFT, [("42,-13 54,-18 54,6 45,6", 200, .35), ("54,-18 66,-13 63,6 54,6", 330, .3)], lift=2), *[flat(YELLOW, f"{a},{y} {b},{y - 3} {b},{y + 5} {a},{y + 5}", 270, .2, lift=1) for a, b, y in ((31, 44, -11), (31, 45, -1), (64, 77, -11), (63, 77, -1))],
           sheet(ORANGE, [("54,34 2,98 54,86", 195, .26), ("54,34 106,98 54,86", 345, .30), ("2,98 106,98 54,86", 90, .42)], lift=3.4), fan(NAVY, ngon(54, 67, 9, 6), (54, 67), .5, hollow=True, lift=.4), creased(RED, "38,83 70,83 67,89 41,89", "30,86 80,86", lift=1), *[flat(WHITE, f"{x},3 {x + 1.2},3 {x + 1.4 + (x - 53) * .7},85 {x + (x - 53) * .7},85", lift=.5, shadow=.6) for x in (49.8, 53.3, 56.8)]],
    weather=[sheet(BROWN, [("51.6,20 54,20 54,92 51.6,92", 180, .5), ("54,20 56.4,20 56.4,92 54,92", 0, .4)], lift=1.5), strip(BROWN, "54,90 54,100 62,106 72,100 72,92", 5, steep=.5, lift=1.5), flat(BROWN, "52.6,-4 55.4,-4 56,8 52,8", lift=1),
             sheet(RED, [("54,4 24,16 2,52 20,46", 215, .55, RED), ("54,4 20,46 38,54", 230, .32, WHITE), ("54,4 38,54 54,48 70,54", 265, .20, RED), ("54,4 70,54 88,46", 330, .30, WHITE), ("54,4 88,46 106,52 84,16", 350, .55, RED)], lift=4), _drop(SKY, 20, 72), _drop(SKY, 88, 70), _drop(BLUE, 33, 92, .9), _drop(BLUE, 90, 98, .8)],
    settings=[*[sheet(c, [(turned(q, 45), a + 45, s) for q, a, s in f], lift=3) for c, f in ((YELLOW, (("44,-4 54,-6 54,40 42,36", 180, .45), ("54,-6 64,-4 66,36 54,40", 0, .45))),)], sheet(TEAL, [(turned("51,38 54,38 54,96 51,96", 45), 225, .5), (turned("54,38 57,38 57,96 54,96", 45), 45, .5), (turned("50,96 58,96 60,110 54,114 48,110", 45), 200, .2)], lift=2),
              sheet(CORAL, [(turned(q, -45), a - 45, s) for q, a, s in (("46,30 54,34 54,80 46,84", 180, .45), ("54,34 62,30 62,80 54,84", 0, .45), ("46,30 32,18 34,-2 44,-10 44,10 54,18 54,34", 180, .36), ("62,30 76,18 74,-2 64,-10 64,10 54,18 54,34", 0, .4))], lift=3.4), band(CORAL, turned(ngon(54, 98, 20, 8, 22.5), -45), turned(ngon(54, 98, 9.5, 8, 22.5), -45), .5, lift=2.2)],
    pets=[sheet(BROWN, [("84,96 98,70 108,62 100,96", 330, .4)], lift=1.5), sheet(ORANGE, [("38,50 62,40 74,66 50,104 34,104", 200, .28), ("62,40 92,72 98,104 74,66", 320, .3), ("74,66 98,104 50,104", 80, .45)], lift=2.6), sheet(WHITE, [("38,50 54,54 46,92 36,76", 195, .25), ("54,54 60,66 46,92", 20, .3)], lift=1), sheet(ORANGE, [("32,84 44,82 44,104 24,104", 195, .4), ("44,82 50,84 50,104 44,104", 10, .4)], lift=1.6),
          sheet(ORANGE, [("28,8 58,4 50,30", 270, .35), ("28,8 50,30 30,36 6,32 10,24", 215, .3), ("58,4 72,24 62,46 50,30", 330, .3), ("50,30 62,46 40,54 30,36", 80, .35)], lift=3), sheet(WHITE, [("6,32 30,36 40,54 14,48", 110, .22)], lift=.8), fan(NAVY, "2,24 12,23 14,31 6,34", (8, 28), .5, lift=.8), flat(NAVY, "32,20 38,18 39,24 34,26", lift=.3), sheet(BROWN, [("50,4 74,8 84,40 66,28", 320, .3), ("50,4 66,28 60,34", 190, .3), ("84,40 66,28 68,44", 90, .3, pale(BROWN))], lift=2.6)],
    wallet=[flat(GREEN, "14,8 90,2 94,50 16,54", 270, .15, lift=2, print=("crosses", LIME, 9)), flat(LIME, "20,20 98,16 98,60 20,60", 270, .1, lift=1.6), fan(GREEN, ngon(58, 28, 9, 6), (58, 28), .4, lift=.4), sheet(BLUE, [("0,32 54,40 54,104 0,94", 190, .34), ("54,40 108,32 108,94 54,104", 350, .40)], lift=3), sheet(PINK, [("0,32 54,40 54,50 0,42", 200, .3), ("54,40 108,32 108,42 54,50", 340, .3)], lift=.8), sheet(YELLOW, [("108,54 82,58 76,66 82,75 108,72", 340, .22)], lift=1.8), fan(RED, ngon(86, 66, 4.6, 6), (86, 66), .5, lift=.6)])
STYLE = dict(name="Folded Paper", has=tuple(THINGS), draw=draw, halo=.95)
