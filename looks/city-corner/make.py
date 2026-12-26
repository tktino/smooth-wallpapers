"""A small street: who is out, and what they carry, says what the weather is."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
from world import Tree
import cats

ROAD, WALK, HOUSE, ROOF, AWN, LAMP, GLOW, WOOD, LEAF, TRIM, SIGN, SEAT, SHADE, MAN, COAL, CARROT, SCARF, TANK, FLAG = range(19)
EYE, FLOOR, SCALE, STILL = (3.6, 6.4, 19), 2.6, 12.6, (0.5, 0.60)
HOUSES = ((-9.2, -5.4, 5.6, "#C8604A"), (-5.3, -1.0, 7.4, "#F0DDB4"), (-0.9, 3.0, 5.2, "#5EA8A0"), (6.6, 10.4, 6.6, "#D88A9C"))


def light_of(state, part):
    light = lamps_(state, part)
    lamps = []
    if part != "day" or CLOUDS[state] == 4 or state == "fog":
        k = {"day": 0.7, "dusk": 1.0, "night": 1.5}[part]
        lamps = [((-3.4, 3.15, 0.35), "#FFB860", 2.6 * k), ((4.1, 3.15, 0.35), "#FFB860", 2.6 * k), ((-3.1, 1.5, -0.6), "#FFC878", 1.5 * k), ((1.0, 1.5, -0.6), "#FFC878", 1.3 * k)]
    return light, lamps


def street(state, part):
    snow, ice = state == "snow", state == "frost"
    wet = state in WET
    sunny = state in ("clear", "fair", "hot")
    tree = Tree(5.0, -1.9, 1.35, 4, "round", "winter" if snow or ice else "autumn" if state == "wind" else "summer")
    puss = cats.Cat(cats.BLACK if part != "day" else cats.GRAY, (2.2, 5.45, -2.0, 0.50), pose="sit" if state not in ("clear", "hot") else "loaf")
    lit = part != "day" or CLOUDS[state] == 4 or state == "fog"

    def parts(x, y, z):
        road = y + 0.02 * np.zeros_like(x)
        yield np.maximum(road, 0.8 - z), ROAD
        yield np.maximum(y - 0.14, z - 1.0) * 0.9, WALK
        for i, (a, b, h, _) in enumerate(HOUSES):
            m, w = (a + b) / 2, (b - a) / 2
            d = box(x - m, y - h / 2, z + 3.6, w, h / 2, 2.0, 0.02)
            yield d, HOUSE
            yield box(x - m, y - h, z + 3.6, w + 0.10, 0.15, 2.14, 0.03), TRIM
            yield box(x - m, y - 2.62, z + 3.6, w + 0.02, 0.07, 2.08, 0.02), TRIM
            yield np.maximum(box(x - m, y - h - 0.22, z + 3.6, w, 0.24, 2.0, 0.02), 0.2 - np.abs(np.maximum(np.abs(x - m) - w + 0.2, np.abs(z + 3.6) - 1.8)) - 0.2), ROOF
        for m, w, k in ((-3.15, 1.75, 0), (1.05, 1.55, 1)):       # striped awnings
            t = (z + 1.6)
            yield np.maximum(np.maximum(np.abs(y - 2.42 + 0.42 * t) - 0.045, np.abs(x - m) - w), np.maximum(-t, t - 1.15)) * 0.8, AWN
            yield np.maximum(np.maximum(np.abs(t - 1.13) - 0.035, np.abs(x - m) - w), np.abs(y - 1.83 - 0.05 * np.cos(x * 14)) - 0.10) * 0.8, AWN
        # a water tank on the roof of the low house
        r = np.hypot(x - 0.4, z + 4.0)
        yield turned(r, y, [(6.1, 0.70), (7.2, 0.70), (7.25, 0.78), (7.8, 0.05)], False), TANK
        yield np.maximum(np.hypot(np.abs(x - 0.4) - 0.45, np.abs(z + 4.0) - 0.45) - 0.05, np.abs(y - 5.7) - 0.5), TRIM
        for a in (-3.4, 4.1):                                    # street lamps
            r = np.hypot(x - a, z - 0.35)
            yield np.minimum(turned(r, y, [(0.1, 0.16), (0.4, 0.13), (0.5, 0.055), (2.85, 0.045), (2.9, 0.16)], False), turned(r, y, [(3.36, 0.24), (3.5, 0.16), (3.62, 0.02)], False)), LAMP
            yield turned(r, y, [(2.9, 0.12), (3.36, 0.19)], False), GLOW
        yield tree.wood(x, y, z), WOOD
        yield tree.leaf(x, y, z), LEAF
        yield puss.dist(x, y, z), 80
        # the bench under the tree, or what the season puts there
        yield np.minimum(box(x - 5.2, y - 0.52, z + 0.35, 0.85, 0.05, 0.24, 0.02), np.minimum(box(x - 5.2, y - 0.86, z + 0.60, 0.85, 0.17, 0.04, 0.02), box(np.abs(x - 5.2) - 0.7, y - 0.3, z + 0.40, 0.05, 0.2, 0.2, 0.01))), SEAT
        if sunny:                                                # tables outside, under a sunshade
            for a in (-1.9, 2.2):
                r = np.hypot(x - a, z + 0.05)
                yield np.minimum(turned(r, y, [(0.14, 0.18), (0.2, 0.04), (0.78, 0.04), (0.80, 0.40), (0.86, 0.40)], False), np.maximum(r - 0.03, np.abs(y - 1.4) - 0.7)), SEAT
                q = np.arctan2(z + 0.05, x - a)
                yield np.maximum(np.abs(y - 2.12 + 0.42 * r + 0.03 * np.cos(q * 8)) - 0.03, r - 0.92) * 0.7, SHADE
                for s in (-1, 1):
                    yield box(x - a - s * 0.62, y - 0.42, z + 0.05, 0.17, 0.04, 0.17, 0.02), SEAT
        if snow:                                                 # a snowman has the best place
            X, Z = x - 3.2, z - 0.05
            yield melt(melt(ball(X, y - 0.52, Z, 0.46), ball(X, y - 1.12, Z, 0.32), 0.06), ball(X, y - 1.56, Z, 0.23), 0.04), MAN
            yield np.minimum(np.minimum(ball(np.abs(X) - 0.08, y - 1.62, Z - 0.20, 0.035), ball(X, np.abs(y - 1.14) - 0.09, Z - 0.31, 0.035)), np.minimum(turned(np.hypot(X, Z), y, [(1.74, 0.30), (1.78, 0.30), (1.79, 0.17), (2.05, 0.18)], False), np.minimum(stick(x, y, z, (3.45, 1.2, 0.05), (3.95, 1.5, 0.1), 0.02), stick(x, y, z, (2.95, 1.2, 0.05), (2.45, 1.5, 0.1), 0.02)))), COAL
            yield stick(x, y, z, (3.2, 1.55, 0.25), (3.2, 1.53, 0.50), 0.045, 0.01), CARROT
            yield np.hypot(np.hypot(X, Z) - 0.24, y - 1.37) - 0.06, SCARF

    def surface(p, n, m):
        x, y, z = p.T
        cols = ["#5C6070", "#C9C2B4", "#FFFFFF", "#6A6470", "#D8483E", "#2E4A48", "#FFE2A0", "#6A4A34", "#4E9A3E", "#F4EDE0", "#3E6CB4", "#A8683C", "#F2C24A", "#F8FBFF", "#1E1A22", "#F08A30", "#D8403A", "#A8724A", "#D8403A"]
        base = np.stack([rgb(c) for c in cols + ["#808080"] * 70])[m].copy()
        emit = np.zeros_like(base)
        gloss = np.zeros(len(x))
        h = m == HOUSE
        for i, (a, b, tall, c) in enumerate(HOUSES):
            k = h & (x > a - 0.03) & (x < b + 0.03)
            if not k.any():
                continue
            X, Y, W_ = x[k] - a, y[k], b - a
            wall = rgb(c) * (0.88 + 0.2 * rough(X * 4, Y * 4, float(i)))[:, None]
            row = np.floor(Y / 0.16)
            if i % 2 == 0:                                       # bricks
                gap = (np.modf(Y / 0.16)[0] < 0.16) | (np.modf(np.abs(X / 0.36 + 0.5 * (row % 2)))[0] < 0.08)
                wall = np.where(gap[:, None], wall * 0.76, wall * (0.88 + 0.24 * chance(np.floor(X / 0.36 + 0.5 * (row % 2)), row))[:, None])
            front = n[k][:, 2] > 0.6
            many = 3
            u = X / W_ * many
            j, f = np.floor(u), (np.modf(np.abs(u))[0] - 0.5) * W_ / many
            fl = (Y - 2.7) / 1.55
            r, g = np.floor(fl), (np.modf(np.abs(fl))[0] - 0.48) * 1.55
            win = front & (Y > 2.75) & (Y < tall - 0.35) & (np.abs(f) < 0.36) & (np.abs(g) < 0.50)
            rim = front & (Y > 2.75) & (Y < tall - 0.30) & (np.abs(f) < 0.44) & (np.abs(g + 0.02) < 0.60) & ~win
            bars = win & ((np.abs(f) < 0.03) | (np.abs(g - 0.06) < 0.03))
            here = chance(j + 7 * i, r + 3, 2.0) < {"day": 0.30, "dusk": 0.55, "night": 0.50}[part]
            glass = mix(rgb("#3E5A7E"), rgb("#A8D0EE"), np.clip(0.5 + g + 0.5 * f, 0, 1)) if part == "day" else np.tile(rgb("#28345E"), (len(X), 1))
            wall = np.where(rim[:, None], rgb("#FFF8EA"), wall)
            wall = np.where(win[:, None], glass, wall)
            # the shop below
            shop = front & (Y < 2.1) & (Y > 0.35) & (np.abs(X - W_ / 2) < W_ / 2 - 0.32) if i in (1, 2) else front & (Y < 1.95) & (np.abs(X - W_ * 0.5) < 0.42)
            post = shop & (np.abs(np.modf(np.abs(X / 0.86 + 0.1))[0] - 0.5) > 0.455)
            inside = mix(rgb("#FFDC98"), rgb("#D88A48"), np.clip(rough(X * 5, Y * 6, 1.0 + i) * 1.4 - 0.2, 0, 1)) if i in (1, 2) else np.tile(rgb("#7A3E34" if i == 0 else "#3E5E8A"), (len(X), 1))
            wall = np.where(shop[:, None], inside * (0.75 if not lit else 1), wall)
            wall = np.where((post | bars)[:, None], rgb("#FFF8EA") if i != 2 else rgb("#F4EDE0"), wall)
            e = np.zeros_like(wall)
            if lit:
                w2 = win & here & ~bars
                e = np.where(w2[:, None], rgb("#FFC86A") * (0.75 + 0.35 * np.clip(0.5 + g, 0, 1))[:, None], e)
                if i in (1, 2):
                    e = np.where((shop & ~post)[:, None], inside * 0.95, e)
            base[k], emit[k] = wall, e
            gloss[k] = win * 0.6
        aw = m == AWN
        s = np.modf(np.abs(x * 1.7 + 30))[0] < 0.5
        base = np.where((aw & s)[:, None], rgb("#FFF8EC"), np.where((aw & (x > -0.5))[:, None], rgb("#2E8A78"), base))
        sh = m == SHADE
        s = np.sin(np.arctan2(z + 0.05, np.where(x < 0, x + 1.9, x - 2.2)) * 4) > 0
        base = np.where((sh & s)[:, None], rgb("#FFF8EC"), base)
        w = m == WALK
        slab = (np.modf(np.abs(x / 0.8 + 30))[0] < 0.05) | (np.modf(np.abs(z / 0.8 + 30))[0] < 0.05)
        base = np.where(w[:, None], base * (0.9 + 0.2 * chance(np.floor(x / 0.8), np.floor(z / 0.8)))[:, None] * np.where(slab, 0.72, 1)[:, None], base)
        r = m == ROAD
        zebra = (np.abs(x - 1.4) < 1.5) & (np.modf(np.abs(z / 0.86 + 30))[0] < 0.55) & (z > 1.2)
        line = (np.abs(z - 4.3) < 0.07) & (np.modf(np.abs(x / 1.6 + 30))[0] < 0.55) & (np.abs(x - 1.4) > 1.9)
        base = np.where(r[:, None], base * (0.85 + 0.3 * rough(x * 5, z * 5))[:, None], base)
        base = np.where((r & (zebra | line))[:, None], rgb("#F2EEE4"), base)
        if wet:                                                  # the street shines, and there are puddles
            pud = rough(x * 0.55 + 3, z * 1.0, 0.0, 3) > (0.60 if state == "showers" else 0.54)
            g = r | w
            base = np.where(g[:, None], base * 0.62, base)
            sky_ = rgb({"day": "#A8BCD0", "dusk": "#B088A0", "night": "#2A3664"}[part] if CLOUDS[state] >= 3 else {"day": "#9AD0F6", "dusk": "#F0A090", "night": "#3E4C8C"}[part])
            base = np.where((g & pud)[:, None], sky_ * 0.8, base)
            gloss = np.where(g, np.where(pud, 1.6, 0.7), gloss)
        lf = m == LEAF
        if lf.any():
            base[lf] = tree.paint(p[lf], n[lf])
        gl = m == GLOW
        emit = np.where((gl & lit)[:, None], rgb("#FFE6A8"), emit)
        ct = m == 80
        if ct.any():
            base[ct], emit[ct] = puss.coat(p[ct], n[ct])
        if snow or ice:
            deep = (n[:, 1] > (0.35 if snow else 0.6)) & ~np.isin(m, (GLOW, 80, CARROT, COAL, SCARF))
            if snow:
                track = (m == ROAD) & (np.abs(np.abs(z - 2.6) - 0.62) < 0.16)
                deep &= ~track
            else:
                deep &= (rough(x * 2.4, z * 2.4, y) > 0.50) | ~np.isin(m, (ROAD, WALK))
            base = np.where(deep[:, None], rgb("#F4F8FF") * (0.9 + 0.12 * rough(x * 3, z * 3))[:, None], base)
        base = np.where((m == TANK)[:, None], base * np.where(np.abs(np.modf(np.arctan2(x - 0.4, z + 4.0) * 3 + 20)[0] - 0.5) > 0.44, 0.6, 1)[:, None], base)
        return dict(base=base, emit=emit, gloss=gloss + (m == LAMP) * 0.4, thin=(lf | aw | sh) * 0.4)
    return parts, surface


BOX = [((-9.4, 0, -5.8), (10.6, 8.2, 1.4)), ((-26, -0.03, -7), (26, 0.16, 9))]


def person(state, coat, hair, brolly, stride, z=0.55, kid=False, hat=None):
    """Somebody who walks to the right. stride -1 to 1: where the legs are."""
    s = 0.72 if kid else 1.0
    SKIN, COAT, LEG, HAIR, TOP, STICK, SHOE, HAT = range(8)
    lean = 0.10 if state in ("wind", "storm") else 0.0

    def parts(x, y, z_):
        X, Y, Z = x / s - lean * y / s, (y - 0.14) / s, (z_ - z) / s
        yield turned(np.hypot(X, Z * 1.15), Y, [(0.55, 0.27), (0.62, 0.28), (1.0, 0.20), (1.32, 0.19), (1.42, 0.08)]), COAT
        yield np.minimum(stick(X, Y, Z, (0, 0.62, 0.07), (0.26 * stride, 0.08, 0.07), 0.075), stick(X, Y, Z, (0, 0.62, -0.07), (-0.26 * stride, 0.08, -0.07), 0.075)), LEG
        yield np.minimum(ball(X - 0.05 - 0.26 * stride, Y - 0.06, Z - 0.07, 0.13, 0.07, 0.08), ball(X - 0.05 + 0.26 * stride, Y - 0.06, Z + 0.07, 0.13, 0.07, 0.08)), SHOE
        yield ball(X - 0.02, Y - 1.58, Z, 0.165), SKIN
        yield np.maximum(ball(X + 0.03, Y - 1.62, Z, 0.195), X - 0.06 - 0.6 * np.clip(Y - 1.62, 0, 1)), HAIR
        if hat:
            yield np.maximum(ball(X, Y - 1.62, Z, 0.21), 1.66 - Y), HAT
            yield ball(X, Y - 1.86, Z, 0.07), HAT
        if brolly:
            tilt = -0.35 if state == "storm" else -0.10
            u, v = X - 0.24 - tilt * (Y - 1.2) * -1, Y
            yield np.minimum(stick(X, Y, Z, (0.24, 1.05, 0.12), (0.24 - tilt * 1.0, 2.12, 0.05), 0.022), stick(X, Y, Z, (0.05, 1.26, 0.16), (0.25, 1.08, 0.16), 0.06)), STICK
            r = np.hypot(u, Z)
            yield np.maximum(np.abs(ball(u, v - 1.72, Z, 0.68, 0.46, 0.68)) - 0.025, 1.80 + 0.04 * np.cos(np.arctan2(Z, u) * 8) - v) * 0.8, TOP
        else:
            yield np.minimum(stick(X, Y, Z, (0, 1.28, 0.20), (-0.18 * stride, 0.82, 0.22), 0.055), stick(X, Y, Z, (0, 1.28, -0.20), (0.18 * stride, 0.82, -0.22), 0.055)), COAT

    def surface(p, n, m):
        x, y, zz = p.T
        base = np.stack([rgb(c) for c in ("#E8B088", coat, "#3A4468", hair, brolly or "#FFFFFF", "#6A4A34", "#3A2A2A", hat or "#FFFFFF")])[m].copy()
        rib = (m == TOP) & (np.abs(np.modf(np.arctan2(zz - z, x / s - 0.3) * 8 / 6.283 + 20)[0] - 0.5) > 0.44)
        base = np.where(rib[:, None], base * 0.6, base)
        return dict(base=base, thin=(m == TOP) * 0.5, gloss=(m == TOP) * 0.3)
    return parts, surface, ((-1.0, 0.1, z - 1.0), (1.2, 2.6, z + 1.0))


def tram(state, part):
    """A little tram for the street."""
    BODY, ROOF_, WIN, LIGHT_, WHEEL, STRIPE, SNOW = range(7)
    lit = part != "day" or CLOUDS[state] >= 3

    def parts(x, y, z):
        yield box(x, y - 1.12, z - 2.6, 2.3, 0.78, 0.62, 0.22), BODY
        yield box(x, y - 2.02, z - 2.6, 2.1, 0.16, 0.56, 0.14), ROOF_
        yield np.minimum(np.hypot(np.abs(np.abs(x) - 1.35) - 0.0, y - 0.26) - 0.25, 9) + 9.0 * (np.abs(z - 2.6) > 0.66), WHEEL
        yield np.minimum(ball(np.abs(x) - 2.28, y - 0.82, z - 2.6 - 0.32, 0.10), 9), LIGHT_

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8463C", "#F4EDE0", "#3E5A7E", "#FFF0B0", "#2A2A34", "#F4EDE0", "#FFFFFF")])[m].copy()
        emit = np.zeros_like(base)
        b = m == BODY
        base = np.where((b & (y > 1.18))[:, None], rgb("#FFF4DC"), base)
        base = np.where((b & (np.abs(y - 0.72) < 0.05))[:, None], rgb("#FFD24A"), base)
        u = np.modf(np.abs(x / 0.74 + 20.5))[0] - 0.5
        win = b & (np.abs(y - 1.50) < 0.23) & (np.abs(u) < 0.40) & (np.abs(x) < 2.12)
        base = np.where(win[:, None], rgb("#7EB4DC") if not lit else rgb("#FFD684"), base)
        who = win & (np.hypot(u * 0.74 - 0.05, y - 1.42) < 0.13) & (chance(np.floor(x / 0.74 + 20.5), 3.0) < 0.6)
        if lit:
            emit = np.where(win[:, None], rgb("#FFD684") * 0.95, emit)
            emit = np.where((m == LIGHT_)[:, None], rgb("#FFF4C8"), emit)
        base, emit = np.where(who[:, None], rgb("#5A3A3A"), base), np.where((who & lit)[:, None], rgb("#5A3A3A") * 0.8, emit)
        if state == "snow":
            base = np.where((n[:, 1] > 0.5)[:, None], rgb("#F4F8FF"), base)
        return dict(base=base, emit=emit, gloss=b * 0.4 + win * 0.5)
    return parts, surface, ((-2.7, 0, 1.9), (2.7, 2.3, 3.3))


def draw(state, part):
    light, lamps = light_of(state, part)
    kw = dict(sun=(-0.55, 0.62, 0.56), lamps=lamps, **light)
    air_ = fade([(0, "#C8D4E0"), (1, "#7EA8D8")]) if part == "day" else fade([(0, "#C08A98"), (1, "#5A5088")]) if part == "dusk" else fade([(0, "#3E4C8C"), (1, "#182148")])

    def shoot(parts, surface, boxes, sharp=3):
        p, a, _ = Scene(parts, surface, boxes, air_, **kw).picture(W, H, EYE, (0, FLOOR, 0), SCALE, STILL, sharp)
        return p, a > 0.5
    pic, mask = shoot(*street(state, part), BOX)
    sky, lid = heaven_(state, part, (172, 24)), [(p, m, t - (0 if CLOUDS[state] >= 3 else 34 if t > 30 else 10)) for p, m, t in cover_(state, part, 9)]
    y, x = np.mgrid[0:H, 0:W] + 0.5                              # the town behind
    n = CLOUDS[state]
    far = rgb8(({"day": "#A8C4E0", "dusk": "#A8789C", "night": "#27346A"} if n < 3 else {"day": "#94A4B4", "dusk": "#705C7C", "night": "#182044"})[part])
    for i in (0, 1):
        w = 13 + 5 * i
        j = np.floor(x / w + 0.4 * i)
        top = 84 - 34 * chance(j, i + 2.0) - 8 * (1 - i)
        c = far * (1.06 if i == 0 else 0.92)
        on = (y > top) & (y < 108)
        sky = np.where(on[..., None], c, sky)
        win = on & (np.modf(x / 3.0)[0] < 0.4) & (np.modf(y / 4.0)[0] < 0.45) & (y > top + 3) & (chance(np.floor(x / 3), np.floor(y / 4), i) < 0.35)
        if part != "day":
            sky = np.where(win[..., None], rgb8("#FFD078") * (0.9 if part == "night" else 0.95), sky)
        else:
            sky = np.where(win[..., None], c * 0.88, sky)
    wet = state in ("rain", "sleet", "storm", "snow", "showers")
    dry = not wet
    cold = state in ("snow", "frost", "sleet")
    folk_ = [("#E8B030", "#4A2A1E", "#D8403A" if wet else None, False, 1, 0.45, 0.0, "#D8403A" if cold else None), ("#3E78C0", "#1E1A22", "#3E9A6A" if wet else None, True, 1, 0.75, 0.09, "#3E9A6A" if cold else None), ("#B8487A", "#C88A3A", "#4A62C0" if wet else None, False, -1, 0.10, 0.45, "#FFFFFF" if cold else None)]
    if state == "hot":
        folk_ = [("#FFF4E0", "#4A2A1E", "#F2C24A", False, 1, 0.45, 0.0, None), ("#F28A9C", "#1E1A22", None, True, 1, 0.75, 0.09, "#FFF0B0"), folk_[2]]
    walks = []
    for coat, hair, brolly, kid, way, z, start, hat in folk_:
        pics = [shoot(*(lambda q: (q[0], q[1], [q[2]]))(person(state, coat, hair, brolly, st, z, kid, hat))) for st in (1, 0.05, -1, -0.05)]
        walks.append((pics, way, start))
    car = (lambda q: shoot(q[0], q[1], [q[2]]))(tram(state, part))
    all_on = np.ones((H, W), bool)
    sheet = Sheet([(sky, all_on), (pic, mask), (pic, mask), car] + [q[0][0] for q in walks] * 2 + [(p, m) for p, m, _ in lid], 91)
    out = flat(sheet, sky, all_on, 0.02) + drift(sheet, lid, 0.05)
    if n >= 1:                                                   # clouds go behind the town
        low = y > 60
        town_ = np.abs(sky - heaven_(state, part, (172, 24))).sum(-1) > 0.002
        out += flat(sheet, sky, town_, 0.08)
    if state == "storm":
        out += bolt(262, 20, 0.9)
    out += flat(sheet, pic, mask, 0.3)

    def cutout(p, m, **more):
        return sheet.cut(sheet.rows(p, m, 0.0), CELL, 0.4, (0, 0), (0, 0), (0, 0), **more)
    for pics, way, start in walks:                               # four steps, over and over, from one end to the other
        ph = start
        for i, (p, m) in enumerate(pics):
            if way < 0:                                          # the other way around: a mirror
                p, m = p[:, ::-1], m[:, ::-1]
            keys = [(0, 1 if i == 0 else 0), (i / 4, 1), ((i + 1) / 4, 0), (1, 1 if i == 0 else 0)] if i else [(0, 1), (0.25, 0), (1, 0)]
            out += cutout(p, m, moves=[move("x", LOOP, -215 * way, 215 * way, phase=ph, ease="line"), move("alpha", 0.8, *keys, ease="step")])
    if state not in ("storm",):
        out += cutout(*car, moves=[move("x", LOOP, (0, -260), (0.12, -260), (0.38, -20), (0.58, -20), (0.84, 270), (1, 270))])
    much = {"rain": 1, "sleet": 1, "snow": 1, "showers": 0, "storm": 2}.get(state)
    if much is not None:
        out += falls({"sleet": "sleet", "snow": "snow"}.get(state, "rain"), much, (0, 0, 360, 236), part, depth=0.6, slant=0.10 if state != "storm" else 0.34)
    if state == "fog":
        out += haze(part, ((-8, 0.8), (40, 0.95), (78, 0.9)), 0.5)
    if state == "wind":
        for i in range(10):
            out.append(pixels([".xx", "xx."] if i % 2 else ["xx.", ".xx"], {"x": ("#E27A2C", "#EDB83E", "#C2432A")[i % 3]}, CELL, 0.6, (0, 0), (0, 40 + i * 19), moves=[move("x", LOOP / (3 if i % 2 else 4), -30, 390, phase=round(i * 0.37 % 1, 2), ease="line"), move("y", 3, -9, 9, -9, phase=round(i * 0.21 % 1, 2))]))
    if state == "storm":
        out += flash()
    return out


run(__file__, draw)
