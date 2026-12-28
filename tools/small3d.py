"""Icons as small rendered things, followed by light. The things of a set are in tools/studio3d/<set>.py.

  python3 tools/small3d.py <set> [--fast] [name...]     writes icons-3d-<set>/large/<name>.webp and <name>-shadow.webp, and both in one, 432 by 432, icons-3d-<set>/<name>.webp"""
import importlib, json, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
import studio
from small import HEAD, MID, TAIL
F, ROOT = np.float32, studio.ROOT


def numbers(size, at, shadow):
    u = [0.0] * 64
    u[4:9] = [0, 0, 6, size, 6]
    u[9:11] = at
    u[11], u[29] = 1, 1
    s = np.array((-.52, .72, .66)); s = s / np.linalg.norm(s)
    u[12:15], u[15:18], u[18] = s, (3.0, 2.92, 2.78), .62           # one large soft light, up left
    u[30:33] = (.70, .74, .86)
    u[33:36], u[36:39], u[39] = (-.55, .62, .72), (4.2, 4.2, 4.2), .42   # the same light, as shiny things mirror it
    u[40:47] = [3.6, -.2, 2.4, .7, 13, 6.6, 3.4]                      # a weak warm one from the right
    u[51], u[52] = (1, .62) if shadow else (0, 0)
    return [float(v) for v in u]


def shoot(kind, name, jobs):
    to = studio.KEEP / f"small-{kind}"
    to.mkdir(parents=True, exist_ok=True)
    mod = importlib.import_module(kind)
    shape, look = mod.THINGS[name]
    a, b = HEAD.split("static float2 map(", 1)
    text = (ROOT / "tools/studio3d/studio.metal").read_text().replace("//ROOM", a + mod.STUFF + "static float2 map(" + b + shape + MID + "m = stuff(id, p, n);\n" + look + TAIL)
    (to / f"{name}.metal").write_text(text)
    js = [dict(w=n, h=n, spp=spp, calm=0, u=numbers(size, at, sh), out=str(to / f"{name}-{k}.raw")) for k, (n, spp, size, at, sh) in enumerate(jobs)]
    (to / f"{name}.json").write_text(json.dumps(js))
    r = subprocess.run([*studio.program(), str(to / f"{name}.metal"), str(to / f"{name}.json")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{name}: {r.stdout}{r.stderr}"[:3000])
    return [np.fromfile(j["out"], F).reshape(j["h"], j["w"], 4) for j in js]


def film(a):
    """Highlights roll off, colors stay strong."""
    a = a * .74
    l = (a * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    curve = lambda x: x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)
    k = np.clip(l / 2.2, 0, 1)
    return np.clip(a * curve(l) / np.maximum(l, 1e-5) * (.80 - .5 * k) + curve(a) * (.20 + .5 * k), 0, 1)


def make(kind, name, n=1024, spp=1024):
    out = ROOT / f"icons-3d-{kind}"
    big = out / "large"
    big.mkdir(parents=True, exist_ok=True)
    a = shoot(kind, name, [(160, 16, 3.4, (0, 0), False)])[0][..., 3] > .5   # where it is, then so close that it fills 88 percent
    y, x = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    p = 3.4 / 160
    size = max(x[-1] - x[0] + 1, y[-1] - y[0] + 1) * p / .88
    at = ((x[0] + x[-1] + 1) / 2 * p - 1.7, 1.7 - (y[0] + y[-1] + 1) / 2 * p)
    c, s = shoot(kind, name, [(n, spp, size, at, False), (n, max(spp // 4, 64), size, at, True)])
    k = np.clip(c[..., 3:], 0, 1)
    back = c[:4, :4, :3].mean((0, 1))                               # what is seen where nothing stands; it is taken out of the edges
    col = np.where(k > .004, (c[..., :3] - (1 - k) * back) / np.maximum(k, .004), 0)
    rgb = film(np.maximum(col, 0)) ** (1 / 2.2)
    im = Image.fromarray((np.concatenate([rgb, k], -1) * 255 + .5).astype(np.uint8), "RGBA")
    l = s[..., :3].mean(-1)
    l = np.asarray(Image.fromarray((np.clip(l / np.percentile(l, 98), 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 90)), F) / 255
    dark = np.clip((1 - l - .16) / .84, 0, 1)
    e = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .15), 0, 1)
    e = np.outer(e * e * (3 - 2 * e), e * e * (3 - 2 * e))          # gone before the edge, round at the corners
    dark = np.asarray(Image.fromarray((dark * e * 255).astype(np.uint8)), F) / 255 * .62
    sh = np.zeros((n, n, 4), np.uint8)
    sh[..., :3], sh[..., 3] = (16, 14, 40), dark * 255
    sh = Image.fromarray(sh, "RGBA")
    im.save(big / f"{name}.webp", "WEBP", quality=94, method=6, exact=False)
    sh.save(big / f"{name}-shadow.webp", "WEBP", quality=88, method=6)
    sh.putalpha(sh.getchannel("A").point(lambda v: round(v * .7)))
    sh.alpha_composite(im)
    sh.resize((432, 432), Image.LANCZOS).save(out / f"{name}.webp", "WEBP", quality=88, alpha_quality=100, method=6)


if __name__ == "__main__":
    kind, *names = [a for a in sys.argv[1:] if a[0] != "-"]
    for n in names or importlib.import_module(kind).THINGS:
        make(kind, n, *((512, 128) if "--fast" in sys.argv else (1024, 1024)))
        print(n, flush=True)
