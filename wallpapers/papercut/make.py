"""Renders a valley cut from nine sheets of paper. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

SHEETS = ["#FFE9C4", "#FFD3A0", "#FDB387", "#F58E78", "#DD6A74", "#B34C74", "#81396F", "#532B60", "#2C1C47"]
def fiber(W, H, seed):
    r = np.random.RandomState(seed).normal(0, 1, (H, W)).astype(np.float32)
    f = sum(np.roll(r, (a, b), (0, 1)) for a in range(3) for b in range(3))
    return 0.022 * f / f.std()
for name, size in PICTURE.items():
    W, H = size
    u = min(W, H)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (x - W / 2) / u, y / H
    ratio = H / u
    col = np.broadcast_to(rgb("#FFF6E0"), (H, W, 3)) * (1 + fiber(W, H, 1))[..., None]
    depth = np.zeros((H, W), np.float32)
    def lay(mask, color, k, lift, seed):
        """Puts a sheet on the pile: its shade first, then the sheet with a bright cut edge."""
        global col, depth
        m = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
        far = np.asarray(m.filter(ImageFilter.GaussianBlur(lift * u * 0.022)), np.float32) / 255
        near = np.asarray(m.filter(ImageFilter.GaussianBlur(lift * u * 0.005)), np.float32) / 255
        dx, dy = int(lift * u * 0.012), int(lift * u * 0.020)
        far, near = np.roll(far, (-dy, dx), (0, 1)), np.roll(near, (-dy // 3, dx // 3), (0, 1))
        col = col * (1 - 0.42 * np.maximum(far, 0.7 * near))[..., None]
        edge = np.clip(mask - np.roll(mask, (max(1, int(u * 0.0016)), 0), (0, 1)), 0, 1)[..., None]
        sheet = rgb(color) * (1 + fiber(W, H, seed) + 0.05 * (1 - Y))[..., None] * (1 - 0.0) + edge * 0.22
        col = col * (1 - mask[..., None]) + sheet * mask[..., None]
        depth = depth * (1 - mask) + k * mask
    aa = lambda d: np.clip(d * u + 0.5, 0, 1)          # d in short sides, inside when positive
    disc = lambda cx, cy, r: aa(r - np.hypot(X - cx, (Y - cy) * ratio))
    sx, sy = (0.12, 0.30) if name == "tall" else (0.30, 0.34)
    for i, r in enumerate((0.42, 0.31)):
        lay(disc(sx, sy, r), ("#FFF0CE", "#FFE3AE")[i], 0.03 + 0.03 * i, 0.5, 60 + i)
    lay(disc(sx, sy, 0.185), "#FF8F5E", 0.10, 0.9, 63)
    r = np.random.RandomState(11)
    for i, c in enumerate(SHEETS[1:]):
        f = i / 7
        base = (0.44 + 0.50 * f ** 1.12) if name == "tall" else (0.46 + 0.50 * f ** 1.05)
        tall = 0.17 * (1 - 0.45 * f)
        n = fbm(X * (1.6 + 1.0 * f) + 7 * i, np.zeros_like(X) + 3.1 * i, 3, 100 + i)
        ridge = fbm(X * (1.3 + 0.5 * f) + 3 * i, np.zeros_like(X) + 9.0 * i, 2, 140 + i, True) if i < 4 else n
        top = base * ratio - tall * (0.9 * ridge + 0.5 * n + 0.2)
        d = Y * ratio - top
        if i >= 4:                                                    # trees cut from the same sheet
            step_ = (0.085, 0.10, 0.13, 0.17)[i - 4]
            for k in range(int(-2.2 / step_), int(2.2 / step_)):
                rr = np.random.RandomState(1000 * i + k + 500)
                cx, size_ = (k + rr.uniform(-0.3, 0.3)) * step_, step_ * rr.uniform(0.8, 1.7)
                if rr.rand() < 0.25 or abs(cx) > W / u / 2 + 0.2:
                    continue
                col_ = min(W - 1, max(0, int((cx * u) + W / 2)))
                foot = top[0, col_] + 0.02
                t = (Y * ratio - (foot - size_ * 1.5)) / (size_ * 1.5)       # 0 at the tip, 1 at the foot
                saw = 0.30 * size_ * t * (0.72 + 0.42 * ((t * 4.0) % 1))
                d = np.maximum(d, np.where((t > 0) & (t < 1), np.minimum(saw - np.abs(X - cx), 9), -9))
        lay(aa(d), c, 0.22 + 0.76 * f, 0.7 + 0.9 * f, 80 + i)
        if i == 1:
            for cx, cy, s in (((-0.24, 0.20, 1.0), (0.34, 0.135, 0.75)) if name == "tall" else ((-0.35, 0.20, 1.0), (0.62, 0.16, 0.8))):
                cloud = np.maximum.reduce([np.minimum(rr * s - np.hypot(X - cx - ox * s, (Y - cy) * ratio), 0.012 * s - (Y - cy) * ratio + 0.02 * s) for ox, rr in ((-0.11, 0.05), (-0.04, 0.085), (0.05, 0.07), (0.12, 0.045))])
                lay(aa(cloud), "#FFFBF0", 0.16, 0.8, 70)
        if i == 3:
            for bx, by, s in ((-0.06, 0.36, 1.0), (0.03, 0.335, 0.7), (-0.15, 0.325, 0.6)):
                q, p = (X - bx) / s, (Y - by) * ratio / s
                wing = 0.006 * (1 - np.abs(q) / 0.05) - np.abs(p + 0.035 * np.sin(np.clip(np.abs(q) / 0.05, 0, 1) * np.pi) * 0.7)
                lay(aa(np.where(np.abs(q) < 0.05, wing * s, -1)), "#532B60", 0.42, 0.3, 75)
    save(np.clip(col, 0, 1), pathlib.Path(__file__).with_name(f"{name}.webp"), size)
    save_depth(depth, pathlib.Path(__file__).with_name(f"depth-{name}.webp"))
