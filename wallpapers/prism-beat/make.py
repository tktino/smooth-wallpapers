"""Writes live.json: the stone beats in front of dancing bars of light, on a dance floor of glowing tiles. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 8                                                            # sixteen beats
CELL, AT, K = 2.4, (0.5, 0.64), 98.0
BEAT = 0.5
COLS, ROWS, BW, BH = 19, 13, 7, 4                                 # bars, blocks in a bar, a block with its gap
W_, UP, DOWN = COLS * (BW + 1), ROWS * BH, 5 * BH
N = 16                                                           # pictures in two seconds: four beats
FINE = 3
x, y = np.meshgrid((np.arange(W_ * FINE) + 0.5) / FINE, UP - (np.arange((UP + DOWN) * FINE) + 0.5) / FINE)
col = np.minimum((x // (BW + 1)).astype(int), COLS - 1)
fx = x - col * (BW + 1)
mirror = y < 0
h = np.where(mirror, -y, y)
row = (h // BH).astype(int)
fy = h - row * BH
block = np.maximum(np.abs(fx - BW / 2) - BW / 2 + 0.3, np.abs(fy - 1.75) - 1.5)


def level(c, f):
    """How high bar c stands at picture f: it jumps with the beat and falls back."""
    t = f / N * 4
    kick, snare = math.exp(-2.6 * (t % 1)), math.exp(-3.2 * ((t + 1) % 2)) if (t % 2) >= 1 else 0
    q = abs(c - (COLS - 1) / 2) / ((COLS - 1) / 2)
    run = 0.5 + 0.5 * math.sin(6.28319 * (f / N * 2 + c * 0.19))
    hat = float(chance(c, f % N, 3.0))
    v = 0.16 + 0.62 * kick * math.exp(-(q * 1.6) ** 2) + 0.55 * snare * math.exp(-((q - 0.62) * 3.4) ** 2) + 0.26 * run * (0.4 + 0.6 * q) + 0.13 * hat
    return min(ROWS, max(1, round(v * ROWS)))


pics = []
hue = COLORS[None] if False else rainbow(np.arange(COLS) / (COLS - 1))
for f in range(N):
    tall = np.array([level(c, f) for c in range(COLS)])
    top = tall[col]
    on = (row < top) & (block < 0)
    cap = on & (row == top - 1)
    c = hue[col] * (0.50 + 0.62 * row / ROWS)[..., None]
    c = c * (0.72 + 0.5 * step(2.4, 0.2, np.abs(fx - 2.4)) * 1.0)[..., None]      # round glass
    c = np.where((fy > 2.6)[..., None], c * 1.35 + 0.05, c)
    c = np.where(cap[..., None], mix(c, V(1.8, 1.8, 1.9), np.full(c.shape[:2], 0.55)), c)
    c = np.where(mirror[..., None], c * (0.34 * np.exp(-h / 10))[..., None], c)
    k = on.astype(F).reshape(UP + DOWN, FINE, W_, FINE).mean((1, 3))
    p = (tone(c) * on[..., None]).reshape(UP + DOWN, FINE, W_, FINE, 3).mean((1, 3)) / np.maximum(k, 1e-6)[..., None]
    pics.append((p, (k > 0.45) & (p.max(-1) > 0.10)))
sheet = Sheet(pics, 70)
FLOOR = 62
bars = film(sheet, pics, CELL, 2, 0.4, AT, (0, FLOOR), (0.5, UP / (UP + DOWN)), dither=0.02)
# ---- the floor: tiles that light up in turns
WIDE_ = 3.5
G = Plate(232, 0, 66, 2.4 / 3.5, 2)
sx, sy = G.u, -G.v
z = 150.0 / (sy + 9)                                             # how far away
wx = sx * z / 34.0
i, j = np.floor(wx + 0.5), np.floor(z * 1.25)
a, b = wx + 0.5 - i, z * 1.25 - j
gap = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b) * 1.0) < 0.05
dim = np.clip(1.25 - z / 9.5, 0, 1) * step(96, 70, sy)
tile = wheel(chance(i, j) * 0.999)
inner = 0.55 + 0.6 * np.exp(-((a - 0.5) ** 2 + (b - 0.5) ** 2) * 5)
base = np.where(gap[..., None], rgb("#05050C"), rgb("#1A1838") * 0.7 + tile * 0.030) * (0.35 + 0.65 * dim)[..., None]
floor = G.small(base)
every_ = np.ones(floor.shape[:2], bool)
lit = []
for s in range(2):
    on = ((i + j) % 2 == s) & ~gap & (chance(i, j, 5.0) < 0.72)
    c = tile * (inner * dim * 0.80)[..., None]
    p = G.small(np.where(on[..., None], c, 0))
    lit.append((p, (G.share(on) > 0.5) & (p.max(-1) > 0.12)))
fl = Sheet([(floor, every_), *lit], 60)
ground = fl.cut(fl.rows(floor, every_, 0.02), WIDE_, 0.2, AT, (0, FLOOR), (0.5, 0))
for s, q in enumerate(lit):
    ground += fl.cut(fl.rows(*q, 0.03), WIDE_, 0.25, AT, (0, FLOOR), (0.5, 0), moves=[move("alpha", 1, (0, 1), (0.42, 0.35), (0.5, 0.05), (0.94, 0.05), (1, 1), phase=0.5 * s, ease="line")])
# ---- the stone, and what leaves it with every beat
P = Plate(122, 61, 61, K)
sp, sm = P.look(glass(P.u, P.v), tri(P.u, P.v))
ss = Sheet([(sp, sm)], 84, keep=("#FFFFFF",))
l, mid = loose(ss, ss.rows(sp, sm, 0.03), 1.45, 0.7, AT, (0, -6), P.hold)
thump = [move("scale", BEAT, (0, 1.10), (0.12, 1.06), (0.45, 0.985), (0.80, 1.0), (0.93, 1.0), (1, 1.10), ease="line")]
l["moves"] = [*thump, move("y", 1, (0, 0), (0.25, -7), (0.5, 0), (0.75, -7), (1, 0))]
waves = [path(outline(142, 2.0), c_, 0.6, AT, (0, -6), moves=[move("scale", 1, (0, 0.95), (0.9, 1.62), (0.99, 1.62), (1, 0.95), phase=p_, ease="line"), move("alpha", 1, (0, 0.75), (0.45, 0.28), (0.85, 0), (0.99, 0), (1, 0.75), phase=p_, ease="line")]) for p_, c_ in ((0, "#FFFFFF"), (0.5, "#A8D8FF"))]
halo_ = [flash(AT, (0, -6), CELL, 128, c_, 0.5, [move("alpha", 1, (0, 0.55), (0.5, 0.08), (0.94, 0.08), (1, 0.55), phase=p_, ease="line")]) for p_, c_ in ((0, "#7A4AF0"), (0.5, "#F04A9A"))]
shade = flash(AT, (0, FLOOR + 34), CELL, 60, "#05050C", 0.3, [])
notes = motes(AT, CELL, 8, 320, -190, 40, ("#FFE070", "#70E8FF", "#FF90D0", "#A0FFB0"), 0.8, 8, 4, 0.8)
write(__file__, [*bars, *ground, *halo_, *waves, l, *notes, fl and path(rect(-2000, FLOOR + 96 * CELL - 2, 4000, 2000), "#05050C", 0.2, AT)], ["#07060F", "#0D0A20", "#130E2C", "#07060F"], [0, 0.45, 0.70, 0.72], L, still=0.1)
