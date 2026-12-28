"""Four styles with a hand of their own: Doodle, Pixel, Neon and Frosted Glass. The first and third are layers, the others are pictures."""
from pen import *
from PIL import Image
from drawing import Drawings, over, picture, solid

# ---- Doodle: a pen on paper, and chalk on a board at night. Every line is drawn twice, the color never quite meets it.
def doodle(seed, fills, lines, more=()):
    out = []
    for i, (d, c) in enumerate(fills):
        out.append(F(hand(d, seed + i, .8), "w"))
    for i, (d, c) in enumerate(fills):
        if c:
            out.append(F(hand(d, seed + 40 + i, 1.6), c, move=(3.5, 3)))
    for i, d in enumerate(lines):
        out += [L(hand(d, seed + 80 + i, .75), "k", 4.2), L(hand(d, seed + 120 + i, 1.3), "k", 1.7)]
    return [G(out + [L(hand(d, seed + 200 + i, .6), "k", 3.4) for i, d in enumerate(more)], size=.95)]


_set, _rec = "M30 50C26 62 20 72 16 90H92C88 72 82 62 78 50Z", "M10 44C4 24 22 14 54 14S104 24 98 44C92 49 82 48 78 44L76 34C64 30 44 30 32 34L30 44C26 48 16 49 10 44Z"
_bub, _cam = "M18 18C40 12 72 12 92 18C100 34 99 54 92 70C78 76 60 77 46 76L26 95L28 74C22 73 18 72 14 70C8 52 9 34 18 18Z", "M10 34L30 32L38 18H68L76 32L98 34L96 90H12Z"
_env, _pol = "M8 24L100 20L102 86L10 90Z", "M16 12L90 8L96 94L20 98Z"
_map, _cal = "M8 26L36 16L70 28L100 18V84L70 96L38 84L8 94Z", "M12 20L96 18L98 96L10 98Z"
_cloud = "M28 74C12 74 6 62 10 52C14 42 24 40 30 42C30 28 42 20 54 22C66 22 74 30 76 40C90 36 102 46 100 58C98 70 90 74 80 74Z"
_pad = "M32 32C46 28 62 28 76 32C92 34 98 48 102 70C104 88 96 96 88 92C80 88 78 80 72 74H36C30 82 28 90 18 93C8 96 4 84 6 70C10 48 16 34 32 32Z"
DOOD = dict(
    phone=doodle(1, [(_set, "a"), (_rec, "b")], [_set, _rec, ring(54, 69, 13), "M54 69V68.500"], ["M96 58q10 4 4 10t4 10t-4 10", "M46 62V61M62 62V61M54 58V57M46 76V75M62 76V75M54 80V79"]),
    messages=doodle(11, [(_bub, "a")], [_bub, "M56 58C44 50 38 42 42 35C46 29 53 31 56 38C59 31 67 29 71 35C74 42 68 50 56 58Z"], ["M100 6L96 12M106 16L100 18M90 2L89 8"]),
    mail=doodle(21, [(_env, "a"), ("M8 24L54 60L100 20Z", "b")], [_env, "M8 24L52 60C55 62 57 61 60 58L100 20"], ["M10 88L38 52M101 85L72 48", "M16 6C24 2 30 10 38 6S52 2 58 7"]),
    camera=doodle(31, [(_cam, "a"), (ring(54, 60, 21), "b")], [_cam, ring(54, 60, 21), ring(54, 60, 11)], ["M84 44H90", "M22 24V28M88 6L82 14M98 12L90 18M78 2L77 9", "M10 48H32M76 48H97"]),
    photos=doodle(41, [(_pol, None), ("M26 20L82 17L85 70L28 73Z", "a")], [_pol, "M26 20L82 17L85 70L28 73Z", "M27 66L44 44L58 62L68 52L84 68", ring(68, 33, 6)], ["M42 85C50 80 56 90 64 84S74 82 78 84", "M44 4L66 2L67 14L45 15Z"]),
    maps=doodle(51, [(_map, "a")], [_map, "M36 16L38 84M70 28V96"], ["M18 78L20 74M24 68L27 65M34 62L39 61M46 62L51 64M57 63L61 59", "M66 46L84 62M84 45L66 63M67 47L83 61", "M16 38C20 34 24 42 28 37", "M46 34l5-7l5 8"]),
    calendar=doodle(61, [(_cal, None), ("M12 20L96 18L97 40L12 42Z", "a")], [_cal, "M12 42L97 40", "M32 10V28M54 9V27M76 9V26", ring(68, 70, 13)], ["M26 56V55M42 56V55M26 70V69M42 70V69M26 85V84M42 85V84M68 71V69"]),
    clock=doodle(71, [(ring(54, 58, 37), "a"), (ring(25, 20, 12), "b"), (ring(83, 20, 12), "b")], [ring(54, 58, 37), "M16 28C14 16 24 8 36 12M92 28C94 16 84 8 72 12", "M54 36L55 58L70 66", "M30 88L22 100M78 88L86 100"], ["M54 28V27M84 58H83M54 88V87M25 58H24"]),
    music=doodle(81, [(ring(28, 80, 16), "a"), (ring(78, 70, 16), "a"), ("M44 30L94 16V32L44 47Z", "b")], [ring(28, 80, 16), ring(78, 70, 16), "M44 79V30L94 16V69", "M44 46L94 32"], ["M12 40C16 34 20 44 24 38", "M8 20L18 24M10 26L16 17", "M100 88C104 84 100 94 106 92"]),
    weather=doodle(91, [(_cloud, "a")], [_cloud, "M32 82L27 92M52 82L47 96M72 82L67 92"], ["M44 52V51M62 52V51M47 59C51 63 55 63 59 59", "M88 80L84 88M88 8L85 16M102 20L94 24M74 6L74 13"]),
    settings=doodle(101, [(cog(50, 56, 44, 33, 8, .5, .72), "a"), (ring(50, 56, 14), "w")], [cog(50, 56, 44, 33, 8, .5, .72), ring(50, 56, 14)], [arc(50, 56, 23, 190, 270), "M94 10C100 14 102 20 101 27M95 28L101 28L104 22"]),
    games=doodle(111, [(_pad, "a")], [_pad, "M34 46V64M25 55H43", ring(70, 60, 5.5), ring(83, 49, 5.5)], ["M54 28C52 18 60 18 62 12S70 6 76 8", "M50 46H58"]))
