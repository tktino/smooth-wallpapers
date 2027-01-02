#!/usr/bin/env python3
"""Checks every icon set and writes icons/icons.json, the list that the launcher reads.

  python3 tools/icons.py            check, make the previews and sheets that are missing, write the list
  python3 tools/icons.py --check    change nothing, fail when something is wrong (CI runs this)
  python3 tools/icons.py --again    make all previews and sheets again
  python3 tools/icons.py --numbers  also say how well every icon can be seen
"""
import hashlib, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from drawing import Drawings, picture

ROOT = pathlib.Path(__file__).resolve().parents[1]
ICONS = ROOT / "icons"
FORMAT, SIDE, MOST_ONE, MOST_SET = 1, 432, 128 * 1024, 4 * 1024 * 1024
JOBS = """phone messages mail camera photos maps calendar clock music video browser files weather settings store notes calculator games health contacts
wallet bank shopping food flights travel car train fitness news books recorder podcasts radio tv translate school drawing recipes coffee tickets
flashlight compass scanner passwords security assistant search downloads cloud home people pets plants sleep calm sports work gifts tasks meetings""".split()
OWN = ["apps", "recents"]      # the launcher's own two: all apps and the folder of apps, and what was used last
MUST = {"id", "name", "about", "tags", "colors", "by", "license", "added", "day", "night"}
FINISHES, LAYERS = ("stitched", "icing", "inlay", "crochet", "enamel", "glow"), ("under", "face", "over")   # as in Finish.kt of the launcher
GROUNDS = {"light": (247, 247, 245), "middle": (122, 122, 122), "dark": (10, 13, 22)}
LEAST, CLEAR = 3.0, 60          # at least 3 to 1, along at least 60 percent of the outline
NEAR, PART = 20, 5             # a color is as good as the ground if it is closer than this, and no lost part may have more than 5 percent of a thing
FROM_BEFORE = {"toy-shelf", "glass-shelf", "sticker", "gradient", "pixel", "flat", "linocut", "folded"}     # looked at and passed by eye before there was this rule: said with --numbers, not refused
# Rendered things of steel, paper and stone; all 61 looked at on light, gray and dark on December 29, 2026. The sum is over their pictures: when one changes, the rule refuses again until somebody has looked at the set once more.
# A black edge cannot stand out 3 to 1 on a black ground. That is how these pictures are meant, so a named set may pass here too, while its sum in BY_EYE is right: somebody has read all 61 on all three grounds, at 48 dots.
# Which grounds the leave is for stands first.
EDGE_BY_EYE = {"sixteen-colors": (("light", "middle", "dark"), "black edge at the right and foot; every thing is read by its light faces. Lowest: car 34, books 45 and recipes 47 on black, browser 35 and home 43 on middle gray"),
               "office-blue": (("dark",), "black edge at the right and foot; every thing is read by its light faces")}
BY_EYE = {"realistic": "578756ff919d6d4f20f3a463f85d2dc293ff45e899a965a94b2293ce72c16714",
          "beige-desktop": "f51dc63bfefe60ef3a71ddc1de4006777c8c5fcb21975b3878b430386f961c27",     # one dot of dark line has gaps at its corners, so a pale part counts as run out; all 61 looked at on light, gray and dark on December 29, 2026
          "sixteen-colors": "b2bc7d0b2669db290b109efbd2d1366bc0c533f7f21b3bee53ac3d4beef78e4c",     # flat faces run into a ground of the same color where the edge has none; all 61 looked at on light, gray and dark on December 29, 2026
          "office-blue": "a9c8357f809a8ef865f457033c7cebb24f496338368451284c6e92742d1ad1ff"}     # as Beige Desktop: the line has gaps at its corners; all 61 looked at on light, gray and dark on December 29, 2026
SOFT_MIDDLE = 2.0               # a soft edge cannot reach 3 to 1 on middle gray, where even black has only 4.5: 2 to 1 there
LEVELS = 60                     # a soft shadow with fewer steps of transparency turns into rings
NIGHT, WHITE = (7, 12, 30), (255, 255, 255)
HEX = re.compile(r"#[0-9A-F]{6}$")


