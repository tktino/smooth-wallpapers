"""Icons as small real things, followed by light: tools/studio3d/objects.py says what they are.

  python3 tools/soft3d.py [--fast] [name...]     writes icons-3d/<name>.webp and <name>-shadow.webp; without names, or with --sheet, also icons-3d/sheet.webp"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import studio
from dress import font, FONTS
from objects import HEAD, MID, OBJECTS, TAIL
F, ROOT = np.float32, studio.ROOT
OUT = ROOT / "icons-3d"
BUSY = [next(str(q.relative_to(ROOT)) for q in sorted((ROOT / "wallpapers" / n).glob("*.webp"), key=lambda q: ("tall" not in q.name or "front" in q.name or "depth" in q.name, q.name))) for n in "festival-of-colors coral-reef neon-rain garden-of-roses sushi-belt lanterns butterfly-garden circuit-city".split()]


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


def shoot(name, jobs):
    to = studio.KEEP / "things"
    to.mkdir(parents=True, exist_ok=True)
    shape, look = OBJECTS[name]
    (to / f"{name}.metal").write_text((ROOT / "tools/studio3d/studio.metal").read_text().replace("//ROOM", HEAD + shape + MID + look + TAIL))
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


def make(name, n=1024, spp=1024):
    a = shoot(name, [(160, 16, 3.4, (0, 0), False)])[0][..., 3] > .5   # where it is, then so close that it fills 88 percent
    y, x = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    p = 3.4 / 160
    size = max(x[-1] - x[0] + 1, y[-1] - y[0] + 1) * p / .88
    at = ((x[0] + x[-1] + 1) / 2 * p - 1.7, 1.7 - (y[0] + y[-1] + 1) / 2 * p)
    c, s = shoot(name, [(n, spp, size, at, False), (n, max(spp // 4, 64), size, at, True)])
    k = np.clip(c[..., 3:], 0, 1)
    back = c[:4, :4, :3].mean((0, 1))                               # what is seen where nothing stands; it is taken out of the edges
    col = np.where(k > .004, (c[..., :3] - (1 - k) * back) / np.maximum(k, .004), 0)
    rgb = film(np.maximum(col, 0)) ** (1 / 2.2)
    im = Image.fromarray((np.concatenate([rgb, k], -1) * 255 + .5).astype(np.uint8), "RGBA")
    l = s[..., :3].mean(-1)
    l = np.asarray(Image.fromarray((np.clip(l / np.percentile(l, 98), 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 90)), F) / 255
    dark = np.clip((1 - l - .16) / .84, 0, 1)      # the ground is never evenly lit: what is only a little darker is no shadow
    e = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .15), 0, 1)
    e = np.outer(e * e * (3 - 2 * e), e * e * (3 - 2 * e))                # gone before the edge, round at the corners
    dark = np.asarray(Image.fromarray((dark * e * 255).astype(np.uint8)), F) / 255 * .62
    sh = np.zeros((n, n, 4), np.uint8)
    sh[..., :3], sh[..., 3] = (16, 14, 40), dark * 255
    OUT.mkdir(exist_ok=True)
    im.save(OUT / f"{name.lower()}.webp", "WEBP", quality=94, method=6, exact=False)
    Image.fromarray(sh, "RGBA").save(OUT / f"{name.lower()}-shadow.webp", "WEBP", quality=88, method=6)


def sheet():
    W, m, big = 2480, 60, 236
    im = Image.new("RGB", (W, 900), "#EEF1F8")
    d = ImageDraw.Draw(im)
    both = {}
    for n in OBJECTS:
        a = Image.open(OUT / f"{n.lower()}-shadow.webp").convert("RGBA")
        a.alpha_composite(Image.open(OUT / f"{n.lower()}.webp").convert("RGBA"))
        both[n] = a
    d.text((m, 36), "Soft 3D", "#1F2640", font("Inter", 40, 700))
    step = (W - 2 * m) / len(OBJECTS)
    for i, (n, a) in enumerate(both.items()):
        x = round(m + step * (i + .5))
        b = a.resize((big, big), Image.LANCZOS)
        im.paste(b, (x - big // 2, 104), b)
        d.text((x, 376), n, "#1F2640", font("Inter", 27, 600), "mm")
    busy = Image.new("RGB", (W - 2 * m, 140))
    for k in range(8):                                             # a colorful picture behind each, at the size of a phone
        w = Image.open(ROOT / BUSY[k % len(BUSY)]).convert("RGB")
        w = w.resize((620, round(w.height * 620 / w.width))).crop((140, int(w.height * 620 / w.width * .42), 435, int(w.height * 620 / w.width * .42) + 140))
        busy.paste(w, (k * 295, 0))
    for r, g in enumerate(("#FFFFFF", "#0A0C14", busy)):
        y = 420 + r * 156
        t = Image.new("RGB", (W - 2 * m, 140), g) if isinstance(g, str) else g.copy()
        for i, a in enumerate(both.values()):
            b = a.resize((48, 48), Image.LANCZOS).resize((96, 96), Image.LANCZOS)     # truly 48 pixels, shown twice as large
            t.paste(b, (round(step * (i + .5)) - 48, 22), b)
        c = Image.new("L", t.size); ImageDraw.Draw(c).rounded_rectangle((0, 0, t.width - 1, t.height - 1), 26, 255)
        im.paste(t, (m, y), c)
    im.save(OUT / "sheet.webp", "WEBP", quality=92, method=6)
    return im


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a[0] != "-"]
    fast = "--fast" in sys.argv
    for n in names or ([] if "--sheet" in sys.argv else OBJECTS):
        make(n, *((512, 128) if fast else (1024, 1024)))
        print(n, flush=True)
    if not names:
        sheet()
