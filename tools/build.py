#!/usr/bin/env python3
"""Makes the quick grabs, checks every wallpaper and writes catalog.json.

  python3 tools/build.py            make everything that is missing or out of date
  python3 tools/build.py --all      make everything again
  python3 tools/build.py --check    change nothing, fail when something is wrong (CI runs this)
"""
import hashlib, os, json, math, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
import clock
import grid
from smooth_live import Live, outline
from world import LOOP, PARTS, SEASONS, WEATHERS, together

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = "https://raw.githubusercontent.com/tktino/smooth-wallpapers/main/"
FORMAT = 1
THUMB, TALL, WIDE, MOTION = (216, 468), (540, 1170), (880, 560), (216, 468)
LIVE_TALL, LIVE_WIDE = (648, 1404), (1018, 648)                  # here the usual dot is just 3 pixels, so the preview shows as much as a phone does
HIFI_TALL, HIFI_WIDE = (1440, 3120), (2560, 1600)
KINDS = {"scene", "picture", "live"}
MOST = {"live": 256 * 1024, "image": 8 * 1024 * 1024, "thumb": 24 * 1024, "preview": 160 * 1024}
CATEGORIES = json.loads((ROOT / "categories.json").read_text())
wrong = []


def need(ok, why):
    if not ok:
        wrong.append(why)
    return ok


# ---- Checking a live file. The launcher refuses what does not pass here.
HEX = re.compile(r"#[0-9A-Fa-f]{6}$")
FIELDS = {  # what each kind has to have, and what it may have
    "pixels": ({"rows", "colors", "cell"}, {"at", "off", "hold", "tile"}),
    "path": ({"d"}, {"fill", "stroke", "width", "at", "off", "tile"}),
    "fall": ({"count", "sprites", "cell", "speed"}, {"seed", "sway", "swing", "drift", "snap"}),
    "scatter": ({"count", "cell", "colors", "every"}, {"seed", "glow", "between"}),
    "burst": ({"every", "rise", "from", "life", "sparks", "reach", "cell", "colors"}, {"seed", "at", "off", "phase", "fall", "wander", "tip"}),
}


def check_live(name, o):
    need(o.get("format") == FORMAT, f"{name}: format has to be {FORMAT}")
    need(grid.even(o) is o, f"{name}: sprites finer than the dot of the picture, run python3 tools/grid.py {name.split()[0]}")
    need(5 <= o.get("fps", 0) <= 60, f"{name}: fps has to be 5 to 60")
    need(0 <= o.get("clock", .5) <= 1, f"{name}: clock has to be 0 to 1")
    g = o["ground"]
    need(g["colors"] and all(HEX.match(c) for c in g["colors"]), f"{name}: ground colors")
    need(len(g.get("at", g["colors"])) == len(g["colors"]), f"{name}: ground has as many places as colors")
    need(0 < len(o["layers"]) <= 64, f"{name}: 1 to 64 layers")
    dots = 0
    for i, n in enumerate(o["layers"]):
        w = f"{name}: layer {i} ({n.get('kind')})"
        if not need(n.get("kind") in FIELDS, f"{w}: no such kind"):
            continue
        must, may = FIELDS[n["kind"]]
        need(must <= n.keys(), f"{w}: needs {sorted(must - n.keys())}")
        extra = n.keys() - must - may - {"kind", "depth", "alpha", "moves"}
        need(not extra, f"{w}: does not know {sorted(extra)}")
        need(0 <= n.get("depth", 0) <= 1, f"{w}: depth has to be 0 to 1")
        need(n.get("cell", 1) >= 1, f"{w}: cell has to be 1 or more")
        need(n["kind"] != "pixels" or n.get("tile", True) is True, f"{w}: tile is true for pixels, the launcher repeats them at their own width")
        for s in [n] if n["kind"] == "pixels" else n.get("sprites", []):
            need(1 <= len(s["rows"]) <= 256 and all(len(r) <= 256 for r in s["rows"]), f"{w}: a sprite is at most 256 by 256")
            need(all(HEX.match(c) for c in s["colors"].values()), f"{w}: colors are #RRGGBB")
        if isinstance(n.get("colors"), list):
            need(n["colors"] and all(HEX.match(c) for c in n["colors"]), f"{w}: colors are #RRGGBB")
        for k in ("fill", "stroke", "tip"):
            need(k not in n or HEX.match(n[k]), f"{w}: {k} is #RRGGBB")
        if n["kind"] == "path":
            need(not re.search(r"[a-zABD-GI-KN-PR-UW-Y]", n["d"]), f"{w}: only M L H V C Q Z, in capitals")
            need(outline(n["d"]), f"{w}: draws nothing")
        dots += n.get("count", 0) + n.get("sparks", 0) * 3
        for m in n.get("moves", []):
            k = m["keys"]
            need(m["what"] in ("x", "y", "scale", "turn", "alpha") and m["every"] > 0, f"{w}: a move")
            need(m.get("ease", "smooth") in ("smooth", "line", "step"), f"{w}: ease")
            need(k[0][0] == 0 and k[-1][0] == 1 and all(a[0] < b[0] for a, b in zip(k, k[1:])), f"{w}: keys run from 0 to 1")
    need(dots <= 800, f"{name}: {dots} moving dots, 800 at most, for the battery")


