"""Makes the wall or the sky behind the clock deeper in a finished scene, so that white is 4.5 to 1 on it. What stands in front keeps its light.

  python3 tools/deepen.py <wallpaper>…       in every light where it is needed
  python3 tools/deepen.py <wallpaper>:5.2    to 5.2 to 1 instead of 4.75
  python3 tools/deepen.py <wallpaper>::.5    and down to half a picture below the peak, where .24 would leave a bright band

For rendered scenes, which are not painted again for this. Needs numpy and Pillow. Run it once on the pictures as they were rendered, then tools/build.py and tools/themes.py."""
import json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]; GOAL = 4.75


def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def back(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def lum(a): return a @ np.array([.2126, .7152, .0722])


def deepen(name, goal=GOAL, reach=.24):
    d = ROOT / "wallpapers" / name; m = json.loads((d / "wallpaper.json").read_text())
    with ProcessPoolExecutor(3) as p: print("\n".join(p.map(one, [(d, l[s], l.get("front" + s.title()), m["peak"][s][1], goal, reach) for l in m["lights"] for s in ("tall", "wide") if s in l])))


def one(job):
    d, tall, front, peak, goal, reach = job; im = Image.open(d / tall).convert("RGB"); a = lin(np.asarray(im, float) / 255); h, w = a.shape[:2]
    cut = Image.new("L", im.size)                                    # the front layer holds only the upper part of the picture
    if front: cut.paste(Image.open(d / front).convert("RGBA").getchannel("A"), (0, 0))
    if not cut.getbbox(): return f"{d.name} {tall}: NOT DONE. Its front layer is empty, so nothing says what stands in front: change the color of the sky where the picture is painted"
    see = 1 - np.asarray(cut, float) / 255; clear = np.asarray(cut.filter(ImageFilter.MaxFilter(9))) < 8
    y = np.arange(h) / h; soft = lin(np.asarray(im.filter(ImageFilter.BoxBlur(2)), float) / 255); top = lum(soft); zone = (y < peak + .03)[:, None] & clear
    most = 1.05 / goal - .05; now = np.percentile(top[zone], 99.3)
    if now <= most: return f"{d.name} {tall}: fine as it is, {1.05 / (now + .05):.1f} to 1"
    # half of it by less light on all of the wall, half by holding back the brightest: so a patch of sun stays a patch of sun
    less = (most / now) ** .55; l = lum(a) * less; lo, hi = .01, 50.0
    def held(v, c): return v * (1 + (v / c) ** 2) ** -.5
    for _ in range(40):
        c = (lo * hi) ** .5
        if held(now * less, c) > most: hi = c
        else: lo = c
    k = less * held(l, lo) / np.maximum(l, 1e-6)
    fade = np.interp(y, [peak + .03, min(peak + reach, .8)], [1, 0]); fade = (fade * fade * (3 - 2 * fade))[:, None]; k = 1 - (1 - k) * fade * see
    grain = np.random.RandomState(2).uniform(-.5, .5, (h, w, 1)); out = Image.fromarray(np.uint8(np.clip(back(a * k[..., None]) * 255 + .5 + grain, 0, 255)))
    if front:
        f = np.asarray(Image.open(d / front).convert("RGBA")).copy(); f[..., :3] = np.where(f[..., 3:] < 255, np.asarray(out)[:len(f)], f[..., :3])     # half clear places show the new wall, too
        Image.fromarray(f).save(d / front, "WEBP", quality=92, method=6)
    out.save(d / tall, "WEBP", quality=92, method=6); return f"{d.name} {tall}: from {1.05 / (now + .05):.1f} to {goal} to 1"


if __name__ == "__main__":
    for n in sys.argv[1:]:
        n, g, r = (n.split(":") + ["", ""])[:3]; deepen(n, float(g or GOAL), float(r or .24))
