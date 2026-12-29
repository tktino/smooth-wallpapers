"""Palette Knife: things put down in a few broad strokes of thick oil color, warm where the light falls, cool in the shade, one thick pale dab where it sits. Drawn with spatula.py. Needs numpy and Pillow."""
from spatula import *
from scratched import ORDER

# light, middle and shade of each color
RED, GOLD, LEAF, SKY, PLUM, CREAM, DUSK = ("#F47A4A", "#D8392B", "#8C2146"), ("#FFDB62", "#F2A91E", "#BF6420"), ("#A9CC55", "#4C9C4C", "#1F5F60"), ("#76BCE4", "#2B73C0", "#25418A"), ("#C99ADB", "#8353B0", "#46337F"), ("#FFF7E2", "#F3DFB8", "#A7A9C6"), ("#6C6790", "#3A3659", "#25223E")
WHITE = "#FFFCF2"
CLAY, WOOD, PAPER = ("#FFBE6B", "#EE8430", "#A9483A"), ("#EFB06C", "#BC6A36", "#6E3B3D"), ("#FFEDC6", "#EFC98C", "#A98FA8")


def slab(s, x0, y0, x1, y1, r, C, cut=.5, ang=-3, bare=.2):
    """A block in two strokes: light above, shade below."""
    y = y0 + (y1 - y0) * cut; s.canvas(rr(x0 + 3, y0 + 3, x1 - 3, y1 - 3, r)); s.knife(joined([(x1, y + 5), (x0, y + 5)], arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360)), C[0], C[1], ang=ang, mix=.42, lean=.5, bare=bare, wear=2); s.knife(joined([(x0, y - 3), (x1, y - 3)], arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180)), C[1], C[2], ang=180 + ang, mix=.42, lean=-.5, bare=bare, wear=2)


def wheel(s, x, y, r, hub=CREAM[1]): s.knife(disc(x, y, r), DUSK[1], DUSK[0], round_=(x + r * 1.4, y + r * 1.5), mix=.4, bare=0, wear=1); s.dab(x, y, -30, r * .75, r * .7, hub, CREAM[0], load=.9)


def legs(s, pts, w, *C, **q):
    """A line with corners: the knife is set down anew at each."""
    P = np.array(pts, float); [s.pull([a - (b - a) / np.hypot(*(b - a)) * w * .32 * (i > 0), b + (b - a) / np.hypot(*(b - a)) * w * .32 * (i < len(P) - 2)], w, *C, **{"bare": 0, "wear": w * .22, **q}) for i, (a, b) in enumerate(zip(P, P[1:]))]


def phone(s):
    q = lambda p: (turned(p, -135, (59, 49)) - 59) * .90 + 59; s.canvas(q(drawn("M19 50C22 34 38 29 59 29C80 29 96 34 99 50", 24, 20, 24)))
    s.pull(q("M19 32C17 44 20 54 18 66"), (29, 33), RED[1], RED[0], lean=.5, mix=.35); s.pull(q("M99 32C101 44 98 54 100 66"), (29, 33), RED[2], RED[1], lean=.4, mix=.45)
    s.pull(q("M4 32C30 22 86 21 114 33"), (20, 24, 22, 24, 20), RED[1], RED[0], mix=.45, bare=.3); s.pull(q("M20 23C36 17 56 16 76 18"), (5, 10, 6), RED[0], "#FFB071", mix=.35, bare=.3)
    s.pull(q("M-2 70C12 72 26 71 40 70"), 11, DUSK[1], DUSK[0], mix=.35, bare=0); s.pull(q("M78 70C92 72 106 71 120 70"), 11, DUSK[1], DUSK[2], mix=.35, bare=0); s.dab(*q([(15, 50)])[0], -45, 11, 5.5)


def messages(s):
    s.canvas(rr(40, 8, 112, 62, 16)); s.knife([(92, 50), (112, 48), (113, 84), (106, 80), (95, 68)], GOLD[2], GOLD[1], ang=75, wear=2); s.knife(rr(36, 4, 115, 40, 16), GOLD[0], GOLD[1], ang=-4, mix=.35, lean=.4); s.knife(joined([(38, 34), (115, 31)], arc(99, 48, 16, 0, 90), arc(54, 50, 16, 90, 180)), GOLD[1], GOLD[2], ang=176, mix=.35, lean=-.6)
    s.canvas(rr(6, 38, 86, 94, 16)); s.knife([(10, 82), (36, 90), (22, 114), (11, 115), (16, 100)], SKY[2], SKY[1], ang=105, wear=2); s.knife(joined(arc(20, 50, 17, 180, 270), arc(72, 49, 17, 270, 360), [(88, 60), (3, 64)]), SKY[0], SKY[1], ang=-3, mix=.40, lean=.5); s.pull("M2 68C30 64 60 71 89 65", 22, SKY[1], SKY[0], mix=.3, bare=.45); s.knife(joined([(89, 76), (89, 82)], arc(72, 82, 17, 0, 90), arc(20, 83, 17, 90, 180), [(3, 78)]), SKY[1], SKY[2], ang=177, mix=.5, lean=-.5)
    for x in (24, 46, 68): s.dab(x, 66, -25, 12, 11, WHITE, CREAM[1], mix=.25)


def mail(s):
    c = ("#FFEDC6", "#EFC98C", "#A98FA8"); s.canvas(rr(4, 18, 114, 102, 6)); s.pull("M3 47C30 42 80 50 115 44", 34, c[1], c[2], mix=.5, bare=.1); s.pull("M2 70C40 76 70 66 116 72", 26, c[1], c[0], mix=.4, bare=.4); s.pull("M115 91C80 86 40 95 3 90", 25, c[1], c[2], mix=.55, lean=-.6, bare=.3)
    s.pull([(8, 100), (48, 64)], (4, 6, 3), c[2], "#7E6C92", bare=.4, load=.8); s.pull([(110, 100), (70, 64)], (4, 6, 3), c[2], "#7E6C92", bare=.4, load=.8)
    s.knife("M114 17L56 17L56 72C66 74 74 68 82 58C96 42 108 30 116 24Z", c[1], c[2], ang=135, mix=.42, lean=-.5, bare=.15, wear=2); s.knife("M3 17L64 17C68 34 66 60 62 72C54 74 46 66 38 57C24 42 10 32 2 24Z", c[0], c[1], ang=42, mix=.42, lean=.6, bare=.15, wear=2)
    s.knife(disc(59, 70, 15), RED[1], RED[2], round_=(90, 92), mix=.45, lean=-.4, load=1.4, bare=0); s.pull(arc(59, 70, 9, 175, 275), (4, 6, 3), RED[0], "#FFB38C", bare=0)


def camera(s):
    s.canvas(rr(3, 25, 115, 104, 8)); s.knife("M36 32C40 18 42 10 48 8L74 8C80 12 82 24 84 32Z", PLUM[1], PLUM[0], ang=-6, mix=.4, bare=.1); s.pull([(13, 19), (33, 18)], 11, RED[1], RED[0], bare=0)
    s.pull("M15 50C12 70 16 90 14 107", (28, 27, 25), PLUM[0], PLUM[1], mix=.45, lean=-.4); s.pull("M103 48C106 70 101 90 104 107", (27, 28, 26), PLUM[1], PLUM[2], mix=.6, lean=-.5); s.pull("M24 97C50 102 70 94 96 99", 19, PLUM[2], PLUM[1], mix=.4); s.pull("M1 38C30 31 80 42 117 34", 25, GOLD[0], "#F0B866", mix=.45, lean=.5, bare=.3)
    c = (59, 70); s.knife(disc(*c, 33), DUSK[1], DUSK[0], round_=(105, 120), mix=.4, lean=-.3, bare=.05, load=1.2); s.knife(disc(*c, 21), SKY[1], SKY[2], round_=(20, 25), mix=.45, lean=.6, bare=0); s.dab(52, 62, -40, 15, 8)


