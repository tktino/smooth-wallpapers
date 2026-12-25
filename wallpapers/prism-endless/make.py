"""Writes live.json: an endless flight into the stone, where every stone has another one inside. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT = 3.7, (0.5, 0.61)
R = 45                                                           # pixels from the middle to the rim
P = Plate(2 * R, R, R, R)
u, v = P.u, P.v
N, Q, TWIST = 24, 0.60, 34.0                                      # each stone is Q as big as the one around it, and turned a little
r = np.hypot(u, v)
grain = P.grain()
pics = []
for f in range(N):
    t = f / N
    c = np.zeros((*u.shape, 3), F)
    for k in range(-2, 9):                                       # from the biggest to the smallest
        z = k - t
        s = 1.02 * Q ** z
        if s < 0.010:
            break
        a, b = spin(u, v, z * TWIST)
        a, b = a / s, b / s
        d = tri(a, b)
        on = d < 0
        if not on.any():
            continue
        hue = np.arctan2(b, a) / 6.28319 + z * 0.31
        col = wheel(hue) * (0.80 + 0.30 * np.sin(np.hypot(a, b) * 9))[..., None]
        band = np.clip(-d / 0.24, 0, 1)
        g = glassy(d, col, P.px / s, 0.0, 0.24)
        g = g * (0.30 + 0.85 * np.exp(-((band - 0.35) / 0.42) ** 2))[..., None]
        g = g + V(1.5, 1.5, 1.7) * (np.exp(-((d + 0.215) / 0.012) ** 2) * 0.55)[..., None]      # the inner edge
        dark = step(-0.22, -0.26, d)
        g = mix(g, rgb("#0A0618") * 0.6 + col * 0.05, dark)
        c = np.where(on[..., None], g, c)
    far = np.exp(-(r / 0.16) ** 2)
    c = mix(c, V(2.2, 2.2, 2.5), far * 0.9)
    c = c * step(1.0, 0.72, r)[..., None]
    p = P.small(c)
    pics.append((p, p.max(-1) + grain * 0.14 > 0.13))
sheet = Sheet(pics, 80, keep=("#FFFFFF",))
tunnel = film(sheet, pics, CELL, 3, 0.4, AT, (0, 0), P.hold, dither=0.05)
sparks = []
for i in range(18):
    a = i * 2.39996
    k = (2, 3, 4)[i % 3]
    far = 150 + 30 * float(chance(i, 3.0))
    ex, ey = math.cos(a) * far, math.sin(a) * far
    ps = i * 0.381 % 1
    sparks.append(pixels(["xx", "xx"] if i % 4 == 0 else ["x"], {"x": ("#FFFFFF", "#FFE070", "#70E8FF", "#FF90D0", "#A0FFB0")[i % 5]}, CELL * 0.9, 0.7, AT, (0, 0), moves=[move("x", k, *[(q, ex * q ** 2.6) for q in (0, 0.2, 0.4, 0.55, 0.7, 0.85, 1)], phase=ps, ease="line"), move("y", k, *[(q, ey * q ** 2.6) for q in (0, 0.2, 0.4, 0.55, 0.7, 0.85, 1)], phase=ps, ease="line"), move("alpha", k, (0, 0), (0.3, 0.7), (0.75, 1), (1, 0), phase=ps, ease="line")]))
write(__file__, [*tunnel, *sparks], ["#07050F", "#0C081C", "#07050F"], [0, 0.6, 1], L, still=1)
