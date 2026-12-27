#!/usr/bin/env python3
"""Checks every theme and writes themes/themes.json.

  python3 tools/themes.py            check, make the previews and write the list
  python3 tools/themes.py --check    change nothing, fail when something is wrong (CI runs this)
  python3 tools/themes.py --again    make all previews again
"""
import hashlib, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
from dress import Dress, contrast, light, mark, outline, signs
import dress

ROOT = pathlib.Path(__file__).resolve().parents[1]
FORMAT, MOST = 1, 3 * 1024 * 1024
SHAPES = ["Smooth", "Circle", "Soft", "Square", "Pebble", "Leaf", "Drop", "Arch", "Flower", "Clover", "Hexagon", "Pentagon", "Shield", "Egg", "Gem"]
FONTS = ["Inter", "Nunito", "Lora", "Space Grotesk"]
HEX = re.compile(r"#[0-9A-F]{6}$")
FIELDS = {
    "theme": ({"id", "name", "about", "by", "license", "added", "wallpaper", "shape", "font", "corner", "day", "night"}, {"needs", "kind", "ready", "icons", "place", "craft", "story", "sources"}),
    "light": ({"ink", "panel", "accent", "plates", "sign", "card"}, {"dock"}),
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
    need(kind in ("craft", "room"), "kind is craft or room")
    need(0 < len(o["name"]) <= 24 and 0 < len(o["about"]) <= 120, "name or about is too long or missing")
    told = {"place", "craft", "story", "sources"}
    if kind == "room":
        need(not told & o.keys(), "a room is invented: it has no place, craft, story or sources")
    elif need(told <= o.keys(), f"missing {sorted(told - o.keys())}"):
        need(0 < len(o["place"]) <= 40 and 0 < len(o["craft"]) <= 60, "place or craft is too long or missing")
        need(len(o["story"]) == 3 and all(0 < len(s) <= 240 for s in o["story"]), "a story is three sentences or short lines, 240 letters each at most")
        need(len(o["sources"]) >= 2 and all(s["url"].startswith("https://") and s["name"] for s in o["sources"]), "two sources at least, with name and https address")
    need(o["shape"] in SHAPES and o["font"] in FONTS and 0 <= o["corner"] <= 40, "shape, font or corner is not one the launcher has")
    need(o.get("ready") in (None, False), "ready is false, or left out")
    need("icons" not in o or o["icons"] in {x["id"] for x in json.loads((ROOT / "icons/sets.json").read_text())["sets"]}, f"there is no icon set {o.get('icons')}")
    need((ROOT / "wallpapers" / o["wallpaper"] / "wallpaper.json").exists(), f"there is no wallpaper {o['wallpaper']}")
    for part in ("day", "night"):
        p = o[part]
        if not (fields(p, "light", part) and fields(p["sign"], "sign", f"{part} sign") and all(fields(p[k], "card", f"{part} {k}") for k in ("card", "dock") if k in p)):
            continue
        need(all(HEX.match(p[k]) for k in ("ink", "panel", "accent")) and HEX.match(p["sign"]["color"]), f"{part}: colors are #RRGGBB, in capitals")
        need(1 <= len(p["plates"]) <= 6, f"{part}: 1 to 6 plates")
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


def preview(job):
    """A whole home by day and by night. Needs the launcher's fonts beside this repository to look right."""
    folder, again = job
    o = json.loads((folder / "theme.json").read_text())
    names = [folder / "preview" / f"{p}.webp" for p in ("day", "night")]
    parts = [folder / "theme.json", ROOT / "wallpapers" / o["wallpaper"] / "wallpaper.json"] + [folder / f for p in ("day", "night") for f in files(o, p)]
    if "icons" in o:
        parts += [ROOT / "icons/sets.json", ROOT / "icons/drawings.json"] + sorted((ROOT / "icons" / o["icons"]).glob("*.webp"))
    if not again and all(n.exists() and n.stat().st_mtime >= max(q.stat().st_mtime for q in parts) for n in names):
        return None
    if not dress.FONTS:
        return f"{o['id']}: previews are old, and the fonts to make them are not here"
    names[0].parent.mkdir(exist_ok=True)
    for n, im in zip(names, dress.pair(folder)):
        im.resize((540, 1170), Image.LANCZOS).save(n, "WEBP", quality=84, method=6)


def describe(folder):
    o = json.loads((folder / "theme.json").read_text())
    all_ = sorted(set(files(o, "day") + files(o, "night")))
    x = {k: o[k] for k in ("id", "name", "kind", "place", "craft", "about", "story", "sources", "by", "license", "added", "wallpaper", "icons", "shape", "font", "corner") if k in o}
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
    need(len({s["id"] for s in out}) == len(out), "shelves.json: two shelves with one id")
    need(set(ids) == {t for s in out for t in s["themes"]}, "shelves.json: a theme stands on no shelf")
    return out


def main():
    only, again = "--check" in sys.argv, "--again" in sys.argv
    folders = sorted(p.parent for p in ROOT.glob("themes/*/theme.json"))
    with ProcessPoolExecutor(4) as pool:
        wrong = [w for l in pool.map(check, folders) for w in l]
        if not only and not wrong:
            wrong += [w for w in pool.map(preview, [(f, again) for f in folders]) if w]
    if not wrong:
        turn = lambda x: json.loads((ROOT / "wallpapers" / x["wallpaper"] / "wallpaper.json").read_text()).get("order", 99)
        done = [f for f in folders if json.loads((f / "theme.json").read_text()).get("ready", True)]      # one that is not ready is checked, and stands in no list
        l = sorted((describe(f) for f in done), key=lambda x: (x["kind"] != "room", turn(x), x["id"]))
        text = json.dumps({"format": FORMAT, "updated": max(x["added"] for x in l), "shelves": shelves(l, lambda ok, why: ok or wrong.append(why)), "themes": l}, indent=1, ensure_ascii=False) + "\n"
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
