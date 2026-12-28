"""One yellow ball on black lacquer. Few things, all of them large: for people who see poorly, and for people who like it quiet. Needs numpy. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE


def paint(name, i, over):
    w, h = SCENE[name]; x, y = grid(w, h, over=over); px = 360 / min(w, h) / over; unit = 1 / px; tall = name == "tall"; day = i == 1
    cx, cy, r = (0, -34, 104) if tall else (0, -14, 82); floor = cy + r * .93
    # ---- The wall: warm gray plaster by day, darkest at the top where the clock stands in white; black plaster by night
    hand = fbm(x * .010, y * .016, 5, 3); fine = fbm(x * .22, y * .22, 3, 6); wall = relief(hand * 2.2 + fine * .10, unit, sun=(-.6, -.6, .6)); far = np.hypot((x + 60) / 330, (y + (250 if tall else 90)) / 420)
    if day: low = np.clip((y + h / min(w, h) * 180) / (floor + h / min(w, h) * 180), 0, 1); a = mix(lin("#4B4540"), lin("#B09E88"), low ** 4.2) * ((1.06 - .16 * np.hypot((x + 60) / 330, 0)) * (.50 + .50 * wall))[..., None]
    else: a = lin("#15171C") * ((1.25 - .5 * far) * (.4 + .6 * wall))[..., None] + lin("#FF9A3C") * (.040 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * 1.75) ** 2))[..., None]
    a = a * (1 - (.32 if day else .2) * np.exp(-np.maximum(0, np.hypot((x - cx - 26) / 1.05, y - cy - 16) - r * .9) / 24))[..., None] if day else a
    # ---- The ball: thick pigment, soft light, a rim of light from the floor

    def ball(x, y):
        u, v = (x - cx) / r, (y - cy) / r; q = u * u + v * v; z = np.sqrt(np.clip(1 - q, 0, 1)); grain = fbm(u * 26 / np.maximum(z, .35), v * 26 / np.maximum(z, .35), 4, 21)
        s = np.array((-.50, -.62, .60) if day else (-.74, -.40, .50), F); s /= np.linalg.norm(s); l = u * s[0] + v * s[1] + z * s[2] + .035 * grain
        lit = np.clip((l + (.30 if day else .12)) / (1.30 if day else 1.12), 0, 1) ** (1.15 if day else 1.5); c = mix(lin("#B96A00") if day else lin("#C25A00"), lin("#FFD21F"), lit) * (.22 + .92 * lit if day else .05 + 1.0 * lit)[..., None]
        soft = np.clip(l, 0, 1) ** 14 * .16; c = c + soft[..., None] * lin("#FFF3C0"); back = np.clip(v, 0, 1) ** 3 * (1 - z) * (.20 if day else .06); return c + back[..., None] * lin("#FFB400"), cover((np.sqrt(q) - 1) * r, px * 1.6)
    c, k = ball(x, y); a = mix(a, c, k)
    # ---- The floor: lacquer that shows ball and wall once more, softer with every step
    below = np.clip(y - floor, 0, None); m = cover(floor - y, px * 2); wob = .5 * noise(x * .02, y * .05, 31) * np.minimum(below / 30, 1); c2, k2 = ball(x + wob, 2 * floor - y + wob)
    for q in (1,):
        depth = np.exp(-below / (70 if tall else 50)); mir = c2 * k2[..., None]; s1 = np.dstack([blur(mir[..., e], unit * 1.2) for e in range(3)]); s2 = np.dstack([blur(mir[..., e], unit * 6) for e in range(3)]); t = np.clip(below / 60, 0, 1)[..., None]; mir = s1 * (1 - t) + s2 * t
    base = lin("#0B0C10") * (1 + .10 * fbm(x * .02, y * .12, 4, 41))[..., None]; sheen = (.050 if day else .010) * np.exp(-below / 95) + (.012 if day else .004)
    lac = base + mir * np.array([1.12, .84, .7], F) * (.50 * depth)[..., None] + lin("#F4EFE4") * (sheen * (1 - .75 * blur(k2, unit * 2)))[..., None]; lac = lac * (1 - .78 * np.exp(-((x - cx) / (r * .30)) ** 2 - (below / 4.5) ** 2))[..., None]; a = mix(a, lac, m)
    a = a * (1 + .012 * noise(x * 1.7, y * 1.7, 51))[..., None]
    return grain(film(a), .009), np.zeros(x.shape, F), np.clip(np.maximum(k * .8, m * (.5 + .5 * below / 250)), 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "One Sun", "category": "calm", "added": "2026-12-28", "about": "One yellow ball on black lacquer. Easy to see, easy to rest on.", "tags": ["high contrast", "yellow", "black", "ball", "simple", "calm", "day and night"]}, paint, {"tall": (390 - 138 - 14) / 780, "wide": (180 - 96 - 10) / 360}, over=1.5, jobs=2, quality=95, lights=(1, 3))
