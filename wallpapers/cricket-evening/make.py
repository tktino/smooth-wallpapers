"""Writes live.json: Cricket at dusk: three stumps with two bails, a bat that leans on them, floodlights, and a red ball that bounces past. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#E89A78"), (0.35, "#8A5A98"), (1, "#1E2A68")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#E8E4FF" if not DAY else "#FFF4DC", bright=1.05 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)

L = 24
shot = Shot((0.5, 0.78), (0, 2.6, 12), 0, 44, 206, 98)
GRASS, WOOD, BAT, GRIP, CROWD, POLE, LAMPM, ROPE, PAV, ROOFM, WIN, RED = range(12)
ST = Stand(-15.0, 0.7, 6.0, 3.4, board="#2A7A5A")


def parts(x, y, z):
    yield y - 0.02 * rough(x * 9, z * 9, 0.0, 2), GRASS
    X, Z = x - 0.55, z - 1.0
    s = np.min([np.maximum(np.hypot(X - u, Z) - 0.092, np.abs(y - 0.92) - 0.92) for u in (-0.30, 0, 0.30)], 0)
    s = np.minimum(s, np.min([ball(X - u, y - 1.84, Z, 0.092, 0.05, 0.092) for u in (-0.30, 0, 0.30)], 0))
    b = np.min([np.maximum(np.hypot(y - 1.92, Z) - 0.042 - 0.022 * (np.abs(np.abs(X - u) - 0.03) < 0.08), np.abs(X - u) - 0.16) for u in (-0.165, 0.165)], 0)
    yield np.minimum(s, b), WOOD
    # the bat leans on the stumps
    A, B = spin(x + 0.42, y - 0.02, -16)
    B, C_ = spin(B, z - 1.32, 9)
    bl = box(A, B - 0.86, C_, 0.245, 0.80, 0.055 + 0.05 * np.clip(1 - np.abs(B - 0.55) * 1.2, 0, 1) - 0.04 * np.abs(A) / 0.245, 0.04)
    yield np.minimum(bl, np.maximum(np.hypot(A * 0.6, C_) - 0.10, np.abs(B - 1.70) - 0.12)), BAT
    yield np.maximum(np.hypot(A, C_) - 0.062, np.abs(B - 2.06) - 0.36), GRIP
    yield ball(x - 1.72, y - 0.17, z - 2.2, 0.17), RED
    yield np.maximum(np.abs(np.hypot(y - 0.12, z + 12.6) - 0.0) - 0.16, -9), ROPE
    yield np.where(np.abs(x + 2.2) < 2.9, 9.0, ST.dist(x, y, z)), CROWD
    # the pavilion
    P, Q = x + 2.2, z + 16.5
    yield np.maximum(box(P, y - 1.5, Q, 2.6, 1.5, 1.6), -np.minimum(box(P, y - 0.75, Q - 1.6, 2.35, 0.55, 0.5), box(P, y - 2.2, Q - 1.6, 2.35, 0.50, 0.5))), PAV
    r = np.maximum(np.abs(np.abs(Q) * 0.45 + (y - 3.9) * 0.9) - 0.08, np.maximum(np.abs(P) - 3.0, np.abs(Q) - 2.1))
    t = np.minimum(box(P, y - 4.2, Q, 0.45, 0.55, 0.45), np.maximum(np.maximum(np.abs(P), np.abs(Q)) - 0.62 * np.clip((5.5 - y) / 0.8, 0, 1), 4.7 - y) * 0.7)
    yield np.minimum(r, t), ROOFM
    yield np.minimum(box(P, y - 0.75, Q - 1.1, 2.35, 0.55, 0.05), box(P, y - 2.2, Q - 1.1, 2.35, 0.50, 0.05)), WIN
    p = l = None
    for u, h, w in ((-5.1, 6.6, -14), (4.5, 6.9, -14)):
        a, c = mast(x, y, z, u, h, w)
        p, l = (a, c) if p is None else (np.minimum(p, a), np.minimum(l, c))
    yield p, POLE
    yield l, LAMPM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5AA046", "#E8C48A", "#F0D49A", "#2A3A6A", "#808080", "#5A6078", "#FFFFFF", "#FFFFFF", "#F4F0E4", "#B8584A", "#FFCE80", "#C81E2A")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS
    if g.any():
        X, Z = x[g], z[g]
        c = lawn(X, Z, wide=1.5)
        strip = np.abs(X - 0.3) < 1.75
        worn = mix(rgb("#D0B478"), rgb("#BCA466"), rough(X * 4, Z * 1.5, 0.0, 4))
        c = np.where(strip[:, None], worn, c)
        ln = strip & ((np.abs(Z - 1.0) < 0.045) | (np.abs(Z - 2.6) < 0.05)) | (np.abs(np.abs(X - 0.55) - 1.32) < 0.035) & (Z > 0.2) & (Z < 2.6)
        c = np.where(ln[:, None], rgb("#FFFFFF"), c)
        far_ = strip & (np.abs(Z + 9.4) < 0.10)
        base[g] = np.where(far_[:, None], rgb("#FFFFFF"), c)
    w = (m == WOOD) | (m == BAT)
    base = np.where(w[:, None], base * grain(p[:, [1, 0, 2]], 0.35)[:, None], base)
    k = (m == GRIP) & (np.modf(np.abs(y * 9 + 40))[0] < 0.3)
    base = np.where(k[:, None], rgb("#5A7AC0"), base)
    b = (m == BAT) & (y > 1.0) & (y < 1.42) & (z > 1.36)
    st = np.modf(np.abs(y * 7 + x * 7 + 40))[0] < 0.5
    base = np.where(b[:, None], np.where(st[:, None], rgb("#3A7AD0"), rgb("#F0705A")), base)
    c = m == CROWD
    if c.any():
        base[c] = ST.color(x[c], y[c], z[c])
    l = m == LAMPM
    emit = np.where(l[:, None], rgb("#FFFBE8") * (1.6 if not DAY else 0.3), emit)
    q = m == WIN
    emit = np.where(q[:, None], rgb("#FFC070") * ((0.9 if not DAY else 0.05) * (0.7 + 0.5 * chance(np.floor(x * 2), np.floor(y))))[:, None], emit)
    base = np.where((q & (np.modf(np.abs(x * 1.4 + 40))[0] < 0.1))[:, None], rgb("#5A4A4A"), base)
    f = m == PAV
    base = np.where((f & (np.modf(np.abs(x * 1.15 + 40))[0] < 0.12) & (z > -14.95))[:, None], rgb("#FFFFFF"), base)
    d = m == RED
    if d.any():
        base[d] = cherry(*(p[d] - np.array((1.72, 0.17, 2.2), F)).T / 0.17)
    return dict(base=base, emit=emit, gloss=np.where(w | d, 0.30, 0.03))


pic, cover, _ = shot.take(Scene(parts, surface, [((-14, -0.02, -22), (14, 8.2, -11.0)), ((-10, -0.02, -11.2), (10, 2.7, 6.0))], SKY_, **LIGHT))
mask = cover > 0.5
BALLS = orb(10, cherry, 6, (1, 0.35, 0.1), bright=LIGHT["bright"] * 1.2)
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(50, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for i, (u, h) in enumerate(((-5.1, 6.6), (4.5, 6.9))):
        a, b = shot.spot(u, h, -13.8)
        layers += halo(shot.at, [(round(a, 1), round(b, 1), 80)], "#E8F0FF", 0.42, every=(8, 6)[i], levels=4, alpha=(0.85, 1, 0.85))
# the ball: from the far end, down on the pitch, up and past us
def way(t):
    z = -9.0 + 17.5 * t
    y = 2.1 - 2.1 * (t / 0.62) ** 2 + 0.10 if t < 0.62 else 0.10 + 5.2 * (t - 0.62) - 6.0 * (t - 0.62) ** 2
    return (0.9 - 2.4 * t, max(y, 0.10), z)
for every, ph in ((6, 0.0),):
    go = fly(shot, every, way, 24, 0.10, 0.34, ph)
    layers += turning(sheet, BALLS, C * 0.80, 0.6, shot.at, (0, 0), 0.75, [*go, shown(every, 0.10, 0.34, ph)])
    a, b = shot.spot(*way(0.62))
    kit.OWN.add("#E8D098")
    for s in (-1, 0, 1):
        layers.append(pixels([".xx.", "xxxx", ".xx."], {"x": "#E8D098"}, C, 0.55, shot.at, (round(a + 5 * s, 1), round(b, 1)), moves=[move("scale", every, (0, 0.3), (0.246, 0.3), (0.32, 1.8), (1, 1.8)), move("y", every, (0, 0), (0.246, 0), (0.32, -11), (1, -11)), move("x", every, (0, 0), (0.246, 0), (0.32, 10 * s), (1, 10 * s)), move("alpha", every, (0, 0), (0.246, 0), (0.252, 0.8), (0.32, 0), (1, 0))]))
places = [shot.spot(-9 + 18 * ((i * 0.618) % 1) + (4 if abs(-9 + 18 * ((i * 0.618) % 1) + 2.2) < 3 else 0), 1.6 + 2.2 * ((i * 0.382) % 1), -17) for i in range(8)]
layers += flashes(shot.at, C, places)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=1.5)
