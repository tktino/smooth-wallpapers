"""Socks and Tiny at the window. What they do says what it is like outside."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
from cats import *

SILL, WALL, FRAME, CURTAIN, POT, LEAF, BLANKET, FISH, BOOK = range(9)
T, S = GRAY, BLACK
Y0 = 0.10
UP, AWAY = dict(wide=0.050), dict(face=180)


def cast(state, part):
    """Tiny is left or in front, Socks is where the fun is."""
    a = lambda k, x, z=0.10, s=0.95, **m: Cat(k, (x, Y0, z, s), **m)
    big = dict(wide=0.078)
    if part == "night" and state in ("clear", "fair", "partly", "cloudy"):
        return [a(T, -1.15, pose="curl", closed=True), a(S, 1.15, face=180, turn=(18, -10, 0))]
    return {
        "clear": [a(T, -1.35, pose="loaf", closed=True), a(S, 1.05, pose="flop", closed=True, mirror=True)],
        "fair": [a(T, -1.15, turn=(-10, 0, 0)), a(S, 1.15, pose="loaf", closed=True)],
        "partly": [a(T, -1.10, turn=(14, 0, 6)), a(S, 1.10, turn=(-16, 0, -8))],
        "cloudy": [a(T, -1.15, pose="loaf"), a(S, 1.15, pose="loaf", lid=0.4)],
        "fog": [a(T, -1.10, face=180), a(S, 1.10, turn=(-20, 0, -10), **big)],
        "rain": [a(T, -1.10, face=180, turn=(-14, 0, 0)), a(S, 1.10, face=180, turn=(16, 0, 6))],
        "showers": [a(T, -1.10, face=180, turn=(-20, -10, 0)), a(S, 1.10, turn=(-18, 0, -10), **big)],
        "sleet": [a(T, -0.66, pose="loaf", lid=0.35), a(S, 0.70, pose="loaf", lid=0.5)],
        "snow": [a(T, -1.10, face=180, turn=(-10, -12, 0)), a(S, 1.10, face=180, turn=(12, -14, 8))],
        "storm": [a(T, -0.80, 0.25, pose="loaf", turn=(8, 0, 0), wide=0.088), a(S, 0.86, 0.25, pose="loaf", turn=(-8, 0, 0), wide=0.088)],
        "hot": [a(T, -1.35, pose="flop", closed=True), a(S, 1.35, pose="flop", closed=True, mirror=True)],
        "frost": [a(T, -0.92, pose="curl", closed=True), a(S, 0.95, pose="curl", closed=True, mirror=True)],
        "wind": [a(T, -1.10, turn=(24, 0, 4), **big), a(S, 1.10, face=180, turn=(20, -8, 0))],
    }[state]


def outside(state, part):
    """The sky, and a garden with hills and a tree before it."""
    c = heaven_(state, part, (146, 34))
    y, x = np.mgrid[0:H, 0:W] + 0.5
    n = CLOUDS[state]
    dim = {"day": 1.0, "dusk": 0.72, "night": 0.34}[part] * (1 if n < 3 else 0.80 if n == 3 else 0.6) * ({"day": 1.25, "dusk": 1.35, "night": 2.1}[part] if state == "snow" else 1.7 if state == "frost" and part == "night" else 1)
    tint = {"day": "#FFFFFF", "dusk": "#FFC0B8", "night": "#90A8F0"}[part]
    white, mist = state in ("snow", "frost"), rgb8(MURK[part][2])
    for i, (top, g) in enumerate(((78, "#9CC8B8"), (88, "#78B47C"), (98, "#58A050"))):
        edge = top - 9 * (rough(x * 0.018 * (1 + 0.5 * i) + 7 * i, np.full_like(x, i * 3.0)) - 0.3) * 2
        tone = 0.86 + 0.28 * rough(x * 0.22, y * 0.22, float(i))
        col = (rgb8("#E8F0FA") if white else rgb8(g)) * tone[..., None] * dim * rgb8(tint)
        if state == "fog":
            col = col * (0.25 + 0.15 * i) + mist * (0.75 - 0.15 * i)
        c = np.where((y > edge)[..., None], col, c)
    if part != "day":                                            # a house over there, someone is at home
        for q, w in ((52, 7), (150, 6)):
            wall = (np.abs(x - q) < w) & (y > 76) & (y < 90)
            roof = (np.abs(x - q) < w + 2 - (76 - y) * 1.2) & (y <= 76) & (y > 69)
            c = np.where(wall[..., None], rgb8("#4A3E5A") * (1.3 if part == "dusk" else 0.8), np.where(roof[..., None], rgb8("#3A2A44"), c))
            c = np.where(((np.abs(x - q - 2.5) < 1.6) & (np.abs(y - 82) < 2.1))[..., None], rgb8("#FFD070"), c)
    lean = 10 if state == "wind" else 5 if state == "storm" else 0
    bark = rgb8("#5A4030") * dim * rgb8(tint)
    X = x - lean * np.clip((100 - y) / 60, 0, 1) ** 2
    c = np.where(((np.abs(X - 78) < 1.8 + (y - 60) * 0.03) & (y > 52) & (y < 106))[..., None], bark, c)
    crown = np.minimum(np.hypot((X - 78) / 21, (y - 48) / 17), np.hypot((X - 90) / 14, (y - 56) / 11)) + 0.75 * (rough(X * 0.17, y * 0.17) - 0.5)
    k = np.clip(rough(X * 0.33, y * 0.33, 2.0) * 1.7 - 0.35 - 0.012 * (y - 48), 0, 1)
    leaf = mix(rgb8("#2E7A3A"), rgb8("#A8DC64"), k) if not white else mix(rgb8("#8AA4C8"), rgb8("#FFFFFF"), k)
    leaf = leaf * dim * rgb8(tint)
    if state == "fog":
        leaf = leaf * 0.45 + mist * 0.55
    return np.where((crown < 1)[..., None], np.clip(leaf, 0, 1), c)


def draw(state, part):
    who = cast(state, part)
    blow = {"wind": 0.55, "storm": 0.12}.get(state, 0.0)
    warm = state in ("storm", "frost", "sleet")

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        yield box(x, y - 0.00, z - 0.15, 3.6, 0.10, 1.05, 0.04), SILL
        win = np.maximum(np.abs(x) - 2.85, np.abs(y - 1.95) - 1.80)
        yield np.maximum(np.abs(z + 0.95) - 0.10, -win), WALL
        yield np.maximum(np.abs(z - 0.90) - 0.05, y + 0.06), WALL
        yield np.maximum(np.abs(win) - 0.10, np.abs(z + 0.88) - 0.16), FRAME
        yield np.maximum(np.minimum(np.abs(x) - 0.045, np.abs(y - 2.55) - 0.045), np.maximum(np.abs(z + 0.92) - 0.06, win)), FRAME
        q = np.abs(x) - 3.10 + blow * np.where(x < 0, 1.0, 0.25) * (np.clip(3.7 - y, 0, 3) / 3) ** 1.2 * 1.6
        zz = z + 0.55 - 0.07 * np.sin(np.abs(x) * 17 + y * blow * 3) - blow * 0.35 * np.clip(3.7 - y, 0, 3) / 3
        yield np.maximum(np.maximum(np.abs(q) - 0.40 + 0.09 * np.sin(np.clip(y, -1, 4) * 1.1), np.abs(zz) - 0.05), np.maximum(y - 4.2, 0.12 - y)) * 0.5, CURTAIN
        r = np.hypot(x - 2.42, z + 0.35)                          # a plant
        yield turned(r, y - 0.09, [(0, 0.19), (0.32, 0.27), (0.34, 0.30), (0.42, 0.30)], False), POT
        d = None
        for i in range(9):
            g, h = i * 2.4, 0.85 + 0.55 * float(chance(i, 6.0))
            X, Z = 2.42 + 0.34 * math.cos(g) * (0.5 + 0.5 * float(chance(i, 5.0))) - blow * 0.35, -0.35 + 0.26 * math.sin(g)
            e = np.minimum(stick(x, y, z, (2.42, 0.45, -0.35), (X, h, Z), 0.022, 0.014), ball(x - X, y - h, z - Z, 0.15, 0.06, 0.11))
            d = e if d is None else np.minimum(d, e)
        yield d * 0.7, LEAF
        if state == "storm":                                     # both under one blanket, only the faces look out
            h = None
            for c in who:
                hx, hy, hz = c.at[0], c.at[1] + 1.0 * c.at[3], c.at[2] + 0.38
                e = ball(x - hx, y - hy + 0.36, z - hz + 0.34, 0.92, 1.12, 0.92)
                h = e if h is None else melt(h, e, 0.35)
            h = np.maximum(h, 0.05 - y) + 0.035 * np.sin(x * 9) * np.sin(y * 4 + z * 6)
            hole = None
            for c in who:
                hx, hy, hz = c.at[0], c.at[1] + 0.98 * c.at[3], c.at[2] + 0.75
                e = ball(x - hx, y - hy, z - hz, 0.56, 0.50, 0.60)
                hole = e if hole is None else np.minimum(hole, e)
            yield np.maximum(np.maximum(h, -(h + 0.10)), -hole) * 0.6, BLANKET
        elif warm:                                               # a blanket to lie on
            yield box(x + 0.02 * np.sin(z * 9), y - 0.12 - 0.02 * np.sin(x * 7 + z * 3), z - 0.28, 2.05, 0.055, 0.98, 0.05) * 0.7, BLANKET
        if state == "hot":                                       # a bowl of cold water, and a fish that swims in it
            r = np.hypot(x, z - 0.35)
            yield np.maximum(turned(r, y - 0.09, [(0, 0.30), (0.1, 0.36), (0.42, 0.52), (0.48, 0.52)]), -turned(r, y - 0.09, [(0.08, 0.28), (0.42, 0.45), (0.6, 0.47)])), POT
            yield np.maximum(r - 0.44, np.abs(y - 0.45) - 0.02), FISH

    def surface(p, n, m):
        x, y, z = p.T
        plaid = "#C2453E" if state != "frost" else "#3E6CB4"
        base = np.stack([rgb(c) for c in ["#F2E4CE", "#E8C8A8", "#FFFAF0", "#F2B45A", "#3E7FB4", "#4E9A52", plaid, "#8AD4F0", "#B84A4A"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        w = m == SILL
        base = np.where(w[:, None], base * (0.86 + 0.24 * rough(x * 1.4, z * 10))[:, None], base)
        k = m == CURTAIN
        dot = np.hypot(np.modf(np.abs(x * 3.2 + 20))[0] - 0.5, np.modf(np.abs(y * 3.2 + 20 + 0.5 * (np.floor(np.abs(x * 3.2 + 20)) % 2)))[0] - 0.5) < 0.17
        base = np.where((k & dot)[:, None], rgb("#FFF4DC"), base)
        b = m == BLANKET
        u, v = np.modf(np.abs(x * 1.9 + 20))[0], np.modf(np.abs((z + y) * 1.9 + 20))[0]
        base = np.where((b & ((u < 0.22) ^ (v < 0.22)))[:, None], base * 0.45, base)
        base = np.where((b & ((np.abs(u - 0.6) < 0.05) | (np.abs(v - 0.6) < 0.05)))[:, None], rgb("#FFE8B0"), base)
        base = np.where((m == LEAF)[:, None], mix(rgb("#2E7A42"), rgb("#9AD86A"), rough(x * 8, y * 8, z * 8)), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.30 + (m == LEAF) * 0.4 + k * 0.6, gloss=w * 0.25 + (m == POT) * 0.5 + (m == FISH) * 0.9)

    light = lamps_(state, part)
    n = CLOUDS[state]
    # In here it is always bright enough to see them: light from the room, and the sun through the window
    light["dim"] = {"day": 0.95, "dusk": 0.72, "night": 0.50}[part] * (1 if n < 3 else 0.92 if n == 3 else 0.72)
    light["bright"] = max(light["bright"] * 0.75, 0.42)
    lamps = [((-2.0, 3.4, 4.2), "#FFB868", {"day": 2.2 if n >= 3 else 0.01, "dusk": 3.4, "night": 4.0}[part])]
    if part == "day" and n < 3:
        lamps = [((0.6, 2.6, -0.4), "#FFE6A8", 1.3)]
    scene = Scene(parts, surface, [((-6, -1.4, -1.12), (6, 5.2, 1.6))], fade([(0, "#8A7A90"), (1, "#5A6A98")]), sun=(-0.35, 0.60, 0.72), lamps=lamps, **light)
    shot = Shot((0, 0), (0, 2.6, 13), 0.0, 34.5, 124, 20, W, CELL)
    pic, a, _ = scene.picture(W, H, shot.eye, (0, 0, 0), 34.5, (0.5, 124 / 144), 3)
    mask = a > 0.5
    if True:                                 # hair by hair, not over the edge of the blanket
        shot.wide = W
        hair, on = pic.copy(), mask.copy()
        whiskers(hair, on, shot, who, 0.92)
        thin = np.where(mask, 0.62, 0.85)
        r = np.random.RandomState(5)
        out_ = on & ~mask & (r.rand(H, W) < 0.8)
        pic = np.where((mask | out_)[..., None], pic * (1 - np.where(mask, 0.5, 1))[..., None] + hair * np.where(mask, 0.5, 1)[..., None], pic)
        tips = out_
    sky, lid = outside(state, part), cover_(state, part, 5)
    land = np.zeros((H, W), bool)
    land[66:] = True
    sheet = Sheet([(sky, np.ones((H, W), bool))] + [(pic, mask)] * 2 + [(p, m) for p, m, _ in lid], 91)
    bare = heaven_(state, part, (146, 34))
    near = (np.abs(sky - bare).sum(-1) > 0.001)                   # hills and tree stand before the clouds
    out = flat(sheet, sky, np.ones((H, W), bool), 0.02) + drift(sheet, lid, 0.05) + flat(sheet, sky, near, 0.1)
    if state == "storm":
        out += bolt(116, 34, 1.0) + flash(depth=0.13)
    much = {"rain": 1, "sleet": 1, "snow": 1, "showers": 0, "storm": 2}.get(state)
    if much is not None:
        out += falls({"sleet": "sleet", "snow": "snow"}.get(state, "rain"), much, (10, 0, 350, 214), part, depth=0.2, slant=0.10 if state != "storm" else 0.3)
    if state == "fog":
        out += haze(part, ((10, 0.8), (48, 1.0), (80, 1.0)), 0.2)
    if state == "wind":
        for i in range(8):                                       # leaves go by
            out.append(pixels([".xx", "xx."] if i % 2 else ["xx.", ".xx"], {"x": ("#E27A2C", "#EDB83E", "#6BAE4A")[i % 3]}, CELL, 0.2, (0, 0), (0, 24 + i * 20), moves=[move("x", LOOP / (3 if i % 2 else 4), -30, 390, phase=round(i * 0.37 % 1, 2), ease="line"), move("y", 3, -9, 9, -9, phase=round(i * 0.21 % 1, 2))]))
    if state in ("rain", "storm", "showers", "sleet"):           # drops that run down the pane
        for i in range(9):
            x = 34 + (i * 137) % 292
            out.append(pixels(["x", "x", "o"], {"x": "#DCEBFA", "o": "#FFFFFF"}, CELL, 0.22, (0, 0), (x, 0), alpha=0.75, moves=[move("y", LOOP / (1 + i % 2), (0, 0), (0.2, 30), (0.35, 38), (0.7, 120), (1, 215), phase=round(i * 0.29 % 1, 2), ease="line")]))
    if state == "frost":                                         # ferns of ice grow from the corners of the pane
        y, x = np.mgrid[0:H, 0:W] + 0.5
        edge = np.minimum(np.minimum(x - 9, W - 9 - x), np.minimum(y - 2, 118 - y))
        edge = np.minimum(edge, np.minimum(np.abs(x - W / 2) + 7, np.abs(y - 36) + 9))
        fern = edge + 34 * np.abs(rough(x * 0.16, y * 0.16) - 0.5) + 16 * np.abs(rough(x * 0.5, y * 0.5, 7.0) - 0.5) < 6.5
        out += Sheet([(np.ones((H, W, 3)) * rgb8("#EAF6FF"), fern)], 8).cut(["".join("x" if q else "." for q in r) for r in fern], CELL, 0.22, (0, 0), (0, 0), (0, 0)) if False else [pixels(["".join("x" if q else "." for q in r) for r in fern[:, a:b]], {"x": "#F0F8FF" if part == "day" else "#A8C0F0"}, CELL, 0.22, (0, 0), (a * CELL, 0), (0, 0), alpha=0.72) for a, b in ((0, 108), (108, 216))]
    return out + flat(sheet, pic, mask, 0.4) + flat(sheet, pic, tips, 0.41, alpha=0.5)


run(__file__, draw)
