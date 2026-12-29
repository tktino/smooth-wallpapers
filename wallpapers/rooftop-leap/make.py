"""A cat in the middle of its leap between two roofs at dusk, in thick ink, loud color and printed dots, the way of the icons Loud Dots. No hero. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *
from render import SCENE
from PIL import ImageDraw

INK = "#0D0B14"
DAY = dict(sky=["#3A1E86", "#5B2AA0", "#9A2F96", "#C83E72", "#D9503F"], dots="#2A1470", glow="#FF8A3C", sun="#FFD23A", sun2="#FF7A1E", far=("#7A2A86", "#5E2078"), mid=("#54207A", "#3C1568"), roof=("#B3263E", "#6E0F3A"), wall=("#4A2A8C", "#2A1462"), wall2=("#23408F", "#142364"), lit=("#FFD23A", "#FF8A1E"), cat=("#FF8A12", "#C8281E"), belly=("#FFE3B8", "#FF9A4A"), chimney=("#C8443A", "#7A1638"), shine="#FFFFFF", star=0)
NIGHT = dict(sky=["#0B0A2C", "#120F3E", "#1D1656", "#2C1E6A", "#3E2678"], dots="#05051C", glow="#4A3AA8", sun="#FFF3C8", sun2="#E8C878", far=("#241A5C", "#1A1248"), mid=("#1A1348", "#120C36"), roof=("#4A1748", "#260A32"), wall=("#1C1650", "#100B34"), wall2=("#14204E", "#0B1232"), lit=("#FFCF45", "#F08A20"), cat=("#E0761A", "#8A1E2A"), belly=("#EACBA8", "#B8683A"), chimney=("#5A1E46", "#300E30"), shine="#DCE4FF", star=1)


def moved(m, dx, dy):
    """m moved by whole dots; what comes in from outside goes on as the edge was."""
    dx, dy = round(dx), round(dy); q = np.pad(m, ((abs(dy), abs(dy)), (abs(dx), abs(dx))), "edge"); return q[abs(dy) - dy:abs(dy) - dy + m.shape[0], abs(dx) - dx:abs(dx) - dx + m.shape[1]]


class Page:
    """A sheet to print on: shapes in units from the middle, each with ink around it and dots in its shade."""
    def __init__(s, name, over):
        w, h = SCENE[name]; s.x, s.y = grid(w, h, over=over); s.k = min(w, h) * over / 360; s.h, s.w = s.x.shape; s.a = np.zeros((s.h, s.w, 3), F); s.solid = np.zeros((s.h, s.w), F)

    def mask(s, *rings, holes=()):
        im = Image.new("L", (s.w * 2, s.h * 2)); g = ImageDraw.Draw(im); at = lambda p: [((u * s.k + s.w / 2) * 2, (v * s.k + s.h / 2) * 2) for u, v in p]
        for p in rings: g.polygon(at(p), fill=255)
        for p in holes: g.polygon(at(p), fill=0)
        return np.asarray(im.reduce(2), F) / 255

    def line(s, rows, wide):
        """Ink by a brush: each row is points, thin at both ends."""
        im = Image.new("L", (s.w * 2, s.h * 2)); g = ImageDraw.Draw(im)
        for p in rows:
            p = (np.array(p, float) * s.k + [s.w / 2, s.h / 2]) * 2; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(2, int(l[-1] / 2)))
            for u, v, e in zip(np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1]), t / l[-1]): r = wide * s.k * (.45 + .55 * math.sin(math.pi * min(max(e, .04), .96)) ** .6); g.ellipse((u - r, v - r, u + r, v + r), fill=255)
        return np.asarray(im.reduce(2), F) / 255

    def lay(s, m, c): s.a = mix(s.a, lin(c) if isinstance(c, str) else c, m)

    def fat(s, m, r):
        """m grown by r units on all sides."""
        n = r * s.k; z = m
        for q in range(24): z = np.maximum(z, moved(m, n * math.cos(q * math.pi / 12), n * math.sin(q * math.pi / 12)))
        return z

    def dots(s, much, pitch):
        """Dots on a net turned by 45 degrees; much says how large they are."""
        q = 2 ** .5; a, b = (s.x + s.y) / q / pitch, (s.x - s.y) / q / pitch; ca, cb = np.round(a), np.round(b); cx, cy = (ca + cb) * pitch / q, (ca - cb) * pitch / q
        j, i = np.clip((cy * s.k + s.h / 2).astype(int), 0, s.h - 1), np.clip((cx * s.k + s.w / 2).astype(int), 0, s.w - 1); k = np.clip(much[j, i], 0, 1); r = pitch * .72 * np.sqrt(k); r = np.where(r > pitch * .64, pitch * .76, r); return cover(np.hypot(s.x - cx, s.y - cy) - r, 1.3 / s.k) * (r > pitch * .13)

    def part(s, m, two, ink=2.0, deep=9, pitch=5.6, much=1.0, soft=1.0):
        """One printed thing: ink, flat color, dots on the side away from the light, which comes from the upper left."""
        if ink: s.lay(np.maximum(s.fat(m, ink), moved(s.fat(m, ink), .7 * s.k, .8 * s.k)), INK)
        q = blur(moved(m, -deep * .85 * s.k, -deep * s.k), deep * .42 * s.k * soft); d = s.dots(np.clip((1.02 - q) * 1.1, 0, 1) ** 1.2 * much, pitch); s.lay(m, mix(np.broadcast_to(lin(two[0]), s.a.shape), lin(two[1]), d))


def curve(pts, closed=True, n=14):
    p = [np.array(v, float) for v in pts]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)); out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(p[-1])]


def tube(pts, wide):
    """A limb: a smooth line with a width at every point."""
    c = np.array(curve(pts, False)); w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(wide)), wide); g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9; n = np.c_[-g[:, 1], g[:, 0]]; end = c[-1]; e = w[-1]; a = math.atan2(*g[-1][::-1]); cap = [end + e * np.array([math.cos(a + t), math.sin(a + t)]) for t in np.linspace(math.pi / 2, -math.pi / 2, 9)]
    return [tuple(v) for v in np.r_[c + n * w[:, None], cap, (c - n * w[:, None])[::-1]]]


def cat(g, c, at, size, lean=-.17):
    """A tabby in full stretch, to the right."""
    f = lambda p: [(at[0] + (u * math.cos(lean) - v * math.sin(lean)) * size, at[1] + (u * math.sin(lean) + v * math.cos(lean)) * size) for u, v in p]; ink = 2.0 * min(1, size + .15); P = dict(ink=ink, pitch=4.6, deep=6); arm = lambda p, w: f(tube(p, w))
    far = (c["cat"][1], c["roof"][1])
    g.part(g.mask(arm([(26, -2), (46, 9), (68, 11), (88, 4)], [9, 7, 5.5, 6])), far, **P); g.part(g.mask(arm([(-34, 2), (-50, 14), (-70, 18), (-92, 14)], [11, 8.5, 5.5, 6])), far, **P)
    g.part(g.mask(arm([(-40, -8), (-60, -14), (-80, -28), (-95, -50), (-92, -70), (-78, -76)], [7, 7, 7, 7, 6.5, 5])), c["cat"], **P); g.lay(g.line([f(p) for p in ([(-76, -34), (-85, -26)], [(-86, -48), (-96, -42)], [(-89, -61), (-100, -60)])], 1.9 * size) * g.mask(arm([(-40, -8), (-60, -14), (-80, -28), (-95, -50), (-92, -70), (-78, -76)], [7, 7, 7, 7, 6.5, 5])), INK)
    # body, near thigh and near shoulder are one shape
    body = curve([(-54, -4), (-47, -17), (-28, -22), (-4, -20), (18, -24), (38, -27), (50, -14), (44, 3), (24, 9), (0, 5), (-20, 10), (-38, 14), (-52, 10)]); m = g.mask(f(body), arm([(-36, -4), (-48, 14), (-60, 28), (-82, 34), (-102, 30)], [17, 13, 8.5, 6, 6.5]), arm([(28, -8), (48, -2), (72, -3), (96, -13), (106, -17)], [13, 9, 6.5, 6, 7])); g.part(m, c["cat"], much=.92, **P)
    b = g.mask(f(curve([(30, 3), (18, 4), (0, 0), (-16, 4), (-24, 12), (0, 20), (30, 16)]))) * m; g.lay(b, mix(np.broadcast_to(lin(c["belly"][0]), g.a.shape), lin(c["belly"][1]), g.dots(np.full(m.shape, .26, F), 4.6)))
    g.lay(g.line([f(curve(p, False)) for p in ([(-30, -23), (-26, -14), (-29, -5)], [(-17, -23), (-13, -13), (-16, -5)], [(-4, -22), (0, -13), (-2, -6)], [(9, -24), (13, -15), (11, -8)], [(-60, 12), (-54, 19), (-51, 25)], [(-68, 21), (-64, 26), (-62, 31)], [(62, -10), (64, -5), (63, 0)], [(72, -11), (74, -6), (73, -1)])], 1.9 * size) * m, INK)
    g.lay(g.line([f(curve(p, False)) for p in ([(-22, -8), (-24, 4), (-34, 14)], [(20, -10), (26, 0), (36, 5)], [(100, -20), (103, -15), (102, -11)], [(-96, 27), (-98, 31), (-96, 35)])], 1.25 * size) * m, INK)
    # the head, a little turned toward us
    ear = lambda p: g.part(g.mask(f(p)), c["cat"], **{**P, "much": .5}); ear([(42, -38), (41, -64), (60, -52)]); head = f(curve([(37, -34), (42, -49), (57, -55), (72, -50), (80, -38), (79, -28), (67, -20), (49, -20)])); g.part(g.mask(head), c["cat"], **{**P, "much": .62}); ear([(58, -52), (69, -70), (75, -48)]); hm = g.mask(head); g.lay(g.mask(f([(61.5, -52), (68.3, -63), (72, -50)])), c["belly"][1]); g.lay(g.mask(f([(56, -49), (68, -44), (77, -44), (77, -49), (66, -54)])) * hm, c["cat"][0])
    g.lay(g.mask(f(curve([(65, -32), (75, -36), (83, -32), (80, -25), (68, -20), (61, -24)]))) * hm, c["belly"][0]); g.lay(g.mask(f(curve([(76, -38), (82, -37), (79.5, -33)]))), "#E8436A")
    e = f(curve([(56, -40), (61, -46), (68, -43.5), (68, -36), (60, -35)])); g.lay(g.fat(g.mask(e), .9 * size), INK); g.lay(g.mask(e), "#D8F25A"); g.lay(g.mask(f(curve([(64, -45), (67, -41), (65.300, -36), (62.800, -40.5)]))), INK); g.lay(g.mask(f(curve([(62, -44), (64, -44.300), (63.4, -42)], n=6))), "#FFFFFF")
    g.lay(g.line([f(p) for p in ([(46, -48), (50, -41)], [(52, -52), (55, -45)], [(41, -34), (49, -32)])], 1.5 * size) * hm, INK); g.lay(g.line([f(p) for p in ([(71, -27), (92, -29)], [(70, -25), (90, -21)], [(79, -33), (77, -27), (71, -25)])], .75 * size), INK)
    g.lay(g.line([f(curve([(-38, -17), (-24, -19), (-10, -17.5)], False))], 1.7 * size), c["shine"])


def tiles(g, c, ring, slope, seed=0):
    """A roof with rows of tiles that show only here and there."""
    m = g.mask(ring); g.part(m, c["roof"], ink=2.6, deep=16, pitch=6.4, much=.95); r = np.random.RandomState(seed); p = np.array(ring); l, t, rr, b = *p.min(0), *p.max(0); l, rr, b = max(l, -300), min(rr, 300), min(b, 400); rows = []
    for v in np.arange(t + 12, b, 15):
        for u in np.arange(l, rr, 13):
            if r.rand() < .30: rows.append(curve([(u, v), (u + 3, v + 4.4), (u + 8, v + 4.8), (u + 12, v)], False, 6))
    g.lay(g.line(rows, 1.15) * m * .8, INK)


def window(g, c, x, y, w, h, lit, seed=0):
    box = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]; g.part(g.mask(box), c["lit"] if lit else (c["wall2"][1], INK), ink=1.8, deep=5, pitch=4.6, much=.9); g.lay(g.line([[(x + w / 2, y), (x + w / 2, y + h)], [(x, y + h * .45), (x + w, y + h * .45)]], 1.0), INK)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; g = Page(name, over); tall = name == "tall"; H, W = (390, 180) if tall else (180, 283); x, y = g.x, g.y
    # ---- The sky: ink poured from above, dots that grow upward, a low sun or the moon
    t = np.clip((y + H) / (H * (1.30 if tall else 1.75)), 0, 1); stop = np.linspace(0, 1, 5); g.a = np.stack([np.interp(t, stop, [float(lin(v)[k]) for v in c["sky"]]) for k in range(3)], -1).astype(F)
    sx, sy, sr = (-88, -92, 46) if tall else (-150, -2, 46); d = np.hypot(x - sx, y - sy); g.lay(g.dots(np.clip(.62 - 1.0 * t, 0, .5), 8.4) * .32, c["dots"]); g.lay(g.dots(np.clip(1 - (d - sr) / (50 if tall else 34), 0, 1) ** 1.3 * .62, 7.4) * (.60 if i == 1 else .75), c["glow"])
    if c["star"]:
        r = np.random.RandomState(7)
        for _ in range(26 if tall else 34):
            u, v, e = r.uniform(-W, W), r.uniform(-H * .42, H * .02) if tall else r.uniform(-H * .30, 0), r.uniform(1.4, 2.6)
            if math.hypot(u - sx, v - sy) > sr + 12: g.lay(g.mask([(u, v - e * 1.7), (u + e * .4, v - e * .4), (u + e * 1.7, v), (u + e * .4, v + e * .4), (u, v + e * 1.7), (u - e * .4, v + e * .4), (u - e * 1.7, v), (u - e * .4, v - e * .4)]), "#8C86D8")
    ball = [(sx + sr * math.cos(q), sy + sr * math.sin(q)) for q in np.linspace(0, 6.283, 90)]; g.part(g.mask(ball), (c["sun"], c["sun2"]), ink=2.2, deep=20, pitch=6.4, much=.85)
    if i == 3: [g.lay(g.mask([(sx + a + r_ * math.cos(q), sy + b + r_ * math.sin(q)) for q in np.linspace(0, 6.283, 40)]) * .55, c["sun2"]) for a, b, r_ in ((-14, -12, 9), (12, 6, 6), (-8, 18, 5))]
    # ---- The town: two rows of roofs far away, without ink
    depth = np.interp(t, [0, 1], [.05, .2]).astype(F); r = np.random.RandomState(11)
    for row, (two, base, tallest, inked) in enumerate(((c["far"], (-28 if tall else 62), 46, 0), (c["mid"], (10 if tall else 96), 50, 1.4))):
        u = -W - 20; homes, spots = [], []
        while u < W + 20:
            w_, h_ = r.uniform(34, 62), r.uniform(.25, 1) * tallest; v = base - h_; kind = r.rand()
            if kind < .45: homes.append([(u - 2, H + 20), (u - 2, v), (u + w_ / 2, v - w_ * .34), (u + w_ + 2, v), (u + w_ + 2, H + 20)])
            elif kind < .75: homes.append([(u - 2, H + 20), (u - 2, v), (u + w_ * .2, v - 13), (u + w_ * .8, v - 13), (u + w_ + 2, v), (u + w_ + 2, H + 20)])
            else: homes.append([(u - 2, H + 20), (u - 2, v), (u + w_ + 2, v), (u + w_ + 2, H + 20)])
            if r.rand() < .7: q = u + w_ * r.uniform(.62, .74); homes.append([(q, v + 10), (q, v - w_ * .34 - 3), (q + 8, v - w_ * .34 - 3), (q + 8, v + 10)])
            spots += [(u + w_ * e - 3, v + 12 + 17 * k) for e in (.30, .68) for k in range(3) if r.rand() < (.42 if i == 3 else .24)]; u += w_
        m = g.mask(*homes); g.part(m, two, ink=inked, deep=11, pitch=6.4, much=.8); depth = np.where(m > .5, .30 + .15 * row, depth)
        for a, b in spots: g.lay(g.mask([(a, b), (a + 6, b), (a + 6, b + 8), (a, b + 8)]), c["lit"][1 if i == 1 else 0])
    # ---- The two roofs in front, and a deep gap between them
    if tall:
        left = [(-200, 38), (-96, 62), (-66, 112), (-200, 112)]; right = [(74, 84), (100, 40), (200, 20), (200, 112), (66, 112)]; lw = [(-200, 108), (-78, 108), (-78, 420), (-200, 420)]; rw = [(80, 108), (200, 108), (200, 420), (80, 420)]; at, size = (4, -36), .86; ch = [(138, -18), (164, -23), (164, 34), (138, 38)]; left, right, lw, rw, ch = ([(u, v - 40 if v < 400 else v) for u, v in q] for q in (left, right, lw, rw, ch))
    else:
        left = [(-300, 66), (-110, 84), (-78, 122), (-300, 122)]; right = [(104, 100), (134, 60), (300, 40), (300, 122), (96, 122)]; lw = [(-300, 118), (-92, 118), (-92, 220), (-300, 220)]; rw = [(112, 118), (300, 118), (300, 220), (112, 220)]; at, size = (20, 36), .92; ch = [(196, 4), (224, 0), (224, 54), (196, 58)]
    gap = g.mask([(lw[1][0], lw[1][1] - 8), (rw[0][0], rw[0][1] - 8), (rw[0][0], 420), (lw[1][0], 420)]); g.lay(gap * np.clip((y - (56 if tall else 110)) / 60, 0, 1) * .86, c["mid"][1])
    front = np.zeros(x.shape, F)
    for wall, two, roof in ((lw, c["wall"], left), (rw, c["wall2"], right)):
        g.part(g.mask(wall), two, ink=2.4, deep=20, pitch=6.4, much=.55, soft=1.6); depth = np.where(g.mask(wall) > .5, .75, depth)
    rb = np.random.RandomState(3); rows = []; both_ = np.maximum(g.mask(lw), g.mask(rw))
    for _ in range(46): u, v = rb.uniform(-W, W), rb.uniform(84 if tall else 116, H); rows += [[(u, v), (u + 12, v)], [(u + 12, v), (u + 12, v + 6)]] if rb.rand() < .6 else [[(u, v), (u + 9, v)]]
    g.lay(g.line(rows, .9) * both_ * .42, INK)
    g.part(g.mask(ch), c["chimney"], ink=2.4, deep=9, pitch=5.6); cap = [(ch[0][0] - 5, ch[0][1] - 5), (ch[1][0] + 5, ch[1][1] - 6), (ch[1][0] + 5, ch[1][1] + 5), (ch[0][0] - 5, ch[0][1] + 6)]; g.part(g.mask(cap), c["chimney"], ink=2.4, deep=5, pitch=4.6, much=.6)
    for k, (roof, lean) in enumerate(((left, .2), (right, -.3))): tiles(g, c, roof, lean, k); depth = np.where(g.mask(roof) > .5, .78, depth)
    # ---- The leap: three strokes of movement behind the cat, then the cat
    f = lambda p: [(at[0] + u * size, at[1] + v * size) for u, v in p]; g.lay(g.line([f(curve(p, False)) for p in ([(-172, 26), (-146, 22), (-122, 24)], [(-168, 46), (-144, 43), (-122, 46)], [(-158, 2), (-136, -2), (-116, -1)])], 1.9), c["shine"] if i == 1 else "#9FA8F0"); before = g.a.copy(); cat(g, c, at, size); m = np.abs(g.a - before).max(-1) > .004; front = np.maximum(front, m.astype(F)); depth = np.where(m, .92, depth)
    # ---- Down here stand the icons: it gets dark and still
    low = np.clip((y - (110 if tall else 140)) / (150 if tall else 60), 0, 1) ** 1.2; g.a = mix(g.a, lin(c["wall"][1]) * .8, low * .55)
    return np.clip(fine(g.a, .005), 0, 1), front, depth


if __name__ == "__main__":
    both(__file__, {"name": "Rooftop Leap", "about": "A cat leaps from roof to roof at dusk, in thick ink and printed dots.", "added": "2026-12-28", "tags": ["cat", "roofs", "city", "comic", "dots", "ink", "dusk", "day and night"]}, paint, {"tall": 0.245, "wide": 0.275})
