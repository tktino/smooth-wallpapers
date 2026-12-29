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
    def __init__(s, *a, **k): super().__init__(*a, **k); s.fur = np.zeros((s.h, s.w), np.float32)

    def hairs(s, P, D, L, c, lit=1.):
        """Hairs from the places P toward D, as long as L; c: a color for each."""
        n = max(3, int(np.ceil(L.max() * s.k / .8))); t = np.linspace(0, 1, n)[None, :, None]; Q = P[:, None] + D[:, None] * L[:, None, None] * t; Q[..., 1] += .10 * L[:, None] * t[..., 0] ** 2
        X, Y = ((Q[..., i] + s.o) * s.k for i in (0, 1)); X, Y = X.astype(int), Y.astype(int); g = (.66 + .44 * t[..., 0]) * lit; col = c[:, None] * g[..., None] + .035 * t ** 3; nn = np.broadcast_to(D[:, None], Q.shape); ok = (X >= 0) & (Y >= 0) & (X < s.w - 1) & (Y < s.h); X, Y, z, col, nn = X[ok], Y[ok], Q[..., 2][ok], col[ok], nn[ok]
        o = np.argsort(z, kind="stable"); X, Y, z, col, nn = X[o], Y[o], z[o], col[o], nn[o]; i = Y * s.w + X; last = np.full(s.w * s.h, -1); last[i] = np.arange(len(i)); u = last[last >= 0]; u = u[z[u] > s.z.reshape(-1)[i[u]]]; j = i[u]
        s.z.reshape(-1)[j] = z[u]; s.n.reshape(-1, 3)[j] = nn[u]; s.c.reshape(-1, 3)[j] = col[u]; s.wet.reshape(-1)[j] = 0; s.fur.reshape(-1)[j] = 1

    def stem(s, P, r, c, ends=(1, 1), dense=13., closed=False):
        """A stem along points in space. r: a number or a list; c: a color, or what gives one at a length from 0 to 1; ends: 0 bare cut off, 1 round with fur, 2 the wire looks out."""
        P = np.asarray(P, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; P = np.r_[P, P[:1]] if closed else P; d = np.linalg.norm(np.diff(P, axis=0), axis=1); P = P[np.r_[True, d > 1e-6]]; at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; long = at[-1]; m = max(4, int(long / .8)); u = np.linspace(0, long, m + 1); p = np.stack([np.interp(u, at, P[:, i]) for i in range(3)], -1); T = unit(np.gradient(p, axis=0)); R = np.interp(u, np.linspace(0, long, len(r)), r) if isinstance(r, (list, tuple)) else np.full(m + 1, float(r))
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

    def button(s, x, y, r, c, z=None, holes=4):
        """A button, sewn on with nothing: it only lies there."""
        z = s.top(x, y) + 1. if z is None else z; k = s.k; Y, X = np.mgrid[0:s.h, 0:s.w].astype(np.float32); X, Y = X / k - s.o - x, Y / k - s.o - y; d = np.hypot(X, Y); m = (d < r) & (z + 2 > s.z); rim = np.exp(-((d - .84 * r) / (.13 * r)) ** 2) * .16 * r; h = rim - .04 * r + .0 * d; h[d > .92 * r] -= ((d[d > .92 * r] - .92 * r) / (.08 * r)) ** 2 * .1 * r; gy, gx = np.gradient(h, 1 / k); s.z[m] = z + 1.6 + h[m]; s.n[m] = unit(np.stack([-gx[m], -gy[m], np.ones(m.sum())], -1)); s.c[m] = hue(c); s.wet[m] = .9; s.fur[m] = 0
        for i in range(holes): t = 2 * math.pi * (i + .5) / holes; q = np.hypot(X - .30 * r * math.cos(t), Y - .30 * r * math.sin(t)) < .13 * r; s.c[q & m] = hue(c) * .10; s.wet[q & m] = 0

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
def phone(s):                                                # a receiver, its cord a curl
    t = lambda q: tilted(q, -38, (54, 48)); a = np.linspace(-.6, 2 * math.pi * 3.2, 170); x = np.linspace(34, 101, 170); s.stem(np.c_[x + 6 * np.sin(a), 95 + 7.5 * np.cos(a), -4 + 3 * np.sin(a)], 3.4, "yellow", ends=(1, 2))
    s.twist(t([(13, 50), (20, 34), (36, 26), (54, 24), (72, 26), (88, 34), (95, 50)]), 6.6, ("red", "red", "red"), z=2)
    for q, o in ((t([(13, 60)])[0], 250), (t([(95, 60)])[0], 190)): s.spiral(*q, 20.5, 4.7, "red", z=9, out=o); s.button(*q, 8, "white", z=14)


def messages(s):                                             # a balloon for words, three beads in it
    s.bend([(36, 74), (24, 90), (12, 103), (32, 99), (54, 82)], 5.6, "blue", z=-2); s.fill(oval(54, 46, 49, 38), 5.6, "teal", z=0, up=5, edge="blue", er=6)
    for x, c in ((31, "white"), (54, "yellow"), (77, "white")): s.wood(x, 46, 8.4, c, z=11, hole=False)


def camera(s):
    s.stem([(22, 26, -2), (34, 26, -2)], 5.6, "yellow"); s.wood(28, 17, 5.4, "red", z=2, hole=False); s.fill(cushion(38, 12, 74, 40, 8), 5, "purple", z=-3); s.fill(cushion(2, 26, 106, 98, 13), 5.6, "purple", z=0, edge="purple", er=6)
    s.ring(54, 62, 22, 6, "yellow", z=10); s.ring(54, 62, 13, 5, "black", z=9); s.button(54, 62, 9.5, "sky", z=14, holes=2); s.wood(91, 41, 5, "white", z=8, hole=False)


def browser(s):                                              # the globe
    s.bend([(76, -2), (100, 18), (103, 52), (84, 82), (54, 92)], 4.2, "yellow", z=-3); s.spiral(54, 104, 24, 4.6, "yellow", z=-4, sy=.36); s.stem([(54, 92, -3), (54, 102, -3)], 5, "yellow")
    def land(j, P): x, y = P[0] - 50, P[1] - 44; return "green" if (x + 15 + .4 * y) ** 2 / 230 + (y + 17) ** 2 / 170 < 1 or (x + 6 + .5 * (y - 14)) ** 2 / 90 + (y - 15) ** 2 / 260 < 1 or (x - 25 - .3 * y) ** 2 / 100 + (y + 2) ** 2 / 330 < 1 else "blue"
    s.coil([(41 * math.sin(t), -41 * math.cos(t)) for t in np.linspace(.10, math.pi - .1, 15)], 5, land, at=(50, 44, 0), turn=20, tilt=12, curve=False)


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


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job):
    """Laid on a table with room, then into the middle of its picture."""
    s = Wire(seed=1 + sum(map(ord, job)) % 97, pad=27); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.z > -90); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.w - 1 and d < s.h - 1, f"{job}: runs off the table"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Fuzzy Wire", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
