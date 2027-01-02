#!/usr/bin/env python3
"""The two pictures of the launcher's own, put together from each set's pictures, so they are of the same stuff: apps is four
of its things in a square, recents three of them one behind the other. A set with a make.py draws them itself."""
import itertools, json, pathlib
from PIL import Image, ImageFilter
from icons import CLEAR, picture_at

ICONS = pathlib.Path(__file__).resolve().parents[1] / "icons"
S = 432


def cut(folder, job):
    im = Image.open(folder / f"{job}.webp").convert("RGBA")
    return im.crop(im.getchannel("A").point(lambda a: 255 if a > 100 else 0).getbbox())


def box(folder):
    """How far a picture of this set reaches, on the average: ours reach as far."""
    sizes = [max(cut(folder, j).size) for j in ("mail", "camera", "music", "photos", "clock", "browser")]
    return min(sorted(sizes)[3], 400)


def place(to, im, side, x, y, dots, lift, rim):
    k = side / max(im.size); w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
    im = im.resize((w, h), Image.NEAREST if dots else Image.LANCZOS)
    x, y = round(x - w / 2), round(y - h / 2)
    if lift:                                                      # a soft shadow, so the one in front stands in front
        a = Image.new("L", to.size, 0); a.paste(im.getchannel("A").point(lambda v: v * 2 // 5), (x + 5, y + 7))
        dark = Image.new("RGBA", to.size, (8, 10, 20, 0)); dark.putalpha(a.filter(ImageFilter.GaussianBlur(9)))
        to.alpha_composite(dark)
    if rim:                                                       # a fine edge, for pale things
        edge = Image.new("L", to.size, 0); edge.paste(im.getchannel("A"), (x, y))
        line = Image.new("RGBA", to.size, rim[:3] + (0,)); line.putalpha(edge.filter(ImageFilter.MaxFilter(rim[3] if len(rim) > 3 else 7)))
        to.alpha_composite(line)
    to.alpha_composite(im, (x, y))


THINGS = ["mail", "camera", "music", "photos", "clock", "browser", "messages", "calendar", "maps", "settings", "store", "phone"]


def put(folder, job, dots, things, lift, rim):
    d = box(folder); o = (S - d) / 2; to = Image.new("RGBA", (S, S))
    if job == "apps":
        side = d * .485
        for n, j in enumerate(things):
            place(to, cut(folder, j), side, o + side / 2 + n % 2 * (d - side), o + side / 2 + n // 2 * (d - side), dots, False, rim)
    else:
        side = d * .68
        for n, j in enumerate(things):
            at = o + side / 2 + n * (d - side) / 2
            place(to, cut(folder, j), side, at, at, dots, lift and not dots, rim)
    if dots:                                                      # back onto the set's own grid: every dot solid or clear
        to = to.resize((dots, dots), Image.NEAREST)
        to.putalpha(to.getchannel("A").point(lambda v: 255 if v > 127 else 0))
        to = to.resize((S, S), Image.NEAREST)
    to.save(folder / f"{job}.webp", "WEBP", method=6, **({"lossless": True} if dots else {"quality": 90, "alpha_quality": 100}))


def make(folder, job, dots, halo):
    """The first way of putting it together that the check accepts."""
    usual = ["mail", "camera", "music", "photos"] if job == "apps" else ["browser", "messages", "clock"]
    ways = [usual] + [list(c) for c in itertools.combinations(THINGS, len(usual))]
    for rim, lift in ((None, True), (None, False), ((40, 40, 52), False), ((250, 250, 250), False), ((250, 250, 250, 11), False)):
        for things in ways[:80]:
            put(folder, job, dots, things, lift, rim)
            _, _, out, bad = picture_at((folder / f"{job}.webp", job, halo, dots))
            if not [x for x in bad if not x.startswith(("later ", "by eye "))] and all(v >= CLEAR for v in out.values()):
                return True
    put(folder, job, dots, usual, True, None)
    return False


if __name__ == "__main__":
    done = 0
    for o in json.loads((ICONS / "sets.json").read_text())["sets"]:
        root = ICONS / o["id"]
        if "drawn" not in o["day"] or (root / "make.py").exists():
            continue
        for folder in [root] + ([root / "night"] if o["night"].get("drawn") == "night" else []):
            for job in ("apps", "recents"):
                if not make(folder, job, o.get("dots"), o["day"].get("halo")):
                    print("no way passes:", folder.relative_to(ICONS), job)
            done += 1
    print(done, "folders")
