"""Palette Knife: things put down in a few broad strokes of thick oil color, warm where the light falls, cool in the shade, one thick pale dab where it sits. Drawn with spatula.py. Needs numpy and Pillow."""
from spatula import *
from scratched import ORDER

# light, middle and shade of each color
RED, GOLD, LEAF, SKY, PLUM, CREAM, DUSK = ("#F47A4A", "#D8392B", "#8C2146"), ("#FFDB62", "#F2A91E", "#BF6420"), ("#A9CC55", "#4C9C4C", "#1F5F60"), ("#76BCE4", "#2B73C0", "#25418A"), ("#C99ADB", "#8353B0", "#46337F"), ("#FFF7E2", "#F3DFB8", "#A7A9C6"), ("#6C6790", "#3A3659", "#25223E")
WHITE = "#FFFCF2"


def phone(s):
    q = lambda p: (turned(p, -135, (59, 49)) - 59) * .90 + 59; s.canvas(q(drawn("M19 50C22 34 38 29 59 29C80 29 96 34 99 50", 24, 20, 24)))
    s.pull(q("M19 32C17 44 20 54 18 66"), (29, 33), RED[1], RED[0], lean=.5, mix=.35); s.pull(q("M99 32C101 44 98 54 100 66"), (29, 33), RED[2], RED[1], lean=.4, mix=.45)
    s.pull(q("M4 32C30 22 86 21 114 33"), (20, 24, 22, 24, 20), RED[1], RED[0], mix=.45, bare=.3); s.pull(q("M20 23C36 17 56 16 76 18"), (5, 10, 6), RED[0], "#FFB071", mix=.35, bare=.3)
    s.pull(q("M-2 70C12 72 26 71 40 70"), 11, DUSK[1], DUSK[0], mix=.35, bare=0); s.pull(q("M78 70C92 72 106 71 120 70"), 11, DUSK[1], DUSK[2], mix=.35, bare=0); s.dab(*q([(15, 50)])[0], -45, 17, 7)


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
    c = (59, 70); s.knife(disc(*c, 33), DUSK[1], DUSK[0], round_=(105, 120), mix=.4, lean=-.3, bare=.05, load=1.2); s.knife(disc(*c, 21), SKY[1], SKY[2], round_=(20, 25), mix=.45, lean=.6, bare=0); s.pull(arc(*c, 13, 15, 115), (4, 8, 4), SKY[0], SKY[1], bare=0); s.dab(52, 62, -40, 15, 8)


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


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Oil(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Palette Knife", has=JOBS, draw=draw, halo=.95)