def photos(s):
    s.canvas(rr(4, 6, 114, 112, 4)); s.pull("M12 30C40 24 80 36 107 28", 34, SKY[0], "#D9EEF2", mix=.42, lean=.5); s.pull("M107 55C80 50 40 60 12 54", 25, "#D5E8E6", GOLD[0], mix=.42); s.knife(disc(79, 39, 12), GOLD[1], GOLD[0], round_=(110, 60), mix=.4, bare=0, load=1.4)
    s.knife("M10 72C22 56 32 48 42 47C56 52 66 70 80 86L80 102L10 102Z", LEAF[1], LEAF[0], ang=48, mix=.5, lean=.6, bare=.25); s.knife("M38 102C54 82 74 66 90 64C100 66 104 74 108 78L108 102Z", LEAF[2], LEAF[1], ang=-32, mix=.4, bare=.2)
    f = ("#EFB06C", "#BC6A36", "#6E3B3D"); s.pull("M2 104C40 108 80 101 117 105", 18, f[1], f[2], mix=.45, lean=.4, bare=.2); s.pull("M107 3C104 40 110 80 107 114", 18, f[1], f[2], mix=.4, lean=-.4, bare=.2); s.pull("M11 115C15 80 8 40 11 4", 18, f[0], f[1], mix=.45, lean=.4, bare=.2); s.pull("M1 12C40 8 80 15 117 11", 18, f[0], f[1], mix=.4, lean=.4, bare=.2); s.dab(26, 9, -4, 24, 5, "#FFE9BE", f[0])


def calendar(s):
    c = ("#FFF0CC", "#F0D09A", "#A096BC"); s.canvas(rr(6, 14, 112, 112, 8)); s.pull("M3 59C40 53 80 65 115 58", 28, c[0], c[1], mix=.4); s.pull("M4 81C40 87 70 77 115 83", 27, c[1], c[0], mix=.45, bare=.45); s.pull("M115 103C80 98 40 108 4 103", 23, c[1], c[2], mix=.55, lean=-.5)
    s.pull("M2 30C40 24 80 35 117 28", 34, RED[1], RED[0], mix=.42, lean=-.6, bare=.35)
    for x in (33, 85): s.pull([(x, 3), (x + 1, 27)], (9, 11, 9), DUSK[1], DUSK[0], bare=0, load=1.4)
    s.pull("M36 60C50 63 68 58 83 60", (11, 13), DUSK[1], SKY[2], mix=.4, bare=.1); s.pull("M80 60C72 76 62 88 55 107", (12, 14, 14), SKY[2], DUSK[1], mix=.45, bare=.2); s.dab(17, 20, -8, 18, 6, "#FFD0B0", RED[0])


def music(s):
    s.canvas(disc(35, 92, 25, 19)); s.pull([(55, 92), (55, 8)], (11, 10), PLUM[2], PLUM[1], mix=.4, bare=.1); s.pull("M55 12C62 28 80 30 92 46C99 56 97 68 90 80", (24, 24, 20, 13, 5), PLUM[1], PLUM[0], mix=.45, lean=-.5, bare=.25)
    p = turned(disc(35, 92, 29, 21), -20, (35, 92)); s.knife(p, PLUM[1], PLUM[2], ang=-20, mix=.5, lean=.7, bare=.1); s.pull("M12 94C16 82 30 76 46 76", (9, 13, 9), PLUM[0], PLUM[1], mix=.35, bare=.15); s.dab(24, 85, -28, 15, 7)


def browser(s):
    c = (56, 50); s.pull("M24 110C46 113 66 108 92 111", (11, 13, 10), "#B96A35", "#6E3B3D", bare=.1); s.pull([(58, 94), (58, 108)], 13, "#6E3B3D", "#B96A35", bare=0); s.pull(arc(*c, 52, -62, 112), (6, 9, 9, 7), "#EFB06C", "#B96A35", mix=.45, bare=.15)
    s.canvas(disc(*c, 42)); s.knife(disc(*c, 43), SKY[1], SKY[0], round_=(104, 98), mix=.45, lean=.5, bare=.3); s.knife(joined(arc(*c, 43.5, -35, 125), arc(38, 34, 47, 95, 0)), SKY[2], SKY[1], line=arc(*c, 36, -35, 125), mix=.35, bare=.25)
    s.knife("M16 38C20 20 36 9 52 8C62 14 56 26 48 28C48 38 38 42 34 50C26 50 18 46 16 38Z", LEAF[0], LEAF[1], ang=-40, mix=.4, bare=.1); s.knife("M36 60C48 54 62 60 62 70C58 82 52 90 46 92C38 84 34 72 36 60Z", LEAF[1], LEAF[2], ang=75, bare=.1); s.knife("M72 26C82 20 94 32 97 46C94 60 88 62 80 56C72 48 66 36 72 26Z", LEAF[1], LEAF[0], ang=60, mix=.35, bare=.1); s.dab(28, 25, -42, 16, 7)


def weather(s):
    c = (45, 43)
    for i, a in enumerate(range(-168, 192, 45)): s.pull([polar(c, 27, a), polar(c, 45, a + 5)], (12, 9, 6), GOLD[1] if i % 2 else GOLD[0], GOLD[0] if i % 2 else GOLD[1], bare=0, wear=2.5)
    s.canvas(disc(*c, 23)); s.knife(disc(*c, 26), GOLD[1], GOLD[2], round_=(80, 90), mix=.35, lean=-.6, bare=.15); s.pull(arc(*c, 15, 160, 290), (7, 15, 7), GOLD[0], "#FFF0A8", mix=.35, bare=.15)
    s.canvas(rr(16, 84, 108, 110, 12)); s.knife(disc(95, 89, 21.5), CREAM[1], CREAM[2], round_=(70, 122), mix=.55, lean=-.2, bare=.1, wear=2); s.knife(disc(29, 91, 20), CREAM[0], CREAM[2], round_=(56, 122), mix=.42, bare=.1, wear=2)
    s.knife(disc(64, 78, 27.5), CREAM[0], CREAM[1], round_=(84, 122), mix=.4, lean=-.3, bare=.15, wear=2); s.pull("M10 102C24 112 60 98 84 106C96 109 106 106 112 98", (6, 11, 13, 11, 6), CREAM[2], "#94A0C8", mix=.35, bare=.2, wear=5, load=.7, dry=.5); s.pull(arc(64, 78, 18, 195, 285), (5, 10, 5), WHITE, CREAM[0], bare=0, load=1.2)


def settings(s):
    c = (59, 59)
    for i in range(8): a = 45 * i - 67.5; l = math.cos(math.radians(a + 130)); s.pull([polar(c, 34, a), polar(c, 58, a)], (27, 25, 19), LEAF[0] if l > .35 else LEAF[2] if l < -.35 else LEAF[1], LEAF[1] if abs(l) > .35 else LEAF[0], mix=.4, bare=.1, wear=2.4)
    h = [disc(*c, 14)]; s.canvas(disc(*c, 41), holes=h); s.pull(arc(*c, 28.5, -40, 95), (22, 28, 24), LEAF[2], LEAF[1], mix=.4, lean=-.3, bare=.3); s.pull(arc(*c, 28.5, 80, 215), (24, 28, 24), LEAF[1], LEAF[2], mix=.4, bare=.3); s.pull(arc(*c, 28.5, 178, 326), (22, 29, 20), LEAF[1], LEAF[0], mix=.5, lean=-.4, bare=.3); s.dab(35, 38, -46, 18, 8, "#F2F3B4", LEAF[0])