# ---- How well an icon can be seen
def light(rgb):
    c = np.asarray(rgb, np.float32) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32)


def seen(alpha, rgb):
    """Percent of the outline where the best of the first five rows inside is at least LEAST to 1 from what lies three rows outside."""
    l = light(rgb); n = alpha.shape[0]; m = 6
    mid = (slice(m, n - m),) * 2
    at = lambda q, dx, dy: q[m + dy:n - m + dy, m + dx:n - m + dx]
    on, done, good, all_ = alpha[mid] >= 110, np.zeros((n - 2 * m,) * 2, bool), 0, 0
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge = on & ~done & (at(alpha, 3 * dx, 3 * dy) < 20); b = at(l, 3 * dx, 3 * dy); best = np.zeros_like(b)
        for z in range(5):
            a = at(l, -z * dx, -z * dy); k = (np.maximum(a, b) + .05) / (np.minimum(a, b) + .05)
            best = np.where(at(alpha, -z * dx, -z * dy) > 200, np.maximum(best, k), best)
        all_ += edge.sum(); good += (edge & (best >= LEAST)).sum(); done |= edge
    return 100 * good / all_ if all_ else 0


def lay(im, rgb):
    """On a plain ground, with some of it around."""
    w = Image.new("RGBA", (208, 208), (0, 0, 0, 0)); w.paste(im, (8, 8)); g = Image.new("RGBA", w.size, rgb + (255,))
    return np.asarray(w)[..., 3], np.asarray(Image.alpha_composite(g, w).convert("RGB"))


def blur(a, r):
    """The blur of the launcher: the mean of a square, twice."""
    n = max(1, int(r * 1.2 + .5))
    for _ in range(2):
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(n + 1, n) if q == ax else (0, 0) for q in (0, 1)]), ax); w = 2 * n + 1
            a = (np.take(c, range(w, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - w), ax)) / w
    return a


def edged(im, halo, dark):
    """A picture with the soft edge that the launcher lays under it: light on a dark ground, dark on any other. The shadow in the picture gets none.
    It is left out where the thing itself is, so glass stays clear."""
    a = np.asarray(im)[..., 3] / 255; z = blur(np.clip((a - .6) / .3, 0, 1), halo["width"] * im.width / 108)
    q = np.zeros((im.height, im.width, 4), np.uint8); q[..., :3] = WHITE if dark else NIGHT; q[..., 3] = np.clip(z * 2, 0, 1) * (1 - np.clip((a - .6) / .2, 0, 1)) * halo["solid"] * 255 + .5
    return Image.alpha_composite(Image.fromarray(q), im)


def seen_soft(thing, full, rgb, least):
    """The same for a picture with a soft edge, which has no line to measure at: percent of the outline of the thing where
    something between four rows inside and five rows outside is at least `least` to 1 from the ground."""
    m = 12; on = np.pad(np.asarray(thing)[..., 3], m) > 153; g = Image.new("RGBA", (on.shape[1], on.shape[0]), rgb + (255,)); g.alpha_composite(full, (m, m))
    l, b = light(np.asarray(g)[..., :3]), float(light(rgb)); far = (np.maximum(l, b) + .05) / (np.minimum(l, b) + .05) >= least
    at = lambda q, dx, dy: np.roll(q, (-dy, -dx), (0, 1))
    done, good, all_ = np.zeros_like(on), 0, 0
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge = on & ~done & ~at(on, dx, dy) & ~at(on, 3 * dx, 3 * dy); hit = np.zeros_like(on)
        for z in range(-4, 6):
            hit |= at(far, z * dx, z * dy)
        all_ += edge.sum(); good += (edge & hit).sum(); done |= edge
    return 100 * good / all_ if all_ else 0


