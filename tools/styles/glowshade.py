"""Colored Shadow: soft shapes stacked in three to six layers, bright runs of color that change their hue, no line. Each layer shades the next one in color, and below lies a wide shadow of the thing's own colors, never gray."""
from pen import *
from PIL import Image
from drawing import fill, stroke, over, solid, moved, picture
from bag import disc, egg, box, rgb
from icons import blur

I = np.eye(3)
FIRE, PEACH, PINK, BERRY, GRAPE, INDIGO, SKY, SEA, MINT, LEAF, SUN, MILK = (("#FFB02E", "#FF5A3C", "#F0246E"), ("#FFD9A0", "#FF9A6B"), ("#FF8AC0", "#F2388F", "#C81E9E"), ("#FF4F9A", "#A51FD0"), ("#B45CFF", "#6A2BE8"), ("#5B4BF0", "#2A1A9C"), ("#4FD8FF", "#2277F2"),
    ("#3BF0D8", "#12A8E0"), ("#A8FBD0", "#28D3B4"), ("#B9F25A", "#1FB866"), ("#FFEE6B", "#FFAE1F"), ("#FFFFFF", "#DCE6FF"))


class Glow:
    def __init__(s, px, size=.8, move=(54, 54), turn=0): s.px, s.k, s.size, s.move, s.turn = px, px / 108, size, move, turn; s.all = np.zeros((px, px, 4), np.float32); s.last = None

    def points(s, d, turn, at):
        out = []; c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for q, z in trace(d):
            q = np.array(q, float) - at; q = np.c_[c * q[:, 0] - n * q[:, 1], n * q[:, 0] + c * q[:, 1]] + at; out.append((((q - 54) * s.size + s.move) * s.k, z))
        return [([list(v) for v in q], z) for q, z in out]

    def lay(s, d, colors, way=135, wide=0, shade=.55, turn=0, at=(54, 54), inside=None, fall=(0, 2.4), soft=2.6, rim=.34):
        """One layer. way is where its colors run to, 0 is up, 90 to the right; inside keeps it within an earlier shape."""
        p = s.points(d, turn, at); m = stroke(p, wide * s.size * s.k, I, s.px) if wide else fill(p, I, s.px); z = s.k * s.size
        if inside is not None: m = m * inside
        y, x = np.nonzero(m > .02); u, v = math.sin(math.radians(way)), -math.cos(math.radians(way)); g = np.mgrid[0:s.px, 0:s.px].astype(np.float32); t = g[1] * u + g[0] * v; q = t[y, x]
        t = np.clip((t - q.min()) / max(1, np.ptp(q)), 0, 1); c = np.stack([rgb(h) for h in colors]); f3 = np.stack([np.interp(t, np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)], -1).astype(np.float32)
        if shade:
            near = np.clip(moved(blur(m, soft * z), fall[0] * z, fall[1] * z), 0, 1)[..., None] * shade; tint = c.mean(0) * .45 + np.array([.10, 0, .22])
            s.all[..., :3] *= 1 - near * (1 - np.clip(tint, 0, 1))
        if rim: f3 = f3 + (1 - f3) * (np.clip(1 - moved(blur(m, 1.4 * z), .9 * z, 1.7 * z), 0, 1) * rim)[..., None]
        s.all = over(s.all, np.concatenate([f3 * m[..., None], m[..., None]], -1).astype(np.float32)); s.last = m; return s

    def edge(s, width=1.35, light=.022):
        """A fine edge that is no line of one color: everywhere the deep tone of what lies beside it, dark enough to hold on light and on middle gray."""
        a, r = s.all[..., 3], width * s.k; z = a.copy()
        for q in range(32): z = np.maximum(z, moved(a, r * math.sin(q * math.pi / 16), r * math.cos(q * math.pi / 16)))
        q = np.stack([blur(s.all[..., i], 1.3 * s.k) for i in range(4)], -1); c = np.clip(q[..., :3] / np.maximum(q[..., 3:], 1e-3), 0, 1); c = np.clip(c - .88 * c.min(-1, keepdims=True), 0, 1) ** 2.2; c = c + c.max(-1, keepdims=True) * np.array([.16, 0, .30]) + 1e-4; c = np.clip(c * light / (c @ np.array([.2126, .7152, .0722]))[..., None], 0, 1) ** (1 / 2.2)
        s.all = over(np.concatenate([c * z[..., None], z[..., None]], -1).astype(np.float32), s.all); return s

    def done(s, below=True):
        if not below: return picture(s.all)
        out = np.zeros_like(s.all)
        for r, down, much in ((4.6, 6.4, .52), (2.4, 3.2, .34)):
            q = np.stack([moved(blur(s.all[..., i], r * s.k), 0, down * s.k) for i in range(4)], -1); c = q[..., :3] / np.maximum(q[..., 3:], 1e-4); g = c.mean(-1, keepdims=True)
            c = np.clip(g + (c - g) * 1.5, 0, 1) * .94; a = np.clip(q[..., 3:] * much, 0, .56); out = over(out, np.concatenate([c * a, a], -1).astype(np.float32))
        e = (np.arange(s.px) + .5) / s.k; e = np.clip((np.minimum(e, 108 - e) - 1.2) / 5, 0, 1); out *= (np.minimum(e[:, None], e[None]) ** .7)[..., None].astype(np.float32)      # it is gone before the picture ends
        return picture(over(out, s.all))


def phone(s):
    s.lay(arc(50, 58, 45, 18, 72), SKY, 135, 10).lay(arc(50, 58, 27, 16, 74), SEA, 135, 10)
    k = dict(turn=-135, at=(54, 54)); s.lay("M17 58C17 32 36 26 54 26S91 32 91 58", ("#FF4F9A", "#A51FD0", "#5B2BE8"), 135, 22, **k)
    s.lay(box(1, 48, 33, 29, 11), FIRE, 150, fall=(1.5, 1.5), **k).lay(box(74, 48, 33, 29, 11), ("#B45CFF", "#4A3BF0"), 120, fall=(-1, 2), **k)


def messages(s):
    s.lay("M50 6H84C97 6 104 14 104 27V46C104 58 97 66 86 67L94 82L70 67H50C38 67 31 59 31 47V26C31 14 38 6 50 6Z", FIRE, 120)
    s.lay("M24 32H62C76 32 84 40 84 53V66C84 79 76 87 62 87H38L16 102L20 86C9 84 4 77 4 66V53C4 40 11 32 24 32Z", ("#4FD8FF", "#4A6BFF", "#7A2BE8"), 135, fall=(1.5, 1.5)); m = s.last
    s.lay("M0 78C24 90 60 66 90 56V110H0Z", ("#7A3BF5", "#4A1FC0"), 120, inside=m, rim=.2, shade=.3)
    for x in (25, 44, 63): s.lay(disc(x, 59, 6.6), MILK, 180, soft=1.8)


def mail(s):
    s.lay("M4 48C4 42 6 39 11 35L46 9C51 5 57 5 62 9L97 35C102 39 104 42 104 48V80H4Z", ("#7A3BF5", "#3A1AA8"), 160)
    s.lay(box(16, 18, 76, 66, 9), ("#FFE2AE", "#FFB878"), 170).lay("M30 34H64M30 47H78", ("#FF9A6B", "#F2388F"), 90, 6, shade=0, rim=0)
    s.lay("M4 44C20 56 36 64 54 72L20 102C10 102 4 96 4 86Z", SKY, 135, fall=(1, 1.5)).lay("M104 44C88 56 72 64 54 72L88 102C98 102 104 96 104 86Z", ("#3BA0FF", "#4A2BE0"), 200, fall=(-1, 1.5))
    s.lay("M8 97L42 68C50 61 58 61 66 68L100 97C97 101 92 102 88 102H20C16 102 11 101 8 97Z", FIRE, 110, fall=(0, -1.6))


