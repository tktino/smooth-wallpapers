"""A cottage and a sheep, stitch by stitch on linen. 72 by 48 crosses, each three pixels wide."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
import touch
from touch import Answer, flies

A, B = 72, 48
Yy, Xx = np.mgrid[0:B, 0:A] + 0.5
CROSS = np.array([[1.06, 0.80, 1.0], [0.80, 1.0, 0.74], [0.96, 0.74, 0.86]])


def linen():
    y, x = np.mgrid[0:H, 0:W]
    v = 0.93 + 0.05 * (x % 3 == 0) - 0.07 * (y % 3 == 0) + 0.05 * (chance(x, y) - 0.5) + 0.03 * (chance(np.floor(x / 3), 1.0) - 0.5)
    return rgb8("#EFE3CC") * v[..., None]


def sewn(c, on):
    """Crosses as pixels: (picture, mask) of W by H."""
    k = np.tile(CROSS, (B, A))[..., None]
    p = np.repeat(np.repeat(c, 3, 0), 3, 1) * k
    return np.clip(p, 0, 1), np.repeat(np.repeat(on, 3, 0), 3, 1)


class Cloth:
    def __init__(self):
        self.c, self.on = np.zeros((B, A, 3)), np.zeros((B, A), bool)

    def put(self, m, color, fleck=0.0):
        col = np.broadcast_to(rgb8(color), (B, A, 3)) if isinstance(color, str) else color
        if fleck:
            col = col * (1 + fleck * (chance(Xx, Yy, 3.0) - 0.5))[..., None]
        self.c[m], self.on = col[m], self.on | m
        return self

    def rows(self, x, y, rows, ink):
        for j, r in enumerate(rows):
            for i, q in enumerate(r):
                if q in ink and 0 <= y + j < B and 0 <= x + i < A:
                    self.c[y + j, x + i], self.on[y + j, x + i] = rgb8(ink[q]), True
        return self


SHEEP = ["...www.....", "..wwwwwwww.", ".kkwwwwwwww", "kkekwwwwwww", "kkkkwwwwwww", ".kkwwwwwwww", "...wwwwwww.", "...k.k.k.k.", "...k.k.k.k."]
NAP = ["...........", "...wwwwwww.", "..wwwwwwwww", ".kkwwwwwwww", "kkkkwwwwwww", "kkkkwwwwwww", ".kkwwwwwww."]
LOOK = ["...www.....", "..wwwwwwww.", "kkkkkwwwwww", "kekekwwwwww", "kkkkkwwwwww", ".kkkwwwwwww", "...wwwwwww.", "...k.k.k.k.", "...k.k.k.k."]
BAA = LOOK[:4] + ["kkrkkwwwwww", ".krkwwwwwww"] + LOOK[6:]
GLAD = LOOK[:3] + ["kkkkkwwwwww", "kpkpkwwwwww", ".kkkwwwwwww"] + LOOK[6:]
JUMP = LOOK[:7] + ["..k.k.k..k.", ".k...k...k."]
NAP_ONE = NAP[:4] + ["kkekwwwwwww"] + NAP[5:]
NAP_LOOK = NAP[:3] + ["kkkkkwwwwww", "kekekwwwwww", "kkkkkwwwwww", ".kkwwwwwww."]
FLOWER = [".p.", "pyp", ".p.", ".g.", ".g."]


def draw(state, part):
    n = CLOUDS[state]
    snow, ice = state == "snow", state == "frost"
    dim = {"day": 1.0, "dusk": 0.86, "night": 0.70}[part] * (1 if n < 3 else 0.88 if n == 3 else 0.74)
    tint = {"day": "#FFFFFF", "dusk": "#FFD0C0", "night": "#A8B8F4"}[part]
    T = lambda c: "#%02X%02X%02X" % tuple(int(min(1, v) * 255) for v in rgb8(c) * rgb8(tint) * dim)
    back, front = Cloth(), Cloth()
    inside = (Xx > 3) & (Xx < A - 3) & (Yy > 4) & (Yy < B - 4)
    sky = {"day": ("#6FB4E8", "#94CCF0", "#BFE2F4"), "dusk": ("#7A6AB4", "#D8849C", "#F8B888"), "night": ("#18224E", "#24326C", "#34468A")}[part]
    if n >= 3:
        sky = {"day": ("#8FA2B4", "#A6B6C4", "#BCC9D2"), "dusk": ("#6A5C84", "#94749A", "#B88C98"), "night": ("#141B3C", "#1E2850", "#2A3664")}[part]
    if n == 4:
        sky = {"day": ("#56637A", "#6A788C", "#8290A0"), "dusk": ("#453C62", "#604E76", "#7C6080"), "night": ("#0C1028", "#141A3A", "#1E264C")}[part]
    if state == "hot":
        sky = ("#F0A860", "#F6C27C", "#FADCA0") if part == "day" else sky
    for i, c in enumerate(sky):
        back.put(inside & (Yy > 4 + i * 11 + (np.floor(Xx) % 2)), c, 0.05)
    if n < 3:
        if part == "night":
            for i in range(16):
                a, b = 5 + int(62 * chance(i, 1.0)), 6 + int(18 * chance(i, 2.0))
                back.put((np.floor(Xx) == a) & (np.floor(Yy) == b), "#FFF0B8")
            r = np.hypot(Xx - 55, Yy - 12)
            back.put((r < 5.2) & (np.hypot(Xx - 57.6, Yy - 10.8) > 4.6), "#FFE9A8", 0.08)
        else:
            low = 4 if part == "dusk" else 0
            r, a = np.hypot(Xx - 55, Yy - 12 - low), np.arctan2(Yy - 12 - low, Xx - 55)
            big = 1.6 if state == "hot" else 0
            back.put((r < 9 + big) & (r > 5.8 + big * 0.5) & (np.abs(np.modf(a / 6.283 * 12 + 24)[0] - 0.5) < 0.2), "#F8C840" if part == "day" else "#F89A5A")
            back.put(r < 5 + big * 0.7, "#FFD84A" if part == "day" else "#FFAC5E", 0.08).put(r < 3, "#FFEC96" if part == "day" else "#FFD08A")
    if state == "showers" and part != "night":
        r = np.hypot(Xx - 34, Yy - 42)
        for i, c in enumerate(("#E8584E", "#F49A46", "#F6D94E", "#62B96A", "#4E94DC", "#8A64C8")):
            back.put((r < 33 - i) & (r >= 32 - i) & (Yy < 34), T(c))
    puff = T("#FFFFFF" if n < 3 else "#D4DCE4" if n == 3 else "#8892A4")
    shade = T("#C4D8EA" if n < 3 else "#A8B4C2" if n == 3 else "#646E84")
    skyed = Cloth()

    def cloud(x, y, k):
        m = (np.hypot(Xx - x, (Yy - y) * 1.1) < 4.2 * k) | (np.hypot(Xx - x - 5 * k, Yy - y - 1) < 3.2 * k) | (np.hypot(Xx - x + 5 * k, Yy - y - 1) < 3.0 * k)
        m &= (Yy < y + 3 * k) & inside
        skyed.put(m, puff, 0.04).put(m & (Yy > y + 1.2 * k), shade, 0.04)
    for q in {0: (), 1: ((18, 13, 0.9),), 2: ((17, 12, 1.1), (43, 10, 0.9)), 3: ((13, 11, 1.4), (34, 9, 1.5), (55, 12, 1.3)), 4: ((12, 11, 1.6), (32, 10, 1.8), (54, 11, 1.7))}[n]:
        cloud(*q)
    # hills
    for i, (top, c) in enumerate(((27, "#7DB07A"), (31, "#5F9C5C"), (35, "#4B8A4C"))):
        edge = top - 2.6 * np.sin(Xx * 0.11 + 2.1 * i) - 1.2 * np.sin(Xx * 0.23 + i)
        c = ("#C8D8EA", "#D8E4F2", "#E6EEF8")[i] if snow else ("#D8E8EE" if i < 2 else "#C4DCDC") if ice else "#B8B060" if state == "hot" and i else c
        m = inside & (Yy > edge)
        front.put(m, T(c), 0.10).put(m & (Yy < edge + 1), T("#DCE8F4" if snow else "#FFFFFF" if ice else "#98C88C"), 0.05)
    before_tree = Cloth()
    before_tree.c, before_tree.on = front.c.copy(), front.on.copy()
    # the tree
    lean = {"wind": 3.2, "storm": 2.0}.get(state, 0)
    tx = 61 + lean * np.clip((40 - Yy) / 16, 0, 1) ** 1.5
    front.put((np.abs(Xx - tx) < 1.1) & (Yy > 24) & (Yy < 40), T("#7A5236"))
    trunk = (np.abs(Xx - tx) < 1.1) & (Yy > 24) & (Yy < 40)
    crown = (Xx < A - 3) & (np.hypot((Xx - tx) / 6.4, (Yy - 22) / 6.6) < 1 + 0.10 * np.sin(np.arctan2(Yy - 22, Xx - tx) * 7))
    leaf = ("#F6FAFF", "#C8DCF0") if snow or ice else ("#D88A3A", "#C2602E") if state == "wind" else ("#5BA050", "#3E7E42")
    front.put(crown, T(leaf[0]), 0.12).put(crown & (((np.floor(Xx) * 3 + np.floor(Yy) * 5) % 7) < 2), T(leaf[1]))
    if not (snow or ice or state == "wind"):
        front.put(crown & (((np.floor(Xx) * 5 + np.floor(Yy) * 3) % 17) == 0), T("#E8483E"))
    # the cottage
    lit = part != "day" or n >= 3
    wall = (np.abs(Xx - 24) < 9) & (Yy > 26) & (Yy < 40)
    front.put(wall, T("#F8EAD0"), 0.05).put(wall & ((np.abs(np.abs(Xx - 24) - 8.5) < 0.6) | (np.abs(Yy - 26.5) < 0.6)), T("#B06A42"))
    front.put((np.abs(Xx - 30) < 1.6) & (Yy > 13) & (Yy < 22), T("#B0503E")).put((np.abs(Xx - 30) < 2.1) & (np.abs(Yy - 13.5) < 0.6), T("#FFFFFF" if snow else "#8A3A30"))
    roof = (np.abs(Xx - 24) < 1 + (Yy - 14) * 0.90) & (Yy > 15) & (Yy < 27)
    front.put(roof, T("#C8483E" if not snow else "#F6FAFF"), 0.08).put(roof & ((np.floor(Yy) + 2 * np.floor(Xx / 2)) % 4 == 0), T("#9E342E" if not snow else "#D4E2F2"))
    if ice:
        front.put(roof & (Yy < 19), T("#EAF4FC"))
    glow = "#FFD466" if lit else "#8CC4E4"
    for a in (18.5, 29.5):
        w = (np.abs(Xx - a) < 2.4) & (np.abs(Yy - 32.5) < 2.4)
        front.put(w, glow, 0.04).put(w & ((np.abs(Xx - a) < 0.4) | (np.abs(Yy - 32.5) < 0.4)), T("#FFF4E0"))
    front.put((np.abs(Xx - 24) < 2.1) & (Yy > 32) & (Yy < 40), T("#3E7090")).put((np.floor(Xx) == 25) & (np.floor(Yy) == 36), "#FFD466")
    front.put((np.abs(Xx - 24 + (Yy - 40) * 0.6) < 2.1) & (Yy >= 40) & (Yy < B - 4), T("#D8C49C" if not snow else "#E4ECF4"), 0.1)
    before_flowers = Cloth()
    before_flowers.c, before_flowers.on = front.c.copy(), front.on.copy()
    # flowers, not in the cold
    if not (snow or ice):
        for i, a in enumerate((8, 13, 35, 40, 56)):
            if state == "hot" and i % 2:
                continue
            front.rows(a, 37 + i % 3, FLOWER, {"p": T(("#E8587A", "#F2B23E", "#8A64C8")[i % 3]), "y": T("#FFF0A8"), "g": T("#2E6A3A")})
    # the sheep
    ink = {"w": "#FFFDF4" if part == "day" else "#F4E0D8" if part == "dusk" else "#D4DCF8", "k": "#3A2E34" if part != "night" else "#2A2440", "e": "#FFFFFF"}
    sheep = Cloth()
    asleep = part == "night" and state not in ("storm", "wind") or ice
    if state == "storm":                                         # it is inside, and looks out of the window
        front.rows(16, 30, [".www.", "wwwww", "kekek", "kkkkk", ".kkk."], {**ink, "w": "#FFFDF4", "k": "#3A2E34"})
    else:
        ink = {**ink, "r": T("#E05A5A"), "p": T("#F0A0A8")}
        def flock(rows, up=0):
            sheep = Cloth()
            y0 = 43 - len(rows) - up
            sheep.rows(43, y0, rows, ink)
            dressed(sheep, y0)
            return sheep
    def dressed(sheep, y0):
        if state in ("rain", "sleet", "showers"):                # a yellow umbrella
            for j, r in enumerate(["....yyyy....", "..yyoyyoyy..", ".yyoyyyyoyy.", "yyyoyyyyoyyy", "y..y.b..y..y"]):
                sheep.rows(42, y0 - 6 + j, [r], {"y": T("#F6C83E"), "o": T("#D89A24"), "b": T("#6A4A34")})
            sheep.rows(47, y0 - 1, ["b", "b"], {"b": T("#6A4A34")})
        if snow or state == "sleet" or ice:
            sheep.rows(43, y0 + 5, ["..rrr", "...r."], {"r": T("#D8403A")})
        if state == "hot" and part == "day":                     # dark glasses
            sheep.rows(43, y0 + 3, ["bbbbb"], {"b": "#101018"}).rows(41, y0 + 6, [".", "c", "c"], {"c": T("#F28A9C")})
    if state != "storm":
        sheep = flock(NAP if asleep else SHEEP)
    if state == "wind":                                          # washing on the line
        for i, c in enumerate(("#E8584E", "#FFFFFF", "#4E94DC")):
            m = (np.abs(Xx - 39 - i * 5 - np.clip(Yy - 28, 0, 5) * 0.8) < 1.7) & (Yy > 27) & (Yy < 32)
            front.put(m, T(c), 0.05)
        front.put((np.floor(Yy) == 27) & (Xx > 34) & (Xx < 58), T("#6A4A34"))
    # the border of the sampler
    rim = Cloth()
    for y in (2, B - 3):
        rim.put((np.floor(Yy) == y) & ((np.floor(Xx) % 4) != 0) & (Xx > 2) & (Xx < A - 2), "#C8483E").put((np.floor(Yy) == y + (1 if y < 9 else -1)) & (np.floor(Xx) % 4 == 2) & (Xx > 2) & (Xx < A - 2) & False, "#3E7090")
    for x in (1, A - 2):
        rim.put((np.floor(Xx) == x) & ((np.floor(Yy) % 4) != 0) & (Yy > 2) & (Yy < B - 2), "#C8483E")
    for x in (1, A - 2):
        for y in (2, B - 3):
            rim.put((np.floor(Xx) == x) & (np.floor(Yy) == y), "#3E7090")

    cloth = linen()
    p0, m0 = sewn(back.c, back.on)
    p5, m5 = sewn(rim.c, rim.on)
    base = np.where(m5[..., None], p5, np.where(m0[..., None], p0, cloth))
    ps = {k: sewn(v.c, v.on) for k, v in dict(sky=skyed, front=front, sheep=sheep).items()}
    things = {}
    all_on = np.ones((H, W), bool)
    sheet = Sheet([(base, all_on), ps["front"], ps["front"], ps["sheep"], (cloth, all_on)] + ([ps["sky"]] if n else []), 91)
    out = flat(sheet, base, all_on, 0.02)
    if n:
        out += flat(sheet, *ps["sky"], 0.05, moves=[move("x", LOOP, (0, 0), (0.25, 5), (0.5, 0), (0.75, -5), (1, 0), ease="step")])
    if state == "storm":
        zig = Cloth().rows(40, 14, ["...yy", "..yy.", ".yyyy", "...yy", "..yy.", ".yy..", ".y..."], {"y": "#FFE04A"})
        zp, zm = sewn(zig.c, zig.on)
        zs = Sheet([(zp, zm)], 12)
        out += zs.cut(zs.rows(zp, zm, 0), CELL, 0.1, (0, 0), (0, 0), (0, 0), moves=[move("alpha", LOOP, (0, 0), (0.25, 1), (0.31, 0), (0.70, 1), (0.75, 0), (1, 0), ease="step")])
    at_front = len(out)
    out += flat(sheet, *ps["front"], 0.3)
    and_more = len(out)
    if sheep.on.any():
        out += [{**l, "_tag": "sheep"} for l in flat(sheet, *ps["sheep"], 0.4, moves=[move("y", 6 if asleep else 2, (0, 0), (0.5, 0 if asleep else -1.6), (1, 0), ease="step")])] + [touch.mark("over sheep")]
    if asleep and state != "storm":
        for i in range(2):
            z = Cloth().rows(40 - 3 * i, 32 - 5 * i, ["zzz", ".z.", "zzz"], {"z": "#FFFFFF"})
            zp, zm = sewn(z.c, z.on)
            zs = Sheet([(zp, zm)], 6)
            out += zs.cut(zs.rows(zp, zm, 0), CELL, 0.45, (0, 0), (0, 0), (0, 0), moves=[move("alpha", 4, (0, 0), (0.25 + 0.25 * i, 1), (0.9, 0), (1, 0), ease="step")])
    # smoke, one stitch after another
    if state not in ("hot",) and n < 3:
        for i in range(4):
            q = Cloth().rows(30 + (i % 2) * 2 + int(lean > 0) * 2 * i, 10 - 2 * i, ["ss", "ss"] if i else ["s"], {"s": "#FFFFFF" if part != "night" else "#A8B4DC"})
            zp, zm = sewn(q.c, q.on)
            if zm.any():
                zs = Sheet([(zp, zm)], 6)
                out += zs.cut(zs.rows(zp, zm, 0), CELL, 0.28, (0, 0), (0, 0), (0, 0), moves=[move("alpha", 4, (0, 0), (0.2 * i + 0.05, 0.9), (0.2 * i + 0.45, 0), (1, 0), ease="step")])
    # what falls is sewn as well: whole crosses, in columns
    kind = {"rain": "rain", "showers": "rain", "storm": "rain", "sleet": "sleet", "snow": "snow"}.get(state)
    if kind:
        many = {"showers": 10, "storm": 26}.get(state, 18)
        r = np.random.RandomState(5)
        tile = lambda color, h: sewn(np.broadcast_to(rgb8(color), (B, A, 3)), Xx * 0 + 1 > 0)[0][:3 * h, :3]
        for i in range(many):
            ice_ = kind == "snow" or kind == "sleet" and i % 2
            pic = tile("#FFFFFF" if ice_ else ("#3E78C8" if part == "day" else "#A8C4F8"), 1 if ice_ else 2)
            s2 = Sheet([(pic, np.ones(pic.shape[:2], bool))], 6)
            every = LOOP / (1 if ice_ and i % 4 else 2 if ice_ else 6 + 2 * (i % 2))
            a = 4 + (i * 29 + int(r.rand() * 3)) % (A - 8)
            out += s2.cut(s2.rows(pic, np.ones(pic.shape[:2], bool), 0), CELL, 0.6, (0, 0), (a * 5, 0), (0, 0), moves=[move("y", every, 20, 218, phase=round(i * 0.618 % 1, 3), ease="line"), move("alpha", every, (0, 0), (0.08, 1), (0.92, 1), (1, 0), phase=round(i * 0.618 % 1, 3), ease="line")])
    if state == "fog":
        for i, y in enumerate((18, 24, 30, 36, 41)):
            q = Cloth().put(inside & (np.floor(Yy) == y) & (chance(np.floor(Xx / 5 + i * 0.5), i) < 0.75), "#F2F4F4" if part == "day" else "#E8CCD0" if part == "dusk" else "#7484BC").put(inside & (np.floor(Yy) == y + 1) & (chance(np.floor(Xx / 6 + i * 0.3), i + 9.0) < 0.6), "#F2F4F4" if part == "day" else "#E8CCD0" if part == "dusk" else "#7484BC")
            zp, zm = sewn(q.c, q.on)
            zs = Sheet([(zp, zm)], 8)
            f = 5 if i % 2 else -5
            out += zs.cut(zs.rows(zp, zm, 0), CELL, 0.6, (0, 0), (0, 0), (0, 0), alpha=0.92, moves=[move("x", LOOP, (0, 0), (0.25, f), (0.5, 0), (0.75, -f), (1, 0), ease="step")])

    # ---- What happens when somebody taps
    STITCH = 3 * CELL
    def solid(q):
        p, m = sewn(q.c, q.on)
        a = touch.inked(sheet, p, m, 0.02)
        own = np.repeat(np.repeat(getattr(q, "own", np.zeros((B, A), bool)), 3, 0), 3, 1)
        for j, i in zip(*np.where(own)):                         # colors that the picture itself does not have
            a[j, i] = "#%02X%02X%02X" % tuple(int(v * 255) for v in p[j, i])
        return a
    def copy(c):
        q = Cloth()
        q.c, q.on = c.c.copy(), c.on.copy()
        return q
    def patch(rows, colors):
        """A sprite in crosses, in the small dots of the picture."""
        big = [[rgb8(colors[q]) if q in colors else None for q in r] for r in rows]
        names, out_ = {}, []
        for r in big:
            for j in range(3):
                line = ""
                for c in r:
                    for i in range(3):
                        if c is None:
                            line += "."
                        else:
                            h = "#%02X%02X%02X" % tuple(int(v * 255) for v in np.clip(c * CROSS[j, i], 0, 1))
                            line += names.setdefault(h, touch.LETTERS[len(names)] if h not in names else "")
                out_.append(line)
        return out_, {v: k for k, v in names.items()}
    def fly(rows, colors, x, y, path, s, **m):
        """x, y and the path count in crosses, so nothing ever lies between two of them."""
        r, c = patch(rows, colors)
        return flies(r, c, CELL, x * STITCH, y * STITCH, [(t, a * STITCH, b * STITCH) for t, a, b in path], s, ease="step", hold=(0, 0), **m)
    def walk(path, step_=0.09):
        """In whole crosses, one after the other."""
        out_, t = [], path[0][0]
        while t < path[-1][0]:
            q = [round(float(np.interp(t, [p[0] for p in path], [p[i] for p in path]))) for i in (1, 2)]
            if not out_ or out_[-1][1:] != tuple(q):
                out_.append((round(t, 3), *q))
            t += step_
        return out_ + [(path[-1][0], *path[-1][1:])]
    KISS = ["r.r", "rrr", ".r."]
    def heart(x, y, after=0.35):
        return lambda s: [fly(KISS, {"r": "#F0506E"}, x, y, walk([(after, 0, 0), (min(after + 1.3, s - 0.05), 1, -7)]), s)]

    rest = solid(front)
    def add(name, say, box_, list_, frame):
        t, gone = touch.swap(say, [v * 3 for v in box_], list_, frame, rest, CELL, 0.3, over="over front")
        things[name] = t
        return gone
    # the cottage: somebody is in
    def cottage(q):
        f = copy(front)
        if q.get("lights") is not None:
            for a in (18.5, 29.5):
                w = (np.abs(Xx - a) < 2.4) & (np.abs(Yy - 32.5) < 2.4)
                if state == "storm" and a < 20:
                    continue
                f.put(w, "#FFD466" if q["lights"] else T("#5A6E90"), 0.04).put(w & ((np.abs(Xx - a) < 0.4) | (np.abs(Yy - 32.5) < 0.4)), T("#FFF4E0"))
        if q.get("open"):
            d = (np.abs(Xx - 24) < 2.1) & (Yy > 32) & (Yy < 40)
            f.put(d, "#FFC45A", 0.05).put(d & (Xx < 22 + (1 if q["open"] > 1 else 2)), T("#3E7090"))
            f.put(d & (Xx > 22.9) & (Yy > 39), T("#D8A050"))
        if q.get("who"):                                         # a mouse with a red scarf
            y, rows = 35 + (q["who"] == 1), ["g.g", "ggg", "epe", "rrr", "ggg"][:5 - (q["who"] == 1)]
            f.rows(23, y, rows, {"g": "#8C7E90", "e": "#1E161C", "p": "#F4A0A8", "r": "#E0402E"})
            f.own = np.zeros((B, A), bool)
            f.own[y:y + len(rows), 23:26] = [[c != "." for c in r] for r in rows]
        return solid(f)
    door = [(0.12, dict(open=1)), (0.18, dict(open=2)), (0.18, dict(open=2, who=1)), (0.55, dict(open=2, who=2)), (0.16, dict(open=2, who=1)), (0.4, dict(open=2, who=2)), (0.16, dict(open=2, who=1)), (0.12, dict(open=1))]
    on, off_ = dict(lights=1), dict(lights=0)
    first, other = (off_, on) if lit else (on, off_)
    blink = [(0.35, first), (0.2, other), (0.2, first), (0.2, other), (0.7, first)]
    house_gone = add("cottage", "The cottage", [13, 13, 22, 28], [Answer("door", door, 4), Answer("lights", blink, 1), Answer("heart", door[:4] + [(0.8, dict(open=2, who=2)), *door[-2:]], 5, True, more=heart(29, 9, 0.5))], cottage)
    # the tree: what hangs in it comes down, and is there again
    def tree(q):
        f = copy(front)
        s = q["sway"]
        area = (Xx > 52) & (Xx < A - 3) & (Yy > 14) & (Yy < 30)
        bare = copy(before_tree)
        k = np.where(Yy < 25, s, 0).astype(int)
        jx = np.clip(np.floor(Xx).astype(int) - k, 0, A - 1)
        jy = np.floor(Yy).astype(int)
        from_ = crown[jy, jx] | trunk[jy, jx]
        f.c[area], f.on[area] = bare.c[area], bare.on[area]
        m = area & from_
        f.c[m], f.on[m] = front.c[jy, jx][m], True
        return solid(f)
    shake = [(0.10, dict(sway=1)), (0.12, dict(sway=-1)), (0.10, dict(sway=1)), (0.12, dict(sway=-1)), (0.10, dict(sway=1))]
    quiet = [(1.3, None)]
    fruit = (["r"], {"r": T("#E8483E")}) if not (snow or ice or state == "wind") else (["w"], {"w": T("#FFFFFF")}) if snow or ice else (["o"], {"o": T("#E8963A")})
    def fall(s):
        out_ = []
        for i, (x, y, late) in enumerate(((57, 23, 0.15), (61, 21, 0.3), (64, 24, 0.22), (59, 19, 0.45), (66, 21, 0.5))):
            if fruit[0] == ["r"]:
                p = [(late, 0, 0), (late + 0.35, 0, 41 - y), (late + 0.45, -1, 40 - y), (late + 0.56, -2, 41 - y), (1.75, -2, 41 - y)]
            else:
                p = [(late, 0, 0), (late + 0.4, 2 if state == "wind" else 1, 6), (late + 0.8, 0 if state != "wind" else 4, 12), (late + 1.15, 1 if state != "wind" else 5, 41 - y)]
            out_.append(fly(*fruit, x, y, walk(p, 0.05), s))
        return out_
    WING = (["b.b", "bbb", "b.b"], ["...", "bbb", "..."])
    def butterfly(x, y, color, path):
        return lambda s: [fly(w, {"b": color}, x, y, walk(path), s, beat=(i, 0.12)) for i, w in enumerate(WING)]
    BIRD = (["b..b", ".bb."], [".bb.", "b..b"])
    def birds(s):
        return [fly(w, {"b": "#2E3A5A" if part == "day" else "#F4E4D8"}, 60 + 2 * j, 17, walk([(0.12 + 0.12 * j, 0, 0), (s - 0.1 * (2 - j), -34 + 9 * j, -13)], 0.06), s, beat=(i, 0.14)) for i, w in enumerate(BIRD) for j in range(2)]
    tree_gone = add("tree", "The tree", [54, 14, 15, 28], [Answer("shake", shake + quiet, 2, more=fall), Answer("birds", shake[:3] + [(2.0, None)], 3, True, more=birds)], tree)
    if not (snow or ice or state in ("storm", "hot")):           # the flowers nod, and have a visitor
        def beds(q):
            f = copy(front)
            for i, a in enumerate((8, 13, 35, 40)):
                y = 37 + i % 3
                m = (Xx > a) & (Xx < a + 3) & (Yy > y) & (Yy < y + 3)
                f.c[m], f.on[m] = before_flowers.c[m], before_flowers.on[m]
                f.rows(a + q["nod"], y, FLOWER[:3], {"p": T(("#E8587A", "#F2B23E", "#8A64C8")[i % 3]), "y": T("#FFF0A8")})
            return solid(f)
        nod = [(0.14, dict(nod=1)), (0.14, None), (0.14, dict(nod=-1)), (0.14, None), (0.14, dict(nod=1)), (1.5, None)]
        flower_gone = add("flowers", "The flowers", [33, 34, 10, 10], [Answer("visitor", nod, 1, more=butterfly(36, 34, "#F2B23E" if part == "day" else "#F6E0FF", [(0.1, 0, 0), (0.6, -3, -6), (1.0, 2, -8), (1.5, -1, -13), (2.1, 6, -18)]))], beds)
    else:
        flower_gone = np.zeros((H, W), bool)
    if n < 3:                                                    # the sun is pleased, the moon winks
        cx, cy = 55, 12 + (4 if part == "dusk" else 0)
        def smile(s):
            ink_, t = {"d": "#8A4A1E", "p": "#F08A5A"}, [(0.1, 0, 0), (s - 0.1, 0, 0)]
            eyes = [fly(["d...d"], ink_, cx - 3, cy - 1, q, s) for q in ([(0.1, 0, 0), (0.9, 0, 0)], [(1.1, 0, 0), (s - 0.1, 0, 0)])]
            return eyes + [fly(["d...d", ".ddd."], ink_, cx - 3, cy + 1, t, s)]
        def star(s):                                             # one that falls
            out_ = []
            for i, (r, late) in enumerate(((["y"], 0.0), (["o"], 0.07), (["o"], 0.14), (["d"], 0.21), (["d"], 0.28))):
                out_.append(fly(r, {"y": "#FFFFFF", "o": "#FFE9A8", "d": "#8A94D0"}, 46, 7, walk([(0.15 + late, 0, 0), (1.15 + late, -36, 15)], 0.03), s))
            return out_
        night = part == "night"
        things["sky"] = dict(say="The moon" if night else "The sun", box=[v * 3 for v in (cx - 8, cy - 7, 16, 14)], off=[], answers=[touch.written(Answer("star" if night else "smile", [(1.6 if night else 2.0, None)], 1, more=star if night else smile), [])])
    if state != "storm":
        q0 = lambda rows, up=0: solid(flock(rows, up))
        pose = lambda q: q0(*q)
        if asleep:
            list_ = [Answer("look", [(0.7, (NAP_ONE, 0)), (0.9, (NAP_LOOK, 0)), (0.3, (NAP_ONE, 0))], 2),
                     Answer("dream", [(2.0, (NAP, 0))], 1, True, more=heart(44, 32))]
        else:
            list_ = [Answer("baa", [(0.15, (LOOK, 0)), (0.35, (BAA, 0)), (0.15, (LOOK, 0)), (0.5, (BAA, 0)), (0.4, (LOOK, 0))], 4),
                     Answer("hop", [(0.12, (LOOK, 0)), (0.08, (JUMP, 1)), (0.10, (JUMP, 3)), (0.12, (JUMP, 4)), (0.10, (JUMP, 3)), (0.08, (JUMP, 1)), (0.14, (LOOK, 0)), (0.08, (JUMP, 1)), (0.12, (JUMP, 2)), (0.08, (JUMP, 1)), (0.5, (LOOK, 0))], 4),
                     Answer("heart", [(0.2, (LOOK, 0)), (1.6, (GLAD, 0)), (0.2, (LOOK, 0))], 2, True, more=heart(44, 30))]
        t, _ = touch.swap("The sheep", [v * 3 for v in (40, 30, 17, 15)], list_, pose, solid(sheep), CELL, 0.4, "sheep", "over sheep")
        things["sheep"] = t
        gone = np.zeros((H, W), bool)
        for a in list_:
            for _, q in a.beats:
                if q is not None:
                    gone |= (solid(sheep) != "") & (pose(q) == "")
        if gone.any():
            bounce = [move("y", 6 if asleep else 2, (0, 0), (0.5, 0 if asleep else -1.6), (1, 0), ease="step")]
            full = solid(sheep)
            k = next(i for i, l in enumerate(out) if l.get("_tag") == "sheep")
            out = [l for l in out if l.get("_tag") != "sheep"]
            out[k:k] = [{**l, "_tag": g} for g, m in (("sheep", ~gone), ("sheep off", gone)) for l in touch.dots(np.where(m, full, ""), CELL, 0.4, moves=bounce)]
            t["off"] = ["sheep off"]
    else:                                                        # inside, behind the pane
        def pane(q):
            f = copy(front)
            f.rows(16, 30, q, {**ink, "w": "#FFFDF4", "k": "#3A2E34", "r": "#E05A5A", "g": "#FFD466"})
            return solid(f)
        add("sheep", "The sheep", [14, 28, 10, 10], [Answer("wave", [(0.3, [".www.", "wwwww", "kkkkk", "kkkkk", ".kkk."]), (0.25, [".www.", "wwwww", "kekek", "kkrkk", ".kkk."]), (0.2, [".wwwk", "wwwwk", "kekek", "kkrkk", ".kkk."]), (0.2, [".www.", "wwwwk", "kekek", "kkrkk", ".kkk."]), (0.2, [".wwwk", "wwwwk", "kekek", "kkrkk", ".kkk."]), (0.5, [".www.", "wwwww", "kekek", "kkrkk", ".kkk."])], 3), Answer("heart", [(1.7, [".www.", "wwwww", "kkkkk", "krkrk", ".kkk."])], 1, True, more=heart(17, 26, 0.2))], pane)
    # what is gone for a moment rests on its own
    gone = {"cottage": house_gone, "tree": tree_gone & ~house_gone, "flowers": flower_gone & ~house_gone & ~tree_gone}
    every = house_gone | tree_gone | flower_gone
    still = flat(sheet, ps["front"][0], ps["front"][1] & ~every, 0.3)
    for k, m in gone.items():
        if m.any():
            still += [{**l, "_tag": k + " off"} for l in touch.dots(np.where(m, rest, ""), CELL, 0.3)]
            things[k]["off"] = [k + " off"]
    out[at_front:and_more] = still + [touch.mark("over front")]
    return out, dict(things)


run(__file__, draw)
