"""Fuzzy Wire: every app bent and coiled from soft chenille stems. A stem is a wire with short dense fur all round it: each hair is laid in space, so the outline, the soft dark between two coils and the light in the rim come from the fur itself.
Filled areas are coils laid side by side, thick parts are two or three stems twisted together; the bare end of the wire blinks here and there, a wooden bead or a button sets an accent.
  python3 -W ignore tools/styles/try.py stems <picture.png>"""
from functools import lru_cache
from PIL import Image
from pen import *
from mosaic import soft, step
from crochet import smooth, even, unit, line, tilted, cushion, oval, heart
from willow import Basket, frame, hue as plain, SUN, V
import icons

C_ = dict(red="#E0202B", orange="#FA6E14", yellow="#FFC20E", green="#2FA84A", lime="#8CCB2A", teal="#12AEB8", blue="#1F5FE0", navy="#263C8C", purple="#7D3CC8", pink="#FF5C9E", white="#F7F1E6", black="#2B2733", brown="#8C5230", steel="#C3CCD6", wood="#D9A05B", gray="#9AA3B2", sky="#6CC0F0")
hue = lambda c: plain(C_.get(c, c)) if isinstance(c, str) else np.asarray(c, np.float32)


class Wire(Basket):
    """On the table, seen from above. x to the right, y down, z toward us. r: how thick a stem is with its fur."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.fur = np.zeros((s.h, s.w), np.float32); s.mirror = None

    def hairs(s, P, D, L, c, lit=1.):
        """Hairs from the places P toward D, as long as L; c: a color for each."""
        n = max(3, int(np.ceil(L.max() * s.k / .8))); t = np.linspace(0, 1, n)[None, :, None]; Q = P[:, None] + D[:, None] * L[:, None, None] * t; Q[..., 1] += .10 * L[:, None] * t[..., 0] ** 2
        X, Y = ((Q[..., i] + s.o) * s.k for i in (0, 1)); X, Y = X.astype(int), Y.astype(int); g = (.66 + .44 * t[..., 0]) * lit; col = c[:, None] * g[..., None] + .035 * t ** 3; nn = np.broadcast_to(D[:, None], Q.shape); ok = (X >= 0) & (Y >= 0) & (X < s.w - 1) & (Y < s.h); X, Y, z, col, nn = X[ok], Y[ok], Q[..., 2][ok], col[ok], nn[ok]
        o = np.argsort(z, kind="stable"); X, Y, z, col, nn = X[o], Y[o], z[o], col[o], nn[o]; i = Y * s.w + X; last = np.full(s.w * s.h, -1); last[i] = np.arange(len(i)); u = last[last >= 0]; u = u[z[u] > s.z.reshape(-1)[i[u]]]; j = i[u]
        s.z.reshape(-1)[j] = z[u]; s.n.reshape(-1, 3)[j] = nn[u]; s.c.reshape(-1, 3)[j] = col[u]; s.wet.reshape(-1)[j] = 0; s.fur.reshape(-1)[j] = 1

    def stem(s, P, r, c, ends=(1, 1), dense=13., closed=False):
        """A stem along points in space. r: a number or a list; c: a color, or what gives one at a length from 0 to 1; ends: 0 bare cut off, 1 round with fur, 2 the wire looks out."""
        P = np.asarray(P, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; P = np.r_[P, P[:1]] if closed else P; P = P * [-1, 1, 1] + [s.mirror, 0, 0] if s.mirror else P; d = np.linalg.norm(np.diff(P, axis=0), axis=1); P = P[np.r_[True, d > 1e-6]]; at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; long = at[-1]; m = max(4, int(long / .8)); u = np.linspace(0, long, m + 1); p = np.stack([np.interp(u, at, P[:, i]) for i in range(3)], -1); T = unit(np.gradient(p, axis=0)); R = np.interp(u, np.linspace(0, long, len(r)), r) if isinstance(r, (list, tuple)) else np.full(m + 1, float(r))
        many = callable(c); col = np.array([hue(c(t)) for t in u / long]) if many else np.broadcast_to(hue(c), (m + 1, 3)); s.rod(p, list(R * .66), [q * (.50 + .2 * (q.min() > .6)) for q in col] if many else col[0] * (.50 + .2 * (col[0].min() > .6)), wet=0, vary=0); g = s.g; n = int(long * 2 * math.pi * R.mean() * dense * .62); i = g.integers(0, m + 1, n); a = g.uniform(0, 2 * math.pi, n)
        O = np.cross(T, [0, 0, 1.]); w = np.linalg.norm(O, axis=1); O[w < .05] = [1, 0, 0]; O = unit(O); N = unit(np.cross(O, T)); D = O[i] * np.cos(a)[:, None] + N[i] * np.sin(a)[:, None]; keep = D[:, 2] > -.35; i, a, D = i[keep], a[keep], D[keep]; n = len(i)
        wind = np.cos(u[i] * 2 * math.pi / (1.5 * R[i]) + a); L = R[i] * (1 + .055 * wind + g.normal(0, .06, n)); D = unit(D + T[i] * g.normal(0, .20, n)[:, None] + g.normal(0, .09, (n, 3))); base = p[i] + T[i] * g.uniform(-.4, .4, n)[:, None]; tone = (g.normal(1, .10, n) * (1 + .05 * wind))[:, None]; s.hairs(base + D * (.55 * L)[:, None], D, .45 * L, col[i] * tone)
        if closed: return
        for e, j, z in ((ends[0], 0, -1), (ends[1], m, 1)):
            if not e: continue
            q = int(2 * math.pi * R[j] ** 2 * dense * .9); D = unit(g.normal(0, 1, (q, 3))); D = D[((D @ (T[j] * z)) > -.1) & (D[:, 2] > -.4)]; L = R[j] * g.normal(.98, .06, len(D)); s.hairs(p[j] + D * (.4 * L)[:, None], D, .6 * L, col[j] * g.normal(1, .1, len(D))[:, None])
            if e == 2: a, b = (p[j] + T[j] * z * v * R[j] for v in (.5, 2.0)); s.rod([a, b], .27 * R[j], "steel", wet=1.6, vary=0)

    def bend(s, d, r, c, z=0, **k):
        """A stem along a soft line; z: a height or a list from start to end."""
        q = line(d) if isinstance(d, str) else smooth(d, 12); p, _, _ = even(q, 1.); Z = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(z)), z) if isinstance(z, (list, tuple)) else np.full(len(p), float(z)); s.stem(np.c_[p[:, :2], Z], r, c, **k)

    def twist(s, d, r, cs, z=0, turn=3.4, ends=(1, 1), closed=False):
        """Two or three stems twisted together. r: of one stem; turn: how many r one round is long, for each stem."""
        q = line(d) if isinstance(d, str) else (np.asarray(d, float) if closed else smooth(d, 12)); q = q[:-1] if closed and np.allclose(q[0], q[-1]) else q; p, t, g = even(q, .6, closed); n = len(p); Z = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(z)), z) if isinstance(z, (list, tuple)) else np.full(n, float(z)); O = np.c_[-t[:, 1], t[:, 0]]; far = np.arange(n) * g; rounds = max(1, round(far[-1] / (turn * r * len(cs)))) if closed else far[-1] / (turn * r * len(cs)); off = r * (.62 if len(cs) == 2 else .80)
        for i, c in enumerate(cs): a = 2 * math.pi * (far / (far[-1] + (g if closed else 0)) * rounds + i / len(cs)); s.stem(np.c_[p[:, :2] + O * (off * np.cos(a))[:, None], Z + off * np.sin(a)], r, c, ends=ends, closed=closed)

    # ---- coils side by side
    def spiral(s, x, y, R, r, c, z=0, up=0., hole=0., sx=1., sy=1., out=0.):
        """A stem rolled up flat. up: how much the middle stands higher; c: a color, or what gives one for a round from 0, the middle; out: where its end lies, in degrees."""
        gap = 1.62 * r; n = max(.6, (R - r - hole) / gap); a = np.linspace(0, 2 * math.pi * n, int(60 * n) + 20); q = hole + gap * a / 2 / math.pi; t = a - a[-1] + math.radians(out); P = np.c_[x + q * np.cos(t) * sx, y + q * np.sin(t) * sy, z + up * np.sqrt(np.clip(1 - (q / R) ** 2, 0, 1))]; s.stem(P, r, (lambda v: c(v * n)) if callable(c) else c)

    def ring(s, x, y, R, r, c, z=0, sy=1.): s.stem([(x + R * math.cos(t), y + R * sy * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 90)[:-1]], r, c, closed=True)

    def rolls(s, x, y, R, r, c, z=0, up=0., sy=1.):
        """Rings, one inside the other, down to the middle; c: a color or what gives one for a ring from outside."""
        n = max(1, math.ceil((R - r) / (1.66 * r) - .1)); gap = (R - r) / n
        for i in range(n): s.ring(x, y, R - r - i * gap, r, c(i) if callable(c) else c, z=z + up * i / n, sy=sy)
        s.stem([(x - .6, y, z + up), (x + .6, y, z + up)], r, c(n) if callable(c) else c)

    def fill(s, d, r, c, z=0, lean=0., up=0., edge=None, er=None, inset=None, ez=1.):
        """A stem bent to and fro until it fills an outline. c: a color or what gives one for a row; edge: a color, or two that are twisted, for the stem round it."""
        q = line(d) if isinstance(d, str) else np.asarray(d, float); mid = (q.min(0) + q.max(0)) / 2; w = tilted(q, -lean, mid); er = er or r; ins = inset if inset is not None else (1.35 * er if edge else r * .8); gap = 1.66 * r; y0, y1 = w[:, 1].min() + ins * .9, w[:, 1].max() - ins * .9; n = max(1, round((y1 - y0) / gap)) + 1; pts, who = [], []
        for j, y in enumerate(np.linspace(y0, y1, n)):
            a, b = w, np.roll(w, -1, 0); m = (a[:, 1] <= y) != (b[:, 1] <= y); x = np.sort(a[m, 0] + (y - a[m, 1]) / (b[m, 1] - a[m, 1]) * (b[m, 0] - a[m, 0]))
            if len(x) < 2: continue
            l, h = x[0] + ins, x[-1] - ins
            if h - l < .5: l = h = (l + h) / 2; l, h = l - .3, h + .3
            row = np.c_[np.linspace(l, h, 24), np.full(24, y)]; pts.append(row[::-1] if len(pts) % 2 else row); who.append(j)
        lift = lambda e: z + up * np.sqrt(np.clip(1 - (2 * (e[:, 0] - mid[0]) / np.ptp(w[:, 0])) ** 2, 0, 1) * np.clip(1 - (2 * (e[:, 1] - mid[1]) / np.ptp(w[:, 1])) ** 2, 0, 1))
        def lay(e, col): s.stem(np.c_[tilted(e, lean, mid), lift(e)], r, col)
        if callable(c):
            run = []
            for i, e in enumerate(pts):
                run.append(e)
                if i == len(pts) - 1 or c(who[i + 1]) != c(who[i]): lay(np.concatenate(run), c(who[i])); run = []
        else: lay(np.concatenate(pts), c)
        if edge is not None:
            e = smooth_round(q, er)
            if isinstance(edge, (tuple, list)): s.twist(e, er * .74, edge, z=z + ez, closed=True)
            else: s.stem(np.c_[e, np.full(len(e), z + ez)], er, edge, closed=True)

    def coil(s, prof, r, c, at=(54, 54, 0), turn=0, tilt=0, deep=1., wide=1., curve=True, seam=math.pi / 2):
        """A stem wound round an axis. prof: (radius, height) from the top down; tilt: the top comes toward us; c: a color, or what gives one for a round and the place; seam: where a round begins, 0 right."""
        q = smooth(prof, 14) if curve else np.array(prof, float); q[:, 0] = np.maximum(q[:, 0], .4); p, d, g = even(q, 1.62 * r); M = frame(turn, tilt); n = len(p); a = np.linspace(0, 2 * math.pi, 73)
        for j in range(n):
            f_ = np.clip(j + a / 2 / math.pi - .5, 0, n - 1); R, y = (np.interp(f_, np.arange(n), p[:, i]) for i in (0, 1)); t = a + seam; P = np.stack([R * np.cos(t) * wide, y, R * np.sin(t) * deep], -1) @ M.T + V(*at); s.stem(P, r, (lambda v, j=j, P=P: c(j, P[min(72, int(v * 72))])) if callable(c) else c, ends=(0, 0))

    # ---- small things
    def wood(s, x, y, r, c="wood", z=None, hole=True):
        """A wooden bead, or a painted one."""
        z = s.top(x, y) + .2 * r if z is None else z; old = s.z.copy(); s.bead(x, y, r, tuple(hue(c)), .55, z=z); m = s.z > old; s.fur[m] = 0; Y, X = np.nonzero(m); s.c[m] *= (1 + (.07 if c == "wood" else .02) * np.sin((Y / s.k) * 5 + 2.5 * np.sin(X / s.k * .7)))[:, None]
        if hole: d = np.hypot((X / s.k - s.o - x + r * .1) / 1., (Y / s.k - s.o - y + r * .1)); q = d < r * .24; s.c[Y[q], X[q]] = hue("black") * .5; s.wet[Y[q], X[q]] = 0

    def button(s, x, y, r, c, z=None, holes=4, sy=1., turn=0):
        """A button, sewn on with nothing: it only lies there. sy, turn: how narrow it looks, and which way, on a face that is turned from us."""
        z = s.top(x, y) + 1. if z is None else z; k = s.k; Y, X = np.mgrid[0:s.h, 0:s.w].astype(np.float32); X, Y = X / k - s.o - x, Y / k - s.o - y; t = math.radians(turn); X, Y = X * math.cos(t) + Y * math.sin(t), (Y * math.cos(t) - X * math.sin(t)) / sy; d = np.hypot(X, Y); m = (d < r) & (z + 2 > s.z); rim = np.exp(-((d - .84 * r) / (.13 * r)) ** 2) * .16 * r; h = rim - .04 * r; h[d > .92 * r] -= ((d[d > .92 * r] - .92 * r) / (.08 * r)) ** 2 * .1 * r; gy, gx = np.gradient(h, 1 / k); s.z[m] = z + 1.6 + h[m]; s.n[m] = unit(np.stack([-gx[m], -gy[m], np.ones(m.sum())], -1)); s.c[m] = hue(c); s.wet[m] = .9; s.fur[m] = 0
        for i in range(holes): t = 2 * math.pi * (i + .5) / holes; q = np.hypot(X - .30 * r * math.cos(t), Y - .30 * r * math.sin(t)) < .13 * r; s.c[q & m] = hue(c) * .10; s.wet[q & m] = 0

    def face(s, at, y, R, r, c, turn=0, tilt=0, out=0., hole=0.):
        """The round end of a coil with the same place, turn and tilt: a stem rolled up in its plane, y along the axis."""
        M = frame(turn, tilt); gap = 1.62 * r; n = max(.6, (R - r - hole) / gap); a = np.linspace(0, 2 * math.pi * n, int(60 * n) + 20); q = hole + gap * a / 2 / math.pi; t = a - a[-1] + math.radians(out); s.stem(np.stack([q * np.cos(t), np.full(len(a), y), q * np.sin(t)], -1) @ M.T + V(*at), r, (lambda v: c(v * n)) if callable(c) else c); return M @ V(0, y, 0) + V(*at)

    def arcs(s, x, y, R, n, r, c, z=0, a=0., b=180., sy=1.):
        """Bent bows, one inside the other, from a to b degrees; c: a color or what gives one for a bow from outside."""
        for i in range(n): q = R - i * 1.62 * r; s.stem([(x + q * math.cos(t), y - q * sy * math.sin(t), z + i * .4) for t in np.radians(np.linspace(a, b, 60))], r, c(i) if callable(c) else c)

    def nest(s, d, r, c, n, z=0, up=0.):
        """An outline, and the same again inside it, n times."""
        q = line(d) if isinstance(d, str) else np.asarray(d, float); e = smooth_round(q, r); mid = (e.min(0) + e.max(0)) / 2; half = np.ptp(e, axis=0).min() / 2
        for i in range(n): f_ = max(.05, 1 - i * 1.58 * r / half); s.stem(np.c_[mid + (e - mid) * f_, np.full(len(e), z + up * i / max(1, n - 1))], r, c(i) if callable(c) else c, closed=True)

    # ---- light
    def light(s):
        k, on = s.k, s.z > -90; z = np.where(on, s.z, -4.); bl = lambda a, r: soft(a, max(1, round(r * k))); zz = bl(z, .35); dent = np.clip(bl(z, 1.6) - zz, 0, 3) * .30 + np.clip(np.where(on, bl(z, 4.5) - zz, 0), 0, 8) * .070; shut = np.zeros_like(z); f_ = np.hypot(SUN[0], SUN[1])
        for v in (2, 3, 4.2, 5.6, 7.2, 9, 11, 13.5, 16, 20):
            dx, dy = round(-SUN[0] / f_ * v * k), round(-SUN[1] / f_ * v * k); t = np.full_like(z, -99.); t[dy:, dx:] = zz[:s.h - dy, :s.w - dx]; shut = np.maximum(shut, np.clip((t - zz - v * SUN[2] / f_ - .5) / (1.2 + .25 * v), 0, 1))
        shut = bl(shut, .8); n = s.n; fur = s.fur; wrap = .22 + .23 * fur; d = np.clip((n @ SUN + wrap) / (1 + wrap), 0, 1); sky = .5 - .5 * n[..., 1]; lit = (1.20 * d * (1 - .62 * shut) + .22 + .18 * sky) * np.exp(-1.35 * dent); c = s.c * (np.array([1.05, 1.0, .94]) * lit[..., None] + np.array([-.02, 0, .035]) * (1 - np.clip(lit, 0, 1))[..., None]).clip(.02)
        rim = fur * np.clip(1 - n[..., 2], 0, 1) ** 2.2 * (.35 + .65 * np.clip(.5 + n @ SUN, 0, 1)) * (1 - .5 * shut) * np.exp(-1.6 * dent); c += rim[..., None] * (.42 * np.sqrt(s.c) + .10)
        hw = unit(SUN + V(0, 0, 1)).astype(np.float32); q = np.clip(n @ hw, 0, 1); c += (s.wet * (1 - fur) * (.20 * q ** 14 + .34 * q ** 70) * (1 - .8 * shut))[..., None] * (.55 + .45 * np.sqrt(s.c)); return np.clip(c, 0, 1) ** (1 / 2.2), on


def smooth_round(q, r):
    """An outline drawn in, so that the middle of a stem of r runs inside it."""
    q = q[:-1] if np.allclose(q[0], q[-1]) else q; p, t, _ = even(q, 1., True); n = np.c_[-t[:, 1], t[:, 0]]; mid = p.mean(0); area = ((p[:, 0] * np.roll(p[:, 1], -1)) - (np.roll(p[:, 0], -1) * p[:, 1])).sum(); n = n if area > 0 else -n; p = p + n * r * .55; w = max(1, round(r * .55)); return sum(np.roll(p, i, 0) for i in range(-w, w + 1)) / (2 * w + 1)


# ---- The things. s: the table; the fur finds its own depth.
def phone(s):                                                # a receiver from the side: both cups look the way the hollow does
    t = lambda q: tilted(q, -38, (54, 48)); k = dict(turn=-38, tilt=-20); a = np.linspace(-.6, 2 * math.pi * 3.2, 170); x = np.linspace(30, 101, 170); s.stem(np.c_[x + 6 * np.sin(a), 98 + 7.5 * np.cos(a), -3 + 3 * np.sin(a)], 3.4, "yellow", ends=(1, 2))
    s.twist(t([(12, 46), (18, 28), (34, 18), (54, 15), (74, 18), (90, 28), (96, 46)]), 6.8, ("red", "red", "red"), z=0)
    for u in (11, 97): at = (*t([(u, 56)])[0], 2); s.coil([(9, -12), (17, -6), (19.5, 2), (19.5, 10)], 5, "red", at=at, seam=0, **k); m = s.face(at, 13, 18.5, 4.4, "red", **k); s.button(m[0], m[1], 9.5, "white", z=m[2] + 11, sy=.36, turn=-38)


def messages(s):                                             # a balloon for words, three beads in it
    s.bend([(36, 74), (24, 90), (12, 103), (32, 99), (54, 82)], 5.6, "blue", z=-2); s.fill(oval(54, 46, 49, 38), 5.6, "teal", z=0, up=5, edge="blue", er=6)
    for x, c in ((31, "white"), (54, "yellow"), (77, "white")): s.wood(x, 46, 8.4, c, z=11, hole=False)


def camera(s):
    s.stem([(22, 26, -2), (34, 26, -2)], 5.6, "yellow"); s.wood(28, 17, 5.4, "red", z=2, hole=False); s.fill(cushion(38, 12, 74, 40, 8), 5, "purple", z=-3); s.fill(cushion(2, 26, 106, 98, 13), 5.6, "purple", z=0, edge="purple", er=6)
    s.ring(54, 62, 22, 6, "yellow", z=10); s.ring(54, 62, 13, 5, "black", z=9); s.button(54, 62, 9.5, "sky", z=14, holes=2); s.wood(91, 41, 5, "white", z=8, hole=False)


def browser(s):                                              # the globe
    s.bend([(76, -2), (100, 18), (103, 52), (84, 82), (54, 92)], 4.2, "yellow", z=-3); s.spiral(54, 104, 24, 4.6, "yellow", z=-4, sy=.34); s.stem([(54, 92, -3), (54, 102, -3)], 5, "yellow")
    def land(j, P): x, y = P[0] - 50, P[1] - 44; return "green" if (x + 15 + .4 * y) ** 2 / 230 + (y + 17) ** 2 / 170 < 1 or (x + 6 + .5 * (y - 14)) ** 2 / 90 + (y - 15) ** 2 / 260 < 1 or (x - 25 - .3 * y) ** 2 / 100 + (y + 2) ** 2 / 330 < 1 else "blue"
    s.coil([(41 * math.sin(t), -41 * math.cos(t)) for t in np.linspace(.10, math.pi - .1, 15)], 5, land, at=(50, 44, 0), turn=20, tilt=20, curve=False)


def mail(s):                                                 # an envelope, sealed with a button
    s.fill(cushion(0, 18, 108, 92, 7), 5.4, "white", z=0, edge="orange", er=5.4); s.fill([(8, 21), (100, 21), (56, 62), (52, 62), (8, 21)], 5.2, "yellow", z=8, ez=1.5, edge="orange", er=4.8); s.button(54, 57, 11.5, "red", z=17)


def photos(s):                                               # two hills and the sun
    s.fill(cushion(4, 12, 104, 96, 4), 5.4, "sky", z=0); s.ring(74, 37, 9.6, 4.8, "yellow", z=7); s.stem([(73, 37, 9), (75, 37, 9)], 5.2, "orange")
    for x, y, R, n, c, z in ((39, 92, 31, 4, "green", 7), (76, 94, 25, 3, "lime", 11)):
        for i in range(n): q = R - i * 8; s.stem([(x + q * math.cos(t), y - q * .98 * math.sin(t), z + i * .5) for t in np.linspace(.05, math.pi - .05, 40)], 5, c)
    s.twist(smooth_round(cushion(0, 8, 108, 100, 7), 7), 5.4, ("red", "orange"), z=16, closed=True)


def calendar(s):                                             # the ninth
    s.fill(cushion(6, 14, 102, 106, 9), 5.6, lambda j: "red" if j < 3 else "white", z=0, edge="red", er=5.6); [s.bend([(x, 26), (x - 4, 12), (x, 0), (x + 5, 10), (x + 2, 24)], 3.4, "black", z=[8, 6, 3, 6, 9]) for x in (32, 74)]
    s.bend([(66, 60), (60, 70), (48, 70), (42, 60), (47, 50), (58, 48), (66, 57), (66, 74), (60, 88), (48, 94)], 5, "blue", z=10)


def music(s):                                                # two notes, their heads rolled up
    s.twist([(36, 86), (36, 18)], 4.6, ("purple", "pink"), z=2); s.twist([(95, 74), (95, 6)], 4.6, ("purple", "pink"), z=2); s.twist([(34, 20), (64, 12), (97, 5)], 6, ("purple", "purple", "pink"), z=6); s.spiral(22, 88, 20, 4.8, "purple", z=6, sy=.84, out=-50); s.spiral(81, 77, 20, 4.8, "purple", z=6, sy=.84, out=-50)


def weather(s):                                              # the sun behind a cloud
    for i in range(10): t = 2 * math.pi * i / 10 + .1; s.stem([(44 + q * math.cos(t), 42 + q * math.sin(t), -2) for q in (28, 46)], 4.8, "orange", ends=(0, 2 if i in (6, 9) else 1))
    s.spiral(44, 42, 31, 5.4, "yellow", z=3, up=3); [s.spiral(x, y, r, 5, c, z=z, up=2, out=90) for x, y, r, z, c in ((92, 83, 18, 9, "#8CCBF2"), (42, 84, 17, 9, "#8CCBF2"), (68, 74, 27, 12, "white"))]; s.stem([(44, 95, 3), (92, 95, 3)], 5.6, "sky")


def settings(s):                                             # a cogwheel, each tooth a stem bent double
    for i in range(8): t = 360 * i / 8; s.stem(np.c_[tilted([(54 + a, 54 - b) for a, b in ((-6.4, 32), (-6.4, 46), (-4, 48), (4, 48), (6.4, 46), (6.4, 32))], t, (54, 54)), np.zeros(6)], 5.6, "blue"); s.stem(np.c_[tilted([(54, 22), (54, 12)], t, (54, 54)), [1, 1]], 5, "blue")
    s.ring(54, 54, 35, 5.8, "blue", z=2); s.ring(54, 54, 26, 5.6, "teal", z=2); s.ring(54, 54, 17, 5.4, "teal", z=2); s.button(54, 54, 14, "yellow", z=8)


def coffee(s):                                               # a cup, still hot
    s.twist([(74, 56), (97, 52), (104, 68), (94, 84), (70, 87)], 4.8, ("orange", "orange"), z=0); s.coil([(36, -28), (36, -10), (34, 10), (29, 26), (18, 30)], 5.6, lambda j, P: "white" if j in (2, 3) else "orange", at=(43, 74, 0), tilt=20, seam=0); s.spiral(43, 49, 31, 3.9, "brown", z=9, sy=.36, out=0)
    for x in (31, 53): s.bend([(x, 38), (x - 7, 26), (x + 5, 14), (x - 2, 0)], 4.4, "white", z=8, ends=(1, 2 if x == 53 else 1))


def pets(s):                                                 # a cat, whiskers of bare wire
    for z in (-1, 1): s.fill([(54 + z * u, v) for u, v in smooth([(4, 34), (20, 14), (31, 4), (39, 6), (44, 24), (46, 50), (4, 34)], 8)], 5, "pink", z=-5, edge="orange", er=6.2, inset=8)
    [s.ring(54, 60, q, 6.2, "orange", z=1 + i * 1.3, sy=.88) for i, q in enumerate((41.5, 32, 22.5, 13, 4))]
    for z in (-1, 1): s.spiral(54 + z * 10.5, 76, 13.5, 4.4, "white", z=11, sy=.84, out=90 - z * 90); s.wood(54 + z * 20, 53, 7, "black", z=12, hole=False); [s.rod([(54 + z * 24, 74 + v * 5, 14), (54 + z * 52, 69 + v * 11, 12)], 1., "steel", wet=1.4, vary=0) for v in (0, 1)]
    s.wood(54, 68, 5.6, "pink", z=17, hole=False)


def maps(s):                                                 # a pin in a meadow
    s.spiral(54, 98, 42, 5, "green", z=-8, sy=.32, out=0); a = np.linspace(.70 * math.pi, 2.30 * math.pi, 50); s.fill(np.r_[np.c_[54 + 36 * np.cos(a), 36 + 36 * np.sin(a)], [(54, 100), (54 + 36 * math.cos(a[0]), 36 + 36 * math.sin(a[0]))]], 5.4, "red", z=4, up=3, edge="red", er=5.8); s.ring(54, 36, 13.5, 4.6, "white", z=13); s.button(54, 36, 10, "yellow", z=12)


def clock(s):                                                # an alarm clock, from the front
    for z in (-1, 1): s.stem([(54 + z * 22, 88, -4), (54 + z * 32, 104, -4)], 5.4, "orange"); q = (54 + z * 29, 20); s.stem([(54 + z * 20, 36, -6), (*q, -6)], 4, "orange"); [s.stem([(*e, -2) for e in tilted([(q[0] + v * math.cos(t), q[1] + 6 - v * math.sin(t)) for t in np.linspace(0, math.pi, 30)], z * 38, q)], 5, "yellow") for v in (16, 8, .5)]
    s.rolls(54, 62, 33, 5, "white", z=0); s.ring(54, 62, 35, 6.4, "teal", z=3); s.stem([(54, 62, 9), (54, 40, 9)], 4, "black"); s.stem([(54, 62, 9), (69, 70, 9)], 4, "black"); s.wood(54, 62, 5.4, "red", z=13, hole=False)


def video(s):                                                # a clapper, a little open
    s.fill(cushion(4, 46, 104, 102, 6), 5.4, "navy", z=0, edge="navy", er=5.6); s.twist([(9, 45), (100, 45)], 5.6, ("yellow", "red"), z=6, turn=3); s.twist([(9, 34), (98, 8)], 5.6, ("yellow", "red"), z=6, turn=3); s.wood(9, 40, 6.4, "wood", z=16); s.fill([(42, 60), (68, 76), (42, 92), (42, 60)], 4.6, "white", z=8, inset=2, edge="white", er=4)


def files(s):                                                # a folder, two sheets look out
    s.fill([(4, 24), (6, 14), (38, 14), (46, 24), (102, 24), (104, 30), (104, 90), (4, 90), (4, 24)], 5.2, "orange", z=-6, edge="orange", er=5.4); s.fill(tilted(cushion(20, 6, 74, 60, 3), -6, (50, 40)), 5, "white", z=-1, lean=-6, edge="sky", er=4.4); s.fill(tilted(cushion(38, 12, 92, 66, 3), 5, (60, 40)), 5, "pink", z=2, lean=5)
    s.fill(cushion(2, 44, 106, 102, 8), 5.6, "yellow", z=9, edge="yellow", er=5.8); s.button(54, 72, 11, "blue", z=17)


def store(s):                                                # a market stall from the front
    [s.stem([(x, 30, -4), (x, 100, -4)], 4.8, "brown") for x in (10, 98)]; [s.wood(x, 71, 8, c, z=-2, hole=False) for x, c in ((25, "red"), (41, "lime"), (57, "red"), (73, "orange"), (88, "red"))]; s.fill(cushion(2, 76, 106, 104, 5), 5.2, "teal", z=2, edge="teal", er=5.4)
    for i in range(6): x = 9 + 18 * i; s.stem([(*e, 8) for e in smooth([(x - 4.4, 8), (x - 4.6, 34), (x, 41), (x + 4.6, 34), (x + 4.4, 8)], 8)], 5, "white" if i % 2 else "red")
    s.stem([(4, 7, 11), (104, 7, 11)], 5.6, "red")


def notes(s):                                                # a pencil lying on the table, and what it wrote
    t = lambda q, z: np.c_[tilted(q, -48, (54, 48)), np.full(len(q), float(z))]; s.bend([(6, 103), (18, 95), (28, 104), (42, 96), (54, 104), (70, 98)], 4, "blue", z=-6)
    for v, c, z in ((-9, "orange", 2), (9, "orange", 2), (0, "yellow", 5)): s.stem(t([(20, 48 + v), (86, 48 + v)], z), 5.8, c, ends=(0, 0)); s.stem(t([(20, 48 + v), (-2, 48 + v * .15)], z), [5.4, 3.4], "#EDBE86", ends=(0, 1))
    s.stem(t([(2, 48), (-9, 48)], 6), [4.8, 2.6], "black"); [s.stem(t([(u, 35.5), (u, 60.5)], 5), 5, c) for u, c in ((88, "gray"), (97, "pink"), (105, "pink"))]


def calculator(s):                                           # an abacus with a bow for its frame
    for y, h, B_ in ((46, 32, ((34, "red"), (50, "red"), (74, "yellow"))), (66, 38, ((24, "yellow"), (54, "lime"), (70, "lime"), (86, "lime"))), (86, 38, ((23, "sky"), (39, "sky"), (55, "sky"), (85, "red")))): s.stem([(54 - h, y, 0), (54 + h, y, 0)], 2.8, "white"); [s.wood(x, y, 8, c, z=3, hole=False) for x, c in B_]
    s.twist([(10, 98), (10, 52), (16, 28), (32, 12), (54, 6), (76, 12), (92, 28), (98, 52), (98, 98)], 5, ("purple", "pink"), z=2); s.stem([(4, 102, 4), (104, 102, 4)], 6.2, "purple")


def games(s):                                                # a joystick, from a little above
    at = (54, 84, 0); k = dict(tilt=25); s.coil([(41, -8), (43, 2), (43, 12)], 5.6, "blue", at=at, seam=0, **k); s.face(at, -9, 40, 5, "blue", **k); s.face(at, -12, 14, 4.6, "yellow", **k); m = frame(0, 25) @ V(0, -14, 0) + V(*at); s.twist([(54, m[1] + 1), (54, 26)], 4.4, ("yellow", "orange"), z=m[2] + 2); s.wood(54, 18, 17, "red", z=20, hole=False); s.button(82, 77, 8, "lime", z=22, sy=.46)


def health(s):                                               # a heart that has been looked after: a plaster on it
    s.nest(heart_(54, 56, 50), 6, "red", 5, up=5); t = lambda q, z: np.c_[tilted(q, -32, (54, 52)), np.full(len(q), float(z))]
    for v, a, z in ((-8.6, 27, 13), (8.6, 27, 13), (0, 30, 14)): s.stem(t([(54 - a, 52 + v), (54 + a, 52 + v)], z), 5.6, "#EDB184")
    for u in (-7.5, 0, 7.5): s.stem(t([(54 + u, 43), (54 + u, 61)], 19), 4.8, "#FBE3C8")
    [s.wood(*t([(54 + u, 52 + v)], 0)[0][:2], 1.9, "brown", z=20, hole=False) for u in (-21, 21) for v in (-5, 5)]


def contacts(s):                                             # three hand in hand
    for x, c in ((18, "purple"), (54, "orange"), (90, "teal")):
        s.bend([(x - 9, 102), (x - 6, 80), (x, 64), (x + 6, 80), (x + 9, 102)], 5.6, c, z=0); s.stem([(x, 34, 1), (x, 68, 1)], 6.6, c); s.bend([(x - (18 if x > 18 else 14), 62), (x - 9, 52), (x, 42), (x + 9, 52), (x + (18 if x < 90 else 14), 62)], 4.8, c, z=2); s.wood(x, 19, 13, "wood", z=6, hole=False)


def wallet(s):                                               # a purse that snaps shut, from the front
    q = smooth([(20, 34), (6, 60), (8, 86), (28, 102), (54, 105), (80, 102), (100, 86), (102, 60), (88, 34)], 8); s.fill(np.r_[q, q[:1]], 5.6, "green", z=0, up=5, edge="green", er=5.8); s.twist([(14, 42), (24, 28), (54, 23), (84, 28), (94, 42)], 5.4, ("yellow", "orange"), z=10); s.stem([(47, 20, 12), (44, 9, 14)], 4, "yellow"); s.stem([(61, 20, 12), (64, 9, 14)], 4, "yellow"); s.wood(46, 8, 7.6, "red", z=16, hole=False); s.wood(62, 8, 7.6, "red", z=19, hole=False); s.button(54, 68, 12, "yellow", z=14)


def bank(s):                                                 # a savings jar, a coin over its slot
    at = (54, 74, 0); k = dict(tilt=20); s.coil([(24, -32), (36, -22), (41, -6), (40, 12), (32, 26)], 5.6, lambda j, P: "white" if j in (3, 4) else "pink", at=at, seam=0, **k); s.face(at, -33, 24, 5, "pink", **k); m = frame(0, 20) @ V(0, -35, 0) + V(*at); s.stem([(40, m[1], m[2] + 6), (68, m[1], m[2] + 6)], 3.4, "black"); s.rolls(54, m[1] - 15, 18, 4.8, lambda i: "yellow" if i < 1 else "orange", z=m[2] + 8)


def shopping(s):                                             # a bag with a flower, from the front
    s.twist([(34, 34), (36, 12), (54, 3), (72, 12), (74, 34)], 4.6, ("pink", "purple"), z=6); s.fill([(12, 34), (96, 34), (104, 102), (4, 102), (12, 34)], 5.6, "lime", z=0, edge="green", er=5.8)
    for i in range(6): t = 2 * math.pi * i / 6; a, b = (np.array([54 + q * math.cos(t), 70 + q * math.sin(t)]) for q in (6, 20)); n = np.array([-math.sin(t), math.cos(t)]) * 7; s.bend([a, (a + b) / 2 + n, b, (a + b) / 2 - n, a], 4.4, "pink", z=11)
    s.button(54, 70, 9.5, "yellow", z=17)


def food(s):                                                 # a burger
    at = (54, 60, 0); k = dict(tilt=14, seam=0); w = lambda R, y, h, n: np.array([(R * math.cos(t), y + h * math.sin(n * t), R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 220)[:-1]]) @ frame(0, 14).T + V(*at); bun = "#E8912C"
    s.coil([(43, 27), (41, 36), (26, 41)], 6, bun, at=at, **k); s.coil([(42, 13), (42, 20)], 6.4, "brown", at=at, **k); s.stem(w(43, 9, 2.6, 5), 4.2, "yellow", closed=True); s.coil([(42, 3), (42, 4)], 5, "red", at=at, **k); s.stem(w(45, -4, 3, 13), 5, "green", closed=True); s.coil([(3, -44), (18, -42), (34, -34), (43, -20), (43, -11)], 6, bun, at=at, **k)
    for x, y in ((36, 24), (54, 18), (72, 25), (46, 35), (64, 36), (28, 38), (81, 38)): s.wood(x, y, 3.4, "white", hole=False)


def flights(s):                                              # a small plane, straight from above
    t = lambda q: tilted(q, 42, (54, 54)); L = lambda q, z: np.c_[t(q), np.full(len(q), float(z))]
    for z in (-1, 1): s.fill(t([(54, 34), (54 + z * 50, 42), (54 + z * 52, 54), (54 + z * 46, 58), (54, 58), (54, 34)]), 5.2, "red", z=-3, lean=42, edge="red", er=5.4); s.fill(t([(54, 88), (54 + z * 22, 94), (54 + z * 22, 103), (54, 103), (54, 88)]), 4.6, "red", z=-3, lean=42, edge="red", er=4.8)
    s.stem(L([(34, 7), (74, 7)], -1), 3.8, "black"); [s.stem(L([(54 + v * 1.0, 14), (54 + v * 1.1, 60), (54 + v * .3, 104)], z), 6, c) for v, z, c in ((-8, 3, "white"), (8, 3, "white"), (0, 7, "blue"))]; q = t([(54, 7)])[0]; s.wood(*q, 7, "yellow", z=8, hole=False); q = t([(54, 40)])[0]; s.button(*q, 8, "sky", z=15, holes=2, turn=42)


def travel(s):                                               # a suitcase from the front
    s.twist([(36, 26), (38, 10), (54, 6), (70, 10), (72, 26)], 4.8, ("orange", "yellow"), z=-2); s.fill(cushion(2, 24, 106, 98, 11), 5.6, "teal", z=0, edge="teal", er=6)
    for x in (28, 80): s.stem([(x, 27, 9), (x, 95, 9)], 5.6, "orange"); s.button(x, 56, 9.5, "yellow", z=15)
    [s.stem([(x, 101, -2), (x + 6, 101, -2)], 5, "black") for x in (18, 84)]


def car(s):                                                  # from the side
    s.fill([(22, 50), (32, 22), (40, 18), (68, 18), (76, 24), (88, 50), (22, 50)], 5.2, "sky", z=-2, edge="red", er=6); s.stem([(56, 22, 5), (56, 48, 5)], 5, "red"); s.fill([(2, 56), (6, 46), (96, 46), (106, 56), (106, 80), (2, 80), (2, 56)], 5.6, "red", z=4, edge="red", er=6); s.wood(101, 58, 5, "yellow", z=14, hole=False); s.wood(6, 58, 4, "orange", z=13, hole=False)
    for x in (28, 80): s.rolls(x, 84, 18, 5.4, "black", z=12); s.button(x, 84, 9, "yellow", z=18)


def train(s):                                                # a steam engine from the side
    s.rolls(38, 6, 15, 4.6, "sky", z=-4); s.rolls(56, -2, 10, 4.4, "sky", z=-6); s.stem([(24, 48, 0), (24, 30, 0)], 6.4, "black"); s.stem([(16, 27, 1), (32, 27, 1)], 4.8, "black"); s.fill(cushion(8, 44, 72, 78, 9), 5.4, lambda j: "yellow" if j in (2, 5) else "green", z=0, lean=90, up=5, edge="green", er=5.4); s.wood(50, 40, 6, "yellow", z=0, hole=False)
    s.fill(cushion(62, 22, 100, 80, 3), 5.4, "red", z=5, edge="red", er=5.6); s.fill(cushion(72, 32, 92, 50, 2), 4.6, "sky", z=13, inset=3); s.stem([(56, 19, 9), (106, 19, 9)], 5.6, "blue"); s.stem([(2, 82, 3), (104, 82, 3)], 5, "blue")
    for x, r, c in ((18, 11.5, "yellow"), (43, 11.5, "yellow"), (80, 17, "yellow")): s.ring(x, 101 - r, r - 4.4, 4.6, c, z=11); s.button(x, 101 - r, r * .52, "red", z=13)


def fitness(s):                                              # a dumbbell from the side: its discs are seen from the edge
    t = lambda q, z=0: np.c_[tilted(q, -32, (54, 54)), np.full(len(q), float(z))]; s.stem(t([(-4, 54), (112, 54)]), 5, "gray", ends=(2, 2)); s.twist(t([(30, 54), (78, 54)])[:, :2], 5, ("yellow", "orange"), z=3)
    for x, h, c in ((26, 31, "blue"), (15, 25, "blue"), (4, 16, "teal")): [s.stem(t([(54 + z * (54 - x), 54 - h), (54 + z * (54 - x), 54 + h)], 6), 6.4, c) for z in (-1, 1)]


def news(s):                                                 # a folded front page, a second sheet behind it
    s.fill(tilted(cushion(16, 4, 100, 96, 3), 9, (54, 54)), 5.2, "#A9DDF7", z=-8, lean=9, edge="sky", er=5); s.fill(cushion(6, 10, 94, 104, 4), 5.4, "white", z=0, edge="blue", er=5)
    s.stem([(19, 26, 9), (81, 26, 9)], 6, "black"); s.stem([(19, 39, 9), (62, 39, 9)], 4, "black"); s.fill(cushion(16, 50, 50, 78, 2), 4.6, "orange", z=8, inset=3); s.ring(33, 64, 6.4, 3.6, "yellow", z=13); s.stem([(32.6, 64, 13), (33.4, 64, 13)], 4, "yellow")
    [s.stem([(x, 54, 9), (x, 90, 9)], 2.5, "black") for x in (60, 70, 80)]; s.stem([(19, 89, 9), (48, 89, 9)], 2.5, "black")


def books(s):                                                # three backs on a board
    for x, y, a, c, e in ((18, 14, 0, "red", "yellow"), (45, 4, 0, "blue", "white"), (80, 14, 13, "yellow", "red")):
        m = (x, 54); f_ = lambda q, z: np.c_[tilted(q, a, (x, 96)), np.full(len(q), float(z))]; [s.stem(f_([(x + v, y), (x + v, 92)], z), 5.8, c) for v, z in ((-9, 0), (9, 0), (0, 3))]; [s.stem(f_([(x - 11, h), (x + 11, h)], 8), 3.8, e) for h in (y + 13, 78)]
    s.stem([(0, 101, 2), (108, 101, 2)], 6, "brown")


def recorder(s):                                             # a microphone, held up
    at = (54, 54, 0); k = dict(turn=38, tilt=12, seam=0); s.coil([(3, -58), (16, -54), (23, -42), (23, -30), (17, -20)], 5, "teal", at=at, **k); s.coil([(18, -14), (18, -13)], 5.6, "yellow", at=at, **k); s.coil([(15, -5), (13, 20), (10, 44), (9, 54)], 5.2, "purple", at=at, **k); m = frame(38, 12) @ V(0, 10, 15) + V(*at); s.button(m[0], m[1], 7.6, "red", z=m[2] + 4)


def podcasts(s):                                             # headphones from the front: the pads are seen from the edge
    s.twist([(17, 62), (15, 38), (28, 14), (54, 5), (80, 14), (93, 38), (91, 62)], 5.6, ("orange", "yellow"), z=0)
    for z in (-1, 1):
        for d, h, c, u in ((24, 19, "black", 4), (34, 22, "purple", 6), (43, 16, "purple", 4), (50, 9, "purple", 1)): s.stem([(54 + z * d, 76 - h, u), (54 + z * (d + 1), 76, u + 1), (54 + z * d, 76 + h, u)], 6, c)


def radio(s):                                                # an old set with a round top, from the front
    s.stem([(80, 20, -6), (98, -4, -6)], 2.8, "gray"); s.wood(99, -6, 5, "red", z=-3, hole=False); q = np.r_[[(8, 100), (8, 50)], smooth([(8, 50), (20, 22), (54, 10), (88, 22), (100, 50)], 8), [(100, 100), (8, 100)]]; s.fill(q, 5.6, "red", z=0, edge="orange", er=6); s.rolls(54, 48, 25, 4.8, lambda i: "yellow" if i < 2 else "orange", z=9); [s.button(x, 85, 8.6, "white", z=12) for x in (30, 78)]; s.stem([(48, 85, 9), (60, 85, 9)], 4, "yellow"); [s.stem([(x, 105, -2), (x + 6, 105, -2)], 5, "brown") for x in (20, 82)]


def tv(s):                                                   # a set on two legs, a test picture
    for z in (-1, 1): s.stem([(54 + z * 4, 24, -6), (54 + z * 24, 0, -6)], 3.2, "gray", ends=(0, 2)); s.stem([(54 + z * 26, 88, -4), (54 + z * 34, 107, -4)], 5, "brown")
    s.fill(cushion(0, 22, 108, 92, 12), 5.6, "orange", z=0, edge="orange", er=6.4); [s.stem([(17 + i * 9.6, 36, 10), (17 + i * 9.6, 78, 10)], 5.4, c) for i, c in enumerate(("white", "yellow", "teal", "green", "pink", "blue", "navy"))]; [s.wood(93, y, 6, c, z=12, hole=False) for y, c in ((44, "white"), (62, "red"))]


def translate(s):                                            # one thing, two words
    s.ring(72, 72, 29, 5.4, "pink", z=0); s.rolls(72, 72, 26, 5.2, "pink", z=0); s.ring(36, 36, 31, 5.4, "blue", z=9); s.rolls(36, 36, 28, 5.2, "blue", z=9)
    for d in ([(23, 53), (36, 19), (49, 53)], [(28, 43), (44, 43)]): s.stem([(*e, 17) for e in d], 4.2, "white")
    for d in ([(76, 52), (79, 58)], [(60, 65), (95, 65)], [(88, 66), (80, 80), (62, 93)], [(68, 67), (77, 81), (95, 93)]): s.stem([(*e, 10 if d[0] != (76, 52) else 11) for e in d], 3.9, "white")


def school(s):                                               # a graduate's cap, from a little above
    s.coil([(27, -8), (28, 6), (28, 20)], 5.4, "navy", at=(54, 62, -20), tilt=27, seam=0); s.fill([(54, 8), (108, 36), (54, 64), (0, 36), (54, 8)], 5.2, "blue", z=0, edge="navy", er=5.6, inset=7); s.bend([(54, 36), (76, 42), (92, 50), (95, 62), (95, 74)], 4, "yellow", z=[11, 12, 12, 9, 6]); s.button(54, 36, 9.5, "yellow", z=18, sy=.46)
    [s.stem([(95, 76, 6), (95 + v, 102, 6)], 3.6, "yellow") for v in (-7, 0, 7)]; s.wood(95, 76, 5.4, "red", z=9, hole=False)


def drawing(s):                                              # a palette and a brush, from above
    q = smooth([(4, 50), (14, 22), (46, 8), (84, 14), (104, 40), (100, 72), (78, 82), (66, 76), (58, 82), (54, 96), (34, 100), (12, 84), (4, 50)], 8); s.fill(q, 5.4, "#E2A862", z=0, lean=90, edge="#C98744", er=5.6)
    [s.rolls(x, y, 12.5, 4.8, c, z=8, up=2) for x, y, c in ((28, 38, "red"), (55, 28, "yellow"), (82, 40, "green"), (26, 68, "blue"))]; s.stem([(60, 64, 13), (98, 104, 13)], 4.6, "purple"); s.stem([(54, 57.5, 13), (61, 65, 13)], 4.8, "gray"); s.stem([(44, 47, 12), (53, 56.5, 13)], [3, 5.6], "pink")


def recipes(s):                                              # an egg in the pan, from above
    s.twist(tilted([(90, 42), (126, 42)], 45, (42, 42)), 5.6, ("orange", "red"), z=2); s.rolls(42, 42, 35, 5.4, "gray", z=-2); s.ring(42, 42, 38, 6.4, "black", z=3); s.nest(smooth([(20, 40), (26, 22), (44, 18), (58, 28), (66, 44), (56, 60), (40, 58), (26, 60), (20, 40)], 8), 5, "white", 4, z=5, up=1); s.rolls(43, 40, 12.5, 4.8, "yellow", z=11, up=3)


def tickets(s):                                              # a ticket with two bites
    a = np.linspace(-math.pi / 2, math.pi / 2, 12); q = np.r_[[(0, 24), (108, 24)], np.c_[108 - 11 * np.cos(a), 54 + 11 * np.sin(a)], [(108, 84), (0, 84)], np.c_[11 * np.cos(a[::-1]), 54 + 11 * np.sin(a[::-1])], [(0, 24)]]; t = lambda q: tilted(q, -20, (54, 54)); s.fill(t(q), 5.4, "purple", z=0, lean=-20, edge="yellow", er=5.6, inset=9); s.ring(54, 54, 15, 5, "yellow", z=9); s.button(54, 54, 9, "red", z=10); [s.stem(np.c_[t([(x, 34), (x, 74)]), [9, 9]], 3.6, "white") for x in (28, 80)]


def flashlight(s):                                           # from the side, its light goes out in front
    t = lambda q, z=0: np.c_[tilted(q, -34, (54, 54)), np.full(len(q), float(z))]
    for v, z, c in ((-10, 0, "purple"), (10, 0, "purple"), (0, 4, "purple")): s.stem(t([(-8, 54 + v), (48, 54 + v)], z), 6.2, c)
    [s.stem(t([(x, 54 - h), (x, 54 + h)], 5), 5.6, c) for x, h, c in ((-10, 9, "teal"), (48, 12, "teal"), (57, 17, "orange"), (66, 22, "orange"))]; s.wood(*tilted([(26, 54)], -34, (54, 54))[0], 6.4, "red", z=13, hole=False); [s.stem(t([(80, 54 + v), (104 + (3 if v == 0 else 0), 54 + v * 1.7)]), 5, "yellow") for v in (-18, 0, 18)]


def compass(s):                                              # from above
    s.ring(54, 9, 8, 4, "gray", z=-4); s.rolls(54, 62, 36, 5.2, "white", z=0); s.ring(54, 62, 39, 6.6, "teal", z=3); t = lambda q: tilted(q, 38, (54, 62)); s.stem(np.c_[t([(54, 62), (54, 32)]), [10, 10]], [7.4, 3.2], "red"); s.stem(np.c_[t([(54, 62), (54, 92)]), [10, 10]], [7.4, 3.2], "blue"); s.wood(54, 62, 6, "yellow", z=16, hole=False)


def scanner(s):                                              # four corners, bars, the red line
    for x in (-1, 1):
        for y in (-1, 1): s.stem([(54 + x * 26, 54 + y * 48, 0), (54 + x * 44, 54 + y * 48, 0), (54 + x * 48, 54 + y * 44, 0), (54 + x * 48, 54 + y * 26, 0)], 5.6, "blue")
    [s.stem([(x, 26, 0), (x, 82, 0)], r, "black") for x, r in ((23, 5.8), (37, 3.6), (49, 5.8), (62, 3.6), (73, 3.6), (86, 5.8))]; s.stem([(6, 54, 10), (102, 54, 10)], 4.8, "red")


def passwords(s):                                            # a key, a bead on a loop
    t = lambda q: tilted(q, 45, (54, 54)); s.twist(t([(30 + 21 * math.cos(a), 54 + 21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]), 5.4, ("yellow", "orange"), z=2, closed=True)
    for u in (102, 88): s.stem(np.c_[t([(u, 56), (u, 74)]), [0, 0]], 5.6, "yellow")
    s.twist(t([(53, 54), (108, 54)]), 5, ("yellow", "yellow"), z=2); q = t([(8, 54)])[0]; s.bend([(q[0] + 6, q[1] + 2), (q[0] - 8, q[1] + 18), (q[0] - 4, q[1] + 34)], 3.2, "teal", z=8); s.wood(q[0] - 4, q[1] + 42, 9, "red", z=8, hole=False)


def security(s):                                             # a padlock from the front
    s.twist([(28, 54), (28, 28), (38, 11), (54, 6), (70, 11), (80, 28), (80, 54)], 5.6, ("gray", "white"), z=-3); s.fill(cushion(8, 48, 100, 106, 14), 5.6, "blue", z=0, up=3, edge="blue", er=6); s.ring(54, 77, 14, 4.8, "yellow", z=10); s.button(54, 77, 10.5, "yellow", z=11, holes=1 + 1)


def assistant(s):                                            # a bell, seen from a little below
    at = (54, 60, 0); k = dict(tilt=-16); s.face(at, 34, 34, 5, "navy", **k); s.coil([(6, -36), (18, -32), (25, -18), (28, 4), (34, 22), (42, 34)], 5.4, lambda j, P: "yellow" if j < 9 else "orange", at=at, seam=0, **k); m = frame(0, -16) @ V(0, 38, 0) + V(*at); s.wood(54, m[1] + 2, 9, "red", z=m[2] + 6, hole=False)
    for z in (-1, 1): s.bend([(54, 20), (54 + z * 16, 4), (54 + z * 32, 6), (54 + z * 30, 22), (54, 22)], 5, "purple", z=22)
    s.wood(54, 20, 6.4, "pink", z=27, hole=False)


def search(s):                                               # a magnifying glass; its lens is one pale stem, rolled
    s.twist([(70, 70), (100, 100)], 6, ("yellow", "orange"), z=0, ends=(1, 2)); s.rolls(42, 42, 33, 5.2, "#A9DDF7", z=-2, up=4); s.ring(42, 42, 36, 6.8, "purple", z=3); s.stem([(24, 36, 9), (30, 26, 9), (40, 21, 9)], 4, "white")


def downloads(s):                                            # a parcel comes down, from the front
    [s.stem([(54 + z * u, 44, -2), (54 + z * v, 80, -2)], 2.4, "white") for z in (-1, 1) for u, v in ((44, 16), (15, 6))]; s.arcs(54, 46, 47, 5, 5.8, lambda i: ("pink", "yellow", "teal", "yellow", "pink")[i], z=0); s.stem([(54, 40, 3), (54, 44, 3)], 5.8, "pink"); s.fill(cushion(32, 74, 76, 108, 3), 5, "brown", z=3, edge="brown", er=5.2); s.stem([(54, 77, 11), (54, 105, 11)], 4.6, "red"); s.wood(54, 90, 6, "yellow", z=17, hole=False)


def cloud(s):                                                # a cloud, a cord to pull
    s.twist([(76, 74), (76, 98)], 3.8, ("yellow", "orange"), z=-2); s.wood(76, 103, 7.6, "red", z=2, hole=False); s.stem([(22, 74, 2), (88, 74, 2)], 6.4, "sky"); [s.spiral(x, y, r, 5.4, c, z=z, up=2, out=90) for x, y, r, z, c in ((19, 60, 20, 5, "sky"), (90, 58, 21, 5, "sky"), (70, 38, 25, 7, "#A9DDF7"), (42, 46, 33, 10, "white"))]


def home(s):                                                 # a house from the front
    s.spiral(92, 6, 11, 4.4, "sky", z=-6, out=140); s.stem([(82, 18, -4), (82, 42, -4)], 6.6, "orange"); s.fill(cushion(14, 48, 94, 105, 3), 5.4, "yellow", z=0, edge="yellow", er=5.4); s.fill([(54, 6), (108, 56), (0, 56), (54, 6)], 5.4, "red", z=6, edge="red", er=6, inset=8); s.fill(cushion(26, 68, 50, 106, 2), 4.8, "blue", z=8, lean=90, inset=4); s.wood(45, 88, 3.6, "yellow", z=14, hole=False); s.ring(74, 80, 9.5, 4.2, "white", z=8); s.stem([(73, 80, 8), (75, 80, 8)], 5.6, "sky")


def people(s):                                               # two friends from the front
    for x, c, z in ((30, "teal", 0), (78, "orange", 0)): q = smooth([(x, 34), (x + 17, 42), (x + 24, 72), (x + 26, 104), (x - 26, 104), (x - 24, 72), (x - 17, 42), (x, 34)], 6); s.fill(q, 5.4, c, z=z, up=4, edge=c, er=5.8); s.wood(x, 20, 17, "wood", z=6, hole=False)
    s.bend([(20, 58), (40, 66), (62, 60), (84, 52)], 5.4, "teal", z=[10, 12, 12, 11]); s.bend([(88, 72), (68, 80), (48, 78), (26, 74)], 5.4, "orange", z=[10, 12, 12, 11])


def plants(s):                                               # a cactus in its pot
    at = (54, 88, 0); k = dict(tilt=20); s.coil([(25, -14), (24, 0), (18, 18)], 5.4, "orange", at=at, seam=0, **k); s.coil([(28, -16), (28, -15)], 6, "red", at=at, **k); s.face(at, -15, 24, 5, "brown", **k)
    for z, y, h in ((-1, 52, 22), (1, 40, 12)): s.bend([(54 + z * 12, y), (54 + z * 32, y - 1), (54 + z * 34, y - 8), (54 + z * 34, h)], 7.4, "green", z=12)
    for v, z in ((-11, 14), (11, 14), (0, 18)): s.stem([(54 + v, 72, z), (54 + v, 14 + abs(v) * .5, z)], 7, "green")
    for i in range(5): t = 2 * math.pi * i / 5 - .3; s.stem([(54 + 5 * math.cos(t), 8 + 5 * math.sin(t), 24), (54 + 13 * math.cos(t), 8 + 13 * math.sin(t), 24)], 4.6, "pink")
    s.button(54, 8, 6.4, "yellow", z=29)


def sleep(s):                                                # the moon in a night cap
    for i in range(5):
        P = []
        for t in np.linspace(math.radians(52), math.radians(308), 70): w = math.sin(math.pi * (math.degrees(t) - 40) / 280) ** .7; P.append((56 + (47 - i * 8.4 * w) * math.cos(t) + i * 1.2, 58 + (47 - i * 8.4 * w) * math.sin(t), i * .5))
        s.stem(P, 5.4, "yellow")
    s.fill([(48, 24), (62, -2), (84, 4), (104, 26), (96, 30), (86, 22), (90, 34), (48, 24)], 5, "blue", z=9, edge="blue", er=5.2, inset=5); s.stem([(44, 24, 14), (66, 28, 15), (92, 40, 14)], 6, "white"); s.wood(104, 34, 7.6, "red", z=16, hole=False); [s.wood(x, y, r, "white", z=4, hole=False) for x, y, r in ((82, 62, 5), (98, 78, 3.6))]


def calm(s):                                                 # a lotus from the front
    s.spiral(54, 92, 48, 5, "green", z=-10, sy=.26, out=0)
    for a, L, z, c in ((-72, 50, -4, "purple"), (72, 50, -4, "purple"), (-38, 64, 0, "pink"), (38, 64, 0, "pink"), (0, 74, 5, "#FF8FBE")):
        for q in (0, 1, 2): w, l, h = 18 - 8.4 * q, L - 8.4 * q * 2.1, 90 - 7 * q; u = np.linspace(0, 1, 30); e = np.sin(np.pi * u ** .85) ** .9; s.stem(np.c_[tilted(np.r_[np.c_[54 - w * e, h - l * u], np.c_[54 + w * e, h - l * u][::-1]], a, (54, 92)), np.full(60, z + q * .7)], 5.4, c)
    s.wood(54, 88, 7, "yellow", z=14, hole=False)


def sports(s):                                               # a basketball
    R = 45; at = V(54, 54, 0); M = frame(24, 24); s.coil([(R * math.sin(t), -R * math.cos(t)) for t in np.linspace(.08, math.pi - .08, 17)], 5.2, "orange", at=tuple(at), turn=24, tilt=24, curve=False)
    a = np.linspace(0, 2 * math.pi, 120)[:-1]; o = np.zeros(119); q = R + 3.6
    for P in ([o, q * np.cos(a), q * np.sin(a)], [q * np.cos(a), o, q * np.sin(a)]): s.stem(np.stack(P, -1) @ M.T + at, 3.6, "black", closed=True)
    for z in (-1, 1): w = .62; P = np.stack([z * (w + .30 * np.cos(2 * a)) , np.cos(a) * .72, np.sin(a) * .72], -1); s.stem((P / np.linalg.norm(P, axis=1)[:, None] * q) @ M.T + at, 3.6, "black", closed=True)


def work(s):                                                 # a briefcase from the front
    s.twist([(34, 30), (36, 12), (54, 8), (72, 12), (74, 30)], 5, ("yellow", "orange"), z=-2); s.fill(cushion(2, 28, 106, 102, 9), 5.6, "brown", z=0, edge="brown", er=6); s.bend([(6, 54), (30, 66), (54, 69), (78, 66), (102, 54)], 5.4, "orange", z=10); s.button(54, 68, 12, "yellow", z=17)


def gifts(s):                                                # a round box with a bow
    at = (54, 78, 0); k = dict(tilt=20); s.coil([(36, -14), (36, 22)], 5.6, "purple", at=at, seam=0, curve=False, **k); s.coil([(41, -26), (41, -16)], 5.8, "pink", at=at, seam=0, curve=False, **k); s.face(at, -28, 40, 5.4, "pink", **k); M = frame(0, 20); s.stem([M @ V(0, y, q) + V(*at) for y, q in ((-33, 6), (-33, 44), (-26, 48), (-14, 48), (-10, 43), (22, 43))], 5.8, "yellow")
    for z in (-1, 1): [s.bend([(54, 40), (54 + z * 20 * f_, 40 - 30 * f_), (54 + z * 42 * f_, 40 - 34 * f_), (54 + z * 44 * f_, 40 - 12 * f_), (54, 40)], 5.4, "yellow", z=[34, 34 + q, 32 + q, 34 + q, 36]) for f_, q in ((1, 0), (.55, 2))]
    s.wood(54, 39, 8, "red", z=44, hole=False)


def tasks(s):                                                # done, done, done
    for y, c in ((18, "orange"), (54, "purple"), (90, "pink")): s.fill(cushion(0, y - 16, 33, y + 16, 5), 4.4, "white", z=0, edge="blue", er=4, inset=5.5); s.stem([(9, y - 1, 10), (16, y + 7, 10), (36, y - 13, 10)], 4.6, "green"); s.stem([(50, y, 0), (102, y, 0)], 7, c)


def meetings(s):                                             # a round table and four chairs, seen from a little above
    def chair(x, y, z, c, near):                             # y: its seat; near: it turns its back to us
        s.rolls(x, y, 14, 4.6, c, z=z, sy=.52); [s.stem([(x + u, y + 4, z - 6), (x + u, y + 17, z - 6)], 3.6, "brown") for u in (-9, 9)]; b = y + (6 if near else -5); s.bend([(x - 12, b), (x - 12, b - 18), (x - 8, b - 25), (x + 8, b - 25), (x + 12, b - 18), (x + 12, b)], 4.8, c, z=z + (12 if near else -5)); [s.stem([(x + u, b - 1, z + (10 if near else -6)), (x + u, b - 24, z + (10 if near else -6))], 4, c) for u in (-4, 4)]
    for x in (18, 90): chair(x, 31, -16, "red", False)
    s.stem([(54, 62, -12), (54, 90, -12)], 6, "purple"); s.rolls(54, 92, 19, 4.6, "purple", z=-14, sy=.5); s.rolls(54, 53, 33, 5.2, "teal", z=2, sy=.52); s.ring(54, 53, 34, 5.8, "yellow", z=3, sy=.52); s.button(54, 53, 8, "white", z=9, sy=.52)
    for x in (18, 90): chair(x, 84, 14, "red", True)


def heart_(x, y, r): a = np.linspace(0, 2 * math.pi, 90); return np.c_[x + r * np.sin(a) ** 3, y - r * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job):
    """Laid on a table with room, then into the middle of its picture."""
    s = Wire(seed=1 + sum(map(ord, job)) % 97, pad=27); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.z > -90); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.w - 1 and d < s.h - 1, f"{job}: runs off the table"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Fuzzy Wire", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
