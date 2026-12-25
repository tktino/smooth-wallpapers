"""Writes live.json: a wooden music box with a stone that turns on its spindle, throws its colors on the velvet and sends notes up. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
shot = Shot((0.5, 0.735), (0, 4.4, 13), 0, 30.5, 136, 97, 340, 2.4)
FINE_ = 5 / 3
TABLE, WOOD, VELVET, BRASS, MIRROR, COMB, CLOTH = range(7)


def parts(x, y, z):
    yield y + 0.0, TABLE
    # the box, open on top
    b = np.maximum(box(x, y - 0.72, z, 2.25, 0.72, 1.55, 0.05), -box(x, y - 1.05, z, 2.02, 0.80, 1.32, 0.02))
    b = np.minimum(b, box(x, y - 0.10, z, 2.36, 0.10, 1.66, 0.03))
    b = np.minimum(b, box(x, y - 1.42, z, 2.32, 0.05, 1.62, 0.02) if False else np.maximum(box(x, y - 1.42, z, 2.32, 0.05, 1.62, 0.02), -box(x, y - 1.42, z, 2.02, 0.3, 1.32)))
    # the lid stands open behind it
    Y, Z = spin(y - 1.46, z + 1.58, -14)
    lid = np.maximum(box(x, Y - 1.45, Z, 2.32, 1.45, 0.12, 0.04), -box(x, Y - 1.45, Z - 0.12, 1.98, 1.14, 0.09))
    yield np.minimum(b, lid), WOOD
    yield box(x, Y - 1.45, Z - 0.02, 1.98, 1.14, 0.02), MIRROR
    yield np.minimum(box(x, y - 0.62, z, 2.03, 0.10, 1.33) - 0.015 * np.sin(x * 14) * np.sin(z * 14), 9), VELVET
    # the works: a drum with pins, a steel comb, the spindle
    X, R = x - 1.0, np.hypot(y - 0.86, z - 0.62)
    pins = np.abs(np.modf(np.abs(x * 9))[0] - 0.5) + np.abs(np.modf(np.abs(np.arctan2(y - 0.86, z - 0.62) * 3.2 + 9))[0] - 0.5)
    drum = np.maximum(R - 0.24 - 0.028 * (pins < 0.34), np.abs(X) - 0.72)
    drum = np.minimum(drum, np.maximum(R - 0.30, np.abs(np.abs(X) - 0.76) - 0.04))
    q = np.hypot(x, z)
    spin_ = np.minimum(turned(q, y - 0.70, [(0, 0.62), (0.06, 0.66), (0.12, 0.60), (0.16, 0.30), (0.26, 0.10), (0.52, 0.055), (0.60, 0.12), (0.68, 0.20), (0.72, 0.16)]), 9)
    s = np.abs(x)
    fit_ = np.minimum(np.maximum(np.abs(np.hypot(x, y - 0.95) - 0.17) - 0.04, np.abs(z - 1.60) - 0.05), box(x, y - 1.12, z - 1.58, 0.22, 0.10, 0.05, 0.02))
    corner = np.maximum(np.maximum(1.92 - s, 1.24 - np.abs(z)), np.maximum(box(x, y - 0.72, z, 2.275, 0.74, 1.575, 0.05), 0.55 - np.abs(y - 0.72)))
    crank = np.minimum(stick(x, y, z, (2.2, 0.75, 0.4), (2.72, 0.75, 0.4), 0.05), np.minimum(stick(x, y, z, (2.72, 0.75, 0.4), (2.72, 1.18, 0.55), 0.045), ball(x - 2.86, y - 1.20, z - 0.56, 0.17, 0.11, 0.11)))
    yield np.minimum(np.minimum(drum, spin_), np.minimum(np.minimum(fit_, corner), crank)), BRASS
    yield np.maximum(box(x - 1.0, y - 0.90, z - 1.02, 0.70, 0.035, 0.20), 0.016 - np.abs(np.modf(np.abs(x * 9))[0] - 0.5) / 9) if False else box(x - 1.0, y - 0.90, z - 1.02, 0.70, 0.035, 0.20), COMB
    # a cloth under the box, its lace edge
    r = np.hypot(x * 0.80, z - 0.2)
    yield np.maximum(r - 3.15 - 0.10 * np.abs(np.sin(np.arctan2(z - 0.2, x * 0.8) * 15)), np.abs(y - 0.012) - 0.016), CLOTH


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A3626", "#8A4A2A", "#8A1E3E", "#F0BC58", "#5A6488", "#D8DCE8", "#EFE2D2")])[m].copy()
    t = m == TABLE
    plank = np.floor(z / 1.1)
    base = np.where(t[:, None], base * (0.55 + 0.75 * rough(x * 0.9 + plank * 7, z * 9, plank, 4))[:, None] * np.where(np.modf(np.abs(z / 1.1 + 40))[0] < 0.03, 0.45, 1)[:, None], base)
    w = m == WOOD
    base = np.where(w[:, None], base * (0.60 + 0.78 * rough(x * 2.0, y * 13, z * 3, 3))[:, None], base)
    Y, Z = spin(y - 1.46, z + 1.58, -14)
    front = w & (n[:, 2] > 0.7) & (y < 1.40) & (z > 1)
    # a vine of light wood in the front, and a line around it
    vine = np.abs(y - 0.76 - 0.17 * np.sin(np.abs(x) * 4.2)) < 0.028
    k = np.round(np.abs(x) / 0.30)
    fx, fy = np.abs(x) - k * 0.30, y - 0.76 - 0.17 * np.sin(k * 0.30 * 4.2)
    leaf_ = np.hypot(fx / 0.10, (fy - 0.10 * np.where(k % 2 == 0, 1, -1)) / 0.055) < 1
    line = (np.abs(np.abs(x) - 1.86) < 0.022) & (np.abs(y - 0.76) < 0.40) | (np.abs(np.abs(y - 0.76) - 0.40) < 0.022) & (np.abs(x) < 1.86)
    inlay = front & ((vine | leaf_) & (np.abs(x) > 0.34) & (np.abs(x) < 1.78) | line)
    base = np.where(inlay[:, None], rgb("#F0C890"), base)
    v = m == VELVET
    base = np.where(v[:, None], base * (0.7 + 0.5 * rough(x * 5, z * 5))[:, None], base)
    c = m == CLOTH
    r, a = np.hypot(x * 0.80, z - 0.2), np.arctan2(z - 0.2, x * 0.8)
    hole = (np.hypot(r - 2.92, (np.modf(np.abs(a / 6.28319 * 30 + 60))[0] - 0.5) * 0.62) < 0.075) | (np.hypot(r - 2.62, (np.modf(np.abs(a / 6.28319 * 45 + 90))[0] - 0.5) * 0.38) < 0.045)
    base = np.where((c & hole)[:, None], rgb("#4A2C20"), base)
    k_ = m == COMB
    base = np.where((k_ & (np.modf(np.abs(x * 9))[0] < 0.25))[:, None], rgb("#4A4E60"), base)
    mi = m == MIRROR
    emit = np.zeros_like(base)
    # the old mirror: soft, darker to its rim, with a warm lamp in it
    g = 0.35 + 0.5 * np.exp(-((x + 0.7) / 1.0) ** 2 - ((Y - 1.8) / 0.9) ** 2) + 0.10 * rough(x * 2, Y * 2)
    emit = np.where(mi[:, None], mix(rgb("#3E3560"), rgb("#D89A78"), np.clip(g - 0.25, 0, 1)) * (0.7 + 0.3 * step(1.98, 1.6, np.abs(x)))[:, None], emit)
    return dict(base=base, emit=emit, metal=(m == BRASS) * 0.9 + k_ * 0.7, gloss=w * 0.6 + t * 0.25)


sky = fade([(0, "#6A4038"), (0.5, "#3E2A40"), (1, "#1E1630")])
scene = Scene(parts, surface, [((-9, -0.02, -5), (9, 0.05, 9)), ((-2.5, 0, -1.8), (3.1, 1.62, 1.75)), ((-2.4, 1.3, -2.6), (2.4, 4.5, -1.4))], sky, sun=(-0.52, 0.62, 0.58), warm="#FFCF98", bright=1.0, cool="#8A74C0", dim=0.62, lamps=[((-3.2, 3.6, 3.0), "#FFB468", 2.6), ((0, 2.6, 0.4), "#D0B0FF", 0.9)])
WALL = "#1C1428"


def back(o, d):
    b = (-5.2 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow_ = np.exp(-((x + 3.2) / 3.0) ** 2 - ((y - 1.4) / 2.2) ** 2)
    c = mix(rgb("#2A1C36"), rgb("#A8604A"), glow_ * 0.75) * (0.85 + 0.25 * rough(x, y))[:, None]
    i, j = np.floor(x / 0.9), np.floor(y / 0.9)
    f = np.hypot(np.modf(np.abs(x / 0.9 + 40))[0] - 0.5, np.modf(np.abs(y / 0.9 + 40 + 0.5 * (i % 2)))[0] - 0.5)
    c = np.where((np.abs(f - 0.24) < 0.03)[:, None] | (f < 0.07)[:, None], c * 1.25, c)
    return mix(c, np.broadcast_to(rgb(WALL), c.shape), step(1.9, 3.7, y)), np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 18, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
# ---- the dancer: the stone from all sides, 22 pictures for one turn, and what the mirror sees of it
N, BIG = 22, 1.0
dance = []
for i in range(N):
    th = 360 * i / N
    st = Stone((0, 2.62, 0.0), 2.10, th, 0, 0.17)
    sc = Scene(lambda x, y, z, st=st: iter([(st.dist(x, y, z), 0)]), lambda p, n, m, st=st: dict(base=np.ones(p.shape, F), emit=st.look(p, n, 1.12) + 0.001), [((-1.5, 1.2, -1.5), (1.5, 4.0, 1.5))], sky)
    p, c, _ = sc.picture(110, 110, shot.eye, (0, 2.62, 0), 44, (0.5, 0.5), 3)
    dance.append((p, c > 0.5))
sheet = Sheet([(pic, mask)] + dance[::2], 90, keep=("#FFFFFF", WALL))
rows_ = sheet.rows(pic, mask)
rows_[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows_, 0.3)
mx, my = shot.spot(0, 2.62, 0)
EVERY = 4
jewel = film(sheet, dance, FINE_, EVERY, 0.6, shot.at, (round(mx, 1), round(my, 1)), (0.5, 0.5), dither=0.03)
rx, ry = shot.spot(0.1, 3.05, -1.75)
ghost = []
for i in range(0, N, 2):                                         # in the mirror: paler, smaller, turned the other way
    p, m = dance[(N - i) % N]
    q = p[::1, ::-1]
    n_ = m[::1, ::-1]
    p2 = q[::2, ::2] * 0.42 + np.array([0.22, 0.17, 0.24])
    ghost.append((p2, n_[::2, ::2]))
mirror = film(sheet, ghost, FINE_ * 1.45, EVERY, 0.45, shot.at, (round(rx, 1), round(ry, 1)), (0.5, 0.5), dither=0.03)
# ---- its colors go around: over the velvet, the wood and the cloth
fan = []
for i, c in enumerate(("#FF3A4C", "#FF8420", "#FFE02A", "#2FDB62", "#1FC6FF", "#2C66FF", "#9C3CFF")):
    ks = [j / 24 for j in range(25)]
    way = lambda k: (math.cos(6.28319 * k), math.sin(6.28319 * k))
    x_ = [(k, 128 * way(k - i * 0.030)[0]) for k in ks]
    y_ = [(k, 78 + 34 * way(k - i * 0.030)[1]) for k in ks]
    seen = [(k, 0.85 if way(k - i * 0.030)[1] > -0.2 else 0.0) for k in ks]
    fan.append(flash(shot.at, (0, 0), shot.cell, 21, c, 0.5, [move("x", EVERY, *x_, ease="line"), move("y", EVERY, *y_, ease="line"), move("alpha", EVERY, *seen, ease="line")], 0.62))
NOTE = [["...xx.", "...xxx", "...x.x", "...x..", ".xxx..", "xxxx..", ".xx..."], ["..xxxxx", "..x...x", "..x...x", "..x...x", ".xx..xx", "xxx.xxx", ".x...x."]]
notes = []
for i in range(7):
    a = i / 7
    notes.append(pixels(NOTE[i % 2], {"x": ("#FFD870", "#FF9AC0", "#8AE0FF", "#B8F09A", "#D0A8FF")[i % 5]}, FINE_, 0.8, shot.at, (round(-60 + 120 * float(chance(i, 3.0)), 1), round(my, 1)), moves=[move("y", 12, 20, -112, phase=a, ease="line"), move("x", 4, -9, 9, -9, phase=a * 3 % 1), move("alpha", 12, (0, 0), (0.12, 1), (0.72, 0.9), (1, 0), phase=a)]))
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.3, shot.at), *layers, *mirror, *halo(shot.at, [(mx, my, 95)], "#C8A0F0", 0.30, every=4, depth=0.4, levels=3), *fan, *jewel, *notes, shot.under("#4A2C20")], [WALL, WALL], [0, 1], L, still=1)
