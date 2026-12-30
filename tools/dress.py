"""How a theme is put on, as docs/THEMES.md says: plates, signs, cards and the dock. The launcher does the same.
python3 tools/dress.py <theme> [folder]   draws a whole home by day and by night, to look at."""
import hashlib, json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from drawing import Drawings
from icons import edged

ROOT = pathlib.Path(__file__).resolve().parents[1]
FULL, SEEN = 108, 72                                              # an adaptive icon and the part of it that its mask shows


def hexes(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


# ---- Signs for things every phone has. Made here, for pictures of a home only: on a phone the app brings its own.
def bend(p, *q, n=14):
    """A curve from p on: 2 points for a quadratic one, 3 for a cubic one."""
    out = []
    for i in range(1, n + 1):
        t, u = i / n, 1 - i / n
        out.append(tuple(u * u * p[k] + 2 * u * t * q[0][k] + t * t * q[1][k] if len(q) == 2 else u ** 3 * p[k] + 3 * u * u * t * q[0][k] + 3 * u * t * t * q[1][k] + t ** 3 * q[2][k] for k in (0, 1)))
    return out


def ring(cx, cy, rx, ry=None, a=0, b=360, n=48):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def frame(l, t, r, b, c):
    out = []
    for cx, cy, a in ((r - c, t + c, -90), (r - c, b - c, 0), (l + c, b - c, 90), (l + c, t + c, 180)):
        out += ring(cx, cy, c, a=a, b=a + 90, n=8)
    return out + out[:1]


def signs():
    ph = [(6.5, 3.5), (9.5, 4), (10.8, 8.3), (8.6, 10.2)]
    ph += bend(ph[-1], (10.4, 13.7), (13.8, 15.4)) + [(15.7, 13.2), (20, 14.5), (20.5, 17.5)]
    ph += bend(ph[-1], (20.3, 20.5), (17.5, 20.5)) + bend((17.5, 20.5), (4, 19.5), (3.5, 6.5)) + bend((3.5, 6.5), (3.6, 3.7), (6.5, 3.5))
    pin = bend((12, 21.5), (8, 16.6), (5.2, 13.4), (5.2, 9.6)) + ring(12, 9.6, 6.8, a=180, b=360) + bend((18.8, 9.6), (18.8, 13.4), (16, 16.6), (12, 21.5))
    return {  # lines, then filled shapes
        "phone": ([ph], []),
        "messages": ([ring(12, 11.5, 9, 8, a=150, b=476) + [(3.4, 20.8)] + ring(12, 11.5, 9, 8, a=150, b=151, n=1)], []),
        "camera": ([frame(2.5, 7, 21.5, 20, 3.5), ring(12, 13.5, 3.6), [(8, 7), (9.5, 4.2), (14.5, 4.2), (16, 7)]], []),
        "browser": ([ring(12, 12, 9), ring(12, 12, 4, 9), [(3.4, 12), (20.6, 12)]], []),
        "calendar": ([frame(4, 5.5, 20, 20, 3), [(4, 10), (20, 10)], [(8.5, 3.5), (8.5, 7)], [(15.5, 3.5), (15.5, 7)]], []),
        "photos": ([frame(3, 4, 21, 20, 3.5), [(4, 17.6), (9.3, 11), (12.7, 15.2), (15, 12.6), (20, 17.6)]], [ring(15.8, 8.4, 1.6)]),
        "maps": ([pin], [ring(12, 9.6, 2.4)]),
        "clock": ([ring(12, 12, 9), [(12, 7), (12, 12), (15.5, 14)]], []),
        "mail": ([frame(3, 5, 21, 19, 3), [(4.2, 7.2), (12, 13.2), (19.8, 7.2)]], []),
        "music": ([[(9, 17.5), (9, 5), (19.5, 3), (19.5, 15.5)], ring(6.3, 17.7, 2.7), ring(16.8, 15.7, 2.7)], []),
        "search": ([ring(10.5, 10.5, 6), [(15, 15), (20, 20)]], []),
        "shop": ([[(5, 8), (19, 8), (20, 20.5), (4, 20.5), (5, 8)], ring(12, 8, 3.5, 4.5, a=180, b=360)], [])}


def mark(name, n, size=0.36):
    """The one-colored picture an app brings, n by n for the whole 108 units."""
    k, up = n * size / 24, 4
    im = Image.new("L", (n * up, n * up))
    d = ImageDraw.Draw(im)
    at = lambda p: ((n / 2 + (p[0] - 12) * k) * up, (n / 2 + (p[1] - 12) * k) * up)
    lines, full = signs()[name]
    w = 2 * k * up
    for l in lines:
        q = [at(p) for p in l]
        d.line(q, 255, round(w), "curve")
        for x, y in q:
            d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 255)
    for l in full:
        d.polygon([at(p) for p in l], 255)
    return im.resize((n, n), Image.LANCZOS)


