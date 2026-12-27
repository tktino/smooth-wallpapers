"""A small street: who is out, and what they carry, says what the weather is."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
import touch
from touch import Answer, flies
from world import Tree
import cats

ROAD, WALK, HOUSE, ROOF, AWN, LAMP, GLOW, WOOD, LEAF, TRIM, SIGN, SEAT, SHADE, MAN, COAL, CARROT, SCARF, TANK, FLAG = range(19)
EYE, FLOOR, SCALE, STILL = (3.6, 6.4, 19), 2.6, 12.6, (0.5, 0.60)
HOUSES = ((-9.2, -5.4, 5.6, "#C8604A"), (-5.3, -1.0, 7.4, "#F0DDB4"), (-0.9, 3.0, 5.2, "#5EA8A0"), (6.6, 10.4, 6.6, "#D88A9C"))


def light_of(state, part, lamp=None):
    """lamp: whether the one by the bench is on; None is as the hour wants it."""
    light = lamps_(state, part)
    lamps = []
    if part != "day" or CLOUDS[state] == 4 or state == "fog":
        k = {"day": 0.7, "dusk": 1.0, "night": 1.5}[part]
        lamps = [((-3.4, 3.15, 0.35), "#FFB860", 2.6 * k), ((4.1, 3.15, 0.35), "#FFB860", 2.6 * k), ((-3.1, 1.5, -0.6), "#FFC878", 1.5 * k), ((1.0, 1.5, -0.6), "#FFC878", 1.3 * k)]
    if lamp is False:
        lamps = [q for q in lamps if q[0][0] != 4.1]
    elif lamp and not lamps:
        lamps = [((4.1, 3.15, 0.35), "#FFB860", 1.6)]
    return light, lamps


def the_cat(state, part):
    say = dict(kind=cats.BLACK if part != "day" else cats.GRAY, at=(2.2, 5.45, -2.0, 0.50), pose="sit" if state not in ("clear", "hot") else "loaf")
    puss = cats.Cat(**say)
    puss.say = say
    return puss


def street(state, part, cat=None, lamp=None, windows=0, wave=0.0, hat=0.0):
    """cat: how it sits there; lamp: see light_of; windows: how many light up in the tall house; wave, hat: the snowman."""
    snow, ice = state == "snow", state == "frost"
    wet = state in WET
    sunny = state in ("clear", "fair", "hot")
    tree = Tree(5.0, -1.9, 1.35, 4, "round", "winter" if snow or ice else "autumn" if state == "wind" else "summer")
    puss = cat or the_cat(state, part)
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
            yield np.minimum(np.minimum(ball(np.abs(X) - 0.08, y - 1.62, Z - 0.20, 0.035), ball(X, np.abs(y - 1.14) - 0.09, Z - 0.31, 0.035)), np.minimum(turned(np.hypot(X, Z), y - hat, [(1.74, 0.30), (1.78, 0.30), (1.79, 0.17), (2.05, 0.18)], False), np.minimum(stick(x, y, z, (3.45, 1.2, 0.05), (3.95, 1.5, 0.1), 0.02), stick(x, y, z, (2.95, 1.2, 0.05), (2.45 + 0.12 * abs(wave), 1.5 + 0.35 * wave, 0.1), 0.02)))), COAL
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
            if i == 1 and windows:                               # somebody is up there
                here = (2 - r) * 3 + j < windows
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
            if lit or windows and i == 1:
                w2 = win & here & ~bars
                e = np.where(w2[:, None], rgb("#FFC86A") * (0.75 + 0.35 * np.clip(0.5 + g, 0, 1))[:, None], e)
                if lit and i in (1, 2):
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
        emit = np.where((gl & (lit if lamp is None else np.where(x > 0, lamp, lit)))[:, None], rgb("#FFE6A8"), emit)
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


def tram(state, part, up=0.0, hello=0):
    """A little tram for the street. up: it hops; hello: they look out, 1 or 2 with a hand in the air."""
    BODY, ROOF_, WIN, LIGHT_, WHEEL, STRIPE, SNOW = range(7)
    lit = part != "day" or CLOUDS[state] >= 3

    def parts(x, y, z):
        y = y - up
        yield box(x, y - 1.12, z - 2.6, 2.3, 0.78, 0.62, 0.22), BODY
        yield box(x, y - 2.02, z - 2.6, 2.1, 0.16, 0.56, 0.14), ROOF_
        yield np.minimum(np.hypot(np.abs(np.abs(x) - 1.35) - 0.0, y - 0.26) - 0.25, 9) + 9.0 * (np.abs(z - 2.6) > 0.66), WHEEL
        yield np.minimum(ball(np.abs(x) - 2.28, y - 0.82, z - 2.6 - 0.32, 0.10), 9), LIGHT_

    def surface(p, n, m):
        x, y, z = p.T
        y = y - up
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
        if hello:                                                # faces at every window
            U = u * 0.74
            face = win & (np.hypot(U, (y - 1.41) * 0.95) < 0.17)
            hair_ = face & (y > 1.49)
            hand = win & (np.hypot(U - (0.20 if hello == 1 else 0.24), y - (1.60 if hello == 1 else 1.52)) < 0.07)
            col = rgb("#F0BE96")
            for m_, c in ((face | hand, col), (hair_, rgb("#5A3A3A"))):
                base, emit = np.where(m_[:, None], c, base), np.where((m_ & lit)[:, None], c * 0.85, emit)
        if state == "snow":
            base = np.where((n[:, 1] > 0.5)[:, None], rgb("#F4F8FF"), base)
        return dict(base=base, emit=emit, gloss=b * 0.4 + win * 0.5)
    return parts, surface, ((-2.7, 0, 1.9), (2.7, 2.3, 3.3))


def draw(state, part):
    air_ = fade([(0, "#C8D4E0"), (1, "#7EA8D8")]) if part == "day" else fade([(0, "#C08A98"), (1, "#5A5088")]) if part == "dusk" else fade([(0, "#3E4C8C"), (1, "#182148")])

    def shoot(parts, surface, boxes, sharp=3, wide=W, high=H, still=STILL, lamp=None):
        light, lamps = light_of(state, part, lamp)
        p, a, _ = Scene(parts, surface, boxes, air_, sun=(-0.55, 0.62, 0.56), lamps=lamps, **light).picture(wide, high, EYE, (0, FLOOR, 0), SCALE, still, sharp)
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
    things, gone, hops = answers(state, part, sheet, pic, mask, car, shoot)
    out += flat(sheet, pic, mask & ~gone, 0.3)
    for k, t in things.items():                                  # what is gone for a moment rests on its own
        if isinstance(t["off"], np.ndarray):
            out += [{**l, "_tag": k + " off"} for l in touch.dots(np.where(t["off"], touch.inked(sheet, pic, mask, 0.02), ""), CELL, 0.3)]
            t["off"] = [k + " off"] * bool(t["off"].any())
    out.append(touch.mark("over street"))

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
        drives = [move("x", LOOP, (0, -260), (0.12, -260), (0.38, -20), (0.58, -20), (0.84, 270), (1, 270))]
        out += [{**l, "_tag": "tram"} for l in cutout(car[0], car[1] & ~hops, moves=drives)]
        if hops.any():
            out += [{**l, "_tag": "tram off"} for l in touch.dots(np.where(hops, touch.inked(sheet, *car, 0.02), ""), CELL, 0.4, moves=drives)]
        out.append(touch.mark("over tram"))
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
    return out, things


# ---- What happens when somebody taps
NOTE = ["...wwww", "..wwxxw", "..wxxxw", "..wxwxw", "..wxwww", "wwwxw..", "wxxxw..", "wxxxw..", "wwwww.."]
BIRD = (["x.....x", "xx...xx", ".xxxxx.", "...x..."], [".......", ".......", ".xxxxx.", "xx.x.xx"])
MOTH = (["xx...xx", "xxxkxxx", ".xxkxx.", ".xx.xx."], ["..x.x..", "..xkx..", "..xkx..", "...x..."])


def answers(state, part, sheet, pic, mask, car, shoot):
    things, gone, none = {}, np.zeros((H, W), bool), np.zeros((H, W), bool)
    snow, ice, leafy = state == "snow", state == "frost", state not in ("snow", "frost")
    at = lambda *p: touch.spot(EYE, (0, FLOOR, 0), SCALE, STILL, p, W, H)
    fly = lambda rows, ink, x, y, path, s, **m: flies(rows, ink, CELL, x * CELL, y * CELL, [(t, a * CELL, b * CELL) for t, a, b in path], s, **m)
    clip = lambda b: [max(0, round(b[0])), max(0, round(b[1])), round(b[2]), round(b[3])]
    rest = pic, mask, none

    def add(name, say, box_, area, list_, pose=lambda q: q, soft=None):
        """soft: (x, y, how far) - what changes there fades out, so nobody sees where it ends."""
        nonlocal gone
        area = max(0, round(area[0])), min(W, round(area[1])), max(0, round(area[2])), min(H, round(area[3]))
        def frame(q):
            q = pose(q)
            p, m, t = touch.within(rest, area, lambda w, h, s: shoot(*street(state, part, **q), BOX, 3, w, h, s(*STILL), q.get("lamp")))
            if soft:
                j, i = np.mgrid[0:H, 0:W] + 0.5
                k = np.clip(1.25 - 1.25 * np.hypot(i - soft[0], (j - soft[1]) * 0.8) / soft[2], 0, 1)[..., None]
                p = pic + (p - pic) * k * k * (3 - 2 * k)
            return p, m, t
        t, g, _ = touch.thing(say, clip(box_), list_, frame, rest, sheet, CELL, 0.3)
        g &= ~gone
        gone |= g
        things[name] = dict(t, off=g, over="over street")
    # somebody is up in the tall house
    (x0, y0), (x1, y1) = at(-5.3, 7.4, -1.6), at(-1.0, 2.7, -1.6)
    steps = [(0.13, dict(windows=k)) for k in (2, 4, 6, 7, 8)]
    add("house", "The tall house", (x0, y0, x1 - x0, y1 - y0), (x0 - 1, x1 + 2, y0 - 1, y1 + 2), [Answer("lights", [*steps, (0.9, dict(windows=9)), *steps[::-2]], 6)])
    # the tree
    x, y = at(5.0, 3.4, -1.9)
    def birds(s):
        ink = {"x": {"day": "#2E3448", "dusk": "#FFE4D4", "night": "#C8D4F8"}[part]}
        out = []
        for i in range(3):
            path = [(0.05 + 0.13 * i, 0, 0), (0.5 + 0.13 * i, -3 - 3 * i, -26), (1.1 + 0.13 * i, -22 - 6 * i, -47 - 2 * i), (2.0 + 0.1 * i, -86 - 8 * i, -62 + 2 * i)]
            for k in (0, 1):
                out.append(fly(BIRD[k], ink, x - 8 + 9 * i, y - 6 + 4 * (i % 2), path, s, beat=(k, 0.11)))
        return out
    def leaves(s):
        ink = {"x": {"day": "#FFFFFF", "dusk": "#FFE8E4", "night": "#C8D4F8"}[part]} if not leafy else {"x": "#E8963A" if state == "wind" else {"day": "#7CC85A", "dusk": "#7C9A58", "night": "#5C8A6E"}[part]}
        return [fly(["xx", "xx"] if i % 3 else [".x", "xx"], ink, x - 26 + (i * 23) % 52, y - 8 + (i * 7) % 16, [(0.03 + 0.05 * i, 0, 0), (0.5 + 0.05 * i, 4, 9), (0.95 + 0.05 * i, -2, 19), (1.4 + 0.05 * i, 3, 30)], s) for i in range(12)]
    things["tree"] = dict(say="The tree", box=clip((x - 26, y - 20, 52, 38)), off=[], over="over street", answers=[touch.written(Answer("leaves", [(2.1, None)], 1, more=leaves), []), touch.written(Answer("birds", [(2.3, None)], 1, True, more=birds), [])])
    # the lamp by the bench
    lit = part != "day" or CLOUDS[state] == 4 or state == "fog"
    x, y = at(4.1, 3.15, 0.35)
    click = [(0.06, dict(lamp=not lit)), (0.08, None), (0.06, dict(lamp=not lit)), (0.10, None), (1.1, dict(lamp=not lit))]
    def moth(s):
        ring = [(0.1 + i * 0.1, round(13 * math.cos(i * 0.75), 1), round(7 * math.sin(i * 0.75) + 1.5 * math.sin(i * 2), 1)) for i in range(24)]
        return [fly(r, {"x": "#FFF4D8" if part != "day" else "#FFB43C", "k": "#5A4038"}, x, y, [(0.05, 34, -26), *ring, (2.65, 30, -30)], s, beat=(k, 0.08)) for k, r in enumerate(MOTH)]
    list_ = [Answer("click", click, 5)]
    if not (snow or ice):
        list_.append(Answer("moth", [(2.7, None)], 1, True, more=moth))
    add("lamp", "The street lamp", (x - 12, y - 8, 24, 50), (x - 46, x + 46, y - 46, H), list_, soft=(x, y + 12, 46))
    if snow:                                                     # good day!
        x, y = at(3.2, 1.2, 0.05)
        tip = [(0.09, dict(hat=0.10)), (0.4, dict(hat=0.24)), (0.09, dict(hat=0.10)), (0.12, None)]
        hey = [(0.14, dict(wave=v)) for v in (0.5, 1.0, 0.4, 1.0, 0.4, 1.0, 0.5)]
        add("snowman", "The snowman", (x - 15, y - 16, 30, 34), (x - 18, x + 16, y - 24, y + 12), [Answer("hat", [*tip, *tip], 2), Answer("wave", hey, 2), Answer("heart", [*hey, (0.6, None)], 2, True, more=touch.heart(x * CELL, (y - 16) * CELL, CELL, 0.2))])
    # the cat on the roof
    puss = the_cat(state, part)
    x, y = at(2.2, 5.9, -2.0)
    wide = dict(wide=0.13, lid=0.0)
    up = dict(turn=(0, -4, 0), **wide)
    shut = dict(turn=(0, -4, 0), closed=True)
    hi = (lambda v: dict(turn=(0, -2, 0), paw=(0.44, v, 0.60), **wide)) if puss.pose == "sit" else (lambda v: dict(turn=(0, -2, 0), reach={1: (0.10, v * 0.45 - 0.1, 0.24)}, **wide))
    def perch(q):
        q = dict(q)
        high = q.pop("jump", 0)
        new = touch.posed(puss, **q)
        if high:
            say = dict(new.say, at=(new.say["at"][0], new.say["at"][1] + high, *new.say["at"][2:]))
            new = cats.Cat(**say)
        return dict(cat=new)
    list_ = [Answer("hop", [(0.08, dict(jump=0.12, **up)), (0.12, dict(jump=0.34, **up)), (0.08, dict(jump=0.14, **up)), (0.22, up), (0.08, dict(jump=0.12, **up)), (0.12, dict(jump=0.34, **up)), (0.08, dict(jump=0.14, **up)), (0.5, up), (0.14, shut), (0.3, up)], 2),
             Answer("hello", [(0.10, dict(f=0.5, **hi(1.1))), (0.2, hi(1.25)), (0.16, hi(0.95)), (0.16, hi(1.25)), (0.16, hi(0.95)), (0.3, hi(1.25)), (0.10, dict(f=0.5, **hi(1.1)))], 2),
             Answer("heart", [(0.08, dict(f=0.5, **up)), (0.3, up), (1.5, shut), (0.08, dict(f=0.5, **up))], 3, True, more=touch.heart(x * CELL, (y - 14) * CELL, CELL, 0.4))]
    add("cat", "The cat on the roof", (x - 15, y - 18, 30, 30), (x - 18, x + 20, y - 26, y + 9), list_, perch)
    if state != "storm":                                         # the tram rings its bell, wherever it is
        p0, m0 = car
        x, y = at(0, 2.18, 2.6)
        area = (round(x) - 44, round(x) + 44, max(0, round(y) - 10), min(H, round(y) + 46))
        def cars(q):
            a, b, c = tram(state, part, **q)
            return touch.within((p0, m0), area, lambda w, h, s: shoot(a, b, [c], 3, w, h, s(*STILL)))
        def bell(s):
            ink = {"x": "#2E3448", "w": "#FFF8E4"}
            return [fly(NOTE, ink, x - 16 + 15 * i, y - 4, [(0.08 + 0.22 * i, 0, 0), (0.45 + 0.22 * i, 3, -7), (0.85 + 0.22 * i, -2, -14), (1.2 + 0.22 * i, 2, -20)], s) for i in range(3)]
        jump = [(0.07, dict(up=0.06)), (0.09, dict(up=0.12)), (0.07, dict(up=0.05)), (0.10, None)]
        wavers = [(0.18, dict(hello=1 + k % 2)) for k in range(9)]
        t, g, _ = touch.thing("The tram", clip((x - 32, y - 3, 64, 34)), [Answer("bell", [*jump, *jump, (1.1, None)], 2, more=bell), Answer("hello", wavers, 3), Answer("heart", [*wavers, (0.3, None)], 4, True, more=touch.heart(x * CELL, (y - 4) * CELL, CELL, 0.3))], cars, (p0, m0, none), sheet, CELL, 0.4)
        things["tram"] = {**t, "off": ["tram off"] * bool(g.any()), "over": "over tram", "with": "tram"}
        return things, gone, g
    return things, gone, none


run(__file__, draw)