SEAMS = (181, 421), (401, 179), (197, 233)          # a tall phone, a tablet on its side, a foldable


def seams(o):
    """The moments when a layer jumps: a move that starts over somewhere else, or two keys with next to no time between them."""
    out = {}
    for i, n in enumerate(o["layers"]):
        for m in n.get("moves", []):
            k, e = m["keys"], m["every"]
            same = lambda a, b: abs(a - b) < 1e-6 or m["what"] == "turn" and abs((a - b) % 360) < 1e-6
            cuts = [] if same(k[0][1], k[-1][1]) else [(0, 0)]
            cuts += [(a[0], b[0]) for a, b in zip(k, k[1:]) if b[0] - a[0] < 0.0015 and not same(a[1], b[1])]
            if m.get("ease") == "step" and m["what"] == "alpha":        # pictures that take turns
                cuts = []
            if m.get("ease") == "step" and m["what"] in "xy" and n["kind"] == "pixels":     # pixel art that moves by whole dots, two at most
                wide = max(map(len, n["rows"])) * n["cell"] if n.get("tile") else None
                near = lambda a, b: abs(a - b) <= 2 * n["cell"] + 1e-6 or wide and abs(abs(a - b) - wide) <= n["cell"] + 1e-6
                cuts = [c for c in cuts if not near(*[next(v for p, v in reversed(k) if p <= q) for q in c])]
            for a, b in cuts:
                for r in range(round(o["loop"] / e)):
                    t0, t1 = ((a - m.get("phase", 0)) % 1 + r) * e, ((a - m.get("phase", 0)) % 1 + r + b - a) * e
                    out.setdefault((round(t0, 7), round(t1, 7)), set()).add(i)
    return out


def differs(o, t0, t1, size):
    a, b = (Live(o).draw(*size, t).convert("RGB") for t in (t0, t1))
    return sum(ImageChops.difference(a, b).convert("L").histogram()[14:])


