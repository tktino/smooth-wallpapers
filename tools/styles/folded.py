"""Folded: things of folded and cut paper in cream, oak, brown and one warm orange, for the room Paper Moon. At night a light burns inside.
A thing is a list of sheets, the lowest first: P(outline, color, folds, ribs). A fold is a part of the sheet and how much light falls on it."""
from pen import *
from PIL import Image
from drawing import Drawings, picture
from panes import put

c_, p_, o_, b_, r_ = "#FFF3DC", "#E9D3AC", "#C8925A", "#6A4124", "#EA7429"
LIT = {c_: 1., p_: .92, r_: .8, o_: .7, b_: .0}                  # how much light comes through
P = lambda d, c, folds=(), ribs=None, up=1., lit=None: (d, c, folds, ribs, up, LIT[c] if lit is None else lit)      # up: how high it lies, for its shadow
poly = lambda x, y, r, n, t=0: "M" + "L".join(f"{f(x + r * math.sin(math.radians(360 * i / n + t)))} {f(y - r * math.cos(math.radians(360 * i / n + t)))}" for i in range(n)) + "Z"


def wedges(x, y, r, n, t=0, a=1.06, b=.86, inner=None):
    """Facets round a point, by turns light and dark, as in a folded star. inner: a second radius for the points between."""
    q = lambda i, s: (x + s * math.sin(math.radians(180 * i / n + t)), y - s * math.cos(math.radians(180 * i / n + t))); e = lambda i: q(i, r if i % 2 == 0 or inner is None else inner)
    return [("M" + "L".join(f"{f(u)} {f(v)}" for u, v in ((x, y), e(i), e(i + 1))) + "Z", a if i % 2 else b) for i in range(2 * n)]


def star(x, y, r, s, n, t=0):
    return "M" + "L".join(f"{f(x + (s if i % 2 else r) * math.sin(math.radians(180 * i / n + t)))} {f(y - (s if i % 2 else r) * math.cos(math.radians(180 * i / n + t)))}" for i in range(2 * n)) + "Z"


def turned(l, turn, size=1., move=(0, 0)):
    return [(put(d, turn, size, move), c, [(put(q, turn, size, move), k) for q, k in fo], ri, u, li) for d, c, fo, ri, u, li in l]