# ---- Putting it on
def outline(shape, n):
    """Some of the launcher's shapes, as a mask of n by n."""
    s = n * 4
    im = Image.new("L", (s, s))
    d = ImageDraw.Draw(im)
    if shape == "Circle":
        d.ellipse((0, 0, s - 1, s - 1), 255)
    elif shape in ("Soft", "Square"):
        d.rounded_rectangle((0, 0, s - 1, s - 1), s * (0.2 if shape == "Soft" else 0.1), 255)
    elif shape == "Arch":
        d.rounded_rectangle((0, 0, s - 1, s * 0.7), s * 0.5, 255, corners=(True, True, False, False))
        d.rounded_rectangle((0, s * 0.45, s - 1, s - 1), s * 0.16, 255)
    elif shape == "Flower":
        d.polygon([(s / 2 + s * (0.475 + 0.025 * math.cos(8 * t)) * math.cos(t), s / 2 + s * (0.475 + 0.025 * math.cos(8 * t)) * math.sin(t)) for t in (math.tau * i / 200 for i in range(200))], 255)
    elif shape == "Gem":
        d.polygon([(s * a, s * b) for a, b in ((0.27, 0), (0.73, 0), (1, 0.27), (1, 0.73), (0.73, 1), (0.27, 1), (0, 0.73), (0, 0.27))], 255)
        im = im.filter(ImageFilter.GaussianBlur(s * 0.03)).point(lambda v: 255 if v > 127 else 0)
    else:                                                         # Smooth
        e = 5.0 if shape == "Smooth" else 2.8
        d.polygon([(s / 2 + s / 2 * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), s / 2 + s / 2 * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in (math.tau * i / 240 for i in range(240))], 255)
    return im.resize((n, n), Image.LANCZOS)


def stitched(m, across, down):
    """The sign on a grid: a place is filled when half of it is."""
    small = m.resize((across, down), Image.BOX).point(lambda v: 255 if v > 104 else 0)
    return small.resize(m.size, Image.NEAREST)


def light(im):
    a = np.asarray(im.convert("RGB"), float) / 255
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return (a * [0.2126, 0.7152, 0.0722]).sum(-1)


def contrast(a, b):
    a, b = np.maximum(a, b), np.minimum(a, b)
    return (a + 0.05) / (b + 0.05)