def camera(s):
    s.lay("M34 24L39 14C41 10 44 9 48 9H64C68 9 71 10 73 14L78 24V40H34Z", ("#B45CFF", "#7A2BE8"), 160)
    s.lay(box(4, 21, 100, 76, 19), FIRE, 125); m = s.last
    s.lay("M0 66C26 40 52 88 108 52V110H0Z", ("#F2388F", "#A51FD0"), 110, inside=m, rim=.2, fall=(0, -1.8)).lay("M0 84C32 66 66 104 108 74V110H0Z", ("#A02BE8", "#5B1FC8"), 110, inside=m, rim=.2, fall=(0, -1.8))
    s.lay(disc(54, 59, 29), MILK, 160).lay(disc(54, 59, 22), INDIGO, 150, shade=.3).lay(disc(54, 59, 16), ("#2FD8FF", "#3B5BF5"), 160, shade=.7).lay("M42 59A12 12 0 0 1 54 47C54 54 49 59 42 59Z", MILK, 135, shade=0, rim=0)
    s.lay(disc(88, 36, 5.4), SUN, 150)


def photos(s):
    s.lay(box(14, 8, 82, 82, 20), PINK, 135, turn=10).lay(box(6, 14, 90, 86, 21), ("#8AF0FF", "#4FA8FF", "#6A5BF5"), 180); m = s.last
    s.lay(disc(68, 40, 14), SUN, 150, inside=m).lay("M0 74C14 48 28 40 40 56S62 82 102 58V110H0Z", ("#8A6BFF", "#5B2BE0"), 160, inside=m, fall=(0, -2))
    s.lay("M0 88C28 78 40 54 64 62S88 76 102 74V110H0Z", ("#FF5AA8", "#B51FC8"), 150, inside=m, fall=(0, -2)).lay("M0 84C24 78 44 88 62 90S90 82 102 86V110H0Z", ("#FFB02E", "#FF5A5A"), 90, inside=m, fall=(0, -2))


def maps(s):
    s.lay(egg(54, 86, 49, 17), LEAF, 120).lay(egg(54, 85, 32, 10.5), SEA, 120, shade=.35).lay(egg(54, 85, 15, 5), INDIGO, 120, shade=.35)
    s.lay("M54 87C43 70 20 58 20 36A34 34 0 0 1 88 36C88 58 65 70 54 87Z", FIRE, 150); m = s.last
    s.lay("M54 0C76 22 74 60 54 87L100 80V0Z", ("#F2388F", "#A51FD0"), 160, inside=m, fall=(-2, 0), rim=.15).lay(disc(54, 36, 16.5), MILK, 160).lay(disc(54, 36, 8.6), SUN, 150, shade=.3)


def calendar(s):
    s.lay(box(12, 18, 88, 84, 18), GRAPE, 150, turn=5).lay("M22 14H86C96 14 102 20 102 30V72C92 76 80 86 76 100H22C12 100 6 94 6 84V30C6 20 12 14 22 14Z", ("#FFE6C4", "#FFC2DC", "#F593CC"), 160); m = s.last
    s.lay("M6 0H102V40C74 32 40 50 6 42Z", FIRE, 100, inside=m)
    for i, (x, y) in enumerate(((24, 58), (42, 58), (60, 56), (79, 54), (24, 76), (42, 76), (60, 75))): s.lay(box(x - 5.6, y - 5.6, 11.2, 11.2, 4), (SEA, GRAPE, PINK, SKY, PINK, SUN, GRAPE)[i], 135, soft=1.2, shade=.3)
    s.lay("M102 70C92 76 80 86 74 101C80 88 78 80 77 75C84 77 94 76 102 70Z", SKY, 135, fall=(-1, -1))
    for x in (32, 76): s.lay(f"M{x} 9V25", INDIGO, 180, 9.5)


def clock(s):
    s.lay(disc(54, 54, 49), ("#B45CFF", "#5B2BE8", "#2A1A9C"), 150).lay(disc(54, 54, 38), ("#5FE8FF", "#2F8FF5"), 160)
    s.lay("M54 54V16A38 38 0 0 1 87 73Z", FIRE, 140, fall=(-1, 2)).lay("M54 54L87 73A38 38 0 0 1 35 87Z", ("#F2388F", "#8A2BE8"), 220, fall=(0, 2))
    s.lay("M54 54V26", MILK, 180, 7.6).lay("M54 54L73 65", MILK, 120, 7.6).lay(disc(54, 54, 7.5), SUN, 150)


def music(s):
    s.lay("M40 28V84", ("#4FA8FF", "#4A2BE0"), 180, 12).lay("M90 18V74", ("#A02BE8", "#5B2BE8"), 180, 12)
    s.lay(egg(27, 86, 20, 15.5), FIRE, 140, turn=-18, at=(27, 86)).lay(egg(77, 76, 20, 15.5), PINK, 140, turn=-18, at=(77, 76))
    s.lay("M34 18C52 26 72 0 96 6V34C74 28 54 54 34 44Z", ("#3BF0D8", "#2F9FF5", "#4A5BF5"), 100).lay("M34 18C52 26 72 0 96 6V18C74 12 54 38 34 30Z", ("#FFEE6B", "#FF9A3C", "#FF4F7A"), 95, shade=.4)


def weather(s):
    s.lay(petals(68, 40, 34, 3.6, 10), ("#FFE45C", "#FF9A2B"), 150).lay(disc(68, 40, 24), FIRE, 150, shade=.4)
    c = "M24 82C12 82 3 74 3 63S12 45 23 45C26 33 37 25 50 25S72 34 74 47C87 45 97 53 97 64S88 82 77 82Z"
    s.lay("M46 82C36 82 29 75 29 66S36 51 46 50C49 41 58 35 68 35S85 42 87 52C98 51 106 58 106 67S99 82 90 82Z", ("#B08AFF", "#6A3BF0"), 170, fall=(0, -1))
    s.lay("M20 98C9 98 2 91 2 81S9 65 19 64C22 53 32 46 43 46S63 54 65 65C76 64 84 71 84 81S76 98 66 98Z", ("#D2F3FF", "#8FE0FF", "#4FB8FF"), 170, fall=(1, -1)); m = s.last
    s.lay("M0 92C22 96 30 76 48 80S70 92 90 84V104H0Z", ("#5FD0FF", "#2F7FF5"), 120, inside=m, rim=.25, fall=(0, -1.4), shade=.25)


def wheel(r, deep, n, turn=0, hard=2.4):
    """A cog with soft teeth."""
    p = [(r + deep * math.tanh(hard * math.cos(math.radians(k * 2) * n)), math.radians(k * 2 + turn)) for k in range(180)]
    return "M" + "L".join(f"{54 + a * math.sin(t):.2f} {54 - a * math.cos(t):.2f}" for a, t in p) + "Z"


def settings(s):
    s.lay(wheel(42, 6.6, 8), ("#4FD8FF", "#3B6BFA", "#5B2BE8"), 145).lay(disc(54, 54, 29), PINK, 145).lay(wheel(20.5, 3.6, 8, 22.5), FIRE, 145).lay(disc(54, 54, 9.5), INDIGO, 160, shade=.3)


