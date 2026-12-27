"""Writes live.json: the pond of Teapot Row. A mouse rows half a walnut from bank to bank, past a mushroom with a door, a jetty of twigs and lily pads. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *

NIGHT, SHARP = kit.MOOD == "night", 1 if "--draft" in sys.argv else 3
L = 24
shot = Shot((0.5, 0.74), (0, 3.0, 14), 0, 37, 200, 120)
BANK, STEM, CAP, DOOR, FRAME, WOOD, PAD, BLOOM, GOLD, REED, TAIL, LAMP, TIN, STONE_ = range(14)
PADS = ((-2.9, 1.6, 0.62), (2.35, 2.3, 0.72), (0.6, 3.6, 0.60), (-1.7, 4.3, 0.55), (4.4, 1.3, 0.7), (-5.0, 2.8, 0.8), (6.6, 2.6, 0.8), (-7.0, 1.2, 0.7), (3.4, 4.6, 0.6), (-4.0, 5.2, 0.6))
BLOOMS = ((2.35, 2.25, 0.42), (-5.0, 2.7, 0.46), (6.6, 2.5, 0.44))
REEDS = [(s * (3.05 + 0.30 * i + 0.1 * (i % 2)), -0.8 - 0.35 * (i % 3), 2.1 + 0.65 * ((i * 7) % 5) / 4) for s in (-1, 1) for i in range(7)]
CAPS = ((-1.25, -2.0, 1.55, 1.42, 0.52), (0.62, -1.75, 0.85, 0.72, 0.26), (1.35, -2.4, 1.30, 0.80, 0.24))     # x, z, height, how wide, stem


def least(ds):
    out = None
    for d in ds:
        out = d if out is None else np.minimum(out, d)
    return out


def parts(x, y, z):
    shore = -1.05 + 0.20 * np.sin(x * 1.3) + 0.25 * (rough(x * 1.2, 3.0) - 0.5)
    yield (y - 0.30 * np.clip((shore - z) * 1.5, -1.2, 1) - 0.08 * (rough(x * 4, z * 4) - 0.5)) * 0.65, BANK
    st, cp = [], []
    for a, c, h, w, s in CAPS:
        r = np.hypot(x - a - 0.05 * np.sin(y * 2), z - c)
        st.append(turned(r, y, [(0.1, s * 1.25), (0.5, s * 1.05), (h * 0.8, s * 0.92), (h + 0.1, s * 1.0)]))
        cp.append(np.maximum(ball(x - a, y - h, z - c, w, w * 0.72, w), h - 0.02 - 0.10 * np.clip(r / w, 0, 1) - y) * 0.9)
    yield least(st), STEM
    yield least(cp), CAP
    u, w = x + 1.25, z + 2.0                                      # the door, a round window, a chimney of tin
    arch = np.minimum(np.maximum(np.abs(u + 0.02) - 0.20, np.maximum(y - 0.80, 0.25 - y)), np.hypot(u + 0.02, y - 0.80) - 0.20)
    yield np.maximum(arch, np.abs(w - 0.50) - 0.06), DOOR
    yield np.minimum(np.maximum(np.maximum(np.abs(arch) - 0.04, np.abs(w - 0.52) - 0.09), 0.25 - y), np.maximum(np.abs(np.hypot(u + 0.02, y - 1.95) - 0.17) - 0.04, np.abs(w - 1.13) - 0.22)), FRAME
    yield np.minimum(np.maximum(np.hypot(u - 0.62, w + 0.1) - 0.10, np.abs(y - 2.55) - 0.40), np.maximum(np.hypot(u - 0.62, w + 0.1) - 0.17 + 0.5 * np.clip(y - 2.98, 0, 1), np.abs(y - 3.03) - 0.07)), TIN
    # the jetty: twigs with string, a post with an acorn that glows
    k = np.clip(np.round((z + 0.35) / 0.19), -4, 4)
    pl = np.hypot(y - 0.30 - 0.012 * np.sin(k * 5), z + 0.35 - k * 0.19) - 0.088
    j = np.maximum(pl, np.abs(x + 1.27 + 0.03 * np.sin(k * 3)) - 0.42)
    yield np.minimum(j, np.minimum(np.maximum(np.hypot(np.abs(x + 1.27) - 0.36, z - 0.38) - 0.07, np.abs(y - 0.12) - 0.42), np.maximum(np.hypot(x + 0.92, z - 0.40) - 0.045, np.abs(y - 0.70) - 0.75))), WOOD
    yield turned(np.hypot(x + 0.92, z - 0.40), y, [(1.36, 0.03), (1.42, 0.12), (1.60, 0.16), (1.68, 0.16)]), LAMP
    yield turned(np.hypot(x + 0.92, z - 0.40), y, [(1.66, 0.20), (1.76, 0.17), (1.84, 0.05), (1.93, 0.02)]), WOOD
    pd = []
    for a, c, r in PADS:
        q = np.hypot(x - a, z - c)
        t = np.arctan2(z - c, x - a) - a
        notch = 0.16 - np.abs(np.arctan2(np.sin(t), np.cos(t)))
        pd.append(np.maximum(np.maximum(q - r, np.abs(y - 0.035 - 0.10 * np.clip(q / r - 0.8, 0, 1)) - 0.025), notch * q) * 0.8)
    yield least(pd), PAD
    pt, hs = [], []
    for a, c, s in BLOOMS:
        X, Y, Z = (x - a) / s, (y - 0.08) / s, (z - c) / s
        t = np.arctan2(Z, X)
        r = np.hypot(X, Z)
        for n, tilt, long in ((8, 0.9, 1.0), (7, 1.7, 0.78)):
            pt.append(np.maximum(np.abs(Y - 0.12 - tilt * r * r * 0.8) - 0.07, r - long * (0.45 + 0.55 * np.abs(np.cos(t * n / 2)) ** 0.7)) * s * 0.5)
        hs.append(ball(X, Y - 0.30, Z, 0.20) * s)
    yield least(pt), BLOOM
    yield least(hs), GOLD
    yield least(np.hypot(x - a - 0.05 * np.sin(y * 1.5 + a), z - c) + np.maximum(y - h, 0) - 0.032 for a, c, h in REEDS), REED
    yield least(np.maximum(np.hypot(x - a - 0.05 * np.sin(y * 1.5 + a), z - c) - 0.095, np.abs(y - h) - 0.26) for a, c, h in REEDS[::2]), TAIL
    yield least(ball(x - a, y - 0.05, z - c, r, r * 0.6, r) for a, c, r in ((0.55, -0.75, 0.30), (1.05, -0.9, 0.20), (2.1, -1.0, 0.34), (-2.35, -0.9, 0.26), (4.6, -0.9, 0.4), (-5.4, -0.9, 0.4))) + 0.03 * (rough(x * 5, y * 5, z * 5) - 0.5), STONE_


def surface(p, n, m):
    x, y, z = p.T
    cols = ["#6FB04A", "#F8EEDC", "#A8623A", "#3E8A8C", "#E8B860", "#A8784A", "#5CB45A", "#FFD0E0", "#FFC83E", "#6AA048", "#7A4A2E", "#FFE08A", "#8CA0AE", "#A8A4A8"]
    base = np.stack([rgb(c) for c in cols])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(x))
    put = lambda on, c: np.where(on[:, None], rgb(c), base)
    g = m == BANK
    c = mix(rgb("#3F8038"), rgb("#92CC52"), rough(x * 2.6, z * 2.6)) * (0.78 + 0.42 * chance(np.floor(x * 15), np.floor(z * 8)))[:, None]
    c = np.where((y < 0.13)[:, None], rgb("#A88A5C") * (0.8 + 0.3 * rough(x * 8, z * 8))[:, None], c)
    fl = (y > 0.2) & (chance(np.floor(x * 12), np.floor(z * 8), 2.0) < 0.07)
    c = np.where(fl[:, None], np.stack([rgb(q) for q in ("#FFE07A", "#FFFFFF", "#F0A0C8")])[(chance(np.floor(x * 12), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    for i, (a, cz, h, w, s) in enumerate(CAPS):                  # caps like chestnuts, paler and ribbed at the edge; gills below
        on = (m == CAP) & (np.hypot(x - a, z - cz) < w + 0.05) & (y > h - 0.2)
        if i:
            base = put(on, ("", "#D8A860", "#8C5A4C")[i])
        t, q = np.arctan2(x - a, z - cz), np.hypot(x - a, z - cz)
        lat = (y - h) / (w * 0.72)
        rib = np.clip(1 - lat / 0.34, 0, 1) * (0.55 + 0.45 * np.sin(t * 34))
        base = np.where(on[:, None], mix(base, rgb("#F0D2A0"), rib) * (0.84 + 0.26 * rough(x * 5, y * 5, z * 5))[:, None], base)
        base = np.where(on[:, None], mix(base, rgb("#E8B47A"), np.clip((lat - 0.55) * 1.3, 0, 1) * 0.55), base)
        gill = on & (n[:, 1] < -0.3)
        base = np.where(gill[:, None], rgb("#F4DEC0") * np.where(np.modf(np.abs(t * 9 + 20))[0] < 0.35, 0.7, 1)[:, None], base)
    s = m == STEM
    base = np.where(s[:, None], base * (0.86 + 0.2 * rough(x * 9, y * 2, z * 9))[:, None], base)
    d = m == DOOR
    u = x + 1.27
    base = np.where(d[:, None], base * np.where(np.abs(np.modf(np.abs(u * 9 + 20.5))[0] - 0.5) > 0.43, 0.68, 1)[:, None], base)
    base = put(d & (np.hypot(u - 0.11, y - 0.62) < 0.03), "#FFD860")
    hole = d & (np.hypot(u, y - 0.86) < 0.075)
    pane = ((m == CAP) | s) & (np.hypot(u, y - 1.95) < 0.17) & (z > -1.6)
    base = put(hole | pane, "#9CD0E0")
    base = put(pane & ((np.abs(u) < 0.015) | (np.abs(y - 1.95) < 0.015)), "#E8B860")
    if NIGHT:
        emit = np.where((hole | pane & (np.abs(u) > 0.015) & (np.abs(y - 1.95) > 0.015))[:, None], rgb("#FFC868") * 1.1, emit)
        emit = np.where((m == LAMP)[:, None], rgb("#FFD070") * 1.4, emit)
    w = (m == WOOD) | (m == TAIL)
    base = np.where(w[:, None], base * (0.70 + 0.5 * rough(x * 5, y * 11, z * 11))[:, None], base)
    l = m == PAD
    if l.any():
        q = np.min([np.where(np.hypot(x - a, z - c) < r + 0.05, np.abs(np.modf(np.abs(np.arctan2(z - c, x - a) * 2.2 + 20))[0] - 0.5), 9) for a, c, r in PADS], 0)
        base = np.where(l[:, None], mix(rgb("#3E9A52"), rgb("#7CCB62"), rough(x * 3, z * 3)) * np.where(q < 0.05, 1.25, 1)[:, None], base)
    b = m == BLOOM
    base = np.where(b[:, None], mix(rgb("#FFF2F6"), rgb("#F27AA8"), np.clip((y - 0.10) * 3.2, 0, 1)), base)
    st = m == STONE_
    base = np.where(st[:, None], base * (0.75 + 0.4 * rough(x * 6, y * 6, z * 6))[:, None], base)
    gloss = (m == CAP) * 0.5 + l * 0.35 + (m == TIN) * 0.8
    return dict(base=base, emit=emit, gloss=gloss, thin=(l | b | (m == REED)) * 0.5)


lamps = [((-0.92, 1.5, 0.75), "#FFC860", 1.1), ((-1.25, 0.9, -1.1), "#FFB050", 0.7)] if NIGHT else []
LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF0D0", bright=1.25, cool="#9CC2F0", dim=0.74, lamps=lamps)
SKY = fade([(0, "#D8F0E0"), (0.4, "#9CD4F0"), (1, "#4A9ADC")])
scene = Scene(parts, surface, [((-9, -0.3, -4.2), (9, 3.3, 1.0)), ((-9, -0.1, 0.9), (9, 0.6, 7.5))], SKY, water=0.0, deep="#1E6A7A", ripple=0.7, **LIGHT)


def back(o, d):                                                  # grass and ferns behind the pond
    x, y, ok = far_away(d)
    with np.errstate(divide="ignore", invalid="ignore"):         # not where one looks at the pond itself
        ok = ok & ~((d[:, 1] < 0) & (o[:, 2] - d[:, 2] * o[:, 1] / d[:, 1] > -4.1))
    out = []
    for k, (t, c) in enumerate(((16, "#A8DCC0"), (10.5, "#7CC492"), (6, "#54A868"))):
        w = 2.6 - 0.4 * k
        q = np.abs((x + 0.05 * y * np.sin(np.floor(np.abs(x / 7) + k) * 2.0)) / w + 40)
        line = t * (0.50 + 0.50 * chance(np.floor(q), k)) - 11 * np.abs(np.modf(q)[0] - 0.5) + 2.5
        out.append((rgb(c) * (0.42 if kit.MOOD else 1) * (0.86 + 0.22 * rough(x * 0.5, y * 0.2 + k))[:, None], ok & (y < line)))
    return layer(out)


def ferry(row):
    """The mouse and its shell. row: where the oars are, -1 to 1."""
    SHELL, IN, FUR, EAR, NOSE, COAT, HAT, OAR, EYE_, FLAG_ = range(10)

    def sparts(x, y, z):
        z = z - 0.95
        hull = np.sqrt((x / 1.02) ** 2 + (z / 0.56) ** 2 + ((y - 0.42) / 0.50) ** 2) - 1
        wave = 0.035 * (rough(x * 5, y * 5, z * 5, 2) - 0.5) + 0.02 * np.sin(x * 9 + 4 * np.sin(y * 7))
        yield np.maximum(np.maximum(np.abs(hull * 0.42 + wave) - 0.035, y - 0.44), -0.12 - y), SHELL
        yield np.maximum(hull * 0.42 + 0.03, np.abs(y - 0.22) - 0.03), IN
        X, lean = x + 0.05 - 0.05 * row, 0.06 * row
        yield np.maximum(ball(X - lean * 0.4, y - 0.58, z, 0.23, 0.32, 0.21), 0.2 - y), COAT
        hx = X - 0.05 - lean
        head = melt(ball(hx, y - 1.02, z, 0.215, 0.20, 0.20), ball(hx - 0.19, y - 0.97, z, 0.13, 0.095, 0.10), 0.05)
        arm = np.minimum(stick(X, y, np.abs(z), (0.02, 0.72, 0.17), (0.26 + 0.12 * row, 0.62, 0.34), 0.055), 9)
        tail = stick(x, y, z, (-0.25, 0.48, 0), (-0.80, 0.66, 0.05), 0.030, 0.018)
        yield np.minimum(np.minimum(head, arm), tail), FUR
        yield ball(hx + 0.06, y - 1.24, np.abs(z) - 0.17, 0.05, 0.155, 0.145), EAR
        yield ball(hx - 0.315, y - 0.99, z, 0.036), NOSE
        yield ball(hx - 0.155, y - 1.06, np.abs(z) - 0.135, 0.036), EYE_
        yield np.minimum(turned(np.hypot(hx - 0.0, z), y, [(1.17, 0.27), (1.20, 0.27), (1.21, 0.14), (1.31, 0.12)], False), 9), HAT
        yield np.minimum(stick(x, y, np.abs(z), (0.26 + 0.12 * row, 0.64, 0.30), (0.05 - 0.42 * row, 0.02, 0.95), 0.028), ball(x - 0.05 + 0.42 * row, y - 0.02, np.abs(z) - 0.98, 0.12, 0.05, 0.13)), OAR
        yield np.maximum(np.hypot(x + 0.86, z) - 0.018, np.abs(y - 0.85) - 0.50), OAR
        yield np.maximum(np.maximum(np.abs(z - 0.03 * np.sin(x * 9 + row)) - 0.018, np.abs(x + 1.05) - 0.18), np.abs(y - 1.22) - 0.11 + 0.3 * np.clip(-(x + 1.05), 0, 1)), FLAG_

    def ssurface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#C08A54", "#E8C490", "#B8A49C", "#F0A8A8", "#E0607A", "#E8B030", "#F4DCA0", "#8A5A38", "#1E1820", "#E0503E")])[m].copy()
        s = m == SHELL
        base = np.where(s[:, None], base * (0.62 + 0.55 * rough(x * 5 + np.sin(y * 9), y * 7, z * 5))[:, None], base)
        base = np.where((s & (y > 0.40))[:, None], rgb("#F0D09A"), base)
        h = (m == HAT) & (y > 1.21) & (y < 1.25)
        base = np.where(h[:, None], rgb("#3E8A8C"), base)
        belly = (m == FUR) & (y < 0.96) & (x > 0.1)
        base = np.where(belly[:, None], rgb("#F0E4DC"), base)
        return dict(base=base, gloss=(m == EYE_) * 1.0)
    return Scene(sparts, ssurface, [((-1.35, -0.12, -0.2), (1.2, 1.5, 2.15))], SKY, water=0.0, deep="#1E6A7A", ripple=0.7, **LIGHT)


pic, cover, wet = shot.take(scene, back, SHARP)
mask = cover > 0.5
if True:                                                         # the pond is blue where it is deep and shows the sky between the reeds
    j, i = np.mgrid[0:pic.shape[0], 0:pic.shape[1]] + 0.5
    deep_ = np.clip((j - 205) / 95, 0, 1)
    band = rough(i * 0.018 + 0.9 * np.sin(j * 0.21), j * 0.16, 2.0, 3)
    blue = np.array([[0.36, 0.72, 0.80], [0.16, 0.48, 0.66]] if not NIGHT else [[0.16, 0.26, 0.46], [0.07, 0.13, 0.30]])
    c = blue[0] + (blue[1] - blue[0]) * deep_[..., None]
    c = c + (np.array([0.80, 0.94, 0.96] if not NIGHT else [0.34, 0.46, 0.72]) - c) * (np.clip((band - 0.56) * 5, 0, 1) * 0.55)[..., None]
    k = (wet * (0.52 + 0.30 * deep_))[..., None]
    pic = pic * (1 - k) + c * k
C = shot.cell
boats = []
for row in (-1, 0, 1):
    p, a, w = shot.take(ferry(row), None, SHARP)
    boats.append((p, (a > 0.5) & (w < 0.5)))
sheet = Sheet([(pic, mask), *boats * 3], 90)
rows = sheet.rows(pic, mask)
layers = shot.cut(sheet, rows, 0.4)
sail = [(0, -510), (1, 510)]
bob = move("y", 3, 0, 1.6, 0)
for i, (p, m) in enumerate(boats):                               # stroke by stroke
    keys = [[(0, 1), (0.25, 0), (1, 1)], [(0, 0), (0.25, 1), (0.5, 0), (0.75, 1), (1, 0)], [(0, 0), (0.5, 1), (0.75, 0), (1, 0)]][i]
    layers += shot.cut(sheet, sheet.rows(p, m, 0.0), 0.5, moves=[move("x", L, *sail, phase=0.30, ease="line"), bob, move("alpha", 2, *keys, ease="step")])
bx, by = shot.spot(0, 0, 1.5)
for q in range(3):                                               # rings behind the boat
    layers.append(pixels(["..xxxxxxxx..", "xx........xx"], {"x": "#D8F4F0" if not NIGHT else "#8AA8D0"}, C, 0.48, shot.at, (round(bx - 62 - 20 * q, 1), round(by + 1 + 3 * (q % 2), 1)), moves=[move("x", L, *sail, phase=0.30, ease="line"), move("alpha", 2, 0.1, 0.75, 0.1, phase=q / 3)]))
for i in range(12):                                              # the water glitters
    a, b, _ = shot.spot(-4.4 + 8.8 * float(chance(i, 4.0)), 0, 0.4 + 5.5 * float(chance(i, 9.0))) + (0,)
    layers.append(pixels(["xxxx", ".xxx"] if i % 2 else ["xx"], {"x": "#FFFFFF" if not NIGHT else "#B8D0FF"}, C, 0.45, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", (3, 4, 6)[i % 3], (0, 0), (0.4, 0), (0.55, 0.85), (0.75, 0), (1, 0), phase=i * 0.29 % 1), move("x", 6, -3, 3, -3, phase=i * 0.4 % 1)]))
a, b = shot.spot(-0.63, 3.12, -2.1)
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
layers += [pixels(puff, {"x": "#FFFFFF" if not NIGHT else "#A8B4DC"}, C * 0.8, 0.42, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -42, phase=q / 4, ease="line"), move("x", 8, 0, 6, 3, 12, phase=q / 4), move("alpha", 8, (0, 0), (0.10, 0.75), (0.6, 0.4), (1, 0), phase=q / 4)]) for q in range(4)]
if NIGHT:
    layers += halo(shot.at, [(*shot.spot(-0.92, 1.5, 0.6), 78), (*shot.spot(-1.25, 1.95, -0.8), 48)], "#FFD070", 0.28, every=6, levels=4)
for i in range(3 if not NIGHT else 0):                           # dragonflies
    ink = ("#3EA8D8", "#E0607A", "#7AC04A")[i]
    for k, wings in enumerate((["w.w...", "www...", "bbbbbb", "www...", "w.w..."], ["......", ".ww...", "bbbbbb", ".ww...", "......"])):
        layers.append(pixels(wings, {"b": ink, "w": "#F0FBFF"}, C, 0.6, shot.at, ((-96, 88, 20)[i], (-40, -74, 40)[i]), moves=[move("x", 8, (0, 0), (0.25, 0), (0.33, 42), (0.62, 42), (0.70, -20), (0.9, -20), (1, 0), phase=i * 0.3), move("y", 4, -3, 4, -3, phase=i * 0.4), move("alpha", 0.2, *(((0, 1), (0.5, 0), (1, 1)) if k == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
for i in range(11 if NIGHT else 0):
    a, b = -165 + 330 * float(chance(i, 1.0)), 30 - 120 * float(chance(i, 2.0))
    layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#F0FF9A"}, C, 0.6, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", (8, 12)[i % 2], 6, -12, 6, phase=i * 0.618 % 1), move("x", 12, -10, 12, -10, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0, 0.95, 0, phase=i * 0.29 % 1)], _glow="fire"))
write(__file__, layers + [shot.under("#2E7C8A" if not NIGHT else "#0E2A48")], ["#3E8CD8", "#7CC0EE", "#BDE4F4", "#E0F4E8"], [0, 0.30, 0.54, 0.72], L, still=6.3)
