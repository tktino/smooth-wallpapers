"""Writes live.json: Water falls over two steps of dark rock into a green pool; ferns and moss drip, mist floats and a pair of parrots flies by. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

SKY_ = fade([(0, "#E4F4E4"), (0.4, "#B4DCE4"), (1, "#6AB0D4")]) if DAY else fade([(0, "#3A6A8A"), (0.4, "#204070"), (1, "#0A183E")])
AT = (0.5, 0.745)
shot = Shot(AT, (0, 3.0, 19), 0, 19.5, 190, 124, wide=440)
C = shot.cell
ROCK, FALL, GRASSM, LEAFM, FERNM, TRUNKM, BLOOMM, LILY, VINE = range(9)
r_ = np.random.RandomState(4)


def lip(x):
    return 6.9 + 0.25 * np.sin(x * 1.1) + 0.5 * np.clip(np.abs(x) - 1.6, 0, 9) ** 0.8


def rocky(x, y, z):
    """Stone in layers, broken into blocks."""
    k = np.floor(y / 0.85 + 0.35 * rough(x * 0.35, z * 0.35, 0.0, 2) * 2)
    b = chance(np.floor(x / 1.15 + 0.5 * (k % 2)), k)
    return 0.34 * b + 0.30 * (rough(x * 1.1, y * 1.6, z * 1.1, 4) - 0.5)


def parts(x, y, z):
    ax = np.abs(x)
    ro = rocky(x, y, z)
    # the upper wall behind, the ledge half way down, and rocks that close the pool on both sides
    up = np.maximum(z + 3.2 - 0.5 * np.clip(ax - 2.0, 0, 2.2) * 1.0 - ro, y - lip(x))
    mid = np.maximum(z + 1.5 - 0.42 * np.clip(ax - 2.4, 0, 3.0) - ro, y - 3.05 - 0.30 * ro - 0.10 * np.clip(ax - 2, 0, 9))
    si = np.maximum(-(ax - 4.0 - 0.30 * z - 0.6 * np.sin(z * 0.6 + np.sign(x))) - ro * 1.6, y - 1.3 - 0.45 * np.clip(ax - 4.5, 0, 9) - 0.8 * ro + 0.10 * np.clip(z, 0, 9)) * 0.8
    st = np.min([ball(x - u, y - v, z - w, a, a * 0.7, a * 0.9) for u, v, w, a in ((-2.9, 0.1, 2.2, 0.75), (-2.1, -0.05, 3.1, 0.45), (3.1, 0.1, 1.6, 0.8), (2.5, -0.05, 2.9, 0.40), (-1.75, 0.0, 0.6, 0.45), (1.8, 0.0, 0.5, 0.5), (3.6, 0.0, 5.2, 0.6), (-3.9, 0.0, 5.8, 0.7))], 0) - ro * 0.6
    d = np.min([up, mid, si, st], 0)
    # two dry stones part the lower fall
    yield d * 0.7, ROCK
    f1 = np.maximum(np.maximum(np.abs(x + 0.05 * np.sin(y * 1.4)) - 1.05 - 0.10 * np.clip(6.9 - y, 0, 4), np.abs(z + 2.42 - 0.03 * (6.9 - y) - 0.08 * np.sin(x * 5)) - 0.14), np.maximum(2.95 - y, y - 6.98))
    f1 = np.minimum(f1, np.maximum(np.maximum(np.abs(x) - 1.05, np.abs(y - 6.93) - 0.10), np.maximum(z + 2.5, -z - 6.0)))
    f2 = np.maximum(np.maximum(np.abs(x - 0.05 * np.sin(y * 2.0)) - 1.72 - 0.10 * np.clip(3.2 - y, 0, 4), np.abs(z + 0.74 - 0.04 * (3.2 - y) - 0.10 * np.sin(x * 3.5)) - 0.16), np.maximum(-0.3 - y, y - 3.18))
    f2 = np.minimum(f2, np.maximum(np.maximum(np.abs(x) - 1.70, np.abs(y - 3.14) - 0.08), np.maximum(z + 0.8, -z - 2.8)))
    yield np.minimum(f1, f2) * 0.8, FALL
    # green on top of everything flat, with drooping vines
    gr = np.min([np.maximum(np.maximum(up - 0.20, lip(x) - 0.22 - 0.25 * ro - y), 1.25 - ax), np.maximum(np.maximum(mid - 0.14, 2.90 - y), 2.05 - ax), si - 0.12 + 0.35 * (y < 0.9)], 0)
    yield (gr - 0.10 * rough(x * 3, y * 3, z * 3, 2)) * 0.6, GRASSM
    q = np.modf(np.abs(x * 1.9) + 40)[0] - 0.5
    i = np.floor(np.abs(x * 1.9) + 40) + 100 * (x > 0)
    l = 0.6 + 2.2 * chance(i, 3.0) * (chance(i, 5.0) > 0.35)
    vi = np.maximum(np.maximum(np.abs(q) * 0.5 - 0.035 - 0.055 * np.abs(np.sin(y * 9 + i)), np.abs(z + 3.2 - 0.5 * np.clip(ax - 2.0, 0, 2.2) - 0.42) - 0.05), np.maximum(y - lip(x) - 0.05, np.maximum(lip(x) - l - y, 1.5 - ax)))
    yield vi * 0.7, VINE
    # trees that lean in from both sides
    t = np.min([stick(x, y, z, (-6.6, 1.5, 0.2), (-5.2, 5.6, 0.6), 0.32, 0.20), stick(x, y, z, (-5.2, 5.6, 0.6), (-3.8, 7.4, 0.8), 0.20, 0.10), stick(x, y, z, (6.8, 1.2, 0.6), (5.6, 5.0, 0.8), 0.34, 0.20), stick(x, y, z, (5.6, 5.0, 0.8), (4.3, 6.9, 0.9), 0.20, 0.10)], 0)
    yield t + 0.03 * np.sin(y * 9), TRUNKM
    le = None
    for u, v, w, a in CROWN:
        e = ball(x - u, y - v, z - w, a, a * 0.62, a * 0.8)
        le = e if le is None else np.minimum(le, e)
    yield (le + 0.34 * (rough(x * 2.6, y * 2.6, z * 2.6, 3) - 0.45)) * 0.7, LEAFM
    f = None
    for u, v, w, s, seed in FERNS:
        fr = np.sqrt((x - u) ** 2 + (y - v - 0.3) ** 2 + (z - w) ** 2) - 1.15 * s
        e = np.where(fr > 0.3, fr, 9.0).astype(F)
        nr = fr <= 0.3
        if nr.any():
            e[nr] = leaves((x[nr] - u) / s, (y[nr] - v) / s, (z[nr] - w) / s, (0, 0, 0), 9, 1.0, 0.15, up=0.8, fall=0.8, seed=seed) * s
        f = e if f is None else np.minimum(f, e)
    yield f, FERNM
    yield np.min([np.maximum(np.hypot(x - u, z - w) - a, np.abs(y - 0.02) - 0.03) for u, w, a in ((-1.9, 5.2, 0.42), (-1.1, 6.2, 0.34), (2.2, 6.4, 0.46), (1.4, 7.4, 0.36), (-3.0, 7.2, 0.40), (3.1, 4.6, 0.32))], 0), LILY
    yield np.min([ball(x - u, y - v, z - w, 0.12) for u, v, w in FLOWERS], 0) + 0.02 * np.sin(x * 40) * np.sin(y * 40), BLOOMM


CROWN = [(-6.4, 6.6, 0.4, 1.5), (-5.0, 7.3, 0.6, 1.3), (-3.9, 7.9, 0.8, 1.0), (-7.6, 5.6, 0.9, 1.4), (-3.2, 7.3, 1.0, 0.7), (6.6, 6.2, 0.6, 1.5), (5.2, 6.9, 0.8, 1.2), (4.3, 7.4, 0.9, 0.9), (7.8, 5.2, 0.9, 1.4), (-9.4, 6.4, 0.0, 1.7), (9.6, 6.0, 0.0, 1.8), (-9, 3.9, 0.6, 1.3), (9.2, 3.6, 0.6, 1.3)]
FERNS = [(-4.1, 1.35, 1.9, 1.15, 1), (-3.4, 0.55, 3.2, 0.9, 2), (4.2, 1.3, 1.6, 1.2, 3), (3.8, 0.6, 3.4, 0.95, 4), (-2.6, 3.15, -1.0, 0.8, 5), (2.7, 3.2, -1.0, 0.85, 6), (-5.2, 1.4, 4.2, 1.2, 7), (5.4, 1.3, 4.4, 1.2, 8), (-3.3, 3.3, -0.6, 0.7, 9), (3.6, 3.4, -0.5, 0.8, 10), (-7.2, 1.5, 3.6, 1.3, 11), (7.4, 1.5, 3.4, 1.3, 12)]
FLOWERS = [(-3.6, 1.55, 2.5), (-3.2, 1.05, 3.0), (3.7, 1.5, 2.3), (4.3, 1.75, 2.6), (-4.5, 1.7, 2.9), (-2.75, 3.6, -0.7), (3.0, 3.65, -0.7), (4.9, 1.4, 4.0), (-4.7, 1.45, 4.4)]


def surface(p, n, m, mark=False):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A7480", "#C8F0F4", "#6AA04A", "#4A8A44", "#5AA84A", "#5A4438", "#F0608A", "#78B858", "#5A9848")])[m].copy()
    emit = np.zeros_like(base)
    k = rough(x * 1.6, y * 2.2, z * 1.6, 4)
    t = m == ROCK
    c = mix(rgb("#4E5868"), rgb("#97A0A4"), np.clip(k * 1.7 - 0.35, 0, 1))
    r = np.modf(np.abs(y / 0.85 + 0.7 * rough(x * 0.35, z * 0.35, 0.0, 2)) + 20)[0] < 0.07
    c = np.where(r[:, None], c * 0.62, c)
    wetr = np.clip(1.6 - np.abs(np.abs(x) - 1.4) * 0.9, 0, 1) * (z < 1.5)
    c = c * (1 - 0.30 * wetr)[:, None]
    mo = (rough(x * 1.3 + 9, y * 1.3, z * 1.3, 3) + 0.28 * n[:, 1]) > 0.66
    c = np.where(mo[:, None], mix(rgb("#4A7A3A"), rgb("#8AB850"), rough(x * 7, y * 7, z * 7, 2)), c)
    base[t] = c[t]
    t = m == FALL
    s = rough(x * 5.5, y * 0.35, 0.0, 3)
    c = np.where((s > 0.60)[:, None], rgb("#F4FFFF"), np.where((s < 0.42)[:, None], rgb("#78B8D0"), rgb("#B0E0EC")))
    base[t] = c[t]
    emit[t] = c[t] * (0.55 if DAY else 0.30)
    for q, a, b in ((GRASSM, "#4E8A3C", "#A0CC5A"), (LEAFM, "#2E6A38", "#8AC45A"), (FERNM, "#3A8A42", "#9ADA62"), (VINE, "#3A7A38", "#82BC52")):
        t = m == q
        base[t] = mix(rgb(a), rgb(b), np.clip(0.55 * rough(x * 6, y * 6, z * 6, 2) + 0.55 * chance(np.floor(x * 9), np.floor(y * 9), np.floor(z * 9)) - 0.05, 0, 1))[t]
    t = m == BLOOMM
    base[t] = np.stack([rgb(v) for v in ("#F0608A", "#FFB040", "#F8F0FF")])[(np.floor(np.abs(x[t]) * 1.7) % 3).astype(int)]
    if mark:
        emit[m == FALL] = np.array([9.0, 0, 9.0], F)
    return dict(base=base, emit=emit, gloss=np.where(m == ROCK, 0.18, 0.05), thin=np.where((m == LEAFM) | (m == FERNM) | (m == VINE), 0.45, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    pal = [("#98C8C8", "#B4DCD0"), ("#6AA898", "#8CC4A0")] if DAY else [("#24487A", "#305888"), ("#183A5C", "#22506C")]
    for k, (h, a, w) in enumerate(((26.0, 12.0, 16), (18.0, 9.0, 9))):
        e = h + a * (rough(x / w + 3.1 * k + 2, k * 5.0, 0.0, 4) - 0.3) + 1.6 * chance(np.floor(x * 0.7), k) - 1.5 * np.abs(np.modf(np.abs(x * 0.7) + 90)[0] - 0.5)
        t = rough(x * 0.6, y * 0.6, k, 3)
        out.append((far(mix(rgb(pal[k][0]), rgb(pal[k][1]), np.clip(t * 1.8 - 0.4, 0, 1))), ok & (y < e) & (y > 0)))
    return layer(out)


LIGHT = dict(sun=(-0.35, 0.75, 0.62), warm="#FFF4DC" if DAY else "#A8C8FF", bright=1.08 if DAY else 0.48, cool="#A0CCE0" if DAY else "#3A64B8", dim=0.74 if DAY else 0.56)
BOX = [((-13.5, -0.8, -6.5), (13.5, 10.4, 9.5))]
KW = dict(water=0.0, ripple=0.8, deep="#3A9A98" if DAY else "#103A60", **LIGHT)
pic, cover, wet = shot.take(Scene(parts, surface, BOX, SKY_, **KW), far_back)
mask = cover > 0.5
q2, _, _ = shot.take(Scene(parts, lambda p, n, m: surface(p, n, m, True), BOX, SKY_, **KW), far_back, 1)
fall = (q2[..., 0] > 0.8) & (q2[..., 2] > 0.8) & (q2[..., 1] < 0.86) & (np.abs(q2 - pic).max(-1) > 0.05) & (wet < 0.3)
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(70, 8, 0.30)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# ---- the water itself: eight pictures of streaks that slide down exactly one round
N = 8
ys, xs = np.where(fall & (np.abs(np.mgrid[0:pic.shape[0], 0:pic.shape[1]][1] - 220) < 66))
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
part = fall[y0:y1, x0:x1]
yy, xx = np.mgrid[0:part.shape[0], 0:part.shape[1]].astype(F)
WC = ("#FFFFFF", "#DCF6FA", "#8CC8DC") if DAY else ("#C8E0FF", "#88B0E8", "#3A68A8")
kit.OWN.update(WC)
r = np.random.RandomState(9)
R_ = 40                                                          # rows in one round
bits = np.zeros((R_, part.shape[1]), int)
for i in range(part.shape[1]):
    for c, much, lo, hi in ((1, 0.8, 8, 17), (3, 0.9, 9, 18)):
        for _ in range(r.poisson(much)):
            a, l = r.randint(0, R_), r.randint(lo, hi)
            w = r.randint(1, 3)
            bits[(a + np.arange(l)) % R_, i:i + w] = np.array(c)
for q in range(N):
    sh = (yy.astype(int) - q * R_ // N) % R_
    b = bits[sh, xx.astype(int)] * part
    layers.append(pixels(["".join(".abc"[v] for v in row) for row in b], dict(zip("abc", WC)), C, 0.32, AT, (round((x0 - shot.wide / 2) * C, 2), round((y0 - shot.up) * C, 2)), (0, 0), moves=[takes_turns(1.0, N, q)]))
# the leaves and stones in front stay in front: they were never part of the fall. Foam and mist at both feet
mc = "#FFFFFF" if DAY else "#A8C0F0"
kit.OWN.add(mc)
def cloud(place, wide, n, size, every, al, depth=0.45):
    a, b = shot.spot(*place)
    out = []
    for i in range(n):
        w, h = 22, 11
        rr = np.random.RandomState(i + int(size * 10))
        g = np.zeros((h, w))
        yq, xq = np.mgrid[0:h, 0:w]
        for _ in range(6):
            cx, cy, cr = rr.uniform(4, w - 4), rr.uniform(4, h - 3), rr.uniform(2.5, 5)
            g = np.maximum(g, 1 - np.hypot(xq - cx, (yq - cy) * 1.2) / cr)
        bay = np.tile(BAYER, (4, 6))[:h, :w] + 0.5
        rows = ["".join("x" if g[j, k] * 1.5 > bay[j, k] else "." for k in range(w)) for j in range(h)]
        ph = round((i * 0.618) % 1, 3)
        x = a + (i / max(n - 1, 1) - 0.5) * wide
        out.append(pixels(rows, {"x": mc}, C * size, depth, AT, (round(x, 1), round(b, 1)), moves=[move("y", every, 6, -20 * size, phase=ph, ease="line"), move("x", every, -5 if x < a else 5, 12 if x > a else -12, phase=ph, ease="line"), move("scale", every, 0.6, 1.35, phase=ph, ease="line"), move("alpha", every, (0, 0), (0.25, al), (0.6, al * 0.6), (1, 0), phase=ph)]))
    return out
layers += cloud((0, 0.3, -0.4), 128, 9, 1.35, 4, 0.9)
layers += cloud((0, 3.35, -2.3), 70, 5, 0.9, 3, 0.8, 0.33)
# rings run out over the pool
RG = ["".join("x" if abs(math.hypot((i - 14.5) / 14.6, (j - 3.5) / 3.8) - 0.93) < 0.075 else "." for i in range(30)) for j in range(8)]
a, b = shot.spot(0, 0, 0.3)
for i in range(4):
    layers.append(pixels(RG, {"x": mc}, C, 0.31, AT, (round(a, 1), round(b + 6, 1)), moves=[move("scale", 8, 2.2, 6.5, phase=i / 4, ease="line"), move("y", 8, 0, 44, phase=i / 4, ease="line"), move("alpha", 8, (0, 0), (0.12, 0.40), (0.75, 0.10), (1, 0), phase=i / 4)]))
for i in range(8):
    z = r.uniform(2.5, 7)
    a, b = shot.spot(r.uniform(-2.6, 2.6), 0, z)
    layers.append(pixels(["x" * int(r.randint(3, 9))], {"x": mc}, C, 0.32, AT, (round(a, 1), round(b, 1)), moves=[move("alpha", 4, 0, 0.8, 0, phase=round(r.rand(), 2)), move("x", 8, -5, 5, -5, phase=round(r.rand(), 2))]))
if DAY:                                                          # two parrots
    kit.OWN.update(["#E83A3A", "#3A7AE0", "#FFD040", "#F8F0E8", "#2A2430"])
    BIRD = [["......bb......", ".....bbb......", "....ybb.......", "....yyr..rrw..", "ttrrrrrrrrrwk.", "..ttrrrrrr.kk.", "......rr......"], ["..............", "..............", ".....bb..rrw..", "ttrryyyrrrrwk.", "..ttrrrrrr.kk.", "......rr......", ".............."], ["..............", "..............", ".........rrw..", "ttrrrrrrrrrwk.", "..ttrryyrr.kk.", ".....bbyy.....", "....bbb......."]]
    for i in range(2):
        for q in range(3):
            layers.append(pixels(BIRD[q], {"r": "#E83A3A", "b": "#3A7AE0", "y": "#FFD040", "w": "#F8F0E8", "k": "#2A2430", "t": "#3A7AE0"}, C * 1.1, 0.6, AT, (-i * 40, -i * 18), moves=[move("x", 24, -470, 510, phase=0.45, ease="line"), move("y", 24, (0, -70), (0.35, -110), (0.55, -150), (1, -215), phase=0.45), dict(played(0.75, [0, 1, 2, 1], q), phase=i * 0.4)]))
else:
    kit.OWN.update(["#D8FF9A", "#8AB040"])
    for i in range(9):
        layers.append(pixels([".x.", "xox", ".x."], {"x": "#8AB040", "o": "#D8FF9A"}, C * 0.8, 0.6, AT, (round(r.uniform(-160, 160), 1), round(r.uniform(-120, 90), 1)), moves=[move("x", 12, -14, 14, -14, phase=i * 0.31 % 1), move("y", 8, 8, -10, 8, phase=i * 0.53 % 1), move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.25, 1), (0.5, 0.2), (0.7, 0), (1, 0), phase=i * 0.41 % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#6AB0D4", "#98CCDC", "#C8E8E4"] if DAY else ["#0A183E", "#18305E", "#2C5880"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.25, 0.45], L, still=1.0)