DOOD_C = dict(phone=("#FF8F7A", "#FFC94F"), messages=("#8CC4FF",), mail=("#FFE19A", "#FF9F9F"), camera=("#C3A9FF", "#8FE0E8"), photos=("#A2E2F5",), maps=("#A9E29A",), calendar=("#FF9FA8",), clock=("#FFD36A", "#FF9A7A"), music=("#F5A3DC", "#C3A9FF"), weather=("#A5D3FF",), settings=("#A9C6D8",), games=("#8FE0C8",))
DOOD_N = dict(phone=("#E2574A", "#F09A1A"), messages=("#2F6DB8",), mail=("#F09A1A", "#E2504F"), camera=("#6D4CC0", "#217F8C"), photos=("#247A98",), maps=("#3D8436",), calendar=("#BA3F50",), clock=("#F09A1A", "#E8603A"), music=("#A33C88", "#6D4CC0"), weather=("#3068A8",), settings=("#42687E",), games=("#21806A",))

# ---- Neon: bent tubes on dark glass that is cut round them. The light stays close to the tube.
def neon(body, *tubes):
    out = [L(d, "e", 20) for d, _ in tubes] + ([L(body, "e", 18)] if body else [])                       # the edge of the glass, so it is seen on a dark home
    out += [L(d, "k", 17) for d, _ in tubes] + ([F(body, "k"), L(body, "k", 15)] if body else [])
    out += [L(d, c, w, solid=q) for d, c in tubes for w, q in ((12, .16), (8.5, .30))]
    out += [L(d, c, 5) for d, c in tubes] + [L(d, "#FFFFFF", 1.700, solid=.9) for d, _ in tubes]
    return [G(out, size=.93)]


