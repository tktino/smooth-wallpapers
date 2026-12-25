"""Writes live.json from the picture that render.py makes of its 3D model. Delete pic.npz after changing render.py, then run this and tools/build.py."""
import math, pathlib, random, subprocess, sys, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import kit
from kit import *
DAY = kit.MOOD == "day"                                          # by day the sun is on the gold and the lamps on the steps are not lit yet
L, A, C = 24, (0.5, 0.60), 1.5
PIC = HERE / "day" / "pic.npz" if DAY else HERE / "pic.npz"
if not PIC.exists():
    subprocess.run([sys.executable, str(HERE / "render.py"), "4", *(["day"] if DAY else [])], check=True, cwd=HERE)
z = np.load(PIC); pic, cover, wet = z["c"], z["a"], z["w"]; UP = 172; H, W = cover.shape
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
SIGNS = [chr(c) for c in range(33, 127) if chr(c) not in '."\\']
def step(x0, x1, x): t = np.clip((x - x0) / (x1 - x0), 0, 1); return t * t * (3 - 2 * t)
# ---- marble steps with oil lamps, a tile of 240 pixels
FH, FW, GAP = 64, 240, 48
yy, xx = np.mgrid[0:FH, 0:FW].astype(float); hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
lit = sum(np.exp(-(((xx - x + 120) % 240 - 120) / 17) ** 2 - ((yy - 17) / 11) ** 2) for x in range(24, 240, GAP))
if DAY: lit = lit * 0
floor = hexc("#F0EAE6" if DAY else "#8C86B4") * (1 - 0.35 * (yy / FH))[..., None]
rng = np.random.default_rng(4); vein = np.zeros((FH, FW))
for k in range(1, 7): vein += np.sin(2 * np.pi * (xx * k / 240 * 2 + rng.random()) + yy * 0.23 * k + 2 * np.sin(2 * np.pi * xx / 240 * (k % 3 + 1) + yy * 0.11)) / k
floor *= (1 + 0.035 * vein)[..., None]
def paint(m, c, k=1.0): floor[m] = floor[m] * (1 - k) + hexc(c) * k
paint(yy < 1, "#FFFFFF" if DAY else "#D9D2EE"); paint((yy >= 1) & (yy < 3), "#D8D0D0" if DAY else "#B7AED6")
band = (yy >= 28) & (yy < 44); paint(band, "#3A3468", 0.75); paint((np.abs(yy - 27) < 1) | (np.abs(yy - 44) < 1), "#C9BFE4", 0.8)
u, v = (xx % 24) - 11.5, yy - 35.5; r, th = np.hypot(u, v), np.arctan2(v, u)
paint(band & (r < 5.6 + 1.3 * np.cos(th * 8)), "#D88A5A"); paint(band & (r < 3.4 + 0.8 * np.cos(th * 8)), "#F2D6A0"); paint(band & (r < 1.4), "#B8433F")
w = (xx % 24); vine = np.abs(v - 4.0 * np.sin(w / 24 * 2 * np.pi)) < 0.8; paint(band & vine & (r > 7.6), "#6FA08A"); lf = np.hypot((w - 0.5 + 12) % 24 - 12, np.abs(v) - 3.2) < 1.9; paint(band & lf, "#7FB094")
joint = ((xx + 24 * (yy > 44)) % 48 < 1) & ~band & (yy > 3); paint(joint, "#B8B0B4" if DAY else "#5A5288", 0.7)
floor = floor * (1 - 0.35 * lit[..., None]) + hexc("#FFA23C") * (0.62 * lit)[..., None]
for x in range(24, 240, GAP):                                                    # a clay bowl with a pinched lip
    a, b = xx - x, yy - 18
    bowl = (np.abs(a) < 11.5 * np.sqrt(np.clip(1 - (np.clip(b, 0, 9) / 8.6) ** 2, 0, 1))) & (b >= 0) & (b < 8); g = np.clip(0.95 - np.abs(a + 3) / 15 - b / 20, 0.15, 1)
    floor[(np.hypot(a / 13, (b - 8.2) / 2.6) < 1)] *= 0.45
    floor[bowl] = (hexc("#E8824A") * g[..., None] + hexc("#8A4A34" if DAY else "#4A1E1E") * (1 - g[..., None]))[bowl]
    rim = np.hypot(a / 11.5, b / 2.6); floor[rim < 1] = hexc("#F2A468"); floor[rim < 0.76] = hexc("#6A2A14"); floor[(rim < 0.6) & (b > -0.6)] = hexc("#E89A3C")
    orn = bowl & (np.abs(b - 4) < 0.7) & (np.abs(a).astype(int) % 3 == 0); floor[orn] = hexc("#FFE0A0")
