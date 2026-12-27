"""The art of Pocket Post: everything on a grid of 16 dots, an outline and at most a few flat colors each, no soft shading."""
import numpy as np

INK = {
 "k": "#201838", "w": "#FFFFFF",
 "K": "#4C4670", "L": "#7A74A4",                                 # Socks
 "t": "#A87C58", "T": "#D8B088", "u": "#6C4838",                 # Tiny
 "e": "#FFD840", "p": "#FF9CB0", "r": "#E04860", "R": "#FF7888",
 "g": "#48B068", "G": "#90DC78", "h": "#C4F0A0", "d": "#207860",
 "s": "#F0CC88", "S": "#FFF0C0", "o": "#C88850",
 "a": "#4098E8", "A": "#80D0FF", "E": "#D0F4FF",
 "y": "#F0A020", "Y": "#FFDC58",
 "m": "#9868D0", "M": "#D0A0F8", "b": "#905830", "B": "#D09058",
 "i": "#A0A0C0", "l": "#FFF080", "z": "#FFF8B0", "Z": "#FFD850",
}


def rows(text):
    r = [q.strip() for q in text.strip().splitlines()]
    w = max(map(len, r))
    return [q.ljust(w, ".") for q in r]


both = lambda text: [q + q[::-1] for q in rows(text)]             # drawn is the left half
flip = lambda r: [q[::-1] for q in r]
swap = lambda r, a, b: [q.translate(str.maketrans(a, b)) for q in r]

# ---- Two cats: body without feet, then the feet of each step
FRONT = """
.kk.....
kKKk....
kKpKkkkk
kKKKKKKK
kKKKKKKK
kKKKKKKK
kKeeeKKK
kKekkKKK
kKekkKww
.kKKKwwp
..kkKwww
.kRRRRRR
.kKKKKww
.kKKKKww
"""
BACK = """
.kk.....
kKKk....
kKKKkkkk
kKLKKKKK
kKKKKKKK
kKKKKKKK
kKKKKKKK
kKKKKKKK
kKKKKKKK
.kKKKKKK
..kkkkkk
.kRRRRRR
.kKKKKkL
.kKKKKkK
"""
SIDE = """
...kk...kk......
..kKKk.kKKk.....
..kKKKkKpKk.....
.kKKKKKKKKKk....
.kKLKKKKKKKKk...
.kKKKKKKKKKKk...
.kKKKKKKeeekk...
.kKKKKKKeekkKk..
.kKKKKKKeekkwk..
.kKKKKKKKKwwpk..
..kkKKKKKwwwk...
kkkRRRRRRRkk....
KKkKKKKKwwk.....
kKKKKKKKwwk.....
"""
FEET = {"front": ([".kwwkkkkkkkkwwk.", "..kk........kk.."][:2], [".kwwkkkKKkkk.k..", "..kk...kwwk....."], ["..k.kkkKKkkkwwk.", ".....kwwk...kk.."]),
        "side": ([".kwwkkkkwwk.....", "..kk....kk......"], ["..kwwkkwwk......", "...kk..kk......."], ["kwwkkKkkkwwk....", ".kk......kk....."])}


def cat(body, feet):
    b = rows(body) if len(rows(body)[0]) > 8 else both(body)
    return [b + f for f in FEET[feet]]


def tabby(r, side=False, back=False):
    """Tiny: brown with stripes and a white face."""
    r = swap(r, "KLRe", "tTaG")
    for y, x in ((3, 7), (3, 8), (4, 5), (4, 10), (4, 7), (4, 8), (5, 5), (5, 10)) if not side else ((3, 5), (3, 8), (4, 5), (4, 8), (5, 5), (8, 2), (8, 3), (12, 3), (12, 5)):
        if r[y][x] in "tT":
            r[y] = r[y][:x] + "u" + r[y][x + 1:]
    if back:
        for y, x in ((7, 4), (7, 11), (8, 6), (8, 9), (12, 5), (12, 10), (13, 7), (13, 8)):
            r[y] = r[y][:x] + "u" + r[y][x + 1:]
    elif not side:
        for y, a, b in ((7, 6, 10), (8, 5, 11), (9, 4, 12)):
            r[y] = r[y][:a] + "".join("w" if c == "t" else c for c in r[y][a:b]) + r[y][b:]
    return r


SOCKS = {"down": cat(FRONT, "front"), "up": cat(BACK, "front"), "right": cat(SIDE, "side")}
TINY = {"down": [tabby(r) for r in SOCKS["down"]], "up": [tabby(r, back=True) for r in SOCKS["up"]], "right": [tabby(r, True) for r in SOCKS["right"]]}
for c in (SOCKS, TINY):
    c["left"] = [flip(r) for r in c["right"]]

