"""Writes live.json: a smithy cut into rock: the hammer strikes by itself, sparks fly, the bellows breathe, a river of glowing metal runs into its mold. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.8, 13), 0, 38, 205, 95)
AX = 1.30                                                       # where the anvil stands
FLOOR, ROCK, STONE_, IRON, HOT, WOOD, LEATHER, BRASS, SHIELD, STEEL, COAL = range(11)


def parts(x, y, z):
    yield y - 0.03 * (rough(x * 5, z * 5) - 0.5), FLOOR
    n = rough(x * 0.9, y * 0.9, z * 0.9, 4)
    yield (z + 2.3 - 1.3 * (n - 0.5) - 0.35 * np.clip(np.abs(x) - 3.0, 0, 9) ** 1.5) * 0.6, ROCK
    # two pillars with carved rings, and the furnace between them
    r = np.maximum(np.abs(np.abs(x) - 2.72), np.abs(z + 1.0)) + 0.35 * np.minimum(np.abs(np.abs(x) - 2.72), np.abs(z + 1.0))
    p = np.maximum(r - 0.50 - 0.16 * np.exp(-np.clip(y, 0, 9) * 3) - 0.14 * (np.abs(y - 3.55) < 0.22) - 0.07 * (np.abs(y - 1.1) < 0.12), y - 5.4)
    yield p * 0.7, STONE_
    f = np.maximum(box(x, y - 1.35, z + 1.6, 1.62, 1.35, 0.85, 0.05), -np.maximum(arched(x, y, 0.88, 0.62, 1.28), -1.9 - z))
    f = np.minimum(f, np.maximum(np.maximum(np.abs(x) - np.interp(y, [2.7, 4.0, 6], [1.5, 0.85, 0.85]), np.abs(z + 1.6) - 0.62), 2.7 - y) * 0.8)
    f = np.minimum(f, box(x, y - 2.72, z + 1.55, 1.78, 0.09, 0.98, 0.02))
    yield f, STONE_
    c = np.maximum(ball(x, y - 0.62, z + 1.35, 0.86, 0.30, 0.55), 0.6 - y)
    yield c + 0.05 * np.sin(x * 21) * np.sin(z * 19), COAL
    # the anvil on its block
    b = tube(np.hypot(x - AX, z - 0.95), y - 0.30, 0.42, 0.30, 0.03)
    yield b, WOOD
    u = x - AX
    a = np.minimum(np.minimum(box(u, y - 0.67, z - 0.95, 0.30, 0.07, 0.22, 0.02), np.maximum(np.abs(u) - np.interp(y, [0.7, 0.85, 1.0], [0.22, 0.14, 0.26]), np.maximum(np.abs(z - 0.95) - 0.14, np.abs(y - 0.86) - 0.15))), box(u + 0.02, y - 1.07, z - 0.95, 0.42, 0.09, 0.17, 0.02))
    a = np.minimum(a, np.maximum(np.hypot((y - 1.09) * 1.1, z - 0.95) - np.interp(u, [0.38, 0.86], [0.13, 0.015]), np.maximum(0.38 - u, u - 0.86)) * 0.8)
    yield a, IRON
    yield box(u + 0.10, y - 1.18, z - 0.95, 0.34, 0.025, 0.05, 0.01), HOT
    # bellows on the left, a tub of water, a rack of finished things on the right
    k = np.interp(x, [-2.5, -1.1], [0.36, 0.05])
    yield np.maximum(np.maximum(np.abs(y - 1.0) - k - 0.02 * np.sin(k * 90), np.abs(z - 0.1) - k - 0.05), np.abs(x + 1.8) - 0.62) * 0.7, LEATHER
    yield np.minimum(np.maximum(np.maximum(np.abs(np.abs(y - 1.0) - k - 0.035) - 0.03, np.abs(z - 0.1) - k - 0.12), np.abs(x + 1.8) - 0.66) * 0.7, np.min([stick(x, y, z, (-2.3, 0, 0.1 + s), (-2.1, 0.75, 0.1 + s * 0.6), 0.05) for s in (-0.3, 0.3)] + [stick(x, y, z, (-1.35, 0, 0.1 + s), (-1.35, 0.9, 0.1 + s * 0.4), 0.05) for s in (-0.3, 0.3)], 0)), WOOD
    yield stick(x, y, z, (-1.2, 1.0, 0.1), (-0.72, 0.85, -0.55), 0.06, 0.04), BRASS
    r = np.hypot(x + 2.25, z - 1.75)
    yield np.maximum(turned(r, y, [(0, 0.34), (0.5, 0.40)], False), -tube(r, y - 0.55, 0.34, 0.14)), WOOD
    yield np.minimum(tube(r, y - 0.42, 0.41, 0.03), tube(r, y - 0.12, 0.38, 0.03)), IRON
    yield tube(r, y - 0.43, 0.35, 0.01), STEEL
    rx, rz = x - 2.20, z + 0.15
    yield np.minimum(np.minimum(box(rx, y - 1.05, rz, 0.72, 0.05, 0.06), box(rx, y - 0.35, rz, 0.72, 0.05, 0.06)), box(np.abs(rx) - 0.70, y - 0.62, rz, 0.05, 0.62, 0.10)), WOOD
    s = None
    for i, (q, h) in enumerate(((-0.52, 1.75), (-0.28, 1.95), (-0.04, 1.65))):
        X = rx - q
        e = np.maximum(np.maximum(np.abs(X) + np.abs(rz - 0.09) * 2 - 0.06 * np.clip((h - y) * 5, 0, 1), np.abs(y - h / 2 - 0.1) - h / 2 + 0.1), -9) * 0.5
        s = e if s is None else np.minimum(s, e)
    yield s, STEEL
    d = np.hypot(rx - 0.38, y - 1.62)
    yield np.maximum(np.abs(rz - 0.20 - 0.14 * np.sqrt(np.clip(1 - (d / 0.46) ** 2, 0, 1))) - 0.03, d - 0.46) * 0.7, SHIELD
    yield np.minimum(ball(rx - 0.38, y - 1.62, rz - 0.34, 0.10), np.maximum(np.abs(d - 0.44) - 0.03, np.abs(rz - 0.21) - 0.045)), BRASS
    # tools hang over the furnace mantle
    t = None
    for q, h in ((-1.25, 0.62), (-1.0, 0.75), (1.0, 0.70), (1.26, 0.58)):
        e = np.minimum(box(x - q, y - 2.55 + h / 2, z + 0.52, 0.022, h / 2, 0.02), box(x - q, y - 2.55 + h, z + 0.52, 0.11, 0.075, 0.05, 0.01))
        t = e if t is None else np.minimum(t, e)
    yield t, IRON
    # the river of metal: a stone channel to the front
    ch = np.maximum(box(x + 1.05 + 0.35 * np.sin(z * 1.4), y - 0.06, z - 0.7, 0.26, 0.10, 2.0, 0.02), -np.maximum(np.abs(x + 1.05 + 0.35 * np.sin(z * 1.4)) - 0.16, 0.05 - y))
    yield ch, STONE_
    yield box(x + 1.05 + 0.35 * np.sin(z * 1.4), y - 0.08, z - 0.7, 0.17, 0.012, 1.95), HOT + 20


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#6A5E66", "#5E5A70", "#8A8090", "#4A4A5A", "#FF9A30", "#7A5236", "#8A4A30", "#E0A848", "#2E6E8A", "#B8C4D4", "#3A2A2E"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 13 + ["#FF8A20"] * 4])[np.minimum(m, 25)].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    i, j = np.floor(x / 0.8 + 0.5 * (np.floor(z / 0.6) % 2)), np.floor(z / 0.6)
    gap = np.maximum(np.abs(x / 0.8 + 0.5 * (j % 2) - i - 0.5) * 0.8 - 0.36, np.abs(z / 0.6 - j - 0.5) * 0.6 - 0.265) > 0
    base = np.where(f[:, None], base * (0.65 + 0.4 * chance(i, j) + 0.3 * (rough(x * 5, z * 5) - 0.5))[:, None] * np.where(gap, 0.5, 1)[:, None], base)
    k = m == ROCK
    v = rough(x * 2.2, y * 2.2, z * 2.2, 4)
    base = np.where(k[:, None], base * (0.45 + 1.1 * v)[:, None], base)
    s = m == STONE_
    base = np.where(s[:, None], base * blocks(p, n, 0.60, 0.32, 0.045)[:, None], base)
    band = s & (np.abs(np.abs(x) - 2.72) < 0.75) & (np.abs(y - 3.55) < 0.17)
    kn = np.abs(np.modf(np.abs(x * 2.6 + 20))[0] - 0.5) * 2
    base = np.where((band & (np.abs(np.abs((y - 3.55) / 0.17) - kn) < 0.28))[:, None], rgb("#F0B848"), base)
    c = m == COAL
    hot = np.clip(rough(x * 7, y * 7, z * 7, 3) * 2.6 - 0.75, 0, 1)
    emit = np.where(c[:, None], mix(rgb("#8A1A10"), rgb("#FFB040"), hot) * 1.15, emit)
    inner = s & (np.abs(x) < 0.90) & (z < -0.78) & (y > 0.6) & (y < 2.2)
    base = np.where(inner[:, None], base * 0.55, base)
    emit = np.where((m == HOT)[:, None], rgb("#FF9A40") * 1.2, emit)
    r = m >= 24
    flow = rough(x * 5, z * 3.2, 3.0, 3)
    emit = np.where(r[:, None], mix(rgb("#F04A10"), rgb("#FFD860"), np.clip(flow * 2.2 - 0.6, 0, 1)) * 1.1, emit)
    w = m == WOOD
    base = np.where(w[:, None], base * grain(p, 0.8)[:, None], base)
    l = m == LEATHER
    base = np.where(l[:, None], base * (0.75 + 0.4 * (np.modf(np.abs(x * 7 + 20))[0] < 0.7))[:, None], base)
    h = m == SHIELD
    a = np.arctan2(y - 1.62, x - 2.58)
    d = np.hypot(x - 2.58, y - 1.62)
    base = np.where(h[:, None], np.where((np.modf(np.abs(a / 6.28319 * 6 + 12))[0] < 0.5)[:, None], rgb("#2E6E9A"), rgb("#F0E4C8")), base)
    return dict(base=base, emit=emit, metal=((m == STEEL) | (m == BRASS)) * 0.6 + (m == IRON) * 0.3, gloss=((m == STEEL) | (m == BRASS)) * 0.8 + (m == IRON) * 0.5 + h * 0.4 + f * 0.15)


scene = Scene(parts, surface, [((-8.4, -0.05, -3.6), (8.4, 6.8, 2.8)), ((-8.4, -0.05, 2.7), (8.4, 0.05, 7.0))], fade([(0, "#1E1A2E"), (1, "#14101E")]), sun=(-0.35, 0.60, 0.72), warm="#A8A8E0", bright=0.42, cool="#5A5090", dim=0.62, lamps=[((0, 1.15, -0.5), "#FF7A28", 4.2), ((-1.1, 0.55, 1.4), "#FF7A28", 1.7), ((AX - 0.05, 1.65, 1.35), "#FFA040", 1.4), ((0, 4.6, 2.6), "#FFA858", 3.4)])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 60)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
C = shot.cell
hx, hy = shot.spot(0, 0.95, -1.2)
layers += halo(shot.at, [(round(hx, 1), round(hy, 1), 160)], "#FF7A30", 0.34, every=4)
for i, (a, s) in enumerate(((-28, 0.9), (-10, 1.2), (9, 1.3), (27, 0.95))):
    layers += burning(shot.at, (round(hx + a, 1), round(hy + 16, 1)), C, s, i * 0.27, 0.42, (0.8, 1.0, 0.75, 1.0)[i])
# the hammer strikes: up slowly, down fast; three blows, then it rests in the air
ax, ay = shot.spot(AX - 0.12, 1.20, 1.0)
HAMMER = ["................aaaa", "................abbc", "................abbc", "wwwwwwwwwwwwwwwwabbc", "dddddddddddddddddbbc", "................abbc", "................abbc", "................cccc"]
blow = [(0, -30)] + [k for i in range(3) for k in ((0.10 + 0.16 * i, -46), (0.15 + 0.16 * i, 0), (0.165 + 0.16 * i, -5))] + [(0.62, -26), (0.80, -34), (1, -30)]
layers.append(pixels(HAMMER, {"a": "#A8B0C0", "b": "#7A8298", "c": "#4A4E62", "w": "#C08A50", "d": "#7A5030"}, C * 1.6, 0.5, shot.at, (round(ax - 52, 1), round(ay - 3, 1)), (0.02, 0.9), moves=[move("turn", 8, *blow)]))
for i in range(12):                                              # each blow throws sparks
    n_, b = i % 3, 0.15 + 0.16 * (i % 3)
    a = -2.75 + 2.4 * float(chance(i, 1.0))
    r = 34 + 44 * float(chance(i, 2.0))
    dx, dy = round(r * math.cos(a), 1), round(r * math.sin(a), 1)
    layers.append(pixels(["x"] if i % 2 else ["xx", "xx"], {"x": ("#FFF0B0", "#FFC050", "#FF8A30")[i % 3]}, C, 0.55, shot.at, (round(ax, 1), round(ay, 1)), moves=[move("x", 8, (0, 0), (b, 0), (b + 0.07, dx), (b + 0.075, dx), (b + 0.12, 0), (1, 0)), move("y", 8, (0, 0), (b, 0), (b + 0.05, dy), (b + 0.075, dy + 14), (b + 0.12, 0), (1, 0)), move("alpha", 8, (0, 0), (b - 0.002, 0), (b, 1), (b + 0.05, 0.9), (b + 0.072, 0), (1, 0))], _glow="fire"))
layers.append(pixels(["...x...", "x..x..x", ".x.x.x.", "..xxx..", "xxxxxxx", "..xxx..", ".x.x.x.", "x..x..x", "...x..."], {"x": "#FFF4C8"}, C, 0.52, shot.at, (round(ax, 1), round(ay, 1)), moves=[move("alpha", 8, (0, 0), *[k for i in range(3) for k in ((0.149 + 0.16 * i, 0), (0.151 + 0.16 * i, 1), (0.175 + 0.16 * i, 0))], (1, 0))], _glow="fire"))
for i in range(10):                                              # embers rise from the coals
    x0 = -34 + 68 * float(chance(i, 5.0))
    t = (4, 6, 8)[i % 3]
    layers.append(pixels(["x"], {"x": ("#FFD070", "#FF9A40")[i % 2]}, C, 0.6, shot.at, (round(hx + x0, 1), round(hy - 4, 1)), moves=[move("y", t, 0, -80 - 60 * float(chance(i, 6.0)), phase=i * 0.618 % 1, ease="line"), move("x", t, 0, 10, -6, 8, phase=i * 0.618 % 1), move("alpha", t, (0, 0), (0.08, 1), (0.5, 0.7), (1, 0), phase=i * 0.618 % 1)], _glow="fire"))
for i in range(7):                                               # light runs down the channel
    zs = [-1.1 + 3.6 * k / 8 for k in range(9)]
    pts = [shot.spot(-1.05 - 0.35 * math.sin(q * 1.4), 0.10, q) for q in zs]
    x0, y0 = pts[0]
    layers.append(pixels(["xxx", ".xx"] if i % 2 else ["xx"], {"x": "#FFF2B0"}, C, 0.43, shot.at, (round(x0, 1), round(y0, 1)), moves=[move("x", 8, *[(k / 8, round(a - x0, 1)) for k, (a, _) in enumerate(pts)], phase=i / 7, ease="line"), move("y", 8, *[(k / 8, round(b - y0, 1)) for k, (_, b) in enumerate(pts)], phase=i / 7, ease="line"), move("alpha", 8, (0, 0), (0.12, 0.9), (0.85, 0.9), (1, 0), phase=i / 7)], _glow="fire"))
write(__file__, layers + [shot.under("#241E2A" if NIGHT else "#5A5058")], [PLAIN_, PLAIN_], [0, 1], L, still=1.2)
