"""Icons as small real things, followed by light: tools/studio3d/objects.py says what they are.

  python3 tools/soft3d.py [--fast] [--world=pastel|night|real|clay] [name...]     writes icons-3d/large/<name>.webp and <name>-shadow.webp, and both in one, 432 by 432, icons-3d/<name>.webp; without names, or with --sheet, also icons-3d/sheet.webp"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import studio
from dress import font, FONTS
import crafted
import glass
from objects import HEAD, MID, OBJECTS, TAIL, look_of
F, ROOT = np.float32, studio.ROOT
OUT = ROOT / "icons-3d"
BIG = OUT / "large"
WORLD = ""


def world(name):
    """Other colors for the same things: pastel or night, in a folder of their own."""
    global WORLD, OUT, BIG
    WORLD, OUT = name, ROOT / (f"icons-3d-{name}" if name else "icons-3d")
    BIG = OUT / "large"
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
    shape, look = crafted.WORLDS[WORLD][1][name] if WORLD in crafted.WORLDS else OBJECTS[name]
    bare = name
    name += "-" + WORLD if WORLD else ""
    jobs_ = [numbers(size, at, sh) for n, spp, size, at, sh in jobs]
    text = (ROOT / "tools/studio3d/studio.metal").read_text()
    if WORLD in crafted.WORLDS:                                    # shapes of their own, and what they are made of
        a, b = HEAD.split("static float2 map(", 1)
        text = text.replace("//ROOM", a + crafted.WORLDS[WORLD][0] + "static float2 map(" + b + shape + MID + look + TAIL)
    elif WORLD == "night" and bare in glass.GLASS:
        shape, *g = glass.GLASS[bare]
        a, b = HEAD.split("static float2 map(", 1)
        text = glass.program(text).replace("//ROOM", a + glass.HEAD + "static float2 map(" + b + shape + MID + glass.look_of(*g) + TAIL)
        for j in jobs_:                                            # no window to mirror: the long light on the glass is enough
            j[36:39] = [0, 0, 0]
    else:
        text = text.replace("//ROOM", HEAD + shape + MID + look_of(look, WORLD) + TAIL)
    (to / f"{name}.metal").write_text(text)
    js = [dict(w=n, h=n, spp=spp, calm=0, u=jobs_[k], out=str(to / f"{name}-{k}.raw")) for k, (n, spp, size, at, sh) in enumerate(jobs)]
    (to / f"{name}.json").write_text(json.dumps(js))
    r = subprocess.run([*studio.program(), str(to / f"{name}.metal"), str(to / f"{name}.json")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{name}: {r.stdout}{r.stderr}"[:3000])
    return [np.fromfile(j["out"], F).reshape(j["h"], j["w"], 4) for j in js]


def app(name):
    """For the launcher: 432 by 432 with a weak shadow in the picture itself."""
    a = Image.open(BIG / f"{name.lower()}-shadow.webp").convert("RGBA")
    a.putalpha(a.getchannel("A").point(lambda v: round(v * .7)))
    a.alpha_composite(Image.open(BIG / f"{name.lower()}.webp").convert("RGBA"))
    f = OUT / f"{name.lower()}.webp"
    a.resize((432, 432), Image.LANCZOS).save(f, "WEBP", quality=80 if WORLD == "night" else 88, alpha_quality=100, method=6)
    # Transparency is stored without loss: with fewer levels a soft shadow turns into rings.
    v = np.asarray(Image.open(f).convert("RGBA"))[..., 3]
    n = len(np.unique(v[(v > 0) & (v < 128)]))
    if n < 60:
        raise SystemExit(f"{f}: only {n} levels in the shadow, it needs 60")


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
    clear = getattr(crafted, "CLEAR", {}).get(name) if WORLD == "real" else None
    if clear:                                                       # seen again without its glass: where only glass stands, the ground shines through
        things = crafted.WORLDS[WORLD][1]; whole = things[name]
        things[name] = (whole[0].replace(", 20)", " + 9.0, 20)"), whole[1])
        try:
            bare = np.clip(shoot(name, [(n, 64, size, at, False)])[0][..., 3:], 0, 1)
        finally:
            things[name] = whole
        solid = bare + (1 - bare) * clear                           # its highlights and its edge stay
        l = c[..., :3].mean(-1, keepdims=True); l0 = np.median(l[(k > .9) & (bare < .1)]); edge = np.asarray(Image.fromarray((k[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 130)), F)[..., None] / 255
        shine = np.clip((l - l0 * 1.12) / (l0 * .5), 0, 1); rim = np.clip((1 - edge) * 2.0, 0, 1)
        thin = np.maximum(solid, np.maximum(shine, rim * .8) * (1 - bare))
    back = c[:4, :4, :3].mean((0, 1))                               # what is seen where nothing stands; it is taken out of the edges
    col = np.where(k > .004, (c[..., :3] - (1 - k) * back) / np.maximum(k, .004), 0)
    rgb = film(np.maximum(col, 0)) ** (1 / 2.2)
    if clear:                                                       # the edge away from the light is darker, so that the glass can be seen on white too
        wide = np.asarray(Image.fromarray((k[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 80)), F)[..., None] / 255
        gy, gx = np.mgrid[:n, :n] / n - .5; away = np.clip(.45 + 1.1 * gx + .5 * gy, 0, 1)[..., None]
        dim = np.clip((1 - wide) * 2.6, 0, 1) * away * (1 - bare); rgb = rgb * (1 - dim) + np.array([.07, .13, .25], F) * dim
        k = k * np.clip(np.maximum(thin, dim), 0, 1)
    im = Image.fromarray((np.concatenate([rgb, k], -1) * 255 + .5).astype(np.uint8), "RGBA")
    l = s[..., :3].mean(-1)
    l = np.asarray(Image.fromarray((np.clip(l / np.percentile(l, 98), 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 90)), F) / 255
    dark = np.clip((1 - l - .16) / .84, 0, 1)      # the ground is never evenly lit: what is only a little darker is no shadow
    e = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .15), 0, 1)
    e = np.outer(e * e * (3 - 2 * e), e * e * (3 - 2 * e))                # gone before the edge, round at the corners
    dark = np.asarray(Image.fromarray((dark * e * 255).astype(np.uint8)), F) / 255 * .62
    sh = np.zeros((n, n, 4), np.uint8)
    sh[..., :3], sh[..., 3] = (16, 14, 40), dark * 255
    BIG.mkdir(parents=True, exist_ok=True)
    im.save(BIG / f"{name.lower()}.webp", "WEBP", quality=94, method=6, exact=False)
    Image.fromarray(sh, "RGBA").save(BIG / f"{name.lower()}-shadow.webp", "WEBP", quality=88, method=6)
    app(name)


def share(im):
    """How much of the outline stands out 3 to 1 from what lies beside it, as icons-drawn/check.html of the drawn icons measures it. In percent, on light, near black and middle ground."""
    a = np.asarray(im.convert("RGBa").resize((192, 192), Image.BOX).convert("RGBA"), float) / 255
    to = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    al, out = a[..., 3], []
    for B in (.93, .004, .18):
        g = 1.055 * B ** (1 / 2.4) - .055 if B > .0031308 else 12.92 * B
        L = to(a[..., :3] * al[..., None] + g * (1 - al[..., None])) @ [.2126, .7152, .0722]
        q = (np.maximum(L, B) + .05) / (np.minimum(L, B) + .05)
        n = ok = 0
        for y in range(6, 186):
            for x in range(6, 186):
                if al[y, x] < 110 / 255:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if al[y + 3 * dy, x + 3 * dx] < 20 / 255:
                        n += 1
                        ok += any(al[y - dy * z, x - dx * z] > 60 / 255 and q[y - dy * z, x - dx * z] >= 3 for z in range(4))
                        break
        out.append(round(100 * ok / n))
    return out


STEPS = ["Phone Messages Camera Music Maps Weather Clock Photos", "Mail Calendar Video Browser Files Settings Store Notes Calculator Games",
         "Health Contacts Wallet Bank Shopping Food Flights Car Train Travel Fitness",
         "News Books Recorder Podcasts Radio TV Translate School Drawing Recipes", "Coffee Tickets Flashlight Compass Scanner Passwords Security Assistant Search Downloads",
         "Cloud Home People Pets Plants Sleep Calm Sports Work Gifts Tasks Meetings"]


def sheet(k=0):
    W, m, big = 2480, 60, 236
    names = STEPS[k].split()
    im = Image.new("RGB", (W, 900), "#EEF1F8")
    d = ImageDraw.Draw(im)
    both = {}
    for n in names:
        a = Image.open(BIG / f"{n.lower()}-shadow.webp").convert("RGBA")
        a.alpha_composite(Image.open(BIG / f"{n.lower()}.webp").convert("RGBA"))
        both[n] = a
    d.text((m, 36), "Soft 3D" + (f", step {k + 1}" if k else ""), "#1F2640", font("Inter", 40, 700))
    step = (W - 2 * m) / len(names)
    for i, (n, a) in enumerate(both.items()):
        x = round(m + step * (i + .5))
        b = a.resize((big, big), Image.LANCZOS)
        im.paste(b, (x - big // 2, 104), b)
        d.text((x, 376), n, "#1F2640", font("Inter", 27, 600), "mm")
    busy = Image.new("RGB", (W - 2 * m, 140))
    for j in range(8):                                             # a colorful picture behind each, at the size of a phone
        w = Image.open(ROOT / BUSY[j % len(BUSY)]).convert("RGB")
        w = w.resize((620, round(w.height * 620 / w.width))).crop((140, int(w.height * 620 / w.width * .42), 435, int(w.height * 620 / w.width * .42) + 140))
        busy.paste(w, (j * 295, 0))
    for r, g in enumerate(("#FFFFFF", "#0A0C14", busy)):
        y = 420 + r * 156
        t = Image.new("RGB", (W - 2 * m, 140), g) if isinstance(g, str) else g.copy()
        for i, a in enumerate(both.values()):
            b = a.resize((48, 48), Image.LANCZOS).resize((96, 96), Image.LANCZOS)     # truly 48 pixels, shown twice as large
            t.paste(b, (round(step * (i + .5)) - 48, 22), b)
        c = Image.new("L", t.size); ImageDraw.Draw(c).rounded_rectangle((0, 0, t.width - 1, t.height - 1), 26, 255)
        im.paste(t, (m, y), c)
    im.save(OUT / ("sheet.webp" if k == 0 else f"sheet-{k + 1}.webp"), "WEBP", quality=92, method=6)
    return im


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a[0] != "-"]
    for a in sys.argv[1:]:
        if a.startswith("--world="):
            world(a[8:])
    fast = "--fast" in sys.argv
    for n in names or ([] if "--sheet" in sys.argv else crafted.WORLDS[WORLD][1] if WORLD in crafted.WORLDS else OBJECTS):
        make(n, *((512, 128) if fast else (1024, 1024)))
        print(n, flush=True)
    if not names and WORLD not in crafted.WORLDS:
        for k in range(len(STEPS)):
            sheet(k)
        for n in OBJECTS:
            print(n, share(Image.open(BIG / f"{n.lower()}.webp")))
