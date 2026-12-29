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
    phone=[concertina(YELLOW, [(12 + 7.6 * i, 63 + 3.6 * i + (0 if i % 2 else 7)) for i in range(10)], 13, lift=2),
           sheet(RED, [(_t("-4,34 6,14 26,18 26,38"), 205, .5), (_t("6,14 22,6 34,20 26,18"), 240, .35), (_t("22,6 86,6 74,20 34,20"), 268, .34), (_t("26,18 34,20 74,20 82,18 82,34 26,34"), 90, .22), (_t("86,6 102,14 82,18 74,20"), 300, .3), (_t("102,14 112,34 82,38 82,18"), 340, .5)], lift=3.4),
           *[sheet(RED, [(_t(q), *w) for q, w in f], lift=2.4) for f in ((("-4,34 8,30 10,54 -9,54", (190, .4)), ("8,30 24,32 28,54 10,54", (275, .12)), ("24,32 28,36 37,54 28,54", (10, .5))), (("80,36 84,32 80,54 71,54", (190, .4)), ("84,32 100,30 98,54 80,54", (275, .12)), ("100,30 112,34 117,54 98,54", (10, .5))))],
           *[creased(NAVY, _t(q), _t(l), steep=.3, lift=1.4) for q, l in (("-11,53 39,53 32,63 -4,63", "14,40 14,80"), ("69,53 119,53 112,63 76,63", "94,40 94,80"))]],
    messages=[sheet(SKY, [("54,46 72,0 86,26", 200, .35), ("54,46 86,26 82,50", 330, .3)], lift=1), sheet(BLUE, [("78,44 107,29 93,51", 280, .25), ("78,44 93,51 107,68 82,64", 60, .4)], lift=1.5), sheet(BLUE, [("16,32 36,28 82,44 58,60", 270, .3), ("16,32 58,60 44,70 24,56", 200, .22), ("58,60 82,44 90,62 44,70", 70, .5)], lift=2.5), flat(YELLOW, "8,20 6,33 -9,28", 200, .15, lift=1.4), sheet(BLUE, [("40,36 16,42 5,26 18,12", 215, .3), ("40,36 18,12 33,16", 330, .3)], lift=2), flat(WHITE, "14,20 19,18.4 21,23 16,25", lift=.2, shadow=.4), flat(NAVY, "16,20.6 18.8,19.8 19.6,22.6 16.9,23.4", lift=.1, shadow=0),
              sheet(SKY, [("40,40 34,-12 60,20", 205, .28), ("40,40 60,20 78,50", 290, .20), ("34,-12 52,-8 70,24 60,20", 300, .12, pale(SKY, .38)), ("60,20 70,24 86,48 78,50", 330, .14, pale(SKY, .38))], lift=3.2),
              sheet("#FFE39C", [(turned("-24,32 18,32 18,60 -24,60", -6, 4, 32, 1, 15, 2), 0, 0)], lift=2.6), sheet("#FFE39C", [(turned("-24,32 -3,49 18,32", -6, 4, 32, 1, 15, 2), 270, .28)], lift=1.0), _seal(RED, *turned([(-3, 48)], -6, 4, 32, 1, 15, 2)[0], 6)],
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


# ---- the other 49
CREAM, PAPER, ICE = "#FFE8B4", "#FFE39C", "#BFE0F7"
def _round(S, deg, x=54, y=54, k=1, X=0, Y=0):
    """Whole sheets turned round a point, made smaller and moved."""
    return [dict(s, faces=[(turned(q, deg, x, y, k, X, Y), t + deg, *r) for q, t, *r in s["faces"]], lift=s["lift"] * k) for s in S]


def _block(c, x, y, w, h, dx=10, dy=8, side=None, top=None, **k):
    """A box: its front, its top and its right side."""
    return sheet(c, [([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 200, .08), ([(x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y)], 265, .42, top), ([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)], 10, .62, side)], **k)


def _prism(c, x, y, w, h, n=3, steep=.5, **k):
    """A many-sided rod, standing: n planes side by side."""
    v = [x + w * (1 - math.cos(math.pi * (i + .0) / n)) / 2 for i in range(n + 1)]; return sheet(c, [([(a, y), (b, y), (b, y + h), (a, y + h)], 180 if i < n / 2 - .5 else 0, steep * abs(i - (n - 1) / 2) / max(1, (n - 1) / 2)) for i, (a, b) in enumerate(zip(v, v[1:]))], **k)


def _gem(c, x, y, r, n, a=0, k=.5, steep=.5, **o):
    """A many-sided ball: a ring of planes round a flat middle."""
    return [band(c, ngon(x, y, r, n, a), ngon(x, y, r * k, n, a), steep, **o), fan(c, ngon(x, y, r * k, n, a), (x, y), .14, lift=0, shadow=0)]


def _cup(c, x, y, w, h, taper=.16, rim=True):
    """A paper cup from the side: four planes, and the rim turned over."""
    v = [0, .2, .5, .8, 1]; q = [([(x + w * a, y), (x + w * b, y), (x + w * (taper + b * (1 - 2 * taper)), y + h), (x + w * (taper + a * (1 - 2 * taper)), y + h)], t, s) for a, b, t, s in zip(v, v[1:], (180, 190, 350, 0), (.6, .2, .22, .6))]
    return [sheet(c, q, lift=2.6)] + ([sheet(pale(c, .5), [([(x - 2, y - 3), (x + w / 2, y - 3), (x + w / 2, y + 4), (x - 1, y + 4)], 220, .3), ([(x + w / 2, y - 3), (x + w + 2, y - 3), (x + w + 1, y + 4), (x + w / 2, y + 4)], 330, .3)], lift=.9)] if rim else [])


def _petal(c, x, y, l, w, a, **k):
    """Two planes along a crease, pointed at both ends."""
    t = lambda u, v: (x + u * math.cos(math.radians(a)) - v * math.sin(math.radians(a)), y + u * math.sin(math.radians(a)) + v * math.cos(math.radians(a))); return sheet(c, [([t(0, 0), t(l * .45, -w), t(l, 0)], a - 90, .42), ([t(0, 0), t(l, 0), t(l * .45, w)], a + 90, .42)], **k)


def _bar(x, y):
    return sheet(YELLOW, [([(x + 7, y - 9), (x + 14, y - 18), (x + 38, y - 18), (x + 31, y - 9)], 262, .30), ([(x + 7, y - 9), (x + 31, y - 9), (x + 37, y + 10), (x, y + 10)], 110, .28), ([(x + 31, y - 9), (x + 38, y - 18), (x + 44, y - 1), (x + 37, y + 10)], 10, .55, ORANGE)], lift=2)


def _doll(c, belt, x, skirt=True):
    """A paper doll. It holds hands with the next one."""
    B = [sheet(c, [([(x - 4, 20), (x, 20), (x, 32), (x - 4, 30)], 200, .3), ([(x, 20), (x + 4, 20), (x + 4, 30), (x, 32)], 340, .3)], lift=1)]
    B += [flat(c, [(x + a, 70), (x + b, 70), (x + b + e, 100), (x + a + e, 100)], t, .3, lift=1.6) for a, b, e, t in ((-9, -2, 0 if skirt else -3, 200), (2, 9, 0 if skirt else 3, 340))] + [sheet(NAVY, [([(x + a, 98), (x + b, 98), (x + b, 104), (x + a, 104)], 270, .3)], lift=1) for a, b in (((-11, -2), (2, 11)) if skirt else ((-14, -5), (5, 14)))]
    w = 17 if skirt else 10
    B += [sheet(c, [([(x, 26), (x - 18.5, 38), (x - 18.5, 48), (x - 8, 44), (x - 8, 52), (x, 52)], 200, .3), ([(x, 26), (x + 18.5, 38), (x + 18.5, 48), (x + 8, 44), (x + 8, 52), (x, 52)], 340, .34)], lift=2.4), sheet(c, [([(x - 8, 52), (x, 52), (x, 81), (x - w, 78)], 195, .42), ([(x, 52), (x + 8, 52), (x + w, 78), (x, 81)], 345, .46)], lift=.6), flat(belt, [(x - 8.4, 49), (x + 8.4, 49), (x + 9.2, 54), (x - 9.2, 54)], 270, .3, lift=.7)]
    return B + [fan(c, ngon(x, 12, 12.5, 6, 30), (x, 12), .32, lift=2.4)]


