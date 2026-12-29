"""An evening by a lake, printed from wooden blocks: flat inks that fade by hand, the grain of the wood, a fine dark key line. Needs numpy. Then run tools/build.py. The place is invented and follows no known print."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE

DAY = dict(paper="#F6EAD0", sky="#184A7B", low="#F0B65A", sun="#E0603A", hill=["#A9C0C0", "#7FA6A0", "#5B8B6C", "#3D6F55"], water="#3E7FA6", deep="#1F5078", reed="#2F6148", boat="#C9502E", key="#1B2233", light=1.0)
NIGHT = dict(paper="#C9CEDC", sky="#14244C", low="#4A5F92", sun="#F6E7BC", hill=["#3C5484", "#2B4470", "#1E365A", "#152A48"], water="#1D3A66", deep="#0C1A36", reed="#12263C", boat="#8A3E34", key="#070C1A", light=.86)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); px = 360 / min(w, h) / over; tall = name == "tall"; paper = lin(c["paper"]); H = 390 if tall else 180; W = 180 if tall else 288
    shore = 34 if tall else 26; wob = .55 * noise(x * .09, y * .09, 2) + .25 * noise(x * .33, y * .33, 3)
    ringx, ringy = x * .006 + .35 * fbm(x * .004, y * .010, 3, 7), y * .105; grain = .5 + .5 * np.sin(ringy * 5 + 9 * fbm(ringx, y * .006, 3, 8)); fibre = fbm(x * .10, y * 1.1, 3, 9); speck = noise(x * 1.6, y * 1.6, 10)
    a = np.ones(x.shape + (3,), F) * paper * (1 + .035 * noise(x * .9, y * .9, 1) + .03 * fbm(x * .3, y * .05, 3, 4))[..., None]

    def ink(d, color, fade=1.0, wood=.16):
        """One block: d is its shape, fade how much ink the brush left."""
        nonlocal a
        k = cover(d + wob * .5, px * 2.2); q = np.clip(fade, 0, 1) * (1 - wood * grain * .7 - .10 * np.clip(fibre, 0, 1)) * (1 - .55 * np.clip(speck - .62, 0, 1)); a = a * (1 - k * q)[..., None] + lin(color) * (k * q)[..., None]

    def key(d, wide=.55, solid=.92):
        nonlocal a
        k = cover(np.abs(d + wob * .35) - wide * (.8 + .5 * noise(x * .05, y * .05, 14)), px * 1.6) * solid * (1 - .4 * np.clip(speck - .55, 0, 1)); a = a * (1 - k)[..., None] + lin(c["key"]) * k[..., None]
    everywhere = np.full(x.shape, -99, F)
    # ---- Sky, fading twice: from the top down and from the hills up
    t = (y + H) / (shore + H); ink(everywhere, c["sky"], np.clip((1.0 - t) / (.27 if tall else .32), 0, 1) ** 1.25 * (.97 if i == 1 else .98), .10); ink(everywhere, c["low"], np.clip((t - .66) / .34, 0, 1) ** 1.3 * .86, .10)
    if i == 3: ink(everywhere, c["sky"], .86, .06)
    sx, sy, sr = (52, -84, 33) if tall else (96, -56, 25); sun = np.hypot(x - sx, y - sy) - sr
    if i == 3: a = a + lin(c["sun"]) * (.10 * np.exp(-np.maximum(sun, 0) / 26))[..., None]
    k = cover(sun + wob * .5, px * 2); a = mix(a, lin(c["sun"]) * (1 - .10 * grain)[..., None], k * .96); key(sun, .45, .8 if i == 1 else 0)
    for bx, by, bw in (((-88, -76, 58), (-30, -64, 40), (96, -62, 54)) if tall else ((-170, -58, 70), (-96, -48, 44), (170, -40, 60), (0, -40, 40))):                                       # long thin clouds
        d = np.abs(y - by + 1.2 * np.sin(x * .05 + bx)) - 3.2 * np.sqrt(np.clip(1 - ((x - bx) / bw) ** 2, 0, 1)); d = np.where(np.abs(x - bx) < bw, d, 9); kk = cover(d, px * 2) * (.86 if i == 1 else .28); a = mix(a, paper, kk)
    # ---- Low, rolling hills
    s = 1 if tall else 1.5
    hills = [shore - 44 - 17 * np.sin(x * .016 / s + 1.2) - 7 * np.sin(x * .037 / s + .4), shore - 26 - 13 * np.sin(x * .020 / s + 3.1) - 5 * np.sin(x * .049 / s), shore - 12 - 9 * np.sin(x * .023 / s + 5.2) - 3 * np.sin(x * .061 / s + 2)]
    for q, t0 in enumerate(hills):
        d = np.maximum(t0 - y, y - shore); ink(np.maximum(t0 - y, y - shore - .5), c["paper"], 1.0, 0) if i == 1 else None; ink(d, c["hill"][q], np.clip(1.05 - (y - t0) / (34 - 5 * q), .30 if i == 1 else .75, 1)); key(np.where(y < shore, t0 - y, 9))
    # ---- Trees along the shore
    r = np.random.RandomState(12); spots = [(-150, 10), (-137, 14), (-121, 9), (-104, 6), (118, 8), (133, 13), (150, 10), (168, 12)] if tall else [(-262, 11), (-246, 15), (-226, 10), (-208, 7), (-60, 6), (-48, 9), (188, 8), (206, 13), (226, 10), (250, 14), (270, 9)]
    crowns = np.full(x.shape, 99, F)
    for tx, tr in spots: v, u = (y - shore + tr * .95), x - tx; crowns = np.minimum(crowns, np.hypot(u * 1.12, v * .92) - tr * (1 + .16 * noise(x * .22 + tx, y * .22, 40) + .10 * noise(x * .6, y * .6 + tx, 41)))
    crowns = np.maximum(crowns, y - shore); ink(crowns, c["hill"][3], np.clip(1.1 - (y - shore + 26) / 60, .6, 1)); key(np.where(y < shore + .5, crowns, 9), .5); leafs = np.abs(crowns + 3.4 + 2.2 * noise(x * .35, y * .35, 42)); key(np.where((crowns < -2) & (noise(x * .30, y * .30, 43) > .12), leafs, 9), .32, .6)
    # ---- The lake: light at the far shore, deep at the near one
    far = np.clip((y - shore) / (H - shore), 0, 1); water = shore - y; ink(water, c["paper"], 1.0 if i == 1 else 0, 0); ink(water, c["water"], np.clip(.30 + 1.25 * far ** .6, 0, 1), .13); ink(water, c["deep"], np.clip((far - .16) / .62, 0, 1) ** .9 * .93, .10); key(np.where(np.abs(water) < 4, water, 9), .5)
    mirror = np.where(y > shore, np.abs(x - sx + 3 * np.sin(y * .5)) - (sr * .62) * np.clip(1 - (y - shore) / 70, 0, 1), 9); bars = np.clip(np.sin((y - shore) * 1.15 + .4 * np.sin(x * .06)) * 2.2 + .3, 0, 1); a = mix(a, lin(c["sun"]), cover(mirror, 1.2) * bars * np.clip(1 - (y - shore) / 66, 0, 1) * .62)
    for q in range(26 if tall else 34):                             # a few lines of wind on the water, none where icons stand
        lx, ly, lw = r.uniform(-W, W), shore + 6 + 58 * r.rand() ** 1.3 * (1 if tall else .8), r.uniform(10, 34); d = np.abs(y - ly - .8 * np.sin(x * .09 + q)) - .42 * np.sqrt(np.clip(1 - ((x - lx) / lw) ** 2, 0, 1)); a = mix(a, paper if q % 3 else lin(c["key"]), cover(np.where(np.abs(x - lx) < lw, d, 9), px * 1.5) * (.55 if i == 1 else .28))
    # ---- A rowing boat, nobody in it
    bx, by, q = (-46, shore + 34, 1.0) if tall else (-96, shore + 32, 1.05); u, v = (x - bx) / q, (y - by) / q; rimy = -.0042 * u * u; hull = np.maximum(np.maximum(rimy - v, v - 10 + .0050 * u * u), np.abs(u) - 36 + v * .55); ink(hull, c["paper"], 1.0 if i == 1 else 0, 0); ink(hull, c["boat"], np.clip(1.1 - v / 22, .5, 1)); key(np.where(np.abs(u) < 42, hull, 9), .6); inside = np.maximum(np.abs(v - rimy + .2) - 2.6 * np.sqrt(np.clip(1 - (u / 33) ** 2, 0, 1)), np.abs(u) - 33); ink(inside, c["key"], .78, 0)
    d, _ = stroke(u, v, [(-6, 0), (20, 15)]); key(d, .5, .9); shade = np.maximum(np.abs(v - 12.4) - 1.7 * np.sqrt(np.clip(1 - (u / 31) ** 2, 0, 1)), np.abs(u) - 31); ink(shade, c["deep"], .75, 0)
    # ---- Reeds at both sides, above the icons
    for side in (-1, 1):
        for q in range(13 if tall else 17):
            rx = side * (W - 2 - 58 * r.rand() ** 1.5 * (1 if tall else 1.2)); foot = shore + 68 + 16 * r.rand() if tall else shore + 58 + 14 * r.rand(); up = r.uniform(48, 96) * (1 if tall else .8); lean = -side * r.uniform(2, 20); pts = [(rx + lean * e ** 1.8, foot - up * e) for e in np.linspace(0, 1, 7)]; near = (np.abs(x - rx - lean / 2) < 30 + 1.6 * abs(lean)) & (y > foot - up - 30) & (y < foot + 4); yy, xx = np.where(near.any(1))[0], np.where(near.any(0))[0]
            if not len(yy) or not len(xx): continue
            box = np.s_[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1]; X, Y = x[box], y[box]; dd, along = stroke(X, Y, pts); thick = 1.25 * (1 - along / up * .75); k = cover(dd - thick, px * 1.6); tip = pts[-1]
            if q % 3 == 0: p0, p1 = np.array(pts[-3]), np.array(tip); n = (p1 - p0) / np.linalg.norm(p1 - p0); head = stroke(X, Y, [tuple(p1 - n * 5), tuple(p1 + n * 9)])[0] - 2.3; k = np.maximum(k, cover(np.minimum(head, stroke(X, Y, [tuple(p1), tuple(p1 + n * 17)])[0] - .45), px * 1.6))
            a[box] = mix(a[box], lin(c["reed"]) * (.8 + .5 * r.rand()), k * np.clip((foot + 4 - Y) / 16, 0, 1) * .95)
    a = a * c["light"] * (1 - .10 * (np.abs(x) / W) ** 3)[..., None]
    return np.clip(a, 0, 1), np.zeros(x.shape, F), np.clip(np.where(y > shore, .45 + .55 * far, .2), 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "Reed Lake", "added": "2026-12-28", "about": "An evening by the water, printed from wooden blocks.", "tags": ["woodblock", "print", "lake", "reeds", "boat", "hills", "calm", "day and night"]}, paint, {"tall": (390 - 132) / 780, "wide": (180 - 92) / 360}, over=1.5, jobs=2, lights=(1, 3))