def coffee(s):
    for x, e in ((38, 1), (58, -1)): s.pull(f"M{x} 26C{x - 9 * e} 19 {x + 8 * e} 11 {x - e} 1", (6, 8, 4), CREAM[1], CREAM[2], mix=.4, bare=.1)
    s.pull("M78 53C102 40 117 52 109 69C104 82 92 88 74 86", (13, 14, 13, 13), SKY[1], SKY[2], mix=.5, lean=.6, bare=.15); s.pull("M12 110C36 114 62 109 88 111", (9, 14, 9), SKY[2], SKY[1], mix=.4, bare=.2)
    s.canvas("M10 42L88 42C88 74 78 98 62 104L36 104C20 98 10 74 10 42Z"); s.knife("M5 38L38 38C36 62 38 88 46 108L34 108C16 98 6 72 5 38Z", SKY[0], "#CBE6EE", ang=84, mix=.38, lean=.4, bare=.2, wear=2); s.knife("M30 38L68 38C70 64 66 88 60 108L38 108C32 88 28 64 30 38Z", SKY[1], SKY[0], ang=90, mix=.42, lean=.5, bare=.4, wear=2); s.knife("M62 38L93 38C92 72 82 98 64 108L56 108C64 88 64 60 62 38Z", SKY[2], SKY[1], ang=98, mix=.4, lean=.5, bare=.25, wear=2)
    s.knife(disc(49, 38, 44, 11.5), SKY[0], "#CBE6EE", round_=(49, 160), mix=.4, bare=0); s.knife(disc(50, 39, 35, 7), "#4A2620", "#A05A30", round_=(50, 120), mix=.35, bare=0, load=.7); s.dab(20, 63, 82, 24, 8)


def pets(s):
    o = ("#FFBE6B", "#EE8430", "#A9483A"); s.pull("M84 104C106 108 114 88 106 72C100 62 92 66 94 76", (15, 14, 12, 8), o[1], o[2], mix=.4, bare=.1)
    s.canvas("M50 44C76 44 92 80 90 114L16 114C10 80 26 44 50 44Z"); s.knife("M50 46C80 46 95 84 91 115L56 115Z", o[1], o[2], ang=70, mix=.5, lean=-.6); s.knife("M48 46C24 48 8 84 13 115L58 115L60 60Z", o[1], o[0], ang=100, mix=.45, lean=.4); s.knife("M44 60C56 60 64 80 58 112L36 112C30 90 34 66 44 60Z", CREAM[0], CREAM[1], ang=92, mix=.4, bare=.15)
    s.knife([(18, 36), (20, 3), (44, 18)], o[1], o[0], ang=-60, bare=0); s.knife([(82, 36), (81, 3), (56, 18)], o[2], o[1], ang=-110, bare=0); s.knife(disc(50, 38, 35, 27), o[1], o[0], ang=12, mix=.45, lean=-.6, bare=.1); s.knife("M28 52C38 42 62 42 72 52C68 64 60 67 50 67C40 67 32 64 28 52Z", CREAM[0], CREAM[1], ang=5, bare=0)
    for x in (37, 64): s.dab(x, 37, 85, 10, 7, DUSK[2], DUSK[1], load=1.)
    s.dab(50, 50, 0, 8, 5, "#B84A4A", DUSK[1], load=1.); s.dab(29, 22, -32, 17, 7, "#FFE6B8", o[0])


def maps(s):
    s.pull("M10 105C40 99 78 111 108 103", (14, 20, 13), LEAF[1], LEAF[0], mix=.45, bare=.15); s.knife("M59 106C52 86 25 66 25 38C25 17 40 3 59 3C78 3 93 17 93 38C93 66 66 86 59 106Z", RED[1], RED[0], ang=84, mix=.42, lean=.6, bare=.15, wear=1.6); s.knife("M59 106C62 80 80 62 79 38C78 22 72 12 64 4C82 5 93 19 93 38C93 66 66 86 59 106Z", RED[2], RED[1], ang=100, mix=.4, bare=.1, wear=1.6)
    s.knife(disc(59, 38, 14), PAPER[0], PAPER[1], round_=(80, 62), mix=.4, bare=0, wear=1); s.dab(38, 24, -52, 17, 7, "#FFD0B0", RED[0])


def clock(s):
    for x, e in ((25, -1), (93, 1)): s.pull([(59 + e * 22, 88), (59 + e * 38, 112)], (12, 9), WOOD[2], WOOD[1], bare=0); s.knife(turned(joined(arc(59 + e * 30, 26, 20, 180, 360)), e * 38, (59 + e * 30, 26)), RED[1] if e < 0 else RED[2], RED[0] if e < 0 else RED[1], ang=e * 38, mix=.4, bare=0, wear=2)
    s.canvas(disc(59, 62, 40)); s.pull(arc(59, 62, 37, -30, 160), (15, 17, 15), GOLD[1], GOLD[2], mix=.5, bare=.1); s.pull(arc(59, 62, 37, 140, 345), (15, 17, 15), GOLD[1], GOLD[0], mix=.5, bare=.1); s.knife(disc(59, 62, 31), PAPER[0], PAPER[1], round_=(112, 100), mix=.4, lean=-.3, bare=0, wear=1)
    s.pull([(59, 65), (58, 40)], (8, 7), DUSK[1], DUSK[0], bare=0, wear=2); s.pull([(56, 63), (77, 71)], (8, 7), DUSK[1], DUSK[2], bare=0, wear=2); s.dab(29, 42, -52, 15, 6, "#FFF3B8", GOLD[0])


def video(s):
    for x, y, r_ in ((29, 29, 23), (73, 32, 19)): h = [disc(*polar((x, y), r_ * .52, a), r_ * .24) for a in (-90, 30, 150)]; s.knife(disc(x, y, r_), DUSK[0], DUSK[1], round_=(x + r_ * 1.6, y + r_ * 1.7), mix=.45, bare=0, holes=h, wear=1.5, torn=.4)
    s.knife([(82, 72), (114, 54), (115, 104), (82, 90)], GOLD[1], GOLD[0], ang=4, mix=.45, bare=0, wear=2); slab(s, 5, 52, 89, 110, 8, RED); s.dab(20, 63, -5, 18, 7, "#FFD0B0", RED[0])


def files(s):
    s.knife("M6 22C6 17 9 14 14 14L42 14L52 25L104 25C109 25 111 28 111 33L108 92L10 92Z", GOLD[2], GOLD[1], ang=3, mix=.45, bare=.1, wear=2); s.pull("M20 45C44 41 74 48 101 43", (36, 38), PAPER[0], PAPER[1], mix=.35, bare=0); s.canvas(rr(8, 54, 110, 104, 5)); s.pull("M2 60C40 56 80 63 116 58", 27, GOLD[0], GOLD[1], mix=.4, lean=.4, bare=.2); s.pull("M114 86C80 82 44 92 4 87", (34, 36), GOLD[1], GOLD[2], mix=.4, lean=-.5, bare=.25); s.dab(20, 57, -4, 20, 6)


def store(s):
    slab(s, 13, 44, 105, 112, 3, PAPER, .55); s.pull([(35, 62), (34, 111)], (25, 24), WOOD[1], WOOD[2], mix=.45, bare=.1); s.pull("M54 77C68 75 82 79 97 76", 27, SKY[1], SKY[0], mix=.45, bare=.1); s.dab(64, 70, -30, 13, 5)
    for i in range(5): x = 14 + 22.5 * i; X = 24 + 17.5 * i; C = (RED, PAPER)[i % 2]; s.pull([(X, 5), (x, 51)], (19, 23, 25), C[1] if i < 4 else C[2], C[0] if i < 3 else C[1], mix=.4, bare=0, wear=5)


def notes(s):
    s.canvas(rr(12, 6, 92, 112, 4)); s.pull("M32 4C28 40 35 80 31 115", (45, 43, 44), PAPER[0], PAPER[1], mix=.35, bare=.15); s.pull("M71 3C75 40 68 80 72 115", (44, 46, 43), PAPER[1], PAPER[2], mix=.40, lean=-.5, bare=.15)
    for y, x in ((30, 76), (52, 78), (74, 56)): s.pull(f"M24 {y + 1}C36 {y - 2} {x - 14} {y + 3} {x} {y}", (9, 10, 8), SKY[1], SKY[2], mix=.4, bare=.1, wear=2.5)
    s.knife([(48, 113), (54, 92), (70, 106)], PAPER[0], WOOD[0], ang=-45, bare=0, wear=1.4); s.dab(51, 109, -45, 9, 7, DUSK[1], DUSK[2], load=.8); s.pull([(60, 100), (104, 50)], (19, 20, 19), LEAF[1], LEAF[0], mix=.45, lean=-.6, bare=.1); s.pull([(101, 53), (110, 43)], (19, 18), RED[1], RED[0], bare=0)


