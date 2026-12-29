"""Drawn, on Color: gouache on colored paper. The paper is the body of the thing and its shadow; the brush adds the lights, one deep dark and an accent, thick, matte and opaque, in flat strokes that run dry at their end.
Every thing stands on its own piece of paper, torn closely along it, the pale inside of the paper showing where it was pulled toward the hand.
  python3 -W ignore tools/styles/try.py gouache <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
import icons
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


star = lambda x, y, r, t=0: np.array([(x + q * math.sin(a), y - q * math.cos(a)) for i in range(10) for q, a in ((r if i % 2 == 0 else r * .42, math.radians(36 * i + t)),)])


def maps(s):                                                 # which way
    s.area("M50 12H59V100H50Z", "cork", 90); s.area("M55.5 12H59V100H55.5Z", "rust", 90); s.dot(54.5, 10, 5.4, "mustard")
    s.area("M26 18H82L97 28L82 38H26Z", "cream", 0); s.line("M34 28H72", "ink", 3.4); s.area("M82 45H26L10 55L26 65H82Z", "tomato", 0); s.line("M28 49H76", "coral", 3, 2.4, .5); s.line("M34 57H74", "cream", 3.4); s.area("M30 72H80L94 81.5L80 91H30Z", "mustard", 0); s.line("M38 81.5H70", "ink", 3.4); s.area("M24 104Q32 92 54 94Q78 92 86 104Z", "mint", 0, (30, 98, 92, 98))


def clock(s):                                                # it rings at seven
    s.line("M34 88L24 102M74 88L84 102", "ink", 6); s.area("M12 34Q12 14 32 12Q40 12 43 18L18 42Q12 40 12 34Z", "mustard", 130); s.area("M96 34Q96 14 76 12Q68 12 65 18L90 42Q96 40 96 34Z", "mustard", 50); s.line("M18 32Q18 20 30 17", "lemon", 4, 3, .6); s.line("M54 22V9", "ink", 4); s.dot(54, 7, 5, "ink")
    s.form(ring_(54, 60, 37)); s.line([ring_(54, 60, 33.5)[22:36]], "coral", 5, 3.4, .6); s.line([ring_(54, 60, 33.5)[-2:] , ring_(54, 60, 33.5)[:12]][1:], "wine", 5, 4); s.area(ring_(54, 60, 27), "cream", (54, 60)); [s.line([np.array([(54 + 20 * math.sin(t), 60 - 20 * math.cos(t)), (54 + 24.6 * math.sin(t), 60 - 24.6 * math.cos(t))])], "ink", 3) for t in np.radians(np.arange(0, 360, 90))]
    s.line("M54 60L45 76", "ink", 5.4, 4); s.line("M54 60V40", "ink", 4.2, 3); s.dot(54, 60, 4.4, "tomato")


def video(s):                                                # a film is being made
    for x in (26, 56, 86): s.line(f"M55 72L{x} 108", "cork" if x < 80 else "rust", 5.4, 4)
    for x, y, r in ((33, 20, 17.5), (70, 22, 15)): s.area(ring_(x, y, r), "ink", (x, y)); s.line([ring_(x, y, r * .82)[24:36]], "rose", 2.4, 1.8, .6); [s.dot(x + r * .5 * math.sin(t), y - r * .5 * math.cos(t), r * .2, "cream") for t in np.radians((0, 72, 144, 216, 288))]; s.dot(x, y, r * .16, "mustard")
    s.form("M20 40H80V74H20Z"); s.area("M21 41H42V73H21Z", "rose", 90, (24, 56, 44, 60)); s.area("M70 41H80V73H64Q71 58 70 41Z", "grape", 90); s.area("M80 48H88L101 41V71L88 65H80Z", "ink", 90); s.line("M97.5 45V67", "sky", 3); s.area("M8 44H20V54H8Z", "ink", 0); s.dot(54, 57, 8.6, "mustard"); s.line("M54 57L64 66", "cream", 3.4); s.dot(65, 67, 3.4, "tomato"); s.area("M42 73H68V79H42Z", "ink", 0)


def files(s):                                                # everything where it belongs
    f_ = "M28 20H50L55 27H82V96H28Z"
    for t, c, e in ((-30, "cobalt", "sky"), (-14, "cream", "tomato"), (2, "tomato", "coral")): q = lambda d, t=t: turned(d, t, (54, 104)); s.area(q(f_), c, 90 + t); s.line(q("M31 24H48"), e, 4, 3.4)
    q = lambda d: turned(d, 18, (54, 104)); s.area(q("M25 18H50L55 25H84V98H25Z"), "ink", 108); s.area(q("M27 21H49L54 28H82V98H27Z"), "mustard", 108); s.area(q("M28 32H50V96H28Z"), "lemon", 108, (32, 60, 54, 64)); s.area(q("M36 42H66V56H36Z"), "cream", 18); s.line(q("M41 49H60"), "ink", 3); s.area(q("M74 32H81V96H68Q76 66 74 32Z"), "rust", 108)


def store(s):                                                # market day
    s.area("M14 38H21V98H14ZM87 38H94V98H87Z", "ink", 90); s.area("M16 39H92V67H16Z", "ink", 0)
    for x, y, r, c in ((30, 60, 7, "tomato"), (43, 61, 7, "tomato"), (36.5, 51, 6.6, "coral"), (57, 60, 6.6, "mustard"), (68, 61, 6.6, "lemon"), (79, 60, 6.8, "mint")): s.dot(x, y, r, c)
    s.form("M12 66H96V100H12Z"); s.area("M12 66H96V74H12Z", "cream", 0); s.area("M14 74H40V99H14Z", "cream", 90, (18, 86, 46, 88)); s.area("M84 74H95V99H76Q86 88 84 74Z", "brick", 90); s.line("M48 80V94M60 80V94M72 80V94", "brick", 2.4)
    for i in range(6):
        a, b = 24 + 10 * i, 34 + 10 * i; p, q = 8 + 15.34 * i, 8 + 15.34 * (i + 1); c = ("tomato", "cream")[i % 2]; s.dot((p + q) / 2, 35, 7.9, c, way=90); s.area(f"M{a} 8H{b}L{q} 35H{p}Z", c, 90)


def notes(s):                                                # the first line is written
    s.area("M30 4H78V44H30Z", "cream", 90); s.area("M70 4H78V44H64Q70 26 70 4Z", "ice", 90); s.line("M37 13H66M37 21H70M37 29H56", "ink", 2.8); s.area("M14 38H94V50H14Z", "ink", 0); s.line("M20 41.6H62", "sky", 2.4, 2, .6); s.area("M7 39H15V49H7ZM93 39H101V49H93Z", "tomato", 90)
    s.form("M20 49H88L101 98H7Z"); s.area("M21 50H46L36 68L28 97H9Z", "ice", 104, (18, 74, 44, 80)); s.area("M80 50H87L99 97H88Z", "wave", 76); s.area("M27 62H81L89 90H19Z", "ink", 0)
    for j, (y, n, w) in enumerate(((68.5, 6, 45), (76.2, 6, 51), (84, 5, 48))): [s.dot(54 - w / 2 + w * i / (n - 1), y, 2.9, "tomato" if (j, i) == (0, 5) else "cream") for i in range(n)]


def calculator(s):                                           # the sum comes out on top
    s.line("M84 74L98 34", "ink", 5); s.dot(99, 30, 6.4, "tomato"); s.area("M30 40V14Q32 4 42 4H70V40Z", "cream", 90); s.area("M30 14Q32 4 42 4Q38 8 38 16Z", "blush", 90); s.line("M44 15H62M50 23H62M44 31H62", "ink", 2.8)
    s.form("M20 38H80L90 100H10Z"); s.area("M21 39H40L32 99H12Z", "lemon", 98, (20, 70, 40, 74)); s.area("M74 39H80L89 99H76Z", "rust", 82); s.area("M26 42H74V51H26Z", "ink", 0); s.line("M44 46.6H69", "lemon", 3); s.area("M10 98H90V104H10Z", "ink", 0)
    for j, y in enumerate((62, 75, 88)): [s.area(ring_(x + (x - 50) * j * .06, y, 5.3), "tomato" if (i, j) == (3, 2) else "ink" if i == 3 else "cream", 20, wob=.5) for i, x in enumerate((29, 43, 57, 71))]


def games(s):                                                # your move
    s.area("M18 88Q20 66 38 54Q28 58 18 54Q10 50 14 41L32 24Q33 14 40 6L47 16Q70 22 70 52Q68 74 72 88Z", "cream", 76); s.area("M56 24Q71 32 70 52Q68 74 72 88H52Q60 70 60 52Q62 36 56 24Z", "sky", 80); s.line("M47 15Q64 20 66 42Q68 56 64 72", "ink", 5, 3.4, .7); s.dot(36, 31, 3, "ink"); s.dot(18.6, 47, 1.9, "ink"); s.line("M22 54Q30 52 34 47", "ink", 2.2); s.area("M10 87H78V101H10Z", "ink", 0); s.line("M15 91H48", "sky", 3, 2.4, .5)
    s.area("M85 66H97L103 92H79Z", "tomato", 90); s.dot(91, 57, 11, "tomato"); s.line("M84 55Q86 49 91 48.6", "coral", 3, 2, .6); s.area("M80 66H102V71H80Z", "wine", 0); s.area("M74 90H106V101H74Z", "wine", 0)


def health(s):                                               # the doctor listens
    s.line("M24 14Q16 40 42 50Q68 40 60 14", "ink", 4.6); s.line("M42 49V66Q44 98 66 96Q84 94 82 70", "ink", 6); s.line("M22 14L30 7M62 14L54 7", "ink", 4.4); s.dot(31, 7, 4.4, "tomato"); s.dot(53, 7, 4.4, "tomato"); s.dot(42, 50, 5.4, "cobalt")
    s.area(ring_(82, 54, 21), "ink", (82, 54)); s.area(ring_(82, 54, 16), "cream", (82, 54)); s.area(ring_(82, 54, 9.6), "tomato", (82, 54)); s.line([ring_(82, 54, 6.4)[24:35]], "coral", 2.6, 1.8, .6); s.line("M47 72Q50 88 62 90", "sky", 2.2, 1.6, .5)


def contacts(s):                                             # everyone I know, from A on
    s.area("M2 24Q30 16 54 27Q78 16 106 24V96Q78 90 54 101Q30 90 2 96Z", "ink", 0)
    for i, c in enumerate(("tomato", "mustard", "pine", "plum")): s.area(f"M94 {27 + 15 * i}H109V{41 + 15 * i}H94Z", c, 0)
    s.area("M6 21Q32 13 53 25V94Q32 82 6 89Z", "cream", 4); s.area("M102 21Q76 13 55 25V94Q76 82 102 89Z", "cream", -4); s.area("M53 25V94Q46 88 40 86Q47 60 44 21Z", "ice", 90); s.area("M55 25V94Q59 90 64 88Q58 58 60 22Z", "sky", 90)
    s.dot(26, 38, 8.4, "tomato"); s.area("M12 64Q12 49 26 49Q40 49 40 64Q26 61 12 64Z", "tomato", 0); s.line("M14 73Q26 70 38 73", "ink", 3); s.line("M67 36Q80 32 94 34M67 48Q80 44 94 46M67 60Q80 56 94 58M67 72Q76 69 84 69", "ink", 3)


def wallet(s):                                               # what I have on me
    s.area("M20 20L80 8L86 44H24Z", "cream", -10); s.area("M32 28L94 20L94 48H34Z", "mint", -6); s.dot(66, 31, 6.4, "pine"); s.line("M42 34L50 33M82 28L89 27", "pine", 3)
    s.form("M14 40H94Q101 40 101 47V93Q101 101 94 101H14Q7 101 7 93V47Q7 40 14 40Z"); s.area("M14 41H44V100H14Q8 100 8 93V47Q8 41 14 41Z", "mint", 90, (14, 70, 46, 74)); s.area("M8 88Q54 94 100 86V93Q100 100 94 100H14Q8 100 8 93Z", "moss", 0); s.line("M16 47H92", "cream", 2.4); s.area("M72 60H106V80H72Q64 70 72 60Z", "mustard", 0); s.line("M75 64H100", "lemon", 3, 2.4, .5); s.dot(77, 71, 4.2, "ink")


def bank(s):                                                 # it has stood here for long
    s.area("M12 40H96V86H12Z", "night", 90); s.area("M54 6L104 34H4Z", "cream", 0); s.area("M54 6L104 34H84L52 14Z", "sky", 28); s.dot(54, 24, 7.4, "mustard"); s.area("M7 33H101V42H7Z", "cream", 0); s.line("M8 41.6H100", "ink", 2.4)
    for x in (14, 32, 65, 83): s.area(f"M{x} 44H{x + 11}V85H{x}Z", "cream", 90); s.area(f"M{x + 6} 44H{x + 11}V85H{x + 6}Z", "sky", 90, (x + 11, 60, x + 3, 62))
    s.area("M47 58Q54 48 61 58V86H47Z", "tomato", 90); s.dot(57.6, 73, 1.8, "mustard"); s.area("M7 85H101V93H7Z", "cream", 0); s.area("M1 93H107V102H1Z", "ice", 0); s.line("M4 93H104", "ink", 1.8)


def shopping(s):                                             # from the market, in a net
    s.line("M22 46Q30 6 54 6Q78 6 86 46", "cream", 4.4); s.area("M60 60L70 14Q76 6 80 14L84 4Q92 6 88 18L98 14Q102 22 92 32L74 64Z", "mint", 106); s.line("M72 56L86 14", "pine", 2.4); s.line("M66 54L76 18", "cream", 3, 2, .5); s.form("M18 44H90Q100 84 74 102H34Q8 84 18 44Z")
    for x, y in ((32, 60), (55, 57), (77, 62), (42, 80), (67, 81)): s.dot(x, y, 12.6, "#EE8428"); s.line([ring_(x, y, 8.6)[25:34]], "lemon", 3, 2, .5)
    for i in range(-3, 4): s.line(f"M{54 + i * 11.4} 45Q{54 + i * 13 + 14} 74 {54 + i * 5 + 9} 101", "cream", 1.7); s.line(f"M{54 + i * 11.4} 45Q{54 + i * 13 - 14} 74 {54 + i * 5 - 9} 101", "cream", 1.7)
    s.line("M17 45H91", "cream", 4.4)


def food(s):                                                 # sunny side up
    s.line("M70 72L102 104", "ink", 11, 9); s.line("M76 76L98 98", "coral", 2.6, 2, .6); s.area(ring_(45, 46, 41), "ink", (45, 46)); s.area(ring_(45, 46, 34), "tomato", (45, 46)); s.line([ring_(45, 46, 37.4)[25:37]], "coral", 3, 2.4, .6)
    s.area("M22 40Q20 24 36 24Q44 14 56 22Q72 24 70 40Q78 52 66 60Q60 74 46 68Q30 74 26 60Q14 54 22 40Z", "cream", 30); s.area("M70 40Q78 52 66 60Q60 74 46 68Q60 62 62 50Q68 48 70 40Z", "blush", 60); s.dot(44, 45, 12.4, "mustard"); s.line([ring_(44, 45, 8)[25:35]], "lemon", 3.4, 2.4, .6); [s.dot(x, y, 1.5, "ink") for x, y in ((62, 34), (56, 60), (30, 57))]


def flights(s):                                              # up, and round to the left
    A, s.A = s.A, lambda d: turned(d, 18, (54, 54)); s.area("M48 42H64L78 6H66Z", "ice", 110); s.area("M12 52Q14 41 36 40L80 45L96 22H106L102 52Q70 68 28 66Q12 64 12 52Z", "tomato", 4); s.area("M13 51Q15 42 36 41L82 46L78 51Q46 46 13 51Z", "coral", 4); s.area("M16 60Q50 64 102 48L102 53Q70 68 28 66Q19 65 16 60Z", "wine", 172); s.area("M40 41Q44 29 56 31L68 44Z", "ink", 10); s.line("M45 38Q48 34 54 35", "ice", 2.6, 2, .6)
    s.area("M36 54H62L48 100H34Z", "cream", 100); s.area("M52 54H62L48 100H42Z", "ice", 100); s.area("M86 46H104L108 56H92Z", "cream", 10); s.line("M8 32V74", "ink", 4, 4); s.dot(9, 53, 5, "mustard"); s.A = A


def travel(s):                                               # the great ship comes in
    s.area("M50 4H60V22H50Z", "mustard", 90); s.area("M49 -2H61V6H49Z", "ink", 0); s.line("M62 0Q72 -6 84 0Q92 4 100 -2", "cream", 5, 3, .5); s.area("M42 20H68V32H42Z", "cream", 0); s.area("M32 31H78V47H32Z", "cream", 0); s.area("M68 31H78V47H62Q68 40 68 31Z", "blush", 90); s.line("M47 26H63", "ink", 3); s.line("M37 39H73", "ink", 3.4)
    s.area("M18 45Q54 52 90 45L78 94H30Z", "ink", 80); s.area("M54 49Q74 49 90 45L78 94H54Z", "night", 100); s.line("M20 46Q54 53 88 46", "cream", 3); s.line("M54 52V92", "coral", 2.6); [s.dot(x, y, 2.2, "lemon") for x, y in ((32, 59), (42, 61), (66, 61), (76, 59))]
    s.area("M2 90Q14 80 28 88Q40 95 54 86Q68 95 80 88Q94 80 106 90L104 102Q92 96 80 102Q66 107 54 101Q42 107 28 102Q16 96 4 102Z", "sky", 0); s.line("M22 90Q38 98 54 87Q70 98 86 90", "cream", 4, 3); s.line("M12 97Q22 93 32 98M74 99Q86 94 96 97", "cobalt", 2.6)


def car(s):                                                  # small enough for every gap
    s.area("M18 82H36V101H18ZM72 82H90V101H72Z", "ink", 0); s.form("M12 70Q12 58 20 52Q24 16 54 14Q84 16 88 52Q96 58 96 70V88H12Z"); s.area("M14 70Q14 60 22 54Q26 18 52 16Q36 26 32 52Q26 64 28 86H14Z", "cream", 96, (18, 60, 38, 62)); s.area("M88 54Q95 60 95 70V87H82Q88 70 82 56Z", "brick", 90)
    s.area("M29 48Q32 27 54 26Q76 27 79 48Q54 53 29 48Z", "ink", 0); s.area("M33 45.6Q36 31 50 30Q42 36 42 47Z", "sky", 110); s.line("M56 47L68 34", "ice", 2.4); [(s.dot(x, 65, 9.4, "ink"), s.dot(x, 65, 6.6, "lemon"), s.dot(x - 1.6, 63, 2.2, "cream")) for x in (26, 82)]; s.area("M42 60H66L62 74H46Z", "tomato", 0); s.line("M50 67H58", "cream", 2.6); s.area("M9 80H99V88H9Z", "cream", 0); s.line("M12 88H96", "ink", 2.2)


def train(s):                                                # by steam
    [s.dot(x, y, r, "cream") for x, y, r in ((31, 7, 7), (43, 1, 8.4), (58, 2, 9), (74, 0, 7.6), (88, 3, 5.4))]; s.line("M34 6Q48 -2 66 2", "rose", 3, 2, .4); s.area("M20 16H42V23H38V42H24V23H20Z", "ink", 90); s.area("M47 42Q47 31 54 31Q61 31 61 42Z", "mustard", 90)
    s.form("M12 40H68V72H12Z"); s.area("M13 41H66V50Q40 48 13 54Z", "rose", 0, (30, 42, 38, 58)); s.line("M25 41V71M45 41V71", "mustard", 3); s.area("M66 26H100V76H66Z", "tomato", 90); s.area("M90 26H100V76H86Q92 52 90 26Z", "wine", 90); s.area("M72 33H88V49H72Z", "sky", 0); s.area("M61 18H105V27H61Z", "ink", 0); s.area("M8 70H103V79H8Z", "ink", 0); s.dot(12, 48, 5, "lemon"); s.area("M14 78L2 96H18Z", "tomato", 60)
    for x, y, r in ((30, 88, 12), (55, 88, 12), (84, 85, 15)): s.area(ring_(x, y, r), "ink", (x, y)); s.area(ring_(x, y, r * .7), "tomato", (x, y)); s.line([ring_(x, y, r * .55)[25:35]], "coral", 2, 1.6); s.dot(x, y, r * .26, "cream")
    s.line("M30 89H78", "cream", 3)


def fitness(s):                                              # laces flying
    A, s.A = s.A, lambda d: turned(d, 11, (54, 60), .97); s.form("M12 42Q18 34 26 39Q36 49 46 43L53 36Q59 37 64 46Q74 60 94 63Q107 67 107 80V86H8Q5 60 12 42Z"); s.area("M13 43Q18 37 26 42Q36 52 47 47Q52 62 70 72L58 84H9Q7 60 13 43Z", "sky", 24, (22, 54, 74, 84)); s.area("M11 45Q18 32 27 38Q37 48 47 42L50 48Q38 56 25 48Q18 44 13 50Z", "ink", 0); s.area("M9 58Q22 60 27 82H7Q6 70 9 58Z", "tomato", 80); s.area("M88 63Q106 66 107 80L84 82Q80 70 88 63Z", "cream", 30)
    s.area("M5 80Q40 87 72 83Q94 81 108 74Q112 90 98 95Q58 101 14 98Q2 96 5 80Z", "cream", 0); s.area("M5 91Q58 97 109 85Q107 93 98 95Q58 101 14 98Q5 97 5 91Z", "tomato", 0); s.line("M49 58L61 46M57 65L69 54M66 71L78 60", "cream", 3.8)
    s.line("M56 40Q50 20 32 24Q16 28 4 12", "mustard", 4, 3); s.line("M56 40Q62 14 44 6Q32 2 30 -6", "mustard", 4, 3); s.dot(56, 40, 4, "mustard"); s.A = A


def news(s):                                                 # to be read in a cafe
    A, s.A = s.A, lambda d: turned(d, 9, (54, 54), .84, (0, 3)); s.area("M30 10L104 22V98L30 92Z", "blush", 90); s.area("M22 10L96 13V91L22 95Z", "cream", 90); s.area("M84 13L96 13V91L80 92Q88 54 84 13Z", "blush", 90, (97, 50, 74, 52)); s.line("M34 23L86 24", "ink", 7); s.area("M34 35L58 35.4V60L34 60.6Z", "cobalt", 0); s.area("M34 60.6L43 47L49 54L53 49L58 60Z", "tomato", 0)
    s.line("M65 38H87M65 46H87M65 54H87M34 69H58M34 77H58M65 62H87M65 70H87M65 78H80M34 85H52", "ink", 2.4); s.line("M20 -4V106", "rust", 8); s.line("M18.6 0V100", "cork", 3, 3, .7); s.dot(20, -5, 6, "tomato"); s.A = A


def books(s):                                                # the leaf is turning
    s.area("M2 80Q34 74 54 90Q74 74 106 80V91Q74 86 54 102Q34 86 2 91Z", "ink", 0); s.area("M54 90Q36 74 6 80V33Q36 28 54 44Z", "cream", 6); s.area("M54 90Q72 74 102 80V33Q72 28 54 44Z", "cream", -6); s.area("M54 90Q46 82 38 79Q44 56 38 34Q48 38 54 44Z", "blush", 90)
    s.line("M14 44Q24 41 34 44M14 53Q24 50 35 53M14 62Q24 59 35 62M14 71Q22 68 30 70", "ink", 2.8); s.area("M54 90Q52 48 76 14Q90 16 92 26Q70 52 54 90Z", "blush", 108); s.area("M54 90Q46 48 56 6Q70 4 76 12Q56 46 54 90Z", "cream", 94); s.area("M56 52Q60 26 72 11L76 12Q56 46 54 90Z", "coral", 100, (76, 20, 58, 40)); s.line("M66 92Q70 98 66 110", "mustard", 5, 5)


def recorder(s):                                             # side one
    s.line("M34 84Q20 112 50 108Q88 106 74 84", "ink", 3); A, s.A = s.A, lambda d: turned(d, -7, (54, 54)); s.form("M8 22H100Q104 22 104 26V84Q104 88 100 88H8Q4 88 4 84V26Q4 22 8 22Z"); s.area("M5 23H28V87H5Z", "ice", 90, (8, 50, 32, 54)); s.area("M96 23H103V87H90Q97 60 96 23Z", "wave", 90); s.area("M15 30H93V70H15Z", "cream", 0); s.area("M15 30H93V38H15Z", "tomato", 0); s.line("M22 45H64", "ink", 2.8)
    s.area("M26 51H82V67H26Z", "ink", 0); [(s.dot(x, 59, 6.6, "cream"), s.dot(x, 59, 2.6, "ink")) for x in (36, 72)]; s.area("M45 53H56V65H45Z", "rust", 90); s.area("M28 88L33 76H75L80 88Z", "ink", 0); s.dot(44, 82, 2.4, "sky"); s.dot(64, 82, 2.4, "sky"); s.A = A


def podcasts(s):                                             # hung up when the talk is over
    s.area("M44 -4H64V4H44Z", "mustard", 0); s.line("M24 70Q16 18 54 18Q92 18 84 70", "cream", 9, 9); s.line("M31 60Q26 27 54 26Q82 27 77 60", "ink", 4); s.line("M54 2V20Q54 30 64 28Q70 26 70 18", "mustard", 5.4, 4.4)
    for x, z in ((22, 1), (86, -1)): s.area(ring_(x + 9 * z, 72, 8, 19), "ink", 90); s.area(ring_(x, 72, 12.4, 18), "tomato", 90)
    s.line("M14 78Q12 64 20 58", "coral", 4, 3, .6); s.area("M88 54Q99 60 98 74Q96 88 86 90Q92 72 88 54Z", "wine", 90); s.line("M22 90Q22 106 40 104Q58 100 70 106", "mustard", 3, 2.6)


def radio(s):                                                # the kitchen dances
    s.line("M84 36L102 2", "cream", 3); s.dot(102.5, 1, 3.6, "mustard"); s.line("M24 38V24Q24 16 32 16H70Q78 16 78 24V38", "ink", 6); s.form("M14 34H94Q100 34 100 40V94H8V40Q8 34 14 34Z"); s.area("M9 40Q9 35 14 35H30V93H9Z", "coral", 90, (12, 64, 34, 66)); s.area("M92 35Q99 36 99 41V93H84Q93 66 92 35Z", "wine", 90); s.area("M8 92H100V100H8Z", "ink", 0)
    s.area(ring_(37, 64, 22), "cream", (37, 64)); s.area(ring_(37, 64, 17), "ink", (37, 64)); [s.dot(37 + r * math.cos(t), 64 + r * math.sin(t), 1.9, "cream") for r, n in ((0, 1), (6.4, 6), (12.6, 12)) for t in np.linspace(0, 2 * math.pi, n, False)]; s.area("M65 44H93V57H65Z", "cream", 0); s.line("M70 47V54M75 47V52M80 47V54M88 47V52", "ink", 1.6); s.line("M84.4 45V56", "tomato", 2.4); s.dot(71, 75, 6.4, "mustard"); s.dot(87, 75, 6.4, "mustard")


def tv(s):                                                   # the evening programme
    s.area("M47 74H61Q62 94 84 101H24Q46 94 47 74Z", "cream", 90); s.area("M56 74H61Q62 94 84 101H60Q56 90 56 74Z", "tomato", 90); s.area("M22 99H86V105H22Z", "ink", 0); s.form(ring_(54, 42, 43, 40)); s.line([ring_(54, 42, 38, 35)[24:38]], "cream", 7, 5, .6); s.line([ring_(54, 42, 38, 35)[1:12]], "brick", 7, 6)
    s.area("M26 24Q54 14 82 24Q89 42 82 60Q54 69 26 60Q19 42 26 24Z", "ink", 0); s.area("M30 27Q54 19 78 27Q84 42 78 56Q54 63 30 56Q24 42 30 27Z", "cobalt", 0); s.dot(66, 36, 6.6, "lemon"); s.area("M27 50Q40 38 52 48Q64 56 80 48Q80 54 78 56Q54 63 30 56Z", "pine", 8); s.line("M33 40Q33 32 40 29", "ice", 3.4, 2.4, .6); s.dot(54, 72.6, 3.4, "tomato")


def translate(s):                                            # one thing, two words
    s.line("M54 2V108", "cork", 6); s.line("M56 4V106", "rust", 2.4); s.dot(54, 1, 6, "mustard"); s.area("M52 12Q36 4 22 12Q12 17 2 12V52Q12 57 22 52Q36 44 52 52Z", "tomato", 4); s.area("M56 40Q70 32 84 40Q96 45 106 40V82Q96 87 84 82Q70 74 56 82Z", "mustard", 4); s.area("M52 12Q46 8 40 8V48Q46 49 52 52Z", "wine", 90); s.area("M56 40Q62 36 68 36V77Q62 78 56 82Z", "rust", 90)
    s.line("M14 45L25 18L36 43", "cream", 5); s.line("M18.6 36H32", "cream", 4.4); s.line("M87 42V48", "ink", 4.4); s.line("M74 51H101", "ink", 4.4); s.line("M96 51Q91 68 74 76", "ink", 4.4); s.line("M79 51Q84 68 101 76", "ink", 4.4)


def school(s):                                               # an apple for the teacher
    s.area("M8 84H98V103H8Z", "cobalt", 0); s.area("M22 88H98V99H22Z", "cream", 0); s.line("M26 92H96M26 95.6H92", "sky", 1.2); s.line("M10 87H60", "sky", 2.4, 2, .5); s.area("M16 64H90V84H16Z", "tomato", 0); s.area("M16 68H76V80H16Z", "cream", 0); s.line("M18 72.6H74M18 76H70", "blush", 1.2); s.line("M20 66H70", "coral", 2, 1.6, .5)
    s.form("M54 22Q68 12 80 24Q90 38 78 56Q68 68 54 63Q40 68 30 56Q18 38 28 24Q40 12 54 22Z"); s.area("M53 24Q40 14 29 25Q20 38 31 55Q40 66 52 62Q40 44 53 24Z", "mint", 96, (30, 38, 56, 42)); s.area("M80 26Q88 38 77 55Q68 66 56 62Q76 50 80 26Z", "moss", 70); s.line("M31 40Q30 30 37 26", "cream", 4.4, 3, .6); s.line("M54 24Q53 12 60 4", "ink", 4, 3); s.area("M59 12Q68 0 84 6Q76 18 59 12Z", "mint", -14); s.line("M62 11.4L78 7.6", "pine", 1.6)


def drawing(s):                                              # all colors ready
    s.form("M54 12Q102 12 104 50Q104 70 82 68Q68 68 72 82Q74 100 50 100Q6 98 4 56Q6 14 54 12Z"); s.area("M54 14Q100 14 102 50Q102 68 82 66Q65 66 70 82Q72 98 50 98Q8 96 6 56Q8 16 54 14Z", "cream", 24, (30, 34, 118, 122)); s.area(ring_(56, 80, 7, 8.6), "plum", 0)
    for x, y, r, c in ((24, 54, 9.4, "tomato"), (34, 32, 9.4, "mustard"), (56, 25, 9, "pine"), (78, 31, 9, "sky"), (28, 76, 8.6, "cobalt")): s.area(turned(ring_(x, y, r, r * .8), 20, (x, y)), c, 30); s.line([ring_(x, y, r * .5)[25:33]], "cream", 1.8, 1.2)
    s.line("M103 106L73 62", "rust", 6.4, 5); s.line("M102 102L78 67", "cork", 2.2, 2, .7); s.line("M75 65L68 55", "mustard", 7.4, 7.4); s.area("M71 57L64 60Q56 52 57 41Q67 46 72 55Z", "tomato", 55)


def recipes(s):                                              # crushed by hand
    for d, c in (("M40 50Q18 40 14 16Q36 20 44 48Z", "pine"), ("M38 52Q14 56 2 40Q22 32 42 48Z", "moss"), ("M44 48Q36 26 46 8Q58 24 50 48Z", "mint")): s.area(d, c, 60)
    s.line("M40 46Q28 34 18 20M36 49Q22 46 8 41", "mint", 1.8); s.line("M47 44V16", "pine", 1.8); s.line("M60 56L88 12", "cream", 10, 11); s.line("M64 56L92 14", "blush", 4); s.dot(90, 9, 8.4, "cream")
    s.form("M10 50H98Q98 84 68 92V97H40V92Q10 84 10 50Z"); s.area("M12 52H44Q40 76 50 90H42Q14 82 12 52Z", "lemon", 90, (20, 66, 48, 72)); s.area("M84 52H96Q96 82 66 91Q84 74 84 52Z", "rust", 100); s.area("M6 46H102V57H6Z", "cream", 0); s.line("M8 57H100", "ink", 2.4); s.area("M30 95H78V104H30Z", "ink", 0)


def tickets(s):                                              # one ride on the big wheel
    s.form(ring_(54, 46, 38)); s.line("M54 48L26 104M54 48L82 104", "ink", 6.4, 7); s.area("M12 101H96V108H12Z", "ink", 0); s.line([np.roll(ring_(54, 46, 36), -3, 0)[np.arange(50) % 48]], "cream", 5); s.line([np.roll(ring_(54, 46, 19), -3, 0)[np.arange(50) % 48]], "coral", 2.6)
    T = np.radians(np.arange(0, 360, 45) + 22.5); [s.line([np.array([(54, 46), (54 + 36 * math.cos(t), 46 + 36 * math.sin(t))])], "cream", 2.4) for t in T]; s.dot(54, 46, 8, "mustard"); s.dot(54, 46, 3, "ink")
    for t, c in zip(T, ("sky", "mustard", "cobalt", "mint", "mustard", "sky", "pine", "coral")): x, y = 54 + 39 * math.cos(t), 45 + 39 * math.sin(t); s.area(f"M{x - 9} {y + 1}H{x + 9}Q{x + 8} {y + 12} {x} {y + 12}Q{x - 8} {y + 12} {x - 9} {y + 1}Z", c, 0, wob=.6); s.line(f"M{x - 7} {y - 4}V{y + 2}M{x + 7} {y - 4}V{y + 2}", "ink", 1.8); s.area(f"M{x - 10} {y - 2}Q{x} {y - 13} {x + 10} {y - 2}Z", "ink", 0, wob=.6)


def flashlight(s):                                           # under the blanket
    A, s.A = s.A, lambda d: turned(d, 42, (54, 54), .78, (-9, 9)); s.area("M31 18L4 -16L28 -22L44 18Z", "lemon", 70); s.area("M46 18L42 -28H66L62 18Z", "cream", 90); s.area("M64 18L80 -22L104 -16L77 18Z", "lemon", 110)
    s.form("M30 32H78L67 54V104H41V54Z"); s.area(ring_(54, 27, 28, 8.4), "ink", 0); s.area(ring_(54, 25.6, 21, 4.8), "lemon", 0); s.area("M28 35Q54 44 80 35L68 55H40Z", "cream", 90); s.area("M66 39L80 35L68 55H58Q64 48 66 39Z", "sky", 100)
    s.area("M43 55H52V103H43Z", "sky", 90, (45, 78, 56, 80)); s.area("M61 55H65V103H56Q62 78 61 55Z", "night", 90); s.area("M39 53H69V60H39Z", "mustard", 0); s.area("M49 66H59V80H49Z", "tomato", 90); s.area("M40 98H68V109H40Z", "ink", 0); s.A = A


def compass(s):                                              # in my hand
    s.form("M34 60H82Q90 78 76 92V100H40V90Q26 78 34 60Z"); s.area("M34 78Q40 90 42 100H40V90Q32 84 30 74Z", "blush", 90); s.area("M36 95H80V110H36Z", "cobalt", 0); s.line("M38 99H62", "sky", 2.6, 2, .5)
    s.dot(56, 3, 6, "mustard"); s.dot(56, 3, 2.6, "ink"); s.area(ring_(56, 40, 33), "mustard", (56, 40)); s.line([ring_(56, 40, 30)[25:36]], "lemon", 3.6, 3, .6); s.area(ring_(56, 40, 26), "cream", (56, 40)); [s.line([np.array([(56 + 19 * math.sin(t), 40 - 19 * math.cos(t)), (56 + 23.6 * math.sin(t), 40 - 23.6 * math.cos(t))])], "ink", 2.8) for t in np.radians((0, 90, 180, 270))]
    s.area(turned("M56 19L62 40H50Z", 35, (56, 40)), "tomato", 125); s.area(turned("M56 61L50 40H62Z", 35, (56, 40)), "ink", 125); s.dot(56, 40, 3, "mustard")
    for i, (x, y) in enumerate(((29, 36), (30, 48), (33, 60), (38, 71))): s.line(f"M{x - 10} {y + 5}L{x} {y + 1}", "brick", 11, 11); s.dot(x + .6, y + .8, 5.6, "brick"); s.line(f"M{x - 10} {y + 3.6}L{x} {y}", "blush", 9.4, 9.4); s.dot(x, y, 4.8, "blush")
    s.line("M80 82Q90 74 84 58", "brick", 12, 11.4); s.line("M78 82Q88 73 82.6 58", "blush", 10.6, 10); s.dot(82, 57, 5.2, "blush")


def scanner(s):                                              # beep
    s.form("M18 16Q54 26 90 16V94Q54 108 18 94Z"); s.area("M19 18Q26 21 34 22V100Q26 98 19 94Z", "cream", 90, (20, 60, 38, 60)); s.area("M89 18Q84 20 78 21V99Q84 98 89 94Z", "wave", 90); s.area("M18 32Q54 42 90 32V80Q54 92 18 80Z", "pine", 4); s.area(ring_(54, 14, 36, 9), "cream", 0); s.area(ring_(54, 14, 29, 6), "ice", 0); s.line("M34 13Q50 9 66 10", "wave", 2)
    [s.dot(x, y, 5.4, "mint") for x, y in ((28, 50), (38, 56), (28, 64), (38, 70))]; s.area("M48 45Q66 45 83 41V75Q66 80 48 80Z", "cream", 0); [s.line(f"M{x} {49 - i * .5}V{75 - i * .5}", "ink", w) for i, (x, w) in enumerate(((53, 2), (57.6, 3.4), (62.6, 1.8), (66.6, 3.4), (71.4, 1.8), (75, 1.8), (79, 2.8)))]; s.line("M20 88Q54 101 88 88", "ink", 2.4)


def passwords(s):                                            # the key, and what is hidden
    s.form("M50 0Q80 2 80 30Q74 52 80 76Q80 106 50 108Q20 106 20 76Q26 52 20 30Q20 2 50 0Z"); s.area("M49 2Q22 4 22 30Q28 52 22 76Q23 98 40 104Q32 78 36 54Q34 22 49 2Z", "lemon", 94, (24, 50, 44, 54)); s.area("M78 32Q72 52 78 76Q78 100 58 105Q72 82 68 54Q70 40 78 32Z", "rust", 90); [s.dot(x, 27, 7, "ink") for x in (32.4, 50, 67.6)]; s.dot(50, 9.4, 2.6, "rust"); s.dot(50, 98, 2.6, "rust")
    s.area("M50 52Q59 52 59 61Q59 66 55 69L58 86H42L45 69Q41 66 41 61Q41 52 50 52Z", "ink", 90); s.line("M50 68H84", "cream", 7, 7); s.line("M52 70.4H82", "sky", 2.2); s.area("M56 62H61V75H56Z", "sky", 90); s.area(ring_(97, 68, 16, 17), "tomato", (97, 68)); s.area(ring_(98, 68, 8, 9), "ink", (98, 68)); s.line([ring_(97, 68, 12.2, 13)[25:36]], "coral", 3, 2, .6)


def security(s):                                             # nobody gets in
    A, s.A = s.A, lambda d: turned(d, 0, (54, 100), .9); s.line("M54 14V-8", "cream", 3); s.area("M55 -9L82 -3L55 6Z", "tomato", 10); s.form("M24 38H84V104H24Z"); s.form("M16 12H31V21H45V12H63V21H77V12H92V40H16Z"); s.area("M17 13H30V22H44V39H17Z", "cream", 0); s.area("M25 40H48V103H25Z", "rose", 90, (30, 70, 54, 74)); s.area("M78 13H91V39H74V22H78Z", "grape", 90); s.area("M76 40H83V103H68Q78 74 76 40Z", "grape", 90); s.area("M16 37H92V44H16Z", "ink", 0)
    s.area("M58 47H63V61H58Z", "ink", 90); s.area("M36 104V84Q37 68 54 68Q71 68 72 84V104Z", "ink", 90); s.line("M45 73V103M54 70V103M63 73V103", "mustard", 2.8); s.line("M38 84H70M37 94H71", "mustard", 2.8); s.line("M28 51H38M34 59H44", "cream", 2.8); s.area("M18 101H90V108H18Z", "ink", 0); s.A = A


def assistant(s):                                            # one word, and it is done
    s.area(star(24, 16, 13, -8), "mustard", 30); s.area(star(54, 5, 9, 12), "cream", 30); s.area(star(46, 26, 6, 0), "tomato", 30); s.line("M52 54L92 6", "ink", 6.4, 6); s.line("M84 15.6L93 4.8", "cream", 6.8, 6.4); s.line("M54 48L78 19", "sky", 1.8)
    s.form("M26 48H82L76 100Q54 106 32 100Z"); s.area("M27 50H46Q42 78 46 102Q38 102 33 99Z", "sky", 88, (32, 74, 52, 78)); s.area("M74 50H81L75 99Q68 102 60 102Q74 78 74 50Z", "night", 94); s.area("M27.6 62Q54 70 80.4 62L78.6 76Q54 84 29.4 76Z", "tomato", 0); s.line("M32 67Q42 70 54 70", "coral", 2.6, 2, .6); s.area(ring_(54, 48, 44, 10.4), "sky", 0); s.area(ring_(54, 47, 31, 6.4), "ink", 0); s.line("M50 47L57 38.6", "ink", 6)


def search(s):                                               # there it is
    for z in (0, 1):
        q = (lambda d: lines(d)) if not z else (lambda d: [p * (-1, 1) + (108, 0) for p in lines(d)]); s.form(q("M6 72L24 26H46L52 72Z")); s.area(q("M8 70L25 28H36L26 70Z" if not z else "M8 70L25 28H31L20 70Z"), "mint" if not z else "moss", 104 if not z else 76, *(((14, 50, 36, 56),) if not z else ())); s.area(q("M24 10H44V28H24Z"), "ink", 90); s.area(q("M21 8H47V15H21Z"), "cream", 0)
    s.area("M44 34H64V60H44Z", "ink", 90); s.dot(54, 40, 7.4, "mustard"); s.line("M50 40H58", "rust", 2)
    for x in (29, 79): s.area(ring_(x, 76, 25.4), "ink", (x, 76)); s.area(ring_(x, 76, 19.4), "wave", (x, 76)); s.area([ring_(x, 76, 19.4)[4:21]], "night", 0); s.line([ring_(x, 76, 13)[25:36]], "ice", 5, 3.4, .7); s.dot(x + 7, 84, 2.4, "ice")


def downloads(s):                                            # down goes the bucket
    s.area("M20 24H29V72H20ZM79 24H88V72H79Z", "cork", 90); s.area("M25 24H29V72H25ZM84 24H88V72H84Z", "rust", 90); s.area("M54 -4L102 30H6Z", "tomato", 34); s.area("M54 -4L58 -1L30 30H6Z", "coral", 144, (24, 14, 50, 26)); s.line("M8 30H100", "ink", 4); s.line("M22 40H98V50", "ink", 4.4); s.dot(98, 52, 4, "mustard"); s.area("M44 35H64V45H44Z", "rust", 0); s.line("M54 40V56", "ink", 2.6)
    s.area(ring_(54, 73, 38, 8), "ink", 0); s.line("M46 62Q54 48 62 62", "ink", 2.4); s.area("M43 60H65L62 78H46Z", "cobalt", 90); s.area("M43 60H51L52 78H46Z", "sky", 90); s.form("M16 73Q54 88 92 73V102H16Z"); s.area("M16 73Q54 88 92 73V80Q54 95 16 80Z", "cream", 0)
    for x, y, w, c in ((18, 86, 15, "cream"), (36, 90, 16, "brick"), (55, 91, 17, "cream"), (75, 87, 15, "brick"), (26, 97, 15, "brick"), (45, 99, 16, "cream"), (65, 98, 15, "brick")): s.area(f"M{x} {y}H{x + w}V{y + 6.4}H{x}Z", c, 0, wob=.7)
    s.area("M12 101H96V107H12Z", "ink", 0)


def cloud(s):                                                # as if one had come down
    s.area("M2 98Q30 78 60 82Q88 84 106 98V106H2Z", "pine", 170); s.line("M12 96Q34 84 58 86", "mint", 4, 3, .5); s.line("M44 64V88M54 66V88M74 66V89M84 62V89", "ink", 5.4)
    for x, y, r in ((46, 54, 16), (66, 58, 17), (84, 52, 15), (90, 38, 13), (78, 26, 15), (60, 22, 15), (44, 32, 15), (66, 42, 20)): s.dot(x, y, r, "cream")
    s.area("M34 60Q50 66 66 62Q84 64 97 48Q98 64 84 66Q76 76 64 74Q50 74 40 68Q34 66 34 60Z", "ice", 0); [s.line([ring_(x, y, r)[25:40]], "ice", 2.6, 2, .6) for x, y, r in ((62, 26, 9), (80, 30, 8.4), (72, 46, 9), (54, 44, 8.4))]
    s.area("M20 28Q32 24 38 34Q38 50 28 58Q18 62 13 54Q12 38 20 28Z", "ink", 80); s.area("M34 32Q46 30 50 40Q42 46 34 40Z", "ink", 20); s.area("M20 32Q8 34 8 42Q16 44 21 38Z", "ink", 160); [s.dot(x, y, r, "cream") for x, y, r in ((22, 25, 6.4), (31, 24, 7), (27, 19, 6))]; s.dot(21.4, 41, 2.3, "cream"); s.dot(31, 42, 2.3, "cream"); s.dot(20.8, 41.4, 1.1, "ink"); s.dot(30.4, 42.4, 1.1, "ink")


def home(s):                                                 # somebody is in
    s.area("M66 10H77V34H66Z", "wine", 90); s.line("M72 5Q67 -1 77 -2Q87 -2 90 -6", "cream", 4.4, 2.6, .6); s.line("M95 74V102", "rust", 5); s.dot(95, 62, 13, "pine"); s.dot(95, 48, 9.4, "pine"); s.line("M87 62Q87 52 93 48", "mint", 4, 3, .5)
    s.form("M22 48H78V102H22Z"); s.area("M23 48H46V101H23Z", "cream", 90, (30, 70, 54, 74)); s.area("M70 48H77V101H62Q72 78 70 48Z", "wine", 90); s.area("M50 8L88 50H12Z", "ink", 42); s.line("M18 47L48 14", "sky", 4, 3, .6); s.area("M43 74Q50 66 57 74V102H43Z", "ink", 90); s.dot(53.6, 89, 1.9, "mustard"); s.area("M27 56H38V68H27ZM61 56H72V68H61Z", "lemon", 0); s.line("M32.5 56V68M66.5 56V68", "ink", 1.8); s.dot(50, 38, 6, "lemon"); s.area("M8 101H106V107H8Z", "ink", 0)


def people(s):                                               # room for three
    s.line("M54 8V66", "ink", 3.4); s.line("M54 1V-5", "ink", 3.4); w = [6, 26, 44, 64, 82, 102]; [s.area(f"M{a} 36Q{(a + b) / 2} 28 {b} 36Q{54 + (b - 54) * .72} 8 54 0Q{54 + (a - 54) * .72} 8 {a} 36Z", c, 90) for a, b, c in zip(w, w[1:], ("tomato", "cream", "tomato", "cream", "wine"))]
    for x, y, r, c, l, f_, k in ((28, 53, 11.6, "sky", "ice", "cork", "ink"), (80, 53, 11.6, "pine", "mint", "blush", "rust"), (54, 72, 10, "tomato", "coral", "brick", "ink")):
        s.line(f"M{x - 5} 92V104M{x + 5} 92V104", "ink", 6); s.area(f"M{x - r * .7} {y + r * .6}H{x + r * .7}Q{x + r * 1.3} {y + r + 6} {x + r * 1.4} 97H{x - r * 1.4}Q{x - r * 1.3} {y + r + 6} {x - r * .7} {y + r * .6}Z", c, 90); s.line(f"M{x - r * .8} {y + r + 7}L{x - r * 1.05} 94", l, 4.4, 3.4, .6); [s.dot(x + 1, v, 1.4, "cream") for v in (y + r + 7, y + r + 14) if v < 95]
        s.dot(x, y - 1, r + .6, k); s.area(ring_(x, y + 1.4, r * .84, r * .8), f_, 20, wob=.5); s.area(f"M{x - r} {y - 2}Q{x - r * .8} {y - r - 1} {x} {y - r - 1}Q{x + r * .8} {y - r - 1} {x + r} {y - 2}Q{x + r * .3} {y - r * .1} {x - r * .1} {y - r * .55}Q{x - r * .5} {y - r * .1} {x - r} {y - 2}Z", k, 10, wob=.6)
        [s.dot(x + z * r * .36, y + 1.6, 1.25, "ink") for z in (-1, 1)]; s.line(f"M{x - 3} {y + 5}Q{x} {y + 7.6} {x + 3} {y + 5}", "ink", 1.5)


def plants(s):                                               # holes in every leaf
    A, s.A = s.A, lambda d: turned(d, 0, (54, 60), .9)
    s.line("M54 80Q50 60 30 48M54 80Q54 50 58 34M54 80Q62 66 80 58", "moss", 4)
    half = np.array([(0, 6), (-12, 10), (-24, 2), (-28, -12), (-15, -13), (-29, -20), (-27, -31), (-13, -26), (-23, -38), (-17, -46), (-8, -37), (-9, -52), (0, -62)], float)
    for x, y, t, k, a, b in ((32, 50, -58, .82, "moss", "pine"), (78, 58, 62, .78, "moss", "pine"), (57, 44, 6, .92, "pine", "mint")): q = lambda p: turned(p * k + (x, y), t, (x, y)); s.area(q(np.r_[half, half[::-1][1:] * (-1, 1)]), a, t - 90); s.area(q(half * (.96, 1) - (.6, 0)), b, t - 60, *(((x - 14, y - 34, x + 10, y + 6),) if b == "mint" else ())); s.line(q(np.array([(0, 6), (0, -54)], float)), "cream" if b == "mint" else "mint", 2.2, 1.4)
    s.area("M34 78H76L70 106H40Z", "tomato", 90); s.area("M34 78H48L50 106H40Z", "coral", 90, (38, 90, 56, 92)); s.area("M68 78H76L70 106H62Z", "wine", 90); s.area("M30 72H80V82H30Z", "cream", 0); s.line("M32 82H78", "ink", 2); s.A = A


def sleep(s):                                                # do not wake
    s.area("M6 76Q54 66 102 76Q110 90 101 103Q54 109 7 103Q-2 90 6 76Z", "tomato", 0); s.area("M8 78Q54 68 100 78Q54 80 6 92Q4 84 8 78Z", "coral", 0); [s.line(d, "mustard", 5, 3) for d in ("M6 102L-3 110", "M102 102L111 110")]
    s.area("M20 74Q12 44 44 32Q86 24 98 56Q102 76 86 82H34Q22 82 20 74Z", "mustard", (58, 74)); s.area("M24 60Q28 38 52 33Q76 30 88 42Q60 42 48 56Q34 60 24 60Z", "lemon", (58, 74), (50, 34, 60, 60)); s.line("M62 33Q60 42 64 50M75 35Q72 44 75 52M87 42Q82 49 84 57", "rust", 5, 3); s.line("M94 60Q98 82 74 82Q58 82 48 78", "rust", 9, 7); s.line("M54 79Q48 79 44 76", "cream", 7, 5)
    s.area("M12 48L16 34L27 44ZM34 43L46 34L47 50Z", "mustard", 70); s.area("M16 45L18 39L23 43.6ZM38 44L44 39L44 47Z", "coral", 70); s.area(ring_(30, 60, 19.6, 17.4), "mustard", (30, 60)); s.area("M12 58Q16 46 30 44Q22 54 20 70Q12 66 12 58Z", "lemon", 100); s.area(ring_(29, 68, 9.6, 6.6), "cream", 0); s.line("M17 59Q21 64 25 59.6M34 59.6Q38 64 42 59", "ink", 2.4); s.area("M26 63H32L29 67Z", "tomato", 0); s.line("M29 44V51M22 46L24 52M36 46L34 52", "rust", 2.8)


def calm(s):                                                 # on one leg
    s.line("M6 104Q30 98 54 103Q80 108 106 101", "sky", 5, 4); s.line("M50 110Q70 106 92 110", "cream", 3, 2.4); [s.line(d, "mint", w, 1.6) for d, w in (("M8 102Q8 74 2 56", 4.4), ("M14 102Q14 72 18 48", 4.4), ("M20 103Q24 84 32 74", 4))]; s.line("M9 74V58", "cork", 6, 6)
    s.line("M66 68V103", "mustard", 3.6); s.line("M74 68L84 82L70 86", "mustard", 3.6); s.area("M46 50Q58 32 78 42Q98 54 108 76Q82 80 64 72Q48 66 46 50Z", "sky", 30); s.area("M58 48Q72 42 84 54Q96 66 106 76Q80 76 68 66Q58 58 58 48Z", "wave", 34); s.line("M70 54Q80 62 92 70", "ink", 4, 3, .6)
    s.line("M54 58Q40 44 50 30Q60 18 50 10", "cream", 8, 7); s.dot(48, 8, 7, "cream"); s.area("M44 3L16 11L44 13Z", "mustard", 0); s.line("M48 3Q60 0 72 8", "ink", 3.4, 2); s.dot(46.6, 6.6, 1.8, "ink"); s.line("M58 58Q56 66 60 74", "cream", 3.4, 2.4, .5)


def sports(s):                                               # in
    s.line([ring_(54, 54, 36, 9)[24:]], "wine", 5); s.dot(54, 31, 27, "tomato"); s.area("M40 9Q26 20 29 36Q36 52 46 55Q36 34 54 6Q46 5 40 9Z", "coral", 100, (32, 24, 54, 34)); s.line("M54 4Q48 30 54 57M28 27Q54 38 80 27", "ink", 2.8); s.line("M36 12Q50 28 38 51M72 12Q58 28 70 51", "ink", 2.8)
    for i in range(6): a, b = 20 + 13.6 * i, 36 + 7.2 * i; z = 13.6 if i < 5 else -13.6; s.line(f"M{a} 58Q{a + z * .3} 76 {b + (7.2 if i < 5 else -7.2)} 104", "cream", 2.8); s.line(f"M{a} 58Q{a - (z if i else -z) * .3} 76 {b - (7.2 if i else -7.2)} 104", "cream", 2.8)
    s.line([ring_(54, 54, 36, 9)[:25]], "ink", 6.4); s.line([ring_(54, 53, 36, 9)[12:23]], "sky", 2, 1.6)


def work(s):                                                 # back in a minute
    s.line("M54 72V92", "ink", 7); s.line("M54 90L24 102M54 90L84 102M54 90V104", "ink", 5.4); [s.dot(x, y, 4.6, "tomato") for x, y in ((22, 104), (86, 104), (54, 107))]; s.form("M34 8Q54 2 74 8L78 62H30Z"); s.area("M70 10H75L78 62H66Z", "wave", 90)
    s.line("M7 68V46M101 68V46M7 67H101", "ink", 5); s.line("M1 45H15M93 45H107", "ink", 6); s.area("M20 60H88Q94 60 92 74H16Q14 60 20 60Z", "ink", 0); s.line("M22 64H58", "sky", 3, 2.4, .5); s.area("M30 10Q54 -4 78 10Q90 26 92 58H80L75 32V56H33V32L28 58H16Q18 26 30 10Z", "mustard", 90); s.area("M32 11Q22 28 21 57H17Q19 26 30 10Z", "lemon", 100); s.area("M66 6Q74 7 78 10Q90 26 92 58H84Q82 28 66 6ZM62 30H75V56H62Z", "rust", 90); s.area("M42 3L54 30L66 3Q54 -1 42 3Z", "cream", 90); s.line("M42 3L54 32L66 3", "ink", 2.4); s.line("M54 32V56", "ink", 2.4); s.dot(58, 40, 1.8, "ink"); s.dot(58, 49, 1.8, "ink")


def gifts(s):                                                # for you
    s.form("M12 48H96V102H12Z"); s.area("M13 50H36V101H13Z", "rose", 90, (18, 74, 42, 78)); s.area("M88 50H95V101H78Q90 76 88 50Z", "grape", 90); s.area("M5 34H103V51H5Z", "rose", 0); s.area("M88 34H103V51H82Q88 42 88 34Z", "plum", 90, (104, 42, 78, 42)); s.line("M6 51H102", "ink", 2.6); s.area("M45 34H63V102H45Z", "mustard", 90); s.area("M45 34H51V102H45Z", "lemon", 90, (46, 60, 54, 62))
    for z in (0, 1): q = (lambda d: lines(d)) if not z else (lambda d: [p * (-1, 1) + (108, 0) for p in lines(d)]); s.area(q("M54 33Q40 -4 14 2Q-2 12 12 26Q26 38 54 33Z"), "mustard", 30 if not z else 150); s.area(q("M48 29Q36 10 20 11Q12 16 20 22Q32 31 48 29Z"), "rust", 24 if not z else 156)
    s.line("M10 18Q6 8 18 5", "lemon", 4, 3, .6); s.dot(54, 30, 8, "tomato")


def tasks(s):                                                # one done, two to go
    s.area(ring_(54, 99, 34, 9), "ink", 0); s.line("M28 96Q40 92 52 92", "sky", 2.4, 2, .5); s.line("M54 98V-6", "ink", 3.6, 1.6)
    for d, t, c, e in (("M18 62H90V90H18Z", 7, "tomato", "wine"), ("M16 42H90V72H16Z", -8, "sky", "wave"), ("M20 16H88V52H20Z", 5, "cream", "blush")): at = np.mean(lines(d)[0], 0); q = lambda v: turned(v, t, at); s.area(q(d), c, t); y = lines(d)[0][:, 1].max(); s.area(q(f"M76 {y - 20}L90 {y - 24}V{y}H60Q74 {y - 6} 76 {y - 20}Z"), e, 60)
    s.line("M28 34L37 44L52 24", "pine", 7, 6); s.line("M59 32L80 34M58 41L74 42.4", "ink", 3.4); s.line("M54 19V-6", "ink", 3.6, 1.6)


def meetings(s):                                             # let us talk it over
    s.line("M54 -8V6", "ink", 2.6); s.area("M46 26L30 66H78L62 26Z", "lemon", 90, (54, 24, 54, 84)); s.area("M46 6H62L76 27H32Z", "mustard", 90); s.area("M46 6H51L42 27H32Z", "lemon", 110); s.line("M31 27H77", "ink", 3)
    for z in (0, 1):
        q = (lambda d: lines(d)) if not z else (lambda d: [p * (-1, 1) + (108, 0) for p in lines(d)]); a, b = (("cobalt", "sky"), ("pine", "mint"))[z]; s.line(q("M10 84L6 105M32 84L35 105"), "ink", 4); s.area(q("M0 38Q8 34 13 40L18 72H36Q40 74 38 86H8Q2 62 0 38Z"), a, 80 if not z else 100); s.line(q("M4.6 42L11 80"), b, 4, 3, .6); s.line(q("M14 75H34"), b, 3, 2.4, .6)
    s.line("M54 70V102", "ink", 5); s.area("M42 101H66V107H42Z", "ink", 0); s.area("M30 64H78V71H30Z", "cream", 0); s.line("M32 71H76", "ink", 1.8); [s.area(f"M{x} 54H{x + 10}V61Q{x + 5} 66 {x} 61Z", c, 90) for x, c in ((37, "cream"), (61, "ink"))]


ON = {j: c for c, l in dict(mustard="phone music files calculator news recipes passwords people sports tasks", pine="messages maps settings wallet shopping school search", tomato="mail clock food travel books radio coffee tickets home meetings", plum="camera video weather train podcasts drawing security calm gifts", sky="photos notes contacts flights recorder scanner cloud pets work", peach="calendar store health car tv compass downloads plants", cobalt="browser games bank fitness translate flashlight assistant sleep").items() for j in l.split()}        # which paper
THINGS = {j: globals()[j] for j in icons.JOBS}


@lru_cache(4)
def big(job):
    """Fills 100 of 108 units, 864 points a side."""
    for z in (1, .93, .86):                                  # smaller, should the paper reach the end of the sheet
        s = Sheet(ON[job], 1 + icon_no(job), None if z == 1 else lambda d: turned(d, 0, (54, 54), z)); THINGS[job](s); im = s.picture(); x0, y0, x1, y1 = im.getchannel("A").getbbox()
        if min(x0, y0) > 0 and max(x1, y1) < s.n: break
    else: raise ValueError(f"{job}: the paper runs off the sheet")
    n = max(x1 - x0, y1 - y0); q = round(n * 108 / 101); o = Image.new("RGBA", (q, q)); o.paste(im.crop((x0, y0, x1, y1)), ((q - x1 + x0) // 2, (q - y1 + y0) // 2)); return o.resize((864, 864), Image.LANCZOS)


icon_no = lambda job: sum(map(ord, job)) % 97
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Drawn, on Color", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
