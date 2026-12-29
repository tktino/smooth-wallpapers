"""The floor of a child's room, and on it a castle built from old boxes, its bridge let down. Behind the wall lives a dragon. By day late sun comes in; by night somebody has put a flashlight inside, and light falls out of the windows, the gate and the open waves of the board. The wide picture shows more of the room: a tree, a knight's horse on wheels, the pot of paint.
Drawn with tools/styles/corrugated.py. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
from render import SCENE
from two import both, fine
from craft import blur
from corrugated import *

CREAM, STONE, SLATE = "#F2D9A0", "#D9A65E", "#8FA3BF"
FLOOR, FOOT, ZOOM = {"tall": 905, "wide": 532}, {"tall": 985, "wide": 584}, {"tall": 7.4, "wide": 4.35}
BRIDGE = np.array([-6.5, 11.])                              # from the gate to the end of the bridge


# ---- What was built. Each thing stands at y = 100 of its sheet.
def battle(x0, x1, y0, y1, n, h=4.2):
    """A wall with battlements."""
    w = (x1 - x0) / (2 * n - 1); p = [(x0, y1)]
    for k in range(n): a = x0 + 2 * k * w; p += [(a, y0), (a + w, y0)] + ([(a + w, y0 + h), (a + 2 * w, y0 + h)] if k < n - 1 else [])
    return p + [(x1, y1)]


def arch(x, y, w, h): return joined([(x - w / 2, y), (x - w / 2, y - h + w / 2)], arc(x, y - h + w / 2, w / 2, 180, 360), [(x + w / 2, y)])


def castle(lamp):
    b = Board(wave=3.1, lamp=lamp); dark = "#FFB43C" if lamp else "#38241A"

    def window(x, y, w=5., h=9.): b.wall(arch(x, y, w + .5, h + .5), dark); b.slab(arch(x, y + 1.4, w + 3.6, h + 3.2), YELLOW, th=1.8, lift=.8, thin=.5, holes=[arch(x, y, w, h)]); b.slab(box(x - .45, y - h + .6, x + .45, y), YELLOW, th=.8, lift=0, thin=.1)

    def tower(x, y0, y1, r, top): b.roll((x, y0), (x, y1), r, r, TEAL, flat=.24, hollow=False, lift=2.); b.roll((x, y1 + 4), (x, y1 - 3.5), r + 1.8, r + 1.8, WHITE, flat=.24, rib=False, wide=1.8, lift=1.2); b.wall(disc(x, y1 - 3.5, r - .4, (r - .4) * .24), "#FFC860") if lamp else None; b.roll((x, y1 - 3.), (x, top), r + .6, .7, RED, flat=.24, lift=.8)
    b.slab(battle(42, 73, 56, 98, 4), ORANGE, th=9, wrap="#D9702A", leak=1.); b.slab(battle(40.5, 74.5, 55, 63, 5, 3.2), WHITE, th=2.4, lift=1.2, leak=1.); b.slab(box(57.5, 48, 58.5, 57), BROWN, th=1, lift=0, thin=.2); b.slab([(58.5, 48), (67, 50.4), (58.5, 53)], RED, th=1.4, lift=.5, thin=.3); window(50.5, 76); window(64.5, 76)
    # the dragon
    b.slab(ribbon("M88 84C88 74 83 70 83 63", 8), GREEN, th=3.2); [b.slab([(87 + k * .9, 60 + k * 5), (92.5 + k * .9, 60.5 + k * 5), (87.5 + k * .9, 64 + k * 5)], YELLOW, th=1.6, lift=.4, thin=.3) for k in range(4)]
    b.slab("M70 61C72 57 77 56 79 53C82 50 88 51 89 56C91 62 87 66 81 66L73 66C70 66 69 63 70 61Z", GREEN, ply=2, th=2.6); b.slab(disc(81.5, 56.5, 2.3), WHITE, th=1.2, thin=.2); b.slab(disc(81, 57., 1.05), BLACK, th=.6, lift=0, thin=0, rough=0); b.slab(arc(81.5, 55.3, 2.6, 200, 340), GREEN, th=1.6, lift=.4, thin=.3); b.punch(72.6, 61, .6); b.slab([(84, 52), (86.6, 45.5), (88.2, 53)], YELLOW, th=1.6, lift=.6, thin=.3)
    tower(20, 99, 68, 10.5, 48.5); tower(98, 99, 73, 9.5, 55); window(19, 84, 4.6, 8); window(97, 88, 4.4, 7.6)
    # the wall, the gate, the bridge
    b.wall(arch(57, 100, 19, 18), dark); [b.slab(box(x - .6, 81, x + .6, 93), BROWN, th=1, lift=0, thin=.2) for x in (51.5, 57, 62.5)]; [b.slab(box(47, y - .6, 67, y + .6), BROWN, th=1, lift=0, thin=.2) for y in (86, 91)]
    b.slab(battle(28, 88, 79, 100, 8, 4.6), CREAM, ply=2, th=2.8, holes=[arch(57, 100.4, 18, 18)], leak=1., lift=2.5); b.slab(joined(arc(57, 91, 12.2, 180, 360), arc(57, 91, 9.3, 360, 180)), RED, th=1.8, thin=.5, lift=.9); [b.slab(rr(x, y, x + 6, y + 2.8, .6), STONE, th=.9, lift=.5, thin=.3) for x, y in ((33, 87), (38, 94), (74, 88), (79, 95), (31, 95.5))]
    f = np.array([(48.5, 100), (65.5, 100)]); b.slab(np.array([f[0], f[1], f[1] + BRIDGE, f[0] + BRIDGE]), BROWN, th=1.7, lift=0, creases=[[f[0] + BRIDGE * k, f[1] + BRIDGE * k] for k in (.25, .5, .75)]); [b.string([q, e], .7, lift=.6) for q, e in (((46, 88), f[0] + BRIDGE * .86 + (.8, 0)), ((68, 88), f[1] + BRIDGE * .86 - (.8, 0)))]; return b


def tree(lamp):
    b = Board(); b.slab([(44, 100), (47, 60), (57, 60), (60, 100)], BROWN, ply=2, th=5); b.slab([(30, 100), (34, 94), (70, 94), (74, 100)], BROWN, th=5)
    for x, y, r, c in ((52, 42, 34, "#2F8A45"), (45, 50, 23, GREEN), (62, 34, 16, "#6CC25A")): b.slab([polar((x, y), r + r * .09 * math.cos(math.radians(a * 9)), a) for a in range(0, 360, 4)], c, th=5.4, lift=3)
    [b.slab(disc(x, y, 5), RED, th=3.6, thin=.7) for x, y in ((34, 46), (52, 60), (70, 52), (62, 28))]; return b


def horse(lamp):
    """The knight's horse, on four wheels, looking to the left."""
    b = Board(0, 2, .92); b.string("M34 66C16 70 12 92 -2 100", 1.8); b.slab(ribbon("M96 56C108 58 110 72 104 84", 9, .4), ORANGE, th=5); [b.slab(box(x, 72, x + 11, 92), "#6F84A3", th=5) for x in (38, 84)]
    b.slab("M36 54C50 49 78 49 92 53C100 58 100 70 96 82L84 82C80 74 56 74 52 82L38 82C33 72 33 62 36 54Z", SLATE, ply=3, th=5); b.slab("M54 48L82 48L85 68C76 73 62 73 53 68Z", BLUE, th=3, lift=2); b.slab(star(69, 60, 7, 3.2), YELLOW, th=1.6, lift=.6, thin=.4)
    [b.slab(turned(rr(x, y, x + 13, y + 9, 3), a, (x, y)), ORANGE, th=4, lift=1.5) for x, y, a in ((50, 14, 30), (55, 24, 36), (57, 35, 42), (56, 46, 48))]
    b.slab("M9 38L20 22C28 9 46 8 53 20C60 34 60 52 56 66L34 66C38 56 36 48 33 42L20 48C10 50 4 45 9 38Z", SLATE, ply=2, th=5, lift=4); b.slab([(36, 14), (39, 1), (47, 13)], SLATE, th=4); b.slab(ribbon([(17, 26), (25, 45)], 4.4), RED, th=1.8, lift=.7, thin=.4); b.slab(disc(33, 25, 3.8), BLACK, th=2, thin=.3); b.punch(12, 41, 1.4)
    [(b.slab(disc(x, 95, 12), RED, ply=2, th=4.4), b.slab(disc(x, 95, 4.6), YELLOW, th=3)) for x in (42, 90)]; return b


