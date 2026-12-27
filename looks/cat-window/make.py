"""Socks and Tiny at the window. What they do says what it is like outside."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
from cats import *
import touch

SILL, WALL, FRAME, CURTAIN, POT, LEAF, BLANKET, FISH, FLOWER = range(9)
T, S = GRAY, BLACK
Y0 = 0.10
UP, AWAY = dict(wide=0.050), dict(face=180)


def one(kind, at, **m):
    c = Cat(kind, at, **m)
    c.say = dict(kind=kind, at=at, **m)                          # so that it can be made again, a little different
    return c


def cast(state, part):
    """Tiny is left or in front, Socks is where the fun is."""
    a = lambda k, x, z=0.10, s=0.95, **m: one(k, (x, Y0, z, s), **m)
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


def room(state, part, who, lean=0.0, bloom=False):
    """The Scene. who: the two cats. lean moves the plant, bloom lets it flower."""
    quiet = cast(state, part)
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
            g, h = i * 2.4, 0.85 + 0.55 * float(chance(i, 6.0)) - abs(lean) * 0.12
            X, Z = 2.42 + 0.34 * math.cos(g) * (0.5 + 0.5 * float(chance(i, 5.0))) - blow * 0.35 + lean * (h - 0.45) * (0.8 + 0.4 * (i % 2)), -0.35 + 0.26 * math.sin(g)
            e = np.minimum(stick(x, y, z, (2.42, 0.45, -0.35), (X, h, Z), 0.022, 0.014), ball(x - X, y - h, z - Z, 0.15, 0.06, 0.11))
            d = e if d is None else np.minimum(d, e)
        yield d * 0.7, LEAF
        if bloom:
            for i in (1, 4, 6, 8):
                g, h = i * 2.4, 0.85 + 0.55 * float(chance(i, 6.0))
                X, Z = 2.42 + 0.34 * math.cos(g) * (0.5 + 0.5 * float(chance(i, 5.0))) - blow * 0.35, -0.35 + 0.26 * math.sin(g)
                yield ball(x - X, y - h - 0.10, z - Z - 0.06, 0.12, 0.10, 0.10), FLOWER
        if state == "storm":                                     # both under one blanket, only the faces look out
            h = None
            for c in quiet:
                hx, hy, hz = c.at[0], c.at[1] + 1.0 * c.at[3], c.at[2] + 0.38
                e = ball(x - hx, y - hy + 0.36, z - hz + 0.34, 0.92, 1.12, 0.92)
                h = e if h is None else melt(h, e, 0.35)
            h = np.maximum(h, 0.05 - y) + 0.035 * np.sin(x * 9) * np.sin(y * 4 + z * 6)
            hole = None
            for c in quiet:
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
        base = np.stack([rgb(c) for c in ["#F2E4CE", "#E8C8A8", "#FFFAF0", "#F2B45A", "#3E7FB4", "#4E9A52", plaid, "#8AD4F0", "#FF8CB4"] + ["#808080"] * 80])[m].copy()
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
    return Scene(parts, surface, [((-6, -1.4, -1.12), (6, 5.2, 1.6))], fade([(0, "#8A7A90"), (1, "#5A6A98")]), sun=(-0.35, 0.60, 0.72), lamps=lamps, **light)


SHOT = Shot((0, 0), (0, 2.6, 13), 0.0, 34.5, 124, 20, W, CELL)


def shoot(scene, who, box_=(0, W, 0, H)):
    """The picture of a part of the window (from x to x, from y to y), what it covers, and the tips of whiskers before the pane."""
    x0, x1, y0, y1 = box_
    pic, mask = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    p, a, _ = scene.picture(x1 - x0, y1 - y0, SHOT.eye, (0, 0, 0), 34.5, ((W / 2 - x0) / (x1 - x0), (124 - y0) / (y1 - y0)), 3)
    pic[y0:y1, x0:x1], mask[y0:y1, x0:x1] = p, a > 0.5
    hair, on = pic.copy(), mask.copy()                           # hair by hair, not over the edge of the blanket
    whiskers(hair, on, SHOT, who, 0.92)
    tips = on & ~mask & (np.random.RandomState(5).rand(H, W) < 0.8)
    return np.where((mask | tips)[..., None], pic * (1 - np.where(mask, 0.5, 1))[..., None] + hair * np.where(mask, 0.5, 1)[..., None], pic), mask, tips


def draw(state, part):
    who = cast(state, part)
    pic, mask, tips = shoot(room(state, part, who), who)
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
    things, gone, hair = answers(state, part, who, (pic, mask, tips), sheet)
    return out + flat(sheet, pic, mask & ~gone, 0.4) + flat(sheet, pic, tips & ~hair, 0.41, alpha=0.5), things


# ---- What happens when somebody taps them
HEART = [".oo.oo.", "owwoooo", "owooooo", "ooooooo", ".ooooo.", "..ooo..", "...o..."]


def heart(c, after):
    """A small heart rises from its head."""
    x, y = SHOT.spot(*c.out((0, 0.62, 0)))
    x, y = x + W / 2 * CELL, max(26, y + 124 * CELL)
    def layers(s):
        a, b = after / s, min(after + 1.5, s - 0.05) / s
        return [pixels(HEART, {"o": "#FF5C86", "w": "#FFD0DC"}, CELL, 0.45, (0, 0), (x, y), moves=[move("alpha", s, (0, 0), (a - 0.001, 0), (a, 1), (a + (b - a) * 0.6, 1), (b, 0), (1, 0), ease="line"), move("y", s, (0, 0), (a, 0), (b, -24), (1, -24)), move("x", s, (0, 0), (a, 0), (a + (b - a) * 0.33, 4), (a + (b - a) * 0.66, -3), (b, 2), (1, 2))])]
    return layers


def drop(c, side, till):
    """A drop runs down the pane to where the paw will be."""
    x, y = SHOT.spot(c.at[0] + side * 0.62 * c.at[3], c.at[1] + (1.80 if c.kind == T else 1.95) * c.at[3], c.at[2] - 0.4)
    x, y = x + W / 2 * CELL, y + 124 * CELL
    return lambda s: [pixels(["x.", "xo", "oo", "xo"], {"x": "#BFE0F8", "o": "#FFFFFF"}, CELL, 0.42, (0, 0), (x, y), moves=[move("alpha", s, (0, 0), (0.02, 1), (till / s, 0), (1, 0), ease="step"), move("y", s, (0, -44), (till / s, 0), (1, 0), ease="line")])]


def replies(c, state):
    """Three answers for this cat, as it lies or sits there: one to say hello, one that is its own, and a rare one."""
    A, tiny, q = touch.Answer, c.kind == T, c.pose
    away, asleep, storm = c.face == 180, c.eyes["closed"] is True, state == "storm"
    in_ = 1 if tiny else -1                                      # the way to the middle of the window
    wide = dict(wide=0.080, lid=0.0)
    after = [] if tiny else [("tiny", "look", 0.5)]
    if away:
        turn = (-134, 0, 0) if tiny else (134, 0, 0)
        a, b = dict(f=0.3, turn=turn), dict(f=0.86, turn=turn, **wide)
        hold, shut = dict(turn=turn, **wide), dict(turn=turn, closed=True)
        look = A("look", [(0.08, a), (0.08, b), (0.75, hold), (0.16, shut), (0.55, hold), (0.08, b), (0.08, a)], 3)
        side = -1 if tiny else 1
        reach = (side * 0.60, 1.74, 0.46) if tiny else (side * 0.66, 1.95, 0.40)
        nod = (c.turn[0] - in_ * 8, -16, 0)
        up, tap = dict(f=0.6, turn=nod, paw=reach), dict(turn=nod, paw=reach)
        low = dict(turn=nod, paw=(reach[0], reach[1] - 0.22, reach[2]))
        wet = state in ("rain", "showers")
        own = A("paw-on-glass", [(0.10, up), (0.45, tap), (0.14, low), (0.22, tap), (0.14, low), (0.45, tap), (0.10, up)], 2, then=after, more=drop(c, -side, 0.32) if wet else None)
        if state == "snow" and tiny:                             # its breath stays on the cold pane for a moment
            f = [dict(turn=nod, fog=r) for r in (5, 9, 13, 11, 7, 4)]
            own = A("breath", [(0.16, f[0]), (0.16, f[1]), (0.9, f[2]), (0.25, f[3]), (0.25, f[4]), (0.25, f[5])], 3)
        if tiny:
            rare = A("heart", [(0.08, a), (0.08, b), (0.4, hold), (1.3, shut), (0.3, hold), (0.08, b), (0.08, a)], 4, True, [("socks", "look", 0.7)], heart(c, 0.7))
        else:
            wink = dict(turn=turn, closed=1, wide=0.08)
            rare = A("wink", [(0.08, a), (0.08, b), (0.5, hold), (0.45, wink), (0.4, hold), (0.08, b), (0.08, a)], 4, True)
        return [look, own, rare]
    if storm:                                                    # out of the blanket, to see who is there
        out = dict(head=(0, 0.05, 0.26), turn=(0, -4, 0), wide=0.094)
        shut = dict(head=(0, 0.05, 0.26), turn=(0, -4, 0), closed=True)
        a = dict(f=0.5, **out)
        look = A("look", [(0.10, a), (0.8, out), (0.18, shut), (0.6, out), (0.10, a)], 2)
        if tiny:
            near = dict(turn=(10, 4, -14), head=(0.05, 0, 0.10), closed=True)
            own = A("snuggle", [(0.12, dict(f=0.5, **near)), (1.5, near), (0.12, dict(f=0.5, **near))], 2, then=[("socks", "look", 0.5)])
            rare = A("heart", [(0.10, a), (0.4, out), (1.4, shut), (0.3, out), (0.10, a)], 3, True, [("socks", "look", 0.7)], heart(c, 0.5))
        else:
            low = dict(head=(0, -0.20, -0.14), wide=0.094)
            own = A("peekaboo", [(0.10, dict(f=0.5, **low)), (0.55, low), (0.08, a), (0.75, out), (0.10, a)], 4, then=after)
            gape = dict(head=(0, 0.05, 0.22), turn=(0, -14, 0), yawn=1, closed=True, ears=(18, 18))
            rare = A("yawn", [(0.14, dict(f=0.5, **gape)), (0.9, gape), (0.14, dict(f=0.5, **gape)), (0.2, dict(head=(0, 0.05, 0.1), closed=True))], 2, True)
        return [look, own, rare]
    if asleep:
        lift = {"curl": dict(head=(0, 0.20, 0), turn=(4, -4, 4)), "loaf": dict(turn=(0, -4, 0)), "flop": dict()}[q]
        one_ = -1 if not c.mirror else 1
        twitch = dict(ears=(0, 24))
        peep, half = dict(closed=one_, wide=0.055, lid=0.0), dict(closed=False, lid=0.55, wide=0.055)
        up = dict(**lift, closed=False, wide=0.075)
        look = A("look", [(0.12, twitch), (0.10, {**half, "closed": one_}), (0.55, peep), (0.10, dict(f=0.5, **{**lift, "closed": False, "lid": 0.3})), (0.75, up), (0.12, dict(f=0.5, **{**lift, "closed": False, "lid": 0.6})), (0.2, dict(ears=(12, 0)))], 5)
        gape = {**lift, "yawn": 1, "closed": True, "ears": (16, 16)}
        if q != "flop":
            gape["turn"] = (lift["turn"][0], -14, lift["turn"][2])
        yawn = [(0.14, dict(f=0.5, **gape)), (0.9, gape), (0.14, dict(f=0.5, **gape)), (0.25, dict(ears=(0, 20))), (0.10, None), (0.12, dict(ears=(20, 0)))]
        if tiny:
            glad = dict(f=0.5, **{**lift, "ears": (-8, -8)})
            rare = A("heart", [(0.14, glad), (1.7, {**glad, "f": 1.0}), (0.14, glad)], 2, True, [("socks", "look", 0.7)], heart(c, 0.2))
        else:
            rare = A("wink", [(0.10, dict(f=0.5, **{**lift, "closed": False, "lid": 0.3})), (0.6, up), (0.4, {**up, "closed": one_}), (0.4, up), (0.10, dict(f=0.5, **{**lift, "closed": False, "lid": 0.5}))], 3, True)
        if q == "flop":                                          # belly up: it reaches for you, toes and all
            far = {0: (-0.04, 0.14, 0.42), 2: (0.12, 0.10, 0.10)}
            r = dict(reach=far, closed=one_, wide=0.07)
            own = A("stretch", [(0.10, dict(f=0.4, **r)), (0.5, r), (0.14, dict(f=0.55, **r)), (0.6, r), (0.10, dict(f=0.4, **r))], 2, then=after)
            if not tiny:
                rare = A("yawn", yawn, 2, True)
        elif q == "loaf" and not tiny:
            r = dict(reach={1: (0.08, 0.46, 0.34)}, closed=one_, wide=0.07)
            own = A("paw", [(0.10, dict(f=0.5, **r)), (0.3, r), (0.12, dict(f=0.6, **r)), (0.4, r), (0.10, dict(f=0.5, **r))], 2, then=after)
            rare = A("yawn", yawn, 2, True)
        else:
            own = A("yawn", yawn, 2, then=after)
        return [look, own, rare]
    up = dict(turn=(0, -6, 0), **wide)
    shut = dict(turn=(0, -3, 0), closed=True)
    a = dict(f=0.5, turn=(0, -6, 0))
    look = A("look", [(0.10, a), (0.7, up), (0.10, dict(turn=(0, -5, 0), lid=0.6)), (0.35, shut), (0.10, dict(turn=(0, -5, 0), lid=0.6)), (0.5, up), (0.10, a)], 2)
    if tiny:
        tilt = dict(turn=(6, -2, 24 if c.turn[2] <= 4 else -22), ears=(0, 12), **wide)
        own = A("tilt", [(0.10, dict(f=0.5, **tilt)), (0.55, tilt), (0.10, {**tilt, "ears": (0, 30)}), (0.7, tilt), (0.10, dict(f=0.5, **tilt))], 2)
        rare = A("heart", [(0.10, a), (0.35, up), (1.4, shut), (0.35, up), (0.10, a)], 3, True, [("socks", "look", 0.7)], heart(c, 0.5))
    else:
        if q == "sit":
            hit, back = dict(turn=(0, 6, 0), paw=(0.34, 0.98, 1.05), **wide), dict(turn=(0, 0, 0), paw=(0.46, 1.16, 0.66), **wide)
        else:
            hit, back = dict(turn=(0, 6, 0), reach={1: (0.08, 0.46, 0.36)}, **wide), dict(turn=(0, 0, 0), reach={1: (0.14, 0.34, 0.10)}, **wide)
        own = A("paw", [(0.09, dict(f=0.5, **back)), (0.35, back), (0.16, hit), (0.12, back), (0.16, hit), (0.35, back), (0.09, dict(f=0.5, **back))], 3, then=after)
        gape = dict(turn=(0, -16, 0), yawn=1, closed=True, ears=(20, 20))
        rare = A("yawn", [(0.14, dict(f=0.5, **gape)), (0.95, gape), (0.14, dict(f=0.5, **gape)), (0.35, shut)], 2, True)
    return [look, own, rare]


def misty(shot, c, size, part):
    """Breath on the pane beside its head: dots that hide what is behind, but never the cat."""
    pic, mask, tips = shot
    x, y = SHOT.spot(c.at[0] + 0.74 * c.at[3], c.at[1] + 1.40 * c.at[3], c.at[2])
    X, Y = np.meshgrid(np.arange(W) + 0.5 - (x / CELL + W / 2), np.arange(H) + 0.5 - (y / CELL + 124))
    on = (1.25 - np.hypot(X, Y * 1.15) / size + np.tile(BAYER, (H // 4, W // 4)) * 0.9 > 0.42) & ~mask
    return np.where(on[..., None], rgb8({"day": "#F4F8FC", "dusk": "#E4C8D4", "night": "#8C9CD0"}[part]), pic), mask | on, tips & ~on


def answers(state, part, who, rest, sheet):
    things, gone, hair = {}, np.zeros((H, W), bool), np.zeros((H, W), bool)
    pic, mask, tips = rest
    def add(name, say, box_, list_, frame):
        nonlocal gone, hair
        t, g, h = touch.thing(say, box_, list_, frame, rest, sheet, CELL, 0.4)
        g, h = g & ~gone, h & ~hair                              # a dot can only belong to one
        gone, hair = gone | g, hair | h
        t["off"] = touch.dots(np.where(g, touch.inked(sheet, pic, mask, 0.02), ""), CELL, 0.4) + touch.dots(np.where(h, touch.inked(sheet, pic, tips, 0.02), ""), CELL, 0.41, alpha=0.5)
        things[name] = t
    both = [("tiny", "look", 0.0), ("socks", "look", 0.35)]
    things["window"] = dict(say="Socks and Tiny", box=[14, 0, 188, 118], off=[], answers=[dict(name="look", seconds=2.6, best=1.0, then=[list(b) for b in both], layers=[])])
    if state != "hot":
        area = (164, W, 56, 124)
        tilts = [dict(lean=v) for v in (0.09, 0.20, -0.14, 0.08, -0.05)]
        rustle = [(0.08, tilts[0]), (0.16, tilts[1]), (0.08, tilts[0]), (0.18, tilts[2]), (0.16, tilts[3]), (0.14, tilts[4])]
        def leaves(m):
            p, k, t = shoot(room(state, part, who, **m), who, area)
            x0, x1, y0, y1 = area
            in_ = np.zeros((H, W), bool)
            in_[y0:y1, x0:x1] = True
            return np.where(in_[..., None], p, pic), np.where(in_, k, mask), tips
        add("plant", "The plant", [170, 66, 40, 56], [touch.Answer("rustle", rustle, 2), touch.Answer("bloom", [(0.08, tilts[0]), (0.10, tilts[1]), (0.10, dict(bloom=True, lean=0.1)), (1.7, dict(bloom=True)), (0.10, tilts[0])], 4, True)], leaves)
    for i, name in ((0, "tiny"), (1, "socks")):
        c = who[i]
        mid = W / 2 + c.at[0] * 34.5 * 1.01
        low = c.pose in ("flop", "curl", "loaf") and state != "storm"
        far = 66 if c.pose == "flop" else 50
        x0, x1, y0, y1 = max(0, int(mid - far)), min(W, int(mid + far)), 56 if low else 34, H
        def frame(pose, c=c, i=i, b=(x0, x1, y0, y1)):
            pose = dict(pose)
            fog = pose.pop("fog", 0)
            new = touch.posed(c, **pose)
            two = [new if j == i else o for j, o in enumerate(who)]
            p, k, t = shoot(room(state, part, two), two, b)
            in_ = np.zeros((H, W), bool)
            in_[b[2]:b[3], b[0]:b[1]] = True
            shot = np.where(in_[..., None], p, pic), np.where(in_, k, mask), np.where(in_, t, tips)
            return misty(shot, new, fog, part) if fog else shot
        other = [o for j, o in enumerate(who) if j != i]         # where it is: what looks different without it
        p, k, _ = shoot(room(state, part, other), other, (x0, x1, y0, y1))
        it = np.zeros((H, W), bool)
        it[y0:y1, x0:x1] = ((np.abs(p - pic).max(-1) > 0.12) | (k != mask))[y0:y1, x0:x1]
        ys, xs = np.where(it)
        l, t, r, b = (np.percentile(xs, 1), np.percentile(ys, 1), np.percentile(xs, 99), np.percentile(ys, 99))
        pad = 8 if state == "storm" else 1
        l, t, r, b = max(0, int(l) - pad), max(0, int(t) - pad), min(W, int(r) + 1 + pad), min(H, int(b) + 1 + pad)
        add(name, name.capitalize(), [l, t, r - l, b - t], replies(c, state), frame)
    return things, gone, hair


run(__file__, draw)
