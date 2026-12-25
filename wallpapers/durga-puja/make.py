"""Writes live.json: Durga Puja in an old Bengali courtyard: feathered drums, clay incense burners, the holy pot, lamps and kash grass. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.765), (0, 2.1, 13), 0, 47, 204, 130)
FLOOR, STONE, DRUM, SKIN, PLUME, CLAY, BRASS, LEAF, NUT, GARLAND, GRASS, TUFT, CLOTH = range(13)
DRUMS = [(-1.45, 2.1, 1), (1.45, 2.1, -1)]
BURN = [(-0.62, 3.4), (0.62, 3.4)]
LAMPS = [(-1.75, 3.9), (1.75, 3.9), (-0.95, 0.35), (0.95, 0.35), (0.0, 4.4), (-2.9, 3.2), (2.9, 3.2)]
KASH = [(s * (2.05 + 0.17 * i), 0.9 - 0.10 * (i % 3), 1.75 + 0.35 * float(chance(i, 3.0)), s * (0.10 + 0.05 * i)) for i in range(8) for s in (-1, 1)]


def arch(x, y):
    """An arch with five scallops, 1.5 wide, that stands between two columns."""
    r, a = np.hypot(x, y - 2.45), np.arctan2(y - 2.45, x)
    cusp = np.abs(np.sin(np.clip(a, 0, np.pi) * 2.5))
    return np.where(y > 2.45, r - 1.12 - 0.14 * cusp, np.abs(x) - 1.12)


def parts(x, y, z):
    s = np.abs(x)
    yield np.minimum(y, np.maximum(y - 0.30, z + 0.0)), FLOOR
    yield np.minimum(box(x, y - 0.10, z + 0.05, 12, 0.10, 0.55, 0.01), box(x, y - 0.24, z + 0.30, 12, 0.10, 0.45, 0.01)), STONE
    # the arcade: one great arch and one at each side
    X = np.abs(x - np.round(np.clip(x / 3.1, -3, 3)) * 3.1)
    w = np.maximum(box(x, y - 2.45, z + 1.1, 12, 2.30, 0.26, 0.01), -np.maximum(arch(X, y), -9))
    col = np.minimum(turned(np.hypot(X - 1.36, z + 0.86), y - 0.34, [(0, 0.24), (0.08, 0.24), (0.14, 0.16), (0.30, 0.165), (1.6, 0.135), (1.72, 0.17), (1.80, 0.15), (1.92, 0.22), (2.05, 0.23)]), 9)
    lip = np.minimum(box(x, y - 4.55, z + 0.98, 12, 0.07, 0.42, 0.02), box(x, y - 4.18, z + 1.0, 12, 0.035, 0.34, 0.01))
    yield np.minimum(np.minimum(w, col - 0.006 * np.cos(np.arctan2(z + 0.86, X - 1.36) * 12)), lip), STONE
    # drums: big barrels that stand on end, with a crest of white feathers
    for a, b, k in DRUMS:
        X, Y, Z = x - a, y - 0.62, z - b
        X, Y = spin(X, Y, 14 * k)
        q = np.hypot(X, Z)
        t = np.arctan2(Z, X)
        yield np.maximum(q - 0.40 + 0.34 * Y * Y, np.abs(Y) - 0.52), DRUM
        yield np.minimum(np.maximum(np.abs(q - 0.32) - 0.035, np.abs(np.abs(Y) - 0.52) - 0.035), np.maximum(q - 0.31, np.abs(np.abs(Y) - 0.525) - 0.015)), SKIN
        d = None
        for j in range(9):
            g = (j - 4) * 15
            U, V_ = spin(X + 0.0, Y - 0.50, -g + 0.0)
            u = np.clip(V_ / 0.80, 0, 1)
            wide = 0.085 * np.sin(np.pi * np.clip(0.06 + 0.86 * u, 0, 1)) ** 0.6
            e = np.maximum(np.maximum(np.abs(U - 0.10 * u * u * np.sign(g + 0.01)) - wide - 0.012 * np.sin(V_ * 55), np.abs(Z + 0.05 * (j % 2) + 0.12) - 0.018), np.maximum(-V_, V_ - 0.80 + 0.012 * abs(j - 4) ** 1.5)) * 0.65
            d = e if d is None else np.minimum(d, e)
        yield d, PLUME
    c, br = None, None
    for a, b in BURN:                                            # clay incense burners on tall feet
        q = np.hypot(x - a, z - b)
        e = np.maximum(turned(q, y, [(0, 0.15), (0.03, 0.15), (0.07, 0.06), (0.20, 0.045), (0.27, 0.10), (0.36, 0.21), (0.44, 0.23), (0.47, 0.235)]), -np.maximum(q - 0.19, 0.41 - y))
        c = e if c is None else np.minimum(c, e)
    for a, b in LAMPS:
        g = 0.34 if b < 1 else 0.0
        q = np.hypot(x - a, z - b)
        e = np.maximum(turned(q, y - g, [(0, 0.07), (0.03, 0.12), (0.07, 0.14), (0.08, 0.14)]), -np.maximum(q - 0.115, 0.05 + g - y))
        c = np.minimum(c, e)
    # the holy pot on the altar: water, mango leaves, a coconut
    q, t = np.hypot(x, z + 0.15), np.arctan2(z + 0.15, x)
    c2 = turned(q, y - 0.72, [(0, 0.14), (0.05, 0.20), (0.18, 0.29), (0.30, 0.25), (0.38, 0.15), (0.42, 0.19), (0.45, 0.19)])
    yield np.minimum(c, c2), CLAY
    yield np.minimum(box(x, y - 0.52, z + 0.15, 0.72, 0.18, 0.40, 0.02), 9), CLOTH
    w = 6.28319 / 7
    f = t - np.round(t / w) * w
    u = np.clip((q - 0.10) / 0.36, 0, 1)
    yield np.maximum(np.maximum(np.abs(q * np.sin(f)) - 0.075 * np.sin(np.pi * np.clip(0.1 + 0.88 * u, 0, 1)), np.abs(y - 1.17 - 0.20 * u + 0.42 * u * u) - 0.014), np.maximum(0.08 - q, q - 0.46)) * 0.6, LEAF
    yield melt(ball(x, y - 1.32, z + 0.15, 0.17, 0.19, 0.17), stick(x, y, z + 0.15, (0, 1.45, 0), (0.02, 1.58, 0), 0.05, 0.015), 0.05), NUT
    # garlands of marigold in the arch
    d = None
    for k, (a, b, h, sag) in enumerate(((-1.30, 1.30, 3.62, 0.42), (-1.30, 1.30, 3.62, 0.72))):
        t_ = np.clip(x / 1.30, -1, 1)
        yy = h - sag * (1 - t_ * t_)
        bead = 0.018 * np.sin(x * 42 + k)
        e = np.maximum(np.hypot((y - yy) / np.sqrt(1 + (2 * sag * t_ / 1.3) ** 2), z + 0.72) - 0.060 - bead, np.abs(x) - 1.30)
        d = e if d is None else np.minimum(d, e)
    for a, l in ((1.26, 1.2), (0.92, 0.55), (0.60, 0.36)):
        h = 3.62 - 0.42 * (1 - (a / 1.30) ** 2)
        d = np.minimum(d, np.maximum(np.hypot(s - a, z + 0.70) - 0.060 - 0.018 * np.sin(y * 42), np.maximum(y - h, h - l - y)))
    yield d * 0.7, GARLAND
    g, tu = None, None
    for i, (a, b, h, lean) in enumerate(KASH):
        e = stick(x, y, z, (a, 0, b), (a + lean * 0.7, h * 0.72, b), 0.016, 0.010)
        e = np.minimum(e, stick(x, y, z, (a, 0, b), (a - lean * 1.2, h * 0.5, b + 0.08), 0.014, 0.004))
        g = e if g is None else np.minimum(g, e)
        e = stick(x, y, z, (a + lean * 0.7, h * 0.70, b), (a + lean * 1.7, h * 1.02, b), 0.075, 0.02) - 0.05 * (rough(x * 16, y * 16, z * 16, 2) - 0.4)
        tu = e if tu is None else np.minimum(tu, e)
    yield g, GRASS
    yield tu * 0.7, TUFT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8503A", "#F0D8B0", "#7A3A22", "#F0E2C8", "#FFFFFF", "#C8683C", "#E8B048", "#4E9A44", "#8A5E38", "#FF9A20", "#8AA858", "#FFFAF0", "#C82234")])[m].copy()
    f = (m == FLOOR) & (z > 0.5)
    base = np.where((m == FLOOR)[:, None], base * (0.82 + 0.3 * rough(x * 3, z * 3))[:, None], base)
    # alpona: white rice paste patterns on the floor
    X, Z = x, (z - 3.1) * 1.0
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    k = np.abs(np.modf(np.abs(a / 6.28319 * 12 + 24))[0] - 0.5) * 2
    petal = np.abs(r - 0.42 - 0.30 * np.sqrt(np.clip(1 - k * k, 0, 1))) < 0.026
    draw = petal | (np.abs(r - 0.36) < 0.022) | (r < 0.10) | (np.abs(r - 0.22 - 0.04 * np.cos(a * 8)) < 0.018) | (np.abs(r - 0.95) < 0.026) | (np.abs(r - 1.12 - 0.06 * np.cos(a * 24)) < 0.022) | (np.hypot((np.modf(np.abs(a / 6.28319 * 24 + 48))[0] - 0.5) * 0.27, r - 1.30) < 0.040) | (np.abs(r - 1.44) < 0.018)
    base = np.where((f & draw)[:, None], rgb("#FFF6E8"), base)
    s = m == STONE
    base = np.where(s[:, None], base * (0.86 + 0.2 * rough(x * 2, y * 2, z * 2))[:, None], base)
    XX = np.abs(x - np.round(np.clip(x / 3.1, -3, 3)) * 3.1)
    q = arch(XX, y)
    face = s & (z > -0.86) & (z < -0.80) | s & (np.abs(z + 0.84) < 0.03)
    line = (np.abs(q - 0.10) < 0.022) | (np.abs(q - 0.20) < 0.012)
    base = np.where((face & line)[:, None], rgb("#B8402E"), base)
    fl = face & (y > 3.3) & (y < 4.1)
    u, v = XX - 1.32, y - 3.72
    rr, aa = np.hypot(u, v), np.arctan2(v, u)
    base = np.where((fl & (rr < 0.19 * (0.7 + 0.3 * np.abs(np.cos(aa * 4)))))[:, None], np.where((rr < 0.05)[:, None], rgb("#E8B048"), rgb("#C04A36")), base)
    band = s & (np.abs(y - 4.36) < 0.10) & (np.abs(np.modf(np.abs(x + 20) / 0.22)[0] - 0.5) < 0.26) & (np.abs(y - 4.36) < 0.10 - 0.3 * np.abs(np.modf(np.abs(x + 20) / 0.22)[0] - 0.5))
    base = np.where(band[:, None], rgb("#B8402E"), base)
    for a, b, k in DRUMS:
        X, Y = spin(x - a, y - 0.62, 14 * k)
        t = np.arctan2(z - b, X)
        on = (m == DRUM) & (np.abs(x - a) < 0.7)
        zig = np.abs(np.modf(np.abs(t / 6.28319 * 16 + 32))[0] - 0.5) * 2
        rope = np.abs(np.abs(Y) / 0.50 - zig) < 0.10
        belt = np.abs(Y) < 0.055
        base = np.where(on[:, None], np.where(belt[:, None], rgb("#D8303A"), np.where(rope[:, None], rgb("#F4E4C0"), rgb("#8A4226") * (0.8 + 0.4 * rough(t * 3, Y * 3))[:, None])), base)
        pl = (m == PLUME) & (np.abs(x - a) < 1.0)
        rib = np.abs(np.modf(np.abs(np.degrees(np.arctan2(X, Y - 0.42)) / 15 + 20) + 0.5)[0] - 0.5) < 0.06
        base = np.where(pl[:, None], np.where(rib[:, None], rgb("#D8D0D8"), rgb("#FFFFFF")), base)
        base = np.where((pl & (Y < 0.68))[:, None], rgb("#D8303A"), base)
    c = m == CLAY
    pot = c & (np.hypot(x, z + 0.15) < 0.35) & (y > 0.7)
    base = np.where((pot & ((np.abs(y - 0.80) < 0.014) | (np.abs(y - 1.03) < 0.012)))[:, None], rgb("#FFF0D8"), base)
    # the red mark of a person with arms and legs, as it is drawn on this pot
    d = np.minimum(np.minimum(stick(x, y, 0 * x, (0, 0.96, 0), (0, 0.88, 0), 0.009), ball(x, y - 0.985, 0 * x, 0.018)), np.minimum(stick(np.abs(x), y, 0 * x, (0, 0.94, 0), (0.05, 0.965, 0), 0.008), stick(np.abs(x), y, 0 * x, (0, 0.88, 0), (0.045, 0.84, 0), 0.008)))
    base = np.where((pot & (d < 0.003) & (z > -0.1))[:, None], rgb("#D8101E"), base)
    hem = (m == CLOTH) & ((np.abs(y - 0.40) < 0.022) | (np.abs(y - 0.63) < 0.012) | (np.hypot(np.modf(np.abs(x + 5) / 0.2)[0] - 0.5, (y - 0.52) / 0.2) < 0.18))
    base = np.where(hem[:, None], rgb("#F4C858"), base)
    g = m == GARLAND
    base = np.where(g[:, None], np.where((np.modf(np.abs(x * 3.3 + y * 3.3 + 40))[0] < 0.5)[:, None], rgb("#FFA024"), rgb("#FFCC30")) * (0.75 + 0.45 * rough(x * 22, y * 22, z * 22, 2))[:, None], base)
    ember = np.zeros(len(x), bool)
    for a, b in BURN:
        ember |= c & (np.hypot(x - a, z - b) < 0.19) & (y > 0.38) & (n[:, 1] > 0.6)
    base = np.where(ember[:, None], rgb("#4A2A20"), base)
    hot = ember & (rough(x * 22, z * 22, 2.0, 2) > 0.5)
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=(m == CLOTH) * 0.3 + (m == FLOOR) * 0.25 + pot * 0.3, thin=(m == TUFT) * 0.7 + (m == PLUME) * 0.4 + (m == LEAF) * 0.4, emit=np.where(hot[:, None], rgb("#FF6A20") * 1.2, np.where((m == PLUME)[:, None], base * np.array([0.92, 0.84, 0.80]) * (0.42 + 0.50 * np.clip((y - 0.9) / 0.9, 0, 1) + 0.18 * rough(x * 14, y * 5, z * 14, 2))[:, None], 0)))


sky = fade([(0, "#E8A070"), (0.5, "#8A5A80"), (1, "#3A2E60")])
glim = [((a, 0.30 + (0.34 if b < 1 else 0), b), "#FFB050", 0.55) for a, b in LAMPS]
scene = Scene(parts, surface, [((-10, -0.02, -1.6), (10, 0.36, 7)), ((-10, 0, -1.6), (10, 4.75, -0.4)), ((-3.9, 0, -0.7), (3.9, 2.4, 4.6))], sky, sun=(-0.45, 0.62, 0.62), warm="#FFCE98", bright=0.80, cool="#8A80D0", dim=0.60, lamps=glim + [((0, 2.0, 0.8), "#FFB868", 1.4), ((0, 2.6, -2.2), "#FF9A48", 1.6)], steps=130)
WALL = "#2A1E48"


def back(o, d):
    b = (-2.9 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    r, a = np.hypot(x, (y - 2.0)), np.arctan2(y - 2.0, x)
    # behind the altar a painted backdrop: rays like a halo of gold leaf, and small lights
    ray = np.modf(np.abs(a / 6.28319 * 36 + 72))[0]
    c = np.where((ray < 0.5)[:, None], rgb("#C8342E"), rgb("#8E1C2E"))
    ring = np.floor(r / 0.16)
    gold = (np.abs(r - 0.95) < 0.035) | (np.abs(r - 1.18 - 0.05 * np.cos(a * 36)) < 0.022) | (r < 0.95) & (np.abs(ray - 0.5) < 0.13) & (r > 0.35)
    c = np.where(gold[:, None], rgb("#F4C050"), c)
    c = c * (0.62 + 0.75 * np.exp(-(r / 1.4) ** 2))[:, None]
    c = np.where((np.abs(x) > 1.75)[:, None], rgb("#5A3038") * (0.6 + 0.4 * np.exp(-((np.abs(x) - 3.1) ** 2)))[:, None], c)
    # sky above the roof
    up = o[:, 1] + d[:, 1] * ((-1.0 - o[:, 2]) / d[:, 2])
    top = up > 4.60
    return np.where(top[:, None], rgb(WALL), c), ~top


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fire, smoke = [], []
for i, (a, b) in enumerate(LAMPS[:5]):
    x, y = shot.spot(a, 0.07 + (0.34 if b < 1 else 0), b)
    fire += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell * 0.6, 0.75, i * 0.29 % 1, 0.6, 1.0)
for i in range(14):
    a, b = BURN[i % 2]
    x, y = shot.spot(a, 0.50, b)
    k = i // 2 / 7 + (i % 2) * 0.07
    smoke.append(pixels(["..xx..", ".xxxx.", "xxxxxx", "xxxxx.", ".xxx.."], {"x": "#F0DCE0"}, shot.cell * 1.2, 0.62, shot.at, (round(x, 1), round(y, 1)), alpha=0.30, moves=[move("y", 8, 0, -150, phase=k, ease="line"), move("x", 8, 0, 9, -8, 14, phase=k), move("scale", 8, 0.4, 2.0, phase=k, ease="line"), move("alpha", 8, 0, 1, 0.6, 0, phase=k)]))
kx, ky = shot.spot(0, 1.3, -0.5)
write(__file__, [*stars(70, 8, 0.32), *layers, *halo(shot.at, [(kx, ky - 20, 130)], "#FFC060", 0.30, every=6, depth=0.5, levels=4), *fire, *smoke, shot.under("#8A402E")], ["#1E1A44", "#3A2C62", "#7A4A78", "#D88A70"], [0, 0.30, 0.52, 0.70], L, still=3)
