"""python3 tools/rim.py <folder with the 61 pictures as drawn> <set>...   lays a thin edge around each thing, in its own color made darker, and writes icons/<set>/
Used for Little Town, whose pale floors were lost on a light ground. Give it the pictures as drawn, never those that have the edge already."""
import pathlib, sys
import numpy as np
from PIL import Image
from icons import JOBS, blur


def rim(im, width=1.5, dark=.60, size=.975):
    k = round(im.width * size); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.paste(im.resize((k, k), Image.LANCZOS), ((im.width - k) // 2,) * 2)
    p = np.asarray(o).astype(np.float32) / 255; a = p[..., 3]; r = width * im.width / 108
    edge = np.clip((blur(np.clip((a - .5) / .3, 0, 1), r * .55) - .06) / .10, 0, 1)
    top = p[..., :3].max(-1); m = np.clip((a - .6) / .3, 0, 1) * np.clip((top - .45) / .15, 0, 1) * (.12 + top - p[..., :3].min(-1))      # bright and colorful parts say the color
    c = np.dstack([blur(p[..., i] * m, r * 2.6) for i in range(3)]) / (blur(m, r * 2.6) + 1e-5)[..., None]; g = c.mean(-1, keepdims=True)
    return Image.alpha_composite(Image.fromarray((np.dstack([np.clip(g + (c - g) * 1.25, 0, 1) * dark, edge]) * 255 + .5).astype(np.uint8)), o)


if __name__ == "__main__":
    for s in sys.argv[2:]:
        for j in JOBS:
            rim(Image.open(pathlib.Path(sys.argv[1]) / f"{j}.webp").convert("RGBA")).save(pathlib.Path(__file__).resolve().parents[1] / "icons" / s / f"{j}.webp", "WEBP", quality=92, alpha_quality=100, method=6)
