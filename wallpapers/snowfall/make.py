"""Writes live.json: Snow on gray: flakes and real six-armed crystals, no two the same, come down over a quiet field and a few bare trees. Run it after changing anything here, then tools/build.py."""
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

from paint import stick
SKY_ = fade([(0, "#8A9099"), (1, "#5C6169")]) if DAY else fade([(0, "#4A4F5C"), (1, "#23262F")])
AT = (0.5, 0.84)
shot = Shot(AT, (0, 2.0, 15), 0, 28, 150, 92, wide=480)
C = shot.cell
SNOWM, WOODM, FENCE, NEEDLE, TRUNK = range(5)
BARE = [Tree(-4.3, -2.6, 1.30, 3, "round", "winter", ground=0.10), Tree(5.4, -5.0, 1.15, 9, "round", "winter", ground=0.10)]
FIRS = [Tree(x, z, s, i, "fir", "winter", ground=0.10) for i, (x, z, s) in enumerate(((3.7, -7.5, 1.0), (7.4, -7.0, 1.25), (-8.0, -6.0, 1.3), (-6.4, -8.0, 1.1), (9.6, -5.6, 1.35), (-10.6, -5.0, 1.3), (12.4, -7.0, 1.4)))]


def ground(x, z):
    return 0.42 * np.sin(x * 0.33 + 0.9) * np.sin(z * 0.30 + 0.4) + 0.16 * np.sin(x * 0.75 - z * 0.45 + 2) + 0.05 * rough(x * 0.9, z * 0.9, 0.0, 3)


def parts(x, y, z):
    yield (y - ground(x, z)) * 0.75, SNOWM
    yield together_trees(BARE, "wood", x, y, z), WOODM
    yield together_trees(FIRS, "leaf", x, y, z), NEEDLE
    yield together_trees(FIRS, "wood", x, y, z), TRUNK
    # an old fence runs over the field
    u, w = spin(x - 1.6, z + 0.6, -14)
    k = np.clip(np.round(u / 1.25), -9, 9)
    le = 0.06 * np.sin(k * 5.1)
    g = ground(x, z)
    f = box(u - k * 1.25 - le * (y - g), y - g - 0.40, w, 0.065, 0.55, 0.055)
    f = np.minimum(f, np.maximum(np.hypot(np.abs(y - g - 0.52 - 0.02 * np.sin(u * 3)) - 0.20, w - 0.06) - 0.035, np.abs(u) - 11))
    yield f * 0.8, FENCE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E6E9EE", "#4C4A50", "#5C585C", "#5A6468", "#48464C")])[m].copy()
    k = rough(x * 5, y * 5, z * 5, 2)
    t = m == SNOWM
    base[t] *= (0.88 + 0.16 * rough(x * 1.6, z * 3.0, 0.0, 3))[t][:, None]
    sp_ = t & (chance(np.floor(x * 20), np.floor(z * 12)) > 0.985)
    base[sp_] = 1.0
    t = m == NEEDLE
    base[t] = base[t] * (0.7 + 0.6 * k[t])[:, None]
    sn = ((m == NEEDLE) & (n[:, 1] > 0.05) & (k > 0.32)) | ((m == FENCE) & (n[:, 1] > 0.5)) | ((m == WOODM) & (n[:, 1] > 0.45))
    base[sn] = rgb("#EEF1F5")
    t = (m == WOODM) & ~sn
    base[t] = base[t] * (0.7 + 0.6 * rough(x * 14, y * 4, z * 14, 2)[t])[:, None]
    return dict(base=base, gloss=np.full(len(x), 0.03, F))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((3.0, 9.0, 30), (0.0, 5.0, 16))):
        e = h + a * (rough(x / w + 3.1 * k + 1, k * 5.0, 0.0, 4) - 0.25)
        if k:
            e = e + 1.3 * chance(np.floor(x * 1.1)) - 1.2 * np.abs(np.modf(np.abs(x * 1.1) + 90)[0] - 0.5)
        t = rough(x * 0.5, y * 0.8, k, 3)
        c = (("#868C96", "#9298A2"), ("#7A808A", "#8E949E"))[k] if DAY else (("#3E434E", "#484D59"), ("#343843", "#424752"))[k]
        out.append((far(mix(rgb(c[0]), rgb(c[1]), np.clip(t * 1.6 - 0.3, 0, 1))), ok & (y < e)))
    return layer(out)


