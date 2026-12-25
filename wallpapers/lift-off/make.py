"""Writes live.json: A rocket climbs above the clouds on a column of fire; the stars come out. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#9AD0F0"), (1, "#2A4AA0")]) if DAY else fade([(0, "#4A5AA8"), (1, "#0A1038")])
LIGHT = dict(sun=(-0.62, 0.52, 0.58), warm="#FFF6E0" if DAY else "#C0CCFF", bright=1.15 if DAY else 0.85, cool="#88B0E8" if DAY else "#4A58B0", dim=0.70)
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

AT, C = (0.5, 0.60), 5 / 3
shot = Shot(AT, (0, 1.2, 26), 0, 26, 92, 74, wide=88)
WHITE, RED, METAL, WINDOW, DARK, BOOST = range(6)


def parts(x, y, z):
    r, a = np.hypot(x, z), np.arctan2(z, x)
    yield turned(r, y, [(-1.55, 0.50), (-1.2, 0.56), (0.0, 0.60), (1.2, 0.56), (2.0, 0.44), (2.6, 0.26), (3.05, 0.06), (3.12, 0.0)]) * 0.9, WHITE
    yield np.maximum(r - 0.62, np.abs(np.abs(y + 0.35) - 0.75) - 0.045), METAL
    yield np.minimum(np.maximum(np.abs(np.hypot(x - 0.05, y - 1.05) - 0.215) - 0.05, np.abs(z - 0.56) - 0.10), np.maximum(np.abs(np.hypot(x - 0.05, y - 0.30) - 0.13) - 0.035, np.abs(z - 0.58) - 0.09)), METAL
    yield np.minimum(ball(x - 0.05, y - 1.05, z - 0.50, 0.20, 0.20, 0.14), ball(x - 0.05, y - 0.30, z - 0.55, 0.12, 0.12, 0.09)), WINDOW
    f = None
    for k in range(4):                                           # four swept fins
        b = math.radians(20 + 90 * k)
        A, B = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
        e = np.maximum(np.maximum(np.abs(B) - 0.05, 0.40 - A), np.maximum((A - 0.45) * 0.80 + (y + 0.55) * 0.60, -(y + 2.0) + 0.55 * (1.35 - A)))
        e = np.maximum(e, A - 1.32)
        f = e if f is None else np.minimum(f, e)
    yield f * 0.8, RED
    yield turned(r, y, [(-2.0, 0.40), (-1.75, 0.30), (-1.5, 0.24)]), DARK
    b = None
    for s in (-1, 1):
        q = np.hypot(x - s * 0.80, z - 0.10)
        b_ = turned(q, y, [(-1.75, 0.20), (-1.6, 0.23), (0.1, 0.23), (0.45, 0.15), (0.62, 0.02), (0.65, 0.0)])
        b = b_ if b is None else np.minimum(b, b_)
    yield b * 0.9, BOOST


def surface(p, n, m):
    x, y, z = p.T
    a = np.arctan2(z, x)
    base = np.stack([rgb(c) for c in ("#FFF8EE", "#F0503E", "#B8C0D0", "#6AD0F0", "#4A4C5E", "#F8B03A")])[m].copy()
    w = m == WHITE
    base = np.where((w & (y > 1.95))[:, None], rgb("#F0503E"), base)
    k = w & (np.abs(y + 0.35) < 0.70) & (np.modf(np.abs(a / 6.28319 * 8 + 16))[0] < 0.5) & (np.abs(y + 0.35) < 0.36)
    base = np.where((w & (y < -1.18))[:, None] | k[:, None], rgb("#2A5AB8"), base)
    seam = w & ((np.modf(np.abs(a / 6.28319 * 12 + 24))[0] < 0.035) | (np.abs(np.modf(np.abs(y * 1.6 + 20))[0] - 0.5) < 0.02))
    base = np.where(seam[:, None], base * 0.80, base)
    base = np.where(((m == BOOST) & (np.abs(y + 0.55) < 0.10))[:, None], rgb("#FFF8EE"), base)
    g = (m == WINDOW) & (n[:, 0] < -0.1) & (n[:, 1] > 0.2)
    return dict(base=np.where(g[:, None], rgb("#E8FAFF"), base), gloss=np.where(m == RED, 0.25, np.where((m == METAL) | (m == WINDOW), 0.6, 0.30)), emit=np.where((m == WINDOW)[:, None], rgb("#FFD070") * (0.0 if DAY else 1.4), np.where(((m == DARK) & (y < -1.8))[:, None], rgb("#FFB060"), 0.0)))


rk, cov, _ = shot.take(Scene(parts, surface, [((-1.4, -2.05, -1.4), (1.4, 3.2, 1.4))], SKY_, **LIGHT), None, 4)
rk = (rk, cov > 0.45)
# ---- the fire, painted anew for each of six pictures
def fire(k, w=46, h=112, seed=0):
    yy, xx = (np.mgrid[0:h * 2, 0:w * 2].astype(F) + 0.5) / 2
    x, y = xx - w / 2, yy / h
    t = k / 6
    n1 = rough(np.cos(6.28319 * t) * 0.6 + x / 9 + 4, y * 9 - 0 + np.sin(6.28319 * t) * 0.6, 3.0 + seed, 3) - 0.5
    half = (5 + 13 * np.clip(y * 2.4, 0, 1) ** 0.7) * np.clip(1.02 - y, 0, 1) ** 0.65 * (1 + 0.55 * n1 * np.clip(y * 3, 0, 1))
    q = np.abs(x + 3.5 * n1 * y) / np.maximum(half, 0.2)
    c = np.broadcast_to(rgb("#F0502A"), (*x.shape, 3)).copy()
    heat = np.clip(1 - q, 0, 1) * (1.15 - 0.75 * y)
    for lim, col in ((0.16, "#F88A2A"), (0.36, "#FFC03A"), (0.56, "#FFE888"), (0.76, "#FFFFFF")):
        c = np.where((heat + 0.12 * n1 > lim)[..., None], rgb(col), c)
    on = q < 1
    m = on.reshape(h, 2, w, 2).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(h, 2, w, 2, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.5


FI = [fire(k) for k in range(6)]
FS = [fire(k, 24, 60, 5.0) for k in range(3)]
# ---- clouds that pass by, painted puffs of three sizes
def bank_(seed, w, h, many, day=DAY):
    A = ("#FFFFFF", "#E4EEF8", "#A8C4E4") if day else ("#8A94D8", "#5A64B0", "#343C80")
    return puffs(w, h, seed, *A, many=many)


CL = [bank_(3, 150, 52, 3), bank_(5, 96, 36, 2), bank_(9, 170, 60, 4)]
toys = Sheet([rk], 60)
hot = Sheet([*FI, *FS], 16)
cl = Sheet(CL, 14)
kit.OWN.update([*toys.ink.values(), *hot.ink.values(), *cl.ink.values()])
layers = []
kit.OWN.update(["#FFFFFF", "#C8DCFF", "#FFE8B8"])
r_ = np.random.RandomState(4)
# stars pass slowly from above to below; by day only faint ones, high up
for i in range(34):
    x, t = r_.uniform(-215, 215), (i * 0.618) % 1
    big = i % 7 == 0
    layers.append(pixels([".x.", "xxx", ".x."] if big else ["x"], {"x": ("#FFFFFF", "#C8DCFF", "#FFE8B8")[i % 3]}, C * (1.0 if big else 1.2), 0.03, AT, (round(x, 1), 0), alpha=0.9 if not DAY else 0.55, moves=[move("y", 24, -480, 330, phase=t, ease="line"), *([] if not DAY else [move("alpha", 24, 1, 0.8, 0.3, 0, 0, phase=t)])]))
RC = [cl.rows(*q) for q in CL]
for i, (k, s, x, every, t, d) in enumerate(((1, 1.0, -120, 12, 0.10, 0.10), (1, 1.0, 130, 12, 0.60, 0.10), (0, 1.0, 150, 8, 0.30, 0.18), (0, 1.0, -150, 8, 0.82, 0.18))):
    layers.append(lone(RC[k], cl.ink, C * s, d, AT, (x, 0), (0.5, 0.5), alpha=0.92, moves=[move("y", every, -30, 420, phase=t, ease="line"), move("alpha", every, (0, 0), (0.18, 1), (0.95, 1), (1, 0), phase=t)]))
# the sky glows where the fire is
layers += halo(AT, [(0, 150, 150)], "#FFC878", 0.50, every=2, depth=0.40, levels=5, alpha=(0.8, 1, 0.75, 1, 0.8))
sway = [move("x", 12, -4, 5, -4), move("y", 8, 4, -6, 4), move("turn", 12, -1.6, 1.8, -1.6, phase=0.2)]
fy = 1.86 * 26 * C
RF = [hot.rows(*q) for q in FI]
for q, r in enumerate(RF):
    layers.append(dict(lone(r, hot.ink, C, 0.45, AT, (0, 0), (0.5, 0.0), moves=[*sway, takes_turns(0.75, 6, q)]), _glow="fire"))
    layers[-1]["off"] = [0, round(fy, 1)]
for s in (-1, 1):
    for q, k in enumerate(FS):
        layers.append(dict(lone(hot.rows(*k), hot.ink, C, 0.46, AT, (round(s * 0.80 * 26 * C, 1), round(1.70 * 26 * C, 1)), (0.5, 0.0), moves=[*sway, takes_turns(0.5, 3, q, phase=0.0 if s > 0 else 0.33)]), _glow="fire"))
layers.append(lone(toys.rows(*rk), toys.ink, C, 0.5, AT, (0, 0), shot.hold, moves=sway))
# smoke that rolls away below, always new
kit.OWN.update(["#FFF4E4", "#F0D8C8", "#C8B0B8"] if DAY else ["#A8A0D0", "#7A74B0", "#4E4A88"])
A = ("#FFF4E4", "#F0D8C8", "#C8B0B8") if DAY else ("#A8A0D0", "#7A74B0", "#4E4A88")
def puff(r):
    w = 2 * r + 1
    out = []
    for j in range(w):
        s = ""
        for i in range(w):
            x, y = (i - r) / r, (j - r) / r
            q = math.hypot(x, y) + 0.12 * math.sin(math.atan2(y, x) * 5 + r)
            l = -0.5 * x - 0.8 * y + 0.25 * BAYER[j % 4, i % 4]
            s += "." if q > 0.92 else "a" if l > 0.12 else "b" if l > -0.38 else "c"
        out.append(s)
    return out
for i in range(18):
    t = (i * 0.618) % 1
    s = -1 if i % 2 else 1
    r = (11, 14, 9)[i % 3]
    layers.append(pixels(puff(r), dict(zip("abc", A)), C, 0.42 + 0.004 * i, AT, (0, round(fy + 150, 1)), moves=[move("x", 6, s * 2, s * (18 + 5 * (i % 4)), s * (34 + 9 * (i % 5)), phase=t), move("y", 6, -20, 60, 190, phase=t, ease="line"), move("scale", 6, 0.55, 1.5, 2.3, phase=t), move("turn", 6, 0, 60 * s, phase=t, ease="line"), move("alpha", 6, (0, 0), (0.12, 0.95), (0.7, 0.85), (1, 0), phase=t)]))
GR = ["#1E3A8E", "#2E62B8", "#6AACE4", "#C0E4F4"] if DAY else ["#080C2C", "#101A4E", "#26347E", "#4A5AA8"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.35, 0.68, 1], L, still=1.0)
