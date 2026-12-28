"""Amber: the 61 glass things of Glass Shelf in amber, for the theme Amber Glass. Violet turns to cognac, blue to amber, cyan to honey, what glows stays light.
python3 tools/styles/ambers.py <folder>   writes 61 pictures, 432 by 432. Nothing is added to the icon sets."""
import pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2] / "icons"
HUES, TO = [0, 40, 60, 170, 190, 225, 265, 300, 360], [24, 48, 49, 48, 46, 35, 24, 20, 24]
LIGHT = [0, 60, 180, 200, 225, 265, 300, 360], [1, 1, 1, 1.05, 1.03, .92, .9, 1]


def amber(im):
    a = np.asarray(im.convert("RGBA"), float) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a[..., :3].max(-1); d = mx - a[..., :3].min(-1) + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    seen = .3 * r + .59 * g + .11 * b                             # blue looks darker than amber: part of the light is what the eye saw
    H = np.interp(h, HUES, TO) / 60; V = np.clip((mx * .55 + seen * .855) ** .78 * np.interp(h, *LIGHT), 0, 1); Z = np.clip(d / (mx + 1e-6) * 1.05, 0, .95)
    o = np.stack([V, V * (1 - Z * (1 - H)), V * (1 - Z)], -1)
    return Image.fromarray(np.uint8(np.clip(np.dstack([o, a[..., 3]]), 0, 1) * 255 + .5))


def one(job):
    p, to = job; amber(Image.open(p)).save(to / p.name, "WEBP", quality=90, method=5, alpha_quality=100); return (to / p.name).stat().st_size


if __name__ == "__main__":
    to = pathlib.Path(sys.argv[1]); to.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        l = list(pool.map(one, [(p, to) for p in sorted((ROOT / "glass-shelf").glob("*.webp"))]))
    print(len(l), "pictures,", sum(l) // 1024, "KB")
