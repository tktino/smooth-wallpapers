"""Writes live.json: Laylat al-Qadr: the Quran open on its carved stand, lamps, and a night full of stars behind the arch. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.79), (0, 4.4, 14), 0, 44, 228, 116)
CARPET, FLOOR, WOOD, COVER, PAGE, BRASS, GLASS, STEP = range(8)                          # decimetres
LAMPS = [(-1.98, 0.0, -0.95), (1.98, 0.0, -0.95)]
TILT = 38.0


def parts(x, y, z):
    yield y + 0.04, FLOOR
    yield box(x, y, z - 1.2, 2.05, 0.035, 3.6, 0.02), CARPET
    # the stand: two boards that cross, carved through
    Y = y - 0.85
    s = np.abs(x)
    for side in (-1, 1):
        u, v = spin(x * side, Y, 38)                             # along the board, across it
        board = box(u + 0.05, v, z - 0.3, 1.28, 0.055, 0.78, 0.02)
        foot = np.maximum(np.hypot(u + 1.33, z - 0.3) - 0.42, np.abs(v) - 0.2)
        a, b = np.modf(np.abs(u + 0.62) / 0.26 + 0.5)[0] - 0.5, np.modf(np.abs(z - 0.3) / 0.26 + 0.5)[0] - 0.5
        star8 = np.minimum(np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) * 0.7071)
        hole = np.maximum((star8 - 0.27) * 0.26, np.maximum(np.abs(u + 0.62) - 0.45, np.abs(z - 0.3) - 0.62))
        yield np.maximum(np.maximum(board, -foot), -hole) * 0.8, WOOD
    # the book lies open in it
    u, v = spin(s, y - 0.99, TILT)
    yield box(u - 0.80, v + 0.02, z - 0.3, 0.86, 0.030, 0.72, 0.01), COVER
    bend = 0.13 * np.sin(np.clip(u / 1.55, 0, 1) * 3.14159) ** 0.7 + 0.03
    yield np.maximum(np.maximum(np.abs(v - bend * 0.5) - bend * 0.5 - 0.02, np.abs(u - 0.78) - 0.78), np.abs(z - 0.3) - 0.66) * 0.7, PAGE
    # lamps of pierced brass
    for lx, ly, lz in LAMPS:
        r, a = np.hypot(x - lx, z - lz), np.arctan2(z - lz, x - lx)
        X, Z = np.abs(x - lx), np.abs(z - lz)
        q = np.maximum(np.maximum(X, Z), (X + Z) * 0.7071)
        yield turned(r, y, [(0, 0.50), (0.08, 0.52), (0.16, 0.40), (0.26, 0.34), (0.34, 0.46), (0.40, 0.48)]), BRASS
        yield np.maximum(q - 0.40 - 0.03 * np.sin((y - 0.4) * 2.4), np.abs(y - 0.98) - 0.60), GLASS
        k = np.abs(np.modf(np.abs(a + 0.3927) / 0.7854)[0])
        ribs = np.minimum(k, 1 - k) - 0.10
        f = np.abs(np.modf(np.abs(a + 0.3927) / 0.7854)[0] - 0.5)
        g = np.abs(np.modf(y / 0.30)[0] - 0.5)
        net = np.minimum(np.abs(f + g - 0.5) - 0.07, np.abs(f - g) - 0.05)
        yield np.maximum(np.maximum(np.abs(q - 0.425 - 0.03 * np.sin((y - 0.4) * 2.4)) - 0.022, np.abs(y - 0.98) - 0.60), np.minimum(ribs, net) * 0.28), BRASS
        yield turned(r, y, [(1.56, 0.50), (1.62, 0.52), (1.70, 0.44), (1.86, 0.40), (2.02, 0.28), (2.14, 0.12), (2.20, 0.10), (2.27, 0.15), (2.34, 0.06), (2.44, 0.03)]) - 0.012 * np.cos(a * 16), BRASS
        yield np.maximum(np.hypot(np.hypot(x - lx, y - 2.58) - 0.13, z - lz) - 0.022, -9), BRASS
    # a step of the window
    yield box(x, y - 0.12, z + 3.0, 14, 0.16, 0.5, 0.03), STEP


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A1E34", "#4A5686", "#A8683A", "#1E5A4A", "#FBF4E0", "#EDB548", "#FFD890", "#C8CCE8")])[m].copy()
    f = m == FLOOR
    a, b = np.modf(np.abs(x) / 0.9 + 0.5)[0] - 0.5, np.modf(np.abs(z + 20) / 0.9)[0] - 0.5
    star8 = np.minimum(np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) * 0.7071)
    base = np.where((f & (np.abs(star8 - 0.27) < 0.03))[:, None], rgb("#8A98D0"), np.where((f & (star8 < 0.12))[:, None], rgb("#2A3A78"), base))
    # the prayer carpet: borders and a niche
    c = m == CARPET
    s, t = np.abs(x), z - 1.2
    e = np.minimum(2.05 - s, 3.6 - np.abs(t))
    gold = (np.abs(e - 0.10) < 0.022) | (np.abs(e - 0.52) < 0.022)
    k, l = np.modf(np.abs(x) / 0.42 + 0.5)[0] - 0.5, np.modf(np.abs(t) / 0.42 + 0.5)[0] - 0.5
    rose = (e > 0.13) & (e < 0.5) & (np.abs(np.abs(k) + np.abs(l) - 0.26) < 0.09)
    niche = np.maximum(s - 1.15, -t - 1.2 + np.clip(s, 0, 1.15) ** 1.4 * 1.0)
    vine = (e > 0.6) & (niche > 0.08) & (np.abs(np.sin(x * 9) * np.sin(z * 9)) > 0.72)
    base = np.where((c & (e < 0.5))[:, None], rgb("#1E3A6A"), base)
    base = np.where((c & (niche > 0) & (e > 0.52))[:, None], rgb("#6A1428"), base)
    base = np.where((c & (gold | rose | vine | (np.abs(niche - 0.03) < 0.03) & (e > 0.52)))[:, None], rgb("#E2B45A"), base)
    base = np.where(c[:, None], base * (0.85 + 0.25 * chance(np.floor(x * 26), np.floor(z * 26)))[:, None], base)
    w = m == WOOD
    base = np.where(w[:, None], base * (0.6 + 0.8 * rough(x * 3 + y * 3, z * 1.2 + 3, 1.0))[:, None], base)
    # the pages: a gold and blue border, lines of writing that are only hinted at
    g = m == PAGE
    u, _ = spin(s, y - 0.99, TILT)
    v = z - 0.3
    edge = np.minimum(np.minimum(u - 0.12, 1.50 - u), 0.60 - np.abs(v))
    frame = (np.abs(edge - 0.05) < 0.035)
    blue = (np.abs(edge - 0.105) < 0.014)
    row = np.abs(np.modf(np.abs(v + 3) / 0.118)[0] - 0.5)
    i = np.floor(np.abs(v + 3) / 0.118)
    ink = (edge > 0.16) & (row < 0.24) & (chance(np.floor(x * 26), i) > 0.30)
    up = n[:, 1] > 0.5
    base = np.where((g & up & ink)[:, None], rgb("#5A4634"), base)
    base = np.where((g & up & frame)[:, None], rgb("#D8A23A"), base)
    base = np.where((g & up & blue)[:, None], rgb("#2A5AA8"), base)
    emit = np.where((m == GLASS)[:, None], mix(rgb("#FFB04A"), rgb("#FFF0B8"), np.clip(1.2 - np.abs(y - 0.85) * 1.4, 0, 1)) * 1.25, 0)
    return dict(base=base, metal=(m == BRASS) * 0.95, gloss=f * 0.5 + w * 0.3, thin=g * 0.3, emit=emit)


night = fade([(0, "#3A4486"), (0.3, "#1E2866"), (1, "#0C1240")])
scene = Scene(parts, surface, [((-14, -0.08, -3.6), (14, 0.3, 6)), ((-2.6, 0, -1.6), (2.6, 2.8, 1.4))], night, sun=(0.1, 0.80, -0.35), warm="#D8E2FF", bright=0.75, cool="#6A78D0", dim=0.55, lamps=[((x, 1.0, z), "#FFAA50", 1.5) for x, _, z in LAMPS] + [((0, 3.2, 0.6), "#C8D4FF", 1.6)])
WALL = "#141C4E"


def room(o, d):
    b = (-3.5 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    s = np.abs(x)
    # a pointed arch: two circles that meet
    spring, half = 1.75, 2.15
    R = 3.0
    q = np.where(y > spring, np.hypot(s + R - half, y - spring) - R, s - half)
    hole = q < 0
    glow = np.exp(-((s - 2.0) / 1.6) ** 2 - ((y - 1.0) / 2.0) ** 2)
    a, c_ = np.modf(np.abs(x) / 0.8 + 0.5)[0] - 0.5, np.modf(np.abs(y + 20) / 0.8)[0] - 0.5
    star8 = np.minimum(np.maximum(np.abs(a), np.abs(c_)), (np.abs(a) + np.abs(c_)) * 0.7071)
    web = (np.abs(star8 - 0.30) < 0.028) | (star8 < 0.09) | (np.abs(np.abs(a) - np.abs(c_)) < 0.02) & (star8 > 0.3)
    low = y < 2.0
    c = mix(rgb(WALL), rgb("#7A5A6A"), glow * 0.8)
    tile = np.where((star8 < 0.27)[:, None], rgb("#1E4A8A"), rgb("#246A78")) * (0.55 + 0.9 * glow)[:, None]
    c = np.where((low & (q > 0.55))[:, None], tile, c)
    c = np.where((web & (q > 0.55) & (y < 5.0))[:, None], np.where(low[:, None], rgb("#C8D0F0") * (0.35 + 0.8 * glow)[:, None], c * 1.7), c)
    c = np.where((np.abs(y - 2.05) < 0.06)[:, None] & (q > 0.55)[:, None], rgb("#D8A84A") * (0.45 + 0.8 * glow)[:, None], c)
    # the band around the arch: carved white and gold
    along_ = np.where(y > spring, np.arctan2(y - spring, s + R - half) * R + spring, y)
    band = (q > 0) & (q < 0.55)
    f = np.modf(along_ / 0.36)[0] - 0.5
    leaf_ = np.abs(np.abs(q - 0.275) - 0.13 * np.cos(f * 6.28)) < 0.030
    tone = np.where((leaf_ | (np.abs(q - 0.05) < 0.03) | (np.abs(q - 0.50) < 0.03))[:, None], rgb("#E8BC5A"), rgb("#33408A")) * (0.6 + 0.7 * glow)[:, None]
    c = np.where(band[:, None], tone, c)
    return c, ~hole


pic, cover, _ = shot.take(scene, room)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 20, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], keep=("#E8BC5A", "#FBF4E0", "#8A1E34", WALL))
rows = sheet.rows(pic, mask)
rows[0] = "".join(SIGNS[len(sheet.pal) - 1] for _ in rows[0])
layers = shot.cut(sheet, rows, 0.3)
cover_ = path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.3, shot.at)
# ---- the sleeping town far below, and light that comes down until dawn
def view(o, d):
    x, y, ok = far_away(d)
    i = np.floor(x / 2.2)
    top = -9.0 + 2.6 * chance(i, 2.0)
    f = np.modf(np.abs(x) / 2.2)[0] - 0.5
    town_ = ok & (y < top)
    dome = ok & (np.hypot(x + 3.5, np.maximum(y + 6.5, 0)) < 3.1) & (y > -20)
    tower = ok & ((np.abs(np.abs(x + 3.5) - 6.2) < 0.55) & (y < 2.6) | (np.abs(np.abs(x + 3.5) - 6.2) < 0.55 * np.clip((4.4 - y) / 1.8, 0, 1)) & (y > 2.5) | (np.abs(np.abs(x + 3.5) - 6.2) < 0.95) & (np.abs(y + 0.4) < 0.28))
    win = town_ & (np.abs(f) < 0.13) & (np.abs(y - top + 1.1) < 0.35) & (chance(i, 6) < 0.5)
    return layer([(rgb("#26306E"), tower), (rgb("#2E3A7E"), dome), (rgb("#1A2256") * 1.0, town_), (rgb("#FFC870"), win)])


empty = Scene(lambda x, y, z: iter([(np.full_like(x, 9), 0)]), surface, [((0, -99, 0), (0.01, -98, 0.01))], night)
far, on, _ = shot.take(empty, view, 2)
on = (on > 0.5) & ~mask
behind = Sheet([(far, on)], 14)
town_ = shot.cut(behind, behind.rows(far, on), 0.3)
rays = [path(poly([(-6 * k + s * 3, -372), (6 * k + s * 3, -372), (26 * k + s * 14, -75), (-26 * k + s * 14, -75)]), "#C8D8FF", 0.3, shot.at, alpha=0.05, moves=[move("alpha", 8, 1, 0.5, 1, phase=i * 0.33 % 1)]) for i, (k, s) in enumerate(((1, 0), (1.8, 0), (2.7, 0)))]
motes = []
for i in range(12):
    x = -44 + 88 * chance(i, 2.0)
    motes.append(pixels(["x"], {"x": "#FFF2C8"}, C := shot.cell, 0.31, shot.at, (round(x, 1), -360), moves=[move("y", 12, 0, 270, phase=i / 12, ease="line"), move("alpha", 12, 0, 0.9, 0.8, 0, phase=i / 12), move("x", 6, -3, 3, -3, phase=i * 0.37 % 1)]))
shine = [(*shot.spot(x, 1.0, z), 85) for x, _, z in LAMPS]
write(__file__, [*stars(420, 21, 0.72), *town_, *rays, cover_, *layers, *halo(shot.at, shine, "#FFB45A", 0.36, every=6, levels=4), *motes, shot.under("#2A3468", 0.3)], ["#0A1038", "#1A2468", "#3A4A9A", "#6A70B8"], [0, 0.34, 0.56, 0.70], L, still=3)
