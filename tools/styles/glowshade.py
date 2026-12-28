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


DRAW = {j: globals()[j] for j in "phone messages mail camera photos maps calendar clock music weather settings store health food home pets".split()}


def draw(job, px, dark=False):
    """As large as the shadow allows: 95 units wide or 92 high, with room for the shadow below."""
    s = Glow(108, .6); DRAW[job](s); b = s.done(False).getchannel("A").point(lambda v: 255 * (v > 100)).getbbox(); w, h = b[2] - b[0], b[3] - b[1]; size = .6 * min(95 / w, 92 / h); k = size / .6
    t = Glow(px, size, (54 - ((b[0] + b[2]) / 2 - 54) * k, 54 - max(0, h * k / 2 - 42.5) - ((b[1] + b[3]) / 2 - 54) * k)); DRAW[job](t); return t.edge().done()


STYLE = dict(name="Colored Shadow", has=tuple(DRAW), draw=draw)
