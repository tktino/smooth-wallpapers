"""Loud Dots: a thick black brush line, flat loud color, and shade made only of printed dots that grow toward the dark side. One hard white light on each thing.
  P(shape, color, how much shade)   a flat part with its line: dots on the side away from the light, which comes from the upper left
  N(line, width)                    the light: a white mark without a line
  I(line, width)                    a black mark of the brush
  M(line, width, color)             a mark of movement: a colored bar with a line of its own"""
from four import *

P = lambda d, c, s=1.0, line=1: ("p", d, c, s, line)
N = lambda d, w=4.4: ("n", d, w)
I = lambda d, w=4.6: ("i", d, w)
M = lambda d, w=6, c="y": ("m", d, w, c)
INK = "#0D0B14"
# each color and the dots printed on it
INKS = dict(y=("#FFD90F", "#FF6A00"), r=("#FF2B3D", "#93003C"), b=("#18B4FF", "#1238D6"), p=("#FF4FA3", "#A8129E"), g=("#22D063", "#00705C"), o=("#FF8A12", "#D81E2C"), v=("#9A5BFF", "#3B12B8"), w=("#FFFFFF", "#2FA9F2"), k=("#26222F", "#5A4DFF"), t=("#12D3C6", "#00678F"))
PITCH, SIZE = 6.3, .89


def shape(d, n):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE)], n)


def dots(n, much):
    """Dots on a net turned by 45 degrees, larger where much is larger, until they run together."""
    p = PITCH * n / 108; y, x = np.mgrid[:n, :n].astype(np.float32); a, b = (x + y) / 2 ** .5 / p, (x - y) / 2 ** .5 / p; a0, b0 = np.round(a), np.round(b)
    cx, cy = (a0 + b0) * p / 2 ** .5, (a0 - b0) * p / 2 ** .5; k = much[np.clip(cy.round().astype(int), 0, n - 1), np.clip(cx.round().astype(int), 0, n - 1)]       # one size for the whole dot
    r = p * .74 * np.sqrt(np.clip(k, 0, 1)); r = np.where(r > p * .645, p * .76, r); return np.clip(r - np.hypot(x - cx, y - cy) + .5, 0, 1) * (r > p * .17)


def push(m, dx, dy):
    return np.roll(m, (round(dy), round(dx)), (0, 1))


def brush(m, u):
    """The line around a shape: thin toward the light, heavy on the side away from it."""
    return np.maximum(around(m, 2.5 * u), push(around(m, 2.6 * u), 1.3 * u, 1.5 * u))


def comic(parts, n):
    u = n / 108; c, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); put_ = lambda c, m, q: c * (1 - m[..., None]) + q * m[..., None]
    for o in parts:
        k = o[0]
        if k == "p":
            m = shape(o[1], n); fill, dot = (hx(v) for v in INKS[o[2]])
            if o[4]: l = brush(m, u); c = put_(c, l, hx(INK)); a = np.maximum(a, l)
            z = min(1, (m.sum() ** .5 / u) / 46) ** .8; q = blur(push(m, -7.5 * u * z, -8.5 * u * z), 7 * u * z); much = np.clip((1.04 - q) * 1.12, 0, 1) ** 1.25 * o[3]; c = put_(c, m, put_(np.broadcast_to(fill, c.shape), dots(n, much), dot)); a = np.maximum(a, m)
        elif k == "m":
            m = shape(L(o[1], "a", o[2]), n); l = brush(m, u); c = put_(put_(c, l, hx(INK)), m, hx(INKS[o[3]][0])); a = np.maximum(a, np.maximum(l, m))
        else:
            m = shape(L(o[1], "a", o[2]) if o[2] else o[1], n); c = put_(c, m, hx(INK) if k == "i" else np.ones(3, np.float32)); a = np.maximum(a, m)
    return c, a


CLOUD_ = "M29 98C13 98 3 88 3 75S13 53 27 53C31 37 42 28 57 28C74 28 85 39 88 55C98 56 105 64 105 76S96 98 83 98Z"
HEART_ = "M54 101C24 82 4 62 4 38C4 20 17 8 32 8C42 8 50 13 54 21C58 13 66 8 76 8C91 8 104 20 104 38C104 62 84 82 54 101Z"
T_ = lambda turn, *l, at=(54, 54): [(o[0], G([o[1] if isinstance(o[1], dict) else F(o[1])], turn=turn, at=at), *o[2:]) if o[0] == "p" else (o[0], G([L(o[1], "a", o[2]) if o[2] else F(o[1])], turn=turn, at=at), 0, *o[3:]) for o in l]
toe = lambda x, y, t: G([F("M0 -15C8 -15 11 -6 11 2S7 14 0 14S-11 9 -11 2S-8 -15 0 -15Z")], turn=t, at=(0, 0), move=(x, y))

