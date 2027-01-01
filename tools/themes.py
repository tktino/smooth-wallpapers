#!/usr/bin/env python3
"""Checks every theme and writes themes/themes.json.

  python3 tools/themes.py                  check and write the list
  python3 tools/themes.py --check          change nothing, fail when something is wrong
  python3 tools/themes.py --from <folder>  take the previews from there first: <theme>-day and <theme>-night, .png or .webp, 1080 by 2340

A preview is a picture of the real home of the launcher, which its own test writes, or one drawn by tools/preview.py at the same places. themes/previews.json
remembers what each theme looked like then: once a color, a picture or an icon of it is another one, the check asks for a new preview.
"""
import hashlib, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
from dress import Dress, contrast, light, mark, outline, signs
import dress

ROOT = pathlib.Path(__file__).resolve().parents[1]
FORMAT, MOST = 1, 3 * 1024 * 1024
HOME, KEPT = (1080, 2340), ROOT / "themes/previews.json"
SHAPES = ["Smooth", "Circle", "Soft", "Square", "Pebble", "Leaf", "Drop", "Arch", "Flower", "Clover", "Hexagon", "Pentagon", "Shield", "Egg", "Gem"]
FONTS = ["Inter", "Nunito", "Lora", "Space Grotesk"]
HEX = re.compile(r"#[0-9A-F]{6}$")
FIELDS = {
    "theme": ({"id", "name", "about", "by", "license", "added", "wallpaper", "shape", "font", "corner", "day", "night"}, {"needs", "kind", "ready", "updated", "changes", "icons", "place", "craft", "story", "sources"}),
    "light": ({"ink", "panel", "accent", "plates", "sign", "card"}, {"dock", "names"}),
    "sign": ({"color"}, {"image", "grid", "edge", "shadow", "dark", "rim"}),
    "card": ({"tile"}, {"border", "slice", "corner", "inset"})}


def lum(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return float((np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) * [0.2126, 0.7152, 0.0722]).sum())


