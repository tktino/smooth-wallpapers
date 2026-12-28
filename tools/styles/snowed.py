"""Snowed In: warm things of wood and wool that stood outside in the first snow. The snow is not drawn by hand: it settles on every edge that looks up, and never at the sides."""
import matter
from matter import *

PINE, HONEY, BARK, CREAM, RED, FIR, MUSTARD, NIGHT_, TIN, LAMP, BERRY, SKY = "#C58A4E", "#DDA760", "#80512F", "#F3E6CD", "#C23A34", "#2F6E57", "#E3A32F", "#2B4668", "#8FA6AE", "#FFCB5C", "#8E2430", "#6FA3C0"
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
wood = lambda c, *q, r=3.4, **k: M("wood", c, *q, r=r, **k)
knit = lambda c, *q, r=6, **k: M("knit", c, *q, r=r, **k)
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
_skin = matter.skin


def skin(p, n, seed):
    """One more material: rows of knitted stitches."""
    if p["stuff"] != "knit": return _skin(p, n, seed)
    k = n / 108; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / k; a = math.radians(p["ang"]); x, y = x - 54, y - 54; u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
    w, h = 7.4, 5.6; s = np.abs((u / w) % 1 - .5) * 2; t = (v / h - s * .62) % 1; yarn = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * np.clip(1.25 - np.abs(2 * s - 1) ** 3, 0, 1); fuzz = cloud(n, seed + 2, .7, .7) - .5
    return (.70 + .40 * yarn + .16 * fuzz) * (1 + .1 * (cloud(n, seed, 24, 24) - .5)), .95 * yarn


matter.skin = skin


def snow(*shapes, high=6.5, deep=5.5, least=3.4):
    """Snow on all that lies below it in the list, or only on the shapes given. high: above the edge, deep: how far it hangs over, least: a ledge narrower than this keeps none."""
    return dict(kind="snow", shapes=lay(shapes), high=high, deep=deep, least=least)


