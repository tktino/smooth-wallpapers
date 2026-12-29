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
RIM = .62                                                         # the thin dark outer facet of every stone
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


def outline(s, X, Y):
    D, gx, gy = edges(s.P, X, Y)
    for h in s.holes: d, hx_, hy_ = edges(h, X, Y); d = -d; w = d < D; D, gx, gy = np.where(w, d, D), np.where(w, -hx_, gx), np.where(w, -hy_, gy)
    return D, gx, gy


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
    def __init__(s, P, kind, holes=(), deep=.80, step=(.20, .24), lean=(.95, .42), fine=.07, seam=SEAM): s.seam = seam; s.P, s.kind, s.holes, s.deep, s.step, s.lean, s.fine = A3(P), kind, [A3(h) for h in holes], deep, step, lean, fine


def cutter(stones, k=8, size=136):
    """All stones of a thing, seen from the front. A later stone sits in the ones before it."""
    n = size * k; X, Y = np.meshgrid((np.arange(n) + .5) / k - size / 2, size / 2 - (np.arange(n) + .5) / k); X, Y = X.astype(F4), Y.astype(F4); col, alpha = np.zeros((n, n, 3), F4), np.zeros((n, n), F4); gold = np.zeros((n, n), F4); gn = np.zeros((n, n, 2), F4); outs = [outline(s, X, Y) for s in stones]
    for i, s in enumerate(stones):
        def shape(P, first):
            D, gx, gy = first if first is not None else edges(P, X, Y)
            for h in s.holes: d, hx_, hy_ = edges(h, X, Y); d = -d; w = d < D; D, gx, gy = np.where(w, d, D), np.where(w, -hx_, gx), np.where(w, -hy_, gy)
            for j in range(i + 1, len(stones)): d, tx, ty = outs[j]; d = -d - stones[j].seam * 2; w = d < D; D, gx, gy = np.where(w, d, D), np.where(w, -tx, gx), np.where(w, -ty, gy)
            return D, gx, gy
        D, gx, gy = shape(s.P, outs[i])
        for j in range(i + 1, len(stones)):                       # the seam: inside this stone's outline, close to the later one
            d = -outs[j][0]; w = (outs[i][0] > 0) & (d > -.4) & (d < stones[j].seam * 2 + .4)
            for h in s.holes: w &= edges(h, X, Y)[0] < 0
            for m in range(j + 1, len(stones)): w &= outs[m][0] < 0
            t = np.clip(d / (stones[j].seam * 2), 0, 1) * 2 - 1; gold = np.where(w, 1, gold); gn = np.where(w[..., None], np.dstack([-outs[j][1] * t, -outs[j][2] * t]), gn)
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
                m = np.hypot(nn[:, 0], nn[:, 1]) + 1e-6; o = (nn[:, 0] * .66 - nn[:, 1] * .75) / m; odd = np.modf(np.abs(np.sin(np.round(nn[:, 0] * 40) * 12.9898 + np.round(nn[:, 1] * 40) * 78.233) * 43758.5))[0] - .5; u = (P_[:, 0] - x.mean()) * .66 - (P_[:, 1] - y.mean()) * .75; seen = np.where(front, .30, .35 + .40 * o + .30 * min(1, max(.25, r / 14)) * odd + .16 * u / (np.abs(u).max() + 1e-6))
            c = (V * nn).sum(1); c = np.clip(c, 1e-3, 1); s2 = 1.62 ** 2 * (1 - c * c); tir = s2 >= 1; ct = np.sqrt(np.clip(1 - s2, 0, 1)); out = V * 1.62 + nn * (ct - 1.62 * c)[:, None]; e = ~tir | (bounce == 3); out = np.where(tir[:, None], V, out); L = sky(out[:, 0], out[:, 1], out[:, 2], P_[:, 0], P_[:, 1]); L = np.where(front, L, .16 + .30 * np.clip(out[:, 0] * .6 - out[:, 1] * .6, 0, 1)); L = np.where(tir, .16, L); done = live[e]; I[done] = (L * np.exp(-way[live] * .006))[e]
            rf = V - 2 * c[:, None] * nn; d[live] = rf; pos[live] = P_ - nn * .20; live = live[~e]
            if not len(live): break
        # ---- the stone is large and calm: a glow toward the lower right, the shine of its front facets
        cx, cy = x.mean(), y.mean(); half = max(np.ptp(x), np.ptp(y)) / 2 + 1e-6; g = ((x - cx) * .72 - (y - cy) * .70) / half; I = I * .46 + seen * .74 + .04 + .10 * ease((g + .75) / 1.6) + .26 * np.exp(-((g - .52) / .30) ** 2 - (((x - cx) * .70 + (y - cy) * .72) / (half * .62)) ** 2) + .12 * np.clip(N @ LIGHT - .55, 0, 1); full = np.zeros((n, n), F4); full[iy, ix] = I; full = soften(full, on, .22 * k); I = full[iy, ix]
        ramp = np.array([hx(c_) for c_ in STONES[s.kind]]); C = np.stack([np.interp(I, STOPS, ramp[:, q]) for q in range(3)], 1); ref = np.stack([2 * N[:, 2] * N[:, 0], 2 * N[:, 2] * N[:, 1], 2 * N[:, 2] ** 2 - 1], 1); sh = np.exp(-(1 - ref @ LIGHT) / .07) * .34 + (N[:, 2] < .999) * np.clip((N[:, 0] * LIGHT[0] + N[:, 1] * LIGHT[1]) / .5, 0, 1) ** 1.5 * .34 + .05 * np.clip(ref[:, 1] * .5 + .5, 0, 1); C = C + (255 - C) * np.clip(sh, 0, .62)[:, None]
        table = (N[:, 2] > .999); w = np.clip(1 - np.abs((x - cx) * .62 - (y - cy) * .78 + half * .34) / (half * .10), 0, 1) ** .6 * table; C = C + (255 - C) * (.13 * w)[:, None]      # one pale streak over the table
        edge = np.minimum(np.abs(D - a), np.abs(D - a - b))[iy, ix]; lit = np.clip(N[:, 0] * LIGHT[0] + N[:, 1] * LIGHT[1] + .22, 0, 1); C = C + (255 - C) * (np.clip(1 - edge / .34, 0, 1) * (.05 + .50 * lit))[:, None]; d_ = D[iy, ix]; pale_ = s.kind == "crystal"; deep = ramp[0] * (.9 if pale_ else .62) + ramp[1] * (.1 if pale_ else .38); wide = RIM * {"crystal": 2., "smoky": 1.45, "aqua": 1.5}.get(s.kind, 1); line = np.clip((wide - d_) / .35 + .5, 0, 1) * (1. if pale_ else .90); C = C + (deep - C) * line[:, None]; bevel = np.clip((d_ - wide) / .3 + .5, 0, 1) * np.clip((wide + 1.15 - d_) / .5 + .5, 0, 1); pale = ramp[3] * .55 + ramp[4] * .45; C = C + (pale - C) * (bevel * (.42 + .40 * lit))[:, None]      # its own dark outer facet holds it on a light ground, the bright one beside it on a dark ground
        col[iy, ix] = C; alpha[iy, ix] = np.clip(D[iy, ix] * k + .5, 0, 1); s.r, s.D, s.a = r, D, a + b
    # ---- calm gold: a rounded thread, light toward the upper left
    w = gold > 0; nz_ = np.sqrt(np.clip(1 - (gn ** 2).sum(-1) * .8, .05, 1)); l = np.clip(gn[..., 0] * LIGHT[0] * .9 + gn[..., 1] * LIGHT[1] * .9 + nz_ * LIGHT[2], 0, 1); ramp = np.array([hx(c_) for c_ in ("#5E3D12", "#A87A2C", "#D9AE58", "#FBE7AE")]); G = np.stack([np.interp(l, (.1, .45, .75, .98), ramp[:, q]) for q in range(3)], -1); w &= alpha < .5; col[w] = G[w]; alpha[w] = 1
    return col, alpha, X, Y


