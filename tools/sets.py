#!/usr/bin/env python3
"""Icon sets: a way to draw every app, and what plates and widgets are made of. docs/HANDS.md says how they are kept.

  python3 tools/sets.py            paint what is new or has changed, check, write icons/icons.json
  python3 tools/sets.py --check    change nothing, fail when something is wrong (CI runs this)
  python3 tools/sets.py --again    paint everything again
  python3 tools/sets.py <id>...    paint only these again"""
import hashlib, json, math, os, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import dress
from craft import CARD, F, PLATE, band, blur, cover, grid, keep, lin, mix, noise, seamless, show
from dress import Dress, contrast, hexes, light, mark, outline
import hands
from setlist import ICONS
from stuff import PERIOD, lit

ROOT = pathlib.Path(__file__).resolve().parents[1]
FORMAT, DATE = 1, "2026-12-27"
HEX = re.compile(r"#[0-9A-F]{6}$")
SIGNS = ("camera", "calendar", "browser")
PARTS = ("day", "night")


class SetDress(Dress):
    def __init__(self, folder, part, o=None):
        self.d, self.o = folder, o or json.loads((folder / "set.json").read_text())
        self.p, self.shape, self.kept = self.o[part], self.o.get("shape", "Smooth"), {}


def lum(c):
    c = lin(c) if isinstance(c, str) else np.asarray(c, F)
    s = np.clip(c, 0, 1) ** (1 / 2.2)                             # as a screen counts it
    return (np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4) * [.2126, .7152, .0722]).sum(-1)


def hexof(c):
    return "#%02X%02X%02X" % tuple(int(v) for v in np.clip(np.asarray(c) ** (1 / 2.2) * 255 + .5, 0, 255))


def near_signs(n):
    """Where the signs of apps stand, and right beside them."""
    z = np.zeros((n, n), bool)
    for s in SIGNS:
        z |= np.asarray(mark(s, n).filter(ImageFilter.MaxFilter(9))) > 60
    return z


# ---- Icons
def plates(o, part, to):
    l, night, n = o[part], part == "night", PLATE * 2
    x, y = grid(n, n, 108)
    px, z = 108 / n, o.get("zoom", 1)
    inner = round(n * 72 / 108)
    m = np.zeros((n, n), F)
    c = (n - inner) // 2
    m[c:c + inner, c:c + inner] = np.asarray(outline(o["shape"], inner), F) / 255
    e = blur(m, 1.5 / px)
    rise = (o.get("bevel", 1.0) * (2.6 * np.clip(e * 2 - 1, 0, 1) ** .55 + 1.6 * blur(m, 7 / px))).astype(F) if o.get("bevel", 1) else None
    disc = np.clip((41 - np.hypot(x, y)) / 17, 0, 1)
    disc = disc * disc * (3 - 2 * disc)
    more = [lin(v) for v in l["more"]]
    where = near_signs(PLATE)
    sign = float(lum(l["sign"][0]))
    s = {"hand": o["hand"], "colors": l["sign"]}
    if o["hand"] == "knitted":
        s["stitch"] = [6 / z, 5 / z]
    found = []
    d2 = np.asarray(Image.fromarray((disc * 255).astype(np.uint8)).resize((PLATE, PLATE)), F)[..., None] / 255
    for k, ground in enumerate(l["ground"]):
        a = lit(o["stuff"], x * z, y * z, k, lin(ground), more, px * z, rise, night)
        base = (np.asarray(show(a).resize((PLATE, PLATE), Image.LANCZOS), F) / 255) ** 2.2
        calm = blur(base, 26)
        best = None
        for quiet in (0, .25, .45, .6, .75, .88):                 # first a calmer middle, then a darker or lighter one
            for push in (0, .12, .24, .36, .5):
                t = mix(base, calm, quiet * d2)
                w = push * (.35 + .65 * d2)
                t = t * (1 - w) if sign > float(np.median(lum(base))) else t + (1 - t) * w
                r = contrast(sign, lum(t[where]))
                if np.median(r) >= 4 and np.percentile(r, 3) >= 2.7 and seen(o["hand"], t, s) >= 3.3:
                    best = t
                    break
            if best is not None:
                break
        if best is None:
            raise SystemExit(f"{o['id']} {part} {k}: the sign cannot be read, {np.median(r):.1f} and {np.percentile(r, 3):.1f} to 1, as drawn {seen(o['hand'], t, s):.1f}")
        found.append((quiet, push))
        keep(best, np.ones(best.shape[:2]), to / part / f"plate-{k}.webp", None, 90)
    return {"plates": [f"{part}/plate-{k}.webp" for k in range(len(l["ground"]))], "sign": s}, found


