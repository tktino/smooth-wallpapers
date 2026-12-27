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
C, L, Q = 3, 60, 16                                              # size of a dot, seconds, dots of a tile
# A dot of 3 units is a whole number of pixels on the usual screens (9 of 1080, 12 of 1440), and nothing ever stands between two dots:
# every move goes by whole dots, on a clock of 15 ticks a second, two pictures for each.
AT = (0.5, 0.53)                                                # where Socks stands: under the time, over the icons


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
if NIGHT:                                                        # warm light at every lamp and door, which fades into the night in steps, dot by dot
    glow_ = np.zeros((H, W))
    walls, roofs = np.zeros((H, W), bool), np.zeros((H, W), bool)
    for y, x, t in objects:
        if len(t) >= 40:
            m = x + len(t[0]) / 2
            for j, row in enumerate(t):
                roofs[int(y) - len(t) + 1 + j, round(x):round(x) + len(row)] |= np.array([v != "." for v in row])
            walls |= (np.abs(X - m + 0.5) < len(t[0]) / 2 - 3) & (Y > y - 19) & (Y <= y)
            glow_ = np.maximum(glow_, np.where(Y > y, 1.0 - np.hypot((X - m) / 30, (Y - y) / 20), 0))
        elif t is T.LAMP:
            glow_ = np.maximum(glow_, 1.25 - np.hypot(X - x - 7.5, (Y - y + 6) * 1.1) / 27)
    glow_[roofs] = 0
    STEPS = 4
    grain = np.tile(np.array([[0.125, 0.625], [0.875, 0.375]]), (H // 2, W // 2))
    level = np.clip(np.floor(np.clip(glow_, 0, 1) * STEPS + grain * 0.9), 0, STEPS).astype(int)
    level[walls] = STEPS
    cold, warm = ((0.36, 0.46, 0.70), (0.04, 0.05, 0.14)), ((0.80, 0.71, 0.58), (0.07, 0.05, 0.05))
    spare = iter([c for c in "0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz" if c not in used])
    old = canvas_.copy()
    for n_ in range(STEPS, 0, -1):
        f = n_ / STEPS
        for k in sorted(set(old[level == n_]) - LIT - {"k"}):
            q = next(spare)
            colors[q] = tone(T.INK[k], *[[a + (b - a) * f for a, b in zip(c, w)] for c, w in zip(cold, warm)])
            canvas_[(level == n_) & (old == k)] = q
    kit.OWN.update(colors.values())

# ---- The round, tick by tick
TICKS, REST, LAG = L * 15, 22, 18                                # ticks in a loop, ticks at a stop, how many dots Tiny is behind
foot = lambda c, r: (c * Q + 8, r * Q + 15)
stops = [(*foot(c, r), look, who) for c, r, look, who in STOPS]
legs = [[s[:2], *[foot(*q) for q in t], stops[(i + 1) % len(stops)][:2]] for i, (s, t) in enumerate(zip(stops, TURNS))]
far = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
track, d = [], 0                                                 # every straight piece: from which dot of the way, from, to
for l in legs:
    for a, b in zip(l, l[1:]):
        track.append((d, a, b)); d += far(a, b)
TOTAL = d
assert TOTAL + REST * len(stops) == TICKS, TOTAL                 # one dot for each tick


def spot(d):
    d %= TOTAL
    for s, a, b in reversed(track):
        if d >= s:
            f = (d - s) / far(a, b)
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, "right" if b[0] > a[0] else "left" if b[0] < a[0] else "down" if b[1] > a[1] else "up"


dots, resting, arrive, d = [], [], [], 0                         # for each tick: which dot of the way, and at which stop
for i, l in enumerate(legs):
    arrive.append(len(dots))
    dots += [d] * REST; resting += [i] * REST
    n_ = sum(far(a, b) for a, b in zip(l, l[1:]))
    dots += range(d, d + n_); resting += [None] * n_
    d += n_
cam = [tuple(int(v) for v in spot(d)[:2]) for d in dots]
tail = [tuple(int(v) for v in spot(d - LAG)[:2]) for d in dots]
some = lambda rows, by: {k: v for k, v in by.items() if k in set("".join(rows))}


def by_ticks(what, f, seen=None):
    """A move of whole steps. f: the value at a tick; seen: when it matters, at all other times it stays where it was."""
    first = next(k for k in range(TICKS) if seen is None or seen[k])
    keys = [[0, f(first)]]
    for k in range(first, TICKS):
        if (seen is None or seen[k]) and f(k) != keys[-1][1]:
            keys.append([round(k / TICKS, 4), f(k)]) if k else None
    return {"what": what, "every": L, "phase": 0.0, "ease": "step", "keys": keys + [[1, keys[-1][1]]]}


def shown(seen):
    return by_ticks("alpha", lambda k: 1 if seen[k] else 0)


def there(rows, x, y, depth=0.3, by=toy, go=lambda k: (0, 0), when=None, moves=()):
    """Something on the map: x is its middle, y its lower edge, go(tick) where it has moved to, in dots."""
    w, h = max(map(len, rows)), len(rows)
    x, y = int(x - w / 2), int(y - h)
    seen = [(when is None or when[k]) and -w - 135 < x + go(k)[0] - cam[k][0] < 135 and -h - 66 < y + go(k)[1] - cam[k][1] < 145 for k in range(TICKS)]
    out = pixels(rows, some(rows, by), C, depth, AT, (0, 0), (0, 0), moves=[by_ticks("x", lambda k: (x + go(k)[0] - cam[k][0]) * C, seen), by_ticks("y", lambda k: (y + go(k)[1] - cam[k][1]) * C, seen), *moves])
    if when:
        out["moves"].append(shown(when))
    return out


span = lambda a, b: [a <= k < b for k in range(TICKS)]
swing = lambda k, every, wide, phase=0.0: round(wide * math.sin(2 * math.pi * (k / 15 / every + phase)))
bob = move("y", 2, (0, 0), (0.5, -C), (1, 0), ease="step")
layers = []
# The land, in four pieces that share a line, so that no gap can show. The sea around it is the ground
XA, XB, YA, YB = 14, 342, 20, 412
for y0 in (YA, (YA + YB) // 2):
    for x0 in (XA, (XA + XB) // 2):
        rows = ["".join(r) for r in canvas_[y0:y0 + (YB - YA) // 2 + 1, x0:x0 + (XB - XA) // 2 + 1]]
        layers.append(there(rows, x0 + len(rows[0]) / 2, y0 + len(rows), 0.1, colors))
layers.append(there(T.SAIL, 9 * Q, 26.6 * Q, 0.2, go=lambda k: (swing(k, 60, 24), 0), moves=[bob]))
layers.append(there(T.swap(T.SAIL, "R", "Y"), 1.1 * Q, 9 * Q, 0.2, moves=[bob]))

for (x, y, look, who), t in zip(stops, arrive):                  # neighbors tap their feet, and jump when the mail is there
    if who:
        c, r = HOME[who]
        hop = lambda k, t=t: (0, -[0, 1, 2, 2, 1, 0][(k - t - 14) % 6] if 0 <= k - t - 14 < 18 else 0)
        layers.append(there(T.NEIGHBORS[who], c * Q + 8, r * Q + 14, 0.3, go=hop, moves=[move("y", 1, (0, 0), (0.5, C), (1, 0), ease="step")]))


def cat(pics, face, where, depth):
    """One sprite for each way it looks; each only knows its place while it is seen."""
    out = []
    for way in ("up", "right", "down", "left"):
        for still in (True, False):
            seen = [face[k] == way and (resting[k] is not None) == still for k in range(TICKS)]
            if any(seen):
                for i in (0,) if still else (0, 1):
                    r = pics[way][0 if still else 1 + i]
                    place = [by_ticks("xy"[a], lambda k, a=a: (where[k][a] - cam[k][a] - (8 if a == 0 else 14)) * C, seen) for a in (0, 1)]
                    beat = [] if still else [move("alpha", 0.5, (0, 1 - i), (0.5, i), (1, i), ease="step")]
                    out.append(pixels(r, some(r, toy), C, depth, AT, (0, 0), (0, 0), moves=[*place, shown(seen), *beat]))
    return out


layers += cat(T.TINY, [spot(d - LAG + (0.5 if q is None else -0.5))[2] for d, q in zip(dots, resting)], tail, 0.4)
layers += cat(T.SOCKS, [spot(d + 0.5)[2] if q is None else stops[q][2] for d, q in zip(dots, resting)], cam, 0.5)

for (x, y, look, who), t in zip(stops, arrive):                  # a letter flies over, a heart comes back
    if who:
        hx, hy = round(HOME[who][0] * Q + 8), round(HOME[who][1] * Q + 14)
        a, b = (x + {"left": -13, "right": 13}.get(look, 0), y - (17 if look == "up" else 9)), (hx, hy - 17)
    else:
        a, b = (x, y - 32), (x, y - 17)

    def fly(k, a=a, b=b, t=t):
        f = min(1, max(0, (k - t - 1) / 13))
        return round((b[0] - a[0]) * f), round((b[1] - a[1]) * f - 3 * math.sin(math.pi * f))
    layers.append(there(T.MAIL, *a, 0.6, go=fly, when=span(t + 1, t + 16)))
    if who:
        layers.append(there(T.HEART, hx, hy - 19, 0.6, go=lambda k, t=t: (0, -min(6, max(0, (k - t - 16) // 2))), when=span(t + 16, t + 38)))
for i, (c, r) in enumerate(((11, 7), (6.6, 10))):      # butterflies, or fireflies
    rows, by = ([".l.", "lwl", ".l."], {"l": "#D8FF80", "w": "#FFFFFF"}) if NIGHT else (["MM.MM", "MMkMM", ".mkm."] if i % 2 else ["ww.ww", "wwkww", ".YkY."], toy)
    kit.OWN.update(by.values())
    layers.append(there(rows, c * Q, r * Q, 0.6, by, go=lambda k, i=i: (swing(k, 12, 8, i * 0.3), swing(k, 7.5, 4, i * 0.2))))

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
layers.append(pixels(bank, {"s": SKY, "r": RIM}, C, 0.8, (0.5, 0.262), (0, 0), (0.5, 0), tile=True, moves=[move("x", L, *[(k / n, k * C) for k in range(n + 1)], ease="step")]))
cloud = ["......xxxxx.............", "....xxxxxxxxx..xxx......", "..xxxxxxxxxxxxxxxxxx....", ".xxxxxxxxxxxxxxxxxxxxxx.", "xxxxxxxxxxxxxxxxxxxxxxxx", ".xxxxxxxxxxxxxxxxxxxxxx."]
for x, y in ((0.2, 0.06), (0.78, 0.12), (0.36, 0.21)):
    layers.append(pixels(cloud, {"x": PUFF}, C, 0.8, (x, y)))

GROUND = [ink["A"], ink["A"]]
write(__file__, layers, GROUND, [0, 1], L, still=round((arrive[3] + 21.5) / 15, 3))
