"""Writes live.json: a wooden ship sails over a sea of clouds in the evening light: full sails, lanterns, ropes, a flag, whales of cloud beside it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

from world import clouds
L = 24
shot = Shot((0.5, 0.70), (0, 1.6, 15), 0, 30, 205, 90)
HULL, DECK_, MAST, SAIL, ROPE, GOLD, LAMP, FLAG, FIN, WINDOW = range(10)


def shape(x):
    """Half the width of the ship at x, and the line of its rail."""
    t = np.clip((x + 2.7) / 5.4, 0, 1)
    wide = 0.72 * np.sin(np.clip(t * 1.10 + 0.16, 0, 1) * 3.14159) ** 0.55 * np.clip((1.0 - t) * 3.4, 0, 1) ** 0.6
    rail = 0.18 + 0.62 * np.clip((t - 0.62) / 0.38, 0, 1) ** 1.7 + 0.72 * (t < 0.26) + 0.10 * (t < 0.5) + 0.04 * np.cos(t * 6)
    return wide, rail


def parts(x, y, z):
    wide, rail = shape(x)
    keel = -0.98 + 0.75 * np.clip((x - 1.1) / 1.6, 0, 1.2) ** 2 + 0.30 * np.clip((-x - 2.0) / 0.7, 0, 1.2) ** 2
    k = np.clip((y - keel) / np.maximum(rail - keel, 0.05), 0, 1)
    body = np.maximum(np.maximum(np.abs(z) - np.maximum(wide, 0.02) * k ** 0.42, np.maximum(y - rail, keel - y)), np.abs(x) - 2.72)
    body = np.maximum(body, -np.maximum(np.maximum(np.abs(z) - np.maximum(wide - 0.08, 0.0), rail - 0.16 - y), np.abs(x) - 2.5))
    yield body * 0.55, HULL
    belt = np.maximum(np.maximum(np.abs(np.abs(z) - np.maximum(wide, 0.02) * k ** 0.42) - 0.035, np.minimum(np.abs(y - rail + 0.03) - 0.035, np.abs(y - rail + 0.42) - 0.03)), np.abs(x) - 2.70)
    yield belt * 0.55, GOLD
    m = np.min([stick(x, y, z, p, q, a, b) for p, q, a, b in (((-1.25, 0.1, 0), (-1.32, 3.35, 0), 0.075, 0.045), ((0.55, 0.1, 0), (0.50, 3.95, 0), 0.085, 0.05), ((2.35, 0.62, 0), (3.75, 1.35, 0), 0.07, 0.035),
        ((-1.30, 2.75, -0.80), (-1.30, 2.75, 0.80), 0.04, 0.04), ((0.52, 3.35, -0.95), (0.52, 3.35, 0.95), 0.045, 0.045), ((0.52, 1.75, -1.0), (0.52, 1.75, 1.0), 0.045, 0.045))], 0)
    yield m, MAST
    # sails, seen from the side and a little from behind: full of wind
    def sail(x0, y0, y1, w0, w1, belly):
        t = np.clip((y - y0) / (y1 - y0), 0, 1)
        half = w0 + (w1 - w0) * t
        bow = belly * np.sin(t * 3.14159) ** 0.7 * np.clip(1 - (z / 1.0) ** 2, 0, 1)
        return np.maximum(np.maximum(np.abs(x - x0 - bow) - 0.022, np.abs(z) - half), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2) * 0.5
    s = np.minimum(sail(0.60, 1.80, 3.32, 0.98, 0.88, 0.62), sail(-1.22, 1.30, 2.72, 0.82, 0.72, 0.52))
    s = np.minimum(s, sail(0.56, 0.72, 1.72, 0.90, 0.95, 0.42))
    a, b = (x - 0.62) / 2.95, y                                  # the jib: a triangle between mast and bowsprit
    jib = np.maximum(np.maximum(y - (3.55 - 2.25 * np.clip((x - 0.7) / 2.8, 0, 1.2)), 1.05 + 0.18 * np.sin(x * 2) - y), np.maximum(0.98 - x + 0.35 * (y - 1), x - 3.6))
    s = np.minimum(s, np.maximum(jib * 0.7, np.abs(z - 0.16 * np.sin(np.clip((x - 1) / 2.5, 0, 1) * 3.14)) - 0.022))
    yield s, SAIL
    r = np.min([stick(x, y, z, p, q, 0.012) for p, q in (((0.50, 3.9, 0), (3.70, 1.33, 0)), ((-1.32, 3.3, 0), (0.50, 3.4, 0)), ((-1.32, 3.3, 0), (-2.65, 0.95, 0)), ((0.50, 3.7, 0), (-0.55, 0.25, 0.68)), ((0.50, 3.7, 0), (-0.25, 0.25, 0.70)), ((-1.3, 3.1, 0), (-2.05, 0.9, 0.6)))], 0)
    yield r, ROPE
    # cabin windows, lamps, and wings of cloth that steer in the air
    yield np.min([box(x + 2.35 - 0.36 * i, y - 0.42, z - 0.55, 0.10, 0.12, 0.2, 0.02) for i in range(3)], 0), WINDOW
    lm = np.minimum(ball(x + 2.72, y - 1.28, z, 0.10, 0.13, 0.10), ball(x - 2.42, y - 1.05, z - 0.2, 0.07, 0.09, 0.07))
    yield lm, LAMP
    yield np.minimum(np.minimum(tube(np.hypot(x + 2.72, z), y - 1.43, 0.08, 0.03), tube(np.hypot(x + 2.72, z), y - 1.12, 0.07, 0.03)), stick(x, y, z, (-2.62, 0.85, 0), (-2.72, 1.12, 0), 0.03)), GOLD
    f = np.clip((x + 1.6) / 1.9, 0, 1)
    fin = np.maximum(np.maximum(np.abs(y + 0.42 + 0.40 * (z - 0.6) + 0.06 * np.cos(x * 9)) - 0.02, np.abs(z - 1.05) - 0.62), np.maximum(-1.5 - x + 0.6 * (z - 0.5), x - 0.55 + 0.75 * (z - 0.5)))
    yield fin * 0.6, FIN
    yield ball(x - 2.62, y - 0.72, z, 0.13, 0.20, 0.10), GOLD


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#9A5E38", "#B88A58", "#7A5236", "#F8E8CC", "#5A4438", "#F0B848", "#FFD890", "#D8484A", "#E8704A", "#FFC868"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    h = m == HULL
    plank = np.floor((y + 0.12 * np.cos(x * 0.9)) * 9.5)
    base = np.where(h[:, None], base * (0.72 + 0.4 * chance(plank, np.floor(x * 1.1 + plank * 0.37)) + 0.25 * (rough(x * 3, y * 14, z * 3) - 0.5))[:, None] * np.where(np.modf(np.abs((y + 0.12 * np.cos(x * 0.9)) * 9.5 + 90))[0] < 0.14, 0.62, 1)[:, None], base)
    red = h & (y < -0.42)
    base = np.where(red[:, None], base * V(0.62, 0.62, 0.9), base)
    s = m == SAIL
    seam = np.abs(np.modf(np.abs(y * 2.6 + 20))[0] - 0.5) > 0.46
    c = base * (0.88 + 0.2 * rough(x * 3, y * 3, z * 3))[:, None] * np.where(seam, 0.84, 1)[:, None]
    stripe = s & (x < 0.9) & (np.modf(np.abs(z * 2.2 + 20.25))[0] < 0.5) & (y > 1.76)
    c = np.where(stripe[:, None], rgb("#D8544A") * (0.88 + 0.2 * rough(x * 3, y * 3, z * 3))[:, None], c)
    base = np.where(s[:, None], c, base)
    base = np.where((m == MAST)[:, None], base * grain(p, 0.7)[:, None], base)
    f = m == FIN
    base = np.where(f[:, None], base * np.where(np.abs(np.modf(np.abs(x * 3.2 + 20))[0] - 0.5) > 0.43, 0.65, 1)[:, None], base)
    emit = np.where(((m == LAMP) | (m == WINDOW))[:, None], rgb("#FFC468") * (1.2 if NIGHT else 0.35), emit)
    return dict(base=base, emit=emit, gloss=(m == GOLD) * 0.8 + h * 0.15, thin=s * 0.55 + f * 0.4)


# the ship is turned a little, so that one sees its sails
def turned_parts(x, y, z):
    X, Z = spin(x, z, 34)
    for v, m in parts(X, y, Z):
        yield v, m


def turned_surface(p, n, m):
    X, Z = spin(p[:, 0], p[:, 2], 34)
    a, b = spin(n[:, 0], n[:, 2], 34)
    return surface(np.stack([X, p[:, 1], Z], 1), np.stack([a, n[:, 1], b], 1), m)


scene = Scene(turned_parts, turned_surface, [((-4.0, -1.3, -3.4), (4.0, 4.3, 3.4))], fade([(0, "#F8B890"), (0.3, "#B878A8"), (1, "#3A3A8E")]), sun=(0.62, 0.42, 0.66), warm="#FFC89A" if NIGHT else "#FFF0D0", bright=0.95, cool="#7A6AC0", dim=0.62, lamps=[((-2.2, 1.3, 1.6), "#FFB450", 1.4)] if NIGHT else [], airy=(ROPE, LAMP))
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PALE = ("#FFD8C0", "#C890B4", "#6A5CA0") if NIGHT else ("#FFFFFF", "#DCE8F6", "#A0BCE0")
kit.OWN.update(PALE)
CL = [clouds(250, 46, 6.0, *PALE, many=4, big=0.45), clouds(230, 84, 7.0, *PALE, many=5, big=0.32, full=True)]
sheet = Sheet([(pic, mask)], 80)
cs = Sheet(CL, 40)
kit.OWN.update([*cs.ink.values(), "#D8484A", "#3A2A50"])             # these have their light already
C = shot.cell
def drift(i, y, cell, t, depth, turns=1):
    rows = cs.rows(*CL[i])
    w = len(rows[0]) * cell
    return [pixels(rows, cs.ink, cell, depth, shot.at, (round(k * w, 1), y), moves=[move("x", t, 0, -w, ease="line")]) for k in (-0.5, 0.5, 1.5)][:3]
layers = [*stars(70, 12, 0.30)] if NIGHT else []
layers += drift(0, -10, 2.2, 24, 0.20)
bob = [move("y", 8, -5, 6, -5), move("turn", 12, -1.6, 1.8, -1.6)]
ship = shot.cut(sheet, sheet.rows(pic, mask), 0.42, moves=bob)
layers += drift(1, 128, 2.9, 24, 0.30)
layers += ship
# the flag at the top
fx, fy = shot.spot(0.50 * math.cos(math.radians(34)), 3.98, 0)
for k in range(4):
    rows = []
    for j in range(9):
        r = ""
        for i in range(17):
            y0 = 1.3 * math.sin(i * 0.55 - k * 1.5708) * min(1, i / 5)
            r += "r" if 1.5 <= j - y0 < 7 - i * 0.12 and (i < 13 or abs(j - y0 - 3.9) > (i - 12) * 0.9 - 0.6) else "."
        rows.append(r)
    a, b = k / 4, (k + 1) / 4
    layers.append(pixels(rows, {"r": "#D8484A"}, C, 0.44, shot.at, (round(fx - 1, 1), round(fy + 3, 1)), (1.0, 0.45) if False else (0.0, 0.45), moves=bob + [move("alpha", 1, *([(0, 1), (b, 0), (1, 0)] if k == 0 else [(0, 0), (a, 1), (1, 1)] if k == 3 else [(0, 0), (a, 1), (b, 0), (1, 0)]), ease="step")]))
if NIGHT:
    lx, ly = shot.spot(-2.72 * math.cos(math.radians(34)), 1.28, 1.5)
    layers += [dict(l, moves=l.get("moves", []) + bob[:1]) for l in halo(shot.at, [(round(lx, 1), round(ly, 1), 70)], "#FFB45A", 0.34, every=6, levels=4)]
# clouds shaped like whales jump beside it, and small birds go along
WHALE = ["............ww......", "......wwwwwwww......", "...wwwwwwwwwwwww....", "..wwwwwwwwwwwwwwww..", ".wwkwwwwwwwwwwwwwwww", ".wwwwwwwwwwwwwww.www", "..llllllllwwwww...ww", "...llllllllww....www", ".....lllwww.....ww..", "......www..........."]
for i, (x0, y0, t, ph, s) in enumerate(((118, 52, 12, 0.10, 1.5), (-122, 66, 12, 0.62, 1.9))):
    rise_ = [(0, 70), (0.05, 70), (0.24, 0), (0.30, -4), (0.36, 0), (0.55, 70), (1, 70)]
    layers.append(pixels(WHALE, {"w": PALE[1], "k": "#3A2A50", "l": PALE[0]}, C * s, 0.36, shot.at, (x0, y0), moves=[move("y", t, *rise_, phase=ph), move("x", t, (0, 34), (0.05, 34), (0.55, -34), (0.57, -34), (0.95, 34), (1, 34), phase=ph), move("turn", t, (0, 30), (0.05, 30), (0.55, -34), (0.57, -34), (0.95, 30), (1, 30), phase=ph), move("alpha", t, (0, 0), (0.05, 0), (0.09, 1), (0.50, 1), (0.55, 0), (1, 0), phase=ph)]))
layers += drift(1, 176, 3.4, 12, 0.55)
BIRD = [["b.....b", ".bb.bb.", "...b..."], [".......", "bbb.bbb", "...b..."], ["...b...", ".bb.bb.", "b.....b"], [".......", "bbb.bbb", "...b..."]]
kit.OWN.add("#FFF4EC")
for i, (x, y) in enumerate(((112, -212), (128, -200), (98, -196))):
    layers += frames(BIRD, {"b": "#FFF4EC"}, C * 0.85, 0.2, 0.5, shot.at, (x, y), moves=[move("x", 12, -9, 8, -9, phase=i * 0.2), move("y", 8, 6, -6, 6, phase=i * 0.3)])
low = PALE[2]
write(__file__, layers + [path(rect(-2000, 300, 4000, 2500), low, 0.56, shot.at)], ["#1A1C5A", "#3E347E", "#8A5E9E", "#F0A890"], [0, 0.35, 0.58, 0.85], L, still=2)
