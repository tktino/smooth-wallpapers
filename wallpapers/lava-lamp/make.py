"""Writes live.json: A lamp from the seventies: warm wax goes up, cools down and comes back, in a corner with a wall of circles in wood and wool. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]


AT = (0.5, 0.86)
SKY_ = fade([(0, "#F4DCC0"), (1, "#D8B8A8")]) if DAY else fade([(0, "#5A2A58"), (1, "#1A1038")])
shot = Shot(AT, (0, 2.9, 13), 0, 52, 262, 78, wide=440)
C = shot.cell
U = shot.scale * C
WALL, TABLE, METAL, GLASS, BOOKM, PAPER, VASE, LEAFM, RADIO, GRILL, KNOB, DOILY = range(12)
LINE = [(0.0, 0.62), (0.10, 0.62), (0.16, 0.55), (0.62, 0.30), (0.70, 0.29), (1.12, 0.52)]                    # the foot
TOP = [(3.72, 0.285), (3.80, 0.30), (3.86, 0.30), (4.32, 0.17), (4.36, 0.10)]                                  # the cap


def rad(y):
    """How wide the glass is."""
    return np.interp(y, [1.05, 1.5, 3.8], [0.50, 0.545, 0.275])


def parts(x, y, z):
    yield z + 1.6, WALL
    yield box(x, y + 0.14, z - 0.9, 9, 0.14, 2.3, 0.03), TABLE
    r = np.hypot(x, z)
    a = np.maximum(r - np.interp(y, [p[0] for p in LINE], [p[1] for p in LINE]), np.maximum(-y, y - 1.12)) * 0.8
    b = np.maximum(r - np.interp(y, [p[0] for p in TOP], [p[1] for p in TOP]), np.maximum(3.70 - y, y - 4.36)) * 0.8
    yield np.minimum(a, b), METAL
    yield np.maximum(r - rad(y), np.maximum(1.08 - y, y - 3.74)) * 0.8, GLASS
    yield np.maximum(r - 0.95 - 0.05 * np.abs(np.sin(np.arctan2(z, x) * 14)), np.abs(y - 0.012) - 0.012) * 0.8, DOILY
    # a pile of books on the left, with a plant on it
    X, Z = spin(x + 1.62, z - 0.25, 12)
    bs = [box(X - 0.04 * i, y - 0.10 - 0.19 * i, Z, 0.62 - 0.05 * i, 0.088, 0.46, 0.012) for i in range(3)]
    pg = [box(X - 0.04 * i + 0.02, y - 0.10 - 0.19 * i, Z - 0.03, 0.62 - 0.05 * i, 0.064, 0.46, 0.004) for i in range(3)]
    yield np.max([np.min(bs, 0), -np.min([box(X - 0.04 * i + 0.62 - 0.05 * i, y - 0.10 - 0.19 * i, Z, 0.05, 0.062, 0.7) for i in range(3)], 0)], 0), BOOKM
    yield np.min(pg, 0) + 0.02, PAPER
    X, Z = x + 1.58, z - 0.22
    yield np.maximum(np.hypot(X, Z) - np.interp(y, [0.57, 1.0], [0.20, 0.29]), np.abs(y - 0.78) - 0.21) * 0.9, VASE
    yield leaves(X, y, Z, (0, 0.95, 0), 9, 0.80, 0.19, up=1.35, fall=0.7, seed=5.0), LEAFM
    # a small radio on the right
    X, Z = spin(x - 1.66, z - 0.15, -14)
    yield box(X, y - 0.56, Z, 0.62, 0.48, 0.26, 0.08), RADIO
    yield box(X + 0.18, y - 0.58, Z - 0.26, 0.34, 0.34, 0.02, 0.02), GRILL
    k = np.maximum(np.hypot(X - 0.40, y - 0.72) - 0.13, np.abs(Z - 0.30) - 0.06)
    k = np.minimum(k, np.maximum(np.hypot(X - 0.40, y - 0.38) - 0.08, np.abs(Z - 0.29) - 0.05))
    yield np.min([k, stick(X, y, Z, (0.45, 1.0, 0), (0.80, 2.0, -0.1), 0.014), ball(X - 0.80, y - 2.0, Z + 0.1, 0.03), np.maximum(np.abs(np.hypot(X, (y - 1.02) * 1.3) - 0.42) - 0.03, np.maximum(1.02 - y, np.abs(Z) - 0.05)) * 0.7], 0), KNOB


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A5038", "#B4744A", "#D8B070", "#FF9A50", "#4A8A90", "#FFF4DC", "#F0E4D0", "#58A060", "#F0A040", "#5A3A30", "#F0E8DC", "#FFF4E4")])[m].copy()
    emit = np.zeros_like(base)
    t = m == WALL                                                   # wallpaper: circles in circles, every other row shifted
    a, b = 1.02, 1.02
    j = np.round((y - 0.42) / b)
    u = x / a + 0.5 * (j % 2)
    i = np.round(u)
    q = np.hypot((u - i) * a, y - 0.42 - j * b)
    c = np.broadcast_to(rgb("#E8B888" if DAY else "#5E2C48"), base.shape).copy()
    for r_, h in ((0.485, "#F4D8B0" if DAY else "#7A3A4E"), (0.40, "#E08850" if DAY else "#A85040"), (0.29, "#F6E4C4" if DAY else "#5A2846"), (0.20, "#C85A44" if DAY else "#D07A44"), (0.10, "#F8D070" if DAY else "#F0A850")):
        c[q < r_] = rgb(h)
    c *= (0.93 + 0.14 * rough(x * 16, y * 16, 0.0, 2))[:, None]
    base[t] = c[t]
    t = m == TABLE
    s = rough(x * 0.7, z * 9, y * 9, 4)
    c = mix(rgb("#8A4C2C"), rgb("#D0905C"), np.clip(s * 1.5 - 0.25, 0, 1))
    base[t] = c[t]
    t = m == METAL
    base[t & ((np.abs(y - 0.13) < 0.02) | (np.abs(y - 1.08) < 0.03) | (np.abs(y - 3.75) < 0.025))] = rgb("#FFE4A8")
    t = m == GLASS                                                  # the light comes from below and shines through
    f = np.clip((y - 1.08) / 2.66, 0, 1)
    ra = np.abs(x) / rad(y)
    g = mix(rgb("#F0508A" if DAY else "#E03A7C"), rgb("#9A3AA0" if DAY else "#5A1E78"), f ** 0.8) * (1.05 - 0.55 * ra ** 3)[:, None]
    base[t] = 0
    emit[t] = (g * (0.92 if DAY else 0.86))[t]
    t = m == BOOKM
    i = np.clip(np.round((y - 0.10) / 0.19), 0, 2).astype(int)
    c = np.stack([rgb(q) for q in ("#3E8088", "#E0A040", "#C05848")])[i]
    X, Z = spin(x + 1.62, z - 0.25, 12)
    c[(np.abs(np.abs(X) - 0.40) < 0.02) | (np.abs(np.abs(X) - 0.46) < 0.01)] = rgb("#FFE8B8")
    base[t] = c[t]
    t = m == VASE
    zz = np.abs((np.modf(np.abs(np.arctan2(z - 0.22, x + 1.58)) * 2.6)[0] - 0.5) * 0.22 + 0.80 - y) < 0.035
    base[t & zz] = rgb("#C85A44")
    t = m == LEAFM
    base[t] = mix(rgb("#2E7A48"), rgb("#90C868"), rough(x * 7, y * 7, z * 7, 2))[t]
    t = m == GRILL
    base[t & (np.modf(np.abs(y * 16))[0] < 0.5)] = rgb("#D8A868")
    t = m == DOILY
    r = np.hypot(x, z)
    base[t & (np.modf(np.abs(np.arctan2(z, x)) * 9)[0] < 0.30) & (r > 0.72) & (r < 0.90)] *= 0.6
    return dict(base=base, emit=emit, gloss=np.where(m == METAL, 0.85, np.where((m == VASE) | (m == KNOB) | (m == RADIO), 0.45, np.where(m == TABLE, 0.25, np.where(m == GLASS, 0.35, 0.02)))))


LIGHT = dict(sun=(-0.48, 0.60, 0.64), warm="#FFF0D8" if DAY else "#7078D0", bright=1.12 if DAY else 0.22, cool="#E8C8C0" if DAY else "#5A3A80", dim=0.78 if DAY else 0.62)
LAMPS = [((0, 2.0, 1.0), "#FF7A70", 0.8)] if DAY else [((0, 2.4, 1.1), "#FF7058", 3.6), ((0, 1.2, 1.3), "#FFA060", 1.0)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.4, -1.7), (9, 6.2, 3.3))], SKY_, lamps=LAMPS, **LIGHT), None)
mask = cover > 0.5
# up there the wall becomes plain, for the clock
wall_ = "#D8A880" if DAY else "#321632"
kit.OWN.add(wall_)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]]
bay = np.tile(BAYER, (pic.shape[0] // 4 + 1, pic.shape[1] // 4 + 1))[:pic.shape[0], :pic.shape[1]] + 0.5
w_ = np.array([int(wall_[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
tp = 262 + shot.spot(0, 4.36, 0)[1] / C
keep = (yy > tp - 1) & (np.abs(xx - 220) < np.interp(yy, [tp, tp + 3, tp + 28, tp + 32], [6, 10, 16, 17]))      # not in front of the cap
pic = np.where((bay > (yy - 6) / 74)[..., None] & ~keep[..., None] & mask[..., None], w_, pic)
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
rows_ = sheet.rows(pic, mask)
layers = shot.cut(sheet, rows_, 0.3)

# ---- the wax: drops in the light from below, darker to their upper edge
def drop(w, h, warm=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    a, b = (xx + 0.5) / w * 2 - 1, (yy + 0.5) / h * 2 - 1
    r = np.sqrt(a * a + b * b)
    v = np.clip(0.55 + 0.42 * b - 0.30 * r ** 3 + warm, 0, 1)
    c = np.where((v > 0.5)[..., None], mix(rgb("#FF8A3C"), rgb("#FFE48A"), v * 2 - 1), mix(rgb("#E8483C"), rgb("#FF8A3C"), v * 2))
    li = np.exp(-((a + 0.42) ** 2 + (b + 0.35) ** 2) / 0.05)
    return np.clip(c + 0.45 * li[..., None], 0, 1) ** (1 / 2.2), r <= 1
SIZES = [(30, 32), (24, 27), (18, 20), (13, 14), (20, 15)]
dr = [drop(w, h) for w, h in SIZES]
# the pools below and under the cap
def pool(top):
    h, w = 24, 58
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    x = (xx + 0.5 - w / 2) / 52
    y = (1.10 + (h - yy - 0.5) / 52) if not top else 3.72 - (yy + 0.5) / 52
    e = np.hypot(x / rad(y), 0)
    edge = (1.36 + 0.05 * np.cos(x * 9) + 0.05 * np.cos(x * 5 + 1)) if not top else (3.60 - 0.05 * np.cos(x * 14) - 0.03 * np.cos(x * 9 + 1))
    on = (e < 0.965) & ((y < edge) if not top else (y > edge))
    v = np.clip((0.95 - (y - 1.1) * 0.9 if not top else 0.34 + (3.72 - y) * 1.4) - 0.35 * e ** 4, 0, 1)
    c = np.where((v > 0.5)[..., None], mix(rgb("#FF8A3C"), rgb("#FFE48A"), v * 2 - 1), mix(rgb("#E8483C"), rgb("#FF8A3C"), v * 2))
    return np.clip(c, 0, 1) ** (1 / 2.2), on
pa, pb = pool(False), pool(True)
wax = Sheet([*dr, pa, pb], 26)
kit.OWN.update(wax.ink.values())
sy = lambda y: shot.spot(0, y, 0.3)[1]
def lift(i, every, y0, y1, ph, x0, x1, tilt):
    """Up slowly, a rest under the cap, down again and a rest in the warm pool."""
    w, h = SIZES[i]
    m = [move("y", every, (0, round(sy(y0), 1)), (0.10, round(sy(y0), 1)), (0.46, round(sy(y1), 1)), (0.60, round(sy(y1), 1)), (0.94, round(sy(y0), 1)), (1, round(sy(y0), 1)), phase=ph),
         move("x", every, (0, x0), (0.46, x1), (1, x0), phase=ph), move("scale", every, (0, 1.12), (0.12, 1.12), (0.46, 0.86), (0.60, 0.86), (0.94, 1.12), (1, 1.12), phase=ph),
         move("turn", every / 2, -tilt, tilt, -tilt, phase=ph)]
    return pixels(wax.rows(*dr[i]), wax.ink, C, 0.36, AT, (0, 0), moves=m)
wx = []
for a_ in ((0, 24, 1.30, 2.95, 0.00, -6, 3, 8), (1, 24, 1.28, 3.45, 0.42, 9, -2, 12), (1, 24, 1.25, 2.45, 0.72, -10, 8, 10), (2, 12, 1.25, 3.40, 0.20, 4, -6, 14), (2, 24, 1.30, 3.10, 0.55, 12, 5, 14), (3, 12, 1.30, 3.45, 0.70, -4, 5, 0), (3, 12, 1.25, 2.80, 0.05, 14, -7, 0), (4, 24, 1.25, 2.10, 0.30, 8, -9, 9)):
    wx.append(lift(*a_))
layers += wx
x_, y_ = shot.spot(0, 1.10, 0.35)
layers.append(lone(wax.rows(*pa), wax.ink, C, 0.37, AT, (0, round(shot.spot(0, 1.10, 0.35)[1], 1)), (0.5, 1), moves=[move("y", 6, 0, 1.6, 0)]))
layers.append(lone(wax.rows(*pb), wax.ink, C, 0.37, AT, (0, round(shot.spot(0, 3.72, 0.25)[1], 1)), (0.5, 0), moves=[move("y", 8, 0, -1.6, 0)]))
# metal in front of the pools, and the shine of the glass
front = np.zeros_like(mask)
xm = (np.abs(xx - 220) < 40)
r0 = int(round(262 + sy(1.16) / C))
r1 = int(round(262 + sy(3.70) / C))
front = mask & xm & (((yy > r0) & (yy < r0 + 14)) | ((yy < r1) & (yy > r1 - 14)))
lum = pic.sum(-1)
front &= np.abs(xx - 220) < 32
layers += shot.cut(sheet, sheet.rows(pic, front), 0.38)
d = ""
for s, a, b, w in ((-1, 1.55, 3.45, 0.10), (1, 1.75, 2.6, 0.05)):
    P = [(s * rad(q) * 0.80, q) for q in np.linspace(a, b, 9)]
    Q = [(s * (rad(q) * 0.80 - w * math.sin(math.pi * k / 8)), q) for k, q in enumerate(np.linspace(a, b, 9))][::-1]
    d += poly([tuple(shot.spot(u, v, 0.3)) for u, v in P + Q])
kit.OWN.add("#FFF4F0")
layers.append(path(d, "#FFF4F0", 0.40, AT, alpha=0.24))
if not DAY:
    g0, g1 = shot.spot(0, 2.2, 0.3)
    layers += halo(AT, [(0, round(g1, 1), 230)], "#FF7060", 0.16, (0.75, 1, 0.82, 1, 0.75), 12, 0.28, levels=4)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=7.0)