def calculator(s):
    slab(s, 16, 2, 102, 116, 10, LEAF, .48); s.pull("M26 24C44 21 74 27 92 23", (25, 26), PAPER[0], PAPER[1], mix=.35, bare=0)
    for y in (56, 78, 99):
        for x in (34, 59): s.dab(x, y, -8, 18, 14, PAPER[0], PAPER[1], mix=.35)
    s.dab(84, 56, -8, 18, 14, GOLD[0], GOLD[1], mix=.35); s.pull([(84, 74), (84, 105)], (17, 18), RED[1], RED[0], mix=.4, bare=0)


def games(s):
    p = "M30 26C42 23 50 31 59 31C68 31 76 23 88 26C106 30 116 66 114 88C112 104 96 104 88 92C82 84 78 80 70 80L48 80C40 80 36 84 30 92C22 104 6 104 4 88C2 66 12 30 30 26Z"; s.canvas(p); s.knife(p, PLUM[1], PLUM[0], ang=-4, mix=.40, lean=-.7, bare=.15, wear=2); s.knife("M114 60C116 74 116 100 102 101C90 101 88 80 70 80L48 80C32 80 30 101 16 101C4 101 2 84 4 68C34 74 80 74 114 60Z", PLUM[2], PLUM[1], line="M4 86C30 76 90 76 114 86", mix=.45, bare=.15, wear=2)
    s.pull([(22, 54), (48, 53)], 10, PAPER[0], PAPER[1], bare=0, wear=2.5); s.pull([(35, 41), (35, 67)], 10, PAPER[0], PAPER[1], bare=0, wear=2.5); s.dab(78, 60, -30, 14, 13, GOLD[1], GOLD[0]); s.dab(93, 47, -30, 14, 13, RED[1], RED[0]); s.dab(26, 33, -16, 15, 5, "#EBD0F2", PLUM[0])


def health(s):
    p = "M59 110C40 92 4 70 4 38C4 18 18 7 33 7C46 7 54 14 59 24C64 14 72 7 85 7C100 7 114 18 114 38C114 70 78 92 59 110Z"; s.canvas(p); s.knife("M66 112C42 94 4 70 4 38C4 18 18 7 33 7C48 7 58 16 63 30Z", RED[1], RED[0], line="M22 14C20 54 38 80 62 106", mix=.42, lean=.4, bare=.2, wear=1.6); s.knife("M59 110C50 86 52 50 59 24C64 14 72 7 85 7C100 7 114 18 114 38C114 70 78 92 59 110Z", RED[1], RED[2], line="M92 12C98 50 80 80 60 106", mix=.5, lean=-.5, bare=.2, wear=1.6)
    legs(s, [(17, 57), (39, 56), (51, 33), (65, 80), (76, 55), (101, 54)], 8.5, WHITE, CREAM[1], mix=.3); s.dab(22, 26, -50, 17, 7, "#FFD0B0", RED[0])


def contacts(s):
    slab(s, 6, 10, 112, 108, 8, SKY, .55); s.knife("M24 99C24 76 38 66 59 66C80 66 94 76 94 99Z", CLAY[1], CLAY[2], ang=-6, mix=.45, lean=.6, bare=.1, wear=2); s.knife(disc(59, 43, 19, 21), PAPER[0], PAPER[1], round_=(92, 78), mix=.45, bare=0, wear=1.4); s.dab(20, 20, -6, 17, 6)


def wallet(s):
    p = "M18 31L100 31C112 54 116 82 108 98C104 108 96 111 86 111L32 111C22 111 14 108 10 98C2 82 6 58 18 40Z"; s.canvas(p); s.knife(p, WOOD[1], WOOD[0], line="M8 60C30 70 88 70 110 56", mix=.45, lean=-.6, bare=.2, wear=2); s.knife("M4 78C40 88 84 86 114 74C114 92 108 111 86 111L32 111C12 111 5 96 4 78Z", WOOD[2], WOOD[1], ang=176, mix=.42, bare=.2, wear=2); s.pull("M12 44C20 22 98 22 106 44", (11, 14, 14, 11), GOLD[1], GOLD[0], mix=.45, bare=0); s.dab(50, 16, -70, 19, 14, GOLD[0], GOLD[1]); s.dab(68, 16, -110, 19, 14, GOLD[1], GOLD[2]); s.dab(27, 60, -40, 15, 6, "#FFE6B8", WOOD[0])


def bank(s):
    s.pull([(12, 73), (106, 73)], (58, 58), SKY[2], DUSK[1], mix=.35, bare=0)
    for x in (18, 45, 73, 100): s.pull([(x, 46), (x, 101)], (16, 15, 16), PAPER[0], PAPER[1] if x < 80 else PAPER[2], mix=.42, lean=-.5, bare=0)
    s.pull("M4 106C40 102 80 110 114 105", 17, PAPER[1], PAPER[2], mix=.45, bare=.1); s.knife([(10, 45), (59, 3), (108, 45)], PAPER[0], PAPER[1], ang=-34, mix=.45, lean=.5, bare=.1, wear=2); s.pull("M4 44C40 40 80 47 114 43", 13, PAPER[1], PAPER[2], mix=.5, bare=0); s.dab(59, 26, 0, 15, 12, SKY[1], SKY[0], load=1.)


def shopping(s):
    s.pull("M36 44C34 -4 84 -4 82 44", (8, 9, 8), WOOD[2], WOOD[1], bare=0, wear=2); s.canvas("M14 38L104 38L110 112L8 112Z"); s.knife("M13 36L70 36L74 114L6 114Z", LEAF[1], LEAF[0], ang=86, mix=.45, lean=.5, bare=.2, wear=2); s.knife("M66 36L105 36L112 114L64 114Z", LEAF[2], LEAF[1], ang=93, mix=.4, lean=.4, bare=.2, wear=2); s.pull("M10 40C40 36 78 43 108 39", 13, LEAF[0], LEAF[1], mix=.4, bare=0); s.dab(25, 62, 84, 20, 7, "#F2F3B4", LEAF[0])


def food(s):
    s.pull("M36 34C35 22 38 14 45 5", (7, 5), WOOD[2], WOOD[1], bare=0); s.pull("M85 52C84 40 87 32 92 25", (7, 5), WOOD[2], WOOD[1], bare=0); s.pull("M42 22C52 8 66 8 75 14", (5, 14, 4), LEAF[2], LEAF[1], bare=0)
    p = "M36 24C48 24 50 38 53 50C62 60 70 72 68 86C66 102 54 112 37 112C18 112 5 102 5 84C5 70 14 60 20 50C24 38 26 24 36 24Z"; s.canvas(p); s.knife(p, LEAF[0], GOLD[0], ang=78, mix=.40, lean=.6, bare=.1, wear=1.6); s.knife("M46 36C50 48 64 62 68 84C66 102 54 112 37 112C52 94 50 66 46 36Z", LEAF[1], LEAF[2], ang=72, bare=.1, wear=1.6)
    p = "M84 52C92 44 114 48 115 74C115 96 104 112 92 111C87 110 84 110 78 111C62 112 52 94 53 74C54 48 76 44 84 52Z"; s.knife(p, RED[1], RED[0], round_=(122, 122), mix=.42, bare=.1, wear=1.6); s.knife("M104 50C114 56 118 74 113 90C108 104 100 112 90 111C102 96 108 74 104 50Z", RED[2], RED[1], ang=95, bare=.1, wear=1.6); s.dab(66, 66, -58, 17, 7, "#FFD0B0", RED[0]); s.dab(20, 76, -66, 17, 7, "#FBF6C0", LEAF[0])


