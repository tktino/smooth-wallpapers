"""Writes live.json: a ring of colored light swirls around a black hole that bends it, and a small stone flies around it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT, K = 2.9, (0.5, 0.60), 7.1
W_, UP, DOWN = 132, 41, 29
FINE = 3
# ---- the way of light around something heavy, one ray for each point: where it goes through the disc
x, y = np.meshgrid((np.arange(W_ * FINE) + 0.5) / FINE - W_ / 2, UP - (np.arange((UP + DOWN) * FINE) + 0.5) / FINE)
tilt = math.radians(11)
up_, fw = V(0, math.cos(tilt), -math.sin(tilt)), V(0, -math.sin(tilt), -math.cos(tilt))
n_ = x.size
p = (x.ravel()[:, None] / K * V(1, 0, 0) + y.ravel()[:, None] / K * up_ - fw * 26).astype(float)
d = np.broadcast_to(fw.astype(float), p.shape).copy()
h2 = (np.cross(p, d) ** 2).sum(1)
hits, dead = [], np.zeros(n_, bool)
count = np.zeros(n_, int)
where = np.full((3, n_, 2), np.nan)
closest = np.full(n_, 99.0)
for _ in range(620):
    r = np.linalg.norm(p, axis=1)
    closest = np.minimum(closest, r)
    h = np.clip(r * 0.045, 0.02, 0.6)[:, None]
    q = p + d * h
    d = d - 1.5 * h2[:, None] * p / (r ** 5)[:, None] * h
    cross = (p[:, 1] * q[:, 1] < 0) & ~dead
    t = p[:, 1] / (p[:, 1] - q[:, 1] + 1e-12)
    c = p + (q - p) * t[:, None]
    rr = np.hypot(c[:, 0], c[:, 2])
    ok = cross & (rr > 2.45) & (rr < 8.9) & (count < 3)
    i = np.where(ok)[0]
    where[count[i], i, 0], where[count[i], i, 1] = rr[i], np.arctan2(c[i, 2], c[i, 0])
    count[i] += 1
    p = np.where(dead[:, None], p, q)
    dead |= np.linalg.norm(p, axis=1) < 1.02
N = 21
shape = (UP + DOWN, FINE, W_, FINE, 3)
ring_ = np.exp(-((closest - 1.52) / 0.055) ** 2) * ~dead
pics = []
for k in range(N):
    t = k / N
    out, left = np.zeros((n_, 3)), np.ones(n_)
    for j in range(3):
        r, a = where[j, :, 0], where[j, :, 1]
        on = np.isfinite(r)
        r, a = np.where(on, r, 5.0), np.where(on, a, 0.0)
        s = a + 5.2 / np.sqrt(r)                                  # arms that trail behind
        w = 6.28319 * t
        g = 0.50 + 0.22 * np.sin(2 * a + 9 * np.log(r) + 2 * w) + 0.20 * np.sin(5 * a + 17 * np.log(r) + 3 * w) * np.sin(r * 4.2 + 1)
        g = g + 0.26 * np.sin(r * 9.5 + 1.2 * np.sin(3 * a + w)) + 0.16 * np.sin(11 * a + 31 * np.log(r) + 5 * w)
        g = np.clip(g, 0.05, 1.3)
        q = np.clip((r - 2.45) / 6.2, 0, 1)
        col = rainbow(1.02 - q * 1.05)
        hot = np.exp(-((r - 2.45) / 0.75))
        side = 1 + 0.62 * np.sin(a + 1.57) * 0 - 0.50 * np.cos(a)  # the side that comes toward us is brighter
        e = (col * (g * 1.25)[:, None] + V(1.5, 1.5, 1.7) * (hot * (0.6 + 0.7 * g))[:, None]) * side[:, None]
        fade_ = step(2.45, 2.75, r) * step(8.8, 6.6, r)
        cover = on * np.clip(fade_ * (0.35 + 0.8 * g), 0, 1)
        out += e * (left * cover)[:, None]
        left = left * (1 - cover * 0.9)
    out += V(1.3, 1.25, 1.5) * (ring_ * left)[:, None]
    p_ = tone(out.astype(F)).reshape(UP + DOWN, FINE, W_, FINE, 3).mean((1, 3))
    black = (dead.reshape(UP + DOWN, FINE, W_, FINE).mean((1, 3)) > 0.5)
    grain = np.tile(BAYER, (UP, W_))[:UP + DOWN, :W_]
    pics.append((p_, (p_.max(-1) + grain * 0.16 > 0.16) | black))
sheet = Sheet(pics, 60, keep=("#000000",))
hold = (0.5, UP / (UP + DOWN))
disc = film(sheet, pics, CELL, 3, 0.4, AT, (0, 0), hold, dither=0.05)
# ---- the small stone flies around it; behind it, one does not see it for a moment
M = Plate(44, 20, 20, 32.0)
sp, sm = M.look(glass(M.u, M.v), tri(M.u, M.v))
ss = Sheet([(sp, sm)], 60, keep=("#FFFFFF",))
rows_ = ss.rows(sp, sm, 0.03)
A, B = 138.0, 52.0


def way(t, far=1.0):
    a = 6.28319 * t
    return A * far * math.sin(a), 10 + B * far * math.cos(a) + 26 * math.sin(a) * 0.55


def ride(phase, far=1.0, size=1.0, shown=1.0):
    ks = [i / 24 for i in range(25)]
    pts = [way(k, far) for k in ks]
    out = [move("x", 12, *[(k, p_[0]) for k, p_ in zip(ks, pts)], phase=phase, ease="line"), move("y", 12, *[(k, p_[1]) for k, p_ in zip(ks, pts)], phase=phase, ease="line")]
    out.append(move("scale", 12, *[(k, size * (0.80 + 0.36 * math.cos(6.28319 * k))) for k in ks], phase=phase, ease="line"))
    hid = lambda k, p_: 0.0 if math.cos(6.28319 * k) < 0 and math.hypot(p_[0], p_[1] * 1.0) < 47 else shown
    out.append(move("alpha", 12, *[(k, hid(k, p_)) for k, p_ in zip(ks, pts)], phase=phase, ease="line"))
    return out


l, _ = loose(ss, rows_, CELL * 0.62, 0.7, AT, (0, 0), (0.5, 0.5))
l["off"] = [0, 0]
l["moves"] = ride(0.0)
trail = []
for i in range(13):
    size = 3.0 - i * 0.14
    far = 1 - 0.0035 * i
    trail.append(pixels(["x"], {"x": ("#FF6070", "#FFA040", "#FFE860", "#60F090", "#50D0FF", "#6080FF", "#B070FF")[i % 7]}, round(size * 1.5, 2), 0.65, AT, (round((float(chance(i, 1.0)) - 0.5) * 9, 1), round((float(chance(i, 2.0)) - 0.5) * 9, 1)), moves=ride((-0.017 - i * 0.012) % 1, far, 1.0, round(0.95 - i * 0.065, 2))))
# ---- far light, and a haze in the colors of the ring
G = Plate(203, 58, 50, 60.0, 2)
r = np.hypot(G.u, G.v * 2.0)
neb = rough(G.u * 2.2 + 4, G.v * 2.2 + 7, 1.0, 5)
haze = wheel(0.62 + 0.25 * G.u) * (np.exp(-(r / 0.95) ** 2) * np.clip(neb * 2.4 - 0.75, 0, 1) * 0.30 * np.clip((0.96 - G.v) / 0.4, 0, 1))[..., None]
hz = dust(G, haze, 0.12, 0.12)
g = Sheet([hz], 16)
mist = g.cut(g.rows(*hz, 0.05), 4.0, 0.05, AT, (0, 0), G.hold)
write(__file__, [*stars(150, 9, 1.0), *mist, *disc, *trail, l], ["#05040C", "#0A0718", "#06050E"], [0, 0.6, 1], L, still=1.3)