def store(s):
    s.lay("M42 40V24A18 18 0 0 1 78 24V40", GRAPE, 180, 8)
    s.lay("M20 32H88C94 32 97 35 98 41L104 88C105 97 100 103 91 103H17C8 103 3 97 4 88L10 41C11 35 14 32 20 32Z", FIRE, 140); m = s.last
    s.lay("M0 72C30 54 62 92 110 60V110H0Z", ("#FF4F9A", "#A51FD0"), 110, inside=m, rim=.2, fall=(0, -2)).lay("M0 90C34 72 66 110 110 80V110H0Z", ("#8A3BF5", "#4A1FC8"), 110, inside=m, rim=.2, fall=(0, -2))
    s.lay("M30 50V31A18 18 0 0 1 66 31V50", SUN, 170, 8)


def health(s):
    h = "M54 101C26 82 4 66 4 40C4 23 16 12 31 12C42 12 50 18 54 26C58 18 66 12 77 12C92 12 104 23 104 40C104 66 82 82 54 101Z"
    s.lay(h, ("#FF9A5A", "#FF3D6E", "#E01F8A"), 140); m = s.last
    s.lay("M54 26C58 18 66 12 77 12C92 12 104 23 104 40C104 66 82 82 54 101C84 70 78 40 54 26Z", ("#F2388F", "#A51FD0"), 160, inside=m, fall=(-2, 0), rim=.2)
    s.lay("M0 66C24 52 40 88 62 74S92 52 108 60V110H0Z", ("#8A3BF5", "#5B1FC8"), 100, inside=m, rim=.22, fall=(0, -2))
    s.lay("M16 50H36L44 34L56 66L64 50H90", MILK, 90, 6.6)


def food(s):
    s.lay("M10 80H98V84C98 96 90 102 80 102H28C18 102 10 96 10 84Z", ("#FFB84F", "#F07A2B"), 160)
    s.lay(box(5, 67, 98, 19, 9.5), ("#A8343C", "#5B1440"), 160).lay("M8 62H100L84 70L66 82C62 85 58 85 54 81L42 70L8 68Z", SUN, 160)
    s.lay("M4 58C4 50 104 50 104 58C104 68 95 70 90 64C85 72 74 72 70 64C65 72 54 72 50 64C45 72 34 72 30 64C25 72 14 72 12 65C7 67 4 64 4 58Z", LEAF, 150).lay(box(10, 48, 88, 13, 6.5), ("#FF6B5A", "#E01F4F"), 120)
    s.lay("M8 50C8 22 28 8 54 8S100 22 100 50C100 54 97 55 94 55H14C11 55 8 54 8 50Z", ("#FFD27A", "#FF9A3C", "#F2672B"), 155)
    for x, y, t in ((36, 28, -20), (56, 20, 5), (74, 30, 24), (54, 37, 0)): s.lay(egg(x, y, 4.6, 2.8), ("#FFFBE8", "#FFE9B0"), 160, turn=t, at=(x, y), soft=1, shade=.3, rim=0)


def home(s):
    s.lay("M82 14V44", GRAPE, 180, 13).lay("M16 46L54 16L92 46V84C92 95 86 101 75 101H33C22 101 16 95 16 84Z", ("#8AF5FF", "#3BA8FF", "#4A5BF5"), 160); m = s.last
    s.lay("M10 88C36 70 62 104 98 78V110H10Z", ("#5B7BFF", "#5B2BE8"), 110, inside=m, rim=.2, fall=(0, -1.6))
    s.lay("M34 101V74A20 20 0 0 1 74 74V101Z", FIRE, 150, inside=m, fall=(0, -1)).lay("M42.5 101V75A11.5 11.5 0 0 1 65.5 75V101Z", SUN, 170, inside=m, fall=(0, -1), shade=.35)
    s.lay("M54 15L98 50", ("#F2388F", "#8A2BE8"), 120, 17).lay("M10 50L54 15", ("#FF5A5A", "#FFB02E"), 60, 17, fall=(1.6, 1.6))


def pets(s):
    s.lay("M58 6C86 6 105 26 105 55S84 101 54 101S4 82 4 58S26 6 58 6Z", FIRE, 140); m = s.last
    s.lay("M58 6C90 4 110 30 104 62C98 40 82 22 58 6Z", BERRY, 140, inside=m, rim=.2, fall=(-1, 1.5)).lay("M34 0C52 14 60 26 62 42C50 30 40 20 26 12Z", ("#FF6B5A", "#F2388F"), 140, inside=m, rim=.1, shade=.35)
    s.lay("M97 62C96 92 64 97 31 91", ("#A51FD0", "#F2388F", "#FFB02E"), 270, 18, fall=(0, -1.6)).lay("M38 92L31 91", MILK, 180, 18, shade=0, rim=0)
    s.lay("M12 60C8 48 9 38 13 30C22 33 29 38 34 44C40 42 48 42 54 44C59 38 66 33 75 30C79 38 80 48 76 60C78 76 64 86 44 86S10 76 12 60Z", ("#FFC95A", "#FF8A3C", "#FF5A5A"), 160, fall=(1, 1))
    s.lay("M17 38C22 40 26 43 29 46L18 53C16 48 16 43 17 38ZM71 38C66 40 62 43 59 46L70 53C72 48 72 43 71 38Z", PINK, 160, shade=.2, rim=0).lay(egg(44, 73, 15, 10), MILK, 170, shade=.2)
    s.lay("M23 62C25 67 32 67 34 62M54 62C56 67 63 67 65 62", ("#5B1F7A", "#5B1F7A"), 90, 3.2, shade=0, rim=0).lay("M40 68H48L44 73Z", BERRY, 150, shade=0, rim=0).lay("M44 73C44 77 40 78 38 76M44 73C44 77 48 78 50 76", ("#5B1F7A", "#5B1F7A"), 90, 2.2, shade=0, rim=0)


CREAM, WINE = ("#FFE2AE", "#FFB878"), ("#A8343C", "#5B1440")


def video(s):
    s.lay(box(6, 40, 96, 62, 15), ("#5B7BFF", "#5B2BE8", "#3A1AA8"), 145); m = s.last
    s.lay("M0 84C30 66 60 104 108 78V110H0Z", BERRY, 110, inside=m, rim=.2, fall=(0, -2)).lay("M43 57C43 53 46 52 49 54L70 67C73 69 73 72 70 74L49 87C46 89 43 88 43 84Z", SUN, 140)
    s.lay("M8 30L88 5C93 4 97 6 98 10L100 17C101 21 99 25 95 26L18 49H6V38C5 34 5 31 8 30Z", FIRE, 100); m = s.last
    for x in (18, 46, 74): s.lay(f"M{x} {30-x*.31:.1f}L{x+13} {26-x*.31:.1f}L{x+25} {44-x*.31:.1f}L{x+12} {48-x*.31:.1f}Z", ("#FFF3D6", "#FFD9A0"), 160, inside=m, shade=.2, rim=0)


def browser(s):
    s.lay(disc(50, 52, 46), ("#4FD8FF", "#3B7BFA", "#3A2BD0"), 145); m = s.last
    s.lay("M0 20C20 14 40 14 46 26S34 40 40 50S24 70 12 60S4 44 0 40Z", LEAF, 140, inside=m, shade=.4).lay("M58 0C56 16 68 22 78 20S96 34 104 28V0Z", LEAF, 160, inside=m, shade=.4)
    s.lay("M30 74C42 64 58 72 56 84S44 102 36 100S20 84 30 74Z", ("#3BE0B0", "#12A89A"), 150, inside=m, shade=.4)
    s.lay("M56 48L101 65C105 67 105 71 101 73L84 80L77 97C75 101 71 101 69 97L51 53C49 49 52 46 56 48Z", FIRE, 140, fall=(1.4, 2.4))


