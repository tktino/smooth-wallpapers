"""Writes live.json: the stone comes apart into butterflies that fly through a dark wood and come back to be a stone again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 16
CELL, AT, K = 5 / 3, (0.5, 0.60), 76.0
GO, HOME = 0.14, 0.86
P = Plate(106, 53, 53, K)
u, v = P.u, P.v
pic, mask = P.look(glass(u, v), tri(u, v))
H, W = mask.shape
X, Y = np.meshgrid((np.arange(W) + 0.5 - W / 2) / K, (53 - np.arange(H) - 0.5) / K)
N = 13
spots = [(float(chance(i, 1.0) - 0.5) * 1.3, float(chance(i, 2.0) - 0.5) * 1.3) for i in range(300)]
spots = [s for s in spots if tri(np.array(s[0]), np.array(s[1])) < -0.05][:N]
for _ in range(8):
    near = np.argmin([np.hypot(X - a, Y - b) for a, b in spots], 0)
    spots = [(float(X[mask & (near == i)].mean()), float(Y[mask & (near == i)].mean())) for i in range(N)]
near = np.argmin([np.hypot(X + (rough(X * 9, Y * 9) - 0.5) * 0.12 - a, Y - b) for a, b in spots], 0)


def butterfly(c, open_, size=1.0):
    """Seen from above, wings as far open as that; the colors of its own piece of the stone."""
    G = Plate(34, 14, 14, 13.0)
    x, y = np.abs(G.u) / max(open_, 0.10), G.v
    a, b = spin(x - 0.10, y - 0.05, 40)
    upper = np.hypot((a - 0.62) / 0.66, b / 0.40) - 1
    upper = np.maximum(upper, 0.04 - x)
    a2, b2 = spin(x - 0.06, y + 0.10, -48)
    lower = np.hypot((a2 - 0.42) / 0.46, b2 / 0.33) - 1
    tail = np.hypot((x - 0.62) / 0.10, (y + 0.78) / 0.20) - 1
    d = np.minimum(np.minimum(upper, lower), tail)
    r = np.hypot(x, y)
    col = np.broadcast_to(c, (*x.shape, 3)) * (0.75 + 0.5 * np.exp(-((r - 0.55) / 0.3) ** 2))[..., None]
    vein = np.abs(np.modf(np.abs(np.degrees(np.arctan2(y - 0.05, x)) / 17 + 40))[0] - 0.5) > 0.42
    col = np.where((vein & (r > 0.25))[..., None], col * 0.45, col)
    rim = d > -0.20
    col = np.where(rim[..., None], c * 0.16 + 0.01, col)
    pearl = rim & (d < -0.05) & (np.abs(np.modf(np.abs(np.degrees(np.arctan2(y, x)) / 12 + 40))[0] - 0.5) < 0.22)
    col = np.where(pearl[..., None], V(1.4, 1.4, 1.4), col)
    eye = np.hypot(x - 0.66, y - 0.52)
    col = np.where((eye < 0.13)[..., None], V(1.5, 1.4, 1.0), np.where((eye < 0.19)[..., None], c * 0.1, col))
    body = np.minimum(np.hypot(G.u / 0.075, (y - 0.02) / 0.46) - 1, stick(np.abs(G.u), y, 0 * y, (0.02, 0.42, 0), (0.22, 0.78, 0), 0.035, 0.03) * 9)
    col = np.where((body < 0)[..., None], V(0.10, 0.07, 0.14), col)
    return G.look(col, np.minimum(d, body))


pieces, wings = [], []
for i, (a, b) in enumerate(spots):
    on = mask & (near == i)
    pieces.append(on)
    c = rainbow(share(np.array(a), np.array(b)))
    c = c * 0.75 + c.max() * 0.05
    wings.append([butterfly(c, o) for o in (1.0, 0.62, 0.20)])
sheet = Sheet([(pic, mask)] + [q for w in wings for q in w[:2]], 90, keep=("#FFFFFF",))
rows_ = sheet.rows(pic, mask, 0.03)
stone_, flock = [], []
for i, on in enumerate(pieces):
    part = ["".join(c if k else "." for c, k in zip(r, q)) for r, q in zip(rows_, wider(on) & mask)]
    a, b = spots[i]
    order = (0.55 + a * 0.5 + b * 0.4)                           # it comes apart from the top right down to the left
    go, home = GO + 0.075 * (1 - order), HOME - 0.02 + 0.075 * order * 0.9
    stone_ += sheet.cut(part, CELL, 0.5, AT, (0, 0), P.hold, most=400, moves=[move("alpha", L, (0, 1), (go, 1), (go + 0.012, 0), (home, 0), (home + 0.012, 1), (1, 1), ease="line")])
    x0, y0 = a * K * CELL, -b * K * CELL
    # its flight: away from the stone, two or three slow rounds of its own, and back
    p1, p2, r1, r2 = float(chance(i, 5.0)), float(chance(i, 6.0)), 66 + 72 * float(chance(i, 7.0)), 40 + 58 * float(chance(i, 8.0))
    turns = 2 if i % 3 else 3
    way_ = 1 if i % 2 else -1
    kx, ky, kt = [(0, x0), (go, x0)], [(0, y0), (go, y0)], [(0, 0), (go, 0)]
    M = 30
    pts = []
    for j in range(M + 1):
        q = j / M
        w = float(step(0, 0.16, np.array(q)) * step(1, 0.86, np.array(q)))
        g = 6.28319 * (p1 + way_ * turns * q)
        cx, cy = (p2 - 0.5) * 60, -28 + (float(chance(i, 9.0)) - 0.5) * 110
        px = x0 * (1 - w) + w * (cx + r1 * math.cos(g) + 9 * math.sin(q * 60 + i))
        py = y0 * (1 - w) + w * (cy + r2 * math.sin(g * 1.0 + p2 * 6) + 8 * math.sin(q * 74 + i * 2))
        pts.append((go + (home + 0.006 - go) * q, max(-162, min(162, px)), max(-196, min(150, py))))
    for j, (t, px, py) in enumerate(pts[1:], 1):
        kx.append((t, px))
        ky.append((t, py))
        n_ = pts[min(j + 1, M)]
        l_ = pts[j - 1]
        lean = max(-48, min(48, (n_[1] - l_[1]) * 1.1)) if 1 < j < M - 1 else 0
        kt.append((t, lean))
    for k_ in (kx, ky, kt):
        k_.append((1, k_[0][1]))
    path_ = [move("x", L, *kx), move("y", L, *ky), move("turn", L, *kt), move("scale", L, (0, 0.6), (go, 0.6), (go + 0.04, 0.85 + 0.45 * p2), (home - 0.04, 0.85 + 0.45 * p1), (home, 0.6), (1, 0.6))]
    beat = 0.4 if i % 2 else 0.5
    shows = [[(0, 1), (0.34, 0), (0.84, 1), (1, 1)], [(0, 0), (0.34, 1), (0.50, 0), (0.67, 1), (0.84, 0), (1, 0)], [(0, 0), (0.50, 1), (0.67, 0), (1, 0)]]
    # one layer has one alpha only: when it is part of the stone it waits, folded and tiny, behind it
    for (p, m), s_ in zip(wings[i], shows):
        l, _ = loose(sheet, sheet.rows(p, m, 0.02), 1.25, 0.62, AT, (0, 0), (0.5, 0.5))
        l["off"] = [0, 0]
        l["moves"] = [*path_, move("alpha", beat, *s_, phase=(i * 0.3737 + 0.0031) % 1, ease="step")]
        flock.append((i, l, go, home))
# folded away inside the stone: scale 0 there
for i, l, go, home in flock:
    for m_ in l["moves"]:
        if m_["what"] == "scale":
            m_["keys"] = [[0, 0], [round(go, 4), 0], [round(go + 0.008, 4), 0.55], [round(go + 0.045, 4), round(0.85 + 0.45 * float(chance(i, 6.0)), 3)], [round(home - 0.04, 4), round(0.85 + 0.45 * float(chance(i, 5.0)), 3)], [round(home, 4), 0.55], [round(home + 0.008, 4), 0], [1, 0]]
# ---- the wood: trunks that get paler with distance, shafts of moonlight, ferns and a mossy stone table
G = Plate(300, 96, 112, 100.0, 2)
x, y = G.u, G.v
c = np.zeros((*x.shape, 3))
shaft = np.clip(np.sin((x * 0.9 + y * 0.45) * 9 + 1.5) * 0.5 + 0.5, 0, 1) ** 3 * step(-0.9, 0.7, y) * step(0.95, 0.4, y)
c = c + rgb("#3E8A8A") * (0.10 + 0.32 * shaft * (0.6 + 0.8 * rough(x * 2, y * 2)))[..., None] * step(0.95, 0.35, y)[..., None]
for k, (many, wide, col, seed) in enumerate(((11, 0.035, "#1E5058", 1.0), (8, 0.055, "#133A44", 2.0), (5, 0.090, "#0A2430", 3.0))):
    gap = 3.0 / many
    j = np.floor(x / gap)
    cx = (j + 0.25 + 0.5 * chance(j, seed)) * gap
    clear = np.abs(cx) > (0.18, 0.42, 0.72)[k]
    w = wide * (0.7 + 0.6 * chance(j, seed, 2.0)) * (1 + 0.9 * step(-0.35, -0.95, y))
    f = x - cx - 0.03 * np.sin(y * 3 + j)
    on = (np.abs(f) < w) & clear
    bark = 0.65 + 0.7 * rough(x * 42, y * 5, seed)
    light_ = np.clip(f / w, 0, 1) ** 2 * 1.1
    tint = rgb(col) * (bark + light_)[..., None] * step(0.98, 0.42, y)[..., None]
    c = np.where(on[..., None], tint, c)
ground = -0.62 + 0.10 * rough(x * 2.2, 3.0)
moss = y < ground
c = np.where(moss[..., None], mix(rgb("#16463E"), rgb("#4E9A5A"), rough(x * 16, y * 30, 2.0)) * (0.32 + 0.75 * np.exp(-((x / 0.75) ** 2)) * np.exp(-np.clip(ground - y, 0, 9) / 0.30))[..., None], c)
for i in range(26):                                             # ferns
    cx = -1.5 + 3.0 * (i + 0.5 * float(chance(i, 4.0))) / 26
    if abs(cx) < 0.26:
        continue
    fy = float(-0.60 - 0.34 * chance(i, 5.0))
    for b in range(5):
        g_ = math.radians(90 + (b - 2) * 27)
        long = 0.20 + 0.10 * float(chance(i, 6.0))
        p_, q_ = (x - cx) * math.cos(g_) + (y - fy) * math.sin(g_), (y - fy) * math.cos(g_) - (x - cx) * math.sin(g_)
        q_ = q_ + (0.9 if b < 2 else -0.9 if b > 2 else 0) * p_ ** 2 * 1.1
        t = p_ / long
        on = (t > 0) & (t < 1) & (np.abs(q_) < 0.030 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.7) + 0.002) & (np.modf(np.abs(p_ * 62))[0] < 0.70)
        c = np.where(on[..., None], rgb("#2E8A68") * (0.45 + 0.8 * t + 0.5 * math.exp(-(cx / 0.6) ** 2))[..., None], c)
for i in range(9):                                              # little lamps: mushrooms
    cx, cy = -1.35 + 2.7 * i / 8 + 0.1 * float(chance(i, 2.0)), -0.80 - 0.12 * float(chance(i, 3.0))
    s = 0.045 + 0.02 * float(chance(i, 7.0))
    stem = (np.abs(x - cx) < s * 0.22) & (y < cy) & (y > cy - s * 1.5)
    cap = (np.hypot((x - cx) / s, (y - cy) / (s * 0.75)) < 1) & (y > cy)
    c = np.where(stem[..., None], V(0.55, 0.65, 0.6), c)
    c = np.where(cap[..., None], mix(rgb("#2AC0B0"), rgb("#B0FFE8"), np.clip((y - cy) / s, 0, 1)), c)
c = c * step(-1.12, -0.80, y)[..., None]
wood = dust(G, c, 0.10, 0.05)
gs = Sheet([wood], 44)
view = gs.cut(gs.rows(*wood, 0.03), 2.7, 0.1, AT, (0, 0), G.hold)
flies = motes(AT, CELL, 6, 320, -170, 150, ("#D0FFC0", "#FFF0A0"), 0.4, 16, 6, 0.8)
light = [flash(AT, (0, 0), 2.7, 112, "#6A8AE8", 0.2, [move("alpha", L, (0, 0.45), (GO, 0.45), (GO + 0.10, 0.12), (HOME, 0.12), (0.97, 0.45), (1, 0.45))])]
write(__file__, [*view, *light, *stone_, *[l for _, l, _, _ in flock], *flies], ["#041016", "#08202A", "#0A2A30", "#030C10"], [0, 0.36, 0.62, 0.94], L, still=6)
