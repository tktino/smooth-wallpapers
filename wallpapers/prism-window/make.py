"""Writes live.json: a round window of leaded glass that shows the stone; its colors fall on the floor, where a cat sleeps. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.80), (0, 3.3, 15), 0, 38, 232, 118)
FLOOR, LEDGE, CAT, POT, LEAF, CUSHION = range(6)
WALLZ, MID, R = -3.0, 3.72, 2.02
SUN = (0.05, 0.60, -0.70)
SIZE = 2.95


def lead(x, y):
    """The window: color, and how much of a spot is lead."""
    u, v = x * 1.2 / SIZE, (y - MID + 0.10) * 1.2 / SIZE
    d, r = tri(u, v), np.hypot(x, y - MID)
    ang = np.degrees(np.arctan2(v - APEX[1], u - APEX[0]))
    k = share(u, v)
    seg = np.floor(np.clip(k, 0, 0.999) * 9)
    ray = np.where((k > 0.03) & (k < 0.97), np.abs(np.modf(np.clip(k, 0.0, 0.999) * 9)[0] - 0.5), 0)
    far = np.hypot(u - APEX[0], v - APEX[1])
    inside = rainbow((seg + 0.5) / 9 + 0.03 * (np.floor(far / 0.42) % 2) - SWING[0] * 0.0)
    a = np.arctan2(y - MID, x)
    seg2 = np.floor(a / (np.pi / 9) + 0.5)
    outside = mix(rgb("#F4E2B0"), rgb("#BFE0EE"), 0.5 + 0.5 * np.sin(seg2 * 2.4 + np.floor(r / 0.62) * 1.7))
    col = np.where((d < 0)[:, None], inside, outside)
    col = col * (0.72 + 0.5 * rough(x * 2.2 + seg * 3, y * 2.2, 3.0))[:, None]
    line = np.minimum(np.abs(d) * SIZE / 1.2 - 0.045, np.abs(r - R) - 0.05)
    line = np.where(d < 0, np.minimum(line, np.minimum((0.5 - ray) / 9 * np.radians(132) * far * SIZE / 1.2 - 0.022, np.abs(far - 0.42) * SIZE / 1.2 - 0.022)), line)
    spoke = np.abs(a / (np.pi / 9) + 0.5 - np.round(a / (np.pi / 9) + 0.5)) * np.pi / 9 * r - 0.022
    line = np.where(d >= 0, np.minimum(line, spoke), line)
    return col, line, r


def cast(p):
    s = np.array(SUN) / np.linalg.norm(SUN)
    t = (WALLZ - p[:, 2]) / s[2]
    col, line, r = lead(p[:, 0] + s[0] * t, p[:, 1] + s[1] * t)
    return col, step(-0.02, 0.05, line) * step(R, R - 0.08, r) * (t > 0)


def parts(x, y, z):
    yield y, FLOOR
    yield box(x, y - 0.55, z + 2.55, 14, 0.10, 0.55, 0.03), LEDGE
    # the cat, curled up in the warm spot
    X, Z = (x - 1.0) / 1.25, (z - 0.9) / 1.25
    Y = y / 1.25
    t = np.arctan2(Z, X)
    body = melt(ball(X - 0.10, Y - 0.27, Z, 0.62, 0.34, 0.46), ball(X - 0.36, Y - 0.30, Z + 0.02, 0.36, 0.33, 0.42), 0.08)
    head = melt(ball(X + 0.42, Y - 0.38, Z - 0.42, 0.27, 0.225, 0.23), ball(X + 0.42, Y - 0.32, Z - 0.60, 0.12, 0.085, 0.08), 0.05)
    ear = np.minimum(stick(X, Y, Z, (-0.57, 0.50, 0.40), (-0.65, 0.78, 0.38), 0.10, 0.012), stick(X, Y, Z, (-0.28, 0.51, 0.42), (-0.20, 0.79, 0.41), 0.10, 0.012))
    tail = np.minimum(stick(X, Y, Z, (0.52, 0.12, 0.42), (0.10, 0.09, 0.74), 0.085, 0.08), stick(X, Y, Z, (0.10, 0.09, 0.74), (-0.38, 0.08, 0.70), 0.08, 0.055))
    yield np.minimum(melt(melt(body, head, 0.10), ear, 0.03), tail) * 1.1, CAT
    yield (np.maximum(np.hypot(x - 1.0, (z - 0.9) * 1.1) - 1.18, np.abs(y - 0.06) - 0.05) - 0.03) * 0.8, CUSHION
    for a, s in ((-2.35, 1.0), (2.45, 0.85)):
        q = np.hypot(x - a, z + 2.45)
        yield turned(q, y - 0.65, [(0, 0.22 * s), (0.36 * s, 0.31 * s), (0.44 * s, 0.34 * s), (0.50 * s, 0.33 * s)]), POT
        d = None
        for i in range(11):
            g = i * 2.4 + a
            out, up = (0.35 + 0.35 * chance(i, a)) * s, (0.55 + 0.75 * chance(i, a, 2.0)) * s
            e = stick(x, y, z, (a, 0.95, -2.45), (a + out * 0.5 * math.cos(g), 1.1 + up * 0.8, -2.45 + out * 0.4 * math.sin(g)), 0.025)
            e = np.minimum(e, ball(x - a - out * math.cos(g), y - 1.1 - up, z + 2.45 - out * 0.7 * math.sin(g), 0.21 * s, 0.10 * s, 0.15 * s))
            d = e if d is None else np.minimum(d, e)
        yield d * 0.8, LEAF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A5A3C", "#C8B49C", "#D8843C", "#B8603C", "#4C8A4A", "#4A5A94")])[m].copy()
    f = m == FLOOR
    i = np.floor(x / 0.62)
    j = np.floor(z / 2.6 + chance(i, 4.0))
    seam = (np.abs(np.modf(np.abs(x + 62) / 0.62)[0] - 0.5) > 0.47) | (np.abs(np.modf(np.abs(z / 2.6 + chance(i, 4.0)) + 9)[0] - 0.5) > 0.492)
    base = np.where(f[:, None], base * (0.72 + 0.5 * chance(i, j) * 0.6 + 0.35 * rough(x * 9, z * 1.4))[:, None] * np.where(seam, 0.5, 1)[:, None], base)
    c = m == CAT
    X, Y, Z = (x - 1.0) / 1.25, y / 1.25, (z - 0.9) / 1.25
    head = np.hypot(X + 0.42, np.hypot(Y - 0.38, Z - 0.42)) < 0.30
    t = np.arctan2(Z, X)
    stripe = np.sin(np.where(head, X * 30, X * 21 + 3 * rough(X * 3, Z * 3))) > 0.45
    base = np.where((c & stripe & (Y > np.where(head, 0.47, 0.16)))[:, None], rgb("#A8501E"), base)
    base = np.where((c & head & (Y < 0.37) & (np.abs(X + 0.42) < 0.13))[:, None], rgb("#F8E8D0"), base)
    ey = (np.abs(Y - 0.395 - 6 * (np.abs(np.abs(X + 0.42) - 0.105)) ** 2) < 0.013) & (np.abs(np.abs(X + 0.42) - 0.105) < 0.055)
    base = np.where((c & head & ey & (Z > 0.45))[:, None], rgb("#3A2018"), base)
    base = np.where((c & head & (np.hypot(X + 0.42, Y - 0.335) < 0.026) & (Z > 0.5))[:, None], rgb("#E07880"), base)
    base = base * (0.88 + 0.24 * chance(np.floor(x * 30), np.floor(y * 30), np.floor(z * 30)) * c)[:, None]
    col, k = cast(p)
    k = k * np.clip(n @ (np.array(SUN) / np.linalg.norm(SUN)) * 1.4, 0, 1) * (z > -1.9)
    lit = base * (np.array([0.40, 0.36, 0.52]) * (0.5 + 0.5 * np.clip(n[:, 1], 0, 1))[:, None]) + (base * 1.5 + 0.10) * col * (k * 1.15)[:, None]
    return dict(base=base, gloss=f * 0.4, thin=(m == LEAF) * 0.4, emit=np.where((k > 0.04)[:, None], lit, 0))


sky = fade([(0, "#6A5478"), (1, "#3A3054")])
scene = Scene(parts, surface, [((-14, -0.08, -3), (14, 1.2, 9)), ((-3.4, 0.6, -3), (-1.3, 3.1, -1.6)), ((1.4, 0.6, -3), (3.4, 3.0, -1.6))], sky, sun=SUN, warm="#FFE0B0", bright=0.42, cool="#8878B8", dim=0.72, lamps=[((0, 2.6, -1.4), "#FFD8A0", 1.5), ((-0.6, 2.4, 3.6), "#FFD0A0", 1.9)])
WALL = "#33264A"


def back(o, d):
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (WALLZ - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * t, o[:, 1] + d[:, 1] * t
    col, line, r = lead(x, y)
    glow = np.exp(-np.clip(r - R, 0, 9) / 1.1)
    # a wall of old bricks under thin plaster
    i = np.floor(y / 0.34)
    a = x / 0.80 + 0.5 * (i % 2)
    joint = (np.abs(np.modf(np.abs(a + 40))[0] - 0.5) > 0.46) | (np.abs(np.modf(np.abs(y + 34) / 0.34)[0] - 0.5) > 0.42)
    b = rgb("#6A4A66") * (0.7 + 0.5 * chance(np.floor(a), i) + 0.3 * rough(x * 5, y * 5))[:, None] * np.where(joint, 0.62, 1)[:, None]
    b = b * (0.55 + 1.0 * glow)[:, None]
    b = mix(b, np.broadcast_to(rgb(WALL), b.shape), step(5.0, 7.0, y) * 1.0)
    ring = (r > R) & (r < R + 0.36)
    v = np.modf(np.abs(np.arctan2(y - MID, x) + 9) / (np.pi / 12))[0]
    stone_ = rgb("#C8B4B0") * (0.60 + 0.35 * rough(x * 4, y * 4) + 0.25 * step(R + 0.36, R, r))[:, None] * np.where((v < 0.05) | (v > 0.95), 0.6, 1)[:, None]
    pane = mix(col * 1.15 + 0.03, np.broadcast_to(rgb("#241C2C"), col.shape), step(0.02, -0.02, line))
    c = np.where(ring[:, None], stone_, np.where((r <= R)[:, None], pane, b))
    return c, np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 26, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = palette(pic, mask, (175, 20, 140, 150), 90, ("#FFFFFF", WALL))
rows = sheet.rows(pic, mask, 0.03)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)
# a cloud goes by: the light dims and comes back; sunbeams with dust stand in the room
s = np.array(SUN) / np.linalg.norm(SUN)
beams = []
for i, (a, c) in enumerate(((-1.35, "#FF9A60"), (-0.45, "#FFE070"), (0.45, "#70E8A0"), (1.35, "#60B0FF"))):
    p = [shot.spot(a + w, MID, WALLZ) for w in (-0.42, 0.42)]
    g = [(q[0], 0.35, q[1]) for q in ((a + w - s[0] * (MID / s[1]), WALLZ - s[2] * MID / s[1]) for w in (0.42, -0.42))]
    q = [shot.spot(*v) for v in g]
    beams.append(path(poly([p[0], p[1], q[0], q[1]]), c, 0.5, shot.at, alpha=0.10, moves=[move("alpha", 12, 1, 0.35, 1, phase=i * 0.12)]))
breath = [path(oval(0, 0, 4 + 2 * i, 3 + i), "#FFFFFF", 0.6, shot.at, (shot.spot(0.9, 1.0, 0.9)[0] - 0, -60), alpha=0.0) for i in range(0)]
c = shot.spot(0, MID, WALLZ)
air = motes(shot.at, shot.cell, 18, 220, c[1], 40, ("#FFF0C0", "#FFFFFF"), 0.7, 24, 9, 0.9)
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *beams, *halo(shot.at, [(c[0], c[1], 165)], "#FFE0B0", 0.16, every=12, depth=0.45), *air, shot.under("#4A3038")], [WALL, WALL], [0, 1], L, still=1)