def seen_dots(im, n, rgb):
    """The same for a picture of n by n dots, counted in dots: percent of the outline where the outermost dot or the one behind it is at least LEAST to 1 from the ground."""
    k = im.width // n; q = np.asarray(im)[k // 2::k, k // 2::k]; on, l, b = np.pad(q[..., 3] > 0, 2), np.pad(light(q[..., :3]), 2), float(light(rgb))
    far = on & ((np.maximum(l, b) + .05) / (np.minimum(l, b) + .05) >= LEAST); at = lambda a, dx, dy: np.roll(a, (-dy, -dx), (0, 1)); good = all_ = 0
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge = on & ~at(on, dx, dy); all_ += edge.sum(); good += (edge & (far | at(far, -dx, -dy))).sum()
    return 100 * good / all_ if all_ else 0


def lab(rgb):
    c = np.asarray(rgb, np.float32) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = np.stack([(c * m).sum(-1) for m in ((.4339, .3762, .1899), (.2126, .7152, .0722), (.0177, .1095, .8728))], -1); q = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * q[..., 1] - 16, 500 * (q[..., 0] - q[..., 1]), 200 * (q[..., 1] - q[..., 2])], -1)


def grow(m, n):
    for _ in range(n):
        q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m


def flood(seed, free):
    """All that can be reached from seed through free."""
    while True:
        q = seed.copy(); q[1:] |= seed[:-1] & free[1:]; q[:-1] |= q[1:] & free[:-1]; q[:, 1:] |= q[:, :-1] & free[:, 1:]; q[:, :-1] |= q[:, 1:] & free[:, :-1]
        if (q == seed).all():
            return q
        seed = q


def lost(thing, full, rgb):
    """Percent of the thing that its largest lost part has. A part is lost if it has nearly the color of the ground and no line of three pixels of 192 keeps it from running out into it: the dark shackle of a lock on a dark ground."""
    m = 6; a = np.pad(np.asarray(thing)[..., 3], m) > 153; g = Image.new("RGBA", (a.shape[1], a.shape[0]), rgb + (255,)); g.alpha_composite(full, (m, m))
    wall = np.sqrt(((lab(np.asarray(g)[..., :3]) - lab(np.array(rgb, np.float32))) ** 2).sum(-1)) >= NEAR; same = ~wall
    wall = grow(~grow(~wall, 1), 1); rim = np.zeros_like(a); rim[0] = rim[-1] = rim[:, 0] = rim[:, -1] = True
    p = flood(rim, ~wall) & a & same; left = grow(~grow(~p, 3), 3) & p; best = 0                                      # a thin rim is no part
    while left.sum() > best:
        s = np.zeros_like(a); s[tuple(np.argwhere(left)[0])] = True; s = flood(s, left); best = max(best, int(s.sum())); left &= ~s
    return 100 * best / a.sum()


def look_at(job):
    """What is wrong with one drawing in one look, and its numbers."""
    d, look, name = job; d = Drawings(d); wrong, out = [], {}
    if d.looks[look].get("plate"):
        tile, thing = d.icon(name, look, 192, True, False, True)
        full = picture(tile * (1 - thing[..., 3:]) + thing)
        out["tile"] = seen(np.asarray(picture(thing))[..., 3], np.asarray(Image.alpha_composite(Image.new("RGBA", full.size, (0, 0, 0, 255)), full).convert("RGB")))
    else:
        for g, rgb in GROUNDS.items():
            for dark in ((False,), (False, True), (True,))[list(GROUNDS).index(g)]:
                im = d.icon(name, look, 192, dark, False)
                out[g + (" with a light rim" if dark and g == "middle" else "")] = seen(*lay(im, rgb))
        a = np.asarray(d.icon(name, look, 192, False, False))[..., 3]
        cut = max(int((e > 128).sum()) for e in (a[0], a[-1], a[:, 0], a[:, -1]))
        if cut > 3:
            wrong.append(f"{name}: {look} is cut off at the edge, {cut} dots")
    return look, name, out, wrong


