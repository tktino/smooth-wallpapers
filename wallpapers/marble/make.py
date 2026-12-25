"""Renders ink and gold in stone: noise that bends noise. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

for name, size in PICTURE.items():
    W, H = size
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / 1440 * (1.0 if name == "tall" else 0.95)
    x, y = x * 0.82 + y * 0.42, y * 0.9 - x * 0.35
    a, b = fbm(x * 1.2, y * 1.2, 3, 1), fbm(x * 1.2 + 5, y * 1.2 + 2, 3, 9)
    c, d = fbm(x * 1.1 + 1.5 * a, y * 1.1 + 1.5 * b, 4, 17), fbm(x * 1.1 + 1.5 * a + 8, y * 1.1 + 1.5 * b + 3, 4, 25)
    v = fbm(x * 0.95 + 1.5 * c, y * 0.95 + 1.5 * d, 5, 33)
    col = ramp(np.clip(0.5 + 0.95 * v, 0, 1), [(0, "#04222B"), (0.22, "#0A4450"), (0.42, "#17707A"), (0.55, "#6FB3AC"), (0.66, "#E9E4D4"), (0.8, "#F7F1E4"), (1, "#C9D8CF")])
    # Gold runs where two colors meet, thick and thin.
    line = np.abs(v - 0.10 - 0.02 * fbm(x * 9, y * 9, 3, 50))
    wide = 0.006 + 0.020 * np.clip(0.4 + fbm(x * 2.2, y * 2.2, 4, 44), 0, 1)
    gold = step(1.25, 0.8, line / wide) * step(-0.45, -0.10, fbm(x * 1.4, y * 1.4, 3, 47))
    fine = step(0.0055, 0.003, np.abs(v + 0.16)) * step(-0.05, 0.25, a)
    # Light over the relief.
    h = v * 0.09 + 0.045 * np.sqrt(np.clip(1 - (line / wide) ** 2, 0, 1)) * (gold > 0.02)
    gy, gx = np.gradient(h * 1440)
    n = 1 / np.sqrt(gx * gx * 0.10 + gy * gy * 0.10 + 1)
    lit = np.clip((-gx * 0.316 * -0.5 - gy * 0.316 * -0.62 + 0.62) * n, 0, 1.4)
    spark = 0.5 + 0.5 * fbm(x * 60, y * 60, 2, 61)
    gleam = ramp(np.clip(0.15 + 0.62 * lit + 0.25 * spark, 0, 1), [(0, "#6E4A18"), (0.45, "#C08F3C"), (0.75, "#EBC878"), (1, "#FFF3C8")])
    col = col * (0.80 + 0.30 * lit)[..., None]
    k = np.clip(gold + 0.7 * fine, 0, 1)[..., None]
    col = col * (1 - k) + gleam * k
    save(grain(col, 0.008), pathlib.Path(__file__).with_name(f"{name}.webp"), size)
    save_depth(soft(np.repeat(np.clip(0.42 + 0.75 * v, 0, 1)[..., None], 3, -1), 14)[..., 0] * 0.8 + 0.2 * k[..., 0], pathlib.Path(__file__).with_name(f"depth-{name}.webp"))
