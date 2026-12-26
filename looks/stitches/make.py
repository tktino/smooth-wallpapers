"""A cottage and a sheep, stitch by stitch on linen. 72 by 48 crosses, each three pixels wide."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *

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
    # the tree
    lean = {"wind": 3.2, "storm": 2.0}.get(state, 0)
    tx = 61 + lean * np.clip((40 - Yy) / 16, 0, 1) ** 1.5
    front.put((np.abs(Xx - tx) < 1.1) & (Yy > 24) & (Yy < 40), T("#7A5236"))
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
        rows = NAP if asleep else SHEEP
        y0 = 43 - len(rows)
        sheep.rows(43, y0, rows, ink)
        if state in ("rain", "sleet", "showers"):                # a yellow umbrella
            for j, r in enumerate(["....yyyy....", "..yyoyyoyy..", ".yyoyyyyoyy.", "yyyoyyyyoyyy", "y..y.b..y..y"]):
                sheep.rows(42, y0 - 6 + j, [r], {"y": T("#F6C83E"), "o": T("#D89A24"), "b": T("#6A4A34")})
            sheep.rows(47, y0 - 1, ["b", "b"], {"b": T("#6A4A34")})
        if snow or state == "sleet" or ice:
            sheep.rows(43, y0 + 5, ["..rrr", "...r."], {"r": T("#D8403A")})
        if state == "hot" and part == "day":                     # dark glasses
            sheep.rows(43, y0 + 3, ["bbbb"], {"b": "#101018"}).rows(41, y0 + 6, [".", "c", "c"], {"c": T("#F28A9C")})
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
    out += flat(sheet, *ps["front"], 0.3)
    if sheep.on.any():
        out += flat(sheet, *ps["sheep"], 0.4, moves=[move("y", 6 if asleep else 2, (0, 0), (0.5, 0 if asleep else -1.6), (1, 0), ease="step")])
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
    return out


run(__file__, draw)