def files(s):
    s.lay("M8 26C8 17 13 12 22 12H38C44 12 46 14 50 18L54 22H86C95 22 100 27 100 36V84H8Z", ("#7A3BF5", "#4A1FC0"), 160)
    s.lay(box(20, 20, 68, 60, 8), CREAM, 170, turn=-5).lay(box(18, 30, 72, 50, 8), ("#FF8AC0", "#F2388F"), 160, turn=3)
    s.lay("M16 42H92C101 42 106 47 104 56L98 90C97 98 92 102 84 102H24C16 102 11 98 10 90L4 56C2 47 7 42 16 42Z", ("#4FD8FF", "#3B8BFA", "#4A4BF0"), 135); m = s.last
    s.lay("M0 82C34 62 62 100 110 72V110H0Z", ("#4A6BFF", "#5B2BE8"), 110, inside=m, rim=.22, fall=(0, -2))


def notes(s):
    s.lay(box(10, 10, 74, 92, 14), ("#7A3BF5", "#4A1FC0"), 150, turn=-5).lay("M24 6H74C83 6 88 11 88 20V74L62 102H24C15 102 10 97 10 88V20C10 11 15 6 24 6Z", SUN, 160)
    s.lay("M88 72C78 72 70 74 66 78S62 92 62 102C76 98 86 88 88 72Z", FIRE, 140, fall=(-1.4, -1)).lay("M26 28H70M26 44H62M26 60H50", ("#FF7A3C", "#F2388F"), 90, 6.4, shade=0, rim=0)
    k = dict(turn=38, at=(78, 52)); s.lay(box(70, 4, 16, 18, 6), PINK, 160, **k).lay("M70 16H86V78L78 94L70 78Z", ("#4FD8FF", "#4A5BF5"), 100, **k).lay("M70 78H86L78 94Z", CREAM, 120, shade=.3, **k)


def calculator(s):
    s.lay(box(12, 4, 84, 100, 19), ("#8A6BFF", "#5B2BE8", "#3A1AA8"), 150); m = s.last
    s.lay("M0 70C36 50 70 90 110 60V110H0Z", ("#A02BE8", "#5B1FC8"), 120, inside=m, rim=.2, fall=(0, -2)).lay(box(23, 15, 62, 24, 8), ("#8AF5E8", "#2FC0F0"), 120).lay("M66 27H75", INDIGO, 90, 6, shade=0, rim=0)
    for i in range(9):
        x, y = 33 + i % 3 * 21, 53 + i // 3 * 17.5; s.lay(box(x - 7.6, y - 6.6, 15.2, 13.2, 5), (FIRE if i % 3 == 2 else MILK if i != 7 else SUN), 150, soft=1.8)


def games(s):
    s.lay("M30 24H78C94 24 101 40 105 64C108 84 100 96 90 94C80 92 76 80 68 74H40C32 80 28 92 18 94C8 96 0 84 3 64C7 40 14 24 30 24Z", ("#4FD8FF", "#4A6BFF", "#6A2BE8"), 140); m = s.last
    s.lay("M78 24C94 24 101 40 105 64C108 84 100 96 90 94C80 92 76 80 68 74C58 56 62 36 78 24Z", ("#FF5AA8", "#A51FD0"), 160, inside=m, fall=(-2, 0), rim=.2)
    s.lay("M32 38V62M20 50H44", MILK, 150, 9)
    for x, y, c in ((80, 38, SUN), (92, 50, SEA), (80, 62, FIRE), (68, 50, MILK)): s.lay(disc(x, y, 5.8), c, 150, soft=1.6)


def contacts(s):
    for y, c in ((18, FIRE), (44, SUN), (70, SEA)): s.lay(box(80, y, 24, 20, 7), c, 100)
    s.lay(box(8, 4, 84, 100, 17), ("#FF5AA8", "#A51FD0", "#6A2BE8"), 145); m = s.last; s.lay(box(0, 0, 22, 110), ("#7A2BE8", "#4A1FC0"), 170, inside=m, rim=.15, fall=(2, 0))
    s.lay(disc(57, 52, 27), CREAM, 160); m = s.last; s.lay("M30 84C30 66 42 62 57 62S84 66 84 84Z", SKY, 140, inside=m, shade=.4, fall=(0, -1)).lay(disc(57, 47, 11), FIRE, 150)


def wallet(s):
    s.lay(box(16, 8, 70, 50, 9), SEA, 120, turn=-9).lay(box(18, 16, 72, 50, 9), FIRE, 120, turn=-3)
    s.lay("M18 30H88C98 30 104 36 104 46V86C104 96 98 102 88 102H20C10 102 4 96 4 86V42C4 34 10 30 18 30Z", ("#A46BFF", "#6A2BE8", "#3A1AA8"), 145); m = s.last
    s.lay("M0 78C32 60 66 98 110 72V110H0Z", ("#6A2BE8", "#3A1AA8"), 110, inside=m, rim=.2, fall=(0, -2)).lay("M76 52H104V80H76C68 80 63 74 63 66S68 52 76 52Z", PINK, 130, fall=(-1.4, 1)).lay(disc(78, 66, 6), SUN, 150)


def bank(s):
    s.lay(box(14, 40, 80, 48, 4), ("#5B2BE8", "#2A1A9C"), 170)
    for x, c in ((14, SKY), (36, SKY), (58, SKY), (80, SKY)): s.lay(box(x, 42, 15, 48, 5), ("#8AF0FF", "#3B9BFA"), 170, fall=(1.4, 1))
    s.lay(box(4, 84, 100, 18, 8), ("#FF5AA8", "#A51FD0"), 110).lay("M49 6C53 4 56 4 60 6L101 29C106 32 105 46 99 46H9C3 46 3 32 8 29Z", FIRE, 120)
    s.lay("M0 42C36 30 70 50 110 36V48H0Z", ("#F2388F", "#C81E9E"), 100, inside=s.last, rim=.2, fall=(0, -1.4)).lay(disc(54, 25, 8), SUN, 150)


def shopping(s):
    s.lay("M5 14H14C19 14 21 16 22 21L32 72C33 77 36 79 41 79H88", GRAPE, 120, 9)
    s.lay("M24 24H96C103 24 106 28 104 35L96 60C94 66 90 69 84 69H40C35 69 32 66 31 61Z", FIRE, 120); m = s.last
    s.lay("M20 52C44 34 70 66 110 40V80H20Z", ("#FF4F9A", "#A51FD0"), 110, inside=m, rim=.22, fall=(0, -2))
    for x in (44, 82): s.lay(disc(x, 94, 9.6), ("#4FD8FF", "#4A4BF0"), 150).lay(disc(x, 94, 3.8), MILK, 150, shade=.3)


def flights(s):
    k = dict(turn=42)
    s.lay("M42 84L26 97V105L54 99L82 105V97L66 84Z", GRAPE, 160, **k).lay("M48 34L4 62C2 64 1 66 1 69V77L50 66Z", ("#4FD8FF", "#3B6BFA"), 200, **k).lay("M60 34L104 62C106 64 107 66 107 69V77L58 66Z", ("#5B8BFF", "#5B2BE8"), 160, **k)
    s.lay("M54 1C64 1 67 14 67 28C67 56 63 80 58 98C57 102 51 102 50 98C45 80 41 56 41 28C41 14 44 1 54 1Z", ("#FFD27A", "#FF7A4C", "#F2388F"), 175, **k); m = s.last
    s.lay("M46 18C48 12 60 12 62 18L60 25H48Z", INDIGO, 160, shade=0, rim=0, **k)