def check_loop(name, o):
    """After `loop` seconds everything is where it was, and nobody can see where it starts over."""
    loop = o.get("loop", 0)
    if not need(4 <= loop <= 60, f"{name}: loop has to be 4 to 60 seconds"):
        return
    whole = lambda e: abs(loop / e - round(loop / e)) < 1e-6 and loop / e > 0.5
    for i, n in enumerate(o["layers"]):
        w = f"{name}: layer {i} ({n['kind']})"
        need(n["kind"] not in ("fall", "burst"), f"{w}: chance never repeats. tools/kit.py has falling() and firework()")
        need(n["kind"] != "scatter" or n["every"][0] == n["every"][1] and whole(n["every"][0]), f"{w}: every has to be one time that fits the loop")
        need(all(whole(m["every"]) for m in n.get("moves", [])), f"{w}: a move does not fit the loop")
    if any(x.startswith(name + ":") for x in wrong):
        return
    e = 0.000001
    # Off the middle a little: right on the edge of a pixel, rounding alone could look like a jump.
    aside = lambda n: {**n, "off": [n.get("off", [0, 0])[0] + 0.137, n.get("off", [0, 0])[1] + 0.211]} if n["kind"] in ("path", "pixels") else n
    o = {**o, "layers": [aside(n) for n in o["layers"]]}
    for (t0, t1), which in seams(o).items():
        few = {**o, "ground": {"colors": ["#808080"]}, "layers": [o["layers"][i] for i in sorted(which)]}
        for size in SEAMS:
            if differs(few, t0 - e, t1 + e, size) > 12 and differs(o, t0 - e, t1 + e, size) > 12:
                need(False, f"{name}: one can see it jump at second {t0} (layers {sorted(which)}, {size[0]} by {size[1]})")
                break
    need(differs(o, o["still"], o["still"] + loop, SEAMS[0]) <= 12, f"{name}: the loop does not come back to where it was")


def check_ways(name, o):
    """Shapes in one filled path that overlap have to run the same way around: where they do not, the launcher leaves a hole."""
    for i, l in enumerate(o["layers"]):
        if l["kind"] != "path" or not l.get("fill"):
            continue
        two = [], []
        for shape in outline(l["d"]):
            p = shape[0]
            if len(p) < 3:
                continue
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
            xs, ys = [v[0] for v in p], [v[1] for v in p]
            two[area > 0].append((min(xs), min(ys), max(xs), max(ys)))
        need(not any(a[0] < b[2] - 0.2 and b[0] < a[2] - 0.2 and a[1] < b[3] - 0.2 and b[1] < a[3] - 0.2 for a in two[0] for b in two[1]), f"{name}: layer {i}: shapes that overlap run in opposite ways, which leaves a hole")


# ---- Making pictures
def save(im, path, quality=82):
    most = MOST["thumb"] if path.name == "thumb.webp" else MOST["preview"] if path.parent.name == "preview" else MOST["image"]
    im.convert("RGB").save(path, "WEBP", quality=quality, method=6)
    while path.stat().st_size > most and quality > 40:      # busy pictures take more room
        quality -= 6
        im.convert("RGB").save(path, "WEBP", quality=quality, method=6)
    print("made", path.relative_to(ROOT))


def fit(im, size):
    """Fills the size, cut evenly on all sides."""
    k = max(size[0] / im.width, size[1] / im.height)
    im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
    x, y = (im.width - size[0]) // 2, (im.height - size[1]) // 2
    return im.crop((x, y, x + size[0], y + size[1]))


def motion(live, path):
    """One whole loop, so the preview never jumps either."""
    loop = live.o["loop"]
    fps = 10 if loop <= 24 else 8
    m = round(loop * fps)
    frames = [live.dots(*MOTION, live.still + loop * i / m).convert("RGB") for i in range(m)]
    frames[0].save(path, "WEBP", save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0, quality=45, method=4)
    if path.stat().st_size > 3.5 * 1024 * 1024:                  # the whole picture moves: half as many frames, still one whole loop
        frames = frames[::2]
        frames[0].save(path, "WEBP", save_all=True, append_images=frames[1:], duration=round(2000 / fps), loop=0, quality=35, method=6)
    print("made", path.relative_to(ROOT))


