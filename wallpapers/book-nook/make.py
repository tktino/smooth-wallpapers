"""Writes live.json: A corner for reading: a fire, a deep chair, a lamp, books up to the ceiling, and snow outside the window. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from cats import *
from cats import dress
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.55, 0.60, 0.58), warm="#FFE6BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.40, cool="#A8A8D8" if DAY else "#5A58A8", dim=0.66)
def planks(x, z, a="#B87848", b="#8A5432", wide=0.42):
    """Floor boards that run towards us."""
    i = np.floor(x / wide)
    j = np.floor(z / 2.6 + chance(i))
    c = mix(rgb(a), rgb(b), chance(i, j)) * (0.82 + 0.30 * rough(x * 9, z * 1.1, i * 0.37, 3))[:, None]
    e = (np.abs(np.modf(np.abs(x / wide) + 50)[0] - 0.0) < 0.05) | (np.modf(np.abs(z / 2.6 + chance(i)) + 50)[0] < 0.010)
    return np.where(e[:, None], c * 0.55, c)



shot = Shot((0.5, 0.80), (0, 3.0, 13), 0, 42, 196, 92, wide=400)
WALL, FLOOR, SHELF, BOOKS, CHAIR, STONE, HEARTH, FRAME, LAMPM, SHADE, TABLE, RUG, MUG, LOG, PLAID = range(15)
WIN = (0.62, 3.05, 0.78, 0.95)                                   # middle and half size of the window


def parts(x, y, z):
    wx, wy, ww, wh = WIN
    hole = np.maximum(np.abs(x - wx) - ww, np.abs(y - wy) - wh)
    yield np.maximum(z + 2.2, -hole), WALL
    fr = np.maximum(np.abs(hole - 0.05) - 0.06, np.abs(z + 2.18) - 0.09)
    fr = np.min([fr, np.maximum(np.minimum(np.abs(x - wx) - 0.030, np.abs(y - wy - 0.15) - 0.030), np.maximum(hole, np.abs(z + 2.25) - 0.04)), box(x - wx, y - wy + wh + 0.09, z + 2.05, ww + 0.16, 0.05, 0.18, 0.02)], 0)
    yield fr, FRAME
    yield y, FLOOR
    # shelves on the right
    X = x - 2.65
    b = box(X, y - 2.6, z + 1.85, 0.95, 2.62, 0.36)
    ins = np.maximum(np.abs(X) - 0.87, -(z + 2.12))
    k = np.abs(np.modf(np.abs(y / 0.86 + 20))[0] - 0.5) * 0.86
    yield np.maximum(b, -np.maximum(np.maximum(ins, k - 0.385), -9)), SHELF
    i = np.floor((X + 0.87) / 0.105)
    row = np.floor(y / 0.86 + 20.0 - 0.5 + 0.5)
    h = 0.44 + 0.24 * chance(i, row)
    f = np.abs((X + 0.87) / 0.105 - i - 0.5) * 0.105
    yy = np.modf(np.abs(y / 0.86 + 20))[0] * 0.86 - 0.115
    bk = np.maximum(np.maximum(f - 0.045, np.maximum(yy - h, -yy)), np.maximum(z + 1.62 + 0.10 * chance(i, row, 3.0), -(z + 2.12)))
    bk = np.maximum(bk, np.abs(X) - 0.86) + 9 * (chance(i, row, 7.0) < 0.07)
    yield np.maximum(bk, y - 5.0) * 0.8, BOOKS
    # the fireplace on the left
    A = x + 2.35
    fp = box(A, y - 1.55, z + 1.75, 1.05, 1.56, 0.42, 0.03)
    arch = np.maximum(np.where(y > 0.95, np.hypot(A, y - 0.95) - 0.62, np.abs(A) - 0.62), -(z + 1.95))
    yield np.maximum(fp, -np.maximum(arch, 0.12 - y)) + 0.03 * (rough(x * 5, y * 5, z * 5, 2) - 0.5), STONE
    yield box(A, y - 3.18, z + 1.62, 1.25, 0.07, 0.62, 0.02), TABLE
    yield np.maximum(box(A, y - 0.06, z + 1.1, 1.25, 0.07, 0.55, 0.02), -9), HEARTH
    yield np.min([stick(x, y, z, (-2.75, 0.24, -1.55), (-1.95, 0.27, -1.50), 0.095), stick(x, y, z, (-2.70, 0.26, -1.35), (-2.0, 0.22, -1.70), 0.085), stick(x, y, z, (-2.6, 0.42, -1.55), (-2.1, 0.40, -1.45), 0.085)], 0), LOG
    # the chair
    cx, cz = 0.62, 0.35
    P, R = spin(x - cx, z - cz, 24)
    c = np.min([box(P, y - 0.52, R - 0.05, 0.62, 0.24, 0.60, 0.13), box(P, y - 0.86, R - 0.10, 0.50, 0.13, 0.54, 0.11), box(P, y - 1.35, R + 0.52 + 0.12 * (y - 1.35), 0.66, 0.92, 0.17, 0.15)], 0)
    c = np.min([c, box(np.abs(P) - 0.72, y - 0.75, R + 0.0, 0.14, 0.46, 0.62, 0.13), np.hypot(np.abs(P) - 0.72, y - 1.20) - 0.17 + 99 * (np.abs(R) > 0.60), box(np.abs(P) - 0.60, y - 1.75, R + 0.40, 0.13, 0.42, 0.22, 0.12)], 0)
    yield c, CHAIR
    yield np.maximum(np.abs(box(P - 0.42, y - 1.30, R + 0.30, 0.30, 0.55, 0.52, 0.14)) - 0.02, np.maximum(y - 1.80 + 0.03 * np.sin(P * 40), -9)) + 0.0 * x + np.where(y < 0.75, 9, 0), PLAID
    yield np.min([box(np.abs(P) - 0.55, y - 0.14, np.abs(R) - 0.45, 0.05, 0.14, 0.05), 9 + 0 * x], 0), TABLE
    # a small table with a book and a mug, and the lamp
    q = np.hypot(x + 0.72, z - 0.75)
    yield np.min([np.maximum(q - 0.40, np.abs(y - 0.86) - 0.035), np.maximum(q - 0.045, np.abs(y - 0.45) - 0.42), np.maximum(q - 0.24 + 0.5 * y, np.abs(y - 0.05) - 0.05)], 0), TABLE
    M = np.hypot(x + 0.90, z - 0.90)
    yield np.minimum(np.maximum(np.abs(M - 0.095) - 0.016, np.abs(y - 1.00) - 0.11), np.maximum(np.abs(np.hypot(x + 0.77, y - 1.0) - 0.055) - 0.014, np.abs(z - 0.90) - 0.02)), MUG
    yield box(*(lambda a, b: (a, y - 0.93, b))(*spin(x + 0.60, z - 0.68, 20)), 0.17, 0.035, 0.125), BOOKS
    L_ = np.hypot(x - 1.62, z + 0.35)
    yield np.min([L_ - 0.026 + 99 * ((y > 2.45) | (y < 0)), np.maximum(L_ - 0.24, np.abs(y - 0.03) - 0.03)], 0), LAMPM
    yield np.maximum(np.abs(L_ - np.interp(y, [2.25, 2.72], [0.40, 0.22])) - 0.02, np.abs(y - 2.48) - 0.24) * 0.8, SHADE
    yield np.maximum(np.hypot((x - 0.1) / 1.5, z - 1.35) - 1.35, np.abs(y - 0.015) - 0.03), RUG


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#3E6A5E", "#A86E44", "#7A4A2C", "#C84A3A", "#B8483E", "#9A8E88", "#7E746E", "#F0E4D0", "#C89A4A", "#FFE0A0", "#6A3E26", "#C8A060", "#5AA0B8", "#5A3A28", "#E8D8B0")])[m].copy()
    emit = np.zeros_like(base)
    w = m == WALL
    base = np.where(w[:, None], base * np.where(np.modf(np.abs(x * 1.9 + 40))[0] < 0.08, 1.14, 1.0)[:, None] * (V(1, 1, 1) if DAY else V(0.62, 0.58, 0.74)), base)
    base = np.where((m == FLOOR)[:, None], planks(x, z, "#A86E44", "#7A4A2C"), base)
    b = m == BOOKS
    if b.any():
        X = x[b] - 2.65
        i, row = np.floor((X + 0.87) / 0.105), np.floor(y[b] / 0.86 + 20.0)
        C6 = np.stack([rgb(c) for c in ("#B83A34", "#2E5E8A", "#D8A840", "#3E7A4E", "#6A4A8A", "#E8DCC0", "#A8623A", "#2A7A80")])
        c = C6[(chance(i, row, 1.0) * 7.99).astype(int)]
        yy = np.modf(np.abs(y[b] / 0.86 + 20))[0] * 0.86 - 0.115
        c = np.where((np.abs(np.modf(np.abs(yy * 5))[0] - 0.5) < 0.09)[:, None] & (chance(i, row, 5.0) > 0.4)[:, None], rgb("#F0D090"), c)
        base[b] = c
        t = b & (x < 0)
        base = np.where(t[:, None], np.where((np.abs(y - 0.93) < 0.02)[:, None], rgb("#F8F0DC"), rgb("#3A6AA0")), base)
    s = (m == STONE) | (m == HEARTH)
    r = np.floor(y * 3.4)
    u = x * 2.1 + 0.5 * (r % 2)
    j = (np.modf(np.abs(y * 3.4))[0] < 0.10) | (np.modf(np.abs(u + 40))[0] < 0.06)
    base = np.where(s[:, None], base * (0.74 + 0.42 * chance(np.floor(u + 40), r))[:, None] * np.where(j, 0.62, 1.0)[:, None], base)
    inside = (m == STONE) & (np.abs(x + 2.35) < 0.63) & (y < 1.6) & (z < -1.36)
    base = np.where(inside[:, None], rgb("#4A2A20"), base)
    c = m == CHAIR
    P, R = spin(x - 0.62, z - 0.35, 24)
    tuft = np.hypot(np.modf(np.abs(P * 3.2 + 20.5))[0] - 0.5, np.modf(np.abs(y * 3.2 + 20))[0] - 0.5) < 0.12
    base = np.where((c & tuft & (R < -0.30) & (y > 1.0))[:, None], base * 0.62, base * 1.0)
    pl = m == PLAID
    a = (np.modf(np.abs(P * 5 + 40))[0] < 0.5).astype(int) + (np.modf(np.abs((y + R) * 5 + 40))[0] < 0.5)
    base = np.where(pl[:, None], np.stack([rgb("#F0E4C8"), rgb("#6A9AA8"), rgb("#2E5E72")])[a], base)
    k = m == RUG
    d = np.maximum(np.abs((x - 0.1) / 1.5), np.abs(z - 1.35))
    rr = np.hypot((x - 0.1) / 1.5, z - 1.35)
    base = np.where(k[:, None], np.stack([rgb("#B8483E"), rgb("#E8C888"), rgb("#2E5E72"), rgb("#E8C888")])[np.floor(rr * 4.2).astype(int) % 4] * (0.86 + 0.18 * chance(np.floor(x * 24), np.floor(z * 24)))[:, None], base)
    lg = m == LOG
    emit = np.where((lg & (rough(x * 9, y * 9, z * 9, 2) > 0.56))[:, None], rgb("#FF8A30") * 1.3, emit)
    sh = m == SHADE
    emit = np.where(sh[:, None], rgb("#FFD890") * (1.0 - 0.8 * np.abs(y - 2.45))[:, None] * (1.05 if not DAY else 0.9), emit)
    return dict(base=base, emit=emit, gloss=np.where((m == MUG) | (m == LAMPM), 0.35, 0.05))


LAMPS = [((-2.35, 0.75, -1.0), "#FF8A3A", 3.0 if not DAY else 2.0), ((1.62, 2.35, -0.10), "#FFD080", 3.0 if not DAY else 1.4)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-6, -0.05, -2.3), (6, 5.4, 8.0))], SKY_, **{**LIGHT, "bright": 0.95 if DAY else 0.32}, lamps=LAMPS))
mask = cover > 0.5
# what the window shows lies behind the room: a snowy evening
wall_ = plain_wall(pic, mask, 2, 34, "#2E5048" if DAY else "#16242E")
yy, xx = np.mgrid[0:100, 0:90].astype(F)
sky_ = mix(rgb("#2A3A78") if not DAY else rgb("#A8C4E0"), rgb("#6A6AA8") if not DAY else rgb("#E8EEF8"), np.clip(yy / 80, 0, 1))
for q, (h, a) in enumerate(((58, "#7A84C0"), (70, "#A8B0E0"), (82, "#D8E0F8"))):
    e = h + 5 * np.sin(xx / 13 + q * 2) + 4 * np.sin(xx / 6 + q)
    sky_ = np.where((yy > e)[..., None], rgb(a) if not DAY else rgb(("#C8D8EC", "#DCE8F4", "#F8FCFF")[q]), sky_)
for q in range(9):
    cx, by, hh = (q * 0.618 % 1) * 90, 74 + 14 * (q * 0.382 % 1), 22 + 12 * (q * 0.27 % 1)
    t = (by - yy) / hh
    on = (t > 0) & (t < 1) & (np.abs(xx - cx) < (1 - t) * hh * 0.30 * (0.62 + 0.38 * np.modf(np.abs(t * 5))[0][...] * -1 + 0.38))
    g = np.where(((np.modf(np.abs(t * 5))[0] > 0.62) | (xx < cx - (1 - t) * hh * 0.18))[..., None], rgb("#C8D4F4") if not DAY else rgb("#F4FAFF"), rgb("#2A4A6A") if not DAY else rgb("#4A7A74"))
    sky_ = np.where(on[..., None], g, sky_)
out = np.clip(sky_, 0, 1) ** (1 / 2.2)
om = np.ones(out.shape[:2], bool)
sheet = Sheet([(pic, mask)], 89, (wall_,))
view = Sheet([(out, om)], 24)
kit.OWN.update([*sheet.ink.values(), *view.ink.values()])
C = shot.cell
wx, wy, ww, wh = WIN
x, y = shot.spot(wx, wy, -2.3)
layers = view.cut(view.rows(out, om), C, 0.05, shot.at, (round(x, 1), round(y, 1)), (0.5, 0.5))
kit.OWN.add("#FFFFFF")
for i in range(26):
    t = (i * 0.618) % 1
    layers.append(pixels(["x"] if i % 3 else ["xx", "xx"], {"x": "#FFFFFF"}, C * (0.8 + 0.2 * (i % 2)) if i % 3 == 0 else C, 0.08, shot.at, (round(x - 50 + 100 * ((i * i * 0.382) % 1), 1), round(y - 74, 1)), moves=[move("y", (8, 12)[i % 2], 0, 148, phase=t, ease="line"), move("x", 6, -5, 5, -5, phase=t)]))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
fx, fy = shot.spot(-2.35, 0.36, -1.45)
for i, (dx, s) in enumerate(((-26, 0.8), (-9, 1.15), (10, 1.0), (26, 0.75))):
    layers += burning(shot.at, (round(fx + dx, 1), round(fy, 1)), C, s, phase=i * 0.27)
layers += halo(shot.at, [(fx, fy - 20, 130)], "#FF9A4A", 0.42, every=3, depth=0.72, levels=4)
lx, ly = shot.spot(1.62, 2.45, -0.35)
layers += halo(shot.at, [(lx, ly, 100)], "#FFD890", 0.34, every=12, depth=0.73, levels=4, alpha=(0.9, 1, 0.9))
sx, sy = shot.spot(-0.90, 1.12, 0.90)
kit.OWN.add("#F0F0F8")
for i in range(5):
    t = i / 5
    layers.append(pixels([".xx.", "xxxx", ".xx."], {"x": "#F0F0F8"}, C * 0.8, 0.7, shot.at, (round(sx, 1), round(sy, 1)), moves=[move("y", 6, 0, -34, phase=t), move("x", 6, 0, 5, -4, 3, phase=t), move("scale", 6, 0.7, 1.7, phase=t), move("alpha", 6, (0, 0), (0.2, 0.40), (1, 0), phase=t)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.0)
