"""A garden sewn of thick wool felt: stuffed flowers and toadstools, a hedgehog that is a pincushion, a sun by day and a moon with glowworms by night. Same hand and same material as the icons Felt. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
R_ = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R_ / "tools"), str(R_ / "tools/styles")]
from two import *
from render import SCENE
import felt as T
from felt import felt, yarn, button, bead, disc, egg, box, put, rgb, W

NIGHT = np.array([.36, .44, .68])                            # what is left of the colors under the moon


class Garden(T.Cloth):
    """Also remembers what stands in front of the clock, and how near it is."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.front = np.zeros((s.h, s.w), np.float32); s.z = np.zeros((s.h, s.w), np.float32); s.near = .3
    def over(s, b, c, a):
        super().over(b, c, a); i = (slice(b[1], b[3]), slice(b[0], b[2])); a = np.clip(a, 0, 1); s.front[i] = np.maximum(s.front[i], a); s.z[i] = np.where(a > .5, s.near, s.z[i])


def petals(n, r, long, wide, c, st, up=6): return [q for i in range(n) for q in put([felt(f"M0 {-r * .3}C{-wide * .7} {-r * .5} {-wide} {-long * .62} {-wide * .8} {-long * .84}C{-wide * .5} {-long * 1.04} {wide * .5} {-long * 1.04} {wide * .8} {-long * .84}C{wide} {-long * .62} {wide * .7} {-r * .5} 0 {-r * .3}Z", c, up, st, pitch=6, leg=3.4, tw=1.3)], i * 360 / n + (i % 2) * 3)]


def leaf(x, y, turn, l=30, w=9, c="green", st="leaf"): return put([felt(f"M0 0C{-w} {-l * .25} {-w} {-l * .7} 0 {-l}C{w} {-l * .7} {w} {-l * .25} 0 0Z", c, 6, st, pitch=6, leg=3.2, tw=1.2), yarn(f"M0 {-l * .1}V{-l * .78}", st, 1.3, back=4.5)], turn, move=(x, y))


stem = lambda x, y, X, Y, bend=0: [felt(f"M{x - 2.4} {y}C{x - 2.4 + bend} {(y + Y) / 2} {X - 2.4 + bend} {(y + Y) / 2} {X - 2.4} {Y}H{X + 2.4}C{X + 2.4 + bend} {(y + Y) / 2} {x + 2.4 + bend} {(y + Y) / 2} {x + 2.4} {y}Z", "green", 4, rim=.4, melt=.3)]


def daisy(x, y, foot, r=26, c="cream", st="mustard", eye="mustard", th="red", n=9, bend=4):
    return stem(x, y, x + bend, foot, bend) + leaf(x + bend, foot - (foot - y) * .30, 52) + leaf(x + bend, foot - (foot - y) * .42, -56, 26) + put(petals(n, r * .4, r, r * .30, c, st) + [felt(disc(0, 0, r * .43), "brown", 3, rim=.6), button(0, 0, r * .33, eye, th)], 6, move=(x, y))


def tulip(x, y, foot, c="coral", st="cream", z=1., bend=-3):
    p = "M0 18C-12 18 -17 8 -16 -4C-15.5 -11 -14 -16 -12 -20C-7 -16 -3 -12 0 -7C3 -12 7 -16 12 -20C14 -16 15.5 -11 16 -4C17 8 12 18 0 18Z"
    return stem(x, y + 12, x + bend, foot, bend) + leaf(x + bend, foot, 18, 40, 8) + leaf(x + bend, foot, -20, 34, 8) + put([felt("M0 10C-10 2 -9 -14 0 -25C9 -14 10 2 0 10Z", c, 5), felt(p, c, 9, st, pitch=7.4, leg=3.0, tw=1.3)], size=z, move=(x, y))


def toadstool(x, y, z=1., c="red", turn=0):
    dots = [(-19, -13, 5.4), (0, -21, 6.2), (19, -12, 5.2), (-6, -6, 3.6), (9, -5, 3.2), (-30, -3.500, 3.4), (30, -3, 3.4)]
    return put([felt("M-10 0C-9 14 -10 28 -14 38C-15 43 -10 45 0 45S15 43 14 38C10 28 9 14 10 0Z", "cream", 9, "tan", pitch=6), felt("M-38 3C-40 -20 -20 -36 0 -36S40 -20 38 3C37 9 20 11 0 11S-37 9 -38 3Z", c, 12, "cream"), *[felt(egg(a, b, r, r * .86), "cream", 3, rim=.4) for a, b, r in dots]], turn, move=(x, y), size=z)


