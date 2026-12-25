"""Writes live.json: bottles of glowing potions that bubble on a bench of old wood. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 40, 205, 95)
TABLE, WALL, SHELF, BRASS, HERB, JAR, CORK, STONE_, IRON, BOOK = range(10)
WALL_C = ("#3E5A5E")
# x, z, kind, size, color, how full
FLASKS = [(-1.95, 0.55, "ball", 0.62, "#FF4F9A", 0.62), (0.05, 0.10, "cone", 0.86, "#38E0C8", 0.58), (1.72, 0.65, "ball", 0.52, "#FFB52E", 0.66), (-0.78, 1.05, "tall", 0.40, "#8E6CFF", 0.70), (0.92, 1.20, "tall", 0.34, "#6BEA5A", 0.62), (-3.7, 0.3, "cone", 0.8, "#4AA8FF", 0.55), (3.5, 0.2, "ball", 0.62, "#C860FF", 0.6)]
SHAPE = {"ball": [(0, 0.45), (0.10, 0.72), (0.50, 0.98), (0.95, 0.86), (1.30, 0.44), (1.48, 0.27), (2.02, 0.25), (2.06, 0.34), (2.12, 0.34)],
         "cone": [(0, 0.80), (0.08, 0.86), (0.9, 0.46), (1.35, 0.24), (1.75, 0.22), (1.79, 0.31), (1.85, 0.31)],
         "tall": [(0, 0.60), (0.08, 0.66), (1.5, 0.66), (1.85, 0.36), (2.25, 0.32), (2.30, 0.46), (2.40, 0.46)]}
JARS = [(-2.9, 0), (-2.15, 1), (-1.4, 2), (-0.62, 3), (0.2, 4), (0.95, 5), (1.7, 6), (2.45, 7), (-3.7, 5), (3.3, 2), (4.1, 4), (-4.5, 1), (4.9, 6), (-5.3, 3)]
TINT = ("#C8563A", "#5E9E4A", "#D8B04A", "#5A6AB8", "#B85A98", "#4AA0A0", "#E08A3A", "#8A5ABF")
SH = 2.60                                                        # the shelf above


def parts(x, y, z):
    yield np.maximum(y, z - 6.4), TABLE
    yield z + 1.6, WALL
    yield np.minimum(box(x, y - SH, z + 1.25, 9, 0.06, 0.38), np.maximum(np.maximum(np.abs(np.modf(np.abs(x / 3.4 + 20))[0] - 0.5) * 3.4 - 0.07, np.abs(z + 1.25) - 0.34 + (SH - y) * 0.5), np.maximum(y - SH, SH - 0.62 - y)) * 0.8), SHELF
    for i, (fx, fz, kind, s, _, _) in enumerate(FLASKS):
        r = np.hypot(x - fx, z - fz)
        yield turned(r, y - 0.02, [(a * s, b * s) for a, b in SHAPE[kind]], False), 20 + i
        top = SHAPE[kind][-1]
        if kind != "cone":
            yield turned(r, y - 0.02, [((top[0] - 0.12) * s, top[1] * s * 0.72), ((top[0] + 0.22) * s, top[1] * s * 0.86), ((top[0] + 0.25) * s, top[1] * s * 0.7)], False), CORK
    j, k = None, None
    for jx, c in JARS:                                           # jars on the shelf
        r = np.hypot(x - jx, z + 1.22)
        h = 0.62 + 0.2 * (c % 3)
        e = turned(r, y - SH - 0.06, [(0, 0.22), (0.05, 0.27), (h * 0.8, 0.27), (h * 0.92, 0.18), (h, 0.18)], False)
        j = e if j is None else np.minimum(j, e)
        e = turned(r, y - SH - 0.06, [(h * 0.96, 0.205), (h * 1.12, 0.215), (h * 1.14, 0.17)], False)
        k = e if k is None else np.minimum(k, e)
    yield j, JAR
    yield k, CORK
    # a pestle and mortar, a spirit burner below the middle flask is left out: it stands on an iron ring
    r = np.hypot(x - 2.75, z - 1.25)
    yield np.maximum(turned(r, y, [(0, 0.26), (0.06, 0.28), (0.12, 0.20), (0.24, 0.30), (0.56, 0.42), (0.60, 0.42)], False), -ball(x - 2.75, y - 0.62, z - 1.25, 0.35, 0.36, 0.35)), STONE_
    yield stick(x, y, z, (2.70, 0.35, 1.25), (3.12, 1.02, 1.05), 0.075, 0.05), STONE_
    yield np.maximum(np.maximum(box(x + 2.85, y - 0.13, z - 1.25, 0.62, 0.13, 0.44, 0.02), -9), -box(x + 2.79, y - 0.13, z - 1.35, 0.62, 0.10, 0.44)), BOOK
    yield box(x + 2.87, y - 0.13, z - 1.22, 0.57, 0.105, 0.40), BOOK + 1
    d = None
    for i in range(4):                                           # bunches of herbs that hang from the shelf
        hx = (-3.25, -0.9, 1.45, 3.9)[i]
        q = np.hypot(x - hx, z + 0.80)
        a = np.arctan2(z + 0.80, x - hx)
        e = np.maximum(q - np.interp(y, [SH - 0.95, SH - 0.62, SH - 0.28, SH - 0.14, SH], [0.10, 0.25, 0.14, 0.03, 0.02]) * (0.82 + 0.25 * np.sin(a * 7 + y * 20)), np.maximum(SH - 0.95 - y, y - SH)) * 0.45
        d = e if d is None else np.minimum(d, e)
    yield d, HERB


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A5A3A", WALL_C, "#6E4630", "#D8A040", "#5E8A4A", "#C8D8D0", "#B8864E", "#A8A4AC", "#3A3640", "#6A3E7C", "#F0DFB8"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 20])[np.minimum(m, 30)].copy()
    emit = np.zeros_like(base)
    t = m == TABLE
    base = np.where(t[:, None], base * (planks(z, x, 0.62, 3.2) * (0.8 + 0.3 * rough(x * 2, z * 8)))[:, None], base)
    spill_ = t & (np.hypot((x + 1.05) / 1.4, z - 2.0) < 0.20 + 0.05 * np.sin(x * 9))
    emit = np.where(spill_[:, None], rgb("#FF4F9A") * 0.5, emit)
    w = m == WALL
    b2 = base * (2.2 if NIGHT else 3.4) * blocks(p, n, 0.9, 0.45)[:, None]
    base = np.where(w[:, None], b2, base)
    for i, (fx, fz, kind, s, c, full) in enumerate(FLASKS):      # glass, with light in the drink
        f = m == 20 + i
        if not f.any():
            continue
        high = SHAPE[kind][-1][0] * s
        q = (y - 0.02) / (high * full)
        face = np.clip(n[:, 2], 0, 1)
        drink = f & (q < 1)
        swirl = 0.72 + 0.6 * rough(x * 5 + np.sin(y * 6), y * 4, z * 5)
        col = mix(rgb(c) * 0.55, rgb(c) * 1.25 + 0.10, (0.35 + 0.65 * q)) * (swirl * (0.45 + 0.65 * face))[:, None]
        foam = f & (q > 0.93) & (q < 1)
        clear = mix(rgb("#B8D8E0"), rgb("#3A5A6A") if NIGHT else rgb("#8AB0B8"), face) * 0.55
        shine = f & (np.abs(n[:, 0] + 0.50) < 0.10) & (np.abs(n[:, 1]) < 0.75) | f & (np.hypot(n[:, 0] - 0.55, n[:, 1] - 0.35) < 0.12)
        e = np.where(drink[:, None], col, clear)
        e = np.where(foam[:, None], rgb(c) * 0.6 + 0.45, e)
        e = np.where(shine[:, None], e + 0.45, e)
        emit = np.where(f[:, None], e, emit)
        base = np.where(f[:, None], 0.02, base)
    j = m == JAR
    k = np.argmin(np.stack([np.abs(x - a) for a, _ in JARS]), 0)
    fill = np.stack([rgb(TINT[c]) for _, c in JARS])[k] * (0.6 + 0.7 * chance(np.floor(x * 16), np.floor(y * 16), k))[:, None]
    hj = np.array([0.62 + 0.2 * (c % 3) for _, c in JARS])[k]
    base = np.where(j[:, None], np.where((y - SH - 0.06 < hj * 0.62)[:, None], fill, base * 0.55), base)
    lab = j & (np.abs(x - np.array([a for a, _ in JARS])[k]) < 0.15) & (np.abs(y - SH - 0.06 - hj * 0.36) < 0.10) & (z > -1.2)
    base = np.where(lab[:, None], rgb("#F4E6C4") * np.where(np.abs(np.modf(np.abs(y * 13))[0] - 0.5) < 0.16, 0.55, 1)[:, None], base)
    glint_ = j & (np.abs(n[:, 0] + 0.5) < 0.10)
    base = np.where(glint_[:, None], base + 0.4, base)
    base = np.where((m == SHELF)[:, None], base * grain(p, 0.6)[:, None], base)
    base = np.where((m == CORK)[:, None], base * (0.7 + 0.5 * chance(np.floor(x * 24), np.floor(y * 24)))[:, None], base)
    h = m == HERB
    base = np.where(h[:, None], np.where((y > SH - 0.26)[:, None], rgb("#D8B070"), np.where((x > 0)[:, None], rgb("#8E6ABF"), rgb("#6E9E54"))) * (0.6 + 0.7 * chance(np.floor(x * 20), np.floor(y * 16)))[:, None], base)
    base = np.where((m == BOOK + 1)[:, None], base * (0.78 + 0.3 * (np.modf(np.abs(y * 34))[0] < 0.6))[:, None], base)
    return dict(base=base, emit=emit, gloss=t * 0.4 + (m == STONE_) * 0.2, thin=h * 0.3)


lamps = [((fx, 0.9 * s + 0.1, fz + s + 0.35), c, 1.15 * s) for fx, fz, _, s, c, _ in FLASKS] + [((0, 3.6, 1.6), "#FFC078", 1.6)]
scene = Scene(parts, surface, [((-8.2, -0.02, -1.62), (8.2, 6.6, 6.5))], fade([(0, "#1E2E3A"), (1, "#142028")]), sun=(-0.35, 0.55, 0.76), warm="#9ACCC8", bright=0.45, cool="#4A8088", dim=0.5, lamps=lamps, airy=tuple(range(20, 20 + len(FLASKS))))
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 60)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
for i, (fx, fz, kind, s, c, full) in enumerate(FLASKS):
    high = SHAPE[kind][-1][0] * s
    x, y = shot.spot(fx, 0.1, fz + 0.3)
    x1, y1 = shot.spot(fx, 0.02 + high * full, fz + 0.3)
    pale = "#%02X%02X%02X" % tuple(round(255 * (0.45 + 0.55 * int(c[j:j + 2], 16) / 255)) for j in (1, 3, 5))
    if i < 5:
        layers += rise(shot.at, (round(x, 1), round(y, 1)), shot.cell, 4, 42 * s, (y - y1) * 1.0, [pale], 4 if i % 2 else 3, 0.45, i + 2, (".x.", "x.x", ".x.") if i % 2 else ("xx", "xx"), (0.8, 1.2))
        tx, ty = shot.spot(fx, high + 0.1, fz)
        if kind == "cone":                                       # the open one steams
            puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
            layers += [pixels(puff, {"x": pale}, shot.cell, 0.5, shot.at, (round(tx, 1), round(ty, 1)), moves=[move("y", 8, 0, -92, phase=q / 5, ease="line"), move("x", 8, 0, 9, -7, 5, phase=q / 5), move("scale", 8, 0.6, 2.5, phase=q / 5, ease="line"), move("alpha", 8, (0, 0), (0.12, 0.42), (0.6, 0.2), (1, 0), phase=q / 5)], _glow="fire") for q in range(5)]
    if i < 5:
        hx, hy = shot.spot(fx, high * 0.35, fz)
        layers += halo(shot.at, [(round(hx, 1), round(hy, 1), 96 * s + 14)], c, 0.30, (0.6, 1, 0.6), 6 if i % 2 else 4, levels=3)
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