# ---- Neighbors
FROG = both("""
..kkk...
.kwwwk..
.kwkwkkk
.kwkwkGG
kGGGGGGG
kGGGGGGG
kGpGkGGG
kGGGGkkk
.kGGGGGG
..kkhhhh
.kGkhhhh
.kGGkhhh
.kGGkkkk
..kkk...
""")
BUNNY = both("""
...kkk..
..kwwwk.
..kwpwk.
..kwpwk.
..kwpwk.
..kwwwkk
.kwwwwww
kwwwwwww
kwwkwwww
kwwkwwww
kwppwwkk
.kwwwwww
..kkkwww
..kMMMMM
..kwMMMM
..kwwkkk
...kk...
""")
CHICK = both("""
.......k
......kY
....kkYY
..kkYYYY
.kYYYYYY
.kYYYYYY
kYYkYYYY
kYYkYYyy
kYppYYyy
kYYYYYYY
kyYYYYYY
kyyYYYYY
.kyYYYYY
..kkyyyy
....kkkk
.....yy.
""")
BEAR = both("""
..kkk...
.kBBBk..
.kBpBkkk
.kBBBBBB
.kBBBBBB
kBBBBBBB
kBBkBSSS
kBBkSSSk
kBppSSSk
.kBBBSSS
..kkBBBB
.kBkaaaa
.kBBaawa
..kkaaaa
...kBBkk
...kkk..
""")
MOUSE = both("""
..kkkk..
.kiiiik.
kiippiik
kiippiik
kiiiiiii
.kkiiiii
..kiiiii
..kikiii
..kikiiw
..kppiwp
...kiiww
...kkkii
..kYYYYY
..kiYYYY
..kkkiik
....kkk.
""")
NEIGHBORS = {"frog": FROG, "bunny": BUNNY, "chick": CHICK, "bear": BEAR, "mouse": MOUSE}


# ---- Shapes with an outline and flat light
def canvas(w, h):
    y, x = np.mgrid[0:h, 0:w]
    return np.full((h, w), ".", "<U1"), x + 0.5, y + 0.5


def lay(c, m, color, edge="k"):
    """A filled shape with a line of one dot around it."""
    p = np.pad(m, 1)
    inner = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    c[m] = edge
    c[inner] = color
    return inner


oval = lambda x, y, a, b, r, q: ((x - a) / r) ** 2 + ((y - b) / q) ** 2 < 1
text = lambda c: ["".join(r) for r in c]


def drop(c, sprite, x, y):
    for j, r in enumerate(sprite):
        for i, v in enumerate(r):
            if v != "." and 0 <= y + j < c.shape[0] and 0 <= x + i < c.shape[1]:
                c[y + j, x + i] = v


DOOR = rows("""
.kkkkkkkk.
kbBBBBBBbk
kbBkkkkBbk
kbBkzZkBbk
kbBkkkkBbk
kbBBBBBBbk
kbBBBBBYbk
kbBBBBBBbk
kbBBBBBBbk
kbBBBBBBbk
kbbbbbbbbk
kiiiiiiiik
""")
PANE = rows("""
kkkkkkkkk
kwwwkwwwk
kwzzkzZwk
kwzZkZZwk
kkkkkkkkk
kwZZkZZwk
kwwwkwwwk
kkkkkkkkk
kGrGYGrGk
.kkkkkkk.
""")


def cottage(light, dark, chimney=36, wide=48, sign=False, attic=True):
    """A small house from the front: a roof with rows of tiles, a gable over the door, a plastered wall on a stone foot."""
    h = 46
    c, x, y = canvas(wide, h)
    m = wide / 2
    lay(c, (np.abs(x - chimney) < 4) & (y > 1) & (y < 16), "i")   # the chimney
    c[2:4, chimney - 5:chimney + 5] = "k"; c[3, chimney - 4:chimney + 4] = "w"
    n = lay(c, (np.abs(x - m) < m - 3) & (y > 22) & (y < h), "S")
    c[n & (y < 29)] = "s"
    c[n & (y > h - 6)] = "i"
    c[n & (np.abs(y - (h - 5.5)) < 0.6)] = "k"
    slope = np.clip((25 - y) * 0.42, 0, 9)                        # the roof gets narrower to the top
    n = lay(c, (np.abs(x - m) < m - slope) & (y > 5) & (y < 27), light)
    for k, row in enumerate(range(10, 26, 4)):
        c[n & (np.floor(y) == row)] = dark
        c[n & (np.floor(y) < row) & (np.floor(y) > row - 3) & (np.floor(x + 3 * (k % 2)).astype(int) % 6 == 0)] = dark
    c[n & (np.floor(y) == 6)] = "w"
    c[n & (y > 24)] = dark
    if attic:                                                    # the gable
        g = (np.abs(x - m) < (y - 9) * 0.95) & (y > 9) & (y < 28) & (np.abs(x - m) < 13)
        n = lay(c, g, light)
        i = lay(c, (np.abs(x - m) < (y - 14) * 0.95) & (y > 14) & (y < 28) & (np.abs(x - m) < 9), "S")
        lay(c, oval(x, y, m, 23, 3.2, 3.2), "Z")
    if sign:                                                     # a letter over the door
        lay(c, (np.abs(x - m) < 11) & (y > 14) & (y < 28), "w")
        drop(c, MAIL, int(m) - 5, 18)
    drop(c, DOOR, int(m) - 5, h - 12)
    drop(c, PANE, 5, h - 17); drop(c, PANE, wide - 14, h - 17)
    return text(c)