def make(d, o, again):
    pre = d / "preview"
    pre.mkdir(exist_ok=True)
    if o["kind"] == "live":
        src = d / "live.json"
        jobs = {pre / "thumb.webp": (THUMB, 78), pre / "tall.webp": (LIVE_TALL, 82), pre / "wide.webp": (LIVE_WIDE, 82), d / "still-tall.webp": (HIFI_TALL, 92), d / "still-wide.webp": (HIFI_WIDE, 92)}
        old = lambda p: again or not p.exists() or p.stat().st_mtime < src.stat().st_mtime
        live = Live(src)
        for p, (size, q) in jobs.items():
            if old(p):
                save(live.dots(*size, live.still), p, q)
        if old(pre / "motion.webp"):
            motion(live, pre / "motion.webp")
        if (d / "scenes").exists():
            p = pre / "seasons.webp"
            if again or not p.exists() or p.stat().st_mtime < src.stat().st_mtime:
                show = [("spring", "dawn", "fog"), ("spring", "day", "clear"), ("summer", "day", "storm"), ("summer", "dusk", "clear"), ("autumn", "day", "cloudy"), ("autumn", "dusk", "rain"), ("winter", "day", "snow"), ("winter", "night", "clear")]
                sheet = Image.new("RGB", (4 * 180 + 3 * 6, 2 * 390 + 6), "#FFFFFF")
                for i, (season, part, kind) in enumerate(show):
                    o_ = together(json.loads((d / "scenes" / f"{season}-{part}.json").read_text()), json.loads((ROOT / "weather" / f"{kind}-{part}.json").read_text()))
                    sheet.paste(Live(o_).draw(180, 390, 7.32).convert("RGB"), (i % 4 * 186, i // 4 * 396))
                save(sheet, p, 80)
        for f in versions(d)[1:]:
            for name, size, q in (("thumb", THUMB, 78), ("tall", LIVE_TALL, 82)):
                p = pre / f"{name}{f.stem[4:]}.webp"
                if again or not p.exists() or p.stat().st_mtime < f.stat().st_mtime:
                    other = Live(f)
                    save(other.dots(*size, other.still), p, q)
    else:
        if o["kind"] == "scene":
            day = next((x for x in o["lights"] if x["at"] == 1), o["lights"][0])
        else:
            day = o
        for name, src, size, q in (("thumb", "tall", THUMB, 78), ("tall", "tall", TALL, 82), ("wide", "wide", WIDE, 82)):
            p = pre / f"{name}.webp"
            if src in day and (again or not p.exists()):
                save(fit(Image.open(d / day[src]), size), p, q)


def versions(d):
    """The live files of a wallpaper: its own, and the one for the other light if there is one."""
    return [f for f in (d / "live.json", d / "live-day.json", d / "live-night.json") if f.exists()]


def title(f):
    return f.parent.name + f.stem[4:]


def loops(f):
    """What is wrong with the loop of one live file. Runs beside others."""
    wrong.clear()
    o = json.loads(f.read_text())
    check_loop(title(f), o)
    check_ways(title(f), o)
    return list(wrong)


def situation(job):
    """A living place in one season, part of the day and weather: its loop and the clock. Runs beside others."""
    wrong.clear()
    place, kind = job
    part = place.stem.split("-")[1]
    o = together(json.loads(place.read_text()), json.loads((ROOT / "weather" / f"{kind}-{part}.json").read_text()))
    name = f"{place.parent.parent.name} {place.stem} {kind}"
    check_live(name, o)
    check_loop(name, o)
    check_ways(name, o)
    return list(wrong) + unquiet(name, clock.look(name, o=o), True)


def quiet(f):
    """What stands in the way of the time on the home screen, for every kind of wallpaper. Runs beside others."""
    d, live = (f.parent, True) if f.suffix == ".json" else (f, False)
    r = clock.look(d.name, f.name if live else "live.json")
    return unquiet(title(f) if live else d.name, r, live)


def unquiet(name, r, live):
    why = [("front", r["front"] > 0 and live, "something passes in front of the clock"), ("dim", r["dim"] < 2.5, "it gets too bright behind the clock"), ("busy", r["busy"] > 10, "too many hard edges behind the clock"), ("stir", r["stir"] > 12, "too much moves behind the clock")]
    return [f"{name}: {w} ({k} {r[k]})" for k, bad, w in why if bad]


# ---- The catalog
def entry(path, kind):
    if not need(path.exists(), f"{path.relative_to(ROOT)} is missing"):
        return None
    b = path.read_bytes()
    need(len(b) <= MOST[kind], f"{path.relative_to(ROOT)} is {len(b)} bytes, {MOST[kind]} at most")
    e = {"path": path.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    if path.suffix != ".json":
        with Image.open(path) as im:
            e["w"], e["h"] = im.size
    return e


def colors(path):
    """Four main colors, for a tile that has not loaded yet."""
    q = Image.open(path).convert("RGB").quantize(4, kmeans=2)
    p = q.getpalette()
    return ["#%02X%02X%02X" % tuple(p[i * 3:i * 3 + 3]) for _, i in sorted(q.getcolors(), reverse=True)]


def describe(d, o):
    w = o["id"]
    need(w == d.name and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", w), f"{d.name}: id is the name of its folder, a-z 0-9 -")
    need(o["kind"] in KINDS, f"{w}: kind is one of {sorted(KINDS)}")
    need(o.get("category") in [c["id"] for c in CATEGORIES], f"{w}: category is one of those in categories.json")
    need(0 < len(o["name"]) <= 24, f"{w}: a name of at most 24 letters")
    for k in ("by", "license", "added", "about"):
        need(o.get(k), f"{w}: {k} is missing")
    x = {k: o[k] for k in ("id", "name", "kind", "category", "about", "by", "license", "added", "tags") if k in o}
    x["needs"] = o.get("needs", 1)
    if "subject" in o:   # where the subject stands, when a launcher cannot tell by itself: the point of a layer's "at", then left, top, right, bottom from it in units
        q = o["subject"]
        need(o["kind"] == "live" and len(q) == 6 and all(isinstance(v, (int, float)) for v in q) and 0 <= q[0] <= 1 and 0 <= q[1] <= 1 and q[2] < q[4] and q[3] < q[5], f"{w}: subject is at x, at y, left, top, right, bottom")
        x["subject"] = q
    if "builtin" in o:
        x["builtin"] = o["builtin"]
    x["colors"] = colors(d / "preview/thumb.webp") if (d / "preview/thumb.webp").exists() else []
    x["preview"] = {"thumb": entry(d / "preview/thumb.webp", "thumb"), "tall": entry(d / "preview/tall.webp", "preview")}
    if (d / "preview/wide.webp").exists():
        x["preview"]["wide"] = entry(d / "preview/wide.webp", "preview")
    if o["kind"] == "live":
        live = json.loads((d / "live.json").read_text())
        check_live(w, live)
        x["loop"] = live.get("loop")
        if (d / "scenes").exists():
            x["living"] = []
            for season in SEASONS:
                for part in PARTS:
                    f = d / "scenes" / f"{season}-{part}.json"
                    if need(f.exists(), f"{w}: {season} {part} is missing: run its make.py"):
                        s = json.loads(f.read_text())
                        need(s["loop"] == LOOP and 0 <= s["sky"] <= len(s["layers"]) <= 38 and len(f.read_bytes()) <= 200 * 1024, f"{w}: {season} {part}: a loop of {LOOP}, 38 layers and 200 KB at most")
                        x["living"].append({"season": season, "part": part, "scene": entry(f, "live")})
        more = versions(d)[1:]
        if more:
            need(o.get("light") in ("day", "night") and [f.name for f in more] == [f"live-{'night' if o['light'] == 'day' else 'day'}.json"], f"{w}: `light` says which one live.json is, and there is one file for the other. Run tools/moods.py")
            x["light"] = o.get("light")
            x["versions"] = []
            for f in more:
                other = json.loads(f.read_text())
                check_live(title(f), other)
                need(other["loop"] == live["loop"], f"{title(f)}: both lights have the same loop")
                x["versions"].append({"when": {"light": f.stem[5:]}, "live": entry(f, "live"), "thumb": entry(d / f"preview/thumb{f.stem[4:]}.webp", "thumb"), "tall": entry(d / f"preview/tall{f.stem[4:]}.webp", "preview")})
        x["preview"]["motion"] = entry(d / "preview/motion.webp", "image")
        x["files"] = {"live": entry(d / "live.json", "live"), "tall": entry(d / "still-tall.webp", "image"), "wide": entry(d / "still-wide.webp", "image")}
    elif o["kind"] == "picture":
        x["files"] = {k: entry(d / o[k], "image") for k in ("tall", "wide", "depthTall", "depthWide") if k in o}
        need("tall" in x["files"], f"{w}: a picture needs tall")
    else:
        x["lights"] = [{"at": l["at"], **{k: entry(d / l[k], "image") for k in ("tall", "wide", "frontTall", "frontWide") if k in l}} for l in o["lights"]]
        x["files"] = {k: entry(d / o[k], "image") for k in ("depthTall", "depthWide") if k in o}
        x["peak"] = o["peak"]
        at = [l["at"] for l in o["lights"]]
        need(2 <= len(at) <= 4 and at == sorted(set(at)) and at[0] >= 0 and at[-1] <= 3, f"{w}: two to four lights, in the order of the day")
        for l in x["lights"]:
            for k, w_, h_ in (("tall", 1082, 2342), ("wide", 2200, 1400)):
                need(l.get(k) and (l[k]["w"], l[k]["h"]) == (w_, h_), f"{w}: {k} has to be {w_} by {h_}")
                f = l.get("front" + k.title())
                need(f and f["w"] == w_ and o["peak"][k][1] * h_ < f["h"] <= h_, f"{w}: the front of {k} is as wide and reaches below the peak")
        need({"depthTall", "depthWide"} <= x["files"].keys(), f"{w}: a scene needs both depth maps")
        need(all(0.05 <= v <= 0.95 for k in ("tall", "wide") for v in o["peak"][k]), f"{w}: peak")
    return x


def table(l, up=""):
    """Four to a row: name, picture, what it is."""
    out = []
    for i in range(0, len(l), 4):
        row = l[i:i + 4] + [None] * (4 - len(l[i:i + 4]) if i else 0)
        pic = lambda w: f'<img src="{up}{w["preview"]["motion" if w["kind"] == "live" else "tall"]["path"]}" width="200" alt="{w["name"]}">' if w else ""
        out += ["| " + " | ".join(f"**{w['name']}**" if w else " " for w in row) + " |", "|" + " :---: |" * len(row), "| " + " | ".join(map(pic, row)) + " |", "| " + " | ".join(w["about"] if w else " " for w in row) + " |"]
        if any(w and w.get("versions") for w in row):              # the other light, small
            out += ["| " + " | ".join(" ".join(f'<img src="{up}{v["thumb"]["path"]}" width="100" alt="{w["name"]}, {v["when"]["light"]}">' for v in w.get("versions", [])) if w else " " for w in row) + " |"]
        for w in row:                                            # places that follow the weather: eight of their 96 situations
            if w and w.get("living"):
                out += ["", f'**{w["name"]}** in other seasons, hours and weather:', "", f'<img src="{up}wallpapers/{w["id"]}/preview/seasons.webp" width="640" alt="{w["name"]} in eight situations">']
        out += [""]
    return out


def shelf(walls):
    """The gallery in the README: a heading and the first four of each category. More would be slow to open."""
    out = []
    for c in CATEGORIES:
        l = [w for w in walls if w["category"] == c["id"]]
        out += [f"### {c['name']}", "", c["about"] + ".", "", *table(l[:4])]
        if len(l) > 4:
            out += [f"[See all {len(l)}](gallery/{c['id']}.md)", ""]
    return "\n".join(out)


def pages(walls):
    """A page for each category, with everything in it."""
    out = {}
    for c in CATEGORIES:
        out[ROOT / "gallery" / f"{c['id']}.md"] = "\n".join([f"# {c['name']}", "", c["about"] + ".", "", *table([w for w in walls if w["category"] == c["id"]], "../"), "[Back to all categories](../README.md)", ""])
    return out


def main():
    check, again = "--check" in sys.argv, "--all" in sys.argv
    found = [(f, json.loads(f.read_text())) for f in sorted(ROOT.glob("wallpapers/*/wallpaper.json"))]
    with ProcessPoolExecutor(os.cpu_count() - 1 if (os.cpu_count() or 1) > 4 else 2) as pool:
        for l in pool.map(loops, [v for f, o in found if o["kind"] == "live" for v in versions(f.parent)]):
            wrong.extend(l)
        places = [f.parent / "scenes" for f, _ in found if (f.parent / "scenes").exists()]
        jobs = [(p / f"{s}-{t}.json", "clear") for p in places for s in SEASONS for t in PARTS] + [(places[0] / f"summer-{t}.json", k) for k in WEATHERS[1:] for t in PARTS if places]
        for l in pool.map(situation, [j for j in jobs if j[0].exists()]):
            wrong.extend(l)
        for l in pool.map(quiet, [v for f, o in found for v in (versions(f.parent) if o["kind"] == "live" else [f.parent])]):
            wrong.extend(l)
    if not check:
        with ProcessPoolExecutor(os.cpu_count() - 1 if (os.cpu_count() or 1) > 4 else 2) as pool:
            list(pool.map(make, [f.parent for f, _ in found], [o for _, o in found], [again] * len(found)))
    all_ = [(o.get("order", 100), describe(f.parent, o)) for f, o in found]
    # Newest first. Among those of one day, the order they ask for.
    walls = [x for _, x in sorted(sorted(all_, key=lambda p: (p[0], p[1]["id"])), key=lambda p: p[1]["added"], reverse=True)]
    text = json.dumps({"format": FORMAT, "home": HOME, "updated": max(x["added"] for x in walls), "categories": CATEGORIES, "weather": [{"weather": k, "part": t, "layers": entry(ROOT / "weather" / f"{k}-{t}.json", "live")} for k in WEATHERS for t in PARTS], "wallpapers": walls}, indent=1) + "\n"
    cat, read = ROOT / "catalog.json", ROOT / "README.md"
    start, end = "<!-- gallery: tools/build.py writes this part -->\n", "<!-- end of gallery -->"
    a, _, rest = read.read_text().partition(start)
    page = a + start + "\n" + shelf(walls) + "\n" + end + rest.partition(end)[2]
    if check:
        # Colors are read from pictures and may differ by a hair between versions of Pillow.
        plain = lambda s: [json.loads(s).get("categories")] + [{k: v for k, v in x.items() if k != "colors"} for x in json.loads(s)["wallpapers"]]
        need(cat.exists() and plain(cat.read_text()) == plain(text), "catalog.json is out of date: run python3 tools/build.py")
        need(read.read_text() == page, "README.md is out of date: run python3 tools/build.py")
        for p, t in pages(walls).items():
            need(p.exists() and p.read_text() == t, f"gallery/{p.name} is out of date: run python3 tools/build.py")
        need({p for p in (ROOT / "gallery").glob("*.md")} == set(pages(walls)), "gallery/ has a page for no category")
    elif not wrong:
        cat.write_text(text)
        read.write_text(page)
        (ROOT / "gallery").mkdir(exist_ok=True)
        for p in (ROOT / "gallery").glob("*.md"):
            p.unlink()
        for p, t in pages(walls).items():
            p.write_text(t)
    for w in wrong:
        print("WRONG", w)
    if wrong:
        sys.exit(1)
    print(f"{len(walls)} wallpapers, all fine")


if __name__ == "__main__":
    main()
