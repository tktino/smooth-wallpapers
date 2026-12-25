"""Writes live.json: an old map on a wall: a little ship sails round it, a sea serpent dives, waves roll. Compass, candle and spyglass on the table below. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.3, 13), 0, 40, 205, 95)
FLOOR, WALL, MAP, WOOD, BRASS, FACE, WAX, IRON, BOOK, PAGE, COIN, ROPE = range(12)
LO, HI, HALF = 1.42, 4.30, 2.30


def edge(x, y):
    """How far a point is inside the torn edge of the map."""
    t = 0.10 * (rough(x * 2.2, y * 2.2, 3.0) - 0.5) + 0.05 * (rough(x * 8, y * 8, 5.0) - 0.5)
    return np.minimum(HALF - np.abs(x), np.minimum(HI - y, y - LO)) + t


def parts(x, y, z):
    top = box(x, y + 0.06, z - 0.6, 8, 0.06, 2.1, 0.02)
    yield top, WOOD
    yield z + 1.62, WALL
    curl = 0.10 * np.clip(np.abs(x) - 1.75, 0, 1) ** 2 * 3 + 0.05 * np.sin(x * 1.9 + y) + 0.05
    yield np.maximum(np.abs(z + 1.55 - curl) - 0.018, -edge(x, y)) * 0.6, MAP
    for a in (-1, 1):                                            # a rod above it, and one below
        yield np.minimum(tube(np.hypot(y - HI - 0.02, z + 1.45), np.abs(x) - 1.28, 0.055, 1.28), ball(np.abs(x) - 2.62, y - HI - 0.02, z + 1.45, 0.11)), WOOD
    yield tube(np.hypot(y - LO + 0.02, z + 1.45), np.abs(x) - 1.28, 0.05, 1.28), WOOD
    # a compass, open
    r = np.hypot(x + 0.12, z - 1.28)
    yield np.maximum(tube(r, y - 0.07, 0.40, 0.07, 0.02), -tube(r, y - 0.14, 0.34, 0.04)), BRASS
    yield tube(r, y - 0.085, 0.34, 0.012), FACE
    Y, Z = spin(y - 0.42, z - 0.86, 18)
    yield np.maximum(np.maximum(np.hypot(x + 0.12, Y) - 0.40, np.abs(Z) - 0.035), -np.maximum(np.hypot(x + 0.12, Y) - 0.34, 0.01 - Z)), BRASS
    # a candle in a dish, a pile of books, a spyglass over them, coins
    yield candle(x, y, z, (1.75, 0.06, 0.55), 0.86, 0.12), WAX
    yield turned(np.hypot(x - 1.75, z - 0.55), y, [(0, 0.20), (0.03, 0.34), (0.09, 0.38)], False), BRASS
    for i, (a, w, h, g) in enumerate(((0.0, 0.78, 0.13, 4), (0.05, 0.66, 0.11, -6))):
        X, Z = spin(x + 1.62 - a, z - 0.35, g)
        b = y - 0.13 - 0.25 * i
        yield np.minimum(box(X, np.abs(b) - h + 0.02, Z, w, 0.02, 0.44, 0.01), box(X + w - 0.03, b, Z, 0.03, h, 0.44, 0.02)), BOOK + 10 + i
        yield box(X, b, Z, w - 0.05, h - 0.03, 0.40), PAGE
    X, Y = spin(x + 1.58, y - 0.62, 7)
    q = np.hypot(Y, z - 0.42)
    yield np.maximum(q - np.interp(X, [-0.75, -0.25, -0.24, 0.22, 0.23, 0.78], [0.085, 0.085, 0.11, 0.11, 0.14, 0.14]), np.abs(X) - 0.78) * 0.8, IRON
    yield np.min([tube(np.hypot(q - 0.0, X - a) * 0 + q, X - a, r_, 0.035) for a, r_ in ((-0.74, 0.105), (-0.24, 0.128), (0.23, 0.158), (0.76, 0.158))], 0), BRASS
    c = None
    for i in range(9):
        a, b = 0.72 + 0.62 * float(chance(i, 1.0)), 1.12 + 0.62 * float(chance(i, 2.0))
        e = tube(np.hypot(x - a, z - b), y - 0.022 - 0.045 * (i % 3 == 0), 0.105, 0.02)
        c = e if c is None else np.minimum(c, e)
    yield c, COIN


def land(x, y):
    """Islands: above 0 is land."""
    d = None
    for a, b, r, s in ((-1.25, 3.35, 0.72, 1.3), (1.30, 3.30, 0.62, 1.1), (1.45, 2.05, 0.46, 1.3), (-1.55, 2.02, 0.40, 1.2), (0.05, 2.30, 0.22, 1.2)):
        e = r - np.hypot((x - a) / s, y - b)
        d = e if d is None else np.maximum(d, e)
    return d + 0.62 * (rough(x * 2.4, y * 2.4, 9.0) - 0.5)


def ink_marks(x, y):
    """Little mountains, woods and a dotted way: 1 where there is ink."""
    out = np.zeros(len(x), bool)
    for a, b, s in ((-1.75, 3.55, 1), (-1.45, 3.75, 1.2), (-1.12, 3.62, 1), (-1.60, 3.28, 0.8), (1.05, 3.55, 1), (1.40, 3.72, 1.15), (1.75, 3.45, 0.9), (1.60, 2.18, 0.8), (1.28, 2.20, 0.7)):
        u, v = (x - a) / s, (y - b) / s
        r = 0.20 - np.abs(u) * 1.15
        out |= (np.abs(v - r) < 0.028) & (v > -0.02) | (u > 0) & (v < r) & (v > 0) & (np.modf(np.abs(u * 16 + v * 5 + 20))[0] < 0.42)
    for a, b in ((-0.95, 3.18), (-0.78, 3.28), (-1.12, 3.05), (-0.70, 3.08), (0.92, 3.10), (1.10, 3.00), (-1.70, 2.08), (-1.52, 1.98), (-1.36, 2.12)):
        out |= (np.abs(np.hypot(x - a, y - b) - 0.062) < 0.022) | (np.abs(x - a) < 0.014) & (np.abs(y - b + 0.10) < 0.05)
    return out


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#6E4A34", "#7E5A48", "#E8CC98", "#6E4630", "#E0A848", "#F6ECD4", "#F6E6C0", "#3A3442", "#7A2E38", "#E8D8B4", "#F0C050", "#B89A68"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 6 + ["#7A2E38", "#2F5E6A"]])[m].copy()
    emit = np.zeros_like(base)
    w = m == WALL
    base = np.where(w[:, None], base * planks(x, y, 0.62, 4.0, 2.0)[:, None] * 1.05, base)
    t = (m == WOOD) & (y < 0.2)
    base = np.where(t[:, None], base * planks(z, x, 0.46, 3.4)[:, None] * 1.25, base)
    base = np.where(((m == WOOD) & (y > 0.2))[:, None], base * grain(p, 0.7)[:, None], base)
    k = m == MAP
    e = edge(x, y)
    paper = mix(rgb("#D8B47A"), rgb("#F4E0B4"), np.clip(rough(x * 1.7, y * 1.7) * 1.3 - 0.1, 0, 1)) * (0.92 + 0.16 * rough(x * 9, y * 9))[:, None]
    l = land(x, y)
    sea = mix(rgb("#3E9AA0"), rgb("#7ACABC"), rough(x * 2, y * 2, 4.0))
    c = np.where((l < 0)[:, None], paper * 0.22 + sea * 0.78, mix(paper, rgb("#A8B868"), np.clip(l * 2.2, 0, 0.65)))
    shore = np.abs(l) < 0.030
    rings = (l < 0) & (l > -0.24) & (np.modf(np.abs(l * 14))[0] < 0.22)
    c = np.where(rings[:, None], c * 0.80, c)
    ink = shore | ink_marks(x, y) & (l > 0)
    way = np.hypot(x + 0.05, (y - 2.95) * 0.9)
    # a rose of the winds in the corner, a frame, a line that is folded
    u, v = x - 0.10, y - 3.72
    r, a = np.hypot(u, v), np.arctan2(v, u)
    star = r < 0.10 + 0.24 * np.abs(np.cos(a * 2)) ** 7 + 0.10 * np.abs(np.sin(a * 2)) ** 7
    ink |= star & (np.modf(np.abs(a / 6.28319 * 8 + 16))[0] < 0.5) | (np.abs(r - 0.27) < 0.014) | star & (np.abs(r - 0.10) < 0.016)
    frame = (np.abs(e - 0.13) < 0.016) | (np.abs(e - 0.19) < 0.010)
    ink |= frame
    c = np.where(ink[:, None], rgb("#5E3A28"), c)
    fold = np.minimum(np.abs(np.abs(x) - 0.78), np.abs(y - 2.86)) < 0.016
    c = np.where(fold[:, None], c * 0.86, c)
    c = c * np.clip(0.62 + e * 3.4, 0.62, 1)[:, None]
    cross = (np.abs(np.abs(x - 1.62) - np.abs(y - 1.92)) < 0.028) & (np.abs(x - 1.62) < 0.11)
    c = np.where(cross[:, None], rgb("#C83A34"), c)
    base = np.where(k[:, None], c, base)
    f = m == FACE
    a, r = np.arctan2(z - 1.28, x + 0.12), np.hypot(x + 0.12, z - 1.28)
    base = np.where((f & (r > 0.24) & (r < 0.31) & (np.modf(np.abs(a / 6.28319 * 16 + 16.25))[0] < 0.4))[:, None], rgb("#5E3A28"), base)
    base = np.where((m == PAGE)[:, None], base * (0.78 + 0.3 * (np.modf(np.abs(y * 34))[0] < 0.6))[:, None], base)
    wax = m == WAX
    emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(0.92 - y, 0, 2) * 3.2))[:, None], emit)
    return dict(base=base, emit=emit, gloss=((m == BRASS) | (m == COIN)) * 0.8 + (m == IRON) * 0.5, thin=wax * 0.3)


scene = Scene(parts, surface, [((-8.2, -0.14, -1.70), (8.2, 6.8, 2.75))], fade([(0, "#38242E"), (1, "#241A2E")]), sun=(-0.35, 0.55, 0.76), warm="#C8B4E0", bright=0.62, cool="#6A5A98", dim=0.62, lamps=[((1.75, 1.45, 1.25), "#FFB04A", 3.4), ((-1.6, 3.0, 2.6), "#FFC070", 2.4)])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 30)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
C = shot.cell
at_ = lambda x, y: tuple(round(v, 1) for v in shot.spot(x, y, -1.45))
INKS = {"k": "#5E3A28", "w": "#F8ECD0", "r": "#C84A3A", "b": "#8A5A38", "g": "#8A4A78", "l": "#E8F0D8", "y": "#F0C050"}
kit.OWN.update([*INKS.values(), "#F4F0D8", "#D8403A", "#3E4E68"])      # ink looks the same in any light
# the ship goes round between the islands; it looks where it sails
SHIP = ["......k..r....", "......krrr....", "...ww.k.ww....", "..www.kwwww...", ".wwww.kwwwww..", ".wwww.kwwwww..", "......k.......", "k....bkb...kk.", "kbbbbbbbbbbbk.", ".kbybbybbybk..", "..kkkkkkkkk..."]
way = lambda t: (-0.06 + 0.52 * math.cos(6.28319 * t), 2.86 + 0.50 * math.sin(6.28319 * t))
mid = at_(-0.06, 2.86)
def sail(t):
    a, b = at_(*way(t))
    return a - mid[0], b - mid[1]
for flip, seen in ((True, ((0, 1), (0.5, 0), (1, 0))), (False, ((0, 0), (0.5, 1), (1, 1)))):
    rows = [r[::-1] for r in SHIP] if flip else SHIP
    layers.append(pixels(rows, INKS, C, 0.43, shot.at, mid, (0.5, 0.8), moves=[*along(24, sail, 24, turn=False), move("turn", 4, -5, 5, -5), move("alpha", 24, *seen, ease="step")]))
# the serpent comes up, looks around, goes down
HUMPS = [["...........ggg..", "..........gwkgg.", "..........gggggr", "....ggg...ggg...", "...ggggg..ggg...", "..ggl.lgg.gll...", "l.gg...ggggg.lll", ".lll.lll.lll.ll."], ["...........ggg..", "..........gwkgg.", "..........ggggg.", "...ggg....ggg...", "..ggggg..ggg....", ".ggl.lgg.gll....", ".gg...ggggg.lll.", "lll.lll.lll.lll."]]
sx, sy = at_(-0.62, 2.32)
layers += frames(HUMPS, INKS, C, 0.5, 0.42, shot.at, (sx, sy), moves=[move("x", 24, (0, -4), (0.5, 6), (1, -4)), move("alpha", 12, (0, 0), (0.06, 1), (0.55, 1), (0.62, 0), (1, 0))])
# waves, drawn with the pen
for i, (x, y) in enumerate(((-0.55, 2.78), (0.62, 2.62), (0.52, 1.78), (-0.62, 1.72), (0.95, 2.52), (-0.30, 3.30), (0.45, 3.25), (-2.02, 2.62), (2.02, 2.75), (-1.05, 2.58))):
    a, b = at_(x, y)
    layers.append(pixels([".kk...kk..", "k..kkk..kk"], {"k": "#F4F0D8"}, C, 0.41, shot.at, (a, b), moves=[move("x", (4, 6, 8)[i % 3], -4, 4, -4, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0.3, 0.95, 0.3, phase=i * 0.37 % 1)]))
# the needle of the compass looks for north
nx, ny = shot.spot(-0.12, 0.10, 1.28)
layers.append(pixels(["rrrrrrrrkwwwwwwww"], {"r": "#D8403A", "k": "#3A2A30", "w": "#3E4E68"}, C, 0.47, shot.at, (round(nx, 1), round(ny, 1)), moves=[move("turn", 12, (0, -4), (0.12, 7), (0.22, -8), (0.34, 5), (0.46, -3), (0.6, 2), (1, -4))]))
fx, fy = shot.spot(1.75, 0.94, 0.55)
layers += halo(shot.at, [(round(fx, 1), round(fy - 8, 1), 112)], "#FFB45A", 0.32)
layers += burning(shot.at, (round(fx, 1), round(fy + 3, 1)), C, 0.85, 0.2, 0.45)
write(__file__, layers + [shot.under("#3A2430" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=2)
