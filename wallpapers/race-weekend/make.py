"""Writes live.json: A winding race track from above, with curbs, sand, trees, a lake and stands; small open cars chase each other around it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
LIGHT = dict(sun=(-0.52, 0.50, 0.62), warm="#FFF0D0" if DAY else "#A8B0F0", bright=1.10 if DAY else 0.62, cool="#90B0E0" if DAY else "#5058B0", dim=0.62)
SKY_ = fade([(0, "#A8C8E8"), (1, "#A8C8E8")])
L = 24

shot = Shot((0.5, 0.62), (0, 0, 70), 0, 13.2, 292, 182, wide=440)
KEY = [(-5.6, -6.8), (-1.0, -7.6), (3.6, -7.2), (6.2, -5.0), (5.2, -2.4), (2.0, -2.2), (0.6, -4.0), (-1.6, -4.4), (-2.6, -2.0), (-0.4, 0.4), (3.4, 0.6), (6.3, 2.2), (5.9, 5.0), (3.2, 5.7), (1.2, 3.8), (-1.6, 3.2), (-3.4, 5.2), (-6.0, 4.6), (-6.4, 1.6), (-5.4, -1.0), (-6.6, -3.8)]


def spline(t):
    """A closed line through the corner points; t from 0 to 1."""
    n = len(KEY)
    u = (t % 1) * n
    i = int(u)
    f = u - i
    p = [np.array(KEY[(i + k) % n], float) for k in (-1, 0, 1, 2)]
    return 0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3)


M = 480                                                          # the same way in steps of the same length
raw = np.array([spline(i / 4000) for i in range(4001)])
s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(raw, axis=0).T))])
LEN = s_[-1]
PTS = np.stack([np.interp(np.linspace(0, LEN, M + 1), s_, raw[:, i]) for i in (0, 1)], 1).astype(F)
TAN = np.roll(PTS[:-1], -1, 0) - np.roll(PTS[:-1], 1, 0)
TAN /= np.hypot(*TAN.T)[:, None]
BEND = np.abs(np.roll(TAN, -4, 0)[:, 0] * np.roll(TAN, 4, 0)[:, 1] - np.roll(TAN, -4, 0)[:, 1] * np.roll(TAN, 4, 0)[:, 0])
W = 0.78                                                         # half as wide as the track


def road(x, y):
    """(how far from the middle, which side, where along it) for each place."""
    best, idx = np.full(len(x), 1e9, F), np.zeros(len(x), int)
    for a in range(0, M, 48):
        d = (x[:, None] - PTS[a:a + 48, 0]) ** 2 + (y[:, None] - PTS[a:a + 48, 1]) ** 2
        k = d.argmin(1)
        v = d[np.arange(len(x)), k]
        new = v < best
        best, idx = np.where(new, v, best), np.where(new, k + a, idx)
    side = (x - PTS[idx, 0]) * TAN[idx, 1] - (y - PTS[idx, 1]) * TAN[idx, 0]
    return np.sqrt(best), side, idx


r_ = np.random.RandomState(4)
TREES = []
for _ in range(2600):
    q = np.array([r_.uniform(-19, 19), r_.uniform(-14, 22)], F)
    dens = float(rough(q[:1] / 4.0 + 3, q[1:] / 4.0, 0.0, 3)[0])
    if road(q[:1], q[1:])[0][0] < 2.2 or dens < (0.50 if q[1] < 7.5 else 0.30) or np.hypot((q[0] - 0.4) / 2.0, (q[1] + 0.0) * 0) < 0 or np.hypot((q[0] - 1.6) / 1.9, (q[1] - 2.35) / 0.9) < 1.3 and False:
        continue
    if any(np.hypot(q[0] - a, q[1] - b) < 0.62 for a, b, *_ in TREES[-400:]):
        continue
    if np.hypot((q[0] + 3.4) / 1.9, (q[1] - 1.1) / 1.5) < 1.25 or abs(q[0] - 0.4) < 4.2 and -10.8 < q[1] < -8.2:
        continue
    TREES.append((*q, 0.40 + 0.30 * r_.rand(), 0.6 + 0.6 * r_.rand()))
TREES = np.array(TREES, F)
GRASS, TREE, STANDM, ROOFM, PITS, LAKE, TENT = range(7)
CELLS = {}
for i, (a, b, *_) in enumerate(TREES):
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            CELLS.setdefault((int(np.floor(a)) + u, int(np.floor(b)) + v), []).append(i)
MOSTT = max(len(v) for v in CELLS.values())
GRID = np.full((60, 60, MOSTT), -1)
for (a, b), v in CELLS.items():
    if 0 <= a + 30 < 60 and 0 <= b + 25 < 60:
        GRID[a + 30, b + 25, :len(v)] = v
FARTREE = np.vstack([TREES, [(999, 999, 0.1, 0.1)]])


def crowns(x, y, z):
    g = GRID[np.clip(np.floor(x).astype(int) + 30, 0, 59), np.clip(np.floor(y).astype(int) + 25, 0, 59)]
    d = np.full(x.shape, 0.8, F)
    for k in range(MOSTT):
        t = FARTREE[g[..., k]]
        d = np.minimum(d, ball(x - t[..., 0], y - t[..., 1], z - t[..., 3] * 0.7, t[..., 2], t[..., 2], t[..., 3] * 0.8))
    return d


def parts(x, y, z):
    yield z, GRASS
    yield (crowns(x, y, z) + 0.12 * (rough(x * 4, y * 4, z * 4, 2) - 0.5)) * 0.8, TREE
    s = np.maximum(np.maximum(np.abs(x - 0.4) - 3.6, np.abs(y + 9.6) - 0.85), (z - 0.25 + (y + 8.75) * 0.55) * 0.85)
    yield s, STANDM
    yield np.minimum(box(x - 0.4, y + 10.15, z - 1.35, 3.7, 0.36, 0.05), box(x - 0.4, y + 10.6, z - 0.6, 3.7, 0.06, 0.6)), ROOFM
    yield np.minimum(box(x + 0.6, y + 6.05, z - 0.28, 2.6, 0.36, 0.28, 0.03), box(x + 0.6, y + 6.05, z - 0.62, 1.0, 0.22, 0.10, 0.02)), PITS
    t = np.min([np.maximum(np.maximum(np.abs(x - u), np.abs(y - v)) - 0.52 + 0.55 * np.clip(z - 0.35, 0, 9), z - 1.0) for u, v in ((-8.4, -5.4), (-8.4, -6.8), (8.3, -1.4), (8.3, 0.0), (3.0, -4.6), (4.2, 3.4))], 0)
    yield np.maximum(t, -z) * 0.8, TENT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5AA046", "#3E7E3E", "#4A5478", "#F0F0F4", "#E8E4DC", "#4AA0D8", "#FFFFFF")])[m].copy()
    g = m == GRASS
    if g.any():
        X, Y = x[g], y[g]
        d, s, i = road(X, Y)
        c = lawn(X + Y * 0.6, Y, wide=1.1)
        lk = np.hypot((X + 3.4) / 1.75, (Y - 1.1) / 1.3) + 0.24 * (rough(X * 0.9, Y * 0.9, 0.0, 3) - 0.5)
        c = np.where((lk < 1.10)[:, None], rgb("#E0CC94"), c)
        c = np.where((lk < 1.0)[:, None], mix(rgb("#2E7AB8"), rgb("#6AC0E8"), np.clip(rough(X * 2.4, Y * 5, 0.0, 3) * 1.5 - 0.2, 0, 1)), c)
        bend = BEND[i]
        sand = (bend > 0.16) & (d < W + 0.95) & (d > W + 0.2)
        c = np.where(sand[:, None], rgb("#E8D09A") * (0.88 + 0.2 * rough(X * 6, Y * 6))[:, None], c)
        tar = rgb("#5A5C68") * (0.86 + 0.22 * rough(X * 5, Y * 5, 0.0, 3))[:, None]
        dark = np.abs(s + 0.25 * np.sin(i / M * 6.28319 * 7)) < 0.16
        tar = np.where(dark[:, None], tar * 0.82, tar)
        c = np.where((d < W)[:, None], tar, c)
        c = np.where(((d < W) & (d > W - 0.075))[:, None], rgb("#F4F4F4"), c)
        curb = (d >= W) & (d < W + 0.20) & (bend > 0.09)
        c = np.where(curb[:, None], np.where((np.floor(i / 3) % 2 == 0)[:, None], rgb("#E03A40"), rgb("#FFFFFF")), c)
        st = (np.abs(X - 0.9) < 0.20) & (d < W) & (Y < -6)                # the start: a checkered line, places behind it
        c = np.where(st[:, None], np.where(((np.floor(X / 0.10) + np.floor(Y / 0.10)) % 2 == 0)[:, None], rgb("#FFFFFF"), rgb("#1A1A20")), c)
        gr = (Y < -6) & (d < W) & (X < 0.4) & (X > -4.6) & (np.abs(np.modf((X + 10) / 0.9)[0] - 0.5) < 0.05) & (np.where(np.floor((X + 10) / 0.9) % 2 == 0, s, -s) > 0.10) & (np.abs(s) < 0.62)
        c = np.where(gr[:, None], rgb("#F4F4F4"), c)
        lane = (np.abs(Y + 6.62 + 0.0 * X) < 0.13) & (np.abs(X + 0.6) < 2.9)
        c = np.where(lane[:, None], rgb("#7A7C88"), c)
        base[g] = c
    t = m == TREE
    if t.any():
        g_ = GRID[np.clip(np.floor(x[t]).astype(int) + 30, 0, 59), np.clip(np.floor(y[t]).astype(int) + 25, 0, 59)]
        q_ = FARTREE[g_]
        near_ = np.take_along_axis(g_, np.argmin(np.hypot(x[t][:, None] - q_[..., 0], y[t][:, None] - q_[..., 1]) - q_[..., 2], 1)[:, None], 1)[:, 0]
        k = chance(near_ * 1.0, 3.0)
        col = np.where((k < 0.12)[:, None], rgb("#7E9A3A"), np.where((k > 0.86)[:, None], rgb("#2E6A4A"), rgb("#3E8240")))
        base[t] = col * (0.74 + 0.42 * rough(x[t] * 3, y[t] * 3, z[t] * 3, 2))[:, None]
    s = m == STANDM
    if s.any():
        i, j = np.floor(x[s] / 0.16), np.floor(y[s] / 0.17)
        c = np.stack([rgb(v) for v in SHIRTS])[(chance(i, j, 2.0) * 9.99).astype(int)]
        base[s] = np.where((chance(i, j) < 0.88)[:, None], c, rgb("#4A5478"))
    r = m == ROOFM
    base = np.where((r & (np.modf(np.abs(x * 0.7 + 40))[0] < 0.5))[:, None], rgb("#3A7AD0"), base)
    q = m == PITS
    base = np.where((q & (y < -6.28) & (np.modf(np.abs(x * 1.5 + 40))[0] < 0.6))[:, None], rgb("#3A4058"), base)
    w = m == TENT
    base = np.where((w & (np.modf(np.abs(np.arctan2(y - np.round(y), x - np.round(x)) * 1.27 + 20))[0] < 0.5))[:, None], rgb("#F0705A"), base)
    return dict(base=base, gloss=np.where(q | r, 0.2, 0.03))


pic, cover, _ = shot.take(Scene(parts, surface, [((-20, -15, -0.05), (20, 24, 1.8))], SKY_, **LIGHT))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 86, 150, "#2C5A38" if DAY else "#121E3C")     # quiet woods behind the clock
# ---- the cars, seen from above, nose to the right: they turn as a picture
def car(col, two):
    def q(x, y, z):
        ay = np.abs(y)
        yield np.minimum(np.maximum(ay - np.interp(x, [-0.95, -0.5, 0.05, 0.5, 1.05], [0.16, 0.34, 0.30, 0.15, 0.085]), np.maximum(np.abs(x - 0.05) - 1.0, np.abs(z - 0.22) - 0.13 - 0.06 * (x < -0.2))) * 0.8, 9), 0
        yield np.minimum(box(x - 1.05, y, z - 0.12, 0.14, 0.56, 0.03, 0.01), box(x + 1.0, y, z - 0.42, 0.13, 0.46, 0.05, 0.01)), 1
        yield np.min([np.maximum(np.hypot(x - u, z - 0.17) - 0.23, np.abs(ay - 0.50) - 0.12) for u in (0.62, -0.66)], 0), 2
        yield ball(x + 0.12, y, z - 0.42, 0.155), 3
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (col, two, "#22222A", two)])[m].copy()
        base = np.where(((m == 0) & (np.abs(y) < 0.05))[:, None], rgb(two), base)
        base = np.where(((m == 0) & (np.hypot((x + 0.08) / 0.30, y / 0.17) < 1) & (z > 0.3))[:, None], rgb("#22222A"), base)
        return dict(base=base, gloss=np.where(m == 2, 0.05, 0.4))
    return Scene(q, f, [((-1.25, -0.7, 0), (1.25, 0.7, 0.7))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.2, "sun": (0.0, 0.1, 1.0)})


cs_ = Shot(shot.at, (0, 0, 40), 0, 8.6, 8, 8, wide=24, cell=shot.cell)
CARS = [("#E03A40", "#FFFFFF"), ("#2A6AD8", "#F8D040"), ("#F8C020", "#22222A"), ("#28A070", "#FFFFFF"), ("#F07A28", "#2A3A6A"), ("#8A4AC8", "#A8F0E0")]
PC = [cs_.take(car(*c)) for c in CARS]
PC = [(a, b > 0.45) for a, b, _ in PC]
sheet = Sheet([(pic, mask)], 84, (wall_,))
paints = Sheet(PC, 48)
kit.OWN.update(paints.ink.values())
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
OUT = np.stack([TAN[:, 1], -TAN[:, 0]], 1)
V_ = 1 / (0.35 + np.clip(np.convolve(np.concatenate([BEND[-12:], BEND, BEND[:12]]), np.ones(25) / 25, "valid") * -1.4 + 0.65, 0.2, 1))   # slower in the bends
TT = np.concatenate([[0], np.cumsum(V_)])
TT /= TT[-1]
for i, (a, b) in enumerate(PC):
    off = 0.30 * (1 if i % 2 else -1)
    def spot(t, off=off, i=i):
        k = np.interp(t % 1, TT, np.arange(M + 1)) % M
        j = int(k)
        w = k - j
        e = off * math.cos(6.28319 * (t + i * 0.17))
        q = PTS[j] * (1 - w) + PTS[(j + 1) % M] * w + (OUT[j] * (1 - w) + OUT[(j + 1) % M] * w) * e
        return shot.spot(float(q[0]), float(q[1]), 0.2)
    layers.append(lone(paints.rows(a, b), paints.ink, C, 0.5, shot.at, (0, 0), (0.5, 0.5), moves=along(24 if i > 9 else 12, spot, 96, phase=-(0.045 * i + 0.02 * (i % 3)) % 1)))
if DAY:                                                          # shadows of clouds go over it
    pass
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.0)