_signs = {}


def sign_of(name):
    if not _signs:
        _signs.update(hands.signs())
    return _signs[name]


def wear(plate, s, name):
    """A plate with a sign on it. plate: linear."""
    more = {"stitch": s["stitch"]} if "stitch" in s else {}
    return hands.draw(s["hand"], sign_of(name), plate, s["colors"], **more)


def seen(hand, plate, s, names=("calendar",)):
    """How well a sign stands out, as it is drawn: the sign itself against what is right beside it."""
    n, low = 216, 99.0
    p = hands.resize(plate, n) if plate.shape[0] != n else plate
    for name in names:
        q, on = wear(p, s, name)
        full = on > (.8 if (on > .8).sum() > 60 else .5)
        wide = np.asarray(Image.fromarray((on * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 60
        beside = wide & (on < .05)
        low = min(low, float(np.median(contrast(np.median(lum(q)[full]), lum(q)[beside]))))
    return low


# ---- Widgets
def card(o, part, to):
    l, night, stuff = o[part]["card"], part == "night", o.get("card_stuff", o["stuff"])
    g, more = lin(l["ground"]), [lin(v) for v in l["more"]]
    p = PERIOD[stuff]
    n = round(max(1, round(150 / p)) * p * CARD) if p else 480
    def make(x, y):
        a = lit(stuff, x / CARD, y / CARD, 0, g, more, 1 / CARD, None, night)
        return a
    a = seamless(make, n, 96 if not p else 48)
    mean = a.reshape(-1, 3).mean(0)
    a = a - (blur(np.pad(a, ((140, 140), (140, 140), (0, 0)), "wrap"), 45)[140:-140, 140:-140] - mean) * .6   # no large blot that would repeat
    ink, accent = float(lum(l["ink"])), float(lum(l["accent"]))
    for calm in (1, .85, .7, .58, .47, .38, .3, .22, .15, .1):
        t = np.clip(mean + (a - mean) * calm, 0, 1)
        q = lum(t)
        r, s = contrast(ink, q), contrast(accent, q)
        rough = np.std(np.sqrt(q))
        if np.percentile(r, .3) >= 5.2 and np.percentile(s, .3) >= 3.35 and rough <= o.get("rough", .036):
            break
    else:
        raise SystemExit(f"{o['id']} {part}: words cannot be read, {np.percentile(r, .3):.1f} and {np.percentile(s, .3):.1f} to 1, rough {rough:.3f}")
    keep(t, np.ones(t.shape[:2]), to / part / "tile.webp", None, 86)
    panel = np.median(np.asarray(show(t), F).reshape(-1, 3), 0)
    # The edge: thick as the thing is, with light from above. A seam, a rim or nothing more.
    cor, mid = o["corner"], 24
    x, y, dist, side, along, px = band(40, mid, cor, 3)
    e = -dist
    gy, gx = np.gradient(dist)
    m = np.maximum(np.hypot(gx, gy), 1e-6)
    up = (-gy * .8 - gx * .5) / m
    kind, color, wide = l["edge"]
    rim = lin(color)
    fat = np.exp(-(e / (2.1 if o.get("thick", 1) else .8)) ** 2)
    glow, shade = fat * np.maximum(up, 0) * (.40 if night else .62), fat * np.maximum(-up, 0) * (.55 if night else .34)
    k = glow + shade
    col = np.where((glow > shade)[..., None], np.ones(3, F), mean * .12)
    if kind == "seam":                                            # stitches all the way round
        u = along
        for q, (cx, cy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):   # round a corner too
            at = np.arctan2(y - cy * (32 + 20 - cor) , x - cx * (32 + 20 - cor))
            u = np.where(side == q, at * (cor - 5), u)
        s = cover(np.maximum(np.abs(e - 5) - .55 * wide, np.abs(np.mod(u, 4) - 2) - 1.25), px * 1.3)
        dip = np.exp(-((e - 5) / 1.3) ** 2) * .22
        col = mix(col, rim * (1 + .25 * np.sin(np.clip((e - 4.4) / 1.2, 0, 1) * np.pi))[..., None], s[..., None])
        k = np.maximum(np.maximum(k, dip), s)
    elif kind == "rim":
        body = cover(e - wide, px * 1.4)
        c = rim * (1 + .60 * up + .30 * np.sin(np.clip(e / wide, 0, 1) * np.pi))[..., None]
        sh = np.exp(-(np.maximum(e - wide, 0) / 1.2) ** 2) * .30 * (1 - body)
        col = mix(np.zeros(3, F) + mean * .1, np.clip(c, 0, 1), body)   # with one more axis on body this was 936 x 936 x 936 x 3
        k = np.maximum(body, np.maximum(sh, k * (1 - body) * .4))
    keep(np.clip(col, 0, 1), np.clip(k, 0, 1) * cover(dist, px * 1.4), to / part / "border.webp", (312, 312))
    return {"ink": l["ink"], "accent": l["accent"], "panel": "#%02X%02X%02X" % tuple(int(v) for v in panel),
            "card": {"tile": f"{part}/tile.webp", "border": f"{part}/border.webp", "slice": 120, "corner": cor * 3, "inset": 18 if kind == "seam" else 17}}, calm


# ---- Pictures of them
def ground(o, part, w, h):
    y = np.linspace(0, 1, h, dtype=F)[:, None, None]
    c = lin(o[part]["back"])
    return show(np.broadcast_to(c * (1.12 - .35 * y), (h, w, 3))).convert("RGBA")


def preview(o, made, kind, part, to):
    t = SetDress(to, part, made)
    n = 2
    if kind == "icons":
        im = ground(o, part, 540 * n, 540 * n)
        z, gap = 138 * n, 24 * n
        a = (540 * n - 3 * z - 2 * gap) // 2
        for i, s in enumerate(("phone", "camera", "music", "calendar", "messages", "maps", "browser", "clock", "mail")):
            m = round(z * 108 / 72)
            q = t.pic(t.p["plates"][i % len(t.p["plates"])]).convert("RGB").resize((m, m), Image.LANCZOS)
            ic = show(wear((np.asarray(q, F) / 255) ** 2.2, t.p["sign"], s)[0]).convert("RGBA")
            c = (m - z) // 2
            ic = ic.crop((c, c, c + z, c + z))
            ic.putalpha(outline(t.shape, z))
            dress.under(im, ic, a + i % 3 * (z + gap), a + i // 3 * (z + gap), 1.9 * n, .36, 3.5)
        im = im.resize((540, 540), Image.LANCZOS)
    else:
        W, H, u = 540 * n, 540 * n, 540 * n / 380
        im = ground(o, part, W, H)
        ink, acc, f = made[part]["ink"], made[part]["accent"], made["font"]
        font = lambda name, s, w=600: dress.font(name, s * u, w)
        c, gap = round(168 * u), round(14 * u)
        a = (W - 2 * c - gap) // 2
        r, e = round(made["corner"] * u), made[part]["card"]["inset"] * u
        one, two, three = t.card(c, c, r, u), t.card(c, c, r, u), t.card(2 * c + gap, c, r, u)
        q = ImageDraw.Draw(one)
        q.text((e, e - 2), "Sunday", acc, font(f, 17, 700), "la"); q.text((e - 3, e + 17 * u), "27", ink, font(f, 48), "la")
        q.text((e, c - e - 20 * u), "Lunch with Mina", ink, font("Inter", 15, 700), "lb"); q.text((e, c - e), "1:00 PM", ink, font("Inter", 14.5, 500), "lb")
        q = ImageDraw.Draw(two)
        q.text((e, e - 2), "Lisbon", acc, font(f, 17, 700), "la"); q.text((e - 3, e + 17 * u), "19°", ink, font(f, 48), "la")
        q.text((e, c - e - 20 * u), "Clear until six", ink, font("Inter", 15, 700), "lb"); q.text((e, c - e), "High 21°, low 13°", ink, font("Inter", 14.5, 500), "lb")
        q = ImageDraw.Draw(three)
        q.text((e, e - 2), "Today", acc, font(f, 17, 700), "la")
        for i, (d, s) in enumerate((("Water the plants", True), ("Call the dentist", False), ("Bread, milk, stamps", False))):
            y = e + (38 + 31 * i) * u
            b = 9 * u
            q.ellipse((e, y - b, e + 2 * b, y + b), fill=acc if s else None, outline=acc if s else ink, width=round(2 * u))
            q.text((e + 30 * u, y), d, ink, font("Inter", 16, 600), "lm")
        dress.under(im, one, a, a, u); dress.under(im, two, a + c + gap, a, u); dress.under(im, three, a, a + c + gap, u)
        im = im.resize((540, 540), Image.LANCZOS)
    p = to / "preview" / (f"{part}.webp" if kind == "icons" else f"{part}-widgets.webp")
    p.parent.mkdir(exist_ok=True)
    im.convert("RGB").save(p, "WEBP", quality=86, method=6)


def mould(o):
    """Changes whenever a set or the way it is painted does."""
    return hashlib.sha256((json.dumps(o, sort_keys=True) + "".join((ROOT / "tools" / f).read_text() for f in ("stuff.py", "hands.py", "signs.json") + (("pixels.json",) if o["hand"] == "pixel" else ()))).encode()).hexdigest()[:12]


def paint(o):
    to = ROOT / "icons" / o["id"]
    to.mkdir(parents=True, exist_ok=True)
    made = {k: o[k] for k in ("id", "name", "about", "tags")}
    made.update({"by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "added": o.get("added", DATE), "shape": o["shape"], "corner": o["corner"], "font": o["font"]})
    how = []
    for part in PARTS:
        made[part], h = plates(o, part, to)
        c, k = card(o, part, to)
        made[part].update(c)
        how.append((h, k))
        preview(o, made, "icons", part, to)
        preview(o, made, "widgets", part, to)
    made["colors"] = list(dict.fromkeys(o["day"]["ground"][:3] + o["day"]["sign"][:1]))[:4]
    made["mould"] = mould(o)
    (to / "set.json").write_text(json.dumps(made, indent=2, ensure_ascii=False) + "\n")
    return f"{o['id']}: {how}"


# ---- Checks and lists
def used(o, part):
    p = o[part]
    return list(p.get("plates", [])) + [p["card"][f] for f in ("tile", "border") if f in p.get("card", {})]


def check(folder):
    wrong = []
    need = lambda ok, why: ok or wrong.append(f"icons/{folder.name}: {why}")
    o = json.loads((folder / "set.json").read_text())
    need(o["id"] == folder.name and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", o["id"]), "id is the name of its folder")
    need(0 < len(o["name"]) <= 24 and 0 < len(o["about"]) <= 90 and 3 <= len(o["tags"]) <= 10, "name, about or tags are too long or missing")
    need(o["shape"] in dress_shapes() and 0 <= o["corner"] <= 40, "shape or corner")
    for part in PARTS:
        p, t = o[part], SetDress(folder, part, o)
        need(all((folder / f).is_file() for f in used(o, part)), f"{part}: a file is missing")
        need(1 <= len(p["plates"]) <= 6 and p["sign"]["hand"] in hands.HANDS and all(HEX.match(c) for c in p["sign"]["colors"]), f"{part}: plates, hand or its colors")
        for f in p["plates"]:
            with Image.open(folder / f) as im:
                need(im.size == (432, 432) and im.mode == "RGB", f"{f}: a plate is 432 by 432 and has no clear places")
                base = (np.asarray(im.convert("RGB").resize((216, 216), Image.LANCZOS), F) / 255) ** 2.2
            k = seen(p["sign"]["hand"], base, p["sign"], ("calendar", "phone"))
            need(k >= 3, f"{f}: signs are hard to see, {k:.1f} to 1")
        need(all(HEX.match(p[k]) for k in ("ink", "accent", "panel")), f"{part}: colors")
        i = p["card"]["inset"] * 3
        a = light(t.card(480, 480, o["corner"] * 3, 3).convert("RGB").filter(ImageFilter.BoxBlur(1)))[i:-i, i:-i]
        lp = float(light(Image.new("RGB", (1, 1), p["panel"]))[0, 0])
        for k, least in (("ink", 4.5), ("accent", 3)):
            v = float(light(Image.new("RGB", (1, 1), p[k]))[0, 0])
            low = float(np.percentile(contrast(v, a), .5))
            need(low >= least, f"{part}: {k} on the card is only {low:.1f} to 1")
            need(contrast(v, lp) >= (6 if k == "ink" else 3), f"{part}: {k} on the plain panel is only {contrast(v, lp):.1f} to 1")
    size = sum((folder / f).stat().st_size for f in set(used(o, "day") + used(o, "night")))
    need(size <= 1.5 * 1024 * 1024, f"{size} bytes are too many")
    return wrong


def dress_shapes():
    from themes import SHAPES
    return SHAPES


def entry(p):
    b = p.read_bytes()
    with Image.open(p) as im:
        return {"path": p.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "w": im.width, "h": im.height}


def describe(folder):
    o = json.loads((folder / "set.json").read_text())
    o.pop("mould")
    x = {k: v for k, v in o.items() if k not in PARTS}
    x["needs"] = 1
    x["preview"] = {p: entry(folder / "preview" / f"{p}.webp") for p in PARTS + tuple(f"{q}-widgets" for q in PARTS)}
    x["files"] = {f: entry(folder / f) for f in sorted(set(used(o, "day") + used(o, "night")))}
    x["bytes"] = sum(v["bytes"] for v in x["files"].values())
    x.update({p: o[p] for p in PARTS})
    return x


def main():
    only, again, some = "--check" in sys.argv, "--again" in sys.argv, [a for a in sys.argv[1:] if a[0] != "-"]
    wrong, seen_ = [], []
    for o in ICONS:                                               # two of hand, material and outline, or it is no new set
        me = (o["hand"], o["stuff"], o["shape"])
        wrong += [f"{o['id']} is too much like {i}" for i, other in seen_ if sum(a != b for a, b in zip(me, other)) < 2]
        seen_.append((o["id"], me))
    old = lambda o: ROOT / "icons" / o["id"] / "set.json"
    jobs = [o for o in ICONS if again or o["id"] in some or not some and (not old(o).exists() or json.loads(old(o).read_text())["mould"] != mould(o))]
    here = [ROOT / "icons" / o["id"] for o in ICONS]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 3))) as pool:
        if only:
            wrong += [f"icons/{o['id']} has changed: run python3 tools/sets.py" for o in jobs]
        else:
            for f in [pool.submit(paint, o) for o in jobs]:
                try:
                    print(f.result(), flush=True)
                except SystemExit as e:
                    wrong.append(str(e))
        wrong += [f"icons/{p.parent.name} is not in tools/setlist.py" for p in ROOT.glob("icons/*/set.json") if p.parent not in here]
        if not wrong:
            wrong += [w for l in pool.map(check, here) for w in l]
    if not wrong:
        d = [describe(f) for f in here]
        text = json.dumps({"format": FORMAT, "updated": max(x["added"] for x in d), "icons": d}, indent=1, ensure_ascii=False) + "\n"
        f = ROOT / "icons" / "icons.json"
        if only and (not f.exists() or f.read_text() != text):
            wrong.append("icons/icons.json is out of date: run python3 tools/sets.py")
        elif not only:
            f.write_text(text)
        print(len(d), "sets,", sum(x["bytes"] for x in d) // 1024, "KB in all,", max(x["bytes"] for x in d) // 1024, "KB the largest")
    for w in wrong:
        print("WRONG", w)
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
