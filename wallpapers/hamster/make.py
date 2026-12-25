"""Writes live.json: A hamster runs in its wheel, very fast; once in a while it stops and the wheel takes it all the way around. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 44, 226, 92)
BEDDING, WALL, STAND, HOUSE, ROOFM, DARK, BOWLM, SEED, BOTTLE, WATER, METAL, CARROT, GREENM, TUBE_ = range(14)
WX, WY, WZ, WR = 0.35, 2.35, 0.0, 1.62                           # the wheel


def ground_(x, z):
    return 0.14 * rough(x * 2.2, z * 2.2, 0.0, 3) + 0.018 * chance(np.floor(x * 11), np.floor(z * 8))


SUN_ = dict(sun=(-0.45, 0.62, 0.62), warm="#FFF0D0" if DAY else "#9098E8", bright=1.05 if DAY else 0.45, cool="#98A8D8" if DAY else "#5050A0", dim=0.62)
LAMPS = [] if DAY else [((-2.4, 4.6, 3.4), "#FFB868", 3.6)]
SKY_ = fade([(0, "#F4E4C8"), (1, "#C8D8E0")]) if DAY else fade([(0, "#3A3466"), (1, "#1A1A40")])


def parts(x, y, z):
    yield (y - ground_(x, z)) * 0.7, BEDDING
    yield z + 2.6, WALL
    s = np.min([stick(x, y, z, (WX + a * 1.15, 0.05, -0.62), (WX, WY, -0.62), 0.085) for a in (-1, 1)] + [stick(x, y, z, (WX - 1.35, 0.10, -0.62), (WX + 1.35, 0.10, -0.62), 0.10)], 0)
    yield s, STAND
    X, Z = spin(x + 2.75, z + 1.2, 18)
    h = np.maximum(box(X, y - 0.75, Z, 0.95, 0.80, 0.75, 0.03), -np.maximum(np.hypot(X - 0.05, y - 0.62) - 0.42, 0.3 - Z))
    yield h, HOUSE
    yield np.maximum(np.abs(np.abs(X) * 0.62 + (y - 2.12) * 0.80) - 0.07, np.maximum(np.abs(X) - 1.25, np.abs(Z) - 0.92)) * 0.9, ROOFM
    yield box(X, y - 0.65, Z - 0.10, 0.6, 0.6, 0.02), DARK
    r = np.hypot(x - 1.65, z - 2.35)
    yield np.maximum(np.abs(r - np.interp(y, [0.05, 0.45], [0.46, 0.56])) - 0.05, np.abs(y - 0.26) - 0.22) * 0.85, BOWLM
    i = np.min([ball(*(lambda q: (q[0], y - 0.42 - 0.05 * ((k * 5) % 3), q[1]))(spin(x - 1.65 - 0.36 * math.cos(k * 2.4) * math.sqrt(k / 14), z - 2.35 - 0.36 * math.sin(k * 2.4) * math.sqrt(k / 14), k * 50)), 0.115, 0.05, 0.065) for k in range(14)] + [ball(*(lambda q: (q[0], y - 0.17, q[1]))(spin(x - u, z - w, t)), 0.115, 0.05, 0.065) for u, w, t in ((0.75, 2.9, 30), (0.45, 3.2, 100), (1.0, 3.35, 160), (-0.4, 3.0, 70))], 0)
    yield i, SEED
    b = np.hypot(x - 3.0, z + 1.2)
    yield np.minimum(np.maximum(b - 0.34, np.abs(y - 3.0) - 0.75), np.maximum(b - 0.38, np.abs(y - 2.20) - 0.12)), BOTTLE
    yield stick(x, y, z, (3.0, 2.1, -1.2), (2.62, 1.45, -0.9), 0.05), METAL
    p, q = spin(x + 1.35, z - 2.75, -24)
    c = np.maximum(np.hypot(y - 0.24, q) - np.interp(p, [-0.62, -0.55, 0.45, 0.52], [0.02, 0.05, 0.17, 0.10]), np.abs(p + 0.05) - 0.60) * 0.8
    yield c, CARROT
    yield np.min([stick(p, y, q, (0.48, 0.24, 0), (1.0, 0.42 + 0.10 * a, 0.20 * a), 0.09, 0.05) for a in (-1, 0, 1)], 0), GREENM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0D8A4", "#8CCFC4", "#E8705A", "#F0B85A", "#D8604A", "#2A1C1C", "#5A9AC8", "#3A3238", "#D8ECF8", "#8AC0E8", "#C8CCD8", "#F88A30", "#78D050", "#FFFFFF")])[m].copy()
    g = m == BEDDING
    k = chance(np.floor(x * 13 + 3 * np.floor(z * 9)), np.floor(z * 9))
    base = np.where(g[:, None], np.stack([rgb("#F8E8C0"), rgb("#E8C88A"), rgb("#DCB87C")])[(k * 2.99).astype(int)] * (0.88 + 0.2 * rough(x * 3, z * 3))[:, None], base)
    w = m == WALL
    a, b = np.modf(np.abs(x * 0.9 + 40 + 0.5 * (np.floor(y * 0.9 + 20) % 2)))[0] - 0.5, np.modf(np.abs(y * 0.9 + 20))[0] - 0.5
    base = np.where((w & (np.abs(a) + np.abs(b) < 0.12))[:, None], rgb("#A8E0D4"), base)
    if not DAY:
        base = np.where((m == WALL)[:, None], base * V(0.26, 0.28, 0.44), base)
    h = m == HOUSE
    base = np.where(h[:, None], base * (planks(y, x + z, 0.32, 6.0) * grain(p, 0.4))[:, None], base)
    r = m == ROOFM
    base = np.where(r[:, None], base * (0.80 + 0.35 * chance(np.floor(z * 4 + 20), np.floor((x + y) * 3 + 20)))[:, None], base)
    s = m == SEED
    base = np.where((s & (np.modf(np.abs(z * 22 + x * 9 + 40))[0] < 0.42))[:, None], rgb("#F0E8D8"), base)
    c = m == CARROT
    base = np.where((c & (chance(np.floor((x + z) * 9)) < 0.25))[:, None], base * 0.75, base)
    o = m == BOTTLE
    base = np.where((o & (y < 3.25) & (y > 2.33))[:, None], rgb("#7AB8EC"), np.where((o & (y <= 2.33))[:, None], rgb("#E8705A"), base))
    bo = m == BOWLM
    base = np.where((bo & (np.abs(y - 0.28) < 0.045))[:, None], rgb("#F4F0E4"), base)
    return dict(base=base, gloss=np.where((m == STAND) | bo | o | (m == METAL), 0.5, 0.05))


pic, cover, _ = shot.take(Scene(parts, surface, [((-6.4, -0.02, -2.65), (6.4, 6.4, 6.0))], SKY_, lamps=LAMPS, **SUN_))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 66)
C = shot.cell
# ---- the wheel by itself, seen from the front: a rim, steps, spokes. It turns.
SC = 44 * 13 / 13
R_ = round(WR * SC)
w = 2 * R_ + 6
yy, xx = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
q, a = np.hypot(xx, yy), np.arctan2(yy, xx)
rim = (q < R_ + 2) & (q > R_ - 5)
inner = (q < R_ - 5) & (q > R_ - 11)
st = np.abs(np.modf(np.abs(a / 6.28319 * 32 + 64))[0] - 0.5) < 0.2
sp = (np.abs(np.modf(np.abs(a / 6.28319 * 8 + 16))[0] - 0.5) * 6.28319 / 8 * q < 1.7) & (q < R_ - 8)
hub = q < 7
dots = (np.abs(q - R_ * 0.5) < 2.4) & (np.abs(np.modf(np.abs(a / 6.28319 * 8 + 16.5))[0] - 0.5) * 6.28319 / 8 * q < 2.4)
col = np.zeros((*q.shape, 3), F)
lit = 1.0 if DAY else 0.62
for on_, cc in ((inner & st, "#D8A030"), (inner & ~st, "#F8CC58"), (sp, "#F0B83A"), (dots, "#E8705A"), (rim, "#F8C848"), ((np.abs(q - R_ + 1.5) < 1.2), "#FFE8A0"), (hub, "#E8705A"), (q < 3, "#FFE8A0")):
    col[on_] = rgb(cc) * lit * (V(1, 1, 1) if DAY else V(1.0, 0.86, 0.90))
on = rim | inner | sp | hub | dots
mm = on.reshape(w, 3, w, 3).mean((1, 3))
WHEEL = (np.clip((col * on[..., None]).reshape(w, 3, w, 3, 3).mean((1, 3)) / np.maximum(mm, 1e-3)[..., None], 0, 1) ** (1 / 2.2), mm > 0.5)
ws = Sheet([WHEEL], 14)
kit.OWN.update(ws.ink.values())
# ---- the hamster, four steps and one that sits still and looks surprised
FUR, EARM, EYE_, NOSE_, PAWM, CHEEK = range(6)


def pet(k):
    t = 6.28319 * (k or 0) / 4
    run = k is not None
    bob = 0.03 * math.sin(2 * t) if run else 0.0
    def q(x, y, z):
        y = y - bob
        b = ball(x + 0.08, y - 0.56, z, 0.58, 0.50, 0.46)
        b = melt(b, ball(x - 0.42, y - 0.70, z, 0.45, 0.42, 0.42), 0.12)
        b = melt(b, ball(x - 0.74, y - 0.57, z, 0.17, 0.15, 0.22), 0.09)
        b = np.minimum(b, ball(x + 0.70, y - 0.52, z, 0.10, 0.07, 0.07))
        yield b, FUR
        yield ball(x - 0.24, y - 1.08, np.abs(z) - 0.24, 0.135, 0.165, 0.06), EARM
        yield ball(x - 0.62, y - 0.78, np.abs(z) - 0.31, 0.080 if run else 0.105), EYE_
        yield ball(x - 0.91, y - 0.60, z, 0.050), NOSE_
        ph = [(0.42, 0.20, 0.0), (0.42, -0.20, 2.2), (-0.38, 0.24, 3.1), (-0.38, -0.24, 5.0)]
        l = [ball(x - u - (0.24 * math.cos(t + p_) if run else 0.05), y - 0.09 - (0.12 * max(0, math.sin(t + p_)) if run else 0) + bob, z - w_, 0.15, 0.075, 0.09) for u, w_, p_ in ph]
        yield np.min(l, 0), PAWM
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8A050", "#F0A8A0", "#1A1418", "#E87888", "#F8B8B0", "#FFFFFF")])[m].copy()
        r = m == FUR
        hair = rough(x * 12, y * 12, z * 12, 3)
        c = mix(rgb("#C87A30"), rgb("#F8C880"), np.clip(hair * 1.5 - 0.3, 0, 1))
        belly = (y < 0.40 + 0.06 * hair) | (np.hypot(x - 0.72, y - 0.52) < 0.20)
        stripe = (np.abs(z) < 0.10) & (x < 0.35)
        c = np.where(stripe[:, None], rgb("#8A4A20"), c)
        base = np.where(r[:, None], np.where(belly[:, None], rgb("#FFF2DC") * (1.15 + 0.2 * hair)[:, None], c), base)
        base = np.where(((m == EYE_) & (np.hypot(x - 0.645, y - bob - 0.815) < 0.032))[:, None], rgb("#FFFFFF"), base)
        lift = (r & belly)[:, None] * rgb("#FFE4C4") * (0.52 if DAY else 0.16)
        return dict(base=base, emit=lift * np.ones((len(x), 1)), gloss=np.where((m == EYE_) | (m == NOSE_), 0.6, 0.05), thin=(m == EARM) * 0.3)
    return Scene(q, f, [((-0.95, -0.05, -0.55), (1.0, 1.2, 0.55))], SKY_, lamps=[] if DAY else [((-1.6, 2.6, 3.0), "#FFB868", 3.6)], **SUN_)


ps = Shot(shot.at, (0, 1.0, 13), 0, 44 * 1.18 / 0.8, 74, 4, wide=116, cell=C * 0.8)
PETS = [ps.take(pet(k)) for k in (0, 1, 2, 3, None)]
PETS = [(a_, b_ > 0.5) for a_, b_, _ in PETS]
sheet = Sheet([(pic, mask), *PETS, *PETS], 88, (wall_,))
kit.OWN.update(sheet.ink.values())
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
cx, cy = (round(v, 1) for v in shot.spot(WX, WY, WZ))
STOP, GO = 0.70, 0.86                                            # it stops, goes around once with the wheel, and runs on
layers.append(lone(ws.rows(*WHEEL), ws.ink, C, 0.4, shot.at, (cx, cy), (0.5, 0.5), moves=[move("turn", 3, 0, 360, ease="line")]))
r = (R_ - 13) * C - 27
keys = [(STOP + (GO - STOP) * i / 24, 360 * i / 24) for i in range(25)]
s0 = lambda t: 0.5 - 0.5 * math.cos(math.pi * t)
arc = [(t, 360 * s0(d / 360)) for t, d in keys]
go = [move("x", L, (0, 0), *[(t, -r * math.sin(math.radians(d))) for t, d in arc], (1, 0), ease="line"),
      move("y", L, (0, r), *[(t, r * math.cos(math.radians(d))) for t, d in arc], (1, r), ease="line"),
      move("turn", L, (0, 0), *arc, (1, 360), ease="line")]
box_ = [min(np.where(b_.any(0))[0].min() for _, b_ in PETS), max(np.where(b_.any(0))[0].max() for _, b_ in PETS) + 1, min(np.where(b_.any(1))[0].min() for _, b_ in PETS), max(np.where(b_.any(1))[0].max() for _, b_ in PETS) + 1]
cut = lambda rows: [q_[box_[0]:box_[1]] for q_ in rows[box_[2]:box_[3]]]
RUNS = [cut(sheet.rows(a_, b_)) for a_, b_ in PETS]
CC = C * 0.8
for k in range(4):                                               # the steps, only while it runs
    on_ = [(0, 0), *[p for n_ in range(48) for p in (((n_ + k / 4) / 48, 1), ((n_ + (k + 1) / 4) / 48, 0))]]
    keep = [(0.0, 1.0 if k == 0 else 0.0)]
    for t, v in on_[1:]:
        t = round(t, 4)
        if t <= keep[-1][0]:
            keep[-1] = (keep[-1][0], v)
            continue
        if STOP - 0.001 < t < GO:
            v = 0
        keep.append((t, v))
    keep = [keep[0]] + [q_ for p_, q_ in zip(keep, keep[1:]) if q_[1] != p_[1]]
    keep = keep if keep[-1][0] == 1 else keep + [(1.0, keep[0][1])]
    layers.append(pixels(RUNS[k], sheet.ink, CC, 0.45, shot.at, (cx, cy), moves=[*go, move("alpha", L, *keep, ease="step")]))
layers.append(pixels(RUNS[4], sheet.ink, CC, 0.45, shot.at, (cx, cy), moves=[*go, move("alpha", L, (0, 0), (STOP, 1), (GO, 0), (1, 0), ease="step")]))
for l_ in layers[-5:]:                                           # only the colors that it has
    used = set("".join(l_["rows"]))
    l_["colors"] = {k_: v_ for k_, v_ in l_["colors"].items() if k_ in used}
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=3)
