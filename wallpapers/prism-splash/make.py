"""Writes live.json: the stone melts into a drop, falls into a dark pool, and a jet of colored water becomes the stone again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 8
CELL, AT, K = 2.45, (0.5, 0.62), 56.5
POOL = -0.98                                                     # the water, in stones below the middle
P = Plate(104, 47, 63, K)
u, v = P.u, P.v
join = lambda a, b, k: -k * np.log(np.exp(-np.clip(a / k, -40, 40)) + np.exp(-np.clip(b / k, -40, 40)))
drop = lambda x, y, r: np.hypot(x, y) - r


def paint_(d, cy=0.0, swirl=0.0):
    """Glass or water of this shape, colored like the stone at height cy."""
    k = share(u * 1.05, np.clip(v - cy, -0.7, 0.7), swirl)
    r = np.hypot(u - APEX[0] - 0.02, v - cy - APEX[1] + 0.06)
    c = mix(np.broadcast_to(rgb("#39415F"), (*u.shape, 3)), rainbow(k), step(0.03, 0.24, r))
    # light runs through it like through water
    c = c * (0.86 + 0.34 * np.sin(u * 9 + 3 * np.sin(v * 6 + swirl * 0.1)) * 0.5 + 0.17)[..., None]
    return P.look(glassy(d, c, P.px, 0.02), np.maximum(d, POOL - v))


pics = [P.look(glass(u, v), tri(u, v))]
wet = POOL - v                                                   # below 0: above the water
# ---- it goes soft and falls: 12 pictures
for i in range(12):
    t = (i + 1) / 12
    m = step(0, 0.75, np.array(t)) * 1.0
    cy = -max(0.0, t - 0.42) ** 2 * 3.6
    w = 0.07 * math.sin(t * 9) * (1 - t)
    ball_ = drop(u * (1 + w), (v - cy) * (1 - w), 0.42)
    tail = np.maximum(np.abs(u) - 0.10 * np.clip(1 - (v - cy - 0.3) / 0.45, 0, 1), np.maximum(v - cy - 0.75, cy - v))
    soft = tri(u, v - cy * 0.94, 0.05 + 0.10 * m) + 0.03 * np.sin(u * 7 + t * 8) * m * (1 - m) * 3
    d = soft * (1 - m) + join(ball_, tail, 0.07) * m
    pics.append(paint_(d, cy, t * 20))
# ---- the splash: a thin bowl of water opens, its rim breaks into fingers, and beads fly off them: 12 pictures
for i in range(12):
    t = (i + 0.7) / 12
    R, H = 0.26 + 0.44 * t ** 0.6, 0.62 * math.sin(math.pi * min(1, t) ** 0.70)
    deep, foot = 0.24 * R + 0.02, 0.22 + 0.34 * t ** 0.7          # how round the rim looks from here, and where the wall stands
    s = np.clip((v - POOL) / max(H, 0.03), 0, 1)
    side = np.abs(u) - (foot + (R - foot) * s ** 1.7)
    arc = deep * np.sqrt(np.clip(1 - (u / R) ** 2, 0, 1))
    wave = 0.022 * np.sin(np.arcsin(np.clip(u / R, -1, 1)) * 9 + 1)
    front = np.maximum(side, v - (POOL + H - arc + wave)) * 0.8
    hole = (np.hypot(u / R, (v - POOL - H) / deep) - 1) * deep * 0.9
    d = np.minimum(front, hole)
    beads = None
    for j in range(13):
        g = 6.28319 * (j + 0.35 * float(chance(j, 2.0))) / 13
        cx, sy = math.cos(g), math.sin(g)
        x0, y0 = R * cx, POOL + H + deep * sy
        long = (0.10 + 0.13 * float(chance(j, 3.0))) * math.sin(math.pi * min(1, t * 1.05)) * (1.15 if sy < 0 else 0.85)
        x1, y1 = x0 + long * cx * 0.75, y0 + long
        f = stick(u, v, 0 * u, (x0, y0 - 0.02, 0), (x1, y1, 0), 0.040, 0.018)
        f = np.minimum(f, drop(u - x1, v - y1, 0.032 + 0.016 * float(chance(j, 4.0))))
        d = join(d, f, 0.022)
        fly = t - 0.22 - 0.22 * float(chance(j, 5.0))
        if fly > 0 and j % 4:
            h = 1.75 * fly - 2.5 * fly * fly
            q = drop(u - x1 - cx * fly * 0.42, v - y1 - h * (0.7 + 0.5 * float(chance(j, 6.0))), 0.030 + 0.026 * float(chance(j, 7.0)))
            beads = q if beads is None else np.minimum(beads, q)
    d = np.where(hole < 0, np.minimum(d, hole), d)
    if beads is not None:
        d = np.minimum(d, beads)
    pic_, mask_ = paint_(d, POOL + 0.35, 30 + t * 20)
    dark = P.share((hole < -0.012) & (front > 0))[..., None]      # we look into the bowl: its far wall is in the shade
    lip = P.share((np.abs(front) < 0.016) & (np.abs(u) < R))[..., None]
    pics.append((pic_ * (1 - 0.48 * dark) * (1 - 0.7 * lip) + 0.7 * lip, mask_))
# ---- a jet comes up from the middle and carries a drop: 9 pictures
for i in range(9):
    t = (i + 1) / 9
    top = POOL + (0.0 - POOL + 0.10) * math.sin(t * 1.62) ** 1.1
    r = 0.10 + 0.32 * step(0.15, 1.0, np.array(t))
    neck = 0.17 * (1 - t) ** 0.8 + 0.018
    foot = 0.20 * np.exp(-np.clip(v - POOL, 0, 9) / 0.10) * (1 - 0.6 * t)
    column = np.maximum(np.abs(u) - neck - foot - 0.02 * np.sin(v * 16 + t * 9) * (1 - t), v - top) * 0.85
    pull = 1 + 0.18 * (1 - t)
    d = join(column, drop(u * pull, (v - top + 0.02) / pull, r), 0.05) if t < 0.93 else np.minimum(drop(u, v - top, r), drop(u, v - POOL - 0.30, 0.05))
    pics.append(paint_(d, top, 20 * (1 - t)))
# ---- the drop remembers what it was, and shakes: 8 pictures
for i in range(8):
    t = (i + 1) / 9
    m = 1 - math.exp(-5 * t) * math.cos(t * 13)
    cy = 0.10 * math.exp(-4 * t) * math.cos(t * 9)
    s = 1 + 0.10 * math.exp(-3.4 * t) * math.sin(t * 17)
    a, b = u * s, (v - cy) / s
    d = drop(a, b, 0.44) * (1 - m) + tri(a, b, 0.05 + 0.08 * (1 - min(1, m))) * m
    pics.append(paint_(d, cy, 12 * (1 - t)))
sheet = Sheet(pics, 82, keep=("#FFFFFF",))
START, STEP = 0.16, 1 / 80                                       # ten pictures a second
show = [(0, 0)] + [(START + i * STEP, i + 1) for i in range(len(pics) - 1)] + [(START + (len(pics) - 1) * STEP, 0)]
film_ = film(sheet, pics, CELL, L, 0.5, AT, (0, 0), P.hold, show, dither=0.03)
HIT, JET = START + 11 * STEP, START + 25 * STEP
# ---- the pool: black water with a long reflection, and stone steps around it
Q = Plate(338, 0, 78, K)
x, y = Q.u, Q.v
deep = -y
wave = np.sin(deep * 60 / (0.6 + deep) + 2.2 * rough(x * 2.2, deep * 7, 1.0) * 6) * 0.5 + (rough(x * 2, deep * 26, 5.0) - 0.5) * 1.3
c, k = spill((x + wave * 0.05) * 0.9 - 0.05, (deep - 0.80) * 0.9, 0.55)
shape = tri((x + wave * 0.045) * 0.92, -(deep - 0.86) * 1.05)
body = rainbow(share((x + wave * 0.045), (0.72 - deep) * 1.0)) * (step(0.06, -0.06, shape) * 0.30 * (0.7 + 0.5 * wave))[..., None]
col = rgb("#0C1430") * (0.6 + 0.7 * np.clip(wave, 0, 1))[..., None] + c * (k * 0.22 * (0.7 + 0.5 * wave))[..., None]
col = col + rgb("#8AA4FF") * (np.exp(-deep / 0.05) * 0.10)[..., None]
col = col * step(78 / K, 40 / K, deep)[..., None] + rgb("#05060E") * 0.6
pool = Q.small(col)
seen = Q.small(col + np.clip(body, 0, 1))
there = Q.share(shape < 0.03) > 0.5
all_ = np.ones(pool.shape[:2], bool)
low = Sheet([(pool, all_), (seen, there)], 44)
base = -POOL * K * CELL
water = low.cut(low.rows(pool, all_, 0.03), CELL, 0.3, AT, (0, base), (0.5, 0))
water += low.cut(low.rows(seen, there, 0.03), CELL, 0.31, AT, (0, base), (0.5, 0), moves=[move("alpha", L, (0, 1), (START, 1), (HIT - 0.03, 0), (JET + 0.10, 0), (0.70, 1), (1, 1))])
# ---- rings on the water when it is hit, and light on the wall behind
rings = []
for i, (t, size, a) in enumerate(((HIT, 1.0, 0.9), (HIT + 0.03, 0.8, 0.6), (HIT + 0.07, 0.62, 0.45), (JET + 0.02, 0.7, 0.6), (JET + 0.13, 0.9, 0.7), (JET + 0.17, 0.6, 0.4))):
    rings.append(path(hollow(around(0, 0, 150, 30, 6), around(0, 0, 146, 28.0, 6)), ("#FFFFFF", "#8AD8FF", "#FFB0E0")[i % 3], 0.55, AT, (0, round(base + 26, 1)), moves=[move("scale", L, (0, 0.08), (t, 0.08), (t + 0.06, 0.55 * size), (t + 0.18, size), (t + 0.185, 0.08), (1, 0.08), ease="line"), move("alpha", L, (0, 0), (t, 0), (t + 0.004, a), (t + 0.09, a * 0.4), (t + 0.18, 0), (1, 0), ease="line")]))
G = Plate(338, 112, 56, K, 2)
c, k = spill(G.u, G.v, 0.55)
wall = 0.55 + 0.9 * rough(G.u * 1.7, G.v * 1.7, 7.0)
shade = np.clip((112 / K - G.v) / 0.7, 0, 1)
back_ = dust(G, c * (k * 0.34 * wall * shade)[..., None], 0.12, 0.10)
g = Sheet([back_], 18)
light = g.cut(g.rows(*back_, 0.05), CELL, 0.1, AT, (0, 0), G.hold, lap=0, moves=[move("alpha", L, (0, 1), (START, 1), (HIT, 0.25), (JET + 0.08, 0.35), (0.74, 1), (1, 1))])
gleam = []
for i in range(7):
    t = (i * 0.31) % 1
    gleam.append(pixels(["xxxxx"[: 3 + i % 3]], {"x": ("#BFE4FF", "#FFD0E8", "#FFF0B0")[i % 3]}, CELL, 0.45, AT, (round(-130 + 260 * float(chance(i, 4.0)), 1), round(base + 12 + 70 * float(chance(i, 5.0)), 1)), moves=[move("alpha", 4, (0, 0), (0.15, 0.8), (0.4, 0), (1, 0), phase=t), move("x", 8, -4, 4, -4, phase=t)]))
write(__file__, [*light, *water, *gleam, *rings, *film_, *glints(AT, [(-46, -8, 2), (22, -72, 2)], CELL, every=8)], ["#070814", "#0B0E22", "#05060E"], [0, 0.6, 1], L, still=3.05)
