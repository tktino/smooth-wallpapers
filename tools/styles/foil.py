"""Foil Balloons: things blown up from shiny foil. Two sheets are welded at a flat seam all around, small creases run from the seam inward, and the belly mirrors a band of sky and room. Some have a knot or hang on a thread. This is the first way: the icons now come from balloons.py; the wallpaper Let Go and the room in molded.py still use it."""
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

def star(x, y, r, s, n=5):
    return "M" + "L".join(f"{x + (s if i % 2 else r) * math.sin(i * math.pi / n):.2f} {y - (s if i % 2 else r) * math.cos(i * math.pi / n):.2f}" for i in range(2 * n)) + "Z"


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
    store=[(TEAL, box(10, 34, 88, 72, 4)), (GOLD, "M19 101V76A14 14 0 0 1 47 76V101Z"), (SILVER, box(53, 61, 37, 30, 4)), (RED, "M2 4H106V32A13 13 0 0 1 80 34A13 13 0 0 1 54 34A13 13 0 0 1 28 34A13 13 0 0 1 2 32Z"), (SILVER, "M28 0H54V52H28ZM80 0H108V52H80Z", P)],
    health=[(RED, "M54 104C36 88 1 66 1 34C1 2 42 -2 54 24C66 -2 107 2 107 34C107 66 72 88 54 104Z"), (SILVER, "M14 50H34L44 32L58 68L68 50H94", 6.4, P)],
    food=[(COPPER, "M4 26C2 6 24 2 54 2S106 6 104 26C102 34 6 34 4 26Z"), (GOLD, "M10 28H98L60 102C57 108 51 108 48 102Z"), *[(RED, disc(x, y, r), P) for x, y, r in ((36, 45, 9), (68, 48, 9.5), (52, 74, 8))], *[(GREEN, disc(x, y, 3.6), P) for x, y in ((52, 38), (50, 58), (82, 38), (62, 64))]],
    home=[(COPPER, box(76, 4, 17, 44, 3)), (GOLD, box(14, 44, 80, 62, 4)), (BLUE, "M42 106V80A12 12 0 0 1 66 80V106Z", P), (TEAL, "M1 54L54 2L107 54Z")],
    video=[(GOLD, disc(26, 24, 24)), (INK, disc(26, 24, 7), P), (GOLD, disc(74, 28, 20)), (INK, disc(74, 28, 6), P), (BLUE, box(2, 44, 76, 52, 8)), (SILVER, disc(26, 70, 9), P), (COPPER, "M80 62L106 48V94L80 80Z")],
    browser=[(GOLD, "M42 96H66L78 108H30Z"), (GOLD, "M20 12A54 54 0 0 0 54 96A54 54 0 0 0 96 76", 8), (SKY, disc(58, 44, 42)), (GREEN, "M30 22C44 8 60 14 56 26C50 36 40 32 36 44C28 50 18 42 22 32ZM62 40C74 30 92 36 92 48C90 64 78 78 68 76C62 68 68 58 60 54C56 50 56 44 62 40Z", P)],
    files=[(COPPER, "M4 22A8 8 0 0 1 12 14H38L50 26H94A8 8 0 0 1 102 34V60H4Z"), (SILVER, box(16, 28, 76, 50, 3)), (GOLD, "M2 46A6 6 0 0 1 8 40H100A6 6 0 0 1 106 46L101 92A8 8 0 0 1 93 98H15A8 8 0 0 1 7 92Z")],
    notes=[(SILVER, box(16, 12, 76, 84, 3)), (BLUE, "M30 36H78M30 52H78M30 68H62", 6, P), (GOLD, box(4, 2, 100, 20, 10)), (GOLD, box(4, 86, 100, 20, 10))],
    calculator=[(TEAL, box(12, 1, 84, 106, 12)), (SILVER, box(23, 13, 62, 22, 4), P), *[(c, disc(x, y, 8), P) for c, x, y in ((SILVER, 32, 52), (SILVER, 54, 52), (GOLD, 76, 52), (SILVER, 32, 71), (SILVER, 54, 71), (GOLD, 76, 71), (SILVER, 32, 90), (SILVER, 54, 90), (RED, 76, 90))]],
    games=[(SILVER, "M54 78V34", 12), (RED, disc(54, 24, 23)), (VIOLET, "M14 72A10 10 0 0 1 24 64H84A10 10 0 0 1 94 72L104 96A8 8 0 0 1 96 107H12A8 8 0 0 1 4 96Z"), (GOLD, disc(80, 85, 8), P), (GOLD, disc(26, 85, 8), P)],
    contacts=[(SILVER, box(1, 18, 106, 74, 8)), (BLUE, "M14 78A21 21 0 0 1 54 78Z", P), (COPPER, disc(34, 43, 12), P), (INK, "M66 40H92M66 55H92M66 70H82", 6, P)],
    wallet=[(GREEN, turned(box(30, 10, 62, 44, 3), -14)), (GOLD, box(20, 20, 68, 44, 4)), (COPPER, box(2, 34, 98, 68, 11)), (RED, "M70 56H100A7 7 0 0 1 107 63V74A7 7 0 0 1 100 81H70A12 12 0 0 1 70 56Z"), (SILVER, disc(76, 68.5, 5), P)],
    bank=[*[(SILVER, box(x, 42, 17, 48, 6)) for x in (12, 45.5, 79)], (GOLD, box(2, 86, 104, 20, 5)), (GOLD, "M54 2L104 32A6 6 0 0 1 100 46H8A6 6 0 0 1 4 32Z"), (BLUE, disc(54, 31, 7), P)],
    shopping=[(SILVER, "M78 26C88 10 98 20 92 6S104 -4 107 2", 4, T), (RED, "M46 14L82 12A12 12 0 0 1 94 24L92 60L48 104A8 8 0 0 1 37 104L2 69A8 8 0 0 1 2 58Z"), (SILVER, disc(76, 30, 7.5), P), (GOLD, "M42 80C30 71 24 66 24 57C24 48 37 47 42 55C47 47 60 48 60 57C60 66 54 71 42 80Z", P)],
    flights=[(SILVER, "M4 28C2 20 14 18 18 24L30 42H84C98 42 107 50 107 57S98 72 84 72H34C16 72 10 52 4 28Z"), (BLUE, "M45 52H50M60 52H65M75 52H80", 7, P), (RED, "M40 60H66L46 98A6 6 0 0 1 32 98Z"), (RED, "M42 42H60L50 20A5 5 0 0 0 40 20Z")],
    travel=[(GOLD, "M4 104C10 82 34 78 54 78S98 82 104 104Z"), (COPPER, "M50 88C52 66 50 50 58 34", 11), *[(GREEN, q) for q in ("M58 34C44 14 22 12 8 28C2 36 6 44 10 46C22 34 40 32 58 34Z", "M58 34C70 12 92 10 104 28C108 36 106 42 102 46C90 34 74 32 58 34Z", "M58 32C42 34 28 46 28 60C28 66 34 68 36 66C42 52 50 44 58 32Z", "M58 32C76 36 88 48 86 62C86 68 80 68 78 66C74 52 66 46 58 32Z")]],
    car=[(SKY, "M24 46L36 20A8 8 0 0 1 44 16H68A10 10 0 0 1 76 20L92 46Z"), (SILVER, "M57 22V42", 6, P), (RED, "M10 42H92A14 14 0 0 1 107 58V74A8 8 0 0 1 99 82H9A8 8 0 0 1 1 74V52A10 10 0 0 1 10 42Z"), (GOLD, disc(97, 57, 6), P), (INK, disc(28, 80, 15)), (SILVER, disc(28, 80, 6), P), (INK, disc(80, 80, 15)), (SILVER, disc(80, 80, 6), P)],
    train=[(INK, box(4, 86, 100, 12, 6)), (SILVER, "M8 28H58C86 28 107 52 107 74A10 10 0 0 1 97 84H8A7 7 0 0 1 1 77V35A7 7 0 0 1 8 28Z"), (RED, "M4 70H107", 9, P), (BLUE, "M72 38C84 42 92 50 96 58H72Z", P), (BLUE, "M14 38H28V54H14ZM36 38H50V54H36Z", P)],
    fitness=[(GOLD, "M36 46C20 2 88 2 72 46", 13), (INK, disc(54, 68, 38)), (RED, disc(54, 68, 16), P)],
    news=[(GOLD, "M30 66L40 98A9 9 0 0 0 57 92L49 66Z"), (SILVER, box(2, 34, 34, 36, 9)), (RED, "M32 34C54 34 74 22 88 8V96C74 82 54 70 32 70Z"), (GOLD, egg(90, 52, 12, 46))],
    books=[(SILVER, "M20 84H92V102H20Z"), (VIOLET, "M26 2H88A6 6 0 0 1 94 8V84H26A10 10 0 0 0 26 104H16A6 6 0 0 1 12 98V16A14 14 0 0 1 26 2Z"), (GOLD, "M32 30H76M32 44H64", 6, P), (RED, "M66 80H84V107L75 99L66 107Z")],
    recorder=[(c, box(x, 54 - h / 2, 17, h, 8.5)) for c, x, h in ((TEAL, 0, 38), (SKY, 22.7, 78), (RED, 45.5, 108), (GOLD, 68.2, 66), (VIOLET, 91, 32))],
    podcasts=[(SILVER, "M15 66V54A39 39 0 0 1 93 54V66", 11), (BLUE, box(1, 56, 30, 46, 13)), (BLUE, box(77, 56, 30, 46, 13))],
    radio=[(SILVER, "M22 32L78 4", 6), (GREEN, box(1, 28, 106, 74, 10)), (SILVER, disc(35, 65, 24)), (INK, disc(35, 65, 10), P), (GOLD, box(68, 42, 30, 14, 3), P), (RED, disc(75, 78, 7), P), (SILVER, disc(92, 78, 7), P)],
    tv=[(INK, "M36 86H72L80 102H28Z"), (INK, box(1, 10, 106, 78, 7)), *[(c, f"M{12 + i * 16.8:.1f} 21H{28.8 + i * 16.8:.1f}V77H{12 + i * 16.8:.1f}Z", P) for i, c in enumerate((RED, GOLD, GREEN, SKY, VIOLET))]],
    translate=[(BLUE, "M10 1H56A10 10 0 0 1 66 11V46A10 10 0 0 1 56 56H28L12 72V56H10A9 9 0 0 1 1 47V10A9 9 0 0 1 10 1Z"), (GOLD, "M20 45L33 13L46 45M25 34H41", 6.4, P), (RED, "M52 38H98A9 9 0 0 1 107 47V84A9 9 0 0 1 98 93H96V108L80 93H52A9 9 0 0 1 43 84V47A9 9 0 0 1 52 38Z"), (SILVER, "M75 45V52M57 56H93M85 56C81 70 72 78 60 85M65 56C69 70 78 78 90 85", 5.4, P)],
    school=[(GOLD, "M40 18V12A10 10 0 0 1 50 2H58A10 10 0 0 1 68 12V18", 8), (BLUE, "M14 48A40 36 0 0 1 94 48V94A10 10 0 0 1 84 104H24A10 10 0 0 1 14 94Z"), (GOLD, "M34 32H74", 7, P), (RED, box(24, 56, 60, 42, 9)), (SILVER, "M30 70H78", 5, P), (GOLD, box(48, 64, 12, 18, 5))],
    drawing=[(COPPER, turned("M46 34H62L60 100A6 8 0 0 1 48 100Z", 45)), (SILVER, turned(box(42, 24, 24, 20, 3), 45)), (VIOLET, turned("M42 26C34 8 46 -2 54 -16C62 -2 74 8 66 26Z", 45)), (VIOLET, "M56 98C52 84 66 78 76 84C82 74 102 78 100 88C110 92 106 106 94 104C86 110 78 104 74 104C66 108 58 106 56 98Z")],
    recipes=[(SILVER, "M24 56C-2 52 -2 18 26 20C32 -4 76 -4 82 20C110 18 110 52 84 56L82 80H26Z"), (RED, box(20, 74, 68, 24, 5))],
    coffee=[(INK, "M70 42H88A10 10 0 0 1 98 52V78", 9), (SILVER, "M30 58H74L84 106H20Z"), (SILVER, "M20 18L30 30L36 54H70L80 16H34Z"), (RED, box(28, 50, 48, 12, 4)), (RED, disc(56, 9, 8))],
    tickets=[(RED, turned("M2 32H106V46A9 9 0 0 0 106 64V78H2V64A9 9 0 0 0 2 46Z", -20)), (GOLD, turned(star(44, 55, 17, 8), -20), P), (SILVER, turned("M76 38V44M76 52V58M76 66V72", -20), 5, P)],
    flashlight=[(GOLD, turned("M26 2H82A5 5 0 0 1 86 8L72 40H36L22 8A5 5 0 0 1 26 2Z", 45)), (INK, turned(box(37, 38, 34, 68, 8), 45)), (RED, turned(disc(54, 60, 8), 45), P)],
    compass=[(GOLD, disc(54, 11, 11)), (SILVER, disc(54, 11, 4), P), (GOLD, disc(54, 62, 46)), (SILVER, disc(54, 62, 34), P), (RED, turned("M54 24L65 54H43Z", 32)), (BLUE, turned("M54 84L65 54H43Z", 32))],
    scanner=[*[(c, q, 13) for c, q in ((BLUE, "M8 34V16A8 8 0 0 1 16 8H34"), (BLUE, "M74 8H92A8 8 0 0 1 100 16V34"), (BLUE, "M100 74V92A8 8 0 0 1 92 100H74"), (BLUE, "M34 100H16A8 8 0 0 1 8 92V74"))], (SILVER, box(27, 24, 54, 60, 4)), (INK, "M39 34V74M54 34V74M69 34V74", 7, P), (RED, box(0, 47, 108, 14, 7))],
    passwords=[(GOLD, turned("M46 48H62V64H82V80H62V88H76V104H46Z", 45)), (GOLD, turned(disc(54, 24, 28), 45)), (INK, turned(disc(54, 20, 10), 45), P)],
    security=[(BLUE, "M54 1C68 12 84 16 102 17V52C102 80 78 98 54 107C30 98 6 80 6 52V17C24 16 40 12 54 1Z"), (GREEN, "M32 52L48 69L78 36", 14)],
    assistant=[(GOLD, "M78 46C98 36 112 52 104 66C100 76 86 78 74 76", 7), (GOLD, "M2 40C16 38 26 48 38 50H78C88 52 86 70 74 78L66 84V92H42V84C22 80 22 62 2 40Z"), (COPPER, box(30, 90, 48, 12, 6)), (VIOLET, "M40 50A18 16 0 0 1 76 50Z"), (RED, disc(58, 29, 7))],
    search=[(RED, turned(box(46, 62, 16, 50, 8), -45)), (GOLD, disc(42, 42, 41)), (SKY, disc(42, 42, 28), P)],
    downloads=[(SILVER, "M12 44L40 74M96 44L68 74M54 44V74", 4, T), (RED, "M3 46A51 44 0 0 1 105 46C96 38 80 38 71 46C64 38 44 38 37 46C28 38 12 38 3 46Z"), (GOLD, box(34, 68, 40, 38, 4)), (BLUE, "M54 75V96M45 88L54 98L63 88", 6, P)],
    cloud=[(SILVER, "M24 86A24 24 0 0 1 20 38A32 32 0 0 1 80 32A28 28 0 0 1 84 86Z"), (BLUE, "M54 42L78 68H64V104H44V68H30Z")],
    people=[(TEAL, "M0 92A25 32 0 0 1 50 92Z"), (VIOLET, "M58 92A25 32 0 0 1 108 92Z"), (GOLD, disc(24, 42, 14)), (GOLD, disc(84, 42, 14)), (RED, "M22 104A32 42 0 0 1 86 104Z"), (COPPER, disc(54, 34, 20))],
    plants=[(GREEN, "M36 54H24A8 8 0 0 1 16 46V34M72 46H84A8 8 0 0 0 92 38V26", 14), (GREEN, box(37, 2, 34, 84, 17)), (ROSE, disc(54, 5, 7)), (COPPER, "M22 72H86L78 107H30Z")],
    sleep=[(SILVER, "M88 0V28M66 0V56", 3.6, T), (GOLD, "M58 6A50 50 0 1 0 100 74A42 42 0 0 1 58 6Z"), (SKY, star(88, 40, 17, 7.5)), (VIOLET, star(66, 64, 13, 6))],
    calm=[(SILVER, egg(54, 90, 52, 17)), (TEAL, egg(52, 60, 38, 16)), (ROSE, egg(57, 32, 26, 14)), (GOLD, egg(53, 10, 14, 10))],
    sports=[(COPPER, disc(54, 54, 53)), (INK, "M54 1V107M1 54H107M16 16C38 38 38 70 16 92M92 16C70 38 70 70 92 92", 5, P)],
    work=[(BLUE, "M42 24H66L82 84L54 107L26 84Z"), (RED, "M36 62L76 46M30 82L82 62", 8, P), (BLUE, "M34 1H74L66 28H42Z")],
    gifts=[(TEAL, box(9, 46, 90, 60, 5)), (GOLD, "M54 46V106", 15, P), (TEAL, box(2, 30, 104, 24, 5)), (GOLD, "M54 30V54", 15, P), (RED, "M54 28C36 34 12 28 18 10C26 -6 48 8 54 28Z"), (RED, "M54 28C72 34 96 28 90 10C82 -6 60 8 54 28Z")],
    tasks=[(GREEN, "M10 58L42 88L98 22", 25)],
    meetings=[(SKY, "M74 46L100 28A5 5 0 0 1 107 32V76A5 5 0 0 1 100 80L74 62Z"), (VIOLET, box(1, 16, 78, 76, 14)), (GOLD, "M18 76A22 22 0 0 1 62 76Z", P), (SILVER, disc(40, 41, 12), P)],
    pets=[(ROSE, "M54 52C74 52 90 74 86 90C82 106 66 100 54 100S26 106 22 90C18 74 34 52 54 52Z"), *[(ROSE, turned(egg(54, 54, 12, 17), a), (dx, dy)) for a, dx, dy in ((-24, -41, -10), (-8, -17, -33), (8, 17, -33), (24, 41, -10))]])
THINGS["pets"] = [r if not isinstance(r[-1], tuple) else (r[0], "".join("M" + "L".join(f"{x + r[2][0]:.2f} {y + r[2][1]:.2f}" for x, y in q) + "Z" for q, _ in trace(r[1]))) for r in THINGS["pets"]]

STYLE = dict(name="Foil Balloons", has=tuple(THINGS), draw=draw, halo=.95)
