"""A whale with a small town on its back, scratched large into one sheet of wax, so that the bright card below shows in every stroke. By day light lies on the warm brown wax and the sea is bright; by night the wax is black, the sea hardly shows and a few windows are lit. The wide picture lets the sea go on and has a second whale far off, with a single house.
Drawn with tools/styles/wax.py. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
from render import SCENE
from two import both, fine
from wax import *

UNIT = {"tall": 1082 / 118 / 2.2, "wide": 2.32}             # scene pixels to a unit of the marks
BODY = "M6 107C6 94 20 86 40 86C60 86 74 92 85 97C93 100 97 94 98 84L104.5 85C106 104 94 118 76 124C56 131 28 131 14 121C8 117 6 112 6 107Z"
FLUKES = "M101.4 91C99.6 85 96 80 86 76C82.6 72 91 65.6 97 67.4C100 68.4 101.6 71 102 74.4C102.6 71 104.4 68.4 107.4 67.6C113 66 119 72 115.6 75.6C108 79 105 84 104.6 91Z"
BACK, FLANK = "M37 80C40 95 41 104 35 111C56 118 80 120 96 104C92 100 80 90 60 84Z", "M34 90.5C54 88 72 95 86 101C94 104 98 101 100 96C98 108 88 114 76 117C62 119 46 117 34 111C40 104 38 96 34 90.5Z"
HEAD, SNOUT = "M0 80L36 80C40 95 41 104 35 111C24 112 12 110 0 106Z", "M7.4 106C8 95 21 87.6 40 87.6L42 112L8 112Z"
CHIN, BELLY = "M0 107C14 111 24 113 35 112.6C50 118 66 120 82 117L76 136L4 136Z", "M7.6 109C24 114 50 114 84 117C70 126 48 128.6 30 127C16 125 8 118 7.6 109Z"
#        x, width, top, height of the roof, windows one above the other, lit by night
TOWN = ((21, 8, 74, 6, 1, 0), (72.5, 8, 77, 6, 1, 1), (30, 9.4, 70, 7, 0, 1), (62, 9.6, 69, 7, 0, 0), (50.6, 10.6, 73, 6.5, 0, 2), (40.6, 8.6, 63.5, 9, 2, 1))


class Sea(Sheet):
    """One big sheet. at: where (60, 95) of a whale lies, and its size."""
    def __init__(s, name, over, night):
        w, h = SCENE[name]; u = UNIT[name]; super().__init__(tone=.30 if name == "tall" else .02, w=w / u, h=h / u, k=u * over, span=2., ang=22, whole=True, crumbs=1500)
        s.night, s.at = night, (0, 0, 1); s.U[:] = 0; s.lit = np.zeros_like(s.M)

    def go(s, p): x, y, q = s.at; return (path(p) - (60, 95)) * q + (x, y)
    def add(s, p, *m, clip=None, **q): return s.piece(s.go(p), *m, clip=None if clip is None else s.go(clip), **q)
    def line(s, p, w, *a, **q): return s.stroke(s.go(p), w * s.at[2] * 1.087, *a, **q)
    def eye(s, x, y, r, wax=False): return s.dot(*s.go([(x, y)])[0], r * s.at[2] * 1.087, wax)

    def lamp(s, f):
        """What f scratches is a lit window."""
        M = s.M; s.M = np.zeros_like(M); f(); s.lit = np.maximum(s.lit, s.M); s.M = np.maximum(M, s.M)


def house(s, x, w, top, roof, storeys, lit):
    y = top + roof; one = storeys > 0; s.add([(x, y), (x + w, y), (x + w, 100), (x, 100)], *([] if s.night else [wide(80, .06)]), gap=1.)
    if s.night: s.line([(x + .7, 100), (x + .7, y + 1.3), (x + w - .7, y + 1.3), (x + w - .7, 100)], .75, thin=False)
    s.add([(x - 1.2, y + .2), (x + w / 2, top), (x + w + 1.2, y + .2)], wide(-50, .03), gap=1.); n = 0
    for v in (y + 2.8, y + 8.4)[:max(storeys, 1)]:
        for u in ([x + w / 2] if one else [x + w * .29, x + w * .71]):
            n += 1; f = lambda wax: s.line([(u, v + .9), (u, v + 2.7)], 2.1, wax, False)
            if not s.night: f(True)
            elif n == lit: s.lamp(lambda: f(False))


def whale(s, x, y, q, town=True):
    s.at = (x, y, q)
    if town:
        for h in TOWN: house(s, *h)
        for a, b in ((84.6, 89), (17, 84)): s.line([(a, b + 3), (a, b + 9)], 1.1, thin=False); s.add(disc(a, b, 3.8, 4.6), wide(-45, .05), gap=1.)
    else: house(s, 44, 17, 62, 11, 1, 1)
    s.add(BODY, follow(6.2, 4.4), gap=1.6); s.add(BACK, scales(15 if town else 12, 14, 5), clip=FLANK, gap=1.2); s.add(HEAD, dots(8.6, 3.2) if town else wide(-20, .08), clip=SNOUT, gap=1.2); s.add(CHIN, hatch(9, 6.6, 4.8), clip=BELLY, gap=1.2); s.add("M40 110C41 124 50 137 65 141C68 131 60 118 52 110Z", hatch(62, 5.8, 4.2), gap=1.8)
    s.line("M38 86.7C20 87 6.8 95 6.8 107C6.8 112 9 117 15 120.6", 1.1)
    s.eye(27.4, 99.6, 4., True).eye(27.4, 99.6, 2.7).eye(27.2, 99.8, 1.5, True); s.line(arc(27.4, 100, 5.4, 205, 330), .8, wax=not town); s.add(FLUKES, wide(70, .05), gap=.9)
    for r in ("M101 87C99.4 81 95.6 77.4 87.6 73.4", "M102 87C101 79 98.6 74.6 93.6 70.4", "M103.2 87C104 81 107 77.4 114 73.4", "M102.6 87C103 79 105.4 74.6 110 70.6")[::1 if town else 2]: s.line(r, .8 if town else 1.4, True)


def wave(s, y, x0, x1, w, long=28., high=8.8):
    n = max(2, round((x1 - x0) / long)); d = (x1 - x0) / n; s.stroke(f"M{x0} {y}" + "".join(f"C{x0 + d * (i + .35)} {y - high} {x0 + d * (i + .65)} {y + high} {x0 + d * (i + 1)} {y}" for i in range(n)), w)


def paint(name, i, over):
    night = i == 3; tall = name == "tall"; s = Sea(name, over, night)
    if tall: whale(s, 125.4, 203.7, 2.024)
    else: whale(s, 440, 211.2, 2.024); whale(s, 742, 246, .95, False)
    near = s.soft(s.U, .8) > .08; body = np.maximum(s.U, s.M); M = s.M; s.M = np.zeros_like(M)
    if tall:
        for y, a, b, w in ((139, 2, 38, 3.3), (139, 70, 116, 3.3), (145, 10, 108, 4.1), (151, 26, 92, 3.)): (a, y), (b, _) = ((np.array([(a, y), (b, y)]) - (60, 95)) * 2.024 + (125.4, 203.7)); wave(s, y, a, b, w)
    else:
        for y, w, cuts in ((270, 3., ((-10, 96), (124, 292), (566, 640), (846, 960))), (283, 3.8, ((40, 214), (244, 402), (520, 716), (748, 902))), (296, 3.3, ((-10, 130), (160, 330), (360, 548), (580, 800), (828, 960)))):
            for a, b in cuts: wave(s, y, a, b, w)
    sea = s.M * (1 - np.clip(s.soft(near.astype(F), .9) * 3, 0, 1)); s.M = np.maximum(M, sea); s.U[:] = 1
    C, _, M = s.finish("#141117" if night else "#33251F", 0, 2); y, x = np.mgrid[0:s.H, 0:s.W].astype(F) / over; W, H = SCENE[name]; L = (1 - M)[..., None]
    if night: dim = np.clip(sea, 0, 1)[..., None]; C = C * (1 - .12 * M[..., None]); C = C * (1 - dim) + (rgb("#141117") + .17 * C) * dim; g = s.lit[..., None]; C = C * (1 - g) + rgb("#FFE08A") * g
    else: C = C + L * (.050 * np.exp(-(((x - .17 * W) / (.76 * W)) ** 2 + ((y - .117 * H) / (.243 * H if tall else .36 * H)) ** 2)))[..., None] * np.array([1.1, .92, .74], F)
    return fine(np.clip(C, 0, 1) ** 2.2, .004), np.clip(body, 0, 1), np.clip(.22 + .5 * body + .2 * sea * (1 - body), 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Whale Town", "about": "A whale carries a small town on its back, scratched out of one dark sheet. At night a few windows are lit.", "added": "2026-12-29", "tags": ["whale", "town", "sea", "scratch", "rainbow", "dark", "handmade", "day and night"]}, paint, {"tall": .2312, "wide": .2264}, over=1.5, jobs=2, quality=92)
