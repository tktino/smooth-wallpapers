"""Writes live.json: a hero has the evening off. The cape dries on a washing line on the roof, the boots stand by the door, and noodles steam on a crate. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *

NIGHT, SHARP = kit.MOOD != "day", 1 if "--draft" in sys.argv else 3
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)
L = 24
shot = Shot((0.5, 0.80), (0, 2.6, 14), 0, 37, 210, 95)
FLOOR_, WALL, COPE, BRICK_, DOOR, METAL, WOOD, TANK, CAPE, SOCK, SHIRT, BOOT, BOWL, POT, LEAF, BULB, ROPE, SEAT, MASK = range(19)
N = 4                                                            # how many pictures the cloth has


def least(ds):
    out = None
    for d in ds:
        out = d if out is None else np.minimum(out, d)
    return out


def roof(blow):
    """blow: which moment of the wind, 0 to 1."""
    w0 = 2 * math.pi * blow

    def parts(x, y, z):
        yield y + 0.01 * (rough(x * 4, z * 4) - 0.5), FLOOR_
        yield box(x, y - 0.32, z + 3.9, 9.0, 0.32, 0.16, 0.01), WALL
        yield box(x, y - 0.68, z + 3.9, 9.0, 0.05, 0.23, 0.01), COPE
        # the stairs come up here
        u = x - 2.32
        yield box(u, y - 1.15, z + 2.2, 1.0, 1.15, 0.9), BRICK_
        yield box(u, y - 2.34, z + 2.1, 1.14, 0.06, 1.1, 0.01), COPE
        yield box(u + 0.25, y - 0.86, z + 1.29, 0.40, 0.84, 0.04), DOOR
        yield np.minimum(box(u + 0.25, y - 1.92, z + 1.10, 0.10, 0.03, 0.14), np.hypot(np.hypot(u - 0.06, y - 0.82), z + 1.21) - 0.05), METAL
        yield ball(u + 0.25, y - 1.83, z + 1.05, 0.085), BULB
        # the water tank on legs
        r = np.hypot(x + 4.0, z + 3.0)
        yield turned(r, y, [(1.5, 0.95), (3.1, 0.92), (3.12, 1.02), (3.75, 0.05)], False), TANK
        yield np.minimum(np.maximum(np.hypot(np.abs(x + 4.0) - 0.62, np.abs(z + 3.0) - 0.62) - 0.06, np.abs(y - 0.75) - 0.78), box(x + 4.0, y - 1.46, z + 3.0, 1.0, 0.05, 1.0)), METAL
        # two posts, one line, and what hangs on it
        yield np.minimum(np.maximum(np.hypot(np.abs(x + 0.35) - 2.35, z + 0.2) - 0.055, np.abs(y - 1.30) - 1.32), box(np.abs(x + 0.35) - 2.35, y - 2.52, z + 0.2, 0.05, 0.05, 0.36)), WOOD
        line = 2.52 - 0.20 * (1 - ((x + 0.35) / 2.35) ** 2)
        yield np.maximum(np.hypot(y - line, z + 0.2) - 0.016, np.abs(x + 0.35) - 2.35), ROPE
        h = 2.33 - y                                             # below the line
        wave = (0.18 * np.sin(x * 3.2 - w0 + h * 1.3) + 0.12 * np.sin(x * 6.0 - w0 + 1 - h)) * np.clip(h, 0, 1.6) * 0.75 + 0.16 * h * (0.6 + 0.4 * math.sin(w0))
        X = x + 0.62 - 0.05 * h * math.sin(w0)
        yield np.maximum(np.maximum(np.abs(z + 0.2 - wave) - 0.030, np.abs(X) - 0.52 - 0.20 * np.clip(h, 0, 2)), np.maximum(-h, h - 1.42 - 0.05 * np.cos(X * 9))) * 0.55, CAPE
        for a, k in ((-2.05, 0), (-1.68, 1)):                    # socks
            v = 0.10 * np.clip(h, 0, 1) * math.sin(w0 + k + 1)
            sx = x - a - v
            yield np.minimum(box(sx, y - 2.14, z + 0.2 - v, 0.095, 0.26, 0.035, 0.03), box(sx - 0.07, y - 1.92, z + 0.2 - v, 0.17, 0.075, 0.035, 0.03)), SOCK
        v = 0.14 * np.clip(h, 0, 1) * np.sin(w0 + 2 + x * 2)
        sx = x - 0.98 - 0.5 * v
        yield np.minimum(box(sx, y - 1.95, z + 0.2 - v, 0.32, 0.42, 0.03, 0.02), box(np.abs(sx) - 0.40, y - 2.20, z + 0.2 - v, 0.17, 0.13, 0.03, 0.02)) * 0.8, SHIRT
        yield least(box(x - a, y - 2.52 + 0.20 * (1 - ((a + 0.35) / 2.35) ** 2) + 0.03, z + 0.17, 0.022, 0.075, 0.03) for a in (-2.05, -1.68, -1.06, -0.20, 0.74, 1.22)), WOOD
        # boots by the door, a chair, a crate with supper
        bt = None
        for a in (1.05, 1.36):
            e = np.minimum(turned(np.hypot(x - a, z + 0.65), y, [(0.0, 0.10), (0.30, 0.10), (0.52, 0.135), (0.55, 0.13)]), ball(x - a, y - 0.09, z + 0.50, 0.115, 0.10, 0.22))
            bt = e if bt is None else np.minimum(bt, e)
        yield np.maximum(bt, -y), BOOT
        c, q = x + 1.55, z - 1.05                                # a folding chair
        yield least((np.maximum(np.abs(y - 0.46 - 0.10 * q) - 0.03, np.maximum(np.abs(c) - 0.33, np.abs(q) - 0.30)), np.maximum(np.abs(q + 0.36 + 0.28 * (y - 0.9)) - 0.025, np.maximum(np.abs(c) - 0.33, np.abs(y - 0.92) - 0.36)))) * 0.85, SEAT
        A = np.abs(c) - 0.36
        yield least((stick(A, y, q, (0, 0.0, 0.30), (0, 1.30, -0.48), 0.028), stick(A, y, q, (0, 0.0, -0.34), (0, 0.50, 0.34), 0.028))), METAL
        yield least(box(x + 0.35, y - h_, z - 1.2, 0.36, 0.07, 0.30, 0.01) for h_ in (0.10, 0.29, 0.48)), WOOD
        r = np.hypot(x + 0.38, z - 1.2)
        yield np.maximum(turned(r, y, [(0.55, 0.09), (0.60, 0.13), (0.78, 0.23)]), -turned(r, y, [(0.70, 0.16), (0.9, 0.24)])), BOWL
        yield least((stick(x, y, z, (-0.45, 0.70, 1.2), (-0.12, 1.02, 1.05), 0.014), stick(x, y, z, (-0.42, 0.70, 1.25), (-0.06, 0.99, 1.12), 0.014))), ROPE
        # the mask lies next to it
        mx, mz = x + 0.10, z - 1.38
        yield np.maximum(np.maximum(np.hypot((np.abs(mx) - 0.075) / 1.15, mz * 1.0) - 0.075, np.abs(y - 0.57) - 0.02), 0.038 - np.hypot(np.abs(mx) - 0.08, mz)), MASK
        for a, c_, k in ((3.15, 0.9, 0.9), (4.0, 0.2, 1.25), (-3.0, 0.2, 1.1), (4.9, 0.8, 1.2), (-5.2, 0.9, 1.2)):
            yield turned(np.hypot(x - a, z - c_), y, [(0.0, 0.18 * k), (0.32 * k, 0.25 * k), (0.36 * k, 0.27 * k)], False), POT
            yield (ball(x - a, y - 0.62 * k, z - c_, 0.33 * k, 0.36 * k, 0.33 * k) + 0.20 * (rough(x * 6 + a, y * 6, z * 6, 2) - 0.5)) * 0.6, LEAF
        s = 2.75 - 0.32 * np.abs(np.sin(x * 0.72 + 0.4))          # small lamps on a wire
        k = np.round(x / 0.52)
        yield np.hypot(np.hypot(x - k * 0.52, y - s + 0.05), z + 1.05) - 0.062, BULB
    return parts


def surface(p, n, m):
    x, y, z = p.T
    cols = ["#7C7686", "#A8685A", "#C8BCB4", "#A85E50", "#3E7A8A", "#4A4E60", "#A8744A", "#8A5E42", "#7A4AC8", "#F4C84A", "#F2EEE6", "#F0A030", "#3E8AC0", "#C0684A", "#4E9A4E", "#FFD88A", "#E8DCC8", "#3E9A8C", "#F0A030"]
    base = np.stack([rgb(c) for c in cols])[m].copy()
    emit = np.zeros_like(base)
    put = lambda on, c: np.where(on[:, None], rgb(c), base)
    f = m == FLOOR_
    seam = (np.modf(np.abs(x / 1.3 + 30))[0] < 0.03) | (np.modf(np.abs(z / 1.3 + 30))[0] < 0.03)
    base = np.where(f[:, None], base * (0.78 + 0.34 * rough(x * 5, z * 5))[:, None] * np.where(seam, 0.7, 1)[:, None], base)
    b = (m == WALL) | (m == BRICK_)
    row = np.floor(y / 0.105)
    side = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), z, x)
    gap = (np.modf(np.abs(y / 0.105))[0] < 0.17) | (np.modf(np.abs(side / 0.27 + 0.5 * (row % 2) + 40))[0] < 0.08)
    base = np.where(b[:, None], np.where(gap[:, None], base * 0.62, base * (0.78 + 0.36 * chance(np.floor(side / 0.27 + 0.5 * (row % 2) + 40), row))[:, None]), base)
    d = m == DOOR
    u = x - 2.07
    base = np.where((d & (np.abs(np.maximum(np.abs(u) - 0.27, np.abs(np.abs(y - 0.86) - 0.38) - 0.27)) < 0.025))[:, None], base * 0.6, base)
    t = m == TANK
    a = np.arctan2(x + 4.0, z + 3.0)
    base = np.where((t & (y < 3.1))[:, None], base * (0.75 + 0.35 * chance(np.floor(a * 7)))[:, None] * np.where(np.abs(np.modf(np.abs(y / 0.42))[0] - 0.5) < 0.05, 0.5, 1)[:, None], base)
    w = (m == WOOD) | (m == LEAF)
    base = np.where(w[:, None], base * (0.66 + 0.6 * rough(x * 8, y * 8, z * 8))[:, None], base)
    c = m == CAPE                                                # the sign on the cape: a sun behind a hill, nobody's but ours
    X, Y = x + 0.62, y - 1.62
    disc_ = c & (np.hypot(X, Y) < 0.30)
    base = np.where((c & (n[:, 2] < -0.2))[:, None], rgb("#F0A030"), base)
    base = put(c & (np.hypot(X, Y) < 0.34), "#F4C84A")
    base = put(disc_, "#4A2C8A")
    ray = disc_ & (Y > -0.08) & (np.modf(np.abs(np.arctan2(X, Y + 0.08) * 2.6 + 20.25))[0] < 0.5) & (np.hypot(X, Y + 0.08) > 0.17)
    base = put(ray | disc_ & (Y > -0.08) & (np.hypot(X, Y + 0.08) < 0.13), "#F4C84A")
    base = put(c & (np.abs(y - 0.98) < 0.028), "#F4C84A")
    s = (m == SOCK) & ((np.abs(y - 2.30) < 0.05) | (np.modf(np.abs(y / 0.12))[0] < 0.4) & (y > 2.0))
    base = put(s, "#7A4AC8")
    sh = (m == SHIRT) & (np.modf(np.abs(y / 0.15 + 0.2))[0] < 0.42)
    base = put(sh, "#D8584E")
    base = put((m == BOOT) & (y > 0.47), "#7A4AC8")
    base = put((m == BOOT) & (y < 0.04), "#4A3040")
    bw = (m == BOWL) & (np.abs(y - 0.71) < 0.025)
    base = put(bw, "#FFFFFF")
    r = np.hypot(x + 0.38, z - 1.2)
    nd = (m == BOWL) & (r < 0.17) & (y > 0.66)
    base = np.where(nd[:, None], np.where((np.modf(np.abs(r * 22 + np.arctan2(z - 1.2, x + 0.38)))[0] < 0.5)[:, None], rgb("#F8D880"), rgb("#D8963A")), base)
    st = (m == SEAT) & (np.modf(np.abs(x / 0.16 + 20))[0] < 0.5)
    base = put(st, "#F4EEDC")
    if not NIGHT:
        base = base * 0.66                                       # the sun is strong up here
    emit = np.where((m == BULB)[:, None], rgb("#FFD890") * (1.35 if NIGHT else 0.0), emit)
    return dict(base=base, emit=emit, thin=(c | (m == SHIRT) | (m == SOCK) | (m == LEAF)) * 0.45, gloss=(m == BOOT) * 0.5 + (m == BOWL) * 0.6)


LAMPS_ = [((2.07, 1.7, -0.7), "#FFB860", 1.4), ((-1.6, 2.5, -0.6), "#FFC878", 1.0), ((0.2, 2.5, 0.6), "#FFC878", 1.1), ((3.4, 2.4, -0.5), "#FFC878", 0.9)]
BOXES = [((-8.5, -0.03, -4.3), (8.5, 3.9, 1.8)), ((-9, -0.03, 1.7), (9, 0.8, 7.5))]
scene_ = lambda k: Scene(roof(k), surface, BOXES, fade([(0, "#E08A78"), (0.35, "#6A4A98"), (1, "#1C2058")]), sun=(-0.45, 0.62, 0.64), warm="#C0B4F0", bright=0.62, cool="#6464C0", dim=0.60, lamps=LAMPS_, airy=(BULB, ROPE))


def back(o, d):                                                  # the town below: it can wait until tomorrow
    x, y, ok = far_away(d)
    out = []
    for k, (w, low, high, c) in enumerate(((5.2, 5, 15, "#6A4A8A"), (6.4, 1, 11, "#4A3A78"), (8.0, -3, 8, "#2E2A5E"))):
        i = np.floor(x / w + k * 0.37)
        f = (x / w + k * 0.37 - i) * w
        top = low + high * chance(i, k, 2.0)
        step_ = (np.abs(f - w / 2) < w * 0.28) * 1.6 * (chance(i, k) > 0.5)
        on = ok & (y < top + step_) & (f > 0.12 * w * (chance(i, k, 7.0) > 0.5))
        win = (np.modf(f / 1.05)[0] > 0.42) & (np.modf(np.abs(y + 40) / 1.5)[0] > 0.48) & (y < top - 0.8)
        lit = win & (chance(np.floor(f / 1.05), np.floor((y + 40) / 1.5), i + k) < 0.40)
        col = far(c) * (0.9 + 0.2 * rough(x * 0.3, y * 0.3 + k))[:, None]
        out.append((np.where(lit[:, None], rgb("#FFC870") * 0.95 if NIGHT else far("#B4CCDC"), np.where(win[:, None], col * 0.72, col)), on))
    return layer(out)


from concurrent.futures import ProcessPoolExecutor


def one(k):
    if k < 0:
        return shot.take(scene_(0), back, SHARP)[:2]
    p, a, _ = Shot(shot.at, shot.eye, 0, 37, 110, 0, 220).take(scene_(k / N), back, SHARP)
    return p, a


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        (pic, cover), *cloth = pool.map(one, [-1, *range(1, N)])
    mask = cover > 0.5
    x0, y0 = (486 - 220) // 2, 210 - 110                         # where the cloth pictures lie in the large one
    frames = []
    for p, a in cloth:
        q, m = pic.copy(), np.zeros(mask.shape, bool)
        q[y0:y0 + 110, x0:x0 + 220] = p
        m[y0:y0 + 110, x0:x0 + 220] = (np.abs(p - pic[y0:y0 + 110, x0:x0 + 220]).max(-1) > 0.03) & (a > 0.5)
        frames.append((q, m))
    sheet = Sheet([(pic, mask), *frames], 88)
    C = shot.cell
    layers = [*(stars(90, 12, 0.36) if NIGHT else []), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
    for k, (p, m) in enumerate(frames, 1):
        layers += shot.cut(sheet, sheet.rows(p, m), 0.42, moves=[move("alpha", 3, (0, 0), (k / N, 1), *([((k + 1) / N, 0)] if k + 1 < N else []), (1, 0 if k + 1 < N else 1), ease="step")])
    a, b = shot.spot(-0.38, 0.84, 1.2)
    layers += [pixels(["..xx..", ".xxxx.", "xxxxxx", ".xxxx."], {"x": "#FFF4E8"}, C * 0.8, 0.5, shot.at, (round(a - 5 + 5 * (q % 3), 1), round(b, 1)), moves=[move("y", 6, 0, -34, phase=q / 5, ease="line"), move("x", 6, -3, 4, -3, phase=q / 5), move("alpha", 6, (0, 0), (0.12, 0.65), (0.6, 0.35), (1, 0), phase=q / 5)]) for q in range(5)]
    if NIGHT:
        layers += halo(shot.at, [(*shot.spot(2.07, 1.83, -1.0), 80)], "#FFB860", 0.26, every=6, levels=4)
        layers += halo(shot.at, [(*shot.spot(i * 1.04, 2.45, -1.0), 38) for i in range(-4, 5)], "#FFD080", 0.16, every=8, levels=3)
    CAT = ["o......o....", "oo....oo....", "oooooooo....", "oyooooyo....", "oooppooo....", ".oooooo.....", "..oooooooo..", "..ooooooooo.", "..ooooooooo.", "..oo.oo.ooo."]
    a, b = shot.spot(0.62, 0.0, 1.55)                    # somebody hopes for noodles
    ink = {"o": "#2A2438" if NIGHT else "#F0A050", "y": "#FFE070" if NIGHT else "#3A2A20", "p": "#F09AA8"}
    kit.OWN.update(ink.values())
    layers.append(pixels(CAT, ink, C, 0.55, shot.at, (round(a, 1), round(b + 2, 1)), (0.5, 1)))
    layers.append(pixels(["oo....oo"], {"o": ink["o"]}, C, 0.56, shot.at, (round(a - 6 * C, 1), round(b + 2 - 7 * C, 1)), (0, 0), moves=[move("alpha", 6, (0, 0), (0.45, 1), (0.48, 0), (0.55, 1), (0.58, 0), (1, 0), ease="step")]))
    for k, tail in enumerate((["...oo", "..oo.", ".oo..", "oo..."], ["..oo.", "...oo", "..oo.", "oo..."])):
        layers.append(pixels(tail, {"o": ink["o"]}, C, 0.54, shot.at, (round(a + 4 * C, 1), round(b + 2 - 1 * C, 1)), (0, 1), moves=[move("alpha", 2, *(((0, 1), (0.5, 0), (1, 1)) if k == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
    write(__file__, layers + [shot.under("#4A3E54" if NIGHT else "#A8685A")], ["#10123E", "#2A2668", "#6A4690", "#E08A78"], [0, 0.34, 0.58, 0.80], L, still=2)
