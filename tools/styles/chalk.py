"""Five Chalks: every thing is drawn on its own piece of slate with white, yellow, pink, blue and green chalk. Areas are laid in with the side of the chalk and rubbed with a finger, lines are pressed; both break where the board is rough.
  P(shape, chalk, way, rub)   an area: strokes in one direction (degrees) over a rubbed ground, with a pressed line along its edge
  K(line, chalk, width)       a pressed line
  X(shape)                    wiped away, down to the slate
A part leaves a little bare slate around itself on what lies behind it."""
from quiet import *

P = lambda d, c, way=-52, rub=.86, rim=1: ("p", d, c, way, rub, rim)
K = lambda d, c="w", w=5.4: ("k", L(d, "a", w) if isinstance(d, str) else d, c)
X = lambda d: ("x", d)
CHALK = dict(w="#FBF8EE", y="#FFD94F", p="#FF8FB0", b="#7CC6FF", g="#8EE08A")
SLATE, SLATE2 = hx("#22332F"), hx("#33463F")
SIZE = .90


def shape(d, n):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE)], n)


def tooth(n):
    """How rough the board is, 0 to 1 and evenly spread: fine grain, coarser grain, and shallow places a stroke jumps over."""
    q = .62 * noise(n, 71, n / 150, n / 150) + .50 * noise(n, 72, n / 84, n / 84) + .22 * noise(n, 73, n / 26, n / 26); o = np.sort(q[::7, ::7].ravel()); return np.interp(q, o, np.linspace(0, 1, len(o))).astype(np.float32)


def streaks(n, way, seed):
    """Strokes with the side of the chalk: long and uneven, in one direction."""
    m = int(n * 1.5); a = noise(m, seed, m / 5, m / 40) * .65 + noise(m, seed + 1, m / 9, m / 95) * .35; im = Image.fromarray(a).rotate(-way, Image.BICUBIC); k = (m - n) // 2; q = np.asarray(im)[k:k + n, k:k + n]; return np.clip((q - .5) * 2.1 + .5, 0, 1)


def press(p, t, hard=5.0):
    """Chalk of pressure p on the rough board t."""
    return np.clip((p - t) * hard + .5, 0, 1) * np.clip(p * 6, 0, 1)


def school(parts, n):
    u = n / 108; t = tooth(n); body = np.zeros((n, n), np.float32); dust = np.zeros((n, n, 3), np.float32); cov = np.zeros((n, n), np.float32); shapes = []
    for o in parts:
        m = shape(o[1], n); shapes.append(m)
        if o[0] != "x": body = np.maximum(body, m)
    a = np.clip((blur(around(body, 3.6 * u), 1.5 * u) - .5) * 3.2 * u + .5, 0, 1)                      # the slate, a little larger than the drawing and with worn corners
    smear = np.zeros((n, n, 3), np.float32); haze = np.zeros((n, n), np.float32)
    for i, (o, m) in enumerate(zip(parts, shapes)):
        k = o[0]; free = 1 - (np.clip(around(m, 2.1 * u), 0, 1) if k == "p" else np.clip(around(m, 1.1 * u), 0, 1) if k == "k" else m); cov = cov * free; dust = dust * free[..., None]
        if k == "x": continue
        c = hx(CHALK[o[2]])
        if k == "p":
            inside = np.clip(far(m, 7 * u) / u, 0, 7); lay = streaks(n, o[3], 20 + 3 * i); rub = blur(m, 1.0 * u) * m * o[4] * (.80 + .4 * noise(n, 50 + i, n / 5, n / 5)); side = press(m * (.36 + .74 * lay), t, 3.4) * m; rim = o[5] * np.clip(1 - np.abs(inside - 2.5) / 2.5, 0, 1) ** .6 * m; line = press(rim * 1.04, t * .92 + .08 * lay, 4.5)
            q = np.clip(np.maximum(np.maximum(rub * 1.04, side * .98), line * .99), 0, 1); tone = c * (.90 + .10 * line)[..., None] + (1 - c) * (.16 * line)[..., None]
        else:
            wide = np.clip(far(m, 4 * u) / u, 0, 4); q = press(np.clip(.60 + .24 * wide, 0, 1.06) * m, t, 4.5) * m; tone = np.broadcast_to(c * .93 + .07, dust.shape)
        dust = dust * (1 - q[..., None]) + tone * q[..., None]; cov = cov * (1 - q) + q; z = blur(m, 3.4 * u) * .16; smear = smear * (1 - z[..., None]) + c * z[..., None]; haze = np.maximum(haze, z)
    # the slate: old dust in clouds, scratches, light on its upper edge
    old = np.clip(noise(n, 5, n / 3, n / 5) * .6 + noise(n, 6, n / 9, n / 9) * .4, 0, 1); s = SLATE + (SLATE2 - SLATE) * old[..., None] + (.030 * (noise(n, 7, n / 200, n / 200) - .5))[..., None]; s = s * (1 - haze[..., None]) + smear
    b = blur(a, .9 * u); edge = np.clip((b - np.roll(b, (round(1.3 * u), round(.9 * u)), (0, 1))) * 1.5, -1, 1) * a; s = s + np.clip(edge, 0, 1)[..., None] * .30 - np.clip(-edge, 0, 1)[..., None] * .16
    return s, dust, cov, a


