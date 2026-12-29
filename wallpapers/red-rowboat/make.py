"""Red Rowboat: a river at first light and by night, painted in the hand of the Watercolor icons (tools/styles/washes.py). The paint itself is in wet.py; light is paper left bare.
  python3 -W ignore wallpapers/red-rowboat/make.py <folder for the pictures> [tall] [wide] [size, 1 is full]
The peaks it prints belong in wallpaper.json."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
from wet import *

SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}
pt = lambda *q: np.array(q, float).reshape(-1, 2)
VIEW = dict(
    tall=dict(seed=3, shore=838, light=690, moon=(748, 742, 37), jetty=(452, 912, 1.), boat=(640, 938, 1.06), trees=330, icons=1330,
        hills=[pt(-60, 764, 60, 742, 170, 704, 262, 690, 360, 712, 470, 752, 590, 768, 700, 790, 820, 792, 940, 762, 1040, 742, 1142, 750), pt(-60, 806, 60, 792, 180, 790, 300, 764, 420, 770, 520, 796, 640, 812, 760, 806, 880, 772, 970, 752, 1060, 762, 1142, 780)],
        laps=[([(-40, 210), (180, 180), (420, 236), (640, 190), (860, 226), (1130, 160)], .30, 240, (760, 1200)), ([(-40, 520), (300, 560), (640, 500), (1130, 560)], .14, 230, None)], blooms=[(196, 150, 104, .8)],
        reeds=[(905, 1100, 1090, 42, 265), (-30, 74, 1085, 16, 175)]),
    wide=dict(seed=6, shore=566, light=1560, moon=(1492, 476, 32), jetty=(424, 640, .96), boat=(606, 664, 1.0), trees=520, icons=850,
        hills=[pt(-60, 520, 140, 500, 330, 476, 470, 470, 640, 486, 840, 514, 1040, 520, 1240, 508, 1420, 526, 1600, 538, 1790, 520, 1960, 486, 2080, 478, 2260, 500), pt(-60, 532, 160, 540, 360, 522, 560, 512, 760, 532, 980, 546, 1220, 536, 1420, 548, 1640, 550, 1820, 530, 2000, 516, 2120, 524, 2260, 520)],
        laps=[([(-40, 130), (400, 104), (900, 150), (1300, 118), (1750, 140), (2260, 90)], .28, 170, (1720, 2400)), ([(-40, 340), (700, 370), (1400, 330), (2260, 370)], .14, 160, None)], blooms=[(330, 118, 96, .8)],
        reeds=[(2010, 2230, 850, 50, 260), (-30, 110, 838, 20, 170)]))


def paint(name, night, k=1.):
    V = VIEW[name]; W, H = SIZE[name]; s = Sheet(W, H, k, V["seed"]); g = np.random.default_rng(5); X, Y = s.x, s.y; shore, lx = V["shore"], V["light"]; C = lambda d, n: n if night else d; C2 = C
    front = np.zeros((s.h, s.w), F); depth = np.full((s.h, s.w), .04, F)
    def stands(m, z):
        np.maximum(front, m, out=front); depth[m > .5] = z if np.isscalar(z) else z[m > .5]
    ones = np.ones((s.h, s.w), F); near_l = np.exp(-((X - lx) / (.42 * W)) ** 2)
    # ---- the sky: one wet wash, deep above, opening toward the hills
    down = Y / shore; s.lay(ones, C("#2A4F80", "#0E1838"), C(1.2, 1.3), to=C("#33708F", "#23376B"), way=step(.15, .9, down), pool=0, flow=C(.15, .2), gran=.06, tone=1.14 - C(.30, .45) * step(C(.80, .76), 1., down + .02 * s.flow(1)))
    for l, a, f_, st in V["laps"]: s.lap(l, C("#22406C", "#0A1230"), a, f_, -1, stay=None if st is None else step(st[0], st[0] + 130, X) * step(st[1], st[1] - 130, X), gran=.07)
    for x, y, r, a in V["blooms"]: s.bloom(x, y, r, a * C(1, .8))
    if not night:                                            # morning: paper nearly bare over the saddle, yellow, then rose, drawn out into the blue
        o = step(.79, .935, down + .024 * s.flow(2) + .03 * near_l); s.dry(o, .95); s.lay(o, "#F7CF86", .50, to="#EE9A78", way=np.clip(step(.93, .80, down) + .45 * (1 - near_l), 0, 1), pool=0, flow=.08, tone=1 - .62 * near_l * step(.86, .97, down))
        m = step(.35, 1.5, s.noise(330, 19, 15) + .3 * s.noise(120, 20, 9)) * o * step(.97, .9, down); s.lay(m, "#C9788A", .24, pool=0)
    else:
        x, y, r = V["moon"]; s.lay(step(.74, .93, down + .03 * s.flow(2)), "#4A5C95", .30, pool=0, flow=.10); m = s.rough(s.disc(x, y, r), .35); s.t *= 1 - (.55 * np.exp(-np.hypot(X - x, Y - y) / 62) * (1 - m))[..., None]; s.dry(m); s.lay(m * s.disc(x - 8, y + 6, 20, 12), "#C8C3B4", .12, pool=0); stands(m, .05)
    # ---- hills in washes, each one dry before the next, and mist at their feet
    hs = []
    for p, c, to, much, z in zip(V["hills"], C(("#7E9DBD", "#4F8A92"), ("#2C4076", "#1E3260")), C(("#D9C3BE", "#A9BFA4"), ("#4A5F98", "#304A78")), C((.72, .84), (1.05, 1.15)), (.10, .16)):
        m = s.form(np.r_[curve(p, 16), [[W + 60, shore + 30], [-60, shore + 30]]], .9); top = p[:, 1].min(); s.dry(m, .95); s.lay(m, c, much, to=to, way=step(top + 10, shore - 8, Y + 8 * s.flow(3)), tone=1 - .35 * step(top + 30, shore, Y)); hs.append(m); stands(m, z)
    # the far wood: one wet band, higher here and lower there; darker drops run into it, and mist lies where it meets the water
    xs = np.arange(-60, W + 70, 9.); g2 = np.random.default_rng(V["seed"] + 20); wave = lambda r, a: a * np.interp(xs, np.arange(-80, W + 90 + r, r), g2.normal(0, 1, int((W + 170 + r) / r) + 2)[:len(np.arange(-80, W + 90 + r, r))])
    up = 27 + wave(210, 9) + wave(74, 7) + wave(29, 4.5) + wave(12, 1.8) + 15 * step(V["trees"] + 60, V["trees"] - 160, xs); up = np.maximum(up, 8); m = s.form(np.r_[np.c_[xs, shore + 6 - up], [[W + 60, shore + 30], [-60, shore + 30]]], 1.7); lose = step(.3, 1.4, s.noise(190, 22)); m = m * (1 - lose) + blur(m, 5 * k) * lose
    foot = step(shore + 12, shore - 22, Y + 5 * s.noise(110, 23)); s.dry(m, .88); s.lay(m, C("#4F8064", "#152A48"), C(.92, 1.15), to=C("#93A25A", "#20405A"), way=step(-.2, 1.5, s.noise(170, 8)), pool=.8, gran=.08, tone=.25 + .75 * foot); hs.append(m); stands(m, .2)
    d = np.zeros_like(m)
    for x in g2.uniform(-20, W + 20, W // 62): a, b = g2.uniform(12, 30), g2.uniform(7, 14); y = shore - 2 - np.interp(x, xs, up) * g2.uniform(.25, .55); d = np.maximum(d, np.exp(-(((X - x) / a) ** 2 + ((Y - y) / b) ** 2) * (1 + .3 * s.noise(18, 24)).clip(.4, 2)))
    s.lay(d * m, C("#1F4A44", "#0A1630"), C(.75, .8), pool=0, tone=foot)
    # ---- the river: one broad wash, light and warm below the opening, green, quiet and even near by
    wet = step(shore - 5, shore + 13, Y + 5 * s.noise(110, 23) + 2 * s.noise(34, 25)); t = np.clip((Y - shore) / (H - shore), 0, 1); q = np.clip((Y - shore) / (V["icons"] - shore), 0, 1); s.dry(wet)
    s.lay(wet, C("#86BDB2", "#24386C"), C(1.0, 1.25), to=C("#266876", "#101B40"), way=step(.02, .95, q), pool=0, flow=.07, gran=.06, tone=np.interp(q, [0, .10, .4, 1, 1.2], C([.50, .66, .94, 1.18, 1.20], [.72, .85, 1.02, 1.12, 1.14])).astype(F)); stands(wet, np.clip(.24 + .76 * t, 0, 1))
    if not night: m = wet * step(.50, .0, q + .06 * s.noise(220, 18, 16)) * (.35 + .65 * np.exp(-((X - lx) / (.24 * W)) ** 2)); s.dry(m, .66); s.lay(m, "#F5B878", .52, pool=0)
    rows = np.arange(s.h)[:, None]; gap = np.clip((Y - shore) / 160, 0, 1); yy = np.clip(((2 * shore - Y + (4 + 24 * gap) * s.noise(120, 10, 10)) * k).astype(int), 0, s.h - 1); xx = np.clip(((X + 5 * s.noise(70, 12, 7)) * k).astype(int), 0, s.w - 1); u = np.clip(((X + 7 * s.noise(60, 16, 6)) * k).astype(int), 0, s.w - 1); give = lambda m, b=2.: blur(m[rows, u], b * k)
    for m, c, a in zip(hs, C(("#7E9DBD", "#4F8A92", "#3F7A5E"), ("#22356A", "#1A2C58", "#0E1C36")), C((.20, .30, .62), (.30, .42, .75))): s.lay(blur(m[yy, xx], 3.5 * k) * wet, c, a, pool=.2, gran=.08)
    s.laps(g, C("#2A7480", "#0A1230"), C(.13, .14), 13 if name == "tall" else 18, shore + 90, V["icons"], 14, 60, 260, 640, wet); s.laps(g, C("#1F6070", "#0A1230"), .055, 9, V["icons"] + 60, H - 40, 90, 150, .7 * W, 1.1 * W, wet)
    mist = np.exp(-((Y - shore - 1 - 5 * s.noise(150, 26)) / (11 + 4 * s.noise(200, 27)).clip(5, 24)) ** 2) * (.55 + .45 * np.tanh(1.2 * s.noise(170, 28))); s.dry(blur(mist, 2 * k), C(.72, .30))
    # light on the water: paper left bare
    li, warm = [], []
    if not night:
        for _ in range(70): y = shore + 12 + 210 * g.random() ** 1.5; w = g.uniform(10, 46) * (.7 + (y - shore) / 150); x = lx + g.normal(0, .5) * (120 + 1.3 * (y - shore)); li.append((pt(x, y, x + w * .5, y + g.uniform(-1, 1), x + w, y), 1.6 + (y - shore) / 70, .8))
        for _ in range(26): y = shore + 60 + 260 * g.random(); w = g.uniform(24, 80); x = g.uniform(0, W); li.append((pt(x, y, x + w * .5, y - 1, x + w, y + 1), 2.4, .8))
    else:
        for _ in range(150): a = g.random() ** 1.35; y = shore + 8 + 330 * a; sp = 14 + 62 * a; x = V["moon"][0] + g.normal(0, .5) * sp; w = g.uniform(.35, 1.0) * (20 + 34 * a) * (1 - .55 * a); li.append((pt(x - w, y, x, y + g.uniform(-1.5, 1.5), x + w, y), 2.4 + 3.6 * a * (1 - .5 * a), 1.2))
    s.dry(s.drybrush(s.rough(s.strokes(li), .3), .8), .94)
    # ---- the jetty, from the left bank; its last post carries a lantern
    jx, jy, z = V["jetty"]; T = lambda *q: (pt(*q) - (452, 912)) * z + (jx, jy); wood, dark = C("#A06C44", "#2B2A45"), C("#54382A", "#0F1229"); near = lambda y: .24 + .76 * (y - shore) / (H - shore)
    A, B, a2, b2 = T(-60, 1002, 470, 938, -60, 948, 452, 912); posts = [T(x, y)[0] for x, y in ((40, 990), (190, 972), (330, 954), (458, 938))]
    r = s.strokes([(pt(x, y + 40 * z, x + 3, y + 85 * z, x - 2, y + 128 * z), 13 * z, 7 * z) for x, y in posts]); r = np.maximum(r, .8 * s.form(np.array([A + (0, 62), B + (0, 60), B + (-4, 92), A + (0, 120)]), 1.6)); s.lay(give(r), dark, C(.42, .55), pool=.3)
    for x, y in posts: m = s.form(pt(x - 7, y - 4, x + 7, y - 4, x + 8, y + 48 * z, x - 8, y + 48 * z), .4); s.dry(m); s.lay(m, dark, 1.0, to=wood, way=step(x + 6, x - 8, X)); stands(m, near(y + 48))
    m = s.form(np.array([a2, b2, B, A]), .5); s.dry(m); s.lay(m, wood, .58, to=C("#DDB380", "#4A4A72"), way=step(jy + 48, jy + 13, Y - (X - 200) * -.12), pool=.9); stands(m, near(jy + 60)); m = s.form(np.array([A, B, B + (0, 13), A + (0, 17)]), .5); s.lay(m, dark, 1.0); stands(m, near(jy + 60))
    on = lambda a, b: np.array([a2 + (b2 - a2) * a, A + (B - A) * a]) if b is None else a2 + (b2 - a2) * a + ((A + (B - A) * a) - (a2 + (b2 - a2) * a)) * b
    s.lay(s.strokes([(on(q, None), 2.2, 2.6) for q in np.linspace(.12, .985, 21)]), dark, .7, pool=0)
    if not night: s.dry(s.drybrush(s.strokes([(np.array([on(q + .008, .10 + .1 * (i % 3)), on(q + .010, .62 + .12 * (i % 2))]), 9, 6) for i, q in enumerate((.29, .42, .465, .60, .76, .805, .935))]), .7), .85); s.dry(s.drybrush(s.strokes([(np.array([on(.50, .02), on(.86, .02)]), 3, 2)]), .5), .9)
    x, y = T(120, 940)[0]; m = s.form(pt(x - 6, y - 34, x + 6, y - 36, x + 7, y + 6, x - 7, y + 6), .4); s.dry(m); s.lay(m, dark, .95, to=wood, way=step(x + 5, x - 7, X)); stands(m, near(y + 40))
    x, y = jx, jy; lamp = (x + 23, y - 47)
    if night: e = np.hypot(X - lamp[0], Y - lamp[1]); s.t *= 1 - (.80 * np.exp(-e / 50))[..., None]; s.lay(np.exp(-e / 74), "#F2A23C", .62, pool=0)
    m = s.form(pt(x - 6, y - 74, x + 6, y - 76, x + 7, y + 6, x - 7, y + 6), .4); s.dry(m); s.lay(m, dark, .95, to=wood, way=step(x + 5, x - 7, X)); stands(m, near(y + 40)); m = s.strokes([(pt(x + 2, y - 70, x + 24, y - 70, x + 23, y - 62), 3.4, 2.6)]); s.lay(m, dark, 1.3, pool=0); stands(m, near(y + 40))
    a, b = lamp; m = s.form(pt(a - 9, b - 9, a + 9, b - 9, a + 7, b + 13, a - 7, b + 13), .25); s.dry(m); stands(m, near(y + 40)); s.lay(m, C("#BFD3CF", "#FFC95C"), C(.45, .42), pool=.6)
    m = s.strokes([(pt(a - 10, b - 10, a + 10, b - 10), 4, 4), (pt(a - 6, b - 14, a + 6, b - 14), 4, 4), (pt(a - 8, b + 14, a + 8, b + 14), 3.6, 3.6)]); s.lay(m, C("#3A4148", "#120F22"), 1.4, pool=0); stands(m, near(y + 40))
    if night:
        li = [(pt(a + g.normal(0, 3 + 13 * q) - w, jy + 62 + 190 * q, a + g.normal(0, 2), jy + 62 + 190 * q + g.uniform(-1, 1), a + w, jy + 62 + 190 * q), 5 - 2 * q, 1.6) for q in g.random(56) ** 1.3 for w in (g.uniform(.4, 1) * (15 + 12 * q) * (1 - .5 * q),)]; m = s.rough(s.strokes(li), .3); s.dry(m, .92); s.lay(m, "#F4A93F", .62, pool=0); s.lay(np.exp(-((X - a) / 40) ** 2) * wet * step(jy + 30, jy + 70, Y) * step(jy + 330, jy + 90, Y), "#D98A3A", .20, pool=0)
        m = s.form(np.array([on(.74, 0), on(1, 0), on(1, 1), on(.68, 1)]), .5) * step(jx - 170, jx, X); s.dry(m, .34); s.lay(m, "#E79A40", .34, pool=0)
    # ---- the boat, tied to the last post
    ox, oy, z = V["boat"]; b = lambda *q: pt(*q) * z + (ox, oy); hull = np.r_[curve(b(-150, -22, -120, 14, -70, 34, 0, 39, 78, 33, 128, 8, 160, -34), 10), curve(b(160, -34, 90, -14, 0, -8, -80, -10, -150, -22), 10)]
    s.lay(give(s.form(hull * (1, -.62) + (0, oy * 1.62 + 60), 1.8)), C("#A8442F", "#0E1229"), C(.55, .62), pool=.3)
    inn = np.r_[curve(b(-150, -22, -80, -10, 0, -8, 90, -14, 160, -34), 10), curve(b(160, -34, 92, -36, 0, -32, -90, -30, -150, -22), 10)]
    m = s.form(np.r_[curve(b(-154, -26, -122, 18, -70, 38, 0, 43, 80, 37, 131, 11, 165, -40), 10), curve(b(165, -40, 92, -41, 0, -37, -92, -35, -154, -26), 10)], .4); s.dry(m); stands(m, near(oy + 40))      # a rim of paper stays round it
    m = s.form(hull, .4); s.lay(m, C("#D2442C", "#6B2F45"), 1.02, to=C("#8A2A2C", "#2A1C3C"), way=step(oy - 10, oy + 44, Y + .1 * (X - ox)), bloom=[(ox - 60, oy + 22, 15)])
    if not night: s.dry(s.drybrush(s.strokes([(curve(b(-132, -10, -90, 2, -20, 6, 60, 4), 8), 5, 2)]), .4), .85)
    s.lay(s.form(inn, .3), C("#7A5236", "#1C1A33"), .92, to=C("#C99562", "#3C3659"), way=step(ox - 60, ox + 170, X))
    m = s.strokes([(b(-60, -33, -52, -11), 13, 13), (b(38, -34, 46, -10), 13, 13)]); s.dry(m); s.lay(m, C("#D9AE74", "#6A668C"), C(.55, .8)); m = s.strokes([(b(-108, -54, -20, -32, 62, -13), 5, 5)]); s.dry(m); s.lay(m, C("#B07B45", "#514E74"), .9); stands(m, near(oy + 40))
    s.lay(s.strokes([(curve(pt(jx + 2, jy + 6, jx + 16, jy + 22, (jx + ox - 150 * z) / 2 + 12, jy + 16, ox - 149 * z, oy - 24 * z), 8), 2.6, 2.2)]), dark, 1.2, pool=0)
    # ---- reeds: single strokes, wet at the foot, dry at the tip
    for x0, x1, y, n, h0 in V["reeds"]:
        far, close, heads, right = [], [], [], x0 > 0
        for i in range(n * 2):
            x = x0 + (x1 - x0) * g.random() ** (.75 if right else 1.4); l = h0 * g.uniform(.4, 1); le = g.normal(-.08 if right else .08, .12) * l; q = curve(pt(x, y + g.uniform(-30, 30), x + le * .2, y - l * .5, x + le, y - l), 9); (close if i % 2 else far).append((q, 5.2, .8))
            if i % 9 == 1: heads.append((np.array([q[-1] + (-le * .02, 10), q[-1] + (le * .05, -30)]), 8.5, 7.5))
            if i % 4 == 2: e = q[len(q) // 2]; d = 1 if g.random() < .5 else -1; close.append((curve(pt(*e, e[0] + d * 22, e[1] - 34, e[0] + d * 52, e[1] - 22), 6), 4.4, .8))
        for q, c, to, a in ((far, "#A3B566", "#5C9678", .85), (close, "#3F7A48", "#2A6660", 1.05)) if not night else ((far, "#2B4966", "#1A2F55", .9), (close, "#0F1F33", "#0B1530", 1.2)): m = s.strokes(q); s.dry(m * step(y + 20, y - 70, Y), .8); s.lay(m, c, a, to=to, way=step(y - 90, y + 10, Y), pool=.3, tone=.35 + .65 * step(y + 26, y - 40, Y)); stands(m, near(y))
        m = s.strokes(heads); s.dry(m, .9); s.lay(m, C("#9A5A30", "#2A2338"), 1.1, pool=.5); stands(m, near(y)); s.lay(give(s.strokes([(pt(x, y + 24, x + g.uniform(-8, 8), y + 24 + g.uniform(40, 150)), 7, 2) for x in g.uniform(x0, x1, n // 2)])), C("#3F7A48", "#0B1530"), C(.26, .38), pool=0)
    return s.picture(), np.clip(front, 0, 1), depth


def out(folder, names, k):
    """Pictures, what stands before the clock, and depth; every light says where its highest point is."""
    for n in names:
        got = {i: paint(n, i == 3, k) for i in (1, 3)}; h = got[1][1].shape[0]; tops = {i: int(np.argmax((q[1] > .06).sum(1) > 2)) / h for i, q in got.items()}; peak = round(min(tops.values()) - .025, 3); print(n, "highest", {i: round(v, 4) for i, v in tops.items()}, "peak", peak)
        e = int((peak + .27) * h); fade = 1 - step(e - .05 * h, e - 2, np.arange(e, dtype=F))
        for i, (c, front, depth) in got.items():
            c.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(c)[:e], np.uint8(front[:e] * fade[:, None] * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": a = sys.argv[2:]; out(sys.argv[1], [q for q in a if q in VIEW] or list(VIEW), next((float(q) for q in a if q not in VIEW), 1.))
