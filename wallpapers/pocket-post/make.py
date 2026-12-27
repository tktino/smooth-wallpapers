"""Writes live.json: a small world from a pocket game that never existed, seen from above. Socks brings the mail, Tiny comes along. Both stay in the middle of the screen, between the clock and the icons, and the map moves under them: from the town in the north through the woods, over the bridge to the town by the sea, and back. The art is in tiles.py. Run it after changing anything, then tools/moods.py and tools/build.py."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "tools"), str(HERE)]
sys.dont_write_bytecode = True
import numpy as np
import kit
from kit import *
import tiles as T

NIGHT = kit.MOOD == "night"
C, L, Q = 2.5, 48, 16                                            # size of a dot, seconds, dots of a tile
AT = (0.5, 0.505)                                                # where Socks stands: under the time, over the icons


def tone(h, k, add):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    m = v[0] * 0.3 + v[1] * 0.55 + v[2] * 0.15
    return "#%02X%02X%02X" % tuple(round(255 * min(1, (a * 0.75 + m * 0.25) * b + c)) for a, b, c in zip(v, k, add))


LIT = set("zZ")                                                  # windows and lamps
ink = {k: h if not NIGHT or k in LIT else tone(h, (0.36, 0.46, 0.70), (0.04, 0.05, 0.14)) for k, h in T.INK.items()}
toy = {k: h if not NIGHT or k in LIT else tone(h, (0.68, 0.74, 0.92), (0.03, 0.04, 0.08)) for k, h in T.INK.items()}      # who moves is easier to see
kit.OWN.update((*ink.values(), *toy.values()))

# ---- The map. ~ water, s sand, . and , grass, f flowers, T tree, F fir, P palm, B bush, = path, # fence, U pumpkin, L lamp, H bridge
MAP = """
~~sTTTTTTTTTTTTTTTTs~~
~~sTTT.........TTTTTs~
~ssTT..........TTTTTs~
~sTT................s~
~sT.................s~
~sT..=============..s~
~sT.f...=.BLfB..=FFFs~
~sTT,.T.=.####,F=.FFs~
~sTTT.f.=.UUUUFF=.FFs~
~sTFTT,.=.UUUUFF=FFFs~
~sTT..f.=.,.f====F.Fs~
~s,.L====.B,.=,.F.FFs~
~ss..=.B~~~..=..,..Bs~
~~ss.=.~~~~~~H~~~~~~~~
~~~s.=.~~~~~~H~~~~~~~~
~~ss.=..,...L=,......s
~ss.B=.......=.......s
~s.f.=.......=.......s
~s,..===============.s
~sf.B...,.f..L.B..,..s
~s..,...............ss
~ss.................s~
~~s................ss~
~~sssP.sPs..Pss..ssP~~
~~~ssssssssssssssss~~~
~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~
"""
grid = MAP.strip().splitlines()
assert all(len(r) == 22 for r in grid), [(i, len(r)) for i, r in enumerate(grid) if len(r) != 22]
NX, NY = 22, len(grid)
W, H = NX * Q, NY * Q
# Houses: which one, the column of its left side, the row it stands on
TOWN = [("teal", 5, 4), ("post", 8.75, 4), ("plum", 13.25, 4), ("gold", 17, 4), ("gold", 7, 17), ("clay", 10, 17), ("plum", 14, 17), ("teal", 17, 17), ("leaf", 5, 22), ("plum", 9, 22), ("clay", 13, 22), ("gold", 16, 22)]
STOPS = [(10, 5, "up", None), (12, 5, "up", "chick"), (16, 8, "right", "bear"), (13, 13, "left", "frog"), (6, 18, "up", "mouse"), (5, 14, "left", "bunny")]
TURNS = [[], [(16, 5)], [(16, 10), (13, 10)], [(13, 18)], [(5, 18)], [(5, 11), (8, 11), (8, 5)]]
HOME = {"chick": (12.35, 4), "bear": (17, 8), "frog": (11, 13.5), "mouse": (6, 17), "bunny": (4, 14)}

is_ = lambda s: np.kron(np.array([[c in s for c in r] for r in grid]), np.ones((Q, Q), int)).astype(bool)
yy, xx = np.mgrid[-6:7, -6:7]
ROUND = [(a, b) for a, b in zip(yy[yy ** 2 + xx ** 2 <= 36], xx[yy ** 2 + xx ** 2 <= 36])]


def smooth(m, share=0.5):
    """The corners of tiles, rounded."""
    p = np.pad(m, 6, mode="edge").astype(int)
    return sum(p[6 + a:6 + a + H, 6 + b:6 + b + W] for a, b in ROUND) / len(ROUND) > share


def grow(m, k):
    for _ in range(abs(k)):
        p = np.pad(m, 1, mode="edge")
        n_ = np.stack([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        m = n_.any(0) if k > 0 else n_.all(0)
    return m


sea = smooth(is_("~H"))
sand = smooth(is_("~sHP"))
road = smooth(is_("=H"), 0.42)
land = np.full((H, W), "h", "<U1")
land[sand] = "S"
land[sand & ~grow(sand, -1) & ~sea] = "s"
lane = road & ~sea
land[lane] = "S"
land[lane & ~grow(road, -1) & ~sand] = "s"
land[grow(sea, 3) & ~sand] = "G"
land[grow(sea, 1) & ~sand] = "g"
land[sea] = "A"
land[sea & ~grow(sea, -2)] = "w"
land[sea & grow(~sea, 4) & (land != "w")] = "E"
canvas_ = land


def drop(sprite, x, y):
    """Left and lower edge."""
    T.drop(canvas_, sprite, round(x), round(y) - len(sprite) + 1)


Y, X = np.mgrid[0:H, 0:W]
# The bridge: as wide as the path, from bank to bank, with a rail on both sides and its shadow on the water
BX, B0, B1 = 13 * Q + 8, 13 * Q - 5, 15 * Q + 4
canvas_[(X >= BX + 13) & (X < BX + 17) & (Y >= B0 + 8) & (Y < B1) & sea] = "a"
deck = (X >= BX - 11) & (X < BX + 11) & (Y >= B0) & (Y < B1)
canvas_[deck] = "s"
canvas_[deck & ((Y - B0) % 6 == 5)] = "o"
canvas_[deck & ((Y - B0) % 6 == 0)] = "S"
seam = np.where((Y - B0) // 6 % 2 == 0, BX - 4, BX + 4)
canvas_[deck & (X == seam) & ((Y - B0) % 6 < 5)] = "o"
RAIL = ["kkkk", "kBBk", "kBbk", "kBbk", "kBbk"]
for x0 in (BX - 14, BX + 10):
    for y0 in range(B0 - 4, B1 + 1):
        canvas_[y0, x0:x0 + 4] = list("kBbk")
    for y0 in (B0 - 5, B0 + 7, B0 + 19, B1 - 9, B1 - 1):
        T.drop(canvas_, [".kkkk.", "kSBBBk", "kBBBbk", "kbbbbk", ".kkkk."], x0 - 1, y0)
taken = {(c + i, r - j) for _, c, r in TOWN for i in range(-1 if c % 1 else 0, 4 if c % 1 else 3) for j in range(3) for c in [math.floor(c) + (1 if c % 1 else 0)]}
BLOOMS = [T.BLOOM, T.swap(T.BLOOM, "r", "m"), T.swap(T.BLOOM, "r", "a")]
objects = []
for r, line in enumerate(grid):
    for c, v in enumerate(line):
        x, y = c * Q, r * Q + 15
        if (c, r) in taken:
            continue
        if v == "~" and (c * 5 + r * 3) % 7 == 0 and all(0 <= r + j < NY and 0 <= c + i < NX and grid[r + j][c + i] == "~" for i in (-1, 0, 1) for j in (-1, 0, 1)):
            drop(T.WAVE, x, y)
        elif v == ",":
            drop(T.GRASS, x, y)
        elif v == "f":
            drop(BLOOMS[(c + r) % 3], x, y)
        elif v in "TFPB#ULH":
            t = {"T": T.TREE, "F": T.FIR, "P": T.PALM, "B": T.BUSH, "#": T.FENCE, "U": T.PUMPKIN, "L": T.LAMP}.get(v)
            if t:
                objects.append((y, x + (Q - len(t[0])) / 2, t))
for name, c, r in TOWN:
    objects.append((r * Q + 14, c * Q + max(0, 48 - len(T.HOUSES[name][0])) / 2, T.HOUSES[name]))
PAD = ["....kkkkkkkk....", "..kkGGGGGGGGkk..", ".kGGGhhGGGGGGGk.", ".kgGGGGGGGGGGgk.", "..kkggggggggkk..", "....kkkkkkkk...."]
WIDE = [".......kkkkkkkkkk.......", "....kkkGGGGGGGGGGkkk....", "..kkGGGGGGGGGGGGGGGGkk..", ".kGGGhhGGGGGGGGGGGGGGGk.", "kGGGGGGGGGGGGGGGGGGGGGGk", "kgGGGGGGGGGGGGGGGGGGGGgk", ".kggGGGGGGGGGGGGGGGGggk.", "..kkggggggggggggggggkk..", "....kkkkkkkkkkkkkkkk...."]
drop(WIDE, 11 * Q - 4, 13.5 * Q + 17); drop(PAD, 8 * Q + 2, 13 * Q + 4); drop(PAD, 9 * Q - 2, 14 * Q + 8)
for y, x, t in sorted(objects, key=lambda o: o[:2]):
    drop(t, x, y)

used = sorted(set("".join("".join(r) for r in canvas_)))
colors = {k: ink[k] for k in used}
if NIGHT:                                                        # one flat ring of warm light at every lamp and door
    spare = iter("0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~")
    glow_ = np.zeros((H, W), bool)
    for y, x, t in objects:
        if t is T.LAMP:
            glow_ |= np.hypot(X - x - 8, Y - y + 7) < 22
        elif len(t) >= 40:
            m = x + len(t[0]) / 2                                # the wall as a whole, and the ground before the door
            glow_ |= (np.abs(X - m + 0.5) < len(t[0]) / 2 - 3) & (Y > y - 19) & (Y <= y)
            glow_ |= (np.hypot((X - m) / 1.5, Y - y + 3) < 15) & (Y > y)
    for k in sorted(set(canvas_[glow_]) - LIT - {"k"}):
        q = next(spare)
        colors[q] = tone(T.INK[k], (0.76, 0.68, 0.58), (0.07, 0.05, 0.05))
        canvas_[glow_ & (canvas_ == k)] = q
    kit.OWN.update(colors.values())

# ---- The round
REST, LAG = 1.6, 18                                              # seconds at a stop; how many dots Tiny is behind
foot = lambda c, r: (c * Q + 8, r * Q + 15)
stops = [(*foot(c, r), look, who) for c, r, look, who in STOPS]
legs = [[s[:2], *[foot(*q) for q in t], stops[(i + 1) % len(stops)][:2]] for i, (s, t) in enumerate(zip(stops, TURNS))]
far = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
heading = lambda a, b: "right" if b[0] > a[0] else "left" if b[0] < a[0] else "down" if b[1] > a[1] else "up"
track, d = [], 0.0                                               # every straight piece: from which dot of the way, from, to
for l in legs:
    for a, b in zip(l, l[1:]):
        track.append((d, a, b)); d += far(a, b)
TOTAL = d
SPEED = TOTAL / (L - len(stops) * REST)


def spot(d):
    d %= TOTAL
    for s, a, b in reversed(track):
        if d >= s - 1e-9:
            f = (d - s) / far(a, b)
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, heading(a, b)


marks, arrive, now, d = [], [], 0.0, 0.0                         # (second, dot of the way)
rests = []
for l in legs:
    arrive.append(now); rests.append((now, now + REST))
    marks.append((now, d))
    now += REST
    n_ = sum(far(a, b) for a, b in zip(l, l[1:]))
    cuts = sorted({d, *[s + e for s, _, _ in track for e in (0, LAG) if d < s + e < d + n_]})
    marks += [(now + (c - d) / SPEED, c) for c in cuts]
    d += n_
    now += n_ / SPEED
marks.append((L, TOTAL))
HX, HY = stops[0][:2]


def keyed(what, f):
    return {"what": what, "every": L, "phase": 0.0, "ease": "line", "keys": [[round(t / L, 6), round(f(d), 3)] for t, d in marks]}


way = [keyed("x", lambda d: (HX - spot(d)[0]) * C), keyed("y", lambda d: (HY - spot(d)[1]) * C)]
trail = [keyed("x", lambda d: (spot(d - LAG)[0] - spot(d)[0]) * C), keyed("y", lambda d: (spot(d - LAG)[1] - spot(d)[1]) * C)]
at = lambda x, y: (round((x - HX) * C, 2), round((y - HY) * C, 2))
some = lambda rows, by: {k: v for k, v in by.items() if k in set("".join(rows))}


def there(rows, x, y, depth=0.3, hold=(0.5, 1), moves=(), by=toy, **more):
    return pixels(rows, some(rows, by), C, depth, AT, at(x, y), hold, moves=[*way, *moves], **more)


def shown(spans):
    keys = {0.0: 0}
    for a, b in spans:
        a, b = round(a / L, 5), round(b / L, 5)
        keys[a] = 1
        keys.setdefault(b, 0)
    keys = sorted(keys.items())
    if keys[-1][0] < 1:
        keys.append((1.0, keys[-1][1]))
    else:
        keys[-1] = (1.0, keys[-2][1])
    return {"what": "alpha", "every": L, "phase": 0.0, "ease": "step", "keys": [list(k) for k in keys]}


layers = []
for y0 in (0, H // 2):                                           # the land, in four pieces that share a line, so that no gap can show
    for x0 in (0, W // 2):
        rows = ["".join(r) for r in canvas_[y0:y0 + H // 2 + 1, x0:x0 + W // 2 + 1]]
        layers.append(pixels(rows, some(rows, colors), C, 0.1, AT, at(x0, y0), (0, 0), moves=way))
layers.append(there(T.SAIL, 9 * Q, 27 * Q, 0.2, moves=[move("x", 24, -50, 90, -50), move("y", 2, (0, 0), (0.5, -C), (1, 0), ease="step")]))
layers.append(there(T.swap(T.SAIL, "R", "Y"), 1.1 * Q, 9 * Q, 0.2, moves=[move("y", 2, (0, 0), (0.5, -C), (1, 0), ease="step")]))
for i, (c, r) in enumerate(((9.6, 13.2), (18, 14), (15.8, 13.8))):  # light on the water
    layers.append(there(["..w..", "..w..", "wwwww", "..w..", "..w.."], c * Q, r * Q, 0.2, moves=[move("alpha", 3, (0, 0), (0.4, 1), (0.6, 0), (1, 0), phase=i / 3, ease="step")]))

for (x, y, look, who), t in zip(stops, arrive):                  # neighbors tap their feet, and jump when the mail is there
    if who:
        c, r = HOME[who]
        a, j = (t + 0.7) / L, 0.18 / L
        layers.append(there(T.NEIGHBORS[who], c * Q + 8, r * Q + 14, 0.3, moves=[move("y", 1, (0, 0), (0.5, C), (1, 0), ease="step"), move("y", L, (0, 0), (a, 0), *[(a + k * j, -7.5 if k % 2 else 0) for k in range(1, 7)], (1, 0))]))


def cat(pics, moves, lag, depth):
    out = []
    spans, still = {}, {}
    cuts = [m for m in marks]
    for (t0, d0), (t1, d1) in zip(cuts, cuts[1:]):
        rest = next((i for i, (a, b) in enumerate(rests) if abs(a - t0) < 1e-6 and abs(d1 - d0) < 1e-6), None)
        if rest is not None:
            way_ = stops[rest][2] if not lag else spot((d0 - lag - 0.01))[2]
            still.setdefault(way_, []).append((t0, t1))
        else:
            spans.setdefault(spot((d0 + d1) / 2 - lag)[2], []).append((t0, t1))
    for k, s in still.items():
        out.append(pixels(pics[k][0], some(pics[k][0], toy), C, depth, AT, (0, 5), (0.5, 1), moves=[*moves, shown(s)]))
    for k, s in spans.items():
        for i in (0, 1):
            r = pics[k][1 + i]
            out.append(pixels(r, some(r, toy), C, depth, AT, (0, 5), (0.5, 1), moves=[*moves, shown(s), move("alpha", 0.5, (0, 1 - i), (0.5, i), (1, i), ease="step")]))
    return out


layers += cat(T.TINY, trail, LAG, 0.4) + cat(T.SOCKS, [], 0, 0.5)

for (x, y, look, who), t in zip(stops, arrive):                  # a letter flies over, a heart comes back
    if who:
        hx, hy = HOME[who][0] * Q + 8, HOME[who][1] * Q + 14
        a, b = (x + {"left": -13, "right": 13}.get(look, 0), y - (17 if look == "up" else 9)), (hx, hy - 17)
    else:
        a, b = (x, y - 32), (x, y - 17)
    p, q, r = (t + 0.1) / L, (t + 0.65) / L, (t + 0.8) / L
    dx, dy = (b[0] - a[0]) * C, (b[1] - a[1]) * C
    layers.append(there(T.MAIL, *a, 0.6, moves=[move("alpha", L, (0, 0), (p, 1), (r, 0), (1, 0), ease="step"), move("x", L, (0, 0), (p, 0), (q, dx), (r + 0.01, dx), (r + 0.02, 0), (1, 0)), move("y", L, (0, 0), (p, 0), ((p + q) / 2, min(0, dy) - 15), (q, dy), (r + 0.01, dy), (r + 0.02, 0), (1, 0))]))
    if who:
        u, v = (t + 0.8) / L, (t + 2.3) / L
        layers.append(there(T.HEART, hx, hy - 20, 0.6, moves=[move("alpha", L, (0, 0), (u, 1), (v, 0), (1, 0), ease="step"), move("y", L, (0, 0), (u, 0), (u + 0.012, -12.5), (v + 0.01, -12.5), (v + 0.02, 0), (1, 0))]))
for i, (c, r) in enumerate(((11, 7), (6.6, 10), (3.5, 17.5), (17, 19))):   # butterflies, or fireflies
    rows, by = ([".l.", "lwl", ".l."], {"l": "#D8FF80", "w": "#FFFFFF"}) if NIGHT else (["MM.MM", "MMkMM", ".mkm."] if i % 2 else ["ww.ww", "wwkww", ".YkY."], toy)
    kit.OWN.update(by.values())
    layers.append(there(rows, c * Q, r * Q, 0.6, by=by, moves=[move("x", 12, 0, 25, 7, -18, 0, phase=i * 0.17), move("y", 8, 0, -16, 5, -9, 0, phase=i * 0.29)]))

# ---- A bank of clouds with a scalloped edge: the time stands on something calm
SKY, RIM, PUFF = ("#1C2050", "#5058A0", "#242A60") if NIGHT else ("#4C98DC", "#FFFFFF", "#58A2E2")
kit.OWN.update((SKY, RIM, PUFF))
n, bank = 48, []
ARCS = ((8, 12, 9), (24, 13, 12), (40, 12, 8))
for y in range(16):
    row = ""
    for x in range(n):
        f = min(((x + 0.5 - a + n * w) / q) ** 2 + ((y + 0.5) / s) ** 2 for a, q, s in ARCS for w in (-1, 0, 1))
        g = min(((x + 0.5 - a + n * w) / (q - 2)) ** 2 + ((y + 0.5) / (s - 2.5)) ** 2 for a, q, s in ARCS for w in (-1, 0, 1))
        row += "s" if g < 1 or y < 1 else "r" if f < 1 else "."
    bank.append(row)
while not set(bank[-1]) - {"."}:
    bank.pop()
layers.append(path(rect(-2000, -1500, 4000, 1501), SKY, 0.8, (0.5, 0.262)))
layers.append(pixels(bank, {"s": SKY, "r": RIM}, C, 0.8, (0.5, 0.262), (0, 0), (0.5, 0), tile=True, moves=[move("x", 24, 0, n * C, ease="line")]))
cloud = ["......xxxxx.............", "....xxxxxxxxx..xxx......", "..xxxxxxxxxxxxxxxxxx....", ".xxxxxxxxxxxxxxxxxxxxxx.", "xxxxxxxxxxxxxxxxxxxxxxxx", ".xxxxxxxxxxxxxxxxxxxxxx."]
for x, y in ((0.2, 0.06), (0.78, 0.12), (0.36, 0.21)):
    layers.append(pixels(cloud, {"x": PUFF}, C * 1.5, 0.8, (x, y)))

GROUND = [ink["A"], ink["A"]]
write(__file__, layers, GROUND, [0, 1], L, still=round(arrive[2] + 1.35, 2))
