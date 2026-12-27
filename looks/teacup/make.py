"""Storm in a teacup: all the weather there is, over one cup of tea."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
import touch
from touch import Answer, flies

CUP, SEA, SAUCER, TABLE, BOAT, SAIL, CREAM, SPOON, SUGAR, CLOTH, STRAW, ICE, RIM = range(13)


def biscuit(c, x, y, part, turn=0.0, bites=0):
    """The sun is a slice of lemon, the moon a biscuit with a bite."""
    j, i = np.mgrid[0:H, 0:W] + 0.5
    low = 22 if part == "dusk" else 0
    r, a = np.hypot(i - x, j - y - low), np.arctan2(j - y - low, i - x)
    if part == "night":
        c = np.clip(c + 0.20 * np.clip(1 - r / 40, 0, 1)[..., None] ** 2 * rgb8("#FFE0B0"), 0, 1)
        on = (r + 0.7 * np.sin(a * 16) < 17) & (np.hypot(i - x + 12, j - y + 8) > 11 + 1.2 * np.sin(np.arctan2(j - y + 8, i - x + 12) * 9))
        col = mix(rgb8("#B87838"), rgb8("#F0C078"), np.clip(1.15 - r / 19 + 0.5 * (rough(i * 0.5, j * 0.5) - 0.5), 0, 1))
        for u, v, big in ((17, -9, 9), (17, 7, 8))[:bites]:
            on &= np.hypot(i - x - u, j - y - v) > big + 1.0 * np.sin(np.arctan2(j - y - v, i - x - u) * 7)
        chip = np.zeros((H, W), bool)
        for u, v in ((3, -7), (8, 2), (-1, 6), (4, 11), (-7, 11), (11, -5)):
            chip |= np.hypot(i - x - u, j - y - v) < 2.1
        col = np.where(chip[..., None], rgb8("#5A3420"), col)
        return over(c, col, on.astype(float))
    c = np.clip(c + 0.45 * np.clip(1 - r / 48, 0, 1)[..., None] ** 2 * rgb8("#FFF0A0"), 0, 1)
    hue = ("#FFD430", "#FFF6C8", "#FFE25A", "#FFF09A") if part == "day" else ("#F88A3A", "#FFE0B8", "#FFA850", "#FFCB82")
    seg = np.abs(np.modf((a + math.pi + math.radians(turn)) / (math.pi / 4))[0] - 0.5)
    col = np.where((r > 16)[..., None], rgb8(hue[0]), np.where(((r > 14) | (seg > 0.44) | (r < 2))[..., None], rgb8(hue[1]), mix(rgb8(hue[2]), rgb8(hue[3]), rough(i * 0.4 + 9, j * 0.4))))
    return over(c, col, np.clip(18.5 - r, 0, 1))


EYE, TO, SCALE, STILL = (0, 5.0, 13.5), (0, 1.35, 0), 27.5, (0.5, 0.665)


def table(state, part, rock=0.0, up=0.0, hops=(0, 0, 0), roll=(0, 0, 0), cubes=(0, 0, 0, 0), straw=0.0):
    """The cup on its table. rock: how far the boat leans; up: how high it is; hops, roll: the lumps of sugar; cubes: how
    deep the ice is; straw: where its end is."""
    wild = {"storm": 1.0, "wind": 0.75, "rain": 0.35, "sleet": 0.35, "showers": 0.3}.get(state, 0.12)
    snow, ice = state == "snow", state == "frost"
    lean = {"storm": 17, "wind": 14}.get(state, 4 if wild > 0.2 else 0)
    lean += rock

    def sea(x, z):
        if ice:
            return 0.02 * rough(x * 3, z * 3)
        return wild * (0.17 * np.sin(x * 3.4 + z * 1.5 + 0.4) + 0.09 * np.sin(x * 7.1 - z * 2.6)) + 0.012 * np.sin(x * 13 + z * 5)

    def parts(x, y, z):
        r = np.hypot(x, z)
        out = turned(r, y, [(0.08, 0.62), (0.16, 0.66), (0.24, 0.62), (0.5, 1.02), (1.0, 1.50), (1.5, 1.74), (1.9, 1.86)])
        inn = turned(r, y, [(0.34, 0.60), (0.55, 0.92), (1.0, 1.40), (1.5, 1.65), (2.1, 1.80)])
        yield np.maximum(out, -inn), CUP
        yield np.hypot(r - 1.83, y - 1.90) - 0.050, RIM
        X, Y = x - 1.92, y - 1.12
        yield np.hypot(np.hypot(X * 0.95 - 0.12, Y) - 0.46, z) - 0.115 + 9.0 * (r < 1.42), CUP
        yield np.maximum(np.maximum(y - 1.62 - sea(x, z), inn - 0.03), 1.1 - y) * 0.7, SEA
        yield turned(r, y, [(0.0, 1.3), (0.06, 1.5), (0.10, 2.2), (0.24, 2.66)]), SAUCER
        yield np.hypot(r - 2.66, y - 0.235) - 0.035, RIM
        yield y, TABLE
        if state == "hot":                                       # iced tea: cubes and a straw
            yield stick(x, y, z, (0.5, 1.0, 0.2), (1.25 + straw, 3.15, 0.1), 0.085), STRAW
            for (a, b, c, t), sink in zip(((-0.55, 1.62, 0.45, 20), (0.15, 1.60, 0.85, -15), (0.55, 1.63, -0.45, 40), (-0.75, 1.60, -0.4, 5)), cubes):
                b, t = b + sink, t + sink * 90
                u, w = spin(x - a, z - c, t)
                v, w = spin(y - b, w, 14)
                yield box(u, v, w, 0.27, 0.24, 0.27, 0.06), ICE
        else:                                                    # a paper boat
            b, q = spin((x + 0.18) / 1.3, (y - up - 1.70 - (0.02 if ice else float(sea(np.array(-0.18), np.array(0.35))))) / 1.3, -lean)
            t = (z - 0.30) / 1.3
            hull = np.maximum(np.abs(t) - 0.05 - 0.26 * np.clip(q + 0.10, 0, 1) * (1 - np.clip(np.abs(b) / 0.98, 0, 1) ** 2) * 2.2, np.maximum(-0.06 - q, q - 0.24 - 0.34 * np.abs(b) ** 2))
            yield np.maximum(hull, np.abs(b) - 0.50 - 0.42 * np.clip(q + 0.06, 0, 0.6)) * 0.6, BOAT
            yield np.maximum(np.abs(t) - 0.035 - 0.05 * np.clip(1.1 - q, 0, 1), np.maximum(np.abs(b) - 0.40 * np.clip((1.12 - q) / 0.86, 0, 1), 0.10 - q)) * 0.7, SAIL
        u, w = spin(x + 1.1, z - 2.25, 12)                       # the spoon
        yield np.minimum(ball(u + 0.75, y - 0.26, w, 0.36, 0.07, 0.23), stick(u, y, w, (-0.45, 0.28, 0), (0.95, 0.25, 0), 0.045, 0.06)), SPOON
        for i, (a, c) in enumerate(((2.05, 1.35), (2.42, 1.05), (2.28, 1.30))):
            u, w = spin(x - a, z - c, 25 * i + 10)
            u, v = spin(u, y - 0.36 - (0.36 if i == 2 else 0) - hops[i], roll[i])
            yield box(u, v, w, 0.17, 0.17, 0.17, 0.03), SUGAR
        if snow:                                                 # cream on everything
            yield ball(x - 0.55, y - 1.66, z + 0.55, 0.95, 0.26, 0.75) + 0.05 * (rough(x * 4, y * 4, z * 4) - 0.5), CREAM
            yield np.maximum(np.abs(y - 0.25 - 0.06 * rough(x * 3, z * 3)) - 0.05, np.maximum(r - 2.55, 1.5 - r)) * 0.7, CREAM

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#FBF6EC", "#B4622A", "#FBF6EC", "#8A5A3C", "#F4EEDC", "#FFFDF4", "#FFFFFF", "#D8DCE4", "#FFFFFF", "#C85A5A", "#F05A6A", "#DDF2FC", "#E8B84A")])[m].copy()
        a = np.arctan2(x, z)
        # blue flowers and a band on the china
        k = (m == CUP) & (np.hypot(x, z) > 1.0)
        u, v = np.modf(a * 2.6 + 20)[0] - 0.5, (y - 1.10) * 2.3
        r_, g = np.hypot(u, v), np.arctan2(v, u)
        petal = r_ < 0.26 + 0.12 * np.cos(g * 5)
        leafy = (np.abs(v + 0.35 * np.sin(a * 2.6 * 6.283)) < 0.09)
        base = np.where((k & leafy)[:, None], rgb("#5E9A78"), base)
        base = np.where((k & petal)[:, None], rgb("#3E6CC8"), base)
        base = np.where((k & (r_ < 0.10))[:, None], rgb("#FFD24A"), base)
        base = np.where((k & (np.abs(y - 1.68) < 0.035))[:, None], rgb("#3E6CC8"), base)
        s = m == SAUCER
        q = np.hypot(x, z)
        base = np.where((s & (np.abs(q - 2.36) < 0.05))[:, None], rgb("#3E6CC8"), base)
        t = m == TABLE
        base = np.where(t[:, None], base * (0.72 + 0.55 * rough(x * 1.2, z * 9, 0.0, 3))[:, None] * np.where(np.abs(np.modf(z / 1.4 + 20)[0] - 0.5) > 0.485, 0.55, 1)[:, None], base)
        c = m == SEA
        tea = mix(rgb("#8E3E16"), rgb("#E89A4E"), np.clip(rough(x * 4, z * 6) + (y - 1.62) * 2.6, 0, 1))
        foam = (y - 1.62 > 0.15 * max(wild, 0.55)) & (rough(x * 9, z * 9) > 0.42) & (wild > 0.2)
        tea = np.where(foam[:, None], rgb("#FFF0DC"), tea)
        if ice:
            tea = mix(rgb("#A8DCF4"), rgb("#F2FCFF"), np.clip(rough(x * 3, z * 3) * 1.4 - 0.2, 0, 1))
            tea = np.where((np.abs(rough(x * 2.2 + 4, z * 2.2) - 0.5) < 0.022)[:, None], rgb("#5EA8D8"), tea)
        base = np.where(c[:, None], tea, base)
        b = (m == BOAT) | (m == SAIL)
        base = np.where((b & (m == SAIL) & (np.abs(x + 0.18) < 0.03))[:, None], rgb("#9AB4D8"), base)
        base = np.where(b[:, None], base * 1.45, base)
        st = (m == STRAW) & (np.modf(np.abs(y * 4 + a * 0.3))[0] < 0.5)
        base = np.where(st[:, None], rgb("#FFFFFF"), base)
        if ice or snow:
            hoar = (n[:, 1] > 0.55) & np.isin(m, (SAUCER, RIM, SUGAR, SPOON, TABLE)) & (rough(x * 2.2, z * 2.2) + 0.12 * chance(np.floor(x * 16), np.floor(z * 16)) > (0.30 if snow else 0.62)) & (snow | (m != TABLE))
            base = np.where(hoar[:, None], rgb("#F4FAFF"), base)
        wet = 0.35 * (state in WET)
        return dict(base=base, gloss=np.isin(m, (CUP, SAUCER)) * 0.55 + c * 0.7 + (m == ICE) * 0.9 + t * (0.12 + wet), metal=((m == SPOON) * 0.7 + (m == RIM) * 0.6), thin=(m == SAIL) * 0.5 + (m == CREAM) * 0.3 + (m == ICE) * 0.6)

    light = lamps_(state, part)
    light["dim"] *= 1.15
    lamps = [((-2.8, 3.4, 3.4), "#FFB45A", 4.6)] if part == "night" else []
    return Scene(parts, surface, [((-2.9, 0, -2.9), (2.95, 3.3, 2.9)), ((-14, -0.02, -7), (14, 0.02, 6))], fade([(0, "#D8E4F0"), (1, "#7EA8D8")]), sun=(-0.5, 0.62, 0.60), lamps=lamps, **light)


def shoot(scene, wide=W, high=H, still=STILL):
    p, a, _ = scene.picture(wide, high, EYE, TO, SCALE, still)
    return p, a > 0.5


def draw(state, part):
    creamy, ice = CLOUDS[state] >= 2, state == "frost"
    pic, mask = shoot(table(state, part))
    sky = heaven_(state, part, (170, 32), lamp=biscuit)
    lid = cover_(state, part, 5)
    # the cloud that belongs to the cup
    if creamy or state == "wind":
        col = (PUFF if CLOUDS[state] < 3 else DULL if CLOUDS[state] == 3 else GRIM)[part]
        own, om = lone(*puffs(150, 50, 12, *(col if part != "night" else ("#A8B4DC", "#64749F", "#36446E") if state != "storm" else ("#6C78A8", "#3C4874", "#1E2850")), many=1, big=0.62, thick=1.2 if state == "storm" else 0.8))
    pics = [(sky, np.ones((H, W), bool)), (pic, mask)] + [(p, m) for p, m, _ in lid]
    if creamy:
        pics.append((own, om))
    sheet = Sheet(pics, 91)
    out = flat(sheet, sky, np.ones((H, W), bool), 0.02) + [touch.mark("over sky")] + drift(sheet, lid, 0.05)
    much = {"rain": 1, "sleet": 1, "snow": 1, "showers": 0, "storm": 2}.get(state)
    if state == "storm":
        out += bolt(212, 76, 0.95)
    things, gone = answers(state, part, sheet, sky, pic, mask, creamy and state != "fog")
    out += flat(sheet, pic, mask & ~gone, 0.4)
    for k, t in things.items():                                  # what is gone for a moment rests on its own
        if isinstance(t["off"], np.ndarray):
            out += [{**l, "_tag": k + " off"} for l in touch.dots(np.where(t["off"], touch.inked(sheet, pic, mask, 0.02), ""), CELL, 0.4)]
            t["off"] = [k + " off"] * bool(t["off"].any())
    out.append(touch.mark("over cup"))
    if much is not None:
        out += falls({"sleet": "sleet", "snow": "snow"}.get(state, "rain"), much, (100, 84, 244, 138), part, slant=0.10)
    if creamy and state not in ("fog",):
        out += [{**l, "_tag": "cloud"} for l in sheet.cut(sheet.rows(own, om, 0.03), CELL, 0.7, (0, 0), (168, 104), (0.5, 1), moves=[move("x", LOOP, -4, 4, -4), move("y", 6, 0, -2.5, 0)])]
    if state == "fog":                                           # steam that never goes
        out += haze(part)
    elif state in ("clear", "fair", "partly", "cloudy", "snow", "frost") and not ice:
        for i in range(3):                                       # a little steam
            out.append(steam(140 + i * 28, 112, phase=i / 3))
    if state == "storm":
        out += flash()
    if state == "wind":
        for i in range(5):
            out.append(pixels(["xxxxxxxxxxxxxxx" + "x" * (i % 3) * 5], {"x": "#FFFFFF"}, CELL, 0.65, (0, 0), (0, 40 + i * 31), (0.5, 0.5), alpha=0.5, moves=[move("x", LOOP / 4, -60, 430, phase=i * 0.37 % 1, ease="line")]))
    return out, things


# ---- What happens when somebody taps
FISH = (["......ooo...", "o...ooooooo.", "oo.ooooooko.", "ooooowwwooo.", "oo.oowwwoo..", "o....ooo...."], ["o...........", "oo..oooo....", "ooooooooooo.", ".oo.ooooooko", "....owwwoooo", "......wwwo.."])
BIG_HEART = ["..xxx...xxx..", ".xx.xx.xx.xx.", "xx...xxx...xx", "x.....x.....x", "x...........x", "xx.........xx", ".xx.......xx.", "..xx.....xx..", "...xx...xx...", "....xx.xx....", ".....xxx.....", "......x......"]
STAR = ["..x..", "..x..", "xxxxx", "..x..", "..x.."]


def answers(state, part, sheet, sky, pic, mask, cloud):
    things, gone = {}, np.zeros((H, W), bool)
    snow, ice, hot = state == "snow", state == "frost", state == "hot"
    at = lambda *p: touch.spot(EYE, TO, SCALE, STILL, p, W, H)
    fly = lambda rows, ink, x, y, path, s, **m: flies(rows, ink, CELL, x * CELL, y * CELL, [(t, a * CELL, b * CELL) for t, a, b in path], s, **m)
    none = np.zeros((H, W), bool)
    white = {"day": "#FFFFFF", "dusk": "#FFE8E0", "night": "#DCE6FF"}[part]
    soft = {"day": "#7FA8CC", "dusk": "#8A6484", "night": "#4A5A94"}[part]
    plain = lambda say, box_, *list_, **m: dict(say=say, box=[round(v) for v in box_], off=[], answers=[touch.written(a, []) for a in list_], **m)
    if CLOUDS[state] < 3 and state != "fog":                     # the lemon turns like a wheel, the biscuit is nibbled
        night, low = part == "night", 22 if part == "dusk" else 0
        def lamp(q):
            return heaven_(state, part, (170, 32), lamp=lambda *a: biscuit(*a, **q)), ~none, none
        if night:
            def crumbs(s):
                return [fly(["xx", "x."] if i % 2 else ["x"], {"x": ("#E8B468", "#C88C48")[i % 2]}, 178 - 3 * i, 26 + 5 * (i % 3), [(0.15 + 0.1 * i, 0, 0), (0.45 + 0.1 * i, -1, 6), (0.85 + 0.1 * i, -2, 30)], s) for i in range(7)]
            list_ = [Answer("nibble", [(0.35, dict(bites=1)), (1.1, dict(bites=2)), (0.25, dict(bites=1))], 2, more=crumbs)]
        else:
            list_ = [Answer("roll", [(0.075 if k < 8 else 0.11, dict(turn=11.25 * (k % 4)) if k % 4 else None) for k in range(1, 16)], 2)]
        t, _, _ = touch.thing("The biscuit moon" if night else "The lemon sun", [148, 10 + low, 44, 44], list_, lamp, (sky, ~none, none), sheet, CELL, 0.03)
        things["sky"] = dict(t, off=[], over="over sky")
    # the cup: steam, and once in a while a heart of it
    def curls(s):
        if ice or hot:                                           # it is cold: it sparkles
            return [fly(STAR if k % 2 else ["x"], {"x": white}, 66 + (i * 37) % 80, 92 + (i * 17) % 34, [(0.08 + 0.16 * i + 0.1 * k, 0, 0), (0.18 + 0.16 * i + 0.1 * k, 0, 0)], s) for i in range(8) for k in range(3)]
        g = [["."] * 9 for _ in range(16)]
        for j in range(16):
            a = 4 + 2.6 * math.sin(j * 0.55)
            for i in range(9):
                if abs(i - a) < 1.3:
                    g[j][i] = "x"
        def curl(way):                                           # with a shadow, or nobody sees it before a white sky
            r = ["".join(l[::way]) for l in g]
            return ["".join("x" if c == "x" else "s" if i and l[i - 1] == "x" else "." for i, c in enumerate(l + ".")) for l in r]
        return [fly(curl(1 if i % 2 else -1), {"x": white, "s": soft}, 84 + 16 * i, 76 - 3 * (i % 2), [(0.05 + 0.18 * i, 0, 0), (1.5 + 0.18 * i, 0, -26)], s, fade=0.8) for i in range(4)]
    love = [r + "." for r in BIG_HEART]
    love = ["".join("x" if c == "x" else "s" if i and r[i - 1] == "x" else "." for i, c in enumerate(r)) for r in love]
    def heart(s):
        return [fly(love, {"x": white, "s": soft}, 136, 74, [(0.1, 0, 0), (1.0, 2, -6), (2.0, -1, -11), (2.7, 1, -15)], s, fade=0.95)]
    x0, y0 = at(-1.9, 1.9, 0)
    things["cup"] = plain("The cup of tea", (x0 - 2, y0 - 4, 142, H - y0 + 4), Answer("steam", [(2.3, None)], 1, more=curls), Answer("heart", [(2.8, None)], 1, True, more=heart), over="over cup")

    def add(name, say, box_, area, list_):
        nonlocal gone
        rest = pic, mask, none
        frame = lambda q: touch.within(rest, area, lambda w, h, s: shoot(table(state, part, **q), w, h, s(*STILL)))
        t, g, _ = touch.thing(say, [round(v) for v in box_], list_, frame, rest, sheet, CELL, 0.4)
        g &= ~gone
        gone |= g
        things[name] = dict(t, off=g, over="over cup")
    # sugar that cannot sit still
    x, y = at(2.25, 0.6, 1.25)
    a = round(x)
    arc = lambda k, t: 0.75 * k * 4 * t * (1 - t)
    hop = [(0.07, dict(hops=(0, 0, arc(1, t)), roll=(0, 0, 90 * t))) for t in (0.12, 0.27, 0.42, 0.58, 0.73, 0.88)]
    wave = [(0.11, dict(hops=tuple(arc(0.55, t - 0.32 * i) if 0 < t - 0.32 * i < 1 else 0 for i in (0, 1)) + (max(0.0, arc(0.55, min(1, max(0, t - 0.32)))) + arc(0.5, min(1, max(0, t - 0.7))),))) for t in np.arange(0.18, 1.7, 0.22)]
    add("sugar", "The sugar", (x - 16, y - 18, 32, 34), (max(0, a - 26), W, max(0, round(y) - 44), min(H, round(y) + 24)),
        [Answer("somersault", [*hop, (0.25, None), *hop, (0.3, None)], 3), Answer("wave", [*wave, (0.3, None)], 4),
         Answer("heart", [*hop, (1.5, None)], 7, True, more=touch.heart(x * CELL, (y - 18) * CELL, CELL, 0.35))])
    # the boat, or the ice
    x, y = at(-0.18, 2.0, 0.3)
    area = (round(x) - 48, round(x) + 60, 40, 100)
    def leap(s):                                                 # nobody knows how it got into the tea
        ink, X, Y = {"o": "#F2843A", "w": "#FFD9A8", "k": "#2A1A1A"}, x + 26, 87
        out = [fly(FISH[k], ink, X, Y, [(a, p[0], p[1]), (b, q[0], q[1])], s, ease="line") for k, a, b, p, q in ((0, 0.30, 0.42, (-6, 0), (-4, -13)), (0, 0.42, 0.56, (-4, -13), (0, -20)), (0, 0.56, 0.68, (0, -20), (4, -21)), (1, 0.68, 0.84, (4, -21), (10, -15)), (1, 0.84, 1.0, (10, -15), (14, 0)))]
        for t0, X0 in ((0.24, X - 8), (0.96, X + 14)):
            out += [fly(["x"], {"x": "#FFE6C8"}, X0, Y + 2, [(t0, 0, 0), (t0 + 0.16, 3 * d, -6), (t0 + 0.34, 6 * d, 0)], s) for d in (-1, -0.4, 0.4, 1)]
        return out
    if hot:
        bob = lambda *c, s=0.0: dict(cubes=c, straw=s)
        clink = [(0.10, bob(-0.10, 0, -0.06, 0, s=0.05)), (0.12, bob(-0.16, 0.05, -0.12, 0.04, s=0.12)), (0.12, bob(-0.04, -0.14, 0.05, -0.10, s=0.05)), (0.12, bob(0.06, -0.06, 0.02, 0.05, s=-0.06)), (0.14, bob(0.02, 0.05, -0.08, 0.02, s=-0.10)), (0.14, bob(-0.04, 0.02, 0.0, -0.04, s=-0.03))]
        add("ice", "The ice", (x - 22, y - 8, 66, 22), area, [Answer("clink", [*clink, (0.3, None)], 2), Answer("fish", [(0.2, None), *clink[:2], (0.5, None), *clink[2:], (0.2, None)], 4, True, more=leap)])
    else:
        r = lambda k, u=0.0: dict(rock=k, up=u)
        rock = [(0.09, r(5)), (0.14, r(11, 0.03)), (0.09, r(4)), (0.09, r(-5)), (0.14, r(-10, 0.03)), (0.09, r(-5)), (0.09, r(4)), (0.13, r(8, 0.02)), (0.09, r(3)), (0.12, r(-5)), (0.12, r(-3)), (0.14, r(3))]
        bounce = [(0.08, r(0, 0.10)), (0.08, r(-3, 0.22)), (0.10, r(-4, 0.28)), (0.08, r(0, 0.20)), (0.08, r(3, 0.06)), (0.12, r(2, -0.07)), (0.10, r(0, 0.05))]
        if ice:                                                  # frozen in: it can only shiver
            rock = [(0.06, r(v)) for v in (3, -3) * 5]
            bounce = [(0.07, r(v)) for v in (5, 2, 5, 2)] + [(1.3, r(5))]
        list_ = [Answer("rock", [*rock, (0.3, None)], 2), Answer("bounce", [*bounce, (0.3, None)], 3)]
        list_.append(Answer("heart", [*rock[:8], (0.9, None)], 9, True, more=touch.heart(x * CELL, (y - 22) * CELL, CELL, 0.3)) if ice else Answer("fish", [(0.25, None), *rock[:7], (0.9, None)], 5, True, more=leap))
        add("boat", "The paper boat", (x - 24, y - 34, 50, 44), area, list_)
    if cloud:                                                    # squeeze the cloud, and out it comes
        kind = {"snow": "snow", "sleet": "both"}.get(state, "rain")
        def pour(s):
            out = []
            for i in range(18):
                flake = kind == "snow" or kind == "both" and i % 2
                X, late = 66 + (i * 31) % 76, 0.05 + 0.05 * i
                far = 34 + (i * 13) % 10
                if flake:
                    out.append(fly([".x.", "xxx", ".x."] if i % 3 else ["xx", "xx"], {"x": white}, X, 50, [(late, 0, 0), (late + 0.5, 3, far / 2), (late + 1.0, -1, far)], s))
                else:
                    out.append(fly([".x", ".x", "x.", "x."], {"x": "#BFE0FF" if part != "day" else "#5E9CE0"}, X, 50, [(late, 0, 0), (late + 0.34, -3, far)], s, ease="line"))
            if state == "storm":
                b = [".....yyy", "....yyy.", "...yyy..", "..yyyyyy", "....yyy.", "...yyy..", "..yyy...", "..yy....", ".yy.....", ".y......"]
                out += [fly(b, {"y": "#FFE680"}, 128, 58, [(a, 0, 0), (a + 0.12, 0, 0)], s) for a in (0.1, 0.32)]
            return out
        def bow(s):                                              # a rainbow, just over the cup
            j, i = np.mgrid[0:34, 0:68] + 0.5
            q = np.hypot(i - 34, j - 34)
            out = []
            for k, c in enumerate(("#F0605A", "#F8A048", "#FBE060", "#6CC878", "#5AA0E8", "#9A72D8")):
                m = (q < 33 - 2 * k) & (q >= 31 - 2 * k)
                out.append(fly(["".join("x" if v else "." for v in l) for l in m], {"x": c}, 107, 68, [(0.15 + 0.07 * k, 0, 0), (2.3 + 0.05 * k, 0, 0)], s, fade=0.8))
            return out
        things["cloud"] = {**plain("The cloud", (62, 32, 80, 26), Answer("pour", [(2.1, None)], 1, more=pour), Answer("rainbow", [(2.7, None)], 1, True, more=bow)), "with": "cloud"}
    return things, gone


run(__file__, draw)
