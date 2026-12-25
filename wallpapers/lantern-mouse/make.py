"""Writes live.json: A dungeon in miniature: a mouse walks its round with a lantern, slimes wobble, torches burn beside the gate. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from cats import *
from cats import dress
from rooms import *
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.30, 0.72, 0.62), warm="#FFEACB" if DAY else "#8A90E8", bright=1.0 if DAY else 0.36, cool="#B0B4E0" if DAY else "#5A58B0", dim=0.68 if DAY else 0.62)
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

WALLT, GATE, WOODC, IRONM, GOLD, BARREL, POTM, PILLAR, RUG, WEB, BONE, BRACK, MOSSM = range(10, 23)
STONE = ("#5A6080", "#8A90B0")


def stones(u, y, wide=0.62, high=0.34):
    r = np.floor(y / high)
    v = u / wide + 0.5 * (r % 2) + 0.13 * chance(r, 4.0)
    i = np.floor(v)
    e = np.minimum(np.abs(np.modf(v + 50)[0] - 0.5) * wide, 9)
    j = (e > wide / 2 - 0.022) | (np.abs(np.modf(y / high + 50)[0] - 0.5) * high > high / 2 - 0.02)
    c = mix(rgb(STONE[0]), rgb(STONE[1]), np.clip(0.55 * chance(i, r) + 0.6 * rough(u * 5, y * 5, r, 3) - 0.1, 0, 1))
    return np.where(j[:, None], rgb("#2E3048"), c)


def things(a, y, b, x, z, s):
    # the gate in the right wall, with an arch of big stones
    q = np.where(y < 1.15, np.abs(a - 2.15) - 0.62, np.hypot(a - 2.15, y - 1.15) - 0.62)
    yield np.maximum(np.maximum(np.abs(q - 0.10) - 0.11, np.abs(b - 0.05) - 0.10), -y), WALLT
    bars = np.minimum(np.abs(np.modf(np.abs(a - 2.15) / 0.2 + 0.5)[0] - 0.5) * 0.2, np.abs(np.modf(np.abs(y - 0.1) / 0.36 + 0.5)[0] - 0.5) * 0.36)
    yield np.maximum(np.maximum(bars - 0.024, np.abs(b - 0.05) - 0.03), np.maximum(q, -y)), IRONM
    yield np.maximum(q, np.abs(b - 0.012) - 0.012), GATE
    # torches: their holders on both walls
    yield np.min([least(stick(a, y, b, (0.02, 1.42, 1.0), (0.20, 1.62, 1.0), 0.035, 0.06), block(a, y, b, 0, 0.04, 1.32, 1.56, 0.93, 1.07)), least(stick(a, y, b, (0.02, 1.42, 2.9), (0.20, 1.62, 2.9), 0.035, 0.06), block(a, y, b, 0, 0.04, 1.32, 1.56, 2.83, 2.97)), least(stick(a, y, b, (3.45, 1.42, 0.02), (3.45, 1.62, 0.20), 0.035, 0.06), block(a, y, b, 3.38, 3.52, 1.32, 1.56, 0, 0.04))], 0), BRACK
    # a chest that is open a little, in the corner
    yield least(block(a, y, b, 0.22, 1.02, 0.0, 0.42, 0.22, 0.72, 0.03), np.maximum(np.hypot(y - 0.42, b - 0.47) - 0.25, np.maximum(np.abs(a - 0.62) - 0.40, 0.44 - y)) - 0.005), WOODC
    bands = np.minimum(np.abs(a - 0.62), np.abs(np.abs(a - 0.62) - 0.36)) - 0.035
    yield np.maximum(least(block(a, y, b, 0.20, 1.04, 0.0, 0.43, 0.20, 0.74, 0.03), np.maximum(np.hypot(y - 0.42, b - 0.47) - 0.27, np.abs(a - 0.62) - 0.42)), bands), GOLD
    yield block(a, y, b, 0.55, 0.69, 0.34, 0.50, 0.70, 0.78), GOLD
    # barrels and jars
    yield np.min([np.maximum(np.hypot(a - u, b - v) - r * (0.86 + 0.16 * np.cos((y / h - 0.5) * 2.4)), np.abs(y - h / 2) - h / 2) for u, v, r, h in ((0.40, 3.62, 0.26, 0.66), (0.36, 1.55, 0.24, 0.60), (3.72, 0.62, 0.24, 0.62))], 0), BARREL
    yield np.min([np.minimum(ball(a - u, y - 0.17 * k, b - v, 0.19 * k, 0.18 * k, 0.19 * k), np.abs(np.hypot(a - u, b - v) - 0.09 * k) - 0.025 + np.maximum(np.abs(y - 0.36 * k) - 0.04, 0)) for u, v, k in ((0.86, 3.72, 1.0), (0.42, 2.05, 0.85), (3.72, 1.10, 0.9))], 0) * 0.9, POTM
    # two short pillars, broken off
    d = None
    for u, v, h in ((0.52, 2.45, 1.30), (1.05, 0.42, 0.0)):
        if h:
            e = np.minimum(np.maximum(np.hypot(a - u, b - v) - 0.17 - 0.012 * np.cos(np.arctan2(b - v, a - u) * 10), np.abs(y - h / 2) - h / 2 - 0.10 * rough(a * 6, b * 6, 0.0, 2)), np.maximum(np.maximum(np.abs(a - u), np.abs(b - v)) - 0.24, y - 0.14))
            d = e if d is None else np.minimum(d, e)
    yield d, PILLAR
    # an old rug in the middle
    yield block(a, y, b, 1.42, 2.98, 0.0, 0.018, 1.42, 2.98, 0.0), RUG
    # moss and small bones
    yield np.min([ball(a - u, y, b - v, r, 0.05, r * 0.8) for u, v, r in ((3.6, 3.5, 0.34), (0.2, 3.1, 0.22), (2.9, 0.16, 0.26), (3.78, 2.2, 0.16))], 0) + 0.04 * rough(a * 9, b * 9, 0.0, 2), MOSSM


def paint(a, y, b, n, m, base, emit, s, x, z):
    for w, u, d in ((LEFT, b, a), (RIGHT, a, b)):
        f = m == w
        base[f] = stones(u[f], y[f])
        mo = f & (rough(u * 2.2, y * 2.2, 5.0 + (w == LEFT), 4) + 0.30 * np.clip(0.8 - y, 0, 1) > 0.80)
        base[mo] = base[mo] * 0.5 + rgb("#4E8A58") * 0.4
    f = m == FLOOR
    i, j = np.floor(a / 0.5), np.floor(b / 0.5)
    e = np.maximum(np.abs(np.modf(np.abs(a / 0.5) + 50)[0] - 0.5), np.abs(np.modf(np.abs(b / 0.5) + 50)[0] - 0.5)) > 0.465
    c = mix(rgb("#565C7C"), rgb("#7E84A4"), np.clip(0.6 * chance(i, j) + 0.6 * rough(a * 4, b * 4, i + j, 3) - 0.15, 0, 1))
    cr = (np.abs(rough(a * 1.6, b * 1.6, 3.0, 3) - 0.5) < 0.010) & (chance(i, j, 4.0) < 0.6)
    base[f] = np.where((e | cr)[:, None], rgb("#33354E"), c)[f]
    f = m == WALLT
    t = np.arctan2(y - 1.15, a - 2.15) * (y > 1.15) + (y <= 1.15) * y * 2.6
    base[f] = np.where((np.abs(np.modf(np.abs(t * 2.2) + 50)[0] - 0.5) > 0.44)[:, None], rgb("#3A3E58"), mix(rgb("#8088A8"), rgb("#A8B0CC"), rough(a * 6, y * 6, b * 6, 3)))[f]
    f = m == GATE
    base[f] = rgb("#06060E")
    f = (m == WOODC) | (m == BARREL)
    base[f] = wood("#7A4628", "#B87840", a * 1.3 + b, y * 2)[f]
    f = m == BARREL
    ho = np.minimum(np.abs(y - 0.12), np.abs(y - 0.50)) < 0.035
    base[f & ho] = rgb("#3E4258")
    ed = np.abs(np.modf(np.abs(np.arctan2(b % 1.0 - 0.5, a % 1.0 - 0.5)) * 3)[0] - 0.5) > 0.44
    base[f & ed & ~ho] *= 0.7
    base[m == WOODC] *= np.where(np.modf(y * 7)[0] < 0.12, 0.6, 1.0)[m == WOODC][:, None]
    f = m == POTM
    base[f] = np.where((np.abs(np.modf(y * 8)[0] - 0.5) < 0.12)[:, None], rgb("#F0C880"), rgb("#C0683E"))[f]
    f = m == PILLAR
    base[f] = mix(rgb("#808AA8"), rgb("#B0B8D0"), rough(a * 6, y * 6, b * 6, 3))[f]
    f = m == RUG
    u, v = np.abs(a - 2.2) / 0.78, np.abs(b - 2.2) / 0.78
    q = np.maximum(u, v)
    dia = u + v
    c = np.where((q > 0.90)[:, None], rgb("#E8B850"), np.where((q > 0.80)[:, None], rgb("#4A2450"), np.where((dia < 0.32)[:, None], rgb("#F0C860"), np.where((dia < 0.62)[:, None], rgb("#4A2450"), np.where((np.abs(dia - 0.9) < 0.06)[:, None], rgb("#F0C860"), rgb("#A8384E"))))))
    worn = rough(a * 6, b * 6, 2.0, 3) > 0.68
    base[f] = np.where(worn[:, None], c * 0.72, c)[f]
    return {}


COL = {FLOOR: "#6A7090", LEFT: "#6A7090", RIGHT: "#6A7090", EDGE: "#3E4260", TRIM: "#4A4E6C", FRAME: "#6A7090", IRONM: ("#5A6080", 0.4), GOLD: ("#E8B040", 0.6), BRACK: ("#6A4A3A", 0.2), WEB: "#A8AEC8", BONE: "#E8E0D0", MOSSM: "#4E8A50"}
LAMPS = [((0.30, 1.85, 1.0), "#FF9A48", 1.1 if DAY else 1.6), ((0.30, 1.85, 2.9), "#FF9A48", 1.1 if DAY else 1.6), ((3.45, 1.85, 0.30), "#FF9A48", 1.1 if DAY else 1.6)]
room = Room(things, paint, COL, LIGHT, SKY_, (), None, LAMPS)
AT, C = room.shot.at, room.shot.cell


# ---- the mouse, in four directions and two steps
FUR, EAR, SUIT, NOSEM, EYEM, TAIL, LANT, GLOW, SCARF, BOOT = range(40, 50)
COL.update({FUR: "#B8B4C8", EAR: "#F0A8B0", SUIT: "#3E78D0", NOSEM: "#F08090", EYEM: ("#141018", 0.8), TAIL: "#E8A0A8", LANT: ("#D8A040", 0.5), GLOW: "#FFE080", SCARF: "#E04A4A", BOOT: "#7A4A30"})
P0 = (2.2, 2.2)


def mouse(yaw, step):
    def parts(a, y, b, x, z):
        u, w = spin(a - P0[0], b - P0[1], yaw)                   # u is ahead, w to its side
        y = y / 1.18
        u, w = u / 1.18, w / 1.18
        yield np.minimum(ball(u, y - 0.33, w, 0.17, 0.21, 0.18), np.maximum(np.hypot(u, w) - 0.19 - 0.12 * np.clip(0.30 - y, 0, 1), np.abs(y - 0.23) - 0.10)), SUIT
        head = melt(ball(u - 0.03, y - 0.66, w, 0.19, 0.175, 0.19), ball(u - 0.20, y - 0.62, w, 0.11, 0.075, 0.08), 0.06)
        yield head, FUR
        aw = np.abs(w)
        yield np.maximum(np.hypot(aw - 0.19, y - 0.84) - 0.135, np.abs(u + 0.02) - 0.03) - 0.01, FUR
        yield np.maximum(np.hypot(aw - 0.19, y - 0.84) - 0.095, np.abs(u - 0.015) - 0.03), EAR
        yield ball(u - 0.31, y - 0.635, w, 0.035), NOSEM
        yield ball(u - 0.185, y - 0.70, aw - 0.085, 0.032, 0.045, 0.03), EYEM
        yield np.maximum(np.hypot(u, w) - 0.16, np.abs(y - 0.50) - 0.045) - 0.02, SCARF
        k = 0.10 if step else -0.10
        yield np.min([least(stick(u, y, w, (0, 0.18, 0.08), (k, 0.05, 0.08), 0.05), ball(u - k - 0.03, y - 0.05, w - 0.08, 0.085, 0.05, 0.06)), least(stick(u, y, w, (0, 0.18, -0.08), (-k, 0.05, -0.08), 0.05), ball(u + k - 0.03, y - 0.05, w + 0.08, 0.085, 0.05, 0.06))], 0), BOOT
        yield np.minimum(stick(u, y, w, (0.02, 0.44, 0.16), (0.26, 0.42, 0.22), 0.045, 0.04), stick(u, y, w, (0.0, 0.44, -0.16), (-0.10 * (1 if step else -1), 0.27, -0.22), 0.045, 0.04)), SUIT
        yield np.min([stick(u, y, w, (-0.14, 0.20, 0.0), (-0.32, 0.12, 0.05), 0.026), stick(u, y, w, (-0.32, 0.12, 0.05), (-0.46, 0.20, 0.10 if step else -0.02), 0.024, 0.015)], 0), TAIL
        lu, lw = u - 0.32, w - 0.23
        yield np.min([np.maximum(np.hypot(lu, lw) - 0.075, np.abs(np.abs(y - 0.25) - 0.09) - 0.015), stick(u, y, w, (0.32, 0.36, 0.23), (0.28, 0.44, 0.22), 0.014), np.maximum(np.hypot(lu, lw) - 0.05, np.abs(y - 0.355) - 0.02)], 0), LANT
        yield np.maximum(np.hypot(lu, lw) - 0.058, np.abs(y - 0.25) - 0.08), GLOW
    def col(a, y, b, n, m, base, emit, s, x, z):
        u, w = spin(a - P0[0], b - P0[1], yaw)
        emit[m == GLOW] = rgb("#FFE890") * 1.2
        f = (m == SUIT) & (np.abs(y / 1.18 - 0.24) < 0.03)
        base[f] = rgb("#F0C860")
        f = (m == FUR) & (y / 1.18 < 0.62) & (u > 0.1)
        base[f] = rgb("#F0ECF4")
    return room.piece(parts, col, light=dict(bright=1.0 if DAY else 0.75, warm="#FFE8C0"))


def slime(k):
    """0 at rest, 1 flat, 2 tall"""
    h, r = ((0.30, 0.29), (0.20, 0.36), (0.40, 0.24))[k]
    def parts(a, y, b, x, z):
        u, w = spin(a - P0[0], b - P0[1], 45)
        yield np.maximum(ball(u, y, w, r, h, r), -y), 50
        yield ball(u - r * 0.80, y - h * 0.52, np.abs(w) - 0.10, 0.05, 0.05, 0.04), EYEM
    def col(a, y, b, n, m, base, emit, s, x, z):
        u, w = spin(a - P0[0], b - P0[1], 45)
        f = m == 50
        c = mix(rgb("#2EA060"), rgb("#A8F070"), np.clip(y / h * 1.0, 0, 1))
        mo = (np.abs(y - h * 0.36 - w * w * 2.4) < 0.014) & (np.abs(w) < 0.06) & (u > 0)
        c = np.where(mo[:, None], rgb("#123820"), c)
        c = np.where((np.hypot(u + 0.02, y - h * 0.84, ) < 0.07)[:, None], rgb("#F0FFE0"), c)
        base[f] = c[f]
        if not DAY:
            emit[f] = c[f] * 0.28
        return dict(gloss=np.where(f, 0.8, 0.3))
    return room.piece(parts, col, light=dict(bright=1.0 if DAY else 0.7, warm="#FFF0D0"))


DIRS = [0, 90, 180, 270]                                         # ahead is +a, +b, -a, -b
MI = [[mouse(d, k) for k in (0, 1)] for d in DIRS]
SL = [slime(k) for k in range(3)]
sheet = Sheet([(room.pic, room.mask)], 80)
toys = Sheet([q for d in MI for q in d] + SL, 46)
kit.OWN.update(toys.ink.values())
layers = room.shade("#0A0A18" if not DAY else "#7A6A8A", alpha=0.45) + room.layers(sheet)
# ---- the round: along the walls of the rug, with a look around at every corner
CORN = [(1.12, 1.12), (3.28, 1.12), (3.28, 3.28), (1.12, 3.28)]
o = room.spot(P0[0], 0, P0[1])
sp_ = [tuple(round(q - w, 1) for q, w in zip(room.spot(a, 0, b), o)) for a, b in CORN]
kx, ky, on = [], [], [[] for _ in DIRS]
for i in range(4):
    t0, t1 = i / 4, i / 4 + 5.0 / 24
    kx += [(round(t0, 5), sp_[i][0]), (round(t1, 5), sp_[(i + 1) % 4][0])]
    ky += [(round(t0, 5), sp_[i][1]), (round(t1, 5), sp_[(i + 1) % 4][1])]
kx.append((1, sp_[0][0])); ky.append((1, sp_[0][1]))
walk = [move("x", 24, *kx, ease="line"), move("y", 24, *ky, ease="line")]
def when(i):
    """Direction i shows from half a second before its way to the turn at its end."""
    a, b = i / 4 - 0.02, i / 4 + 0.23
    return [(0, 1), (round(b, 4), 0), (round(1 + a, 4), 1), (1, 1)] if i == 0 else [(0, 0), (round(a, 4), 1), (round(b, 4), 0), (1, 0)]
steps_ = [(0, 0)] + [q for i in range(4) for q in ((round(i / 4 + 0.0004, 4), 1), (round(i / 4 + 5.0 / 24, 4), 0))] + [(1, 0)]
glow = [dict(l_, moves=[*l_.get("moves", []), *walk]) for l_ in halo(AT, [(o[0], o[1] - 12, 92)], "#FFC868", 0.22 if DAY else 0.42, every=3, depth=0.45, levels=5)]
layers += glow
kit.OWN.add("#0A0A18")
def slimes(places, after):
    out = []
    for i, (a, b, ph) in enumerate(places):
        q = room.spot(a, 0, b)
        dx, dy = round(q[0] - o[0], 1), round(q[1] - o[1], 1)
        out.append(pixels(["..xxxxxxxx..", ".xxxxxxxxxx.", "xxxxxxxxxxxx", ".xxxxxxxxxx.", "..xxxxxxxx.."], {"x": "#0A0A18"}, C * 1.4, 0.44, AT, (round(q[0], 1), round(q[1], 1)), alpha=0.4))
        order = [0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 0]
        for k in range(3):
            out.append(lone(toys.rows(*SL[k]), toys.ink, C, 0.5, AT, (dx, dy), room.shot.hold, moves=[dict(played(3, order, k), phase=ph), move("y", 3, (0, 0), (0.33, 0), (0.45, -20), (0.58, 0), (1, 0), phase=ph)]))
    return out
layers += slimes([(1.85, 1.85, 0.0)], 0)
layers.append(pixels(["...xxxxxxxx...", ".xxxxxxxxxxxx.", "xxxxxxxxxxxxxx", ".xxxxxxxxxxxx.", "...xxxxxxxx..."], {"x": "#0A0A18"}, C * 1.3, 0.46, AT, o, alpha=0.4, moves=walk))
for i in range(4):
    for k in range(2):
        mv = [*walk, move("alpha", 24, *when(i), ease="step"), takes_turns(0.5, 2, k)]
        layers.append(lone(toys.rows(*MI[i][k]), toys.ink, C, 0.55, AT, (0, 0), room.shot.hold, moves=mv))
layers += slimes([(2.55, 2.45, 0.45)], 1)
for a, b, ph in ((0.24, 1.0, 0.0), (0.24, 2.9, 0.4), (3.45, 0.24, 0.7)):
    x_, y_ = room.spot(a, 1.62, b)
    layers += halo(AT, [(x_, y_ - 12, 52)], "#FF9A40", 0.18 if DAY else 0.34, every=3, depth=0.58, levels=3)
    layers += burning(AT, (x_, y_ + 2), C, 0.62, phase=ph, depth=0.6)
kit.OWN.update(["#FFE890", "#FFB850"])
layers += rise(AT, (0, 60), C, 6, 220, 150, ("#FFE890", "#FFB850"), every=12, seed=3, size=(0.8, 1.1), most=0.7)
GR = ["#A8A0C8", "#C8B8D0", "#E8D0C8"] if DAY else ["#080814", "#12122A", "#22203E"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=2.0)