def _chair(c, a):
    """A chair from above: the seat, and its back that stands up."""
    return _round([sheet(c, [("36,-2 72,-2 69,26 39,26", 270, .10)], lift=2.4), sheet(pale(c, .35), [("30,-14 78,-14 74,-3 34,-3", 270, .5)], lift=2), sheet(c, [("34,-3 74,-3 72,1 36,1", 90, .5)], lift=.6)], a)


_X = [0, 27, 54, 81, 108]; _e = lambda i: 26 if i % 2 == 0 else 16
_on = lambda i, u, v: (27 * (i + u), _e(i) + (_e(i + 1) - _e(i)) * u + v)           # a point on panel i of the map
_road = lambda c, R, w, **k: sheet(c, [([_on(i, 0, a - w), _on(i, 1, b - w), _on(i, 1, b + w), _on(i, 0, a + w)], 200 if i % 2 == 0 else 340, .3) for i, (a, b) in enumerate(R)], lift=.3, shadow=.4, **k)
_apple = P("54,26 70,18 90,24 101,46 95,76 77,101 63,103 54,99 45,103 31,101 13,76 7,46 18,24 38,18")
THINGS.update(
    maps=[sheet(LIME, [([(_X[i], _e(i) + a), (_X[i + 1], _e(i + 1) + a), (_X[i + 1], _e(i + 1) + b), (_X[i], _e(i) + b)], (200 if i % 2 == 0 else 340) + (8 if a else -8), .34, c) for i in range(4) for a, b, c in ((0, 40, LIME), (40, 78, LIME if i else GREEN))], lift=3), _road(SKY, ((12, 22), (22, 18), (18, 34), (34, 52)), 5.5), _road(YELLOW, ((66, 60), (60, 42), (42, 50), (50, 16)), 3.4),
          sheet(GREEN, [([_on(2, .15, 72), _on(2, .5, 54), _on(2, .5, 72)], 200, .4), ([_on(2, .5, 54), _on(2, .85, 72), _on(2, .5, 72)], 340, .4)], lift=.8), flat(BROWN, "44,-12 47,-12 47,58 45.5,62 44,58", 180, .3, lift=1.6), sheet(RED, [("47,-12 80,0 47,2", 250, .3), ("47,2 80,0 47,13", 80, .35)], lift=2)],
    clock=[_prism(BROWN, 12, 10, 8, 92, 2, lift=1.6), _prism(BROWN, 88, 10, 8, 92, 2, lift=1.6), sheet(SKY, [("24,12 38,12 51,54 48,54", 180, .5), ("38,12 54,12 54,54 51,54", 190, .2), ("54,12 70,12 57,54 54,54", 350, .2), ("70,12 84,12 60,54 57,54", 0, .5)], lift=2.4), sheet(SKY, [("48,54 51,54 38,98 24,98", 180, .5), ("51,54 54,54 54,98 38,98", 190, .2), ("54,54 57,54 70,98 54,98", 350, .2), ("57,54 60,54 84,98 70,98", 0, .5)], lift=2.4),
           sheet(YELLOW, [("34,30 54,34 54,54 48,54", 200, .3), ("54,34 74,30 60,54 54,54", 340, .35)], lift=.6), flat(YELLOW, "53,54 55,54 55,80 53,80", lift=.2, shadow=.4), sheet(YELLOW, [("26,97 54,70 54,97", 210, .4), ("54,70 82,97 54,97", 330, .45)], lift=.8), *[sheet(RED, [(f"4,{y} 104,{y} 100,{y + 6} 8,{y + 6}", 270, .4), (f"8,{y + 6} 100,{y + 6} 96,{y + 12} 12,{y + 12}", 90, .45)], lift=2.6) for y in (0, 96)]],
    video=[*[_round([_prism(BROWN, 50.5, 60, 7, 52, 2, lift=1.6)], a, 54, 62)[0] for a in (32, -32)], _prism(BROWN, 50.5, 60, 7, 50, 2, lift=1.6), *[q for x, y, w in ((30, 10, 19), (68, 8, 21)) for q in (band(RED, ngon(x, y, w, 10), ngon(x, y, w * .62, 10), .5, lift=2), fan(YELLOW, ngon(x, y, w * .62, 10), (x, y), .35, hollow=True, lift=.2), fan(NAVY, ngon(x, y, 4, 6), (x, y), .4, lift=.5))],
           sheet(NAVY, [("86,38 108,28 108,46 86,46", 270, .35), ("86,46 108,46 108,64 86,54", 90, .4)], lift=2), _block(PURPLE, 14, 30, 66, 34, 9, 6, lift=3), flat(SKY, "22,38 48,38 48,54 22,54", 90, .2, lift=.5), fan(YELLOW, ngon(65, 46, 7, 6), (65, 46), .4, lift=.8)],
    files=[*[sheet(c, [([(8 + i, y), (t, y), (t + 3, y - 8), (t + 19, y - 8), (t + 22, y), (100 - i, y), (96 - i, 60), (12 + i, 60)], 265, .16)], lift=2.4) for i, (c, y, t) in enumerate(((PURPLE, 8, 14), (TEAL, 19, 35), (PINK, 30, 57), (YELLOW, 41, 75)))], *[sheet(BROWN, [([(x, 36), (x + d, 42), (x + d, 100), (x, 96)], a, .5), ([(x + d, 42), (x + 2 * d, 36), (x + 2 * d, 104), (x + d, 100)], a + 180, .5)], lift=1) for x, d, a in ((2, 5, 180), (106, -5, 0))],
           sheet(ORANGE, [("6,54 102,54 102,76 6,76", 270, .24), ("6,76 102,76 98,108 10,108", 90, .22)], lift=3), _prism(BROWN, 48, 52, 12, 34, 2, .3, lift=1.4), fan(YELLOW, ngon(54, 84, 7, 6), (54, 84), .45, lift=.8)],
    store=[*[_prism(KRAFT, x, 30, 7, 74, 2, lift=1.6) for x in (10, 91)], *[fan(c, ngon(x - 3, 61, 10, 7, 12), (x - 5, 57), .45, lift=1.6) for x, c in ((30, RED), (48, LIME), (66, ORANGE), (84, PURPLE))], sheet(BROWN, [("4,66 104,66 104,78 4,78", 270, .4, KRAFT), ("8,78 100,78 100,106 8,106", 90, .2)], lift=2.6), *[flat(KRAFT, f"{x},83 {x + 24},83 {x + 24},101 {x},101", 270, .2, lift=.6) for x in (13, 42, 71)],
           sheet(BLUE, [q for i in range(6) for c in [(BLUE, YELLOW)[i % 2]] for a, b, u, v in [(18 + 12 * i, 30 + 12 * i, -4 + 19.34 * i, 15.34 + 19.34 * i)] for q in (([(a, 2), (b, 2), (v, 36), (u, 36)], 262 + 4 * i, .28, c), ([(u, 36), (v, 36), (v, 42), ((u + v) / 2, 51), (u, 42)], 90, .30, c))], lift=4)],
    notes=[sheet(PAPER, [("4,8 78,2 86,86 84,88 66,106 12,110", 250, .08)], lift=3), sheet(pale(ORANGE, .35), [("86,86 66,106 65,89", 235, .4)], lift=1.4), *[flat(BLUE, f"{16 + i},{28 + 14 * i} {w},{24 + 14 * i} {w + .3},{28 + 14 * i} {16.3 + i},{32 + 14 * i}", lift=.3, shadow=.5) for i, w in enumerate((68, 58, 66, 50))],
           *_round([sheet(TEAL, [("46,4 51,4 51,76 46,76", 180, .55), ("51,4 57,4 57,76 51,76", 200, .08), ("57,4 62,4 62,76 57,76", 0, .6)], lift=3.4), sheet(KRAFT, [("46,76 51,76 53,92 51.5,92", 180, .5), ("51,76 57,76 55,92 53,92", 90, .1), ("57,76 62,76 56.5,92 55,92", 0, .5)], lift=2), flat(NAVY, "51.5,92 56.5,92 54,100", 0, .2, lift=1), sheet(YELLOW, [("45,-2 54,-2 54,6 45,6", 180, .3), ("54,-2 63,-2 63,6 54,6", 0, .4)], lift=1), sheet(PINK, [("46,-12 54,-12 54,-2 46,-2", 200, .35), ("54,-12 62,-12 62,-2 54,-2", 340, .35)], lift=1)], 38, 54, 54, 1.12, 14, 0)],
    calculator=[*[creased(KRAFT, f"8,{y - 1.8} 100,{y - 1.8} 100,{y + 1.8} 8,{y + 1.8}", f"0,{y} 108,{y}", lift=1) for y in (24, 45, 66, 87)], *[sheet(c, [([(x - 8, y), (x, y - 9.4), (x + 8, y)], 262, .42), ([(x - 8, y), (x + 8, y), (x, y + 9.4)], 90, .48)], lift=2) for y, row in ((24, ((22, RED), (38, RED), (70, RED), (86, RED))), (45, ((22, YELLOW), (54, YELLOW), (70, YELLOW), (86, YELLOW))), (66, ((22, TEAL), (38, TEAL), (54, TEAL), (86, TEAL))), (87, ((38, PURPLE), (54, PURPLE), (70, PURPLE), (86, PURPLE)))) for x, c in row],
                sheet(BROWN, [("0,0 108,0 98,10 10,10", 270, .45), ("108,0 108,110 98,100 98,10", 0, .5), ("108,110 0,110 10,100 98,100", 90, .5), ("0,110 0,0 10,10 10,100", 180, .4)], lift=3)],
    games=[sheet(ORANGE, [("58,-6 84,8 64,20", 300, .4), ("70,4 98,22 76,34", 320, .4), ("80,18 107,44 84,56", 340, .4), ("84,40 108,68 84,78", 0, .45)], lift=2),
           sheet(PURPLE, [("58,-6 44,14 64,20", 215, .4), ("58,-6 64,20 76,12", 340, .45), ("44,14 64,20 60,38", 290, .12), ("44,14 60,38 48,54", 230, .22), ("44,14 48,54 10,48", 225, .42), ("10,48 48,54 34,66 14,63", 100, .5), ("64,20 76,12 94,44 60,38", 330, .30), ("60,38 94,44 90,88", 0, .50), ("60,38 90,88 58,88", 60, .34), ("48,54 60,38 58,88", 190, .16), ("48,54 58,88 28,88", 215, .30)], lift=3.4), flat(WHITE, "40,29 49,26 50,33 42,36", lift=.4, shadow=.4), flat(NAVY, "43,29.6 47.6,28 48,32.4 44,33.6", lift=.1, shadow=0), flat(NAVY, "18,52 23,52.6 20,56", lift=.1, shadow=0),
           sheet(YELLOW, [("26,84 92,84 96,94 22,94", 268, .34)], lift=2.2), sheet(TEAL, [("18,94 100,94 106,102 12,102", 268, .40), ("12,102 106,102 106,112 12,112", 90, .34)], lift=2.8)],
    health=[band(RED, _apple, [(54 + (x - 54) * .52, 60 + (y - 60) * .5) for x, y in _apple], .5, lift=3.4), fan(RED, [(54 + (x - 54) * .52, 60 + (y - 60) * .5) for x, y in _apple], (50, 56), .16, lift=0, shadow=0), sheet(BROWN, [("51,30 50,6 54,4 55,30", 180, .4), ("55,30 54,4 58,3 58,30", 0, .4)], lift=1.4), _petal(LIME, 57, 16, 40, 12, -24, lift=2.4)],
    contacts=[*[sheet(c, [([(74, 10 + 18 * i), (100, 10 + 18 * i), (104, 15 + 18 * i), (104, 24 + 18 * i), (100, 28 + 18 * i), (74, 28 + 18 * i)], 350, .22)], lift=1.6) for i, c in enumerate((YELLOW, ORANGE, PINK, LIME, SKY))], sheet(CREAM, [("14,6 88,8 88,104 14,106", 340, .2)], lift=1.4), sheet(PURPLE, [("4,2 18,4 18,108 4,104", 190, .5), ("18,4 82,2 82,106 18,108", 330, .12)], lift=3), sheet(YELLOW, [("30,22 70,21 70,50 30,51", 270, .16)], lift=.8), *[flat(BLUE, f"36,{y} {x},{y} {x},{y + 4} 36,{y + 4}", lift=.2, shadow=.4) for y, x in ((30, 64), (39, 56))], creased(RED, "71,1 77,1 77,107 71,107", "74,-9 74,120", steep=.25, lift=1)],
    bank=[_bar(*q) for q in ((-6, 96), (32, 96), (70, 96), (13, 67), (51, 67), (32, 38))],
    shopping=[*[q for x, a in ((34, -14), (50, 4), (66, 16)) for q in _round([sheet(GREEN, [("50,-6 34,-34 52,-12", 200, .4), ("50,-6 46,-42 56,-12", 250, .3), ("54,-6 64,-40 60,-10", 300, .3), ("56,-4 80,-28 62,-2", 330, .5)], lift=1.6), sheet(LIME, [("49,-10 54,-10 54,14 49,14", 180, .4), ("54,-10 60,-10 60,14 54,14", 0, .4)], lift=1.4), sheet(WHITE, [("49,12 54,12 54,50 49,50", 180, .4), ("54,12 60,12 60,50 54,50", 0, .4)], lift=1.4)], a, 54, 50, .9, x - 50, 0)],
              strip(BROWN, "32,44 36,18 66,18 70,44", 5, steep=.4, lift=1.6), sheet(PINK, [("10,38 84,38 84,108 10,108", 200, .06)], lift=3, print=("stripes", CORAL, 11)), sheet(PINK, [("84,38 92,34 92,72 84,80", 0, .5), ("92,34 101,38 101,102 92,72", 180, .2), ("84,80 92,72 101,102 84,108", 20, .7)], lift=2.4), sheet(pale(PINK, .5), [("10,38 84,38 84,45 10,45", 270, .3)], lift=.7)],
    food=[*_round([_prism(KRAFT, 50, -34, 6, 90, 2, lift=1.8)], 24, 54, 54, 1, 6, 0), *_round([_prism(KRAFT, 50, -36, 6, 90, 2, lift=1.8)], 38, 54, 54, 1, 6, 0), flat(ORANGE, "17,43 28,33 80,33 91,43 74,52 34,52", 90, .3, lift=1), *[concertina(YELLOW, [(x + 8.2 * i, y + (0 if i % 2 else 8)) for i in range(n)], 7, lift=1.4) for x, y, n in ((22, 24, 9), (18, 32, 10), (24, 38, 8))], sheet(pale(TEAL, .45), [("16,42 4,22 28,34", 220, .3), ("92,42 104,22 80,34", 330, .35)], lift=1.6),
          sheet(TEAL, [("14,40 34,48 38,108 28,106", 190, .5), ("34,48 74,48 70,108 38,108", 262, .08), ("74,48 94,40 80,106 70,108", 350, .55)], lift=3.4), sheet(pale(TEAL, .45), [("34,48 74,48 62,64 46,64", 90, .3)], lift=1.6), sheet(RED, [("40,84 56,72 58,86", 230, .3), ("40,84 58,86 56,98", 100, .4)], lift=1), sheet(CORAL, [("55,85 68,76 65,86", 300, .3), ("55,85 65,86 68,95", 60, .4)], lift=.7)],
    flights=[sheet(SKY, [("110,2 56,74 92,104", 20, .5), ], lift=2), sheet(BLUE, [("110,2 40,66 44,106", 190, .5), ("110,2 44,106 58,74", 20, .5)], lift=2.4), sheet(SKY, [("110,2 -4,46 18,55", 262, .42), ("110,2 18,55 40,66", 250, .16)], lift=3.4)],
    travel=[strip(BROWN, "38,30 40,12 74,12 76,30", 6.5, steep=.5, lift=1.8), sheet(GREEN, [("0,34 10,24 98,24 108,34", 270, .5), ("0,34 108,34 108,66 0,66", 270, .10), ("0,66 108,66 108,96 0,96", 90, .18), ("0,96 108,96 98,106 10,106", 90, .55)], lift=3.4), *[sheet(KRAFT, [(f"{x},24 {x + 11},24 {x + 11},66 {x},66", 270, .16), (f"{x},66 {x + 11},66 {x + 11},106 {x},106", 90, .22)], lift=1.4) for x in (17, 80)], *[band(YELLOW, [(x - 1, 50), (x + 12, 50), (x + 12, 62), (x - 1, 62)], [(x + 3, 54), (x + 8, 54), (x + 8, 58), (x + 3, 58)], .5, lift=1) for x in (17, 80)], *[q for q in (flat(CORAL, "38,42 60,39 63,55 41,58", 230, .2, lift=.6), sheet(WHITE, [("45,53 52,43 53,52", 200, .3), ("52,43 58,50 53,52", 340, .4)], lift=.4))], fan(PINK, ngon(63, 80, 9, 8), (63, 80), .4, lift=.6)],
    car=[sheet(SKY, [("32,40 44,16 56,14 56,42", 200, .3), ("56,14 74,16 92,40 56,42", 330, .3)], lift=2), sheet(RED, [("38,12 78,12 74,18 44,18", 270, .45), ("78,12 100,42 91,42 74,18", 340, .4), ("38,12 44,18 34,42 26,42", 200, .3), ("53,18 59,18 59,42 53,42", 180, .1)], lift=2.4), sheet(RED, [("-4,48 26,40 100,40 112,50", 268, .46), ("-4,48 112,50 112,62 -6,62", 262, .10), ("-6,62 112,62 108,78 -4,78", 90, .45)], lift=3.2), sheet(YELLOW, [("-5,50 6,50 9,56 -6,58", 200, .3)], lift=.7), sheet(ORANGE, [("104,52 112,52 112,60 106,60", 340, .3)], lift=.6), flat(WHITE, "62,49 74,49 74,52 62,52", 270, .3, lift=.6), *[q for x in (22, 86) for q in (*_gem(NAVY, x, 78, 16.5, 10, 18, .55, lift=2.4), fan(YELLOW, ngon(x, 78, 8, 10, 18), (x, 78), .4, lift=.5))]],
    train=[creased(KRAFT, "-8,98 116,86 116,94 -8,106", "-20,103 128,89", steep=.4, lift=1.6), sheet(NAVY, [("10,86 116,76 116,88 14,98", 90, .4)], lift=1.6), sheet(TEAL, [("44,22 60,8 116,2 116,16", 268, .45), ("44,22 116,16 116,56 6,66", 250, .12), ("6,66 44,22 28,32 -12,72", 225, .45), ("6,66 116,56 116,80 8,91", 90, .30), ("-12,72 6,66 8,91 -8,86", 190, .5)], lift=3.4), sheet(YELLOW, [("5,66 116,56 116,62 5,72", 90, .1)], lift=.6), sheet(NAVY, [("44,26 56,25 50,40 31,42", 230, .4)], lift=.6), *[flat(SKY, [(x, 24.6 - (x - 64) * .09 + 0), (x + 13, 23.4 - (x - 64) * .09), (x + 13, 39.4 - (x - 64) * .09), (x, 40.6 - (x - 64) * .09)], 250, .25, lift=.5) for x in (64, 82, 100)], flat(ORANGE, "2,74 9,73 10,80 3,81", 200, .3, lift=.6)],
    fitness=_round([sheet(NAVY, [("20,49 88,49 88,54 20,54", 270, .4), ("20,54 88,54 88,59 20,59", 90, .4)], lift=1.8), *[sheet(c, [([(x, 54 - h), (x + w, 54 - h), (x + w, 54 - h * .45), (x, 54 - h * .45)], 270, .62), ([(x, 54 - h * .45), (x + w, 54 - h * .45), (x + w, 54 + h * .45), (x, 54 + h * .45)], 265, .06), ([(x, 54 + h * .45), (x + w, 54 + h * .45), (x + w, 54 + h), (x, 54 + h)], 90, .6)], lift=2.6) for c, x, w, h in ((ORANGE, -8, 13, 20), (ORANGE, 103, 13, 20), (PURPLE, 5, 20, 34), (PURPLE, 83, 20, 34))], *[flat(YELLOW, [(x, 47), (x + 5, 47), (x + 5, 61), (x, 61)], 270, .2, lift=1.2) for x in (25, 78)]], -24),
    news=[sheet(PAPER, [("54,2 102,72 54,72", 335, .36), ("54,2 54,72 6,72", 205, .28)], lift=3), *[flat(NAVY, q, lift=.2, shadow=0) for q in ("50,18 50,21 44,21 46,18", "50,26 50,29 38.5,29 40.5,26", "50,34 50,37 33,37 35,34", "50,42 50,45 27.5,45 29.5,42", "50,50 50,53 22,53 24,50", "50,58 50,61 16.5,61 18.5,58")], flat(RED, "59,24 65,24 74,37 59,37", 335, .3, lift=.4), *[flat(NAVY, f"59,{y} {x},{y} {x + 2},{y + 3} 59,{y + 3}", lift=.2, shadow=0) for y, x in ((42, 77), (50, 82), (58, 88))], sheet(PAPER, [("-6,66 54,72 54,98 2,94", 225, .22), ("54,72 114,66 106,94 54,98", 325, .30)], lift=3), *[flat(NAVY, q, lift=.2, shadow=0) for q in ("4,74 46,78.2 46,84.2 5.4,80", "7,85 46,89 46,92 7.6,88", "62,78.2 104,74 102.8,80 62,84.2", "62,89 101,85 100.4,88 62,92")]],
    books=[sheet(GREEN, [("54,92 -6,78 -4,92 54,108", 200, .3), ("54,92 114,78 112,92 54,108", 340, .35)], lift=2.6), *[sheet(CREAM if i % 2 else PAPER, [([(54, 100), at(54, 96, 62, a), at(54, 96, 62, a + d)], a + (90 if d > 0 else -90), .34)], lift=1.6) for i in range(5) for a, d in ((-168 + 15 * i, 15), (-12 - 15 * i, -15))], sheet(RED, [("51,46 57,46 57,116 54,111 51,116", 200, .2)], lift=1.4)],
    recorder=_round([sheet(TEAL, [("42,50 54,50 54,116 47,116", 180, .45), ("54,50 66,50 61,116 54,116", 0, .5)], lift=3), sheet(YELLOW, [("36,42 54,42 54,54 38,54", 200, .4), ("54,42 72,42 70,54 54,54", 340, .4)], lift=2), *[band(RED if i % 2 == 0 else CORAL, ngon(54, 20, a, 10, 18), ngon(54, 20, b, 10, 18), t, lift=3 if i == 0 else 0, shadow=1 if i == 0 else 0) for i, (a, b, t) in enumerate(((28, 20, .62), (20, 12, .42), (12, 5, .25)))], flat(RED, ngon(54, 20, 5, 10, 18), lift=0, shadow=0), sheet(NAVY, [("50,64 58,64 58,78 50,78", 270, .3)], lift=.8)], 34),
    podcasts=[strip(PURPLE, "10,50 30,96 54,78 78,96 98,50", 4.2, steep=.5, lift=1.4), *_round(_cup(ORANGE, -5, 8, 46, 54), 28, 18, 35), *_round(_cup(TEAL, 67, 8, 46, 54), -28, 90, 35)],
    radio=[_round([_prism(NAVY, 90, -26, 4, 60, 2, lift=1.2)], 22, 92, 30)[0], strip(BROWN, "18,30 22,12 72,12 76,30", 7, steep=.5, lift=1.6), _block(YELLOW, -2, 34, 98, 66, 12, 9, side=ORANGE, lift=3.4), band(RED, ngon(28, 67, 25, 10, 18), ngon(28, 67, 18, 10, 18), .55, lift=1.2), pleats(NAVY, ngon(28, 67, 18, 10, 18), [f"{x},100 {x},0" for x in (40, 34, 28, 22, 16)], lift=.1, shadow=.3), sheet(SKY, [("60,42 90,42 90,58 60,58", 90, .2)], lift=.6), flat(RED, "78,42 80.5,42 80.5,58 78,58", lift=.4), *[fan(TEAL, ngon(x, 74, 7, 6), (x, 74), .5, lift=1) for x in (66, 84)], creased(BROWN, "60,87 90,87 90,93 60,93", "50,90 100,90", lift=.6)],
    tv=[*[sheet(BROWN, [(q, a, .4)], lift=1.8) for q, a in (("18,84 28,84 14,110 9,110", 190), ("80,84 90,84 99,110 94,110", 350))], *_round([_prism(BROWN, 52, -34, 3.6, 38, 2, lift=1.2)], -32, 54, 8), *_round([_prism(BROWN, 52, -34, 3.6, 38, 2, lift=1.2)], 32, 54, 8), sheet(PURPLE, [("-2,12 8,4 100,4 110,12", 270, .5), ("-2,12 110,12 110,84 -2,84", 200, .06), ("-2,84 110,84 100,92 8,92", 90, .5)], lift=3.4), band(PURPLE, "6,18 82,18 82,78 6,78", "13,25 75,25 75,71 13,71", .55, hollow=True, lift=.3, shadow=.3), flat(SKY, "13,25 75,25 75,71 13,71", 90, .1, lift=0, shadow=0),
        sheet(GREEN, [("18,71 22,52 24,71", 200, .4), ("24,71 30,58 31,71", 330, .4)], lift=.7), sheet(ORANGE, [("24,46 44,32 44,48", 230, .4), ("44,32 60,47 44,48", 310, .3), ("24,46 44,48 44,62", 160, .4), ("44,48 60,47 44,62", 40, .45)], lift=1.6), sheet(RED, [("56,47 70,36 65,47", 300, .35), ("56,47 65,47 70,58", 60, .4)], lift=1), flat(NAVY, "32,42 35,41 36,44 33,45", lift=.2, shadow=0), *[fan(YELLOW, ngon(96, y, 7, 6), (96, y), .5, lift=1) for y in (32, 52)]],
    translate=[creased(RED, "14,36 46,36 46,46 14,46", "0,41 60,41", steep=.3, lift=1.6), sheet(RED, [("-8,66 22,-6 33,-6 5,66", 200, .35), ("22,-6 36,-6 68,66 55,66", 340, .42)], lift=2.4), creased(BLUE, "44,59 112,59 112,69 44,69", "34,64 130,64", steep=.32, lift=2.4), sheet(BLUE, [("69,38 82,35 87,59 75,59", 225, .35)], lift=2), sheet(BLUE, [("90,68 101,68 60,116 46,116", 200, .32)], lift=2.4), sheet(BLUE, [("56,68 67,68 114,116 100,116", 340, .34)], lift=2.4)],
    school=[strip(BROWN, "38,16 41,3 67,3 70,16", 6, steep=.5, lift=1.6), sheet(ORANGE, [("4,40 14,34 14,100 6,108", 180, .5), ("94,34 104,40 102,108 94,100", 0, .55), ("14,34 94,34 94,100 14,100", 90, .12), ("14,100 94,100 102,108 6,108", 90, .55)], lift=3.2), sheet(CORAL, [("8,14 100,14 104,44 4,44", 268, .30), ("4,44 104,44 92,66 16,66", 90, .16)], lift=3), *[q for x in (24, 74) for q in (creased(BROWN, f"{x},40 {x + 10},40 {x + 10},82 {x + 5},88 {x},82", f"{x + 5},0 {x + 5},120", steep=.25, lift=1.4), band(YELLOW, [(x - 3, 68), (x + 13, 68), (x + 13, 80), (x - 3, 80)], [(x + 1, 72), (x + 9, 72), (x + 9, 76), (x + 1, 76)], .5, lift=.9))]],
    drawing=[*[_round([sheet(c, [("28,44 54,44 54,108 28,108", 195, .28), ("54,44 80,44 80,108 54,108", 345, .34)], lift=2.4)], a, 54, 112)[0] for c, a in ((BLUE, -38), (RED, 38), (YELLOW, 0))], *_round([sheet(GREEN, [("49,44 54,44 54,112 52,112", 180, .5), ("54,44 59,44 56,112 54,112", 0, .5)], lift=3.4), sheet(CREAM, [("47,28 54,28 54,46 48.5,46", 180, .4), ("54,28 61,28 59.5,46 54,46", 0, .45)], lift=1.6), sheet(PURPLE, [("47,28 42,10 54,-14 54,28", 200, .4), ("54,28 54,-14 66,10 61,28", 340, .45)], lift=2.4)], 14, 54, 60, 1.06, 0, -2)],
    recipes=[sheet(CREAM, [([a, b, (c, 72), (d, 72)], t, .42, k) for (a, b), (d, c), t, k in zip([((2, 44), (10, 18)), ((10, 18), (30, 2)), ((30, 2), (54, -4)), ((54, -4), (78, 2)), ((78, 2), (98, 18)), ((98, 18), (106, 44))], [(26, 34), (34, 44), (44, 54), (54, 64), (64, 74), (74, 82)], (190, 30, 215, 340, 220, 10), (CREAM, PAPER) * 3)], lift=3.4), sheet(RED, [("24,68 54,72 54,102 27,98", 200, .3), ("54,72 84,68 81,98 54,102", 340, .36)], lift=2.8), sheet(YELLOW, [("24.6,76 54,80 54,86 25.2,82", 200, .3), ("54,80 83.4,76 82.8,82 54,86", 340, .36)], lift=.6)],
    coffee=[*_cup(CORAL, 18, 20, 72, 88, .15, rim=False), sheet(PAPER, [("19,46 35,48 38,80 24,78", 180, .55), ("35,48 54,49 54,81 38,80", 195, .16), ("54,49 73,48 70,80 54,81", 345, .18), ("73,48 89,46 84,78 70,80", 0, .6)], lift=1.6, print=None), _petal(BROWN, 42, 65, 24, 7, 0, lift=.6), sheet(BROWN, [("22,4 86,4 90,12 18,12", 268, .40), ("14,12 54,12 54,23 15,23", 215, .30), ("54,12 94,12 93,23 54,23", 335, .40)], lift=2.6)],
    tickets=[*[q for i, c in enumerate((YELLOW, PINK, SKY)) for y, a, b in [(-2 + 38 * i, 0 if i % 2 == 0 else 26, 26 if i % 2 == 0 else 0)] for m in [(a + b) / 2] for q in (sheet(c, [([(a, y), (a + 82, y), ((a * 3 + b * 2) / 5 + 82, y + 14.4), (m + 76, y + 19), ((a * 2 + b * 3) / 5 + 82, y + 23.6), (b + 82, y + 38), (b, y + 38), ((a * 2 + b * 3) / 5, y + 23.6), (m + 6, y + 19), ((a * 3 + b * 2) / 5, y + 14.4)], 255 if i % 2 == 0 else 80, .34)], lift=2.6), sheet((RED, PURPLE, BLUE)[i], [([(m + 41, y + 19), at(m + 41, y + 19, 6 if k % 2 else 13, 36 * k - 90), at(m + 41, y + 19, 13 if k % 2 else 6, 36 * k - 54)], 36 * k - 72 + (-50 if k % 2 else 50), .4) for k in range(10)], lift=.8))]],
    flashlight=[strip(BROWN, "30,6 36,-14 72,-14 78,6", 4.4, steep=.5, lift=1.4), sheet(ORANGE, [q for i in range(8) for a, b in [(i - 4, i - 3)] for c in [(ORANGE, YELLOW, YELLOW, PAPER, PAPER, YELLOW, YELLOW, ORANGE)[i]] for q in (([(54 + 7 * a, 10), (54 + 7 * b, 10), (54 + 13 * b, 38), (54 + 13 * a, 38)], 250 + 5 * i + (-26 if i % 2 else 26), .34, c), ([(54 + 13 * a, 38), (54 + 13 * b, 38), (54 + 13 * b, 64), (54 + 13 * a, 64)], 180 if i % 2 == 0 else 0, .30, c), ([(54 + 13 * a, 64), (54 + 13 * b, 64), (54 + 7 * b, 92), (54 + 7 * a, 92)], 100 - 3 * i + (30 if i % 2 else -30), .36, c))], lift=3.4), sheet(CORAL, [("54,30 40,58 54,72", 200, .3), ("54,30 68,58 54,72", 340, .34)], lift=1), sheet(YELLOW, [("54,46 47,60 54,69", 200, .3), ("54,46 61,60 54,69", 340, .3)], lift=.5), *[sheet(RED, [([(22, y), (86, y), (82, y + 5), (26, y + 5)], 270, .4), ([(26, y + 5), (82, y + 5), (86, y + 10), (22, y + 10)], 90, .45)], lift=2) for y in (2, 90)], sheet(RED, [("50,100 54,100 54,118 47,118", 190, .4), ("54,100 58,100 61,118 54,118", 350, .4)], lift=1.4)],
    compass=[*[sheet(YELLOW, [([(54, 54), at(54, 54, 16, a - 45), at(54, 54, 40, a)], a - 90, .5), ([(54, 54), at(54, 54, 40, a), at(54, 54, 16, a + 45)], a + 90, .5, ORANGE)], lift=2) for a in (-45, 45, 135, 225)], *[sheet(c, [([(54, 54), at(54, 54, 15, a - 45), at(54, 54, 58, a)], a - 90, .45, pale(c, .30)), ([(54, 54), at(54, 54, 58, a), at(54, 54, 15, a + 45)], a + 90, .45)], lift=2.8) for a, c in ((90, BLUE), (0, BLUE), (180, BLUE), (-90, RED))], fan(WHITE, ngon(54, 54, 6, 8), (54, 54), .4, lift=.8)],
    scanner=[*_round([sheet(YELLOW, [("14,30 34,6 54,6 54,108 14,108", 200, .20), ("54,6 74,6 94,30 94,108 54,108", 340, .22)], lift=3.4), band(RED, ngon(54, 22, 10, 8), ngon(54, 22, 5, 8), .5, lift=.8), flat(NAVY, ngon(54, 22, 5, 8), lift=0, shadow=0), *[flat(NAVY, f"{x},46 {x + w},46 {x + w},94 {x},94", lift=.3, shadow=.4) for x, w in ((24, 6), (33, 3), (39, 8), (50, 3), (57, 6), (66, 3), (72, 9))]], 16), strip(PURPLE, "63,23 84,2 74,-16 96,-12", 4.6, steep=.5, back=True, lift=1.8)],
    passwords=_round([sheet(YELLOW, [("49,46 54,46 54,116 49,116", 180, .5), ("54,46 59,46 59,116 54,116", 0, .5)], lift=2.4), *[sheet(ORANGE, [(f"58,{y} 80,{y} 80,{y + 6} 58,{y + 6}", 265, .36), (f"58,{y + 6} 80,{y + 6} 75,{y + 12} 58,{y + 12}", 90, .4)], lift=1.8) for y in (84, 102)], sheet(ORANGE, [("44,46 64,46 60,56 48,56", 90, .2)], lift=1.6), band(YELLOW, ngon(54, 22, 31, 6, 30), ngon(54, 22, 14, 6, 30), .5, lift=3)], -42),
    security=[sheet(PURPLE, [("54,-4 54,10 16,20 4,10", 235, .4), ("54,-4 104,10 92,20 54,10", 300, .4), ("4,10 16,20 18,56 6,60", 180, .5), ("104,10 102,60 90,56 92,20", 0, .5), ("6,60 18,56 54,96 54,112", 130, .5), ("102,60 54,112 54,96 90,56", 50, .5)], lift=3.4), sheet(LIME, [("54,10 16,20 18,56 54,96", 205, .26), ("54,10 92,20 90,56 54,96", 340, .42)], lift=.4, shadow=.6), sheet(ORANGE, [("54,32 54,50 17.6,64 16.6,46", 215, .36), ("54,32 91.4,46 90.4,64 54,50", 325, .36)], lift=1.8), fan(YELLOW, ngon(54, 41, 9, 6), (54, 41), .5, lift=1.2)],
    assistant=[_prism(BROWN, 51, -20, 5, 22, 2, lift=1.2), *_gem(RED, 53.5, -20, 8, 7, 12, lift=1.6), *[_block(ORANGE, x, 92, 18, 16, 7, 5, lift=2) for x in (30, 58)], _block(TEAL, 5, 58, 14, 30, 6, 5, lift=2), _block(TEAL, 89, 58, 14, 30, 6, 5, lift=2), _block(TEAL, 24, 52, 58, 40, 10, 8, lift=2.8), flat(CREAM, "33,60 73,60 73,82 33,82", 90, .2, lift=.6), *[creased(c, [(x, 65), (x + 6, 71), (x, 77), (x - 6, 71)], [(x, 50), (x, 90)], steep=.4, lift=.6) for x, c in ((42, RED), (53, YELLOW), (64, BLUE))], _block(ORANGE, 18, 4, 70, 42, 11, 8, lift=3.4), *[q for x in (37, 69) for q in (fan(WHITE, ngon(x, 21, 9.4, 8, 22.5), (x, 21), .16, lift=.7), fan(NAVY, ngon(x + 1, 22, 4.6, 6), (x + 1, 22), .4, lift=.3))], sheet(NAVY, [("38,35 53,38 53,41.5 40,39", 200, .2), ("53,38 68,35 66,39 53,41.5", 340, .2)], lift=.4)],
    search=[*_round([_prism(BROWN, 50.5, 56, 7, 60, 2, lift=1.6)], 30, 54, 58), *_round([_prism(BROWN, 50.5, 56, 7, 60, 2, lift=1.6)], -30, 54, 58), _prism(BROWN, 50.5, 58, 7, 54, 2, lift=1.6), *_round([sheet(c, [([(x, 50 - a), (x + w, 50 - b), (x + w, 50 - b * .3), (x, 50 - a * .3)], 270, .55), ([(x, 50 - a * .3), (x + w, 50 - b * .3), (x + w, 50 + b), (x, 50 + a)], 90, .24)], lift=l) for c, x, w, a, b, l in ((KRAFT, -10, 28, 9, 9, 1.8), (CORAL, 14, 34, 13, 13, 2.4), (RED, 44, 52, 18, 20, 3), (YELLOW, 40, 8, 19, 19, 1.4), (YELLOW, 11, 6, 14, 14, 1.4), (YELLOW, 92, 9, 23, 23, 1.6), (NAVY, -16, 8, 12, 12, 1.4))], -28, 54, 50), fan(YELLOW, ngon(54, 60, 9, 6), (54, 60), .45, lift=1.4)],
    downloads=[sheet(BROWN, [("8,50 30,36 100,36 82,50", 90, .3)], lift=1.4), sheet(pale(KRAFT, .45), [("30,36 100,36 108,18 36,16", 268, .3)], lift=1.6), _block(RED, 32, 4, 34, 50, 12, 9, lift=2.6), creased(YELLOW, "46,4 52,4 52,54 46,54", "49,0 49,60", steep=.25, lift=.6), sheet(YELLOW, [("46,4 58,-5 64,-5 52,4", 268, .4)], lift=.4), sheet(KRAFT, [("8,50 82,50 82,108 8,108", 200, .08), ("82,50 102,36 102,92 82,108", 10, .6)], lift=3.4), sheet(pale(KRAFT, .45), [("8,50 82,50 74,68 -4,68", 90, .20)], lift=2.2), sheet(pale(KRAFT, .45), [("82,50 102,36 116,46 98,62", 20, .35)], lift=2), creased(CORAL, "38,68 50,68 50,108 38,108", "44,60 44,120", steep=.2, lift=.6)],
    cloud=[*[_prism(NAVY, x, 82, 8, 26, 2, lift=1.6) for x in (36, 50, 74, 88)], flat(SKY, "34,30 60,22 88,26 100,48 92,80 66,84 40,78 32,54", 90, .2, lift=1), *[_round([fan(c, "41,41 67,41 67,67 41,67", (54, 54), .42, lift=2.2)], a, 54, 54, k, x - 54, y - 54)[0] for x, y, a, k, c in ((104, 48, 20, .62, SKY), (42, 32, 20, 1, "#C9E6FB"), (64, 24, 40, 1.05, SKY), (86, 32, 10, 1, "#9CD0F2"), (94, 54, 35, 1.05, SKY), (86, 76, 15, 1, "#9CD0F2"), (64, 80, 42, 1, SKY), (42, 74, 8, 1, "#9CD0F2"), (46, 52, 38, 1.1, "#9CD0F2"), (70, 52, 12, 1.15, "#C9E6FB"))], sheet(NAVY, [("18,36 -4,30 4,48", 200, .35), ("30,34 54,34 42,48", 330, .3)], lift=2), sheet(NAVY, [("10,32 24,28 24,78 14,68", 195, .35), ("24,28 38,32 34,68 24,78", 345, .4)], lift=3), *[flat("#C9E6FB", f"{x},44 {x + 4},42 {x + 7},46 {x + 3},49", lift=.4, shadow=.4) for x in (13.6, 27.4)], *[flat(BLUE, f"{x},45 {x + 2.4},44.4 {x + 2.8},47 {x + .8},47.4", lift=.1, shadow=0) for x in (16, 29.6)], fan("#C9E6FB", turned("12,18 36,18 36,38 12,38", 45, 24, 28), (24, 27), .42, lift=1.8)],
    home=[sheet(BROWN, [("76,-2 86,-2 86,30 76,24", 200, .2), ("86,-2 92,-6 92,30 86,30", 0, .5)], lift=2), sheet(YELLOW, [("10,50 34,8 58,50 58,106 10,106", 215, .14), ("58,54 100,48 100,98 58,106", 10, .50)], lift=3), sheet(RED, [("34,-2 80,-10 110,48 62,56", 325, .42)], lift=3.4), sheet(CORAL, [("34,-2 33.5,14 8,60 -2,58", 215, .4), ("34,-2 62,56 56,60 33,14", 350, .2)], lift=1.6), sheet(BLUE, [("24,70 34,70 34,106 24,106", 190, .3), ("34,70 44,70 44,106 34,106", 350, .3)], lift=.8), fan(WHITE, ngon(34, 44, 8, 6), (34, 44), .2, lift=.6), flat(SKY, ngon(34, 44, 5.4, 6), 90, .2, lift=.1, shadow=0), sheet(WHITE, [("70,66 90,63 90,82 70,86", 20, .3)], lift=.6), *[flat(SKY, q, 20, .2, lift=.1, shadow=0) for q in ("72,68 79,67 79,82 72,83.2", "81,66.6 88,65.4 88,80.4 81,81.7")]],
    people=[q for i, (c, b, k) in enumerate(((ORANGE, PURPLE, True), (TEAL, YELLOW, False), (PINK, BLUE, True))) for q in _doll(c, b, 17 + 37 * i, k)],
    plants=[_petal(PINK, 54, 4, 20, 6, -140, lift=1), _petal(PINK, 54, 4, 20, 6, -40, lift=1), _petal(CORAL, 54, 6, 24, 7, -90, lift=1.4), *[sheet(GREEN, [([(x, 44), (x + 7 * d, 40), (x + 14 * d, 44), (x + 14 * d, 62), (x, 74)][:3] + [(x + 14 * d, 60), (x, 60)], 270, .24), ([(x, 60), (x + 14 * d, 60), (x + 34 * d * 1.0, 60), (x + 30 * d, 74), (x + 6 * d, 74)], 90, .42)], lift=2) for x, d in ((14, 1), (94, -1))], sheet(GREEN, [("38,86 38,20 46,6 47,86", 180, .55), ("47,86 46,6 54,2 54,86", 190, .16), ("54,86 54,2 62,6 61,86", 350, .18), ("61,86 62,6 70,20 70,86", 0, .6)], lift=3), *[flat(YELLOW, [(x, y), (x + 2.4, y + 3), (x, y + 6), (x - 2.4, y + 3)], lift=.4, shadow=.5) for x, y in ((50.5, 22), (58, 32), (50.5, 44), (58, 54), (50.5, 64))], sheet(CORAL, [("26,82 54,84 54,112 34,110", 200, .35), ("54,84 82,82 74,110 54,112", 340, .4)], lift=3), sheet(ORANGE, [("20,76 54,78 54,88 22,86", 215, .32), ("54,78 88,76 86,86 54,88", 330, .36)], lift=1.8)],
    sleep=[fan(ORANGE, "4,72 14,42 38,22 72,18 100,38 108,70 96,96 50,104 14,96", (64, 54), .46, lift=3.4), sheet(ORANGE, [("108,62 112,86 98,104 88,86 92,68", 350, .5), ("98,104 66,112 60,94 88,86", 70, .5), ("66,112 38,110 40,92 60,94", 95, .36)], lift=3), sheet(WHITE, [("38,110 40,92 24,94", 230, .3), ("38,110 24,94 6,104", 120, .3)], lift=1), *[sheet(BROWN, [(q, a, .3)], lift=2) for q, a in (("12,48 8,18 34,38", 215), ("62,48 68,18 42,38", 320))], sheet(ORANGE, [("10,46 38,34 38,66", 225, .36), ("38,34 66,46 38,66", 315, .34)], lift=3), sheet(WHITE, [("10,46 38,66 38,94 20,72", 195, .30), ("66,46 38,66 38,94 56,72", 345, .30)], lift=.8), fan(NAVY, "32,86 44,86 38,96", (38, 89), .4, lift=.8), *[sheet(NAVY, [(q, 90, .2)], lift=.3, shadow=.4) for q in ("14.5,58 22,63 30,60 31,63 22,67 14,62", "61.5,58 54,63 46,60 45,63 54,67 62,62")]],
    calm=[*[_petal(c, 54, 92, 58, 17, a, lift=2) for a, c in ((-4, LIME), (-176, LIME))], *[_petal(c, 54, 96, l, w, a, lift=2.4) for a, c, l, w in ((-28, PINK, 68, 14), (-152, PINK, 68, 14), (-50, pale(PINK, .25), 78, 15), (-130, pale(PINK, .25), 78, 15), (-72, PINK, 86, 16), (-108, PINK, 86, 16), (-90, pale(PINK, .25), 90, 16), (-38, pale(PINK, .45), 54, 12), (-142, pale(PINK, .45), 54, 12), (-64, PINK, 58, 13), (-116, PINK, 58, 13), (-90, pale(PINK, .45), 56, 13))], _petal(YELLOW, 54, 98, 26, 8, -90, lift=1.4), _petal(ORANGE, 54, 98, 22, 7, -132, lift=1), _petal(ORANGE, 54, 98, 22, 7, -48, lift=1)],
    sports=[strip(BROWN, "46,84 34,98 52,106 36,118 58,124", 3.6, steep=.5, lift=1.4), *[sheet(c, [([(x, y), (x - 10, y - 6), (x - 9, y + 6)], 190, .4), ([(x, y), (x + 9, y - 6), (x + 10, y + 6)], 350, .4)], lift=1.4) for x, y, c in ((35, 98, TEAL), (51, 106, RED), (37, 118, PURPLE))], *_round([sheet(YELLOW, [("54,-10 54,32 14,32", 225, .34, YELLOW), ("54,-10 94,32 54,32", 315, .34, RED), ("14,32 54,32 54,94", 150, .34, TEAL), ("94,32 54,32 54,94", 30, .44, PURPLE)], lift=3.6)], 14, 54, 40)],
    work=[sheet(SKY, [("54,26 6,40 -4,112 54,112", 200, .16), ("54,26 102,40 112,112 54,112", 340, .2)], lift=2.6), sheet(RED, [("44,34 54,40 54,116 38,98", 195, .32), ("54,40 64,34 70,98 54,116", 345, .36)], lift=2.6, print=("stripes", ORANGE, 12)), sheet(RED, [("45,21 54,21 54,42 46,38", 200, .3), ("54,21 63,21 62,38 54,42", 340, .36)], lift=1.8), sheet(pale(SKY, .4), [("26,2 54,20 32,50 8,30", 215, .34), ("8,30 26,2 14,6 2,28", 190, .5)], lift=2.8), sheet(pale(SKY, .4), [("82,2 54,20 76,50 100,30", 325, .34), ("100,30 82,2 94,6 106,28", 350, .5)], lift=2.8)],
    gifts=[_block(BLUE, 0, 56, 84, 52, 20, 14, lift=3.4), sheet(YELLOW, [("34,56 50,56 50,108 34,108", 200, .1), ("34,56 54,42 70,42 50,56", 268, .42)], lift=.8), sheet(YELLOW, [("84,76 104,62 104,74 84,88", 10, .5)], lift=.6), sheet(YELLOW, [("0,76 84,76 84,88 0,88", 200, .1)], lift=.6), *[_petal(c, 53, 48, l, 11, a, lift=2) for a, c, l in ((0, RED, 46), (180, RED, 46), (-30, CORAL, 48), (-150, CORAL, 48), (-60, RED, 50), (-120, RED, 50), (-90, CORAL, 50), (24, CORAL, 34), (156, CORAL, 34), (-45, RED, 30), (-135, RED, 30), (-90, CORAL, 28))], fan(YELLOW, ngon(53, 48, 8, 6), (53, 48), .5, lift=1.4)],
    tasks=[*[strip(ORANGE, q, 7.5, steep=.5, lift=1.8) for q in ("28,14 4,14 6,38 22,54 38,54", "80,14 104,14 102,38 86,54 70,54")], sheet(YELLOW, [("20,4 34,4 44,66 32,48", 180, .55), ("34,4 54,4 54,72 44,66", 195, .16), ("54,4 74,4 64,66 54,72", 345, .2), ("74,4 88,4 76,48 64,66", 0, .6)], lift=3.4), sheet(ORANGE, [("16,-4 54,-4 54,6 18,6", 220, .3), ("54,-4 92,-4 90,6 54,6", 330, .36)], lift=1.6), sheet(YELLOW, [("48,68 54,70 54,88 42,88", 190, .4), ("54,70 60,68 66,88 54,88", 350, .45)], lift=1.8), _block(RED, 26, 90, 50, 18, 8, 6, lift=2.8), flat(CREAM, "38,95 64,95 64,103 38,103", 90, .2, lift=.5)],
    meetings=[*[q for c, a in ((RED, 45), (BLUE, 135), (TEAL, 225), (PURPLE, 315)) for q in _chair(c, a)], band(KRAFT, ngon(54, 54, 40, 8, 22.5), ngon(54, 54, 34, 8, 22.5), .5, lift=3.4), flat(KRAFT, ngon(54, 54, 34, 8, 22.5), 200, .05, lift=0, shadow=0), *[_round([sheet(c, [("44,42 54,42 54,66 44,66", 200, .2), ("54,42 64,42 64,66 54,66", 340, .24)], lift=.9)], a, 54, 54, .62, x, y)[0] for a, x, y, c in ((14, -13, -6, WHITE), (-76, 6, -13, SKY), (-160, 13, 6, WHITE), (100, -6, 14, SKY))]])
STYLE = dict(name="Folded Paper", has=tuple(THINGS), draw=draw, halo=.95)