def far(m, r):
    """How deep every dot lies in m, up to r dots."""
    r = max(2, int(r)); on = m > .5; g = np.where(on, np.float32(r + 1), 0)
    for k in range(1, r + 1): g = np.where(on & (~np.roll(on, k, 1) | ~np.roll(on, -k, 1)) & (g > k), np.float32(k), g)
    q = g * g; out = q.copy()
    for k in range(1, r + 1): out = np.minimum(out, np.minimum(np.roll(q, k, 0), np.roll(q, -k, 0)) + k * k)
    return np.sqrt(out)


HEART_ = "M54 99C25 80 6 61 6 39C6 21 18 10 32 10C42 10 50 15 54 23C58 15 66 10 76 10C90 10 102 21 102 39C102 61 83 80 54 99Z"
CLOUD_ = "M29 98C13 98 3 88 3 75S13 53 27 53C31 37 42 28 57 28C74 28 85 39 88 55C98 56 105 64 105 76S96 98 83 98Z"
toe = lambda x, y, t: G([F("M0 -15C8 -15 11 -6 11 2S7 14 0 14S-11 9 -11 2S-8 -15 0 -15Z")], turn=t, at=(0, 0), move=(x, y))
ear = lambda x, y, t: G([F(rr(-16, -17, 32, 34, 10))], turn=t, at=(0, 0), move=(x, y))

