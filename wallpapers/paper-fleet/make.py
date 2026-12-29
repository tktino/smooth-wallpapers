"""Paper boats on a folded sea. Folded as the icons are, tools/styles/folds.py: every thing is a sheet with straight creases. The sky and the deep water are long pleats, almost parallel and hardly lifted, so that clock and names stand quietly. By night there is light in the sails. Needs numpy. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
import numpy as np
from folds import BROWN, ORANGE, PINK, RED, SKY, TEAL, WHITE, YELLOW, Table, at, creased, fan, flat, ngon, pale, pleats, sheet, turned
from craft import F, blur, film, grain, scene
from render import SCENE

# 10 pixels are one unit. up: how much higher the fleet floats than on the tall picture. boats: color, x, y, size, tilt, flag, print
PLACES = dict(
    tall=dict(up=0, sun=(82, 72), stars=((13, 66), (39, 71.5), (102, 68.5)), boats=((WHITE, 97, 95.8, .175, 4, PINK, ("stripes", SKY, 4.2)), (YELLOW, 19, 102.5, .37, -5, TEAL, ("dots", ORANGE, 5)), (RED, 54, 107.8, .60, 3, YELLOW, None))),
    wide=dict(up=25.1, sun=(150, 72), stars=((18, 67), (74, 71), (172, 68), (207, 73)), boats=((WHITE, 182, 95.8, .175, 4, PINK, ("stripes", SKY, 4.2)), (YELLOW, 48, 102.5, .37, -5, TEAL, ("dots", ORANGE, 5)), (RED, 104, 107.8, .60, 3, YELLOW, None))))


def calm(c, w, y0, y1, n, slant, seed, steep, lift=0):
    """A wide sheet in long pleats that run nearly side by side."""
    g = np.random.default_rng(seed); L = []
    for i in range(n): y = y0 + (y1 - y0) * (i + 1 + g.uniform(-.14, .14)) / (n + 1); a = slant * (1 + g.uniform(-.22, .22)) * w / 2; L.append([(w + 20, y - a), (-20, y + a)])
    return pleats(c, [(-20, y0), (w + 20, y0), (w + 20, y1), (-20, y1)], L, steep, start=seed % 2, lift=lift, shadow=1 if lift else 0, crease=.07, fine=.45)


def sea(c, w, y, high, long, deep, seed, steep):
    """Small waves: a strip, creased up and down."""
    g = np.random.default_rng(seed); x = -8 + g.uniform(-4, 0); v = []
    while x < w + 16: v.append((x, y + (high if len(v) % 2 else 0) + g.uniform(-.5, .5))); x += long * g.uniform(.85, 1.15)
    return sheet(c, [([v[k], v[k + 1], (v[k + 1][0] + (3 if k % 2 else -3), y + deep), (v[k][0] + (-3 if k % 2 else 3), y + deep)], 200 if k % 2 else 340, steep * g.uniform(.8, 1.1)) for k in range(len(v) - 1)], lift=3)


def boat(c, x, y, k, tilt, flag, pr, night):
    t = lambda s: turned(s, tilt, 54, 50, k, x - 54, y - 56); glow = (lambda v: dict(lamp=v)) if night else (lambda v: {})
    return [flat(BROWN, t("53,-16 55,-16 55,14 53,14"), lift=1), creased(flag, t("55,-16 75,-10 55,-4"), t("64,-30 64,10"), steep=.3, lift=1), sheet(c, [(t("20,34 54,2 54,40"), 200, .22), (t("54,2 88,34 54,40"), 340, .32)], lift=2, print=pr, **glow(.40)),
            sheet(c, [(t("0,24 24,34 34,56 22,56"), 215, .40), (t("24,34 84,34 74,56 34,56"), 268, .10), (t("108,24 84,34 74,56 86,56"), 340, .42)], lift=2.4, **glow(.05)), sheet(pale(c), [(t("0,24 24,34 84,34 108,24 84,39 24,39"), 270, .2)], lift=.8)]


def sun(x, y):
    return [creased(ORANGE, [at(x, y, 7.4, a - 9), at(x, y, 11.6, a), at(x, y, 7.4, a + 9)], [at(x, y, 0, a), at(x, y, 20, a)], steep=.35, lift=1.2) for a in range(0, 360, 30)] + [fan(YELLOW, ngon(x, y, 7.8, 12, 15), (x, y), .34, lift=1.6)]


def moon(x, y, r=10.5):
    """A crescent of five planes."""
    a = [at(x, y, r, v) for v in (-62, -108, -154, -200, -246, -292)]; b = [a[0]] + [at(x + r * .42, y, r * .74, v) for v in (-120, -158, -202, -240)] + [a[-1]]
    return [sheet("#FFE9A6", [([a[i], a[i + 1], b[i + 1], b[i]], v, .3) for i, v in enumerate((-85, -130, 180, 130, 85))], lift=1.6, lamp=.55)]


def star(x, y, r=1.9):
    q = [at(x, y, r if k % 2 == 0 else r * .45, 36 * k - 90) for k in range(10)]; return [sheet("#FFE9A6", [([(x, y), q[k], q[(k + 1) % 10]], 36 * k - 72 + (-50 if k % 2 else 50), .4) for k in range(10)], lift=.6, lamp=.30)]


def paint(name, i, over):
    q = PLACES[name]; w, h = SCENE[name]; W, H, K = round(w * over), round(h * over), 10 * over; w, h, up, night = w / 10, h / 10, q["up"], i == 3; T = Table(W, H, K, 11); front, depth = np.zeros((H, W), F), np.full((H, W), .15, F)

    def put(sheets, near, dy=0, stands=True):
        nonlocal depth
        for s in sheets:
            T.whole[:] = 0; T.lay(s, (1, 0, -dy)); m = np.clip(T.whole, 0, 1); depth = depth * (1 - m) + near * m
            if stands: np.maximum(front, m, out=front)

    put([calm("#27629F", w, -10, 122 - up, 8 if name == "tall" else 7, .20 if name == "tall" else .12, 4, .045)], .15, 0, False)
    if night: [put(star(*v), .18, up) for v in q["stars"]]
    put((moon if night else sun)(*q["sun"]), .22, up); far, middle, close = (boat(*v, night) for v in q["boats"])
    put([sea("#3A93B5", w, 87.5, 2.4, 8, 16, 1, .26)], .35, up); put(far, .40, up); put([sea("#1F7E9E", w, 93, 2.8, 9.5, 18, 2, .28)], .48, up); put(middle, .58, up); put([sea("#17708F", w, 99, 3, 11, 20, 3, .28)], .64, up); put(close, .75, up); put([sea("#126383", w, 104, 3.4, 13, 24, 5, .26)], .82, up)
    for c, a, b, n, d, seed in ((("#10607F", 114, 166, 4, .10, 8), ("#0E5877", 162, 204, 3, .085, 9), ("#0C506D", 200, 240, 3, .07, 10)) if name == "tall" else (("#10607F", 88.9, 113, 2, .035, 8), ("#0E5877", 109, 144, 3, .03, 9))): put([calm(c, w, a, b, n, d, seed, .055, 2.5)], .9)
    p = np.clip(T.pic, 0, 1.1)
    if night:
        l = T.lamp; g = blur(l, 1.4 * K) * .30 + blur(l, 4.5 * K) * .55 + blur(l, 11 * K) * .55
        p = p * np.array([.13, .17, .32]) + p * g[..., None] * np.array([1.9, 1.25, .55]) + g[..., None] * np.array([.06, .035, .01]) + p * l[..., None] * np.array([1.0, .80, .48])
    return grain(film(p.astype(F)), .004), front, blur(depth, 1.2 * K)


if __name__ == "__main__":
    scene(__file__, {"name": "Paper Fleet", "about": "Three folded paper boats on a sea of creased paper; by night there is light in their sails and a folded moon above.", "added": "2026-12-28", "tags": ["paper", "folded", "boats", "sea", "moon", "day and night"]}, paint, {"tall": .233, "wide": .227}, over=1.25, jobs=2, lights=(1, 3))
