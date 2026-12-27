"""A cafe on the corner. The waiter is a bear, and what stands outside says what the weather is."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *
import touch
from touch import Answer, flies

GROUND_, WALL, TRIM, ROOF, AWN, LAMP, GLOW, WOOD, POT, LEAF, METAL, CHINA, FOOD, SIGN, SNOWY, COAL, CARROT, SCARF, BROLLY, BULB, FUR, APRON, TIE, DARKS, ICE, SHUT = range(26)
EYE, SCALE, STILL = (-2.7, 2.5, 14), 23.5, (0.5, 0.82)
LEFT, FRONT = -1.15, -0.6                                        # the corner of the house
DOOR, BEAR, FACES = 1.42, (1.50, 0.14, 0.32), 15          # he looks at us
UP = (0.12, 1.75, 3.45)                                          # windows upstairs
LAMP_AT, TABLE, STAND, MANNY = (-2.75, 1.1), (-0.42, 1.15), (2.72, 0.75), (-1.80, 1.35)
WETS = ("rain", "sleet", "showers", "storm")
COLD = ("snow", "frost", "sleet")


def is_lit(state, part):
    return part != "day" or CLOUDS[state] == 4 or state == "fog"


def light_of(state, part, lamp=None):
    lit = is_lit(state, part)
    k = {"day": 0.6, "dusk": 0.9, "night": 1.25}[part] * lit
    lamps = [((0.0, 1.5, 0.3), "#FFB860", 1.3 * k), ((2.9, 1.5, 0.3), "#FFB860", 1.3 * k), ((DOOR, 1.95, 0.5), "#FFC070", 0.9 * k)] if lit else []
    if lit if lamp is None else lamp:
        lamps.append(((LAMP_AT[0], 3.3, LAMP_AT[1] + 0.3), "#FFC468", 1.9 * max(k, 0.5)))
    return lamps_(state, part), lamps


def cafe(state, part, lamp=None, flap=0.0, bare=0.0, peek=0.0, glow=False, wave=None, nod=0.0, shut=False, lift=0.0, hat=0.0, wink=0.0, twirl=None):
    """flap: how the edge of the awning swings; bare: how much snow it has lost; peek: how far the cat upstairs looks out; wave: the free
    arm of the waiter, 0 to 1; nod: his bow; lift: his tray; hat, wink: the snow bear; twirl: an umbrella that opens."""
    snow, ice, wet, storm, hot = state == "snow", state == "frost", state in WETS, state == "storm", state == "hot"
    lit = is_lit(state, part)
    laid = not wet and not snow
    bx, by, bz = BEAR
    if storm:
        bz -= 0.35
    hx, hy, hz = 0, by + 1.28 - 0.16 * nod, 0.05 + 0.20 * nod      # his own places: he stands turned a little
    turned_ = lambda x, z: spin(x - bx, z - bz, FACES)
    tx, tz = TABLE
    lx, lz = LAMP_AT

    def parts(x, y, z):
        yield y - 0.14 * np.clip((1.9 - z) * 14, 0, 1), GROUND_
        mx = LEFT + 3.4
        yield box(x - mx, y - 2.15, z - FRONT + 2.2, 3.4, 2.15, 2.2, 0.02), WALL
        band = lambda h, e, o: box(x - mx, y - h, z - FRONT + 2.2, 3.4 + o, e, 2.2 + o, 0.02)
        t = np.minimum(np.minimum(band(2.52, 0.06, 0.07), band(4.32, 0.10, 0.16)), band(0.26, 0.16, 0.04))
        for c in UP:
            f = np.maximum(box(x - c, y - 3.42, z - FRONT, 0.42, 0.60, 0.07), -box(x - c, y - 3.42, z - FRONT, 0.33, 0.51, 0.3))
            t = np.minimum(t, np.minimum(f, box(x - c, y - 2.79, z - FRONT - 0.10, 0.50, 0.035, 0.15)))
        yield t, TRIM
        for c in UP:
            yield box(np.abs(x - c) - 0.61, y - 3.42, z - FRONT - 0.02, 0.16, 0.60, 0.035), SHUT
        yield np.maximum(np.maximum((y - 4.40) * 0.72 + (z - FRONT - 0.16) * 0.70, (LEFT - 0.16 - x) * 0.70 + (y - 4.40) * 0.72), np.maximum(4.40 - y, -4.8 - z)), ROOF
        flowers = None                                           # boxes upstairs and a tub at the corner
        for c in UP:
            yield box(x - c, y - 2.90, z - FRONT - 0.20, 0.44, 0.09, 0.10, 0.02), POT
            q = ball(x - c, y - 3.01, z - FRONT - 0.21, 0.47, 0.13, 0.14)
            flowers = q if flowers is None else np.minimum(flowers, q)
        r = np.hypot(x - 4.35, z - 0.35)
        yield turned(r, y, [(0.14, 0.24), (0.60, 0.33), (0.66, 0.35)], False), POT
        yield np.maximum(r - 0.045, np.abs(y - 0.9) - 0.35), WOOD
        flowers = np.minimum(flowers, np.minimum(ball(x - 4.35, y - 1.42, z - 0.35, 0.40), ball(x - 4.35, y - 1.98, z - 0.35, 0.27)))
        if not snow:
            r = np.hypot(x - MANNY[0], z - 0.45)
            yield turned(r, y, [(0.14, 0.22), (0.50, 0.30), (0.56, 0.32)], False), POT
            flowers = np.minimum(flowers, ball(x - MANNY[0], y - 0.72, z - 0.45, 0.38, 0.27, 0.36))
        yield (flowers + 0.13 * (rough(x * 8, y * 8, z * 8, 2) - 0.5)) * 0.6, LEAF
        # the awning; in a storm it is rolled in
        ax, aw = 1.72, 2.72
        if storm:
            yield np.maximum(np.hypot(y - 2.40, z - FRONT - 0.13) - 0.11, np.abs(x - ax) - aw), AWN
        else:
            u = z - FRONT
            yield np.maximum(np.maximum(np.abs(y - 2.44 + 0.36 * u) - 0.035, np.abs(x - ax) - aw), np.maximum(-u, u - 1.10)) * 0.85, AWN
            v = u - 1.09 - flap * np.clip(2.05 - y, 0, 0.3) * (0.7 + 0.5 * np.sin(x * 2.3))
            yield np.maximum(np.maximum(np.abs(v) - 0.03, np.abs(x - ax) - aw), np.maximum(y - 2.06, 1.88 + abs(flap) * 0.04 * np.sin(x * 2.3 + 1) - 0.07 * np.abs(np.sin((x - ax + aw) * np.pi / 0.32)) - y)) * 0.75, AWN
            if snow or ice:                                      # a string of lights below the roof
                k = np.modf(np.abs(x + 20) / 0.42)[0] - 0.5
                yield np.maximum(np.hypot(np.hypot(k * 0.42, y - 4.13 - 0.035 * np.cos(x * 5.0)), z - FRONT - 0.10) - 0.062, np.abs(x - ax - 0.4) - aw - 0.3), BULB
        # the sign at the corner, on an iron arm
        yield np.minimum(box(x - LEFT + 0.42, y - 3.42, z - FRONT + 0.2, 0.44, 0.025, 0.025), box(np.abs(x - LEFT + 0.48) - 0.22, y - 3.33, z - FRONT + 0.2, 0.014, 0.08, 0.014)), METAL
        yield np.maximum(np.hypot(x - LEFT + 0.48, y - 2.93) - 0.34, np.abs(z - FRONT + 0.2) - 0.045), SIGN
        r = np.hypot(x - lx, z - lz)                             # the street lamp
        yield np.minimum(turned(r, y, [(0.1, 0.19), (0.40, 0.15), (0.55, 0.07), (0.7, 0.050), (3.02, 0.045), (3.06, 0.17), (3.12, 0.15)], False), turned(r, y, [(3.56, 0.27), (3.66, 0.20), (3.80, 0.05), (3.90, 0.02)], False)), LAMP
        yield turned(r, y, [(3.12, 0.13), (3.56, 0.22)], False), GLOW
        # the table and its two chairs; when it is wet they lean on it
        r = np.hypot(x - tx, z - tz)
        yield np.minimum(np.maximum(r - 0.42, np.abs(y - 0.90) - 0.028), np.minimum(np.maximum(r - 0.032, np.abs(y - 0.52) - 0.38), np.maximum(r - 0.22, np.abs(y - 0.16) - 0.022))), METAL
        d = None
        for s in (-1, 1):
            X, Y = x - tx - s * 0.70, y
            if wet:
                X, Y = spin(x - tx - s * 0.66, y - 0.14, -s * 17)
                Y = Y + 0.14
            e = np.minimum(box(X, Y - 0.60, z - tz, 0.20, 0.028, 0.20, 0.01), box(np.abs(X) - 0.17, Y - 0.37, np.abs(z - tz) - 0.17, 0.022, 0.23, 0.022))
            e = np.minimum(e, np.minimum(box(X - s * 0.19, Y - 0.90, np.abs(z - tz) - 0.17, 0.022, 0.30, 0.022), np.minimum(box(X - s * 0.19, Y - 1.14, z - tz, 0.022, 0.06, 0.19), box(X - s * 0.19, Y - 0.88, z - tz, 0.018, 0.035, 0.19))))
            d = e if d is None else np.minimum(d, e)
        yield d, WOOD
        if laid:
            r = np.hypot(x - tx + 0.14, z - tz - 0.10)
            if hot:                                              # something with ice, and a slice of lemon
                yield turned(r, y, [(0.93, 0.07), (0.96, 0.09), (1.24, 0.125)], False), ICE
                yield stick(x, y, z, (tx - 0.13, 1.0, tz + 0.10), (tx - 0.02, 1.42, tz + 0.10), 0.018), TIE
                yield np.maximum(np.hypot(x - tx + 0.27, y - 1.25) - 0.08, np.abs(z - tz - 0.12) - 0.02), CARROT
            else:
                yield np.minimum(turned(r, y, [(0.93, 0.18), (0.95, 0.18)], False), np.maximum(turned(r, y, [(0.95, 0.07), (1.02, 0.12), (1.13, 0.135)], False), -turned(r, y, [(1.09, 0.10), (1.3, 0.11)], False))), CHINA
                yield np.maximum(np.abs(np.hypot(x - tx, y - 1.04) - 0.045) - 0.018, np.abs(z - tz - 0.10) - 0.02), CHINA
                yield np.maximum(r - 0.11, np.abs(y - 1.095) - 0.012), FOOD
            q = np.hypot(x - tx - 0.21, z - tz - 0.12)
            yield turned(q, y, [(0.93, 0.14), (0.95, 0.155)], False), CHINA
            a = np.arctan2(z - tz - 0.06, x - tx - 0.21)
            yield np.hypot(np.hypot(x - tx - 0.21, (z - tz - 0.02) * 1.0) - 0.085, y - 0.985) - 0.052 + 0.012 * np.cos(a * 9) + 0.2 * np.clip(-(z - tz + 0.02), 0, 1), FOOD
        # the board with the menu; in the rain it is inside
        if not wet:
            Y, Z = spin(y - 0.55, z - 1.35, 12)
            yield np.minimum(box(x - 2.75, Y, Z, 0.31, 0.42, 0.028), box(np.abs(x - 2.75) - 0.27, y - 0.32, z - 1.12, 0.02, 0.20, 0.02)), DARKS
        if wet:                                                  # umbrellas by the door
            sx, sz = STAND
            r = np.hypot(x - sx, z - sz)
            yield np.maximum(turned(r, y, [(0.14, 0.17), (0.58, 0.20)], False), 0.13 - r - 0.4 * (y < 0.2)), METAL
            for i, (a, b) in enumerate(((-0.10, 0.02), (0.0, 0.08), (0.10, -0.02))):
                if twirl is not None and i == 1:
                    continue
                yield stick(x, y, z, (sx + a * 0.8, 0.3, sz + b), (sx + a * 1.5, 0.92, sz + b), 0.055, 0.035), BROLLY
                yield np.minimum(stick(x, y, z, (sx + a * 1.5, 0.92, sz + b), (sx + a * 1.7, 1.10, sz + b), 0.018), ball(x - sx - a * 1.7, y - 1.12, z - sz - b, 0.035)), WOOD
            if twirl is not None:
                v, turn = twirl
                r, q = np.hypot(x - sx, z - sz - 0.3), np.arctan2(z - sz - 0.3, x - sx) + turn
                yield np.maximum(np.maximum(np.abs(np.hypot(r, (y - 0.95 - 0.55 * v) * 1.15) - 0.52 * v) - 0.025, r - 0.50 * v), 1.05 + 0.55 * v + 0.03 * np.cos(q * 8) - y) * 0.8, BROLLY
                yield stick(x, y, z, (sx, 0.72 + 0.3 * v, sz + 0.3), (sx, 1.05 + 0.92 * v, sz + 0.3), 0.022), WOOD
        if snow:                                                 # a bear of snow
            X, Z = x - MANNY[0], z - MANNY[1]
            yield melt(melt(ball(X, y - 0.48, Z, 0.40), ball(X, y - 1.04, Z, 0.29), 0.05), np.minimum(ball(np.abs(X) - 0.21, y - 1.28, Z, 0.09), ball(X, y - 0.98, Z - 0.24, 0.12, 0.09, 0.10)), 0.03), SNOWY
            c = np.minimum(ball(np.abs(X) - 0.10, y - 1.10, Z - 0.265, 0.038), ball(X, y - 1.01, Z - 0.34, 0.05, 0.036, 0.035))
            c = np.minimum(c, np.minimum(stick(x, y, z, (MANNY[0] + 0.33, 0.62, MANNY[1]), (MANNY[0] + 0.70, 0.86, MANNY[1] + 0.05), 0.022), stick(x, y, z, (MANNY[0] - 0.33, 0.62, MANNY[1]), (MANNY[0] - 0.68, 0.84 + 0.36 * wink, MANNY[1] + 0.05), 0.022)))
            yield np.minimum(c, turned(np.hypot(X, Z), y - hat, [(1.27, 0.24), (1.31, 0.24), (1.32, 0.15), (1.56, 0.16)], False)), COAL
            yield np.hypot(np.hypot(X, Z) - 0.235, y - 0.80) - 0.055, SCARF
        # the waiter
        X, Z = turned_(x, z)
        Y = y - by
        head = ball(X - hx, (y - hy), Z - hz, 0.37, 0.34, 0.32)
        ears = ball(np.abs(X - hx) - 0.27, y - hy - 0.27, Z - hz + 0.04, 0.13, 0.13, 0.07)
        body = ball(X, Y - 0.60, Z - 0.03 * nod, 0.36, 0.45, 0.30)
        legs = np.minimum(ball(np.abs(X) - 0.17, Y - 0.10, Z - 0.05, 0.15, 0.14, 0.17), 9)
        fur = np.minimum(melt(melt(head, ears, 0.03), ball(X - hx, y - hy + 0.10, Z - hz - 0.28, 0.155, 0.11, 0.10), 0.02), melt(body, legs, 0.06))
        if wave is None:
            arm = stick(X, Y, Z, (-0.28, 0.84, 0.08), (-0.40, 0.46, 0.18), 0.095, 0.105)
        else:
            arm = stick(X, Y, Z, (-0.28, 0.84, 0.08), (-0.52 - 0.12 * wave, 0.95 + 0.42 * abs(wave), 0.20), 0.095, 0.11)
        if storm:
            fur = np.minimum(fur, np.minimum(arm, stick(X, Y, Z, (0.28, 0.84, 0.08), (0.40, 0.46, 0.18), 0.095, 0.105)))
        else:
            ty = 0.93 + 0.30 * lift
            fur = np.minimum(fur, np.minimum(arm, stick(X, Y, Z, (0.28, 0.82, 0.08), (0.54, ty - 0.08, 0.26), 0.095, 0.10)))
        yield fur, FUR
        yield np.maximum(ball(X, Y - 0.57, Z - 0.05 - 0.03 * nod, 0.375, 0.44, 0.30), np.maximum(np.maximum(0.06 - Z, np.abs(X) - 0.29), Y - 0.86)), APRON
        if state in COLD:
            yield np.minimum(np.hypot(np.hypot(X, Z - 0.02) - 0.26, (Y - 0.94)) - 0.075, box(X + 0.12, Y - 0.74, Z - 0.33, 0.065, 0.17, 0.03, 0.02)), SCARF
        else:
            yield np.minimum(np.maximum(np.abs(Y - 0.90) - 0.02 - 0.5 * np.abs(X), np.abs(X) - 0.14) * 0.8 + 6 * (np.abs(Z - 0.29) > 0.05), ball(X, Y - 0.90, Z - 0.31, 0.04)), TIE
        if not storm:                                            # his tray
            r = np.hypot(X - 0.58, Z - 0.30)
            yield turned(r, Y, [(ty + 0.02, 0.24), (ty + 0.055, 0.265)], False), METAL
            for a, k in ((-0.10, 0), (0.11, 1)):
                r = np.hypot(X - 0.58 - a, Z - 0.33)
                yield turned(r, Y, [(ty + 0.055, 0.055), (ty + 0.22 + 0.06 * hot, 0.085)], False), ICE if hot else CHINA

    def surface(p, n, m):
        x, y, z = p.T
        cols = ["#9A9088", "#F2DCAE", "#FFF8EA", "#8E5248", "#D8383F", "#2C4440", "#FFE2A0", "#8A5432", "#B8623C", "#4E9A3E", "#3A4A50", "#FFFFFF", "#D8903E", "#FFF2D6", "#F8FBFF", "#241E26", "#FFD24A", "#D8403A", "#E8463C", "#FFE08A", "#BC7844", "#FFF6E6", "#1E8A94", "#243430", "#F2A24E", "#4E9490"]
        base = np.stack([rgb(c) for c in cols])[m].copy()
        emit, gloss = np.zeros_like(base), np.zeros(len(x))
        put = lambda on, c: np.where(on[:, None], c if isinstance(c, np.ndarray) else rgb(c), base)
        # the street: slabs, a curb, cobbles
        g = m == GROUND_
        walk = z < 1.9
        j, i = np.floor(z * 1.5), np.floor(x * 1.5 + 0.5 * (np.floor(z * 1.5) % 2))
        line = (np.modf(np.abs(x * 1.5 + 0.5 * (j % 2) + 80))[0] < 0.05) | (np.modf(np.abs(z * 1.5 + 80))[0] < 0.07)
        slab = rgb("#D2C6B6") * (0.84 + 0.22 * chance(i, j))[:, None] * np.where(line, 0.68, 1)[:, None]
        j = np.floor(z * 2.6)
        u, v = np.modf(np.abs(x * 2.3 + 0.5 * (j % 2) + 90))[0] - 0.5, np.modf(np.abs(z * 2.6 + 90))[0] - 0.5
        stone = np.clip((0.50 - np.maximum(np.abs(u) ** 1.5 * 1.4, np.abs(v) ** 1.5 * 1.4)) * 5, 0.40, 1)
        cob = mix(rgb("#8A8690"), rgb("#B4ACA8"), chance(np.floor(x * 2.3 + 0.5 * (j % 2) + 90), j)) * stone[:, None]
        base = np.where(g[:, None], np.where(walk[:, None], slab, cob), base)
        base = put(g & (np.abs(z - 1.86) < 0.10), "#E4DCD0")
        # walls
        w = m == WALL
        base = np.where(w[:, None], base * (0.86 + 0.22 * rough(x * 2.5, y * 2.5, z * 2.5) + 0.05 * rough(x * 14, y * 14))[:, None], base)
        q = w & (chance(np.floor(x * 2.2 + z * 2.2 + 0.5 * (np.floor(y * 5) % 2)), np.floor(y * 5)) < 0.07) & (y > 2.6)    # here and there a brick shows
        base = np.where(q[:, None], rgb("#D8A070"), base)
        front = w & (n[:, 2] > 0.6)

        def pane(on, u, v, a, h, cross, high, inside, bright):
            nonlocal base, emit, gloss
            gl = on & (np.abs(u) < a) & (np.abs(v) < h)
            bar = gl & ((np.abs(u) < cross) | (np.abs(v - high) < cross))
            gl &= ~bar
            day = mix(rgb("#34506E"), rgb("#A8D0E8"), np.clip((u + v) * 0.7 + 0.35 + 0.35 * (np.modf(np.abs((u - v) * 1.6 + 9.3))[0] < 0.22), 0, 0.9))
            if inside is None:
                inside = np.tile(rgb("#FFC868"), (len(x), 1))
            base = np.where(gl[:, None], day * 0.40 + inside * 0.75, base)
            emit = np.where(gl[:, None], inside * bright, emit)
            base, emit = put(bar, "#FFF8EA"), np.where(bar[:, None], 0, emit)
            gloss = np.where(gl, 0.8, gloss)
        for i, c in enumerate(UP):
            u, v = x - c, y - 3.42
            on = i == 0 and (glow or peek > 0) or lit and i == 1
            warm = np.tile(rgb("#FFC868"), (len(x), 1)) if on else np.tile(rgb("#26345A" if part == "night" else "#44607E"), (len(x), 1))
            cur = np.abs(u) > 0.20 + 0.06 * np.sin(v * 5)        # curtains
            warm = np.where(cur[:, None], warm * rgb("#FFE8D8"), warm)
            if i == 0 and peek > 0:                              # a ginger cat looks out
                b = v + 0.68 - 0.50 * peek
                face = np.hypot(u, b * 1.12) < 0.20
                ear = (b > 0.05) & (b < 0.31 - 0.9 * np.abs(np.abs(u) - 0.125)) & (np.abs(np.abs(u) - 0.125) < 0.09)
                body_ = (b < 0) & (np.abs(u) < 0.22 - 0.05 * b)
                cat = np.where(((np.modf(np.abs(b * 8 + 10))[0] < 0.36) & ((np.abs(u) > 0.12) | (b > 0.10)))[:, None], rgb("#C8662A"), rgb("#F09A48"))
                for on_, col in ((np.hypot(np.abs(u) - 0.045, b + 0.075) < 0.062, "#FFF4E4"), (np.hypot(np.abs(u) - 0.090, b - 0.015) < 0.045, "#1E1A22"), (np.hypot(u, b + 0.040) < 0.028, "#E0607A")):
                    cat = np.where(on_[:, None], rgb(col), cat)
                warm = np.where((face | ear | body_)[:, None], cat, warm)
            pane(front, u, v, 0.33, 0.51, 0.0 if i == 0 and peek > 0 else 0.022, 0.16 if not (i == 0 and peek > 0) else 9, warm, 0.95 if on else 0.0)
        side = w & (n[:, 0] < -0.6)
        for c in (-2.0, -3.6):
            for v0 in (3.42, 1.5):
                u, v = z - c, y - v0
                base = put(side & (np.abs(u) < 0.50) & (np.abs(v) < 0.66), "#FFF8EA")
                pane(side, u, v, 0.40, 0.56, 0.04, 0.16, None, 0.9 if lit and v0 < 2 else 0.0)
        # the shop: green wood, two large panes, a door of glass
        shop = front & (y < 2.46) & (y > 0.42) & (x > LEFT + 0.14)
        base = np.where(shop[:, None], rgb("#28705C") * (0.84 + 0.24 * rough(x * 3, y * 12))[:, None], base)
        base = put(shop & (np.abs(np.modf(np.abs(x * 2.2 + 20))[0] - 0.5) > 0.46) & (y < 0.80), "#1C5444")
        room = mix(rgb("#FFDC98"), rgb("#E09A54"), np.clip(1.25 - (y - 0.8) * 0.75, 0, 1))
        for y0 in (1.12, 1.52):                                  # shelves with cups, jars and cakes
            k = np.floor(x / 0.17 + 40)
            u = (np.modf(np.abs(x / 0.17 + 40))[0] - 0.5) * 0.17
            tall = 0.10 + 0.10 * chance(k, y0)
            jar = (np.abs(u) < 0.058) & (y > y0) & (y < y0 + tall) & (chance(k, y0, 3.0) < 0.8)
            col = np.stack([rgb(c) for c in ("#D8483E", "#FFF8EA", "#3E8A84", "#8A4A30", "#F28A9C", "#F8D060")])[(chance(k, y0, 7.0) * 6).astype(int) % 6]
            room = np.where(jar[:, None], col, room)
            room = np.where((np.abs(y - y0) < 0.024)[:, None], rgb("#6A3E28"), room)
        for c in (-0.45, 0.45, 2.7, 3.7):                        # lamps that hang from the ceiling
            shade_ = (y > 1.80) & (y < 1.94) & (np.abs(x - c) < 0.17 - (y - 1.80) * 0.9)
            room = np.where((shade_ | ((np.abs(x - c) < 0.012) & (y > 1.9)))[:, None], rgb("#2E6A64"), room)
            room = room * (1 + 0.5 * np.exp(-((x - c) ** 2 + (y - 1.74) ** 2) * 14))[:, None]
        b = 0.95 if lit else 0.34
        pane(shop, x + 0.0, y - 1.42, 0.86, 0.62, 0.022, 9, room, b)
        pane(shop, x - 3.12, y - 1.42, 1.0, 0.62, 0.022, 9, room, b)
        base = put(shop & (np.abs(x - DOOR) < 0.48) & (y < 2.32), "#D8483E")
        emit = np.where((shop & (np.abs(x - DOOR) < 0.48))[:, None], 0, emit)
        pane(shop, x - DOOR, y - 1.42, 0.35, 0.78, 0.0, 9, np.where((np.abs(y - 1.06) < 0.0)[:, None], room, mix(rgb("#FFDC98"), rgb("#C8783E"), np.clip(1.6 - y, 0, 1))), b)
        # cloth, roof, wood
        c = m == AWN
        base = put(c & (np.modf(np.abs((x + 20.0) / 0.64))[0] < 0.5), "#FFF6E4")
        r = m == ROOF
        row = np.floor(y * 9)
        base = np.where(r[:, None], base * (0.70 + 0.45 * chance(np.floor(x * 4 + 0.5 * (row % 2)), row))[:, None], base)
        k = m == WOOD
        base = np.where(k[:, None], base * (0.72 + 0.5 * rough(x * 7, y * 7, z * 7))[:, None], base)
        s = m == SHUT
        base = np.where(s[:, None], base * np.where(np.modf(np.abs(y * 9))[0] < 0.35, 0.68, 1.05)[:, None], base)
        # the menu, and a cup on the sign
        def cup(on, u, v, col):
            nonlocal base
            bowl = (np.abs(u) < 0.15 - 0.10 * np.clip(-v - 0.02, 0, 1) * 2) & (v < 0.02) & (v > -0.15)
            ear_ = (np.abs(np.hypot(u - 0.165, v + 0.05) - 0.05) < 0.02)
            puff = (np.abs(np.abs(u) - 0.06 - 0.018 * np.sin(v * 40)) < 0.018) & (v > 0.06) & (v < 0.18)
            base = put(on & (bowl | ear_ | puff), col)
        g_ = m == SIGN
        u, v = x - LEFT + 0.48, y - 2.93
        base = put(g_ & (np.hypot(u, v) > 0.285), "#F2C24A")
        cup(g_ & (n[:, 2] > 0.5), u * 1.0 + 0.02, v, "#7A3E28")
        board = (m == DARKS) & (np.abs(x - 2.75) < 0.26) & (np.abs(y - 0.55) < 0.36) & (z > 1.2)
        base = put((m == DARKS) & ~board, "#9A6238")
        cup(board, x - 2.74, y - 0.66, "#FFF8EA")
        base = put(board & (((np.abs(y - 0.41) < 0.022) & (np.abs(x - 2.71) < 0.16)) | ((np.abs(y - 0.31) < 0.022) & (np.abs(x - 2.78) < 0.13))), "#F8D8A0")
        # flowers
        l = m == LEAF
        if l.any():
            kk = chance(np.floor(x * 11), np.floor(y * 11), np.floor(z * 11))
            tree = x > 3.8
            green = (rgb("#4E9A3E") if state != "frost" else rgb("#6A9A7A")) * (0.70 + 0.55 * kk)[:, None]
            col = np.stack([rgb(c_) for c_ in (("#F2463C", "#FF9AB4", "#FFE070") if state not in COLD else ("#D8343C", "#D8343C", "#F4F8FF"))])[(kk * 23).astype(int) % 3]
            base = np.where((l & (kk < np.where(tree & (y > 1.0) & (y < 2.4), 0.10, 0.45)))[:, None], col, np.where(l[:, None], green, base))
        br = m == BROLLY
        if br.any():
            if twirl is not None:
                q = np.arctan2(z - STAND[1] - 0.3, x - STAND[0]) + twirl[1]
                base = np.where((br & (y > 1.0) & (np.modf(np.abs(q * 4 / math.pi + 20))[0] < 0.5))[:, None], rgb("#FFF6E4"), np.where((br & (y > 1.0))[:, None], rgb("#F2B83C"), base))
            lo = br & (y <= 1.0)
            base = np.where((lo & (x < STAND[0] - 0.05))[:, None], rgb("#3E78C0"), np.where((lo & (np.abs(x - STAND[0]) <= 0.05))[:, None], rgb("#F2B83C"), base))
        gl = m == GLOW
        emit = np.where((gl & (lit if lamp is None else lamp))[:, None], rgb("#FFE6A8"), emit)
        base = np.where(gl[:, None], rgb("#D8E4E8"), base)
        bu = m == BULB
        if bu.any():
            col = np.stack([rgb(c_) for c_ in ("#FF6A5A", "#FFD85A", "#6AD08A", "#6AB4FF")])[np.floor(np.abs(x + 20) / 0.42).astype(int) % 4]
            base, emit = np.where(bu[:, None], col, base), np.where(bu[:, None], col * (1.0 if lit else 0.75), emit)
        # the waiter's face
        f = m == FUR
        if f.any():
            u, d = turned_(x, z)
            v, d = y - hy, d - hz
            up = f & (v > -0.36)
            face = up & (d > 0.02)
            base = np.where(f[:, None], base * (0.90 + 0.2 * rough(x * 12, y * 12, z * 12))[:, None], base)
            base = put(face & (np.hypot(np.abs(u) - 0.26, v - 0.28) < 0.075), "#E8A888")
            base = put(face & (np.hypot(u / 1.25, v + 0.10) < 0.125), "#F6DCB4")
            base = put(face & (np.hypot(np.abs(u) - 0.245, (v + 0.075) * 1.2) < 0.062), "#E88A78")
            base = put(face & (np.hypot(u / 1.3, v + 0.045) < 0.048), "#241A1C")
            if hot and not shut:                                 # sunglasses
                base = put(face & ((np.hypot((np.abs(u) - 0.135) / 1.15, v - 0.055) < 0.09) | (np.abs(v - 0.075) < 0.022) & (np.abs(u) < 0.30)), "#1E2430")
                base = put(face & (np.hypot(np.abs(u - 0.0) - 0.155, v - 0.085) < 0.026), "#8AB4E0")
            elif shut:
                base = put(face & (np.abs(v - 0.075 + (np.abs(u) - 0.135) ** 2 * 7) < 0.024) & (np.abs(np.abs(u) - 0.135) < 0.068), "#241A1C")
            else:
                base = put(face & (np.hypot(np.abs(u) - 0.150, (v - 0.035) * 0.88) < 0.064), "#1C1418")
                base = put(face & (np.hypot(np.abs(u) - 0.150 + 0.026 * np.sign(u), v - 0.066) < 0.026), "#FFFFFF")
            dark = np.abs(base).sum(1) < 0.12
            base = np.where((up & ~dark)[:, None], np.minimum(base * {"day": 1.5, "dusk": 1.45, "night": 1.45}[part], 1.35), base)      # his face is never in the dark
        a = m == APRON
        base = put(a & (np.abs(y - by - 0.52) < 0.02) & (np.abs(turned_(x, z)[0]) < 0.17), "#C8A88A")
        fd = m == FOOD
        base = put(fd & (np.hypot(x - tx + 0.14, z - tz - 0.10) < 0.12), "#8A5230")
        if state in WETS:                                        # the street shines, and there are puddles
            pud = rough(x * 0.60 + 5, z * 1.0, 0.0, 3) > (0.58 if state == "showers" else 0.53)
            under = (z < 0.45) & (x > -1.0)                      # dry below the awning
            g1 = g & (~under | storm)
            base = np.where(g1[:, None], base * 0.62, base)
            sky_ = rgb({"day": "#A8BCD0", "dusk": "#B088A0", "night": "#2A3664"}[part] if CLOUDS[state] >= 3 else {"day": "#9AD0F6", "dusk": "#F0A090", "night": "#3E4C8C"}[part])
            base = np.where((g1 & pud)[:, None], sky_ * 0.8, base)
            gloss = np.where(g1, np.where(pud, 1.6, 0.7), gloss)
        if snow or ice:
            white = rgb("#F4F8FF") * (0.90 + 0.12 * rough(x * 3, z * 3))[:, None]
            deep = (n[:, 1] > (0.35 if snow else 0.6)) & ~np.isin(m, (GLOW, FUR, APRON, TIE, SCARF, COAL, BULB, CHINA, FOOD, CARROT))
            if snow:
                deep &= ~(g & (z < 0.42) & (x > -0.95))
                deep &= ~((m == METAL) & (y > 0.95) & (x > 1))
                deep &= ~((m == AWN) & (rough(x * 3.1, z * 3.1, 4.0) < bare * 1.15 - 0.05))
                path_ = g & (np.hypot(((x - DOOR + 0.3 * (z - 1)) / 0.13 + 100) % 2.4 - 1.2, ((z / 0.22) % 2.0 - 1.0)) < 0.55) & (np.abs(x - DOOR + 0.3 * (z - 1)) < 0.27) & (z > 0.6)
                white = np.where(path_[:, None], white * rgb("#C8D4EC"), white)
            else:
                deep &= rough(x * 2.4, z * 2.4, y) > 0.50
            base = np.where(deep[:, None], white, base)
        gloss = gloss + (m == LAMP) * 0.4 + (m == METAL) * 0.5 + (m == CHINA) * 0.6 + (m == ICE) * 0.8 + f * 0.0
        return dict(base=base, emit=emit, gloss=gloss, thin=(l | c | br) * 0.4, size=0.8)
    return parts, surface


FACE = {"day": ("#F0D8B4", "#D8B890", "#D09A5E", "#DEAE74", "#C0854C"), "dusk": ("#E8BE96", "#C89678"), "night": ("#D8BCA0", "#AC9084")}    # colors that must not get lost
BOX = [((LEFT - 1.0, 0, -5.2), (5.7, 5.7, 0.62)), ((-3.1, 0, 0.0), (4.9, 4.1, 1.9)), ((-26, -0.03, -9), (26, 0.16, 9.5))]


def draw(state, part):
    air_ = fade([(0, "#C8D4E0"), (1, "#7EA8D8")]) if part == "day" else fade([(0, "#C08A98"), (1, "#5A5088")]) if part == "dusk" else fade([(0, "#3E4C8C"), (1, "#182148")])

    def shoot(parts, surface, wide=W, high=H, still=STILL, lamp=None):
        light, lamps = light_of(state, part, lamp)
        p, a, _ = Scene(parts, surface, BOX, air_, sun=(-0.52, 0.60, 0.61), lamps=lamps, airy=(BULB,), **light).picture(wide, high, EYE, (0, 0, 0), SCALE, still, 3)
        return p, a > 0.5
    pic, mask = shoot(*cafe(state, part))
    sun, n = (61, 25), CLOUDS[state]
    sky = plain = heaven_(state, part, sun)
    lid = [(p, m, t - (0 if n >= 3 else 30 if t > 30 else 8)) for p, m, t in cover_(state, part, 9)]
    y, x = np.mgrid[0:H, 0:W] + 0.5                              # gables of the old town
    far = rgb8(({"day": "#A8C0DC", "dusk": "#A8789C", "night": "#27346A"} if n < 3 else {"day": "#94A4B4", "dusk": "#705C7C", "night": "#182044"})[part])
    for i in (0, 1):
        w = 17 - 3 * i
        j = np.floor(x / w + 0.45 * i)
        f = np.abs(np.modf(x / w + 0.45 * i)[0] - 0.5) * w
        eaves = 74 + 9 * i - 15 * chance(j, i + 2.0)
        roof = eaves - np.clip(9.5 - f * 1.25, 0, 9.5)
        c = far * (1.08 if i == 0 else 0.92)
        on = (y > roof) & (y < 125)
        sky = np.where(on[..., None], np.where((y < eaves)[..., None], c * 0.86, c), sky)
        win = on & (np.abs(np.modf((x - (j - 0.45 * i) * w) / 4.4)[0] - 0.5) < 0.24) & (np.modf((y - eaves) / 6.5 + 10)[0] > 0.52) & (y > eaves + 2) & (f < w / 2 - 1.5)
        on_ = chance(np.floor(x / 4.4), np.floor((y - eaves) / 6.5), i) < 0.4
        sky = np.where(win[..., None], np.where(on_[..., None], rgb8("#FFD078") * 0.93, c * 0.78) if part != "day" else c * 0.84, sky)
    all_on = np.ones((H, W), bool)
    sheet = Sheet([(sky, all_on), (pic, mask), (pic, mask), (pic, mask)] + [(p, m) for p, m, _ in lid], 91, FACE[part])
    out = flat(sheet, sky, all_on, 0.02) + drift(sheet, lid, 0.05)
    if n >= 1:                                                   # clouds go behind the town
        out += flat(sheet, sky, np.abs(sky - plain).sum(-1) > 0.002, 0.08)
    if state == "storm":
        out += bolt(32, 6, 0.9)
    things, gone, idle = answers(state, part, sheet, pic, mask, shoot)
    out += flat(sheet, pic, mask & ~gone, 0.3)
    for k, t in things.items():
        if isinstance(t["off"], np.ndarray):
            out += [{**l, "_tag": k + " off"} for l in touch.dots(np.where(t["off"], touch.inked(sheet, pic, mask, 0.02), ""), CELL, 0.3)]
            t["off"] = [k + " off"] * bool(t["off"].any() or k in idle)
    for k, layers in idle.items():                               # what moves by itself, and rests while something else happens there
        out += [{**l, "_tag": k + " off"} for l in layers]
    out.append(touch.mark("over street"))
    at = lambda *p: touch.spot(EYE, (0, 0, 0), SCALE, STILL, p, W, H)
    hot = state == "hot"
    if state not in WETS and state not in ("hot", "snow"):
        a, b = at(TABLE[0] - 0.14, 1.12, TABLE[1] + 0.1)
        out += [steam(a * CELL, b * CELL, 6, k, {"day": "#FFFFFF", "dusk": "#FFE8DC", "night": "#D8DCF4"}[part], 0.5, 0.8) for k in (0.0, 0.5)]
    r = np.random.RandomState(5)
    twinkle = lambda a, b, k, ink, every=4: pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."] if k % 3 == 0 else [".x.", "xxx", ".x."], {"x": ink}, CELL, 0.5, (0, 0), (round(a) * CELL, round(b) * CELL), (0.5, 0.5), alpha=0.95, moves=[move("alpha", every, (0, 0), (0.30, 0), (0.38, 1), (0.50, 0), (1, 0), phase=round(k * 0.382 % 1, 2))])
    if part == "night" and n < 3:                                # stars twinkle
        out += [twinkle(a, b, k, "#FFF8E0") for k, (a, b) in enumerate(((12, 14), (30, 34), (24, 7), (70, 48), (8, 52), (62, 8)))]
    if state == "frost":                                         # frost glitters
        out += [twinkle(*at(*p), k, "#FFFFFF", 3) for k, p in enumerate(((0.4, 4.75, -0.9), (2.4, 5.0, -1.2), (4.2, 4.7, -0.9), (-0.3, 2.3, 0.1), (3.1, 2.15, 0.4), (-2.75, 3.75, 1.1), (-1.1, 0.0, 2.6), (2.0, 0.0, 3.2), (-3.4, 0.14, 0.4)))]
    if hot:                                                      # his glasses flash, and so does the ice
        out += [twinkle(*at(BEAR[0] - 0.02, BEAR[1] + 1.38, BEAR[2] + 0.4), 0, "#FFFFFF", 6), twinkle(*at(TABLE[0] - 0.05, 1.27, TABLE[1] + 0.1), 1, "#FFFFFF", 4), twinkle(*at(2.1, 1.35, 0.7), 5, "#FFFFFF", 4)]
    if part != "night" and state in ("clear", "fair", "partly", "hot"):    # a butterfly likes the flowers
        a, b = at(-1.80, 1.0, 0.45)
        for k, wings in enumerate((["o.o", "ooo", "o.o"], [".o.", ".oo", ".o."])):
            out.append(pixels(wings, {"o": "#FFB43C" if state != "hot" else "#4A6AE0"}, CELL, 0.5, (0, 0), (round(a) * CELL, round(b) * CELL), (0.5, 0.5), moves=[move("x", LOOP, -14, 4, 15, 2, -8, -14), move("y", LOOP / 2, 0, -9, -2, -12, 0), move("alpha", LOOP / 40, *(((0, 1), (0.5, 0), (1, 1)) if k == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
    if part != "night" and state in ("clear", "fair", "partly", "cloudy", "hot"):    # a sparrow looks for crumbs
        a, b = at(-1.55, 0.14, 1.72)
        ink = {"b": "#8A5C3A", "k": "#1E1A1C", "y": "#D88A2C", "w": "#F4E4CC", "d": "#4E3426"}
        hop = move("x", LOOP, (0, 0), (0.30, 0), (0.32, 8), (0.62, 8), (0.64, 0), (1, 0))
        peck = [0.06, 0.10, 0.16, 0.20, 0.40, 0.44, 0.50, 0.54, 0.76, 0.80]
        for k, name in enumerate(("sit", "peck")):
            out.append(pixels(SPARROW[name], ink, CELL, 0.5, (0, 0), (round(a) * CELL, round(b) * CELL), (0.5, 1), moves=[hop, move("alpha", LOOP, (0, 1 - k), *[(t, int((i % 2 == 0) == (k == 1))) for i, t in enumerate(peck)], (1, 1 - k), ease="step")]))
    much = {"rain": 1, "sleet": 1, "snow": 1, "showers": 0, "storm": 2}.get(state)
    if state in WETS and state != "storm":                       # it drips from the awning
        for i in range(7):
            a, b = at(-0.80 + 0.80 * i, 1.84, 0.5)
            fall = [(0, 0), (0.55, 0), (0.62, 0.9), (0.98, 0.9), (1, 0)]
            out.append(pixels(["x", "x", "o"], {"x": "#DCECFF", "o": "#8FB8E8"}, CELL, 0.5, (0, 0), (round(a) * CELL, round(b) * CELL), (0, 0), moves=[move("alpha", LOOP / 6, *fall, phase=round(i * 0.37 % 1, 2), ease="step"), move("y", LOOP / 6, (0, 0), (0.62, 0), (0.98, 62), (1, 62), phase=round(i * 0.37 % 1, 2), ease="line")]))
    if much is not None:
        out += falls({"sleet": "sleet", "snow": "snow"}.get(state, "rain"), much, (0, 0, 360, 236), part, depth=0.6, slant=0.10 if state != "storm" else 0.34)
    if state == "fog":
        out += haze(part, ((-8, 0.8), (40, 0.9), (84, 0.75)), 0.5)
    if state == "wind":
        for i in range(10):
            out.append(pixels([".xx", "xx."] if i % 2 else ["xx.", ".xx"], {"x": ("#E27A2C", "#EDB83E", "#C2432A")[i % 3]}, CELL, 0.6, (0, 0), (0, 40 + i * 19), moves=[move("x", LOOP / (3 if i % 2 else 4), -30, 390, phase=round(i * 0.37 % 1, 2), ease="line"), move("y", 3, -9, 9, -9, phase=round(i * 0.21 % 1, 2))]))
    if state == "storm":
        out += flash()
    return out, things


# ---- What happens when somebody taps
MOTH = (["xx...xx", "xxxkxxx", ".xxkxx.", ".xx.xx."], ["..x.x..", "..xkx..", "..xkx..", "...x..."])
SPARROW = {"sit": ["..bbb.....", ".bkbbb....", "ybwwbbb...", "..wwbbdb..", ".wwwbddbb.", ".wwwwbbbdd", "..wwww...d", "...y.y...."], "peck": ["..........", "....bbb...", "...bbdbb..", "..bbddbbb.", ".bkbwbbbdd", "ybwwwww..d", ".y.wwww...", "...y.y...."], "up": ["d....d..", "bd..db..", ".bbbbb..", "bkbbbbdd", "yww.....", "........"], "down": ["........", ".bbb....", "bkbbbbdd", "ywbbbb..", "..dbbd..", "..d..d.."]}
PUFFS = [["..xx..", ".xxxx.", "xxxxxx", ".xxxx."], [".xx.", "xxxx", ".xx."], [".xxx.", "xxxxx", "xxxxx", ".xxx."]]


def answers(state, part, sheet, pic, mask, shoot):
    things, gone, none, idle = {}, np.zeros((H, W), bool), np.zeros((H, W), bool), {}
    snow, storm, hot, wet = state == "snow", state == "storm", state == "hot", state in WETS
    at = lambda *p: touch.spot(EYE, (0, 0, 0), SCALE, STILL, p, W, H)
    fly = lambda rows, ink, x, y, path, s, **m: flies(rows, ink, CELL, round(x) * CELL, round(y) * CELL, [(t, a * CELL, b * CELL) for t, a, b in path], s, **m)
    clip = lambda b: [max(0, round(b[0])), max(0, round(b[1])), round(b[2]), round(b[3])]
    rest = pic, mask, none
    pale = {"day": "#FFFFFF", "dusk": "#FFE8DC", "night": "#D8DCF4"}[part]

    def frame_of(area, soft=None):
        area = max(0, round(area[0])), min(W, round(area[1])), max(0, round(area[2])), min(H, round(area[3]))
        def frame(q):
            p, m, t = touch.within(rest, area, lambda w, h, s: shoot(*cafe(state, part, **q), w, h, s(*STILL), q.get("lamp")))
            if soft:
                j, i = np.mgrid[0:H, 0:W] + 0.5
                k = np.clip(1.25 - 1.25 * np.hypot(i - soft[0], (j - soft[1]) * 0.8) / soft[2], 0, 1)[..., None]
                p = pic + (p - pic) * k * k * (3 - 2 * k)
            return p, m, t
        return frame

    def add(name, say, box_, area, list_, soft=None):
        nonlocal gone
        t, g, _ = touch.thing(say, clip(box_), list_, frame_of(area, soft), rest, sheet, CELL, 0.3)
        g &= ~gone
        gone |= g
        things[name] = dict(t, off=g, over="over street")

    # the waiter
    bx, by, bz = BEAR
    x, y = at(bx, by + 0.85, bz)
    area = (x - 26, x + 26, y - 26, y + 25)
    hey = [(0.09, dict(wave=0.0)), *[(0.15, dict(wave=v)) for v in (0.6, 1.0, 0.45, 1.0, 0.45, 1.0)], (0.09, dict(wave=0.0))]
    bow = [(0.09, dict(nod=0.4)), (0.09, dict(nod=0.8, shut=True)), (0.75, dict(nod=1.0, shut=True)), (0.09, dict(nod=0.8, shut=True)), (0.09, dict(nod=0.4)), (0.15, None)]
    happy = [(0.09, dict(lift=0.4)), (0.12, dict(lift=1.0, shut=True)), (1.3, dict(lift=1.15, shut=True)), (0.12, dict(lift=0.6)), (0.09, dict(lift=0.2))]
    add("waiter", "The waiter", (x - 14, y - 24, 32, 46), area, [Answer("wave", hey, 3), Answer("bow", bow, 3), Answer("heart", happy, 3, True, more=touch.heart((x - 3) * CELL, (y - 26) * CELL, CELL, 0.3))])
    if not hot:                                                  # he blinks now and then
        p, m, _ = frame_of(area)(dict(shut=True))
        d = m & (np.abs(p - pic).max(-1) > 0.05)
        idle["waiter"] = touch.dots(np.where(d, touch.inked(sheet, p, m, 0.02), ""), CELL, 0.3, moves=[move("alpha", LOOP / 3, (0, 0), (0.60, 1), (0.64, 0), (0.70, 1), (0.74, 0), (1, 0), ease="step")])

    # the awning shakes off what lies on it
    if not storm:
        (x0, y0), (x1, y1) = at(-1.0, 2.46, -0.5), at(4.44, 1.78, 0.5)
        sway = lambda b=(0, 0, 0, 0, 0, 0): [(0.11, dict(flap=v, bare=k)) for v, k in zip((0.8, -0.7, 0.9, -0.6, 0.5, -0.3), b)]
        def drops(s):
            out = []
            for i in range(15 if wet or snow else 0):
                a = x0 + 4 + i * (x1 - x0 - 6) / 15
                t0 = 0.12 + 0.05 * (i * 7 % 6)
                if snow:
                    out.append(fly(PUFFS[i % 3], {"x": "#FFFFFF" if i % 2 else {"day": "#DCE8FA", "dusk": "#E4D4EC", "night": "#B4C4EC"}[part]}, a, y1 - 6, [(t0, 0, 0), (t0 + 0.25, (i % 3) - 1, 9), (t0 + 0.55, (i % 3) - 1, 31 + i % 4)], s, ease="line"))
                else:
                    out.append(fly(["x", "x", "o"] if i % 2 else [".x", "xx", "xo"], {"x": "#E4F0FF", "o": "#8FB8E8"}, a, y1 - 3, [(t0, 0, 0), (t0 + 0.42, (i % 3) - 1, 30 + i % 5)], s, ease="line"))
                    out.append(fly(["x.x"], {"x": "#E4F0FF"}, a, y1 + 29 + i % 5, [(t0 + 0.42, 0, 0), (t0 + 0.55, 0, -2)], s))
            return out
        def birds(s):                                            # two sparrows were up there
            out, ink = [], {"b": "#9A6A44", "k": "#1E1A1C", "y": "#E8A03C", "w": "#F4E4CC", "d": "#5E4030"}
            for i in range(2):
                a, b = x0 + 22 + 40 * i, y0 - 5
                path = [(0.05 + 0.15 * i, 0, 0), (0.5 + 0.15 * i, -10, -12), (1.1 + 0.15 * i, -34, -24), (1.9 + 0.1 * i, -78 - 40 * i, -44)]
                out += [fly(SPARROW[k], ink, a, b, path, s, beat=(j, 0.09)) for j, k in enumerate(("up", "down"))]
            return out
        list_ = [Answer("shake", sway((0.2, 0.5, 0.8, 1, 1, 1)) + [(0.7, dict(bare=1.0)), (0.25, dict(bare=0.75)), (0.25, dict(bare=0.5)), (0.25, dict(bare=0.25))], 3, more=drops) if snow else Answer("shake", sway() + [(0.4, None)], 3, more=drops)]
        if not wet and not snow:
            list_.append(Answer("birds", sway()[:4] + [(1.7, None)], 3, True, more=birds))
        add("awning", "The awning", (x0, y0 - 2, x1 - x0, 20), (x0 - 3, x1 + 4, y0 - 4, y1 + 5), list_)
        if state == "wind":                                      # it never hangs still in the wind
            f = frame_of((x0 - 3, x1 + 4, y0 - 4, y1 + 5))
            idle["awning"] = []
            for i, v in enumerate((0.55, -0.4)):
                p, m, _ = f(dict(flap=v))
                d = m & (np.abs(p - pic).max(-1) > 0.05)
                idle["awning"] += touch.dots(np.where(d, touch.inked(sheet, p, m, 0.02), ""), CELL, 0.3, moves=[move("alpha", 1.5, *(((0, 0), (0.25, 1), (0.5, 0), (1, 0)) if i == 0 else ((0, 0), (0.75, 1), (1, 0))), ease="step")])

    # a cat lives upstairs
    x, y = at(UP[0], 3.42, FRONT)
    rise = [(0.12, dict(glow=True))] + [(0.08, dict(peek=v)) for v in (0.3, 0.6, 0.85)]
    look = [*rise, (1.0, dict(peek=1.0)), *rise[::-1]]
    add("window", "The window upstairs", (x - 11, y - 15, 22, 30), (x - 11, x + 11, y - 15, y + 15), [Answer("cat", look, 5), Answer("heart", look, 5, True, more=touch.heart((x - 3) * CELL, (y - 13) * CELL, CELL, 0.5, high=18))])

    # the street lamp
    lit = is_lit(state, part)
    x, y = at(LAMP_AT[0], 3.34, LAMP_AT[1])
    click = [(0.06, dict(lamp=not lit)), (0.08, None), (0.06, dict(lamp=not lit)), (0.10, None), (1.1, dict(lamp=not lit))]
    def moth(s):
        ring = [(0.1 + i * 0.1, round(13 * math.cos(i * 0.75), 1), round(7 * math.sin(i * 0.75) + 1.5 * math.sin(i * 2), 1)) for i in range(24)]
        return [fly(r, {"x": "#FFF4D8" if part != "day" else "#FFB43C", "k": "#5A4038"}, x, y, [(0.05, 34, -22), *ring, (2.65, 30, -26)], s, beat=(k, 0.08)) for k, r in enumerate(MOTH)]
    list_ = [Answer("click", click, 5)]
    if state not in COLD:
        list_.append(Answer("moth", [(2.7, None)], 1, True, more=moth))
    add("lamp", "The street lamp", (x - 11, y - 12, 22, 60), (x - 44, x + 44, y - 40, H), list_, soft=(x, y + 10, 44))

    if snow:                                                     # good day!
        x, y = at(MANNY[0], 0.95, MANNY[1])
        tip = [(0.09, dict(hat=0.08)), (0.4, dict(hat=0.22)), (0.09, dict(hat=0.08)), (0.12, None)]
        hi = [(0.14, dict(wink=v)) for v in (0.5, 1.0, 0.4, 1.0, 0.4, 1.0, 0.5)]
        add("snowbear", "The snow bear", (x - 12, y - 17, 26, 38), (x - 20, x + 19, y - 24, y + 12), [Answer("hat", [*tip, *tip], 2), Answer("wave", hi, 2), Answer("heart", [*hi, (0.6, None)], 2, True, more=touch.heart((x - 3) * CELL, (y - 22) * CELL, CELL, 0.2))])
    elif wet:                                                    # one of the umbrellas cannot wait
        x, y = at(STAND[0], 1.0, STAND[1])
        open_ = [(0.07, dict(twirl=(0.35, 0.0))), (0.07, dict(twirl=(0.7, 0.2)))]
        add("umbrellas", "The umbrellas", (x - 11, y - 9, 22, 32), (x - 18, x + 18, y - 26, y + 22), [Answer("twirl", [*open_, *[(0.10, dict(twirl=(1.0, 0.4 + 0.26 * k))) for k in range(12)], *open_[::-1]], 6)])
    else:                                                        # the table is laid
        x, y = at(TABLE[0], 0.98, TABLE[1] + 0.1)
        cx, cy = at(TABLE[0] - 0.14, 1.12, TABLE[1] + 0.1)
        def clouds_(s):
            return [fly(PUFFS[i % 3], {"x": pale}, cx - 3, cy - 5, [(0.05 + 0.2 * i, 0, 0), (0.45 + 0.2 * i, -3 + 2 * (i % 3), -7), (0.9 + 0.2 * i, 3 - 2 * (i % 3), -15), (1.3 + 0.2 * i, -1, -22)], s, fade=0.9) for i in range(5)]
        def shine(s):
            star = ["..x..", "..x..", "xxxxx", "..x..", "..x.."]
            return [fly(star if i % 2 else ["x.x", ".x.", "x.x"], {"x": "#FFFFFF" if i % 2 else "#FFE27A"}, cx - 9 + (i * 11) % 19, cy - 4 + (i * 5) % 11, [(0.05 + 0.15 * i, 0, 0), (0.45 + 0.15 * i, 0, -3)], s) for i in range(7)]
        def thief(s):
            ink = {"b": "#9A6A44", "k": "#1E1A1C", "y": "#E8A03C", "w": "#F4E4CC", "d": "#5E4030"}
            a, b = x + 9, y - 6
            out = [fly(SPARROW[k], ink, a, b, [(0.05, 62, -44), (0.5, 24, -20), (0.8, 0, 0)], s, beat=(j, 0.08)) for j, k in enumerate(("up", "down"))]
            seen = [("sit", 0.8, 1.05), ("peck", 1.05, 1.2), ("sit", 1.2, 1.35), ("peck", 1.35, 1.5), ("sit", 1.5, 1.75), ("peck", 1.75, 1.9), ("sit", 1.9, 2.1)]
            out += [fly(SPARROW[k], ink, a, b, [(u, 0, 0), (v, 0, 0)], s) for k, u, v in seen]
            return out + [fly(SPARROW[k], ink, a, b, [(2.1, 0, 0), (2.4, 20, -18), (2.8, 66, -50)], s, beat=(j, 0.08)) for j, k in enumerate(("up", "down"))]
        things["table"] = dict(say="The table", box=clip((x - 13, y - 9, 26, 22)), off=[], over="over street", answers=[touch.written(Answer("sparkle" if hot else "steam", [(1.6 if hot else 2.3, None)], 1, more=shine if hot else clouds_), []), touch.written(Answer("sparrow", [(2.85, None)], 1, True, more=thief), [])])
        for a, v in zip(things["table"]["answers"], (0.8, 1.42)):
            a["best"] = v
    return things, gone, idle


run(__file__, draw)