dot = lambda x, y, r=5, c=b_: P(poly(x, y, r, 8, 22.5), c, up=.5)
bar = lambda x, y, w, h=6.5, c=b_: P(f"M{x} {y}h{w}v{h}h{-w}Z", c, up=.4)
PAPER = dict(
    phone=turned([P("M8 40L28 27H80L100 40V70L88 77H74L64 66V55H44V66L34 77H20L8 70Z", c_, [("M8 40L28 27L44 55V66L34 77H20L8 70Z", .93), ("M100 40L80 27L64 55V66L74 77H88L100 70Z", 1.05), ("M28 27H80L64 55H44Z", .84)]),
                  P("M8 58L44 55V66L34 77H20L8 70Z", r_, [("M8 58L44 55L34 77H20L8 70Z", .9)], up=.6), P("M100 58L64 55V66L74 77H88L100 70Z", r_, [("M100 58L64 55L74 77Z", 1.08)], up=.6)], -135, .98, (-4, 5))
          + [P("M66 13L82 18L92 28L97 44L88 46L83 33L75 25L64 22Z", r_, [("M82 18L92 28L83 33L75 25Z", .86)]), P("M63 30L74 35L79 47L71 49L67 42L60 39Z", o_, up=.7)],
    messages=[P("M36 8H92L102 18V54L92 64H36L26 54V18Z", r_, [("M36 8H92L102 18L26 54V18Z", 1.07), ("M102 18V54L92 64H70Z", .84)]),
              P("M16 34H74L84 44V80L74 90H42L24 105V90H16L6 80V44Z", c_, [("M16 34H74L84 44L6 80V44Z", 1.04), ("M84 44V80L74 90H42L30 69Z", .91), ("M42 90L24 105V90Z", .78)]), dot(27, 62), dot(45, 62), dot(63, 62)],
    mail=[P("M6 24H102V90H6Z", p_), P("M6 24L58 60L6 90Z", c_, [("M6 24L58 60L6 57Z", 1.0)], up=.5), P("M102 24L50 60L102 90Z", c_, [("M102 24L50 60L102 90Z", .93)], up=.5), P("M6 90L48 54Q54 50 60 54L102 90Z", c_, [("M54 51L102 90H54Z", .95)], up=.8),
          P("M6 24H102L60 63Q54 68 48 63Z", o_, [("M6 24H54V66Z", 1.1), ("M54 24H102L54 67Z", .92)]), P(poly(54, 61, 11, 10), r_, wedges(54, 61, 11, 5, 0, 1.12, .9), up=.8)],
    camera=[P("M34 30L41 14H67L74 30Z", b_, [("M54 14H67L74 30H54Z", .8)]), P("M14 26H94L104 36V84L94 94H14L4 84V36Z", o_, [("M14 26H94L104 36H4Z", 1.16), ("M4 72H104V84L94 94H14L4 84Z", .84), ("M104 36V72H84Z", .92)]), P("M80 33H94V43H80Z", r_, up=.4),
            P(poly(54, 60, 27, 12, 15), c_, wedges(54, 60, 27, 6, 15, 1.04, .88)), P(poly(54, 60, 16, 12, 15), b_, wedges(54, 60, 16, 6, 15, 1.3, .9), up=-.8), P(poly(49, 55, 4.5, 6), c_, up=.2)],
    photos=[P(put("M22 16H92V96H22Z", 11), o_, [(put("M22 16H92L22 96Z", 11), 1.08)]), P("M10 16H84V98H10Z", c_, [("M10 98L84 82V98Z", .94)]), P("M18 24H76V78H18Z", r_, [("M18 24H76L18 58Z", 1.14)], up=-.5, lit=1), P(poly(61, 38, 7.5, 10), c_, up=.4),
            P("M18 78V66L36 44L56 68L64 78Z", b_, [("M36 44L56 68L64 78H40Z", 1.4)], up=.6), P("M42 78L62 56L76 70V78Z", o_, [("M62 56L76 70V78H66Z", .82)], up=.8)],
    maps=[P("M4 40L34 28V92L4 104Z", c_), P("M34 28L70 40V104L34 92Z", c_, [("M34 28L70 40V104L34 92Z", .84)], up=.3), P("M70 40L104 28V92L70 104Z", c_, up=.3), P("M4 74L34 60V70L4 84Z", o_, up=.2), P("M34 60L70 78V88L34 70Z", o_, [("M34 60L70 78V88L34 70Z", .84)], up=.2), P("M70 78L104 58V68L70 88Z", o_, up=.2),
          P("M54 2L76 14L79 34L54 74L29 34L32 14Z", r_, [("M54 2L32 14L29 34L54 34Z", 1.14), ("M54 2L76 14L79 34H54Z", 1.0), ("M54 34H79L54 74Z", .78), ("M29 34H54V74Z", .94)], up=1.5), P(poly(54, 28, 9.5, 8, 22.5), c_, up=.5)],
    calendar=[P("M10 18H98V80L78 100H10Z", c_, [("M10 86L98 66V80L78 100H10Z", .96)]), P("M98 80L78 100L76 78Z", p_, [("M98 80L78 100L76 78Z", .86)], up=.8), P("M10 18H98V40H10Z", r_, [("M10 18H98L10 40Z", 1.1)], up=.5),
              P("M28 8H38V28H28Z", b_, up=.7), P("M70 8H80V28H70Z", b_, up=.7)] + [P(f"M{x} {y}h11v11h-11Z", r_ if (x, y) == (50, 68) else o_, up=.35) for y in (49, 68) for x in (20, 35, 50, 65, 80) if (x, y) not in ((80, 68), (65, 68))],
    clock=[P(poly(54, 54, 50, 12, 15), o_, wedges(54, 54, 50, 6, 15, 1.12, .88)), P(poly(54, 54, 37, 12, 15), c_, wedges(54, 54, 37, 6, 15, 1.03, .94), up=-1), P("M50 26H58V58H50Z", b_, up=.7), P("M50 51L56 50L76 63L72 70Z", b_, up=.7), dot(54, 55, 6.5, r_)]
          + [P(f"M{x-2.5} {y-2.5}h5v5h-5Z", o_, up=.3) for x, y in ((54, 22), (86, 54), (54, 86), (22, 54))],
    music=[P("M36 22L94 6V26L36 42Z", r_, [("M36 22L94 6L36 42Z", 1.12)]), P("M36 30H46V82H36Z", r_, [("M41 38H46V82H41Z", .8)], up=.4), P("M84 20H94V72H84Z", r_, [("M89 24H94V72H89Z", .8)], up=.4),
           P(poly(28, 84, 19, 8, 10), c_, wedges(28, 84, 19, 4, 10, 1.03, .85)), P(poly(76, 74, 19, 8, 10), c_, wedges(76, 74, 19, 4, 10, 1.03, .85))],
    weather=[P(star(68, 38, 36, 27, 12), o_, wedges(68, 38, 36, 12, 0, 1.12, .86, 27), lit=.6), P(poly(68, 38, 22, 12, 15), r_, wedges(68, 38, 22, 6, 15, 1.12, .92), up=.6), P("M22 100L6 88V74L16 63L28 61L36 48L50 43L64 49L71 62L88 64L100 75V90L88 100Z", c_, ribs=("h", 9.5, .15))],
    files=[P("M8 20L14 12H42L52 24H94L100 30V70H8Z", o_, [("M8 20L14 12H42L52 24H94L100 30H8Z", .86)]), P("M18 30H88V70H18Z", c_, up=.5), P("M23 36H94V80H23Z", p_, [("M23 36H94L23 60Z", 1.06)], up=.4), P("M4 46H104L97 98H11Z", o_, [("M4 46H104L7 72Z", 1.16), ("M99 84L97 98H11L9 84Z", .88)]), P("M40 62H68V72H40Z", c_, up=.4)],
    settings=[P(cog(54, 54, 50, 37, 8, .46, .62), o_, wedges(54, 54, 54, 8, 11.25, 1.13, .86)), P(poly(54, 54, 28, 8, 22.5), c_, wedges(54, 54, 28, 4, 22.5, 1.03, .88)), P(poly(54, 54, 12, 8, 22.5), r_, up=-.8)],
    store=[P("M14 44H94V100H14Z", c_, [("M14 84L94 74V100H14Z", .95)]), P("M58 60H82V100H58Z", b_, [("M70 60H82V100H70Z", 1.35)], up=-.5), P("M22 60H48V82H22Z", r_, [("M22 60H48L22 82Z", 1.15)], up=-.5, lit=1)]
          + [P(f"M{x0} 10H{x0 + 15.6:.1f}L{x1 + 20:.1f} 42L{x1 + 10:.1f} 56L{x1} 42Z", k, [(f"M{x0 + 7.8:.1f} 10H{x0 + 15.6:.1f}L{x1 + 20:.1f} 42L{x1 + 10:.1f} 56Z", .86)], up=.7) for i, k in enumerate((r_, c_, r_, c_, r_)) for x0, x1 in [(round(15 + 15.6 * i, 1), 4 + 20 * i)]],
    notes=[P("M12 8H72L94 30V100H12Z", c_, [("M12 100L94 78V100Z", .95)]), P("M72 8V30H94Z", o_, [("M72 8V30H94Z", .92)], up=.8), bar(24, 36, 40), bar(24, 52, 34), bar(24, 68, 24)] + turned([P("M46 18H62V74H46Z", r_, [("M54 18H62V74H54Z", .8)]), P("M46 74H62L54 92Z", p_, [("M54 74H62L54 92Z", .86)], up=.3), P("M46 10H62V20H46Z", b_, up=.3)], 40, .92, (22, 18)),
    games=[P("M28 26H80L94 34L106 74L98 90H86L72 72H36L22 90H10L2 74L14 34Z", o_, [("M28 26H80L94 34H14Z", 1.18), ("M14 34L2 74L10 90H22L36 72Z", .92), ("M94 34L106 74L98 90H86L72 72Z", .82)]),
           P("M27 40H37V48H45V58H37V66H27V58H19V48H27Z", c_, up=.7), dot(80, 44, 6.5, r_), dot(70, 57, 6.5, c_), dot(88, 59, 6.5, b_)],
    health=[P("M54 28L70 12H88L104 28V48L54 100L4 48V28L20 12H38Z", r_, [("M54 28L38 12H20L4 28L32 40Z", 1.18), ("M4 28L32 40L54 100L4 48Z", .95), ("M54 28L32 40L54 100Z", 1.05), ("M54 28L70 12H88L104 28L76 40Z", 1.08), ("M104 28L76 40L54 100L104 48Z", .74), ("M54 28L76 40L54 100Z", .88)]),
            P("M12 46H34L44 28L58 68L68 46H96V55H74L58 88L43 50L39 55H12Z", c_, up=.7)],
    shopping=[P("M34 42V20L44 8H64L74 20V42H66V24L60 16H48L42 24V42Z", b_, up=.6), P("M24 34L38 22L48 34L60 20L70 34L84 24V48H24Z", r_, [("M38 22L48 34V48H30Z", .84), ("M60 20L70 34V48H54Z", .86)], up=.5), P("M12 38H96L102 102H6Z", c_, [("M78 38H96L102 102H82Z", .82), ("M12 38H78L82 102H6L44 60Z", 1.0), ("M6 102L44 74L82 102Z", .93)]), P(poly(44, 66, 11, 8, 22.5), o_, wedges(44, 66, 11, 4, 22.5, 1.12, .88), up=.5)],
    browser=[P("M2 72L14 60L92 32L106 34L104 44L92 52L16 80L4 80Z", b_, up=.4), P(poly(54, 54, 40, 16, 11.25), c_, ribs=("h", 10, .15)), P("M20 58L6 72L10 75L98 43L102 38L86 40L96 34L106 34L104 44L92 52L16 80L4 80L2 72L14 60Z", r_, [("M54 58L104 40L92 52L54 68Z", .84)], up=1)])
