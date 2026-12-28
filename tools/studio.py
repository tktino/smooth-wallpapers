"""Rooms with real light. tools/studio3d/studio.metal follows light through a room, tools/studio3d/interiors.py says what stands in it.
Needs numpy, and a Mac (its graphics chip works out the light) or an NVIDIA card with the package nvidia-cuda-nvrtc, or g++ (the processor does it, slowly).

  python3 tools/studio.py --look <folder> <id>...   a fast look at the whole home, by day and by night
  python3 tools/studio.py --parts <id>...           only the plates, tiles and borders of a theme
  python3 tools/studio.py <id>...                   everything, in full"""
import importlib, json, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/studio3d")]
from render import SCENE
from interiors import HEAD, MID, ROOMS, TAIL
from dresses import DRESSES, ICONS
import more_rooms                                                 # the rooms after the first 25 add themselves

F = np.float32
AT = {"tall": 0.29, "wide": 0.285}
KEEP = pathlib.Path(tempfile.gettempdir()) / "smooth-studio"

# Sun, how strong; the room behind the camera; its window; how much a lamp gives
LIGHTS = [
    dict(sun=(1.0, .72, .50), power=5.2, room=(.30, .31, .40), box=(1.0, .86, .78), much=2.6, lamp=5.0, low=.62),
    dict(sun=(1.0, .93, .82), power=6.6, room=(.34, .35, .37), box=(1.0, 1.0, 1.0), much=3.6, lamp=0.0, low=1.0),
    dict(sun=(1.0, .50, .24), power=5.4, room=(.22, .18, .24), box=(1.0, .62, .48), much=1.7, lamp=34.0, low=.50),
    dict(sun=(.42, .55, 1.0), power=.34, room=(.030, .036, .062), box=(.40, .52, 1.0), much=.26, lamp=62.0, low=.9)]


def program():
    """What follows the light: Metal on a Mac, C++ anywhere else."""
    if sys.platform != "darwin":
        return [sys.executable, str(ROOT / "tools/studio3d/studio_cpp.py")]
    b = KEEP / "studio"
    s = ROOT / "tools/studio3d/studio.swift"
    if not b.exists() or b.stat().st_mtime < s.stat().st_mtime:
        KEEP.mkdir(exist_ok=True)
        subprocess.run(["swiftc", "-O", str(s), "-o", str(b)], check=True, stderr=subprocess.DEVNULL)
    return [str(b)]


def numbers(o, name, i):
    """What the shader has to know, in its order."""
    u = [0.0] * 64
    l = {**LIGHTS[i], **o.get("lights", {}).get(i, {})}
    w, h = SCENE[name]
    size, far = o[name], o.get("far", 9.0)
    hx, hy, hz = o["hero"]
    eye = o.get("eye", 1.45)
    u[4:7] = [hx, eye, hz + far]
    u[7:11] = [size, far, o.get("aside", {}).get(name, 0.0), hy - eye + (AT[name] - .5) * size]
    u[11] = i
    s = np.array(o["sun"], float)
    if i in (0, 2):
        s[1] *= l["low"]
    if i in (2,) and o.get("turns", True):
        s[0] *= -1
    s /= np.linalg.norm(s)
    u[12:15], u[15:18], u[18] = s, [c * l["power"] for c in l["sun"]], .02
    win = o.get("window", dict(kind=2, at=6.0, size=(1.25, 1.7), bars=(2, 3), on=(0, 1.25, 1.0)))
    if win:
        p = np.array(win.get("on", (0, 1.25, 1.0)), float)       # the place that its light falls on
        ax = {1: 0, 2: 2, 3: 1}[win["kind"]]
        q = p + s * (win["at"] * (np.sign(s[0]) if ax == 0 else 1) - p[ax]) / s[ax]
        c = (q[2], q[1]) if ax == 0 else (q[0], q[1]) if ax == 2 else (q[0], q[2])
        u[19:29] = [win["kind"], win["at"] * (np.sign(s[0]) if ax == 0 else 1), *c, *win["size"], *win.get("bars", (1, 1)), win.get("arch", 0), win.get("leaves", 0)]
    u[30:33] = [c * k for c, k in zip(l["room"], o.get("air", (1, 1, 1)))]
    u[33:36], u[36:39], u[39] = [-.75 * (-1 if i == 2 else 1), .45, .75], [c * l["much"] for c in l["box"]], .55
    lamps = l["lamps"] if "lamps" in l else o.get("lamp", ((-1.25, 2.0, 2.7), .2, (1.0, .70, .42)))
    for k, (at, r, col) in enumerate([lamps] if lamps and not isinstance(lamps[0][0], tuple) else lamps or []):
        u[40 + 7 * k:47 + 7 * k] = [*at, r, *[c * l["lamp"] * o.get("bright", 1) for c in col]]
    return [float(v) for v in u]


