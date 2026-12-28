"""Hills, a lake and the sun in leaded glass, with light from behind. Needs numpy. Then run tools/build.py. An invented view; nothing of a church."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE

DAY = dict(sky=["#1A4896", "#1D4F9F", "#62A6E8", "#8EC4EE", "#F3C98A", "#F6B36A"], sun="#FFC93A", ray=["#FFDE86", "#FFB648"], hill=["#5B86C8", "#3E9C8C", "#2F8A55", "#1F6B45"], tree=["#2E8B4F", "#1E6E45", "#67A844"], trunk="#7A4A2A",
           water=["#2C78B8", "#22649F", "#1A5288", "#154572"], power=1.12, lead="#23262C")
NIGHT = dict(sky=["#0D1740", "#122052", "#1B2E6C", "#2A4386", "#3E5A9C", "#5470AC"], sun="#FFF0C4", ray=["#8FA6DC", "#6C86C8"], hill=["#22386E", "#1A3F5C", "#143A48", "#0F2C3A"], tree=["#1C4A4A", "#143A40", "#2C5E54"], trunk="#33283A",
             water=["#142C58", "#10244B", "#0D1D3F", "#0A1734"], power=.92, lead="#0B0D12")


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); px = 360 / min(w, h) / over; tall = name == "tall"; H = 390 if tall else 180
    x0, top, sx, sy, r = (0, 12, 36, -46, 35) if tall else (0, 26, 62, -18, 27)
    warp = 1.3 * noise(x * .02, y * .02, 5)
    who, col = np.zeros(x.shape, np.int32), []; n = [0]

    def pane(m, color):
        n[0] += 1; who[m] = n[0]; col.append(color)

    def split(m, by, colors):
        """One field, cut where `by` steps to the next whole number."""
        k = np.floor(by).astype(np.int32)
        for v in np.unique(k[m]): pane(m & (k == v), colors[int(v) % len(colors)] if isinstance(colors, list) else colors)
    a, d = np.arctan2(x - sx, -(y - sy)), np.hypot(x - sx, y - sy); ones = np.ones(x.shape, bool)
    # ---- Sky: one ring close to the sun, and above it large quiet fields in one deep blue: the clock stands on them, so no lead runs through it
    ring = d + warp < r * 1.98; split(ring, (a / 2 / math.pi + .5) * 10 + .3, [c["sky"][2], c["sky"][3]])
    split(~ring & (d + warp < r * 8.2), (a / 2 / math.pi + .5) * 2 + .53, [c["sky"][0], c["sky"][1]]); pane(d + warp >= r * 8.2, c["sky"][0])
    rays = (d < r * 1.55); split(rays, (a / 2 / math.pi + .5) * 14, c["ray"]); pane(d < r, c["sun"])
    # ---- Hills, far to near
    s = 1 if tall else 1.25
    tops = [top - 8 + 16 * np.sin(x * .021 / s + 1) + 6 * np.sin(x * .05 / s), top + 20 + 17 * np.sin(x * .017 / s + 3.4) + 5 * np.sin(x * .043 / s + 1), top + 44 + 13 * np.sin(x * .019 / s + .3), top + 72 + 11 * np.sin(x * .016 / s + 2.5)]
    foot = top + (98 if tall else 88)
    for k, t in enumerate(tops):
        m = (y > t + warp * .5) & (y < 900); q = lin_mix(c["hill"][k], c["hill"][min(3, k + 1)], .35); split(m, (x + (y - top) * (.5 - .3 * k) + 23 * k) / (92 + 8 * k) + 50, [c["hill"][k], q])
    # ---- Two trees
    for tx, ty, q in (((-112, top + 62, 1.0), (128, top + 74, .72)) if tall else ((-190, top + 58, .9), (214, top + 66, .7), (-120, top + 66, .5))):
        pane((np.abs(x - tx) < 4.2 * q) & (y > ty - 30 * q) & (y < ty + 12 * q), c["trunk"]); u, v = (x - tx) / q, (y - ty) / q + 62; crown = (np.hypot(u, v) < 36 + 2.5 * np.sin(5 * np.arctan2(v, u) + tx)); split(crown, np.where(v > 9 + .15 * u, 0, np.where(u < -4 - .3 * v, 1, 2)) + .5, c["tree"])
    # ---- The lake: large quiet panes
    m = y > foot + 3 * np.sin(x * .02 + 1); lay = (y - foot + 6 * np.sin(x * .013 + (y - foot) * .01)) / (76 if tall else 48); k = np.clip(np.floor(lay), 0, 9)
    split(m, np.clip(k, 0, 9) * 8 + 2 + np.clip(np.floor((x + 61 * np.mod(k * 1.7, 2) + (y - foot) * .16) / 210 + .5), -2, 2) + .5, [c["water"][min(3, (v // 8) if v < 72 else 3)] for v in range(90)])
    # ---- Glass: streaks, seeds, uneven thickness; no pane quite like the next
    table = np.array([lin("#000000")] + [lin(q) for q in col], F); rnd = np.random.RandomState(4); table *= rnd.uniform(.86, 1.12, (len(table), 1)); table = table * rnd.uniform(.96, 1.04, table.shape); turn = rnd.uniform(-.5, .5, len(table)).astype(F)[who]
    g = table[who]; sxn = x + y * turn; streak = fbm(sxn * .012 + who * 1.7, (y - x * turn) * .06, 4, 8); wave = noise(sxn * .10 + who * 3.1, y * .16, 9)
    seeds = np.clip(noise(x * .75, y * .5, 12) - .74, 0, 1) * 1.6
    light = 1.04 - .24 * (np.abs(x) / (180 if tall else 288)) ** 2 - .10 * np.clip((y - top) / H, 0, 1); light = light + .55 * np.exp(-(d / (r * 2.6)) ** 2) * (1 if i == 1 else 1.2)
    g = g * (light * c["power"] * (1 + .36 * streak + .09 * wave + seeds * .35))[..., None]
    drift = fbm(sxn * .008 + who * 2.3, (y - x * turn) * .035, 3, 18); g = g * (1 + drift[..., None] * np.array([-.22, .06, .16], F))
    # ---- Lead: a round bar with a dull shine
    b = np.zeros(x.shape, F); b[1:] += who[1:] != who[:-1]; b[:, 1:] += who[:, 1:] != who[:, :-1]; b = np.minimum(b, 1); unit = 1 / px
    near = blur(b, unit * .62); near = near / max(float(np.percentile(near[b > 0], 40)), 1e-6); bar = np.clip((near - .16) * 3.2, 0, 1); hi = np.sqrt(np.clip(near, 0, 1)) * 1.5
    shine = gloss(blur(hi, unit * .25), unit, sharp=14); lead = lin(c["lead"]) * (1 + .35 * noise(x * .8, y * .8, 15))[..., None] + (shine * (.085 if i == 1 else .05))[..., None]
    glow = np.dstack([blur(g[..., q], unit * 5) for q in range(3)]); dark = np.clip(blur(b, unit * 2.2) * unit * .9, 0, 1)
    g = g * (1 - .34 * dark)[..., None] + glow * .10; out = g * (1 - bar)[..., None] + (lead + glow * .10) * bar[..., None]
    return film(out), np.zeros(x.shape, F), np.clip((y - top) / H * .7 + .3, 0, 1)


def lin_mix(a, b, t):
    p = [round(int(a[q:q + 2], 16) * (1 - t) + int(b[q:q + 2], 16) * t) for q in (1, 3, 5)]; return "#%02X%02X%02X" % tuple(p)


if __name__ == "__main__":
    scene(__file__, {"name": "Leaded Hills", "added": "2026-12-28", "about": "Hills and a lake in stained glass. By night the moon stands behind it.", "tags": ["glass", "stained glass", "hills", "lake", "sun", "moon", "colorful", "day and night"]}, paint, {"tall": (390 - 46 - 35 * 1.98 - 14) / 780, "wide": (180 - 18 - 27 * 1.98 - 10) / 360}, over=1.5, jobs=2, lights=(1, 3))