def soften(v, on, r): m = on.astype(F4); return np.where(on, blur(v * m, r) / np.maximum(blur(m, r), .02), v)
def blur(v, r):
    R = max(1, int(r * 2.6)); w = np.exp(-.5 * (np.arange(-R, R + 1) / r) ** 2); w = (w / w.sum()).astype(F4)
    for ax in (0, 1): v = sum(np.roll(v, i - R, ax) * q for i, q in enumerate(w))
    return v


# ---------------------------------------------------------------- the things; each returns its stones, from the back to the front
S_ = Stone
def phone():                                                      # a receiver: an aquamarine grip between two emeralds
    P = arc(28, 26, 58, 168, 279, 8); a, b = P[0], P[-1]
    return [S_(band(P, (6, 8.5, 10.5, 11, 11, 10.5, 8.5, 6)), "aqua"), S_(turn(bx(-13, -15, 20, 15, 7), 8, (0, 0)) + (-24, 34), "emerald"), S_(turn(bx(-15, -13, 15, 20, 7), -8, (0, 0)) + (34, -24), "emerald")]
def messages():                                                   # a sapphire bubble with three rock crystals in it
    return [S_(cut([(-47, 36), (47, 36), (47, -24), (-6, -24), (-31, -46), (-28, -24), (-47, -24)], (11, 11, 11, 3, 3, 3, 11)), "sapphire")] + [S_(ng(x, 6, 8.6), "crystal") for x in (-24, 0, 24)]
def camera():                                                     # smoky quartz, an aquamarine as its lens, a small ruby
    return [S_(cut([(-48, 22), (-24, 22), (-16, 35), (16, 35), (24, 22), (48, 22), (48, -34), (-48, -34)], (8, 3, 5, 5, 3, 8, 8, 8)), "smoky"), S_(ng(0, -5, 25, 10), "aqua"), S_(ng(35, 10, 6.4), "ruby")]