def hedgehog(x, y, z=1.):
    pins = []
    for i, (t, l, c) in enumerate(((-64, 41, "coral"), (-44, 45, "mustard"), (-25, 43, "sky"), (-6, 46, "red"), (13, 42, "cream"), (31, 41, "teal"))):
        a = np.radians(t); u, v = np.sin(a), -np.cos(a); pins += [yarn(f"M{6 + 20 * u} {4 + 16 * v}L{6 + l * u} {4 + l * v}", "steel", 1.1, twist=0), bead(6 + l * u, 4 + l * v, 3, c)]
    return put(pins + [felt("M-26 21C-30 -8 -8 -26 12 -24C34 -22 46 -4 42 21C41 25 38 26 34 26H-20C-24 26 -26 25 -26 21Z", "brown", 12, "tan"), *[yarn(f"M{a} {b}l4 -6", "tan", 1.4) for a, b in ((-6, 2), (6, -8), (18, -10), (10, 8), (24, 2), (32, 12), (0, 16), (20, 17))],
        felt("M-14 -2C-26 0 -38 10 -44 19C-46 23 -43 26 -38 26H-12C-4 22 -4 4 -14 -2Z", "tan", 8, "brown", pitch=6, leg=3.4), bead(-45, 19, 3.4, "dark"), bead(-26, 11, 2.2, "dark"), yarn("M-34 20C-31 23 -27 23 -24 20", "brown", 1.3), felt(egg(-9, 3, 5, 5.6), "tan", 4, "brown", rim=.4, pitch=5, leg=2.4, tw=1), felt(egg(-14, 27, 6, 3.4), "tan", 3, rim=.3), felt(egg(26, 27, 6, 3.4), "tan", 3, rim=.3)], move=(x, y), size=z)


ladybird = lambda x, y, turn=0: put([felt(disc(0, -7, 4.4), "dark", 4, rim=.3), felt(egg(0, 0, 8, 9), "red", 6, rim=.5, high=2), yarn("M0 -8V8", "dark", 1.4), *[bead(a, b, 1.4, "dark", shine=.3) for a, b in ((-4, -3), (4, -3), (-4, 3), (4, 3))]], turn, move=(x, y))
bush = lambda x, y, r, c="pine", st="green": [felt(f"M{x - r} {y + 40}V{y}C{x - r} {y - r * .5} {x - r * .7} {y - r * .8} {x - r * .36} {y - r * .74}C{x - r * .1} {y - r * 1.1} {x + r * .5} {y - r} {x + r * .56} {y - r * .5}C{x + r * .9} {y - r * .5} {x + r} {y - r * .2} {x + r} {y}V{y + 40}Z", c, 12, st, round=24)]


def ground(w, h, pts, c, st):
    """A long piece across the whole picture; its other edges lie outside."""
    d = f"M-30 {h + 40}V{pts[0]}"; n = len(pts) - 1; s = (w + 60) / n
    for i in range(n): d += f"C{-30 + s * (i + .5)} {pts[i]} {-30 + s * (i + .5)} {pts[i + 1]} {-30 + s * (i + 1)} {pts[i + 1]}"
    return [felt(d + f"V{h + 40}Z", c, 9, st, pitch=8, leg=5.4, tw=1.9, round=20)]