THINGS_ = dict(
    phone=[P(L("M20 36C20 64 44 88 72 88", "a", 21), "r"), P(G([F(rr(-15, -17, 30, 34, 9))], turn=-8, at=(0, 0), move=(20, 30)), "r"), P(G([F(rr(-17, -15, 34, 30, 9))], turn=8, at=(0, 0), move=(78, 88)), "r"), N("M12 27C12 22 14 20 18 19.500", 5), M("M60 9C84 11 97 24 99 48", 9, "y"), M("M59 31C70 32 76 38 77 49", 8.5, "y")],
    messages=[P("M52 38H94C102 38 106 43 106 51V78C106 86 102 90 95 90L99 104L76 90H52C44 90 40 86 40 78V51C40 43 44 38 52 38Z", "p"), P("M17 4H75C84 4 90 10 90 20V50C90 60 84 66 75 66H44L17 86L19 66C8 66 2 60 2 50V20C2 10 8 4 17 4Z", "w", .8), I(disc(25, 36, 6), 0), I(disc(46, 36, 6), 0), I(disc(67, 36, 6), 0)],
    mail=[*T_(-8, P(rr(4, 22, 100, 70, 7), "w", .85), I("M8 88L40 60M100 88L68 60", 4.6), P("M9 22H99C104 22 105 26 102 29L60 65C56 68 52 68 48 65L6 29C3 26 4 22 9 22Z", "y"), P(disc(54, 56, 11), "r", .8), N("M19 28L30 28", 4.4))],
    camera=[P(rr(68, 10, 24, 20, 5), "y", .8), P("M30 26L38 11C39 9 41 8 43 8H60C62 8 64 9 65 11L73 26H94C101 26 105 30 105 37V88C105 95 101 99 94 99H14C7 99 3 95 3 88V37C3 30 7 26 14 26Z", "t"), P(disc(52, 62, 29), "w", .8), P(disc(52, 62, 19), "v"), N("M42 58C43 53 46 51 50 50", 5), P(disc(90, 42, 5.5), "r", 0)],
    photos=[*T_(9, P(rr(20, 8, 78, 78, 5), "p")), *T_(-6, P(rr(6, 18, 84, 82, 5), "w", 0), P(rr(15, 27, 66, 54, 2), "b", .75), P(disc(64, 42, 8.5), "y", 0), P("M16 80V68L36 46L56 68L66 58L80 72V80Z", "g", 1), N("M21 40V34H28", 4))],
    maps=[P("M4 66L36 56L72 66L104 56V94L72 104L36 94L4 104Z", "g"), P("M36 56L72 66V104L36 94Z", "y", .8), I("M14 88L27 82", 5), I("M82 88L95 82", 5), P("M54 3C35 3 22 16 22 34C22 54 44 66 54 90C64 66 86 54 86 34C86 16 73 3 54 3Z", "r"), P(disc(54, 34, 12.500), "w", .5), N("M32 34C32 24 37 17 45 14", 5)],
    calendar=[*T_(-5, P(rr(6, 15, 94, 86, 8), "w", .7), P("M14 15H92C97 15 100 18 100 23V44H6V23C6 18 9 15 14 15Z", "r"), P(rr(26, 4, 12, 24, 6), "y", 0), P(rr(68, 4, 12, 24, 6), "y", 0), P(rr(57, 66, 25, 23, 3), "b", .9), I(disc(27, 60, 4.8), 0), I(disc(45, 60, 4.8), 0), I(disc(27, 80, 4.8), 0), I(disc(45, 80, 4.8), 0), N("M14 34V27C14 24 15 23 18 23", 4))],
    clock=[P(L("M27 88L19 98M81 88L89 98", "a", 11), "o", .6), P("M9 40C-2 24 18 4 34 13ZM99 40C110 24 90 4 74 13Z", "y"), P(disc(54, 58, 43), "r"), P(disc(54, 58, 31), "w", .75), I("M54 59V37", 6.4), I("M54 59L68 68", 6.4), N("M18 52C20 42 25 34 32 29", 4.6), M("M54 4V8", 7, "y")],
    music=[P("M34 24C34 20 36 18 40 17L92 5C96 4 99 6 99 10V76H85V36L48 44V88H34Z", "v"), P(G([F("M27 70C40 70 49 77 49 87S39 104 26 104S4 98 4 88S14 70 27 70Z")], turn=-14, at=(27, 87)), "p"), P(G([F("M78 58C91 58 100 65 100 75S90 92 77 92S55 86 55 76S65 58 78 58Z")], turn=-14, at=(78, 75)), "p"), N("M42 26L62 21.500", 4.6)],
    weather=[P("M70 1L77 12L92 6L91 21L106 25L96 37L106 50L91 53L90 68L77 61L70 74L63 61L48 68L48 53L33 49L44 37L34 25L49 21L49 6L63 12Z", "y", .55), P(CLOUD_, "w", .95), N("M59 21L68 17", 4.6)],
    settings=[P(cog(54, 54, 52, 38, 8, .48, .66, 22.5), "b"), P(disc(54, 54, 23), "y", .9), P(disc(54, 54, 10), "k", 0), N("M23 47C25 38 30 31 38 27", 5)],
    store=[P("M12 42H96V95C96 100 94 103 89 103H19C14 103 12 100 12 95Z", "y", .9), P("M56 103V72C56 60 84 60 84 72V103Z", "b"), P(rr(22, 64, 25, 21, 2), "w", .8), P("M18 5H90C94 5 96 7 97 10L106 36C108 50 89 55 80 46C73 54 61 54 54 46C47 54 35 54 28 46C19 55 0 50 2 36L11 10C12 7 14 5 18 5Z", "r"), P("M38 5H54V46C47 54 35 54 28 46ZM72 5H90C94 5 96 7 97 10L106 36C108 50 89 55 80 46Z", "w", .6, 0), I("M38 5L28 46M54 5V46M71 5L80 46", 3.6), N("M17 18L13 31", 4.6)],
    health=[P(HEART_, "r"), I("M21 57H33L42 38L57 78L67 57H87", 12.5), N("M21 57H33L42 38L57 78L67 57H87", 5.4), N("M15 40C15 28 21 20 31 18", 5.4)],
    food=[P("M7 78H101V84C101 96 93 103 80 103H28C15 103 7 96 7 84Z", "o"), P(rr(3, 66, 102, 15, 7), "r"), P("M4 54C14 50 94 50 104 54C108 58 104 66 97 65C91 64 90 72 84 72S76 64 69 64S60 73 53 73S45 64 38 64S30 71 24 71S17 64 11 65C4 66 0 58 4 54Z", "g", .6), P("M5 47C5 20 27 5 54 5S103 20 103 47C103 53 100 55 96 55H12C8 55 5 53 5 47Z", "o"), N("M17 39C19 28 27 20 38 16", 5.4), I("M56 21L60 23M74 31L78 34M48 36L52 37", 5)],
    home=[P(rr(74, 9, 18, 36, 2), "p", .8), P("M15 48L54 14L93 48V96C93 101 90 103 86 103H22C18 103 15 101 15 96Z", "w", .9), P("M54 103V72H79V103Z", "r"), P(rr(25, 62, 20, 20, 1), "y", .7), I("M35 62V82M25 72H45", 3.6), P("M48 5C52 2 56 2 60 5L105 43C109 48 104 58 97 54L54 20L11 54C4 58 -1 48 3 43Z", "b"), N("M20 38L42 19", 4.8), I(disc(73, 88, 2.6), 0)],
    pets=[P(toe(15, 46, -24), "o", .9), P(toe(39, 21, -8), "o", .9), P(toe(69, 21, 8), "o", .9), P(toe(93, 46, 24), "o", .9), P("M54 45C69 45 75 57 83 66C95 79 88 102 71 100C64 99 60 96 54 96S44 99 37 100C20 102 13 79 25 66C33 57 39 45 54 45Z", "o"), N("M32 75C36 67 41 60 47 56", 5.4)])


def pop(job, px, dark):
    c, a = comic(THINGS_[job], 2 * px if px < 300 else round(1.5 * px)); return done(c, a, px)


STYLE = dict(name="Loud Dots", halo=.95, has=tuple(THINGS_), draw=pop)