def travel(s):
    s.lay("M36 34V14C36 8 39 5 45 5H63C69 5 72 8 72 14V34", GRAPE, 170, 8).lay(box(18, 92, 16, 13, 6), INDIGO, 160).lay(box(74, 92, 16, 13, 6), INDIGO, 160)
    s.lay(box(6, 26, 96, 72, 18), ("#3BF0D8", "#1FA8E8", "#3B6BFA"), 145); m = s.last
    s.lay("M0 74C36 56 66 96 110 66V110H0Z", ("#3B7BFA", "#4A2BE0"), 110, inside=m, rim=.22, fall=(0, -2)).lay(box(24, 20, 11, 84), ("#FF8A4C", "#F0246E"), 180, inside=m, fall=(1.4, 0)).lay(box(73, 20, 11, 84), ("#FF8A4C", "#F0246E"), 180, inside=m, fall=(1.4, 0))
    s.lay(disc(54, 56, 12.5), SUN, 150).lay("M54 48L56.4 53.4L62 54L57.8 57.8L59 63.4L54 60.6L49 63.4L50.2 57.8L46 54L51.6 53.4Z", FIRE, 150, shade=0, rim=0)


def car(s):
    s.lay("M20 48C24 28 32 16 48 16H64C78 16 86 28 92 48Z", ("#8A6BFF", "#5B2BE8"), 150).lay("M30 46C33 32 39 25 49 25H52V46ZM59 25H64C73 25 78 32 82 46H59Z", ("#A8F5FF", "#4FB8FF"), 150, shade=.4)
    s.lay("M16 42H88C100 42 106 50 106 62V74C106 80 103 83 97 83H11C5 83 2 80 2 74V60C2 48 6 42 16 42Z", FIRE, 120); m = s.last
    s.lay("M0 72C32 54 66 82 110 62V90H0Z", ("#F2388F", "#A51FD0"), 100, inside=m, rim=.2, fall=(0, -1.8)).lay(box(-2, 52, 13, 9, 4), SUN, 120, inside=m, shade=.3)
    for x in (28, 82): s.lay(disc(x, 82, 15), INDIGO, 150).lay(disc(x, 82, 6.6), SEA, 150, shade=.4)


def train(s):
    s.lay("M36 88L16 106M72 88L92 106", GRAPE, 180, 8).lay("M28 100H80", GRAPE, 90, 6)
    s.lay("M40 4H68C84 4 92 14 92 30V78C92 88 86 94 76 94H32C22 94 16 88 16 78V30C16 14 24 4 40 4Z", ("#4FD8FF", "#3B7BFA", "#4A2BE0"), 150); m = s.last
    s.lay("M0 66C32 48 66 82 110 58V110H0Z", FIRE, 100, inside=m, rim=.22, fall=(0, -2)).lay("M0 82C36 68 70 98 110 78V110H0Z", BERRY, 100, inside=m, rim=.22, fall=(0, -2))
    s.lay(box(25, 22, 58, 30, 10), INDIGO, 150, shade=.35).lay("M25 44C25 28 40 22 58 22H35C29 22 25 26 25 32Z", ("#8AF0FF", "#4FA8FF"), 150, shade=0, rim=0).lay(box(42, 9, 24, 7, 3.5), SUN, 100)
    for x in (31, 77): s.lay(disc(x, 76, 5.6), SUN, 150)


def fitness(s):
    k = dict(turn=-35); s.lay("M2 54H106", ("#FFE45C", "#FF9A2B"), 120, 13, **k)
    s.lay(box(8, 28, 20, 52, 9), PINK, 150, **k).lay(box(80, 28, 20, 52, 9), ("#4FD8FF", "#4A4BF0"), 150, **k)
    s.lay(box(20, 14, 21, 80, 10), ("#B45CFF", "#6A2BE8", "#3A1AA8"), 160, fall=(1.6, 1.6), **k).lay(box(67, 14, 21, 80, 10), FIRE, 160, fall=(1.6, 1.6), **k)


def news(s):
    s.lay("M78 30H92C100 30 104 34 104 42V84C104 96 98 102 88 102H70Z", ("#7A3BF5", "#4A1FC0"), 160).lay("M18 8H74C82 8 86 12 86 20V86C86 94 88 100 92 102H22C10 102 4 96 4 84V22C4 13 9 8 18 8Z", CREAM, 155)
    s.lay(box(15, 19, 60, 15, 6), FIRE, 100, shade=.35).lay(box(15, 42, 28, 26, 7), SKY, 150, shade=.35); m = s.last; s.lay("M10 64C20 50 30 60 46 54V72H10Z", LEAF, 130, inside=m, shade=.3, fall=(0, -1))
    s.lay("M53 46H73M53 60H73M18 79H72M18 91H58", GRAPE, 100, 5.6, shade=0, rim=0)


def books(s):
    s.lay("M54 26C38 14 20 14 4 20V92C20 88 38 90 54 102C70 90 88 88 104 92V20C88 14 70 14 54 26Z", ("#7A3BF5", "#4A1FC0"), 160)
    s.lay("M54 24C44 10 28 6 12 10V80C28 78 44 82 54 94Z", ("#FFE2AE", "#FFA06B"), 110).lay("M54 24C64 10 80 6 96 10V80C80 78 64 82 54 94Z", ("#FF9A5A", "#F2388F"), 110)
    s.lay("M22 28C30 28 38 30 44 36M22 44C30 44 38 46 44 52M22 60C30 60 38 62 44 68", FIRE, 120, 5, shade=0, rim=0).lay("M72 14C78 11 84 10 90 10V50L81 42L72 52Z", SEA, 160)


def recorder(s):
    s.lay("M20 48C20 96 88 96 88 48", ("#4FD8FF", "#4A4BF0"), 90, 9.5).lay("M54 84V100M36 101H72", GRAPE, 160, 9.5)
    s.lay(box(33, 2, 42, 72, 21), FIRE, 150); m = s.last
    s.lay("M20 50C40 34 60 66 90 42V80H20Z", ("#F2388F", "#A51FD0"), 120, inside=m, rim=.22, fall=(0, -2)).lay("M44 20H64M44 32H64", MILK, 120, 5, shade=.3)


def podcasts(s):
    s.lay("M14 66V46A40 40 0 0 1 94 46V66", ("#B45CFF", "#5B2BE8"), 160, 12)
    s.lay(box(20, 52, 22, 46, 10), INDIGO, 160).lay(box(66, 52, 22, 46, 10), INDIGO, 160)
    s.lay(box(3, 50, 27, 50, 13), FIRE, 150, fall=(1.6, 1)).lay(box(78, 50, 27, 50, 13), PINK, 150, fall=(-1.6, 1)).lay("M16 66V84", MILK, 160, 5.6, shade=.3).lay("M92 66V84", MILK, 160, 5.6, shade=.3)


def radio(s):
    s.lay("M30 34L82 6", GRAPE, 60, 6.5).lay(disc(84, 6, 6.5), FIRE, 150).lay(box(3, 28, 102, 72, 18), ("#3BF0D8", "#1FA8E8", "#3B5BF5"), 145); m = s.last
    s.lay("M0 76C36 58 66 98 110 68V110H0Z", ("#3B7BFA", "#4A2BE0"), 110, inside=m, rim=.22, fall=(0, -2))
    s.lay(disc(35, 64, 21.5), INDIGO, 150).lay(disc(35, 64, 14), FIRE, 150).lay(disc(35, 64, 5.6), SUN, 150, shade=.35)
    s.lay(box(64, 42, 32, 14, 6), CREAM, 160).lay("M86 43V55", FIRE, 180, 4, shade=0, rim=0).lay(disc(71, 74, 6.6), PINK, 150).lay(disc(89, 74, 6.6), SUN, 150)


