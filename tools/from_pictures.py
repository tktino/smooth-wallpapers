#!/usr/bin/env python3
"""A theme from three pictures that somebody made: a scene by day, the same scene by night, and a sheet of six materials.
docs/MAKE-YOUR-OWN.md has the words to ask for them. Everything exact is done here: cutting, colors, light and contrast.

  python3 tools/from_pictures.py <folder to write> <day> <night> <sheet> ["Name"]
  python3 tools/from_pictures.py <folder to write> <theme.zip>

A ZIP has day.png, night.png, materials.png and theme.json. Only day.png is needed, or night.png in its place.

It writes theme.json with its parts, and home.jpg, a whole home by day and by night. Nothing of it is added to the gallery."""
import colorsys, io, json, pathlib, re, sys, zipfile
import numpy as np
from PIL import Image, ImageOps
from craft import PLATE, blur, keep, seamless
from dress import home
from themes import FONTS, SHAPES, lum, readable

TALL = (1082, 2342)
HEAVY, MANY, DOTS = 40 * 1024 * 1024, 12, 64_000_000      # what a ZIP may weigh, files in it, dots in a picture
F = np.float32


def linear(im):
    return (np.asarray(im.convert("RGB"), F) / 255) ** 2.2


def cells(sheet):
    """Six squares, two across and three down, or three across and two down when the sheet lies on its side. A line, a gap or
    a round corner between them does not matter: only the inner part of each is taken."""
    im = ImageOps.exif_transpose(sheet).convert("RGB")
    cols, rows = (2, 3) if im.height >= im.width else (3, 2)
    w, h = im.width / cols, im.height / rows
    side = min(w, h) * 0.76
    for r in range(rows):
        for c in range(cols):
            x, y = (c + 0.5) * w, (r + 0.5) * h
            yield im.crop((round(x - side / 2), round(y - side / 2), round(x + side / 2), round(y + side / 2)))


def shade(a, to, calm):
    """The same material, with its middle light at `to`. calm: how much of its light and dark goes away."""
    l = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True).astype(F)
    m = float(np.median(l))
    even = np.maximum(l, 1e-4) ** (1 - calm) * m ** calm          # spots come closer to the middle
    a = a * even / np.maximum(l, 1e-4) * (to / max(m, 1e-4))
    top = a.max(-1, keepdims=True)                                # what is too bright turns paler instead of flat
    return np.where(top > 1, 1 - (1 - a / np.maximum(top, 1e-4)) / np.maximum(top, 1), a)


def color(hue, sat, want):
    """#RRGGBB with this hue whose light is `want`."""
    lo, hi = 0.0, 1.0
    for _ in range(24):
        mid = (lo + hi) / 2
        h = "#%02X%02X%02X" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(hue, mid, sat))
        lo, hi = (mid, hi) if lum(h) < want else (lo, mid)
    return h


def hue_of(a, strong):
    """The hue that most of a picture has, or with strong its liveliest one, and how lively that is."""
    small = np.asarray(Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((48, 48), Image.BOX), float) / 255
    hls = np.array([colorsys.rgb_to_hls(*p) for p in small.reshape(-1, 3)])
    w = hls[:, 2] * (1 - np.abs(2 * hls[:, 1] - 1)) + 1e-3        # gray, black and white have no say
    bins = np.zeros(24)
    np.add.at(bins, (hls[:, 0] * 24).astype(int) % 24, w ** (3 if strong else 1))
    near = np.abs(np.mod(hls[:, 0] * 24 - bins.argmax() - 0.5 + 12, 24) - 12) < 1.5
    ang = hls[near, 0] * 2 * np.pi
    return float(np.mod(np.arctan2((np.sin(ang) * w[near]).sum(), (np.cos(ang) * w[near]).sum()) / (2 * np.pi), 1)), float(np.average(hls[near, 2], weights=w[near]))


class Refused(Exception):
    """Nothing can be made of it. The words are for the person."""


