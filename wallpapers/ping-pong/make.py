"""Writes live.json: Table tennis in a small hall: tick, tock, the ball goes over the net and back, two bats answer it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24

shot = Shot((0.5, 0.80), (0, 4.4, 12), 0, 45, 230, 92)
FLOOR, WALL, TABLE, NETM, TAPE, LEG, WINM, BENCH, BARRIER, LAMPS_, TOWEL = range(11)
TY, Z0, Z1, TW = 1.52, -4.2, 2.2, 1.9


def parts(x, y, z):
    yield y, FLOOR
    yield z + 8.5, WALL
    yield box(x, y - TY + 0.04, z - (Z0 + Z1) / 2, TW, 0.05, (Z1 - Z0) / 2, 0.01), TABLE
    zm = (Z0 + Z1) / 2
    yield np.maximum(np.maximum(np.abs(z - zm) - 0.015, np.abs(x) - TW - 0.2), np.abs(y - TY - 0.18) - 0.18), NETM
    yield np.minimum(np.maximum(np.maximum(np.abs(z - zm) - 0.025, np.abs(x) - TW - 0.2), np.abs(y - TY - 0.37) - 0.025), box(np.abs(x) - TW - 0.2, y - TY - 0.17, z - zm, 0.04, 0.22, 0.05)), TAPE
    yield np.min([stick(x, y, z, (s * 1.45, TY, w), (s * 1.45, 0.05, w), 0.07) for s in (-1, 1) for w in (Z0 + 0.8, Z1 - 0.8)] + [stick(x, y, z, (-1.45, 0.5, w), (1.45, 0.5, w), 0.04) for w in (Z0 + 0.8, Z1 - 0.8)], 0), LEG
    yield box(np.abs(x) - 2.6, y - 3.4, z + 8.45, 1.5, 0.95, 0.06), WINM
    b = np.min([box(x + 4.4, y - 0.62, z + 5.4, 1.6, 0.06, 0.32, 0.01), box(np.abs(x + 4.4) - 1.2, y - 0.3, z + 5.4, 0.06, 0.3, 0.28, 0.01)], 0)
    yield b, BENCH
    yield np.maximum(box(x, y - 0.55, z + 7.0, 7.2, 0.52, 0.05), 0.04 - np.abs(np.modf(np.abs(x / 2.4 + 40.5))[0] - 0.5) * 2.4 if False else -9), BARRIER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C8784A", "#E8D8C0", "#2A6A9A", "#D8E0E8", "#FFFFFF", "#4A5068", "#A8D8F0", "#C89050", "#2A9A8A", "#FFFFFF", "#F0705A")])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    base = np.where(f[:, None], base * (planks(z, x, 0.35, 3.4) * (0.84 + 0.24 * rough(x * 1.0, z * 7)))[:, None], base)
    ln = f & ((np.abs(np.abs(x) - 3.6) < 0.05) | (np.abs(z - 4.0) < 0.06))
    base = np.where(ln[:, None], rgb("#F4F0E8"), base)
    t = m == TABLE
    e = t & (y > TY - 0.02) & ((np.abs(x) > TW - 0.075) | (z > Z1 - 0.085) | (z < Z0 + 0.085) | (np.abs(x) < 0.022))
    base = np.where(t[:, None], base * (0.94 + 0.1 * rough(x * 14, z * 14, 0.0, 2))[:, None], base)
    base = np.where(e[:, None], rgb("#FFFFFF"), base)
    q = m == NETM
    hole = (np.abs(np.modf(np.abs(x * 9 + 60))[0] - 0.5) < 0.30) & (np.abs(np.modf(np.abs(y * 9 + 60))[0] - 0.5) < 0.30)
    base = np.where((q & hole)[:, None], rgb("#2E6A98"), base)
    w = m == WALL
    base = np.where((w & (not DAY))[:, None], base * V(0.34, 0.32, 0.46), base)
    base = np.where((w & (y < 1.9))[:, None], rgb("#C89A6A") * planks(x, y, 0.5, 6.0)[:, None], base)
    g = m == WINM
    fr = (np.abs(np.modf(np.abs(x * 1.0 + 40.1))[0] - 0.5) > 0.44) | (np.abs(y - 3.4) < 0.05) | (np.abs(np.abs(y - 3.4) - 0.90) < 0.05)
    tr = y < 3.0 + 0.35 * np.sin(x * 2.1) + 0.6 * (rough(x * 1.7, y * 1.7, 0.0, 3) - 0.5)
    see = np.where(tr[:, None], rgb("#7AB060") if DAY else rgb("#1E3050"), mix(rgb("#E8F4FA"), rgb("#8AC8F0"), np.clip((y - 2.5) / 1.8, 0, 1)) if DAY else mix(rgb("#4A4488"), rgb("#1A2060"), np.clip((y - 2.5) / 1.8, 0, 1)))
    emit = np.where((g & ~fr)[:, None], see * 0.85, emit)
    base = np.where(g[:, None], np.where(fr[:, None], rgb("#FFFFFF"), 0), base)
    b = m == BARRIER
    base = np.where((b & (np.modf(np.abs(x / 2.4 + 40.5))[0] < 0.03))[:, None], rgb("#1A5A54"), base)
    base = np.where((b & (np.abs(y - 0.55) < 0.10))[:, None], rgb("#F8E8C8"), base)
    base = np.where((m == BENCH)[:, None], base * grain(p, 0.5)[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(t, 0.22, np.where(f, 0.16, 0.03)))


li = dict(LIGHT)
if not DAY:
    li.update(bright=0.42, lamps=[((0, 5.4, -1.0), "#FFE8C0", 5.0), ((0, 5.0, 3.6), "#FFE0B0", 3.0)])
pic, cover, _ = shot.take(Scene(parts, surface, [((-7.5, -0.02, -8.6), (7.5, 6.4, 5.2))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 6, 40)
def bat(rubber, back_):
    def q(x, y, z):
        yield np.maximum(np.maximum(np.hypot(x, y * 0.94) - 0.36, -y - 0.29), np.abs(z - 0.02) - 0.022), 0
        yield np.maximum(np.maximum(np.hypot(x, y * 0.94) - 0.375, -y - 0.33), np.abs(z + 0.01) - 0.022), 1
        yield np.maximum(np.abs(x) - 0.062 - 0.03 * np.clip(-y - 0.5, 0, 1), np.maximum(np.abs(y + 0.50) - 0.20, np.abs(z) - 0.05)), 1
    def f(p, n, m):
        base = np.stack([rgb(rubber), rgb("#E8C088")])[m].copy()
        g = (m == 1) & (p[:, 1] < -0.32) & (np.abs(p[:, 0]) < 0.03)
        return dict(base=np.where(g[:, None], rgb("#B86A3A"), base), gloss=np.full(len(p), 0.15))
    return Scene(q, f, [((-0.4, -0.72, -0.08), (0.4, 0.42, 0.08))], SKY_, **{**LIGHT, "bright": 1.15})
b1, b2 = Shot(shot.at, (0, 0, 12), 0, 45 * 1.55, 32, 52, wide=60), Shot(shot.at, (0, 0, 12), 0, 45 * 0.92, 20, 32, wide=36)
P1, c1, _ = b1.take(bat("#D8303A", 0))
P2, c2, _ = b2.take(bat("#2A2A34", 0))
BALL = orb(6.5, lambda x, y, z: np.broadcast_to(rgb("#FFF4E0"), (len(x), 3)), 1, bright=1.1)
sheet = Sheet([(pic, mask), (P1, c1 > 0.5), (P2, c2 > 0.5), *BALL, *BALL], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
N = 8                                                            # eight strokes in 8 seconds
XS = [-1.0, 0.9, 1.2, -0.4, -1.3, 0.2, 0.7, -0.9]                # where it is hit: from us, from there, and so on
NEAR, FAR, HB = 3.4, -5.0, TY + 0.55
def at_(i):
    return XS[i % N], NEAR if i % 2 == 0 else FAR
def rally(t):
    t = t % 1
    i = min(N - 1, int(t * N))
    k = t * N - i
    (x0, z0), (x1, z1) = at_(i), at_(i + 1)
    cut = 0.76
    if k < cut:
        e = k / cut
        y = HB * (1 - e) + (TY + 0.07) * e + 0.75 * 4 * e * (1 - e) * 0.9
    else:
        e = (k - cut) / (1 - cut)
        y = (TY + 0.07) * (1 - e) + HB * e + 0.16 * 4 * e * (1 - e)
    return x0 + (x1 - x0) * k, y, z0 + (z1 - z0) * k
def over(t):
    x, y, z = rally(t)
    on = Z0 < z < Z1 and abs(x) < TW
    return x, TY + 0.01 if on else 0.0, z
def bat_way(side):
    """Goes to where the ball will come, swings through it."""
    pts = [(i / N, XS[i]) for i in range(N) if i % 2 == side]
    def f(t):
        t %= 1
        best = 0
        for a, (u, x) in enumerate(pts):
            v, x2 = pts[(a + 1) % len(pts)]
            v += 1 if v <= u else 0
            for tt in (t, t + 1):
                if u <= tt <= v:
                    k = (tt - u) / (v - u)
                    s = 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, (k - 0.18) / 0.5)))
                    push = math.exp(-(k / 0.10) ** 2) + math.exp(-((1 - k) / 0.10) ** 2) * 0.6
                    z = (NEAR + 0.15 - 0.6 * push + 0.3) if side == 0 else (FAR - 0.15 + 0.6 * push - 0.3)
                    return x + (x2 - x) * s, HB - 0.02 + 0.18 * push, z
        return pts[0][1], HB, NEAR
    return f
E = 8
kit.OWN.add("#143A58")
s2 = lone(sheet.rows(P2, c2 > 0.5), sheet.ink, C, 0.4, shot.at, (0, 0), b2.hold, moves=fly(shot, E, bat_way(1), 64, size=False))
layers.append(s2)
layers.append(pixels([".xxxxxx.", "xxxxxxxx", ".xxxxxx."], {"x": "#143A58"}, C * 0.8, 0.41, shot.at, (0, 0), alpha=0.45, moves=fly(shot, E, over, 96)))
layers += turning(sheet, BALL, C * 0.62, 0.45, shot.at, (0, 0), 1, fly(shot, E, rally, 128))
layers.append(lone(sheet.rows(P1, c1 > 0.5), sheet.ink, C, 0.6, shot.at, (0, 0), b1.hold, moves=fly(shot, E, bat_way(0), 64, size=False)))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=0.45)
