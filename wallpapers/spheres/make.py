"""Renders a bowl of glazed spheres in soft light, one ray for each pixel. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

INKS = ["#F27D6A", "#F9C46B", "#F6E9D8", "#6FB7B0", "#2F6A80", "#F2B5B0", "#D9583F", "#A9D3C4"]
def pack(wide, high, seed):
    """Spheres that do not touch: large ones first, small ones into the gaps."""
    r, out = np.random.RandomState(seed), []
    for size, tries in ((0.21, 60), (0.15, 200), (0.10, 700), (0.062, 2500), (0.035, 5000)):
        for _ in range(tries):
            s = size * r.uniform(0.85, 1.15)
            p = np.array([r.uniform(-0.1, wide + 0.1), r.uniform(-0.1, high + 0.1), r.uniform(-0.28, 0.12) - s * 0.4])
            if all(np.hypot(*(p[:2] - q[0][:2])) > (s + q[1]) * 0.86 and np.linalg.norm(p - q[0]) > s + q[1] + 0.002 for q in out):
                out.append((p, s, INKS[r.randint(len(INKS))], r.rand() < 0.14))
    return out
SUN = np.array([-0.45, -0.62, 0.64], np.float32)
def room(d):
    """What the glaze mirrors: a warm room with a large window."""
    up = np.clip(0.5 - 0.5 * d[..., 1], 0, 1)
    o = ramp(up, [(0, "#4A3A48"), (0.45, "#C9A79A"), (0.7, "#F3DCCB"), (1, "#FFF6EA")])
    a, b = d[..., 0] / np.maximum(d[..., 2] + 1.2, 0.2) + 0.42, d[..., 1] / np.maximum(d[..., 2] + 1.2, 0.2) + 0.46
    win = step(0.20, 0.185, np.abs(a)) * step(0.24, 0.225, np.abs(b)) * step(0.008, 0.014, np.abs(a)) * step(0.008, 0.014, np.abs(b - 0.03))
    return o + win[..., None] * np.array([1.9, 1.8, 1.65], np.float32)
for name, size in PICTURE.items():
    W, H = size[0] * 5 // 4, size[1] * 5 // 4
    u = min(W, H)
    balls = pack(W / u, H / u, 5 if name == "tall" else 8)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / u
    zed, who = np.full((H, W), -0.55, np.float32), np.full((H, W), -1, np.int32)
    for i, (c, s, _, _) in enumerate(balls):
        x0, x1, y0, y1 = [int(np.clip(v * u, 0, m)) for v, m in ((c[0] - s, W), (c[0] + s + 2 / u, W), (c[1] - s, H), (c[1] + s + 2 / u, H))]
        if x1 <= x0 or y1 <= y0:
            continue
        q = s * s - (xx[y0:y1, x0:x1] - c[0]) ** 2 - (yy[y0:y1, x0:x1] - c[1]) ** 2
        z = c[2] + np.sqrt(np.clip(q, 0, None))
        m = (q > 0) & (z > zed[y0:y1, x0:x1])
        zed[y0:y1, x0:x1][m], who[y0:y1, x0:x1][m] = z[m], i
    P = np.dstack([xx, yy, zed])
    C, S = np.array([b[0] for b in balls] + [[0, 0, 0]], np.float32), np.array([b[1] for b in balls] + [1], np.float32)
    N = (P - C[who]) / S[who][..., None]
    N[who < 0] = (0, 0, 1)
    base = np.array([rgb(b[2]) for b in balls] + [rgb("#D98F7C")], np.float32)[who]
    metal = np.array([b[3] for b in balls] + [False])[who][..., None]
    ao, shade = np.ones((H, W), np.float32), np.ones((H, W), np.float32)
    for c, s, _, _ in balls:                              # what each sphere takes from its neighbours
        R = s * 3.2
        x0, x1, y0, y1 = [int(np.clip(v * u, 0, m)) for v, m in ((c[0] - R, W), (c[0] + R, W), (c[1] - R, H), (c[1] + R, H))]
        if x1 <= x0 or y1 <= y0:
            continue
        w = np.s_[y0:y1, x0:x1]
        d = c.astype(np.float32) - P[w]
        l = np.sqrt((d * d).sum(-1)) + 1e-5
        own = l < s * 1.0005
        cosine = np.clip((d * N[w]).sum(-1) / l, 0, 1)
        ao[w] *= np.where(own, 1, 1 - np.clip(cosine * (s / l) ** 2, 0, 0.92))
        t = (d @ SUN)
        off = np.sqrt(np.clip(l * l - t * t, 0, None))
        shade[w] *= np.where(own | (t <= 0), 1, 1 - 0.95 * step(s * 1.0 + 0.10 * t + 0.004, s * 1.0 - 0.16 * t - 0.004, off) * step(s * 3.1, s * 1.7, l))
    lit = np.clip(N @ SUN, 0, 1) * shade
    amb = ramp(np.clip(0.5 - 0.5 * N[..., 1], 0, 1), [(0, "#A67C80"), (1, "#F2E9EE")])
    V = np.array([0, 0, 1], np.float32)
    mir = 2 * N[..., 2:3] * N - V
    fresnel = 0.045 + 0.7 * (1 - np.clip(N[..., 2:3], 0, 1)) ** 4
    env = room(mir) * (0.25 + 0.75 * ao[..., None])
    warm = base * (amb * ao[..., None] * 0.62 + np.array([1.0, 0.93, 0.82], np.float32) * lit[..., None] * 0.80) + base * base * (1 - ao[..., None]) * 0.22
    col = np.where(metal, env * rgb("#E9B96A") * 0.95, warm + env * fresnel)
    floor = who < 0
    col[floor] = (rgb("#C97F70") * (0.42 * ao[..., None] + 0.45 * shade[..., None]))[floor]
    col = 1 - np.exp(-1.55 * np.clip(col, 0, None) ** 1.12)
    save(grain(col, 0.006), pathlib.Path(__file__).with_name(f"{name}.webp"), size, 90)
    save_depth((zed + 0.5) / 0.75, pathlib.Path(__file__).with_name(f"depth-{name}.webp"))
