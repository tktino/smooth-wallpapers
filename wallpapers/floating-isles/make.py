"""Writes live.json: islands float over the clouds: a small castle, a waterfall that ends in the air, a stair of stones, birds. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from world import *
NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.66), (0, 1.0, 14), 0, 33, 150, 150)
GRASS, ROCK, WALL, ROOF, LEAF, BARK, WATER, GLASS, GOLD, PATHS = range(10)
ISLES = [(0.0, 0.0, 0.0, 2.25, 2.5), (-2.75, 1.75, -1.6, 0.80, 0.95), (2.85, 1.15, -1.0, 0.72, 0.9), (-2.35, -2.5, 1.0, 0.66, 0.8), (2.35, -2.35, 0.8, 0.50, 0.6), (4.9, 3.0, -4.0, 1.0, 1.2), (-5.6, 3.6, -4.5, 1.1, 1.3)]
TREES = [(-1.45, 0.05, 0.7, 0.42), (-1.0, 0.05, 1.0, 0.30), (1.62, 0.05, 0.55, 0.36), (-2.80, 1.80, -1.55, 0.36), (2.72, 1.20, -1.05, 0.30), (-2.42, -2.45, 1.0, 0.28)]
TOWERS = [(-0.55, -0.35, 0.34, 1.35, "#C8483C"), (0.55, -0.55, 0.42, 1.95, "#3E6EA8"), (1.10, -0.15, 0.26, 1.05, "#C8483C")]


def parts(x, y, z):
    g = k = None
    for a, b, c, r, h in ISLES:
        u, w = x - a, z - c
        q, an = np.hypot(u, w), np.arctan2(w, u)
        rr = r * (1 + 0.10 * np.sin(an * 3 + a) + 0.06 * np.sin(an * 7 + b))
        top = b + 0.10 * (rough(x * 2, z * 2) - 0.5)
        e = np.maximum(np.maximum(q - rr, y - top), top - 0.16 - 0.10 * np.sin(an * 11) - y) * 0.7
        g = e if g is None else np.minimum(g, e)
        t = np.clip((top - 0.10 - y) / h, 0, 1)
        n = rough(x * 1.8 / r ** 0.4, y * 1.3, z * 1.8 / r ** 0.4, 4) - 0.5
        e = np.maximum(q - rr * 0.97 * (1 - t) ** 0.62 + 0.62 * r ** 0.6 * n * (0.35 + t), np.maximum(y - top + 0.10, top - h - y)) * 0.55
        k = e if k is None else np.minimum(k, e)
    # stones that hang in the air, like steps
    for a, b, c, r in ((-1.9, 0.75, -0.9, 0.17), (-2.15, 1.10, -1.1, 0.14), (-2.35, 1.42, -1.3, 0.13), (2.05, 0.40, -0.5, 0.16), (2.35, 0.75, -0.7, 0.14), (-1.75, -1.4, 0.9, 0.20), (1.6, -1.9, 0.9, 0.15), (0.5, -3.1, 0.3, 0.17)):
        k = np.minimum(k, ball(x - a, y - b, z - c, r, r * 0.7, r) + 0.10 * (rough(x * 6, y * 6, z * 6) - 0.5))
    yield g, GRASS
    yield k, ROCK
    w = f = None
    for i, (a, c, r, h, _) in enumerate(TOWERS):
        q = np.hypot(x - a, z - c)
        an = np.arctan2(z - c, x - a)
        e = np.maximum(q - r - 0.05 * np.exp(-np.clip(y, 0, 9) * 4) - 0.05 * (y > h - 0.18), np.maximum(y - h, -0.1 - y))
        w = e if w is None else np.minimum(w, e)
        yield np.maximum(q - np.interp(y - h, [0, 0.12, r * 2.6], [r * 1.35, r * 1.05, 0.01]), np.maximum(h - y, y - h - r * 2.6)) * 0.55, 20 + i
        yield np.minimum(ball(x - a, y - h - r * 2.6 - 0.03, z - c, 0.05), 9), GOLD
    hall = box(x - 0.02, y - 0.42, z + 0.32, 0.62, 0.45, 0.32)
    gate = np.maximum(arched(x + 0.05, y, 0.15, -0.1, 0.34), -0.2 - z)
    w = np.minimum(w, np.maximum(hall, -gate))
    w = np.minimum(w, np.maximum(box(x - 0.02, y - 0.92, z + 0.02, 0.62, 0.07, 0.05), 0.04 - np.abs(np.modf(np.abs(x * 4.2 + 20))[0] - 0.5) * 0.6))
    yield w, WALL
    yield np.maximum(arched(x + 0.05, y, 0.15, -0.1, 0.34), np.abs(z + 0.06) - 0.02), BARK
    b = None
    for a, h, c, s in TREES:
        e = np.maximum(np.hypot(x - a, z - c) - 0.05, np.abs(y - h - 0.2) - 0.25)
        b = e if b is None else np.minimum(b, e)
        l = ball(x - a, y - h - 0.42 - s * 0.6, z - c, s, s * 0.9, s)
        f = l if f is None else np.minimum(f, l)
    yield b, BARK
    yield (f + 0.24 * (rough(x * 6, y * 6, z * 6, 3) - 0.5)) * 0.65, LEAF
    # a brook over the edge
    yield np.maximum(np.abs(x - 0.92 + 0.22 * np.sin(z * 2.4)) - 0.11, np.maximum(np.abs(y - 0.055) - 0.02, np.maximum(0.35 - z, z - 2.12))) * 0.7, WATER


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#6AAE4A", "#8A7A88", "#E4DCD0", "#C8483C", "#4A9A4A", "#7A5640", "#8AD8F4", "#FFC868", "#F0C050", "#C8B080"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 10 + [t[4] for t in TOWERS]])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS
    c = mix(rgb("#4A8E3E"), rgb("#A8D85E"), rough(x * 4, z * 4)) * (0.8 + 0.4 * chance(np.floor(x * 20), np.floor(z * 20)))[:, None]
    way = np.abs(x + 0.05 + 0.25 * np.sin(z * 1.7)) < 0.13
    c = np.where((way & (z > -0.1) & (np.abs(y) < 0.2))[:, None], rgb("#E0C894") * (0.8 + 0.3 * rough(x * 12, z * 12))[:, None], c)
    fl = ~way & (chance(np.floor(x * 14), np.floor(z * 14)) < 0.07)
    c = np.where(fl[:, None], np.stack([rgb(q) for q in ("#FFE07A", "#FFFFFF", "#F0A0D0")])[(chance(np.floor(x * 14), 3.0) * 3).astype(int) % 3], c)
    earth = n[:, 1] < 0.45
    base = np.where(g[:, None], np.where(earth[:, None], c * 0.72, c), base)
    k = m == ROCK
    strata = 0.65 + 0.35 * np.sin(y * 9 + 5 * rough(x * 1.3, y * 1.3, z * 1.3)) * 0.5 + 0.6 * (rough(x * 4, y * 4, z * 4, 3) - 0.35)
    base = np.where(k[:, None], base * strata[:, None], base)
    vine = k & (chance(np.floor(np.arctan2(z, x) * 22), np.floor(x)) < 0.24) & (rough(x * 3, y * 1.4, z * 3) > 0.47)
    base = np.where(vine[:, None], rgb("#5E9A44") * (0.7 + 0.6 * rough(x * 14, y * 14, z * 14))[:, None], base)
    w = m == WALL
    base = np.where(w[:, None], base * blocks(p, n, 0.16, 0.085, 0.014)[:, None], base)
    win = np.zeros(len(x), bool)
    for i, (a, c_, r, h, _) in enumerate(TOWERS):
        for v in (h * 0.42, h * 0.74):
            win |= w & (np.hypot(np.abs(x - a) * 1.5, np.maximum(np.abs(y - v) - 0.05, 0)) < 0.07) & (z > c_)
    win |= w & (np.hypot((np.abs(x - 0.02) - 0.33) * 1.4, np.maximum(np.abs(y - 0.45) - 0.05, 0)) < 0.07) & (z > -0.2)
    base = np.where(win[:, None], rgb("#3A4468"), base)
    emit = np.where(win[:, None], rgb("#FFC868") * (1.2 if NIGHT else 0), emit)
    for i, t in enumerate(TOWERS):
        r = m == 20 + i
        j = np.floor(y * 13)
        base = np.where(r[:, None], rgb(t[4]) * (0.68 + 0.5 * chance(np.floor(np.arctan2(z - t[1], x - t[0]) * 5 + 0.5 * (j % 2)), j))[:, None], base)
    l = m == LEAF
    base = np.where(l[:, None], mix(rgb("#2E7A40"), rgb("#9AD85E"), np.clip(0.5 * rough(x * 8, y * 8, z * 8, 2) + 0.5 * chance(np.floor(x * 18), np.floor(y * 18), np.floor(z * 18)), 0, 1)), base)
    q = m == WATER
    base = np.where(q[:, None], mix(rgb("#5AB8E8"), rgb("#E8FAFF"), rough(x * 12, z * 5)), base)
    return dict(base=base, emit=emit, gloss=q * 0.6 + (m == GOLD) * 0.7, thin=l * 0.4)


scene = Scene(parts, surface, [((-7.2, -4.2, -6.0), (7.2, 5.4, 2.6))], fade([(0, "#F0A8A0"), (0.3, "#7A6AB8"), (1, "#1E2466")]), sun=(-0.55, 0.62, 0.56), warm="#C8D0FF" if NIGHT else "#FFF0D0", bright=0.95, cool="#5A68B8", dim=0.60)


pic, cover, _ = shot.take(scene)
mask = cover > 0.5
# a sea of clouds below, drawn thick: two rows of them
from world import clouds
PALE = ("#C8C0F0", "#7E78C0", "#4A4896") if NIGHT else ("#FFFFFF", "#DCE8F6", "#A0BCE0")
CL = [clouds(250, 40, 3.0, *PALE, many=4, big=0.42), clouds(240, 70, 4.0, *PALE, many=5, big=0.30, full=True)]
sheet = Sheet([(pic, mask)] + CL, 90)
kit.OWN.update([*sheet.ink.values(), "#F0FAFF", "#8AC8F0", "#E8F4FF", "#C0D4EC"])       # these have their light already
C = shot.cell
layers = [*stars(110, 12, 0.42)] if NIGHT else []
def drift(i, y, cell, t, depth, flip):
    c, on = CL[i]
    rows = sheet.rows(c, on)
    if flip:
        rows = [r[::-1] for r in rows]
    w = len(rows[0]) * cell
    return [pixels(rows, sheet.ink, cell, depth, (0.5, 0.66), (round(k * w, 1), y), moves=[move("x", t, 0, -w, ease="line")]) for k in (-0.5, 0.5, 1.5)]
layers += drift(0, 10, 2.4, 24, 0.20, True)
isle = shot.cut(sheet, sheet.rows(pic, mask), 0.4, moves=[move("y", 12, -4, 4, -4)])
layers += isle
bob = move("y", 12, -4, 4, -4)
# the brook falls off the island and turns to mist
wx, wy = shot.spot(1.10, 0.0, 2.1)
FALL = 96
for k in range(3):
    rows = ["".join("w" if chance(i * 1.0, (j - k * 6) % 18 * 1.0, 3.0) < 0.40 else "b" if chance(i, 5.0) < 0.75 * (1 - j / 54) + 0.10 else "." for i in range(8)) for j in range(54)]
    rows = [("".join(ch if (BAYER[j % 4, i % 4] + 0.47) < 1.25 * (1 - j / 54) else "." for i, ch in enumerate(r))) for j, r in enumerate(rows)]
    layers.append(pixels(rows, {"w": "#F0FAFF", "b": "#8AC8F0"}, C, 0.42, shot.at, (round(wx, 1), round(wy, 1)), (0.5, 0), moves=[bob, move("alpha", 1, *[((0, 1), (1 / 3, 0), (1, 0)), ((0, 0), (1 / 3, 1), (2 / 3, 0), (1, 0)), ((0, 0), (2 / 3, 1), (1, 1))][k], ease="step")]))
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
for q in range(4):
    layers.append(pixels(puff, {"x": "#E8F4FF"}, C, 0.43, shot.at, (round(wx, 1), round(wy + 78, 1)), moves=[move("y", 6, 0, 34, phase=q / 4, ease="line"), move("x", 6, 0, (-1) ** q * 18, phase=q / 4), move("scale", 6, 0.7, 2.6, phase=q / 4, ease="line"), move("alpha", 6, (0, 0), (0.2, 0.34), (1, 0), phase=q / 4)]))
layers += drift(1, 190, 3.0, 24, 0.55, False)
# birds circle the towers
BIRD = [["b.....b", ".bb.bb.", "...b..."], [".......", "bbb.bbb", "...b..."], ["...b...", ".bb.bb.", "b.....b"], [".......", "bbb.bbb", "...b..."]]
for i, (cx, cy, rx, ry, t) in enumerate(((20, -128, 72, 16, 12), (-40, -98, 60, 12, 12), (60, -76, 50, 10, 8))):
    layers += frames(BIRD, {"b": "#E8E4F8" if NIGHT else "#4A5A80"}, C * 0.9, 0.2, 0.5, shot.at, (cx, cy), moves=along(t, lambda u, i=i, rx=rx, ry=ry: (rx * math.cos(6.28319 * (u + i / 3)), ry * math.sin(6.28319 * (u + i / 3))), 16, turn=False))
if NIGHT:
    tx, ty = shot.spot(0.35, 0.9, 0)
    layers += halo(shot.at, [(round(tx, 1), round(ty, 1), 96)], "#FFC070", 0.24, every=6, levels=4)
write(__file__, layers + [path(rect(-2000, 246, 4000, 2500), "#5E5AA8" if NIGHT else "#C0D4EC", 0.56, shot.at)], ["#0A1038", "#1C2262", "#4A3E8E", "#A86E9E"], [0, 0.35, 0.60, 1], L, still=1)
