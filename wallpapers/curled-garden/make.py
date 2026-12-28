"""A garden of rolled paper on dark plum card, seen from right above: strips on edge, wound into flowers, leaves and curls. It grows up to a round flower below the clock; behind the icons its stems have the color of the card. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from board import *

DAY = dict(card=("#372639", "#412D43", "#35243A"), RED="#E2433B", ROSE="#F48CA0", ORANGE="#F2843A", SUN="#F8BE3C", LEAF="#8CC152", FOREST="#3E9A62", SEA="#1FA6A0", SKY="#72BFEA", BLUE="#3F76D2", PLUM="#9A66C4", CREAM="#FBF0DA", quiet="#4C3650", shade=.62, light=1.0, lamp=0)
NIGHT = dict(card=("#150F1D", "#1F1729", "#181121"), RED="#8E3140", ROSE="#A2607F", ORANGE="#A85A3C", SUN="#C08A44", LEAF="#4E7452", FOREST="#2A5A50", SEA="#22616E", SKY="#4F7FB0", BLUE="#34509A", PLUM="#5D4690", CREAM="#A9A3BE", quiet="#2A2036", shade=.60, light=1.0, lamp=1)
TAU = 2 * math.pi


class Garden:
    """Strips are drawn twice as fine as the picture: their color, how high they stand, and what belongs to a plant."""
    def __init__(self, x, y, k, c):
        h, w = x.shape; self.k, self.c, self.at = k * 2, c, lambda q: [((u - x[0, 0]) * k * 2, (v - y[0, 0]) * k * 2) for u, v in q]
        self.color, self.high, self.own = Image.new("RGB", (w * 2, h * 2)), Image.new("L", (w * 2, h * 2)), Image.new("L", (w * 2, h * 2)); self.ink, self.up, self.of = (ImageDraw.Draw(v) for v in (self.color, self.high, self.own)); self.floor = Image.new("RGB", (w * 2, h * 2)); self.under = ImageDraw.Draw(self.floor)

    def strip(self, q, color, wide=2.3, high=1.0):
        p = self.at(q); n = max(2, round(wide * self.k)); v = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5)); self.ink.line(p, v, n + 2, "curve"); self.up.line(p, round(255 * high), n, "curve")
        for a, b in (p[0], p[-1]): self.up.ellipse((a - n / 2, b - n / 2, a + n / 2, b + n / 2), round(255 * high)); self.ink.ellipse((a - n / 2 - 1, b - n / 2 - 1, a + n / 2 + 1, b + n / 2 + 1), v)

    def wound(self, q, at, gap, colors, way=1, wide=2.3, high=1.0):
        """Any round outline: a closed strip, and within it one that winds to the point `at`."""
        q = np.array(q, float); at = np.array(at, float); n = len(q); far = np.hypot(*(q - at).T); turns = max(1, far.mean() / gap - .35); start = int(far.argmax()); m = int(turns * n); i = (start + way * np.arange(m)) % n; s = 1 - gap / far.mean() * .98 - np.arange(m) / m * (1 - gap / far.mean() - .06)
        self.of.polygon(self.at(q), fill=255); self.under.polygon(self.at(q), fill=tuple(int(colors[0][v:v + 2], 16) for v in (1, 3, 5))); self.strip([*map(tuple, at + (q[i] - at) * s[:, None])], colors[1], wide, high); self.strip([*map(tuple, q), tuple(q[0]), tuple(q[1])], colors[0], wide, high)

    def roll(self, x, y, r, gap, colors, way=1, **o): self.wound([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, TAU, 73)[:-1]], (x, y), gap, colors, way, **o)

    def petal(self, x, y, turn, long, wide, gap, colors, way=1, tip=.62, **o):
        """A drop: its point at x, y, its round end away from it."""
        t = np.linspace(0, TAU, 97)[:-1]; u = long * (.5 - .5 * np.cos(t)); v = wide / 2 * np.sin(t) * np.sin(t / 2) ** (2 * (1 - tip)) * 1.16; c, s = math.cos(turn), math.sin(turn)
        self.wound([(x + a * c - b * s, y + a * s + b * c) for a, b in zip(u, v)], (x + long * .62 * c, y + long * .62 * s), gap, colors, way, **o)

    def leaf(self, x, y, turn, long, wide, colors, way=1, **o):
        t = np.linspace(0, TAU, 97)[:-1]; u = long * (.5 - .5 * np.cos(t)); v = wide / 2 * np.sin(t) * np.abs(np.sin(t)) ** .5; c, s = math.cos(turn), math.sin(turn)
        self.wound([(x + a * c - b * s, y + a * s + b * c) for a, b in zip(u, v)], (x + long * .5 * c, y + long * .5 * s), 4.6, colors, way, **o)

    def curl(self, pts, r, way, color, turns=2.1, **o):
        """A strip that ends in an open curl."""
        q = curve(pts); a, b = np.array(q[-2]), np.array(q[-1]); d = (b - a) / max(np.hypot(*(b - a)), 1e-6); m = b + r * way * np.array([-d[1], d[0]]); s = math.atan2(*(b - m)[::-1]); t = np.linspace(0, turns * TAU, int(60 * turns)); e = r * (1 - t / t[-1] * .86)
        self.strip([*q, *zip(m[0] + e * np.cos(s + way * t), m[1] + e * np.sin(s + way * t))], color, **o)

    def flower(self, x, y, r, n, petals, heart, turn=0, inner=.30):
        for i in range(n): a = turn + i * TAU / n; self.petal(x + r * inner * math.cos(a), y + r * inner * math.sin(a), a, r * (1 - inner), 1.55 * r * math.sin(math.pi / n) - 2.2, 4.9, petals[i % len(petals)], 1 if i % 2 else -1, tip=.70)
        self.roll(x, y, r * inner - 1.4, 4.2, heart)


def bed(g, tall):
    c = g.c; R, O, S, L, F, T, K, B, P, W, E, Q = (c[v] for v in ("RED", "ROSE", "SUN", "LEAF", "FOREST", "SEA", "SKY", "BLUE", "PLUM", "CREAM", "ORANGE", "quiet")); H = 390 if tall else 180

    def stem(pts, side=0):
        """Green near the flower; behind the icons it has nearly the color of the card."""
        q = curve(pts); lo, hi = (-34, 6) if tall else (-2, 30); a, b = [[int(v[i:i + 2], 16) for i in (1, 3, 5)] for v in (F, Q)]
        for i in range(0, len(q) - 1, 3): t = min(1, max(0, (q[i][1] - lo) / (hi - lo))); g.strip(q[i:i + 5], "#%02X%02X%02X" % tuple(round(u + (v - u) * t) for u, v in zip(a, b)), high=1 - .80 * t)
    if tall:
        stem([(0, -54), (1, -20), (-2, 60), (4, 200), (0, 400)]); stem([(-105, -49), (-92, -14), (-50, 90), (-22, 230), (-12, 400)]); stem([(107, -43), (96, -12), (56, 90), (26, 230), (14, 400)]); stem([(-56, -15), (-46, 16), (-28, 110), (-10, 240), (-5, 400)]); stem([(58, -13), (48, 16), (30, 110), (12, 240), (7, 400)])
        for a, b, way in ((-1, 1, 1), (1, -1, -1)): g.curl([(a * 34, 104), (a * 74, 92), (a * 112, 122)], 17, way * 1, Q, high=.22); g.curl([(a * 16, 226), (a * 62, 214), (a * 104, 250)], 20, way * 1, Q, high=.22); g.curl([(a * 9, 330), (a * 44, 318), (a * 78, 340)], 15, way, Q, high=.22)
        g.leaf(-4, -38, 3.62, 50, 20, (L, F)); g.leaf(6, -38, -.48, 50, 20, (L, F), -1); g.leaf(-100, -34, 2.72, 58, 22, (T, F)); g.leaf(103, -32, .36, 58, 22, (T, F), -1);
        g.flower(0, -112, 59, 11, ((R, O), (O, R)), (S, E), -math.pi / 2); g.flower(-113, -84, 38, 8, ((S, E), (E, S)), (P, O), .2); g.flower(114, -78, 38, 8, ((K, B), (B, K)), (W, S), .1)
        g.roll(-60, -30, 14, 4.4, (P, O)); g.roll(62, -28, 14, 4.4, (E, S), -1); g.roll(-72, -126, 7.5, 3.6, (T, K)); g.roll(74, -122, 7.5, 3.6, (P, O)); g.roll(-88, -138, 4.6, 2.6, (S, S)); g.roll(89, -133, 4.6, 2.6, (O, O))
        
    else:
        for x, y in ((0, -30), (-98, -8), (98, -10), (-190, -14), (190, -10)): stem([(x, y + (45 if x == 0 else 33)), (x * .98, 36), (x * .82, 100), (x * .70, 190)])
        for a in (-1, 1): g.curl([(a * 88, 84), (a * 118, 74), (a * 142, 94)], 13, a, Q, high=.22); g.curl([(a * 170, 78), (a * 206, 70), (a * 234, 92)], 14, a, Q, high=.22)
        g.leaf(-4, 16, 3.5, 44, 16, (L, F)); g.leaf(4, 16, -.36, 44, 16, (L, F), -1); g.leaf(-196, 18, 3.4, 42, 15, (T, F)); g.leaf(196, 20, -.26, 42, 15, (T, F), -1); g.leaf(-184, 18, -.36, 42, 15, (L, F)); g.leaf(184, 20, 3.5, 42, 15, (L, F), -1)
        g.flower(0, -34, 44, 10, ((R, O), (O, R)), (S, E), -math.pi / 2); g.flower(-98, -14, 31, 8, ((S, E), (E, S)), (P, O), .2); g.flower(98, -16, 31, 8, ((K, B), (B, K)), (W, S), .1); g.flower(-190, -20, 32, 8, ((P, O), (O, P)), (S, E), .3); g.flower(190, -16, 32, 8, ((E, S), (S, E)), (T, K), 0)
        for x, y, r, q in ((-56, -36, 8, (T, K)), (56, -38, 8, (P, O)), (-145, -34, 9, (R, O)), (145, -34, 9, (T, K)), (-236, -14, 8, (S, E)), (236, -10, 8, (O, R)), (-54, 14, 6, (E, S)), (54, 14, 6, (S, E))): g.roll(x, y, r, 3.8, q)
        g.curl([(-238, 7), (-248, 5), (-258, -4)], 8, 1, L); g.curl([(238, 9), (248, 7), (258, -2)], 8, -1, L)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H = 390 if tall else 180; night = i == 3; g = Garden(x, y, k, c); bed(g, tall); small = lambda im: np.asarray(im.resize(x.shape[::-1], Image.BOX), F) / 255
    high, own = small(g.high), small(g.own); solid = np.clip(small(g.high.point(lambda v: 255 if v else 0)), 0, 1); tone = np.asarray(g.color.resize(x.shape[::-1], Image.BOX), F) / 255; full = small(g.color.convert("L").point(lambda v: 255 if v else 0)); tone = (tone / np.maximum(full, .02)[..., None]) ** 2.2
    # ---- the card: matte, with a fine tooth; lighter where the garden grows, deepest behind the clock
    t = (y + H) / (2 * H); a = np.stack([np.interp(t, (0, .42, 1), [float(lin(v)[j]) for v in c["card"]]) for j in range(3)], -1).astype(F); tooth = fbm(x * 1.1, y * 1.1, 3, 2); a = a * (1 + .035 * tooth + .05 * fbm(x * .012, y * .012, 3, 5))[..., None]
    a = a * (1 - .16 * blur(own, 5 * k))[..., None]; floor = (np.asarray(g.floor.resize(x.shape[::-1], Image.BOX), F) / 255 / np.maximum(own, .02)[..., None]) ** 2.2; a = mix(a, floor * (np.array([.34, .27, .30], F) * (1 + .06 * tooth)[..., None]), own)          # dark paper of its own color lies under each flower and leaf
    # ---- the shadow of each strip, long and soft to the lower right
    low = np.zeros_like(high); n = 14
    for j in range(1, n + 1): d, e = round(j * .36 * k), round(j * .50 * k); q = high[:-e, :-d] * (1 - j / (n + 3)); low[e:, d:] = np.maximum(low[e:, d:], q)
    a = a * (1 - c["shade"] * blur(low, .5 * k))[..., None]
    # ---- the edges of the paper: light on the upper left, a little fiber, color thrown on the card beside them
    near = blur(tone * (high * own)[..., None], 2.2 * k); a = a + near * (.16 if not night else .10) * (1 - solid)[..., None]
    gy, gx = np.gradient(blur(solid, .32 * k)); lit = -(gx * .6 + gy * .8) * k * -1; lit = (gx * .6 + gy * .8) * k; paper = tone * (1 + .06 * tooth + .05 * noise(x * .5, y * .5, 7))[..., None]; paper = paper * (1 - .30 * np.clip(-lit, 0, 1) * high)[..., None] + (np.clip(lit, 0, 1) * high * (.26 if not night else .10))[..., None] * (lin("#FFF2DC") if not night else lin("#BFCBFF")); a = mix(a, paper, solid)
    if c["lamp"]:                                           # at night small lamps burn within the flowers, and light the paper around them
        for u, v, r, p in (((0, -112, 30, 1.0), (-113, -84, 19, .75), (114, -78, 19, .75)) if tall else ((0, -34, 23, 1.0), (-98, -14, 16, .75), (98, -16, 16, .75), (-190, -20, 16, .75), (190, -16, 16, .75))):
            d = np.hypot(x - u, y - v); q = p * np.exp(-(d / r) ** 1.5); a = a * (1 + 2.1 * q[..., None] * np.array([1.25, .92, .55], F)) + (q ** 2 * (1 - .55 * solid) * .30)[..., None] * lin("#FFB75A")
    a = a * (1 - .16 * np.clip(np.abs(x) / x.max() - .55, 0, 1) ** 1.5)[..., None]
    return grain(film(a), .004), np.maximum(own, solid * step(.3, .8, high)), blur(np.where(own > .5, .8, .35).astype(F), 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Curled Garden", "about": "A garden of rolled paper on dark plum card, with a round flower below the clock.", "added": "2026-12-28", "tags": ["paper", "flowers", "garden", "plum", "day and night"]}, paint, {"tall": (390 - 176) / 780, "wide": (180 - 82) / 360}, over=1.5, jobs=2, lights=(1, 3))