def picture_at(job):
    path, name, halo, dots = job; wrong, out = [], {}; own = path.parent.relative_to(ICONS).as_posix()
    try:
        with Image.open(path) as im:
            im.load(); kind, size, mode = im.format, im.size, im.mode; im = im.convert("RGBA")
    except Exception as e:
        return own, name, out, [f"{path.name} cannot be read: {e}"]
    if kind != "WEBP" or size != (SIDE, SIDE) or mode != "RGBA":
        return own, name, out, [f"{path.name} is {kind} {size} {mode}, it has to be WebP, {SIDE} by {SIDE}, on a clear ground"]
    if path.stat().st_size > MOST_ONE:
        wrong.append(f"{path.name} is {path.stat().st_size} bytes, {MOST_ONE} at most")
    a = np.asarray(im)[..., 3]
    if not .15 < (a > 128).mean() < .98 or a[[0, 0, -1, -1], [0, -1, 0, -1]].max() > 20:
        wrong.append(f"{path.name} is empty, or has no clear corners")
    n = len(np.unique(a[(a > 0) & (a < 128)]))
    if ((a > 0) & (a < 60)).mean() > .01 and n < LEVELS:          # a hundredth of the picture that is faint is a shadow, less is only a smooth edge
        wrong.append(f"{path.name} has only {n} levels in its shadow, it needs {LEVELS}: store the transparency without loss")
    small = im.resize((192, 192), Image.LANCZOS)
    for g, rgb in GROUNDS.items():
        if (q := lost(small, edged(small, halo, g == "dark") if halo else small, rgb)) > PART:
            wrong.append(("later " if own.split("/")[0] in FROM_BEFORE else "by eye " if own.split("/")[0] in BY_EYE else "") + f"{name}: a part of {q:.0f} percent vanishes on {g}")
    if dots:
        k = SIDE // dots; b = np.asarray(im).astype(int).reshape(dots, k, dots, k, 4)
        if np.ptp(b, (1, 3)).any() or not set(np.unique(a)) <= {0, 255}:
            wrong.append(f"{path.name} is not made of {dots} by {dots} even dots, each solid or clear")
        return own, name, {g: seen_dots(im, dots, rgb) for g, rgb in GROUNDS.items()}, wrong
    if halo:
        return own, name, {g: seen_soft(small, edged(small, halo, g == "dark"), rgb, SOFT_MIDDLE if g == "middle" else LEAST) for g, rgb in GROUNDS.items()}, wrong
    return own, name, {g: seen(*lay(small, rgb)) for g, rgb in GROUNDS.items()}, wrong


def sum_of(folder):
    """One sum over all pictures of a set, in the order of their names."""
    h = hashlib.sha256()
    for p in sorted(folder.glob("*.webp")):
        if p.stem in OWN:
            continue                                            # put together from pictures that are in the sum already
        h.update(p.read_bytes())
    return h.hexdigest()


def match_wrong(folder, m):
    """What is wrong with the material for apps a set has no picture for, or nothing."""
    if not (isinstance(m, dict) and m.keys() <= {"finish", *LAYERS} and m.get("finish") in FINISHES and ("under" in m or "face" in m)):
        return f"match has a finish of {', '.join(FINISHES)}, and a layer under or face"
    for n in (m[k] for k in LAYERS if k in m):
        if not (re.fullmatch(r"match/[a-z0-9-]+\.webp", n) and (folder / n).is_file()):
            return f"match: there is no file {n}"
        with Image.open(folder / n) as im:
            if im.format != "WEBP" or im.size != (SIDE, SIDE):
                return f"match: {n} has to be WebP, {SIDE} by {SIDE}"
        if (folder / n).stat().st_size > MOST_ONE:
            return f"match: {n} is more than {MOST_ONE} bytes"


