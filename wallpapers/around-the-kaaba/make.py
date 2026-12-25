"""Writes live.json: Hajj and Eid al-Adha: pilgrims walk around the Kaaba at night, to the left as they do. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 60, (0.5, 0.68), 5 / 3, 486, 188, 160
# Metres. The house is about 10 by 12 wide and 13.1 high. The corner of the Black Stone is in front,
# the wall with the door to its right, and behind that one the low half circle, which pilgrims walk around too
HX, HZ, HH, TURN = 5.1, 5.9, 13.1, 48
CLOTH, STONE, FLOOR, ROOF, GOLD, LAMP, FOLK, GLASS = range(8)
EYE, K = (0, 40, 84), 7.0


def own(x, z):
    return spin(x, z, TURN)


def parts(x, y, z):
    yield y + 0.0, FLOOR
    u, v = own(x, z)
    yield box(u, y - HH / 2, v, HX + 0.03 * np.sin(v * 5 + u * 5), HH / 2, HZ, 0.12), CLOTH
    yield box(u, y - 0.25, v, HX + 0.5, 0.3, HZ + 0.5, 0.15), STONE
    yield box(u, y - HH + 0.05, v, HX - 0.75, 0.3, HZ - 0.75), ROOF
    # the low half circle (Hatim) behind the wall on the right, and its lamps
    a, b = v + HZ + 2.2, u
    r = np.hypot(a, b)
    yield np.maximum(np.maximum(np.abs(r - 5.4) - 0.75, y - 1.32), a) * 0.95, STONE
    for t in (-1.35, 0.0, 1.35):
        r = np.hypot(a + 5.4 * math.cos(t), b - 5.4 * math.sin(t))
        yield turned(r, y - 1.3, [(0, 0.3), (0.1, 0.32), (0.3, 0.1), (0.9, 0.09), (1.1, 0.3), (1.2, 0.3)]), GOLD
        yield turned(r, y - 1.3, [(1.15, 0.3), (1.3, 0.4), (2.0, 0.4), (2.1, 0.3)]), LAMP
        yield turned(r, y - 1.3, [(2.05, 0.42), (2.2, 0.36), (2.5, 0.12), (2.9, 0.04)]), GOLD
    # the station of Abraham: a small golden cage with a dome, in front of the door
    r = np.hypot(u - HX - 11.5, v - 1.0)
    yield turned(r, y, [(0, 1.0), (0.7, 1.0), (0.8, 0.8)]), STONE
    yield tube(r, y - 1.8, 0.7, 1.0, 0.05), GLASS
    yield turned(r, y, [(2.75, 0.85), (2.95, 0.85), (3.2, 0.6), (3.6, 0.3), (3.9, 0.08), (4.3, 0.04)]), GOLD
    yield box(u - HX - 0.05, y - 3.75, v - 3.3, 0.12, 1.6, 1.0, 0.05), GOLD
    yield ball(u - HX - 0.05, y - 1.5, v - HZ - 0.05, 0.42, 0.5, 0.42), GLASS
    # those who stand farther out, in circles that face the house
    r, t = np.hypot(x, z), np.arctan2(z, x)
    ring = np.clip(np.round((r - 35) / 1.7), 0, 60)
    R = 35 + ring * 1.7
    w = 6.28319 / np.floor(6.28319 * R / 1.15)
    i = np.round(t / w)
    q = chance(i, ring)
    f = (t - i * w) * r + (q - 0.5) * 0.35
    g = r - R + (chance(ring, i, 2) - 0.5) * 0.4
    gap = np.where((q < 0.14 + 0.010 * ring) | (np.abs(np.sin(t * 4 + 0.6)) < 0.045), 0.8, 0)
    yield np.minimum(ball(f, y - 0.75, g, 0.36, 0.85, 0.30), np.sqrt(f * f + (y - 1.62) ** 2 + g * g) - 0.24) * 0.75 + gap, FOLK


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#14141A", "#E9E6E0", "#D9D6D2", "#D8CDA8", "#E0B048", "#57B080", "#F2F0EC", "#D8DDE8")])[m].copy()
    u, v = own(x, z)
    # white marble in rings and rays
    r, t = np.hypot(x, z), np.arctan2(z, x)
    k = np.floor(r / 2.2)
    many = np.floor(6.28319 * (k + 0.5) * 2.2 / 2.6)
    seam = (np.modf(r / 2.2)[0] < 0.045) | (np.abs(np.modf(np.abs(t) / 6.28319 * many)[0] - 0.5) > 0.5 - 0.018)
    f = m == FLOOR
    base = np.where(f[:, None], base * (0.90 + 0.14 * chance(k, np.floor(t / 6.28319 * many)))[:, None], base)
    base = np.where((f & seam)[:, None], rgb("#A09C9C"), base)
    # the black cloth: a gold band at two thirds of the height, panels and lamps below it, strips at the corners
    c = (m == CLOTH) & (n[:, 1] < 0.5)
    face = np.abs(np.abs(u) - HX) < np.abs(np.abs(v) - HZ)
    w, half = np.where(face, v, u), np.where(face, HZ, HX)
    script = lambda s, h: (rough(s * 3.4, h * 4.2 + 9, 1.0, 2) > 0.50) | (np.abs(np.sin(s * 5 + np.sin(h * 6) * 1.2)) < 0.22)
    gold = np.zeros(len(p), bool)
    band = c & (np.abs(y - 9.0) < 0.52)
    gold |= band & (script(w, y) | (np.abs(np.abs(y - 9.0) - 0.47) < 0.05))
    for s in (-0.52, 0.52):
        inside = c & (np.abs(w - s * half * 0.9) < 1.35) & (np.abs(y - 7.55) < 0.45)
        rim = (np.abs(np.abs(w - s * half * 0.9) - 1.28) < 0.07) | (np.abs(np.abs(y - 7.55) - 0.38) < 0.07)
        gold |= inside & (rim | script(w * 1.3, y))
    for s in (-0.93, 0.0, 0.93):
        q = np.hypot((w - s * half * 0.92) / 0.33, (y - 7.55) / 0.48)
        gold |= c & (q < 1) & ((q > 0.72) | (q < 0.42))
    strip = c & (half - np.abs(w) < 0.42) & (y < 8.4) & (y > 0.7) & (u > 0) & (v > 0)
    gold |= strip & ((half - np.abs(w) > 0.32) | (np.abs(np.modf(y * 1.5)[0] - 0.5) < 0.27))
    # the curtain of the door, stitched with gold all over
    q, h = v - 3.3, y - 4.9
    veil = c & (u > HX - 0.3) & (np.abs(q) < 1.75) & (np.abs(h) < 2.9)
    gold = np.where(veil, (np.abs(np.abs(q) - 1.55) < 0.10) | (np.abs(np.abs(h) - 2.7) < 0.1) | (np.abs(np.abs(q) - 1.15) < 0.07) | (rough(q * 4.5, h * 3.6, 4.0, 2) > 0.5), gold)
    weave = 0.8 + 0.5 * (np.abs(np.modf(np.abs(w * 0.8 + np.abs(np.modf(y * 0.4)[0] - 0.5) * 1.6))[0] - 0.5) < 0.1) + 0.25 * rough(w * 0.6, y * 0.16)
    base = np.where(c[:, None], base * weave[:, None], base)
    base = np.where(gold[:, None], rgb("#E2AE42"), base)
    ring = np.clip(np.round((r - 35) / 1.7), 0, 60)
    R = 35 + ring * 1.7
    i = np.round(t / (6.28319 / np.floor(6.28319 * R / 1.15)))
    q = chance(i, ring, 7)
    cloth = np.stack([rgb(h) for h in ("#F4F2EE", "#F4F2EE", "#EDEAE4", "#F4F2EE", "#26262E", "#26262E", "#7FA0A8", "#C8B498")])[(q * 7.99).astype(int)]
    skin = rgb("#8A5A3C")
    hair = np.where((chance(i, ring, 9) < 0.45)[:, None], skin * 0.45, cloth)
    base = np.where((m == FOLK)[:, None], np.where((y > 1.45)[:, None], hair, cloth), base)
    glow = np.where((m == LAMP)[:, None], rgb("#9AF0B0") * 0.8, 0)
    return dict(base=base, metal=(m == GOLD) * 0.9 + gold * 0.45, gloss=f * 0.55 + (m == STONE) * 0.3 + (m == GLASS) * 1.0, emit=glow, size=5.0)


night = fade([(0, "#8A86A0"), (0.3, "#3A4470"), (1, "#101636")])
scene = Scene(parts, surface, [((-90, -0.5, -58), (90, 2.6, 60)), ((-19, -0.5, -18), (20, 14, 14))], night, sun=(0.42, 0.78, 0.46), warm="#FFF4E0", bright=0.92, cool="#7C88C8", dim=0.42, steps=150)
D = float(np.hypot(EYE[0], EYE[2]))


ARCH = 21 / (K * 84 / 141.5)                                    # one arch is 21 pixels, so the galleries can be a tile


def arcade(o, d):
    """The galleries around the court: three floors of lit arches."""
    b = (-57.5 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    c, a = np.zeros((len(o), 3), F), np.zeros(len(o), F)
    wall = y < 15.4
    col = np.broadcast_to(rgb("#CDBFA8"), (len(o), 3)) * 0.62
    for base, high, wide in ((0.2, 6.0, ARCH), (6.6, 4.6, ARCH), (11.7, 3.0, ARCH / 2)):
        f = (np.modf(np.abs(x) / wide + 0.5)[0] - 0.5) * wide
        q = wide * 0.36
        arch = np.sqrt(np.clip(1 - (f / q) ** 2, 0, 1))
        top = base + high * 0.5 + high * 0.38 * arch
        on = (np.abs(f) < q) & (y > base) & (y < top)
        deep = (np.abs(f) < q * 0.62) & (y < base + high * 0.36 + high * 0.26 * arch)
        glow = mix(rgb("#FFE9B4") * 1.1, rgb("#B87E3C"), (top - y) / high * 0.8 + 0.1)
        glow = np.where(deep[:, None], glow * 0.42, glow)
        rim = (np.abs(f) < q + 0.3) & (y > base) & (y < top + 0.35) & ~on
        col = np.where(on[:, None], glow, np.where(rim[:, None], rgb("#FFF2DC"), col))
        band = np.abs(y - base - high * 1.03) < 0.28
        col = np.where(band[:, None], rgb("#F4E8D6"), col)
        col = np.where((on & (np.hypot(f, y - base - high * 0.62) < 0.32))[:, None], rgb("#FFFFFF") * 1.2, col)
    crown = (y >= 15.4) & (y < 16.4) & (np.abs(np.modf(np.abs(x) / ARCH * 3)[0] - 0.5) < 0.28)
    c[wall], a[wall] = col[wall], 1
    c[crown], a[crown] = rgb("#E8DCC8"), 1
    return c, a


pic, cover, _ = scene.picture(W, UP + DOWN, EYE, (0, 0, 0), K, (0.5, UP / (UP + DOWN)), back=arcade, sharp=4)
FAR = float(np.hypot(EYE[2], 0))


def spot(x, y, z):
    s = FAR / (FAR - z) * K * C
    return x * s, -((y - EYE[1]) * s + EYE[1] * K * C)


sheet = Sheet([(pic, cover > 0.5)], keep=("#E2AE42", "#F4F2EE", "#26262E", "#8A5A3C", "#7FA0A8"))
SHARE = (0.5, UP / (UP + DOWN))
near = Scene(lambda x, y, z: (v for v in parts(x, y, z) if v[1] not in (FLOOR, FOLK)), surface, [((-19, -0.5, -18), (20, 14, 14))], night, steps=150)
_, only, _ = near.picture(W, UP + DOWN, EYE, (0, 0, 0), K, SHARE, sharp=2)
only = only > 0.5
# the galleries repeat; the court has a hole where the house hides it anyway
wall = int(UP - ((2.6 - EYE[1]) * 84 / 141.5 + EYE[1]) * K)
ground = cover > 0.5
ground[:wall] = False
r0, r1, c0, c1 = max(((b - a) * (d - c), a, b, c, d) for a in range(90, 200, 6) for b in range(a + 30, 330, 6) for c in range(180, 250, 6) for d in range(c + 30, 320, 6) if only[a:b, c:d].all())[1:]
ground[r0:r1, c0:c1] = False
code = sheet.rows(pic, ground)
mid = W // 2
# plain stone behind it all, so that no gap shows where two pieces meet
layers = [path(rect(-2000, (10 - UP) * C, 4000, (wall - 2) * C), "#BDB09A", 0.26, A), path(rect(-2000, (wall + 6 - UP) * C, 4000, 2000), "#ABA6A6", 0.27, A)]
layers += sheet.tile(sheet.rows(pic[:wall + 1, mid:mid + 42], cover[:wall + 1, mid:mid + 42] > 0.5), C, 0.28, A, (0, -UP * C), (0, 0))
for a, b, c, d in ((0, r0, 0, W), (r0, r1, 0, c0), (r0, r1, c1, W), (r1 - 1, len(code), 0, W)):
    layers += sheet.cut(["." * W if not a <= y < b else "." * c + r[c:d] + "." * (W - d) for y, r in enumerate(code)], C, 0.3, A, (0, 0), SHARE)
# ---- the pilgrims who walk: small groups on their rounds, to the right in front, with the house on their left
rng = random.Random(12)
MAN = [".hh.", ".ss.", "wwws", "wwwa", "wwwa", "wwaa", "wwaa", ".wa.", ".ss."]
WOMAN = [".oo.", ".so.", "ooop", "ooop", "ooop", "ooop", "oopp", "oopp", ".pp."]
SORTS = [*[(MAN, {})] * 5, (WOMAN, {"o": "w", "p": "a"}), (WOMAN, {"o": "w", "p": "a"}), (WOMAN, {"o": "k", "p": "d"}), (WOMAN, {"o": "b", "p": "e"}), (WOMAN, {"o": "k", "p": "d"}), (WOMAN, {"o": "c", "p": "f"})]
INKS = {"w": "#F4F2EE", "a": "#B8B6C8", "s": "#8A5A3C", "h": "#2A201E", "k": "#2A2A34", "d": "#15151C", "b": "#7FA0A8", "e": "#54707C", "c": "#CDB694", "f": "#947C62", "q": "#7E7A88"}


def group(wide, deep, many):
    g = [["."] * wide for _ in range(deep)]
    spots = []
    for _ in range(many * 30):
        # thick in the middle, thin at the edges
        x, y = rng.gauss(wide / 2, wide / 4.4), rng.gauss((deep - 10) / 2, deep / 6)
        if 0 <= x < wide - 6 and 0 <= y < deep - 10 and all(abs(x - a) >= 4 or abs(y - b) >= 4 for a, b in spots) and len(spots) < many:
            spots.append((int(x), int(y)))
    for x, y in sorted(spots, key=lambda p: p[1]):
        for i in range(1, 6):
            g[y + 9][x + i] = "q"
        shape, dye = rng.choice(SORTS)
        for j, r in enumerate(shape):
            for i, k in enumerate(r):
                if k != ".":
                    g[y + j][x + i] = dye.get(k, k)
    g = ["".join(r) for r in g]
    while set(g[-1]) == {"."}:
        g.pop()
    while set(g[0]) == {"."}:
        g.pop(0)
    return g


walk = []
for R, many, wide, deep, folk in ((16.4, 10, 50, 26, 24), (21.5, 9, 56, 30, 27), (27.5, 8, 58, 32, 22)):
    turn_ = rng.random()
    for i in range(many):
        way = along(L, lambda t, R=R: tuple(round(v, 1) for v in spot(R * math.cos(-6.28319 * t), 0.8, R * math.sin(-6.28319 * t))), 28, (i + turn_ + rng.uniform(-0.15, 0.15)) / many % 1, turn=False)
        shape = group(wide, deep, folk)
        walk.append(pixels(shape, {k: v for k, v in INKS.items() if k in set("".join(shape))}, C, 0.35, A, moves=way))
layers += walk + sheet.cut(sheet.rows(pic, only), C, 0.4, A, (0, 0), (0.5, UP / (UP + DOWN)))
write(__file__, [*stars(40, 5, 0.24), *layers, path(rect(-2000, DOWN * C - 2, 4000, 900), "#B9B6BC", 0.3, A)], ["#0C1230", "#1A2350", "#3A4470", "#6A6C90"], [0, 0.18, 0.26, 0.34], L, still=5)
