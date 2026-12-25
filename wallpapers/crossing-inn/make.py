"""Writes live.json: a crooked timbered inn at a crossroads in the evening: warm windows, a swinging sign with a fox, smoke, a signpost, a well. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.80), (0, 2.5, 14), 0, 37, 210, 95)
GROUND, WALL, BEAM, ROOF, STONE_, DOOR, GLASS, LEAF, BARK, LAMP, IRON, POST, FLOWER = range(13)


def parts(x, y, z):
    yield (y - 0.10 * (rough(x * 0.8, z * 0.8) - 0.5) - 0.03 * (rough(x * 5, z * 5) - 0.5)) * 0.85, GROUND
    # ground floor of stone, a wider upper floor of timber, all of it a little crooked
    lean = 0.035 * y * np.sin(y * 0.8)
    u = x - 0.25 - lean
    g = box(u, y - 0.85, z + 1.6, 1.95, 0.85, 1.15)
    way_ = np.maximum(arched(u + 0.75, y, 0.36, -0.1, 0.92), -0.62 - z)
    yield np.maximum(g, -way_), STONE_
    yield np.maximum(arched(u + 0.75, y, 0.36, -0.1, 0.92), np.abs(z + 0.62) - 0.04), DOOR
    up = box(u, y - 2.35, z + 1.5, 2.15, 0.68, 1.25)
    sag = 0.10 * np.sin(np.clip((u + 2.4) / 4.8, 0, 1) * 3.14159)
    gab = np.maximum(np.maximum(np.abs(u - 0.95) * 1.15 + (y - 4.35), 3.0 - y), np.abs(z + 1.0) - 0.95)
    main = np.maximum(np.maximum((np.abs(z + 1.5) * 0.95 + (y - 4.15 + sag)) * 0.72, 2.95 - y), np.abs(u) - 2.12)
    yield np.minimum(np.minimum(up, np.maximum(gab, np.abs(u - 0.95) - 1.0)), main), WALL
    b = np.minimum(box(u, y - 1.72, z + 1.5, 2.22, 0.075, 1.32), box(u, y - 3.0, z + 1.5, 2.20, 0.06, 1.30))
    for q in (-2.12, -1.35, -0.45, 0.10, 0.95, 1.80, 2.12):
        b = np.minimum(b, box(u - q, y - 2.35, z + 0.25, 0.05, 0.66, 0.045))
    for q, s in ((-1.73, 1), (0.52, -1)):
        X, Y = spin(u - q, y - 2.35, 32 * s)
        b = np.minimum(b, np.maximum(box(X, Y, z + 0.25, 0.042, 0.80, 0.04), np.abs(y - 2.35) - 0.64))
    b = np.minimum(b, np.maximum(np.abs(np.abs(u - 0.95) * 1.15 + (y - 4.30)) - 0.09, np.maximum(np.abs(z + 0.04) - 0.06, 3.0 - y)) * 0.65)
    b = np.minimum(b, box(u - 0.95, y - 3.55, z + 0.03, 0.045, 0.6, 0.035))
    yield b, BEAM
    r1 = np.maximum(np.maximum(np.abs((np.abs(z + 1.5) * 0.95 + (y - 4.30 + sag)) * 0.72) - 0.07, np.abs(u) - 2.42), 2.72 - y)
    r2 = np.maximum(np.maximum(np.abs((np.abs(u - 0.95) * 1.15 + (y - 4.50)) * 0.66) - 0.07, np.abs(z + 1.0) - 1.18), 2.85 - y)
    yield (np.minimum(r1, r2) + 0.02 * np.sin(u * 23) * np.sin(y * 21)) * 0.8, ROOF
    ch = box(u + 1.35, y - 4.35, z + 1.7, 0.27, 0.85, 0.27, 0.02)
    yield np.minimum(ch, box(u + 1.35, y - 5.15, z + 1.7, 0.33, 0.07, 0.33)), STONE_
    # steps, a bench, barrels
    yield box(u + 0.75, y - 0.06, z + 0.25, 0.55, 0.07, 0.35, 0.02), STONE_
    ba = None
    for q, c in ((1.55, 0.1), (2.05, 0.0)):
        rr = np.hypot(u - q, z - c)
        e = np.maximum(rr - 0.24 - 0.05 * np.cos((y - 0.34) * 3.6), np.abs(y - 0.34) - 0.34)
        ba = e if ba is None else np.minimum(ba, e)
    yield ba * 0.85, POST
    # the sign on its arm
    yield np.minimum(box(u + 2.42, y - 1.60, z + 0.45, 0.34, 0.03, 0.03), stick(u, y, z, (-2.0, 1.32, -0.45), (-2.5, 1.58, -0.45), 0.022)), IRON
    # the signpost at the crossing, boards to all sides
    px, pz = x - 1.55, z - 2.3
    X, Y = spin(px, y, 3)
    yield np.maximum(np.hypot(X, pz) - 0.062, y - 1.72), BARK
    s = None
    for h, w, t, d in ((1.52, 0.42, 6, 1), (1.24, 0.38, -8, -1), (0.97, 0.36, 4, 1)):
        A, B = spin(X - d * 0.24, Y - h, t)
        e = np.maximum(box(A, B, pz - 0.07, w, 0.095, 0.025, 0.01), (d * A + np.abs(B) * 1.1 - w) * 0.7)
        s = e if s is None else np.minimum(s, e)
    yield s, POST
    # a lamp beside the door, a tree, bushes
    yield box(u + 1.28, y - 1.22, z + 0.30, 0.065, 0.10, 0.065, 0.01), LAMP
    yield np.minimum(box(u + 1.28, y - 1.36, z + 0.30, 0.09, 0.03, 0.09), box(u + 1.28, y - 1.40, z + 0.40, 0.02, 0.02, 0.14)), IRON
    yield np.maximum(np.hypot(x + 4.0 + 0.10 * np.sin(y * 2), z + 1.6) - 0.20 - 0.2 * np.exp(-np.clip(y, 0, 9) * 3), y - 2.6), BARK
    f = np.minimum(ball(x + 4.0, y - 3.2, z + 1.6, 1.25, 1.05, 1.2), ball(x - 4.4, y - 2.6, z + 2.4, 1.3, 1.6, 1.2))
    f = np.minimum(f, np.min([ball(x - a, y - 0.22, z - c, r, r * 0.8, r) for a, c, r in ((2.75, -0.5, 0.45), (3.3, 0.1, 0.40), (-2.35, -0.6, 0.36), (4.4, 0.6, 0.55), (-4.2, 0.2, 0.55), (-3.4, -0.4, 0.42))], 0))
    yield (f + 0.32 * (rough(x * 4, y * 4, z * 4, 3) - 0.5)) * 0.65, LEAF
    w = None                                                     # boxes with flowers under the windows
    for q, h in ((-0.90, 1.98), (0.52, 1.98), (1.38, 1.98)):
        e = ball(u - q, y - h - 0.04, z + 0.12, 0.27, 0.085, 0.09) + 0.05 * (rough(x * 13, y * 13, z * 13, 2) - 0.5)
        w = e if w is None else np.minimum(w, e)
    yield w * 0.8, FLOWER


WINDOWS = [(-0.90, 2.36, 0.24, 0.27), (0.52, 2.36, 0.24, 0.27), (1.38, 2.36, 0.24, 0.27), (0.60, 1.05, 0.33, 0.27), (1.40, 1.05, 0.26, 0.27), (0.95, 3.42, 0.17, 0.22)]


def surface(p, n, m):
    x, y, z = p.T
    u = x - 0.25 - 0.035 * y * np.sin(y * 0.8)
    tab = ["#6A9A48", "#F0DCB4", "#5E3E2C", "#9A4A3C", "#A89C94", "#3E5E9A", "#FFC868", "#4A9246", "#6A4C38", "#FFD890", "#3A3440", "#A8764A", "#E86A7A"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    g = m == GROUND
    c = mix(rgb("#3E7A3A"), rgb("#96C452"), rough(x * 3, z * 3)) * (0.8 + 0.4 * chance(np.floor(x * 16), np.floor(z * 9)))[:, None]
    e = 0.35 * (rough(x * 2, z * 2, 3.0) - 0.5)
    road = np.minimum(np.abs(x + 0.55 + 0.22 * (z - 0.2)) - 0.42 - 0.16 * np.clip(z, 0, 9), np.abs(z - 2.2 - 0.12 * x) - 0.72) + e < 0
    road &= z > -0.6
    c = np.where(road[:, None], rgb("#C8A47A") * (0.70 + 0.45 * rough(x * 7, z * 7))[:, None], c)
    peb = road & (chance(np.floor(x * 11), np.floor(z * 8)) < 0.10)
    c = np.where(peb[:, None], rgb("#A89888"), c)
    fl = ~road & (chance(np.floor(x * 13), np.floor(z * 9)) < 0.045)
    c = np.where(fl[:, None], np.stack([rgb(q) for q in ("#FFE07A", "#FFFFFF", "#F0A0C0")])[(chance(np.floor(x * 13), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    w = m == WALL
    base = np.where(w[:, None], base * (0.82 + 0.3 * rough(x * 3, y * 3, z * 3))[:, None], base)
    s = m == STONE_
    base = np.where(s[:, None], base * blocks(p, n, 0.36, 0.20, 0.035)[:, None], base)
    r = m == ROOF
    j = np.floor(y / 0.135)
    side = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), z, x)
    base = np.where(r[:, None], base * (0.62 + 0.55 * chance(np.floor(side / 0.17 + 0.5 * (j % 2)), j))[:, None] * np.where(np.modf(np.abs(y / 0.135))[0] < 0.16, 0.7, 1)[:, None], base)
    base = np.where((r & (rough(x * 1.6, y * 1.6, z * 1.6) > 0.62))[:, None], rgb("#7E9A4C") * (0.6 + 0.6 * rough(x * 12, y * 12, z * 12))[:, None], base)
    base = np.where(((m == BEAM) | (m == BARK) | (m == POST))[:, None], base * grain(p, 0.8)[:, None], base)
    hoop = (m == POST) & (np.abs(np.abs(y - 0.34) - 0.17) < 0.028) & (x > 1.3)
    base = np.where(hoop[:, None], rgb("#4A4650"), base)
    d = m == DOOR
    base = np.where(d[:, None], base * np.where(np.abs(np.modf(np.abs(u * 7 + 20))[0] - 0.5) > 0.44, 0.6, 1)[:, None], base)
    knob = d & (np.hypot(u + 0.53, y - 0.62) < 0.035)
    base = np.where(knob[:, None], rgb("#F0C050"), base)
    front = (w | s | (m == BEAM)) & (n[:, 2] > 0.6)
    for a, h, hw, hh in WINDOWS:
        q = np.maximum(np.abs(u - a) - hw, np.abs(y - h) - hh)
        base = np.where((front & (q < 0.055))[:, None], rgb("#6A4630"), base)
        gl = front & (q < 0)
        k = np.abs(np.modf(np.abs((u - a) * 8 + (y - h) * 8 + 20.5))[0] - 0.5) < 0.09
        k |= np.abs(np.modf(np.abs((u - a) * 8 - (y - h) * 8 + 20.5))[0] - 0.5) < 0.09
        base = np.where(gl[:, None], np.where(k[:, None], rgb("#4A3428"), rgb("#8AB8D0") if not NIGHT else rgb("#6A4630")), base)
        warm = 0.80 + 0.45 * np.exp(-((u - a) ** 2 + (y - h + 0.1) ** 2) * 12)
        emit = np.where((gl & ~k)[:, None], rgb("#FFBE5C") * (warm * (1.05 if NIGHT else 0.12))[:, None], emit)
    pane = d & (np.hypot(u + 0.75, y - 1.0) < 0.14)
    emit = np.where(pane[:, None], rgb("#FFBE5C") * (1.0 if NIGHT else 0.15), emit)
    l = m == LEAF
    base = np.where(l[:, None], mix(rgb("#2E7440"), rgb("#94CE58"), np.clip(0.5 * rough(x * 5, y * 5, z * 5, 2) + 0.5 * chance(np.floor(x * 12), np.floor(y * 12), np.floor(z * 12)), 0, 1)), base)
    q = m == FLOWER
    i = chance(np.floor(x * 15), np.floor(y * 15), np.floor(z * 15))
    base = np.where(q[:, None], np.where((i < 0.45)[:, None], rgb("#4A8E3E"), np.where((i < 0.72)[:, None], rgb("#F0607A"), rgb("#FFE0A0"))), base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFC870") * (1.25 if NIGHT else 0.3), emit)
    return dict(base=base, emit=emit, thin=l * 0.4)


scene = Scene(parts, surface, [((-8.4, -0.2, -3.9), (8.4, 5.6, 2.5)), ((-8.4, -0.2, 2.4), (8.4, 0.3, 8.0))], fade([(0, "#F0A078"), (0.3, "#8A5E9E"), (1, "#1E2460")]), sun=(-0.55, 0.52, 0.66), warm="#C8BCF0" if NIGHT else "#FFF0D0", bright=0.68, cool="#5A5CB0", dim=0.58, lamps=[((-1.0, 1.2, 0.35), "#FFB050", 1.7), ((0.95, 0.9, 0.35), "#FFB050", 1.6), ((-0.4, 0.4, 0.9), "#FFB050", 1.1)], airy=(LAMP, IRON))


def back(o, d):                                                  # hills with a wood on them
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((11, "#7A5A9A" if NIGHT else "#A8C8DC"), (6.0, "#5A4A8A" if NIGHT else "#84B4A8"), (1.5, "#3E3E74" if NIGHT else "#6AA47C"))):
        w = (30, 20, 12)[k]
        line = t + (7, 5, 3)[k] * (rough(x / w + k * 7 + 2, k * 3.0, 0.0, 3) - 0.5) * 2 + (0.8 * np.abs(np.sin(x * (0.9 + 0.3 * k) + k)) if k else 0)
        out.append((far(c) * (0.88 + 0.24 * rough(x * 0.35, y * 0.7 + k))[:, None], ok & (y < line)))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
C = shot.cell
layers = [*stars(90, 12, 0.36), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
# the sign swings; a sleeping fox on it
sx, sy = shot.spot(-2.50 + 0.25 + 0.06, 1.58, -0.45)
if not NIGHT:
    kit.OWN.update(["#2E5A5A", "#F0803A", "#FFF4E0", "#E0A848", "#F0C860"])
SIGN = ["..c.......c..", "..c.......c..", "bbbbbbbbbbbbb", "bgggggggggggb", "bggggggogoggb", "bgggggoooookb", "bgoooooooooob", "bgoooooowwogb", "bowwooooooggb", "bgwooooooogyb", "bgggggggggygb", "bbbbbbbbbbbbb"]
layers.append(pixels(SIGN, {"c": "#3A3440", "b": "#E0A848", "g": "#2E5A5A", "o": "#F0803A", "w": "#FFF4E0", "k": "#3A2420", "y": "#F0C860"}, C * 1.05, 0.46, shot.at, (round(sx, 1), round(sy, 1)), (0.5, 0), moves=[move("turn", 4, -5, 5, -5)]))
spots = [(*shot.spot(a + 0.25, h, -0.2), 46) for a, h, *_ in WINDOWS[:5]] + [(*shot.spot(-1.03, 1.22, -0.25), 56)]
if NIGHT:
    layers += halo(shot.at, [(round(a, 1), round(b, 1), c) for a, b, c in spots], "#FFB45A", 0.22, every=6, levels=4)
kx, ky = shot.spot(-1.10 + 0.06, 5.2, -1.7)
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
layers += [pixels(puff, {"x": "#D8C8E8" if NIGHT else "#FFFFFF"}, C, 0.38, shot.at, (round(kx, 1), round(ky, 1)), moves=[move("y", 12, 0, -64, phase=q / 6, ease="line"), move("x", 12, 0, 12, 20, 40, phase=q / 6), move("scale", 12, 0.5, 2.0, phase=q / 6, ease="line"), move("alpha", 12, (0, 0), (0.10, 0.5), (0.6, 0.2), (1, 0), phase=q / 6)]) for q in range(6)]
# fireflies
for i in range(12):
    x, y = -165 + 330 * float(chance(i, 1.0)), 26 - 110 * float(chance(i, 2.0))
    layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#E8FF8A" if NIGHT else "#FFFFFF"}, C, 0.6, shot.at, (round(x, 1), round(y, 1)), moves=[move("y", (8, 12)[i % 2], 6, -12, 6, phase=i * 0.618 % 1), move("x", 12, -10, 12, -10, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0, 0.95, 0, phase=i * 0.29 % 1)], _glow="fire"))
write(__file__, layers + [shot.under("#2A3444" if NIGHT else "#6A9A54")], ["#0E1440", "#28286A", "#6A4E94", "#E09480"], [0, 0.35, 0.58, 0.80], L, still=1)
