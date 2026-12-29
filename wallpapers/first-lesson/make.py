"""A school board after the first lesson: the sun and its planets in five chalks, half of it wiped away already. By day the window lies on the board, by night the moon. The way of the icons Five Chalks. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *
from render import SCENE
from PIL import ImageDraw

DAY = dict(board=("#245044", "#1A3D35", "#2F6353"), w="#FBF8EA", y="#FFD541", p="#FF86A8", b="#74C8F8", g="#8FE084", light="#4F8A6E", much=.60, chalk=1.0)
NIGHT = dict(board=("#0E2424", "#081718", "#143230"), w="#C9D2DA", y="#E3B548", p="#C9647F", b="#4F93C4", g="#62A468", light="#3E6A86", much=.50, chalk=.92)


def curve(pts, closed=True, n=14):
    p = [np.array(v, float) for v in pts]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)); out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(p[-1])]


def even(q):
    o = np.sort(q[::9, ::9].ravel()); return np.interp(q, o, np.linspace(0, 1, len(o))).astype(F)


class Board:
    """A rough board in units from the middle, and chalk that catches only on what stands out of it."""
    def __init__(s, name, over):
        w, h = SCENE[name]; s.x, s.y = grid(w, h, over=over); s.k = min(w, h) * over / 360; s.h, s.w = s.x.shape
        s.grit = even(.60 * s.cloud(1.25, 71) + .50 * s.cloud(2.3, 72) + .28 * s.cloud(.55, 73)); s.swell = even(s.cloud(13, 76)); s.dx, s.dy = (s.cloud(11, 74) - .5) * 3.0, (s.cloud(11, 75) - .5) * 3.0
        s.c = np.zeros((s.h, s.w, 3), F); s.a = np.zeros((s.h, s.w), F); s.under = s.a.copy()

    def cloud(s, size, seed, wide=1):
        r = np.random.default_rng(seed); return np.asarray(Image.fromarray(r.random((max(2, round(s.h / s.k / size)), max(2, round(s.w / s.k / size / wide)))).astype(F)).resize((s.w, s.h), Image.BICUBIC), F)

    def off(s, m):
        """m with the unsteady hand of who draws."""
        j, i = np.mgrid[:s.h, :s.w]; return m[np.clip(j + s.dy * s.k, 0, s.h - 1).astype(int), np.clip(i + s.dx * s.k, 0, s.w - 1).astype(int)]

    def area(s, ring):
        im = Image.new("L", (s.w, s.h)); ImageDraw.Draw(im).polygon([(u * s.k + s.w / 2, v * s.k + s.h / 2) for u, v in ring], fill=255); return s.off(np.asarray(im, F) / 255)

    def way(s, rows, wide):
        im = Image.new("L", (s.w, s.h)); g = ImageDraw.Draw(im); r = wide * s.k
        for p in rows:
            p = np.array(p, float) * s.k + [s.w / 2, s.h / 2]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(2, int(l[-1] / 2)))
            for u, v in zip(np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])): g.ellipse((u - r, v - r, u + r, v + r), fill=255)
        return blur(s.off(np.asarray(im, F) / 255), .30 * s.k)

    def put(s, q, c): s.c = mix(s.c, lin(c), q); s.a = s.a * (1 - q) + q
    def line(s, rows, c, wide=1.7, hard=1.0): m = s.way(rows, wide); s.put(np.clip((m * (.70 + .42 * s.swell) * hard - s.grit * .72) * 3.0 + .06, 0, 1) * np.clip(m * 3, 0, 1), c)

    def hatch(s, ring, c, way=-58, gap=6.4, seed=1, hard=1.0):
        m = s.area(ring); t = math.radians(way); along, across = s.x * math.cos(t) + s.y * math.sin(t), -s.x * math.sin(t) + s.y * math.cos(t); r = np.random.default_rng(seed); q = (across + 2.6 * (s.swell - .5) + 700) / gap; i = np.clip(np.floor(q).astype(int), 0, 399); z = q - i
        wide, off_, press = r.uniform(.56, .78, 400), r.uniform(-.08, .08, 400), r.uniform(.80, 1.0, 400); d = np.abs(z - .5 - off_[i]) * 2; h = np.clip((wide[i] - d) * gap * .42 + .5, 0, 1) * press[i]
        s.put(np.clip((h * 1.02 * hard - s.grit * .80) * 2.8 + .04, 0, 1) * m, c)

    def wipe(s, m, c=0): s.a = s.a * (1 - m); s.c = s.c * (1 - m[..., None])


ring = lambda x, y, r, q=None, a=0, n=90, f=0, t=2 * math.pi: [(x + r * math.cos(v) * math.cos(a) - (q or r) * math.sin(v) * math.sin(a), y + r * math.cos(v) * math.sin(a) + (q or r) * math.sin(v) * math.cos(a)) for v in np.linspace(f, f + t, n)]


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; g = Board(name, over); tall = name == "tall"; H, W = (390, 180) if tall else (180, 283); x, y = g.x, g.y; ox, oy, z = (-62, -74, 1.0) if tall else (-24, 38, .86)
    # ---- The planets: where they stand on their ways around the sun
    lean = -.16; ways = (72, 112, 158, 212); flat = .40; at = lambda n, t: ring(ox, oy, ways[n] * z, ways[n] * flat * z, lean, 2, t, 0)[0]
    for n, (r, s_, e) in enumerate(zip(ways, (0, 0, 0, 0), (6.28,) * 4)): g.line([ring(ox, oy, r * z, r * flat * z, lean, 220, s_, e)], c["w"], 1.0, .84)
    whole = []
    def ball(p, r, col, way, gap, seed, marks=()):
        whole.append(ring(*p, (r + 1.4) * z))
        o = ring(*p, r * z); g.wipe(blur(g.area(ring(*p, (r + 3.4) * z)), .4 * g.k)); g.hatch(o, c[col], way, gap * z, seed); [g.line([[(p[0] + u * z, p[1] + v * z) for u, v in q]], c[k], w, 1.0) for q, k, w in marks]; g.line([o + o[:3]], c["w"], 1.75)
    # ---- The sun, with a spiral and pointed rays like a child draws it
    r = 30 * z; g.wipe(blur(g.area(ring(ox, oy, r * 1.62)), .5 * g.k)); rays = []
    for q in range(12):
        a, b = q * math.pi / 6 + .1, .19; tip = r * (1.72 if q % 2 else 1.95); rays.append([(ox + r * 1.18 * math.cos(a - b), oy + r * 1.18 * math.sin(a - b)), (ox + tip * math.cos(a), oy + tip * math.sin(a)), (ox + r * 1.18 * math.cos(a + b), oy + r * 1.18 * math.sin(a + b))])
    for q, v in enumerate(rays): g.hatch(v, c["y"], math.degrees(q * math.pi / 6), 3.6 * z, 30 + q)
    g.line([v for v in rays], c["y"], 1.5); g.hatch(ring(ox, oy, r), c["y"], -58, 6.6 * z, 3); g.line([ring(ox, oy, r) + ring(ox, oy, r)[:3]], c["y"], 2.1); g.line([[(ox + t * 2.35 * z * math.cos(t + 1), oy + t * 2.35 * z * math.sin(t + 1)) for t in np.linspace(.6, 8.6, 90)]], c["w"], 1.7)
    ball(at(0, .55), 7.5, "p", 20, 4.4, 41); ball(at(1, 2.45), 10.5, "g", -58, 5.0, 42)
    p = at(2, 1.32); ball(p, 14.5, "b", 0, 5.2, 43, [(curve([(-9, -7), (-2, -9), (1, -3), (-5, 1)], True, 8), "g", 2.2), (curve([(3, 4), (9, 2), (8, 8), (4, 10)], True, 8), "g", 2.2)]); g.line([ring(p[0] + 21 * z, p[1] - 13 * z, 3.4 * z)], c["w"], 1.3)
    p = at(3, 5.40); o = ring(*p, 31 * z, 9.5 * z, -.36); ball(p, 18, "p", -20, 5.6, 44); g.line([ring(*p, 31 * z, 9.5 * z, -.36, 90, -.42, math.pi + .84)], c["y"], 2.0); g.line([ring(*p, 25.5 * z, 6.6 * z, -.36, 90, -.18, math.pi + .36)], c["w"], 1.2)
    ball(at(3, 4.42), 12, "y", 80, 5.0, 45)
    # ---- Half of it is wiped away already: three strokes of the sponge, and what they left
    swath = np.zeros(x.shape, F); film_ = np.zeros(x.shape, F); o_ = lambda p: [(ox + u * z, oy + v * z) for u, v in p]; before = np.stack([blur(g.c[..., q], 7 * g.k) for q in range(3)], -1)
    tracks = ((o_([(112, 66), (150, 26), (214, -4), (300, -22), (420, -34)]), 50),)
    for q, (tr, wd) in enumerate(tracks):
        c_ = np.array(curve(tr, False, 40)); wd *= z; best = np.full(x.shape, 1e9, F); s_ = np.zeros(x.shape, F); go = s_.copy(); n = len(c_) - 1
        for e_ in range(0, n, 3):
            (u, v), (u2, v2) = c_[e_], c_[e_ + 1]; tx, ty = u2 - u, v2 - v; e = math.hypot(tx, ty) + 1e-6; tx, ty = tx / e, ty / e; d = np.hypot(x - u, y - v); near = d < best; best = np.where(near, d, best); s_ = np.where(near, (x - u) * -ty + (y - v) * tx, s_); go = np.where(near, e_ / n + ((x - u) * tx + (y - v) * ty) / 230, go)
        m = np.clip((wd - best + 9 * (g.swell - .5)) / (13 * z), 0, 1); m = m * m * (3 - 2 * m); str_ = np.interp(s_ + 1.2 * g.swell, np.linspace(-60, 60, 70), np.random.default_rng(8 + q).random(70)).astype(F); str_ = np.clip(blur(str_, .5 * g.k), 0, 1)
        g.wipe(m * np.clip(.80 + .20 * str_, 0, .97)); swath = np.maximum(swath, m); film_ = np.maximum(film_, m * (.55 + .45 * str_) * np.clip(1.1 - .5 * go, .35, 1))
    # ---- The board itself: old lessons as a faint haze, light from a window
    old = .6 * g.cloud(95, 5, 1.6) + .4 * g.cloud(38, 6, 1.8); old = np.clip(blur(old, 6 * g.k), 0, 1); b = mix(np.broadcast_to(lin(c["board"][0]), g.c.shape), lin(c["board"][2]), np.clip((old - .42) * 1.7, 0, 1) * .55); b = mix(b, lin(c["board"][1]), np.clip(1.05 - (y + H) / (H * .95), 0, 1) * .75); b = mix(b, lin(c["board"][1]), np.clip((y - H * .15) / (H * .85), 0, 1) * .75)
    b = b * (1 + .07 * (g.grit - .5))[..., None]
    lx, ly = (30, -40) if tall else (96, 10); u, v = (x - lx) + (y - ly) * .34, (y - ly) + (x - lx) * .10; panes = sum(np.clip((46 - np.abs(u - a)) / 9, 0, 1) * np.clip((52 - np.abs(v - e)) / 9, 0, 1) for a in (-52, 52) for e in (-58, 58)); w_ = np.clip(blur(panes.astype(F), 2.6 * g.k), 0, 1) * np.clip((y + (190 if tall else 74)) / (90 if tall else 60), 0, 1); b = mix(b, lin(c["light"]), w_ * c["much"] * (.75 + .25 * g.grit))
    veil = blur(g.a, 5 * g.k); b = mix(b, lin(c["w"]), np.clip(veil * .055, 0, 1)); b = mix(b, lin("#86B59C" if i == 1 else "#41646A"), film_ * (.26 if i == 1 else .24)); tint = np.stack([blur(g.c[..., q], 9 * g.k) for q in range(3)], -1); b = b + tint * .06 + before * (film_ * .10)[..., None]
    # single crumbs below what was pressed
    fall = np.maximum(np.roll(blur(g.a, 1.6 * g.k), round(5 * g.k), 0) * .7, np.roll(blur(g.a, 2.5 * g.k), round(11 * g.k), 0) * .5); crumbs = np.clip((fall - .80 * even(g.cloud(.9, 77)) - .06) * 5, 0, 1) * (1 - g.a) * .5; b = mix(b, lin(c["w"]) * .75, crumbs)
    out = b * (1 - g.a * c["chalk"])[..., None] + g.c * c["chalk"] * (1 + .25 * w_)[..., None]
    solid = np.clip(blur(g.a, .8 * g.k) * 1.8, 0, 1); front = np.where(np.hypot(x - ox, y - oy) < 62 * z, solid, 0).astype(F); front = np.maximum.reduce([front, g.area(ring(ox, oy, r))] + [g.area(v) for v in whole]); depth = np.clip(.15 + .25 * solid + .35 * front, 0, 1).astype(F)
    return np.clip(fine(out, .005), 0, 1), front, depth


if __name__ == "__main__":
    both(__file__, {"name": "First Lesson", "about": "A green board with the sun and its planets in five chalks, half of it wiped away.", "added": "2026-12-28", "tags": ["chalk", "board", "school", "sun", "planets", "space", "drawing", "day and night"]}, paint, {"tall": 0.243, "wide": 0.325})
