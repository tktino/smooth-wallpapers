"""Drawn, on Color: gouache on colored paper. The paper is the body of the thing and its shadow; the brush adds the lights, one deep dark and an accent, thick, matte and opaque, in flat strokes that run dry at their end.
Every thing stands on its own piece of paper, torn closely along it, the pale inside of the paper showing where it was pulled toward the hand.
  python3 -W ignore tools/styles/try.py gouache <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from mosaic import edt, soft, step
from washes import noise

K, PAD = 8, 14                                               # points for one unit, and room round the 108 units
PAPER = dict(cobalt="#2C50CC", tomato="#D9452E", mustard="#DE9F28", pine="#1F6E55", plum="#71325F", peach="#F0A07C", sky="#74B2DB")
P = dict(PAPER, cream="#FBF0D9", ink="#1C1D38", night="#17236E", ice="#BFE0EE", mint="#8FCBA2", moss="#0F3F35", coral="#F58D69", wine="#8B1E2B", lemon="#F9D777", rust="#A9611B", rose="#DDA0B8", grape="#3B1638", blush="#FBCDB0", brick="#C4633F", wave="#2F6FA8", cork="#D39A5F")
hue = lambda c: np.array([int(P.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
ring_ = lambda x, y, a, b=None, n=48: np.array([(x + a * math.cos(t), y + (b or a) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, False)])


def lines(d):
    """Every line of a path, or of a list of paths and points."""
    return [np.array(q, float) for q, _ in trace(d)] if isinstance(d, str) else [d] if isinstance(d, np.ndarray) else [q for e in d for q in lines(e)]


def turned(d, deg=0, at=(54, 54), size=1., move=(0, 0)):
    c, s = math.cos(math.radians(deg)) * size, math.sin(math.radians(deg)) * size; return [(q - at) @ np.array([[c, s], [-s, c]]) + at + move for q in lines(d)]


class Sheet:
    def __init__(s, paper, seed=1, A=None):
        s.n = (108 + 2 * PAD) * K; s.c = np.ones((s.n, s.n, 3), np.float32) * hue(paper); s.paper = hue(paper); s.on = np.zeros((s.n, s.n), np.float32); s.wet = np.zeros_like(s.on); s.high = np.zeros_like(s.on); s.i = seed; s.A = A or (lambda d: lines(d)); s.Y, s.X = np.mgrid[0:s.n, 0:s.n].astype(np.float32) / K - PAD

    def mask(s, d, wob=1.):
        m = np.zeros((s.n, s.n), bool)
        for q in s.A(d): im = Image.new("L", (s.n, s.n)); ImageDraw.Draw(im).polygon([((x + PAD) * K, (y + PAD) * K) for x, y in q], fill=255); m ^= np.asarray(im) > 0
        s.i += 1; o = s.i * 37; u, v = (np.roll(noise(22, k)[:s.n, :s.n], (o, o * 2), (0, 1)) * 2.6 * wob + np.roll(noise(6, k + 2)[:s.n, :s.n], (o, o), (0, 1)) * .42 * wob for k in (51, 52)); r = np.arange(s.n); m = m[np.clip(r[:, None] + u, 0, s.n - 1).astype(int), np.clip(r[None] + v, 0, s.n - 1).astype(int)]
        return np.clip((soft(m.astype(np.float32), 1) - .5) * 1.6 + .5, 0, 1)

    def hair(s, u, v):
        """The marks of the bristles: long along the stroke (u), fine across it (v)."""
        s.i += 1; a, b = noise(1, 61), noise(3, 62); n = len(a); at = lambda t, p, q: t[(np.floor(p) + s.i * 91).astype(int) % n, (np.floor(q) + s.i * 57).astype(int) % n]
        h = .55 * at(a, v * K * .8, u * K / 26) + .75 * at(b, v * K * .8, u * K / 17); return h / .93

    def put(s, a, c, h, m):
        """Opaque paint: a little thicker where the brush left it, at the edge and between the bristles."""
        e = np.clip(m - soft(m, 5), 0, 1) * m; col = hue(c) * (1 + .042 * np.clip(h, -2.2, 2.2) + .05 * e)[..., None]; s.c = s.c * (1 - a[..., None]) + col * a[..., None]; s.high = s.high * (1 - a) + (1 + .20 * h + .9 * e) * a; s.wet = np.maximum(s.wet * (1 - a), a)

    def form(s, d): s.on = np.maximum(s.on, s.mask(d))       # bare paper that belongs to the thing

    def area(s, d, c, way=0., dry=None, wob=1.):
        """A shape filled with flat strokes. way: their direction in degrees, or (x, y) to go round that point; dry: (x, y, X, Y), full at the first, run dry at the second."""
        m = s.mask(d, wob); one = lambda p: s.A(np.array([p], float))[0][0]
        if isinstance(way, tuple): x, y = one(way); r = np.hypot(s.X - x, s.Y - y); u, v = np.arctan2(s.Y - y, s.X - x) * np.maximum(r.mean() * .4, 6), r
        else: a, b = one((0, 0)), one((math.cos(math.radians(way)), math.sin(math.radians(way)))); q = (b - a) / np.linalg.norm(b - a); u, v = s.X * q[0] + s.Y * q[1], s.Y * q[0] - s.X * q[1]
        h = s.hair(u, v); a = m
        if dry: p, q = one(dry[:2]), one(dry[2:]); w = q - p; t = ((s.X - p[0]) * w[0] + (s.Y - p[1]) * w[1]) / (w @ w); a = m * np.clip((h + .35 * noise(9, 63)[:s.n, :s.n] - np.interp(t, [0, .25, 1], [-4, -2.2, 2.4])) * 2.2 + .5, 0, 1)
        s.put(a, c, h, m); s.on = np.maximum(s.on, m if not dry else a * m)

    def line(s, d, c, w=4., to=None, dry=None, start=0.):
        """One stroke of a flat brush. to: its width at the end; dry: from which part of its length it runs dry."""
        for q in s.A(d):
            l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(2, int(l[-1] / 1.2)); g = np.linspace(0, l[-1], n + 1); q = np.c_[np.interp(g, l, q[:, 0]), np.interp(g, l, q[:, 1])]; near = np.full((s.n, s.n), 99., np.float32); U, V = np.zeros_like(near), np.full_like(near, 99.); w1 = w if to is None else to; r = max(w, w1)
            for i in range(n):
                p, e = q[i], q[i + 1]; x0, x1, y0, y1 = (int(max(0, min(s.n, (z + PAD) * K))) for z in (min(p[0], e[0]) - r, max(p[0], e[0]) + r, min(p[1], e[1]) - r, max(p[1], e[1]) + r)); sl = (slice(y0, y1), slice(x0, x1)); X, Y = s.X[sl], s.Y[sl]; v = e - p; L = np.hypot(*v) + 1e-6; v = v / L; t = (X - p[0]) * v[0] + (Y - p[1]) * v[1]
                k = np.clip(t, -1.5 if i == 0 else 0, L + (1.5 if i == n - 1 else 0)); o = (Y - p[1]) * v[0] - (X - p[0]) * v[1]; D = np.hypot(X - p[0] - k * v[0], Y - p[1] - k * v[1]); b = D < near[sl]; near[sl][b] = D[b]; U[sl][b] = (g[i] + t)[b]; V[sl][b] = o[b]
            h = s.hair(U, V); T = np.clip(U / l[-1], 0, 1); half = (w * (1 - T) + w1 * T) / 2 + .10 * noise(14, 64)[:s.n, :s.n]; m = np.clip((half - near) * K * .7 + .5, 0, 1) * np.clip((U + .35 * h) * K * .5 + .5, 0, 1) * np.clip((l[-1] - U + .5 * h) * K * .5 + .5, 0, 1); a = m
            if dry is not None: a = m * np.clip((h - np.interp(T, [0, dry, 1], [-4, -2., 1.9])) * 2.2 + .5, 0, 1)
            s.put(a, c, h, m); s.on = np.maximum(s.on, m)

    def dot(s, x, y, r, c, **k): s.area(ring_(x, y, r), c, k.pop("way", 20), wob=.5, **k)

    def picture(s, edge=4.3):
        g = np.random.default_rng(s.i); n = s.n; far = edt(s.on < .5) / K; far = .5 * soft(far, 6) + .5 * soft(far, 16); N = lambda r, k: np.roll(noise(r, k)[:n, :n], s.i * 29, 1); rag = .62 * N(26, 71) + .30 * N(8, 72) + .13 * N(3, 73) + .05 * N(1, 74); D = far - edge - rag * .75
        out = Image.fromarray(np.uint8(D < 0) * 255); q = Image.new("L", (n + 2, n + 2)); q.paste(out, (1, 1)); ImageDraw.floodfill(q, (0, 0), 128); a = (np.asarray(q)[1:-1, 1:-1] != 128).astype(np.float32); hole = (a > .5) & (D >= 0); D = np.where(hole, -9, D); deep = edt(a > .5) / K; a = np.where(hole | (deep > .8), 1, np.clip(.5 - D * K * .55, 0, 1))
        gy, gx = np.gradient(soft(D, 14)); l = np.hypot(gx, gy) + 1e-6; side = (gx * .62 + gy * .78) / l; wide = np.clip(.42 + 1.05 * side + .55 * N(17, 75), 0, 2.1); core = np.clip((D + wide + .12 * N(2, 76)) * K * .35 + .5, 0, 1) * (wide > .05) * (1 - step(2.2, 3.2, deep))
        c = s.paper * (1 + .020 * N(1, 77) + .022 * N(3, 78) + .02 * N(40, 79))[..., None]; pen = Image.new("L", (n, n)); p = ImageDraw.Draw(pen)
        for _ in range(420): x, y = g.uniform(0, n, 2); t = g.uniform(0, 6.3); r = g.uniform(5, 17); p.line([(x, y), (x + r * math.cos(t), y + r * math.sin(t)), (x + 1.7 * r * math.cos(t + .5), y + 1.7 * r * math.sin(t + .5))], fill=int(g.uniform(40, 150)))
        c = c + (np.asarray(pen, np.float32) / 255 * .10)[..., None] * (.4 + s.paper); pale = s.paper * .30 + np.array([.97, .94, .88]) * .70; c = c * (1 - core[..., None]) + pale * (1 + .05 * N(1, 80))[..., None] * core[..., None]
        hy, hx = np.gradient(soft(s.high, 1)); up = np.clip((-hx * .55 - hy * .7) * -.62, -.13, .13); throw = np.roll(soft(s.wet, 3), (4, 3), (0, 1)) * (1 - s.wet); c = c * (1 - .20 * throw)[..., None]
        w = s.wet[..., None]; v = c * (1 - w) + s.c * w; v = v * (1 + up)[..., None]; return Image.fromarray(np.dstack([np.uint8(np.clip(v, 0, 1) * 255 + .5), np.uint8(a * 255 + .5)]))


# ---- The things. s: the sheet; light comes from the upper left, what is not painted is paper.
def phone(s):                                                # the telephone in the hall
    s.line("M90 40Q102 48 98 60Q94 70 101 78Q104 86 94 90", "ink", 2.6)
    s.form("M31 46H77Q80 66 95 86V94H13V86Q28 66 31 46Z"); s.area("M32 47H58Q40 58 36 74Q34 86 33 93H15V86Q29 66 32 47Z", "lemon", 100, (22, 70, 50, 74)); s.area("M80 70Q86 80 94 87V94H70Q80 86 80 70Z", "rust", 60)
    s.area("M12 92H96V100H12Z", "ink"); s.area("M36 35H45V48H36ZM63 35H72V48H63Z", "ink", 90)
    s.area("M10 38Q6 20 24 14Q54 4 84 14Q102 20 98 38Q96 44 88 42L77 39Q73 37 74 30Q54 24 34 30Q35 37 31 39L20 42Q12 44 10 38Z", "ink", 0); s.line("M16 28Q22 20 34 17Q48 13 64 14", "coral", 4, 3, .5)
    s.area(ring_(54, 70, 20), "cream", (54, 70)); [s.dot(54 + 13.6 * math.cos(t), 70 + 13.6 * math.sin(t), 2.7, "ink") for t in np.radians(np.arange(60, 360, 33))]; s.dot(54, 70, 6.6, "tomato")


def messages(s):                                             # a letter in a bottle, on the waves
    A, s.A = s.A, lambda d: turned(d, 40, (54, 56), .98, (3, -12))
    s.area("M47 2H61L60 16H48Z", "cork", 90); s.form("M46 16H62V32Q62 38 70 43Q78 48 78 58V94Q78 102 70 102H38Q30 102 30 94V58Q30 48 38 43Q46 38 46 32Z"); s.area("M70 48Q76 52 76 60V94Q76 100 69 100H52Q66 96 68 84Z", "moss", 90)
    s.area("M41 55L66 53L68 91L43 93Z", "cream", 88); s.area("M58 54L66 53L68 91L62 92Z", "blush", 88, (68, 70, 56, 70)); s.area("M41.5 69L67 67.4L67.4 75L42 76.6Z", "tomato", 0); s.line("M46 58Q53 54 60 57", "ink", 1.5)
    s.area("M43 13H65V21H43Z", "mint"); s.line("M50 24V34Q48 42 40 47Q35 51 35 60V88", "mint", 5.6, 4.6, .55); s.line("M72.6 56V78", "ice", 2.2, 1.6, .5); s.A = A
    s.area("M2 83Q12 75 24 82Q38 91 52 83Q66 75 80 83Q92 89 104 82L102 97Q90 103 79 98Q66 91 53 98Q40 105 27 98Q15 92 4 98Z", "sky", 4); s.line("M7 88Q15 81 26 88Q39 96 52 89Q66 81 79 88Q90 94 98 89", "cream", 3.6, 3, .8); s.line("M32 98.4Q43 101 54 95Q61 91 70 92", "cobalt", 2.8, 2, .5)


def mail(s):                                                 # a pillar box
    s.form("M26 30H82V94H26Z"); s.form("M24 22Q54 0 84 22Q90 26 89 33H19Q18 26 24 22Z"); s.area("M20 32Q19 26 26 22Q40 11 56 11Q42 18 38 32Z", "coral", 150, (26, 26, 52, 26)); s.area("M72 15Q89 22 88 32H66Q76 26 72 15Z", "wine", 40); s.area("M16 31H92V38H16Z", "ink")
    s.area("M28 38H42V90H28Z", "coral", 90, (30, 60, 45, 62)); s.area("M74 38H81V90H70Q74 66 74 38Z", "wine", 90); s.area("M34 44H74V51H34Z", "ink"); s.line("M33 42.6H75", "cream", 2)
    s.area("M35 58L72 57L73 81L36 82Z", "cream", 0); s.line("M36 59.5L54 71.5L71.5 58.6", "ink", 2.4); s.dot(54.4, 72, 4, "mustard"); s.area("M20 89H88V99H20Z", "ink")


def camera(s):                                               # one eye to look with, one to take the picture
    s.form("M27 34H81V99H27Z"); s.area("M31 34L25 9H83L77 34Z", "ink", 90); s.area("M25 8H39L43 34H31Z", "rose", 80, (28, 20, 44, 22)); s.line("M24 9H84", "cream", 3)
    s.area("M28 35H38V98H28Z", "rose", 90, (30, 60, 42, 64)); s.area("M74 35H80V98H70Q75 70 74 35Z", "grape", 90); s.area("M38 35H72V98H38Z", "cream", 90); s.area("M64 36H72V98H60Q66 70 64 36Z", "rose", 90, (73, 60, 58, 62))
    for y, r in ((49.5, 12.6), (78, 15.4)): s.area(ring_(55, y, r), "ink", (55, y)); s.area(ring_(55, y, r * .66), "wave", (55, y)); s.area(ring_(55, y, r * .3), "ink", (55, y)); s.line([ring_(55, y, r * .52)[26:35]], "ice", r * .24, r * .16)
    s.area("M80 42H89V57H80Z", "mustard", 0); s.line("M83 43V56M86.4 43V56", "rust", 1.3); s.area("M80 68H87V87H80Z", "ink", 0); s.area("M85 67H92V88H85Z", "tomato", 0); s.area("M26 96H82V102H26Z", "ink")


def browser(s):                                              # surfing: the great wave, and a board on it
    s.form("M4 98Q4 58 24 34Q44 8 70 10Q98 14 100 44Q90 34 78 36Q66 40 66 56Q70 78 106 78V98Z"); s.area("M88 25Q58 22 52 48Q50 72 74 84Q88 88 100 82Q72 74 66 56Q64 40 78 36Q90 32 99 42Q98 30 88 25Z", "night", (80, 54))
    for d, w in (("M9 92Q10 64 30 42Q38 33 48 29", 6), ("M21 94Q20 68 36 50Q42 43 50 39", 5.6), ("M34 95Q30 76 41 61", 5.2), ("M48 95Q40 84 45 72", 4.6)): s.line(d, "sky", w, w * .6, .5)
    [s.dot(x, y, q, "cream", way=0) for x, y, q in ((22, 44, 7), (34, 32.5, 6.4), (46, 24.5, 6), (59, 21, 5.8), (72, 21, 5.8), (84, 26, 6), (93, 35, 5.6), (98, 45, 5), (89, 48, 2.8), (103, 55, 2.4))]; s.line("M19 42Q39 13 68 12.4Q95 15 100 44", "cream", 12, 9); s.line("M30 28Q46 13 68 11Q80 12 90 20", "ice", 3.2, 2.2, .5)
    s.area(turned(ring_(80, 70, 7, 23), 60, (80, 70)), "tomato", 150); s.line("M62 80.4L98 59.6", "cream", 2.8); s.area("M4 98Q12 87 24 92Q34 84 46 91Q58 84 70 90Q82 82 92 88Q102 85 107 95Q80 104 54 102Q26 104 4 98Z", "cream", 0)


def photos(s):                                               # a snapshot hung up to dry
    s.line("M0 13Q54 24 108 9", "mustard", 2.4); A, s.A = s.A, lambda d: turned(d, -6, (54, 58)); s.area("M15 20H93V102H15Z", "cream", 0); s.area("M80 21H93V102H60Q84 80 80 21Z", "blush", 90, (94, 80, 72, 70))
    s.area("M22 28H86V82H22Z", "cobalt", 0); s.area("M22 28H86V44Q54 38 22 48Z", "wave", 4, (40, 28, 46, 52)); s.dot(68, 42, 7.4, "coral"); s.area("M22 74L42 46L58 68L66 58L86 78V82H22Z", "ink", 40); s.area("M42 46L49 56L44 55L41 62L37 56L33 59Z", "cream", 50); s.line("M36 63L27 76", "sky", 4, 3, .4); s.line("M64 63L57 74", "sky", 3.4, 2.6, .4); s.area("M22 76Q48 70 86 78V83H22Z", "pine", 3)
    s.A = A; s.area("M48 6H59L60 31H49Z", "mustard", 90); s.line("M54 8V30", "ink", 1.4); s.line("M49 19H60", "ink", 2)


def calendar(s):                                             # the leaf of the day, standing on the desk
    s.area("M84 22L105 92L93 98L78 24Z", "ink", 70); s.form("M20 22H86L96 98H10Z"); s.area("M20 22H86L96 98H10Z", "cream", 92, (44, 30, 112, 122)); s.area("M20 21H86L88.6 41H17.6Z", "tomato", 0); s.line("M22 26H60", "coral", 3.4, 2.6, .5)
    s.line("M67 50.5H44.5L42 67Q50 62 58 64.5Q68 68 67 78Q65 90 52 91Q43 91 38 85", "ink", 7.4); [s.line(f"M{x} 29V20Q{x} 13 {x + 4} 13Q{x + 8} 13 {x + 8} 20", "ink", 2.6) for x in (27, 41, 55, 69)]


def music(s):                                                # a guitar
    A, s.A = s.A, lambda d: turned(d, 38, (54, 54), .92); s.area("M47 -14H62L60 4H49Z", "tomato", 90); [s.dot(x, y, 2.5, "cream") for x in (44, 65) for y in (-9, -2)]
    s.form("M54 42Q71 42 72 56Q72 63 68 68Q80 74 80 87Q79 107 54 107Q29 107 28 87Q28 74 40 68Q36 63 36 56Q37 42 54 42Z"); s.area("M54 43Q40 43 38 56Q38 63 42 69Q30 75 30 87Q31 105 54 105Q42 94 46 80Q50 66 47 58Q46 48 54 43Z", "lemon", 96, (32, 74, 54, 76)); s.area("M71 58Q71 64 67 68Q79 75 78 88Q76 105 56 105Q74 98 70 82Q64 72 71 58Z", "rust", 80)
    s.area("M49.4 2H59V64H49.4Z", "ink", 90); s.dot(54, 69, 8.6, "ink"); s.area("M42 89H66V95H42Z", "ink"); s.area("M62 72Q70 78 69 88Q62 86 60 78Z", "tomato", 60); [s.line(f"M{x} 2V90", "cream", .9) for x in (51.4, 54.2, 57)]; [s.line(f"M49.6 {y}H58.8", "mustard", 1.1) for y in (12, 21, 30, 38, 46)]


def weather(s):                                              # the cock on the roof
    s.line("M54 66V106", "cream", 4.6); s.dot(54, 89, 5.6, "mustard"); s.line("M14 82H96", "cream", 4.4); s.area("M2 82L20 71V93Z", "tomato", 90); s.area("M88 72H104L97 82L104 92H88L94 82Z", "tomato", 0); s.line("M50 66V80M60 66V80", "ink", 2.6)
    for d, c, w in (("M66 54Q78 48 78 30Q78 14 66 8", "sky", 8), ("M66 57Q90 50 90 30Q90 16 80 8", "cream", 8), ("M64 61Q100 56 101 36Q101 26 95 20", "tomato", 8)): s.line(d, c, w, w * .55, .75)
    s.area("M27 30Q28 18 38 18Q48 19 49 32Q51 44 62 48Q74 50 74 58Q70 72 54 72Q36 71 31 56Q29 44 27 30Z", "mustard", 60); s.area("M28 32Q29 20 38 20Q44 21 43 32Q42 46 50 58Q54 66 48 70Q36 68 32 56Q29 44 28 32Z", "lemon", 80, (30, 44, 50, 48)); s.area("M48 54Q58 48 70 54Q66 66 54 65Q48 62 48 54Z", "ink", 10); s.line("M53 57Q59 54 65 56", "cream", 2.6, 1.8, .5)
    s.area("M28 21Q24 10 31 11Q33 5 38 10Q43 5 45 12Q51 13 46 23Q38 15 28 21Z", "tomato", 80); s.area("M28 26L16 31L28 35Z", "cream", 0); s.area("M27 35Q33 36 32 45Q27 47 26 41Z", "tomato", 90); s.dot(34.5, 27, 2.3, "ink")


def settings(s):                                             # a spanner and its nut
    A, s.A = s.A, lambda d: turned(d, 38, (54, 54), .98, (-5, 0)); s.form("M42 46Q30 38 31 22Q32 8 45 2V22H65V8H82V28Q80 42 65 48V93Q65 106 54 106Q42 106 42 93Z"); s.area("M59 48H64V93Q64 104 54 104Q60 98 59 86Z", "moss", 90); s.area("M67 9H81V28Q79 39 66 44Q72 32 67 24Z", "moss", 90)
    s.area("M44 4V25H52Q48 40 50 60V92Q50 100 54 104Q43 104 44 92V45Q32 38 33 22Q34 10 44 4Z", "mint", 92, (38, 40, 56, 42)); s.line("M37 16Q35 28 43 38", "cream", 3.6, 2.6, .5); s.area("M54 29H70V39H54Z", "mustard", 0); s.line("M57.6 29V39M61.8 29V39M66 29V39", "ink", 1.3); s.dot(54, 95, 4.2, "ink"); s.line("M54.5 54V80", "ink", 3.4); s.A = A
    h = lambda r: np.array([(84 + r * math.cos(t), 80 + r * math.sin(t)) for t in np.radians(np.arange(10, 370, 60))]); s.area(h(18), "tomato", 30); s.area(np.r_[h(18)[2:5], h(10)[2:5][::-1]], "coral", 120); s.dot(84, 80, 8.4, "ink")


def coffee(s):                                               # the pot on the stove
    s.line("M20 18Q12 12 18 5Q23 -1 17 -8", "cream", 4, 2.4, .5); s.area("M76 25H92Q100 26 99 34L94 66Q92 71 86 69L88 37H76Z", "ink", 90)
    s.form("M37 60H71L77 100H31Z"); s.form("M38 58L30 28H78L70 58Z"); s.area("M31 27L18 22L33 44Z", "cream", 40); s.area("M31 29H44L47 57H39Z", "cream", 80); s.area("M44 29H52V57H47Z", "coral", 90, (46, 34, 50, 62)); s.area("M66 29H77L69 57H62Z", "wine", 90)
    s.area("M38 64H47L44 99H33Z", "cream", 96); s.area("M47 64H54V99H44Z", "coral", 90, (48, 66, 50, 104)); s.area("M63 64H70L75 99H66Z", "wine", 84); s.area("M35 56H73V65H35Z", "ink"); s.area("M29 29L40 17H68L79 29Z", "coral", 0); s.area("M29 29L40 17H50L44 29Z", "cream", 0); s.area("M68 17L79 29H66L60 17Z", "wine", 40); s.area("M48 6H60L58 18H50Z", "ink", 90); s.area("M29 97H79V102H29Z", "ink")


def pets(s):                                                 # the goldfish
    s.form("M30 18H78Q100 34 98 62Q96 86 76 99H32Q12 86 10 62Q8 34 30 18Z"); s.line("M94 48Q97 66 87 82", "wave", 7, 4); s.area("M20 84Q38 76 54 82Q72 76 88 84Q82 94 75 99H33Q25 93 20 84Z", "mustard", 0); [s.dot(x, y, r, c) for x, y, r, c in ((34, 90, 3, "tomato"), (48, 88, 2.6, "cream"), (62, 91, 3, "rust"), (74, 87, 2.6, "cream"))]
    for d in ("M83 86Q78 72 85 60Q90 50 86 38", "M75 86Q70 76 74 66"): s.line(d, "pine", 5, 2.6)
    s.area("M22 58Q29 41 46 43Q57 45 62 55Q69 46 79 45Q75 58 80 71Q69 70 62 62Q55 74 42 73Q27 72 22 58Z", "tomato", 0); s.area("M24 57Q32 44 48 46Q56 48 61 55Q44 52 24 57Z", "coral", 8); s.area("M42 45Q50 34 60 39Q58 47 54 49Z", "tomato", 30); s.area("M44 60Q52 58 54 66Q48 70 44 60Z", "coral", 40); s.dot(33.5, 56, 3.4, "cream"); s.dot(33, 56, 1.8, "ink"); [s.dot(x, y, r, "cream") for x, y, r in ((22, 44, 2.4), (26, 36, 1.8))]
    s.line("M17 74Q11 52 24 34Q28 29 33 26", "cream", 5, 3.4, .55); s.line("M28 18H80", "cream", 5.4); s.line("M34 28.6Q56 33 82 29", "ice", 2.6, 2, .7)


ON = dict(phone="mustard", messages="pine", mail="tomato", camera="plum", browser="cobalt", photos="sky", calendar="peach", music="mustard", weather="plum", settings="pine", coffee="tomato", pets="sky")
THINGS = {j: globals()[j] for j in ON}


@lru_cache(4)
def big(job):
    """Fills 100 of 108 units, 864 points a side."""
    s = Sheet(ON[job], 1 + icon_no(job)); THINGS[job](s); im = s.picture(); x0, y0, x1, y1 = im.getchannel("A").getbbox(); n = max(x1 - x0, y1 - y0); q = round(n * 108 / 101); o = Image.new("RGBA", (q, q)); o.paste(im.crop((x0, y0, x1, y1)), ((q - x1 + x0) // 2, (q - y1 + y0) // 2)); return o.resize((864, 864), Image.LANCZOS)


icon_no = lambda job: sum(map(ord, job)) % 97
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Drawn, on Color", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