def maps():                                                       # a ruby pin with a rock crystal, on an emerald
    t = arc(0, 18, 31, 212, -32, 8); return [S_(cut([(-44, -34), (-28, -20), (28, -20), (44, -34), (26, -47), (-26, -47)], 4), "emerald"), S_(np.vstack([t, [(3.5, -34), (-3.5, -34)]]), "ruby"), S_(ng(0, 19, 11.5), "crystal")]
def clock():                                                      # a citrine ring round a rock crystal, two sapphire hands
    return [S_(ng(0, 0, 49, 12), "citrine"), S_(ng(0, 0, 34, 12), "crystal"), S_(cut([(-4.6, -5), (4.2, -5), (4.2, -3.6), (22, -14), (26, -7), (4.2, 5.5), (4.2, 26), (-4.6, 26)], 1.6), "sapphire", lean=(.8, .4))]
def music():                                                      # two rubies on a sapphire beam
    return [S_(cut([(-27, 38), (43, 48), (43, -18), (33, -18), (33, 27), (-17, 20), (-17, -30), (-27, -30)], (4, 4, 2, 2, 3, 3, 2, 2)), "sapphire"), S_(turn(ng(-30, -31, 17.5, 8, ry=14.5), 14, (-30, -31)), "ruby"), S_(turn(ng(29, -20, 17.5, 8, ry=14.5), 14, (29, -20)), "ruby")]
def weather():                                                    # a citrine sun, a disk with twelve slim rays, behind an aquamarine cloud
    sun = [(18 + r * math.cos(c) - w * math.sin(c), 22 + r * math.sin(c) + w * math.cos(c)) for i in range(12) if i != 9 for c in [math.radians(30 * i + 15)] for r, w in ((19, -2.7), (32, -1.5), (32, 1.5), (19, 2.7))]
    return [S_(sun, "citrine", step=(.16, .20)), S_(ng(18, 22, 15, 10), "citrine"), S_(cut([(-48, -22), (-46, -8), (-31, 1), (-26, 14), (-8, 20), (9, 13), (15, 1), (30, 0), (41, -9), (42, -24), (32, -36), (-36, -36)], 3), "aqua")]
def settings():                                                   # an amethyst gear with a citrine heart
    P = []
    for i in range(8): P += [(r * math.cos(q), r * math.sin(q)) for r, o in ((36, -17), (49, -11), (49, 11), (36, 17)) for q in [math.radians(45 * i + 22.5 + o)]]
    return [S_(P, "amethyst", step=(.17, .22)), S_(ng(0, 0, 17), "citrine")]
def home():                                                       # a ruby roof over a citrine house, a smoky door
    return [S_(bx(19, 14, 31, 42, 2.5), "smoky"), S_(cut([(-36, -45), (36, -45), (36, 4), (0, 33), (-36, 4)], (5, 5, 1, 1, 1)), "citrine"), S_(cut([(-50, 4), (0, 47), (50, 4), (42, -5), (0, 27), (-42, -5)], (3, 7, 3, 3, 3, 3)), "ruby"), S_(cut([(-11, -46), (11, -46), (11, -10), (0, -4), (-11, -10)], (1, 1, 3, 3, 3)), "smoky")]
def pets():                                                       # a cat from the front: smoky quartz, two small emeralds as eyes, a ruby nose, its tail beside it
    eye = ng(-13, 21, 6.4, 10); return [S_(band([(17, -40), (37, -42), (46, -31), (44, -14), (35, -6)], (6, 6.4, 6.2, 5.6, 4)), "smoky"), S_(cut([(-15, 10), (15, 10), (25, -14), (28, -48), (-28, -48), (-25, -14)], (4, 4, 3, 7, 7, 3)), "smoky"), S_(cut([(-25, 50), (-9, 38), (9, 38), (25, 50), (29, 29), (33, 15), (18, 2), (-18, 2), (-33, 15), (-29, 29)], (1, 3, 3, 1, 3, 5, 5, 5, 5, 3)), "smoky"), S_(eye, "emerald", seam=.4), S_(eye * (-1, 1), "emerald", seam=.4), S_(cut([(-4.4, 13), (4.4, 13), (0, 8)], 1), "ruby", seam=.4)]
def coffee():                                                     # an emerald cup on an amethyst, steam of rock crystal
    return [S_(cut([(-9, 13), (-15, 25), (-7, 33), (-12, 47), (-3, 47), (3, 33), (-5, 25), (0, 13)], 2), "crystal", lean=(.7, .3)), S_(cut([(8, 13), (2, 23), (10, 31), (6, 41), (14, 41), (19, 31), (11, 23), (17, 13)], 2), "crystal", lean=(.7, .3)), S_(cut([(24, 8), (42, 8), (49, 0), (47, -13), (36, -21), (20, -21)], 3), "emerald", holes=[cut([(24, 0), (37, 0), (41, -4), (39, -9), (33, -13), (22, -13)], 1.5)]), S_(cut([(-35, 14), (31, 14), (26, -15), (13, -34), (-17, -34), (-30, -15)], (4, 4, 4, 5, 5, 4)), "emerald"), S_(cut([(-46, -35), (42, -35), (30, -46), (-34, -46)], 3), "amethyst")]
