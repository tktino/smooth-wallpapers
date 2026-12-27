"""Writes live.json: a street of things that were lost in the grass. A teapot is a house, a boot is the bakery, a jam jar is the street light, and a snail brings the post. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *

NIGHT, SHARP = kit.MOOD == "night", 1 if "--draft" in sys.argv else 3
L = 24
shot = Shot((0.5, 0.79), (0, 2.7, 14), 0, 37, 215, 95)
GROUND, POT, KNOB, DOOR, FRAME, BOOT, SOLE, LACE, THATCH, JAR, LIDS, FLY, STALK, CLOVER, PETAL, HEART_, BERRY, STEP, FENCE = range(19)
DAISIES = ((-3.6, 3.3, -2.6, 0.80), (3.55, 3.0, -2.2, 0.72), (-5.4, 2.5, -1.6, 0.7), (5.3, 3.5, -2.8, 0.8), (-7.0, 3.2, -2.8, 0.8), (7.2, 2.7, -2.0, 0.75))
CLOVERS = ((-3.0, 1.5, 0.1, 0.40), (3.35, 1.35, 0.5, 0.42), (-4.3, 1.9, -0.6, 0.5), (4.5, 1.9, -0.8, 0.5), (-5.9, 1.4, 0.3, 0.45), (6.2, 1.5, 0.2, 0.45))
BERRIES = ((-1.25, 0.32, 0.75), (-0.98, 0.24, 1.02), (2.55, 0.30, 0.95), (5.2, 0.32, 0.8), (-5.0, 0.32, 1.0))
TX, TZ, BX, BZ, JX, JZ = 0.22, -1.3, -2.18, -1.7, 2.58, 0.10


def least(ds):
    out = None
    for d in ds:
        out = d if out is None else np.minimum(out, d)
    return out


def parts(x, y, z):
    yield (y - 0.12 * (rough(x * 0.7, z * 0.7) - 0.5) - 0.05 * (rough(x * 6, z * 6) - 0.5)) * 0.85, GROUND
    # the teapot
    u, w = x - TX, z - TZ
    r = np.hypot(u, w)
    body = turned(r, y, [(0.0, 0.72), (0.10, 0.78), (0.45, 1.16), (0.95, 1.30), (1.45, 1.12), (1.80, 0.74), (1.90, 0.66)])
    spout = least(stick(x, y, z, a, b, p, q) for a, b, p, q in (((TX + 1.0, 0.75, TZ), (TX + 1.50, 1.05, TZ), 0.26, 0.19), ((TX + 1.50, 1.05, TZ), (TX + 1.72, 1.55, TZ), 0.19, 0.14), ((TX + 1.72, 1.55, TZ), (TX + 1.98, 1.86, TZ), 0.14, 0.125)))
    ear = np.hypot(np.hypot((u + 1.22) / 0.86, y - 1.05) - 0.50, w) - 0.095
    way = np.maximum(np.maximum(np.maximum(np.abs(u) - 0.33, y - 0.72), 0.55 - w), -9)
    way = np.minimum(way, np.maximum(np.hypot(u, y - 0.72) - 0.33, 0.55 - w))
    yield np.maximum(np.minimum(melt(body, spout, 0.12), np.maximum(ear, u + 0.95)), -np.maximum(way, w - 9)), POT
    lid = turned(r, y, [(1.86, 0.74), (1.93, 0.75), (2.10, 0.60), (2.28, 0.26), (2.33, 0.05)])
    yield lid, KNOB
    yield ball(u, y - 2.44, w, 0.15), LACE
    arch = np.minimum(np.maximum(np.abs(u) - 0.35, np.maximum(y - 0.72, -y)), np.hypot(u, y - 0.72) - 0.35)
    yield np.maximum(arch, np.abs(w - 1.02) - 0.05), DOOR
    yield np.maximum(np.maximum(np.abs(arch) - 0.055, np.abs(w - 1.10) - 0.10), -y), FRAME
    for a, h, q in ((-0.66, 1.18, 0.20), (0.66, 1.18, 0.20)):
        zz = math.sqrt(max(0, 1.24 ** 2 - a * a))
        yield np.maximum(np.abs(np.hypot(u - a, y - h) - q) - 0.045, np.abs(w - zz) - 0.13), FRAME
        yield box(u - a, y - h, w - zz, 0.018, q, 0.03), FRAME
    yield np.minimum(np.maximum(np.hypot(u, (w - 1.45) * 1.3) - 0.55, np.abs(y - 0.05) - 0.06), box(u - 0.62, y - 0.30, w - 1.35, 0.02, 0.0, 0.02)), STEP
    # the boot: a bakery
    p, q = x - BX, z - BZ
    leg = turned(np.hypot(p, q * 1.05), y, [(0.2, 0.50), (0.8, 0.52), (1.5, 0.55), (2.10, 0.66), (2.16, 0.62)])
    toe = np.minimum(ball(p + 0.32, y - 0.34, q - 0.62, 0.52, 0.42, 0.66), ball(p + 0.12, y - 0.55, q - 0.25, 0.52, 0.50, 0.60))
    yield np.maximum(melt(leg, toe, 0.18), 0.10 - y), BOOT
    yield np.maximum(np.minimum(np.hypot((p + 0.32) / 0.60, (q - 0.62) / 0.74) - 1, np.hypot(p / 0.60, q / 0.62) - 1) * 0.5, np.abs(y - 0.07) - 0.09), SOLE
    yield (np.maximum(np.hypot(p, q) * 0.72 + (y - 2.98) * 0.70, 2.06 - y) + 0.02 * np.sin(np.arctan2(q, p) * 22)) * 0.85, THATCH
    yield box(p - 0.30, y - 2.72, q + 0.1, 0.10, 0.34, 0.10, 0.01), STEP
    yield least(stick(p, y, q, (-0.17 * s, 0.98 + 0.21 * i, 0.53), (0.17 * s, 1.11 + 0.21 * i, 0.54), 0.028) for i in range(3) for s in (-1, 1)), LACE
    # the jam jar on its post
    a, b = x - JX, z - JZ
    r = np.hypot(a, b)
    yield np.maximum(r - 0.055, np.abs(y - 0.55) - 0.56), FENCE
    yield turned(r, y, [(1.10, 0.24), (1.16, 0.29), (1.62, 0.29), (1.72, 0.22), (1.76, 0.22)]), JAR
    yield np.minimum(np.maximum(r - 0.26, np.abs(y - 1.82) - 0.065), np.maximum(np.abs(np.hypot(a / 0.9, y - 1.86) - 0.26) - 0.015, np.abs(b) - 0.018)), LIDS
    # flowers as high as trees, clover, strawberries
    yield least(np.hypot(x - f - 0.12 * np.sin(y * 1.1 + f), z - c) + np.maximum(y - h, 0) - 0.055 for f, h, c, _ in DAISIES), STALK
    yield least(np.hypot(x - f - 0.06 * np.sin(y * 2 + f), z - c) + np.maximum(y - h, 0) - 0.035 for f, h, c, _ in CLOVERS), STALK
    pet = []
    for f, h, c, k in DAISIES:
        X, Y, Z = x - f - 0.12 * np.sin(h * 1.1 + f), y - h, z - c
        yield ball(X, Y, Z - 0.10, k * 0.33, k * 0.33, k * 0.16), HEART_
        t = np.arctan2(Y, X)
        rr = np.hypot(X, Y)
        pet.append(np.maximum(np.maximum(rr - k * (0.72 + 0.28 * np.abs(np.cos(t * 6.5))), np.abs(Z - 0.10 * rr) - 0.035), 0.1 - rr) * 0.6)
    yield least(pet), PETAL
    lf = []
    for f, h, c, k in CLOVERS:
        X, Y, Z = x - f - 0.06 * np.sin(h * 2 + f), y - h, z - c
        for i in range(3):
            g = i * 2.094 + 0.52 + f
            lf.append(ball(X - math.cos(g) * k * 0.62, (Y - 0.10 - 0.16 * np.hypot(X, Z)), Z - math.sin(g) * k * 0.62, k * 0.60, 0.05, k * 0.60))
    for f, h, c in BERRIES:
        for i in range(3):
            g = i * 2.2 + f
            lf.append(ball(x - f - 0.13 * math.cos(g), y - h - 0.20, z - c - 0.10 * math.sin(g) + 0.05, 0.17, 0.045, 0.12))
    yield least(lf) * 0.7, CLOVER
    yield least(turned(np.hypot(x - f, z - c), y, [(h - 0.22, 0.03), (h - 0.12, 0.12), (h + 0.04, 0.19), (h + 0.14, 0.14), (h + 0.17, 0.03)]) for f, h, c in BERRIES), BERRY
    # a fence of matches with red heads
    k = np.round((x - 0.2) / 0.36)
    e = np.maximum(np.hypot(x - 0.2 - k * 0.36, z + 0.05) - 0.040, np.abs(y - 0.26) - 0.28)
    side = np.minimum(np.maximum(x + 0.95, -3.0 - x), np.maximum(3.0 - np.abs(x), -9))
    side = np.where(np.abs(x) > 2.9, 2.9 - np.abs(x), np.maximum(x + 9, 9 - x))
    yield np.maximum(np.minimum(e, box(np.abs(x) - 6, y - 0.30, z + 0.09, 3.1, 0.03, 0.02)), side), FENCE
    yield np.maximum(ball(x - 0.2 - k * 0.36, y - 0.57, z + 0.05, 0.058, 0.075, 0.058), side), BERRY


def surface(p, n, m):
    x, y, z = p.T
    cols = ["#6FB04A", "#F6EEDC", "#3E7EB4", "#D8604A", "#F0C468", "#A8683E", "#4A3228", "#F4E4C4", "#D8AC58", "#CFE8F0", "#D8584A", "#FFE58A", "#5C9A48", "#58B04E", "#FFFFFF", "#F6BE3A", "#E23C40", "#C2B4A2", "#D8B484"]
    base = np.stack([rgb(c) for c in cols])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(x))
    put = lambda on, c: np.where(on[:, None], c if isinstance(c, np.ndarray) else rgb(c), base)
    g = m == GROUND
    c = mix(rgb("#3F8038"), rgb("#92CC52"), rough(x * 2.6, z * 2.6)) * (0.78 + 0.42 * chance(np.floor(x * 15), np.floor(z * 8)))[:, None]
    bend = 0.30 * np.sin(x * 0.9) + 0.22 * (rough(x * 2, z * 2, 3.0) - 0.5)
    road = (np.abs(z - 1.75 - bend) < 0.62) | (np.abs(x - TX) < 0.32 + 0.12 * (rough(x * 3, z * 3) - 0.5)) & (z > -0.4) & (z < 1.8) | (np.abs(x - BX + 0.2) < 0.26) & (z > -0.6) & (z < 1.6)
    sand = rgb("#E2C892") * (0.74 + 0.40 * rough(x * 7, z * 7))[:, None]
    seed = chance(np.floor(x * 8), np.floor(z * 6)) < 0.10
    c = np.where(road[:, None], np.where(seed[:, None], rgb("#B08A5C"), sand), c)
    fl = ~road & (chance(np.floor(x * 12), np.floor(z * 8), 2.0) < 0.04)
    c = np.where(fl[:, None], np.stack([rgb(q) for q in ("#FFE07A", "#FFFFFF", "#F0A0C8")])[(chance(np.floor(x * 12), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    # the glaze: a blue band with flowers, one crack that somebody mended with gold
    t = m == POT
    u, w = x - TX, z - TZ
    a = np.arctan2(u, w)
    band = t & (np.abs(y - 1.62) < 0.030) | t & (np.abs(y - 0.30) < 0.035)
    base = put(band, "#3E7EB4")
    k = a * 1.24 / 0.62
    fx, fy = (np.modf(np.abs(k + 20))[0] - 0.5) * 0.62, y - 0.80 + 0.12 * np.cos(np.floor(k + 20) * math.pi)
    rr, th = np.hypot(fx, fy), np.arctan2(fy, fx)
    on = t & (np.abs(u) < 1.35)
    base = put(on & (rr < 0.10 + 0.055 * np.cos(th * 5)), "#4E8EC8")
    base = put(on & (rr < 0.042), "#F6C04A")
    crack = t & (np.abs(u - 0.93 - 0.09 * np.sin(y * 9) - 0.05 * np.sin(y * 21)) < 0.016) & (y > 0.35) & (y < 1.5) & (w > 0)
    base = put(crack, "#E8B03A")
    d = m == DOOR
    base = np.where(d[:, None], base * np.where(np.abs(np.modf(np.abs(u * 7 + 20.5))[0] - 0.5) > 0.44, 0.68, 1)[:, None], base)
    base = put(d & (np.hypot(u - 0.20, y - 0.52) < 0.04), "#FFD860")
    lit = 1.05 if NIGHT else 0.20
    hole = d & (np.hypot(u, y - 0.80) < 0.12)
    emit = np.where(hole[:, None], rgb("#FFC868") * lit, emit)
    for q in (-0.66, 0.66):
        gl = t & (np.hypot(u - q, y - 1.18) < 0.20) & (w > 0)
        base = put(gl, "#8CC0D8" if not NIGHT else "#7A4A30")
        emit = np.where(gl[:, None], rgb("#FFC868") * (lit * (0.8 + 0.4 * np.exp(-((u - q) ** 2 + (y - 1.1) ** 2) * 16)))[:, None], emit)
    # leather with a seam and a window with loaves
    b = m == BOOT
    pp, qq = x - BX, z - BZ
    base = np.where(b[:, None], base * (0.76 + 0.40 * rough(x * 4, y * 4, z * 4))[:, None], base)
    base = put(b & (np.abs(y - 1.96) < 0.05), "#7E4A2C")
    stitch = b & (np.abs(y - 1.86) < 0.020) & (np.modf(np.abs(np.arctan2(pp, qq) * 7 + 20))[0] < 0.55)
    base = put(stitch, "#F4E4C4")
    f, v = pp - 0.02, y - 1.66
    fr, gl = b & (qq > 0) & (np.maximum(np.abs(f) - 0.23, np.abs(v) - 0.155) < 0), b & (qq > 0) & (np.maximum(np.abs(f) - 0.185, np.abs(v) - 0.11) < 0)
    base = put(fr, "#F0C468")
    loaf = gl & (np.hypot((np.modf(np.abs(f / 0.125 + 20.5))[0] - 0.5) * 0.125 / 0.055, (v + 0.05) / 0.055) < 1)
    base = put(gl, "#FFD88A")
    emit = np.where(gl[:, None], rgb("#FFC868") * (lit + 0.15), emit)
    base, emit = put(loaf, "#C87A34"), np.where(loaf[:, None], rgb("#C87A34") * (0.7 if NIGHT else 0.2), emit)
    toe_door = b & (np.maximum(np.abs(pp + 0.32) - 0.17, np.abs(y - 0.40) - 0.23) < 0) & (qq > 0.8)
    base = put(toe_door, "#F0C468")
    base = put(b & (np.maximum(np.abs(pp + 0.32) - 0.13, np.abs(y - 0.38) - 0.21) < 0) & (qq > 0.8), "#3E8A84")
    h = m == THATCH
    base = np.where(h[:, None], base * (0.66 + 0.55 * chance(np.floor(np.arctan2(qq, pp) * 22), np.floor(y * 9)))[:, None], base)
    # the lid of the jar has checks, the glass glows
    j = m == LIDS
    ck = (np.floor(np.arctan2(z - JZ, x - JX) * 5) + np.floor(y * 14)) % 2 > 0
    base = np.where((j & ck & (y < 1.9))[:, None], rgb("#FFF6E8"), base)
    ja = m == JAR
    glow = np.exp(-(((x - JX) / 0.20) ** 2 + ((y - 1.40) / 0.22) ** 2))
    emit = np.where(ja[:, None], rgb("#FFE070") * (glow * (1.5 if NIGHT else 0.12) + 0.03)[:, None], emit)
    l = m == CLOVER
    base = np.where(l[:, None], mix(rgb("#3A8A40"), rgb("#8ED062"), np.clip(rough(x * 6, y * 6, z * 6, 2), 0, 1)), base)
    s = m == BERRY
    pip = s & (chance(np.floor(x * 24), np.floor(y * 24)) < 0.13) & (np.abs(z + 0.05) > 0.15)
    base = put(pip, "#FFE08A")
    ht = m == HEART_
    base = np.where(ht[:, None], base * (0.72 + 0.4 * chance(np.floor(x * 18), np.floor(y * 18)))[:, None], base)
    base = np.where(((m == FENCE) | (m == STEP))[:, None], base * (0.8 + 0.35 * rough(x * 9, y * 9, z * 9))[:, None], base)
    gloss = t * 0.9 + (m == KNOB) * 0.8 + ja * 1.0 + s * 0.5 + b * 0.25
    if not NIGHT:                                                # by day no lamp is on: the glass shows the sky
        emit[:] = 0
        shine = 0.5 + 0.5 * (np.modf(np.abs((x + y) * 3.2))[0] < 0.4)
        base = np.where(ja[:, None], mix(rgb("#8CCCD0"), rgb("#F2FFFF"), shine * 0.8), base)
        base = put(hole, "#8CC0D8")
        base = np.where((ja & (np.hypot((x - JX) / 0.9, y - 1.36) < 0.10))[:, None], rgb("#F2C24A"), base)      # the fireflies sleep in a heap
    base = np.where((m == PETAL)[:, None], base * (1.25 - 0.22 * (np.modf(np.abs(np.arctan2(y, x) * 0 + rough(x * 7, y * 7)))[0] > 0.55))[:, None], base)
    return dict(base=base, emit=emit, gloss=gloss, thin=l * 0.5 + (m == PETAL) * 0.9)


warm = [((TX, 0.8, 0.4), "#FFB050", 0.9), ((JX, 1.42, JZ + 0.55), "#FFD860", 1.3), ((BX, 1.6, -0.6), "#FFB050", 0.7)]
LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF0D0", bright=1.25, cool="#9CC2F0", dim=0.74, lamps=warm if NIGHT else [])
SKY = fade([(0, "#E8F4E0"), (0.4, "#9CD4F0"), (1, "#4A9ADC")])
scene = Scene(parts, surface, [((-8.6, -0.2, -3.7), (8.6, 4.3, 1.4)), ((-8.6, -0.2, 1.3), (8.6, 0.55, 8.0))], SKY, airy=(JAR,), **LIGHT)


def back(o, d):                                                  # a meadow, seen from below
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((17, "#A8DCC0"), (11, "#82C890"), (6, "#5CB068"))):
        blade = 5.5 * np.abs(np.modf(np.abs(x / (2.6 - 0.4 * k) + 40 + 0.03 * y * np.sin(np.floor(x) * 2.0)))[0] - 0.5) * 2
        i = np.floor(np.abs(x / (2.6 - 0.4 * k) + 40))
        line = t * (0.55 + 0.45 * chance(i, k)) - blade * 0.9 + 2.5
        out.append((rgb(c) * (0.42 if kit.MOOD else 1) * (0.86 + 0.22 * rough(x * 0.5, y * 0.2 + k))[:, None], ok & (y < line)))
    return layer(out[::-1][::-1])


def snail(long):
    """The post: a snail with a bag. long: how far it has stretched."""
    SKIN, SHELL, BAG, EYE_, LETTER, CAP = range(6)

    def sparts(x, y, z):
        z = z - 1.9
        foot = np.minimum(ball(x - 0.06, y - 0.13, z, 0.62 + long, 0.12, 0.20), stick(x, y, z, (0.40 + long * 0.8, 0.14, 0), (0.62 + long, 0.52, 0), 0.13, 0.125))
        head = ball(x - 0.66 - long, y - 0.58, z, 0.17, 0.155, 0.15)
        horn = np.minimum(stick(x, y, np.abs(z), (0.66 + long, 0.66, 0.06), (0.76 + long, 0.90, 0.13), 0.034), ball(x - 0.75 - long, y - 0.93, np.abs(z) - 0.11, 0.085))
        yield np.minimum(melt(foot, head, 0.08), horn), SKIN
        yield ball(x + 0.12, y - 0.52, z, 0.44, 0.44, 0.27), SHELL
        yield np.minimum(box(x + 0.10, y - 0.40, z - 0.30, 0.20, 0.145, 0.07, 0.03), np.maximum(np.abs(np.hypot(x + 0.12, y - 0.52) - 0.46) - 0.025, np.abs(z - 0.02 - 0.3 * (0.6 - y)) - 0.045)), BAG
        yield box(x + 0.04, y - 0.58, z - 0.31, 0.12, 0.09, 0.018), LETTER
        yield ball(x - 0.80 - long, y - 0.945, np.abs(z) - 0.150, 0.056), EYE_
        yield np.minimum(np.maximum(ball(x - 0.63 - long, y - 0.70, z, 0.135, 0.10, 0.13), 0.70 - y), box(x - 0.74 - long, y - 0.71, z, 0.11, 0.014, 0.10)), CAP

    def ssurface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8C08A", "#C8647A", "#7A4A30", "#241A20", "#FFFFFF", "#2E6AA8")])[m].copy()
        X, Y = x + 0.12, y - 0.52
        r, t = np.hypot(X, Y), np.arctan2(Y, X)
        curl = np.modf(np.abs(r / 0.155 - t / (2 * math.pi) + 10))[0]
        s = m == SHELL
        base = np.where((s & (curl < 0.30))[:, None], rgb("#F4C0A8"), np.where((s & (curl > 0.86))[:, None], rgb("#93405C"), base))
        b = m == BAG
        base = np.where((b & (np.hypot(x + 0.10, y - 0.40) < 0.035))[:, None], rgb("#F0C050"), base)
        l = m == LETTER
        base = np.where((l & (np.hypot(x + 0.04, y - 0.61) < 0.03))[:, None], rgb("#D8404A"), base)
        k = (m == SKIN) & (np.hypot(x - 0.74 - long, y - 0.55) < 0.05)
        base = np.where(k[:, None], rgb("#F09A84"), base)
        return dict(base=base, gloss=s * 0.7)
    return Scene(sparts, ssurface, [((-1.0, 0, 1.4), (1.4, 1.1, 2.5))], SKY, **LIGHT)


pic, cover, _ = shot.take(scene, back, SHARP)
mask = cover > 0.5
C = shot.cell
snails = []
for long in (0.0, 0.10):
    p, a, _ = shot.take(snail(long), None, SHARP)
    snails.append((p, a > 0.5))
sheet = Sheet([(pic, mask), *snails * 3], 90)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
far_ = 500
for i, (p, m) in enumerate(snails):                              # it stretches and pulls itself together
    layers += shot.cut(sheet, sheet.rows(p, m, 0.0), 0.5, moves=[move("x", L, -far_, far_, phase=0.40, ease="line"), move("alpha", 1.5, *(((0, 1), (0.5, 0), (1, 1)) if i == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")])
# smoke from the spout, and from the oven
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
for (px, py, pz), n, big in (((TX + 2.02, 1.98, TZ), 5, 1.0), ((BX + 0.30, 3.10, BZ - 0.1), 4, 0.8)):
    a, b = shot.spot(px, py, pz)
    layers += [pixels(puff, {"x": "#FFFFFF" if not NIGHT else "#A8B4DC"}, C * big, 0.42, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -46, phase=q / n, ease="line"), move("x", 8, 0, 6, 3, 14, phase=q / n), move("alpha", 8, (0, 0), (0.10, 0.75), (0.6, 0.4), (1, 0), phase=q / n)]) for q in range(n)]
if NIGHT:
    layers += halo(shot.at, [(*shot.spot(JX, 1.42, JZ + 0.3), 74), (*shot.spot(TX, 0.8, 0.0), 66), (*shot.spot(BX, 1.66, -1.0), 46)], "#FFD070", 0.26, every=6, levels=4)
    for i in range(4):                                           # the light in the jar are fireflies
        a, b = shot.spot(JX, 1.40, JZ + 0.3)
        layers.append(pixels(["xx", "xx"], {"x": "#FFF6B0"}, C, 0.55, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", 4, -11 + 3 * i, 10 - 2 * i, -11 + 3 * i, phase=i * 0.31 % 1), move("y", (3, 6)[i % 2], -8, 9, -8, phase=i * 0.43 % 1)], _glow="fire"))
    for i in range(9):
        a, b = -165 + 330 * float(chance(i, 1.0)), 10 - 95 * float(chance(i, 2.0))
        layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#F0FF9A"}, C, 0.6, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", (8, 12)[i % 2], 6, -12, 6, phase=i * 0.618 % 1), move("x", 12, -10, 12, -10, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0, 0.95, 0, phase=i * 0.29 % 1)], _glow="fire"))
else:
    for i, (ink, a, b) in enumerate((("#F2A03C", -104, -66), ("#7A8AF0", 118, -58), ("#FF8AB0", 20, 34))):    # butterflies
        for k, wings in enumerate((["oo.oo", "ooooo", ".ooo.", "oo.oo"], ["..o..", ".ooo.", "..o..", ".o.o."])):
            layers.append(pixels(wings, {"o": ink}, C, 0.6, shot.at, (a, b), moves=[move("x", 12, -26, 14, 30, -8, -26, phase=i * 0.3), move("y", 6, 8, -14, 2, -20, 8, phase=i * 0.4), move("alpha", 0.3, *(((0, 1), (0.5, 0), (1, 1)) if k == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
write(__file__, layers + [shot.under("#6AA648" if not NIGHT else "#1E3A3A")], ["#3E8CD8", "#7CC0EE", "#BDE4F4", "#E8F4E0"], [0, 0.30, 0.56, 0.76], L, still=3.8)