_h = "M30 30C36 28 44 27 54 27C80 27 96 40 96 60V70C96 75 93 78 88 78H76C71 78 68 75 68 70V60C60 57 48 57 40 60V70C40 75 37 78 32 78H20C15 78 12 75 12 70V60C12 50 16 42 22 36"
NEON = dict(
    phone=[G(neon(_h, (_h, "g")), -135, (-3, 4)), *neon("M68 26L70 9C87 12 97 22 100 39L83 41Z", ("M68 26C76 28 81 33 83 41", "p"), ("M70 9C87 12 97 22 100 39", "p"))],
    messages=neon("M30 12H78C90 12 98 20 98 32V60C98 72 90 80 78 80H52L30 98V80C18 80 10 72 10 60V32C10 20 18 12 30 12Z", ("M62 80H78C90 80 98 72 98 60V32C98 20 90 12 78 12H30C18 12 10 20 10 32V60C10 72 18 80 30 80V98L50 82", "c"), ("M54 65C38 54 32 46 35 38C38 30 49 31 54 40C59 31 70 30 73 38C76 46 70 54 60 61", "p")),
    mail=neon("M20 88C14 88 10 84 10 78V32C10 26 14 22 20 22H88C94 22 98 26 98 32V78C98 84 94 88 88 88Z", ("M48 88H20C14 88 10 84 10 78V32C10 26 14 22 20 22H88C94 22 98 26 98 32V78C98 84 94 88 88 88H60", "p"), ("M20 34L48 57C52 60 56 60 60 57L88 34", "c")),
    camera=neon("M22 91C15 91 10 86 10 79V44C10 37 15 32 22 32H31L39 18H69L77 32H86C93 32 98 37 98 44V79C98 86 93 91 86 91Z", ("M46 91H22C15 91 10 86 10 79V44C10 37 15 32 22 32H31L39 18H69L77 32H86C93 32 98 37 98 44V79C98 86 93 91 86 91H58", "v"), (arc(54, 60, 17, 20, 372), "y"), ("M83 46H84", "p")),
    photos=neon("M26 97C17 97 11 91 11 82V26C11 17 17 11 26 11H82C91 11 97 17 97 26V82C97 91 91 97 82 97Z", ("M48 97H26C17 97 11 91 11 82V26C11 17 17 11 26 11H82C91 11 97 17 97 26V82C97 91 91 97 82 97H60", "c"), ("M22 80L40 54L54 72L66 58L86 80", "g"), (arc(68, 36, 9, 30, 380), "y")),
    maps=neon("M54 10C74 10 88 25 88 42C88 60 70 72 54 92C38 72 20 60 20 42C20 25 36 10 54 10Z", ("M60 86L54 94C38 72 20 60 20 42C20 24 36 10 54 10S88 24 88 42C88 56 78 66 68 77", "r"), (arc(54, 42, 12, 200, 552), "y"), ("M28 88C18 91 14 95 14 98M80 88C90 91 94 95 94 98", "c")),
    calendar=neon("M24 97C16 97 11 92 11 84V32C11 24 16 19 24 19H84C92 19 97 24 97 32V84C97 92 92 97 84 97Z", ("M48 97H24C16 97 11 92 11 84V32C11 24 16 19 24 19H84C92 19 97 24 97 32V84C97 92 92 97 84 97H60M34 9V28M74 9V28", "o"), ("M22 43H86", "y"), ("M38 70L50 81L72 58", "g")),
    clock=neon(ring(54, 54, 43, False), (arc(54, 54, 43, 12, 366), "v"), ("M54 27V54", "c"), ("M54 55L73 66", "p")),
    music=neon("M40 43V28L92 15V33Z" + ring(26, 80, 13, False) + ring(78, 69, 13, False), ("M40 74V28L92 15V62", "p"), ("M52 43L80 36", "y"), (arc(26, 80, 13, 80, 420), "c"), (arc(78, 69, 13, 80, 420), "c")),
    weather=neon("M28 68C16 68 9 60 9 50S17 32 29 32C33 18 44 10 57 10C72 10 84 21 86 35C94 37 99 43 99 51C99 61 91 68 80 68Z", ("M38 69H28C16 69 9 61 9 50S17 32 29 32C33 18 44 10 57 10C72 10 84 21 86 35C94 37 99 43 99 51C99 61 91 69 80 69H72", "c"), ("M60 48L42 74H62L50 98", "y")),
    settings=neon(cog(54, 54, 45, 33, 6, .46, .7), (cog(54, 54, 45, 33, 6, .46, .7), "c"), (arc(54, 54, 14, 200, 545), "p")),
    games=neon("M34 28H74C88 28 95 38 97 52L100 76C100 86 95 91 88 91C81 91 77 87 73 82L68 76H40L35 82C31 87 27 91 20 91C13 91 8 86 8 76L11 52C13 38 20 28 34 28Z", ("M58 27H74C88 27 95 38 97 52L100 76C100 86 95 92 88 92C81 92 77 87 73 82L68 76H40L35 82C31 87 27 92 20 92C13 92 8 86 8 76L11 52C13 38 20 27 34 27H46", "g"), ("M34 42V60M25 51H43", "p"), ("M70 58H70.500", "y"), ("M82 46H82.500", "c")))