def flights():                                                    # a rock crystal body, sapphire wings, a ruby tail
    t = lambda P: turn(P, -42); return [S_(t([(-6, 17), (-50, -11), (-50, -20), (-6, -6), (6, -6), (50, -20), (50, -11), (6, 17)]), "sapphire"), S_(t([(-4, -31), (-20, -42), (-20, -49), (20, -49), (20, -42), (4, -31)]), "ruby"), S_(t(cut([(0, 54), (8, 40), (8, -30), (4, -51), (-4, -51), (-8, -30), (-8, 40)], (3, 3, 3, 1, 1, 3, 3))), "crystal")]

def plus(x, y, a, b): return [(x - b, y + a), (x + b, y + a), (x + b, y + b), (x + a, y + b), (x + a, y - b), (x + b, y - b), (x + b, y - a), (x - b, y - a), (x - b, y - b), (x - a, y - b), (x - a, y + b), (x - b, y + b)]
def star(x, y, n, r, q, a=90): t = np.radians(a + np.arange(2 * n) * 180 / n); R_ = np.where(np.arange(2 * n) % 2, q, r); return np.c_[x + R_ * np.cos(t), y + R_ * np.sin(t)]
def leaf(x, y, L, w, a): return turn([(0, 0), (w * .75, L * .18), (w, L * .45), (w * .62, L * .78), (0, L), (-w * .62, L * .78), (-w, L * .45), (-w * .75, L * .18)], a) + (x, y)
def mail(): return [S_(bx(-48, -33, 48, 33, 7), "crystal"), S_(cut([(-45, 33), (45, 33), (5, -8), (-5, -8)], (5, 5, 3, 3)), "ruby"), S_(ng(0, -7, 9.5), "citrine")]
def photos(): return [S_(bx(-48, -39, 48, 39, 8), "citrine", step=(.16, .16)), S_(bx(-37, -28, 37, 28, 4), "aqua"), S_(cut([(-36, -27), (36, -27), (36, -10), (19, 7), (6, -7), (-10, 11), (-36, -14)], 2), "emerald"), S_(ng(19, 15, 7.5), "ruby")]
def calendar(): return [S_(bx(-41, -46, 41, 34, 8), "crystal"), S_(bx(-46, 18, 46, 45, 7), "ruby"), S_(cut([(-27, 0), (-15, 10), (-8, 10), (-8, -36), (-18, -36), (-18, -4), (-27, -11)], 1.5), "sapphire", lean=(.8, .4)), S_(cut([(0, -3), (0, 2), (8, 10), (21, 10), (29, 2), (29, -8), (14, -26), (29, -26), (29, -36), (0, -36), (0, -27), (19, -6), (19, 0), (10, 0), (10, -3)], 1.2), "sapphire", lean=(.8, .4))]
def video(): return [S_(ng(-23, 24, 21, 10), "citrine"), S_(ng(13, 15, 13, 8), "citrine"), S_(cut([(14, -10), (47, 5), (47, -37), (14, -22)], 4), "aqua"), S_(bx(-45, -40, 23, 7, 7), "amethyst")]
def browser(): return [S_(cut([(-25, -50), (25, -50), (11, -33), (-11, -33)], 3), "citrine"), S_(band(arc(0, 9, 43, 58, -98, 10), 4.2), "citrine"), S_(ng(0, 9, 35, 12), "sapphire"), S_(cut([(-29, 22), (-20, 34), (-6, 40), (9, 36), (4, 28), (-5, 25), (-4, 16), (-12, 3), (-18, 13)], 1.5), "emerald", seam=.6), S_(cut([(2, 11), (13, 17), (29, 13), (27, 0), (18, -7), (13, -22), (6, -18), (8, -4)], 1.5), "emerald", seam=.6)]
def files(): return [S_(cut([(-46, 33), (-14, 33), (-7, 25), (46, 25), (46, -34), (-46, -34)], (6, 5, 2, 6, 6, 6)), "smoky"), S_(bx(-36, -24, 36, 40, 5), "crystal"), S_(cut([(-49, 12), (49, 12), (43, -42), (-43, -42)], 6), "citrine")]
def store(): return [S_(bx(-39, -46, 39, 14, 5), "crystal"), S_(cut([(-12, -46), (12, -46), (12, -8), (-12, -8)], (1, 1, 5, 5)), "emerald"), S_(cut([(-39, 45), (39, 45), (50, 13), (37.5, 2), (25, 13), (12.5, 2), (0, 13), (-12.5, 2), (-25, 13), (-37.5, 2), (-50, 13)], (6, 6, 2, 2, 1, 2, 1, 2, 1, 2, 2)), "ruby")]
def notes(): t = lambda P: turn(P, 40) + (24, -10); return [S_(bx(-43, -46, 31, 46, 8), "crystal"), S_(bx(-32, 22, 18, 31, 3), "amethyst", lean=(.7, .3)), S_(bx(-32, 5, 6, 14, 3), "amethyst", lean=(.7, .3)), S_(t(cut([(-8, -24), (8, -24), (0, -42)], (1, 1, 3))), "citrine"), S_(t(bx(-8, -25, 8, 38, 4)), "sapphire")]
def calculator(): return [S_(bx(-35, -48, 35, 48, 9), "amethyst"), S_(bx(-25, 18, 25, 38, 4), "aqua"), S_(bx(-25, -12, -4, 8, 5), "citrine"), S_(bx(-25, -39, -4, -19, 5), "citrine"), S_(bx(5, -39, 25, 8, 5), "ruby")]
def games(): return [S_(cut([(-34, 26), (34, 26), (47, 8), (50, -22), (40, -35), (28, -30), (15, -12), (-15, -12), (-28, -30), (-40, -35), (-50, -22), (-47, 8)], 5), "emerald"), S_(cut(plus(-24, 5, 12, 4.6), 1), "sapphire"), S_(ng(16, 0, 6.4), "ruby"), S_(ng(29, 12, 6.4), "citrine")]
def health(): return [S_(cut([(0, 27), (-14, 42), (-35, 42), (-49, 27), (-49, 7), (-5, -45), (5, -45), (49, 7), (49, 27), (35, 42), (14, 42)], 4), "ruby"), S_(band([(-36, 4), (-17, 4), (-8, 22), (4, -19), (13, 4), (36, 4)], 3.8), "crystal", lean=(.7, .3))]
def contacts(): return [S_(bx(-42, -47, 42, 47, 8), "sapphire"), S_(cut([(-46, -40), (-28, -40), (-28, 40), (-46, 40)], 5), "citrine"), S_(ng(8, 17, 13.5, 10), "crystal"), S_(cut([(-17, -31), (33, -31), (33, -17), (20, -3), (-4, -3), (-17, -17)], 3), "crystal")]
def wallet(): return [S_(bx(-33, -8, 19, 39, 5), "emerald"), S_(bx(-47, -38, 47, 20, 9), "smoky"), S_(cut([(21, -19), (50, -19), (50, 2), (21, 2)], (7, 3, 3, 7)), "citrine")]
def bank(): return [*[S_(bx(x - 7.5, -40, x + 7.5, 20, 1.5), "crystal") for x in (-28, 0, 28)], S_(cut([(-49, 12), (49, 12), (49, 19), (0, 46), (-49, 19)], (2, 2, 2, 6, 2)), "sapphire"), S_(bx(-49, -46, 49, -32, 4), "sapphire")]
def shopping(): return [S_(band(arc(0, 18, 20, 200, -20, 10), 4.4), "citrine"), S_(cut([(-35, 18), (35, 18), (42, -47), (-42, -47)], 6), "amethyst")]
def food(): return [S_(band([(16, -6), (31, 24), (42, 46)], (3, 3.6, 7)), "citrine"), S_(leaf(-12, -4, 48, 13, 24), "emerald"), S_(leaf(3, -4, 50, 12, -6), "emerald"), S_(cut([(-48, 6), (48, 6), (36, -24), (17, -42), (-17, -42), (-36, -24)], 4), "ruby")]
def travel(): return [S_(band(cut([(-16, 16), (-16, 40), (16, 40), (16, 16)], (0, 7, 7, 0))[1:-1], 4.2), "smoky"), S_(bx(-45, -44, 45, 25, 10), "citrine"), S_(bx(-30, -44, -18, 25, 1.5), "ruby"), S_(bx(18, -44, 30, 25, 1.5), "ruby")]
def car(): return [S_(cut([(-50, -22), (-49, 1), (-31, 7), (-17, 30), (18, 30), (33, 7), (49, 1), (50, -22)], (5, 6, 2, 6, 6, 2, 6, 5)), "ruby"), S_(cut([(-23, 7), (-12, 23), (-2, 23), (-2, 7)], 2), "aqua"), S_(cut([(4, 7), (4, 23), (14, 23), (25, 7)], 2), "aqua"), S_(ng(-27, -22, 14, 10), "smoky"), S_(ng(27, -22, 14, 10), "smoky")]
def train(): return [S_(cut([(-39, 10), (-23, 10), (-19, 40), (-43, 40)], 3), "citrine"), S_(cut([(-48, -20), (-48, 14), (3, 14), (3, 42), (44, 42), (44, -20)], (8, 8, 1, 5, 5, 5)), "emerald"), S_(bx(12, 14, 35, 33, 4), "aqua"), S_(ng(-25, -26, 16, 10), "ruby"), S_(ng(23, -26, 16, 10), "ruby")]
def fitness(): t = lambda *a: turn(bx(*a), 28); return [S_(t(-40, -4.6, 40, 4.6, 2.5), "crystal"), S_(t(-34, -31, -19, 31, 5), "sapphire"), S_(t(-47, -20, -35, 20, 4), "ruby"), S_(t(19, -31, 34, 31, 5), "sapphire"), S_(t(35, -20, 47, 20, 4), "ruby")]
def news(): return [S_(bx(-44, -46, 44, 46, 7), "crystal"), S_(bx(-34, 22, 34, 36, 4), "smoky"), S_(bx(-34, -35, 4, 13, 5), "ruby"), S_(bx(13, 2, 34, 13, 3), "smoky"), S_(bx(13, -18, 34, -7, 3), "smoky")]
def books(): return [S_(bx(-48, -45, -23, 31, 5), "ruby"), S_(bx(-23, -45, 4, 45, 5), "emerald"), S_(turn(bx(-12, -41, 12, 36, 5), 14) + (25.8, -1), "citrine")]
def recorder(): return [S_(cut([(-5, -18), (5, -18), (5, -38), (23, -38), (23, -48), (-23, -48), (-23, -38), (-5, -38)], (1, 1, 2, 3, 3, 3, 3, 2)), "smoky"), S_(band(arc(0, 9, 29, 180, 360, 9), 4.4), "smoky"), S_(np.vstack([arc(0, 31, 17.5, 0, 180, 6), arc(0, 9, 17.5, 180, 360, 6)]), "aqua")]
def podcasts(): return [S_(band(np.vstack([[(-37, -12)], arc(0, 6, 37, 180, 0, 11), [(37, -12)]]), 5.6), "amethyst"), S_(bx(-49, -42, -24, 3, 8), "ruby"), S_(bx(24, -42, 49, 3, 8), "ruby")]
def radio(): return [S_(band([(24, 16), (41, 47)], (2.6, 3.4)), "smoky"), S_(bx(-49, -40, 49, 22, 9), "citrine"), S_(ng(-20, -9, 21, 10), "smoky"), S_(bx(9, 1, 40, 13, 3.5), "aqua"), S_(ng(25, -19, 10), "ruby")]
def tv(): return [S_(band([(-3, 22), (-22, 47)], (2.6, 3.6)), "citrine"), S_(band([(5, 22), (22, 44)], (2.6, 3.6)), "citrine"), S_(bx(-48, -42, 48, 25, 10), "smoky"), S_(bx(-39, -33, 23, 16, 8), "sapphire"), S_(ng(35, 7, 6), "ruby")]
def translate(): m = A3((-19, 19)); q = A3((20, -18)); return [S_(bx(-48, -9, 10, 48, 9), "emerald"), S_(cut(A3([(-4.5, 18), (4.5, 18), (18, -18), (8.5, -18), (5.6, -9.5), (-5.6, -9.5), (-8.5, -18), (-18, -18)]) + m, 1), "crystal", holes=[A3([(-3.2, -2.5), (3.2, -2.5), (0, 8)]) + m], lean=(.7, .3)), S_(bx(-10, -48, 48, 10, 9), "amethyst"), S_(cut(A3([(-3.2, 20), (3.2, 20), (3.2, 12.5), (19, 12.5), (19, 6), (13, 6), (4.6, -6.5), (18, -15.5), (14, -21.5), (0, -11.5), (-14, -21.5), (-18, -15.5), (-4.6, -6.5), (-13, 6), (-19, 6), (-19, 12.5), (-3.2, 12.5)]) + q, .8), "crystal", holes=[A3([(-5.6, 6), (5.6, 6), (0, -2.2)]) + q], lean=(.7, .3))]
def school(): return [S_(cut([(-28, 14), (28, 14), (28, -21), (0, -35), (-28, -21)], (1, 1, 5, 8, 5)), "amethyst"), S_(cut([(-50, 16), (0, 40), (50, 16), (0, -8)], (4, 8, 4, 8)), "sapphire"), S_(band([(38, 15), (39, -8), (39, -30)], (2.6, 3, 6.5)), "citrine")]
def drawing(): return [S_(ng(0, 0, 49, 12, ry=41), "citrine", holes=[ng(21, -17, 8.5)]), S_(ng(-28, -6, 9), "emerald"), S_(ng(-19, 17, 9), "sapphire"), S_(ng(5, 24, 9), "ruby"), S_(ng(28, 12, 9), "amethyst")]
def recipes(): return [S_(bx(-50, -15, -32, -2, 4), "citrine"), S_(bx(32, -15, 50, -2, 4), "citrine"), S_(cut([(-38, 9), (38, 9), (34, -44), (-34, -44)], (2, 2, 10, 10)), "aqua"), S_(ng(0, 34, 8.5), "citrine"), S_(cut([(-43, 8), (43, 8), (29, 27), (-29, 27)], 4), "sapphire")]
def tickets(): return [S_(turn(cut([(-49, 27), (49, 27), (49, 9), (41, 4), (41, -4), (49, -9), (49, -27), (-49, -27), (-49, -9), (-41, -4), (-41, 4), (-49, 9)], (5, 5, 1, 2, 2, 1, 5, 5, 1, 2, 2, 1)), 20), "ruby"), S_(turn(cut(star(0, 0, 5, 19, 9), 1.5), 20), "citrine")]
def flashlight(): t = lambda P: turn(P, -45); return [S_(t(cut([(-17, 14), (17, 14), (31, 45), (-31, 45)], 3)), "citrine"), S_(t(bx(-10, -52, 10, 2, 5)), "sapphire"), S_(t(cut([(-10, -4), (10, -4), (20, 16), (-20, 16)], 3)), "aqua"), S_(t(ng(0, -20, 5.4)), "ruby")]
def compass(): t = lambda P: turn(P, -35); return [S_(ng(0, 0, 49, 12), "smoky", step=(.18, .2)), S_(ng(0, 0, 37, 12), "crystal"), S_(t([(-9, 0), (9, 0), (0, 32)]), "ruby"), S_(t([(-9, 0), (9, 0), (0, -32)]), "sapphire")]
def scanner(): return [S_(bx(-35, -48, 35, 48, 8), "crystal"), *[S_(bx(x - w, -36, x + w, 36, .8), "smoky", lean=(.7, .3), seam=.4) for x, w in ((-21.5, 3.), (-9.5, 5.6), (4, 3.), (18.5, 6.4))], S_(bx(-49, -5.5, 49, 5.5, 3), "ruby")]
def passwords(): t = lambda P: turn(P, -42); return [S_(t(cut([(-6, 12), (6, 12), (6, -18), (19, -18), (19, -27), (6, -27), (6, -34), (22, -34), (22, -46), (-6, -46)], (1, 1, 1, 2, 2, 1, 1, 3, 3, 3))), "citrine"), S_(t(ng(0, 28, 25, 10)), "citrine"), S_(t(ng(0, 28, 12.5)), "amethyst")]
def security(): P = arc(0, -17, 9, -40, 220, 7); return [S_(band(np.vstack([[(-20, 0)], arc(0, 22, 20, 180, 0, 9), [(20, 0)]]), 5.6), "crystal"), S_(bx(-37, -49, 37, 10, 10), "sapphire"), S_(np.vstack([P, [(-9, -38), (9, -38)]]), "citrine")]
def assistant():                                                  # a small friendly robot: an amethyst head, two round citrine eyes, an antenna
    return [S_(bx(-2.8, 18, 2.8, 38, .8), "smoky", lean=(.7, .3)), S_(ng(0, 41, 8.5), "ruby"), S_(bx(-49, -20, -30, 6, 4), "aqua"), S_(bx(30, -20, 49, 6, 4), "aqua"), S_(bx(-39, -43, 39, 25, 13), "amethyst"), S_(ng(-16, -2, 10, 10), "citrine", seam=.8), S_(ng(16, -2, 10, 10), "citrine", seam=.8), S_(band(arc(0, -14, 15, 215, 325, 5), 2.9), "crystal", lean=(.7, .3), seam=.6)]
