"""Finds the colors of the app drawings for the looks gloss (white and gold on a tile), gold and gold-day. python3 tools/apps.py looks

A drawing is looked at as it is seen: which color lies where and which color touches which. Each role then gets a tone of the look,
so that what touched in another color still stands apart, and light stays light and dark stays dark where that can be.
"""
import colorsys, json
import numpy as np
from drawing import Drawings, rgba
from icons import ICONS, CLEAR, look_at

PX = 108


def lum(rgb):
    c = np.asarray(rgb[:3], np.float64); c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return float(c @ [.2126, .7152, .0722])


def lstar(y):
    return 116 * y ** (1 / 3) - 16 if y > .008856 else 903.3 * y


def seen_roles(o, i, names):
    """For every pixel the role on top: the drawing with a color of its own for each role, without shadows."""
    key = {r: "#%02X40%02X" % (8 + 12 * n, 8 + 12 * n) for n, r in enumerate(names)}
    q = {**o, "jobs": {i: {**o["jobs"][i], "colors": {r: [c] for r, c in key.items()}}}, "looks": {"flat": {}}}
    def flat(l):
        return [{**{k: v for k, v in x.items() if k not in ("shadow", "solid")}, **({"group": flat(x["group"])} if "group" in x else {})} for x in l]
    q["jobs"][i]["layers"] = flat(o["jobs"][i]["layers"])
    a = np.asarray(Drawings(q).icon(i, "flat", PX)).astype(int)
    want = np.array([[8 + 12 * n, 64, 8 + 12 * n] for n in range(len(names))])
    d = ((a[..., None, :3] - want) ** 2).sum(-1); m = d.argmin(-1)
    m[(a[..., 3] < 200) | (d.min(-1) > 40)] = -1
    m[a[..., 3] < 60] = len(names)                      # outside
    return m


def roles_of(layers):
    out = []
    for x in layers:
        out += roles_of(x["group"]) if "group" in x else [x[k] for k in ("fill", "line") if k in x]
    return list(dict.fromkeys(out))


def touching(m, n):
    t = np.zeros((n + 1, n + 1))
    for a, b in ((m[:, 2:], m[:, :-2]), (m[2:], m[:-2])):
        ok = (a >= 0) & (b >= 0) & (a != b)
        np.add.at(t, (a[ok], b[ok]), 1)
    return t + t.T


def choose(names, was, area, t, tones, edged, main):
    """The tone for each role. edged says for each tone what it costs on the outline."""
    n = len(names); light = [lstar(lum(rgba(c)[0])) for c in tones]
    edge = t[n, :n]
    def cost(p):
        c = 0.0
        for a in range(n):
            for b in range(a + 1, n):
                if t[a, b]:
                    apart = abs(light[p[a]] - light[p[b]]); c += t[a, b] * max(0, 22 - apart) * (1 if p[a] != p[b] else 2.5)
                    if (was[a] - was[b]) * (light[p[a]] - light[p[b]]) < 0:
                        c += t[a, b] * 4
            c += area[a] * abs(was[a] - light[p[a]]) * .02
            c += edge[a] * edged[p[a]]
        return c + (0 if p[main] == 0 else area[main] * .6)
    best = None
    for start in range(len(tones)):
        p = [start] * n; p[main] = 0; now = cost(p)
        while True:
            step = min(((cost(p[:a] + [k] + p[a + 1:]), a, k) for a in range(n) for k in range(len(tones)) if k != p[a]), default=(now, 0, 0))
            if step[0] >= now - 1e-9:
                break
            now, p[step[1]] = step[0], step[2]
        if best is None or now < best[0]:
            best = (now, p)
    return {r: tones[k] for r, k in zip(names, best[1])}


def shade(rgb, light, most=.62):
    """The hue of rgb at the lightness that gives the luminance light."""
    h, _, s = colorsys.rgb_to_hls(*rgb[:3]); s = min(s, most); lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lum(colorsys.hls_to_rgb(h, mid, s)) < light else (lo, mid)
    return "#%02X%02X%02X" % tuple(round(255 * v) for v in colorsys.hls_to_rgb(h, lo, s))


GOLD = {"gold": [["#F6D48A", "#D9A048"], ["#FFF7E4", "#FFF7E4"], ["#BC8238", "#BC8238"], ["#A06A2A", "#A06A2A"], ["#6E4A1C", "#6E4A1C"]],
        "gold-day": [["#F3CC7A", "#C98F35"], ["#FFF3D6", "#FFF3D6"], ["#8A5A26", "#8A5A26"], ["#5C3714", "#5C3714"], ["#C98F35", "#A87428"]]}


def write():
    from apps import drawings
    path = ICONS / "apps.json"; apps = json.loads(path.read_text())["apps"]
    base = json.loads((ICONS / "drawings.json").read_text()); o = {**base, "jobs": apps}
    look_up = Drawings(o)
    for i, a in apps.items():
        names = roles_of(a["layers"]); n = len(names)
        m = seen_roles(o, i, names); area = np.array([(m == k).sum() for k in range(n)], float); t = touching(m, n)
        colors = [(a["colors"].get(r) or base["colors"][r]) for r in names]
        was = [lstar(np.mean([lum(c) for c in rgba(v)])) for v in colors]
        sat = [colorsys.rgb_to_hls(*rgba(v)[0][:3])[2] for v in colors]
        main = max(range(n), key=lambda k: area[k] * (1 if 25 < was[k] < 85 and sat[k] > .35 else .35))
        hue = rgba(colors[main])[0]
        tile = [shade(hue, .15), shade(hue, .10)]
        gloss = [["#FFFFFF", "#F2F5FF"], ["#FFFFFFDC", "#FFFFFFC4"], ["#FFE9A8", "#FFD25A"], tile, [shade(hue, .035)] * 2, [shade(hue, .5)] * 2]
        looks = a.setdefault("looks", {})
        on = lum(rgba(tile)[0])                        # on a tile the outline has to stand 3.4 to 1 from it
        edged = [0 if (lum(rgba(v)[1]) + .05) / (on + .05) >= 3.4 else 5000 for v in gloss]
        looks["gloss"] = {"colors": choose(names, was, area, t, gloss, edged, main), "plate": tile}
        for name, tones in GOLD.items():
            edged = [150 if name == "gold-day" and .1 < lum(rgba(v).mean(0)) < .4 else 0 for v in tones]   # middle gray swallows middle gold
            looks[name] = {"colors": choose(names, was, area, t, tones, edged, main)}
        # where middle gray still swallows the outline, the role that makes most of the outline gets the light gold
        if look_at((drawings(apps), "gold-day", i))[2].get("middle with a light rim", 100) < CLEAR:
            looks["gold-day"] = {"colors": choose(names, was, area, t, GOLD["gold-day"], edged, int(t[n, :n].argmax()))}
    path.write_text(json.dumps({"format": 1, "apps": apps}, separators=(",", ":")) + "\n")
    print(f"looks written for {len(apps)} drawings")