def flights(s):
    q = lambda p: turned(p, 42, (59, 59))
    for e in (-1, 1): C = (SKY[0], SKY[1]) if e < 0 else (SKY[1], SKY[2]); s.pull(q([(59 + e * 2, 52), (59 + e * 57, 80)]), (34, 23, 12), *C, mix=.42, bare=.1, slant=-e * 3); s.pull(q([(59 + e * 2, 101), (59 + e * 24, 114)]), (16, 9), *C, mix=.42, bare=0)
    s.knife(q("M59 -4C70 4 71 20 71 40L69 88C68 104 64 114 59 120C54 114 50 104 49 88L47 40C47 20 48 4 59 -4Z"), "#FBE3B4", PAPER[1], ang=132, mix=.4, lean=-.6, bare=0, wear=1.5); s.pull(q("M66 32C68 60 66 90 61 112"), (7, 9, 4), PAPER[2], PAPER[1], bare=0, load=.8); s.pull(q("M52 12C56 9 62 9 66 12"), 7, DUSK[1], SKY[2], bare=0, load=.8)


def travel(s):
    s.pull("M40 32C38 4 80 4 78 32", (9, 10, 9), WOOD[2], WOOD[1], bare=0, wear=2); slab(s, 4, 28, 114, 111, 11, CLAY)
    for x in (31, 87): s.pull([(x, 26), (x + 1, 113)], (14, 15), WOOD[2], WOOD[1], mix=.42, bare=0); s.dab(x, 60, 0, 14, 11, GOLD[0], GOLD[1])
    s.dab(16, 41, -60, 13, 6, "#FFE6B8", CLAY[0])


def car(s):
    s.knife("M22 62C26 38 36 22 52 21L72 21C88 22 96 40 102 62Z", RED[1], RED[0], line="M22 60C30 16 92 16 102 60", mix=.4, bare=0, wear=2); s.knife("M33 60C36 44 42 32 54 31L56 31L56 60Z", SKY[0], "#CBE6EE", ang=-60, bare=0, wear=1.6, load=.8); s.knife("M65 31L70 31C80 32 86 44 90 60L65 60Z", SKY[1], SKY[0], ang=-60, bare=0, wear=1.6, load=.8)
    s.canvas(rr(6, 58, 112, 88, 8)); s.pull("M4 66C40 58 84 62 114 68", (23, 26, 24), RED[1], RED[0], mix=.42, lean=-.5, bare=.15); s.pull("M115 84C80 88 40 84 3 85", (17, 19), RED[2], RED[1], mix=.4, bare=.15); wheel(s, 30, 90, 17); wheel(s, 88, 90, 17); s.dab(110, 70, 90, 11, 8, GOLD[0], "#FFF3B8"); s.dab(20, 61, -8, 17, 6, "#FFD0B0", RED[0])


def train(s):
    s.dab(97, 9, -20, 26, 14, CREAM[0], CREAM[2], mix=.4); s.dab(72, 16, -10, 15, 10, CREAM[0], CREAM[2], mix=.4); s.pull([(92, 24), (92, 48)], (18, 13), DUSK[1], DUSK[0], bare=0); s.canvas(rr(8, 48, 104, 88, 4)); s.pull("M40 62C62 58 86 64 110 61", (35, 37, 34), LEAF[1], LEAF[0], mix=.45, lean=-.7, bare=.15); s.pull("M110 78C88 76 60 82 34 78", 14, LEAF[2], LEAF[1], bare=.1)
    s.pull([(24, 28), (24, 88)], (37, 38), RED[1], RED[0], mix=.42, lean=.5, bare=.1); s.dab(24, 48, 90, 21, 19, SKY[0], "#CBE6EE", load=.8); s.pull("M1 26C16 21 34 27 49 23", 12, DUSK[1], DUSK[0], bare=0); s.pull([(4, 88), (115, 88)], 10, DUSK[1], DUSK[2], bare=0)
    for x, r_ in ((23, 16), (62, 13), (94, 13)): wheel(s, x, 113 - r_, r_, GOLD[1])


def fitness(s):
    q = lambda p: turned(p, -32, (59, 59)); s.pull(q([(-2, 59), (120, 59)]), 11, DUSK[0], "#9A96B4", mix=.4, bare=0)
    for x, h, C in ((9, 40, DUSK), (109, 40, DUSK), (25, 66, RED), (93, 66, RED)): s.pull(q([(x, 59 - h / 2), (x, 59 + h / 2)]), (17, 19, 17), C[1], C[0] if x < 60 else C[2], mix=.42, lean=.5, bare=.1)
    s.dab(*q([(22, 40)])[0], 58, 15, 6, "#FFD0B0", RED[0])


def news(s):
    s.pull([(103, 30), (104, 108)], (24, 22), PAPER[2], PAPER[1], mix=.4, bare=0); s.canvas(rr(6, 10, 96, 110, 4)); s.pull("M2 28C30 24 70 32 99 27", 41, PAPER[0], PAPER[1], mix=.38, bare=.1); s.pull("M99 63C70 60 30 68 3 63", 40, PAPER[1], PAPER[0], mix=.45, bare=.15); s.pull("M2 96C30 99 70 92 99 97", 34, PAPER[1], PAPER[2], mix=.5, lean=.5, bare=.15); s.pull("M12 26C34 23 66 29 88 25", (16, 17), DUSK[1], DUSK[0], mix=.4, bare=0); s.pull("M12 63C22 61 34 65 45 62", (35, 36), SKY[1], SKY[0], mix=.45, bare=0)
    for y, x in ((53, 56), (71, 56), (95, 13)): s.pull([(x, y), (89, y - 1)], 8, DUSK[0], DUSK[1], bare=0, wear=2)


def books(s):
    for x, y, w, C, k in ((18, 6, 31, RED, 0), (50, 20, 27, SKY, 0), (89, 14, 27, GOLD, 1)):
        q = lambda p: turned(p, 12 if k else 0, (91, 112)); s.pull(q([(x, y), (x + 1, 113)]), (w, w + 1), C[1], C[0], mix=.45, lean=.6, bare=.15); s.pull(q([(x - w / 2 + 1, y + 20), (x + w / 2 - 1, y + 19)]), 9, PAPER[0], PAPER[1], bare=0, wear=1.5); s.pull(q([(x - w / 2 + 1, 95), (x + w / 2 - 1, 95)]), 7, C[2], C[1], bare=0, wear=1.5)


def recorder(s):
    s.pull([(59, 88), (59, 110)], 11, DUSK[1], DUSK[0], bare=0); s.pull("M32 111C48 107 70 114 87 110", 13, DUSK[1], DUSK[2], bare=0); s.pull("M24 46C22 98 96 98 94 46", (9, 11, 11, 9), DUSK[1], DUSK[0], mix=.4, bare=0); p = rr(36, 2, 82, 78, 22); s.canvas(p); s.knife(p, RED[1], RED[0], ang=88, mix=.45, lean=.7, bare=.15, wear=1.4); s.knife("M66 2C80 4 82 14 82 26L82 56C82 70 74 78 62 78C70 56 72 24 66 2Z", RED[2], RED[1], ang=92, bare=.1, wear=1.4)
    for y in (30, 45): s.pull([(38, y), (65, y - 1)], 7, PAPER[0], PAPER[1], bare=0, wear=2)
    s.dab(47, 15, -48, 14, 6, "#FFD0B0", RED[0])


def podcasts(s):
    s.pull("M17 76C8 -8 110 -8 101 76", (13, 17, 18, 17, 13), PLUM[1], PLUM[0], mix=.45, lean=-.5, bare=.2)
    for x, e in ((17, 1), (101, -1)): s.pull([(x + e * 15, 62), (x + e * 15, 108)], (13, 15, 13), DUSK[1], DUSK[0], bare=0); s.pull([(x, 55), (x - e, 114)], (23, 29, 23), PLUM[1] if e > 0 else PLUM[2], PLUM[0] if e > 0 else PLUM[1], mix=.42, lean=.4, bare=.1, wear=5)
    s.dab(12, 70, 84, 17, 7, "#EBD0F2", PLUM[0])


