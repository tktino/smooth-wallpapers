"""Cut Gems: things cut from a few large clear stones. Each stone has a flat table, two steps of facets that follow its outline, and a deep back.
The light is followed through every stone: in through the front, from back facet to back facet, and out again. Where two stones meet lies a thin seam of gold."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
import icons

F4 = np.float32; A3 = lambda v: np.asarray(v, float)
unit = lambda v: A3(v) / np.linalg.norm(v)
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], F4)
LIGHT = unit((-.52, .60, .61)).astype(F4)
SEAM = 1.15                                                       # half as wide as the gold between two stones

# each stone: its colors from deep inside to where the light comes out, which is lighter and warmer
STONES = dict(ruby=("#33020F", "#8E0826", "#D5173A", "#FF5A52", "#FFB48E"), sapphire=("#040F3D", "#0E2F93", "#2059D6", "#4F98FF", "#B9DEFF"), emerald=("#012A20", "#046245", "#0D9C62", "#45D27F", "#CBF59A"), amethyst=("#1C0540", "#4D1A93", "#8440D0", "#B87CF5", "#F3C4F2"),
              citrine=("#4F2002", "#B25A04", "#F2A312", "#FFD04A", "#FFF3B0"), aqua=("#06384A", "#0D7793", "#2FB2C8", "#7FE0E2", "#E0FBE6"), smoky=("#120A0A", "#3F2822", "#80594A", "#CDA483", "#FFEBC8"), crystal=("#22364F", "#54708F", "#93AECA", "#D6E5F2", "#FFFFFF"))
STOPS = (0., .24, .50, .78, 1.12)


# ---------------------------------------------------------------- outlines: straight cuts only
def ng(x, y, r, n=8, turn=None, ry=None): t = np.arange(n) * 2 * math.pi / n + (math.pi / n if turn is None else math.radians(turn)); return np.c_[x + r * np.cos(t), y + (ry or r) * np.sin(t)]
def cut(P, c=4.):
    """Every corner cut off a little; c: how much, for all or for each."""
    P = A3(P); n = len(P); c = np.broadcast_to(c, (n,)); out = []
    for i in range(n):
        for q in (P[i - 1], P[(i + 1) % n]): v = q - P[i]; l = np.linalg.norm(v); out.append(P[i] + v / l * min(c[i], l * .46))
    return A3(out)
def bx(x0, y0, x1, y1, c=5.): return cut([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
def turn(P, a, o=(0, 0)): a = math.radians(a); P = A3(P) - o; return P @ A3([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + o
def arc(x, y, r, a, b, n, ry=None): t = np.radians(np.linspace(a, b, n)); return np.c_[x + r * np.cos(t), y + (ry or r) * np.sin(t)]
def band(P, w):
    """A stone that follows a line of places; w: half its width, for all or for each."""
    P = A3(P); w = np.broadcast_to(w, (len(P),)); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]]); m /= np.linalg.norm(m, axis=1)[:, None]; n = np.c_[-m[:, 1], m[:, 0]]; f = np.r_[1, 1 / np.maximum(np.sqrt((1 + (d[:-1] * d[1:]).sum(1)) / 2), .5), 1][:, None] * w[:, None]; return np.vstack([P + n * f, (P - n * f)[::-1]])


def edges(P, X, Y):
    """How far each place is inside an outline (less than 0 outside), and the way in from the nearest side."""
    P = A3(P); q = np.roll(P, -1, 0); best = np.full(X.shape, 1e9, F4); D, gx, gy = (np.zeros(X.shape, F4) for _ in range(3)); on = np.zeros(X.shape, bool); area = np.sum(P[:, 0] * q[:, 1] - q[:, 0] * P[:, 1])
    for (x0, y0), (x1, y1) in zip(P, q):
        ex, ey = x1 - x0, y1 - y0; l = math.hypot(ex, ey)
        if l < 1e-6: continue
        ex, ey = ex / l, ey / l; nx, ny = (-ey, ex) if area > 0 else (ey, -ex); t = np.clip((X - x0) * ex + (Y - y0) * ey, 0, l); s = np.hypot(X - x0 - t * ex, Y - y0 - t * ey); line = (X - x0) * nx + (Y - y0) * ny; key = s - 2e-3 * np.abs(line); w = key < best; best = np.where(w, key, best); D = np.where(w, np.abs(line), D); gx, gy = np.where(w, nx, gx), np.where(w, ny, gy)
        on ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0 if y1 != y0 else 1e-9) + x0)
    return np.where(on, D, -np.maximum(best, 0)).astype(F4), gx.astype(F4), gy.astype(F4)


def keen(P, by=.07):
    """The back is cut a little finer: every long side gets a corner in its middle."""
    P = A3(P); q = np.roll(P, -1, 0); area = np.sum(P[:, 0] * q[:, 1] - q[:, 0] * P[:, 1]); d = q - P; n = np.c_[d[:, 1], -d[:, 0]] * (1 if area > 0 else -1); l = np.linalg.norm(d, axis=1); out = []
    for i in range(len(P)): out += [P[i]] + ([P[i] + d[i] * .5 + n[i] * by] if l[i] > 13 else [])
    return A3(out)


def sky(dx, dy, dz, x, y):
    """What the light comes from: a large window at the upper left, a small warm one low on the right, dim all round."""
    vx, vy, vz = LIGHT[0] * 150 - x, LIGHT[1] * 150 - y, LIGHT[2] * 150; l = np.sqrt(vx * vx + vy * vy + vz * vz); c = (dx * vx + dy * vy + dz * vz) / l; w = dx * .66 - dy * .52 + dz * .54
    return .10 + .13 * np.clip(dz * .6 + dy * .5 + .4, 0, 1) + 1.05 * np.exp(-(1 - c) / .16) + .42 * np.exp(-(1 - c) / .55) + .34 * np.exp(-(1 - w) / .10)


class Stone:
    def __init__(s, P, kind, holes=(), deep=.80, step=(.20, .24), lean=(.95, .42), fine=.07): s.P, s.kind, s.holes, s.deep, s.step, s.lean, s.fine = A3(P), kind, [A3(h) for h in holes], deep, step, lean, fine


def cutter(stones, k=8, size=136):
    """All stones of a thing, seen from the front. A later stone sits in the ones before it."""
    n = size * k; X, Y = np.meshgrid((np.arange(n) + .5) / k - size / 2, size / 2 - (np.arange(n) + .5) / k); X, Y = X.astype(F4), Y.astype(F4); col, alpha = np.zeros((n, n, 3), F4), np.zeros((n, n), F4); gold = np.zeros((n, n), F4); gn = np.zeros((n, n, 2), F4); outs = [edges(s.P, X, Y) for s in stones]
    for i, s in enumerate(stones):
        def shape(P, first):
            D, gx, gy = first if first is not None else edges(P, X, Y)
            for h in s.holes: d, hx_, hy_ = edges(h, X, Y); d = -d; w = d < D; D, gx, gy = np.where(w, d, D), np.where(w, -hx_, gx), np.where(w, -hy_, gy)
            for j in range(i + 1, len(stones)): d, tx, ty = outs[j]; d = -d - SEAM * 2; w = d < D; D, gx, gy = np.where(w, d, D), np.where(w, -tx, gx), np.where(w, -ty, gy)
            return D, gx, gy
        D, gx, gy = shape(s.P, outs[i])
        for j in range(i + 1, len(stones)):                       # the seam: inside this stone's outline, close to the later one
            d = -outs[j][0]; w = (outs[i][0] > 0) & (d > -.4) & (d < SEAM * 2 + .4)
            for h in s.holes: w &= edges(h, X, Y)[0] < 0
            for m in range(j + 1, len(stones)): w &= outs[m][0] < 0
            t = np.clip(d / (SEAM * 2), 0, 1) * 2 - 1; gold = np.where(w, 1, gold); gn = np.where(w[..., None], np.dstack([-outs[j][1] * t, -outs[j][2] * t]), gn)
        on = D > 0
        if not on.any(): continue
        r = float(np.percentile(D[on], 99.7)); a, b = s.step[0] * r + .6, s.step[1] * r; f1, f2 = s.lean; F = f1 * np.clip(D, 0, a) + f2 * np.clip(D - a, 0, b); fs = np.where(D < a, f1, np.where(D < a + b, f2, 0)); K, bx_, by_ = shape(keen(s.P, s.fine), None); K = np.clip(K, 0, None); v = .42 * r; p1, p2 = s.deep * 1.18, s.deep * .80; Bk = -(p1 * np.minimum(K, v) + p2 * np.clip(K - v, 0, None)) - .35 * a; bs = np.where(K < v, p1, p2); Bk = np.where(on, Bk, 0); F = np.where(on, F, 0)
        lf, lb = 1 / np.sqrt(1 + fs * fs), 1 / np.sqrt(1 + bs * bs); Nf = np.dstack([-fs * gx * lf, -fs * gy * lf, lf]).astype(F4); Nb = np.dstack([-bs * bx_ * lb, -bs * by_ * lb, -lb]).astype(F4)
        iy, ix = np.nonzero(on); x, y, z = X[iy, ix], Y[iy, ix], F[iy, ix].astype(F4); N = Nf[iy, ix]; eta = 1 / 1.62; c = N[:, 2]; T = np.sqrt(1 - eta * eta * (1 - c * c)); d = np.stack([N[:, 0] * (eta * c - T), N[:, 1] * (eta * c - T), -eta + N[:, 2] * (eta * c - T)], 1); I = np.zeros(len(x), F4); way = np.zeros(len(x), F4); live = np.arange(len(x)); pos = np.stack([x, y, z - .02], 1).astype(F4); seen = np.zeros(len(x), F4)
        at = lambda q: (np.clip(((size / 2 - q[:, 1]) * k).astype(np.int32), 0, n - 1), np.clip(((q[:, 0] + size / 2) * k).astype(np.int32), 0, n - 1))
        for bounce in range(4):
            go = np.arange(len(live)); P_, V = pos[live].copy(), d[live]; P_ += V * .25; run = np.full(len(live), .25, F4)
            for _ in range(70):
                q = P_[go]; w = at(q); gap = np.minimum(F[w] - q[:, 2], q[:, 2] - Bk[w]); go_ = gap > 0; go = go[go_]
                if not len(go): break
                h = np.maximum(gap[go_] * .72, .16)[:, None]; P_[go] += V[go] * h; run[go] += h[:, 0]
            w = at(P_); front = np.abs(P_[:, 2] - F[w]) < np.abs(P_[:, 2] - Bk[w]); nn = np.where(front[:, None], Nf[w], Nb[w]); way[live] += run
            if bounce == 0:                                       # the back facet that is seen through the front: bright if it throws the light of the window at us, dark if not
                m = np.hypot(nn[:, 0], nn[:, 1]) + 1e-6; o = (nn[:, 0] * .66 - nn[:, 1] * .75) / m; odd = np.modf(np.abs(np.sin(np.round(nn[:, 0] * 40) * 12.9898 + np.round(nn[:, 1] * 40) * 78.233) * 43758.5))[0] - .5; u = (P_[:, 0] - x.mean()) * .66 - (P_[:, 1] - y.mean()) * .75; seen = np.where(front, .30, .35 + .40 * o + .30 * odd + .16 * u / (np.abs(u).max() + 1e-6))
            c = (V * nn).sum(1); c = np.clip(c, 1e-3, 1); s2 = 1.62 ** 2 * (1 - c * c); tir = s2 >= 1; ct = np.sqrt(np.clip(1 - s2, 0, 1)); out = V * 1.62 + nn * (ct - 1.62 * c)[:, None]; e = ~tir | (bounce == 3); out = np.where(tir[:, None], V, out); L = sky(out[:, 0], out[:, 1], out[:, 2], P_[:, 0], P_[:, 1]); L = np.where(front, L, .16 + .30 * np.clip(out[:, 0] * .6 - out[:, 1] * .6, 0, 1)); L = np.where(tir, .16, L); done = live[e]; I[done] = (L * np.exp(-way[live] * .006))[e]
            rf = V - 2 * c[:, None] * nn; d[live] = rf; pos[live] = P_ - nn * .20; live = live[~e]
            if not len(live): break
        # ---- the stone is large and calm: a glow toward the lower right, the shine of its front facets
        cx, cy = x.mean(), y.mean(); half = max(np.ptp(x), np.ptp(y)) / 2 + 1e-6; g = ((x - cx) * .72 - (y - cy) * .70) / half; I = I * .46 + seen * .74 + .04 + .10 * ease((g + .75) / 1.6) + .26 * np.exp(-((g - .52) / .30) ** 2 - (((x - cx) * .70 + (y - cy) * .72) / (half * .62)) ** 2) + .12 * np.clip(N @ LIGHT - .55, 0, 1); full = np.zeros((n, n), F4); full[iy, ix] = I; full = soften(full, on, .22 * k); I = full[iy, ix]
        ramp = np.array([hx(c_) for c_ in STONES[s.kind]]); C = np.stack([np.interp(I, STOPS, ramp[:, q]) for q in range(3)], 1); ref = np.stack([2 * N[:, 2] * N[:, 0], 2 * N[:, 2] * N[:, 1], 2 * N[:, 2] ** 2 - 1], 1); sh = np.exp(-(1 - ref @ LIGHT) / .07) * .52 + .05 * np.clip(ref[:, 1] * .5 + .5, 0, 1); C = C + (255 - C) * np.clip(sh, 0, .62)[:, None]
        table = (N[:, 2] > .999); w = np.clip(1 - np.abs((x - cx) * .62 - (y - cy) * .78 + half * .34) / (half * .10), 0, 1) ** .6 * table; C = C + (255 - C) * (.13 * w)[:, None]      # one pale streak over the table
        edge = np.minimum(np.abs(D - a), np.abs(D - a - b))[iy, ix]; lit = np.clip(N[:, 0] * LIGHT[0] + N[:, 1] * LIGHT[1] + .22, 0, 1); C = C + (255 - C) * (np.clip(1 - edge / .34, 0, 1) * (.05 + .50 * lit))[:, None]; rim = np.clip(1 - D[iy, ix] / .75, 0, 1); C = C * (1 - .45 * rim * (lit < .3))[:, None] + (255 - C) * (.35 * rim * (lit >= .3))[:, None]
        col[iy, ix] = C; alpha[iy, ix] = np.clip(D[iy, ix] * k + .5, 0, 1); s.r, s.D, s.a = r, D, a + b
    # ---- calm gold: a rounded thread, light toward the upper left
    w = gold > 0; nz_ = np.sqrt(np.clip(1 - (gn ** 2).sum(-1) * .8, .05, 1)); l = np.clip(gn[..., 0] * LIGHT[0] * .9 + gn[..., 1] * LIGHT[1] * .9 + nz_ * LIGHT[2], 0, 1); ramp = np.array([hx(c_) for c_ in ("#5E3D12", "#A87A2C", "#D9AE58", "#FBE7AE")]); G = np.stack([np.interp(l, (.1, .45, .75, .98), ramp[:, q]) for q in range(3)], -1); w &= alpha < .5; col[w] = G[w]; alpha[w] = 1
    return col, alpha, X, Y


def soften(v, on, r): m = on.astype(F4); return np.where(on, blur(v * m, r) / np.maximum(blur(m, r), .02), v)
def blur(v, r):
    R = max(1, int(r * 2.6)); w = np.exp(-.5 * (np.arange(-R, R + 1) / r) ** 2); w = (w / w.sum()).astype(F4)
    for ax in (0, 1): v = sum(np.roll(v, i - R, ax) * q for i, q in enumerate(w))
    return v


def spark(col, X, Y, x, y, r=5.):
    """A small sharp star of light."""
    dx, dy = np.abs(X - x), np.abs(Y - y); s = np.clip(1 - (dx / r) ** .55 - (dy / r) ** .55, 0, 1) ** .8 + np.exp(-(dx * dx + dy * dy) / (r * .20) ** 2) + .22 * np.exp(-(dx * dx + dy * dy) / (r * .55) ** 2); col += (255 - col) * np.clip(s, 0, 1)[..., None]


# ---------------------------------------------------------------- the things; each returns its stones and where the sparks are
S_ = Stone
def phone():                                                      # a receiver: an aquamarine grip between two emeralds
    P = arc(28, 26, 58, 168, 279, 8); a, b = P[0], P[-1]
    return [S_(band(P, (6, 8.5, 10.5, 11, 11, 10.5, 8.5, 6)), "aqua"), S_(turn(bx(-13, -15, 20, 15, 7), 8, (0, 0)) + (-24, 34), "emerald"), S_(turn(bx(-15, -13, 15, 20, 7), -8, (0, 0)) + (34, -24), "emerald")], [(-31, 42, 5.5), (-20, -14, 4)]
def messages():                                                   # a sapphire bubble with three rock crystals in it
    return [S_(cut([(-47, 36), (47, 36), (47, -24), (-6, -24), (-31, -46), (-28, -24), (-47, -24)], (11, 11, 11, 3, 3, 3, 11)), "sapphire")] + [S_(ng(x, 6, 8.6), "crystal") for x in (-24, 0, 24)], [(-34, 27, 5.5)]
def camera():                                                     # smoky quartz, an aquamarine as its lens, a small ruby
    return [S_(cut([(-48, 22), (-24, 22), (-16, 35), (16, 35), (24, 22), (48, 22), (48, -34), (-48, -34)], (8, 3, 5, 5, 3, 8, 8, 8)), "smoky"), S_(ng(0, -5, 25, 10), "aqua"), S_(ng(35, 10, 6.4), "ruby")], [(-9, 6, 6), (-39, 13, 3.8)]
def maps():                                                       # a ruby pin with a rock crystal, on an emerald
    t = arc(0, 18, 31, 212, -32, 8); return [S_(cut([(-44, -34), (-28, -20), (28, -20), (44, -34), (26, -47), (-26, -47)], 4), "emerald"), S_(np.vstack([t, [(3.5, -34), (-3.5, -34)]]), "ruby"), S_(ng(0, 19, 11.5), "crystal")], [(-16, 35, 5.5)]
def clock():                                                      # a citrine ring round a rock crystal, two sapphire hands
    return [S_(ng(0, 0, 49, 12), "citrine"), S_(ng(0, 0, 34, 12), "crystal"), S_(cut([(-4.6, -5), (4.2, -5), (4.2, -3.6), (22, -14), (26, -7), (4.2, 5.5), (4.2, 26), (-4.6, 26)], 1.6), "sapphire", lean=(.8, .4))], [(-28, 31, 6), (17, -28, 3.5)]
def music():                                                      # two rubies on a sapphire beam
    return [S_(cut([(-27, 38), (43, 48), (43, -18), (33, -18), (33, 27), (-17, 20), (-17, -30), (-27, -30)], (4, 4, 2, 2, 3, 3, 2, 2)), "sapphire"), S_(turn(ng(-30, -31, 17.5, 8, ry=14.5), 14, (-30, -31)), "ruby"), S_(turn(ng(29, -20, 17.5, 8, ry=14.5), 14, (29, -20)), "ruby")], [(-36, -24, 4.5), (-17, 34, 4)]
def weather():                                                    # a citrine sun behind an aquamarine cloud
    t = np.arange(16) * math.pi / 8; r = np.where(np.arange(16) % 2, 24, 35); sun = np.c_[13 + r * np.cos(t), 16 + r * np.sin(t)]
    return [S_(sun, "citrine"), S_(cut([(-48, -22), (-46, -8), (-31, 1), (-26, 14), (-8, 20), (9, 13), (15, 1), (30, 0), (41, -9), (42, -24), (32, -36), (-36, -36)], 3), "aqua")], [(-15, 11, 5), (4, 34, 4)]
def settings():                                                   # an amethyst gear with a citrine heart
    P = []
    for i in range(8): P += [(r * math.cos(q), r * math.sin(q)) for r, o in ((36, -17), (49, -11), (49, 11), (36, 17)) for q in [math.radians(45 * i + 22.5 + o)]]
    return [S_(P, "amethyst", step=(.17, .22)), S_(ng(0, 0, 17), "citrine")], [(-21, 25, 5.5), (-7, 7, 3.5)]
def home():                                                       # a ruby roof over a citrine house, a smoky door
    return [S_(bx(19, 14, 31, 42, 2.5), "smoky"), S_(cut([(-36, -45), (36, -45), (36, 4), (0, 33), (-36, 4)], (5, 5, 1, 1, 1)), "citrine"), S_(cut([(-50, 4), (0, 47), (50, 4), (42, -5), (0, 27), (-42, -5)], (3, 7, 3, 3, 3, 3)), "ruby"), S_(cut([(-11, -46), (11, -46), (11, -10), (0, -4), (-11, -10)], (1, 1, 3, 3, 3)), "smoky")], [(-15, 30, 5), (-27, -14, 4)]
def pets():                                                       # a cat from behind: smoky quartz, an emerald collar
    return [S_(band([(17, -38), (36, -40), (45, -29), (43, -13), (34, -6)], (6, 6.4, 6.2, 5.6, 4)), "citrine"), S_(cut([(-15, 10), (15, 10), (25, -14), (29, -46), (-29, -46), (-25, -14)], (4, 4, 3, 7, 7, 3)), "smoky"), S_(cut([(-23, 49), (-10, 38), (10, 38), (23, 49), (26, 25), (15, 9), (-15, 9), (-26, 25)], (2, 2, 2, 2, 4, 4, 4, 4)), "smoky"), S_(cut([(-17, 11), (17, 11), (19, 2.5), (-19, 2.5)], 2), "emerald")], [(-14, 30, 4.6), (-13, -14, 4)]
def coffee():                                                     # an emerald cup on an amethyst, steam of rock crystal
    return [S_(cut([(-9, 13), (-15, 25), (-7, 33), (-12, 47), (-3, 47), (3, 33), (-5, 25), (0, 13)], 2), "crystal", lean=(.7, .3)), S_(cut([(8, 13), (2, 23), (10, 31), (6, 41), (14, 41), (19, 31), (11, 23), (17, 13)], 2), "crystal", lean=(.7, .3)), S_(cut([(24, 8), (42, 8), (49, 0), (47, -13), (36, -21), (20, -21)], 3), "emerald", holes=[cut([(24, 0), (37, 0), (41, -4), (39, -9), (33, -13), (22, -13)], 1.5)]), S_(cut([(-35, 14), (31, 14), (26, -15), (13, -34), (-17, -34), (-30, -15)], (4, 4, 4, 5, 5, 4)), "emerald"), S_(cut([(-46, -35), (42, -35), (30, -46), (-34, -46)], 3), "amethyst")], [(-22, 6, 5)]
def flights():                                                    # a rock crystal body, sapphire wings, a ruby tail
    t = lambda P: turn(P, -42); return [S_(t([(-6, 17), (-50, -11), (-50, -20), (-6, -6), (6, -6), (50, -20), (50, -11), (6, 17)]), "sapphire"), S_(t([(-4, -31), (-20, -42), (-20, -49), (20, -49), (20, -42), (4, -31)]), "ruby"), S_(t(cut([(0, 54), (8, 40), (8, -30), (4, -51), (-4, -51), (-8, -30), (-8, 40)], (3, 3, 3, 1, 1, 3, 3))), "crystal")], [(22, 27, 5), (-22, 24, 4)]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job, k=12):
    stones, sparks = THINGS[job](); col, alpha, X, Y = cutter(stones, k); [spark(col, X, Y, *q) for q in sparks]; im = Image.fromarray(np.dstack([col.clip(0, 255), alpha * 255]).round().astype(np.uint8), "RGBA"); a = alpha > .04; y, x = np.nonzero(a); b = (x.min(), y.min(), x.max(), y.max()); assert min(b[:2]) > 0 and max(b[2:]) < len(a) - 1, f"{job}: too large"
    r = max(b[2] - b[0], b[3] - b[1]) / 2 * 108 / 100; m = im.crop(tuple(round(v) for v in ((b[0] + b[2]) / 2 - r, (b[1] + b[3]) / 2 - r, (b[0] + b[2]) / 2 + r, (b[1] + b[3]) / 2 + r))); return premult(m, 864)
def premult(im, px): a = np.asarray(im, F4); a = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]]); a = np.stack([np.asarray(Image.fromarray(a[..., i]).resize((px, px), Image.BOX if im.width >= 2 * px else Image.LANCZOS)) for i in range(4)], -1); return Image.fromarray(np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1) * 255, a[..., 3]]).clip(0, 255).round().astype(np.uint8), "RGBA")
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Cut Gems", halo=dict(width=1.1, solid=.8), has=tuple(THINGS), draw=draw)