# ---- one palette for everything
solid = np.concatenate([pic[cover > 0.5], floor.reshape(-1, 3)]); n0 = len(solid); solid = solid[: n0 // 256 * 256]
q = Image.fromarray((np.clip(solid, 0, 1) * 255).astype("uint8").reshape(-1, 256, 3)).quantize(78, Image.Quantize.MEDIANCUT, kmeans=4)
pal = np.array(q.getpalette()[:78 * 3]).reshape(-1, 3)
# the crowd is small, so its colors would get lost: they have places of their own
pal = np.concatenate([pal, [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ("#E0762A", "#B03048", "#2F4F98", "#D9A83A", "#5C3F86", "#37786A", "#E2D8DA", "#8A2A3C", "#F2C46A", "#FFE9A8")]]); INK = {SIGNS[i]: "#%02X%02X%02X" % tuple(c) for i, c in enumerate(pal)}
def rows(im, mask, dither=0.022):
    h, w = mask.shape; d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * dither; v = (im + d) * 255; out = np.zeros((h, w), int)
    for y in range(h): out[y] = (((v[y][:, None, :] - pal[None]) * np.array([0.55, 0.77, 0.4])) ** 2).sum(-1).argmin(1)
    return ["".join(SIGNS[c] if m else "." for c, m in zip(a, b)) for a, b in zip(out, mask)]
def sheet(rs, x0, y0, depth, **more):
    """Rows from x0, y0 of the big picture, cut into sprites that are narrow enough. They overlap by one pixel."""
    out = []; many = math.ceil(len(rs[0]) / 200)
    for i in range(many):
        a, b = max(0, i * 180 - 1), min(len(rs[0]), (i + 1) * 180); part = [r[a:b] for r in rs]
        used = set("".join(part)) - {"."}; skip = next((j for j, r in enumerate(part) if set(r) != {"."}), 0)
        if used: out.append(pixels(part[skip:], {k: v for k, v in INK.items() if k in used}, C, depth, A, ((x0 + a - W / 2) * C, (y0 + skip - UP) * C), (0, 0), **more))
    return out
# ---- what stands, and the water below it
land = (cover > 0.5) & (wet < 0.5); low = np.where(land.any(1))[0].max() + 1
first = int(np.where((wet >= 0.5).any(1))[0].min()); mir = pic.copy()
for x in range(W):                                                               # behind the land the water goes on
    ys = np.where(wet[:, x] >= 0.5)[0]; top = ys.min()
    for y in range(first, H):
        if wet[y, x] < 0.5: mir[y, x] = pic[min(H - 1, max(top, 2 * int(ys[ys > y].min()) - y if (ys > y).any() else top)), x]
water = rows(mir[first:334], np.ones((334 - first, W), bool)); layers = [] if DAY else [*stars(150, 6, 0.42)]
layers += [path(rect(-2000, (first - UP) * C + 2, 4000, 2000), "#4A88A8" if DAY else "#232C63", 0.2, A)]
cuts = [0, 14, 28, 42, 56, 72, 88, 106, 124, 144, len(water)]
for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
    far = 0.5 + 2.6 * a / len(water); layers += sheet(water[max(0, a - 1):b], 0, first + max(0, a - 1), 0.2, moves=[move("x", (6, 4, 8, 6, 12)[i % 5], -far, far, -far, phase=i * 0.37 % 1)])
layers += sheet(rows(pic[:low], land[:low]), 0, 0, 0.3)
# ---- small sparkles where the gold is highest, light on the ripples
SPARK = ["...x...", "...x...", "..xox..", "xxoooxx", "..xox..", "...x...", "...x..."]
for (x, y), p, t in (((264, 36), 0.1, 8), ((186, 56), 0.5, 6), ((297, 51), 0.8, 12), ((336, 61), 0.3, 8), ((227, 68), 0.65, 12)):
    layers.append(pixels(SPARK, {"x": "#FFE9A8", "o": "#FFFFFF"}, C, 0.35, A, ((x - W / 2) * C, (y - UP) * C), moves=[move("alpha", t, (0, 0), (0.44, 0), (0.5, 1), (0.56, 0), (1, 0), phase=p), move("scale", t, (0, 0.5), (0.44, 0.5), (0.5, 1), (0.56, 0.5), (1, 0.5), phase=p)]))
# ---- the steps and their flames
B = (0.5, 0.875)
fr = rows(floor, np.ones((FH, FW), bool)); layers += [pixels(fr, {k: v for k, v in INK.items() if k in set("".join(fr))}, C, 0.6, B, (0, 0), (0.5, 0), tile=True)]
layers += [path(rect(-2000, FH * C - 1, 4000, 900), "#C8C0C0" if DAY else "#4A4578", 0.6, B)]
def flame(lean, tall):
    g = [["."] * GAP for _ in range(22)]
    for x0 in (GAP // 2,):
        for y in range(22):
            t = (21 - y) / tall
            if t > 1: continue
            w = 5.4 * math.sin(math.pi * min(1, t * 0.86 + 0.14)) ** 0.8 * (1 - t * 0.35); c = x0 + lean * t * t * 3
            for x in range(x0 - 8, x0 + 9):
                e = abs(x - c) / max(w, 0.2)
                if e < 1: g[y][x] = "r" if e > 0.78 or t > 0.9 else "o" if e > 0.5 or t > 0.68 else "y" if e > 0.26 or t < 0.12 else "w"
    return ["".join(r) for r in g]
if not DAY: layers += frames([flame(0, 19), flame(0.8, 17), flame(0.2, 21), flame(-0.8, 18)], {"r": "#E8622A", "o": "#FF9A32", "y": "#FFD25A", "w": "#FFF6D2"}, C, 1.0, 0.62, B, (0, 17 * C), (0.5, 1), tile=True)
GR = ["#2C74BC", "#5AA2D8", "#98CAEA", "#C4E0F0", "#E0EDF0"] if DAY else ["#12153F", "#262B68", "#5A4A90", "#A86A94", "#D98A86"]
if DAY: kit.OWN.update([*INK.values(), *GR, "#4A88A8", "#C8C0C0", "#FFE9A8", "#FFFFFF"])
write(__file__, layers, GR, [0, 0.26, 0.42, 0.52, 0.58], L, still=5.6)
