"""Painted wooden blocks put together like a small town, and one real thread laid and sewn beside them. Needs numpy. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from board import *

DAY = dict(ground="#285C9C", fibre="#5E8FC8", red="#F4505F", yellow="#FBC535", sea="#35BDB6", violet="#7350DC", dark="#2A2058", tile=["#1C6C76", "#4A3C9E", "#8A5A24", "#983850"], wood="#C99A66", thread="#FFF0D2", shade="#141A4A", light=1.0)
NIGHT = dict(ground="#17123C", fibre="#251E54", red="#C23C58", yellow="#E0A52E", sea="#1F8A92", violet="#5638B4", dark="#0E0A2A", tile=["#1E4A62", "#33287A", "#57426A", "#4A2552"], wood="#7A5650", thread="#EDE6FF", shade="#04020F", light=.95)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H, W = (390, 180) if tall else (180, 288); L = np.array((-.55, -.83)); floor = 28 if tall else 42
    # ---- The board behind: heavy paper with long fibres
    r = np.random.RandomState(8); a = lin(c["ground"]) * (1 + .035 * fbm(x * .02, y * .02, 3, 1) + .030 * noise(x * .9, y * .9, 2) + .022 * noise(x * 2.2, y * 2.2, 3))[..., None]; fib = np.abs(noise(x * .10 + 3 * noise(x * .02, y * .02, 5), y * .55, 4)); a = mix(a, lin(c["fibre"]), np.clip(1 - fib / .035, 0, 1) * .16); a = a * (1.03 - .07 * np.clip((y + H) / (2 * H), 0, 1))[..., None]; depth = np.full(x.shape, .1, F)

    def frame(l, t, r_, b_, more=26):
        X0, X1 = (max(int((v * k + x.shape[1] / 2)), 0) for v in (l - more, r_ + more)); Y0, Y1 = (max(int((v * k + x.shape[0] / 2)), 0) for v in (t - more, b_ + more)); return np.s_[Y0:Y1, X0:X1]

    def block(shape, at, color, way=0.0, seed=1, high=1.0, calm=1.0, worn=1.0):
        """A piece of wood, sawn, its edge broken, painted, and rubbed bare here and there. shape(x, y) is the distance to its edge."""
        nonlocal a, depth
        q = frame(*at); X, Y = x[q], y[q]
        if not X.size: return
        d = shape(X, Y); sh = np.minimum(shape(X - 2.2 * high, Y - 3.6 * high), 60); far = np.minimum(shape(X - 5 * high, Y - 10 * high), 60); s = np.clip(.5 - sh / (4.2 * high), 0, 1) * .55 + np.clip(.5 - far / (22 * high), 0, 1) ** 1.5 * .42; b = a[q]; b = b * (1 - np.clip(s, 0, 1)[..., None] * (1 - lin(c["shade"]) * (.9 if i == 1 else .5)))
        co, si = math.cos(way), math.sin(way); u, v = X * co + Y * si, -X * si + Y * co; bend = 5 * fbm(u * .010, v * .016, 3, seed); ring_ = np.sin((v + bend) * 1.25 + 4 * noise(u * .006, v * .05, seed + 1)); pore = noise(u * .055, (v + bend) * 1.9, seed + 2); hair = noise(u * .12, (v + bend) * 4.2, seed + 3)
        g = 1 + calm * (.045 * ring_ + .060 * pore + .035 * hair) + .05 * fbm(X * .018, Y * .018, 3, seed + 4); col = lin(c[color] if isinstance(color, str) else c["tile"][color]) * g[..., None]; bare = lin(c["wood"]) * (1 + .16 * ring_ + .16 * pore)[..., None]
        rub = np.clip((noise(X * .09, Y * .09, seed + 5) + .55 * noise(X * .5, Y * .5, seed + 6) - .42) * 3, 0, 1) * np.clip(1 + (d + 1.0) / 1.5, 0, 1) * worn; streak = np.clip((pore - .74) * 5, 0, 1) * .22 * calm; col = mix(col, bare, np.clip(rub * .85 + streak, 0, .85))
        gy, gx = np.gradient(d); n = np.maximum(np.hypot(gx, gy), 1e-6); turn = np.clip(1 + d / 2.3, 0, 1); lit = (gx * L[0] + gy * L[1]) / n; col = col * (1 + turn ** 1.3 * np.where(lit > 0, .40, .46) * lit)[..., None]; col = mix(col, np.ones(3, F), np.exp(-((d + 1.5) / .55) ** 2) * np.clip(lit, 0, 1) * (.34 if i == 1 else .13)); col = col * (1 + .07 * (X * L[0] + Y * L[1] - (at[0] + at[2]) / 2 * L[0] - (at[1] + at[3]) / 2 * L[1]) / max(at[2] - at[0], at[3] - at[1]))[..., None]
        m = cover(d, 1.4 / k); a[q] = mix(b, col, m); depth[q] = np.where(d < 0, .3 + .25 * high, depth[q])

    def yarn(pts, thick=1.75, dash=None):
        """A thread of two plies. dash: how long a stitch and the gap where it runs behind."""
        nonlocal a
        p = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; D, S, A = np.full(x.shape, 99, F), np.zeros(x.shape, F), np.zeros(x.shape, F)
        for (p0, p1, l0) in zip(p, p[1:], l):
            q = frame(min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]), 9); X, Y = x[q], y[q]; e = p1 - p0; n = float(np.hypot(*e))
            if not X.size or n < 1e-6: continue
            t = np.clip(((X - p0[0]) * e[0] + (Y - p0[1]) * e[1]) / n ** 2, 0, 1); s = ((X - p0[0]) * e[1] - (Y - p0[1]) * e[0]) / n; dd = np.hypot(X - p0[0] - e[0] * t, Y - p0[1] - e[1] * t); near = dd < D[q]; D[q] = np.where(near, dd, D[q]); S[q] = np.where(near, s, S[q]); A[q] = np.where(near, l0 + t * n, A[q])
        if dash: on, off = dash; z = l[-1] / round(l[-1] / (on + off)); f = np.mod(A, z) - z / 2; over_ = np.maximum(np.abs(f) - on / 2, 0); D = np.where(D < 90, np.hypot(D, over_ * 1.3), D); hole = np.hypot(S, np.abs(f) - on / 2 - .5)
        near = D < 14; ply = np.sin(6.283 * (A / 3.3 + S / thick * .42)); edge = D - thick * (1 + .07 * ply + .05 * noise(A * .9, S * .8, 71)); s = np.clip(1 - np.maximum(edge, 0) / 5.5, 0, 1) ** 2.2 * near * .34
        if dash: a = a * (1 - np.clip(1.25 - hole / 1.25, 0, 1) * (D < 9) * .75)[..., None]
        a = a * (1 - s[..., None] * (1 - lin(c["shade"]) * .7)); sx_, sy_ = int(1.1 * k), int(1.9 * k); drop = np.zeros_like(D); drop[sy_:, sx_:] = cover(edge, 1.6)[:-sy_, :-sx_]; a = a * (1 - drop * .42)[..., None]
        round_ = np.sqrt(np.clip(1 - (D / (thick * 1.1)) ** 2, 0, 1)); hair = noise(A * 1.4 + S * 3, S * 5, 73); tone = (.50 + .62 * round_) * (1 + .26 * ply + .12 * hair); col = lin(c["thread"]) * tone[..., None] + (.050 if i == 1 else 0) * np.clip(ply, 0, 1)[..., None] * round_[..., None]; a = mix(a, col, cover(edge, 1.3 / k))
        fuzz = np.clip(1 - np.abs(edge - .7 - .7 * noise(A * .55, np.sign(S) * 3, 75)) / .22, 0, 1) * (noise(A * 1.7, S * .4, 76) > .15) * near; a = mix(a, lin(c["thread"]), fuzz * (.30 if i == 1 else .10))

    pie = lambda cx, cy, rr, sx, sy: (lambda X, Y: np.maximum(np.maximum(np.hypot(X - cx, Y - cy) - rr, -(X - cx) * sx), -(Y - cy) * sy))        # a quarter, its corner at cx, cy
    disc_ = lambda cx, cy, rr: (lambda X, Y: np.hypot(X - cx, Y - cy) - rr); rect = lambda cx, cy, e, f, q=1.6: (lambda X, Y: rounded(X - cx, Y - cy, e, f, q))
    arch = lambda cx, foot, e, f, hole: (lambda X, Y: np.maximum(rounded(X - cx, Y - foot + f, e, f, 1.6), -np.minimum(np.hypot(X - cx, Y - foot + hole * .9) - hole, np.maximum(np.abs(X - cx) - hole, foot - hole * .9 - Y))))
    # ---- Below: four large pale boards, calm, where icons stand
    T = W if tall else W * 2 / 4; n = 2 if tall else 4; gap = .9
    for row in range(3 if tall else 2):
        for q in range(n):
            t = T if tall else T * .84; cx, cy = -W + T * (q + .5), floor + t * (row + .5); e, f = T / 2 - gap, t / 2 - gap; kind = ((0, 1), (3, 0), (1, 3))[row][q] if tall else (q + 2 * row) % 4; at = (cx - e, cy - f, cx + e, cy + f); block(rect(cx, cy, e, f, 2.4), at, kind, (0, 1.571)[(q + row) % 2], 100 + 10 * row + q, .55, .55, .45)
            if (q + row) % 2 == 1: sx = 1 if q % 2 else -1; m = min(e, f) * 2 - 20; block(pie(cx - sx * (e - 1) if tall else cx - sx * (e - 1), cy + f - 1, m, sx, -1), at, 2 if tall and row != 1 else 1 if tall else (kind + 3) % 4, (1.571, 0)[(q + row) % 2], 140 + 10 * row + q, .38, .5, .35)
    # ---- Above: a small town of blocks that stand on the boards
    g = floor
    def town(o):
        s = 1.0 if tall else .80; X = lambda u: o + u * s; Yy = lambda v: g - v * s; at = lambda l, t, r_, b_: (X(l), Yy(t), X(r_), Yy(b_))
        block(pie(X(-180), Yy(0), 88 * s, 1, -1), at(-180, 88, -92, 0), "red", .8, 11)
        block(rect(X(8), Yy(66), 13 * s, 66 * s), at(-5, 132, 21, 0), "sea", 1.571, 12); block(lambda A, B: np.maximum(np.hypot(A - X(8), B - Yy(132)) - 13 * s, B - Yy(132)), at(-5, 145, 21, 132), "yellow", 0, 13)
        block(arch(X(-48), Yy(0), 42 * s, 31 * s, 23 * s), at(-90, 62, -6, 0), "violet", 0, 14); block(disc_(X(-48), Yy(62 + 33), 33 * s), at(-81, 128, -15, 62), "yellow", .5, 15); block(pie(X(-48), Yy(95), 33 * s, 1, 1), at(-48, 95, -15, 62), "red", 1.571, 16, .5)
        block(pie(X(112), Yy(0), 90 * s, -1, -1), at(22, 90, 112, 0), "yellow", 0, 17); block(pie(X(112), Yy(0), 52 * s, -1, -1), at(60, 52, 112, 0), "violet", .4, 18, .6)
        block(rect(X(146), Yy(26), 33 * s, 26 * s), at(113, 52, 179, 0), "red", 0, 19); block(disc_(X(146), Yy(26), 13 * s), at(133, 39, 159, 13), "dark", .3, 20, .4); block(lambda A, B: np.maximum(polygon(A, B, [(X(113), Yy(53)), (X(179), Yy(53)), (X(146), Yy(98))]), -999), at(113, 98, 179, 53), "sea", 1.571, 21)
    town(0 if tall else -138)
    if not tall:
        s = .80; o = -138 + 180 * s; X = lambda u: o + u * s; Yy = lambda v: g - v * s
        block(arch(X(43), Yy(0), 42 * s, 36 * s, 24 * s), (X(1), Yy(72), X(85), Yy(0)), "sea", 0, 31); block(rect(X(43), Yy(84), 26 * s, 12 * s), (X(17), Yy(96), X(69), Yy(72)), "red", 0, 32); block(pie(X(210), Yy(0), 96 * s, -1, -1), (X(114), Yy(96), X(210), Yy(0)), "violet", .8, 33); block(rect(X(100), Yy(50), 13 * s, 50 * s), (X(87), Yy(100), X(113), Yy(0)), "yellow", 1.571, 34); block(disc_(X(100), Yy(113), 13 * s), (X(87), Yy(126), X(113), Yy(100)), "dark", 0, 35)
        block(pie(X(213), Yy(0), 84 * s, 1, -1), (X(213), Yy(84), X(297), Yy(0)), "red", .8, 36); block(rect(X(322), Yy(34), 22 * s, 34 * s), (X(300), Yy(68), X(344), Yy(0)), "yellow", 1.571, 37); block(disc_(X(322), Yy(88), 20 * s), (X(302), Yy(108), X(342), Yy(68)), "sea", .4, 38)
    # ---- One thread: it comes in from the left, goes round the disc, over the roofs, and ends sewn into the board
    s = 1.0 if tall else .80; o = 0 if tall else -138; X = lambda u: o + u * s; Yy = lambda v: g - v * s
    loop = [(X(-42 + 36 * math.cos(e)), Yy(101 + 36 * math.sin(e))) for e in np.linspace(math.radians(215), math.radians(215 - 395), 38)]; lead = curve([(X(-215 if tall else -260), Yy(104)), (X(-160), Yy(112)), (X(-118), Yy(94)), (X(-92), Yy(80)), loop[0]], n=9); yarn(lead + loop[1:])
    tail = [loop[-1], (X(-58), Yy(150)), (X(0), Yy(163)), (X(40), Yy(128)), (X(76), Yy(108)), (X(112), Yy(122)), (X(150), Yy(118)), (X(196), Yy(136))] + ([] if tall else [(X(240), Yy(122)), (X(300), Yy(134)), (X(360), Yy(116)), (X(430), Yy(126)), (X(560), Yy(140))]); yarn(curve(tail, n=9), 1.75, (8.5, 5.5))
    return np.clip(grain(a * c["light"], .005), 0, 1), np.zeros(x.shape, F), depth


if __name__ == "__main__":
    scene(__file__, {"name": "Blocks and Thread", "added": "2026-12-28", "about": "Painted wooden blocks stand like a small town, with one thread laid and sewn around them.", "tags": ["wood", "blocks", "thread", "toys", "shapes", "colorful", "day and night"]}, paint, {"tall": (390 - 137) / 780, "wide": (180 - 118) / 360}, over=1.5, jobs=2, lights=(1, 3))