def tv(s):
    s.lay("M38 88L28 103M70 88L80 103", GRAPE, 170, 9).lay(box(2, 10, 104, 80, 18), ("#6A3BF0", "#2A1A9C"), 150)
    s.lay(box(11, 19, 86, 62, 11), ("#FFD27A", "#FF7A5A", "#F2388F"), 180, shade=.3); m = s.last
    s.lay(disc(66, 42, 11), SUN, 150, inside=m).lay("M0 58C20 40 38 46 54 58S86 62 108 50V96H0Z", ("#A46BFF", "#5B2BE0"), 140, inside=m, fall=(0, -2)).lay("M0 74C28 56 50 80 72 70S96 68 108 64V96H0Z", SEA, 110, inside=m, fall=(0, -2))


def translate(s):
    s.lay("M50 40H90C100 40 105 46 105 56V80C105 88 101 93 95 95L98 106L80 96H50C40 96 34 90 34 80V56C34 46 40 40 50 40Z", ("#4FD8FF", "#4A5BF5"), 140)
    s.lay("M18 4H51C61 4 67 10 67 20V44C67 54 61 60 51 60H32L12 74L15 59C7 58 3 52 3 44V20C3 10 8 4 18 4Z", FIRE, 130, fall=(1.6, 1.8))
    s.lay("M21.5 47L35 16L48.5 47M26.5 37H43.5", MILK, 160, 6.4, soft=1.4, shade=.35)
    s.lay("M85 48.5L86.6 51.5M73 58H98.5M93 58C90.5 69 84 77 73 82M78.5 58C81 69 87.5 77 98.5 82", MILK, 160, 4.8, soft=1.4, shade=.35)


def school(s):
    s.lay("M24 46H84V78C84 92 24 92 24 78Z", ("#7A3BF5", "#3A1AA8"), 150).lay("M48 13C52 11 56 11 60 13L103 34C108 37 108 41 103 44L60 65C56 67 52 67 48 65L5 44C0 41 0 37 5 34Z", ("#4FD8FF", "#4A5BF5", "#6A2BE8"), 120)
    s.lay("M54 39C70 42 84 44 92 50V78", SUN, 170, 5.4).lay("M85 76H99L103 97C104 101 102 102 99 102H85C82 102 80 101 81 97Z", FIRE, 160).lay(disc(54, 39, 5.6), SUN, 150)


def drawing(s):
    s.lay("M6 88C2 66 24 64 40 74S70 92 84 78S104 74 104 84S88 104 66 102S10 106 6 88Z", ("#3BF0D8", "#2F9FF5", "#6A3BF0"), 95).lay("M20 86C34 82 46 94 64 92", ("#A8FBD0", "#4FD8FF"), 90, 5, shade=0, rim=0)
    k = dict(turn=38, at=(60, 44)); s.lay("M54 -6C54 -14 66 -14 66 -6L70 40H50Z", FIRE, 170, **k).lay(box(49, 36, 22, 15, 4), SUN, 110, **k).lay("M49 50H71C76 62 72 74 60 88C48 74 44 62 49 50Z", BERRY, 160, **k)


def recipes(s):
    s.lay("M34 24C26 16 42 12 34 2M54 22C46 14 62 10 54 0M74 24C66 16 82 12 74 2", ("#FF9A5A", "#F2388F"), 0, 6.4, shade=0)
    s.lay(box(0, 52, 108, 14, 7), GRAPE, 120).lay("M12 46H96V80C96 96 88 104 74 104H34C20 104 12 96 12 80Z", ("#FF8A4C", "#F0246E", "#A51FD0"), 145); m = s.last
    s.lay("M0 82C34 64 66 100 110 74V110H0Z", ("#8A2BE8", "#4A1FC8"), 110, inside=m, rim=.22, fall=(0, -2)).lay(box(6, 34, 96, 16, 8), ("#4FD8FF", "#4A5BF5"), 110).lay(disc(54, 30, 7.6), SUN, 150)


def coffee(s):
    s.lay("M40 26C30 18 50 12 40 2M62 26C52 18 72 12 62 2", ("#FFB86B", "#F2388F"), 0, 6.8, shade=0).lay(egg(50, 97, 48, 9), GRAPE, 120)
    s.lay("M80 48H86C106 48 106 76 86 76H78", ("#3B8BFA", "#4A2BE0"), 150, 9.5).lay("M10 38H88V66C88 86 78 95 62 95H36C20 95 10 86 10 66Z", ("#4FD8FF", "#3B8BFA", "#4A4BF0"), 145); m = s.last
    s.lay("M0 74C30 56 56 90 96 64V100H0Z", FIRE, 100, inside=m, rim=.22, fall=(0, -2)).lay(egg(49, 39, 39, 8.4), CREAM, 120).lay(egg(49, 39.6, 31, 5.4), WINE, 120, shade=.3)


def tickets(s):
    s.lay("M12 22H96C100 22 102 24 102 28V40A11 11 0 0 0 102 62V74C102 78 100 80 96 80H12C8 80 6 78 6 74V62A11 11 0 0 0 6 40V28C6 24 8 22 12 22Z", GRAPE, 130, turn=-14)
    s.lay("M10 36H98C102 36 105 39 105 43V56A11 11 0 0 0 105 78V91C105 95 102 98 98 98H10C6 98 3 95 3 91V78A11 11 0 0 0 3 56V43C3 39 6 36 10 36Z", FIRE, 120); m = s.last
    s.lay("M74 36C68 52 82 78 74 98H110V36Z", BERRY, 150, inside=m, fall=(-1.8, 0), rim=.2).lay("M43 49L48.4 60.6L61 62L51.6 70.6L54.2 83L43 76.8L31.8 83L34.4 70.6L25 62L37.6 60.6Z", SUN, 150)


def flashlight(s):
    k = dict(turn=-38); s.lay("M30 34L6 -12C30 -26 78 -26 102 -12L78 34Z", ("#FFF3A0", "#FFD04F"), 180, **k).lay("M40 34L32 -18C44 -21 64 -21 76 -18L68 34Z", ("#FFE45C", "#FFA92B"), 180, shade=.2, **k)
    s.lay("M41 58H67V104C67 110 63 112 59 112H49C45 112 41 110 41 104Z", ("#8A6BFF", "#5B2BE8", "#3A1AA8"), 170, **k).lay("M26 26C26 21 29 20 33 20H75C79 20 82 21 82 26V34C82 46 68 50 67 62H41C40 50 26 46 26 34Z", FIRE, 130, **k)
    s.lay(box(48, 72, 12, 20, 6), SEA, 160, **k)


def compass(s):
    s.lay(disc(54, 12, 8), GRAPE, 160, 6.5).lay(disc(54, 60, 45), FIRE, 145).lay(disc(54, 60, 34.5), ("#5B2BE8", "#2A1A9C"), 150).lay(disc(54, 60, 24), ("#7A4BF5", "#4A1FC0"), 330, shade=.4)
    for a in range(4): t = math.radians(a * 90); s.lay(disc(54 + 29 * math.sin(t), 60 - 29 * math.cos(t), 2.6), SUN, 150, shade=0, rim=0)
    s.lay("M54 60L46 52L74 34C76 33 77 34 76 36L62 68Z", SUN, 60).lay("M54 60L62 68L34 86C32 87 31 86 32 84L46 52Z", SEA, 220, shade=.4).lay(disc(54, 60, 4.6), MILK, 150, shade=.3)


