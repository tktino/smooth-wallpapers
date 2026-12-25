"""Writes live.json: Mawlid: the Green Dome in Medina at night, strings of light between the minarets. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.80), (0, 5.0, 70), 0, 6, 238, 112)
FLOOR, STONE, GREEN, GOLD, WHITE, DARK, LAMP, POST, ARCH = range(9)                      # metres, a little less tall than in truth
MX, MZ = 9.6, -3.0
OX, OZ = -13.4, -6.0


def crest(x, y, z, top, long):
    """The row of small points on top of a wall."""
    f = np.abs(np.modf(np.abs(x) / 0.9)[0] - 0.5) * 0.9
    return np.maximum(np.maximum(f - 0.30 + (y - top) * 0.42, np.maximum(top - y, y - top - 0.7)), np.maximum(np.abs(z) - 0.12, np.abs(x) - long)) * 0.8


def parts(x, y, z):
    yield y, FLOOR
    # the wall with its arches
    yield box(x, y - 4.2, z + 4, 60, 4.2, 4.0), STONE
    f = x - np.round(x / 4.4) * 4.4
    arch = np.maximum(np.where(y > 4.4, np.hypot(f, (y - 4.4) * 0.85), np.abs(f)) - 1.35, np.abs(z) - 0.10)
    yield np.maximum(arch, -(np.where(y > 4.4, np.hypot(f, (y - 4.4) * 0.85), np.abs(f)) - 1.12)), WHITE
    yield np.maximum(np.where(y > 4.4, np.hypot(f, (y - 4.4) * 0.85), np.abs(f)) - 1.14, np.abs(z) - 0.03), ARCH
    yield box(x, y - 7.3, z, 60, 0.14, 0.16), WHITE
    yield crest(x, y, z + 0.1, 8.4, 60), WHITE
    f = x - np.round(x / 4.4 - 0.5) * 4.4 - 2.2
    yield tube(np.hypot(f, z - 0.05), y - 2.3, 0.20, 2.3, 0.03), WHITE
    # the green dome on its drum
    r, a = np.hypot(x + 1.6, z + 9), np.arctan2(z + 9, x + 1.6)
    yield tube(r, y - 10.2, 6.6, 2.6), WHITE
    yield np.abs(tube(r, y - 12.7, 6.75, 0.22)), GREEN
    yield turned(r, y, [(12.6, 6.45), (13.6, 6.55), (15.2, 6.35), (17.2, 5.6), (19.0, 4.3), (20.6, 2.6), (21.7, 1.0), (22.3, 0.30), (22.5, 0.2)]) - 0.03 * np.cos(a * 36), GREEN
    yield turned(r, y, [(22.3, 0.25), (22.7, 0.5), (23.1, 0.2), (23.5, 0.36), (23.9, 0.12), (24.4, 0.08)]), GOLD
    yield np.maximum(np.maximum(np.hypot(x + 1.6, y - 25.0) - 0.62, 0.52 - np.hypot(x + 1.6, y - 25.28)), np.abs(z + 9) - 0.12), GOLD
    # low white domes on the roof
    for cx, cz, w in ((9.4, -16, 3.0), (-12.5, -17, 3.4), (17.5, -14, 2.8), (25, -14, 2.8), (-23, -14, 2.8), (33, -14, 2.8), (-31, -14, 2.8)):
        yield np.maximum(ball(x - cx, y - 9.0, z - cz, w, w * 0.9, w), 8.4 - y), WHITE
    # the tall minaret: square, then with eight sides, then round, with galleries
    X, Z = np.abs(x - MX), np.abs(z - MZ)
    q = np.maximum(np.maximum(X, Z), (X + Z) * 0.7071)
    r = np.hypot(X, Z)
    yield box(X, y - 7.5, Z, 1.75, 7.5, 1.75, 0.05), STONE
    yield np.maximum(q - 1.45, np.abs(y - 18.0) - 3.2), STONE
    yield tube(r, y - 24.6, 1.12, 3.4), WHITE
    yield tube(r, y - 29.0, 0.80, 1.6), WHITE
    for h, w in ((15.0, 2.35), (21.3, 2.05), (28.0, 1.70)):
        yield np.maximum((q if h < 25 else r) - w + np.clip(h - y, 0, 1.3) * 0.75, np.maximum(h - 1.3 - y, y - h - 0.12)) * 0.75, WHITE
        yield np.maximum(np.abs((q if h < 25 else r) - w + 0.10) - 0.06, np.abs(y - h - 0.55) - 0.42) * 0.9, WHITE
    yield turned(r, y, [(30.5, 0.95), (30.9, 1.05), (31.6, 1.15), (32.5, 0.85), (33.2, 0.35), (33.6, 0.2)]), WHITE
    yield turned(r, y, [(33.5, 0.2), (33.9, 0.4), (34.3, 0.15), (34.7, 0.28), (35.0, 0.06), (35.6, 0.05)]), GOLD
    # the slim one with the pointed green cap
    r = np.hypot(x - OX, z - OZ)
    yield tube(r, y - 11, 1.15, 11), WHITE
    for h in (15.6, 21.4):
        yield np.maximum(r - 1.85 + np.clip(h - y, 0, 1.0) * 0.75, np.maximum(h - 1.0 - y, y - h - 0.7)) * 0.75, WHITE
    yield tube(r, y - 23.2, 0.92, 1.6), WHITE
    yield np.maximum((r - (31.2 - y) * 0.19) * 0.95, 24.8 - y), GREEN
    yield turned(r, y, [(30.8, 0.1), (31.3, 0.32), (31.8, 0.1), (32.4, 0.05)]), GOLD
    # lamps on the square
    for lx, lz in ((-7.4, 14), (7.4, 14), (-22, 14), (22, 14)):
        r = np.hypot(x - lx, z - lz)
        X, Z = np.abs(x - lx), np.abs(z - lz)
        q = np.maximum(np.maximum(X, Z), (X + Z) * 0.7071)
        yield turned(r, y, [(0, 0.55), (0.5, 0.55), (0.8, 0.25), (1.2, 0.16), (6.0, 0.12), (6.2, 0.3)]), POST
        yield np.maximum(q - 0.55 - (y - 7.0) * 0.10, np.abs(y - 7.0) - 0.72), LAMP
        yield np.maximum(q - 0.66 + np.clip(y - 7.8, 0, 2) * 0.55, np.abs(y - 8.35) - 0.62) * 0.8, GOLD
        edge = np.abs(np.modf(np.abs(np.arctan2(z - lz, x - lx) + 0.3927) / 0.7854)[0])
        yield np.maximum(np.maximum(np.abs(q - 0.56 - (y - 7.0) * 0.10) - 0.05, np.abs(y - 7.0) - 0.75), (np.minimum(edge, 1 - edge) - 0.10) * 0.5), GOLD
        yield ball(r, y - 9.15, 0, 0.16, 0.26, 1), GOLD


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#CFC8D8", "#D8B090", "#1E8A4A", "#F0BC4A", "#F2E8DA", "#4A3A4E", "#FFE0A0", "#C89A48", "#7A4A34")])[m].copy()
    f = m == FLOOR
    u, v = np.modf(np.abs(x) / 3.6)[0], np.modf(np.abs(z) / 5.0)[0]
    band = (np.minimum(u, 1 - u) < 0.05) | (np.minimum(v, 1 - v) < 0.06)
    dia = np.abs(u - 0.5) + np.abs(v - 0.5)
    base = np.where(f[:, None], np.where((band | (np.abs(dia - 0.30) < 0.035))[:, None], rgb("#8A6A78"), np.where((dia < 0.10)[:, None], rgb("#3A6A5A"), base * (0.9 + 0.15 * chance(np.floor(np.abs(x) / 3.6), np.floor(z / 5)))[:, None])), base)
    s = m == STONE
    j = np.floor(y / 0.62)
    i = np.floor((x + z) / 1.3 + 0.5 * (j % 2))
    line = (np.modf(y / 0.62)[0] < 0.10)
    tower = np.maximum(np.abs(x - MX), np.abs(z - MZ)) < 1.9
    zig = tower & (y > 15.4) & (y < 19.8) & (np.abs(np.modf(np.abs(x - MX) * 1.4 + y * 0.9)[0] - 0.5) < 0.17)
    stripe = tower & (y > 9) & (y < 13.6) & (np.modf(y / 1.1)[0] < 0.4)
    base = np.where(s[:, None], base * ((0.86 + 0.2 * chance(i, j)) * np.where(line, 0.80, 1))[:, None], base)
    base = np.where((s & (zig | stripe))[:, None], rgb("#A8705A"), base)
    # windows of the drum and of the minarets
    r, a = np.hypot(x + 1.6, z + 9), np.arctan2(z + 9, x + 1.6)
    win = (m == WHITE) & (r < 6.8) & (y > 10.6) & (y < 11.9) & (np.abs(np.modf(np.abs(a) * 3.2)[0] - 0.5) < 0.16)
    door = (s & tower & (np.abs(y - 6.8) < 1.1) | (m == WHITE) & (np.hypot(x - MX, z - MZ) < 1.2) & (np.abs(y - 25) < 0.8)) & (np.minimum(np.abs(x - MX), np.abs(z - MZ)) < 0.38)
    g = m == GREEN
    base = np.where(g[:, None], base * (0.82 + 0.22 * (np.abs(np.modf(y / 1.25)[0] - 0.5) < 0.44))[:, None], base)
    emit = np.zeros((len(p), 3), F)
    emit = np.where((win | door)[:, None], rgb("#FFC060") * 1.0, emit)
    l = m == LAMP
    emit = np.where(l[:, None], rgb("#FFE6A8") * 1.5, emit)
    # behind the arches: light from inside, a lattice in the upper part
    c = m == ARCH
    q = x - np.round(x / 4.4) * 4.4
    lattice = (np.abs(np.modf(np.abs(q + y) * 2.2)[0] - 0.5) < 0.12) | (np.abs(np.modf(np.abs(q - y) * 2.2)[0] - 0.5) < 0.12)
    top = y > 4.1
    wood = (np.abs(q) < 0.06) | (np.abs(y - 4.1) < 0.10) | (np.abs(np.abs(q) - 0.58) < 0.05) & (y < 4.1)
    inner = mix(rgb("#C8762E"), rgb("#FFCE78"), np.clip(1 - np.abs(y - 3.6) / 4, 0, 1)) * np.where(top & lattice | wood, 0.22, np.where(top, 0.85, 0.42))[:, None]
    emit = np.where(c[:, None], inner, emit)
    return dict(base=base, metal=(m == GOLD) * 0.9 + (m == POST) * 0.7, gloss=f * 0.9 + g * 0.35, emit=emit, size=3.0)


sky = fade([(0, "#3A5A80"), (0.2, "#1C3A66"), (0.6, "#0E2148"), (1, "#081434")])
scene = Scene(parts, surface, [((-60, -0.05, -8), (60, 9.3, 0.25)), ((-60, -0.05, 0.2), (60, 0.05, 62)), ((-24, 8, -20), (36, 12.2, -8)), ((-34, 8, -20), (-20, 12.2, -8)), ((-9, 8, -16), (6, 26, -2)), ((MX - 2.6, 0, MZ - 2.6), (MX + 2.6, 35.8, MZ + 2.6)), ((OX - 2, 0, OZ - 2), (OX + 2, 32.6, OZ + 2)), ((-23, 0, 12.8), (23, 9.6, 15.2))], sky, sun=(-0.35, 0.50, 0.75), warm="#D8E0FF", bright=0.62, cool="#6A8AC8", dim=0.52, lamps=[((-7.4, 7, 14), "#FFB860", 6), ((7.4, 7, 14), "#FFB860", 6), ((-1.6, 9.5, 1.5), "#FFC070", 7), ((-1.6, 13, 3), "#D8FFC8", 7), ((MX, 22, 2), "#FFD090", 5), ((OX + 1, 18, 0), "#FFD090", 5)])


def view(o, d):
    x, y, ok = far_away(d)
    hill = ok & (y > -30) & (y < 11 * (0.35 + rough(x * 0.035 + 3, 1.0)))
    return layer([(mix(rgb("#1E3258"), rgb("#34507A"), rough(x * 0.3, y * 0.5)), hill)])


pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#1E8A4A", "#FFE6A8", "#F0BC4A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# ---- strings of light: every bulb a few pixels, three groups that take turns
C = shot.cell
snap = lambda v: round(v / C) * C
groups = [[], [], [], []]
wire = []
def string(a, b, sag, many):
    for i in range(many * 3 + 1):
        t = i / (many * 3)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)
        wire.append(rect(snap(x), snap(y), C, C))
        if i % 3 == 1:
            groups[i // 3 % 4].append(rect(snap(x) - C, snap(y) + C, 3 * C, C) + rect(snap(x), snap(y), C, 3 * C))
m1, m2, m3 = shot.spot(MX, 28.0, MZ), shot.spot(MX, 21.3, MZ), shot.spot(MX, 15, MZ)
o1, o2 = shot.spot(OX, 21.4, OZ), shot.spot(OX, 15.6, OZ)
top = shot.spot(-1.6, 23.2, -9)
string(o1, top, 14, 12)
string(top, m1, 16, 12)
string(o2, shot.spot(-1.6, 13.2, -2.4), 14, 11)
string(shot.spot(-1.6, 13.2, -2.4), m3, 12, 11)
for s, a in ((-1, o1), (1, m2)):
    string(a, (s * 420, a[1] + 40), 30, 18)
lights = [path("".join(wire), "#2A3A5A", 0.31, shot.at)]
for g, c, p in zip(groups, ("#FFE28A", "#7CF0A8", "#FFFFFF", "#FFB85A"), (0, 0.25, 0.5, 0.75)):
    lights.append(path("".join(g), c, 0.31, shot.at, moves=[move("alpha", 4, 1, 0.45, 1, phase=p)]))
shine = [(*shot.spot(x, 7.0, 14), 60) for x in (-7.4, 7.4)]
write(__file__, [*stars(130, 8, 0.6), *layers, *halo(shot.at, shine, "#FFC46A", 0.34, every=6, levels=4), *lights, shot.under("#4A4660", 0.3)], ["#081434", "#0E2148", "#1C3A66", "#3A5A80"], [0, 0.32, 0.56, 0.74], L, still=1)