def radio(s):
    s.pull([(80, 36), (106, 2)], (6, 5), DUSK[1], DUSK[0], bare=0); [s.pull([(x, 104), (x, 114)], 13, WOOD[2], WOOD[1], bare=0) for x in (24, 94)]; slab(s, 3, 32, 115, 108, 12, CLAY); s.knife(disc(39, 70, 27), PAPER[0], PAPER[1], round_=(78, 106), mix=.42, bare=0, wear=1.4); s.knife(disc(39, 70, 12), WOOD[1], WOOD[2], round_=(60, 90), bare=0, wear=1.4); s.pull([(74, 53), (107, 52)], 14, DUSK[1], SKY[2], bare=0); s.dab(82, 85, -30, 15, 15, GOLD[0], GOLD[1]); s.dab(102, 85, -30, 13, 13, GOLD[1], GOLD[0]); s.dab(17, 39, -14, 14, 5, "#FFE6B8", CLAY[0])


def tv(s):
    s.pull([(56, 32), (34, 3)], (7, 5), DUSK[1], DUSK[0], bare=0); s.pull([(62, 32), (84, 3)], (7, 5), DUSK[1], DUSK[0], bare=0); [s.pull([(x, 100), (x + e, 115)], (12, 9), WOOD[2], WOOD[1], bare=0) for x, e in ((26, -7), (92, 7))]; slab(s, 2, 27, 116, 107, 11, WOOD); s.knife(rr(12, 37, 84, 97, 14), SKY[1], SKY[2], ang=-28, mix=.45, lean=.7, bare=0, wear=1.4); s.pull("M20 62C34 50 54 48 70 40", (9, 17, 5), SKY[0], "#CBE6EE", bare=.1); s.dab(101, 51, -30, 14, 14, GOLD[0], GOLD[1]); s.dab(101, 73, -30, 12, 12, PAPER[0], PAPER[1])


def translate(s):
    slab(s, 46, 44, 115, 113, 8, RED); slab(s, 3, 4, 69, 70, 8, SKY); w = dict(bare=0, wear=1.4, load=1.1); W = (WHITE, CREAM[1]); s.pull([(35, 15), (19, 59)], (8, 9), *W, **w); s.pull([(36, 15), (53, 59)], (8, 9), *W, **w); s.pull([(25, 46), (47, 45)], 7.5, *W, **w)
    s.pull([(83, 51), (90, 61)], (6, 8), *W, **w); s.pull([(61, 69), (111, 68)], 7.5, *W, **w); s.pull("M99 70C94 86 82 98 62 105", (7, 8, 4.5), *W, **w); s.pull("M73 72C80 88 92 99 110 105", (6, 8, 8), *W, **w)


def school(s):
    s.canvas("M46 14L72 14L72 48L104 100C106 108 102 111 96 111L22 111C16 111 12 108 14 100L46 48Z"); s.knife("M44 12L62 12L62 60L60 80L20 80L44 48Z", "#D3EAEE", SKY[0], ang=100, mix=.42, bare=0, wear=1.6); s.knife("M58 12L75 12L75 48L96 80L56 80Z", SKY[0], SKY[1], ang=78, mix=.35, bare=0, wear=1.6); s.knife("M29 70C50 76 70 65 90 70L108 100C110 110 104 114 96 114L22 114C14 114 8 110 11 100Z", PLUM[1], PLUM[2], ang=-3, mix=.45, lean=.6, bare=.15, wear=2); s.pull("M28 74C48 80 70 69 91 74", (8, 10, 8), PLUM[0], PLUM[1], bare=0); s.pull([(37, 10), (82, 9)], 12, SKY[1], SKY[0], bare=0); s.dab(46, 95, -20, 13, 12, "#EBD0F2", PLUM[0]); s.dab(70, 98, -20, 9, 8, "#EBD0F2", PLUM[0]); s.dab(52, 34, 88, 21, 5)


def drawing(s):
    s.pull("M4 100C24 84 36 116 60 104C80 94 90 112 114 98", (12, 21, 22, 15), LEAF[1], LEAF[0], mix=.5, bare=.15, load=1.2); s.pull([(110, 5), (62, 53)], (9, 15, 15), CLAY[1], CLAY[0], mix=.45, lean=.6, bare=.1); s.pull([(65, 50), (49, 66)], (17, 20), "#D9DCE6", DUSK[0], mix=.4, bare=0, wear=2); s.knife(turned("M46 56C60 58 62 72 57 84C54 94 50 98 45 104C42 96 34 90 32 80C30 68 34 57 46 56Z", 45, (46, 66)), WOOD[2], WOOD[1], ang=135, mix=.4, bare=0, wear=1.4); s.dab(27, 88, -45, 18, 12, LEAF[1], LEAF[0]); s.dab(95, 17, -45, 17, 5, "#FFE6B8", CLAY[0])


def recipes(s):
    for x in (8, 110): s.pull(f"M{x} 58C{x + (4 if x < 50 else -4)} 62 {x} 68 {x} 74", 15, RED[2], RED[1], bare=0)
    p = "M14 46L104 46L101 96C100 106 94 111 84 111L34 111C24 111 18 106 17 96Z"; s.canvas(p); s.knife("M13 46L62 46L64 112L34 112C24 112 17 106 16 96Z", RED[1], RED[0], ang=86, mix=.42, lean=.6, bare=.15, wear=2); s.knife("M56 46L105 46L102 96C101 106 94 112 84 112L54 112Z", RED[1], RED[2], ang=94, mix=.5, lean=-.5, bare=.15, wear=2); s.dab(59, 13, 0, 21, 14, GOLD[1], GOLD[0]); s.knife("M10 42C14 24 36 18 59 18C82 18 104 24 108 42Z", PAPER[0], PAPER[1], ang=-3, mix=.45, lean=.6, bare=0, wear=2); s.pull("M6 45C40 41 80 49 112 44", 11, PAPER[1], PAPER[2], bare=0); s.dab(27, 66, 86, 20, 7, "#FFD0B0", RED[0])


def tickets(s):
    q = lambda p: turned(p, -16, (59, 59)); p = q(joined([(2, 26), (116, 26)], [(116, 47), (107, 52), (105, 59), (107, 66), (116, 71)], [(116, 92), (2, 92)], [(2, 71), (11, 66), (13, 59), (11, 52), (2, 47)])); s.canvas(p); s.knife(p, GOLD[1], GOLD[0], ang=-16, mix=.42, lean=-.8, bare=.15, wear=1.6); s.knife(q([(2, 72), (11, 66), (108, 64), (116, 71), (116, 92), (2, 92)]), GOLD[1], GOLD[2], ang=164, mix=.42, bare=.15, wear=1.6)
    for y in (35, 50, 65, 81): s.dab(*q([(84, y)])[0], 74, 9, 6, WOOD[2], WOOD[1], load=.8)
    s.knife(q(star(47, 59, 24, 11, 5)), RED[1], RED[0], ang=-50, mix=.4, bare=0, wear=.8); s.dab(*q([(17, 34)])[0], -16, 17, 6, "#FFF3B8", GOLD[0])


def flashlight(s):
    s.pull("M36 32C30 -8 88 -8 82 32", (7, 8, 7), DUSK[0], DUSK[1], bare=0, wear=2); s.knife(rr(27, 36, 91, 98, 10), GOLD[0], GOLD[1], round_=(59, 120), mix=.4, bare=0, wear=1.6); s.knife("M60 42C76 58 78 70 74 80C71 89 66 92 59 92C50 92 44 87 43 77C42 66 56 60 60 42Z", RED[0], RED[1], ang=-80, mix=.35, bare=0, wear=1.4); s.knife("M59 63C66 72 69 78 67 84C65 89 53 89 51 84C49 78 54 72 59 63Z", "#FFF6CC", GOLD[0], ang=-86, bare=0, wear=1, load=1.4)
    for x in (24, 94): s.pull([(x, 33), (x, 100)], (9, 10), DUSK[1], DUSK[0], bare=0)
    s.knife([(18, 40), (36, 22), (82, 22), (100, 40)], DUSK[1], DUSK[0], ang=-3, mix=.45, bare=0, wear=2); s.pull("M13 104C40 99 78 109 105 103", (19, 21), DUSK[1], DUSK[0], mix=.45, bare=0); s.dab(33, 29, -34, 13, 5, "#B9B6D4", DUSK[0])