_noise = {}


def paper(px):
    """Fibers: a slow cloud and fine threads, the same for every sheet."""
    if px not in _noise:
        g = np.random.default_rng(7); n = g.normal(size=(px, px)).astype(np.float32); s = sum(np.roll(n, (i, i // 3), (0, 1)) for i in range(-6, 7)) / 3.6 + sum(np.roll(n, (-i // 2, i), (0, 1)) for i in range(-5, 6)) / 3.3
        _noise[px] = np.clip(1 + .011 * s + .008 * n, .93, 1.07)[..., None]
    return _noise[px]


def folded(job, px, dark):
    k = px / 108; y, x = np.mgrid[0:px, 0:px].astype(np.float32) / k; hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    def mask(d):
        return np.asarray(Drawings({"format": 1, "colors": {}, "jobs": {job: {"layers": [{"group": [{"path": d, "fill": "#FFFFFF"}], "size": .95}]}}, "looks": {"x": {}}}).icon(job, "x", px), np.float32)[..., 3] / 255
    def soft(a, r):
        s = r * k; n = int(3 * s) + 1; w = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); w = (w / w.sum()).astype(np.float32)
        for ax in (0, 1):
            q = np.pad(a, [(n, n) if i == ax else (0, 0) for i in (0, 1)]); a = sum(v * np.take(q, np.arange(i, i + px), ax) for i, v in enumerate(w))
        return a.astype(np.float32)
    go = lambda a, dx, dy: np.roll(a, (round(dy * k), round(dx * k)), (0, 1)); rgb, al = np.zeros((px, px, 3), np.float32), np.zeros((px, px), np.float32)
    glow = np.exp(-(((x - 52) / 40) ** 2 + ((y - 58) / 40) ** 2))
    for d, c, folds, ribs, up, lit in PAPER[job]:
        m = mask(d); t = np.ones((px, px), np.float32)
        for q, v in folds:
            t *= 1 + (v - 1) * mask(q)
        if ribs:
            u = ((y if ribs[0] == "h" else x) / ribs[1]) % 1; t *= 1.03 - ribs[2] * np.where(u < .82, u / .82, (1 - u) / .18)
        e = np.clip(m - go(m, 1, 1), 0, 1); s = np.clip(m - go(m, -1, -1), 0, 1)                                                       # the cut edge: light above, dark below
        t = t * (1.03 - .0009 * (x + y - 60)); col = hexa(c) * t[..., None]
        if dark:
            inner = np.clip(.18 + 1.05 * glow, 0, 1)[..., None]; warm = hexa("#D8762E") * (1 - inner) + hexa("#FFEBB8" if c in (c_, p_) else "#FF9A45" if c == r_ else "#F0AE68") * inner
            col = col * (.50 + .12 * (c in (o_, b_))) * (1 - lit) + warm * np.clip(t, .6, 1.15)[..., None] ** (.9) * lit
            if c == b_: col = hexa("#4A2B18") * t[..., None]
        col = col * paper(px); col = col + (1 - col) * (e * (.55 if not dark else .35))[..., None]; col = col * (1 - (.22 * s))[..., None]
        if up > 0:
            sh = np.clip(soft(go(m, 1.1 * up, 1.9 * up), 1.5 * up) * (1 - m), 0, 1) * (.36 if not dark else .30); rgb *= (1 - sh * (al > 0))[..., None]
        else:                                                                                                                            # a window: what is round it throws its shadow in
            sh = np.clip(1 - go(m, -1.6 * up * .7, 2.2 * -up), 0, 1); col = col * (1 - .34 * soft(sh, 1.2) * m)[..., None]
        rgb = rgb * (1 - m[..., None]) + np.clip(col, 0, 1) * m[..., None]; al = al + m * (1 - al)
    low = soft(go(al, .8, 2.4), 2.0) * .30 * (1 - al); a = al + low; tone = hexa("#2A1708")
    out = np.where(a[..., None] > 0, (rgb + low[..., None] * tone) / np.maximum(a[..., None], 1e-4), 0)                                 # rgb is already weighed with its cover
    return Image.fromarray(np.uint8(np.clip(np.dstack([out, a]), 0, 1) * 255 + .5))


STYLE = dict(name="Folded", halo=.6, has=tuple(PAPER), draw=folded)
