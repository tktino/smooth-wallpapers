"""Writes live.json: a school built into an old giant tree, with round rooms, bridges and lanterns. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.78), (0, 3.6, 15), 0, 31, 212, 108)
GROUND, BARK, LEAF, WALL, ROOF, WOOD, LAMP, PATH, GLOW = range(9)
# rooms on the branches: x, y, z, radius, height, roof
ROOMS = [(-1.75, 2.15, 0.55, 0.62, 0.95, "#B8482E"), (1.80, 2.95, 0.45, 0.58, 0.95, "#3A6EA8"), (0.05, 3.90, 0.75, 0.66, 1.0, "#7A4AA0"), (-4.6, 1.5, -1.6, 0.62, 1.0, "#3A6EA8"), (4.7, 1.9, -1.4, 0.64, 1.0, "#B8482E")]
HEADS = [(-2.5, 4.5, -0.9, 1.35), (2.55, 4.9, -0.9, 1.35), (0.0, 5.05, -0.9, 1.5), (-1.25, 4.95, -0.4, 1.0), (1.35, 5.05, -0.5, 1.0), (-3.4, 3.7, -1.1, 0.95), (3.5, 4.1, -1.0, 0.95), (-5.4, 3.6, -2.4, 1.3), (5.6, 4.0, -2.2, 1.3), (-6.9, 3.3, -2.6, 1.2), (7.0, 3.6, -2.6, 1.2)]


def parts(x, y, z):
    hill = 0.35 * np.exp(-(x * x + z * z) / 14) - 0.10
    yield (y - hill + 0.04 * (rough(x * 2, z * 2) - 0.5)) * 0.8, GROUND
    a = np.arctan2(z, x)
    r = np.hypot(x - 0.10 * np.sin(y * 0.9), z)
    knots = 0.09 * np.sin(a * 7 + 1.4 * np.sin(y * 1.3)) + 0.05 * np.sin(a * 13 - y * 2)
    trunk = r - np.interp(y, [-0.2, 0.25, 0.9, 2.4, 4.2, 5.4], [2.15, 1.55, 1.12, 0.92, 0.72, 0.45]) - knots * np.interp(y, [0, 1, 5], [1.6, 1.0, 0.6])
    d = np.maximum(trunk * 0.62, y - 5.4)
    for p, q, w0, w1 in (((-0.5, 1.6, 0.2), (-2.0, 2.10, 0.5), 0.36, 0.24), ((0.5, 2.3, 0.2), (2.0, 2.88, 0.4), 0.34, 0.22), ((-0.4, 3.0, -0.2), (-2.8, 4.1, -0.8), 0.34, 0.18), ((0.4, 3.3, -0.2), (2.9, 4.5, -0.8), 0.32, 0.18)):
        d = melt(d, stick(x, y, z, p, q, w0, w1), 0.22)
    door = arched(x + 0.05, y, 0.40, 0.2, 1.05)
    d = np.maximum(d, -np.maximum(door, 0.75 - z))
    yield d, BARK
    yield np.maximum(np.abs(door - 0.04) - 0.07, np.abs(z - 1.18) - 0.10) * 0.8, WOOD
    yield np.maximum(door, np.abs(z - 0.92) - 0.05), 9
    far_ = np.min([np.maximum(np.hypot(x - q, z + 2.0) - 0.36 - 0.03 * np.sin(np.arctan2(z + 2.0, x - q) * 6), y - 3.4) for q in (-5.4, 5.6)], 0)
    yield far_ * 0.8, BARK
    w, f, t = None, None, None
    for i, (a0, b0, c0, s, h, _) in enumerate(ROOMS):
        q = np.hypot(x - a0, z - c0)
        e = turned(q, y - b0, [(0, s * 0.92), (h * 0.5, s), (h, s * 0.94)], False)
        w = e if w is None else np.minimum(w, e)
        yield np.maximum(q - np.interp(y - b0, [h - 0.10, h + 0.25, h + 0.75, h + 1.05], [s * 1.42, s * 0.92, s * 0.36, 0.02]) - 0.02 * np.sin((y) * 26), np.maximum(b0 + h - 0.08 - y, y - b0 - h - 1.05)) * 0.6, 20 + i
        e = np.minimum(tube(q, y - b0 + 0.05, s * 1.5, 0.06), np.maximum(np.abs(q - s * 1.42) - 0.025, np.minimum(np.abs(y - b0 - 0.30) - 0.03, np.maximum(np.abs(np.modf(np.abs(np.arctan2(z - c0, x - a0) * 2.6 + 20))[0] - 0.5) * 0.36 - 0.03, np.abs(y - b0 - 0.15) - 0.16))))
        f = e if f is None else np.minimum(f, e)
    yield w, WALL
    # a stair around the trunk and rope bridges between the rooms
    u = np.modf((a / 6.28319 - y / 2.1) * 1.0 + 40.65)[0]
    stair = np.maximum(np.maximum(np.abs(u - 0.5) * 2.1 - 0.05 - 0.02 * np.sin(a * 40), r - 1.62), np.maximum(0.9 - r, np.maximum(y - 2.1, 0.3 - y))) * 0.5
    f = np.minimum(f, stair)
    for (p, q, sag) in (((-1.0, 2.22, 0.9), (1.05, 3.0, 0.9), 0.35), ((-2.4, 2.15, 0.2), (-4.0, 1.55, -1.2), 0.22), ((2.4, 2.95, 0.1), (4.1, 1.95, -1.0), 0.25)):
        k = np.clip((x - p[0]) / (q[0] - p[0]), 0, 1)
        yy, zz = p[1] + (q[1] - p[1]) * k - sag * 4 * k * (1 - k), p[2] + (q[2] - p[2]) * k
        off_ = np.maximum(np.maximum(p[0], q[0]) * -1 + x, np.minimum(p[0], q[0]) - x)
        plank = np.maximum(np.maximum(np.abs(y - yy) - 0.03, np.abs(z - zz) - 0.24), np.abs(np.modf(np.abs(x * 6))[0] - 0.5) / 6 - 0.065)
        rope = np.minimum(np.hypot(y - yy - 0.34, np.abs(z - zz) - 0.24) - 0.02, np.maximum(np.hypot(np.abs(np.modf(np.abs(x * 2.4))[0] - 0.5) / 2.4, np.abs(z - zz) - 0.24) - 0.014, np.abs(y - yy - 0.17) - 0.17))
        f = np.minimum(f, np.maximum(np.minimum(plank, rope), off_) * 0.7)
    yield f, WOOD
    for a0, b0, c0, s in HEADS:
        e = ball(x - a0, y - b0, z - c0, s, s * 0.72, s)
        t = e if t is None else melt(t, e, 0.15)
    near = t < 0.6
    t = np.where(near, t + 0.42 * (rough(x * 2.6, y * 2.6, z * 2.6, 3) - 0.5) + 0.06 * np.sin(x * 17) * np.sin(y * 15) * np.sin(z * 16), t - 0.1)
    yield t * 0.68, LEAF
    # bushes and lamp posts at the path
    b = np.min([ball(x - q, y - 0.15, z - c, s, s * 0.8, s) for q, c, s in ((-2.9, 1.2, 0.5), (3.0, 1.0, 0.55), (-5.0, 1.6, 0.6), (5.2, 1.4, 0.6), (-3.6, 0.6, 0.6), (3.9, 0.3, 0.7))], 0)
    yield (b + 0.22 * (rough(x * 5, y * 5, z * 5, 3) - 0.5)) * 0.7, LEAF
    q = np.hypot(np.abs(x - 0.25 * np.sin(z)) - 1.15, z - 3.2)
    yield tube(q, y - 0.55, 0.04, 0.6), WOOD
    yield ball(np.abs(x - 0.25 * np.sin(3.2)) - 1.15, y - 1.22, z - 3.2, 0.13), LAMP


def surface(p, n, m):
    x, y, z = p.T
    on_ = 1.0 if NIGHT else 0.0
    tab = ["#4E8A4A", "#7A5640", "#4A9A52", "#F0DDB4", "#B8482E", "#8E6240", "#FFDFA0", "#C8A880", "#FFE0A0", "#5A3A2A"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 20])[m].copy()
    emit = np.zeros_like(base)
    g = m == GROUND
    c = mix(rgb("#3E7E44"), rgb("#8AC85E"), rough(x * 3, z * 3))
    way = np.abs(x - 0.25 * np.sin(z)) < 0.62 + 0.05 * z
    st = np.hypot(np.modf(np.abs(x * 2.4 + 0.5 * (np.floor(z * 2.2) % 2) + 20))[0] - 0.5, np.modf(np.abs(z * 2.2 + 20))[0] - 0.5) < 0.44
    c = np.where((way & (z > 0.9))[:, None], np.where(st[:, None], rgb("#C8B898") * (0.75 + 0.35 * chance(np.floor(x * 2.4), np.floor(z * 2.2)))[:, None], rgb("#7E6A4E")), c)
    fl = ~way & (chance(np.floor(x * 8), np.floor(z * 6)) < 0.06)
    c = np.where(fl[:, None], np.stack([rgb(q) for q in ("#FFE07A", "#FFFFFF", "#F0A0D0")])[(chance(np.floor(x * 8), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    b = m == BARK
    a = np.arctan2(z, x)
    base = np.where(b[:, None], base * (0.55 + 0.85 * rough(a * 9 + 0.6 * np.sin(y * 2), y * 1.6, 0.0, 3))[:, None], base)
    moss = b & (rough(x * 2, y * 2, z * 2) > 0.58) & (y < 2.2)
    base = np.where(moss[:, None], rgb("#6A9A4A") * (0.7 + 0.5 * rough(x * 9, y * 9, z * 9))[:, None], base)
    l = m == LEAF
    k = np.clip(0.5 * rough(x * 5, y * 5, z * 5, 2) + 0.5 * chance(np.floor(x * 11), np.floor(y * 11), np.floor(z * 11)), 0, 1)
    base = np.where(l[:, None], mix(rgb("#2A7A4E"), rgb("#9AD85E"), k), base)
    w = m == WOOD
    base = np.where(w[:, None], base * grain(p, 0.7)[:, None], base)
    for i, (a0, b0, c0, s, h, col) in enumerate(ROOMS):
        r = m == 20 + i
        g_ = np.arctan2(z - c0, x - a0)
        j = np.floor((y - b0) * 9)
        base = np.where(r[:, None], rgb(col) * (0.65 + 0.55 * chance(np.floor(g_ * 5 + 0.5 * (j % 2)), j))[:, None], base)
        v = (m == WALL) & (np.hypot(x - a0, z - c0) < s * 1.1) & (np.abs(y - b0 - h / 2) < h / 2 + 0.05)
        t = np.modf(np.abs(g_ / 6.28319 * 5 + 20.75))[0] - 0.5         # round windows all around
        u = t * 6.28319 * s / 5
        q = np.hypot(u, y - b0 - h * 0.52)
        fr, gl = v & (q < 0.235), v & (q < 0.18)
        bar = (np.abs(u) < 0.018) | (np.abs(y - b0 - h * 0.52) < 0.018)
        beam = v & ((np.abs(np.abs(t) - 0.47) < 0.035) | (np.abs(y - b0 - 0.06) < 0.05))
        base = np.where((v & ~fr)[:, None], base * (0.85 + 0.2 * rough(x * 6, y * 6, z * 6))[:, None], base)
        base = np.where((beam | fr)[:, None], rgb("#7A5236"), base)
        base = np.where(gl[:, None], rgb("#7A5236") if on_ else np.where(bar[:, None], rgb("#7A5236"), rgb("#7AB4D8")), base)
        emit = np.where((gl & ~bar)[:, None], rgb("#FFC868") * 1.15 * on_, emit)
    d = m == 9
    base = np.where(d[:, None], rgb("#3A7A6A") * (0.8 + 0.3 * (np.modf(np.abs(x * 7 + 20))[0] < 0.85))[:, None], base)
    pane = d & (np.hypot(x + 0.05, y - 1.08) < 0.17)
    emit = np.where(pane[:, None], rgb("#FFC868") * (0.2 + on_), emit)
    knob = d & (np.hypot(x - 0.17, y - 0.68) < 0.045)
    base = np.where(knob[:, None], rgb("#FFD75A"), base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFD080") * (0.35 + 0.9 * on_), emit)
    return dict(base=base, emit=emit, thin=l * 0.4)


lamps = [((a0, b0 + 0.5, c0 + s + 0.55), "#FFB45A", 1.0) for a0, b0, c0, s, _, _ in ROOMS] + [((-0.9, 1.35, 3.5), "#FFB45A", 1.0), ((1.4, 1.35, 3.5), "#FFB45A", 1.0), ((0, 1.2, 1.6), "#FFB45A", 0.8)]
scene = Scene(parts, surface, [((-8.6, -0.2, -4.2), (8.6, 6.9, 4.0)), ((-8.6, -0.2, 3.9), (8.6, 0.35, 8.5))], fade([(0, "#3E5AA0"), (0.4, "#1E2E72"), (1, "#0A1238")]), sun=(0.55, 0.62, 0.56), warm="#C0CCFF", bright=0.80, cool="#4460B0", dim=0.52, lamps=lamps, airy=(LAMP,))


far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away


def back(o, d):                                                  # the wood around it, row behind row
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((13, "#3A5494" if NIGHT else "#B8DCD8"), (9.0, "#2A4480" if NIGHT else "#8CC4B0"), (5.0, "#1C3468" if NIGHT else "#62A882"))):
        w = 6.0 - k
        i = np.floor(x / w + k * 0.4)
        f = np.abs(x / w + k * 0.4 - i - 0.5) * 2
        on = ok & (y < t * (0.7 + 0.3 * chance(i, k)) * np.sqrt(np.clip(1 - f * f * 0.8, 0, 1)) + 1.2 * rough(x * 0.9, y * 0.9 + k, 0.0, 2))
        out.append((far(c) * (0.86 + 0.28 * rough(x * 0.8, y * 0.8 + k))[:, None], on))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = [*stars(100, 12, 0.5), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
spots = [(*shot.spot(a0, b0 + 0.5, c0 + s), 58) for a0, b0, c0, s, _, _ in ROOMS[:3]] + [(*shot.spot(q, 1.22, 3.2), 50) for q in (-1.16, 1.14)]
layers += halo(shot.at, [(round(a, 1), round(b, 1), c) for a, b, c in spots], "#FFB45A", 0.30, every=6, levels=4)
lantern = ["..k..", ".kkk.", ".www.", "wwwww", "wywyw", "wwwww", ".www.", "..k.."]
for i, (a, b, long) in enumerate(((-2.95, 3.55, 26), (-0.95, 3.75, 20), (1.05, 4.35, 22), (3.05, 3.85, 28))):
    x, y = shot.spot(a, b, 0.9)
    swing = [move("turn", 6, -4, 4, -4, phase=i * 0.23)]
    layers += art(shot.at, (round(x, 1), round(y, 1)), 0.5, [(rect(-0.5, 0, 1, long), "#2A2030")], swing)
    layers.append(pixels(lantern, {"k": "#3A2A30", "w": ("#FF9A5A", "#FFD86A", "#8AE0C8", "#FF9AC0")[i], "y": "#FFF6D8"}, shot.cell, 0.5, shot.at, (round(x, 1), round(y, 1)), (0.5, -long / (8 * shot.cell)), moves=swing, _glow="fire"))
for i in range(12):
    x, y = -160 + 320 * float(chance(i, 1.0)), -10 - 150 * float(chance(i, 2.0))
    layers.append(pixels([".x.", "xox", ".x."] if i % 2 else ["o"], {"x": "#B8D850", "o": "#F6FFB0"}, shot.cell, 0.6, shot.at, (round(x, 1), round(y, 1)), moves=[move("x", 12, -14, 12, -14, phase=i * 0.31 % 1), move("y", 8, 8, -10, 8, phase=i * 0.53 % 1), move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.25, 1), (0.5, 0.2), (0.7, 0), (1, 0), phase=i * 0.41 % 1)], _glow="star"))
write(__file__, layers + [shot.under("#16263E" if NIGHT else "#5A9A54")], ["#070D2C", "#14225E", "#2E4690", "#4A62A8"], [0, 0.35, 0.65, 1], L, still=1)