MAIL = rows("""
kkkkkkkkkkk
kwkwwwwwkwk
kwwkwwwkwwk
kwwwkRkwwwk
kwwwwwwwwwk
kkkkkkkkkkk
""")
HOUSES = {"post": cottage("R", "r", 46, 56, sign=True, attic=False), "teal": cottage("A", "a"), "plum": cottage("M", "m", 11), "gold": cottage("Y", "y"), "leaf": cottage("G", "g", 11, attic=False), "clay": cottage("B", "b", attic=False)}

# ---- What grows
TREE = both("""
.....kkk
...kkGGh
..kGGhhh
.kGGhhGG
.kGhhGGG
kGGhGGGG
kGGGGGGG
kGGGGGgG
kgGGGGGG
kgGGgGGG
.kggGGGg
.kgggggg
..kkgggg
....kkkk
....d.kB
...dddkb
""")
FIR = both("""
.......k
......kG
.....kGG
.....kGg
....kGGG
...kGGgg
...kkgGG
...kGGGG
..kGGGgg
.kGGgggg
.kkkgGGG
..kGGGGG
.kGGgggd
.kkggddd
...kkkkk
...dddkb
""")
PALM = both("""
..kkk...
.kGGGkkk
kGhhGGkG
kGkkGGGG
kk.kkGGG
..kGGkkG
.kGGk.kB
.kGk..kB
.kk...kb
......kB
......kb
......kB
.....kkB
.....kBb
...ddkkk
....dddd
""")
BUSH = both("""
........
........
........
...kkk..
.kkGGGkk
kGGhGGGG
kGhGGGGG
kGGGGrGG
kGrGGGGg
kgGGGGGG
kggGGrGg
.kkggggg
...kkkkk
..dddddd
""")
BLOOM = rows("""
..rr............
.rllr...........
.rllr...........
..rr............
...g......rr....
.g.g.g...rllr...
..ggg....rllr...
..........rr....
...........g....
....rr...g.g.g..
...rllr...ggg...
...rllr.........
....rr..........
.....g..........
...g.g.g........
....ggg.........
""")
GRASS = rows("""
................
...g............
.g.g.g..........
..ggg...........
................
................
................
...........g....
.........g.g.g..
..........ggg...
................
................
....g...........
..g.g.g.........
...ggg..........
................
""")
FENCE = rows("""
................
..kk......kk....
.kwwk....kwwk...
.kwwk....kwwk...
kkwwkkkkkkwwkkkk
wwwwwwwwwwwwwwww
kkwwkkkkkkwwkkkk
.kwwk....kwwk...
kkwwkkkkkkwwkkkk
wwwwwwwwwwwwwwww
kkwwkkkkkkwwkkkk
.kiik....kiik...
.kkkk....kkkk...
..dddd....dddd..
""")
LAMP = both("""
.......k
.....kkK
....kKKK
....kkkk
....kZzz
....kZzz
....kZZz
....kkkk
.....kKK
......kK
......kK
......kK
......kK
.....kKK
.....kkk
....dddd
""")
PUMPKIN = both("""
......kg
...kkkkg
.kkYYkyy
kYYYkYYy
kYlkYYYY
kYYkYYYY
kyYkyYYY
.kyykyyy
..kkkkkk
""")
WAVE = rows("""
................
..EEE...........
.E...E..........
................
................
..........EEE...
.........E...E..
................
................
................
...EEE..........
..E...E.........
................
............EEE.
...........E...E
................
""")
HEART = rows("""
.kk.kk.
kRRkRRk
kRwRRRk
kRRRRRk
.kRRRk.
..kRk..
...k...
""")
SAIL = both("""
.......k
......kk
.....kRk
....kRRk
...kRRRk
..kRRRRk
.kRRRRRk
.kkkkkkk
kkkkkkkk
kBBBBBBB
.kbbbbbb
..kkkkkk
.EE..EEE
""")