def paint(name, i, over):
    tall, night = name == "tall", i == 3; px, py = (int(v * over) for v in SCENE[name]); k = px / (216 if tall else 440); w, h = px / k, py / k
    y = np.linspace(0, 1, py, dtype=np.float32)[:, None, None]; sky = (1 - y) * rgb("#1F5678") + y * rgb("#3A7F9E"); tex, cl = T.tile(T.wool(), 0, 0, py, px, 1), T.tile(T.clouds(), 0, 0, py, px, 1); sky = sky * (1 + (.020 * tex + .020 * cl)[..., None])
    g = Garden(px, py, k, sky.astype(np.float32)); sun = (164, 160, 17) if tall else (352, 100, 17); X, Y, r = sun
    def sew(near, *l):
        g.near = near
        for p in l: g.sew(p)
    if night: sew(.1, [felt(f"M{X + 3} {Y - r}C{X - 20} {Y - r} {X - 26} {Y + 14} {X - 8} {Y + r}C{X + 4} {Y + r + 5} {X + 17} {Y + 11} {X + 19} {Y + 2}C{X + 8} {Y + 8} {X - 5} {Y + 1} {X - 5} {Y - 8}C{X - 5} {Y - 12} {X - 1} {Y - 15} {X + 3} {Y - r}Z", "#FFF3CF", 8, "mustard", pitch=6)])
    else: sew(.1, [yarn("".join(f"M{X + (r + 4) * np.sin(t)} {Y - (r + 4) * np.cos(t)}L{X + (r + 11) * np.sin(t)} {Y - (r + 11) * np.cos(t)}" for t in np.arange(12) * np.pi / 6), "mustard", 2.2, into=1), felt(disc(X, Y, r), "mustard", 9, "orange", pitch=6)])
    if tall:
        sew(.25, bush(22, 292, 40), bush(196, 286, 38), bush(110, 304, 44, "petrol", "teal")); sew(.35, ground(w, h, (318, 304, 316, 302, 314), "pine", "green"))
        sew(.5, tulip(112, 214, 330, "plum", "pink", .92, 3), daisy(48, 158, 340, 29), tulip(176, 232, 340, "orange", "cream", 1.0)); sew(.6, ground(w, h, (352, 340, 356, 342, 350), "green", "leaf"))
        sew(.7, tulip(20, 278, 372, "pink", "red", .86), toadstool(158, 322, 1.0, turn=4), toadstool(194, 346, .56, "orange", -5)); sew(.85, ground(w, h, (392, 384, 398, 388, 396), "#6F9440", "pine")); sew(.95, hedgehog(76, 366, .92), leaf(12, 404, -20, 24, 8, "pine", "leaf"), leaf(14, 406, 16, 26, 8, "pine", "leaf"), ladybird(182, 408, 62))
        glow = [(84, 246), (146, 268), (30, 232), (196, 196), (118, 344), (12, 336), (70, 296)]
    else:
        sew(.25, bush(40, 196, 44), bush(410, 190, 46), bush(150, 200, 40, "petrol", "teal"), bush(290, 200, 48, "petrol", "teal")); sew(.35, ground(w, h, (212, 198, 210, 196, 208, 200), "pine", "green"))
        sew(.5, daisy(70, 106, 232, 27), tulip(130, 134, 226, "plum", "pink", .92), tulip(300, 142, 226, "orange", "cream"), daisy(398, 142, 236, 22, "pink", "red", "cream", "dark", 8), tulip(28, 158, 236, "pink", "red", .86)); sew(.6, ground(w, h, (232, 222, 236, 224, 234, 226), "green", "leaf"))
        sew(.7, toadstool(346, 208, .98, turn=4), toadstool(386, 228, .56, "orange", -5)); sew(.85, ground(w, h, (258, 250, 262, 252, 262, 254), "#6F9440", "pine")); sew(.95, hedgehog(196, 232, .90), leaf(104, 262, -22, 26, 8, "pine", "leaf"), leaf(106, 264, 20, 30, 8, "pine", "leaf"), ladybird(270, 266, 62))
        glow = [(100, 150), (166, 164), (330, 160), (246, 176), (20, 122), (426, 176), (150, 214)]
    c = np.clip(g.c, 0, 1) ** 2.2
    if night:
        c = c * NIGHT ** 1.7 * .62; ys, xs = np.mgrid[0:py, 0:px].astype(np.float32) / k; m = np.exp(-(((xs - X) ** 2 + (ys - Y) ** 2) / 24 ** 2) ** 1.0); moon = np.clip(1 - np.maximum(np.hypot(xs - X, ys - Y) - 23, 0), 0, 1) * (g.z == np.float32(.1)) * g.front
        c = c + (np.clip(g.c, 0, 1) ** 2.2 * .74 * moon[..., None]) + (m * .035 * (1 - moon))[..., None] * np.array([1, .9, .6])
        for x, y_ in glow: q = (xs - x) ** 2 + (ys - y_) ** 2; c = c + (.42 * np.exp(-q / 7 ** 2) + .10 * np.exp(-q / 17 ** 2))[..., None] * np.array([1, .72, .22]) * np.clip(np.clip(g.c, 0, 1) + .22, 0, 1) + (1.0 * np.clip((1.9 - np.sqrt(q)) * 2, 0, 1))[..., None] * np.array([1, .86, .45])
    return np.clip(fine(c.astype(np.float32), .003), 0, 1), g.front, np.clip(g.z, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Felt Garden", "about": "Stuffed flowers, toadstools and a hedgehog pincushion, sewn of thick wool felt, by day and by night.", "added": "2026-12-28", "tags": ["felt", "wool", "sewing", "garden", "flowers", "toadstool", "hedgehog", "handmade", "day and night"]}, paint, {"tall": .2474, "wide": .2279})