def readable(folder, part, o, need):
    """Signs on every plate and words on the card, in one light."""
    p = o[part]
    t = Dress(folder, part)
    # The sign against what is next to it, on every plate: 4.5 to 1 for the middle of it, 3 to 1 for nearly all of it.
    for f in p["plates"]:
        n = 216
        base = t.pic(f).resize((n, n), Image.LANCZOS)
        for name in ("camera", "calendar", "browser"):
            m = mark(name, n)
            over = Image.alpha_composite(base, t.sign(m))
            near = np.asarray(m.filter(ImageFilter.MaxFilter(9))) > 60
            on = np.asarray(m) > 200
            if "grid" in p["sign"]:
                on = np.asarray(dress.stitched(m, *p["sign"]["grid"])) > 200
                near = np.asarray(Image.fromarray((on * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 60
            off = near & ~on & (np.asarray(m) < 20)
            a, b = light(over), light(base)
            k = contrast(np.median(a[on]), b[near & ~on] if (near & ~on).any() else b[near])
            need(np.median(k) >= 4.5 and np.percentile(k, 5) >= 3, f"{f}: {name} is hard to see, {np.median(k):.1f} to 1, at worst {np.percentile(k, 5):.1f}")
    # Words on the card, on its worst spot.
    im = t.card(480, 480, round(o["corner"] * 3), 3)
    i = round(p["card"].get("inset", 16) * 3)
    a = light(im.convert("RGB").filter(ImageFilter.BoxBlur(1)))[i:-i, i:-i]
    for k, least in (("ink", 4.5), ("accent", 3)):
        low = float(np.percentile(contrast(lum(p[k]), a), 0.5))
        need(low >= least, f"{part}: {k} on the card is only {low:.1f} to 1")
    need(contrast(lum(p["ink"]), lum(p["panel"])) >= 7, f"{part}: ink on the plain panel has to be 7 to 1")
    need(abs(np.sqrt(np.median(a)) - np.sqrt(lum(p["panel"]))) < 0.12, f"{part}: panel is not the color of the card")


def check(folder):
    """All that is wrong with one theme. Runs beside others."""
    wrong = []

    def need(ok, why):
        if not ok:
            wrong.append(f"{folder.name}: {why}")
        return ok

    def fields(o, kind, where):
        must, may = FIELDS[kind]
        return need(must <= o.keys() and o.keys() <= must | may, f"{where}: missing {sorted(must - o.keys())}, not known {sorted(o.keys() - must - may)}")

    o = json.loads((folder / "theme.json").read_text())
    if not fields(o, "theme", "theme.json"):
        return wrong
    need(o["id"] == folder.name and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", o["id"]), "id is the name of its folder")
    kind = o.get("kind", "craft")
    need(kind in ("craft", "room", "scene"), "kind is craft, room or scene")
    need(0 < len(o["name"]) <= 24 and 0 < len(o["about"]) <= 120, "name or about is too long or missing")
    told = {"place", "craft", "story", "sources"}
    if kind in ("room", "scene"):
        need(not told & o.keys(), "a room or a scene is invented: it has no place, craft, story or sources")
    elif need(told <= o.keys(), f"missing {sorted(told - o.keys())}"):
        need(0 < len(o["place"]) <= 40 and 0 < len(o["craft"]) <= 60, "place or craft is too long or missing")
        need(len(o["story"]) == 3 and all(0 < len(s) <= 240 for s in o["story"]), "a story is three sentences or short lines, 240 letters each at most")
        need(len(o["sources"]) >= 2 and all(s["url"].startswith("https://") and s["name"] for s in o["sources"]), "two sources at least, with name and https address")
    need(o["shape"] in SHAPES and o["font"] in FONTS and 0 <= o["corner"] <= 40, "shape, font or corner is not one the launcher has")
    need(o.get("ready") in (None, False), "ready is false, or left out")
    if "updated" in o or "changes" in o:
        c = o.get("changes") or []; days = [x.get("day", "") for x in c]
        need(c and all(x.keys() == {"day", "what"} and re.fullmatch(r"\d{4}-\d\d-\d\d", x["day"]) and 0 < len(x["what"]) <= 90 for x in c), "changes: each has a day and one short sentence, 90 letters at most")
        need(days == sorted(days, reverse=True) and bool(days) and o.get("updated") == days[0] and days[-1] > o["added"], "changes go from the newest to the oldest, all after the day it was added, and updated is the newest of them")
    need("icons" not in o or o["icons"] in {x["id"] for x in json.loads((ROOT / "icons/sets.json").read_text())["sets"]}, f"there is no icon set {o.get('icons')}")
    need((ROOT / "wallpapers" / o["wallpaper"] / "wallpaper.json").exists(), f"there is no wallpaper {o['wallpaper']}")
    for part in ("day", "night"):
        p = o[part]
        if not (fields(p, "light", part) and fields(p["sign"], "sign", f"{part} sign") and all(fields(p[k], "card", f"{part} {k}") for k in ("card", "dock") if k in p)):
            continue
        need(all(HEX.match(p[k]) for k in ("ink", "panel", "accent")) and HEX.match(p["sign"]["color"]), f"{part}: colors are #RRGGBB, in capitals")
        need(1 <= len(p["plates"]) <= 6, f"{part}: 1 to 6 plates")
        need(p.get("names", "dark") == "dark", f"{part}: names is \"dark\", or left out")
        missing = [f for f in files(o, part) if not (folder / f).is_file() or not re.fullmatch(r"[a-z0-9/-]+\.webp", f)]
        if not need(not missing, f"{part}: no such file {missing}"):
            continue
        for f in p["plates"]:
            with Image.open(folder / f) as im:
                need(im.size == (432, 432) and im.mode == "RGB", f"{f}: a plate is 432 by 432 and has no clear places")
        for k in ("card", "dock"):
            if k in p and "border" in p[k]:
                c = p[k]
                with Image.open(folder / c["border"]) as im:
                    need({"slice", "corner"} <= c.keys() and im.width == im.height and im.width - 2 * c["slice"] >= 16 and c["corner"] <= c["slice"], f"{part} {k}: a border is a square, with a slice, a corner no larger than that, and a middle")
        readable(folder, part, o, need)
    size = sum((folder / f).stat().st_size for f in set(files(o, "day") + files(o, "night")) if (folder / f).is_file())
    need(size <= MOST, f"{size} bytes, {MOST} at most")
    return wrong


def files(o, part):
    p = o[part]
    out = list(p["plates"]) + ([p["sign"]["image"]] if "image" in p["sign"] else [])
    for k in ("card", "dock"):
        out += [p[k][f] for f in ("tile", "border") if f in p.get(k, {})]
    return out


def entry(path):
    b = path.read_bytes()
    e = {"path": path.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    with Image.open(path) as im:
        e["w"], e["h"] = im.size
    return e


# The icons on the home of every preview. The others may change without a new picture.
SHOWN = "calendar photos maps clock mail music shopping games phone messages camera browser".split()


def looks(folder):
    """A number for all that can be seen in the preview of a theme: its colors and files, its wallpaper and the icons on the home. Not its words."""
    o = json.loads((folder / "theme.json").read_text())
    w = ROOT / "wallpapers" / o["wallpaper"]
    about = json.loads((w / "wallpaper.json").read_text())
    h = hashlib.sha256(json.dumps([{k: o.get(k) for k in ("wallpaper", "icons", "shape", "font", "corner", "day", "night")}, about.get("peak")], sort_keys=True).encode())
    seen = [folder / f for p in ("day", "night") for f in files(o, p)] + [w / l[k] for l in about["lights"] if l["at"] in (1, 3) for k in ("tall", "frontTall") if k in l]
    if "icons" in o:
        side = next(x for x in json.loads((ROOT / "icons/sets.json").read_text())["sets"] if x["id"] == o["icons"])
        h.update(json.dumps([{k: v for k, v in side[p].items() if k != "match"} for p in ("day", "night")], sort_keys=True).encode())   # match is not on a preview
        if "look" in side["day"]:
            d = json.loads((ROOT / "icons/drawings.json").read_text())
            some = lambda jobs: {j: jobs.get(j) for j in SHOWN}
            used = {side[p]["look"]: d["looks"][side[p]["look"]] for p in ("day", "night")}
            h.update(json.dumps([d["colors"], some(d["jobs"]), {k: {**v, "jobs": some(v.get("jobs", {}))} for k, v in used.items()}], sort_keys=True).encode())
        else:
            seen += [ROOT / "icons" / o["icons"] / f"{j}.webp" for j in SHOWN]
    for f in sorted(set(seen)):
        h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()[:16]


def take(folders, src):
    """Previews from the real home."""
    wrong, was = [], json.loads(KEPT.read_text()) if KEPT.exists() else {}
    for f in folders:
        got = [next((q for e in ("png", "webp") if (q := src / f"{f.name}-{p}.{e}").exists()), None) for p in ("day", "night")]
        if not any(got):
            continue
        if not all(got):
            wrong.append(f"{f.name}: only one of day and night is there")
            continue
        for p, q in zip(("day", "night"), got):
            with Image.open(q) as im:
                if im.size != HOME:
                    wrong.append(f"{q.name} is {im.size}, a home is {HOME}")
                    continue
                (f / "preview").mkdir(exist_ok=True)
                im.convert("RGB").resize((540, 1170), Image.LANCZOS).save(f / "preview" / f"{p}.webp", "WEBP", quality=84, method=6)
        was[f.name] = looks(f)
    if not wrong:
        KEPT.write_text(json.dumps(dict(sorted(was.items())), indent=1) + "\n")
    return wrong


def current(folder):
    """What is wrong with the preview of one theme."""
    for p in ("day", "night"):
        q = folder / "preview" / f"{p}.webp"
        if not q.exists():
            return [f"{folder.name}: there is no preview {p}"]
        with Image.open(q) as im:
            if im.size != (540, 1170):
                return [f"{folder.name}: preview {p} is {im.size}"]
    known = json.loads(KEPT.read_text()) if KEPT.exists() else {}
    return [] if known.get(folder.name) == looks(folder) else [f"{folder.name}: it looks different from its preview. Take new ones from the real home (--from)"]


def describe(folder):
    o = json.loads((folder / "theme.json").read_text())
    all_ = sorted(set(files(o, "day") + files(o, "night")))
    x = {k: o[k] for k in ("id", "name", "kind", "place", "craft", "about", "story", "sources", "by", "license", "added", "updated", "changes", "wallpaper", "icons", "shape", "font", "corner") if k in o}
    x["kind"] = o.get("kind", "craft")
    x["needs"] = o.get("needs", 1)
    x["preview"] = {p: entry(folder / "preview" / f"{p}.webp") for p in ("day", "night")}
    x["files"] = {f: entry(folder / f) for f in all_}
    x["bytes"] = sum(v["bytes"] for v in x["files"].values())
    x["day"], x["night"] = o["day"], o["night"]
    return x


def shelves(l, need):
    """The rows of the store, in their order. A shelf names its themes, or takes all of one kind. Every theme stands on one at least."""
    ids, out = [x["id"] for x in l], []
    for s in json.loads((ROOT / "themes/shelves.json").read_text()):
        need({"id", "name", "about"} <= s.keys() and (s.keys() - {"id", "name", "about"}) in ({"themes"}, {"kind"}), f"shelves.json: {s.get('id')} has other fields than it should")
        t = s.get("themes") or [x["id"] for x in l if x["kind"] == s.get("kind")]
        need(t and len(set(t)) == len(t) and set(t) <= set(ids), f"shelves.json: {s['id']} is empty, says one twice or names {sorted(set(t) - set(ids))}")
        out.append({"id": s["id"], "name": s["name"], "about": s["about"], "themes": t})
        if s["id"] == "new":  # every theme, the newest first. A new one goes to the front
            day = {x["id"]: x["added"] for x in l}
            need(set(t) == set(ids), f"shelves.json: new lacks {sorted(set(ids) - set(t))}, put them at its front")
            need([day.get(i, "") for i in t] == sorted((day.get(i, "") for i in t), reverse=True), "shelves.json: new does not go from the newest to the oldest")
    need(not any(s["id"] == "updated" for s in out), "shelves.json: updated is made from the themes, do not write it")
    changed = sorted((x for x in l if "updated" in x), key=lambda x: x["updated"], reverse=True)
    if changed:                                                   # after New, the latest change first; no empty shelf
        out.insert(next((i + 1 for i, s in enumerate(out) if s["id"] == "new"), 0), {"id": "updated", "name": "Updated", "about": "", "themes": [x["id"] for x in changed]})
    need(len({s["id"] for s in out}) == len(out), "shelves.json: two shelves with one id")
    need(set(ids) == {t for s in out for t in s["themes"]}, "shelves.json: a theme stands on no shelf")
    return out


def clock(folder):
    """Can the clock be read where it stands? See behind() in preview.py."""
    from preview import behind, feet
    o = json.loads((folder / "theme.json").read_text()); wrong = []
    if "peak" not in json.loads((ROOT / "wallpapers" / o["wallpaper"] / "wallpaper.json").read_text()):
        return [f"{folder.name}: its wallpaper has no peak, so nothing can say what is behind the clock"]
    for part in ("day", "night"):
        c, d, e = behind(o, part)
        if c < 4.5: wrong.append(f"{folder.name}: {part}: white is only {c:.1f} to 1 behind the clock, 4.5 is needed")
        if e > 5: wrong.append(f"{folder.name}: {part}: {e:.1f} % hard edges behind the clock, 5 is the most")
        if min(feet(o, part)) > .9: wrong.append(f"{folder.name}: {part}: a straight edge cuts the feet off all four digits; let the clock stand higher (a smaller peak) or lower what stands in front")
    return wrong


def offered(folder):
    """A theme in the list has to stand on a wallpaper that the launcher takes from the list: it passes over one with "builtin", and such a theme never arrives."""
    o = json.loads((folder / "theme.json").read_text()); w = ROOT / "wallpapers" / o.get("wallpaper", "") / "wallpaper.json"
    if o.get("ready", True) and w.is_file() and "builtin" in json.loads(w.read_text()):
        return [f"{folder.name}: its wallpaper {o['wallpaper']} is builtin, the launcher cannot put it on: say \"ready\": false"]
    return []


def main():
    only = "--check" in sys.argv
    folders = sorted(p.parent for p in ROOT.glob("themes/*/theme.json"))
    with ProcessPoolExecutor(4) as pool:
        wrong = [w for l in pool.map(check, folders) for w in l]
        wrong += [w for l in pool.map(clock, folders) for w in l]
    wrong += [w for f in folders for w in offered(f)]
    if not wrong and "--from" in sys.argv:
        wrong += take(folders, pathlib.Path(sys.argv[sys.argv.index("--from") + 1]))
    if not wrong:                                                 # one that is not ready may still wait for its previews
        wrong += [w for f in folders if json.loads((f / "theme.json").read_text()).get("ready", True) for w in current(f)]
    if not wrong:
        turn = lambda x: json.loads((ROOT / "wallpapers" / x["wallpaper"] / "wallpaper.json").read_text()).get("order", 99)
        done = [f for f in folders if json.loads((f / "theme.json").read_text()).get("ready", True)]      # one that is not ready is checked, and stands in no list
        l = sorted((describe(f) for f in done), key=lambda x: (x["kind"] != "room", turn(x), x["id"]))
        text = json.dumps({"format": FORMAT, "updated": max(x.get("updated", x["added"]) for x in l), "shelves": shelves(l, lambda ok, why: ok or wrong.append(why)), "themes": l}, indent=1, ensure_ascii=False) + "\n"
        f = ROOT / "themes/themes.json"
        if wrong:
            pass
        elif only:
            if not f.exists() or f.read_text() != text:
                wrong.append("themes/themes.json is out of date: run python3 tools/themes.py")
        else:
            f.write_text(text)
    for w in wrong:
        print("WRONG", w)
    if wrong:
        sys.exit(1)
    print(f"{len(l)} themes, all fine:", ", ".join(f"{x['id']} {x['bytes'] // 1024} KB" for x in l), "Not ready:", ", ".join(f.name for f in folders if f not in done) or "none")


if __name__ == "__main__":
    main()