def search(): return [S_(band([(8, -8), (43, -43)], (6.5, 9)), "smoky"), S_(ng(-11, 11, 37, 12), "citrine", step=(.2, .2)), S_(ng(-11, 11, 26, 12), "aqua")]
def downloads(): return [S_(cut([(-11, 47), (11, 47), (11, 13), (29, 13), (0, -21), (-29, 13), (-11, 13)], (3, 3, 1, 3, 4, 3, 1)), "emerald"), S_(cut([(-48, -8), (-35, -8), (-35, -33), (35, -33), (35, -8), (48, -8), (48, -47), (-48, -47)], (3, 3, 3, 3, 3, 3, 7, 7)), "sapphire")]
def cloud(): return [S_(cut([(-50, -20), (-48, -3), (-34, 6), (-28, 24), (-9, 34), (13, 30), (24, 16), (40, 12), (50, -2), (50, -20), (38, -35), (-38, -35)], 3), "aqua"), S_(cut([(-7.5, -27), (7.5, -27), (7.5, -7), (21, -7), (0, 17), (-21, -7), (-7.5, -7)], (2, 2, 1, 2, 3, 2, 1)), "sapphire")]
def people(): return [S_(ng(22, 26, 14.5, 10), "amethyst"), S_(cut([(-4, -34), (49, -34), (49, -12), (36, 6), (8, 6), (-4, -8)], 4), "amethyst"), S_(ng(-17, 17, 17, 10), "aqua"), S_(cut([(-49, -46), (15, -46), (15, -23), (1, -6), (-35, -6), (-49, -23)], 4), "aqua")]
def plants(): return [S_(leaf(-5, -14, 48, 13, 42), "emerald"), S_(leaf(5, -14, 48, 13, -42), "emerald"), S_(leaf(0, -16, 64, 14, 0), "emerald"), S_(cut([(-29, -10), (29, -10), (20, -48), (-20, -48)], 4), "ruby")]
def sleep(): return [S_(np.vstack([arc(-3, 14, 35, 70, 310, 12), arc(15, 17.5, 31, 280, 100, 9)[1:-1]]), "citrine", lean=(.8, .4)), S_(cut([(-30, -37), (-28, -25), (-17, -19), (-12, -9), (3, -5), (17, -10), (23, -19), (36, -20), (45, -28), (45, -38), (36, -48), (-21, -48)], 2.5), "amethyst")]
def calm(): return [S_(ng(1, -39, 40, 10, ry=10.5), "smoky"), S_(ng(-2, -20, 30, 10, ry=10), "amethyst"), S_(ng(2, -2, 21, 10, ry=9.5), "emerald"), S_(cut([(0, 49), (11, 31), (13, 21), (8, 12), (-8, 12), (-13, 21), (-11, 31)], 2), "aqua")]
def sports(): return [S_(band(arc(-25, 27, 14, 80, 285, 7), 4), "citrine"), S_(band(arc(25, 27, 14, 100, -105, 7), 4), "citrine"), S_(cut([(-7, -4), (7, -4), (8, -29), (25, -35), (25, -48), (-25, -48), (-25, -35), (-8, -29)], (1, 1, 3, 3, 3, 3, 3, 3)), "smoky"), S_(cut([(-28, 47), (28, 47), (24, 9), (9, -11), (-9, -11), (-24, 9)], 4), "citrine"), S_(ng(0, 23, 10), "ruby")]
def work(): return [S_(band(cut([(-17, 16), (-17, 38), (17, 38), (17, 16)], (0, 7, 7, 0))[1:-1], 4.4), "citrine"), S_(bx(-49, -42, 49, 24, 9), "sapphire"), S_(bx(-9, -18, 9, 3, 4), "citrine")]
def gifts(): return [S_(cut([(-2, 24), (-24, 46), (-37, 38), (-34, 24)], 3), "citrine"), S_(cut([(2, 24), (24, 46), (37, 38), (34, 24)], 3), "citrine"), S_(bx(-39, -47, 39, 12, 5), "ruby"), S_(bx(-46, 6, 46, 27, 5), "ruby"), S_(bx(-8, -47, 8, 27, 1), "citrine", lean=(.7, .3))]
def tasks(): return [S_(ng(0, 0, 49, 8), "crystal"), S_(band([(-25, 1), (-7, -18), (26, 20)], 7), "emerald")]
def meetings():                                                   # two people face each other, one bubble between them
    head = A3([(-43.5, 1), (-39, 11), (-29, 15), (-19, 12), (-14.5, 5), (-11.8, -1.5), (-14.6, -4), (-17, -11), (-26, -15), (-37, -13), (-43, -6)]); body = cut([(-50, -49), (-4, -49), (-6, -32), (-16, -20), (-40, -20), (-50, -31)], 3); m = (-1, 1)
    return [S_(cut([(-30, 49), (30, 49), (30, 24), (7, 24), (0, 12), (-7, 24), (-30, 24)], (8, 8, 8, 1, 1, 1, 8)), "citrine"), S_(body, "sapphire"), S_(body * m, "ruby"), S_(head, "sapphire"), S_(head * m, "ruby")]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and getattr(globals()[j], "__module__", "") == __name__}