LIGHT = dict(sun=(-0.50, 0.55, 0.60), warm="#FFFFFF" if DAY else "#C0C8E0", bright=0.55 if DAY else 0.26, cool="#D0D4DC" if DAY else "#7880A0", dim=0.66 if DAY else 0.44)
pic, cover, _ = shot.take(Scene(parts, surface, [((-14.5, -1.0, -10), (14.5, 1.2, 9.2)), ((-13, 0.8, -9.6), (14.5, 5.8, -0.6))], SKY_, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 60)
kit.OWN.update(sheet.ink.values())


# ---- the crystals: six equal arms with side needles, plates and points; made by chance, like real ones
def crystal(seed, size):
    r = np.random.RandomState(seed)
    m = 2 * size + 1
    yy, xx = np.mgrid[0:m * 4, 0:m * 4].astype(F)
    xx, yy = (xx + 0.5) / 4 - m / 2, (yy + 0.5) / 4 - m / 2
    q, a = np.hypot(xx, yy), np.arctan2(yy, xx) + r.uniform(0, 1)
    b = np.abs((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)
    u, v = q * np.cos(b), q * np.sin(b)
    t = max(size / 11, 0.62)
    on = (v < t * 0.75) & (u < size * 0.97)
    core = np.abs(u - size * r.uniform(0.20, 0.32)) < t * 0.6
    on |= core
    for i in range(r.randint(2, 5)):
        s = size * r.uniform(0.32, 0.86)
        l = (size * 1.05 - s) * r.uniform(0.40, 0.72)
        e, f = (u - s) * 0.5 + v * 0.866, np.abs((u - s) * 0.866 - v * 0.5)
        on |= (f < t * 0.55) & (e > 0) & (e < l)
    if r.rand() < 0.5:
        on |= (np.maximum(u - size * 0.90, 0) ** 2 + v * v) ** 0.5 < t * 1.3 * (u > size * 0.8)
    full = (u < size * r.uniform(0.12, 0.22))
    k = on.reshape(m, 4, m, 4).mean((1, 3))
    z = (full & ~core).reshape(m, 4, m, 4).mean((1, 3))
    return ["".join("a" if k[j, i] > 0.52 else "b" if k[j, i] > 0.22 else "c" if z[j, i] > 0.4 else "." for i in range(m)) for j in range(m)]


F1, F2, F3 = (("#FFFFFF", "#D2D7DF", "#B4BAC4"), ("#D4D8DF", "#AEB4BE", "#9AA0AA"), ("#A2A8B2", "#8D939D", "#868C96")) if DAY else (("#D8DEEC", "#9AA2B8", "#6E7690"), ("#8E96AC", "#6C7488", "#585F72"), ("#5E6576", "#4C5262", "#464C5A"))
kit.OWN.update([*F1, *F2, *F3])
def soft(c, n):
    rows = {1: ["ab", "bb"], 2: [".a.", "aab", ".b."], 3: [".aa.", "aaab", "aaab", ".bb."], 4: [".aaa.", "aaaab", "aaaab", "aaabb", ".bbb."]}[n]
    return {"rows": rows, "colors": {"a": c[0], "b": c[1]}}
def snow(seed, count, cell, speed, sway, swing, sprites_, depth):
    return {"kind": "fall", "depth": depth, "seed": seed, "count": count, "cell": round(cell, 3), "speed": speed, "sway": sway, "swing": swing, "snap": True, "sprites": sprites_}
cry = lambda s, k, c: {"rows": crystal(s, k), "colors": dict(zip("abc", c))}
layers = [snow(3, 95, C, [12, 18], [2, 6], [7, 12], [soft(F3, 1), soft(F3, 2)], 0.1),
          *shot.cut(sheet, sheet.rows(pic, mask), 0.3),
          snow(11, 54, C, [22, 32], [4, 10], [6, 10], [soft(F2, 2), soft(F2, 3)], 0.4)]
# each crystal falls for itself and turns slowly; it comes from above the picture and lands below it
r_ = np.random.RandomState(9)
def flakes(count, sizes, T_, depth, inks, alpha):
    out = []
    for i in range(count):
        x = -400 + 800 * (i * 0.618 % 1) + r_.uniform(-16, 16)
        ph, s = round((i + 0.6 * r_.rand()) / count, 3), sizes[i % len(sizes)]
        sw = round(r_.uniform(7, 16), 1)
        out.append(pixels(crystal(20 + i + 50 * len(sizes), s), dict(zip("abc", inks)), C, depth, AT, (round(x, 1), 0), alpha=alpha, moves=[move("y", T_, -760, 250, phase=ph, ease="line"), move("x", (6, 8)[i % 2], -sw, sw, -sw, phase=round(r_.rand(), 2)), move("turn", 24, 0, 360 if i % 2 else -360, phase=round(r_.rand(), 2), ease="line")]))
    return out
layers += flakes(13, (4, 5, 6), 24, 0.5, F2, 0.9) + flakes(15, (7, 9, 8), 24, 0.75, F1, 1) + flakes(9, (13, 17, 15, 19), 12, 0.95, F1, 1)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#4B4F57", "#5F646C", "#7E848D"] if DAY else ["#1C1F27", "#2A2D37", "#434854"]
kit.OWN.update(GR)
layers.insert(2, shot.under(low))
write(__file__, layers, GR, [0, 0.45, 0.78], L, fps=24, still=7, calm=(GR[0], 0.30, 0.10, 0.75))
