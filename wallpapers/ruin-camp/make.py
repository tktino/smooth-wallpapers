"""Writes live.json: a camp fire under broken arches: kettle, packs, a lute, a tent; stars above. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 36, 215, 95)
GROUND, STONE_, LOG, IRON, CLOTH, PACK, WOODY, STRAP, EMBER, LUTE, IVY, ROLL = range(12)
FX, FZ = 0.0, 1.2


def parts(x, y, z):
    lift = 0.14 * (rough(x * 0.6, z * 0.6) - 0.5) + 0.04 * (rough(x * 5, z * 5) - 0.5)
    yield (y - lift) * 0.8, GROUND
    # a broken arcade: two arches stand, the third one fell
    u = np.abs(x + 0.35)
    wall_ = np.maximum(np.abs(z + 1.9) - 0.42, np.maximum(np.abs(x + 0.35) - 3.75, y - (4.55 + 0.35 * np.sin(x * 1.7) + 0.5 * (rough(np.floor(x / 0.45), 2.0) - 0.5) - 2.3 * step(1.9, 3.0, x))))
    hole = np.maximum(arched(u - 1.72, y, 1.12, -0.2, 2.15), np.abs(z + 1.9) - 0.8)
    rim = np.maximum(np.abs(arched(u - 1.72, y, 1.12, -0.2, 2.15) - 0.13) - 0.13, np.maximum(np.abs(z + 1.9) - 0.50, y - 4.0 + 1.6 * step(2.1, 2.7, x)))
    s = np.minimum(np.maximum(wall_, -hole), np.maximum(rim, -hole))
    q = u - 0.0
    base_ = box(np.abs(np.abs(x + 0.35) - 1.72) - 1.72, y - 0.18, z + 1.9, 0.62, 0.18, 0.60, 0.03)
    s = np.minimum(s, base_)
    for a, c, h, g in ((-4.5, 0.0, 2.2, 0), (4.35, -0.6, 1.3, 3)):    # columns, broken
        X, Y = spin(x - a, y, g)
        r, an = np.hypot(X, z - c), np.arctan2(z - c, X)
        s = np.minimum(s, np.maximum(r - 0.42 + 0.035 * np.abs(np.sin(an * 7)), Y - h - 0.22 * (rough(x * 4, z * 4) - 0.3)) * 0.8)
        s = np.minimum(s, box(X, Y - 0.12, z - c, 0.60, 0.12, 0.60, 0.02))
    for a, c, w, h, g in ((2.95, -0.4, 0.45, 0.26, 24), (3.45, 0.5, 0.32, 0.22, -30), (-3.4, 1.0, 0.36, 0.20, 40), (2.55, 0.35, 0.22, 0.15, 12)):
        X, Z = spin(x - a, z - c, g)
        X, Y = spin(X, y - h * 0.8, 9)
        s = np.minimum(s, box(X, Y, Z, w, h, w * 0.8, 0.04))
    yield s * 0.8, STONE_
    # the fire, with a ring of stones and a kettle on a tripod
    d = None
    for i in range(9):
        a = i * 0.698
        e = ball(x - FX - 0.66 * math.cos(a), y - 0.10, z - FZ - 0.58 * math.sin(a), 0.17, 0.14, 0.15)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.8, STONE_
    d = np.min([stick(x, y, z, (FX + 0.44 * math.cos(a), 0.06, FZ + 0.40 * math.sin(a)), (FX - 0.10 * math.cos(a), 0.42, FZ - 0.08 * math.sin(a)), 0.075, 0.055) for a in (0.3, 1.5, 2.7, 3.9, 5.2)], 0)
    yield d, LOG
    d = np.min([stick(x, y, z, (FX + a, 0.0, FZ + c), (FX, 1.92, FZ), 0.032, 0.028) for a, c in ((-0.92, 0.25), (0.92, 0.25), (0.0, -0.95))], 0)
    yield d, WOODY
    r = np.hypot(x - FX, z - FZ)
    k = np.maximum(turned(r, y - 0.80, [(0, 0.16), (0.08, 0.30), (0.26, 0.34), (0.40, 0.25), (0.43, 0.27)], False), -9)
    k = np.minimum(k, np.minimum(np.maximum(np.hypot(np.hypot(x - FX, y - 1.24) - 0.24, z - FZ) - 0.018, 1.24 - y), np.hypot(x - FX, z - FZ) - 0.012 + 9 * (y < 1.46) + 9 * (y > 1.9)))
    k = np.minimum(k, stick(x, y, z, (FX + 0.28, 1.02, FZ), (FX + 0.50, 1.20, FZ), 0.045, 0.03))
    yield k * 0.8, IRON
    # a tent on the left, a log to sit on, packs, a lute on the right
    X, Z = spin(x + 2.62, z - 0.05, -16)
    t = np.maximum(np.maximum(np.abs(X) * 0.84 + (y - 1.62 + 0.10 * np.cos(Z * 1.6)) * 0.55, np.abs(Z) - 1.15), -y)
    inside = np.maximum(np.abs(X) * 0.84 + (y - 1.50) * 0.55, 0.2 - Z)
    yield np.maximum(t, -np.maximum(inside, np.abs(X) - 0.10 - (1.5 - y) * 0.40)) * 0.8, CLOTH
    yield np.min([stick(X, y, Z, (a, 0, 1.18), (-a * 0.06, 1.78, 1.18), 0.035) for a in (-1.0, 1.0)], 0), WOODY
    X, Z = spin(x - 1.95, z - 1.35, -20)
    yield (np.maximum(np.hypot(y - 0.24, Z) - 0.25 + 0.02 * np.sin(np.arctan2(y - 0.24, Z) * 9), np.abs(X) - 0.72)) * 0.8, LOG
    b = np.minimum(box(x - 2.72, y - 0.44, z - 0.95, 0.27, 0.36, 0.18, 0.09), box(x - 2.72, y - 0.32, z - 1.16, 0.18, 0.17, 0.08, 0.05))
    yield b, PACK
    yield np.minimum(np.maximum(np.hypot(y - 0.92, z - 0.95) - 0.13, np.abs(x - 2.72) - 0.36), 9), ROLL
    X, Y = spin(x - 1.72, y - 0.62, -24)
    lz = z - 1.05 + (y - 0.5) * 0.22
    u_ = np.hypot(X / (0.30 - 0.10 * np.clip(Y + 0.05, 0, 0.5)), Y / 0.38) - 1
    yield np.maximum(u_ * 0.25, np.abs(lz) - 0.09) * 0.9, LUTE
    yield np.minimum(box(X, Y - 0.68, lz - 0.05, 0.045, 0.42, 0.03), box(X, Y - 1.12, lz + 0.02, 0.07, 0.10, 0.03)), WOODY
    v = ball(x + 3.0 + 0.3 * np.sin(y * 2), y - 3.7, z + 1.5, 0.9, 0.9, 0.22)
    v = np.minimum(v, ball(x + 0.35 + 0.2 * np.sin(y * 3), y - 4.1, z + 1.5, 0.75, 0.55, 0.2))
    v = np.minimum(v, ball(x + 3.7 + 0.15 * np.sin(y * 3), y - 2.4, z + 1.45, 0.42, 1.5, 0.18))
    yield (v + 0.38 * (rough(x * 5, y * 5, z * 5, 3) - 0.42)) * 0.6, IVY


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#5A7A46", "#A49C98", "#6E4E38", "#3A3A44", "#C8865A", "#8A4E34", "#7A5638", "#E0B050", "#FF8A30", "#D89A4E", "#4E8A44", "#4A7A9A"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    g = m == GROUND
    c = mix(rgb("#3E6440"), rgb("#8AA85A"), np.clip(rough(x * 2.4, z * 2.4) * 1.4 - 0.2, 0, 1)) * (0.75 + 0.5 * chance(np.floor(x * 16), np.floor(z * 8)))[:, None]
    bare = np.hypot(x - FX, z - FZ) + 0.8 * (rough(x * 2, z * 2, 5.0) - 0.5) < 1.75
    c = np.where(bare[:, None], rgb("#8A7050") * (0.7 + 0.6 * rough(x * 7, z * 7))[:, None], c)
    i, j = np.floor(x / 0.7 + 0.5 * (np.floor(z / 0.6) % 2)), np.floor(z / 0.6)
    flag = (np.maximum(np.abs(x / 0.7 + 0.5 * (j % 2) - i - 0.5), np.abs(z / 0.6 - j - 0.5)) < 0.44) & (chance(i, j, 8.0) < 0.42) & (z < 0.6)
    c = np.where(flag[:, None], rgb("#9A948E") * (0.7 + 0.5 * chance(i, j))[:, None], c)
    base = np.where(g[:, None], c, base)
    s = m == STONE_
    c = base * blocks(p, n, 0.62, 0.36, 0.05)[:, None]
    moss = n[:, 1] * 0.6 + (rough(x * 2.4, y * 2.4, z * 2.4) - 0.5) * 2.0 + 0.3 * np.exp(-np.clip(y, 0, 9) * 1.5) > 0.60
    c = np.where(moss[:, None], mix(rgb("#4A7238"), rgb("#8AAE52"), rough(x * 11, y * 11, z * 11)), c)
    base = np.where(s[:, None], c, base)
    base = np.where(((m == LOG) | (m == WOODY) | (m == LUTE))[:, None], base * grain(p, 0.8)[:, None], base)
    hot = (m == LOG) & (np.hypot(x - FX, z - FZ) < 0.42)
    emit = np.where((hot & (rough(x * 12, y * 12, z * 12, 3) > 0.50))[:, None], rgb("#FF6A20") * 1.2, emit)
    X, Z = spin(x + 2.62, z - 0.05, -16)
    k = m == CLOTH
    base = np.where(k[:, None], np.where((np.modf(np.abs(Z * 1.9 + 20))[0] < 0.5)[:, None], rgb("#C87848"), rgb("#EBD2A0")) * (0.85 + 0.3 * rough(x * 4, y * 4, z * 4))[:, None], base)
    lu = m == LUTE
    X, Y = spin(x - 1.72, y - 0.62, -24)
    base = np.where((lu & (np.hypot(X, Y - 0.06) < 0.085))[:, None], rgb("#3A2420"), base)
    base = np.where(((lu | (m == WOODY)) & (np.abs(X) < 0.05) & (np.modf(np.abs(X * 44 + 20.5))[0] < 0.3) & (np.abs(Y - 0.3) < 0.7) & (x > 1.2) & (x < 2.5) & (z > 0.6))[:, None], rgb("#FFF0D0"), base)
    pk = m == PACK
    base = np.where((pk & (np.abs(np.abs(x - 2.72) - 0.14) < 0.028))[:, None], rgb("#E0B868"), base)
    base = np.where((pk & (y > 0.62))[:, None], base * 0.78, base)
    ro = m == ROLL
    base = np.where((ro & (np.abs(np.abs(x - 2.72) - 0.2) < 0.03))[:, None], rgb("#5A3426"), base)
    v = m == IVY
    base = np.where(v[:, None], mix(rgb("#2E6A3A"), rgb("#8AC455"), rough(x * 9, y * 9, z * 9, 2)), base)
    return dict(base=base, emit=emit, gloss=(m == IRON) * 0.5 + lu * 0.4, thin=k * 0.25 + v * 0.3)


scene = Scene(parts, surface, [((-8.6, -0.25, -2.6), (8.6, 5.4, 2.6)), ((-8.6, -0.25, 2.5), (8.6, 0.35, 8.0))], fade([(0, "#5A5AA0"), (0.35, "#2A2E72"), (1, "#0A1238")]), sun=(0.55, 0.66, 0.52), warm="#B8C8FF", bright=0.66, cool="#4460B0", dim=0.52, lamps=[((FX, 0.75, FZ + 0.1), "#FF9038", 3.6), ((FX, 1.9, FZ + 1.4), "#FFA850", 2.4)] if NIGHT else [((FX, 0.75, FZ + 0.1), "#FF9038", 1.6)], airy=(LOG,))
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away


def back(o, d):                                                  # hills, one behind the other
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((9.5, "#4A4E94" if NIGHT else "#A8C4DC"), (4.5, "#343C7E" if NIGHT else "#84AEB4"), (-1.0, "#242E62" if NIGHT else "#6A9E80"))):
        w = (26, 18, 11)[k]
        line = t + (7, 5, 4)[k] * (rough(x / w + k * 7, k * 3.0, 0.0, 4) - 0.5) * 2
        out.append((far(c) * (0.88 + 0.24 * rough(x * 0.35, y * 0.7 + k))[:, None], ok & (y < line)))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = [*stars(110, 12, 0.5), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
C = shot.cell
fx, fy = shot.spot(FX, 0.34, FZ + 0.1)
layers += halo(shot.at, [(round(fx, 1), round(fy - 14, 1), 150)], "#FF9A40", 0.36 if NIGHT else 0.2)
for i, (a, s) in enumerate(((-13, 0.85), (0, 1.12), (12, 0.90))):
    layers += burning(shot.at, (round(fx + a, 1), round(fy + 6, 1)), C, s, i * 0.31, 0.44, (0.75, 1.0, 0.8)[i])
kx, ky = shot.spot(FX + 0.52, 1.24, FZ)
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
layers += [pixels(puff, {"x": "#E8E4F0"}, C, 0.46, shot.at, (round(kx, 1), round(ky, 1)), moves=[move("y", 8, 0, -78, phase=q / 4, ease="line"), move("x", 8, 0, 12, 4, 18, phase=q / 4), move("scale", 8, 0.35, 1.8, phase=q / 4, ease="line"), move("alpha", 8, (0, 0), (0.12, 0.40), (0.6, 0.16), (1, 0), phase=q / 4)]) for q in range(4)]
for i in range(9):                                               # sparks
    x0 = -16 + 32 * float(chance(i, 1.0))
    t = (3, 4, 6)[i % 3]
    layers.append(pixels(["x"], {"x": ("#FFD070", "#FF9A40", "#FFE8A0")[i % 3]}, C, 0.6, shot.at, (round(fx + x0, 1), round(fy - 18, 1)), moves=[move("y", t, 0, -70 - 60 * float(chance(i, 2.0)), phase=i * 0.618 % 1, ease="line"), move("x", t, 0, 9, -7, 12 * (i % 3 - 1), phase=i * 0.618 % 1), move("alpha", t, (0, 0), (0.06, 1), (0.5, 0.8), (1, 0), phase=i * 0.618 % 1)], _glow="fire"))
if NIGHT:
    layers += twinkles(shot.at, C, [(-120, -330, 3), (96, -352, 4), (30, -318, 3), (150, -300, 3)], "#E8F0FF", 6, 0.12)
write(__file__, layers + [shot.under("#1E2E2E" if NIGHT else "#5E7E4A")], ["#070D2C", "#141E58", "#30387E", "#5A5AA0"], [0, 0.35, 0.62, 1], L, still=1)
