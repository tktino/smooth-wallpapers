"""Firs bent under the first snow, a white slope in blue shade, and far away a cabin where somebody has lit the lamp. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE
from two import both, fine

DAY = dict(sky=("#4B6274", "#587080", "#879BA7"), haze="#7F95A3", snow=("#3A5166", "#5C7488", "#9AAFBD"), under="#4E6A86", top=("#7C94A8", "#EAF0F4"), green=("#14262A", "#35524E"), bark="#2C2524", wood=("#3A2A24", "#80604A"), lamp="#FFC26A", glow=.34, sun=(-.52, -.62, .58))
NIGHT = dict(sky=("#0E1A2C", "#152438", "#2C425A"), haze="#22364C", snow=("#13213A", "#233A56", "#5B7896"), under="#1C3150", top=("#2C4360", "#A4BBD2"), green=("#080F18", "#16282F"), bark="#100E14", wood=("#17131A", "#3E3238"), lamp="#FFB755", glow=.85, sun=(.50, -.66, .56))


def ease(a, b, x): return step(a, b, x).astype(F)


class Scene:
    def __init__(s, x, y, k, c): s.x, s.y, s.k, s.c, s.a, s.front, s.near = x, y, k, c, np.zeros(x.shape + (3,), F), np.zeros(x.shape, F), np.full(x.shape, .05, F)

    def part(s, l, t, r, b):
        h, w = s.x.shape; q = [int(np.clip(v * s.k + m / 2, 0, m)) for v, m in ((l, w), (t, h), (r, w), (b, h))]; return np.s_[q[1]:q[3], q[0]:q[2]] if q[2] - q[0] > 2 and q[3] - q[1] > 2 else None

    def lay(s, at, m, col, near=None):
        s.a[at] = mix(s.a[at], col, m); s.front[at] = np.maximum(s.front[at], m)
        if near is not None: s.near[at] = mix(s.near[at], np.full(m.shape, near, F), m)

    def bough(s, cx, cy, bw, bh, side, seed, far, light, near):
        """One bough: needles hang below, and a cushion of snow bends it down."""
        at = s.part(cx - bw * 1.15, cy - bh * 1.7, cx + bw * 1.15, cy + bh * 1.9)
        if at is None: return
        c, X, Y = s.c, (s.x[at] - cx) / bw, s.y[at] - cy; Y = (Y - abs(side) * bh * .75 * (X * np.sign(side or 1)) - (0 if side else bh * .5 * X * X)) / bh; fx, fy = s.x[at], s.y[at]; q = np.sqrt(np.clip(1 - X * X, 0, 1)); n1 = noise(fx * 3.2 / bh + 3, fy * .4 / bh, seed); n2 = noise(fx * 9 / bh, fy * 1.6 / bh, seed + 1); e = 2.2 / (bh * s.k) + .04
        shade = np.clip(1 - np.hypot(X * .95, (Y - 1.0) / 1.2), 0, 1); s.a[at] = s.a[at] * (1 - .55 * ease(0, .7, shade) * (1 - far) * (np.abs(s.near[at] - near) < .02))[..., None]              # it darkens what is under it
        low = (.60 + .20 * n1 + .20 * n2 + .13 * noise(fx * 17 / bh, fy * 2.5 / bh, seed + 6)) * q ** .6; body = cover(np.maximum(-Y - .55 * q, Y - low), e) * (np.abs(X) < 1); comb = .5 + .5 * np.sin((fx - cx) * 22 / bh + (X * 5 + n1 * 2) * (Y + 1)); g = mix(lin(c["green"][0]), lin(c["green"][1]), np.clip(.55 - .55 * Y + .30 * n2 + .22 * (comb - .5) - .25 * X * c["sun"][0] * -2, 0, 1) * light); frost = np.clip(n2 * 1.4 - .45 + .4 * comb - .3, 0, 1) * .5; g = mix(g, lin(c["top"][0]), frost * light)
        haze = lin(c["haze"]); s.lay(at, body, mix(g, haze, far), near)
        rag = .04 + .15 * n1 + .11 * noise(fx * 6 / bh, fy * 2 / bh, seed + 2); up = -(.82 + .10 * noise(fx * 2 / bh, fy * 0, seed + 3)) * q ** .75; m = cover(np.maximum(up - Y, Y - (rag - .08) * q ** .5), e) * (np.abs(X) < .97); v = np.clip((Y - up) / np.maximum((rag - .08) * q ** .5 - up, .08), 0, 1)
        lum = np.clip(.98 - .80 * v ** 1.5 + .42 * X * c["sun"][0] * 1.6 + .10 * noise(fx * 1.1, fy * 1.1, seed + 4), 0, 1); w = mix(lin(c["under"]), lin(c["top"][1]), (lum * light) ** 1.25); w = w * np.array([.93, 1.0, 1.07], F); s.lay(at, m, mix(w, haze, far), near)

    def fir(s, cx, foot, tall, seed, far=0., light=1., wide=.27, near=.6):
        e = np.random.RandomState(seed); half = tall * wide; n = int(np.clip(tall / 9.2, 6, 17)); at = s.part(cx - half * .1, foot - tall * .12, cx + half * .1, foot + 1)
        if at is not None: s.lay(at, cover(np.abs(s.x[at] - cx) - half * .055, 1 / s.k), np.broadcast_to(mix(lin(s.c["bark"]), lin(s.c["haze"]), F(far)), s.x[at].shape + (3,)), near)
        for i in range(n):                                                                        # from the lowest whorl to the tip
            t = (i + .4) / n; y = foot - tall * (.05 + .93 * t ** .96); w = half * (1 - t) ** .84 * e.uniform(.80, 1.12) + tall * .010; bh = tall / n * (.98 - .34 * t); m = max(1, int(round(w / (bh * 1.05)))) ; spots = [(j / m * w, 1) for j in range(1, m + 1)] + [(-j / m * w, -1) for j in range(1, m + 1)]; spots.sort(key=lambda v: -abs(v[0]))
            for u, d in spots:
                r = abs(u) / max(w, 1e-3); bw = max(w / m * 1.0, bh * .72) * e.uniform(.80, 1.30); s.bough(cx + u * e.uniform(.78, .96) + e.normal(0, bh * .16), y + bh * (.10 + 1.05 * r ** 1.3) + e.normal(0, bh * .22), bw, bh * e.uniform(.66, 1.0) * (1 - .22 * r), d * .55 * r, int(e.randint(9999)), far, light * (1 - .22 * max(0, d * np.sign(-s.c["sun"][0]) * r)), near)
            s.bough(cx + e.normal(0, bh * .1), y + bh * .12, max(bh * .85, w * .34), bh * .95, 0, int(e.randint(9999)), far, light, near)
        at = s.part(cx - 3, foot - tall * 1.05, cx + 3, foot - tall * .90); w = tall * .0038                          # the young shoot at the tip
        if at is not None: v = np.clip((s.y[at] - foot + tall * .995) / (tall * .08), 0, 1); q = np.abs(s.x[at] - cx - .3 * noise(s.y[at] * .3, s.y[at] * 0, seed)) - w * (.25 + .9 * v); s.lay(at, cover(np.maximum(q, foot - tall * .995 - s.y[at]), 1.2 / s.k) * ease(foot - tall * .945, foot - tall * .955, s.y[at]), mix(mix(lin(s.c["green"][1]), lin(s.c["top"][1]), np.clip(.55 - (s.x[at] - cx) * np.sign(-s.c["sun"][0]) / w * .5, 0, 1)), lin(s.c["haze"]), F(far)), near)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; day = i == 1; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); s = Scene(x, y, k, c); sun = c["sun"]
    base = -34 if tall else 8                                                                      # where the slope begins, at the foot of the wood
    # ---- Sky: a cover of snow clouds, paler toward the wood
    v = (y + H) / (base + H); a = mix(mix(lin(c["sky"][0]), lin(c["sky"][1]), ease(0, .62, v)), lin(c["sky"][2]), ease(.50, 1.05, v) * .85); cl = fbm(x * .008 + 3, y * .020, 4, 2) + .4 * fbm(x * .022, y * .05, 3, 3); s.a[:] = a * (1 + (.085 if day else .14) * cl)[..., None]
    if not day:
        e = np.random.RandomState(4)
        for _ in range(26 if tall else 40):
            u, t = e.uniform(-W, W), -H + e.uniform(.0, .62) ** 1 * (base + H); r = e.uniform(.28, .55); at = s.part(u - 2, t - 2, u + 2, t + 2)
            if at is not None: s.a[at] += lin("#DCE8F6") * (np.exp(-((x[at] - u) ** 2 + (y[at] - t) ** 2) / (r * r)) * e.uniform(.12, .42))[..., None]
    # ---- Two ridges with woods on them, lost in the haze
    for j, (lift, far, step_, size) in enumerate(((86, .80, 5.2, 17), (50, .60, 8.0, 25)) if tall else ((52, .80, 5.2, 14), (30, .60, 7.4, 20))):
        ridge = lambda u: base - lift * (.62 + .38 * np.sin(u * .0135 + 1.2 + 2.1 * j)) + 7 * noise(np.asarray(u, F) * .03, np.asarray(u, F) * 0 + j, 7); top = ridge(x); m = cover(top - y, 1.4 / k); snow_ = mix(lin(c["snow"][1]), lin(c["snow"][2]), np.clip(.55 + .5 * fbm(x * .03, y * .07, 3, 8 + j), 0, 1)); s.lay(np.s_[:, :], m, mix(snow_, lin(c["haze"]), F(far) + (1 - F(far)) * .7 * ease(0, 60, y - top)), .12 + .08 * j); e = np.random.RandomState(20 + j); u = -W - 6
        trees = []
        while u < W + 6: trees.append((u, float(ridge(np.array([u]))[0]) + e.uniform(0, 26 if tall else 14), size * e.uniform(.62, 1.15))); u += step_ * e.uniform(.45, 1.1)
        for n, (u, f, z) in enumerate(sorted(trees, key=lambda q: q[1])): s.fir(u, f, z, 300 * j + n, far - .02 * j, .9, .23, .14 + .08 * j)
        fog = ease(-14, 20, y - (base - lift * .30)) * (.55 - .14 * j); s.a = mix(s.a, lin(c["haze"]) * 1.04, fog * s.front * (y < base + 40))
    # ---- The slope: old drifts, soft hollows, and a path somebody walked home on
    rise = base + 7 * np.sin(x * .013 + .6) + 5 * noise(x * .014, x * 0, 31) + .8 * noise(x * .09, x * 0, 32); m = cover(rise - y, 1.4 / k); d = np.maximum(y - rise, 0); z = 1 + d / (150 if tall else 100)
    U, V = x / z ** .8, 52 * np.log1p(d / 26); hs = 5.5 * fbm(U * .012, V * .030, 3, 33) + 2.6 * noise(U * .034 + .5 * noise(U * .02, V * .03, 35), V * .070, 34)
    cx = (52, -20) if tall else (112, 20); way = np.interp(y, [cx[1] - 2, cx[1] + 26, cx[1] + 74, cx[1] + 150, cx[1] + 420], [cx[0] - 5, cx[0] - 16, cx[0] - 56, cx[0] - 30, cx[0] + 74] if tall else [cx[0] - 4, cx[0] - 20, cx[0] - 62, cx[0] - 20, cx[0] + 80]).astype(F); way = blur(way, 30 * k); pw = 1.4 + .040 * d; g = (x - way + .16 * pw * noise(x * .1, y * .16, 36)) / pw; hs = hs - (.9 + .0035 * d) * np.exp(-np.abs(g) ** 2.6) + (.35 + .0012 * d) * (np.exp(-((g - 1.45) / .42) ** 2) + np.exp(-((g + 1.45) / .42) ** 2)) + .30 * np.exp(-g ** 4) * np.exp(-d / 120) * noise(x * .55 / z ** .5, y * .95 / z ** .5, 37)
    lit = relief(blur(hs, .8 * k), k, sun, .85); grains = np.random.RandomState(6).normal(0, 1, x.shape).astype(F); gr = blur(grains, .5 * k); gr /= gr.std(); tone = np.clip(.47 + 1.15 * (lit - 1) + .16 * fbm(x * .010, y * .018, 3, 38) + .12 * np.exp(-d / 26), 0, 1)
    col = mix(mix(lin(c["snow"][0]), lin(c["snow"][1]), ease(0, .56, tone)), lin(c["snow"][2]), ease(.56, 1.25, tone)) * (1 + .022 * gr)[..., None]; col = col * (1 - (.16 if day else .20) * ease(.25, 1, (y - base) / (H - base)))[..., None]; spark = (gr > 3.1) * ease(4, 40, d); col = col + lin(c["top"][1]) * (blur(spark.astype(F), .3 * k) * (.30 if day else .34))[..., None]; col = mix(col, lin(c["haze"]), .55 * np.exp(-d / 16))
    s.lay(np.s_[:, :], m, col, .35); s.near = np.where(m > .5, .30 + .65 * np.clip(d / (H - base), 0, 1), s.near)

    # ---- The cabin
    def cabin(ox, oy, q):
        at = s.part(ox - 60 * q, oy - 60 * q, ox + 60 * q, oy + 30 * q); X, Y = (x[at] - ox) / q, (y[at] - oy) / q; e = 1.3 / (k * q); quad = lambda p: cover(polygon(X, Y, p), e); shade = np.exp(-np.maximum(np.maximum(np.abs(X + 4) - 26, np.abs(Y - 2) - 1.5), 0) / 3); s.a[at] = s.a[at] * (1 - .45 * shade)[..., None]
        s.lay(at, quad([(8, -31), (14, -31), (14, -16), (8, -16)]), mix(lin(c["wood"][0]), lin(c["wood"][1]), np.clip(.6 - (X - 11) * .1 + .3 * noise(X * 1.4, Y * 1.8, 50), 0, 1)) * .8, .4); s.lay(at, cover(np.hypot((X - 11) / 4.2, (Y + 31.6) / 2.0) - 1, .3), lin(c["top"][1]) * (.95 - .10 * (Y + 32))[..., None], .4)
        r = ((Y + 16) % 3.2) / 3.2; logs = np.sqrt(np.clip(1 - (2 * r - 1) ** 2, 0, 1)); wall = mix(lin(c["wood"][0]), lin(c["wood"][1]), np.clip(.15 + .75 * logs * (1.1 - .6 * r) + .16 * noise(X * .5, Y * 3, 51), 0, 1)); s.lay(at, quad([(-20, -15), (20, -15), (20, 2), (-20, 2)]), wall * (.60 + .4 * ease(-15, -8, Y))[..., None], .4)
        s.lay(at, quad([(6, -11), (13, -11), (13, 2), (6, 2)]), lin(c["wood"][0]) * (1.0 + .5 * (np.abs((X % 2.3) - 1.1) < .9))[..., None], .4); win = np.maximum(np.abs(X + 7) - 6, np.abs(Y + 6.5) - 4.2); s.lay(at, cover(win - 1, e), np.broadcast_to(lin(c["wood"][1]) * .9, X.shape + (3,)), .4); s.lay(at, cover(win, e), lin(c["lamp"]) * (1.05 - .25 * np.hypot((X + 6) / 6, (Y + 5.5) / 4.2))[..., None], .4); s.lay(at, cover(np.minimum(np.abs(X + 7), np.abs(Y + 6.5)) - .42, e) * cover(win, e), np.broadcast_to(lin(c["wood"][0]), X.shape + (3,)), .4)
        roof = polygon(X, Y, [(-19, -29), (19, -29), (26, -13.5), (-26, -13.5)]) - 1.5 + .5 * noise(X * .3, Y * .3, 52); s.lay(at, cover(roof - .2 , e), mix(lin(c["top"][0]), lin(c["top"][1]), np.clip(.80 - .035 * (Y + 29) + .012 * X * np.sign(-sun[0]) * -1 + .14 * noise(X * .22, Y * .3, 53) - .9 * ease(-14.5, -11.5, Y), 0, 1)), .4); s.lay(at, cover(polygon(X, Y, [(-22, 1), (22, 1), (25, 5), (-25, 5)]) - 1.2 + .8 * noise(X * .4, Y * .2, 54), 1.2), mix(lin(c["snow"][1]), lin(c["snow"][2]), np.clip(.7 - .12 * Y, 0, 1)), .4)
        gx, gy = ox - 7 * q, oy - 6 * q; s.a += lin(c["lamp"]) * (c["glow"] * (.55 * np.exp(-np.hypot(x - gx, y - gy) / (9 * q)) + .16 * np.exp(-np.hypot(x - gx, (y - gy) * 1.1) / (34 * q))))[..., None]; spill = np.exp(-((x - gx + (y - gy) * .15) / (7 * q + .35 * np.maximum(y - oy, 0))) ** 2) * ease(oy + 1, oy + 5 * q, y) * np.exp(-np.maximum(y - oy, 0) / (22 * q)); s.a += lin(c["lamp"]) * (spill * c["glow"] * .34 * (.8 + .3 * noise(x * .3, y * .5, 55)))[..., None]
        t = np.clip((oy - 34 * q - y) / (62 * q), 0, 1); sm = np.exp(-((x - ox - 11 * q - 16 * q * t ** 1.3 - 4 * q * t * np.sin(t * 9) - 3 * q * noise(x * .06, y * .06, 56)) / (q * (2.0 + 9 * t))) ** 2) * (y < oy - 33 * q) * (1 - t) ** 1.2 * (.65 + .5 * fbm(x * .05, y * .05, 3, 57)); s.a = mix(s.a, lin(c["sky"][2]) * 1.35, np.clip(sm, 0, 1) * (.46 if day else .34))
    behind = ((18, -26, 58), (92, -24, 66), (78, -29, 50), (30, -30, 44)) if tall else ((78, 12, 48), (150, 14, 54), (136, 8, 42), (92, 8, 38), (-40, 10, 44), (-22, 12, 52), (0, 8, 36), (238, 12, 50), (222, 8, 40))
    for n, (u, f, z) in enumerate(sorted(behind, key=lambda q: q[1])): s.fir(u, f, z, 900 + n, .34, .95, .26, .34)
    cabin(*cx, .56 if tall else .54)
    # ---- The firs that stand near
    near = ((-196, 14, 150, .10), (176, 4, 128, .14), (-58, -12, 104, .20), (-148, 22, 176, .03), (148, 26, 140, .05), (-98, 26, 208, .0)) if tall else ((-292, 44, 118, .10), (-196, 34, 100, .14), (284, 40, 112, .08), (-262, 56, 140, .02), (212, 44, 96, .10), (-158, 40, 78, .16), (254, 60, 138, .0))
    for n, (u, f, z, far) in enumerate(near):
        foot = np.exp(-(((x - u - 10 * np.sign(-sun[0]) * -1) / (z * .30)) ** 2 + ((y - f + 2) / (z * .030)) ** 2)); s.a = s.a * (1 - .40 * foot)[..., None]; s.fir(u, f, z, 40 + n, far, 1.0, .29, .62 + .02 * n)
        at = s.part(u - z * .42, f - 9, u + z * .42, f + 8); X = (x[at] - u) / (z * .30); up = f - 1.0 - 4.2 * np.exp(-(X * 1.5) ** 2) + 2.2 * noise(x[at] * .10, x[at] * 0 + n, 60 + n) + 1.0 * noise(x[at] * .34, x[at] * 0 + n, 70 + n); m = cover(up - y[at], .7) * ease(1.25, .75, np.abs(X)) * ease(8, 1, y[at] - f); s.a[at] = mix(s.a[at], mix(lin(c["snow"][1]), lin(c["snow"][2]), np.clip(.62 - .17 * (y[at] - up), 0, 1)), m)
    # ---- A few flakes, only before the wood
    e = np.random.RandomState(9); top = base - (150 if tall else 78)
    for _ in range(110 if tall else 130):
        u, t, r = e.uniform(-W, W), e.uniform(top, base + 40), e.choice([.5, .7, 1.0, 1.5], p=[.4, .3, .22, .08]); at = s.part(u - 5, t - 5, u + 5, t + 5)
        if at is not None: s.a[at] = mix(s.a[at], lin(c["top"][1]), np.exp(-(((x[at] - u) ** 2 + (y[at] - t) ** 2) / (r * r)) ** (1.4 if r < 1 else .9)) * e.uniform(.35, .8) * (.9 if day else .6) * ease(top, top + 30, F(t)))
    a = s.a * (1 - .13 * ease(.6, 1.25, np.hypot(x / W * .85, y / H)))[..., None]
    return np.clip(fine(a, .005), 0, 1), np.clip(s.front, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Quiet Firs", "added": "2026-12-28", "about": "Firs under the first snow, a calm white slope, and one lit window far away.", "tags": ["snow", "winter", "forest", "firs", "cabin", "calm", "blue", "cozy", "day and night"]}, paint, {"tall": 0.246, "wide": 0.2685}, over=1.5, jobs=2, quality=92)
