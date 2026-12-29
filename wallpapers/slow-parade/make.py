"""Three clay snails walk along a hill, the first one carries a lantern. Kneaded as the icons are, tools/styles/clay.py: sky and hills are slabs pressed flat with the thumbs, all else is lumps, balls and rolled strings. By night the lantern burns. Needs numpy. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
import mosaic
import clay
from clay import BLUE, BROWN, DARK, GREEN, LAMP, LIME, M, ORANGE, PINK, PURPLE, RED, SKY, TEAL, WHITE, YELLOW, ball, bake, box, egg, lump, pt, roll, rot, slope, step
from board import *

# ---- the things, each on 108 by 108
def shell(x, y, R, colors, turns=3.1, w=9.5):
    """Strings of several colors rolled up, one after the other, from the outside to the middle."""
    P = [ball(colors[-1], R + w * .3, (x, y), top=12)]; N = int(turns * 24); q = []
    for i in range(N + 1): t = i / N; a = math.radians(100 - 360 * turns * t); r = R * (1 - t) ** .92 + 1.5; q.append((x + r * math.cos(a), y + r * math.sin(a), w * (1 - .45 * t)))
    n = len(colors); k = N // n
    for i, c in enumerate(colors): s = q[i * k:(i + 1) * k + 2 if i < n - 1 else None]; P.append(roll(c, "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b, _ in s), np.mean([v for *_, v in s]), on=1, up=1.2 + i * .8, sink=.3))
    return P


def snail(body, colors, lantern=False):
    P = [roll(BROWN, "M58 20C66 -16 120 -26 126 0", 4.2), roll(DARK, "M126 0V7", 2.6)] if lantern else []
    P += [lump(body, "M-8 97C6 92 20 84 34 80L66 78C78 74 80 58 82 46C84 36 100 34 104 44C108 56 104 78 98 90C94 98 88 100 80 100H0C-8 100 -12 99 -8 97Z", top=13, print=[(88, 80, 7, 20)]), roll(body, "M88 42C86 34 85 28 84 22", 4.4), roll(body, "M97 41C100 34 102 29 105 24", 4.4), *clay._eye(83.6, 19, 5.6), *clay._eye(106, 21, 5.6), roll(DARK, "M93 62C96 65 101 64 103 60", 1.8, sink=.4), ball(PINK if body != PINK else RED, 3.4, (88, 61), top=1.4, sink=.1)]
    P += [dict(q, up=q.get("up", 0) + 5 * (i == 0)) for i, q in enumerate(shell(40, 50, 33, colors))]
    return P + ([lump("#FFD977", "M116 14H136V33H116Z", top=7, lamp=1), lump(RED, "M112 15L119 6H133L140 15Z", top=6, up=2, on=0), lump(RED, box(113, 31, 26, 5.5, 2), top=5, up=2, on=0), roll(RED, "M126 13V32", 2.2, on=1)] if lantern else [])


def daisy(petal=WHITE):
    return [roll(GREEN, "M54 100C52 80 56 62 54 44", 7), lump(GREEN, "M54 88C38 88 30 76 28 66C42 66 52 74 54 88Z", top=5), *[lump(petal, rot(egg(54, 12, 9, 17), 45 * i, 54, 32), top=7) for i in range(8)], ball(YELLOW, 12, (54, 32), top=9, on=0, up=7, prick=[(50, 28, 1.4), (57, 27, 1.4), (54, 34, 1.4), (60, 34, 1.4), (48, 35, 1.4)])]


SHROOM = [lump(WHITE, "M42 50C44 74 40 90 36 102H74C68 88 66 72 68 50Z", top=11), lump(RED, "M4 56C4 22 30 4 55 4S106 22 106 56C90 66 20 66 4 56Z", top=20, up=5, print=[(76, 44, 10, 10)]), *[ball(WHITE, r, (x, y), top=3, on=1, sink=.1) for x, y, r in ((34, 28, 8), (64, 20, 7), (84, 42, 8), (52, 46, 7), (20, 48, 6))]]
SUN_ = [*[roll(ORANGE, "M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*pt(54, 54, 38, a), *pt(54, 54, 52, a)), 8) for a in range(0, 360, 36)], ball(YELLOW, 31, (54, 54), top=18, print=[(60, 60, 12, 30)])]
MOON = [lump("#FFE9A8", "M66 6A50 50 0 1 0 98 80A42 42 0 1 1 66 6Z", top=14, lamp=1, print=[(24, 60, 10, 10)])]
STAR = [lump("#FFE9A8", "M" + "L".join("{:.1f} {:.1f}".format(*pt(54, 54, 50 if i % 2 == 0 else 24, 36 * i - 84)) for i in range(10)) + "Z", top=14, lamp=1)]
RAINBOW = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
BIG, MIDDLE, SMALL = snail("#EBB27A", RAINBOW, True), snail(PINK, [TEAL, SKY, YELLOW, ORANGE, RED]), snail(LIME, [PURPLE, PINK, WHITE, SKY])

# ---- where: what, seed, middle, foot, width of its field; all in units from the left upper corner. px = pixels for a unit
PLACES = {
    "tall": dict(px=10, top=61.8, sun=(SUN_, 11, 24, 79, 20.5), moon=(MOON, 11, 24, 79, 17.5), stars=((10, 72, 3.4), (41, 70, 4.2), (90, 71, 4), (101, 65.5, 2.8), (36, 80, 2.6)), sky=((88, 20, 8, 30), (14, 47, 7, -30)),
                 hills=[("#4F9A66", lambda x: 85 + 3.4 * np.sin(x / 17 + 2.2) - .03 * (x - 20), ((80, 90, 4, 20),), .8), ("#3C7C35", lambda x: 95 - 4.2 * np.sin((x + 8) / 38) + .8 * np.sin(x / 9), ((14, 106, 7, 30), (84, 109, 8, -40)), .42), ("#36722F", lambda x: 158 + 4 * np.sin(x / 30 + 1), ((95, 178, 8, 30),), .22), ("#30682B", lambda x: 200 - 3.5 * np.sin(x / 26 + .5), ((22, 226, 8, 60),), .20)],
                 back=((SHROOM, 4, 95.5, 93.5, 21.5), (daisy(), 5, 8.6, 97, 23)), front=((BIG, 2, 60, 95.5, 48), (MIDDLE, 3, 26.5, 93.6, 20.5), (SMALL, 6, 12.5, 95.2, 12.5))),
    "wide": dict(px=9, top=39.3, sun=(SUN_, 11, 66, 57, 21), moon=(MOON, 11, 66, 57, 18), stars=((26, 47, 3.6), (13, 56, 2.8), (92, 47, 4.4), (176, 45, 4), (206, 52, 3), (226, 46, 4)), sky=((206, 18, 8, 30), (30, 26, 7, -30)),
                 hills=[("#4F9A66", lambda x: 62 + 3.6 * np.sin(x / 26 + 2.2), ((196, 69, 4, 20),), .8), ("#3C7C35", lambda x: 74 - 3.4 * np.sin((x + 8) / 58) + .8 * np.sin(x / 11), ((40, 86, 7, 30), (190, 88, 8, -40)), .42), ("#36722F", lambda x: 106 + 3.6 * np.sin(x / 42 + 1), ((214, 122, 8, 30),), .22), ("#30682B", lambda x: 134 - 3 * np.sin(x / 38 + .5), ((60, 147, 7, 60),), .20)],
                 back=((SHROOM, 4, 188, 75.5, 23), (SHROOM, 9, 205, 77.5, 13), (daisy(), 5, 52, 72.5, 23), (daisy(PINK), 7, 33, 74, 17), (daisy(), 8, 224, 78, 19)), front=((BIG, 2, 136, 74, 48), (MIDDLE, 3, 100.5, 73, 22), (SMALL, 6, 81.5, 72.5, 13.5)))}


class Slab:
    """Wide flat clay: sky and hills."""
    def __init__(s, w, h, U): s.w, s.h, s.U = w, h, U; s.Y, s.X = np.mgrid[0:h, 0:w].astype(np.float32) / U; g = np.random.default_rng(5); s.a, s.b = s.rough(g, 5), s.rough(g, 1.8)

    def soft(s, a, r): return mosaic.soft(a.astype(np.float32), max(1, round(r * s.U / 1.6)))

    def rough(s, g, r):
        # drawn on a coarse net of one tenth of a unit, so that every size gives the same clay
        m, n = math.ceil(s.h / s.U * 10), math.ceil(s.w / s.U * 10); a = g.normal(0, 1, (m, n)).astype(np.float32); f = np.fft.rfftfreq(n)[None] ** 2 + np.fft.fftfreq(m)[:, None] ** 2
        a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r * 6) ** 2 * f), (m, n)).astype(np.float32); a = a / a.std(); return a if a.shape == (s.h, s.w) else np.asarray(Image.fromarray(a).resize((s.w, s.h), Image.BICUBIC))

    def finger(s, x, y, r, a):
        o = np.random.default_rng(int(x * 97 + y * 89)); t = math.radians(a); X, Y = s.X - x, s.Y - y; u, v = X * math.cos(t) + Y * math.sin(t), Y * math.cos(t) - X * math.sin(t); turn = o.choice([-1.28, 0, 1.28])
        q = np.hypot(u * o.uniform(1, 1.5), np.where(v > 0, v * o.uniform(.45, .75), v * 1.05)) / o.uniform(.95, 1.15) + turn * np.arctan2(v, u) / 2 / math.pi + s.a * .5 + s.b * .16; return np.sin(q * 2 * math.pi / 1.28) * step(1.05, .5, np.hypot(u / (r * .78), v / r))

    def thumbs(s, g):
        """Wide shallow dents, a low rim round each."""
        h = np.zeros((s.h, s.w), np.float32); W, H = s.w / s.U, s.h / s.U
        for _ in range(round(46 * W * H / 25300)):
            x, y, a, b, t = g.uniform(0, W), g.uniform(0, H), g.uniform(5, 9), g.uniform(3.6, 5.5), g.uniform(0, math.pi); u, v = (s.X - x) * math.cos(t) + (s.Y - y) * math.sin(t), (s.Y - y) * math.cos(t) - (s.X - x) * math.sin(t); e = np.sqrt((u / a) ** 2 + (v / b) ** 2); h += -.42 * np.exp(-e ** 3) + .13 * np.exp(-((e - 1.2) / .28) ** 2)
        return h

    def lit(s, h, c, g, skin):
        n = slope(s.soft(h + .15 * skin + .010 * s.rough(g, .5) + .022 * s.rough(g, 2.2) + .22 * s.rough(g, 5) + s.thumbs(g), .2)) * s.U; n = np.concatenate([-n, np.ones((s.h, s.w, 1), np.float32)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        e = n @ LAMP; sun = .55 * np.clip(e, 0, 1) + .45 * np.clip((e + .35) / 1.35, 0, 1); sky = .5 + .5 * (-n[..., 1] * .75 + n[..., 2] * .55); half = LAMP + np.array([0, 0, 1.]); half /= np.linalg.norm(half); f = np.clip(n @ half, 0, 1)
        return (clay.lin(c) * (1 + .05 * s.rough(g, 7) + .03 * s.rough(g, 2.4))[..., None] * ((.86 * sun + .36 * sky) * 1.06)[..., None] + (.025 * f ** 9 + .025 * f ** 46)[..., None]).astype(np.float32)


def paint(name, i, over):
    q = PLACES[name]; w, h = SCENE[name]; W, H, U = round(w * over), round(h * over), q["px"] * over; night = i == 3; s = Slab(W, H, U); g = np.random.default_rng(8)
    p = s.lit(s.rough(g, 8) * .35, "#255E91", g, sum(s.finger(*v) for v in q["sky"]) * .30); front, glow, moon = (np.zeros((H, W), np.float32) for _ in range(3)); depth = np.full((H, W), .15, np.float32)

    def put(P, seed, x, y, size, near, into):
        nonlocal p
        size = round(size * U); c, m, a = bake([dict(v) for v in P], seed); a = a * step(0, 5, np.minimum.reduce([clay.XS, clay.YS, 108 - clay.XS, 108 - clay.YS])); lamp = bake([dict(v, color="#FFFFFF" if v.get("lamp") else "#000000", mix=()) for v in P], seed)[0].mean(-1) * m if any(v.get("lamp") for v in P) else np.zeros((M, M), np.float32)
        ys, xs = np.nonzero(m.max(1) > .5)[0], np.nonzero(m.max(0) > .5)[0]; f = size / M; x0, y0 = int(x * U - (xs[0] + xs[-1]) / 2 * f), int(y * U - ys[-1] * f); ax, ay, bx, by = max(0, x0), max(0, y0), min(W, x0 + size), min(H, y0 + size); R = (slice(ay, by), slice(ax, bx))
        fit = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).resize((size, size), Image.LANCZOS))[ay - y0:by - y0, ax - x0:bx - x0]; al = fit(m).clip(0, 1); p[R] = p[R] * (1 - .5 * fit(a).clip(0, 1))[..., None]; p[R] = p[R] * (1 - al)[..., None] + np.stack([fit(c[..., n]) for n in range(3)], -1) * al[..., None]
        for v in (glow, moon): v[R] *= 1 - al
        into[R] += fit(lamp).clip(0, 1); front[R] = np.maximum(front[R], al); depth[R] = np.maximum(depth[R] * (1 - al), near * al + depth[R] * (1 - al))

    def hill(k):
        nonlocal p, front, depth, glow, moon
        c, f, prints, much = q["hills"][k]; r = np.random.default_rng(k); x = s.X[0]; e = f(x) + sum(.45 / n ** .6 * np.sin(x * n / 7 + r.uniform(0, 7)) for n in (1, 2, 3.3, 5.1)); d = s.Y - e[None]; m = np.clip(d * U + .5, 0, 1); t = np.random.default_rng(20 + k)
        p = p * (1 - .42 * (np.clip(1 - np.abs(np.minimum(d, 0)) / 2.2, 0, 1) * (d < 0)) ** 1.6)[..., None]; o = s.lit(5 * np.sqrt(np.clip(1 - (1 - np.clip(d / 5, 0, 1)) ** 2, 0, 1)) + s.rough(t, 8) * (.25 if k else .4), c, t, sum(s.finger(*v) for v in prints) * much)
        p = p * (1 - m[..., None]) + o * m[..., None]; front = np.maximum(front, m); depth = depth * (1 - m) + (.35, .55, .75, .9)[k] * m; glow, moon = glow * (1 - m), moon * (1 - m)

    if night: [put(STAR, 30 + n, *v, .15, moon) for n, v in enumerate(q["stars"])]
    put(*q["moon" if night else "sun"], .2, moon); hill(0)
    for v in q["back"]: put(*v, .5, glow)
    hill(1)
    for v in q["front"]: put(*v, .65, glow)
    hill(2); hill(3)
    if night:
        warm = s.soft(glow, 2) * .5 + s.soft(glow, 6) * 1.5 + s.soft(glow, 13) * 3.4; cool = s.soft(moon, 1.5) * .25 + s.soft(moon, 5) * .22
        warm = warm * step(q["top"] - .5, q["top"] + 10, s.Y)          # the glow stays below the top of the pole, so the clock stands free
        p = p * np.array([.135, .17, .32]) + p * warm[..., None] * np.array([2.6, 1.55, .55]) + warm[..., None] * np.array([.10, .05, .012]) + cool[..., None] * np.array([.11, .10, .085]) + p * cool[..., None] * np.array([.5, .5, .5]) + glow[..., None] * np.array([1.0, .66, .22]) * .9 + moon[..., None] * np.array([.86, .70, .36]) * .8
    return grain(film(np.clip(p, 0, None).astype(F)), .004), front.astype(F), blur(depth.astype(F), 1.2 * U)


if __name__ == "__main__":
    scene(__file__, {"name": "Slow Parade", "about": "Three clay snails walk along a hill, their shells rolled from colored strings; by night the first one's lantern burns.", "added": "2026-12-28", "tags": ["clay", "snails", "lantern", "moon", "day and night"]}, paint, {"tall": .238, "wide": .227}, over=1.25, jobs=2, lights=(1, 3))
