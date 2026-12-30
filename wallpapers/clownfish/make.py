"""A clownfish rests among the arms of its anemone, by day and at night. reef.py builds fish, arms and water, reef.cu follows the light through them.
Needs numpy, Pillow, an NVIDIA card and its compiler, see tools/studio3d/studio_cpp.py. Drawn pictures stay in the folder REEF, if it is set, so that only the rest is done again.
Then run tools/build.py."""
import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image
from two import both
import reef

F, L = np.float32, np.array([.2126, .7152, .0722])
light = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ L


def drawn(n, w, h):
    room = os.environ.get("REEF"); p = [pathlib.Path(room or ".") / f"f-{n}{e}.npy" for e in ("", "-first")]
    if room and p[0].exists(): return [np.load(q) for q in p]
    a = reef.draw(n, w, h, 400, int(os.environ.get("STUDIO_CARD", 0)))
    if room: [np.save(q, x) for q, x in zip(p, a)]
    return a


def calm(a):
    """By day the water behind the clock is deep enough for white letters, 4.65 to 1, and nobody sees where that ends."""
    h = a.shape[0]; y = (np.arange(h) + .5) / h; g = np.ones(h); u = int(h * .27)
    for _ in range(4):
        row = np.percentile(light(np.clip(reef.develop((a[:u] * g[:u, None, None]).astype(F)), 0, 1)), 99.8, axis=1); g[:u] *= np.minimum(1, .1690 / row) ** .9
        t = np.clip((y[u:] - .27) / .20, 0, 1); g[u:] = g[u - 1] + (1 - g[u - 1]) * t * t * (3 - 2 * t)
    r = int(h * .05); k = np.exp(-.5 * (np.arange(-r, r + 1) / (r / 2.5)) ** 2); k /= k.sum(); g = np.convolve(np.pad(g, r, mode="edge"), k, "valid")[:, None]
    return (a * np.stack([g ** 1.12, g, g ** .9], -1)).astype(F)


def paint(name, i, over):
    w, h = {"tall": (1082, 2342), "wide": (2200, 1400)}[name]; a, m = drawn({"tall1": "near", "tall3": "night", "wide1": "wide", "wide3": "widenight"}[f"{name}{i}"], w, h)
    im = np.asarray(reef.finish(calm(a) if i == 1 else a), F) / 255; seen = np.clip(m[..., 3] / 32, 0, 1); near = np.clip((m[..., 0] / np.maximum(m[..., 3], 1e-6) - .025) / .024, 0, 1)
    return im ** 2.2, seen, seen * near


if __name__ == "__main__":
    both(__file__, {"name": "At Home in the Anemone", "category": "nature", "about": "A clownfish rests among the soft arms of its anemone. At night the water grows dark, and it stays where it is safe.", "added": "2026-12-30",
                    "tags": ["clownfish", "fish", "anemone", "sea", "reef", "water", "calm", "realistic", "day and night"]}, paint, {"tall": .3091, "wide": .3064}, over=1.0, jobs=1, quality=92)