THINGS_ = dict(
    phone=[P(L("M20 38C22 64 44 86 70 88", "a", 20), "w", 40), P(ear(20, 30, -8), "p"), P(ear(78, 88, 82), "p"), K("M62 8C84 11 97 24 100 46", "y", 8), K("M61 30C71 32 76 37 78 47", "y", 8)],
    messages=[P("M54 40H92C101 40 106 45 106 54V76C106 85 101 90 94 90L98 104L78 90H54C46 90 42 85 42 78V52C42 45 46 40 54 40Z", "p"), P("M18 5H72C83 5 90 12 90 22V50C90 61 83 67 74 67H44L20 86V67C8 66 2 60 2 50V22C2 12 8 5 18 5Z", "b", 38), X(disc(25, 36, 7)), X(disc(46, 36, 7)), X(disc(67, 36, 7)), K(F(disc(25, 36, 4.6))), K(F(disc(46, 36, 4.6))), K(F(disc(67, 36, 4.6)))],
    mail=[P(rr(3, 18, 102, 76, 8), "w", 24, .80), K("M10 87L40 58M98 87L68 58", "b", 5), P("M9 18H99C105 18 107 24 103 28L62 64C57 68 51 68 46 64L5 28C1 24 3 18 9 18Z", "y"), P(disc(54, 58, 11), "p", 20)],
    camera=[P(rr(70, 12, 22, 18, 5), "y"), P("M34 24L41 12C42 10 44 9 46 9H62C64 9 66 10 67 12L74 24H94C102 24 106 28 106 36V88C106 96 102 100 94 100H14C6 100 2 96 2 88V36C2 28 6 24 14 24Z", "g", -35), P(disc(54, 61, 29), "w", 30, .8), P(disc(54, 61, 17), "b"), K("M46 57C47 53 50 51 54 50", "w", 4.6), K(F(disc(90, 40, 5)), "p")],
    photos=[P(tilt(9, rr(18, 6, 82, 82, 5)), "p"), P(tilt(-5, rr(5, 16, 88, 86, 5)), "w", 20, .8), X(tilt(-5, rr(14, 25, 70, 58, 2))), P(tilt(-5, rr(15, 26, 68, 56, 2)), "b", 5, .8, 0), P(tilt(-5, disc(66, 42, 9)), "y"), P(tilt(-5, "M15 81V68L37 45L58 70L67 60L83 74V81Z"), "g", -60)],
    maps=[P("M4 66L36 57V95L4 104Z", "g"), P("M36 57L72 66V104L36 95Z", "w", 30, .80), P("M72 66L104 57V95L72 104Z", "g"), K("M12 90L20 86M26 83L29 82M80 92L88 89M94 87L97 86", "y", 5), P("M54 3C34 3 21 16 21 34C21 54 44 66 54 92C64 66 87 54 87 34C87 16 74 3 54 3Z", "p"), X(disc(54, 35, 12.5)), K(F(disc(54, 35, 10.5)))],
    calendar=[P(rr(5, 14, 98, 90, 10), "w", 28, .80), P("M15 14H93C99 14 103 18 103 24V45H5V24C5 18 9 14 15 14Z", "p", 8), K("M30 5V24M78 5V24", "y", 9), *[K(F(rr(x - 6, y - 6, 12, 12, 3)), c) for x, y, c in ((27, 63, "b"), (54, 63, "b"), (81, 63, "b"), (27, 84, "b"), (81, 84, "b"))], K("M46 84L52 91L64 76", "g", 6)],
    clock=[K("M26 89L17 99M82 89L91 99", "y", 9), P("M9 41C-3 24 18 4 35 13ZM99 41C111 24 90 4 73 13Z", "y"), P(disc(54, 58, 44), "b", 30), X(disc(54, 58, 32)), P(disc(54, 58, 31), "w", -40, .72), X(L("M54 59V37M54 59L69 67", "a", 10)), K("M54 59V38M54 59L69 67", "p", 6.4)],
    music=[P("M36 24C36 19 38 17 42 16L92 5C97 4 100 6 100 11V76H86V36L50 44V88H36Z", "y", 70), P(tilt(-14, "M27 70C40 70 49 77 49 87S39 104 26 104S4 98 4 88S14 70 27 70Z", at=(27, 87)), "p"), P(tilt(-14, "M78 58C91 58 100 65 100 75S90 92 77 92S55 86 55 76S65 58 78 58Z", at=(78, 75)), "b")],
    weather=[K("M69 6V11M92 15L88 19M101 38H97M46 15L50 19", "y", 7), P(disc(69, 40, 21), "y"), P("M27 88C13 88 4 79 4 68S13 49 26 49C30 35 40 28 53 28C68 28 78 37 81 52C91 53 98 60 98 70S90 88 78 88Z", "w", 25), K("M30 96L26 104M54 96L50 104M78 96L74 104", "b", 6.5)],
    settings=[P(cog(54, 54, 52, 39, 8, .48, .64, 22.5), "b"), X(disc(54, 54, 24)), P(disc(54, 54, 22), "y", 30), X(disc(54, 54, 9))],
    store=[P("M13 44H95V94C95 100 92 103 86 103H22C16 103 13 100 13 94Z", "w", 30, .80), P("M57 103V74C57 61 83 61 83 74V103Z", "b"), P(rr(23, 62, 24, 21, 2), "y"), P("M20 5H88C93 5 96 7 98 12L106 36C108 50 89 55 80 46C73 54 61 54 54 46C47 54 35 54 28 46C19 55 0 50 2 36L10 12C12 7 15 5 20 5Z", "p", 80), K("M39 11L31 44M54 11V44M69 11L77 44", "w", 5)],
    health=[P(HEART_, "p"), X(L("M14 56H31L42 38L57 76L68 56H94", "a", 11.5)), K("M15 56H31L42 38L57 76L68 56H93", "w", 6.4)],
    food=[P("M7 80H101V85C101 97 93 104 81 104H27C15 104 7 97 7 85Z", "y", 10), P(rr(3, 65, 102, 14, 7), "p", 5), P("M4 55C14 50 94 50 104 55C108 59 104 67 97 66C91 65 89 72 83 72S75 65 68 65S59 73 53 73S45 65 38 65S31 72 25 72S17 65 11 66C4 67 0 59 4 55Z", "g", 0), P("M5 47C5 20 27 5 54 5S103 20 103 47C103 53 100 56 96 56H12C8 56 5 53 5 47Z", "y"), K("M40 24L44 26M58 17L62 18M74 28L78 31M55 35L59 36", "w", 5)],
    home=[P(rr(74, 11, 17, 34, 2), "y"), P("M15 48L54 15L93 48V95C93 100 90 103 85 103H23C18 103 15 100 15 95Z", "w", 30, .80), P("M55 103V73C55 70 57 69 59 69H76C78 69 80 70 80 73V103Z", "g"), P(rr(25, 60, 21, 21, 2), "y"), K("M35.500 61V80M26 70.500H45", "w", 3.6), P("M48 5C52 2 56 2 60 5L105 43C109 48 104 58 97 54L54 20L11 54C4 58 -1 48 3 43Z", "b", 40)],
    pets=[P(toe(15, 46, -24), "p"), P(toe(39, 21, -8), "p"), P(toe(69, 21, 8), "p"), P(toe(93, 46, 24), "p"), P("M54 45C69 45 75 57 83 66C95 79 88 102 71 100C64 99 60 96 54 96S44 99 37 100C20 102 13 79 25 66C33 57 39 45 54 45Z", "w", -40)])


def board(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); s, dust, cov, a = school(THINGS_[job], n); return done(s * (1 - cov[..., None]) + dust, a, px)


STYLE = dict(name="Five Chalks", halo=.95, has=tuple(THINGS_), draw=board)
