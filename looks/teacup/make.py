"""Storm in a teacup: all the weather there is, over one cup of tea."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *

CUP, SEA, SAUCER, TABLE, BOAT, SAIL, CREAM, SPOON, SUGAR, CLOTH, STRAW, ICE, RIM = range(13)


def biscuit(c, x, y, part):
    """The sun is a slice of lemon, the moon a biscuit with a bite."""
    j, i = np.mgrid[0:H, 0:W] + 0.5
    low = 22 if part == "dusk" else 0
    r, a = np.hypot(i - x, j - y - low), np.arctan2(j - y - low, i - x)
    if part == "night":
        c = np.clip(c + 0.20 * np.clip(1 - r / 40, 0, 1)[..., None] ** 2 * rgb8("#FFE0B0"), 0, 1)
        on = (r + 0.7 * np.sin(a * 16) < 17) & (np.hypot(i - x + 12, j - y + 8) > 11 + 1.2 * np.sin(np.arctan2(j - y + 8, i - x + 12) * 9))
        col = mix(rgb8("#B87838"), rgb8("#F0C078"), np.clip(1.15 - r / 19 + 0.5 * (rough(i * 0.5, j * 0.5) - 0.5), 0, 1))
        chip = np.zeros((H, W), bool)
        for u, v in ((3, -7), (8, 2), (-1, 6), (4, 11), (-7, 11), (11, -5)):
            chip |= np.hypot(i - x - u, j - y - v) < 2.1
        col = np.where(chip[..., None], rgb8("#5A3420"), col)
        return over(c, col, on.astype(float))
    c = np.clip(c + 0.45 * np.clip(1 - r / 48, 0, 1)[..., None] ** 2 * rgb8("#FFF0A0"), 0, 1)
    hue = ("#FFD430", "#FFF6C8", "#FFE25A", "#FFF09A") if part == "day" else ("#F88A3A", "#FFE0B8", "#FFA850", "#FFCB82")
    seg = np.abs(np.modf((a + math.pi) / (math.pi / 4))[0] - 0.5)
    col = np.where((r > 16)[..., None], rgb8(hue[0]), np.where(((r > 14) | (seg > 0.44) | (r < 2))[..., None], rgb8(hue[1]), mix(rgb8(hue[2]), rgb8(hue[3]), rough(i * 0.4 + 9, j * 0.4))))
    return over(c, col, np.clip(18.5 - r, 0, 1))


def draw(state, part):
    wild = {"storm": 1.0, "wind": 0.75, "rain": 0.35, "sleet": 0.35, "showers": 0.3}.get(state, 0.12)
    snow, ice = state == "snow", state == "frost"
    lean = {"storm": 17, "wind": 14}.get(state, 4 if wild > 0.2 else 0)
    creamy = CLOUDS[state] >= 2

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
            yield stick(x, y, z, (0.5, 1.0, 0.2), (1.25, 3.15, 0.1), 0.085), STRAW
            for a, b, c, t in ((-0.55, 1.62, 0.45, 20), (0.15, 1.60, 0.85, -15), (0.55, 1.63, -0.45, 40), (-0.75, 1.60, -0.4, 5)):
                u, w = spin(x - a, z - c, t)
                v, w = spin(y - b, w, 14)
                yield box(u, v, w, 0.27, 0.24, 0.27, 0.06), ICE
        else:                                                    # a paper boat
            b, q = spin((x + 0.18) / 1.3, (y - 1.70 - (0.02 if ice else float(sea(np.array(-0.18), np.array(0.35))))) / 1.3, -lean)
            t = (z - 0.30) / 1.3
            hull = np.maximum(np.abs(t) - 0.05 - 0.26 * np.clip(q + 0.10, 0, 1) * (1 - np.clip(np.abs(b) / 0.98, 0, 1) ** 2) * 2.2, np.maximum(-0.06 - q, q - 0.24 - 0.34 * np.abs(b) ** 2))
            yield np.maximum(hull, np.abs(b) - 0.50 - 0.42 * np.clip(q + 0.06, 0, 0.6)) * 0.6, BOAT
            yield np.maximum(np.abs(t) - 0.035 - 0.05 * np.clip(1.1 - q, 0, 1), np.maximum(np.abs(b) - 0.40 * np.clip((1.12 - q) / 0.86, 0, 1), 0.10 - q)) * 0.7, SAIL
        u, w = spin(x + 1.1, z - 2.25, 12)                       # the spoon
        yield np.minimum(ball(u + 0.75, y - 0.26, w, 0.36, 0.07, 0.23), stick(u, y, w, (-0.45, 0.28, 0), (0.95, 0.25, 0), 0.045, 0.06)), SPOON
        for i, (a, c) in enumerate(((2.05, 1.35), (2.42, 1.05), (2.28, 1.30))):
            u, w = spin(x - a, z - c, 25 * i + 10)
            yield box(u, y - 0.36 - (0.36 if i == 2 else 0), w, 0.17, 0.17, 0.17, 0.03), SUGAR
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
    scene = Scene(parts, surface, [((-2.9, 0, -2.9), (2.95, 3.3, 2.9)), ((-14, -0.02, -7), (14, 0.02, 6))], fade([(0, "#D8E4F0"), (1, "#7EA8D8")]), sun=(-0.5, 0.62, 0.60), lamps=lamps, **light)
    pic, a, _ = scene.picture(W, H, (0, 5.0, 13.5), (0, 1.35, 0), 27.5, (0.5, 0.665))
    mask = a > 0.5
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
    out = flat(sheet, sky, np.ones((H, W), bool), 0.02) + drift(sheet, lid, 0.05)
    much = {"rain": 1, "sleet": 1, "snow": 1, "showers": 0, "storm": 2}.get(state)
    if state == "storm":
        out += bolt(212, 76, 0.95)
    out += flat(sheet, pic, mask, 0.4)
    if much is not None:
        out += falls({"sleet": "sleet", "snow": "snow"}.get(state, "rain"), much, (100, 84, 244, 138), part, slant=0.10)
    if creamy and state not in ("fog",):
        out += sheet.cut(sheet.rows(own, om, 0.03), CELL, 0.7, (0, 0), (168, 104), (0.5, 1), moves=[move("x", LOOP, -4, 4, -4), move("y", 6, 0, -2.5, 0)])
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
    return out


run(__file__, draw)
