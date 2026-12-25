"""Does a wallpaper leave the time on the home screen alone? Used by build.py; by itself it prints what it finds, worst first:
python3 tools/clock.py [ids...]
The clock and the date of Smooth Launcher stand in BOX, in white. The launcher darkens the picture behind them, but only as much as the still picture needs."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageFilter

BOX = (0.08, 0.045, 0.92, 0.255)      # left, top, right, bottom, as shares of the screen
NIGHT = np.array([7, 12, 30]) / 255
W, H, MOMENTS = 216, 480, 16
ROOT = pathlib.Path(__file__).resolve().parents[1] / "wallpapers"


def box(a):
    h, w = a.shape[:2]
    return a[int(BOX[1] * h):int(BOX[3] * h), int(BOX[0] * w):int(BOX[2] * w)]


def light(a):
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]      # without @: on a Mac it warns about nothing


def shade(still):
    """As the launcher does it: 4.5 to 1 behind the date, over the brightest spot."""
    a = np.asarray(still.filter(ImageFilter.BoxBlur(1)), float) / 255
    a = box(a).reshape(-1, 3)
    c, f = a[light(a).argmax()], 0.0
    while f < 1 and 1.05 / (light(c * (1 - f) + NIGHT * f) + 0.05) < 4.5:
        f += 0.02
    return min(f, 1)


def judge(pics, fronts, still):
    """front: how much of the place is covered. dim: the lowest contrast of the digits. busy: hard edges behind them. stir: how much changes there."""
    f = shade(still)
    seen = [box(np.asarray(p, float) / 255) * (1 - f) + NIGHT * f for p in pics]
    lum = [light(a) for a in seen]
    tone = [116 * np.cbrt(np.maximum(v, 0.0001)) - 16 for v in lum]
    edge = [np.maximum(np.abs(np.diff(t, axis=0))[:, :-1], np.abs(np.diff(t, axis=1))[:-1]) for t in tone]
    front = max([float((box(np.asarray(p))[..., 3] > 40).mean()) for p in fronts] or [0])
    return {"front": round(100 * front, 1), "dim": round(min(1.05 / (float(np.percentile(v, 99.8)) + 0.05) for v in lum), 1), "busy": round(max(100 * float((e > 7).mean()) for e in edge), 1),
            "stir": round(max([100 * float((np.abs(a - b) > 9).mean()) for a, b in zip(tone, tone[1:])] or [0]), 1)}


def look(name, file="live.json", o=None):
    """o: a live wallpaper that is not in a file of its own."""
    d = ROOT / name
    if o or (d / file).exists():
        from smooth_live import Live
        l = Live(o or d / file)
        times = [l.o["loop"] * i / MOMENTS for i in range(MOMENTS)] if "loop" in l.o else [2.7 * i for i in range(MOMENTS)]
        return judge([l.draw(W, H, t).convert("RGB") for t in times], [l.draw(W, H, t, front=True) for t in times], l.draw(W, H, l.still).convert("RGB"))
    out = []
    for p in sorted(d.glob("tall*.webp")):
        im = Image.open(p).convert("RGB")
        w = round(im.height * W / H)
        im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height)).resize((W, H))
        g = d / ("front-" + p.name)
        fr = Image.open(g).convert("RGBA") if g.exists() else None
        if fr:
            k = round(fr.width * 1.0)
            full = Image.new("RGBA", (k, round(k * Image.open(p).height / Image.open(p).width)))
            full.paste(fr, (0, 0))
            w = round(full.height * W / H)
            fr = full.crop(((full.width - w) // 2, 0, (full.width + w) // 2, full.height)).resize((W, H))
        out.append(judge([im], [fr] if fr else [], im))
    return {k: (min if k == "dim" else max)(o[k] for o in out) for k in out[0]}


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    ids = sys.argv[1:] or sorted(p.parent.name for p in ROOT.glob("*/make.py"))
    with ProcessPoolExecutor(6) as p:
        for i, r in sorted(zip(ids, p.map(look, ids)), key=lambda v: (-v[1]["front"], v[1]["dim"], -v[1]["busy"])):
            print(f"{i:24}", *(f"{k} {v:<6}" for k, v in r.items()))