# ---- Pixel: 24 by 24 dots, all of one size, lit from above. The dark line round it is one dot as well.
class Dots:
    def __init__(self, **c):
        self.a = np.full((24, 24), " "); self.c = c

    def r(self, x, y, w, h, c, cut=0):
        for j in range(h):
            for i in range(w):
                if min(i, w - 1 - i) + min(j, h - 1 - j) >= cut:
                    self.a[y + j, x + i] = c
        return self

    def d(self, x, y, r, c):
        q, p = np.mgrid[0:24, 0:24]; self.a[(p + .5 - x) ** 2 + (q + .5 - y) ** 2 <= r * r] = c; return self

    def s(self, x, y, rows):
        for j, t in enumerate(rows.split("/")):
            for i, c in enumerate(t):
                if c != ".":
                    self.a[y + j, x + i] = c
        return self

    def draw(self, job, px, dark):
        a = self.a; o = np.zeros((24, 24, 4), np.uint8); at = lambda y, x: a[y, x] if 0 <= y < 24 and 0 <= x < 24 else " "
        tone = lambda c, k: [int(np.clip(v * k if k < 1 else v + (255 - v) * (k - 1), 0, 255)) for v in (int(c[i:i + 2], 16) for i in (1, 3, 5))] + [255]
        for y in range(24):
            for x in range(24):
                c = a[y, x]
                if c == " ":
                    if any(at(y + q, x + p) != " " for q, p in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                        o[y, x] = tone("#1B1A3A", 1)
                    continue
                k = 1
                if c.isupper():                                   # a body: light on its upper edge, shade on its lower and right one
                    k = .76 if at(y + 1, x) == " " or at(y, x + 1) == " " else 1.42 if at(y - 1, x) == " " or at(y, x - 1) == " " else 1
                o[y, x] = tone(self.c[c], k)
        on = np.pad(o[..., 3] > 0, 1); g = np.zeros((26, 26, 4), np.uint8); g[1:-1, 1:-1] = o
        near = on | np.roll(on, 1, 0) | np.roll(on, -1, 0) | np.roll(on, 1, 1) | np.roll(on, -1, 1); g[near & ~on] = tone(EDGE, 1); o = g      # a light line outside of the dark one, so it is seen on a dark home without a soft edge
        n = max(1, px // 27); im = Image.fromarray(o).resize((26 * n, 26 * n), Image.NEAREST); l, t, r, b = Image.fromarray(o).getchannel("A").getbbox()
        out = Image.new("RGBA", (px, px)); e = (px - 27 * n) // 2; out.paste(im, (e + (27 - l - r) // 2 * n, e + (27 - t - b) // 2 * n)); return out      # always on the same grid


W, K = "#FFFFFF", "#1B1A3A"
EDGE = "#F4F1FF"
PIX = dict(
    phone=Dots(A="#35CF7C", y="#FFC93C").s(2, 4, "..AAAA/.AAAAAA/AAAAAAA/AAAAAAA/AAAAAA/AAAAA/.AAAA/.AAAAA/..AAAAA/..AAAAAA..AA/...AAAAAAAAAAA/....AAAAAAAAAAAA/.....AAAAAAAAAAA/......AAAAAAAAAA/........AAAAAAA/..........AAAA").s(12, 3, "yyyyy.../yyyyyyy./....yyyy/......yy/......yy/......yy"),
    messages=Dots(A="#4A92FF", B="#FF7DB0", w=W).r(9, 9, 14, 10, "B", 1).s(17, 19, "BBB/.BB/..B").r(1, 2, 17, 12, "A", 1).s(3, 14, "AAAA/AAA/AA/A").r(4, 7, 2, 2, "w").r(8, 7, 2, 2, "w").r(12, 7, 2, 2, "w"),
    mail=Dots(A="#FFF0D0", r="#F2555A", s="#E2C491", y="#FFC93C").r(1, 4, 22, 16, "A").s(1, 4, "rrrrrrrrrrrrrrrrrrrrrr/.rrrrrrrrrrrrrrrrrrrr./..rrrrrrrrrrrrrrrrrr../...rrrrrrrrrrrrrrrr.../....rrrrrrrrrrrrrr..../.....rrrrrrrrrrrr...../......rrrrrrrrrr....../.......rrrrrrrr......./........rrrrrr......../..ss.....rrrr.....ss../.ss................ss./ss..................ss").r(10, 11, 4, 4, "y", 1),
    camera=Dots(A="#FF9440", v="#6B4FD8", w=W, k="#2A2850", c="#4FD0F0", y="#FFD84D", Y="#FFD84D").r(8, 2, 8, 4, "A").r(2, 4, 4, 2, "Y").r(1, 6, 22, 15, "A", 1).r(1, 15, 22, 3, "v").d(12, 13, 6, "w").d(12, 13, 4.6, "k").d(12, 13, 2.6, "c").r(10, 11, 1, 1, "w").r(19, 8, 2, 2, "y"),
    photos=Dots(A=W, b="#7FD4FF", g="#35B96B", d="#239050", y="#FFC93C").r(1, 2, 22, 20, "A").r(3, 4, 18, 13, "b").r(15, 6, 3, 3, "y").s(3, 9, ".....gg/....gggg/...ggggdd/..ggggdddd...dd/.ggggdddddd.dddd/ggggddddddddddddd/gggddddddddddddddd").r(3, 16, 18, 1, "d"),
    maps=Dots(A="#7FDB7A", b="#5BBF62", y="#FFE08A", R="#F2474F", w=W).s(1, 8, "AAAAA.....bbbbb......./AAAAAAbbbbbbbbbAAAAAA./AAAAAAbbbbbbbbbAAAAAAA/AAAAAAbbbbbbbbbAAAAAAA/AAAAAAbbbbbbbbbAAAAAAA/yyAAAAbbbbbbbbbAAAAAyy/AyyyAAbbbbbbbbbAAAyyyA/AAAyyybbbbbbbyyyyyyAAA/AAAAAAyyyyyyyybbAAAAAA/AAAAAAbbbbbbbbbAAAAAAA/AAAAAAbbbbbbbbbAAAAAAA/AAAAAAbbbbbbbbbAAAAAAA/.AAAAAbbbbbbbbbAAAAAAA/......bbbbb.....AAAAAA").s(8, 1, "..RRRR/.RRRRRR/RRRwwRRR/RRwwwwRR/RRwwwwRR/RRRwwRRR/RRRRRRRR/.RRRRRR/.RRRRRR/..RRRR/..RRRR/...RR/...RR"),
    calendar=Dots(A=W, r="#F2555A", q="#FF8A8A", Y="#FFC93C", s="#B8C4DE", b="#4A92FF").r(1, 3, 22, 19, "A").r(1, 3, 22, 6, "r").r(1, 3, 22, 1, "q").r(5, 1, 3, 5, "Y").r(16, 1, 3, 5, "Y").r(3, 11, 3, 3, "s").r(8, 11, 3, 3, "s").r(13, 11, 3, 3, "s").r(18, 11, 3, 3, "s").r(3, 16, 3, 3, "s").r(8, 16, 3, 3, "b"),
    clock=Dots(A="#8C6CFF", w=W, s="#D6DDF0", k=K, r="#F2474F").d(12, 12, 10.6, "A").d(12, 12, 7.700, "s").d(11.500, 11.500, 7, "w").r(11, 6, 2, 7, "k").r(13, 12, 4, 2, "k").r(11, 12, 2, 2, "r"),
    music=Dots(A="#FF6FB0", b="#C93C8A").s(3, 1, "...............AAAA/...........AAAAAAAA/.......AAAAAAAAAAAA/....AAAAAAAAAAAAAAA/....AAAAAAAAAAAbbAAA/....AAAAAAAbbbb..AAA/....AAAbbbbb.....AAA/....AAA..........AAA").r(7, 9, 3, 9, "A").r(19, 8, 3, 7, "A").r(2, 16, 8, 6, "A", 2).r(14, 13, 8, 6, "A", 2),
    weather=Dots(A="#EAF4FF", Y="#FFC93C", o="#FF9F2E").d(16, 8, 6.2, "Y").d(9, 14, 5.200, "A").d(5.500, 17, 4.500, "A").r(5, 15, 14, 7, "A").d(13.5, 16, 3.500, "A").d(18, 17.500, 4.500, "A"),
    settings=Dots(A="#7FA3CC", w=W, y="#FF9A3C").d(12, 12, 8.600, "A").r(9, 1, 6, 22, "A").r(1, 9, 22, 6, "A").r(3, 3, 4, 4, "A", 1).r(17, 3, 4, 4, "A", 1).r(3, 17, 4, 4, "A", 1).r(17, 17, 4, 4, "A", 1).d(12, 12, 4.300, "w").d(12, 12, 2.300, "y"),
    games=Dots(A="#36C9BE", w=W, y="#FFC93C", r="#F2474F", b="#4A5BE0", k=K).s(1, 5, "...AAAAAAAAAAAAAAAA/..AAAAAAAAAAAAAAAAAA/.AAAAAAAAAAAAAAAAAAAA/.AAAAAAAAAAAAAAAAAAAA/AAAAAAAAAAAAAAAAAAAAAA/AAAAAAAAAAAAAAAAAAAAAA/AAAAAAAAAAAAAAAAAAAAAA/AAAAAAAAAAAAAAAAAAAAAA/AAAAAAAAAAAAAAAAAAAAAA/AAAAAA..........AAAAAA/AAAAA............AAAAA/AAAA..............AAAA/.AA................AA").s(4, 7, "..ww/..ww/wwwwww/wwwwww/..ww/..ww").r(17, 7, 2, 2, "y").r(14, 10, 2, 2, "r").r(18, 11, 2, 2, "b"))

# ---- Frosted Glass: something bright stands behind a frosted piece. Its shape and the colors behind it belong to the app.
GLASS = dict(                                                   # behind, the pane, what is on it
    phone=([C(76, 34, 28, "a"), C(24, 84, 16, "b")], "M18.0 20.2C22.7 8.6 35.4 6.3 41.2 16.7L47.0 29.5C49.4 35.3 47.0 39.9 42.4 43.4C37.8 46.9 37.8 50.4 41.2 55.0C45.9 62.0 50.5 66.6 57.5 70.1C62.1 72.4 64.4 71.2 67.9 66.6C71.4 62.0 76.0 60.8 81.8 64.3L93.4 72.4C102.7 78.2 100.4 91.0 90.0 96.8C80.7 102.6 70.2 102.6 58.6 97.9C33.1 87.5 16.9 66.6 11.1 42.2C8.8 34.1 14.6 28.3 18.0 20.2Z", [L("M73 12C88 15 97 25 99 39M70 28C78 30 82 35 84 42", "w", 6.500)]),
    messages=([F("M42 6H82C95 6 104 15 104 28V48C104 61 95 70 82 70H42C29 70 20 61 20 48V28C20 15 29 6 42 6Z")], "M26 34H70C82 34 90 42 90 54V70C90 82 82 90 70 90H44L26 102C23 104 20 102 20 99V89C10 87 4 80 4 70V54C4 42 14 34 26 34Z", [C(28, 62, 5.500, "w"), C(47, 62, 5.500, "w"), C(66, 62, 5.500, "w")]),
    mail=([C(76, 32, 27, "a"), C(24, 78, 21, "b")], "M22 26H86C97 26 104 33 104 44V78C104 89 97 96 86 96H22C11 96 4 89 4 78V44C4 33 11 26 22 26Z", [L("M20 44L46 63C51 67 57 67 62 63L88 44", "w", 6.500)]),
    camera=([R(12, 10, 46, 46, 14, "b"), C(76, 74, 27, "a")], "M38 20H70L78 30H88C98 30 104 36 104 46V80C104 90 98 96 88 96H20C10 96 4 90 4 80V46C4 36 10 30 20 30H30Z", [O(54, 62, 17, "w", 6.500), C(54, 62, 6, "w"), C(88, 45, 4, "w")]),
    photos=([G([R(28, 6, 68, 74, 16)], 12)], "M24 24H72C84 24 92 32 92 44V84C92 96 84 104 72 104H24C12 104 4 96 4 84V44C4 32 12 24 24 24Z", [C(64, 46, 7.500, "w"), F("M14 90L34 64C37 60 41 60 44 64L55 77L62 69C65 66 69 66 72 69L83 82C84 90 80 95 72 95H24C18 95 14 94 14 90Z", "w", solid=.92)]),
    maps=([F("M54 2C33 2 18 17 18 37C18 58 38 70 50 89C52 92 56 92 58 89C70 70 90 58 90 37C90 17 75 2 54 2Z"), C(54, 36, 13, "w")], "M20 62H88C95 62 98 65 99 70L104 92C106 100 102 105 95 105H13C6 105 2 100 4 92L9 70C10 65 13 62 20 62Z", [L("M22 92C34 78 44 94 56 84S76 78 86 84", "w", 5.500)]),
    calendar=([R(12, 5, 84, 56, 18), R(28, 14, 8, 14, 4, "w"), R(72, 14, 8, 14, 4, "w")], "M22 36H86C97 36 104 43 104 54V86C104 97 97 104 86 104H22C11 104 4 97 4 86V54C4 43 11 36 22 36Z", [C(x, y, 5.500, "w") for x, y in ((28, 60), (54, 60), (80, 60), (28, 82), (54, 82))] + [C(80, 82, 8, "b")]),
    clock=([C(38, 38, 34, "a"), C(88, 84, 17, "b")], ring(60, 60, 43, False), [L("M60 34V61L78 71", "w", 7.500)]),
    music=([F("M42 14C42 9 45 6 50 5L92 2C98 2 102 6 102 12V64H88V26L56 29V74H42Z"), C(38, 76, 20), C(84, 64, 18)], "M22 46H76C86 46 92 52 92 62V88C92 98 86 104 76 104H22C12 104 6 98 6 88V62C6 52 12 46 22 46Z", [L("M24 82V74M36 88V66M49 92V60M62 88V66M74 82V74", "w", 6.500)]),
    weather=([C(70, 38, 33, "a")], "M30 100C15 100 4 90 4 76C4 63 14 54 26 53C30 40 41 32 54 32C69 32 80 42 83 55C96 56 104 65 104 77C104 91 94 100 80 100Z", []),
    settings=([F(cog(44, 44, 42, 31, 8, .5, .72)), C(44, 44, 11, "b")], ring(71, 71, 33, False), [L("M54 62H60M76 62H88M54 80H68M84 80H88", "w", 5), O(68, 62, 6.500, "w", 5), O(76, 80, 6.500, "w", 5)]),
    games=([C(30, 34, 26, "a"), C(82, 72, 24, "b")], "M34 24H74C90 24 98 34 101 50L104 76C106 90 99 98 89 98C81 98 76 93 72 86L69 80H39L36 86C32 93 27 98 19 98C9 98 2 90 4 76L7 50C10 34 18 24 34 24Z", [L("M34 42V62M24 52H44", "w", 7), C(70, 59, 5.500, "w"), C(83, 46, 5.500, "w")]))
GLASS_C = dict(phone=(("#19C878", "#077A5C"), ("#A8E02E", "#2FB457")), messages=(("#FF6FB1", "#F0386B"), ("#FFFFFF",)), mail=(("#FF9A3D", "#F2452F"), ("#FF4F9A", "#B32BE0")), camera=(("#8A5CFF", "#4B26D9"), ("#35C8F5", "#2E7BFF")), photos=(("#3FD0F2", "#2A66F0"), ("#FFFFFF",)), maps=(("#FF6B5A", "#E0244A"), ("#FFFFFF",)), calendar=(("#FF7A45", "#EE3350"), ("#FFC53D", "#FF9A2B")),
               clock=(("#8C6CFF", "#4C2BE0"), ("#3AD6E8", "#2A8BF5")), music=(("#D64BFF", "#7A2BF0"), ("#FFFFFF",)), weather=(("#FFD23D", "#FF8A1F"), ("#FFFFFF",)), settings=(("#5B8CFF", "#3140D0"), ("#DCE6FF",)), games=(("#FF5FA0", "#E02A5A"), ("#37C6F0", "#3A55F0")))

TINT = dict(phone="#0FA868", weather="#5F93F2", mail="#F0567A", photos="#4C7DF5", games="#9A5BE8", maps="#EE5A78")


def frosted(job, px, dark):
    back, pane, front = GLASS[job]; c = {"w": ["#FFFFFF"], **{k: list(v) for k, v in zip("ab", GLASS_C[job])}}; k = px / 108
    def part(l):
        im = Drawings({"format": 1, "colors": c, "jobs": {job: {"layers": [G(l, size=.92)]}}, "looks": {"x": {}}}).icon(job, "x", px)
        a = np.asarray(im, np.float32) / 255; return np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
    def soft(q, r):
        s = r * k; n = int(3 * s) + 1; w = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); w = (w / w.sum()).astype(np.float32)
        for ax in (0, 1):
            p = np.pad(q, [(n, n) if i == ax else (0, 0) for i in range(3)]); q = sum(v * np.take(p, np.arange(i, i + px), ax) for i, v in enumerate(w))
        return q.astype(np.float32)
    def down(q, r):
        d = max(1, round(r * k)); return np.concatenate([0 * q[:d], q[:-d]])
    b = part(back); m = part([F(pane, "w")])[..., 3:]; n = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    y, x = np.mgrid[0:px, 0:px].astype(np.float32) / px; g = np.clip((x + y) / 2, 0, 1)
    base = n(GLASS_C[job][0][1]); tint = n(TINT[job]) if job in TINT else base * .6 + n(GLASS_C[job][0][0]) * .4                 # the glass has a little of the color behind it, so it can be seen where nothing is
    body = over(solid(np.full((px, px), .82, np.float32), tint * .92), soft(b, 6.500) * .97); body = over(body, solid(.20 * (1 - g) + .02, np.ones(3, np.float32)))
    shade = soft(solid(m[..., 0], n("#141A3C")), 3); shade = down(shade, 2) * .42 * (1 - m)
    out = over(over(b, shade), body * m)
    line = part([L(pane, "w", 3.200)]) * m * (.95 - .62 * np.clip(g * 1.300 - .1, 0, 1))[..., None]
    drop = down(soft(part(front), 1.200), 1.300) * [0, 0, 0, .42] if front else 0 * b
    return picture(over(over(over(out, line.astype(np.float32)), drop.astype(np.float32)), part(front) if front else 0 * b))


one = lambda l: {k: [v] for k, v in zip("ab", l)}
STYLES = {
    "doodle": dict(name="Doodle", colors={"k": ["#23223F"], "w": ["#FFFDF6"]}, night={"k": ["#FFF9EA"], "w": ["#232949"]}, halo=.45, jobs={j: dict(layers=DOOD[j], colors=one(DOOD_C[j]), night=one(DOOD_N[j])) for j in JOBS}),
    "pixel": dict(name="Pixel", halo=0, draw=lambda j, px, dark: PIX[j].draw(j, px, dark)),
    "neon": dict(name="Neon", colors={"k": ["#12122B"], "e": ["#7076C4"], "c": ["#25E4FF"], "p": ["#FF4FA8"], "y": ["#FFD23F"], "g": ["#3DF59A"], "v": ["#A583FF"], "o": ["#FF8A3D"], "r": ["#FF5263"]}, halo=0, jobs={j: dict(layers=NEON[j]) for j in JOBS}),
    "frosted-glass": dict(name="Frosted Glass", halo=.35, draw=frosted)}
