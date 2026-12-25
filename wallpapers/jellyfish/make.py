"""Writes live.json: Three jellyfish breathe in the last light from above; their bells open and close, long threads trail behind. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24

AT, C = (0.5, 0.60), 5 / 3
WAT = ["#0E1E58", "#122C70", "#1A2E78", "#0A1238"] if not DAY else ["#2A7AB8", "#1E68A8", "#1A5490", "#123A70"]
kit.OWN.update(WAT)
N = 8


def jelly(k, tone, s=1.0, seed=0):
    """One picture of the bell: glass one can look through, with a bright edge, ribs, a heart of light and frilled arms."""
    W, H = round(74 * s), round(150 * s)
    yy, xx = (np.mgrid[0:H * 3, 0:W * 3].astype(F) + 0.5) / 3
    x, y = (xx - W / 2) / s, yy / s - 6
    t = 6.28319 * k / N
    beat = 0.5 - 0.5 * math.cos(t)                                # 0 open, 1 pressed together
    wide = 31 - 7 * beat
    high = 30 + 5 * beat
    hem = high + 2.0 * np.cos(x / wide * 9) * (1 - 0.4 * beat)
    u = np.clip(y / high, 0, 1.2)
    half = wide * np.sqrt(np.clip(1 - (1 - np.clip(u, 0, 1)) ** 2.3, 0, 1)) * (1 - 0.16 * beat * np.clip(u - 0.6, 0, 1) * 2.5)
    q = np.abs(x) / np.maximum(half, 0.5)
    bell = (y > 0) & (y < hem) & (q < 1)
    dark, mid, light, core = [rgb(c) for c in tone]
    out = np.zeros((*x.shape, 3), F)
    a = np.zeros(x.shape, F)
    rim = np.clip((q - 0.55) / 0.45, 0, 1) ** 1.6
    top_ = np.exp(-((x + 9) / 9) ** 2 - ((y - 7) / 5) ** 2)
    rib = np.abs(np.modf(np.abs(np.arcsin(np.clip(x / np.maximum(half, 1), -1, 1)) * 3.8 + 20.5))[0] - 0.5) < 0.07
    c = mix(dark, mid, np.clip(0.25 + rim * 0.9 + 0.3 * u, 0, 1))
    c = mix(c, np.broadcast_to(light, c.shape), np.clip(rim ** 2 * 0.75 + top_ * 0.9 + rib * 0.30 + (np.abs(y - hem + 2) < 1.3) * 0.8, 0, 1))
    heart = np.exp(-(x / 12) ** 2 - ((y - high * 0.60) / 7) ** 2)
    R = np.hypot(x / 1.5, y - high * 0.50)                       # its four rings, seen from the side
    lobes = np.exp(-((np.abs(np.abs(x) - 4.2) - 3.4) / 1.5) ** 2 - ((y - high * 0.50) / 4.0) ** 2) + 0.8 * np.exp(-((np.abs(x) - 13) / 2.0) ** 2 - ((y - high * 0.56) / 3.4) ** 2)
    c = mix(c, np.broadcast_to(core, c.shape), np.clip(heart * 0.55 + lobes * 0.45, 0, 1))
    out[bell], a[bell] = c[bell], 1
    # frilled arms in the middle
    for i in range(4):
        cx = (i - 1.5) * 6.5 * (1 - 0.25 * beat) + 4.5 * np.sin(y / 15 - t + i * 1.3) * np.clip((y - high) / 45, 0, 1)
        w = (3.6 + 1.5 * np.sin(y / 3.1 + i * 2 - t * 2)) * np.clip(1.10 - (y - high * 0.6) / (72 + 9 * (i % 2)), 0, 1)
        on = (np.abs(x - cx) < w) & (y > high * 0.75) & ~bell
        e = np.abs(x - cx) / np.maximum(w, 0.3)
        cc = mix(mid, light, np.clip(e * 1.1 + 0.25 * np.sin(y / 2.2 + i), 0, 1))
        out[on], a[on] = cc[on], 1
    # thin threads
    for i in range(10):
        b = (i - 4.5) / 4.5
        cx = b * wide * 0.92 + (5 + 3 * abs(b)) * np.sin(y / 21 - t + i * 0.9) * np.clip((y - high) / 40, 0, 1.3) - b * 5 * beat * np.clip((y - high) / 60, 0, 1)
        on = (np.abs(x - cx) < 0.62) & (y > hem - 1) & (y < 134 - 14 * ((i * 0.618 + seed) % 1)) & ~bell & (a < 0.5)
        dots = np.modf(y / 6 + i * 0.3)[0] < 0.22
        cc = np.where(dots[..., None], light, mid)
        out[on], a[on] = cc[on], 1
    m = a.reshape(H, 3, W, 3).mean((1, 3))
    p = (out * a[..., None]).reshape(H, 3, W, 3, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(p, 0, 1) ** (1 / 2.2), m > 0.36


T = [("#3A2A8A", "#8A5AD0", "#F0C0FF", "#FF9AC8"), ("#1A4A98", "#3A9AD8", "#C0F4FF", "#FFE0A0"), ("#6A2A78", "#D05A98", "#FFD0D8", "#FFE8A8")]
if DAY:
    T = [("#4A5AB8", "#A88AE8", "#FFFFFF", "#FFB0D8"), ("#2A7AB8", "#6AC8F0", "#FFFFFF", "#FFF0B0"), ("#9A5AA8", "#F090B8", "#FFFFFF", "#FFF0C0")]
SET = [(-38, -78, 1.0, 0, 6, 0.0, 0.55), (92, 40, 0.74, 1, 6, 0.4, 0.50), (-104, 118, 0.60, 2, 4, 0.2, 0.45)]
layers = []
ray = "#8AA8FF" if not DAY else "#C8F0FF"
kit.OWN.add(ray)
for i in range(6):
    w, h = 28 + 8 * (i % 3), 170
    rows = ["".join("x" if BAYER[j % 4, k % 4] + 0.5 < 0.75 * min(1, j / 30) * (1 - j / h) * (1 - abs(2 * (k - 0.5 * w) / w)) else "." for k in range(w)) for j in range(h)]
    layers.append(dict(pixels(rows, {"x": ray}, 2.6, 0.05, AT, (-230 + 90 * i, -270), alpha=0.30, moves=[move("alpha", (8, 12, 6)[i % 3], 0.10, 0.30, 0.10, phase=i * 0.3 % 1), move("turn", 12, 16, 19, 16, phase=i * 0.2)]), _glow="fire"))
for x0, y0, s, t, every, ph, dep in SET:
    P = [jelly(k, T[t], s, t * 0.3) for k in range(N)]
    sh = Sheet(P, 30)
    kit.OWN.update(sh.ink.values())
    # it rises a little with every beat and sinks again; over all it stays in its place
    drift_ = [move("y", every, 12 * s, -14 * s, 12 * s, phase=ph + 0.12), move("x", 24, -14, 16, -14, phase=ph), move("turn", 24, -5, 6, -5, phase=ph + 0.2), move("y", 24, -18, 20, -18, phase=ph + 0.5)]
    layers += halo(AT, [(x0, y0 - 40 * s, round(130 * s))], T[t][1], 0.40, every=every, depth=dep - 0.05, levels=4, alpha=(0.5, 1, 0.5))
    for q, (a, b) in enumerate(P):
        k = [(0, 1), (1 / N, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / N, 1), (1, 1)] if q == N - 1 else [(0, 0), (q / N, 1), ((q + 1) / N, 0), (1, 0)]
        layers.append(lone(sh.rows(a, b), sh.ink, C, dep, AT, (x0, y0), (0.5, 0.45), alpha=0.94, moves=[*drift_, move("alpha", every, *k, phase=ph, ease="step")]))
# small things that float in the water and shine
kit.OWN.update(["#A8D8FF", "#E8C8FF"])
for i in range(20):
    layers.append(dict(pixels([["x"], [".x.", "xxx", ".x."]][i % 5 == 0], {"x": ("#A8D8FF", "#E8C8FF")[i % 2]}, C * (0.6 + 0.25 * (i % 3)), 0.2 + 0.05 * (i % 9), AT, (round(-200 + 400 * ((i * 0.618) % 1), 1), round(-190 + 460 * ((i * i * 0.382 + 0.1) % 1), 1)), moves=[move("y", 12, 14, -14, 14, phase=i * 0.38 % 1), move("x", 24, -10, 12, -10, phase=i * 0.21 % 1), move("alpha", (4, 6, 8)[i % 3], 0.1, 0.9, 0.1, phase=i * 0.27 % 1)]), _glow="fire"))
write(__file__, fit(layers), WAT, [0, 0.30, 0.55, 1], L, still=2.0)
