"""A watchtower on green hills, painted with a broad brush and a thick dark line. Needs numpy and Pillow. Then run tools/build.py. The place is invented."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from board import *
from render import SCENE

DAY = dict(sky=["#17559E", "#1F6CB2", "#6CB6E2", "#F6EBCB"], cloud=["#FFFFFF", "#DCEBF7", "#A9C3E4"], rock=["#B9B2E2", "#7F78BE"], snow=["#FFFFFF", "#C9D3F2"], hill=[("#C3E07C", "#7FB95A"), ("#4A8A38", "#286832"), ("#438F3F", "#28663A"), ("#357C3B", "#1E5636")],
           stone=["#DCD6CB", "#8D8AA0"], roof=["#F0705A", "#A8323E"], wall=["#FBEBC8", "#CDA988"], wood="#8A5636", path=["#B08A50", "#7A5A34"], pine=["#4FA06A", "#1F5F54"], flag="#FFC53A", win="#5A4B78", ink="#231A33", glow=0, sun=(-.62, -.78))
NIGHT = dict(sky=["#0D1236", "#172056", "#2A3A7C", "#4A5C9E"], cloud=["#6777B4", "#465594", "#2F3B74"], rock=["#4A5596", "#2A3168"], snow=["#A9B6E6", "#5765A6"], hill=[("#3F7480", "#28535F"), ("#2F6470", "#1E4654"), ("#255361", "#193C4B"), ("#1E4553", "#153342")],
             stone=["#8C93BC", "#3F4573"], roof=["#A94A63", "#572645"], wall=["#9A93B4", "#514D7C"], wood="#4A3448", path=["#6F7E98", "#45597A"], pine=["#2B6068", "#12323F"], flag="#E0A63C", win="#FFD574", ink="#090B1E", glow=1, sun=(-.62, -.78))


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; b = Board(name, over); x, y, k = b.x, b.y, b.k; tall = name == "tall"; H, W = (390, 180) if tall else (180, 288); z = 1.0 if tall else .82; r = b.r; horizon = 22 if tall else 18
    # ---- Sky
    t = np.clip((y + H) / (horizon + H) + .025 * fbm(x * .010, y * .03, 3, 1), 0, 1); q = (0, .53, .80, 1)
    b.a = np.stack([np.interp(t, q, [float(lin(v)[j]) for v in c["sky"]]) for j in range(3)], -1).astype(F); sky = np.ones(x.shape, F)
    b.brush(sky, 5200, 46, 7, 0, .010, .8)
    if i == 3:
        mx, my, mr = (-96, -92, 17) if tall else (-170, -92, 15); m = cover(np.hypot(x - mx, y - my) - mr, 1.5 / k); b.a = b.a + (lin("#8FA0E8") * .5) * (np.exp(-np.maximum(np.hypot(x - mx, y - my) - mr, 0) / 24) * .5)[..., None]
        crater = .82 + .18 * np.clip(noise(x * .16, y * .16, 5) + .6, 0, 1); b.lay(m, lin("#FFEFC2") * crater[..., None]); b.ink(c["ink"], [curve([(mx + mr * math.cos(e), my + mr * math.sin(e)) for e in np.linspace(0, 6.28, 14)[:-1]], True) + [(mx + mr, my)]], .8)
        for _ in range(46 if tall else 60): u, v = r.uniform(-W, W), r.uniform(-H + 150 if tall else -H + 80, -30); e = r.uniform(.35, .8); b.lay(np.exp(-((x - u) ** 2 + (y - v) ** 2) / e ** 2) * .8, lin("#F4F1FF")) if abs(u - mx) > 26 else None

    def cloud(cx, cy, q, seed):
        """Heaped balls, round on top, flat below."""
        g = np.random.RandomState(seed); n = 9; row = [(cx + q * (e - .5) * 92, cy - q * (10 * math.sin(e * math.pi) ** .8 + g.uniform(0, 5)), q * (7 + 13 * math.sin(e * math.pi) + g.uniform(-2, 3))) for e in np.linspace(.04, .96, n)]
        row += [(cx + q * g.uniform(-22, 22), cy - q * g.uniform(18, 27), q * g.uniform(11, 16)) for _ in range(3)]; d = np.full(x.shape, 99, F); lift = np.zeros(x.shape, F)
        for u, v, e in row: dd = np.hypot(x - u, (y - v)) - e; lift = np.maximum(lift, np.sqrt(np.clip(1 - ((x - u) ** 2 + (y - v) ** 2) / e ** 2, 0, 1)) * np.clip(.55 - ((x - u) * -c["sun"][0] * .6 + (y - v) * .8) / e * .55, 0, 1)); d = np.minimum(d, dd)
        d = np.maximum(d, y - cy - q * 4 - 1.4 * np.sin(x * .16 + seed)); m = cover(d, 1.4 / k); tone = np.clip(lift * 1.25 + .15 - np.clip((y - cy + q * 6) / (q * 16), 0, .5), 0, 1); col = np.where((tone > .5)[..., None], two(c["cloud"][:2], tone * 2 - 1), two(c["cloud"][1:], tone * 2))
        b.lay(cover(d - .7, 1.4 / k) * .55, lin(c["cloud"][2]) * .62); b.lay(m, col); b.brush(m, int(900 * q * q), 9 * q, 3.2 * q, -.3, .012, .8)
    for v in (((-104, -36, 1.0, 3), (36, -66, .62, 11), (160, -28, .9, 6)) if tall else ((-196, -30, .95, 3), (-54, -62, .62, 11), (62, -34, .8, 6), (258, -44, .9, 9))): cloud(*v)
    # ---- Mountains: a bright side, a dark side, snow
    for far, peaks in ((.45, [(-150, -44), (-78, -26), (-8, -52), (64, -24), (128, -40), (190, -22), (-222, -20), (250, -46), (300, -20), (-290, -40)]), (0.12, [(-176, -4), (-116, -26), (-46, -6), (28, -24), (96, -2), (160, -14), (222, -20), (-240, -22), (284, -6), (-300, 0)])):
        tops = np.stack([v * z + .74 * np.abs(x - u) + 0 for u, v in peaks]) + (3.2 * noise(x * .11, y * .02, 20) + 1.6 * noise(x * .33, y * .05, 21)); who = tops.argmin(0); top = tops.min(0); px = np.array([u for u, _ in peaks], F)[who]; py = np.array([v * z for _, v in peaks], F)[who]; deep = y - py
        side = x - px + (.34 * np.maximum(deep, 0)) * noise(deep * .10, px * .7, 22) * 1.1 + 2 * noise(x * .2, y * .2, 23); lit = np.clip(.5 - side / 2.2, 0, 1); ribs = .16 * noise(x * .16 + y * .10, y * .045, 24); m = cover(top - y, 1.4 / k)
        col = two(c["rock"], lit * .85 + .08 + ribs); snow = cover(deep - 15 - 6 * noise(x * .3, y * .1, 25) - 5 * np.abs(np.sin(x * .55)), 1.2); col = mix(col, two(c["snow"], lit * .9 + .05), snow); col = mix(col, lin(c["sky"][3 if i == 1 else 2]), np.clip(far + (y - horizon + 30) / 70, far, .9))
        b.lay(m, col); b.brush(m, 1500 if tall else 2200, 10, 2.6, lambda u, v: np.where(lit[v, u] > .5, 2.2, .9), .02, .75); b.lay(cover(np.abs(top - y) - .55, 1 / k) * (.75 - far), lin(c["rock"][1]) * .4)

    # ---- Hills
    def crest(j, u):
        if tall: return (16 - 13 * math.exp(1) ** (-((u - 96) / 70) ** 2) - 5 * np.sin(u * .021 + 1), 48 - 15 * np.sin(u * .0145 + 3.6) - 4 * np.sin(u * .037), 104 + 17 * np.sin(u * .0125 + 1.0), 206 - 18 * np.sin(u * .0115 + .8))[j]
        return (14 - 12 * math.exp(1) ** (-((u - 150) / 80) ** 2) - 5 * np.sin(u * .018 + 1), 40 - 12 * np.sin(u * .0125 + 3.4) - 3 * np.sin(u * .031), 78 + 11 * np.sin(u * .0105 + .6), 128 - 10 * np.sin(u * .0105 + .4))[j]

    def hill(j):
        top = crest(j, x); d = y - top; m = cover(-d, 1.4 / k); band = fbm(x * .012 + .3 * j, d * .035, 3, 30 + j); tone = np.clip(1.0 - d / (46 + 22 * j) + .30 * band, 0, 1) ** 1.2; b.lay(m, two(c["hill"][j], tone)); calm = j > 1; way = lambda u, v: -1.45 + .35 * np.sin(x[v, u] * .02 + j)
        b.brush(m * cover(d - 90 - 60 * j, 30), (5200, 8200, 5000, 4200)[j], (5, 6.5, 11, 15)[j], (1.3, 1.7, 3.4, 5)[j], way, (.040, .042, .018, .012)[j], .8); edge = [(u, crest(j, u)) for u in np.arange(-W - 6, W + 7, 3.0)]; b.ink(c["ink"] if j < 2 else c["hill"][j][1], [edge], (.9, 1.1, .8, .7)[j], (.95, .95, .55, .4)[j])
        if calm: return
        def tufts(g, seed, off):                                    # grass standing over the edge
            e = np.random.RandomState(seed)
            for _ in range(int(W * (.9, 1.1)[j])):
                u = e.uniform(-W, W); v = crest(j, u) + e.uniform(-.5, (10, 26)[j]); l = e.uniform(2.6, 6.2) * (.8, 1.1)[j]
                for w in (-.55, 0, .5): p = b.at([(u + w * 1.2 - .5 - off, v + off), (u + w * l * .8, v - l * (1 if w == 0 else .8)), (u + w * 1.2 + .5 + off, v + off)]); g.polygon([(p0 * 2, p1 * 2) for p0, p1 in p], fill=255)
        b.lay(b.drawn(lambda g, *_: tufts(g, 60 + j, .45)) * .55, lin(c["hill"][j][1]) * .45); b.lay(b.drawn(lambda g, *_: tufts(g, 60 + j, 0)), two(c["hill"][j], np.clip(tone + .35, 0, 1)) * 1.04)

    def cast(cx, cy, rx, ry, much=.45): b.lay(np.clip(1.25 - np.hypot((x - cx) / rx, (y - cy) / ry), 0, 1) ** .8 * much, lin(c["ink"]) * .9 + lin(c["hill"][0][1]) * .10)

    def pine(cx, cy, q):
        cast(cx + 5 * q, cy + .5, 11 * q, 2.6 * q); trunk = [(cx - 1.4 * q, cy - 5 * q), (cx + 1.4 * q, cy - 5 * q), (cx + 1.6 * q, cy + 1), (cx - 1.6 * q, cy + 1)]; b.lay(b.shape(trunk), lin(c["wood"])); b.ink(c["ink"], [trunk + trunk[:1]], .8)
        for e in range(4):
            w, v = (10.5 - 2.1 * e) * q, cy - (4 + 7.2 * e) * q; p = [(cx, v - 12.5 * q), (cx + w * .5, v - 5 * q), (cx + w, v), (cx + w * .52, v - .9 * q), (cx + w * .3, v + 1.5 * q), (cx, v), (cx - w * .32, v + 1.5 * q), (cx - w * .55, v - .8 * q), (cx - w, v), (cx - w * .5, v - 5 * q)]; m = b.shape(p); tone = .62 - (x - cx) / w * .55 - (y - v + 5 * q) / (14 * q) * .55 + .22 * noise(x * .8, y * .8, 70 + e); b.lay(m, two(c["pine"], tone)); b.ink(c["ink"], [p + p[:1]], .85)

    def tiles(u, v, rows, cols, seed):
        """Rounded roof tiles that lie over each other: how light each spot is."""
        n = np.floor(v * rows); p = u * cols + .5 * (n % 2); f = p - np.floor(p) - .5; t = v * rows + .42 * (1 - np.sqrt(np.clip(1 - (f * 1.9) ** 2, 0, 1))) - .20; n = np.floor(t); g = t - n; ident = noise(np.floor(p) * 3.7 + n * 1.3, n * 5.1, seed); return .80 - .50 * g ** 1.6 + .26 * ident - .45 * np.clip(1 - g / .13, 0, 1) - .18 * np.clip((np.abs(f) - .42) / .08, 0, 1)

    def stones(u, v, long, high, seed):
        n = np.floor(v / high); p = u / long + .5 * (n % 2) + .16 * noise(n * 3.3, u * 0, seed + 3); m = np.floor(p); d = np.minimum(np.minimum(p - m, m + 1 - p) * long, np.minimum(v / high - n, n + 1 - v / high) * high); swell = np.clip(d / 1.3, 0, 1); shine = np.clip(1 - (v / high - n) * 2.4, 0, 1) * np.clip(d / .5, 0, 1); return .55 + .30 * noise(m * 5.3, n * 4.7, seed) + .14 * noise(u * .9, v * .9, seed + 1) - .50 * (1 - swell) ** 1.5 + .12 * shine

    def tower(cx, cy, q):
        X, Y = (x - cx) / q, (y - cy) / q; T = lambda p: [(cx + u * q, cy + v * q) for u, v in p]; arcd = lambda hw, v, sag, a=-1, e=1: [(hw * u, v + sag * math.sqrt(max(0, 1 - u * u))) for u in np.linspace(a, e, 25)]
        cast(cx + 26 * q, cy + 3, 46 * q, 6 * q, .5); round_ = lambda hw: np.arcsin(np.clip(X / hw, -.999, .999)); shade = lambda hw: .16 + .92 * np.clip(np.cos(round_(hw) + .75), 0, 1)
        body = T([(-17, -62), (17, -62)] + arcd(20, 0, 4)[::-1]); hw = 17 + 3 * np.clip((Y + 62) / 62, 0, 1); m = b.shape(body); sag = 4 * np.sqrt(np.clip(1 - (X / hw) ** 2, 0, 1)); b.lay(m, two(c["stone"], (stones(round_(hw) * 17, Y - sag + 200, 9.5, 6.2, 80) + .25) * shade(hw))); under = np.clip(1 - (Y - sag * 1.1 + 62) / 9, 0, 1) * m; b.lay(under * .55, lin(c["ink"])); moss = m * np.clip((Y + 10 + 9 * noise(X * .3, Y * .1, 88)) / 10, 0, 1); b.lay(moss * .6, two(c["hill"][1], shade(hw) + .2 * noise(x * .8, y * .8, 89))); b.ink(c["ink"], [body + body[:1]], 1.25)
        arch = lambda u, v, w, h: T([(u - w, v), (u - w, v - h)] + [(u - w * math.cos(e), v - h - w * math.sin(e)) for e in np.linspace(0, math.pi, 12)] + [(u + w, v)])
        for u, v, w, h, col in ((-2, 3.6, 5.2, 9, c["wood"]), (4, -31, 3, 5, c["win"]), (-7, -47, 2.4, 4, c["win"])):
            rim = arch(u, v + (.0 if h == 9 else 1.4), w + 1.9, h); b.lay(b.shape(rim), two(c["stone"], .95 * shade(20) + .2 + .2 * np.sin(np.arctan2(Y - v + h, X - u) * 9))); b.ink(c["ink"], [rim + rim[:1]], .8); p = arch(u, v, w, h); m = b.shape(p); fill = lin(col) * (np.where(np.abs(((X - u) % 2.6) - 1.3) > 1.1, .55, 1)[..., None] if h == 9 else (1.1 - .5 * np.clip((Y - v + h) / h, 0, 1) * (1 - c["glow"]))[..., None]); b.lay(m, fill); b.ink(c["ink"], [p + p[:1]] + ([T([(u, v), (u, v - h - w)])] if h != 9 else []), .75)
            if c["glow"] and h != 9: b.a = b.a + lin("#FFB84A") * (.55 * np.exp(-(((X - u) / 7) ** 2 + ((Y - v + h / 2) / 8) ** 2)))[..., None]
        ring_ = T([(-22, -76), (22, -76)] + arcd(22, -64, 4.6)[::-1]); m = b.shape(ring_); sag = 4.6 * np.sqrt(np.clip(1 - (X / 22) ** 2, 0, 1)); b.lay(m, two(c["stone"], (stones(round_(22) * 22, Y - sag + 200, 8, 6, 84) + .32) * shade(22))); b.ink(c["ink"], [ring_ + ring_[:1]], 1.2)
        for u in (-19.6, -10.4, 0, 10.4, 19.6): w = 3.6 * math.sqrt(max(.35, 1 - (u / 26) ** 2)); s = 4.6 * math.sqrt(max(0, 1 - (u / 22) ** 2)); p = T([(u - w, -82 + s), (u + w, -82 + s), (u + w, -74 + s), (u - w, -74 + s)]); b.lay(b.shape(p), two(c["stone"], .98 * shade(22) + .14 - .06 * (Y + 82 - s) / 8 + .12 * noise(X, Y, 85))); b.ink(c["ink"], [p + p[:1]], .95)
        post = T([(-14, -92), (14, -92), (14, -80), (-14, -80)]); b.lay(b.shape(post), lin(c["win"]) * (.55 if not c["glow"] else .8)); [b.ink(c["ink"], [T([(u, -92), (u, -80)])], 1.3) for u in (-13, -4.5, 4.5, 13)]
        cone = T([(0, -128)] + [(u, v) for u, v in ((5, -118), (12, -107), (20, -97), (27, -90))] + arcd(27, -90, 5.4)[::-1][1:-1] + [(-27, -90), (-20, -97), (-12, -107), (-5, -118)]); m = b.shape(cone); wide_ = np.maximum(27 * np.clip((Y + 128) / 38, 0, 1) ** 1.12, .5); a = np.arcsin(np.clip(X / wide_, -.999, .999)); V = np.clip((Y + 128 - 5 * np.sqrt(np.clip(1 - (X / wide_) ** 2, 0, 1)) * np.clip((Y + 128) / 38, 0, 1)) / 38, 0, 1); b.lay(m, two(c["roof"], tiles(a / math.pi, V, 8, 11, 90) * (.30 + .95 * np.clip(np.cos(a + .75), 0, 1)))); b.ink(c["ink"], [cone + cone[:1]], 1.3)
        flag = T(curve([(0.6, -147), (7, -149), (13, -145), (20, -147)]) + curve([(20, -147), (17, -142), (20, -137.5)]) + curve([(20, -137.5), (13, -136), (7, -139.6), (.6, -138)])); b.lay(b.shape(flag), lin(c["flag"]) * (1 - .28 * np.sin((X - 3) * .48))[..., None]); b.ink(c["ink"], [flag + flag[:1]], .9); b.ink(c["ink"], [T([(0, -127), (0, -149)])], 1.1)

    def house(cx, cy, q):
        X, Y = (x - cx) / q, (y - cy) / q; T = lambda p: [(cx + u * q, cy + v * q) for u, v in p]; shut = lambda p: p + p[:1]; cast(cx + 14 * q, cy + 2, 40 * q, 5 * q, .45)
        chim = T([(10, -44), (17, -44), (17, -26), (10, -26)]); b.lay(b.shape(chim), two(c["stone"], stones(X, Y + 200, 5, 3.6, 95) + .15 - .3 * (X - 13) / 4)); b.ink(c["ink"], [shut(chim)], 1)
        wall = T([(-24, -20), (24, -20), (24, 2), (-24, 2)]); m = b.shape(wall); b.lay(m, two(c["wall"], .85 - .012 * X + .14 * fbm(X * .2, Y * .2, 3, 96) - .8 * np.clip(1 - (Y + 20) / 6, 0, 1))); foot = m * cover(-(Y + 3.5), .3); b.lay(foot, two(c["stone"], stones(X, Y + 200, 6, 3, 97))); b.ink(c["ink"], [shut(wall)], 1.15)
        for p in ([(-24, -20), (-20.6, -20), (-20.6, 2), (-24, 2)], [(20.6, -20), (24, -20), (24, 2), (20.6, 2)], [(-3, -20), (0, -20), (0, -3.5), (-3, -3.5)]): p = T(p); b.lay(b.shape(p), lin(c["wood"]) * (1 + .25 * noise(X * 2.5, Y * .2, 98))[..., None]); b.ink(c["ink"], [shut(p)], .7)
        for u, v, w, h, col in ((-12, 2, 4.4, 14, c["wood"]), (10, -5.4, 5, 8.6, c["win"])):
            p = T([(u - w, v), (u - w, v - h), (u + w, v - h), (u + w, v)]); b.lay(b.shape(p), lin(col) * (1.1 if col == c["win"] else 1)); b.ink(c["ink"], [shut(p)] + ([T([(u, v), (u, v - h)]), T([(u - w, v - h / 2), (u + w, v - h / 2)])] if h < 10 else [T([(u, v), (u, v - h)])]), .8)
            if c["glow"] and h < 10: b.a = b.a + lin("#FFB84A") * (.5 * np.exp(-(((X - u) / 9) ** 2 + ((Y - v + h / 2) / 8) ** 2)))[..., None]
        roof = T([(-22, -40), (20, -40), (30, -17), (-30, -17)]); m = b.shape(roof); V = np.clip((Y + 40) / 23, 0, 1); U = (X + 1) / (21 + 9 * V); b.lay(m, two(c["roof"], tiles(U * .5, V, 6, 13, 99) * (1.04 - .24 * U))); b.ink(c["ink"], [shut(roof)], 1.25)

    hill(0)
    for u, q in (((-166, .8), (-148, 1.0), (-128, .85), (-34, .62), (-20, .74), (160, .9), (176, 1.1)) if tall else ((-272, .8), (-250, 1.0), (-228, .8), (-120, .6), (-104, .74), (8, .6), (246, .9), (264, 1.1))): pine(u, crest(0, u) + 4, q)
    tx, hx, q = (100, 32, .87) if tall else (170, 94, .70); tower(tx, crest(0, tx) + 7, q); house(hx, crest(0, hx) + 8, q * .84)

    # ---- The path, from the door down over the next hill
    def path(j, pts, wide, narrow):
        p = np.array(curve(pts)); n = np.gradient(p, axis=0); n = np.c_[-n[:, 1], n[:, 0]] / np.hypot(*n.T)[:, None]; w = np.linspace(narrow, wide, len(p))[:, None] * np.array([1, 1]); m = b.shape([tuple(v) for v in p + n * w] + [tuple(v) for v in (p - n * w)[::-1]]) * cover(crest(j, x) - y, 1); b.lay(m, two(c["path"], .62 + .42 * fbm(x * .09, y * .22, 3, 50 + j))); b.brush(m, 500, 6, 1.6, .1, .035, .7); rim = [[tuple(v) for v in p + n * w], [tuple(v) for v in p - n * w]]; b.lay(b.lines(rim, .75) * cover(crest(j, x) - y, 1) * .75, lin(c["hill"][j][1]) * .4)
    g0 = crest(0, tx) + 11; path(0, [(tx - 2, g0), (tx - 6, g0 + 6), (tx - 20, g0 + 13), (tx - 33, g0 + 22), (tx - 34, g0 + 36), (tx - 22, g0 + 56)], 8, 3.4); hill(1)
    if tall: path(1, [(86, 44), (56, 60), (18, 71), (-18, 84), (-40, 104), (-44, 126), (-30, 156)], 15, 6)
    else: path(1, [(150, 34), (118, 47), (78, 55), (40, 64), (16, 78), (10, 94), (20, 116)], 12, 5)

    def rock(cx, cy, q, seed):
        e = np.random.RandomState(seed); p = curve([(cx + q * e.uniform(.85, 1.1) * 10 * math.cos(a), cy - 4 * q + q * e.uniform(.85, 1.1) * (6.5 if math.sin(a) < 0 else 3.5) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], True, 5); cast(cx + 4 * q, cy, 14 * q, 3.2 * q, .5); m = b.shape(p); b.lay(m, two(c["stone"], .52 - (x - cx) / (20 * q) - (y - cy + 5 * q) / (12 * q) * .8 + .28 * noise(x * .35, y * .35, seed) + .12 * noise(x, y, seed + 1))); b.lay(m * cover(y - cy + 8.2 * q + 1.5 * noise(x * .5, y * .5, seed + 2), 1.2), two(c["hill"][1], .8 + .3 * noise(x, y, seed))); b.ink(c["ink"], [p + p[:1]], 1.1)
    for v in (((-150, 62, 1.0, 1), (-134, 66, .55, 2), (146, 66, .8, 3)) if tall else ((-232, 50, 1.0, 1), (-214, 54, .55, 2), (-20, 44, .6, 4), (238, 56, .8, 3))): rock(*v)
    for u, q in (((-172, 1.25), (166, 1.2)) if tall else ((-274, 1.2), (276, 1.2))): pine(u, crest(1, u) + 8, q)
    hill(2); hill(3)
    if i == 3: b.a *= (1 - .10 * np.clip((y - 60) / (H - 60), 0, 1))[..., None]
    b.a = grain(b.a * (1 + .030 * fbm(x * .7, y * .7, 2, 7))[..., None], .006); near = np.clip((y - horizon) / (H - horizon), 0, 1)
    return np.clip(b.a, 0, 1), np.zeros(x.shape, F), np.where(y > crest(0, x), .30 + .70 * near, .08)


if __name__ == "__main__":
    scene(__file__, {"name": "Hilltop Watch", "added": "2026-12-28", "about": "A watchtower and a small house on green hills, painted with a thick dark line.", "tags": ["painted", "tower", "hills", "adventure", "mountains", "path", "day and night"]}, paint, {"tall": (390 - 124) / 780, "wide": (180 - 88) / 360}, over=1.5, jobs=2, lights=(1, 3))