def settle(p, a, n, seed):
    """Where snow lies: the band below an upward edge, thin at a slope, gone at a side."""
    k = n / 108; m = mask([G(p["shapes"], size=.96)], n) * a if p["shapes"] else a; on = (m > .5).astype(np.float32)
    x = np.arange(n) / k; g = np.random.default_rng(seed); w = np.interp(x, np.arange(0, 116, 7.3), g.uniform(-1, 1, 16)) * .5 + .5 * np.sin(x * .62 + g.uniform(0, 6))
    d = np.round((p["deep"] + 1.9 * w) * k).astype(int).clip(2); y = np.arange(n)[:, None]; up = y - d[None, :]; above = np.where(up >= 0, on[up.clip(0), np.arange(n)[None, :]], 0); band = on * (1 - above)
    z = p["least"] * k * .5; q = blur(band, z); core = np.clip((q - .60) * 6, 0, 1)                    # a thin band at a steep edge does not last
    core = (blur(core, z * .9) > .30) * on * (blur(band, z * .4) > .35)
    out = core.copy(); h = int(p["high"] * k)
    top = np.zeros_like(core); s = blur(core.astype(np.float32), 1.2 * k)
    for i in range(0, h + 1, max(1, h // 9)):                                                      # higher in the middle of a ledge than at its ends
        t = i / max(h, 1); c = np.roll(core, -i, 0); c[n - i:] = 0; e = blur(c.astype(np.float32), (.4 + 3.4 * t) * k); top = np.maximum(top, e > .5 + .12 * t)
    out = np.maximum(out, top); r = blur(out.astype(np.float32), 1.1 * k); return np.clip((r - .5) * 1.6 * k + .5, 0, 1)


def white(m, n, seed):
    """Snow in light: round, blue in its shade, with a few crystals."""
    k = n / 108; t = np.clip((blur(m, 3.6 * k) - .42) / .5, 0, 1); h = 3.6 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) + .35 * cloud(n, seed, 4, 4) + .12 * cloud(n, seed + 1, 1, 1); h = blur(h, .4 * k)
    gy, gx = np.gradient(h * k); q = 1 / np.sqrt(gx * gx + gy * gy + 1); lum = -gx * q * LIGHT[0] - gy * q * LIGHT[1] + q * LIGHT[2]; c = mix(hx("#7F9CC4"), hx("#FFFFFF"), step(lum, .05, .74)[..., None])
    rim = 1 - np.clip((blur(m, 1.0 * k) - .5) * 2, 0, 1); c = mix(c, hx("#6F8FBC"), (.62 * rim)[..., None])
    return np.clip(c + (.5 * step(cloud(n, seed + 3, .8, .8), .86, .95))[..., None], 0, 1)


def make(parts, name, px, fine=1.5):
    n = round(px * fine); k = n / 108; seed = zlib.crc32(name.encode()) % 90000; col, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    for i, p in enumerate(parts):
        s = seed + 61 * i
        if p["kind"] == "ink":
            m = shaken(mask([G(p["shapes"], size=.96)], n), p["rough"], n, s) * p["solid"] * a
            if p["clip"]: m = m * mask([G(p["clip"], size=.96)], n)
            col = mix(col, hx(p["color"]), m[..., None]); continue
        if p["kind"] == "snow": m = settle(p, a, n, s); c = white(m, n, s); drop = .7
        else: (c, m), drop = strands(p, n) if p["kind"] == "rope" else part(p, n, s, "light"), p["drop"]
        if drop:
            z = blur(np.roll(m, (round(1.9 * k * drop), round(1.1 * k * drop)), (0, 1)), 1.7 * k * drop); col = col * (1 - (.50 * z * (1 - m))[..., None] * np.array((1, .95, .82), np.float32))
        col = mix(col, c, m[..., None]); a = np.maximum(a, m)
    return done(col, a, px)


def yarn(x, y, r, c, deep):
    """A ball of wool."""
    b = C(x, y, r); return [M("plain", c, b, r=r * .8), I(deep, 2.2, *[arc(x + r * u, y + r * v, r * q, a, e) for u, v, q, a, e in ((-.9, -.6, 1.1, 40, 170), (-.9, -.6, 1.45, 45, 165), (-.9, -.6, 1.8, 50, 160), (.9, -.7, 1.0, 190, 300), (.9, -.7, 1.35, 195, 290))], solid=.7, clip=[b])]


def flake(x, y, r, c="#FFFFFF", w=3.4):
    return M("plain", c, L("".join(f"M{x} {y}L{at(x, y, r, q)[0]:.1f} {at(x, y, r, q)[1]:.1f}" for q in range(0, 360, 60)), "a", w), r=1.6, drop=.5)


fir = lambda x, y, s, c=FIR: M("plain", c, "M" + "L".join(f"{x + u * s:.1f} {y + v * s:.1f}" for u, v in ((0, -20), (8, -9), (4, -9), (11, 1), (6, 1), (14, 12), (-14, 12), (-6, 1), (-11, 1), (-4, -9), (-8, -9))) + "Z", r=2, drop=.4)
SPIRAL = "M" + "L".join(f"{56 + t * 1.02 * math.sin(t * .92):.1f} {63 - t * 1.02 * math.cos(t * .92):.1f}" for t in np.arange(0, 17.6, .3))
PIN_ = "M56 97C52 80 31 64 31 40A25 25 0 0 1 81 40C81 64 60 80 56 97Z"
SNOWED = dict(
    # a handle in a knitted sleeve
    phone=[*put([wood(PINE, "M6 46C4 20 26 12 54 12S104 20 102 46L84 44C80 34 70 32 54 32S28 34 24 44Z", r=9), knit(RED, "M29 16C36 12 45 12 54 12S72 12 79 16L75 34C69 32 62 32 54 32S39 32 33 34Z", r=8, up=.8), wood(BARK, "M2 48C2 42 5 39 11 39H27C33 39 36 42 36 48V58C36 66 31 70 19 70S2 66 2 58Z", "M72 48C72 42 75 39 81 39H97C103 39 106 42 106 48V58C106 66 101 70 89 70S72 66 72 58Z", r=8), M("brass", "#D9A441", "M4 52H34V57H4ZM74 52H104V57H74Z", r=1.6, drop=.4)], 59, 62, .92, -38), snow(high=6, deep=5.5)],
    # wool, with three buttons of wood
    messages=[knit(FIR, "M46 12H90C98 12 104 18 104 26V54C104 62 98 68 90 68H46C38 68 32 62 32 54V26C32 18 38 12 46 12Z", r=5), snow(high=5.5), knit(RED, "M18 38H72C80 38 86 44 86 52V76C86 84 80 90 72 90H46L24 106V90H18C10 90 4 84 4 76V52C4 44 10 38 18 38Z", r=6), *[q for x in (25, 45, 65) for q in (wood(HONEY, C(x, 66, 7.4), r=3), I("#5E3A1D", 1, C(x - 2.2, 66, 1.5), C(x + 2.2, 66, 1.5)))], snow(F("M18 38H72C80 38 86 44 86 52V76C86 84 80 90 72 90H18C10 90 4 84 4 76V52C4 44 10 38 18 38Z"), high=5.5)],
    # the box at the gate, with a letter in it
    mail=[wood(BARK, rr(46, 74, 16, 32, 2), ang=90), M("enamel", BERRY, "M34 18H78C94 18 104 30 104 46V78H34Z", r=6), M("enamel", RED, "M6 46C6 28 16 18 33 18S60 28 60 46V80H6Z", r=6), M("plain", "#4A1218", "M14 48C14 34 21 26 33 26S52 34 52 48V72H14Z", r=2, up=-.6, drop=0), M("paper", CREAM, "M2 44L62 40L65 78L5 82Z", r=2), I("#A98F6C", 2.6, "M3 45L36 64L62 41"), knit(MUSTARD, C(36, 63, 7), r=5), snow(F("M34 18H78C94 18 104 30 104 46V78H60V46C60 30 48 18 34 18Z"), F("M6 46C6 28 16 18 33 18S60 28 60 46V50H6Z"), high=7), M("brass", MUSTARD, "M80 50V6C80 4 81 3 83 3H99C101 3 102 4 102 6V18C102 20 101 21 99 21H87V50Z", r=2.4)],
    camera=[knit(RED, L("M12 50C-4 100 30 106 54 104S112 100 96 50", "a", 7), r=3), wood(BARK, "M36 32L42 16H66L72 32Z"), M("brass", "#D9A441", rr(80, 23, 14, 12, 3), r=3), wood(PINE, rr(5, 28, 98, 66, 10), r=6), knit(FIR, R(5, 44, 98, 34), r=1.5, up=.4), M("brass", "#D9A441", C(54, 61, 28), r=5), M("enamel", "#22303F", C(54, 61, 20), r=4, up=-.6, drop=0), M("glass", SKY, C(54, 61, 15), r=10), I("#FFFFFF", 3.6, arc(54, 61, 9.5, -75, -10)), snow(F("M36 32L42 16H66L72 32Z"), R(5, 28, 98, 40, 10))],
    # a winter evening in a frame
    photos=[M("plain", "#3F638C", R(12, 22, 84, 74)), M("plain", LAMP, C(72, 42, 9), r=4, drop=0), M("plain", "#86A9C6", "M12 78L36 44L54 66L68 54L96 80V96H12Z", r=3, drop=0), M("plain", "#F4F8FC", "M12 84C30 74 48 90 66 82S88 78 96 82V96H12Z", r=4, drop=0), fir(33, 76, 1.05), fir(56, 82, .62), wood(PINE, R(3, 14, 102, 14)), wood(PINE, R(3, 90, 102, 14)), wood(HONEY, R(3, 14, 14, 90), ang=90), wood(HONEY, R(91, 14, 14, 90), ang=90), snow(R(17, 90, 74, 14), high=3.4, deep=3), snow(R(3, 14, 102, 60), high=6.5)],
    maps=[M("cloth", CREAM, "M4 46L36 36V94L4 104Z", r=2.4), M("cloth", "#E0CFAE", "M36 36L72 46V104L36 94Z", r=2.4), M("cloth", CREAM, "M72 46L104 36V94L72 104Z", r=2.4), I(SKY, 7, "M4 78C18 70 22 86 36 82S58 96 72 92S90 78 104 84", solid=.9), fir(19, 64, .62), fir(91, 62, .62), snow(high=4.5, deep=4), M("enamel", RED, PIN_, r=11), wood(HONEY, C(56, 40, 10.5), r=4), snow(F(PIN_), high=6.5, deep=6)],
    calendar=[wood(PINE, rr(6, 14, 96, 90, 7), r=5), M("paper", CREAM, rr(14, 40, 80, 57, 3), r=2), knit(RED, "M6 21C6 17 9 14 13 14H95C99 14 102 17 102 21V38H6Z", r=3), I(NIGHT_, 8.4, "M30 57C32 48 50 48 49 60C48 70 31 78 30 88H51M65 57L76 50V89", rough=.2), M("brass", "#D9A441", rr(26, 4, 9, 22, 4), rr(73, 4, 9, 22, 4), r=3), snow(F("M6 21C6 17 9 14 13 14H95C99 14 102 17 102 21V38H6Z"), high=6)],
    # a small house for the time
    clock=[M("brass", "#D9A441", L("M54 74V92", "a", 4), C(54, 97, 8), r=3), M("brass", "#D9A441", L("M32 74V88M76 74V84", "a", 2.6), r=1), wood(BARK, "M32 86C39 90 38 102 32 106C26 102 25 90 32 86Z", "M76 82C83 86 82 98 76 102C70 98 69 86 76 82Z", r=4), wood(PINE, "M18 42L54 14L90 42V82H18Z", r=4, ang=90), wood(BARK, "M54 6L105 47L98 56L54 21L10 56L3 47Z", r=4, ang=0), M("paper", CREAM, C(54, 53, 25), r=2), I(NIGHT_, 3.4, *["M%.1f %.1fL%.1f %.1f" % (*at(54, 53, 18, q), *at(54, 53, 21.5, q)) for q in range(0, 360, 30)]), I(NIGHT_, 5, "M54 54V38"), I(RED, 5, "M54 53L65 60"), M("brass", "#D9A441", C(54, 53, 4), r=3), snow(F("M54 6L105 47L98 56L54 21L10 56L3 47Z"), high=8, deep=7, least=3)],
    # two balls of wool
    music=[wood(PINE, "M34 22L45 19V82H34ZM86 12L97 9V70H86Z", ang=90), wood(BARK, "M32 19L99 6V28L32 41Z", r=4, ang=-11), *yarn(27, 84, 21, RED, BERRY), *yarn(79, 73, 21, MUSTARD, "#A66A12"), snow(F("M32 19L99 6V28L32 41Z"), high=7), snow(C(27, 84, 21), C(79, 73, 21), high=4, deep=5)],
    weather=[M("plain", MUSTARD, C(72, 36, 26), r=10), snow(high=4, deep=4), knit(SKY, "M26 76C12 76 4 68 4 57S13 40 24 40C27 28 36 21 48 21C61 21 70 30 72 42C83 42 92 49 92 59C92 69 85 76 74 76Z", r=10), snow(F("M26 76C12 76 4 68 4 57S13 40 24 40C27 28 36 21 48 21C61 21 70 30 72 42C83 42 92 49 92 59C92 69 85 76 74 76Z"), high=6), flake(24, 91, 9.5, w=4), flake(51, 94, 9.5, w=4), flake(78, 91, 9.5, w=4)],
    settings=[wood(PINE, cog(54, 56, 49, 37, 8, .46, .62) + ring(54, 56, 13), r=5), wood(BARK, ring(54, 56, 25, False) + ring(54, 56, 13), r=4), *[M("brass", "#D9A441", C(*at(54, 56, 31, q), 3), r=2, drop=.4) for q in range(22, 382, 45)], snow(high=6)],
    # a knitted bag for the market
    store=[M("leather", BARK, L("M35 44V26C35 2 73 2 73 26V44", "a", 7), r=3), knit(FIR, "M14 34H94L103 96C104 102 101 105 95 105H13C7 105 4 102 5 96Z", r=7), I(CREAM, 5, "M8 92L19 82L31 92L42 82L54 92L66 82L77 92L89 82L100 92"), M("leather", BARK, C(35, 47, 5), C(73, 47, 5), r=3), wood(HONEY, C(54, 62, 11), r=4), I("#5E3A1D", 1, *[C(54 + x, 62 + y, 1.9) for x in (-3, 3) for y in (-3, 3)]), snow(F("M28 6H80V24H28Z"), high=5, deep=4, least=2.6), snow(F("M14 34H94L103 96H5Z"), high=6)],
    health=[knit(RED, F(heart), r=14), I(CREAM, 6, "M10 56H34L43 40L55 74L65 50L70 56H98", clip=[heart]), snow(high=6.5, deep=6)],
    food=[M("brass", "#D9A441", "M4 18H8V36H11V18H15V36H18V18H22V40C22 46 19 49 16 50V104H10V50C7 49 4 46 4 40Z", "M91 18C101 22 104 36 104 60H97V104H91Z", r=2.4), wood(PINE, C(56, 62, 34), r=5), wood(HONEY, C(56, 62, 26), r=4, up=-.6, drop=0), M("plain", "#B4662A", C(56, 63, 20), r=9), I("#6E3512", 3.6, SPIRAL, solid=.9), I("#FFF6E6", 4, "M41 57C46 50 50 61 56 54S66 60 71 55", solid=.95), snow(C(56, 62, 34), high=6), snow(F("M4 18H8V36H11V18H15V36H18V18H22V40H4Z"), F("M91 18C101 22 104 36 104 60H91Z"), high=3, deep=3, least=2)],
    # a cabin, and somebody is in
    home=[M("stone", "#9A8C84", rr(74, 14, 16, 34, 2), r=3), snow(high=6), *[wood((PINE, HONEY)[i % 2], rr(12, 50 + 9 * i, 84, 9.4, 4), r=4) for i in range(6)], wood(BARK, rr(58, 64, 22, 41, 2), ang=90), M("brass", "#D9A441", C(63, 86, 2.4), r=2), wood(BARK, rr(22, 62, 28, 25, 2)), M("glass", LAMP, R(25.5, 65.5, 21, 18), r=2, gloss=.2), I(BARK, 3, "M36 65V84M25 74.5H47"), wood(BARK, "M54 12L106 54L100 63L54 27L8 63L2 54Z", "M54 24L90 53H18Z", r=4), snow(F("M54 12L106 54L100 63L54 27L8 63L2 54Z"), high=9, deep=8, least=3)],
    # a dark mask, a red scarf, and it does not mind
    pets=[M("plain", "#F4D29C", "M20 14C24 9 29 12 42 24Q54 20 66 24C79 12 84 9 88 14C93 27 94 38 96 50L104 62L96 64L100 74L90 76C82 90 68 94 54 94S26 90 18 76L8 74L12 64L4 62L12 50C14 38 15 27 20 14Z", r=16, up=.7, rough=.6), I("#52352A", 1, F("M20 14C24 9 29 12 40 23C32 30 26 38 23 50L12 50C14 38 15 27 20 14Z"), F("M88 14C84 9 79 12 68 23C76 30 82 38 85 50L96 50C94 38 93 27 88 14Z"), solid=.92), I("#D9A08C", 1, F("M24 23L33 28C28 32 25 36 23 41Z"), F("M84 23L75 28C80 32 83 36 85 41Z")), M("plain", "#5F3E2C", "M54 40C48 45 28 42 26 56C25 66 34 66 38 74C42 84 48 87 54 87S66 84 70 74C74 66 83 66 82 56C80 42 60 45 54 40Z", r=8, up=.3, drop=0), I("#7A5B48", 2.4, "M20 68L6 65M21 75L9 79M88 68L102 65M87 75L99 79"), M("glass", "#5AA9D6", C(38, 55, 9.6), C(70, 55, 9.6), r=4, up=.5, gloss=.3), I("#14121A", 1, C(39, 55, 5.6), C(69, 55, 5.6)), I("#FFFFFF", 1, C(36, 52, 2.5), C(66, 52, 2.5)), M("plain", "#C98A80", "M48 67H60C60 72 57 75 54 76C51 75 48 72 48 67Z", r=2.4), I("#E9CFAE", 2.4, "M54 76C51 82 45 82 43 78M54 76C57 82 63 82 65 78"),
          snow(F("M40 26Q54 21 68 26V60H40Z"), high=7, deep=7, least=2.4), knit(RED, "M14 84C32 96 76 96 94 84C101 90 100 98 93 101C74 108 34 108 15 101C8 98 7 90 14 84Z", r=6)])

draw = lambda job, px, dark: make(SNOWED[job], "snowed" + job, px)
STYLE = dict(name="Snowed In", halo=.95, has=tuple(SNOWED), draw=draw)
