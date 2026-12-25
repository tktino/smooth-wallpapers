"""Writes live.json: a robot with a suitcase waits on a bench; the moon above it is a ring that fills up piece by piece. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 1.8, 13), 0, 44, 150, 95)
GROUND, WOOD, IRON, CASE, STRAP, POST, SIGN, LAMP, TUFT = range(9)
bot = Robot(-0.42, 0.30, 0.30, 12, hands=((-0.36, 0.30, 0.22), (0.34, 0.30, 0.24)), sit=True, size=1.15, nod=-9)
top = lambda x, z: -0.10 * (np.abs(x) / 2.2) ** 2.0 - 0.02 * np.clip(-z, 0, 9) ** 1.5
q = 0.20


def steps_(x, z):                                                # a hill made of flat squares
    X, Z = (np.floor(x / q) + 0.5) * q, (np.floor(z / q) + 0.5) * q
    return np.floor(top(X, Z) / 0.10 + 0.5 * chance(np.floor(x / q), np.floor(z / q))) * 0.10


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    yield (y - steps_(x, z)) * 0.55, GROUND
    b = np.min([box(x, y - 0.46, z - 0.12 - 0.13 * k, 1.25, 0.03, 0.055, 0.012) for k in range(4)] + [box(x, y - 0.74 - 0.17 * k, z + 0.02 + 0.04 * k, 1.25, 0.065, 0.03, 0.012) for k in range(3)], 0)
    yield b, WOOD
    i = np.min([np.minimum(np.minimum(stick(x, y, z, (s, -0.05, 0.55), (s, 0.44, 0.50), 0.035), stick(x, y, z, (s, -0.05, -0.12), (s, 1.16, -0.12), 0.035)), stick(x, y, z, (s, 0.44, 0.52), (s, 0.42, -0.08), 0.030)) for s in (-1.05, 1.05)], 0)
    yield i, IRON
    c = box(x - 0.55, y - 0.70, z - 0.30, 0.30, 0.21, 0.14, 0.05)
    yield c, CASE
    s = np.minimum(np.maximum(np.abs(np.hypot(x - 0.55, y - 0.92) - 0.085) - 0.020, np.abs(z - 0.30) - 0.022), np.min([box(x - 0.55 - k, y - 0.70, z - 0.30, 0.028, 0.218, 0.148, 0.01) for k in (-0.17, 0.17)], 0))
    yield s, STRAP
    yield np.minimum(stick(x, y, z, (2.0, -0.2, -0.3), (2.0, 2.45, -0.3), 0.045), box(x - 2.0, y - 2.50, z + 0.3, 0.09, 0.05, 0.09, 0.02)), POST
    yield box(x - 2.0, y - 1.92, z + 0.22, 0.42, 0.27, 0.035, 0.06), SIGN
    yield ball(x - 2.0, y - 2.66, z + 0.3, 0.125), LAMP
    t = None
    for a, c_, h in ((-1.75, 0.9, 0.30), (-2.1, 0.5, 0.42), (1.55, 0.95, 0.26), (2.5, 0.6, 0.36), (-2.7, 1.1, 0.34), (0.2, 1.6, 0.20), (2.9, 1.2, 0.3)):
        for k in range(3):
            d = box(x - a - 0.08 * (k - 1), y - h * (0.35 + 0.2 * (k == 1)) + 0.1, z - c_, 0.022, h * (0.5 + 0.2 * (k == 1)), 0.022, 0.0)
            t = d if t is None else np.minimum(t, d)
    yield t, TUFT


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#3A3E9A", "#B87A54", "#3A3E5E", "#E8704A", "#FFD890", "#4A4E78", "#F4F0FA", "#FFE0A0", "#6AE0C0"] if NIGHT else ["#7ACC8A", "#C88A5E", "#4A5070", "#F0784E", "#FFE0A0", "#6A7090", "#FFFFFF", "#FFF0C0", "#3AA87A"]
    base = np.stack([rgb(tab[k]) if k < 9 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(p), F)
    robot_paint(p, m, base, emit, gloss)
    g = m == GROUND
    i, j = np.floor(x / q), np.floor(z / q)
    tone = chance(i, j, 4.0)
    c = mix(rgb("#2E3290"), rgb("#6A5AD0"), tone) if NIGHT else mix(rgb("#5AB878"), rgb("#A8E09A"), tone)
    lit = g & (chance(i, j, 9.0) < 0.05) & (n[:, 1] > 0.6)
    c = np.where((n[:, 1] < 0.5)[:, None], c * 0.65, c)
    base = np.where(g[:, None], c, base)
    if NIGHT:
        emit = np.where(lit[:, None], np.stack([rgb(k) for k in ("#6AE4FF", "#FF8CC8", "#FFD890")])[(chance(i, j, 2.0) * 3).astype(int) % 3] * 0.55, emit)
    base = np.where((m == WOOD)[:, None], base * grain(p, 0.5)[:, None], base) if "grain" in globals() else base
    s = (m == SIGN) & (n[:, 2] > 0.5)                              # on the sign: a small ring that turns, and a moon
    u, v = x - 2.0, y - 1.92
    a = np.arctan2(v, u)
    ring_ = s & (np.abs(np.hypot(u, v) - 0.155) < 0.032) & (np.abs(np.modf(np.abs(a / 6.28319 * 8 + 20))[0] - 0.5) < 0.34)
    base = np.where(ring_[:, None], rgb("#5A6AE8"), base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFD890") * (1.3 if NIGHT else 0.8), emit)
    return dict(base=base, emit=emit, gloss=gloss + (m == CASE) * 0.4)


scene = Scene(parts, surface, [((-6.2, -1.6, -2.6), (6.2, 2.95, 2.2)), ((-6.2, -1.6, 2.1), (6.2, 0.2, 9.5))], fade([(0, "#A08CFF"), (0.35, "#4A4AC0"), (1, "#141850")]), sun=(0.10, 0.75, -0.10) if False else (-0.42, 0.62, 0.66), warm="#C8CCFF" if NIGHT else "#FFF2DA", bright=0.85 if NIGHT else 1.2, cool="#5A60D0", dim=0.62, lamps=[((2.0, 2.6, 0.2), "#FFC878", 1.3)] if NIGHT else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88, keep=("#8CF4FF",))
kit.OWN.update(sheet.ink.values())
C = shot.cell
MOON = (0.5, 0.47)
# ---- the moon: a pale disc with craters, and a ring of twelve pieces around it
w = 92
y, x = np.mgrid[0:w, 0:w].astype(F) + 0.5 - w / 2
rad, ang = np.hypot(x, y), np.arctan2(x, -y) % 6.28319
disc = rad < 27
ball_ = np.sqrt(np.clip(1 - (rad / 27) ** 2, 0, 1))
light = np.clip(0.30 + 0.75 * (-0.42 * x / 27 - 0.45 * y / 27 + 0.75 * ball_), 0, 1.05)
light = light * (0.88 + 0.24 * rough(x / 9 + 5, y / 9, 0.0, 4))
for a, b, s in ((-8, -7, 6), (9, 4, 7.5), (-4, 12, 4.5), (13, -11, 3.5), (-16, 5, 3.5), (1, -17, 3), (3, 20, 2.6)):
    d = np.hypot(x - a, y - b)
    light = np.where(d < s, light * 0.80, np.where((d < s + 1.2) & (x - a + y - b > 0), light * 1.12, light))
moon = mix(rgb("#6A64C8" if NIGHT else "#A8C0E8"), rgb("#FFF8E8" if NIGHT else "#FFFFFF"), np.clip(light, 0, 1).ravel()).reshape(w, w, 3) ** (1 / 2.2)
ms = Sheet([(moon, disc)], 24)
kit.OWN.update(ms.ink.values())
piece = np.floor(ang / 6.28319 * 12)
inn = np.abs(ang / 6.28319 * 12 - piece - 0.5) < 0.40
ring_ = (rad > 33) & (rad < 41) & inn
OFF, ON, HOT = ("#34389A", "#8CF4FF", "#FFFFFF") if NIGHT else ("#A8CCF0", "#FFFFFF", "#FFF0B0")
kit.OWN.update([OFF, ON, HOT])
def rows_(on, k="x"):
    ys, xs = np.where(on)
    a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return ["".join(k if v else "." for v in r) for r in on[a:b, c:d]], (round(((c + d) / 2 - w / 2) * C, 2), round(((a + b) / 2 - w / 2) * C, 2))
layers = [*stars(70, 12, 0.34)] if NIGHT else []
if NIGHT:
    layers += halo(MOON, [(0, 0, 118)], "#A8A0FF", 0.30, every=12, depth=0.10, levels=4, alpha=(0.75, 1, 0.75))
layers += ms.cut(ms.rows(moon, disc), C, 0.12, MOON, moves=[move("scale", 24, (0, 1), (0.52, 1), (0.545, 1.07), (0.59, 1), (1, 1))])
rs, off = rows_(ring_)
layers.append(pixels(rs, {"x": OFF}, C, 0.13, MOON, off, alpha=0.9))
# it fills in twelve seconds, shines, and rests, then empties again piece by piece
for k in range(12):
    rs, off = rows_(ring_ & (piece == k))
    a, b = (0.6 + k) / 24, (17.0 + k * 0.5) / 24
    layers.append(pixels(rs, {"x": ON}, C, 0.14, MOON, off, moves=[move("alpha", 24, (0, 0), (a, 0), (a + 0.012, 1), (b, 1), (b + 0.012, 0), (1, 0)), move("scale", 24, (0, 1), (a, 0.6), (a + 0.018, 1.12), (a + 0.035, 1), (1, 1))]))
# when the ring is full: small lights fly out in all directions, and the robot gets a heart
for i in range(16):
    t = 6.28319 * i / 16
    far = 118 + 34 * (i % 3)
    layers.append(pixels(["xx", "xx"] if i % 2 else [".x.", "xxx", ".x."], {"x": (HOT, "#FF8CC8", "#8CF4FF", "#FFE08A")[i % 4]}, C, 0.15, MOON, (0, 0), moves=[move("x", 24, (0, 70 * math.cos(t)), (0.525, 70 * math.cos(t)), (0.60, far * math.cos(t)), (0.66, far * 1.06 * math.cos(t)), (1, far * 1.06 * math.cos(t)), ease="line"), move("y", 24, (0, 70 * math.sin(t)), (0.525, 70 * math.sin(t)), (0.60, far * math.sin(t)), (0.66, far * 1.06 * math.sin(t) + 14), (1, far * 1.06 * math.sin(t) + 14), ease="line"), move("alpha", 24, (0, 0), (0.525, 0), (0.532, 1), (0.60, 0.9), (0.66, 0), (1, 0))]))
kit.OWN.update(["#FF8CC8", "#8CF4FF", "#FFE08A", "#FF6A8A"])
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.4)
layers += blink(bot, shot, C, 0.42, 6, 0.1)
hx, hy = shot.spot(-0.42, 2.25, 0.3)
layers.append(pixels([".x.x.", "xxxxx", "xxxxx", ".xxx.", "..x.."], {"x": "#FF6A8A"}, C * 1.2, 0.6, shot.at, (round(hx + 10, 1), round(hy, 1)), moves=[move("y", 24, (0, 0), (0.55, 4), (0.62, -14), (0.72, -20), (1, -20)), move("alpha", 24, (0, 0), (0.55, 0), (0.57, 1), (0.66, 1), (0.72, 0), (1, 0)), move("scale", 24, (0, 0.5), (0.55, 0.5), (0.58, 1.25), (0.60, 1), (1, 1))]))
if NIGHT:
    lx, ly = shot.spot(2.0, 2.66, -0.3)
    layers += halo(shot.at, [(round(lx, 1), round(ly, 1), 56)], "#FFD890", 0.32, every=6, levels=4)
    for i in range(7):
        a, b = shot.spot(-2.6 + 0.85 * i, 0.3 + 0.5 * float(chance(i, 1.0)), 0.8)
        layers.append(pixels(["x"], {"x": "#8CF4FF"}, C * 1.2, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -26, phase=i * 0.38 % 1, ease="line"), move("x", 8, 0, 6, -4, 0, phase=i * 0.38 % 1), move("alpha", 8, (0, 0), (0.2, 0.9), (0.7, 0.7), (1, 0), phase=i * 0.38 % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
ground = ["#0E1146", "#22267E", "#4A40AC", "#7A62D0"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#DCEEFA"]
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.58, 0.78], L, still=10)
