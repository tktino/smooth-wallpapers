"""Foil Balloons: things blown up from shiny foil. Two sheets are welded at a flat seam all around, small creases run from the seam inward, and the belly mirrors a band of sky and room. Some have a knot or hang on a thread."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit

K, SEAM = N / 108, 3.0
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K


def blown(on, times=90):
    """How high the air lifts the sheets: a skin held at its outline, found on a coarse net first. In units."""
    u = None
    for c in (16, 8, 4, 2):
        n = N // c; m = np.asarray(Image.fromarray((on * 255).astype(np.uint8)).resize((n, n), Image.BOX)) > 128; q = (c / K) ** 2; u = np.zeros((n, n)) if u is None else np.asarray(Image.fromarray(u.astype(np.float32)).resize((n, n), Image.BILINEAR), np.float64)
        for _ in range(times * (5 if c == 16 else 1)): u = np.where(m, (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) + q) / 4, 0)
    return soft(np.asarray(Image.fromarray(np.sqrt(np.maximum(u, 0)).astype(np.float32)).resize((N, N), Image.BICUBIC)), 1)


def creases(on, d, g, every=7.5):
    """Small folds: each starts at the seam and runs inward, wide first, then thin, and dies out."""
    n = slope(soft(on.astype(np.float32), 8)); rim = on & (d < .5); ys, xs = np.nonzero(rim); out = np.zeros((N, N), np.float32)
    if not len(ys): return out
    p = np.c_[xs, ys] / K; p = p[g.permutation(len(p))[:1500]]; got = [p[0]]; far = np.hypot(*(p - p[0]).T)
    while far.max() > every * .62 and len(got) < 90: i = np.where(far > every * .62, far * g.uniform(.6, 1, len(far)), 0).argmax(); got.append(p[i]); far = np.minimum(far, np.hypot(*(p - p[i]).T))
    for x, y in got:
        v = n[min(N - 1, int(y * K)), min(N - 1, int(x * K))]; l = np.hypot(*v)
        if l < 1e-5: continue
        v = v / l; run = min(d.max() * .85, 15) * g.uniform(.55, 1.05); bend = g.normal(0, .012); a = (XS - x) * v[0] + (YS - y) * v[1]; b = -(XS - x) * v[1] + (YS - y) * v[0] + bend * a * a; w = 1.15 + .05 * run - .04 * a; k = np.clip(1 - a / run, 0, 1) ** 1.2 * (a > -1); out += k * (np.exp(-(b / np.maximum(w, .5)) ** 2) - .55 * np.exp(-((b - 2.1) / np.maximum(w, .5)) ** 2)) * g.uniform(.55, 1.1) * min(1, d.max() / 12)
    return out


def room(up, side):
    """What a mirror sees: sky, brightest low down, a dark band of room, then a pale floor."""
    edge = .05 + .05 * np.sin(side * 7) + .03 * np.sin(side * 17 + 1); band = step(edge + .09, edge, up) * step(-.40, -.20, up); sky = .60 + .40 * np.exp(-((up - .30) / .20) ** 2) - .26 * step(.55, 1, up); floor = .52 + .22 * step(-.25, -.75, up); v = np.where(up > edge, sky, floor)
    return v * (1 - .74 * band)


def foil(m, tint, g, ink=0, dents=1.0):
    """Shines at each point, for a balloon with the colors `tint`."""
    on = m > .5; d = edt(on) / K; seam = SEAM * min(1, d.max() / 11); body = d > seam; e = np.clip(d - seam, 0, None); h = blown(body) * 1.25 + creases(body, e, g) * 1.15 * dents * body; h = soft(h, 2) + .03 * cloudy(4, 9) * np.clip(e / 5, 0, 1)
    s = slope(h) * K; z = 1 / np.sqrt(1 + (s ** 2).sum(-1)); nx, ny = -s[..., 0] * z, -s[..., 1] * z; up, side = -2 * z * ny + .10, 2 * z * nx; v = room(up, side); glint = np.exp(-((nx + .42) ** 2 + (ny + .56) ** 2) / .020)
    tick = .5 + .5 * np.sin((XS + YS * .6) * 2.6); r = soft(d, 1); flat = .60 + .07 * tick - .26 * np.exp(-((r - seam) / .6) ** 2) + .24 * np.exp(-((r - seam * .5) / .55) ** 2); v = np.where(body, v + (.62 - v) * .60 * ink * (v < .62) + (.72 - v) * .45 * ink * (v > .72), flat)      # ink mirrors less than bare foil
    v = v[..., None]; dark = tint ** 1.5 * .30 + np.array([.02, .02, .05]); a = np.where(v < .55, dark + (tint - dark) * v / .55, tint + (1 - tint) * np.clip((v - .55) / .45, 0, 1.0) ** 1.25 * .80)
    cool = step(.05, .5, up) * body; a = a * (1 - .10 * cool[..., None] * np.array([1, .45, 0])); a = a + (1 - a) * (glint * body * .85)[..., None]; return np.clip(a, 0, 1)


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); wide = [next((v for v in r[2:] if isinstance(v, (int, float))), 0) for r in rows]; how = [next((v for v in r[2:] if isinstance(v, str)), "") for r in rows]; masks, _, z = fit([(r[0], r[1], w) for r, w in zip(rows, wide)], .4)
    masks = [m if h else np.clip((soft(m, 6) - .5) * 9 + .5, 0, 1) for m, h in zip(masks, how)]      # a weld turns no sharp corner
    a, whole = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32); i = 0
    while i < len(rows):
        m = masks[i]; tint = np.ones((N, N, 3), np.float32) * rgb(rows[i][0]); j = i + 1; ink = np.zeros((N, N), np.float32)
        if how[i] == "thread":
            w = wide[i] * z; d = soft(edt(m > .5) / K, 1); h = np.sqrt(np.clip(1 - (1 - np.clip(d / (w / 2), 0, 1)) ** 2, 0, 1)) * w / 2; q = -(slope(soft(h, 1)) @ LIGHT) * K; c = tint * (1 - .4 * np.clip(-q, 0, 1))[..., None]; c = c + (1 - c) * (.55 * np.clip(q, 0, 1))[..., None]
        else:
            while j < len(rows) and how[j] == "print":      # printed on the sheet before it was blown up
                p = soft(masks[j], 1)[..., None]; tint = tint * (1 - p) + rgb(rows[j][0]) * p; ink = np.maximum(ink, p[..., 0]); j += 1
            c = foil(m, tint, g, ink)
        if whole.max() > 0: s = int(1.4 * K); v = np.zeros((N, N), np.float32); v[s:, s * 3 // 4:] = m[:-s, :-(s * 3 // 4)]; a = a * (1 - .50 * soft(v, 5) * (1 - m))[..., None]
        a = a * (1 - m[..., None]) + c * m[..., None]; whole = np.maximum(whole, m); i = j
    for _ in range(3):
        for v in ((0, 1), (0, -1), (1, 0), (-1, 0)): e = (whole < .5) & (a.sum(-1) < np.roll(a.sum(-1), v, (0, 1))) & (np.roll(whole, v, (0, 1)) > .02); a[e] = np.roll(a, v, (0, 1))[e]
    return Image.fromarray((np.concatenate([np.clip(a, 0, 1), whole[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


GOLD, ROSE, RED, COPPER, GREEN, TEAL, SKY, BLUE, VIOLET, SILVER, INK = "#F2B632", "#F07FA6", "#E0344A", "#EC7B45", "#5DB558", "#2AAFA6", "#5DB4EC", "#3A66D6", "#9159CF", "#C9D3E2", "#3B3F66"
P, T = "print", "thread"

# color, shape; then: a width for lines, "print" for what is printed on the balloon before it, "thread" for a cord
THINGS = dict(
    phone=[(TEAL, "M20 4C30 -2 40 2 45 12L51 25C54 33 52 39 45 43L41 46C46 55 53 62 62 67L65 63C69 56 75 54 83 57L96 63C106 68 110 78 104 88C95 102 82 108 66 102C36 91 14 66 6 40C1 22 8 11 20 4Z")],
    messages=[(ROSE, "M54 78C48 84 58 90 52 98S56 104 54 107", 4, T), (VIOLET, "M26 2H82A24 24 0 0 1 82 68H62L54 82L46 68H26A24 24 0 0 1 26 2Z"), *[(SILVER, disc(x, 35, 7), P) for x in (30, 54, 78)]],
    mail=[(SKY, box(1, 14, 106, 80, 6)), (SILVER, "M6 20L54 60L102 20", 6, P), (RED, "M54 76C40 65 35 60 35 51C35 41 49 40 54 49C59 40 73 41 73 51C73 60 68 65 54 76Z")],
    camera=[(GOLD, "M30 26L38 6H70L78 26Z"), (RED, box(1, 20, 106, 80, 12)), (GOLD, disc(91, 36, 6), P), (SILVER, disc(54, 60, 32)), (BLUE, disc(54, 60, 19), P)],
    photos=[(GOLD, box(2, 6, 104, 96, 5)), (SKY, box(15, 19, 78, 70, 2), P), (SILVER, disc(70, 38, 9), P), (GREEN, "M15 89V72L38 48L56 66L68 56L93 78V89Z", P)],
    maps=[(SILVER, "M54 88C46 94 62 98 54 107", 4, T), (RED, "M54 92C43 72 17 60 17 36A37 37 0 0 1 91 36C91 60 65 72 54 92Z"), (SILVER, disc(54, 37, 14), P)],
    calendar=[(SILVER, box(3, 10, 102, 96, 8)), (SILVER, "M12 38H96V97H12Z", P), (BLUE, "M3 38V18A8 8 0 0 1 11 10H97A8 8 0 0 1 105 18V38Z", P), *[(c, disc(x, y, 6.4), P) for c, x, y in ((TEAL, 28, 56), (TEAL, 54, 56), (TEAL, 80, 56), (TEAL, 28, 80), (RED, 54, 80), (TEAL, 80, 80))], (GOLD, "M30 4V24M78 4V24", 11)],
    clock=[(GOLD, disc(54, 54, 53)), (SILVER, disc(54, 54, 39), P), (INK, "M54 30V54L71 64", 7, P), *[(COPPER, disc(54 + 31 * x, 54 + 31 * y, 4), P) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))]],
    music=[(VIOLET, "M44 2H62C64 22 100 24 92 62C86 50 76 46 62 46V80C62 98 48 107 33 107S8 98 8 84S22 62 36 62C40 62 42 63 44 64Z")],
    weather=[(SKY, "M26 66A25 25 0 0 1 20 18A32 32 0 0 1 78 14A27 27 0 0 1 84 66Z"), (GOLD, "M58 42H82L68 62H86L42 107L52 76H34Z")],
    settings=[(COPPER, cog(54, 54, 54, 38, 8, .5, .68)), (SILVER, disc(54, 54, 24), P), (TEAL, disc(54, 54, 17))],
    store=[(TEAL, box(10, 34, 88, 72, 4)), (GOLD, "M21 98V68H45V98Z", P), (SILVER, box(55, 62, 32, 24, 2), P), (RED, "M2 4H106V32A13 13 0 0 1 80 34A13 13 0 0 1 54 34A13 13 0 0 1 28 34A13 13 0 0 1 2 32Z"), (SILVER, "M28 0H54V52H28ZM80 0H108V52H80Z", P)],
    health=[(RED, "M54 104C36 88 1 66 1 34C1 2 42 -2 54 24C66 -2 107 2 107 34C107 66 72 88 54 104Z"), (SILVER, "M14 50H34L44 32L58 68L68 50H94", 6.4, P)],
    food=[(COPPER, "M4 26C2 6 24 2 54 2S106 6 104 26C102 34 6 34 4 26Z"), (GOLD, "M10 28H98L60 102C57 108 51 108 48 102Z"), *[(RED, disc(x, y, r), P) for x, y, r in ((36, 45, 9), (68, 48, 9.5), (52, 74, 8))], *[(GREEN, disc(x, y, 3.6), P) for x, y in ((52, 38), (50, 58), (82, 38), (62, 64))]],
    home=[(COPPER, box(76, 4, 17, 44, 3)), (GOLD, box(14, 44, 80, 62, 4)), (BLUE, "M42 106V80A12 12 0 0 1 66 80V106Z", P), (TEAL, "M1 54L54 2L107 54Z")],
    pets=[(ROSE, "M54 52C74 52 90 74 86 90C82 106 66 100 54 100S26 106 22 90C18 74 34 52 54 52Z"), *[(ROSE, turned(egg(54, 54, 12, 17), a).replace("M", "M", 1), (dx, dy)) for a, dx, dy in ((-24, -41, -10), (-8, -17, -33), (8, 17, -33), (24, 41, -10))]])
THINGS["pets"] = [r if not isinstance(r[-1], tuple) else (r[0], "".join("M" + "L".join(f"{x + r[2][0]:.2f} {y + r[2][1]:.2f}" for x, y in q) + "Z" for q, _ in trace(r[1]))) for r in THINGS["pets"]]

STYLE = dict(name="Foil Balloons", has=tuple(THINGS), draw=draw, halo=.95)
