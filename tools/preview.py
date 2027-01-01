#!/usr/bin/env python3
"""Draws the preview of a theme, day and night, at the places where the launcher puts things on a phone of 384 by 832 dp.

  python3 tools/preview.py <theme>...            draws <folder>/<theme>-day.png and -night.png, for tools/themes.py --from <folder>
  python3 tools/preview.py --against [<theme>]   draws themes that have a preview from the real home and says how far the two are apart
  python3 tools/preview.py --behind [<theme>]    says how well the clock can be read there
  python3 tools/preview.py --clock               takes the digits and the date once more out of previews from the real home (tools/clock/)

A preview from the real home is always better and may replace one of these at any time. The digits are the launcher's own, taken out of such pictures."""
import json, math, os, pathlib, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from dress import Dress, font, hexes, light, under

ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H, U = 1080, 2340, 1080 / 384
LAND, SPARE = 0.2007, 0.03                                          # where the top of the subject comes to stand, and what is kept over at the edges, of the height
BEND = {"Circle": 119, "Soft": 76, "Square": 56}                     # the dock is as round as the icons on it, in pixels
REAL = "burl-and-black butter-check cobalt-room emerald-lounge lilac-squiggle liquid-chrome olive-linen ombre-drape onyx-glow oxblood plum-theater pool-house quiet-arches rose-marble scrap-light shell-room sorbet-cutouts stripe-pop sunset-steps tile-street white-thread".split()


def theme(t):
    return json.loads((ROOT / "themes" / t / "theme.json").read_text())


