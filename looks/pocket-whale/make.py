"""A whale that flies, with a lighthouse on its back, on the four tones of a small old screen."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from looks import *

G = 2                                                            # one dot of the screen is this many pixels
SW, SH = W // G, H // G
TONES = {"day": ("#1F3B2E", "#4F7F4E", "#9CBF6A", "#DDEBB0"), "dusk": ("#3A1E38", "#8E4560", "#E08A62", "#FFE0A6"), "night": ("#0E1638", "#2E4482", "#6E90C8", "#D6E8FA")}
SKIN, BELLY, EYE_, ROCK, GRASS, TOWER, CAP, LAMP_, HOUSE_, PINE, SCARF_, GLASS = range(12)
BIG = np.tile(BAYER, (SH // 4 + 1, SW // 4 + 1))[:SH, :SW]


def lcd(v, k=0.95):
    """A light, 0 to 1, as one of four tones: 0 dark to 3 light."""
    return np.clip(np.floor(v * 4 + (BIG - 0.5) * k), 0, 3).astype(int)


def draw(state, part):
    n = CLOUDS[state]
    snow, ice = state in ("snow",), state == "frost"
    tilt = {"wind": 9, "storm": -7}.get(state, 0)
    shut = state in ("storm", "fog") or part == "night" and state in ("clear", "fair", "partly", "cloudy", "frost")

    def parts(x, y, z):
        x, y = spin(x, y, tilt)
        d = ball(x + 0.55, y, z, 2.35, 1.12, 1.15)
        d = melt(d, stick(x, y, z, (1.2, 0.05, 0), (3.1, 0.72, 0), 0.62, 0.20), 0.5)
        fl = np.maximum(ball(x - 3.45, y - 1.02 - 0.18 * np.abs(z), np.abs(z) - 0.48, 0.42, 0.13, 0.62), -9)
        d = melt(d, fl, 0.14)
        fin = ball(*(lambda a, b: (a, b, np.abs(z) - 1.15))(*spin(x + 0.75, y + 0.72, 32)), 0.62, 0.13, 0.36)
        d = np.minimum(d, fin)
        mouth = np.maximum(np.abs(y + 0.18 - 0.10 * (x + 1.7) ** 2) - 0.035, np.maximum(x + 1.15, 0.2 - z))
        yield np.maximum(d, -mouth), SKIN
        yield ball(x + 1.75, y - 0.18, z - 0.90, 0.15 if not shut else 0.01), EYE_
        # the island
        yield np.maximum(ball(x + 0.45, y - 0.86, z, 1.45, 0.42, 0.85), 0.72 - y) + 0.10 * (rough(x * 3, y * 3, z * 3) - 0.5), GRASS
        r = np.hypot(x + 0.95, z)
        yield turned(r, y, [(1.1, 0.34), (2.55, 0.23)], False), TOWER
        yield np.maximum(r - 0.33, np.abs(y - 2.58) - 0.045), CAP
        yield np.maximum(r - 0.17, np.abs(y - 2.76) - 0.16), LAMP_
        yield turned(r, y, [(2.92, 0.30), (3.25, 0.02)], False), CAP
        yield box(x - 0.10, y - 1.42, z - 0.10, 0.34, 0.27, 0.30, 0.02), HOUSE_
        yield np.maximum(np.maximum(np.abs(x - 0.10) * 0.8 + (y - 1.98) * 0.75, 1.62 - y), np.abs(z - 0.10) - 0.38) * 0.8, CAP
        for a, b, h in ((0.72, -0.1, 0.95), (-0.28, -0.42, 1.0), (-1.55, 0.05, 0.62)):
            r2 = np.hypot(x - a, z - b)
            t = np.modf(np.abs((y - 1.05) / (h / 3)))[0]
            yield np.maximum(r2 - 0.30 * h * (1 - 0.55 * t) * np.clip((1.30 + h - y) / h, 0, 1), np.maximum(1.18 - y, y - 1.25 - h)) * 0.6, PINE
        if snow or ice or state == "sleet":                      # a scarf, for a neck that is hard to find
            yield np.abs(np.hypot(y / 1.10, z / 1.13) - 1.0 + 0.10 * (x + 1.0) ** 2) - 0.085 + 9.0 * (np.abs(x + 0.98) > 0.17), SCARF_
            yield box(x + 0.98, y + 0.95, z - 0.98, 0.15, 0.42, 0.05, 0.03), SCARF_
        if state == "hot":
            yield np.maximum(np.hypot(x + 1.78, y - 0.20) - 0.30, np.abs(z - 0.98) - 0.10), GLASS
            yield box(x + 1.35, y - 0.26, z - 1.02, 0.42, 0.035, 0.04), GLASS

    def surface(p, nn, m):
        X, Y, z = p.T
        x, y = spin(X, Y, tilt)
        tone = np.array([0.42, 0.95, 0.02, 0.5, 0.30, 0.95, 0.16, 1.6, 0.85, 0.16, 0.20, 0.01], F)[m]
        k = m == SKIN
        low = y < -0.22 - 0.10 * (x + 0.5)
        tone = np.where(k & low & (x < 1.4), np.where(np.modf(np.abs((y + 5) * 6.5 + 0.12 * x))[0] < 0.25, 0.45, 1.0), tone)
        tone = np.where(k & shut & (np.abs(np.hypot(x + 1.75, y - 0.24) - 0.16) < 0.045) & (y < 0.22) & (z > 0), 0.02, tone)
        tone = np.where(k & (np.hypot(x + 1.45, y + 0.02) < 0.12) & (z > 0), 0.72, tone)
        tone = np.where((m == TOWER) & (np.modf(np.abs(y * 2.1))[0] < 0.5), 0.12, tone)
        tone = np.where((m == HOUSE_) & (np.abs(x - 0.10) < 0.11) & (np.abs(y - 1.42) < 0.12), 0.02 if part == "day" and n < 3 else 1.8, tone)
        tone = np.where((snow | ice) & (nn[:, 1] > (0.45 if snow else 0.72)) & (m != LAMP_) & (m != EYE_), 1.25, tone)
        return dict(base=np.repeat(tone[:, None], 3, 1).astype(F), gloss=k * 0.25 + (m == GLASS) * 0.9)
    k = {"day": 1.0, "dusk": 0.86, "night": 0.80}[part] * (1 if n < 3 else 0.88 if n == 3 else 0.74)
    scene = Scene(parts, surface, [((-3.6, -2.2, -2.0), (4.6, 4.0, 2.0))], fade([(0, "#FFFFFF"), (1, "#FFFFFF")]), sun=(0.45 if part == "dusk" else -0.4, 0.75, 0.55), warm="#FFFFFF", bright=1.15 * k, cool="#FFFFFF", dim=0.50 * k)
    p, a, _ = scene.picture(SW, SH, (0, 0.8, 14), (0, 0.55, 0), 11.6, (0.50, 0.56), 4)
    whale, on = lcd(p.mean(-1) ** 1.25 * 1.08, 0.6), a > 0.5
    # a dark line around it, as on every small screen
    q = np.pad(on, 1)
    line = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~on
    whale[line], on = 0 if part != "night" else 2, on | line

    y, x = np.mgrid[0:SH, 0:SW] + 0.5
    v = np.clip({"day": 0.80, "dusk": 0.62, "night": 0.10}[part] + y / SH * {"day": 0.25, "dusk": 0.40, "night": 0.40}[part] - (0 if n < 3 else 0.14 if n == 3 else 0.32), 0.02, 1)
    if part == "night":
        v = np.clip(0.08 + 0.36 * y / SH - (0.05 if n >= 3 else 0), 0, 1)
    if state == "hot" and part != "night":
        v = np.clip(1.0 - 0.35 * np.abs(np.sin(np.arctan2(y - 13, x - 83) * 9)) * (np.hypot(x - 83, y - 13) > 14), 0, 1)
    sky = lcd(v)
    if n < 3:
        r = np.hypot(x - 83, y - 13 - (5 if part == "dusk" else 0))
        if part == "night":
            for i in range(26):
                sky[int(SH * 0.8 * chance(i, 2.0)), int(SW * chance(i, 1.0))] = 3 if i % 3 else 2
            moon = (r < 7) & (np.hypot(x - 79.5, y - 11) > 6)
            sky[(r < 11) & (BIG > 0.6)] = 1
            sky[moon] = 3
        else:
            sky[r < 9.5] = 3
            sky[np.abs(r - 9.5) < 0.6] = 0 if part == "day" else 1
            ray = (r > 11.5) & (r < 14.5) & (np.abs(np.modf(np.arctan2(y - 13 - (5 if part == "dusk" else 0), x - 83) / 6.283 * 12 + 24)[0] - 0.5) < 0.13)
            sky[ray] = 0 if part == "day" else 3
    if state == "showers" and part != "night":
        r = np.hypot(x - 40, y - 78)
        for i in range(6):
            sky[(r < 66 - i * 1.6) & (r >= 64.4 - i * 1.6)] = (0, 2, 3, 1, 3, 0)[i]

    def sea(top, tone, seed, amp):                               # clouds below: the whale is high up
        e = top - amp * np.abs(np.sin(x * 2 * math.pi / SW * (3 + seed) + seed)) - 1.5 * np.abs(np.sin(x * 2 * math.pi / SW * (8 + seed)))
        m = y > e
        c = np.full((SH, SW), tone)
        c[(y < e + 1.2)] = 0 if part == "day" else 3
        c[(y > e + 4) & (BIG > 0.6)] = max(0, tone - 1)
        return c, m
    pal = [rgb8(c) for c in TONES[part]]
    big = lambda t: np.repeat(np.repeat(np.array(pal)[t], G, 0), G, 1)
    wide = lambda m: np.repeat(np.repeat(m, G, 0), G, 1)
    signs = "abcd"
    colors = {signs[i]: c for i, c in enumerate(TONES[part])}

    def dots(t, m, depth, off=(0, 0), around=0, **more):
        """Tones as sprites of whole dots. around: how many dots are added left and right."""
        rows = ["".join(signs[a] if b else "." for a, b in zip(r, s)) for r, s in zip(t, m)]
        if around:
            rows = [r[-around:] + r + r[:around] for r in rows]
        ys = [i for i, r in enumerate(rows) if set(r) != {"."}]
        if not ys:
            return []
        rows = rows[ys[0]:ys[-1] + 1]
        return [pixels(rows, {k: v for k, v in colors.items() if k in set("".join(rows))}, CELL * G, depth, (0, 0), (off[0] - around * CELL * G, off[1] + ys[0] * CELL * G), (0, 0), **more)]
    U = CELL * G
    step_ = lambda every, far, p=0.0: move("x", every, *[(i / 8, round(U * round(far * math.sin(i / 8 * 2 * math.pi)), 3)) for i in range(9)], ease="step", phase=p)
    out = dots(sky, np.ones((SH, SW), bool), 0.02)

    def cloud(cx, cy, k, tone):
        m = (np.hypot(x - cx, (y - cy) * 1.15) < 6 * k) | (np.hypot(x - cx - 7 * k, y - cy - 1.5 * k) < 4.4 * k) | (np.hypot(x - cx + 7 * k, y - cy - 1.5 * k) < 4.2 * k)
        m &= y < cy + 4 * k
        g = np.pad(m, 1)
        edge = m & ~(g[:-2, 1:-1] & g[2:, 1:-1] & g[1:-1, :-2] & g[1:-1, 2:])
        t = np.full((SH, SW), tone)
        t[m & (y > cy + 1.2 * k) & (BIG > 0.45)] = max(0, tone - 1)
        t[edge] = 0 if part != "night" else 2
        return t, m
    high = {0: (), 1: ((22, 13, 0.8, 3),), 2: ((20, 12, 1.0, 3), (55, 8, 0.7, 3)), 3: ((14, 9, 1.4, 2), (44, 6, 1.5, 2), (78, 8, 1.6, 2), (102, 10, 1.1, 2)), 4: ((12, 9, 1.7, 1), (40, 7, 1.8, 1), (70, 8, 1.8, 1), (98, 9, 1.6, 1))}[n]
    for i, q in enumerate(high):
        tone = q[3] if part != "night" else max(0, q[3] - 2)
        out += dots(*cloud(*q[:3], tone), 0.06, moves=[step_(LOOP, 3, 0.2 * i)])
    if state == "storm":
        g = np.zeros((SH, SW), int) + 3
        im = Image.new("L", (SW, SH))
        ImageDraw.Draw(im).polygon([(88, 16), (80, 30), (85, 30), (78, 46), (94, 26), (88, 26), (94, 16)], fill=255)
        z = np.array(im) > 0
        out += dots(g, z, 0.1, moves=[move("alpha", LOOP, (0, 0), (0.25, 1), (0.31, 0), (0.70, 1), (0.75, 0), (1, 0), ease="step")])
    for i, (top, tone, amp) in enumerate(((58, 2 if part != "night" else 1, 5), (64, 3 if part != "night" else 2, 4))):
        if n >= 3:
            tone = max(0, tone - 1)
        c, m = sea(top, tone, i, amp)
        out += dots(c, m, 0.12 + 0.02 * i, around=9, moves=[step_(LOOP, 7 if i else -4)])
    bob = move("y", 6, *[(i / 8, round(U * round(1.7 * math.sin(i / 8 * 2 * math.pi)), 3)) for i in range(9)], ease="step")
    if state in ("fog", "storm") or part == "night":             # the light goes around
        lx, ly = (-0.95, 2.76)
        c_, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        lx, ly = lx * c_ - ly * s_, lx * s_ + ly * c_
        bx, by = SW / 2 + lx * 11.6, SH * 0.56 - (ly - 0.55) * 11.6
        for i, way in enumerate((-1, 1)):
            m = ((x - bx) * way > 2) & (np.abs(y - by) < 1.0 + 0.16 * np.abs(x - bx)) & ((BIG > 0.5) | (np.abs(x - bx) < 12))
            out += dots(np.full((SH, SW), 3), m, 0.2, moves=[bob, move("alpha", 6, (0, 0), (0.1 + 0.5 * i, 1), (0.35 + 0.5 * i, 0), (1, 0), ease="step")])
    out += dots(whale, on, 0.4, moves=[bob])
    if state in ("clear", "hot", "fair", "partly") and part != "night":   # it blows, and is pleased with it
        hx, hy = SW / 2 - 1.95 * 11.6, SH * 0.56 - 0.55 * 11.6
        for i in range(3):
            m = np.zeros((SH, SW), bool)
            for s in range(-3, 4):
                a, b = hx + s * (1 + i) * 0.9, hy - 5 - i * 2.2 + abs(s) * (0.4 + 0.5 * i)
                m |= (np.floor(x) == math.floor(a)) & (np.floor(y) == math.floor(b))
            m |= (np.abs(x - hx) < 0.6) & (y < hy) & (y > hy - 5 - i)
            out += dots(np.zeros((SH, SW), int) if part == "day" else np.full((SH, SW), 3), m, 0.42, moves=[bob, move("alpha", 3, (0, 0), (0.15 + 0.15 * i, 1), (0.30 + 0.15 * i, 0), (1, 0), ease="step")])
    if part == "night" and shut and n < 4:
        for i in range(2):
            m = np.zeros((SH, SW), bool)
            for j, r in enumerate(("111", "001", "010", "100", "111")):
                for h, c in enumerate(r):
                    if c == "1":
                        m[22 - 7 * i + j, 14 - 4 * i + h] = True
            out += dots(np.full((SH, SW), 3), m, 0.45, moves=[move("alpha", 4, (0, 0), (0.2 + 0.25 * i, 1), (0.9, 0), (1, 0), ease="step")])
    kind = {"rain": "rain", "showers": "rain", "storm": "rain", "sleet": "sleet", "snow": "snow"}.get(state)
    if kind:
        many = {"showers": 14, "storm": 34}.get(state, 24)
        for i in range(many):
            ice_ = kind == "snow" or kind == "sleet" and i % 2
            rows = ([".c.", "ccc", ".c."] if i % 3 == 0 else ["cc", "cc"]) if ice_ else [".c", ".c", "c.", "c."]
            tone = TONES[part][0 if part == "day" and not ice_ else 3]
            every = LOOP / ((1 if i % 4 else 2) if ice_ else 9 + 3 * (i % 2))
            if ice_:
                out.append(pixels(rows, {"c": tone}, U, 0.6, (0, 0), (round((i + 0.5) / many * 360, 1), 0), moves=[move("y", every, -10, 250, phase=round(i * 0.618 % 1, 3), ease="line"), move("x", every, -8, 8, -8, phase=round(i * 0.37 % 1, 2))]))
            else:
                out.append(pixels(rows, {"c": tone}, U, 0.6, (0, 0), (round((i + 0.5) / many * 400, 1), 0), moves=[move("y", every, -16, 256, phase=round(i * 0.618 % 1, 3), ease="line"), move("x", every, 22, -22, phase=round(i * 0.618 % 1, 3), ease="line")]))
    if state == "fog":
        for i, y0 in enumerate((14, 30, 44, 56)):
            m = (np.abs(y - y0 - 3 * np.sin(x * 2 * math.pi / SW * 2 + i)) < 5.5) & (BIG > 0.40)
            out += dots(np.full((SH, SW), 3 if part != "night" else 2), m, 0.6, around=9, moves=[step_(LOOP, 8 if i % 2 else -8)])
    if state == "wind":
        for i in range(7):
            out.append(pixels(["c" * (12 + 5 * (i % 3))], {"c": TONES[part][0 if part == "day" else 3]}, U, 0.6, (0, 0), (0, 14 + i * 32), moves=[move("x", LOOP / (6 + i % 3 * 2 - (i % 3 == 1) * 0), -130, 440, phase=round(i * 0.37 % 1, 2), ease="line")]))
    if state == "storm":
        out += flash(TONES[part][3])
    return out


run(__file__, draw)
