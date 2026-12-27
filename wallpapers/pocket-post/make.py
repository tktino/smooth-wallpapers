"""Writes live.json: an island from a pocket game that never existed, seen from above. A badger in a raincoat stays in the middle of the screen, between the clock and the icons, and the map moves under it: once around, from the town in the north through the forest, over the bridge, to the town by the harbor, along the beach and back, with mail for everybody. Every dot is set by hand or by rule here. Run it after changing anything, then tools/moods.py and tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
import kit
from kit import *
from people import lone

NIGHT = kit.MOOD == "night"
C, L, W, H = 2.25, 48, 360, 440                                  # size of a dot, seconds, dots of the world
AT = (0.5, 0.475)                                                # where the badger stands: under the time, over the icons

INK = {
 "k": "#2C2542", "K": "#4A3F63", "w": "#FFF8E8", "W": "#D9D2DC",
 "y": "#C98518", "Y": "#FFCB3D", "j": "#FFE88A",                 # raincoat
 "t": "#1F7F86", "T": "#39B3AE", "b": "#7A4A34", "B": "#A86C44", "o": "#5A3430",
 "r": "#B83A4C", "R": "#EC6A62", "p": "#F6A5A8", "P": "#FFD0C4",
 "g": "#5FB07C", "G": "#7CC98A", "h": "#93D898", "d": "#3C8A6C", "D": "#2A6A5C",
 "s": "#E8C68C", "S": "#F6DFAC", "z": "#C99C68", "c": "#A9764E", "C": "#875640", "x": "#653E38",
 "a": "#3FA7C4", "A": "#69C8D6", "e": "#A6E6E2", "E": "#E2FBF2", "q": "#2E87AE",
 "m": "#8A5AA8", "M": "#B884CC", "n": "#DDB0E4", "u": "#63407F",
 "i": "#8D93A8", "I": "#B9BFCC", "l": "#FFE07A", "v": "#3E5AA0", "V": "#6C8FD6",
}
GLOWS = {"l"}                                                    # windows and lamps


def dark(h):
    """The same dot by moonlight."""
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    m = r * 0.3 + g * 0.55 + b * 0.15
    return "#%02X%02X%02X" % tuple(round(255 * min(1, (v * 0.62 + m * 0.38) * k + a)) for v, k, a in zip((r, g, b), (0.43, 0.50, 0.70), (0.03, 0.04, 0.12)))


ink = {k: (h if k in GLOWS or not NIGHT else dark(h)) for k, h in INK.items()}
kit.OWN.update(ink.values())
near_ink = {k: ("#%02X%02X%02X" % tuple(min(255, round(int(ink[k][i:i + 2], 16) * 0.62 + int(h[i:i + 2], 16) * 0.38)) for i in (1, 3, 5)) if NIGHT and k not in GLOWS else ink[k]) for k, h in INK.items()}
kit.OWN.update(near_ink.values())


def pic(text):
    r = [q.strip() for q in text.strip().splitlines()]
    w = max(map(len, r))
    return [q.ljust(w, ".") for q in r]


flip = lambda rows: [r[::-1] for r in rows]

# ---- The badger: down, up, right; left is the mirror. Two steps each.
FRONT = """
....kkkkkkkk....
..kkYYjjjjYYkk..
.kYYjjjjjjYYYyk.
.kYkkkkkkkkkkyk.
kYkwwkkwwkkwwkyk
kYkwkkkwwkkkwkyk
kYkwkwkwwkwkwkyk
kYkwkkkwwkkkwkyk
.kkwwkwwwwkwwkk.
..kkwwwkkwwwkk..
..kYkkwwwwkkbk..
.kYYYRRRRRRbYyk.
.kYYYYYYYbbYYyk.
.kwYYYYbbTTTTwk.
.kkYYYYttTTTTkk.
..kYYYYttttttk..
..kyyyyyyyyyyk..
"""
BACK = """
....kkkkkkkk....
..kkYYjjjjYYkk..
.kYYjjjjjjYYYyk.
.kYjjjjYYYYYYyk.
kYYjjYYYYYYYYyyk
kYYjYYYYYYYYYyyk
kYYYYYYYYYYYYyyk
kYYYYYYYYYYYyyyk
.kYYYYYYYYYyyyk.
..kyyyyyyyyyyk..
..kbkkkkkkkkYk..
.kYYbYYYYYYYYyk.
.kYYYbbYYYYYYyk.
.kwTTTTbYYYYYwk.
.kkTTTTTYYYYykk.
..ktttttYYYYyk..
..kyyyyyyyyyyk..
"""
SIDE = """
...kkkkkkkk.....
..kYYjjjjYYkk...
.kYYjjjjYYYYyk..
.kYYjjYYYkkkkk..
kYYYYYYYkwwwwwk.
kYYYYYYYkwkkkwwk
kYYYYYYkwkkwkkwk
kYYYYYYkwwkkkwwkk
.kYYYYYkwwwwwwwkk
..kyyyyykwwwwkk.
..kbYYYRRkkkk...
.kYYbYYYYYyk....
.kYYYbbYYYyk....
.kYYTTTTYwwk....
.kYYTTTTYkk.....
..ktttttYYk.....
..kyyyyyyyk.....
"""
FEET = {"wide": (["...kook..kook...", "...kkkk..kkkk..."], ["...kook..kkkk...", "...kkkk........."], ["...kkkk..kook...", ".........kkkk..."]),
        "side": (["...kookook......", "...kkkkkkk......"], ["..kook..kook....", "..kkk....kkk...."], ["....kook........", "....kkkk........"])}
WALK = {}
for way, body in (("down", FRONT), ("up", BACK), ("right", SIDE)):
    f = FEET["side" if way == "right" else "wide"]
    WALK[way] = [pic(body) + f[i] for i in range(3)]
WALK["left"] = [flip([r.ljust(17, ".") for r in q]) for q in WALK["right"]]

# ---- The neighbors, each with a second picture for the moment the mail comes
CRAB = ["""
.........kk...........
........kIIk..........
......kkkiikkk........
....kkVVVVVVVVkk......
...kVwVVVVVVVVVvkk.kkk
...kVwVVwwVVwwVvvkkVVk
..kVVVVwRRwwRRwVvvkVk.
..kVVVVVwwVVwwVVvvVvk.
..kVVVVVVVVVVVVVvvvk..
..kvVVVVVVVVVVVvvvk...
.kkkvvvvvvvvvvvvvkk...
kRRkkkkkkkkkkkkkkkRRk.
kRkRkRRkwkRRkwkRRkRkRk
kRRRkRRkkkRRkkkRRkRRRk
.kkkRRRRRRRRRRRRRRkkk.
...krkrkrrrrrrkrkrk...
...k.k.k......k.k.k...
""", """
.........kk...........
........kIIk..........
......kkkiikkk........
....kkVVVVVVVVkk......
...kVwVVVVVVVVVvkk.kkk
kk.kVwVVwwVVwwVvvkkVVk
RkRkVVVwRRwwRRwVvvkRkR
RRRkVVVVwwVVwwVVvvkRRR
kRkVVVVVVVVVVVVVvvvkRk
.kRkVVVVVVVVVVVvvvkRk.
.kRkvvvvvvvvvvvvvkkRk.
..kRkkkkkkkkkkkkkkRk..
...kRRRkkRRRRkkRRRk...
...kRRkRRkRRkRRkRRk...
...kRRRRRRkkRRRRRRk...
...krkrkrrrrrrkrkrk...
...k.k.k......k.k.k...
"""]
WORM = ["""
......kkkkkk......
.....kGhhhGGk.....
....kGkkkGkkkk....
....kkwwkkwwkk....
....kkwkkkwkkk....
....kGkkkGkkkk....
....kGGGkkGGdk....
.....kGGGGGdk.....
......kGGGdk......
.....kwRRRwk......
.kkkkkkGGdkkkkkk..
kmMMMMMMMMMMMMmk..
kmwwwwwwwwwwwwWk..
kkkkkkkkkkkkkkkkk.
.kRRRRRRRRRRRRRrk.
.krwwwwwwwwwwwwWk.
kkkkkkkkkkkkkkkkkk
kTTTllTTTTTTllTTtk
ktwwwwwwwwwwwwwwWk
kkkkkkkkkkkkkkkkkk
""", """
......kkkkkk......
.....kGhhhGGk.....
....kGkkkGkkkk....
....kkkwkkkwkk....
....kkwwkkwwkk....
....kGkkkGkkkk....
....kpGkwwkGpk....
.....kGGkkGdk.....
......kGGGdk......
.....kwRRRwk......
.kkkkkkGGdkkkkkk..
kmMMMMMMMMMMMMmk..
kmwwwwwwwwwwwwWk..
kkkkkkkkkkkkkkkkk.
.kRRRRRRRRRRRRRrk.
.krwwwwwwwwwwwwWk.
kkkkkkkkkkkkkkkkkk
kTTTllTTTTTTllTTtk
ktwwwwwwwwwwwwwwWk
kkkkkkkkkkkkkkkkkk
"""]
HOG = ["""
........kkk.........
.......kwwWk........
......kkkkkkk.......
.....kTTwTTwTk......
....kTwTTwTTwtk.....
....kwwwwwwwwWk.....
..kkbkkkkkkkkkkk....
.kbBkSSSSSSSkbBbk...
kbBbkSkkSkkSkBbBbk..
kBbBkSkwSkwSkbBbBk..
kbBbkSSSSSSSkBbBbk..
kBbBkpSSkkSpkbBbBk..
kbBbBkSSSSSkbBbBbk..
.kBbkSSSSSSSkbBbk...
.kbBkSkSSSkSkBbk....
..kkkkkkkkkkkkk.....
""", """
........kkk.........
.......kwwWk........
......kkkkkkk.......
.....kTTwTTwTk......
....kTwTTwTTwtk.....
....kwwwwwwwwWk.....
..kkbkkkkkkkkkkk....
.kbBkSSSSSSSkbBbk...
kbBbkSSSSSSSkBbBbk..
kBbBkkSkSkSkkbBbBk..
kbBkSSkSSSkSSkBbBk..
kBkSkpSkkkSpkSkbBk..
kbBkkSSkRkSSkkBbBk..
.kBbkSSSSSSSkbBbk...
.kbBkSkSSSkSkBbk....
..kkkkkkkkkkkkk.....
"""]
OTTER = ["""
.......kk....kk.......
......kBBkkkkBBk......
......kBBBBBBBBk......
.....kBBBBBBBBBBk.....
.....kBkkBBBBkkBk.....
.....kBkwBSSBkwBk.....
.....kBBSSkkSSBBk.....
......kBSSkkSSBk......
..E....kSSSSSSk....E..
.EwE.kkBBBBBBBBkk.EwE.
kkkkkkEwEkkkkEwEkkkkkk
kwwwwwwwwwwwwwwwwwwwWk
.kPwwwwwwwwwwwwwwwwWk.
.kPPwwwwwwwwwwwwwwWWk.
..kpPPwwwwwwwwwwPWWk..
...kkppPPPPPPPPppkk...
...klkkkkkkkkkkkklk...
...kkk..........kkk...
""", """
.......kk....kk.......
......kBBkkkkBBk......
......kBBBBBBBBk......
.....kBBBBBBBBBBk.....
.kk..kBBkBBBBkBBk..kk.
kBBk.kBkBkSSkBkBk.kBBk
kBBk.kpBSSkkSSBpk.kBBk
.kBBk.kBSkRRkSBk.kBBk.
..kBBk.kSSkkSSk.kBBk..
.EwkBBkBBBBBBBBkBBkwE.
kkkkkkEwEkkkkEwEkkkkkk
kwwwwwwwwwwwwwwwwwwwWk
.kPwwwwwwwwwwwwwwwwWk.
.kPPwwwwwwwwwwwwwwWWk.
..kpPPwwwwwwwwwwPWWk..
...kkppPPPPPPPPppkk...
...klkkkkkkkkkkkklk...
...kkk..........kkk...
"""]
OWL = ["""
..kk........kk..
..kMkkkkkkkkMk..
..kMMMMMMMMMMk..
.kMnnnnMMnnnnMk.
.kMnwwwnnwwwnMk.
.kMnwkwllwkwnMk.
.kMnwwwllwwwnMk.
.kmMnnnMMnnnMmk.
kmmMnwnwnwnnMmmk
kmmMwnwnwnwnMmmk
kmmMnwnwnwnnMmmk
.kmmMnnnnnnMmmk.
..kkmllmmllmkk..
....kkkkkkkk....
""", """
..kk........kk..
..kMkkkkkkkkMk..
..kMMMMMMMMMMk..
.kMnnnnMMnnnnMk.
kkMnkkknnkkknMkk
mkMnkwkllkwknMkm
mmkpwwwllwwwpkmm
kmmMnnnMMnnnMmmk
.kmMnwnwnwnnMmk.
..kMwnwnwnwnMk..
..kMnwnwnwnnMk..
...kMnnnnnnMk...
..kkmllmmllmkk..
....kkkkkkkk....
"""]
NEAR = {k: [pic(t) for t in v] for k, v in dict(crab=CRAB, worm=WORM, hog=HOG, otter=OTTER, owl=OWL).items()}

# ---- The world
def chance(x, y, s=0):
    v = np.sin(np.asarray(x) * 127.1 + np.asarray(y) * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


Y, X = np.mgrid[0:H, 0:W]
isle = np.full((H, W), ".", "<U1")
BAY = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4 + 1, W // 4 + 1))[:H, :W]

# The round. Every stop: where the feet are, which way it looks, who gets the mail; then the corners to the next one
STOPS = [(176, 130, "up", None), (232, 130, "up", "worm"), (262, 188, "right", "hog"), (206, 272, "left", "otter"), (160, 350, "up", "door"), (90, 252, "left", "crab"), (130, 162, "right", "owl")]
TURNS = [[], [(262, 130)], [(262, 232), (206, 232)], [(206, 350)], [(90, 350)], [(90, 190), (130, 190)], [(130, 130)]]
HOME = {"worm": (234, 120), "hog": (283, 191), "otter": (180, 277), "crab": (66, 256), "owl": (152, 163), "door": (160, 342)}
LEGS = [[s[:2], *t, STOPS[(i + 1) % len(STOPS)][:2]] for i, (s, t) in enumerate(zip(STOPS, TURNS))]
WAYS = [(a, b) for l in LEGS for a, b in zip(l, l[1:])]


def land(grow):
    a = np.arctan2(Y - 212, X - 180)
    wave = 7 * np.sin(3 * a + 0.7) + 5 * np.sin(5 * a + 2.0) + 2.5 * np.sin(11 * a) + 1.5 * np.sin(23 * a + 1)
    far = (np.abs((X - 180) / (150 + grow + wave)) ** 3.4 + np.abs((Y - 212) / (190 + grow + wave)) ** 3.4) ** (1 / 3.4)
    return (far < 1) & (np.hypot((X - 22) / (30 - grow), (Y - 262) / (24 - grow)) > 1)        # the bay of the crab


def paint(where, letter):
    isle[where] = letter


down = lambda m, k: np.vstack([np.zeros((k, W), bool), m[:-k]]) if k else m
grass = land(-5) & (np.hypot((X - 44) / 38, (Y - 258) / 30) > 1)
sand = land(1.5)
body = np.any([down(sand, k) for k in range(8)], 0)
paint((down(land(9), 6) | land(9)) & (BAY < 0.45), "A")
paint((land(6) | down(land(5), 8)) & (BAY < 0.93), "A")
paint(down(sand, 10) | land(3.5), "e")
for k, l in ((7, "x"), (6, "C"), (5, "C"), (4, "c"), (3, "c"), (2, "z"), (1, "z")):
    paint(down(sand, k) & ~down(sand, k - 1), l)
rock = body & ~sand
paint(rock & (chance(X // 3, Y // 2) < 0.25), "x")
paint(rock & (chance(X // 4, Y // 3, 2) > 0.83), "z")
paint(sand, "S")
paint(sand & (chance(X, Y, 3) < 0.10), "s")
paint(grass, "G")
paint(grass & ~down(grass, 1), "h")
paint(grass & ~np.roll(grass, -1, 0), "d")
soft_ = np.sin(X / 17 + 1.3 * np.sin(Y / 23)) + np.sin(Y / 14 + 1.1 * np.sin(X / 19))
paint(grass & (soft_ > 0.75) & ((X + Y) % 4 == 0), "h")
paint(grass & (soft_ > 1.25) & ((X + Y) % 4 == 2), "h")
paint(grass & (soft_ < -0.9) & ((X * 3 + Y) % 5 == 0), "g")


def stamp(rows, x, y):
    """x is the middle, y the lowest line."""
    rows = pic(rows) if isinstance(rows, str) else rows
    x0, y0 = round(x - len(rows[0]) / 2), y - len(rows) + 1
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != "." and 0 <= y0 + j < H and 0 <= x0 + i < W:
                isle[y0 + j, x0 + i] = c


def line(a, b):
    """How far every dot is from a line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy)