def wall(o, part):
    """The wallpaper and what stands in front, as the launcher places them."""
    d = ROOT / "wallpapers" / o["wallpaper"]; m = json.loads((d / "wallpaper.json").read_text()); n = 1 if part == "day" else 3
    pk = m["peak"]["tall"][1]; l = min(m["lights"], key=lambda q: min(abs(q["at"] - n), 4 - abs(q["at"] - n))); back = Image.open(d / l["tall"]).convert("RGBA"); front = Image.open(d / l["frontTall"]).convert("RGBA") if "frontTall" in l else None
    h = max((LAND + SPARE) / pk, (1 - LAND + SPARE) / (1 - pk)) * H; k = max(h / back.height, W * (1 + 2 * SPARE) / back.width)
    def lay(q):
        s = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); im = Image.new("RGBA", (W, H)); im.paste(s, ((W - s.width) // 2, round(LAND * H - pk * back.height * k))); return im
    return lay(back), lay(front) if front else None


def lum(c):
    c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).dot([.2126, .7152, .0722])


def need(c, k):
    """How much of the night color goes over c until white is k to 1 on it."""
    f = 0.0
    while f < 1 and 1.05 / (lum(np.asarray(c) * (1 - f) + np.array([7, 12, 30]) / 255 * f) + .05) < k:
        f += .01
    return f


def shade(im):
    """The launcher darkens what is behind the clock, and, on a bright picture, evenly what is behind widgets and icons."""
    a = np.asarray(im.convert("RGB").resize((108, 234), Image.BOX), float) / 255; top = a[14:50, 12:96].reshape(-1, 3); up = need(top[lum(top).argmax()], 3.1)
    low = min(.5, sorted(need(a[round(94 + 140 * (j + .5) / 6), round(108 * (i + .5) / 8)], 3) for i in range(8) for j in range(6))[42])
    y = np.arange(H) / H; out = []
    for k in (np.interp(y, [0, .20, .29], [1, 1, 0]) * up, np.interp(y, [.31, .44], [0, 1]) * low):
        d = Image.new("RGBA", (W, H), (7, 12, 30, 255)); d.putalpha(Image.fromarray(np.uint8(k * 255)[:, None].repeat(W, 1))); out.append(d)
    return out                                                       # the first goes behind the subject, the second over it


def behind(o, part):
    """What the digits and the date stand on, where they really stand: white against its bright spots (99th percentile), without the shade of the launcher
    and with it, and the share of hard edges there in percent. What stands in front of the clock does not count: it hides the digits and is meant to."""
    im, front = wall(o, part); box = (120, 60, 960, 500); see = np.ones((box[3] - box[1], box[2] - box[0]), bool)
    if front is not None: see = np.asarray(front.getchannel("A").crop(box).filter(ImageFilter.MaxFilter(9))) < 8
    if see.mean() < .2: return 21.0, 21.0, 0.0                       # next to nothing of it is seen
    out = []
    for q in (im, Image.alpha_composite(im, shade(im)[0])):
        a = np.asarray(q.crop(box).convert("RGB").filter(ImageFilter.BoxBlur(2)), float) / 255; out.append(1.05 / (np.percentile(lum(a[see]), 99) + .05))
    g = np.asarray(im.crop(box).convert("L").filter(ImageFilter.BoxBlur(1)), float); e = np.hypot(*np.gradient(g)); return out[0], out[1], float((e[see] > 8).mean() * 100)


def feet(o, part):
    """How much of its foot each digit loses to what stands in front. A peak before one or two digits looks good, a straight edge through all four looks like a cut."""
    front = wall(o, part)[1]
    if front is None: return [0.0] * 4
    c = np.asarray(Image.open(ROOT / f"tools/clock/{o['font'].lower().replace(' ', '-')}-{part}.png"), float) / 255; b = np.where(c.max(1) > .5)[0].max() + 1; ink = c[b - 6:b] > .5
    hide = np.asarray(front.getchannel("A").resize((540, 1170), Image.LANCZOS), float)[b - 6:b] > 127; return [float(hide[:, i:j][ink[:, i:j]].mean()) if ink[:, i:j].any() else 0.0 for i, j in ((0, 160), (160, 262), (290, 400), (400, 540))]


def air(r, side=16):
    """How far in the words of a card begin, in dp: as far from the round corner as from the sides. The launcher takes this or the theme's own inset, whichever is larger."""
    e = r * 1.335; a = [math.pi / 2 * i / 48 for i in range(49)]; curve = [(e * (1 - math.sin(t) ** (2 / 2.8)), e * (1 - max(math.cos(t), 0) ** (2 / 2.8))) for t in a]; d = side
    while any(math.hypot(x - d, y - d) < side for x, y in curve) and d < 3 * side: d += .05
    return d


SCALE = .925 * U                                                      # home draws a square widget a little smaller than its own units, Tiles.kt


class Card:
    """The words of a square widget in the launcher's own units, as Tiles.kt has them. y is the top of the capitals, 16 is where words begin."""
    def __init__(s, card, inset, p, name):
        s.card, s.name, s.q = card, name, ImageDraw.Draw(card); s.pad = inset - 16; s.w = card.width / SCALE - 2 * s.pad; s.soft = tuple(round(.85 * a + .15 * b) for a, b in zip(hexes(p["ink"])[:3], hexes(p["panel"])[:3])) + (255,)
    def px(s, v): return (v + s.pad) * SCALE
    def wide(s, t, size, weight): return s.q.textlength(t, font(s.name, size * SCALE, weight)) / SCALE
    def line(s, t, x, y, size, weight, color): s.q.text((s.px(x), s.px(y + size * .73)), t, color, font(s.name, size * SCALE, weight), "ls")
    def big(s, t, y, size, color):
        """Big figures carry empty space on their left, it is taken away. Returns where they end."""
        x = 16 - font(s.name, size * SCALE, 500).getbbox(t, anchor="ls")[0] / SCALE; s.line(t, x, y, size, 500, color); return x + s.wide(t, size, 500)
    def two(s, x, a, b, ink): foot = s.w - 16 - 15 * .73; s.line(a, x, foot - 20, 15, 700, ink); s.line(b, x, foot, 15, 500, s.soft)


def date(card, inset, p, name, part):
    s = Card(card, inset, p, name); s.line("Sunday", 16, 17, 15, 700, p["accent"]); s.big("27", 38, 48, p["ink"])
    s.q.rounded_rectangle((s.px(16), s.px(s.w - 49), s.px(20), s.px(s.w - 16)), 2 * SCALE, p["accent"]); s.two(28, *(("Lunch, Mina", "13:00") if part == "day" else ("Breakfast", "Tomorrow")), p["ink"])


def battery(card, inset, p, name, part, level=82):
    """The number has the room that the ring and the percent sign leave, less 14, and becomes smaller until it fits."""
    s = Card(card, inset, p, name); t = str(level); room = s.w - 88 - s.wide("%", 17, 600); size = 48 * min(1, room / s.wide(t, 48, 500)); end = s.big(t, 19, size, p["ink"]); s.line("%", end + 2, 19, 17, 600, p["ink"])
    z = 4; im = Image.new("RGBA", (card.width * z, card.height * z)); f = ImageDraw.Draw(im); a, b, y0, y1 = (s.px(v) * z for v in (s.w - 56, s.w - 16, 16, 56)); r = 3.5 * SCALE * z; n = round(7 * SCALE * z)
    f.ellipse((a, y0, b, y1), outline=hexes(p["ink"], 61), width=n); arc = Image.new("RGBA", im.size); g = ImageDraw.Draw(arc); g.arc((a, y0, b, y1), -90, -90 + 3.6 * level, p["accent"], n)
    for w in (-90, -90 + 3.6 * level): x = (a + b) / 2 + ((b - a) / 2 - r) * math.cos(math.radians(w)); y = (y0 + y1) / 2 + ((b - a) / 2 - r) * math.sin(math.radians(w)); g.ellipse((x - r, y - r, x + r, y + r), fill=p["accent"])
    im.paste(arc, (0, 0), arc); card.alpha_composite(im.resize(card.size, Image.LANCZOS)); s.two(16, "Battery", "Good to go", p["ink"]); return size


def draw(t, part):
    o = theme(t); d = Dress(ROOT / "themes" / t, part); p = d.p; ink, name = p["ink"], o["font"]
    im, front = wall(o, part); high, low = shade(im); im.alpha_composite(high)
    if front is not None:
        im.alpha_composite(front)
    dark_names = p.get("names") == "dark"                        # such a light keeps its page as it is, and writes app names in ink
    if not dark_names:
        im.alpha_composite(low)
    bare = im.copy()
    for i, x in enumerate((78, 579)):
        c = d.card(422, 422, round(o["corner"] * U), U); (date if i == 0 else battery)(c, max(p["card"].get("inset", 16), air(o["corner"])), p, name, part); under(im, c, x, 940, U, .3, 4)
    side = 169; dim = lambda q: float(light(q.convert("RGB")).mean()) < .11; behind = dim(im.crop((70, 1440, W - 70, 1960)))
    def one(job, dark):
        if d.set: return d.drawn(job, side, dark)
        from dress import mark, FULL, SEEN
        return d.icon(job + "@home", side, mark({"shopping": "shop", "games": "clock"}.get(job, job), round(side * FULL / SEEN)))
    X = (164, 414, 665, 916)
    for y, row in ((1530, ("calendar", "photos", "maps", "clock")), (1782, ("mail", "music", "shopping", "games"))):
        for x, job in zip(X, row):
            under(im, one(job, behind), x - side // 2, y - side // 2, U, .3, 3)
            s = job.capitalize(); ft = font("Inter", 12.6 * U, 580); w = ImageDraw.Draw(im).textlength(s, ft); at = (round(x - w / 2 - 19), y + 95, round(x + w / 2 + 19), y + 143)
            back = np.asarray(bare.crop(at).convert("RGB"), float).reshape(-1, 3) / 255; k = 0 if dark_names or 1.05 / (np.percentile(lum(back), 95) + .05) >= 4.5 else 120
            tag = Image.new("RGBA", (at[2] - at[0], 48)); ImageDraw.Draw(tag).rounded_rectangle((0, 0, tag.width - 1, 47), 23, (18, 20, 28, k)); im.alpha_composite(tag, at[:2]); ImageDraw.Draw(im).text((x, y + 119), s, ink if dark_names else "white", ft, "mm")
    q = ImageDraw.Draw(im); tag = Image.new("RGBA", (122, 48)); ImageDraw.Draw(tag).rounded_rectangle((0, 0, 121, 47), 23, (18, 20, 28, 110)); im.alpha_composite(tag, (479, 1932))
    q.ellipse((501, 1944, 521, 1964), outline="white", width=4); q.line((518, 1961, 525, 1968), "white", 4); q.rounded_rectangle((545, 1946, 587, 1966), 10, "white")
    dock = d.card(992, 240, BEND.get(o["shape"], 90), U, "dock"); under(im, dock, 44, 2002, U, .3, 4); behind = dim(dock.crop((120, 60, 872, 180)))
    for x, job in zip(X, ("phone", "messages", "camera", "browser")):
        under(im, one(job, behind), x - side // 2, 2122 - side // 2, U, .28, 3)
    im = im.convert("RGB").resize((540, 1170), Image.LANCZOS)
    a = np.asarray(Image.open(ROOT / f"tools/clock/{name.lower().replace(' ', '-')}-{part}.png"), float) / 255
    if front is not None:
        hide = np.asarray(front.getchannel("A").resize((540, 1170), Image.LANCZOS), float)[:a.shape[0]] / 255; a = a * (1 - hide)
    v = np.asarray(im, float); v = v.copy(); v[:a.shape[0]] = v[:a.shape[0]] * (1 - a[..., None]) + 252 * a[..., None]; return Image.fromarray(np.uint8(v + .5))


def clock():
    """White on many different grounds: what is white in every one of them is a digit; what one subject hides, another one shows."""
    (ROOT / "tools/clock").mkdir(exist_ok=True)
    for name in ("Inter", "Nunito", "Lora", "Space Grotesk"):
        for part in ("day", "night"):
            each = []
            for t in REAL:
                o = theme(t)
                if o["font"] != name: continue
                r = np.asarray(Image.open(ROOT / f"themes/{t}/preview/{part}.webp").convert("RGB"), float)[:262]; bg, front = wall(o, part); bg.alpha_composite(shade(bg)[0])
                b = np.asarray(bg.convert("RGB").resize((540, 1170), Image.LANCZOS), float)[:262]; a = ((r - b) / np.maximum(252 - b, 30)).min(2).clip(0, 1); a = np.where(a < .3, 0, a)
                if front is not None: a = np.where(np.asarray(front.getchannel("A").resize((540, 1170)))[:262] > 6, np.nan, a)
                each.append(a)
            e = np.stack(each); seen = (~np.isnan(e)).sum(0); import warnings; warnings.simplefilter("ignore"); m = np.nan_to_num(np.nanmedian(e, 0)); Image.fromarray(np.uint8(m * 255 + .5)).save(ROOT / f"tools/clock/{name.lower().replace(' ', '-')}-{part}.png", optimize=True); print(name, part, len(each), "pictures, never seen:", int((seen == 0).sum()))


def told(a):
    c, d, e = behind(theme(a[0]), a[1]); return f"{a[0]:18} {a[1]:6} white {c:5.1f} to 1, with the shade {d:5.1f}   hard edges {e:4.1f} %"


def job(a):
    t, part, to = a; im = draw(t, part); im.resize((W, H), Image.LANCZOS).save(pathlib.Path(to) / f"{t}-{part}.png"); real = ROOT / f"themes/{t}/preview/{part}.webp"
    if not real.exists(): return f"{t} {part}"
    v = np.abs(np.asarray(im, float) - np.asarray(Image.open(real).convert("RGB"), float)).mean(2); return f"{t:16} {part:6} clock {v[:262].mean():5.1f}  widgets {v[465:690, 30:510].mean():5.1f}  icons {v[700:990].mean():5.1f}  dock {v[1000:1125].mean():5.1f}"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--clock"]: clock(); sys.exit()
    if a[:1] == ["--behind"]:
        names = a[1:] or sorted(p.parent.name for p in (ROOT / "themes").glob("*/theme.json"))
        with ProcessPoolExecutor(4) as p: print("\n".join(p.map(told, [(t, s) for t in names for s in ("day", "night")]))); sys.exit()
    to = os.environ.get("PREVIEWS") or tempfile.mkdtemp(); names = a[1:] or REAL if a[:1] == ["--against"] else a; print(to)
    with ProcessPoolExecutor(4) as p:
        for r in p.map(job, [(t, s, to) for t in names for s in ("day", "night")]): print(r)
