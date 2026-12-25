"""Writes live.json: A mixtape plays side A: its reels turn, a row of lights follows the beat and notes drift up from the headphones. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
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

SKY_ = fade([(0, "#F0D0C0"), (1, "#D8A8B0")]) if DAY else fade([(0, "#4A2A68"), (1, "#1A1238")])
AT = (0.5, 0.76)
shot = Shot(AT, (0, 2.1, 11), 0, 46, 172, 124, wide=440)
C = shot.cell
WALLM, SHELF, SHELL, LABEL, WIN, TAPE, SCREW, HOLE, BOXM, PANEL, KNOB, PAD, BAND, METAL, LEAFM, POTM, CASE = range(17)
CY, CZ, LEAN = 1.72, -0.15, 8                                    # the middle of the cassette


def local(x, y, z):
    """On the cassette: u to the right, v up, w towards us."""
    v, w = spin(y - CY, z - CZ, -LEAN)
    return x, v, w


def parts(x, y, z):
    yield z + 1.15, WALLM
    yield np.minimum(box(x, y - 0.42, z - 0.10, 9, 0.08, 1.05, 0.01), 9), SHELF
    u, v, w = local(x, y, z)
    b = box(u, v, w, 1.88, 1.18, 0.16, 0.05)
    b = np.minimum(b, np.maximum(np.maximum(np.abs(u) - 1.32 - 0.10 * (-0.78 - v), np.abs(v + 0.97) - 0.21), np.abs(w) - 0.215))
    cut = np.maximum(np.maximum(np.abs(u) - 0.80, np.abs(v - 0.02) - 0.30), -0.06 - w)
    hub = np.min([np.maximum(np.hypot(np.abs(u) - 0.60, v - 0.02) - 0.22, -9)], 0)
    ho = np.min([np.hypot(u - a, v - c) - r for a, c, r in ((-0.86, -1.02, 0.065), (0.86, -1.02, 0.065), (-0.42, -0.98, 0.05), (0.42, -0.98, 0.05))], 0)
    yield np.maximum(b, -cut), SHELL
    la = np.maximum(np.maximum(np.abs(u) - 1.66, np.abs(v - 0.20) - 0.86), np.abs(w - 0.165) - 0.012)
    yield np.maximum(la, -np.maximum(np.maximum(np.abs(u) - 0.84, np.abs(v - 0.02) - 0.34), -9)) - 0.004, LABEL
    # the tape on its two reels, behind the window
    yield np.minimum(np.maximum(np.hypot(u + 0.60, v - 0.02) - 0.50, np.abs(w - 0.02) - 0.03), np.maximum(np.hypot(u - 0.60, v - 0.02) - 0.34, np.abs(w - 0.02) - 0.03)), TAPE
    yield np.maximum(np.abs(w + 0.02) - 0.03, np.maximum(np.abs(u) - 0.82, np.abs(v - 0.02) - 0.32)), WIN
    yield np.min([np.maximum(np.hypot(np.abs(u) - 1.76, np.abs(v) - 1.06) - 0.055, np.abs(w - 0.17) - 0.015), np.maximum(np.hypot(u, v + 0.92) - 0.055, np.abs(w - 0.225) - 0.015)], 0), SCREW
    yield np.maximum(ho, np.abs(w - 0.21) - 0.02), HOLE
    # below the shelf: the box with the lights
    yield box(x, y + 0.60, z - 0.15, 2.25, 0.72, 0.95, 0.05), BOXM
    yield box(x + 0.35, y + 0.52, z - 1.10, 1.72, 0.50, 0.03, 0.02), PANEL
    k = np.hypot(x - 1.83, y + 0.35)
    kn = np.maximum(k - 0.21 - 0.012 * np.sin(np.arctan2(y + 0.35, x - 1.83) * 16), np.abs(z - 1.20) - 0.12)
    k2 = np.min([np.maximum(np.hypot(x - 1.83, y - v) - 0.09, np.abs(z - 1.17) - 0.09) for v in (-0.78, -1.04)], 0)
    yield np.minimum(kn, k2), KNOB
    yield np.min([box(x - s * 1.8, y + 1.38, z - 0.6, 0.18, 0.08, 0.2, 0.02) for s in (-1, 1)], 0), KNOB
    # headphones lean on the left of the cassette
    X, Y, Z = x + 1.98, y - 1.30, z - 0.55
    X, Z = spin(X, Z, 28)
    r = np.hypot(X, Y)
    ba = np.maximum(np.hypot((r - 0.66) / 1.4, Z) - 0.05, -Y - 0.10)
    yield ba, BAND
    yield np.maximum(np.abs(np.abs(X) - 0.665) - 0.022, np.maximum(np.abs(Y + 0.20) - 0.22, np.abs(Z) - 0.045)), METAL
    pa = ball(np.abs(X) - 0.58, Y + 0.44, Z, 0.13, 0.31, 0.27)
    yield pa, PAD
    yield ball(np.abs(X) - 0.70, Y + 0.44, Z, 0.10, 0.25, 0.21), BAND
    # a plant and a pile of other tapes on the right
    X, Z = x - 2.42, z + 0.10
    yield np.minimum(np.maximum(np.hypot(X, Z) - np.interp(y, [0.5, 1.05], [0.26, 0.36]), np.abs(y - 0.78) - 0.28), 9) * 0.9, POTM
    yield leaves(X, y, Z, (0, 1.0, 0), 13, 0.85, 0.13, up=1.2, fall=0.7, seed=3.0), LEAFM
    d = None
    for i, (dx, tw) in enumerate(((0.0, 6), (0.06, -5), (-0.05, 12))):
        U, W = spin(x - 1.55 - dx, z - 0.72, tw)
        e = box(U, y - 0.59 - i * 0.17, W, 0.56, 0.075, 0.36, 0.015)
        d = e if d is None else np.minimum(d, e)
    yield d, CASE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A3A78", "#A86A44", "#F4E6D0", "#FFFFFF", "#2A2034", "#6A4030", "#B8B8C4", "#2A2034", "#3E3850", "#14101E", "#C8C4D0", "#38303E", "#F0566A", "#C8C8D4", "#58A868", "#F0A048", "#58A8B8")])[m].copy()
    u, v, w = local(x, y, z)
    t = m == WALLM
    st = np.modf(np.abs(x / 0.62) + 40.25)[0] < 0.5
    base[t] = np.where(st[:, None], rgb("#E8B8B0" if DAY else "#5E3674"), rgb("#F0C4B8" if DAY else "#6A3E80"))[t]
    t = m == SHELF
    base[t] = (base * (0.70 + 0.5 * rough(x * 1.4, y * 9, z * 9, 3))[:, None])[t]
    t = m == LABEL
    c = np.broadcast_to(rgb("#FFF8EA"), base.shape).copy()
    for a, b, h in ((0.42, 0.28, "#F0566A"), (0.28, 0.14, "#F89048"), (0.14, 0.00, "#F8D050"), (0.00, -0.14, "#58C0A8"), (-0.14, -0.28, "#4A88D0"), (-0.28, -0.70, "#38386A")):
        c[(v < a) & (v >= b)] = rgb(h)
    # by hand on two lines: a wave of ink, a heart, and the side in a red square
    li = ((np.abs(v - 0.56) < 0.010) | (np.abs(v - 0.78) < 0.010)) & (np.abs(u - 0.15) < 1.35)
    c[li] = rgb("#C8B8A8")
    for y0, a, b, s in ((0.84, -0.95, 0.75, 1.0), (0.62, -0.95, 0.30, 4.0)):
        f = 0.045 * np.sin(u * 31 + s) * np.sin(u * 5.3 + s * 2) + 0.032 * np.sin(u * 17 + s)
        on = (np.abs(v - y0 - f) < 0.020) & (u > a) & (u < b) & (np.modf(np.abs(u * 2.1 + s))[0] > 0.14)
        c[on] = rgb("#3A3A78")
    sq = (np.abs(u + 1.33) < 0.20) & (np.abs(v - 0.72) < 0.20)
    c[sq] = rgb("#F0566A")
    A = sq & (((np.abs(np.abs(u + 1.33) - 0.10 * (0.84 - v) / 0.24) < 0.030) & (np.abs(v - 0.72) < 0.125)) | ((np.abs(v - 0.68) < 0.022) & (np.abs(u + 1.33) < 0.07)))
    c[A] = rgb("#FFFFFF")
    hu, hv = (np.abs(u - 1.25)) / 0.13, (v - 0.84) / 0.13
    he = (hu * hu + hv * hv - 0.55) ** 3 - hu * hu * hv ** 3 * 1.4 < 0
    c[he & (np.abs(u - 1.25) < 0.2) & (v > 0.6)] = rgb("#F0566A")
    base[t] = c[t]
    t = m == TAPE
    r1, r2 = np.hypot(u + 0.60, v - 0.02), np.hypot(u - 0.60, v - 0.02)
    base[t] = np.where((np.modf(np.minimum(r1, r2) * 26)[0] < 0.3)[:, None], rgb("#8A5844"), rgb("#5E382C"))[t]
    t = m == SHELL
    gr = (np.abs(v + 0.97) < 0.21) & (w > 0.20) & (np.modf(np.abs(v * 22))[0] < 0.25) & (np.abs(u) > 0.98)
    base[t & gr] *= 0.80
    t = m == SCREW
    base[t & (np.abs((u - v) % 0.11 - 0.05) < 0.012)] *= 0.5
    t = m == BOXM
    base[t] = (base * (0.92 + 0.12 * (np.modf(np.abs(y * 40))[0] < 0.5))[:, None])[t]
    t = m == KNOB
    base[t & (np.abs(x - 1.83 - (y + 0.35) * 0.5) < 0.022) & (y > -0.35) & (z > 1.3)] = rgb("#F0566A")
    t = m == CASE
    i = np.round((y - 0.59) / 0.17).astype(int) % 3
    c = np.stack([rgb(q) for q in ("#58A8B8", "#F8C050", "#E8687A")])[i]
    la = (np.abs(y - 0.59 - i * 0.17) < 0.035) & (z > 0.9)
    base[t] = np.where(la[:, None], rgb("#FFF8EA"), c)[t]
    t = m == LEAFM
    base[t] = mix(rgb("#3A8A58"), rgb("#8AD078"), rough(x * 8, y * 8, z * 8, 2))[t]
    t = m == POTM
    base[t & (np.abs(y - 0.80) < 0.05)] = rgb("#FFF0D8")
    return dict(base=base, gloss=np.where((m == SHELL) | (m == BOXM) | (m == BAND), 0.35, np.where((m == METAL) | (m == KNOB) | (m == SCREW), 0.8, np.where(m == PANEL, 0.6, 0.05))))


LIGHT = dict(sun=(-0.45, 0.58, 0.72), warm="#FFF0DC" if DAY else "#F0A8D8", bright=0.95 if DAY else 0.52, cool="#C8B8E0" if DAY else "#6858C0", dim=0.68 if DAY else 0.62)
pic, cover, _ = shot.take(Scene(parts, surface, [((-5.2, -4.6, -1.2), (5.2, 4.2, 1.6))], SKY_, lamps=[] if DAY else [((0.2, 0.05, 1.9), "#58D8FF", 1.0), ((-2.0, 3.6, 1.6), "#FFB070", 2.8)], **LIGHT), None)
mask = cover > 0.5
# up there the wall becomes plain, for the clock
wall_ = "#E8BCB4" if DAY else "#2E1A4C"
kit.OWN.add(wall_)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]]
bay = np.tile(BAYER, (pic.shape[0] // 4 + 1, pic.shape[1] // 4 + 1))[:pic.shape[0], :pic.shape[1]] + 0.5
w_ = np.array([int(wall_[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
pic = np.where(((bay > yy / 34) & mask)[..., None], w_, pic)
sheet = Sheet([(pic, mask)], 90)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)


# ---- the reels: white, with six teeth; they turn for ever
def reel(x, y, z):
    r, a = np.hypot(x, y), np.arctan2(y, x)
    ri = np.maximum(np.maximum(r - 0.235, 0.135 - r), np.abs(z) - 0.05)
    te = np.maximum(np.maximum(np.abs(np.sin(a * 3)) * r * 0.33 - 0.020, np.maximum(0.075 - r, r - 0.16)), np.abs(z) - 0.05)
    yield np.minimum(ri, te) - 0.006, 0
    yield np.maximum(r - 0.14, np.abs(z + 0.06) - 0.02), 1
rs = Shot(AT, (0, 0, 14), 0, 46, 12, 12, wide=24)
ra, rb, _ = rs.take(Scene(reel, lambda p, n, m: dict(base=np.stack([rgb("#F8F4FF"), rgb("#1A1426")])[m], gloss=np.full(len(p), 0.3)), [((-0.27, -0.27, -0.1), (0.27, 0.27, 0.1))], SKY_, **{**LIGHT, "sun": (0, 0, 1)}), None, 4)
toys = Sheet([(ra, rb > 0.5)], 10)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
cl = math.radians(LEAN)
for s, T_ in ((-1, 6), (1, 4)):
    a, b = shot.spot(s * 0.60, CY + 0.02 * math.cos(cl) + 0.10 * math.sin(-cl), CZ + 0.10)
    layers.append(lone(toys.rows(ra, rb > 0.5), toys.ink, C, 0.4, AT, (round(a, 1), round(b, 1)), (0.5, 0.5), moves=[move("turn", T_, 0, -360, ease="line")]))
# a gloss on the little window
a, b = shot.spot(-0.55, CY + 0.32, CZ + 0.16)
gc = "#FFFFFF"
kit.OWN.add(gc)
layers.append(path(f"M{a:.1f} {b:.1f}L{a + 22:.1f} {b:.1f}L{a + 2:.1f} {b + 48:.1f}L{a - 20:.1f} {b + 48:.1f}Z", gc, 0.42, AT, alpha=0.13))
# ---- the lights: 12 rows of 14, each column jumps to the beat; every one a different tune that fits two seconds
COLS = 14
ax, ay = shot.spot(-1.95, -0.96, 1.135)
bx, by = shot.spot(1.26, -0.10, 1.135)
dw, dh = (bx - ax) / COLS, (ay - by) / 10
HUES = ["#58D8A0"] * 5 + ["#F8D850"] * 3 + ["#F87058"] * 2
kit.OWN.update([*HUES, "#2A2440"])
layers.append(path("".join(rect(round(ax + i * dw + 1, 1), round(ay - (j + 1) * dh + 1, 1), round(dw - 2.2, 1), round(dh - 1.8, 1)) for i in range(COLS) for j in range(10)), "#2A2440", 0.41, AT))
r = np.random.RandomState(12)
B = 16                                                           # steps in four seconds
beat = np.array([1.0, 0.45, 0.62, 0.35, 0.92, 0.42, 0.70, 0.55, 1.0, 0.40, 0.66, 0.38, 0.90, 0.60, 0.80, 0.50])
lev = np.zeros((COLS, B), int)
for i in range(COLS):
    f = i / (COLS - 1)
    env = 0.92 - 0.35 * abs(f - 0.35) - 0.15 * f
    mine = np.roll(beat, int(f * 3)) * (1 - f) + f * r.uniform(0.25, 0.95, B)
    lev[i] = np.clip(np.round(10 * env * mine + r.uniform(-0.7, 0.7, B)), 1, 10)
# each row of lights is a layer for every step pattern would be too much: one picture for each step instead
for q in range(B):
    for c in ("#58D8A0", "#F8D850", "#F87058"):
        d = "".join(rect(round(ax + i * dw + 1, 1), round(ay - (j + 1) * dh + 1, 1), round(dw - 2.2, 1), round(dh - 1.8, 1)) for i in range(COLS) for j in range(lev[i, q]) if HUES[j] == c)
        if d:
            layers.append(path(d, c, 0.43, AT, moves=[takes_turns(4, B, q)], _glow="lamp"))
if not DAY:
    layers += halo(AT, [(round((ax + bx) / 2, 1), round((ay + by) / 2, 1), 130)], "#58D8C0", 0.22, (0.7, 1, 0.7, 1, 0.7), 2, 0.44, levels=3)
# notes drift up from the headphones
NT = [["...xx", "...xxx", "...x.x", "...x..", ".xxx..", "xxxx..", ".xx..."], ["..xxxxxx", "..xxxxxx", "..x....x", "..x....x", ".xx...xx", "xxx..xxx", ".x....x."]]
nc = ("#F0566A", "#4A88D0", "#38386A") if DAY else ("#FFD070", "#F090C0", "#78D8F0")
kit.OWN.update(nc)
hx, hy = shot.spot(-1.98, 1.9, 0.5)
for i in range(5):
    ph = i / 5
    layers.append(pixels([q.ljust(8, ".") for q in NT[i % 2]], {"x": nc[i % 3]}, C, 0.6, AT, (round(hx + 24, 1), round(hy, 1)), moves=[move("y", 12, 0, -118, phase=ph, ease="line"), move("x", 6, -11, 11, -11, phase=i * 0.3 % 1), move("x", 12, 0, 40 if i % 2 else 78, phase=ph, ease="line"), move("turn", 3, -9, 9, -9, phase=i * 0.4 % 1), move("alpha", 12, (0, 0), (0.12, 1), (0.65, 0.9), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=1.0)