class Dress:
    """One theme in one light."""

    def __init__(self, folder, part):
        self.d, self.o = folder, json.loads((folder / "theme.json").read_text())
        self.p, self.shape = self.o[part], self.o["shape"]
        self.kept, self.set = {}, None
        if self.o.get("icons"):                                   # drawn icons are worn in place of the plates
            self.set = next(x[part] for x in json.loads((ROOT / "icons/sets.json").read_text())["sets"] if x["id"] == self.o["icons"])
            self.all = Drawings(json.loads((ROOT / "icons/drawings.json").read_text())) if "look" in self.set else None

    def pic(self, name):
        if name not in self.kept:
            self.kept[name] = Image.open(self.d / name).convert("RGBA")
        return self.kept[name]

    def plate(self, app):
        """Always the same one for an app."""
        l = self.p["plates"]
        return self.pic(l[int(hashlib.sha256(app.encode()).hexdigest()[:8], 16) % len(l)])

    def drawn(self, job, px, dark):
        """The drawing of a set. [dark] is what it stands on: on home the wallpaper, in the dock the dock."""
        if self.all:
            return self.all.icon(job, self.set["look"], px, dark)
        im = Image.open(ROOT / "icons" / self.o["icons"] / ("night" if self.set["drawn"] == "night" else "") / f"{job}.webp").convert("RGBA").resize((px, px), Image.LANCZOS)
        return edged(im, self.set["halo"], dark) if "halo" in self.set else im      # the soft edge that a set may ask for

    def sign(self, m):
        """The one-colored picture of an app, made of the material of the theme. On a clear ground."""
        s, n = self.p["sign"], m.width
        if "grid" in s:
            m = stitched(m, *s["grid"])
        out = Image.new("RGBA", m.size)
        k = n / FULL
        if s.get("shadow"):
            soft = ImageChops.offset(m, 0, round(0.9 * k)).filter(ImageFilter.GaussianBlur(1.1 * k))
            dark = Image.new("RGBA", m.size, hexes(s.get("dark", "#000000")))
            dark.putalpha(soft.point(lambda v: round(v * s["shadow"])))
            out = Image.alpha_composite(out, dark)
        if s.get("rim"):                                          # a line around it: a turned edge, a lead line
            wide = m.filter(ImageFilter.GaussianBlur(s["rim"]["width"] * k * 0.62)).point(lambda v: max(0, min(255, (v - 22) * 9)))
            line = Image.new("RGBA", m.size, hexes(s["rim"]["color"]))
            line.putalpha(wide)
            out = Image.alpha_composite(out, line)
        body = self.pic(s["image"]).resize(m.size, Image.LANCZOS).copy() if "image" in s else Image.new("RGBA", m.size, hexes(s["color"]))
        if s.get("edge"):                                         # light from above on a sign that stands out, from below on one that is pressed in
            a = np.asarray(m.filter(ImageFilter.GaussianBlur(0.55 * k)), float) / 255
            g = (np.roll(a, round(0.5 * k), 0) - np.roll(a, -round(0.5 * k), 0)) * -s["edge"]
            b = np.asarray(body, float).copy()
            b[..., :3] = np.clip(b[..., :3] + g[..., None] * 150, 0, 255)
            body = Image.fromarray(b.astype(np.uint8))
        body.putalpha(ImageChops.multiply(body.getchannel("A"), m))
        return Image.alpha_composite(out, body)

    def icon(self, app, px, mono=None, own=None):
        """px: how large it stands on home. mono: the one-colored picture of the app. own: its whole icon, when it has no such picture."""
        n = round(px * FULL / SEEN)
        im = self.plate(app).resize((n, n), Image.LANCZOS)
        if mono is not None:
            im = Image.alpha_composite(im, self.sign(mono if mono.width == n else mono.resize((n, n), Image.LANCZOS)))
        cut = (n - px) // 2
        im = im.crop((cut, cut, cut + px, cut + px))
        if mono is None and own is not None:                      # whole, in its own colors, smaller
            q = round(px * 0.62)
            o, c = own.convert("RGBA").resize((q, q), Image.LANCZOS), outline(self.shape, q)
            sh = Image.new("L", (px, px))
            sh.paste(c, ((px - q) // 2, (px - q) // 2 + round(px * 0.02)))
            dark = Image.new("RGBA", (px, px), (0, 0, 0, 255))
            dark.putalpha(sh.filter(ImageFilter.GaussianBlur(px * 0.025)).point(lambda v: v // 2))
            im = Image.alpha_composite(im, dark)
            o.putalpha(ImageChops.multiply(o.getchannel("A"), c))
            im.alpha_composite(o, ((px - q) // 2, (px - q) // 2))
        im.putalpha(ImageChops.multiply(im.getchannel("A"), outline(self.shape, px)))
        return im

    def card(self, w, h, radius, unit, what="card"):
        """A widget or the dock: a tile that repeats, and a border in nine parts. unit: pixels for one unit."""
        c = self.p.get(what) or self.p["card"]
        tile, k = self.pic(c["tile"]), unit / 3
        t = tile.resize((max(1, round(tile.width * k)), max(1, round(tile.height * k))), Image.LANCZOS)
        im = Image.new("RGBA", (w, h))
        for y in range(0, h, t.height):
            for x in range(0, w, t.width):
                im.paste(t, (x, y))
        if "border" in c:
            b, s = self.pic(c["border"]), c["slice"]
            half = min(w, h) / 2; radius = half if radius >= half * .95 else radius      # as in the launcher: nearly round is round, or a hair of the middle would show between the corners
            z = radius / c["corner"] if what == "card" or "corner" in c else k
            q = min(round(s * z), w // 2, h // 2)
            m = min(s, round(q / z))                                 # a dock can be too low for the whole corner: then the picture is cut, not squeezed, as in the launcher, or its line would leave the edge
            mid = b.width - 2 * s
            at = [(0, 0, m, m), (b.width - m, 0, b.width, m), (0, b.height - m, m, b.height), (b.width - m, b.height - m, b.width, b.height)]
            for box, x, y in zip(at, (0, w - q, 0, w - q), (0, 0, h - q, h - q)):
                im.alpha_composite(b.crop(box).resize((q, q), Image.LANCZOS), (x, y))
            for long, flat in ((w - 2 * q, True), (h - 2 * q, False)):   # the parts between repeat a whole number of times
                if long <= 0:
                    continue
                n = max(1, round(long / (mid * z)))
                for i in range(n):
                    a, e = round(long * i / n), round(long * (i + 1) / n)
                    for far in (0, 1):
                        box = (s, far * (b.height - m), s + mid, far * (b.height - m) + m) if flat else (far * (b.width - m), s, far * (b.width - m) + m, s + mid)
                        part = b.crop(box).resize((e - a, q) if flat else (q, e - a), Image.LANCZOS)
                        im.alpha_composite(part, (q + a, far * (h - q)) if flat else (far * (w - q), q + a))
        m = Image.new("L", (w * 2, h * 2))
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius * 2, 255)
        im.putalpha(m.resize((w, h), Image.LANCZOS))
        return im


# ---- A whole home, to look at
FONTS = sorted(ROOT.parent.glob("*/app/src/main/assets/fonts"))      # of a launcher beside this repository, if there is one


def font(name, size, weight=600):
    f = FONTS[0] / (name.lower().replace(" ", "") + ".ttf") if FONTS else None
    if not f or not f.exists():
        return ImageFont.load_default(size)
    f = ImageFont.truetype(str(f), round(size))
    try:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([max(a["minimum"], min(a["maximum"], weight)) if b"eight" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode()) else a["default"] for a in axes])
    except OSError:
        pass
    return f


def under(im, thing, x, y, unit, much=0.36, far=5):
    """Puts something on home, with its shadow."""
    a = Image.new("L", im.size)
    a.paste(thing.getchannel("A"), (x, y + round(far * 0.7 * unit)))
    dark = Image.new("RGBA", im.size, (6, 8, 16, 255))
    dark.putalpha(a.filter(ImageFilter.GaussianBlur(far * unit)).point(lambda v: round(v * much)))
    im.alpha_composite(dark)
    im.alpha_composite(thing, (x, y))


def home(folder, part, wall, time="10:24", front=None, peak=0.29):
    """1080 by 2340, as on a phone with 393 units across."""
    W, H = 1080, 2340
    u = W / 393
    t = Dress(folder, part)
    k = max(W / wall.width, H / wall.height)
    fit = lambda q: q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
    im = fit(wall.convert("RGBA"))
    ox = (im.width - W) // 2
    im = im.crop((ox, 0, ox + W, H))
    # The launcher darkens what is behind the clock until white can be read on it.
    a = np.asarray(im.convert("RGB").resize((216, 468), Image.BOX), float) / 255
    top = a[int(468 * 0.045):int(468 * 0.255), 17:199].reshape(-1, 3)
    worst = top[(top * [0.2126, 0.7152, 0.0722]).sum(1).argmax()]
    f = 0.0
    lum = lambda c: float((np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) @ [0.2126, 0.7152, 0.0722])
    while f < 1 and 1.05 / (lum(worst * (1 - f) + np.array([7, 12, 30]) / 255 * f) + 0.05) < 4.5:
        f += 0.02
    fade = Image.fromarray(np.clip(np.interp(np.arange(H) / H, [0, 0.26, 0.40], [1, 1, 0]) * f * 255, 0, 255).astype(np.uint8)[:, None].repeat(W, 1))
    dark = Image.new("RGBA", (W, H), (7, 12, 30, 255))
    dark.putalpha(fade)
    im.alpha_composite(dark)
    d = ImageDraw.Draw(im)
    name = t.o["font"]
    d.text((W / 2, 165), "Sunday, December 27", "white", font(name, 17 * u, 600), "mm")
    size = 150
    while True:                                                   # as wide as the launcher sets it, down to the top of the subject
        q = font(name, size * u, 600)
        if d.textlength(time, q) < W * 0.74:
            break
        size -= 2
    box = d.textbbox((0, 0), time, q, "ls")
    tall = (H * peak + 26) - 215
    digits = Image.new("RGBA", (box[2] - box[0] + 8, box[3] - box[1] + 8))
    ImageDraw.Draw(digits).text((4 - box[0], 4 - box[1]), time, "white", q, "ls")
    digits = digits.resize((digits.width, round(min(tall, digits.height * 1.5))), Image.LANCZOS)
    im.alpha_composite(digits, ((W - digits.width) // 2, round(H * peak + 26) - digits.height))
    if front is not None:                                         # what stands before the clock
        fr = fit(front.convert("RGBA"))
        fr = fr.crop((ox, 0, ox + W, fr.height))
        im.alpha_composite(fr)
    ink = t.p["ink"]
    side, gap = round(66 * u), round((W - 2 * 28 * u - 4 * 66 * u) / 3)
    left = round(28 * u)
    c = round(164 * u)
    y = 1020
    for i in (0, 1):
        x = left if i == 0 else W - left - c
        card = t.card(c, c, round(t.o["corner"] * u), u)
        q = ImageDraw.Draw(card)
        e = round((t.p["card"].get("inset", 16)) * u)
        if i == 0:
            q.text((e, e - 2), "Sunday", t.p["accent"], font(name, 17 * u, 700), "la")
            q.text((e - 4, e + 18 * u), "27", ink, font(name, 46 * u, 600), "la")
            q.text((e, c - e - 20 * u), "Lunch with Mina", ink, font("Inter", 15 * u, 700), "lb")
            q.text((e, c - e), "1:00 PM", ink, font("Inter", 14.5 * u, 500), "lb")
        else:
            q.text((e - 2, e - 4), "82", ink, font(name, 40 * u, 600), "la")
            r = 19 * u
            cx, cy = c - e - r, e + r
            faint = Image.new("RGBA", card.size)
            ImageDraw.Draw(faint).arc((cx - r, cy - r, cx + r, cy + r), 0, 360, hexes(ink, 60), round(6 * u))
            card.alpha_composite(faint)
            q.arc((cx - r, cy - r, cx + r, cy + r), -90, 205, t.p["accent"], round(6 * u))
            q.text((e, c - e - 20 * u), "Battery", ink, font("Inter", 15 * u, 700), "lb")
            q.text((e, c - e), "Good to go", ink, font("Inter", 14.5 * u, 500), "lb")
        under(im, card, x, y, u)
    rows = (("calendar", "Calendar"), ("photos", "Photos"), ("maps", "Maps"), ("clock", "Clock")), (("mail", "Mail"), ("music", "Music"), ("shop", "Shopping"), (None, "Chess"))
    y += c + round(26 * u)
    n = round(side * FULL / SEEN)
    label = font("Inter", 13 * u, 600)
    dim = lambda q: float(light(q.convert("RGB")).mean()) < 0.11   # where the launcher takes the light rim
    behind = dim(im.crop((left, y, W - left, y + 2 * side + round(38 * u))))

    def one(s, app, dark):
        if t.set:
            return t.drawn({"shop": "shopping", None: "games"}.get(s, s), side, dark)
        return t.icon(app, side, mark(s, n)) if s else t.icon(app, side, own=stranger(side))
    for r_ in rows:
        for i, (s, word) in enumerate(r_):
            x = left + i * (side + gap)
            ic = one(s, word + "@home" if s else word, behind)
            under(im, ic, x, y, u, 0.34, 3.5)
            w = ImageDraw.Draw(im).textlength(word, label)
            tag = Image.new("RGBA", im.size)
            ImageDraw.Draw(tag).rounded_rectangle((x + side / 2 - w / 2 - 7 * u, y + side + 5 * u, x + side / 2 + w / 2 + 7 * u, y + side + 24 * u), 10 * u, (7, 12, 30, 120))
            im.alpha_composite(tag)
            ImageDraw.Draw(im).text((x + side / 2, y + side + 14.5 * u), word, "white", label, "mm")
        y += side + round(38 * u)
    dw, dh = round(W - 2 * 16 * u), round(92 * u)
    y = H - dh - round(24 * u)
    dock = t.card(dw, dh, round(32 * u), u, "dock")
    under(im, dock, (W - dw) // 2, y, u)
    behind = dim(dock.crop((dh // 2, dh // 4, dw - dh // 2, dh - dh // 4)))
    for i, s in enumerate(("phone", "messages", "camera", "browser")):
        x = round(left + i * (side + gap))
        under(im, one(s, s + "@home", behind), x, y + (dh - side) // 2, u, 0.3, 3)
    return im.convert("RGB")


def stranger(n):
    """An app without a one-colored picture: a made-up one, in colors of its own."""
    im = Image.new("RGBA", (n, n), "#5B3FD6")
    d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                d.rectangle((n * (0.2 + 0.15 * i), n * (0.2 + 0.15 * j), n * (0.35 + 0.15 * i), n * (0.35 + 0.15 * j)), "#FFD25E")
    return im


def pair(folder):
    """The home by day and by night."""
    o = json.loads((folder / "theme.json").read_text())
    w = ROOT / "wallpapers" / o["wallpaper"]
    about = json.loads((w / "wallpaper.json").read_text())
    for part, at, time in (("day", 1, "10:24"), ("night", 3, "21:47")):
        l = next(l for l in about["lights"] if l["at"] == at)
        yield home(folder, part, Image.open(w / l["tall"]), time, Image.open(w / l["frontTall"]), about["peak"]["tall"][1])


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (2 * 1080 + 60, 2340), "#808488")
    for i, p in enumerate(pair(ROOT / "themes" / sys.argv[1])):
        p.save(out / f"{sys.argv[1]}-{('day', 'night')[i]}.png")
        sheet.paste(p, (i * 1140, 0))
    sheet.save(out / f"{sys.argv[1]}-both.jpg", quality=90)