def scanner(s):
    s.lay("M8 30V20C8 12 12 8 20 8H30M78 8H88C96 8 100 12 100 20V30M100 78V88C100 96 96 100 88 100H78M30 100H20C12 100 8 96 8 88V78", ("#4FD8FF", "#4A5BF5", "#8A2BE8"), 135, 9)
    s.lay("M34 16H64L82 34V82C82 88 78 92 72 92H34C28 92 24 88 24 82V26C24 20 28 16 34 16Z", CREAM, 155).lay("M64 16L82 34H70C66 34 64 32 64 28Z", FIRE, 140, shade=.35).lay("M36 32H52M36 42H56M36 70H70M36 80H58", ("#FF7A5A", "#F2388F"), 90, 5, shade=0, rim=0)
    s.lay(box(2, 49, 104, 12, 6), ("#A8FF6B", "#1FC88A"), 100)


def passwords(s):
    s.lay("M32 56V30A22 22 0 0 1 76 30V56", ("#4FD8FF", "#4A4BF0"), 150, 13).lay(box(10, 44, 88, 60, 18), FIRE, 135); m = s.last
    s.lay("M0 82C34 62 66 100 110 72V110H0Z", ("#F2388F", "#A51FD0"), 110, inside=m, rim=.22, fall=(0, -2)).lay("M54 58A10 10 0 0 1 59 76.6L62 88C62 90 61 91 59 91H49C47 91 46 90 46 88L49 76.6A10 10 0 0 1 54 58Z", INDIGO, 160, shade=.3)


def security(s):
    d = "M47 5C52 2 56 2 61 5C72 12 84 15 95 16C100 17 102 20 102 25C102 62 90 88 59 103C55 105 53 105 49 103C18 88 6 62 6 25C6 20 8 17 13 16C24 15 36 12 47 5Z"
    s.lay(d, ("#4FD8FF", "#3B7BFA", "#4A2BE0"), 145); m = s.last
    s.lay("M54 0H110V110H54C70 80 40 40 54 0Z", ("#6A4BF5", "#3A1AA8"), 160, inside=m, fall=(-2, 0), rim=.18).lay("M0 74C36 54 62 92 110 62V110H0Z", ("#A02BE8", "#5B1FC8"), 110, inside=m, rim=.2, fall=(0, -2)).lay("M32 52L48 68L78 36", SUN, 120, 12)


def assistant(s):
    s.lay("M54 24V10", GRAPE, 180, 7).lay(disc(54, 8, 7.6), FIRE, 150).lay(box(0, 46, 20, 30, 10), PINK, 150).lay(box(88, 46, 20, 30, 10), PINK, 150)
    s.lay(box(10, 20, 88, 74, 28), ("#4FD8FF", "#3B7BFA", "#5B2BE8"), 145); m = s.last; s.lay("M0 80C34 64 66 98 110 72V110H0Z", ("#6A4BF5", "#4A1FC0"), 110, inside=m, rim=.2, fall=(0, -2))
    s.lay(box(21, 34, 66, 40, 19), INDIGO, 150, shade=.35).lay(egg(40, 53, 6.4, 8), SEA, 160, shade=0).lay(egg(68, 53, 6.4, 8), SEA, 160, shade=0).lay("M48 64C51 67.6 57 67.6 60 64", SUN, 90, 3.8, shade=0, rim=0)
    s.lay("M34 94H74C74 104 66 106 54 106S34 104 34 94Z", BERRY, 120)


def search(s):
    s.lay("M70 70L94 94", FIRE, 135, 20).lay(disc(44, 44, 41), ("#B45CFF", "#6A2BE8", "#3A1AA8"), 145).lay(disc(44, 44, 29), ("#8AF5FF", "#3BA8FF"), 150, shade=.4); m = s.last
    s.lay("M10 56C28 40 44 70 78 44V80H10Z", ("#4F9BFF", "#4A5BF5"), 110, inside=m, rim=.22, fall=(0, -1.6), shade=.35).lay("M26 42C27 33 33 27 42 26", MILK, 45, 6.4, shade=0, rim=0)


def downloads(s):
    s.lay("M6 64V84C6 96 12 102 24 102H84C96 102 102 96 102 84V64", ("#4FD8FF", "#4A5BF5", "#6A2BE8"), 110, 14)
    s.lay("M42 12C42 7 45 4 50 4H58C63 4 66 7 66 12V38H82C88 38 90 42 86 46L59 77C56 80 52 80 49 77L22 46C18 42 20 38 26 38H42Z", FIRE, 160); m = s.last
    s.lay("M54 0C62 24 44 50 54 84H100V0Z", ("#F2388F", "#A51FD0"), 160, inside=m, fall=(-1.8, 0), rim=.2)


def cloud(s):
    s.lay("M34 78C18 78 8 68 8 55S18 33 32 32C36 16 48 8 62 8S88 20 90 36C100 38 106 46 106 57S98 78 86 78Z", ("#A46BFF", "#5B2BE8"), 160)
    s.lay("M24 92C10 92 2 83 2 71S11 50 23 49C27 35 38 28 51 28S74 38 76 52C89 51 98 59 98 71S89 92 77 92Z", ("#A8F0FF", "#4FB8FF", "#3B7BFA"), 160, fall=(1, -1.4))
    s.lay("M46 104C42 104 40 102 40 98V74H31C26 74 24 70 28 66L46 47C49 44 53 44 56 47L74 66C78 70 76 74 71 74H62V98C62 102 60 104 56 104Z", FIRE, 170)


def people(s):
    for x, c, h in ((26, ("#4FD8FF", "#3B5BF5"), SEA), (82, ("#B45CFF", "#5B2BE8"), PINK)): s.lay(f"M{x-25} 88C{x-25} 64 {x-16} 54 {x} 54S{x+25} 64 {x+25} 88C{x+25} 92 {x+23} 94 {x+19} 94H{x-19}C{x-23} 94 {x-25} 92 {x-25} 88Z", c, 150).lay(disc(x, 36, 15), h, 150)
    s.lay("M20 98C20 72 32 58 54 58S88 72 88 98C88 102 86 104 82 104H26C22 104 20 102 20 98Z", FIRE, 140); m = s.last
    s.lay("M10 94C36 76 64 108 100 84V110H10Z", ("#F2388F", "#A51FD0"), 110, inside=m, rim=.2, fall=(0, -2)).lay(disc(54, 34, 20), SUN, 150)


def plants(s):
    s.lay("M54 72C54 64 54 58 54 53", ("#1FB866", "#128A5A"), 180, 6).lay("M52 60C28 62 6 46 4 18C32 16 54 32 52 60Z", LEAF, 140).lay("M56 52C52 24 72 4 104 4C108 34 88 54 56 52Z", ("#8AF5B0", "#12B89A"), 200)
    s.lay("M8 22C22 36 38 44 52 60C28 62 6 46 4 18Z", ("#2FC870", "#12986A"), 140, shade=.3, rim=.15).lay("M100 8C84 20 70 32 56 52C88 54 108 34 104 4Z", ("#1FC8A0", "#0F8A9A"), 150, shade=.3, rim=.15)
    s.lay("M20 66H88L80 95C79 101 75 104 69 104H39C33 104 29 101 28 95Z", FIRE, 140); m = s.last; s.lay("M10 90C36 72 66 104 100 80V110H10Z", BERRY, 110, inside=m, rim=.2, fall=(0, -2)).lay(box(13, 58, 82, 16, 8), ("#FFC04F", "#FF7A3C"), 110)


