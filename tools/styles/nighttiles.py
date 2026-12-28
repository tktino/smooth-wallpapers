"""Night Tiles: a dark tile seen at a slant, and above it a sign of thin white line that floats in the same slant and leaves its blurred light on the tile. A second part is gray: inside a sign it floats with it, behind a sign it lies lower."""
from four import *

W = 5.6
YAW, TILT, SIDE, THICK, HIGH, LOW = 22, .8, 85, 9, 9, 2          # turn and slant of tile and sign, size of the tile, its thickness, how high white and gray float
w = lambda *d: [("hi", L(q, "a", W) if isinstance(q, str) else q) for q in d]
g = lambda *d: [("lo", L(q, "a", W) if isinstance(q, str) else q) for q in d]
Q = lambda x, y, r: O(x, y, r, "a", W)
P = lambda x, y, r=4: C(x, y, r)
v = lambda *d: [("in", q) for _, q in g(*d)]                       # gray, as high as the white

# drawn flat on 108 by 108; white is near, gray lies below it
NIGHTS = dict(
    phone=w("M30 12C35 11 39 13 41 17L47 32C49 36 48 39 45 42L38 48C43 59 50 66 61 71L67 64C70 61 73 60 77 62L91 68C95 70 97 73 96 78C94 90 87 97 77 97C42 95 13 66 11 32C11 21 18 14 30 12Z") + g("M62 12C82 14 95 27 97 47", "M63 31C71 33 76 38 78 46"),
    messages=g("M40 28V20C40 14 44 10 50 10H90C96 10 100 14 100 20V52C100 58 96 62 90 62V74L80 65") + w("M20 36H64C71 36 76 41 76 48V70C76 77 71 82 64 82H42L26 98V82H20C13 82 8 77 8 70V48C8 41 13 36 20 36Z", P(27, 59), P(42, 59), P(57, 59)),
    mail=w(rr(6, 20, 96, 70, 9), "M9 26L48 57C52 60 56 60 60 57L99 26") + v("M12 84L36 62M96 84L72 62"),
    camera=w("M15 28H29L36 14H72L79 28H93C98 28 102 32 102 37V85C102 90 98 94 93 94H15C10 94 6 90 6 85V37C6 32 10 28 15 28Z", Q(54, 60, 21)) + v(Q(54, 60, 9), "M85 43H88"),
    photos=g("M30 8H92C98 8 102 12 102 18V74") + w(rr(6, 24, 80, 76, 9), Q(30, 47, 7), "M8 88L32 68L46 80L62 58L84 78"),
    maps=w("M54 88C36 68 24 54 24 36A30 30 0 0 1 84 36C84 54 72 68 54 88Z", Q(54, 36, 11)) + g("M28 74C12 78 6 84 6 88C6 97 28 103 54 103S102 97 102 88C102 84 96 78 80 74"),
    calendar=w(rr(8, 18, 92, 82, 10), "M8 42H100", "M32 7V27M76 7V27") + v(P(32, 60, 4.6), P(54, 60, 4.6), P(76, 60, 4.6), P(32, 81, 4.6)) + w(P(54, 81, 7.5)),
    clock=w(Q(54, 54, 46), "M54 26V54L74 66") + v("M54 88V90M18 54H20M88 54H90"),
    music=w("M38 82V22L92 10V70", Q(25, 82, 13), Q(79, 70, 13)) + v("M42 40L88 30"),
    weather=g("M66 16V8M89 25L95 19M98 48H106M43 25L37 19", "M46 44A21 21 0 1 1 85 58") + w("M28 98C16 98 7 90 7 79S16 60 27 60C31 47 40 40 52 40C66 40 76 50 78 63C89 63 96 71 96 80C96 90 89 98 78 98Z"),
    settings=w(cog(54, 54, 48, 36, 8, .44, .64)) + v(Q(54, 54, 15)),
    store=w("M20 10H88L102 34C102 44 96 48 90 48C83 48 78 44 78 36C78 44 72 48 66 48C59 48 54 44 54 36C54 44 49 48 42 48C36 48 30 44 30 36C30 44 25 48 18 48C12 48 6 44 6 34Z", "M15 60V100H93V60") + v("M58 98V68H77V98", "M31 68H43V82H31Z"),
    health=w("M54 98C24 76 7 60 7 37C7 21 18 11 32 11C42 11 50 16 54 25C58 16 66 11 76 11C90 11 101 21 101 37C101 60 84 76 54 98Z") + v("M22 54H37L46 38L58 70L67 54H86"),
    food=w("M8 54H100C100 76 88 90 72 94V100H36V94C20 90 8 76 8 54Z") + v("M34 40C26 32 42 26 34 16M54 40C46 32 62 26 54 12M74 40C66 32 82 26 74 16"),
    home=w("M4 52L48 11C52 8 56 8 60 11L104 52", "M17 52V92C17 97 20 100 25 100H83C88 100 91 97 91 92V52") + v("M42 98V74A12 12 0 0 1 66 74V98"),
    pets=w("M17 12L37 25Q54 20 71 25L91 12Q98 36 95 58C91 82 76 98 54 98S17 82 13 58Q10 36 17 12Z", P(37, 54, 5), P(71, 54, 5), "M48 68H60L54 74Z") + v("M43 31V38M54 30V42M65 31V38"))