def compass(s):
    s.pull(arc(59, 12, 9, 60, 480), 6, WOOD[2], WOOD[1], bare=0, wear=1); c = (59, 67); s.canvas(disc(*c, 44)); s.pull(arc(*c, 41, -35, 160), (15, 18, 15), WOOD[1], WOOD[2], mix=.5, bare=.1); s.pull(arc(*c, 41, 140, 345), (15, 18, 15), WOOD[1], WOOD[0], mix=.5, bare=.1); s.knife(disc(*c, 34), PAPER[0], PAPER[1], round_=(114, 116), mix=.42, lean=-.3, bare=0, wear=1); q = lambda p: turned(p, 38, c); s.knife(q([(59, 34), (71, 70), (47, 70)]), RED[1], RED[0], ang=-52, bare=0, wear=.9); s.knife(q([(59, 100), (71, 64), (47, 64)]), DUSK[1], SKY[2], ang=128, bare=0, wear=.9); s.dab(59, 67, -30, 8, 8, GOLD[0], GOLD[1]); s.dab(27, 45, -50, 15, 6, "#FFE6B8", WOOD[0])


def scanner(s):
    for a in range(4): legs(s, turned([(7, 34), (7, 7), (34, 7)], 90 * a, (59, 59)), 11, SKY[1] if a < 2 else SKY[2], SKY[0] if a < 2 else SKY[1], mix=.42)
    for x, w in ((28, 12), (46, 8), (64, 14), (85, 11)): s.pull([(x, 22), (x + .5, 96)], (w, w + 1), DUSK[1], DUSK[0], mix=.42, bare=.05, wear=2)
    s.pull("M8 60C40 56 80 63 110 58", (9, 12, 9), RED[1], RED[0], mix=.42, bare=0, load=1.4)


def passwords(s):
    q = lambda p: turned(p, -42, (59, 59)); s.pull(q([(50, 59), (124, 59)]), (13, 14), GOLD[1], GOLD[2], mix=.42, lean=.5, bare=.1); s.pull(q([(97, 61), (97, 83)]), (12, 11), GOLD[2], GOLD[1], bare=0); s.pull(q([(116, 61), (116, 79)]), (12, 11), GOLD[2], GOLD[1], bare=0); c = tuple(q([(24, 59)])[0]); s.pull(arc(*c, 21, -30, 170), (15, 17, 15), GOLD[1], GOLD[2], mix=.45, bare=.1); s.pull(arc(*c, 21, 150, 345), (15, 17, 15), GOLD[1], GOLD[0], mix=.45, bare=.1); s.dab(c[0] - 14, c[1] - 15, -45, 15, 6, "#FFF3B8", GOLD[0])


def security(s):
    s.pull("M32 60C26 -12 92 -12 86 60", (13, 15, 15, 13), GOLD[1], GOLD[0], mix=.5, lean=-.5, bare=.1); slab(s, 10, 48, 108, 113, 9, SKY); s.pull([(59, 82), (59, 101)], (10, 13), DUSK[2], DUSK[1], bare=0, wear=1.5); s.knife(disc(59, 76, 10.5), DUSK[2], DUSK[1], round_=(76, 92), bare=0, wear=1); s.dab(23, 58, -8, 18, 7)


def assistant(s):
    s.knife("M34 90L84 90C88 98 94 104 100 112L18 112C24 104 30 98 34 90Z", GOLD[1], GOLD[2], ang=-3, mix=.45, lean=.6, bare=.1, wear=2); p = disc(59, 48, 45); s.canvas(p); s.knife(p, PLUM[1], PLUM[0], round_=(108, 106), mix=.45, lean=-.6, bare=.15, wear=1.4); s.knife(joined(arc(59, 48, 45, -30, 135), arc(42, 32, 47, 95, 5)), PLUM[2], PLUM[1], line=arc(59, 48, 38, -30, 135), mix=.4, bare=.1, wear=1.4); s.pull("M34 58C48 74 84 66 80 44C76 28 52 32 54 46C56 54 64 53 66 48", (5, 10, 11, 9, 5), GOLD[0], "#FFF3B8", mix=.4, bare=0, wear=2); s.dab(31, 25, -46, 18, 8)


def search(s):
    s.pull([(76, 76), (109, 109)], (15, 20, 18), WOOD[1], WOOD[2], mix=.45, lean=.5, bare=.1); c = (47, 47); s.knife(disc(*c, 35), SKY[0], "#D9EEF2", ang=-38, mix=.45, bare=0, wear=1); s.pull(arc(*c, 36, -35, 150), (13, 16, 13), LEAF[1], LEAF[2], mix=.5, bare=.1); s.pull(arc(*c, 36, 135, 340), (13, 16, 13), LEAF[1], LEAF[0], mix=.5, bare=.1); s.dab(35, 34, -44, 21, 8)


def downloads(s):
    s.pull([(12, 72), (13, 102)], (17, 18), SKY[1], SKY[0], bare=0); s.pull([(106, 72), (105, 102)], (17, 18), SKY[2], SKY[1], bare=0); s.pull("M4 105C40 101 80 110 114 105", (18, 19), SKY[1], SKY[2], mix=.45, bare=.1); s.pull([(59, 2), (59, 56)], (29, 27), CLAY[1], CLAY[0], mix=.45, lean=.6, bare=.1); s.knife([(23, 47), (95, 47), (59, 90)], CLAY[1], CLAY[2], ang=0, mix=.42, lean=.5, bare=.1, wear=2); s.dab(51, 16, 86, 20, 6, "#FFE6B8", CLAY[0])


def cloud(s):
    s.knife("M54 56C38 40 52 22 68 25C74 6 102 8 104 30C120 34 120 60 100 62L62 64Z", SKY[1], SKY[0], line="M46 50C60 20 100 16 116 46", mix=.42, bare=.1, wear=2); p = "M26 106C4 106 -2 78 20 72C20 48 52 42 62 62C78 54 94 66 90 80C104 86 100 106 84 106Z"; s.canvas(p); s.knife(p, CREAM[0], CREAM[1], round_=(56, 128), mix=.4, lean=-.4, bare=.15, wear=1.6); s.pull("M8 98C30 92 62 106 94 97", (12, 18, 11), CREAM[2], "#94A0C8", mix=.4, bare=.15); s.pull("M28 66C34 56 44 54 52 62", (5, 10, 5), WHITE, CREAM[0], bare=0, load=1.2)


def home(s):
    s.pull([(88, 8), (88, 40)], (15, 14), WOOD[1], WOOD[2], bare=0); s.canvas([(18, 54), (59, 18), (100, 54), (100, 111), (18, 111)]); s.knife([(15, 50), (62, 12), (62, 113), (15, 113)], PAPER[0], PAPER[1], ang=88, mix=.38, bare=.1, wear=2); s.knife([(57, 12), (103, 50), (103, 113), (58, 113)], PAPER[1], PAPER[2], ang=92, mix=.42, lean=-.5, bare=.1, wear=2); s.pull([(42, 73), (42, 113)], (22, 23), WOOD[1], WOOD[2], mix=.42, bare=0); s.dab(78, 78, 0, 21, 21, SKY[1], SKY[0], load=1.)
    s.pull([(64, 12), (112, 57)], (21, 22), RED[2], RED[1], mix=.42, bare=.1); s.pull([(64, 10), (5, 58)], (21, 24), RED[1], RED[0], mix=.45, lean=.5, bare=.1); s.dab(31, 34, -39, 20, 6, "#FFD0B0", RED[0])