def sleep(s):
    s.lay("M60 4A49 49 0 1 0 103 66A40 40 0 0 1 60 4Z", ("#FFE45C", "#FF9A3C", "#F2388F"), 160); m = s.last
    s.lay("M0 60C24 48 50 100 104 70V110H0Z", ("#C83BE0", "#6A2BE8"), 110, inside=m, rim=.22, fall=(0, -2)).lay("M72 14H98L74 42H100", ("#4FD8FF", "#4A5BF5"), 140, 8.4)
    s.lay("M16 104C6 104 0 98 0 90S6 77 15 77C18 68 26 64 35 66S50 74 50 80C58 80 63 85 63 92S57 104 49 104Z", ("#A8F0FF", "#4FA8FF"), 160)


def calm(s):
    s.lay(egg(54, 94, 50, 11), SEA, 110)
    for d, c, w in (("M54 92C26 94 6 78 2 48C30 48 50 64 54 92Z", ("#8A6BFF", "#5B2BE8"), 120), ("M54 92C82 94 102 78 106 48C78 48 58 64 54 92Z", ("#5B2BE8", "#8A3BF5"), 60), ("M54 92C28 80 16 52 24 22C48 34 60 62 54 92Z", ("#FF8AC0", "#C82BC0"), 160), ("M54 92C80 80 92 52 84 22C60 34 48 62 54 92Z", ("#F2388F", "#A51FD0"), 200)): s.lay(d, c, w)
    s.lay("M54 92C32 68 34 32 54 4C74 32 76 68 54 92Z", ("#FFD27A", "#FF7A5A", "#F2388F"), 180).lay("M54 92C44 78 44 62 54 48C64 62 64 78 54 92Z", SUN, 180, shade=.35)


def sports(s):
    s.lay(disc(54, 54, 50), ("#FFE9A8", "#FFB45A", "#FF7A4C"), 150); m = s.last
    five = lambda x, y, r, a: "M" + "L".join(f"{x + r * math.sin(math.radians(a + q * 72)):.2f} {y - r * math.cos(math.radians(a + q * 72)):.2f}" for q in range(5)) + "Z"
    out = lambda r, a: f"{54 + r * math.sin(math.radians(a)):.2f} {54 - r * math.cos(math.radians(a)):.2f}"
    for q in range(5): s.lay(f"M{out(17, q * 72)}L{out(34, q * 72)}M{out(30, q * 72)}L{out(37, q * 72 + 36)}L{out(30, q * 72 + 72)}M{out(37, q * 72 + 36)}L{out(52, q * 72 + 36)}", ("#A51FD0", "#6A2BE8"), 140, 4, inside=m, shade=0, rim=0)
    for q in range(5): s.lay(five(54 + 47 * math.sin(math.radians(q * 72)), 54 - 47 * math.cos(math.radians(q * 72)), 18, q * 72 + 180), ("#F2388F", "#8A2BE8"), 150, inside=m, shade=.4)
    s.lay(five(54, 54, 18.5, 0), ("#7A4BF5", "#3A1AA8"), 150, shade=.4)


def work(s):
    s.lay("M36 28V18C36 11 40 7 47 7H61C68 7 72 11 72 18V28", GRAPE, 170, 9).lay(box(2, 24, 104, 78, 17), FIRE, 135); m = s.last
    s.lay("M0 20H110V46C80 72 28 72 0 46Z", ("#B45CFF", "#6A2BE8", "#4A1FC0"), 120, inside=m, rim=.25, fall=(0, 2.6)).lay("M0 90C36 74 70 108 110 82V110H0Z", BERRY, 110, inside=m, rim=.2, fall=(0, -2)).lay(box(43, 54, 22, 20, 7), SUN, 150)


def gifts(s):
    s.lay("M54 32C38 34 14 32 14 17C14 2 34 2 44 13C50 19 53 26 54 32Z", PINK, 160).lay("M54 32C70 34 94 32 94 17C94 2 74 2 64 13C58 19 55 26 54 32Z", FIRE, 160)
    s.lay(box(10, 42, 88, 62, 13), ("#4FD8FF", "#3B7BFA", "#5B2BE8"), 145); m = s.last; s.lay("M0 84C36 64 66 102 110 76V110H0Z", ("#5B4BF5", "#3A1AA8"), 110, inside=m, rim=.2, fall=(0, -2)).lay(box(45, 40, 18, 70), SUN, 180, inside=m, fall=(1.4, 0))
    s.lay(box(3, 28, 102, 22, 9), ("#8A6BFF", "#5B2BE8"), 110); m = s.last; s.lay(box(45, 20, 18, 34), SUN, 180, inside=m, shade=.4).lay(box(45, 21, 18, 15, 7), ("#FF6B7A", "#E01F6E"), 150)


def tasks(s):
    s.lay(box(10, 10, 88, 94, 18), ("#8A6BFF", "#5B2BE8", "#3A1AA8"), 150).lay(box(19, 20, 70, 75, 10), CREAM, 160, shade=.35); m = s.last
    s.lay("M30 48L37 55L49 41M30 75L37 82L49 68", ("#2FE0A0", "#1FA8C8"), 120, 7.6, shade=.2).lay("M60 49H78M60 76H78", ("#FF7A5A", "#F2388F"), 90, 6.4, shade=0, rim=0).lay("M42 16C42 0 66 0 66 16H70C75 16 77 19 77 23S75 30 70 30H38C33 30 31 27 31 23S33 16 38 16Z", FIRE, 120)


def meetings(s):
    s.lay("M70 50L96 31C102 27 106 30 106 36V78C106 84 102 87 96 83L70 64Z", ("#B45CFF", "#5B2BE8"), 150).lay(box(2, 18, 80, 78, 20), ("#4FD8FF", "#3B7BFA", "#4A2BE0"), 145); m = s.last
    s.lay("M10 98C10 74 20 64 34 64S58 74 58 98Z", FIRE, 150, inside=m).lay(disc(34, 47, 12.5), SUN, 150).lay("M46 98C46 78 52 70 62 70S82 78 82 98Z", BERRY, 150, inside=m).lay(disc(62, 57, 9.5), PINK, 150)


DRAW = {j: globals()[j] for j in """phone messages mail camera photos maps calendar clock music weather settings store health food home pets video browser files notes calculator games contacts wallet bank shopping flights travel car train fitness
news books recorder podcasts radio tv translate school drawing recipes coffee tickets flashlight compass scanner passwords security assistant search downloads cloud people plants sleep calm sports work gifts tasks meetings""".split()}


def draw(job, px, dark=False):
    """As large as the shadow allows: 95 units wide or 92 high, with room for the shadow below."""
    s = Glow(108, .6); DRAW[job](s); b = s.done(False).getchannel("A").point(lambda v: 255 * (v > 100)).getbbox(); w, h = b[2] - b[0], b[3] - b[1]; size = .6 * min(95 / w, 92 / h); k = size / .6
    t = Glow(px, size, (54 - ((b[0] + b[2]) / 2 - 54) * k, 54 - max(0, h * k / 2 - 42.5) - ((b[1] + b[3]) / 2 - 54) * k)); DRAW[job](t); return t.edge().done()


STYLE = dict(name="Colored Shadow", has=tuple(DRAW), draw=draw)