def slanted(m, n, size, lift, y0):
    """A flat picture laid on the slant: turned, pressed, and lifted by so many units."""
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); k = n / 108; i = np.linalg.inv(np.array([[c, -s], [TILT * s, TILT * c]]) * size)
    to = np.array([54, y0 - lift]) * k; o = np.array([54, 54]) * k - i @ to; im = Image.fromarray(np.uint8(np.clip(m, 0, 1) * 255))
    return np.asarray(im.transform((n, n), Image.AFFINE, (i[0, 0], i[0, 1], o[0], i[1, 0], i[1, 1], o[1]), Image.BICUBIC), np.float32) / 255


def draw(job, px, dark):
    n = 2 * px; k = n / 108; y, x = np.mgrid[:n, :n] / n; flat = lambda l: mask(l, n); mid = 52
    top = slanted(flat([F(rr(54 - SIDE / 2, 54 - SIDE / 2, SIDE, SIDE, 21))]), n, 1, 0, mid); body = top.copy()
    for z in range(1, round(THICK * k)):
        body = np.maximum(body, np.roll(top, z, 0))
    part = lambda u, z: slanted(flat([G([l for t, l in NIGHTS[job] if t == u])]), n, .665, z, mid + 3.5) if any(t == u for t, _ in NIGHTS[job]) else top * 0
    hi, near, lo = part("hi", HIGH), part("in", HIGH), part("lo", LOW)
    c = np.ones((n, n, 1)) * (hx("#121318") + .05 * np.clip(1 - x * 1.4, 0, 1)[..., None])                        # the side
    face = hx("#17181D") + (hx("#3C3E48") - hx("#17181D")) * np.clip(1.15 - 1.1 * (.45 * x + y), 0, 1)[..., None]; c = over(c, (face, top))
    line = np.clip(top - np.roll(top, -round(1.1 * k), 0), 0, 1) * .5 + np.clip(top - np.roll(top, round(1.1 * k), 0), 0, 1) * .6     # the bright edge of the face
    c = c + (1 - c) * (line * .55)[..., None]
    for m, z, r, much in ((np.maximum(hi, near * .6), HIGH + 2, 2.6, .62), (lo, LOW + 2, 1.6, .35)):                                               # their light on the tile, straight below
        c = c + (1 - c) * (np.clip(blur(np.roll(m, round(z * k), 0), r * k) * much, 0, .6) * top)[..., None]
    c = over(c, (hx("#A9ADBA"), lo)); c = over(c, (np.clip(c * .35, 0, 1), np.clip(blur(np.roll(hi, round(1.5 * k), 0), .8 * k), 0, 1) * .5 * (1 - hi))); c = over(over(c, (hx("#A9ADBA"), near)), (hx("#FFFFFF"), hi))
    a = np.maximum(body, np.maximum(np.maximum(hi, near), lo)); e = around(a, 1.5 * k)
    return done(over(np.ones((n, n, 1)) * hx("#E4E7F0"), (c, a)), e, px)


STYLE = dict(name="Night Tiles", has=tuple(NIGHTS), draw=draw)
