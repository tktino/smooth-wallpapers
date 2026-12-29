"""Turning Light: the bay of Far Light, moving. By day the lamp is out, glints wander on the water and the boat rocks by one dot; at night the light turns and its glow with it. Writes live.json and live-night.json; then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from PIL import Image, ImageDraw
from dots import NET, live, move, rgb, sprite

LOOP, TURN, AT = 24, 8, (.5, .715)                 # all is counted from the horizon, in dots
code = lambda c: int(c[1:], 16)


class Sheet:
    """A clear sheet to draw on; x and y are counted from (left, top)."""
    def __init__(s, left, top, w, h): s.o, s.im = (left, top), Image.new("I", (w, h), -1); s.d = ImageDraw.Draw(s.im)
    def at(s, p): return [(x - s.o[0], y - s.o[1]) for x, y in p]
    def line(s, p, c): s.d.line(s.at(p), fill=code(c))
    def area(s, p, c): s.d.polygon(s.at(p), fill=code(c))
    def box(s, a, b, c): s.d.rectangle(s.at([a, b]), fill=code(c))
    def dot(s, x, y, c): s.d.point(s.at([(x, y)]), fill=code(c))
    def out(s, depth=0., moves=(), tile=False): return sprite(np.array(s.im), AT, (0, 0), s.o, depth, tile, moves)


def blend(stops, v): return sum((np.interp(v, [p for p, _ in stops], [rgb(c)[k] for _, c in stops]) + .5).astype(int) << (16 - 8 * k) for k in range(3))


def draw(night):
    C = lambda a, b: b if night else a; L = []
    # ---- the sky, higher than any screen; it mixes its colors in the net
    sky = [(0, "#4C6A9C"), (45, "#2F4E8A"), (120, "#1A2D60"), (270, "#0D1736")] if night else [(0, "#E4C9A2"), (9, "#B4B8C4"), (26, "#839FC8"), (55, "#6288C0"), (90, "#426CAB"), (270, "#2C5796")]
    for top in (-512, -256): y, x = np.mgrid[top:top + 256, 0:4]; v = np.round((-y + (NET[y % 4, x % 4] - .5) * 8) / 6) * 6; L.append(sprite(blend(sky, np.maximum(v, 0)), AT, (0, 0), (0, top), tile=True))
    r = np.random.default_rng(4)
    if night:
        for g in range(3):                         # stars: one lot stands still, two breathe, and those stay below the clock
            s = Sheet(0, -156, 230, 124)
            for _ in range(16 if g == 0 else 6): s.dot(int(r.integers(2, 228)), int(r.integers(-154, -36) if g == 0 else r.integers(-78, -36)), "#A9C0E6")
            L.append(s.out(moves=[] if g == 0 else [move("alpha", (6, 8)[g - 1], [(0, 1), (.5, .35), (1, 1)], .3 * g)], tile=True))
    for base, amp, c, p, q in ((-9, 5, C("#8CA5CA", "#2C487E"), 1, (1, 3)), (-4, 3, C("#728FBB", "#253E70"), 2, (2, 5))):
        s = Sheet(0, -18, 240, 19); top = lambda x: base + amp * (.6 * math.sin(2 * math.pi * q[0] * x / 240 + p * 2) + .4 * math.sin(2 * math.pi * q[1] * x / 240 + p)); s.area([(-1, 1)] + [(x, top(x)) for x in range(-1, 242)] + [(241, 1)], c); L.append(s.out(.05, tile=True))
    # ---- the water, and what glints on it
    y = np.arange(256); step = np.minimum(y // 10, 10) / 10; L.append(sprite(np.repeat(blend([(0, C("#7897C4", "#3A588F")), (1, C("#355B96", "#0D1734"))], step)[:, None], 4, 1), AT, (0, 0), (0, 0), .1, True))
    lots = [Sheet(0, 3, 200, 122) for _ in range(4)]
    laid = []
    for i in range(170):
        f = r.random() ** 1.3; w = int(3 + 14 * f * r.random()); x, yy = int(r.integers(2, 197 - w)), int(3 + 120 * f); light = i % 2
        if any(abs(yy - c) < 3 and x < b + 7 and a < x + w + 7 for a, b, c in laid): continue          # no two so near that they become one
        laid.append((x, x + w, yy)); lots[i % 4].line([(x, yy), (x + w, yy)], C("#BFD2EA", "#46659E") if light else C("#547AB2", "#1B2E5C"))
    for i, s in enumerate(lots):
        way = [(0, 0), (.25, 2), (.5, 0), (.75, -2), (1, 0)]; m = [move("x", (12, 8, 6, 12)[i], way, .27 * i, "step")]
        if i % 2: m.append(move("alpha", (6, 8)[i // 2], [(0, 1), (.5, .3), (1, 1)], .4 * i))
        L.append(s.out(.1, m, True))
    # ---- the headland with its tower, 44 dots right of the middle: between two columns of icons
    q = 44; s = Sheet(q - 27, -19, 88, 23); s.area([(q - 26, 1), (q - 9, -2), (q + 4, -3), (q + 30, -4), (q + 48, -4), (q + 60, 1)], C("#4A6897", "#152449")); s.box((q - 1, -13), (q + 1, -3), C("#F4ECD4", "#8C9CC0")); s.line([(q + 1, -13), (q + 1, -3)], C("#CFC9BE", "#6476A2"))
    for v in (-9, -6): s.line([(q - 1, v), (q + 1, v)], C("#4F7FC4", "#3C5C98"))
    s.line([(q - 2, -14), (q + 2, -14)], C("#1F3C78", "#0E1A3A")); s.box((q - 1, -16), (q + 1, -15), C("#C9D8EA", "#B89E62")); s.line([(q - 1, -17), (q + 1, -17)], C("#B8483E", "#6E3A48")); s.dot(q, -18, C("#B8483E", "#6E3A48")); L.append(s.out(.1))
    def broken(c, rows, wide=0):
        s = Sheet(q - 5, 4, 11, 16)
        for i in range(rows): w = (1, 2, 1, 2, 1)[i] + wide; s.line([(q - w, 4 + i * 3), (q + w, 4 + i * 3)], c)
        return s
    if night:
        # the lamp turns: right, toward us, left, and away behind the tower. Each picture fades into the next.
        k = 12; T = lambda i: [move("alpha", TURN, [(0, 0), (.5 - 1.25 / k, 0), (.5, 1), (.5 + 1.25 / k, 0), (1, 0)], .5 - i / k)]
        for i in range(9):
            a = math.pi * (i / 8); far, wide = 50 * math.cos(a), 1 + 3.2 * abs(math.cos(a)); s = Sheet(q - 54, -24, 109, 17); yy, xx = np.mgrid[-24:-7, q - 54:q + 55]
            if abs(far) > 3:
                u = (xx - q) / far; on = (u > .03) & (u < 1) & (np.abs(yy + 15.5) < .6 + wide * u) & ((1 - u) * .62 > NET[yy % 4, xx % 4] + .04); L.append(sprite(np.where(on, code("#E8D79C"), -1), AT, (0, 0), (q - 54, -24), .1, moves=T(i + 1)))
            else: s = Sheet(q - 4, -20, 9, 10); s.box((q - 1, -17), (q + 1, -14), "#FFF3C4"); s.line([(q - 3, -15), (q + 3, -15)], "#FFE9A0"); s.line([(q - 3, -16), (q + 3, -16)], "#FFE9A0"); s.line([(q, -19), (q, -12)], "#FFE9A0"); L.append(s.out(.1, T(i + 1)))
        glow = [move("alpha", TURN, [(0, .25), (1 / 12, .3), (5 / 12, 1), (9 / 12, .3), (1, .25)])]; L.append(broken("#C9B676", 5).out(.1, glow)); s = Sheet(q - 1, -16, 3, 2); s.box((q - 1, -16), (q + 1, -15), "#FFE9A0"); L.append(s.out(.1, glow))
    else: L.append(broken("#D5E0EE", 4).out(.1, [move("x", 6, [(0, 0), (.5, 2), (1, 0)], 0, "step")]))
    # ---- the boat, far out; it rocks by one dot
    s = Sheet(-6, 9, 13, 16); y = 21; s.line([(-5, y), (5, y)], C("#1F3C78", "#0C1734")); s.line([(-4, y + 1), (3, y + 1)], C("#1F3C78", "#0C1734")); s.area([(-1, y - 2), (-1, y - 11), (-5, y - 2)], C("#FBF6E6", "#8F9FC4")); s.area([(1, y - 2), (1, y - 9), (4, y - 2)], C("#DCE6F3", "#6A7EAC")); s.line([(0, y - 12), (0, y)], C("#1F3C78", "#0C1734"))
    m = Sheet(-6, 24, 13, 6)
    for i in range(3): m.line([(-3 + i, 24 + i * 2), (3 - i, 24 + i * 2)], C("#D9E4F2", "#50689C"))
    L += [m.out(.1, [move("x", 4, [(0, 0), (.5, 2), (1, 0)], .25, "step")]), s.out(.1, [move("y", 4, [(0, 0), (.5, 2), (1, 0)], 0, "step")])]
    return L, C("#355B96", "#0D1734")


if __name__ == "__main__":
    d = pathlib.Path(__file__).parent
    for night in (0, 1): live(d, "live-night.json" if night else "live.json", *draw(night), LOOP, still=1.2)