def shoot(ident, wants):
    """wants: (name, light, scale, samples). Gives linear light, what stands before the clock, and how far things are."""
    o = ROOMS[ident]
    to = KEEP / ident
    to.mkdir(parents=True, exist_ok=True)
    src = (ROOT / "tools/studio3d/studio.metal").read_text().replace("//ROOM", HEAD + o["shape"] + MID + o["look"] + TAIL)
    (to / "room.metal").write_text(src)
    jobs = []
    for name, i, scale, spp in wants:
        w, h = (round(v * scale) for v in SCENE[name])
        jobs.append(dict(w=w, h=h, spp=spp, u=numbers(o, name, i), out=str(to / f"{name}-{i}.raw"), depth=str(to / f"{name}-{i}.far")))
    (to / "jobs.json").write_text(json.dumps(jobs))
    r = subprocess.run([*program(), str(to / "room.metal"), str(to / "jobs.json")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{ident}: {r.stdout}{r.stderr}"[:3000])
    print(r.stdout.replace(str(KEEP), ""), end="", flush=True)
    out = []
    for j in jobs:
        a = np.fromfile(j["out"], F).reshape(j["h"], j["w"], 4)
        out.append((a[..., :3], np.clip(a[..., 3], 0, 1), np.fromfile(j["depth"], F).reshape(j["h"], j["w"])))
    return out


def develop(a, i, gain=1.0):
    """Like film: highlights roll off, shadows keep their color. Then a soft bloom round what shines."""
    from craft import blur
    a = a * gain * [.95, .80, 1.0, 1.55][i]
    r = a.shape[1] // 60
    a = a + .05 * blur(np.maximum(a - 1.0, 0), r) + .03 * blur(np.maximum(a - 1.0, 0), r * 3)
    l = (a * [.2126, .7152, .0722]).sum(-1, keepdims=True).astype(F)
    curve = lambda x: x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)
    b = .72
    t = curve(l * b) / np.maximum(l, 1e-5)
    c = a * t                                                     # keeps the hue
    d = curve(a * b)                                              # lets it go toward white
    k = np.clip(l / 2.4, 0, 1)
    return np.clip(c * (1 - .35 - .5 * k) + d * (.35 + .5 * k), 0, 1)


CLOCK = {"tall": (.05, .27), "wide": (.05, .27)}


def calm_top(a, front, name, turns=3):
    """White has to be read on the upper third, 3 to 1. Where a wall is too light for it, it gets darker toward the ceiling, as if the light fell lower.
    a is what develop gives; what stands before the clock keeps its light."""
    h, w = a.shape[:2]
    y0, y1 = (round(h * v) for v in CLOCK[name])
    lum = (a * [.2126, .7152, .0722]).sum(-1)
    part = lum[y0:y1, int(w * .15):int(w * .85)]
    free = front[y0:y1, int(w * .15):int(w * .85)] < .05
    if free.mean() < .05:
        return a
    top = np.percentile(part[free], 95)                           # develop's light, before the 1 / 2.2 of the screen
    s = min(1.0, (1.05 / 3.1 - .05) / max(top, 1e-4))
    if s >= 1:
        return a
    y = np.clip((np.arange(h) / h - CLOCK[name][1]) / .22, 0, 1)
    k = s + (1 - s) * y * y * (3 - 2 * y)
    d = ((1 - k[:, None]) * (1 - front))[..., None].astype(F)
    # Sunlight that went white would turn gray when it gets darker. In the shade a wall has the color of the wall.
    shade = part[free] <= np.percentile(part[free], 50)
    wall = a[y0:y1, int(w * .15):int(w * .85)][free][shade].mean(0)
    wall = wall / (wall @ [.2126, .7152, .0722])
    q = np.clip(d * 1.7, 0, 1)
    out = (a * (1 - q) + lum[..., None] * wall * q) * (1 - d)
    # A strong blue can pass the most a screen shows. Then it gets paler, not another color.
    over, l = out.max(-1, keepdims=True), (out @ [.2126, .7152, .0722])[..., None]
    fit = np.where((over > 1) & (l < 1), (1 - l) / np.maximum(over - l, 1e-6), 1)
    out = np.where(q > 0, np.clip(l + (out - l) * fit, 0, 1), a).astype(F)
    return calm_top(out, front, name, turns - 1) if turns > 1 and s < .99 else out   # the light parts can be others now


# ---- What icons and widgets are made of
SHAPES = {"Circle": "length(p) - 1", "Soft": "box2(p, float2(1), .4)", "Square": "box2(p, float2(1), .2)", "Smooth": "pow(pow(abs(p.x), 5.0) + pow(abs(p.y), 5.0), .2) - 1",
          "Arch": "max(p.y > 0 ? length(p) - 1 : abs(p.x) - 1, box2(p, float2(1), .32))", "Flower": "length(p) - (.95 + .05 * cos(8 * atan2(p.y, p.x)))"}
DATE = "2026-12-27"


def plates(ident, to):
    """Every plate is a small thing under a lamp in a studio: it has a rounded edge where the shape of the icon ends."""
    d = DRESSES[ident]
    src = ["static float edge(float2 p) { return " + SHAPES[d["shape"]] + "; }", HEAD, """
    float d = edge(p.xy); float w = U(51); ADD(p.z + .12, 10)
    if (w > 0) { ADD(push(d + w + .012, p.z, .10, .035), 10) ADD(push(abs(d + w * .5) - w * .5, p.z, .14, .035), 11) }
    else { float k = clamp((d + .20) / .20, 0.0, 1.0); ADD((p.z - .14 + .10 * k * k * k) * .75, 10) }""", MID, "int k = int(U(50)); float3 P = p * float3(.9, .9, .9) + float3(k * 1.7, k * 2.3, k * .9);\n"]
    jobs, mats = [], []
    for q, part in enumerate(("day", "night")):
        l = d[part]
        for k in range(6):
            mats.append(f"if (k == {q * 6 + k}) {{ if (id < 10.5) m = {l['stuff'][k % len(l['stuff'])]}; else m = {l['ring'] or 'Look()'}; }}")
            u = [0.0] * 64
            u[4:9] = [0, 0, 8, 3.0, 8]
            u[11], u[12:15], u[15:18], u[18], u[29] = 1, (-.42, .62, .66), [2.7 * v for v in (1.0, .96, .90)], .30, 1
            u[30:33], u[33:36], u[36:39], u[39] = (.62, .64, .70), (-.45, .75, .62), (1.6, 1.6, 1.6), .5
            u[50], u[51] = q * 6 + k, .11 if l["ring"] else 0
            jobs.append(dict(w=648, h=648, spp=160, u=[float(v) for v in u], out=str(KEEP / ident / f"plate-{part}-{k}.raw")))
    t = KEEP / ident
    t.mkdir(parents=True, exist_ok=True)
    (t / "plates.metal").write_text((ROOT / "tools/studio3d/studio.metal").read_text().replace("//ROOM", "\n".join(src + mats) + TAIL))
    (t / "plates.json").write_text(json.dumps(jobs))
    r = subprocess.run([*program(), str(t / "plates.metal"), str(t / "plates.json")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{ident}: {r.stdout}{r.stderr}"[:2500])
    for j in jobs:
        _, part, k = pathlib.Path(j["out"]).stem.split("-")
        a = np.fromfile(j["out"], F).reshape(648, 648, 4)[..., :3]
        a = develop(a, 1, .92 if part == "day" else .84)
        sign = lum_of(d[part]["sign"])                            # lighter or darker, until its sign is easy to read
        mid = (a[200:448, 200:448] * [.2126, .7152, .0722]).sum(-1)
        if sign > .3:
            a = a * min(1, ((sign + .05) / 5.4 - .05) / np.percentile(mid, 80))
        else:
            a = 1 - (1 - a) * min(1, (1 - ((sign + .05) * 5.4 - .05)) / (1 - np.percentile(mid, 20)))
        im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).resize((432, 432), Image.LANCZOS)
        (to / part).mkdir(parents=True, exist_ok=True)
        im.save(to / part / f"plate-{k}.webp", "WEBP", quality=92, method=6)


def parts(ident, to):
    """Plates, the ground of widgets, their edge, and theme.json."""
    from craft import band, cover, keep, lin, mix, noise, seamless
    d = DRESSES[ident]
    plates(ident, to)
    o = {"id": ident, "name": d["name"], "kind": "room", "about": d["about"], "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "added": d.get("added", DATE), "wallpaper": ident,
         **({"icons": ICONS[ident]} if ident in ICONS else {}), "shape": d["shape"], "font": d["font"], "corner": d["corner"], "ready": False}      # until its previews are taken
    for part in ("day", "night"):
        l, night = d[part], part == "night"
        base = lin(l["panel"])
        a = seamless(lambda x, y: base * (1 + .012 * noise(x * .8, y * .8, 3) + .012 * noise(x * .05, y * .05, 5))[..., None], 192, 48)
        keep(a, np.ones(a.shape[:2]), to / part / "tile.webp", None, 90)
        x, y, dist, _, _, px = band(40, 24, d["corner"], 3)       # a thin edge: light from above on its upper side
        e = -dist
        gy, gx = np.gradient(dist)
        n = np.maximum(np.hypot(gx, gy), 1e-6)
        up = (-gy * .8 - gx * .5) / n
        color, wide = l["trim"] or (l["panel"], 0)
        body = cover(e - wide, px * 1.4) if wide else np.zeros(x.shape, F)
        c = lin(color) * (1 + .55 * up + .25 * np.sin(np.clip(e / max(wide, .1), 0, 1) * np.pi))[..., None]
        glint = np.exp(-(np.maximum(e - wide - .3, 0) / .55) ** 2) * (1 - body)
        light = glint * np.where(up > 0, up * (.30 if night else .75), 0)
        shade = glint * np.where(up < 0, -up * (.34 if night else .16), 0)
        k = np.maximum(body, light + shade)
        inner = mix(np.zeros(x.shape + (3,), F), np.ones(x.shape + (3,), F), (light / np.maximum(light + shade, 1e-5))[..., None])
        keep(mix(inner, np.clip(c, 0, 1), body[..., None]), k * cover(dist, px * 1.4), to / part / "border.webp", (312, 312))
        o[part] = {"ink": l["ink"], "panel": l["panel"], "accent": l["accent"], "plates": [f"{part}/plate-{q}.webp" for q in range(6)],
                   "sign": {"color": l["sign"], "edge": .12, "shadow": .30 if lum_of(l["sign"]) > .4 else .0},
                   "card": {"tile": f"{part}/tile.webp", "border": f"{part}/border.webp", "slice": 120, "corner": d["corner"] * 3, "inset": 17}}
        if not o[part]["sign"]["shadow"]:
            del o[part]["sign"]["shadow"]
    (to / "theme.json").write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
    return o


def lum_of(h):
    return float(sum(k * (int(h[i:i + 2], 16) / 255) ** 2.2 for i, k in ((1, .2126), (3, .7152), (5, .0722))))


def peak_of(front):
    """Where the thing that stands before the clock begins, as a part of the height."""
    h, w = front.shape
    rows = np.flatnonzero((front[:, int(w * .3):int(w * .7)] > .5).sum(1) > w * .02)
    return float(rows[0] / h)


def look(ident, out):
    """Two lights and all parts, in a hurry, on a home."""
    from dress import home
    from themes import readable
    to = out / ident
    o = parts(ident, to)
    sheet, said = Image.new("RGB", (2220, 2340), "#808488"), []
    want = [("tall", 1, .7, 48), ("tall", 3, .7, 48)]
    for q, ((n, i, *_), (a, k, z)) in enumerate(zip(want, shoot(ident, want))):
        im = Image.fromarray((calm_top(develop(a, i, ROOMS[ident].get("gain", 1)), k, n) ** (1 / 2.2) * 255).astype(np.uint8)).resize(SCENE["tall"], Image.LANCZOS)
        im.save(to / f"tall-{i}.png")
        fr = im.convert("RGBA")
        k = k.copy()
        p = peak_of(k)
        end = round(k.shape[0] * (p + .25))
        k[end - 60:end] *= np.linspace(1, 0, 60)[:, None]
        k[end:] = 0
        fr.putalpha(Image.fromarray((k * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS))
        part = ("day", "night")[q]
        sheet.paste(home(to, part, im, ("10:24", "21:47")[q], fr, p), (q * 1140, 0))
        readable(to, part, o, lambda ok, why: ok or said.append(why))
    sheet.save(out / f"{ident}.jpg", quality=90)
    print(ident, "fine" if not said else said, flush=True)


def make(ident, spp=1024, theme=True):
    """Everything there is of one room: its wallpaper in four lights, tall and wide, and its theme."""
    from render import save, save_depth, save_front
    d, to = DRESSES[ident], ROOT / "wallpapers" / ident
    to.mkdir(parents=True, exist_ok=True)
    peak = {}
    for name in ("tall", "wide"):
        size, want = SCENE[name], [(name, i, 1.0, spp * (2 if spp < 1024 and ident in ("oxblood", "butter-check", "plum-theater", "burl-and-black") else 1)) for i in range(4)]
        shots = shoot(ident, want)
        peak[name] = peak_of(shots[1][1])
        for (_, i, *_), (a, front, far) in zip(want, shots):
            a = calm_top(develop(a, i, ROOMS[ident].get("gain", 1)), front, name) ** (1 / 2.2)
            save(a, to / f"{name}-{i}.webp", size, 90)
            save_front(a, front, to / f"front-{name}-{i}.webp", size, peak[name])
            if i == 1:                                            # near is light, far is dark
                near, last = np.percentile(far, 1), np.percentile(far, 97)
                save_depth(np.clip((last - far) / max(last - near, 1e-3), 0, 1), to / f"depth-{name}.webp")
    o = {"id": ident, "name": d["name"], "kind": "scene", "category": "modern-rooms", "order": list(DRESSES).index(ident) + 1, "about": d["wall"], "added": d.get("added", DATE),
         "tags": d["tags"] + ["modern", "interior", "day and night"],
         "lights": [{"at": i, "tall": f"tall-{i}.webp", "wide": f"wide-{i}.webp", "frontTall": f"front-tall-{i}.webp", "frontWide": f"front-wide-{i}.webp"} for i in range(4)],
         "peak": {k: [0.5, round(v, 4)] for k, v in peak.items()}, "depthTall": "depth-tall.webp", "depthWide": "depth-wide.webp", "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers"}
    (to / "wallpaper.json").write_text(json.dumps(o, indent=2) + "\n")
    if theme:
        parts(ident, ROOT / "themes" / ident)
    print(ident, "made", o["peak"], flush=True)


def redo(ident):
    """The pictures once more from light that is worked out already."""
    from render import save, save_front
    to = ROOT / "wallpapers" / ident
    peak = {k: v[1] for k, v in json.loads((to / "wallpaper.json").read_text())["peak"].items()}
    for name in ("tall", "wide"):
        w, h = SCENE[name]
        for i in range(4):
            a = np.fromfile(KEEP / ident / f"{name}-{i}.raw", F).reshape(h, w, 4)
            front = np.clip(a[..., 3], 0, 1)
            a = calm_top(develop(a[..., :3], i, ROOMS[ident].get("gain", 1)), front, name) ** (1 / 2.2)
            save(a, to / f"{name}-{i}.webp", SCENE[name], 90)
            save_front(a, front, to / f"front-{name}-{i}.webp", SCENE[name], peak[name])


def again(ident, lights, spp=1024):
    """Only some lights of a room that is there already."""
    from render import save, save_front
    to = ROOT / "wallpapers" / ident
    peak = {k: v[1] for k, v in json.loads((to / "wallpaper.json").read_text())["peak"].items()}
    for name in ("tall", "wide"):
        for i, (a, front, _) in zip(lights, shoot(ident, [(name, i, 1.0, spp) for i in lights])):
            a = calm_top(develop(a, i, ROOMS[ident].get("gain", 1)), front, name) ** (1 / 2.2)
            save(a, to / f"{name}-{i}.webp", SCENE[name], 90)
            save_front(a, front, to / f"front-{name}-{i}.webp", SCENE[name], peak[name])


if __name__ == "__main__":
    l = sys.argv[1:]
    if l and l[0] == "--look":
        out = pathlib.Path(l[1])
        out.mkdir(parents=True, exist_ok=True)
        for ident in l[2:] or list(ROOMS):
            look(ident, out)
    elif l and l[0] == "--again":                                 # --again 3 cobalt-room emerald-lounge
        for ident in l[2:]:
            again(ident, [int(c) for c in l[1]])
    elif l and l[0] == "--rooms":                                # only the wallpapers, the themes later
        for ident in l[1:]:
            make(ident, theme=False)
    elif l and l[0] == "--parts":                                # only the themes, their rooms are there
        for ident in l[1:]:
            parts(ident, ROOT / "themes" / ident)
    elif l and l[0] == "--redo":
        for ident in l[1:]:
            redo(ident)
    elif l and l[0] == "--make":
        for ident in l[1:] or list(ROOMS):
            make(ident)
