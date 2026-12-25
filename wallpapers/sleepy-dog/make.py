"""Writes live.json: A young dog asleep on its cushion in the warm spot of the room; it dreams of a bone, and an ear moves. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from cats import Stage, home
L = 24
shot = Shot((0.5, 0.80), (0, 3.4, 13), 0, 42, 222, 92)
FLOOR, WALL, RUG, BED, INNER, FURN, BALLM, BOWL, BONE, SKIRT, PLANT, POT, LAMPM, SHADE = range(14)
HX, HY, HZ = -0.55, 0.92, 1.05                                   # the head


def dog(x, y, z, s):
    b = 0.05 * s.get("breath", 0)
    d = ball(x - 0.72, y - 0.78, z + 0.10, 1.18, 0.62 + b, 0.80)
    d = melt(d, ball(x - 1.38, y - 0.72, z - 0.22, 0.60, 0.56 + b * 0.6, 0.62), 0.14)      # haunch
    d = melt(d, ball(x + 0.18, y - 0.82, z - 0.22, 0.66, 0.54 + b, 0.62), 0.16)             # shoulder
    d = np.minimum(d, melt(stick(x, y, z, (1.55, 0.42, 0.72), (0.86, 0.36, 1.12), 0.17, 0.13), ball(x - 0.80, y - 0.36, z - 1.14, 0.20, 0.13, 0.16), 0.05))
    d = np.minimum(d, melt(stick(x, y, z, (0.18, 0.55, 0.62), (-0.10, 0.38, 1.62), 0.18, 0.14), ball(x + 0.14, y - 0.37, z - 1.68, 0.20, 0.14, 0.22), 0.05))
    d = np.minimum(d, melt(stick(x, y, z, (-0.42, 0.55, 0.55), (-1.12, 0.38, 1.42), 0.18, 0.14), ball(x + 1.18, y - 0.37, z - 1.48, 0.20, 0.14, 0.21), 0.05))
    w = s.get("wag", 0)
    d = np.minimum(d, melt(stick(x, y, z, (1.72, 0.52, 0.10), (2.12, 0.42, 0.62), 0.15, 0.13), stick(x, y, z, (2.12, 0.42, 0.62), (1.92, 0.42 + 0.34 * w, 1.12), 0.13, 0.06), 0.04))
    # the head rests on the paws, turned a little
    X, Y, Z = x - HX, y - HY, z - HZ
    X, Z = spin(X, Z, 16)
    X, Y = spin(X, Y, 7)
    h = ball(X, Y - 0.10, Z, 0.50, 0.43, 0.46)
    h = melt(h, ball(X, Y + 0.13, Z - 0.42, 0.27, 0.215, 0.36), 0.12)
    h = melt(h, ball(np.abs(X) - 0.15, Y + 0.17, Z - 0.52, 0.16, 0.15, 0.22), 0.06)
    e = s.get("ear", 0)
    el = melt(ball(X + 0.50, Y + 0.08, Z - 0.02, 0.145, 0.36, 0.24), ball(X + 0.42, Y - 0.22, Z + 0.02, 0.17, 0.16, 0.20), 0.08)
    er = melt(ball(X - 0.50 - 0.16 * e, Y + 0.08 - 0.30 * e, Z - 0.02, 0.145 + 0.14 * e, 0.36 - 0.12 * e, 0.24), ball(X - 0.42, Y - 0.22, Z + 0.02, 0.17, 0.16, 0.20), 0.08)
    ear = np.minimum(el, er)
    nose = ball(X, Y + 0.045, Z - 0.77, 0.105, 0.080, 0.075)
    return d, h, ear, nose, (X, Y, Z)


def cast(s):
    return []


def build(s):
    def parts(x, y, z):
        d, h, ear, nose, _ = dog(x, y, z, s)
        fur = 0.05 * (rough(x * 9, y * 6, z * 9, 3) - 0.5)
        yield (np.minimum(d, h) + fur) * 0.8, 80
        yield (ear + fur) * 0.8, 81
        yield nose, 82
        if s.get("alone"):
            return
        yield y, FLOOR
        yield z + 2.6, WALL
        yield np.maximum(np.maximum(-z - 2.52, z + 2.46), y - 0.32), SKIRT
        rr = np.hypot((x - 0.35) / 1.30, z - 0.55)
        yield np.maximum(rr - 2.75, np.abs(y - 0.02) - 0.03), RUG
        k = np.hypot((x - 0.35) / 1.28, (z - 0.45))
        ring = np.hypot((k - 1.72) * 1.05, (y - 0.30) * 1.05) - 0.27 + 0.10 * np.clip(z - 1.2, 0, 1)
        yield ring * 0.8, BED
        yield np.maximum(k - 1.72, np.abs(y - 0.15) - 0.13) * 0.8, INNER
        # a low cupboard, a lamp, a plant, toys
        yield np.minimum(box(x + 2.9, y - 0.62, z + 2.0, 0.95, 0.52, 0.42, 0.02), box(x + 2.9, y - 1.17, z + 2.0, 1.02, 0.045, 0.47, 0.01)), FURN
        r = np.hypot(x + 2.75, z + 1.95)
        yield np.maximum(r - np.interp(y, [1.2, 1.26, 1.34, 1.9], [0.25, 0.24, 0.05, 0.04]), np.abs(y - 1.6) - 0.42) * 0.8, LAMPM
        yield np.maximum(np.abs(r - np.interp(y, [1.85, 2.55], [0.50, 0.30])) - 0.02, np.abs(y - 2.20) - 0.35) * 0.8, SHADE
        q = np.hypot(x - 2.95, z + 1.8)
        yield np.maximum(q - np.interp(y, [0, 0.75], [0.36, 0.50]), np.abs(y - 0.38) - 0.38) * 0.8, POT
        lv = None
        for i in range(10):
            a = i * 2.4
            e = (2.95 + 0.75 * math.cos(a), 1.7 + 0.9 * ((i * 0.618) % 1), -1.75 + 0.45 * math.sin(a))
            v = np.minimum(stick(x, y, z, (2.95, 0.7, -1.8), e, 0.028, 0.018), ball(x - e[0], y - e[1], z - e[2], 0.27, 0.32, 0.12))
            lv = v if lv is None else np.minimum(lv, v)
        yield lv, PLANT
        yield ball(x + 2.05, y - 0.27, z - 2.75, 0.27), BALLM
        q = np.hypot(x - 2.35, z - 2.9)
        yield np.maximum(np.abs(q - np.interp(y, [0, 0.35], [0.52, 0.40])) - 0.05, np.abs(y - 0.18) - 0.18) * 0.8, BOWL
        p_, q_ = spin(x - 0.35, z - 3.35, 24)
        yield np.min([stick(p_, y, q_, (-0.28, 0.12, 0), (0.28, 0.12, 0), 0.065)] + [ball(p_ - 0.31 * a, y - 0.13, q_ - 0.085 * c, 0.105) for a in (-1, 1) for c in (-1, 1)], 0), BONE

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#B07A4C", "#8FB0A4", "#E8D8BC", "#C86A5A", "#F4E4CC", "#A86E42", "#F0B83A", "#4A8AB0", "#F8F0DC", "#F4EEE0", "#4E9A54", "#E0D0B8", "#D8A050", "#FFE8C0") + ("#808080",) * 66 + ("#E0A05A", "#A8622E", "#241A1C")])[m].copy()
        emit = np.zeros_like(base)
        f = m == FLOOR
        base = np.where(f[:, None], base * (planks(x, z, 0.72, 4.2) * (0.80 + 0.32 * rough(x * 8, z * 1.2)))[:, None], base)
        w = m == WALL
        st = np.modf(np.abs(x * 1.05 + 40))[0]
        base = np.where((w & (np.abs(st - 0.5) < 0.05))[:, None], rgb("#A4C2B6"), base)
        if not DAY:
            base = np.where((m == WALL)[:, None], base * V(0.34, 0.32, 0.46), base)
        g = m == RUG
        rr = np.hypot((x - 0.35) / 1.30, z - 0.55)
        base = np.where(g[:, None], np.where((np.abs(rr - 2.45) < 0.09)[:, None], rgb("#5A8AA0"), np.where((np.abs(rr - 2.15) < 0.04)[:, None], rgb("#C86A5A"), base)) * (0.85 + 0.2 * (np.floor(rr * 26) % 2))[:, None], base)
        b = m == BED
        base = np.where(b[:, None], base * (0.86 + 0.2 * (np.floor(np.arctan2(z - 0.45, (x - 0.35) / 1.28) * 26) % 2))[:, None], base)
        k = m == FURN
        base = np.where(k[:, None], base * grain(p, 0.5)[:, None] * np.where((np.abs(np.abs(x + 2.9) - 0.03) < 0.012) & (y < 1.1) & (z > -1.6), 0.45, 1)[:, None], base)
        l = m == PLANT
        base = np.where(l[:, None], base * (0.7 + 0.5 * rough(x * 5, y * 5, z * 5))[:, None], base)
        o = m == BALLM
        base = np.where((o & (np.abs(np.hypot(x + 2.05, y - 0.27) - 0.20 + 0.15 * np.sign(x + 2.05) * 0) < 0.02))[:, None], rgb("#FFF4DC"), base)
        q = m == BOWL
        base = np.where((q & (np.abs(y - 0.18) < 0.05))[:, None], rgb("#F4EEE0"), base)
        emit = np.where((m == SHADE)[:, None], rgb("#FFC070") * (0.0 if DAY else 1.0), emit)
        # the coat: warm gold, a white blaze, muzzle, chest and feet
        c = m == 80
        if c.any():
            _, h, _, _, (X, Y, Z) = dog(x[c], y[c], z[c], s)
            hair = rough(x[c] * 13, y[c] * 7, z[c] * 13, 3)
            tick = chance(np.floor(x[c] * 52), np.floor(y[c] * 36), np.floor(z[c] * 44))
            col = mix(rgb("#C07A34"), rgb("#F4C07A"), np.clip(hair * 1.5 - 0.35 + 0.3 * (tick - 0.5), 0, 1))
            white = rgb("#FFF8EA") * (0.82 + 0.22 * hair)[:, None]
            head = h < 0.03
            blaze = head & ((np.abs(X) < 0.075 + 0.10 * np.clip(Y - 0.22, 0, 1) + 0.02 * hair) & (Y > -0.1) | (Z > 0.44) & (Y < 0.04 + 0.05 * hair) | (Y < -0.20))
            legs = ~head & ((y[c] < 0.60) & (z[c] > 1.22 + 0.10 * hair) | (y[c] < 0.52) & (z[c] > 0.96 + 0.1 * hair) & (x[c] > 0.4) & (x[c] < 1.35))
            chest = ~head & (x[c] < -0.05) & (y[c] < 0.72 + 0.10 * hair) & (z[c] > 0.45)
            tip = ~head & (z[c] > 0.92) & (x[c] > 1.7)
            col = np.where((blaze | legs | chest | tip)[:, None], white, col)
            toe = legs & (np.abs(np.modf(np.abs(x[c] * 8.5 + 40.2))[0] - 0.5) < 0.09) & (y[c] < 0.44) & (n[c][:, 2] > 0.5)
            col = np.where(toe[:, None], col * 0.5, col)
            ax = np.abs(X)
            if s.get("eye"):
                e = np.hypot(X - 0.205, (Y - 0.075) * 1.1)
                on = head & (e < 0.080) & (Z > 0.2)
                col = np.where(on[:, None], np.where((np.hypot(X - 0.180, Y - 0.105) < 0.026)[:, None], rgb("#FFFFFF"), rgb("#2A1810")), col)
                shut = head & (X < 0) & (Z > 0.2) & (np.abs(Y - 0.045 - 2.6 * (ax - 0.205) ** 2) < 0.020) & (np.abs(ax - 0.205) < 0.115)
            else:
                shut = head & (Z > 0.2) & (np.abs(Y - 0.045 - 2.6 * (ax - 0.205) ** 2) < 0.020) & (np.abs(ax - 0.205) < 0.115)
            col = np.where(shut[:, None], rgb("#3A2016"), col)
            brow = head & (np.hypot((ax - 0.20) * 0.8, Y - 0.235) < 0.050) & (Z > 0.15)
            col = np.where(brow[:, None], rgb("#F8D8A0"), col)
            mouth = head & (Z > 0.45) & ((ax < 0.014) & (Y < -0.10) & (Y > -0.21) | (np.abs(Y + 0.215 - 0.9 * (ax - 0.10) ** 2 * 6) < 0.016) & (ax < 0.24))
            col = np.where(mouth[:, None], rgb("#4A2A20"), col)
            base[c] = col
        e = m == 81
        base = np.where(e[:, None], base * (0.72 + 0.55 * rough(x * 12, y * 6, z * 12, 3))[:, None], base)
        return dict(base=base, emit=emit, gloss=np.where((m == 82) | o | q, 0.55, np.where(f, 0.15, 0.04)), thin=(m == SHADE) * 0.5)
    return Scene(parts, surface, [((-6.4, -0.02, -2.65), (6.4, 6.4, 6.0))], fade([(0, "#F4E0C0"), (1, "#C8D0C8")]) if DAY else fade([(0, "#3A3060"), (1, "#1A1838")]), sun=(-0.50, 0.60, 0.62), warm="#FFE8BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.36, cool="#9AA8D0" if DAY else "#4A4A98", dim=0.60, lamps=[] if DAY else [((-2.75, 2.3, -1.3), "#FFB058", 3.6), ((-1.4, 3.6, 3.4), "#FFB868", 1.9)])


stage, sheet, layers, wall_ = home(shot, build, cast, up=118, down=52, wide=236, wall=(4, 66))
kit.OWN.update(sheet.ink.values())
layers += stage.act(sheet, 4, dict(breath=1), (0, 0), (0.30, 1), (0.72, 0), (1, 0), least=0.10)
layers += stage.act(sheet, 12, dict(ear=1), (0, 0), (0.30, 1), (0.315, 0), (0.335, 1), (0.35, 0), (0.70, 1), (0.715, 0), (1, 0))
layers += stage.act(sheet, 24, dict(wag=1), (0, 0), (0.50, 1), (0.512, 0), (0.525, 1), (0.537, 0), (0.55, 1), (0.562, 0), (1, 0))
layers += stage.act(sheet, 24, dict(eye=1), (0, 0), (0.80, 1), (0.86, 0), (1, 0))
# the dream: small puffs go up to a cloud with a bone in it
def cloudlet(w, h, r):
    out = []
    for j in range(h):
        s = ""
        for i in range(w):
            u, v = i - w / 2 + 0.5, j - h / 2 + 0.5
            d = min(math.hypot((u - a * w) / 1.0, (v - b * h) / 0.85) - c * h for a, b, c in ((0, 0.02, 0.44), (-0.24, 0.10, 0.34), (0.25, 0.08, 0.36), (-0.11, -0.16, 0.30), (0.13, -0.14, 0.32)))
            s += "." if d > 0 else "s" if v > h * 0.18 and d > -h * 0.16 else "w"
        out.append(s)
    return out
CLW, CLS = ("#FFFFFF", "#DCE8EC") if DAY else ("#B8BCE8", "#8A8CC8")
kit.OWN.update([CLW, CLS, "#F0D8A8", "#C89A5A"])
C = shot.cell
a, b = shot.spot(HX + 0.3, HY + 0.6, HZ)
fadein = lambda t0, t1: [move("alpha", 12, (0, 0), (t0, 0), (t0 + 0.05, 1), (t1, 1), (t1 + 0.06, 0), (1, 0))]
for i, (dx, dy, k) in enumerate(((16, -26, 7), (32, -48, 11))):
    layers.append(pixels(cloudlet(k, k, 1), {"w": CLW, "s": CLS}, C, 0.6, shot.at, (round(a + dx, 1), round(b + dy, 1)), moves=[*fadein(0.36 + 0.04 * i, 0.84), move("y", 4, 0, -4, 0, phase=i * 0.3)]))
layers.append(pixels(cloudlet(58, 38, 1), {"w": CLW, "s": CLS}, C, 0.6, shot.at, (round(a + 74, 1), round(b - 100, 1)), moves=[*fadein(0.45, 0.82), move("y", 4, 0, -4, 0, phase=0.6)]))
BN = [".bb.........bb..", "bbbb.......bbbb.", "bbbbbbbbbbbbbbb.", ".bbbbbbbbbbbbbs.", ".bbbbbbbbbbbbbs.", "bbbbbbbbbbbbbbbs", "bbbs.......bbbbs", ".ss.........sss."]
layers.append(pixels(BN, {"b": "#F0D8A8", "s": "#C89A5A"}, C * 1.4, 0.62, shot.at, (round(a + 74, 1), round(b - 98, 1)), moves=[*fadein(0.50, 0.80), move("y", 4, 0, -4, 0, phase=0.6), move("turn", 4, -8, 8, -8)]))
if DAY:
    layers += rise(shot.at, (-40, -40), C, 12, 240, 170, ("#FFF0C8", "#FFE4B0"), every=12, seed=5)
low = lowest(layers)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=7.2)