def opened(path):
    """What is in a ZIP that some app made: pictures by name, and what theme.json says. Nothing is unpacked and nothing is run."""
    names = {"day.png", "night.png", "materials.png", "theme.json"}
    try:
        with zipfile.ZipFile(path) as z:
            l = [i for i in z.infolist() if not i.is_dir() and "__MACOSX" not in i.filename]
            if len(l) > MANY or sum(i.file_size for i in l) > HEAVY:
                raise Refused("This ZIP is too large for a theme.")
            got = {}
            for i in l:
                n = i.filename.replace("\\", "/").split("/")[-1].lower()
                if n in names and n not in got:
                    with z.open(i) as f:                          # the size a ZIP gives for a file may be a lie
                        b = f.read(HEAVY + 1)
                    if len(b) > HEAVY:
                        raise Refused("This ZIP is too large for a theme.")
                    got[n] = b
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError, OSError):
        raise Refused("This file cannot be opened. Ask for the ZIP again.") from None
    pics = {}
    for n in ("day", "night", "materials"):
        try:
            im = Image.open(io.BytesIO(got[f"{n}.png"]))
            if im.width * im.height <= DOTS and min(im.size) >= 200:
                pics[n] = ImageOps.exif_transpose(im).convert("RGB")
        except (KeyError, OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            pass                                                  # missing or broken is the same: it is made from the others
    if not pics.keys() & {"day", "night"}:
        raise Refused("There is no wallpaper in this ZIP. Ask for day.png again.")
    try:
        say = json.loads(got["theme.json"].decode("utf-8-sig"))
    except (KeyError, ValueError, RecursionError):
        say = {}
    return pics, say if isinstance(say, dict) else {}


def later(day):
    """Night made from day: less light, bluer, and least of it above, where the clock stands."""
    a = linear(day)
    l = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    fall = np.linspace(0.10, 0.24, a.shape[0])[:, None, None]
    a = (a * 0.7 + l * 0.3) * fall * [0.72, 0.86, 1.25]
    return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))