def water(d, edge):
    """d: under 0 is wet."""
    paint((d < 3) & grass, "d"); paint((d < 2) & grass, "z"); paint((d < 0) & sand, "q")
    wet = (d < 0) & sand
    paint(wet & down(wet, 2), "a")
    paint((d < -4) & wet & (BAY < 0.5), "A")
    return wet


pond = (np.hypot((X - 150) / 38, (Y - 270) / 20) - 1 + 0.06 * np.sin(np.arctan2(Y - 270, X - 150) * 5)) * 20
river = np.abs(Y - 268 - 7 * np.sin(X / 21)) - 7.5 + 40 * (X < 170)
sea_mouth = water(np.minimum(pond, river), 0)

# The path
road = np.min([line(a, b) for a, b in WAYS] + [line((232, 128), (232, 122)), line((176, 130), (176, 118)), line((262, 188), (280, 189)), line((90, 252), (72, 254)), line((130, 162), (146, 162)), line((206, 350), (308, 350)), line((160, 350), (160, 340))], 0)
rag = road + (chance(X // 2, Y // 2, 9) - 0.5) * 1.6
dry = grass & ~sea_mouth
paint(dry & (rag < 8.2), "d"); paint(dry & (rag < 7.4), "s"); paint(dry & (rag < 6.2), "S")
paint(dry & (rag < 6.2) & (chance(X, Y, 11) < 0.07), "z")
paint(dry & (rag < 6.0) & (chance(X // 2, Y, 12) < 0.05), "s")
# A bridge of planks over the river
by = 268 + 7 * math.sin(206 / 21)
deck = (np.abs(X - 206) < 9) & (np.abs(Y - by) < 14)
paint(deck, "B"); paint(deck & (Y % 4 == 0), "b"); paint(deck & (Y % 4 == 1), "s")
rail = (np.abs(np.abs(X - 206) - 9) < 1.1) & (np.abs(Y - by) < 15)
paint(rail, "k"); paint(rail & (Y % 7 < 4) & (np.abs(X - 206) < 9.5), "z")

BIG = """
.......kkkkkk.......
.....kkpPPPpRkk.....
....kpPPPPppRRRk....
...kpPPpppRppRRRk...
..kkpPppRRpPpRRrkk..
.kpPppRRRpPPppRRrrk.
.kPPppRppPPpppRRRrk.
kpPppRpPPpppRRpRRrrk
kpppRRpPpppRRppRRrrk
kRppRRRpppRRRpRRRrrk
kRRRRpRRRRRRRRRRrrrk
.kRRRRRRRpRRRRRrrrk.
.krRRRRRRRRRRRrrrrk.
..krrRRRrrRRRrrrrk..
...kkrrrrrrrrrrkk...
.....kkkbBBokkk.....
.......kbBok........
.......kbBok........
......kkbBokk.......
......dkkkkkd.......
"""
ROUND = """
.....kkkkk.....
...kkTTTTTkk...
..kTGhGTTTTtk..
.kTGhGTTTTTttk.
.kTGGTTGTTTttk.
kTTTTTGhGTTtttk
kTTGTTTGTTTtTtk
kTGhGTTTTTtTttk
kTTGTTTTTTttttk
.ktTTTtTTttttk.
..kttttttttDk..
...kkkbBokkk...
.....kbBok.....
....dkkkkkd....
"""
BUSH = """
...kkkk....
.kkGhGTkk..
kTGhGTTTtk.
kTGTTRTTttk
kTTTTTTRttk
.kttRttttk.
..kkkkkkk..
"""
HOUSE = """
...................kk.................
...................kIk................
...................kIk................
..............kkkkkkkkkkkk............
...........kkkVVVVVVVVVVVvkkk.........
.........kkVVVwVVVVVVVVVVVvvvkk.......
.......kkVVVVVVwwVVVVVVwwVVVvvvkk.....
.....kkVVVVVVVVVVwwVVwwVVVVVVVvvvkk...
....kVVVVVVVVVVVVVVwwVVVVVVVVVVVvvvk..
...kVVVVVVVVVVVVVVRRRRVVVVVVVVVVVvvvk.
..kvVVVVVVVVVVVVVRRpRRRVVVVVVVVVVvvvvk
..kvvvvvvvvvvvvvvvRRRRvvvvvvvvvvvvvvvk
..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
....kSSSSSSSSSkkkkkkkkkkkkSSSSSSSSsk..
....kSSkkkkkSSkbBBBBBBBBbkSSkkkkkSsk..
....kSSkllkkSSkbBBllllBBbkSSkllkkSsk..
....kSSkllkkSSkbBBllllBBbkSSkllkkSsk..
....kSSkkkkkSSkbBBBBBBBBbkSSkkkkkSsk..
....kSSkllkkSSkbBBBBBBBBbkSSkllkkSsk..
....kSSkkkkkSSkbBBBBBBlBbkSSkkkkkSsk..
....kSSwwwwwSSkbBBBBBBBBbkSSwwwwwSsk..
....kSSRGRGRSSkbBBBBBBBBbkSSGRGRGSsk..
....kssbbbbbsskbBBBBBBBBbkssbbbbbssk..
....kiiiiiiiiikbbbbbbbbbbkiiiiiiiiik..
....kkkkkkkkkkIIIIIIIIIIIIkkkkkkkkkk..
.............IIIIIIIIIIIIII...........
"""
LAMP = """
..kkk..
.kiiik.
.kllIk.
.kllIk.
..kkk..
...k...
...k...
...k...
..kkk..
"""
SIGN = """
kkkkkkkkk
kBBBBBBBk
kBwwwwwBk
kBBBBBBBk
kkkkkkkkk
...kbk...
...kbk...
"""
STUMP = """
..kkkkkkkkkk..
.kSssSSSSssSk.
.kbsSSssSSsbk.
.kBbbbbbbbbok.
.kBBbBBBbBbok.
.kBBbBBBbBook.
dkkkkkkkkkkkkd
"""



full = np.zeros((H, W), bool)                                    # where nothing may be planted
for a, b in WAYS:                                                # the badger and everything over its head
    full[min(a[1], b[1]) - 24:max(a[1], b[1]) + 9, min(a[0], b[0]) - 12:max(a[0], b[0]) + 13] = True
full |= (road < 9) | sea_mouth | (np.minimum(pond, river) < 3) | ~grass
for who, (x, y) in HOME.items():
    if who != "door":
        full[y - 34:y + 5, x - 16:x + 17] = True


def shadow(x, y, a, b):
    s = np.hypot((X - x) / a, (Y - y) / b) < 1
    paint(s & np.isin(isle, list("Gh")), "g")
    paint(s & np.isin(isle, list("Ss")), "z")


things = []


def put(rows, x, y, wide=0, must=False, tight=False):
    """Plants something if there is room."""
    rows = pic(rows) if isinstance(rows, str) else rows
    w, h = len(rows[0]), len(rows)
    a, b, c, d = round(x - w / 2), y - h + 1, round(x + w / 2), y + 1
    if not must and (a < 0 or b < 0 or c > W or d > H or (full[b:d, a:c].any() if not tight else keep[b:d, a:c].any() or full[d - 7:d, a + 1:c - 1].any())):
        return False
    full[max(0, d - 7 if tight else b + h // 3):d, max(0, a):c] = True
    things.append((y, x, rows, wide or w / 2))
    return True


swap = lambda rows, a, b: [r.translate(str.maketrans(a, b)) for r in pic(rows)]
RED, PLUM = swap(HOUSE, "VvRrp", "RrVvV"), swap(HOUSE, "VvRrp", "MmYyj")
CORAL, GOLD, LILAC = pic(BIG), swap(BIG, "PpRr", "jYyb"), swap(BIG, "PpRr", "nMmu")
put(HOUSE, 176, 122, must=True)
for t, x, y in ((PLUM, 135, 121), (RED, 96, 122), (RED, 278, 121), (PLUM, 96, 88), (RED, 200, 88),                      # the town in the north
                (RED, 160, 342), (HOUSE, 119, 342), (PLUM, 240, 342), (RED, 284, 342), (PLUM, 112, 387), (HOUSE, 154, 390), (RED, 196, 389), (PLUM, 238, 388)):   # and the one by the harbor
    put(t, x, y, must=True)
FIR = """
......kk......
.....kTTk.....
.....kTtk.....
....kGTTtk....
....kTTttk....
...kGTTTtDk...
..kkTTTttDkk..
...kGTTTttk...
..kGTTTTttDk..
.kGTTTTTtttDk.
.kkTTtTTttDkk.
..kGTTTTTttk..
.kGTTTTTTttDk.
kGTTTTtTTtttDk
kTTtTTTTttttDk
.kkttTttttDkk.
...kkkBokkk...
.....kBok.....
....dkkkkd....
"""
SHROOM = [".kkk.", "kRwRk", "kwRRk", ".kSk.", ".kkk."]
FENCE = ["zk.zk.zk.zk.zk.zk.zk.zk.", "zkkzkkzkkzkkzkkzkkzkkzkk", "zk.zk.zk.zk.zk.zk.zk.zk.", "zkkzkkzkkzkkzkkzkkzkkzkk", "zk.zk.zk.zk.zk.zk.zk.zk."]
WELL = """
...kkkkkkkk...
..kRRRRRRRrk..
.kRRRRRRRRRrk.
.kkkkkkkkkkkk.
..kb......kb..
..kb..kk..kb..
..kb..kk..kb..
.kkkkkBBkkkkk.
kIIiIIbbIIiIIk
kkkkkkkkkkkkkk
kIIIiIIIiIIIik
kiIIIiIIIiIIik
.kiiiiiiiiiik.
..kkkkkkkkkk..
"""
HIVE = """
..kkkkkk..
.kYYjjYYk.
.kyyyyyyk.
kYYjjYYYYk
kyyykkyyyk
kYYjkkYYYk
kyyyyyyyyk
kkkkkkkkkk
.kb....bk.
"""
CLOTH = """
kk........................kk
kbkkkkkkkkkkkkkkkkkkkkkkkkbk
kb.wwwww.RRkkRR..VVVVV.jj.bk
kb.wwwww.RRRRRR..VVVVV.jj.bk
kb.wwwww..RRRR...VV.VV.jj.bk
kb.wwwww..RRRR...VV.VV.jj.bk
kb.WWWWW..rrrr...vv.vv.yy.bk
kb........................bk
kb........................bk
kk........................kk
"""
PICNIC = """
RRRwwwRRRwwwRRRwwwRRR
RRRwwwRkkkkwRRRwwwRRR
RRRwwwkBBBBkRRRkkwRRR
wwwRRRkbBbBkwwkTTkwww
wwwRRRkBbBbkwwkTTkwww
wwwRRRwkkkkRwwwkkRwww
RRRwwwRRRwwwRRRwwwRRR
RRRwwwRRjjwwRRRwwwRRR
RRRwwwRjyyjwRRRwwwRRR
WWWrrrWWjjrrWWWrrrWWW
"""
CROP = [".hGh.", "hGdGh", ".YYy.", "kYYyk", "xCCCx"]
BEET = [".TGT.", "TGdGT", ".MMm.", "kMMmk", "xCCCx"]
put(WELL, 196, 158); put(CLOTH, 166, 309); put(PICNIC, 176, 226); put(HIVE, 126, 214); put(HIVE, 142, 218)
put(LAMP, 199, 122, must=True); put(LAMP, 255, 121, must=True)
for x, y in ((74, 122), (279, 170), (246, 226), (222, 300), (218, 342), (262, 342), (72, 342), (176, 372), (104, 178)):
    put(LAMP, x, y)
put(SIGN, 224, 246); put(SIGN, 74, 200); put(SIGN, 244, 120)
for j in range(4):
    for i in range(7):
        put(CROP if j % 2 else BEET, 176 + i * 7, 186 + j * 8)
        put(BEET if j % 2 else CROP, 268 + i * 7, 366 + j * 8)
for x, y in ((186, 178), (206, 178)):
    put(FENCE, x, y)
rng = np.random.default_rng(11)


keep = full.copy()                                               # trees may stand close together, but not before a house or a face


def wood(x, y):
    """How deep in the forest a place is: the large one in the east, and the one of the owl."""
    return max(1.3 - math.hypot((x - 272) / 74, (y - 188) / 48), 1.1 - math.hypot((x - 78) / 42, (y - 158) / 30), 0.9 - math.hypot((x - 158) / 24, (y - 172) / 24), 0.8 - math.hypot((x - 180) / 150, (y - 52) / 26))


for kinds, tries, least in (("fir", 2600, 0.12), ("big", 260, -0.2), ("fir", 400, 0.0), ("round", 500, -0.5), ("bush", 420, -9), ("shroom", 700, 0.2)):
    for _ in range(tries):
        x, y = int(rng.integers(12, W - 12)), int(rng.integers(20, H - 12))
        if wood(x, y) > least and (kinds != "bush" or rng.random() < 0.35):
            put({"fir": FIR, "big": (CORAL, GOLD, LILAC)[int(x / 70 + y / 90) % 3], "round": ROUND, "bush": BUSH, "shroom": SHROOM}[kinds], x, y, tight=kinds in ("fir", "big", "round"))
FLOWERS = [("R", "l"), ("w", "l"), ("n", "m"), ("j", "R")]
for i in range(900):
    x, y = int(rng.integers(8, W - 8)), int(rng.integers(8, H - 8))
    if isle[y, x] in "Gh" and road[y, x] > 10 and not full[y - 3:y + 1, x - 1:x + 2].any() and math.sin(x / 13) + math.sin(y / 11 + x / 40) > 0.3:
        a, b = FLOWERS[int(x / 40 + y / 34) % 4]
        put([f".{a}.", f"{a}{b}{a}", f".{a}.", ".d."], x, y)
    elif i % 3 == 0 and isle[y, x] in "Gh" and not full[y, x]:
        stamp(["d..d", ".dd."], x, y)
for y, x, rows, wide in sorted(things, key=lambda t: t[:2]):
    if len(rows) > 4 and len(rows[0]) > 5:
        shadow(x + 2, y, wide, 3)
    stamp(rows, x, y)
stamp(STUMP, 152, 168)
for x, y in ((122, 268), (160, 258), (130, 282)):
    stamp([".DDDD.", "DGhGGD", "DGG.GD", ".DDDD."], x, y)
stamp(["P.P", "pRp", ".p."], 160, 255); stamp(["P.P", "pRp", ".p."], 130, 279)
for x, y in ((58, 236), (54, 274), (80, 272), (180, 398), (120, 396), (316, 300)):
    if isle[y, x] in "Ss":
        stamp([".p.", "PpP"], x, y)

used = sorted(set("".join("".join(r) for r in isle)) - {"."})
colors = {k: ink[k] for k in used}
if NIGHT:                                                        # around every lamp and lit window the colors of the day come back, dot by dot
    spare = iter("0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~")
    lamps = [(t[1], t[0] - 6, 27) for t in things if t[2] == pic(LAMP)] + [(t[1], t[0] + 1, 30) for t in things if len(t[2]) == len(pic(HOUSE))]
    glow_ = np.max([np.clip(1 - np.hypot(X - x, (Y - y) * 1.25) / r, 0, 1) for x, y, r in lamps], 0)
    lit = (glow_ * 1.5 > BAY + 0.02) & (isle != ".")
    for k in sorted(set(isle[lit]) - GLOWS):
        q = next(spare)
        colors[q] = "#%02X%02X%02X" % tuple(min(255, round(int(ink[k][i:i + 2], 16) * 0.55 + int(INK[k][i:i + 2], 16) * 0.45 * g)) for i, g in ((1, 1.12), (3, 0.95), (5, 0.62)))
        isle[lit & (isle == k)] = q
    kit.OWN.update(colors.values())

# ---- The camera: the badger stays, everything else goes the other way
REST = 1.6
total = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in WAYS)
speed, now, keys, facing, arrive = total / (L - len(STOPS) * REST), 0.0, [], [], []
for (x, y, look, who), pts in zip(STOPS, LEGS):
    arrive.append(now)
    keys.append((now, x, y)); facing.append((now, look, True))
    now += REST
    for a, b in zip(pts, pts[1:]):
        keys.append((now, *a))
        facing.append((now, "right" if b[0] > a[0] else "left" if b[0] < a[0] else "down" if b[1] > a[1] else "up", False))
        now += (abs(a[0] - b[0]) + abs(a[1] - b[1])) / speed
keys.append((L, *STOPS[0][:2]))
HX, HY = STOPS[0][:2]
way = [move("x", L, *[(t / L, (HX - x) * C) for t, x, y in keys], ease="line"), move("y", L, *[(t / L, (HY - y) * C) for t, x, y in keys], ease="line")]
for m, i in zip(way, (1, 2)):                                    # finer than move() rounds: over a map this large it would show
    m["keys"] = [[round(k[0] / L, 6), round((HX if i == 1 else HY) * C - k[i] * C, 3)] for k in keys]
at = lambda x, y: (round((x - HX) * C, 2), round((y - HY) * C, 2))
some = lambda rows, by=near_ink: {k: v for k, v in by.items() if k in set("".join(rows))}


def there(rows, x, y, depth=0.3, by=near_ink, hold=(0.5, 1), moves=(), **more):
    """Something that stands on the map."""
    return pixels(rows, some(rows, by), C, depth, AT, at(x, y + 1), hold, moves=[*way, *moves], **more)


layers = []
# ---- Out at sea
WAVE = [".EE...EE.", "E..E.E..E"]
for i, (x, y) in enumerate(((6, 150), (352, 214), (10, 330), (345, 350), (150, 428), (240, 432))):
    layers.append(there(WAVE, x, y, 0.05, {"E": ink["a" if NIGHT else "e"]}, moves=[move("x", 8, 0, 9, 0, phase=i * 0.31 % 1), move("alpha", 8, 0.1, 1, 0.1, phase=i * 0.31 % 1)]))
BOAT = pic("""
.......k........
.......kk.......
......kwRk......
.....kwwRRk.....
....kwwwRRRk....
...kwwwwRRRRk...
..kwwwwwRRRRRk..
..kkkkkkkkkkkk..
.......k........
kkkkkkkkkkkkkkkk
kBBBBBBBBBBBBbbk
.kwwwwwwwwwwwWk.
..kkkkkkkkkkkk..
EE.EEEEEEEEEE.EE
""")
layers.append(there(BOAT, 18, 262, 0.1, moves=[move("x", 24, -10, 14, -10), move("y", 4, 0, -2.25, 0)]))

# ---- The land, in four pieces that share a line, so that no gap can show
for y0 in (0, H // 2):
    for x0 in (0, W // 2):
        part = isle[y0:y0 + H // 2 + 1, x0:x0 + W // 2 + 1]
        rows = ["".join(r) for r in part]
        layers.append(pixels(rows, some(rows, colors), C, 0.2, AT, at(x0, y0), (0, 0), moves=way))
for i, (x, y, r) in enumerate(((128, 274, 6), (150, 268, 7), (300, 275, 5))):
    j, k = np.mgrid[-4:5, -8:9]
    m = np.abs(np.hypot(k / r, j / (r * 0.45)) - 1) < 0.17
    layers.append(there(["".join("E" if v else "." for v in q) for q in m], x, y, 0.22, moves=[move("alpha", 6, (0, 0), (0.25, 0.9), (0.6, 0), (1, 0), phase=i * 0.37)]))
DUCK = ["..kkk..", ".kwwwk.", ".kwkwkk", ".kwwYYY", "kkwwwkk", "kWwwwwk", ".kWWWk.", "E.EEE.E"]
layers.append(there(DUCK, 118, 276, 0.3, moves=[move("x", 12, 0, 27, 27, 0), move("y", 2, 0, -2.25, 0)]))


def shown(test):
    """An on and off that follows the round."""
    out = []
    for t, look, rest in facing:
        v = 1 if test(look, rest) else 0
        if not out or out[-1][1] != v:
            out.append((round(t / L, 4), v))
    return move("alpha", L, *out, (1, out[-1][1]), ease="step")


# ---- Neighbors: they wait, and jump for joy when the mail is there
def folk(who, t):
    idle, glad = NEAR[who]
    x, y = HOME[who]
    a, b = (t + 0.65) / L, (t + 2.6) / L
    on = move("alpha", L, (0, 0), (a, 1), (b, 0), (1, 0), ease="step")
    off = move("alpha", L, (0, 1), (a, 0), (b, 1), (1, 1), ease="step")
    j = 0.2 / L
    hop = [] if who in ("worm", "otter") else [move("y", L, (0, 0), (a, 0), (a + j, -9), (a + 2 * j, 0), (a + 3 * j, -9), (a + 4 * j, 0), (1, 0))]
    drift = [move("y", 4, 0, 2.25, 0)] if who == "otter" else []
    return [there(idle, x, y, 0.4, moves=[off, *drift]), there(glad, x, y, 0.4, moves=[on, *hop, *drift])]


for (x, y, look, who), t in zip(STOPS, arrive):
    if who in NEAR:
        layers += folk(who, t)

# ---- The badger, always in the same place
SHADE = ["..kkkkkkkk..", ".kkkkkkkkkk.", "..kkkkkkkk.."]
layers.append(pixels(SHADE, {"k": near_ink["k"]}, C, 0.45, AT, (0, 2.25), alpha=0.28))
for d, (still_, one, two) in WALK.items():
    if any(r and k == d for _, k, r in facing):
        layers.append(pixels(still_, some(still_), C, 0.5, AT, (0, 4.5), (0.5, 1), moves=[shown(lambda k, r, d=d: r and k == d)]))
    if any(not r and k == d for _, k, r in facing):
        for i, rows in enumerate((one, two)):
            layers.append(pixels(rows, some(rows), C, 0.5, AT, (0, 4.5), (0.5, 1), moves=[shown(lambda k, r, d=d: not r and k == d), move("alpha", 0.5, (0, 1 - i), (0.5, i), (1, i), ease="step")]))

# ---- The mail itself, and what it does to people
MAIL = pic("""
kkkkkkkkkk
kwkwwwwkwk
kwwkwwkwwk
kwwwRRwwwk
kwwwwwwwwk
kkkkkkkkkk
""")
HEART = pic("""
.kk.kk.
kRRkRRk
kRPRRRk
kRRRRRk
.kRRRk.
..kRk..
...k...
""")
for (x, y, look, who), t in zip(STOPS, arrive):
    hx, hy = HOME.get(who, (x, y))
    tall = len(NEAR[who][0]) if who in NEAR else 8 if who else 21
    a, b = ((x, y - 21), (hx, hy - tall - 1)) if who else ((x, y - 42), (x, y - 21))
    p, q, r = (t + 0.15) / L, (t + 0.75) / L, (t + 1.0) / L
    dx, dy = (b[0] - a[0]) * C, (b[1] - a[1]) * C
    layers.append(there(MAIL, *a, 0.6, moves=[move("alpha", L, (0, 0), (p, 0), (p + 0.002, 1), (q, 1), (r, 0), (1, 0)), move("x", L, (0, 0), (p, 0), (q, dx), (r + 0.01, dx), (r + 0.02, 0), (1, 0)), move("y", L, (0, 0), (p, 0), ((p + q) / 2, min(0, dy) - 14), (q, dy), (r + 0.01, dy), (r + 0.02, 0), (1, 0))]))
    if who:
        u, v = (t + 1.0) / L, (t + 2.6) / L
        layers.append(there(HEART, hx, hy - tall - 2, 0.6, moves=[move("alpha", L, (0, 0), (u, 0), (u + 0.005, 1), (v - 0.01, 1), (v, 0), (1, 0)), move("y", L, (0, 0), (u, 0), (v, -20), (v + 0.01, 0), (1, 0))]))

# ---- Butterflies by day, fireflies by night
for i, (x, y) in enumerate(((205, 160), (244, 206), (180, 312), (110, 222))):
    rows, by = ([".l.", "lwl", ".l."], {"l": "#E8FF9A", "w": "#FFFFE0"}) if NIGHT else (["P.P", "RkR", "p.p"] if i % 2 else ["w.w", "YkY", "j.j"], near_ink)
    kit.OWN.update(by.values())
    layers.append(there(rows, x, y, 0.6, by, moves=[move("x", 12, 0, 25, 7, -18, 0, phase=i * 0.17), move("y", 8, 0, -16, 5, -9, 0, phase=i * 0.29), *([move("alpha", 6, 0, 1, 0.2, 0, phase=i * 0.37 % 1)] if NIGHT else [move("scale", 0.5, 1, 0.8, 1)])]))

GROUND = ["#101B40", "#16305C"] if NIGHT else ["#2F8CB0", "#3796B6"]
MIST = "#0E1836" if NIGHT else "#1F6C8C"                         # the top of the map is lost in it, so that the time stands on something calm
kit.OWN.update((*GROUND, MIST))
write(__file__, layers, GROUND, [0, 1], L, still=round(arrive[2] + 1.3, 2), calm=(MIST, 0.28, 0.09, 0.985))
