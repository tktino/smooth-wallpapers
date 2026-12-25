"""Writes live.json: a long dragon of colored light flies around the stone high over misty mountains. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT, K = 5 / 3, (0.5, 0.58), 58.0
P = Plate(80, 40, 40, K)
sp, sm = P.look(glass(P.u, P.v), tri(P.u, P.v))
N = 34                                                           # links of its body
EVERY, GAP = 6, 0.0150


def way(t):
    """Where it is at time t: two rounds that lean to different sides. z is to us."""
    a = 6.28319 * t
    return 122 * math.cos(a) + 14 * math.cos(2 * a), 20 * math.sin(a) + 40 * math.sin(2 * a + 0.5) + 6, math.sin(a)


def hidden(x, y, z):
    return z < 0 and float(tri(np.array(x / K / CELL), np.array(-y / K / CELL))) < 0.05


STEPS = 36


def ride(phase, size, bright=1.0, turn=False, face=0):
    ks = [i / STEPS for i in range(STEPS + 1)]
    pts = [way(k) for k in ks]
    out = [move("x", EVERY, *[(k, p[0]) for k, p in zip(ks, pts)], phase=phase, ease="line"), move("y", EVERY, *[(k, p[1]) for k, p in zip(ks, pts)], phase=phase, ease="line"),
           move("scale", EVERY, *[(k, size * (1 + 0.30 * p[2])) for k, p in zip(ks[::2], pts[::2])], phase=phase, ease="line")]
    seen = []
    for k, p in zip(ks, pts):
        q = way(k + 0.002)
        right = q[0] > p[0]
        on = 0.0 if hidden(*p) or face and (right != (face > 0)) else bright
        seen.append((k, on))
    if any(a != seen[0][1] for _, a in seen):
        keys = [s for i, s in enumerate(seen) if i in (0, len(seen) - 1) or s[1] != seen[i - 1][1] or s[1] != seen[i + 1][1]]
        out.append(move("alpha", EVERY, *keys, phase=phase, ease="line" if not face else "step"))
    return out


def bead(r, c, seed):
    """One link: a round piece of colored glass with scales, a light back and a small fin."""
    G = Plate(2 * r + 4, r + 5, r + 2, float(r))
    x, y = G.u, G.v
    d = np.hypot(x, y) - 1
    fin = np.maximum(np.abs(x - 0.10 * (y - 0.9)) - 0.34 * np.clip(1.42 - y, 0, 1), np.maximum(0.6 - y, y - 1.42))
    col = np.broadcast_to(c, (*x.shape, 3)) * (0.75 + 0.35 * y)[..., None]
    sc = np.hypot(np.modf(np.abs(x * 1.8 + 9))[0] - 0.5, np.modf(np.abs(y * 1.8 + 9))[0] - 0.5)
    col = col * (0.8 + 0.5 * (np.abs(sc - 0.42) < 0.09))[..., None]
    col = glassy(d, col, G.px, 0.0, 0.42)
    col = np.where((y < -0.35)[..., None], mix(col, V(1.3, 1.2, 0.9), np.full(x.shape, 0.4)), col)
    col = np.where((d >= 0)[..., None], c * 1.2 + 0.25, col)
    return G.look(col, np.minimum(d, fin))


def head(way_):
    """Its head from the side: long snout, horns, a mane, whiskers and a friendly eye."""
    G = Plate(46, 19, 15, 1.0)
    x, y = G.u * way_, G.v
    skull = melt(ball(x + 2, y - 0.5, 0 * x, 8.2, 6.4, 6), ball(x - 9, y + 2.2, 0 * x, 8.5, 3.6, 3), 2.5)
    skull = melt(skull, ball(x - 14.5, y + 0.6, 0 * x, 3.0, 2.6, 2), 1.5)
    jaw = ball(x - 6, y + 6.4, 0 * x, 8.0, 2.0, 2)
    horn = np.minimum(stick(x, y, 0 * x, (-3, 5, 0), (-9, 11, 0), 1.6, 1.1), stick(x, y, 0 * x, (-9, 11, 0), (-15, 13.5, 0), 1.1, 0.4))
    horn = np.minimum(horn, stick(x, y, 0 * x, (-7, 9.5, 0), (-7.5, 14.5, 0), 0.9, 0.4))
    a = np.arctan2(y, x + 4)
    r = np.hypot(x + 4, y)
    mane = np.maximum(r - 12.5 - 3.6 * np.abs(np.modf(np.abs(a * 2.9 + 20))[0] - 0.5) * 2, x + 3.5)
    d = np.minimum(np.minimum(skull, jaw), np.minimum(horn, mane))
    col = np.broadcast_to(COLORS[0], (*x.shape, 3)) * (0.75 + 0.05 * y)[..., None]
    col = glassy(np.minimum(skull, 0.5) / 9, col, G.px / 9, 0.0, 0.22)
    col = np.where((skull >= 0)[..., None], np.where((mane < 0)[..., None], mix(rgb("#FF9A20"), rgb("#FFE860"), np.modf(np.abs(a * 2.9 + 20))[0]), 0), col)
    col = np.where(((jaw < 0) & (skull >= 0))[..., None], rgb("#C81E3A"), col)
    col = np.where((horn < 0)[..., None], rgb("#FFF0C0"), col)
    brow = ball(x - 1.5, y - 4.4, 0 * x, 3.4, 1.2, 1) < 0
    col = np.where(brow[..., None], rgb("#FFD040"), col)
    eye = np.hypot(x - 2, y - 1.8)
    col = np.where((eye < 2.4)[..., None], V(1, 1, 0.95), col)
    col = np.where((np.hypot(x - 2.7, y - 1.8) < 1.35)[..., None], rgb("#180A28"), col)
    col = np.where((np.hypot(x - 15.5, y - 0.4) < 0.8)[..., None], rgb("#5A0A20"), col)
    tooth = (np.abs(np.modf(np.abs(x) / 2.6)[0] - 0.5) < 0.24) & (np.abs(y + 5.0) < 0.9) & (x > 1) & (x < 14)
    col = np.where(tooth[..., None], V(1, 1, 1), col)
    return G.look(col, d)


beads = []
for i in range(N):
    q = i / (N - 1)
    r = max(3, round(9.5 * (1 - 0.72 * q ** 1.5) * (0.86 + 0.14 * min(1, i / 4))))
    beads.append(bead(r, rainbow(np.array(q))[...], i))
heads = [head(1), head(-1)]
# ---- mountains in the mist, one behind the other, and a low moon
G = Plate(338, 80, 126, 100.0, 2)
x, y = G.u, G.v
c, seen = np.zeros((*x.shape, 3)), np.zeros(x.shape, bool)
moon = np.hypot(x + 0.62, y - 0.42)
c = np.where((moon < 0.20)[..., None], V(0.95, 0.90, 0.80) * (0.72 + 0.4 * rough(x * 9, y * 9))[..., None], c)
seen |= moon < 0.20
for i, (top, high, wide, near, far) in enumerate(((0.16, 0.55, 0.62, "#5A5A9A", "#8A7AB8"), (-0.12, 0.55, 0.50, "#3E4A86", "#7A74B4"), (-0.42, 0.50, 0.42, "#28386E", "#5E68A8"), (-0.74, 0.42, 0.40, "#16264E", "#3E5290"))):
    line = top - high * np.abs(rough(x / wide + i * 7.3 + 2, i * 3.0 + 1, times=5) - 0.5) * 2.4 + 0.10
    on = y < line
    down = np.clip((line - y) / 0.55, 0, 1)
    fold = np.abs(rough((x + y * 0.4) / wide * 2.6 + i, y * 3.2 + i, times=4) - 0.5)
    lit = np.clip(0.55 + (fold - np.roll(fold, 3, 1)) * 34, 0, 1)
    col = mix(rgb(near), rgb(near) * 1.9 + 0.05, lit * (1 - down)) * (0.75 + 0.5 * rough(x * 14, y * 14, i))[..., None]
    pine = (np.modf(np.abs(x * 26 + i * 3))[0] < 0.6) & (y > line - 0.05 - 0.02 * chance(np.floor(x * 26), i)) & (i > 1)
    col = np.where(pine[..., None], rgb(near) * 0.45, col)
    col = mix(col, rgb(far), np.clip(down * 1.5 - 0.35 + 0.5 * rough(x * 2.5, y * 6, i + 5.0) - 0.2, 0, 0.92))
    c, seen = np.where(on[..., None], col, c), seen | on
scene_ = G.small(c * step(-1.26, -0.75, y)[..., None] * 0.92 + rgb("#0E1838") * 0.3)
land = G.share(seen) > 0.5
back_ = Sheet([(scene_, land)], 46)
view = back_.cut(back_.rows(scene_, land, 0.03), 2.4, 0.1, AT, (0, 0), G.hold)
sheet = Sheet([(sp, sm), *beads, *heads], 90, keep=("#FFFFFF",))
body = []
for i in reversed(range(N)):
    p, m = beads[i]
    l, _ = loose(sheet, sheet.rows(p, m, 0.02), CELL, 0.6, AT, (0, 0), (0.5, 0.5))
    l["off"] = [0, 0]
    l["moves"] = ride((-(i + 1.4) * GAP) % 1, 1.0)
    body.append(l)
face = []
for f, (p, m) in zip((1, -1), heads):
    l, _ = loose(sheet, sheet.rows(p, m, 0.02), CELL * 0.92, 0.7, AT, (0, 0), (0.5, 0.5))
    l["off"] = [0, 0]
    l["moves"] = ride(0.0, 1.0, 1.0, face=f)
    face.append(l)
sr = sheet.rows(sp, sm, 0.03)
stone_ = sheet.cut(sr, CELL, 0.5, AT, (0, 0), P.hold)
halo_ = [flash(AT, (0, 0), 2.4, r, c_, 0.3, [move("alpha", 6, 0.5, 0.85, 0.5)]) for r, c_ in ((118, "#4A3AA0"), (82, "#C870C0"))]
glitter = []
for i in range(8):
    glitter.append(pixels(["x"] if i % 2 else [".x.", "xxx", ".x."], {"x": ("#FFFFFF", "#FFE070", "#70E8FF", "#FF90D0")[i % 4]}, CELL, 0.75, AT, (round((float(chance(i, 1.0)) - 0.5) * 34, 1), round((float(chance(i, 2.0)) - 0.5) * 34, 1)), moves=ride((-0.30 - i * 0.045) % 1, 1.0, 0.7)))
write(__file__, [*stars(110, 8, 0.6), *view, *halo_, *stone_, *glitter, *body, *face, path(rect(-2000, 126 * 2.4 - 2, 4000, 2000), "#0A1230", 0.1, AT)], ["#0C0E2C", "#1C1C50", "#4A3A7E", "#0A1230"], [0, 0.36, 0.62, 0.95], L, still=0.6)