def places(day):
    """Six places of the picture, below the clock, when there are no materials."""
    w, h = day.size
    side = min(w / 2, h * 0.66 / 3) * 0.9
    s = Image.new("RGB", (round(side) * 2, round(side) * 3))
    for k in range(6):
        x, y = w * (0.25 + 0.5 * (k % 2)), h * (0.34 + 0.22 * (k // 2 + 0.5))
        c = day.crop((round(x - side / 2), round(y - side / 2), round(x + side / 2), round(y + side / 2)))
        c = c.quantize(5).convert("RGB")                          # its main color, plain: a piece of a picture looks torn on an icon
        n, main = max(c.getcolors(5))
        s.paste(main, (k % 2 * round(side), k // 2 * round(side), (k % 2 + 1) * round(side), (k // 2 + 1) * round(side)))
    return s


def words(v, most):
    v = re.sub(r"\s+", " ", "".join(c for c in v if c.isprintable() or c.isspace())).strip() if isinstance(v, str) else ""
    return v if len(v) <= most else v[:most].rsplit(" ", 1)[0]


def moved(h, fits):
    """This color, or the nearest one in lightness that fits."""
    a, l, s = colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    for k in range(101):
        for q in (l + k / 100, l - k / 100):
            c = "#%02X%02X%02X" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(a, min(max(q, 0), 1), s))
            if fits(lum(c)):
                return c
    return None


def said(o, say):
    """Puts in what theme.json says, as far as it is good. A color that cannot be read is moved until it can."""
    o["name"], about = words(say.get("name"), 24) or o["name"], words(say.get("about"), 90)
    if about:
        o["about"] = about
    if say.get("shape") in SHAPES:
        o["shape"] = say["shape"]
    if say.get("font") in FONTS:
        o["font"] = say["font"]
    c = say.get("corner")
    if isinstance(c, (int, float)) and not isinstance(c, bool) and c == c:
        o["corner"] = round(min(max(c, 12), 32))
    for part in ("day", "night"):
        l = say.get(part) if isinstance(say.get(part), dict) else {}
        has = {k: v.upper() for k, v in l.items() if isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v)}
        p = o[part]
        if "card" in has:
            p["panel"] = moved(has["card"], (lambda v: v <= 0.045) if part == "night" else (lambda v: v >= 0.62))
        g = lum(p["panel"])
        far = lambda least: (lambda v: (v - g if part == "night" else g - v) > 0 and (max(v, g) + 0.05) / (min(v, g) + 0.05) >= least)
        p["ink"] = moved(has.get("ink", p["ink"]), far(8.5))
        p["accent"] = moved(has.get("accent", p["accent"]), far(3.8))
        p["sign"]["color"] = p["ink"]


def make(out, day, night=None, sheet=None, name="Mine", say=None):
    out.mkdir(parents=True, exist_ok=True)
    day = day or night                                            # a picture of the night alone stands for both
    night, sheet = night or later(day), sheet or places(day)
    walls = {}
    for part, im in (("day", day), ("night", night)):
        walls[part] = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), TALL, Image.LANCZOS, centering=(0.5, 0.5))
        walls[part].save(out / f"wall-{part}.webp", "WEBP", quality=88)
    stuff = [linear(c.resize((PLATE, PLATE), Image.LANCZOS)) for c in cells(sheet)]
    rough = [float(np.std(blur((a * [0.2126, 0.7152, 0.0722]).sum(-1).astype(F), 4)) / (a.mean() + 0.02)) for a in stuff]
    quiet = stuff[int(np.argmin(rough))]                          # the calmest one becomes the cards and the dock
    h, s = hue_of(quiet, False)
    lively, much = hue_of(np.concatenate([linear(walls["day"].resize((PLATE, PLATE))), *stuff]), True)
    o = {"id": out.name, "name": name, "shape": "Soft", "font": "Nunito", "corner": 28}
    for part in ("day", "night"):
        dark = part == "night"
        ink = color(h, min(s, 0.35), 0.86 if dark else 0.018)
        panel = color(h, min(s, 0.45), 0.018 if dark else 0.84)
        o[part] = {"ink": ink, "panel": panel, "accent": color(lively, max(0.55, min(much, 0.8)), 0.42 if dark else 0.13),
                   "plates": [f"{part}/plate-{k}.webp" for k in range(6)],
                   "sign": {"color": ink, "edge": 0.3, "shadow": 0.45 if dark else 0.0}, "card": {"tile": f"{part}/tile.webp", "inset": 16}}
    said(o, say or {})
    (out / "theme.json").write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")

    def parts(part, calm):
        dark = part == "night"
        for k, a in enumerate(stuff):
            m = float(np.median((a * [0.2126, 0.7152, 0.0722]).sum(-1)))
            to = min(m * 0.35, 0.055) if dark else max(m, 0.46)   # by night deep, by day light enough for a dark sign
            b = shade(a, to * (1 - 0.5 * calm) if dark else to + (0.80 - to) * calm * 0.6 if to < 0.8 else to, calm)
            keep(np.clip(b, 0, 1), np.ones(b.shape[:2]), out / part / f"plate-{k}.webp", None, 90)
        g = (quiet * [0.2126, 0.7152, 0.0722]).sum(-1).astype(F)
        grain = np.clip(g / np.maximum(blur(g, 14), 1e-3), 0.6, 1.5)
        base = np.array([int(o[part]["panel"][i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2
        n = PLATE - 96
        t = seamless(lambda x, y: base * (grain[y.astype(int), x.astype(int)][..., None] ** (0.45 * (1 - calm))), n)
        keep(np.clip(t, 0, 1), np.ones(t.shape[:2]), out / part / "tile.webp", None, 90)

    for part in ("day", "night"):
        for calm in (0.15, 0.35, 0.55, 0.75, 0.9):                # as much of the picture as one can still read on
            parts(part, calm)
            wrong = []
            readable(out, part, o, lambda ok, why: ok or wrong.append(why))
            if not wrong:
                break
        print(f"{part}: {'fine' if not wrong else wrong}, calmed by {calm}")
        if wrong:
            sys.exit(1)
    both = Image.new("RGB", (2 * 1080 + 60, 2340), "#808488")
    for i, (part, time) in enumerate((("day", "10:24"), ("night", "21:47"))):
        both.paste(home(out, part, walls[part], time), (i * 1140, 0))
    both.save(out / "home.jpg", quality=90)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        try:
            pics, say = opened(sys.argv[2])
        except Refused as e:
            sys.exit(str(e))
        make(pathlib.Path(sys.argv[1]), pics.get("day"), pics.get("night"), pics.get("materials"), say=say)
    elif len(sys.argv) >= 5:
        make(pathlib.Path(sys.argv[1]), *(Image.open(p) for p in sys.argv[2:5]), *sys.argv[5:6])
    else:
        sys.exit(__doc__)
