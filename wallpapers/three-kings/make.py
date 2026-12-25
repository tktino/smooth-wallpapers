"""Writes live.json: Epiphany: three wise men ride through the desert at night, after the star over Bethlehem. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
C, A = 5 / 3, (0.5, 0.80)
COAT, CLOTH, SKIN, ROBE, CAPE, GOLD, GIFT, WHITE, DARK = range(9)               # metres; the riders go to the right
K, W, UP, DOWN = 22, 88, 84, 6
PACE = 1.6


def leg(x, y, z, hip, side, t, front):
    """One leg at time t of the step (0..1): on the ground it moves back, then it swings forward with a bent knee."""
    s = t % 1
    if s < 0.62:
        f, lift = 0.34 - 0.68 * s / 0.62, 0.0
    else:
        q = (s - 0.62) / 0.38
        f, lift = -0.34 + 0.68 * (q * q * (3 - 2 * q)), 0.26 * math.sin(math.pi * q)
    foot = (hip + f, 0.05 + lift, side)
    top = (hip, 1.30, side)
    bend = (0.05 + lift * 0.8) if front else (-0.10 + lift * 0.45)
    knee = (hip + f * 0.45 + bend, 0.70 + lift * 0.55, side)
    d = np.minimum(stick(x, y, z, top, knee, 0.135, 0.062), stick(x, y, z, knee, foot, 0.060, 0.040))
    d = np.minimum(d, ball(x - knee[0], y - knee[1], z - knee[2], 0.075))
    return np.minimum(d, ball(x - foot[0] - 0.05, y - foot[1] + 0.005, z - side, 0.115, 0.06, 0.09))


def rider(t, who, legs):
    bob = nod = 0.0

    def parts(x, y0, z):
        # a camel goes with both legs of one side at a time
        for side, p in ((-0.17, 0.0), (0.17, 0.5)) if legs else ():
            yield leg(x, y0, z, 0.62, side, t + p + 0.06, True), COAT
            yield leg(x, y0, z, -0.68, side, t + p, False), COAT
        if legs:
            return
        y = y0 - bob
        d = ball(x, y - 1.52, z, 1.00, 0.36, 0.33)
        d = melt(d, ball(x - 0.55, y - 1.50, z, 0.42, 0.42, 0.29), 0.12)
        d = melt(d, ball(x + 0.62, y - 1.50, z, 0.44, 0.36, 0.28), 0.12)
        d = melt(d, ball(x + 0.05, y - 1.92, z, 0.46, 0.34, 0.20), 0.14)
        a, b, c = (0.86, 1.58), (1.30, 1.42 + nod * 0.5), (1.52, 2.02 + nod)
        d = melt(d, stick(x, y, z, (*a, 0), (*b, 0), 0.24, 0.16), 0.10)
        d = melt(d, stick(x, y, z, (*b, 0), (*c, 0), 0.155, 0.10), 0.08)
        d = melt(d, stick(x, y, z, (c[0] - 0.02, c[1] + 0.05, 0), (c[0] + 0.36, c[1] - 0.05, 0), 0.115, 0.075), 0.05)
        d = np.minimum(d, stick(x, y, np.abs(z) - 0.08, (c[0] - 0.06, c[1] + 0.12, 0), (c[0] - 0.13, c[1] + 0.21, 0.02), 0.035))
        d = np.minimum(d, stick(x, y, z, (-1.02, 1.56, 0), (-1.16, 1.02, 0), 0.04, 0.03))
        yield d * 0.8, COAT
        yield ball(x + 1.17, y - 0.98, z, 0.05, 0.10), DARK
        # reins, a blanket with a fringe, the saddle
        yield stick(x, y, z, (c[0] + 0.28, c[1] - 0.04, 0.10), (0.35, 2.32, 0.12), 0.016), GOLD
        yield np.abs(np.hypot((x - c[0] - 0.2) * 0.9, y - c[1]) - 0.12) + np.maximum(np.abs(z) - 0.12, 0) * 0 + np.maximum(np.abs(x - c[0] - 0.22) - 0.02, 0) + 0.012, GOLD
        lid = np.maximum(np.maximum(ball(x + 0.05, y - 1.60, z, 0.74, 0.74, 0.40), -(ball(x + 0.05, y - 1.56, z, 0.66, 0.66, 0.34))), np.maximum(np.abs(x + 0.05) - 0.50, 1.16 - y))
        yield lid * 0.7, CLOTH
        fringe = np.abs(np.modf(np.abs(x) * 11)[0] - 0.5) / 11
        yield np.maximum(np.maximum(np.abs(np.abs(z) - 0.37) - 0.025, fringe - 0.022), np.maximum(np.abs(y - 1.10) - 0.08, np.abs(x + 0.05) - 0.50)) * 0.7, GOLD
        # the rider: robe, cloak that falls behind, arms with the gift, a face, a crown over the cloth on his head
        yield melt(ball(x + 0.02, y - 2.42, z, 0.27, 0.34, 0.25), stick(x, y, np.abs(z), (0.02, 2.24, 0.20), (0.30, 1.66, 0.38), 0.15, 0.10), 0.08), ROBE
        yield melt(ball(x + 0.02, y - 2.74, z, 0.21, 0.30, 0.25), ball(x + 0.02, y - 2.5, z, 0.22, 0.3, 0.24), 0.08), ROBE
        yield stick(x, y, z, (0.30, 1.62, 0.39), (0.44, 1.58, 0.40), 0.065, 0.05), DARK
        k = np.clip((3.0 - y) / 1.35, 0, 1)
        cape = np.maximum(np.maximum(np.abs(x + 0.16 + 0.42 * k ** 1.4 - 0.05 * np.sin(y * 7 + t * 6.283)) - 0.05 - 0.05 * k, np.abs(z) - 0.22 - 0.26 * k), np.maximum(y - 3.0, 1.66 - y))
        yield cape * 0.6, CAPE
        yield np.maximum(ball(x + 0.04, y - 2.92, z, 0.27, 0.13, 0.29), 0) * 1.0, CAPE
        yield stick(x, y, np.abs(z), (0.02, 2.84, 0.24), (0.24, 2.52, 0.25), 0.085, 0.075), ROBE
        yield stick(x, y, np.abs(z), (0.24, 2.52, 0.25), (0.46, 2.58, 0.10), 0.072, 0.055), ROBE
        yield ball(x - 0.49, y - 2.59, np.abs(z) - 0.08, 0.055), SKIN
        yield ball(x - 0.05, y - 3.17, z, 0.150, 0.185, 0.145), SKIN
        yield ball(x - 0.20, y - 3.15, z, 0.045, 0.04, 0.035), SKIN
        if who == 0:                                             # the old one with a long white beard, gold in a chest
            yield ball(x - 0.14, y - 2.97, z, 0.11, 0.22, 0.10), WHITE
            yield box(x - 0.56, y - 2.70, z, 0.13, 0.09, 0.15, 0.02), GIFT
            yield np.maximum(tube(np.hypot(x - 0.56, y - 2.79), z, 0.13, 0.15, 0.01), 2.79 - y), GOLD
        elif who == 1:                                           # brown beard, frankincense in a vessel with a lid
            yield ball(x - 0.12, y - 3.03, z, 0.11, 0.13, 0.11), DARK
            yield turned(np.hypot(x - 0.56, z), y - 2.62, [(0, 0.09), (0.03, 0.09), (0.06, 0.035), (0.10, 0.10), (0.18, 0.12), (0.24, 0.09), (0.30, 0.03), (0.35, 0.03)]), GOLD
        else:                                                    # young, myrrh in a tall jar
            yield turned(np.hypot(x - 0.56, z), y - 2.60, [(0, 0.06), (0.04, 0.10), (0.14, 0.12), (0.22, 0.05), (0.30, 0.045), (0.33, 0.07)]), GIFT
        yield np.maximum(ball(x + 0.01, y - 3.19, z, 0.185, 0.205, 0.185), x - 0.07 + (y - 3.2) * -0.35), CAPE if who != 1 else WHITE
        r, q = np.hypot(x - 0.02, z), np.arctan2(z, x - 0.02)
        yield np.maximum(np.abs(r - 0.180 - (y - 3.3) * 0.18) - 0.02, np.maximum(3.28 - y, y - 3.37 - 0.11 * np.abs(np.cos(q * 2.5)))) * 0.7, GOLD
        yield ball(np.where(np.cos(q * 5) > 0, r - 0.21, 9), y - 3.36, 0, 0.03), GIFT
    return parts


LOOKS = [dict(coat="#C89A64", cloth="#A8283A", skin="#E8B890", robe="#7A2A9A", cape="#C8283C", gift="#8A4A1E", hair="#F4F0EA", dark="#4A2E1E"),
         dict(coat="#B4824E", cloth="#1E6A8A", skin="#C98E5E", robe="#E8DCC0", cape="#1E5AA8", gift="#D83A4A", hair="#F0E8D8", dark="#3A2418"),
         dict(coat="#D6B07C", cloth="#3A8A5A", skin="#7A4A2E", robe="#E88A2A", cape="#1E8A5E", gift="#4AA0C8", hair="#F0E8D8", dark="#2A1A14")]


def paint_(who, bob):
    c = LOOKS[who]

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(v) for v in (c["coat"], c["cloth"], c["skin"], c["robe"], c["cape"], "#F2BC42", c["gift"], c["hair"], c["dark"])])[m].copy()
        fur = m == COAT
        base = np.where(fur[:, None], base * (0.72 + 0.5 * rough(x * 7, y * 7, z * 7))[:, None], base)
        base = np.where((fur & (y > 2.0) & (x < 0.6))[:, None], base * 0.75, base)
        cl = m == CLOTH
        band = cl & ((np.abs(y - 1.26) < 0.05) | (np.abs(np.abs(x + 0.05) - 0.43) < 0.03))
        dots = cl & (y < 1.85) & (y > 1.36) & (np.abs(np.modf(np.abs(x) * 4.5)[0] - 0.5) + np.abs(np.modf(y * 4.5)[0] - 0.5) < 0.24)
        base = np.where((band | dots)[:, None], rgb("#F2C75A"), base)
        hem = (m == CAPE) & (y < 1.80)
        base = np.where(hem[:, None], rgb("#F2C75A"), base)
        eye = (m == SKIN) & (np.abs(y - 3.20) < 0.022) & (x > 0.12) & (np.abs(np.abs(z) - 0.07) < 0.03)
        head = fur & (np.hypot(x - 1.62, y - 2.10) < 0.035)
        base = np.where((eye | head)[:, None], rgb("#1A1014"), base)
        return dict(base=base, metal=(m == GOLD) * 0.7, gloss=(m == GIFT) * 0.4, size=0.8)
    return surface


sky = fade([(0, "#8A78B8"), (0.3, "#3A3E88"), (1, "#121640")])
LIGHT = dict(sun=(0.55, 0.62, 0.62), warm="#FFF0D0", bright=1.05, cool="#7C80D8", dim=0.62)
STEPS = 8
sheets = []
for who in range(3):
    pics = []
    for k in range(STEPS + 1):
        s = Scene(rider(k / STEPS, who, k < STEPS), paint_(who, 0), [((-1.4, -0.05, -0.6), (2.15, 3.62, 0.6))], sky, **LIGHT)
        img, on, _ = s.picture(W, UP + DOWN, (5.0, 3.0, 26), (0, 0, 0), K, (0.42, UP / (UP + DOWN)), 3)
        pics.append((img, on > 0.5))
    one = Sheet(pics, 46, keep=("#F2BC42", "#1A1014"))
    sheets.append([one, [one.rows(i, m, 0.03) for i, m in pics]])


# ---- the desert: dunes in the light of the star, Bethlehem on its hill, sand that passes by
def desert(o, d):
    x, y, ok = far_away(d)
    out_ = []
    for k, (h, s, lit, dark) in enumerate(((9.0, 0.030, "#6E68A8", "#4A478A"), (5.6, 0.045, "#8A78A8", "#544A86"), (2.2, 0.07, "#B0908E", "#66527E"))):
        top = h * (0.35 + rough(x * s + k * 11, k * 3.0, times=3))
        slope = rough((x + 1.5) * s + k * 11, k * 3.0, times=3) - rough((x - 1.5) * s + k * 11, k * 3.0, times=3)
        ripple = 0.5 + 0.5 * np.sin((y * 7 + 2.5 * rough(x * 0.13, y * 0.5, k)) * 2.2)
        near_ = np.exp((y - top) * 0.55)
        t = np.clip(0.42 - slope * 7 * near_ + 0.38 * near_, 0, 1) * (0.84 + 0.16 * ripple)
        out_.append((mix(rgb(dark), rgb(lit), t), ok & (y > -60) & (y < top)))
        if k == 0:                                               # flat roofs, small lit windows, a few palms
            i = np.floor(x / 2.3)
            f = np.modf(np.abs(x / 2.3))[0]
            hill = 6.4 + 1.6 * np.exp(-((x - 13) / 9) ** 2)
            roof = hill - 1.3 + 1.1 * chance(i, 2.0) + 0.8 * np.sqrt(np.clip(1 - ((f - 0.5) / 0.34) ** 2, 0, 1)) * (chance(i, 6.0) < 0.35)
            here = np.abs(x - 13) < 9.5
            wall = ok & here & (y < roof) & (y > hill - 3.5)
            win = wall & (np.abs(f - 0.3 - 0.4 * chance(i, 5.0)) < 0.09) & (np.abs(y - hill + 2.0 - 0.5 * chance(i, 7.0)) < 0.22) & (chance(i, 4.0) < 0.75)
            tone = rgb("#8E80B4") * ((0.62 + 0.55 * chance(i, 9.0)) * np.where(f > 0.62, 0.72, 1))[:, None]
            out_ += [(tone, wall), (rgb("#FFC868") * 1.1, win)]
    return layer(out_)


empty = Scene(lambda x, y, z: iter([(np.full_like(x, 9), 0)]), paint_(0, 0), [((0, -99, 0), (0.01, -98, 0.01))], sky)
shot = Shot(A, (0, 2.4, 26), 0, K, 160, 14)
pic, cover, _ = shot.take(empty, desert, 2)
pic[..., :] = np.where(cover[..., None] > 0.5, pic, 0)
mask = cover > 0.5
land = Sheet([(pic, mask)], 60, keep=("#FFC868",))
layers = shot.cut(land, land.rows(pic, mask, 0.03), 0.2)
# the sand near the eye: one tile that repeats, wind ripples and stones
w, h = 240, 130
x, y = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
ang = x / w * 2 * np.pi
near = np.clip(y / 92, 0, 1.15) ** 0.8
wob = np.sin(ang * 2 + y * 0.05) * 2.2 + np.sin(ang * 5 + 1 + y * 0.09) * 1.2 + np.sin(ang * 3 + 4) * 1.5
rip = np.sin((y + wob) / (1.2 + near * 2.2) * 2.0)
t = np.clip(0.50 + 0.22 * rip - 0.30 * near + 0.10 * np.sin(ang * 2 + 2) + 0.06 * (chance(x, y) - 0.5), 0, 1)
sand = mix(rgb("#54406E"), rgb("#D8AE92"), t)
for px, py, r in ((30, 26, 3), (37, 28, 2), (121, 60, 5), (131, 64, 3), (188, 38, 3), (214, 78, 4)):
    q = np.hypot((x - px) / r, (y - py) / (r * 0.62))
    sand = np.where((np.hypot((x - px + r * 0.7) / (r * 1.5), (y - py - r * 0.35) / (r * 0.5)) < 1)[..., None], sand * 0.55, sand)
    sand = np.where((q < 1)[..., None], mix(rgb("#4A3C66"), rgb("#C4A09A"), np.clip(0.6 + (x - px) / r * 0.35 - (y - py) / r * 0.4, 0, 1)), sand)
sand = np.clip(sand, 0, 1) ** (1 / 2.2)
full = np.ones((h, w), bool)
ground = Sheet([(sand, full)], 34)
layers += ground.tile(ground.rows(sand, full, 0.03), C, 0.3, A, (0, -6), (0.5, 0), moves=[move("x", 12, 0, -w * C, ease="line")])
layers += [path(rect(-2000, h * C - 8, 4000, 900), "#4E3C66", 0.29, A)]
# ---- the three, each with his own step
for who, (px, py, p) in enumerate(((103, 8, 0.0), (-12, 24, 0.35), (-118, 10, 0.7))):
    one, pics = sheets[who]
    layers.append(path(oval(px + 8, py + 2, 54, 5), "#2E2450", 0.4 + 0.01 * who, A, alpha=0.45))
    def trim(l):
        """Only as much of the pictures as is needed; gives them and where their corner is."""
        rows = [i for i in range(len(l[0])) if any(set(q[i]) - {"."} for q in l)]
        cols = [i for i in range(len(l[0][0])) if any(r[i] != "." for q in l for r in q)]
        return [[r[cols[0]:cols[-1] + 1] for r in q[rows[0]:rows[-1] + 1]] for q in l], ((cols[0] - 0.42 * W) * C, (rows[0] - UP) * C)
    legs_, (lx, ly) = trim(pics[:-1])
    body, (bx, by) = trim(pics[-1:])
    ink = lambda l: {k: v for k, v in one.ink.items() if k in set("".join("".join(r) for r in l))}
    near_ = 0.5 + 0.1 * (py > 15)
    layers += frames(legs_, ink(legs_), C, 1.5, near_, A, (px + lx, py + ly), (0, 0), phase=p)
    layers.append(pixels(body[0], ink(body), C, near_ + 0.01, A, (px + bx, py + by), (0, 0), moves=[move("y", 0.75, -0.7, 0.7, -0.7, phase=p), move("x", 1.5, -0.8, 0.8, -0.8, phase=p)]))
# ---- the star
S_ = (0.5, 0.335)
n_ = 41
g = [["."] * n_ for _ in range(n_ + 26)]
for j in range(n_ + 26):
    for i in range(n_):
        u, v = abs(i - 20), j - 20
        down = 27 if v > 0 else 19
        a = 1 - u / 17 - (abs(v) / 2.4 if u else 0) if u >= abs(v) * 0.6 else 0
        ray = max(1 - abs(v) / down - u / (2.3 * (1 - abs(v) / down) + 0.01) * 0.9, 1 - u / 18 - abs(v) / (2.0 * (1 - u / 18) + 0.01) * 0.9) if abs(v) < down and u < 18 or abs(v) < 1 and u < 18 else 0
        diag = 1 - math.hypot(u, v) / 9.5 - abs(u - abs(v)) / 1.6 if max(u, abs(v)) < 9 else 0
        core = 1.4 - math.hypot(u, v) / 4.6
        q = max(ray, diag, core)
        g[j][i] = "w" if q > 0.55 else "y" if q > 0.28 else "o" if q > 0.04 else "."
star_ = ["".join(r) for r in g]
layers += halo(S_, [(0, 0, 110)], "#FFE2A0", 0.42, every=6, depth=0.1, levels=6)
layers.append(pixels(star_, {"w": "#FFFFFF", "y": "#FFF0B8", "o": "#FFD27A"}, C, 0.12, S_, (0, 0), (0.5, 20.5 / (n_ + 26)), moves=[move("alpha", 3, 1, 0.82, 1)]))
write(__file__, [*stars(150, 12, 0.55), *layers], ["#0E1238", "#232A68", "#4A4C94", "#8A78B8"], [0, 0.28, 0.48, 0.66], L, still=1)