def people(s):
    for x, C in ((24, SKY), (94, GOLD)): s.knife(f"M{x - 21} 100C{x - 22} 72 {x - 12} 60 {x} 60C{x + 12} 60 {x + 22} 72 {x + 21} 100Z", C[1], C[0] if x < 50 else C[2], ang=86, mix=.45, bare=.1, wear=2); s.knife(disc(x, 41, 15, 16), C[0], C[1], round_=(x + 24, 66), mix=.4, bare=0, wear=1.2)
    s.canvas("M32 112C30 74 42 58 59 58C76 58 88 74 86 112Z"); s.knife("M29 114C27 74 40 55 59 55C78 55 91 74 89 114Z", RED[1], RED[0], ang=86, mix=.45, lean=.7, bare=.1, wear=2); s.knife("M66 56C82 60 91 78 89 114L70 114C74 92 74 72 66 56Z", RED[2], RED[1], ang=86, bare=.1, wear=2); s.knife(disc(59, 29, 21, 22), PAPER[0], PAPER[1], round_=(92, 64), mix=.45, bare=0, wear=1.2)


def plants(s):
    for l, w, C in (("M58 76C44 56 20 50 4 52", (6, 22, 4), (LEAF[1], LEAF[2])), ("M60 76C74 56 98 50 114 54", (6, 22, 4), (LEAF[2], LEAF[1])), ("M58 74C50 46 34 28 18 18", (6, 25, 4), (LEAF[0], LEAF[1])), ("M60 74C68 46 84 28 100 18", (6, 25, 4), (LEAF[1], LEAF[0])), ("M59 76C54 46 58 22 60 1", (7, 27, 4), (LEAF[1], LEAF[0]))): s.pull(l, w, *C, mix=.45, bare=.1, wear=1.5)
    s.canvas([(32, 78), (86, 78), (80, 111), (38, 111)]); s.knife([(29, 78), (89, 78), (81, 114), (37, 114)], RED[1], RED[2], ang=88, mix=.42, lean=-.8, bare=.1, wear=2); s.pull("M24 77C46 73 72 81 94 76", 16, RED[1], RED[0], mix=.45, bare=0); s.dab(40, 95, 82, 16, 6, "#FFD0B0", RED[0])


def sleep(s):
    s.knife("M44 8C22 14 2 36 2 62C2 92 26 114 54 114C78 114 96 100 104 80C92 88 76 88 62 80C40 68 32 36 44 8Z", GOLD[1], GOLD[0], line="M30 20C8 54 20 104 60 104C78 104 92 96 100 84", mix=.45, lean=.6, bare=.15, wear=1.4); s.dab(17, 44, -70, 20, 8, "#FFF3B8", GOLD[0])
    for x, y, z in ((60, 33, 27), (91, 3, 20)): legs(s, [(x, y), (x + z, y), (x + 1, y + z), (x + z + 1, y + z)], z * .30, SKY[1], SKY[2], mix=.4)


def calm(s):
    s.pull("M4 98C36 90 84 106 114 96", (14, 26, 13), LEAF[1], LEAF[2], mix=.45, bare=.1); c = (59, 92)
    for a, l, w, C in ((-172, 54, 20, (RED[2], RED[1])), (-8, 54, 20, (RED[2], RED[1])), (-146, 62, 25, (RED[1], "#F7A08C")), (-34, 62, 25, (RED[1], RED[2])), (-119, 72, 26, ("#F7A08C", "#FFD9C4")), (-61, 72, 26, ("#F2806E", RED[1])), (-90, 80, 30, ("#FFC9B4", "#F7A08C"))): s.pull([polar(c, 4, a), polar(c, l, a)], (12, w, w * .9, 4), *C, mix=.45, bare=.05, wear=1.5)
    s.dab(59, 88, 0, 24, 12, GOLD[0], GOLD[1])


def sports(s):
    c = (59, 59); s.canvas(disc(*c, 51)); s.knife(disc(*c, 54), CLAY[1], CLAY[0], round_=(116, 124), mix=.45, lean=-.7, bare=.15, wear=1.2); s.knife(joined(arc(*c, 54, -32, 130), arc(40, 40, 58, 95, 0)), CLAY[2], CLAY[1], line=arc(*c, 45, -32, 130), mix=.45, bare=.15, wear=1.2)
    for l in ("M54 6C62 40 62 78 56 112", "M6 60C40 66 78 64 112 56", "M20 22C44 38 46 78 22 98", "M97 20C74 38 74 80 98 96"): s.pull(l, 5.5, DUSK[1], WOOD[2], bare=0, load=.9, wear=1)
    s.dab(33, 24, -42, 19, 8, "#FFE6B8", CLAY[0])


def work(s):
    legs(s, [(40, 40), (41, 14), (77, 14), (78, 40)], 9.5, DUSK[1], DUSK[0]); slab(s, 4, 34, 114, 110, 8, WOOD, .62); s.pull("M4 58C40 74 80 74 114 57", (9, 11, 9), WOOD[2], DUSK[1], bare=0); s.dab(59, 70, 90, 19, 17, GOLD[0], GOLD[1]); s.dab(18, 43, -5, 19, 6, "#FFE6B8", WOOD[0])


def gifts(s):
    s.canvas(rr(14, 56, 104, 111, 3)); s.pull([(33, 50), (34, 114)], (44, 43), RED[1], RED[0], mix=.42, lean=.5, bare=.15); s.pull([(85, 50), (84, 114)], (44, 43), RED[1], RED[2], mix=.5, lean=-.5, bare=.15); s.pull("M4 47C40 43 80 51 114 46", 23, RED[0], RED[1], mix=.45, bare=.1); s.pull([(59, 38), (60, 114)], (18, 19), GOLD[1], GOLD[0], mix=.42, bare=0); s.pull("M57 34C40 36 16 30 22 14C28 2 50 14 59 32", (8, 13, 13, 8), GOLD[1], GOLD[0], bare=0, wear=2); s.pull("M61 34C78 36 102 30 96 14C90 2 68 14 59 32", (8, 13, 13, 8), GOLD[1], GOLD[2], bare=0, wear=2); s.dab(59, 34, 0, 17, 15, GOLD[0], GOLD[1])


def tasks(s):
    c = (59, 59); s.canvas(disc(*c, 51)); s.knife(disc(*c, 54), LEAF[1], LEAF[0], round_=(118, 122), mix=.42, lean=-.7, bare=.2, wear=1.2); s.knife(joined(arc(*c, 54, -32, 130), arc(40, 40, 58, 95, 0)), LEAF[2], LEAF[1], line=arc(*c, 45, -32, 130), mix=.4, bare=.2, wear=1.2); s.pull([(30, 60), (52, 82)], (14, 17), WHITE, CREAM[1], bare=0, load=1.5); s.pull([(48, 82), (92, 34)], (16, 17, 14), WHITE, CREAM[1], mix=.35, bare=0, load=1.5)


def meetings(s):
    for e in (-1, 1): X = lambda x: 59 + e * x; C = (SKY[1], SKY[0]) if e < 0 else (SKY[2], SKY[1]); s.pull([(X(52), 18), (X(47), 72)], (15, 13), *C, mix=.42, bare=.05); s.pull([(X(52), 74), (X(22), 74)], 13, *C, bare=0); s.pull([(X(49), 76), (X(52), 111)], (9, 8), *C, bare=0); s.pull([(X(27), 76), (X(26), 111)], (9, 8), *C, bare=0)
    s.pull([(59, 52), (59, 106)], (13, 12), WOOD[2], WOOD[1], bare=0); s.pull("M25 50C46 46 72 54 93 49", (14, 15), WOOD[1], WOOD[0], mix=.45, bare=0); s.pull([(42, 108), (76, 107)], 11, WOOD[2], WOOD[1], bare=0)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Oil(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Palette Knife", has=JOBS, draw=draw, halo=.95)
