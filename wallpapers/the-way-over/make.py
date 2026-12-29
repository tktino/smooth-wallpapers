"""The Way Over: hills cut from warm paper, a path with one line of ink that goes over the top, and a house far away.
  python3 -W ignore wallpapers/the-way-over/make.py <folder> [tall] [wide]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from scissors import *

SIZE = dict(tall=(1082, 2342), wide=(2200, 1400)); K = dict(tall=1082 / 108, wide=10.)
DAY = dict(sky="#51687E", disk="#EFDDB9", far="#9A8296", mid="#C27252", front="#6C3D33", low="#673A30", path="#EBDCC0", tree="#6F7749", wall="#EADABD", roof="#A44C33", window="#3A2A26")
NIGHT = dict(sky="#1D2436", disk="#EFE2C6", far="#3F3B52", mid="#7A493D", front="#4A2C2D", low="#462A2B", path="#C6B08D", tree="#39412F", wall="#8D7F78", roof="#5A3230", window="#FFD27C")
VIEW = dict(
    tall=dict(disk=(71, 71, 12.4), far=[(-14, 87), (6, 81), (26, 77.5), (46, 79), (66, 83), (88, 85.5), (122, 80)], farline=[(6, 86), (26, 82.6), (43, 83.4)], house=(21, 79.6, 1.),
              mid=[(-14, 101), (4, 97), (22, 91), (38, 87), (54, 87), (72, 92), (92, 97), (122, 99)], path=[(86, 124), (70, 115.5), (50, 110.5), (37, 106.4), (35.4, 102.6), (43, 99.8), (53, 97.4), (56.6, 94.6), (53, 91.6), (48.6, 88.6), (47, 84)], wide=(10.5, 1.5),
              line=[(80, 119.6), (66, 112.6), (50, 109), (40, 106), (37.4, 103), (44, 100.8), (54, 98), (57.4, 94.8), (54, 91.8), (50.4, 89.4)], trees=[(88.6, 101, 1.)],
              front=[(-14, 103), (6, 104.6), (28, 110), (52, 116), (76, 117), (98, 113), (122, 107)], low=[(-14, 190), (12, 187), (40, 180), (66, 177), (92, 180), (122, 188)]),
    wide=dict(disk=(62, 50, 13.4), far=[(-14, 70), (10, 66), (36, 67), (66, 70), (96, 66), (122, 58), (146, 53.5), (170, 55), (196, 61), (234, 67)], farline=[(120, 63), (145, 58.4), (168, 59.6)], house=(157, 55.6, 1.12),
              mid=[(-14, 74), (12, 71), (34, 72), (62, 78), (92, 81), (122, 77), (150, 71.5), (176, 71), (204, 76), (234, 80)], path=[(18, 109.5), (34, 100.5), (60, 95), (92, 94.5), (120, 93.5), (134, 90.1), (132, 86.1), (120, 83.3), (117, 80.3), (126, 77.9), (140, 75.3), (150, 69.5)], wide=(11.5, 1.5),
              line=[(26, 104.1), (40, 97.9), (64, 93.9), (92, 93.5), (119, 92.3), (132, 89.3), (130.4, 86.5), (119.6, 83.9), (118, 80.7), (128, 78.1), (139, 75.9)], trees=[(24, 82, 1.12), (39, 85, .74)],
              front=[(-14, 90.5), (16, 94.5), (50, 98.9), (90, 98.5), (130, 93.5), (170, 87.5), (204, 85.5), (234, 87.5)], low=[(-14, 117), (30, 120.5), (80, 122), (130, 118), (180, 112.6), (234, 111)]))


def smooth(p, n=16):
    p = np.array(p, float); q = np.r_[2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]; t = np.linspace(0, 1, n, False)[:, None]
    return np.r_[np.concatenate([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]), p[-1:]]


def band(p): q = smooth(p); return np.r_[q, [(q[-1][0], 250), (q[0][0], 250), q[0]]]


def way(p, a, b):
    """A path that grows narrower toward the crest."""
    q = even(smooth(p), 1.); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-6; n = np.c_[-t[:, 1], t[:, 0]] * np.linspace(a, b, len(q))[:, None] / 2; return np.r_[q + n, (q - n)[::-1], (q + n)[:1]]


def paint(name, night):
    """The picture, what stands in front of the clock, and how near everything is."""
    V, C, (W, H), k = VIEW[name], NIGHT if night else DAY, SIZE[name], K[name]; new = lambda: Table(W / k, H / k, k, 0, seed=4); b, s = new(), new(); b.shine = s.shine = .17 if night else .40; rim = .26 * night
    near = np.zeros((H, W), np.float32); seen = lambda m, z: np.copyto(near, near * (1 - m) + z * m)
    b.paper(np.array([(-20, -20), (W / k + 20, -20), (W / k + 20, 260), (-20, 260), (-20, -20)]), C["sky"], much=0, grain=.8)
    x, y, r = V["disk"]; seen(s.paper(oval(x, y, r), C["disk"], 1.3), .08); s.ink(oval(x + 1, y - .6, r * .775)[40:68], 1.5, .6)
    seen(s.paper(band(V["far"]), C["far"], 1.6, 1.1), .18); s.ink(smooth(V["farline"]), 1.25, .45, rim=rim)
    # ---- a house, a long way off; by night someone is still up
    x, y, q = V["house"]; at = lambda *p: np.array([(x + u * q, y + v * q) for u, v in p + p[:1]], float)
    seen(s.paper(at((-3.4, -4.2), (3.4, -4.2), (3.5, 1.2), (-3.5, 1.2)), C["wall"], .5, .12, .06), .2); seen(s.paper(at((-4.7, -3.7), (-.2, -8.2), (4.7, -3.7)), C["roof"], .5, .12, .06), .2)
    pane = s.cut(at((-1.1, -2.9), (1.1, -2.9), (1.1, -.5), (-1.1, -.5)), 0, .02); s.lay(np.ones_like(s.c) * hue(C["window"]), pane)
    # ---- the hill, the path and a tree or two
    hill = s.paper(band(V["mid"]), C["mid"], 1.8, 1.1); seen(hill, .34); s.paper(way(V["path"], *V["wide"]), C["path"], .5, .3, .1, within=hill); s.ink(smooth(V["line"]), 1.6, .82, press=((0, 1.3), (.3, 1.1), (.6, .7), (1, .4)), much=.25)
    for x, y, q in V["trees"]:
        s.ink(np.array([(x, y), (x - .6 * q, y - 6 * q), (x + .2 * q, y - 12 * q)]), 1.5 * q, None, much=.2, rim=rim); seen(s.paper(np.array([(x - .6 * q + 5.4 * q * math.sin(t) * (1 + .12 * math.cos(t)), y - 15.8 * q - 7.4 * q * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 60)]), C["tree"], .8, .5), .40); s.ink(np.array([(x + .2 * q, y - 8 * q), (x - .4 * q, y - 13 * q), (x + 1. * q, y - 18 * q)]), 1.1 * q, .5, much=.2)
    # ---- the near hill, and one more sheet on it, so quiet that icons lie well there
    seen(s.paper(band(V["front"]), C["front"], 2.4, 1.2), .66); s.shine *= .16; seen(s.paper(band(V["low"]), C["low"], .8, 1.2), .84)
    if night: x, y, q = V["house"]; d = np.hypot(s.X - x, s.Y - y + 1.7 * q); g = (.34 * np.exp(-d / (1.7 * q)) + .10 * np.exp(-d / (5 * q))) * np.where(near < .3, 1, .3) * (1 - pane); s.c += (g * s.a)[..., None] * np.array([1., .70, .34], np.float32)
    im = b.picture().convert("RGBA"); im.alpha_composite(s.picture()); im = im.convert("RGB"); assert im.size == (W, H); return im, s.a, near


def white(im, a, b):
    """How white stands on the rows from a to b."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v @ [.2126, .7152, .0722] + .05); return "least %.2f, under 4.5: %.2f %%" % (c.min(), (c < 4.5).mean() * 100)


def out(folder, names):
    for n in names:
        got = {i: paint(n, i == 3) for i in (1, 3)}; h = SIZE[n][1]; top = min(int(np.argmax((q[1] > .2).sum(1) > 2)) / h for q in got.values()); peak = round(top - .0255, 3); print(n, "top %.4f peak %.3f" % (top, peak), *("| %s: clock %s; below %s" % (w, white(got[i][0], .04, peak), white(got[i][0], .62, .95)) for i, w in ((1, "day"), (3, "night"))))
        e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, near) in got.items(): im.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=86, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEW] or list(VIEW))
