"""Writes live.json: Sixteen pendulums of glass on a stand of walnut; they swing at their own pace, fall out of step and meet again. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 48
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


AT = (0.5, 0.305)
SKY_ = fade([(0, "#F4E8D8"), (1, "#D8D4E0")]) if DAY else fade([(0, "#5A4060"), (1, "#141838")])
shot = Shot(AT, (0, -1.9, 15), 0, 40, 18, 316, wide=460)
C = shot.cell
U = shot.scale * C                                                  # units of one metre
WALL, WOODM, BRASS, TABLE, BOOK, PAGE, CUP, TEA, LEAFM, POTM, PEN = range(11)
FLOOR = -4.95                                                       # the top of the table


def parts(x, y, z):
    yield z + 1.5, WALL
    yield box(x, y - FLOOR + 0.2, z - 4.4, 12, 0.2, 5.8, 0.02), TABLE
    yield np.minimum(box(np.abs(x) - 2.42, y + 2.35, z, 0.085, 2.55, 0.12, 0.03), box(x, y - 0.06, z, 2.60, 0.085, 0.13, 0.03)), WOODM
    yield np.minimum(box(x, y - FLOOR - 0.10, z, 2.70, 0.11, 0.62, 0.04), 9), WOODM
    b = np.min([np.maximum(np.hypot(np.abs(x) - 2.42, z) - 0.15, np.abs(y + 4.68) - 0.05), box(np.abs(x) - 2.42, y - 0.06, z, 0.115, 0.115, 0.16, 0.02), stick(x, y, z, (-2.4, -0.055, 0.06), (2.4, -0.055, 0.06), 0.022),
                box(x, y - FLOOR - 0.10, z - 0.63, 0.40, 0.055, 0.015, 0.005)], 0)
    yield b, BRASS
    # an open notebook with a pencil, a cup of tea, a small plant
    X, Z = spin(x + 0.75, z - 3.6, -14)
    Y = y - FLOOR
    yield box(X, Y - 0.025, Z, 1.16, 0.022, 0.80, 0.02), BOOK
    arch = 0.10 * np.exp(-((np.abs(X) - 0.22) / 0.30) ** 2) * (np.abs(X) > 0.02)
    yield np.maximum(np.maximum(np.abs(X) - 1.09, np.abs(Z) - 0.74), np.maximum(Y - 0.075 - arch, -Y)) * 0.7, PAGE
    A, B = spin(x - 0.10, z - 3.55, 38)
    yield np.maximum(np.hypot(B, Y - 0.17) - 0.045, np.abs(A) - 0.62) * 0.9, PEN
    r = np.hypot(x - 1.36, z - 3.0)
    cu = np.maximum(r - 0.30 - 0.07 * np.clip(Y / 0.62, 0, 1), np.abs(Y - 0.34) - 0.32)
    cu = np.maximum(cu, -np.maximum(r - 0.31, 0.12 - Y))
    h = np.hypot(np.hypot(x - 1.76, Y - 0.34) - 0.17, z - 3.0) - 0.045
    sa = np.maximum(np.abs(Y - 0.035 - 0.05 * np.clip(r - 0.3, 0, 1)) - 0.022, r - 0.62)
    yield np.min([cu, np.maximum(h, 0.33 - r), sa], 0) * 0.85, CUP
    yield np.maximum(r - 0.325, np.abs(Y - 0.52) - 0.015), TEA


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFEFD8" if DAY else "#5C5C9C", "#7A4A30", "#E0B050", "#C08858", "#3A6A8A", "#FFF8EA", "#F4F0F0", "#B8642C", "#58A868", "#F0A048", "#F0A83C")])[m].copy()
    t = m == WALL
    k = rough(x * 0.7, y * 0.7, 1.0, 4)
    base[t] = (base * (0.95 + 0.10 * k)[:, None])[t]
    if DAY:                                                         # the light of a window with four panes, and the leaves in front of it
        u, v = x + 0.55 * (y + 2.5) * 0.5 - 0.3, y + 2.75
        pane = (np.abs(np.abs(u) - 0.98) < 0.86) & (np.abs(np.abs(v) - 0.98) < 0.86)
        lf = rough(x * 1.5 + 4, y * 1.5, 2.0, 3) > 0.60
        base[t & pane & ~(lf & (u > 0.2))] *= V(1.17, 1.12, 1.00)
        base[t & ~pane] *= 0.955
    g = rough(x * 1.2, y * 9 if False else z * 1.2, y * 1.2, 2)
    t = m == WOODM
    up = np.abs(np.abs(x) - 2.42) < 0.12
    s = np.where(up & (y > -4.7) & (y < -0.05), rough(x * 22, y * 1.3, z * 22, 3), rough(x * 1.3, y * 22, z * 22, 3))
    base[t] = mix(rgb("#5A3020"), rgb("#A0663E"), s)[t]
    t = m == TABLE
    q = np.floor(z / 0.95 + 20)
    s = rough(x * 0.55 + 7 * q, z * 7.5, 1.0, 4)
    c = mix(rgb("#A46A40"), rgb("#D8A070"), np.clip(s * 1.5 - 0.25, 0, 1)) * (0.90 + 0.18 * chance(q))[:, None]
    c = np.where((np.modf(z / 0.95 + 20)[0] < 0.025)[:, None], c * 0.5, c)
    base[t] = c[t]
    t = m == PAGE
    X, Z = spin(x + 0.75, z - 3.6, -14)
    ink = np.zeros(len(p), bool)
    for i in range(6):                                              # a drawing of the pendulums on the left, waves on the right
        ink |= (np.abs(X + 0.92 - i * 0.13 - (Z + 0.5) * (0.05 + 0.05 * i)) < 0.012) & (Z > -0.5) & (Z < 0.45 - i * 0.11)
        ink |= np.hypot(X + 0.92 - i * 0.13 - (0.95 - i * 0.11) * (0.05 + 0.05 * i), Z - 0.45 + i * 0.11) < 0.045
    ink |= (np.abs(Z + 0.51) < 0.014) & (X > -0.98) & (X < -0.2)
    for i in range(3):
        ink |= (np.abs(Z + 0.42 - i * 0.42 - 0.13 * np.sin(X * (9 + 3 * i))) < 0.017) & (X > 0.14) & (X < 0.98)
    base[t & ink] = rgb("#3A4A80")
    base[t & (np.abs(X) < 0.02)] *= 0.7
    t = m == PEN
    A, _ = spin(x - 0.10, z - 3.55, 38)
    base[t & (A < -0.50)] = rgb("#F4D8B0")
    base[t & (A > 0.50)] = rgb("#F08090")
    t = m == CUP
    Y = y - FLOOR
    base[t & (np.abs(Y - 0.40) < 0.07) & (np.hypot(x - 1.36, z - 3.0) > 0.30)] = rgb("#58A0B0")
    return dict(base=base, gloss=np.where(m == BRASS, 0.85, np.where((m == WOODM) | (m == CUP), 0.30, np.where(m == TABLE, 0.18, np.where(m == TEA, 0.6, 0.03)))))


LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF0D4" if DAY else "#8890E0", bright=1.30 if DAY else 0.42, cool="#DCDCF4" if DAY else "#4A4A98", dim=0.92 if DAY else 0.60)
LAMPS = [] if DAY else [((-2.9, -1.2, 3.4), "#FFB468", 3.0)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-12, -5.6, -1.7), (12, 0.6, 10.2))], SKY_, lamps=LAMPS, **LIGHT), None)
mask = cover > 0.5
wall_ = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[2:8, 100:360].reshape(-1, 3), 0))
kit.OWN.add(wall_)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]]
bay = np.tile(BAYER, (pic.shape[0] // 4 + 1, pic.shape[1] // 4 + 1))[:pic.shape[0], :pic.shape[1]] + 0.5
w_ = np.array([int(wall_[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
bare = (np.abs(xx - 230) > 108) | (yy < 6)
pic = np.where((bay > yy / 26)[..., None] & bare[..., None], w_, pic)
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.2)

# ---- the balls: colored glass around a bright heart, each in its own light
N = 16
STOPS = ("#F25C54", "#F7A24E", "#F4D058", "#4FB38A", "#4A9AD0", "#7A62CC")
def hue_(t):
    k = min(4, int(t * 5))
    return mix(rgb(STOPS[k]), rgb(STOPS[k + 1]), np.array(t * 5 - k))
line = "#8A7A78" if DAY else "#6A6488"
kit.OWN.update([line, "#5A4038", "#0C0A20"])
dark = "#5A4038" if DAY else "#0C0A20"
shades, hung = [], []
for i in range(N):
    swings = 12 + i                                                 # whole swings in one loop: that brings them together again
    long = 268 * (12 / swings) ** 1.15 / U
    t = i / (N - 1)
    x = -2.18 + 4.36 * t
    r = 0.165
    def glass(X_, Y_, Z_, t=t):
        q = np.clip(0.55 * X_ - 0.70 * Y_ + 0.25 * Z_, 0, 1)          # light gathers on the far side, as in glass
        return np.minimum(hue_(t) * (0.85 + 1.1 * q ** 2)[:, None] + 0.10 * (q ** 3)[:, None], 1)
    (bp, bm), = orb(7.3, glass, 1, sun=(-0.50, 0.62, 0.60), warm="#FFF6E8" if DAY else "#C8C0F0", bright=1.15 if DAY else 0.80, cool="#B0B0D8" if DAY else "#8080D0", gloss=0.9)
    h_, w_2 = bm.shape
    bp, bm = np.pad(bp, ((2, 0), (0, 0), (0, 0))), np.pad(bm, ((2, 0), (0, 0)))
    for a_, b_ in ((1, 0), (1, 1), (2, 0), (2, 1)):                   # a small ring of brass on top
        bp[a_, w_2 // 2 - 1 + b_], bm[a_, w_2 // 2 - 1 + b_] = np.array([0.93, 0.78, 0.44]) if b_ == 0 else np.array([0.66, 0.48, 0.24]), True
    bc = bm.astype(F)
    sh = Sheet([(bp, bc > 0.5)], 14)
    kit.OWN.update(sh.ink.values())
    M_ = 20
    th = [17 * math.cos(2 * math.pi * j / M_) for j in range(M_ + 1)]
    m = [move("turn", L / swings, *[round(q, 2) for q in th], ease="line")]
    X = round(x * U, 1)
    lu = long * U
    k_ = 0.90                                                       # a shadow is a little smaller, down and to the right
    shades.append(path(rect(-0.8, 0, 1.6, round(lu * k_, 1)) + oval(0, round(lu * k_, 1), 10.4), dark, 0.22, AT, (X * k_ + 30, 26), alpha=0.13 if DAY else 0.30, moves=m))
    hung.append(path(rect(-0.75, 2, 1.5, round(lu - 12, 1)), line, 0.3, AT, (X, 3), moves=m))
    sw = [move("x", L / swings, *[round(-lu * math.sin(math.radians(q)), 1) for q in th], ease="line"), move("y", L / swings, *[round(lu * (math.cos(math.radians(q)) - 1), 1) for q in th], ease="line")]
    hung.append(lone(sh.rows(bp, bc > 0.5), sh.ink, C, 0.3, AT, (X, round(3 + lu, 1)), (0.5, 0.56), moves=[*sw, *m]))
layers += shades + hung
# steam over the cup
from world import smoke
a, b = shot.spot(1.36, FLOOR + 0.60, 3.0)
layers += smoke(AT, (round(a, 1), round(b, 1)), C, "day" if DAY else "night", wind=8, high=40, n=3, every=8, depth=0.33)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, fps=40, still=1.1)
