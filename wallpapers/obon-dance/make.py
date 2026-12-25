"""Writes live.json: Obon: the wooden tower with the great drum, strings of paper lanterns, people in summer robes who dance around it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.76), (0, 3.6, 15), 0, 38, 225, 112, wide=430)
WOOD, CLOTH, ROOF, DRUM, LAMP, ROPE, GROUND, HOUSE, PINE, SKINS = range(10)
LAMPS = []
for a in range(8):                                               # eight strings from the roof to poles far out
    t = 6.28319 * (a + 0.5) / 8
    for k in range(1, 8):
        q = k / 8
        LAMPS.append((q * 5.6 * math.cos(t), 4.62 - 1.50 * q - 0.75 * math.sin(math.pi * q), q * 4.2 * math.sin(t) - 0.6, a))
LAMPS = [l for l in LAMPS if abs(l[0]) < 4.6]
drummer = Person((0.62, 2.28, -0.35), -62, 0.86, robe="#2A4A9A", sash="#F4F0E8", hands=((-0.20, 0.98, 0.46), (0.24, 1.36, 0.34)), hat="band")


def parts(x, y, z):
    Z = z + 0.6
    yield from drummer.parts(x, y, z)
    yield y + 0.0 * x + 0.02 * (rough(x * 2, z * 2) - 0.5), GROUND
    c = np.minimum(np.maximum(np.hypot(np.abs(x) - 1.05, np.abs(Z) - 1.05) - 0.075, np.abs(y - 2.15) - 2.15), box(x, y - 2.20, Z, 1.30, 0.07, 1.30, 0.01))
    c = np.minimum(c, np.min([np.maximum(np.abs(np.maximum(np.abs(x), np.abs(Z)) - 1.22) - 0.03, np.abs(y - h) - 0.035) for h in (2.62, 2.95)], 0))
    c = np.minimum(c, np.maximum(np.minimum(np.abs(np.abs(x) * 0.66 - (y - 0.3) * 0.36 - 0.02 + 0.0) - 0.035, 9.0 + 0 * x), np.maximum(np.abs(np.abs(Z) - 1.05) - 0.04, np.maximum(0.2 - y, y - 1.3))))
    c = np.minimum(c, np.min([box(x + 1.55 - 0.115 * k, y - 0.27 * k - 0.1, Z - 0.0, 0.10, 0.03, 0.30) for k in range(1)], 0) + 9)
    yield c, WOOD
    wave = 0.03 * np.sin(np.where(np.abs(x) > np.abs(Z), Z, x) * 14)
    k = np.maximum(np.abs(np.maximum(np.abs(x), np.abs(Z)) - 1.16 - wave) - 0.02, np.abs(y - 1.72) - 0.42)
    yield k * 0.8, CLOTH
    # the roof: four slopes that curve, a knob on top
    r = np.maximum(np.abs(x), np.abs(Z))
    f = np.maximum(np.abs(y - 4.30 - 0.95 * np.clip(1 - r / 1.75, 0, 1) ** 1.35) - 0.06, r - 1.75)
    yield np.minimum(f * 0.7, np.minimum(ball(x, y - 5.38, Z, 0.10, 0.14, 0.10), box(x, y - 4.24, Z, 1.55, 0.05, 1.55))), ROOF
    a, b = spin(x + 0.12, z + 0.55, 28)
    d = np.maximum(np.hypot(y - 3.02, a) - 0.46 + 0.35 * b * b, np.abs(b) - 0.40)
    yield d, DRUM
    yield np.maximum(np.hypot(y - 3.02, a) - 0.375, np.abs(np.abs(b) - 0.405) - 0.012), SKINS
    yield np.min([np.maximum(np.abs(a) - 0.05 - 0.4 * np.abs(y - 2.45), np.maximum(np.abs(y - 2.42) - 0.2, np.abs(np.abs(b) - 0.2) - 0.05))], 0), WOOD
    l = np.min([ball(x - p, y - q, z - s, 0.150, 0.185, 0.150) for p, q, s, _ in LAMPS], 0)
    yield l, LAMP
    e = np.min([ball(np.abs(x) - 1.45 + 0.0, y - 3.95, np.abs(Z) - 1.45, 0.17, 0.22, 0.17)] + [ball(x - k, y - 3.95, Z - 1.5, 0.15, 0.20, 0.15) for k in (-0.75, 0.0, 0.75)], 0)
    yield e, LAMP
    s = None
    for a in range(8):
        q = [(0, 4.62, -0.6)] + [l_[:3] for l_ in LAMPS if l_[3] == a]
        for u, v in zip(q, q[1:]):
            w = stick(x, y, z, (u[0], u[1] + 0.20, u[2]), (v[0], v[1] + 0.20, v[2]), 0.012)
            s = w if s is None else np.minimum(s, w)
    yield s, ROPE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B07A4A", "#F6F0E6", "#3E4A6E", "#A83228", "#FFB060", "#4A3A34", "#A88A6A", "#6A5A5A", "#2E5A44", "#F6E8CC")] + [V(1, 1, 1)] * 75)[m].copy()
    emit = np.zeros_like(base)
    dress([drummer], p, m, base)
    base = np.where((m == WOOD)[:, None], base * grain(p, 0.6)[:, None], base)
    c = m == CLOTH
    s = np.where(np.abs(x) > np.abs(z + 0.6), z + 0.6, x)
    base = np.where((c & (np.modf(np.abs(s / 0.52 + 20.25))[0] < 0.5))[:, None], rgb("#D83A34"), base)
    r = m == ROOF
    base = np.where(r[:, None], base * (0.72 + 0.45 * np.modf(np.abs(np.where(np.abs(x) > np.abs(z + 0.6), z, x) * 5 + 40))[0])[:, None], base)
    l = m == LAMP
    if l.any():
        P = np.array([q[:3] for q in LAMPS], F)
        d = np.linalg.norm(p[l][:, None] - P[None], axis=2)
        k, near = d.argmin(1), d.min(1)
        q = np.where(near < 0.3, y[l] - P[k, 1], y[l] - 3.95)
        red = np.where(near < 0.3, k % 2 == 0, True)
        col = np.where(red[:, None], mix(rgb("#E8361E"), rgb("#FF9A4A"), np.clip(1 - np.abs(q) * 6, 0, 1)), mix(rgb("#FFC878"), rgb("#FFF2D0"), np.clip(1 - np.abs(q) * 6, 0, 1)))
        rib = 0.84 + 0.16 * (np.abs(np.modf(np.abs(q * 18 + 20))[0] - 0.5) < 0.34)
        cap = np.abs(q) > 0.155
        col = np.where(cap[:, None], rgb("#2A1A20"), col * rib[:, None])
        base[l] = col
        emit[l] = col * (1.1 if not DAY else 0.0)
    g = m == GROUND
    base = np.where(g[:, None], base * (0.80 + 0.34 * rough(x * 2.2, z * 2.2, 0.0, 4))[:, None], base)
    d = m == DRUM
    a, b = spin(x + 0.12, z + 0.55, 28)
    stud = d & (np.abs(np.abs(b) - 0.33) < 0.035) & (np.modf(np.abs(np.arctan2(y - 3.02, a) * 4 + 20))[0] < 0.5)
    base = np.where(stud[:, None], rgb("#F0C860"), base)
    q = m == SKINS
    rr = np.hypot(y - 3.02, a)                                    # three commas in a ring, an old sign on drums
    ang = np.arctan2(y - 3.02, a)
    tomo = q & (rr < 0.21) & (rr > 0.04) & (np.modf(np.abs((ang + rr * 7) / 6.28319 * 3 + 20))[0] < 0.42)
    base = np.where(tomo[:, None], rgb("#3A2A2E"), base)
    return dict(base=base, emit=emit, gloss=np.where(d, 0.5, 0.05))


scene = Scene(parts, surface, [((-1.85, -0.05, -2.5), (1.85, 5.6, 1.25)), ((-5.0, 2.0, -5.2), (5.0, 5.0, 4.0)), ((-7.5, -0.05, -9), (7.5, 0.03, 10))], fade([(0, "#8A5AA0"), (0.35, "#2E2C7A"), (1, "#0E1244")]), sun=(-0.40, 0.66, 0.60), warm="#A8B0F8", bright=0.42, cool="#4A50B0", dim=0.55, airy=(ROPE, LAMP), lamps=[((0, 3.7, 1.7), "#FF9A4A", 2.3), ((-2.6, 3.0, 1.6), "#FF8A40", 1.7), ((2.6, 3.0, 1.6), "#FF8A40", 1.7), ((0, 3.6, -0.5), "#FFB060", 0.9)] if not DAY else [])


def back(o, d):                                                  # hills, pines, the roof of a temple, stalls with light
    x, y, ok = far_away(d)
    pics = []
    for k, (t, a, c, w) in enumerate(((5.0, 7, "#3A3480", 17.0), (-3.0, 5, "#221F58", 8.0)) if not DAY else ((5.0, 7, "#A0BCDC", 17.0), (-3.0, 5, "#74A48C", 8.0))):
        line = t + a * (rough(x / w + 5 * k + 1, k * 2.0, 0.0, 4) - 0.35) * 2 + (1.5 * np.abs(np.sin(x * 1.7)) * chance(np.floor(x * 0.54), 1.0) if k else 0)
        pics.append((far(rgb(c) * (0.85 + 0.3 * rough(x * 0.8, y * 0.8 + k))[:, None]), ok & (y < line)))
    for u, w in ((-17, 7.5), (19, 6.5)):                        # stalls along the square
        X = x - u
        roof = (np.abs(X) < w) & (y < -11.5 + 0.35 * (w - np.abs(X))) & (y > -14.0)
        pics.append((np.where((np.modf(np.abs(X / 2.2 + 20))[0] < 0.5)[:, None], far(rgb("#C83A3A" if u < 0 else "#3A6AC0") * (0.55 if not DAY else 1)), far(rgb("#F0E0D0") * (0.55 if not DAY else 1))), ok & roof))
        ins = (np.abs(X) < w - 0.8) & (y <= -14.0) & (y > -19.0)
        pics.append((far((mix(rgb("#FFB860"), rgb("#C85A30"), np.clip((-14 - y) / 5, 0, 1)) if not DAY else np.broadcast_to(rgb("#8A6A5A"), (len(x), 3))) * (0.75 + 0.5 * chance(np.floor(X * 1.1), np.floor(y * 0.9)))[:, None]), ok & ins))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
rows = sheet.rows(pic, mask)
layers += shot.cut(sheet, rows, 0.3)
if not DAY:
    layers += halo(shot.at, [(0, -225, 170), (-120, -170, 110), (120, -170, 110)], "#FF8A4A", 0.24, every=6, levels=4)
# ---- the dancers: four pictures of each, they go around the tower and lift their hands
def dancer(front, up, robe, sash, skin):
    s = Person((0, 0, 0), 38 if front else 142, 1.0, robe=robe, sash=sash, skin=skin, long_hair=False, hands=((-0.34, 1.62, 0.16), (0.30, 1.42, 0.26)) if up else ((-0.36, 0.98, 0.26), (0.34, 1.20, 0.30)))
    fan = lambda x, y, z: np.maximum(np.hypot(*s.local(x, y, z)[:2]) * 0 + 9, 0)
    def q(x, y, z):
        yield from s.parts(x, y, z)
    def f(p, n, m):
        base = np.ones((len(p), 3), F)
        dress([s], p, m, base, 0.10)
        return dict(base=base)
    v = Shot(shot.at, (0, 2.6, 15), 0, 38, 72, 6, wide=40)
    a, b, _ = v.take(Scene(q, f, [((-0.8, -0.05, -0.8), (0.8, 2.0, 0.8))], fade([(0, "#8A5AA0"), (1, "#2E2C7A")]), sun=(-0.40, 0.66, 0.60), warm="#FFC08A" if not DAY else "#FFF0D0", bright=0.95, cool="#7A6AC8", dim=0.62))
    return a, b > 0.5
SETS = [("#3A6AC0", "#F0C860", "#F0C09A"), ("#E86A8A", "#6A3A8A", "#F4C8A4"), ("#F4F0F0", "#C83A4A", "#E8B48C"), ("#6A4AA8", "#F8D880", "#C88A62")]
PICS = [[dancer(f, u, *c) for f in (True, False) for u in (True, False)] for c in SETS]
ds = Sheet([p for q in PICS for p in q], 30)
kit.OWN.update(ds.ink.values())
FRONT, BACK_ = [], []
MANY = 6
ks = [k / 16 for k in range(17)]
def way(t):                                                      # an ellipse around the tower: x, z
    return 3.05 * math.cos(6.28319 * t), -0.4 + 2.75 * math.sin(6.28319 * t)
P = [shot.spot(way(k)[0], 0.0, way(k)[1]) for k in ks]
Zs = [15 / (15 - way(k)[1]) for k in ks]
P[-1], Zs[-1] = P[0], Zs[0]
for i in range(MANY):
    ph = i / MANY
    for f in (0, 1):                                             # 0: before the tower (goes to the left), 1: behind it
        seen = move("alpha", 24, *([(0, 1), (0.5, 0), (1, 0)] if f == 0 else [(0, 0), (0.5, 1), (1, 1)]), phase=ph, ease="step")
        for u in (0, 1) if f == 0 else (0,):
            a = ds.rows(*PICS[i % 4][f * 2 + u])
            a = [r[::-1] for r in a] if f == 0 else [r[::-1] for r in a]
            beat = move("alpha", 2, *([(0, 1), (0.5, 0), (1, 0)] if u == 0 else [(0, 0), (0.5, 1), (1, 1)]), phase=(i % 2) * 0.0, ease="step")
            (BACK_ if f else FRONT).append(stroll(lone(a, ds.ink, C, 0.31 if f else 0.45, shot.at, (0, 0), (0.5, 72 / 78)), 24, ks, P, Zs, ph, [seen, beat] if f == 0 else [seen]))
# those behind it are hidden by the tower: the tower stands once more in front of them
t0, t1 = shot.wide // 2 - 56, shot.wide // 2 + 56
tower = [("".join(c if t0 <= i < t1 and (abs(i - shot.wide / 2) < 46 or j < 70) else "." for i, c in enumerate(r))) for j, r in enumerate(rows)]
legs = [(-1.05, 0.45), (1.05, 0.45), (-1.05, -1.65), (1.05, -1.65)]
base_rows = []
for j, r in enumerate(rows):
    y = (shot.up - j - 0.5)
    line = []
    for i, c in enumerate(r):
        keep = False
        X = i + 0.5 - shot.wide / 2
        if 1.32 * 38 < y < 150 and abs(X) < 1.42 * 38:
            keep = True
        for a, b in legs:
            q = 15 / (15 - b)
            if abs(X - a * q * 38) < 0.10 * 38 * q and -4 < y < 60:
                keep = True
        line.append(c if keep else ".")
    base_rows.append("".join(line))
layers += BACK_ + shot.cut(sheet, ["." * t0 + r[t0:t1] + "." * (len(r) - t1) for r in base_rows], 0.32) + FRONT
# the stick beats: rings of sound around the drum
for i in range(3):
    a, b = shot.spot(-0.12, 3.02, -0.1)
    layers.append(pixels([".....xxxxxx.....", "..xxx......xxx..", ".x............x.", "x..............x", "x..............x", "x..............x", ".x............x.", "..xxx......xxx..", ".....xxxxxx....."], {"x": "#FFE0A8"}, C, 0.33, shot.at, (round(a, 1), round(b, 1)), moves=[move("scale", 4, (0, 0.8), (0.30, 3.0), (1, 3.0), phase=i * 0.25 if i < 2 else 0.125), move("alpha", 4, (0, 0), (0.02, 0.55), (0.30, 0), (1, 0), phase=i * 0.25 if i < 2 else 0.125)]))
kit.OWN.add("#FFE0A8")
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#0C1040", "#22226E", "#4A3A90", "#8A5AA0"], [0, 0.35, 0.60, 0.80], L, still=3)