def paint_(lamp):
    """The pot of paint, and the brush beside it."""
    b = Board(0, 0); b.roll((72, 96), (72, 52), 25, 25, WHITE, flat=.28, rib=False, cap=RED); b.slab(joined([(52, 56)], arc(57, 72, 4, 180, 0, n=8), arc(65, 63, 3.4, 180, 360), arc(72.6, 79, 4, 180, 0, n=8), [(76.6, 58)], arc(64, 54, 12, 40, 140, 4)), RED, th=1., lift=.5, thin=0); b.roll((72, 88), (72, 80), 25.6, 25.6, BLUE, flat=.28, rib=False, sleeve=True, lift=.6)
    b.slab(ribbon([(34, 97), (-2 + 8, 82)], 5), ORANGE, th=3, lift=1.5); b.slab(ribbon([(33, 96.6), (42, 100.4)], 9), SLATE, th=3.4, lift=1); b.slab([(41, 95), (56, 101), (60, 106), (50, 107), (38, 104)], RED, th=3.4, lift=1, ang=22); return b


# ---- The room
class Room:
    def __init__(s, name, over, night): s.w, s.h = SCENE[name]; s.name, s.k, s.night = name, over, night; s.W, s.H = round(s.w * over), round(s.h * over); s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(F); s.x = (s.x + .5) / over; s.y = (s.y + .5) / over; s.floor, s.foot = FLOOR[name], FOOT[name]; s.A = (s.y >= s.floor).astype(F); s.near = np.where(s.y >= s.floor, np.interp(s.y, [s.floor, s.h], [.30, .62]), .12).astype(F); s.sun = np.zeros_like(s.A)

    def soft(s, m, r): return blur(m[..., None], r * s.k)[..., 0]

    def walls(s):
        x, y, f, n = s.x, s.y, s.floor, s.night; g = np.clip(y / f, 0, 1); w = rgb("#1A2447" if n else "#406F8A") * ((1 + .035 * cloudy(x, y, 300, 2) + .018 * cloudy(x, y, 26, 4) + .012 * cloudy(x, y, 5, 5)) * (.80 + .34 * g if n else 1.03 - .10 * g))[..., None]
        z = 1 if s.name == "tall" else .72; mid = s.w / 2; u = (y - f) / (s.h - f); v = (x - mid) / (.55 + 1.05 * np.clip(u, 0, 1)) / z; no = np.floor(v / 118); grain = .10 * cloudy(v * .9 + no * 40, y * .045, 7, 8) + .10 * cloudy(v * .3 + no * 70, y * .02, 9, 9); seam = np.exp(-((np.abs(np.mod(v, 118) - 59) - 59) / 2.4) ** 2)
        c = rgb("#33283F" if n else "#6F4F3C") * ((1 + grain + .13 * (dice(no, 3, 1) - .5)) * (1 - .34 * seam) * (1.02 - .22 * np.clip(u, 0, 1)))[..., None]; C = np.where((y >= f)[..., None], c, w); h = 44 * z; t = y - f + h; C = np.where(((t >= 0) & (y < f))[..., None], rgb("#39466E" if n else "#CFC6B2") * (1 - .10 * t / h + .12 * np.exp(-((t - 3) / 3) ** 2) - .2 * np.exp(-((t - 10) / 2) ** 2))[..., None], C); C *= (1 - .45 * np.exp(-np.abs(y - f - 3) / 7) * (y >= f - 2))[..., None]
        # the rug: its rim lies above all rows of icons
        a, e, m = (900, 1010, 2130) if s.name == "tall" else (2250, 872, 1512); d = np.hypot((x - mid) / a, (y - m) / e); r = (1 - d) * e; on = np.clip(r / 2 + .5, 0, 1); ring = (np.clip((r - 24 * z) / 2 + .5, 0, 1) * np.clip((58 * z - r) / 2 + .5, 0, 1))[..., None]; c = rgb("#1D2A52" if n else "#2C5266") * (1 - ring) + rgb("#4A3553" if n else "#A8663C") * ring; c = c * (1 + .045 * np.cos(r * 2 * np.pi / 11) * (.6 + .4 * np.cos(np.arctan2(y - m, x - mid) * 430)) * step(1., .55, d * 0 + np.clip(r / e, 0, 1)) + .06 * cloudy(x, y, 60, 6) + .05 * cloudy(x, y, 4, 7))[..., None]; C *= (1 - .40 * np.exp(-np.clip(-r, 0, None) / 12) * (r < 0) * (y > f))[..., None]; s.C = C * (1 - on[..., None]) + c * on[..., None]

    def sunny(s, panes, top):
        """Late sun through a window: two warm fields on the wall and the floor, never as high as the clock."""
        x, y = s.x, s.y; k = x + .52 * (y - top); m = sum(step(a - 26, a + 26, k) * step(e + 26, e - 26, k) for a, e in panes) * step(top, top + 110, y + .10 * x) * np.where(y < s.floor, 1, step(s.floor + (560 if s.name == "tall" else 230), s.floor + 90, y)); s.sun = s.soft(m.astype(F), 5); wall = (y < s.floor)[..., None]; m = s.sun[..., None]; s.C = np.where(wall, s.C * (1 + .25 * m) * (1 - .36 * m) + .36 * m * rgb("#E8C48E"), s.C * (1 + .36 * m) * np.array([1.10, 1.03, .88], F) ** m)

    def put(s, build, mid, z, foot=None):
        """A thing on the floor: mid is where x = 57 of its sheet stands, z scene pixels to a unit."""
        b = build(s.night); k = s.k; foot = foot or s.foot; n = round(N / K * z * k); small = lambda a: np.asarray(Image.fromarray(a.astype(F)).resize((n, n), Image.LANCZOS), F); A = np.clip(small(b.A), 0, 1); c = np.clip(np.stack([small(np.clip(b.C[..., i], 0, 1) * b.A) for i in range(3)], -1) / np.maximum(A, 1e-3)[..., None], 0, 1); G = np.clip(small(b.G), 0, 1) if b.G is not None else np.zeros_like(A)
        X, Y = round((mid - 57 * z) * k), round((foot - 100 * z) * k); y0, y1, x0, x1 = max(Y, 0), min(Y + n, s.H), max(X, 0), min(X + n, s.W); q, t = np.s_[y0:y1, x0:x1], np.s_[y0 - Y:y1 - Y, x0 - X:x1 - X]; full = np.zeros_like(s.A); full[q] = A[t]
        sh = s.soft(np.roll(full, (round(16 * k), round(54 * k * z / 7.4 + 6 * k)), (0, 1)), 13) * (s.y < s.floor); s.C *= 1 - ((.20 if s.night else .46) * sh)[..., None] * np.array([1., .92, .80], F)
        low = A[round(97 * z * k):round(100.5 * z * k)].max(0) if n > round(100.5 * z * k) else A[-1]; f = np.zeros_like(s.A); f[max(round((foot - 6) * k), 0):round((foot + 3.5 * z) * k), x0:x1] = low[x0 - X:x1 - X]; f = np.maximum(f, .8 * np.roll(f, round(3 * z * k), 1)); s.C *= (1 - .62 * s.soft(f, 1.6 * z) * (s.y > s.floor))[..., None]
        a, c, g = A[t][..., None], c[t], G[t][..., None]
        if s.night:
            pad = lambda r: blur(np.pad(G, round(4 * r * k))[..., None], r * k)[round(4 * r * k):-round(4 * r * k), round(4 * r * k):-round(4 * r * k)][t]; halo = pad(2.1 * z) + .8 * pad(6 * z); yy, xx = np.mgrid[0:n, 0:n][:, t[0], t[1]] / (z * k); seen = np.exp(-((xx - 80) / 13) ** 2 - ((yy - 60) / 11) ** 2) * .62 if build is castle else 0 * xx
            c = c * np.array([.33, .37, .62], F) + c * halo * np.array([1.35, .86, .38], F) + (c * seen[..., None].astype(F)) * np.array([1.05, .84, .50], F); c = c * (1 - g) + g * rgb("#FFD070") * 1.02
        else: c = c * np.array([1.05, 1.01, .94], F) * (.93 + .16 * s.sun[q][..., None])
        s.C[q] = s.C[q] * (1 - a) + c * a; s.A[q] = np.maximum(s.A[q], a[..., 0]); s.near[q] = np.maximum(s.near[q], a[..., 0] * .72)
        if s.night and b.G is not None: gg = np.zeros_like(s.A); gg[q] = G[t]; s.C += (.30 * s.soft(gg, 1.2 * z) + .42 * s.soft(gg, 5 * z))[..., None] * rgb("#FFA840")

    def lamp(s, mid, z):
        """What the flashlight throws on the wall and out of the gate."""
        s.C += (.30 * np.exp(-(((s.x - mid) / (57 * z)) ** 2 + ((s.y - s.foot + 29 * z) / (26 * z)) ** 2)) * (s.y < s.floor))[..., None] * rgb("#FFB050"); d = s.y - s.foot; u = np.abs(s.x - mid + d * .42); o = 8.1 * z + d * .62; e = 2 * z + np.clip(d, 0, None) * .30; m = step(0, 1, np.clip((o + e - u) / (2 * e), 0, 1)) * (d > -4) * np.exp(-np.clip(d, 0, None) / (26 * z)); s.C += (.70 * m)[..., None] * rgb("#FFB050") * (.35 + s.C * 1.4)


def paint(name, i, over):
    s = Room(name, over, i == 3); s.walls(); z = ZOOM[name]
    if name == "tall": s.lamp(541, z) if s.night else s.sunny([(60, 430), (490, 860)], 735); s.put(castle, 541, z)
    else: s.lamp(1062, z) if s.night else s.sunny([(520, 900), (965, 1345)], 440); s.put(tree, 290, 1.95, 568); s.put(tree, 520, 2.4, 592); s.put(castle, 1062, z); s.put(horse, 1580, 2.3, 596); s.put(paint_, 1890, 1.85, 612)
    return fine(np.clip(s.C, 0, 1) ** 2.2, .006), np.clip(s.A, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Drawbridge Down", "about": "A castle built from old boxes, and a dragon looking over its wall. At night a flashlight shines out of every window.", "added": "2026-12-29", "tags": ["cardboard", "castle", "dragon", "toys", "children", "handmade", "play", "flashlight", "cozy", "day and night"]}, paint, {"tall": .2197, "wide": .2191}, over=1.5, jobs=2, quality=92)