@lru_cache(8)
def big(job, k=12):
    col, alpha, X, Y = cutter(THINGS[job](), k); col, full = shade(col, alpha, k); im = np.dstack([col.clip(0, 255), full * 255]); a = alpha > .04; y, x = np.nonzero(a); b = (x.min(), y.min(), x.max(), y.max()); assert min(b[:2]) > 0 and max(b[2:]) < len(a) - 1, f"{job}: too large"
    r = max(b[2] - b[0], b[3] - b[1]) / 2 * 110 / 100; m = Image.fromarray(im.round().astype(np.uint8), "RGBA").crop(tuple(round(v) for v in ((b[0] + b[2]) / 2 - r, (b[1] + b[3]) / 2 - r, (b[0] + b[2]) / 2 + r, (b[1] + b[3]) / 2 + r))); return premult(m, 864)
def shade(col, alpha, k):
    """The thin soft shadow below, slightly to the lower right; it stays under a third, so the edge of the thing is still the edge."""
    q = np.zeros_like(alpha)
    for dx, dy, by, much in ((.5, .8, .55, .20), (1.2, 2.0, 1.35, .24)): q = 1 - (1 - q) * (1 - much * blur(np.roll(alpha, (round(dy * k), round(dx * k)), (0, 1)), by * k))
    full = alpha + (1 - alpha) * q; return np.where(full[..., None] > 0, (col * alpha[..., None] + np.array([14, 16, 34], F4) * ((1 - alpha) * q)[..., None]) / np.maximum(full, 1e-4)[..., None], 0), full
def premult(im, px): a = np.asarray(im, F4); a = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]]); a = np.stack([np.asarray(Image.fromarray(a[..., i]).resize((px, px), Image.BOX if im.width >= 2 * px else Image.LANCZOS)) for i in range(4)], -1); return Image.fromarray(np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1) * 255, a[..., 3]]).clip(0, 255).round().astype(np.uint8), "RGBA")
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Cut Gems", halo=dict(width=.3, solid=.3), has=tuple(THINGS), draw=draw)