def check(sets, d):
    wrong, numbers, jobs = [], {}, []
    need = lambda ok, why: ok or wrong.append(why) or False
    need(len(JOBS) == 61 == len(set(JOBS)), "JOBS has to name 61 different jobs")
    need(set(d.jobs) == set(JOBS + OWN), f"drawings.json: missing {sorted(set(JOBS + OWN) - set(d.jobs))}, not known {sorted(set(d.jobs) - set(JOBS + OWN))}")
    need(all(0 < len(j["name"]) <= 24 for j in d.jobs.values()), "drawings.json: a name is 1 to 24 letters")
    for o in sets:
        w = o.get("id", "?"); folder = ICONS / w
        if not need(o.keys() - {"dots", "needs"} == MUST, f"{w}: missing {sorted(MUST - o.keys())}, not known {sorted(o.keys() - MUST - {'dots', 'needs'})}"):
            continue
        need(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", w) and 0 < len(o["name"]) <= 24 and 0 < len(o["about"]) <= 120, f"{w}: id, name or about")
        need(1 <= len(o["colors"]) <= 7 and all(HEX.match(c) for c in o["colors"]), f"{w}: 1 to 7 colors, #RRGGBB in capitals")
        need(("dots" in o) == ("needs" in o) and ("dots" not in o or o["needs"] == 2 and o["dots"] in range(8, 109) and SIDE % o["dots"] == 0 and not any("halo" in o[p] or "look" in o[p] for p in ("day", "night"))),
             f"{w}: a set of dots says how many, a whole number of times in {SIDE}, needs 2, and has pictures without a halo")
        for part in ("day", "night"):
            s = o[part]
            if "match" in s:
                bad = "drawn" not in s and "only a set of pictures has a match" or match_wrong(folder, s["match"])
                need(not bad, f"{w}: {part}: {bad}")
                s = {k: v for k, v in s.items() if k != "match"}
            if not need(s.keys() in ({"look"}, {"drawn"}, {"drawn", "halo"}), f"{w}: {part} has either a look or pictures, and only pictures may have a halo"):
                continue
            h = s.get("halo")
            if h is not None and not need(h.keys() == {"width", "solid"} and .3 <= h["width"] <= 6 and 0 < h["solid"] <= 1 and h == o["day"].get("halo") == o["night"].get("halo"), f"{w}: a halo has a width of .3 to 6 and is solid up to 1, the same by day and at night"):
                continue
            if "look" in s:
                if need(s["look"] in d.looks, f"{w}: there is no look {s['look']}"):
                    jobs += [("look", s["look"], j) for j in JOBS + OWN if j in d.jobs]
            else:
                if not need(s["drawn"] == "all" or part == "night" and s["drawn"] == "night", f"{w}: {part} is drawn all, and only the night may have pictures of its own"):
                    continue
                own = folder / "night" if s["drawn"] == "night" else folder; files = {p.stem for p in own.glob("*.webp")}
                need(files == set(JOBS + OWN), f"{w}: {part}: missing {sorted(set(JOBS + OWN) - files)}, not known {sorted(files - set(JOBS + OWN))}")
                need(sum(p.stat().st_size for p in own.glob("*.webp")) <= MOST_SET, f"{w}: more than {MOST_SET} bytes")
                jobs += [("picture", own.relative_to(ICONS).as_posix(), j) for j in JOBS + OWN if j in files]
    need(len({o.get("id") for o in sets}) == len(sets), "two sets with one id")
    jobs = list(dict.fromkeys(jobs)); soft = {o.get("id"): o.get("day", {}).get("halo") for o in sets}; dots = {o.get("id"): o.get("dots") for o in sets}
    seen_by_eye = {i for i, was in BY_EYE.items() if sum_of(ICONS / i) == was}
    with ProcessPoolExecutor() as pool:
        a = pool.map(look_at, [(d.o, w, j) for k, w, j in jobs if k == "look"], chunksize=8)
        b = pool.map(picture_at, [(ICONS / w / f"{j}.webp", j, soft.get(w.split("/")[0]), dots.get(w.split("/")[0])) for k, w, j in jobs if k == "picture"], chunksize=8)
        for w, name, out, bad in [*a, *b]:
            if w.split("/")[0] in seen_by_eye:
                if "--numbers" in sys.argv:
                    print(*(f"{w}: {x[7:]}, passed by eye\n" for x in bad if x.startswith("by eye ")), sep="", end="")
                bad = [x for x in bad if not x.startswith("by eye ")]
            wrong += [f"{w}: {x.removeprefix('by eye ')}" for x in bad if not x.startswith("later ")]
            if "--numbers" in sys.argv:
                print(*(f"{w}: {x[6:]}, from before this rule" for x in bad if x.startswith("later ")), sep="\n", end="\n" if any(x.startswith("later ") for x in bad) else "")
            for g, v in out.items():
                numbers.setdefault((w, g), {})[name] = v
                if g in EDGE_BY_EYE.get(w.split("/")[0], ((),))[0] and w.split("/")[0] in seen_by_eye:
                    if v < CLEAR and "--numbers" in sys.argv:
                        print(f"{w}: {name} has {v:.0f} percent of its outline on {g}, passed by eye")
                    continue
                need(v >= CLEAR, f"{w}: {name} is hard to see on {g}, {v:.0f} percent of its outline")
    return wrong, numbers


# ---- Pictures to look at
def files_of(s):
    """Each job and its file: the night may have pictures of its own, in the folder night."""
    return {j: ("night/" if s["drawn"] == "night" else "") + f"{j}.webp" for j in sorted(JOBS + OWN)}


def icon(o, part, job, px, d):
    s = o[part]
    if "look" in s:
        return d.icon(job, s["look"], px, part == "night")
    im = Image.open(ICONS / o["id"] / files_of(s)[job]).convert("RGBA").resize((px, px), Image.LANCZOS)
    return edged(im, s["halo"], part == "night") if "halo" in s else im


def grid(o, part, jobs, wide, px, gap, d):
    ground = {"day": (233, 237, 245), "night": (13, 17, 30)}[part]
    if "gold" in str(o[part]):
        ground = {"day": (244, 234, 214), "night": (11, 42, 32)}[part]
    rows = -(-len(jobs) // wide); im = Image.new("RGBA", (wide * (px + gap) + gap, rows * (px + gap) + gap), ground + (255,))
    for i, j in enumerate(jobs):
        im.alpha_composite(icon(o, part, j, px, d), (gap + i % wide * (px + gap), gap + i // wide * (px + gap)))
    return im.convert("RGB")


FIRST = "phone messages mail camera photos maps calendar clock music weather files settings store notes games health".split()
SHEETS = {"drawn": ["drawn", "drawn-gold"], **{x: [x] for x in (
    "enamel", "cut-paper", "little-town", "watercolor", "white-thread", "tile-street", "toy-shelf", "pastel-shelf", "glass-shelf", "filled-outline", "sticker", "gradient", "neon", "flat", "frosted-glass", "pixel", "two-inks", "building-blocks", "on-foot", "colored-outline", "linocut", "front-desk", "stained-glass", "big-and-clear", "woodblock", "gold-and-black", "soft-glow", "blue-studio", "fruit-stand",
    "line-and-one-blue", "color-cards", "lit-tiles", "adventure-bag", "colored-shadow", "night-tiles", "pastel-corner", "blocks-and-thread", "one-ribbon", "chubby", "gray-and-black", "small-planets", "one-dot-of-black", "little-movers", "street-party", "line-with-a-lamp", "broken-line", "dot-matrix", "folder-for-each",
    "little-stones", "sewn-on", "blue-brushwork", "loud-dots", "washed-ashore", "leather-and-brass",
    "rolled-paper", "iced-cookies", "mid-century", "snowed-in", "burin-and-ink", "five-chalks",
    "foil-balloons", "pressed-flowers", "cogs-and-springs", "inlaid-wood", "poured-sweets", "tin-toys", "felt", "modeling-clay", "folded-paper", "realistic", "crochet", "beige-desktop", "sixteen-colors", "office-blue", "drawn-night", "topiary", "drawn-color", "paper-lanterns", "strung-beads", "patchwork", "clay-and-paper", "woven-willow", "cardboard", "fuzzy-wire", "rainbow-scratch", "stoneware", "terrazzo", "balsa-glider", "pocket-gloss", "whittled-wood", "hammered-copper", "paper-and-steel", "blown-glass", "dial-up-tunes", "puffer", "palette-knife", "forest-finds", "soft-plastic", "candlelight", "mended-in-gold", "cut-gems", "shell-and-lacquer", "built-of-sand", "colored-pencil", "bright-metal", "balancing-act", "pink-plaster", "velvet-and-brass", "alabaster")}}


def pictures(sets, d, again):
    by = {o["id"]: o for o in sets}
    for o in sets:
        for part in ("day", "night"):
            p = ICONS / o["id"] / "preview" / f"{part}.webp"
            if again or not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True); grid(o, part, FIRST, 4, 108, 21, d).crop((0, 0, 537, 537)).resize((540, 540), Image.LANCZOS).save(p, "WEBP", quality=86, method=6)
    for name, ids in SHEETS.items():
        p = ROOT / "docs" / "icons" / f"{name}.webp"
        if again or not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            all_ = [grid(by[i], "night" if i == "drawn-gold" else "day", JOBS, 16, 84, 16, d) for i in ids]
            im = Image.new("RGB", (all_[0].width, sum(q.height for q in all_))); y = 0
            for q in all_:
                im.paste(q, (0, y)); y += q.height
            im.save(p, "WEBP", quality=86, method=6)


def layers_of(s):
    return [s["match"][k] for k in LAYERS if k in s.get("match", {})]


def entry(p):
    b = p.read_bytes()
    return {"path": p.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def listed(sets):
    out = []
    for o in sets:
        folder = ICONS / o["id"]; x = {k: o[k] for k in ("id", "name", "about", "tags", "by", "license", "added", "colors")}
        x["needs"] = o.get("needs", 1); x |= {"dots": o["dots"]} if "dots" in o else {}; x["preview"] = {p: entry(folder / "preview" / f"{p}.webp") for p in ("day", "night")}
        drawn = "drawn" in o["day"]
        x["files"] = {n: entry(folder / n) for p in ("day", "night") for n in [*files_of(o[p]).values(), *layers_of(o[p])]} if drawn else {}
        x["bytes"] = sum(f["bytes"] for f in x["files"].values())
        x["day"], x["night"] = ({**o[p], "drawn": files_of(o[p])} if "drawn" in o[p] else o[p] for p in ("day", "night"))
        out.append(x)
    return json.dumps({"format": FORMAT, "updated": max(o["added"] for o in sets), "icons": out}, indent=1, ensure_ascii=False) + "\n"


def main():
    sets = json.loads((ICONS / "sets.json").read_text())["sets"]
    try:
        d = Drawings(json.loads((ICONS / "drawings.json").read_text())); wrong, numbers = check(sets, d)
    except (ValueError, KeyError, TypeError) as e:
        sys.exit(f"drawings.json cannot be used: {e!r}")
    import apps                                             # here, because apps takes from this file
    wrong += apps.check()
    if "--numbers" in sys.argv:
        for (w, g), v in numbers.items():
            low = sorted(v.items(), key=lambda q: q[1])[:3]
            print(f"{w:12} {g:24} middle {np.median(list(v.values())):3.0f}   lowest " + ", ".join(f"{n} {k:.0f}" for n, k in low))
    if not wrong and "--check" not in sys.argv:
        pictures(sets, d, "--again" in sys.argv); (ICONS / "icons.json").write_text(listed(sets))
    if not wrong:
        try:
            ok = (ICONS / "icons.json").read_text() == listed(sets)
        except FileNotFoundError as e:
            ok = False
        if not ok:
            wrong.append("icons.json is old or a preview is missing, run python3 tools/icons.py")
        for o in sets:
            for p in ("day", "night"):
                f = ICONS / o["id"] / "preview" / f"{p}.webp"
                if f.exists() and Image.open(f).size != (540, 540):
                    wrong.append(f"{f.relative_to(ROOT)} has to be 540 by 540")
    if wrong:
        sys.exit("\n".join(wrong))
    print(f"{len(sets)} icon sets are fine, {len(JOBS)} icons each")


if __name__ == "__main__":
    main()
