"""Sun and moon laid in wood: every piece its own veneer with its own grain, the shade scorched in hot sand, a thin dark joint between them. By day a sun of light woods, by night the moon in the same place and light in the windows. The way of the icons Inlaid Wood, and the same woods. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *
from render import SCENE
from PIL import ImageDraw

#            light      ground     late wood  pores  rings  how much, figure
WOODS = dict(m=("#F8E6BF", "#EBCF9A", "#CDA05F", .10, 9.0, .55, ""), h=("#FFF6DF", "#F4E6C4", "#DCC290", .04, 11.0, .35, ""), o=("#E9B36A", "#D0914A", "#9C5F2B", .55, 6.0, .85, ""), c=("#D0673F", "#B04A2E", "#7E2C1F", .16, 8.0, .75, ""),
             w=("#8F6040", "#6E452B", "#40261A", .45, 7.0, .90, ""), e=("#4A3630", "#2C1F1C", "#150D0C", .35, 5.0, .70, ""), p=("#EDBE9A", "#D69C77", "#A86F50", .06, 10.0, .40, ""), l=("#D9BC74", "#AD8A45", "#54391C", .08, 5.2, .95, ""), k=("#7D6A55", "#584637", "#2E231B", .60, 5.5, .80, ""),
             g=("#7FAE74", "#568A5A", "#315C40", .20, 8.0, .75, ""), b=("#5E9CBC", "#37759C", "#1D4B6E", .20, 8.0, .75, ""), s=("#C9D3CF", "#A3B1B0", "#74868A", .06, 10.0, .45, "curl"), a=("#8CC4D2", "#4A93B0", "#1F5877", .05, 12.0, .35, "curl"),
             q=("#FBE3AE", "#E2B66E", "#A8702F", .05, 11.0, .40, "curl"), G=("#97B96C", "#5B8A49", "#26492F", .05, 7.0, .8, "burl"), u=("#D79A5B", "#A8683A", "#5A3019", .05, 7.0, .8, "burl"))


def smooth(pts, closed=True, n=12):
    p = [np.array(v, float) for v in pts]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)); out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(p[-1])]


disc = lambda x, y, r, q=None, n=160: [(x + r * math.cos(t), y + (q or r) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
spot = lambda x, y, r, a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))


def soft(x, y, wide, high, seed):
    """Smooth noise, 0 to 1; wide along the grain and high across it."""
    r = np.random.default_rng(seed).random((64, 64)).astype(F); u, v = x / wide + 31.3, y / high + 17.7; i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv); i0, i1, j0, j1 = i & 63, (i + 1) & 63, j & 63, (j + 1) & 63
    return (r[j0, i0] * (1 - fu) + r[j0, i1] * fu) * (1 - fv) + (r[j1, i0] * (1 - fu) + r[j1, i1] * fu) * fv


def timber(x, y, wood, seed, calm=1.0):
    """This wood at these places, x along the grain, as linear light."""
    pale, ground, late, pores, wide, much, figure = WOODS[wood]; r = np.random.default_rng(seed); n = lambda q, a, b: soft(x, y, 162 / a, 162 / b, seed + q); fine_ = n(3, 6, 95) - .5
    if figure == "burl":
        wx, wy = (x + 9 * (n(7, 14, 14) - .5)) / 11, (y + 9 * (n(8, 14, 14) - .5)) / 11; near = np.full(x.shape, 99, F); t = r.random((3, 64, 64)).astype(F); i, j = np.floor(wx).astype(np.int32), np.floor(wy).astype(np.int32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): p, q = (i + a) & 63, (j + b) & 63; near = np.minimum(near, 11 * np.hypot(wx - i - a - .8 * t[0, q, p], wy - j - b - .8 * t[1, q, p]) * (.8 + .7 * t[2, q, p]))
        z = near / 2.1 + 1.6 * (n(9, 9, 9) - .5); z = z - np.floor(z); ring = np.clip(z ** 1.8 * np.clip((1 - z) / .16, 0, 1), 0, 1) * .8; ring = np.maximum(ring, np.clip(1.25 - near / 1.5, 0, 1)); tone = .75 * (n(4, 8, 8) - .5)
    else:
        c, l = r.uniform(-26, 26), r.uniform(-60, 60); arch = np.hypot(y - c, (x - l) * .16 + 5); q = (arch + 13 * (n(1, 2.2, 5) - .5) + 5 * (n(2, 1.3, 14) - .5) + 1.1 * fine_) / wide; z = q - np.floor(q); ring = np.clip(z ** 2.4 * np.clip((1 - z) / .10, 0, 1), 0, 1); tone = r.uniform(-.10, .10) + .55 * (n(4, 2, 4) - .5)
    dash = np.clip((n(5, 34, 230) - .69) * 7, 0, 1) * (.35 + .65 * ring); silk = n(6, 12, 3) - .5
    if figure == "curl": tone = tone + .42 * np.sin(x / 1.02 + 7 * (n(7, 16, 9) - .5)) * (.35 + n(8, 5, 5))
    hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F); a = hx(ground) + (hx(pale) - hx(ground)) * np.clip(.38 + calm * (1.2 * tone - .9 * ring + .45 * silk + .5 * fine_), 0, 1)[..., None]; a = a + (hx(late) - a) * (calm * np.clip(ring * much - .30 * np.minimum(tone, 0), 0, 1))[..., None]; a = a + (hx(late) * .72 - a) * (calm * np.clip(dash * pores * 1.3, 0, 1))[..., None]
    return np.clip(a, 0, 1) ** 2.2


class Panel:
    def __init__(s, name, over, night):
        w, h = SCENE[name]; s.x, s.y = grid(w, h, over=over); s.k = min(w, h) * over / 360; s.h, s.w = s.x.shape; s.night = night; s.c = np.zeros((s.h, s.w, 3), F); s.front = np.zeros((s.h, s.w), F); s.depth = s.front.copy(); s.n = 0

    def mask(s, ring, box):
        x0, y0, x1, y1 = box; q = 3; im = Image.new("L", ((x1 - x0) * q, (y1 - y0) * q)); ImageDraw.Draw(im).polygon([((u * s.k + s.w / 2 - x0) * q, (v * s.k + s.h / 2 - y0) * q) for u, v in ring], fill=255); return np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), F) / 255

    def put(s, ring, wood, way=0, burn=90, much=.8, tone=1.0, dark=None, zoom=1.0, calm=1.0, clip=None, front=False, depth=0.0, span=None, joint=1.0, rim=1.0, shade=None):
        """A piece. burn: toward which side it is scorched; span: from where to where, in units along that way. tone: how light by day, dark: by night, a number or a color."""
        s.n += 1; p = np.array(ring) * s.k + [s.w / 2, s.h / 2]; e = 3; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - e, 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + e, [s.w, s.h])
        if x1 - x0 < 2 or y1 - y0 < 2: return
        box = (x0, y0, x1, y1); at = (slice(y0, y1), slice(x0, x1)); m = s.mask(ring, box)
        for q in clip or (): m = m * s.mask(q, box)
        if m.max() < .02: return
        x, y = s.x[at], s.y[at]; (a0, b0), (a1, b1) = np.min(ring, 0), np.max(ring, 0); cx, cy = (a0 + a1) / 2, (b0 + b1) / 2; t = math.radians(way); u, v = (x - cx) / zoom, (y - cy) / zoom
        c = timber(u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t), wood, 100 + 13 * s.n, calm(x, y) if callable(calm) else calm); lift = 1 if shade is None else shade(x, y)[..., None]
        if burn is not None:
            deep = np.zeros(x.shape, F); inner = np.clip(blur(m, 2.2 * s.k) * 2 - 1, 0, 1)
            for q in burn if isinstance(burn, tuple) else (burn,):
                bx, by = math.cos(math.radians(q)), math.sin(math.radians(q)); lo, hi = span or (cx * bx + cy * by - (abs(bx) * (a1 - a0) + abs(by) * (b1 - b0)) / 2, cx * bx + cy * by + (abs(bx) * (a1 - a0) + abs(by) * (b1 - b0)) / 2); g = np.clip((x * bx + y * by - lo) / (hi - lo + 1e-6), 0, 1)
                deep = np.maximum(deep, np.clip((g - .30) / .70, 0, 1) ** 1.6 * .62 + rim * (1 - inner) * np.clip(g * 1.5 - .15, 0, 1) * .30)
            c = c * (1 - np.clip(deep * much, 0, .85)[..., None] * np.array([.86, .93, .96], F))
        if s.night:
            d = .20 if dark is None else dark
            c = c * lin(d) * 1.6 if isinstance(d, str) else c * d * np.array([.66, .84, 1.24], F)
        else: c = c * tone
        c = c * lift
        edge = np.clip(1 - np.abs(blur(m, max(1, .22 * s.k)) - .5) * 2.6, 0, 1) * joint * .72; keep_ = np.maximum(m, 0)[..., None]; s.c[at] = s.c[at] * (1 - keep_) + c * keep_; s.c[at] = s.c[at] * (1 - edge[..., None]) + lin("#0D0908") * edge[..., None]
        if front: s.front[at] = np.maximum(s.front[at], m)
        s.depth[at] = s.depth[at] * (1 - m) + depth * m


def paint(name, i, over):
    night = i == 3; g = Panel(name, over, night); tall = name == "tall"; H, W = (390, 180) if tall else (180, 283)
    mx, my, R = (26, -86, 76) if tall else (-62, 7, 72); hz, su = (0, 1.0) if tall else (66, 1.58); P = lambda u, v: (u * su, hz + v * (1.0 if tall else .74 if v < 0 else .36)); far = 900; M = lambda pts: [(mx + u * R / 76, my + v * R / 76) for u, v in pts]
    # ---- The sky: wedges of blue maple round the light, close to each other; the curl fades toward the clock, and it grows lighter toward the land
    foot = -H + 2 * H * .262; low = lambda y: np.clip((y - foot) / (hz - foot), 0, 1); n = 30; edge = foot if tall else foot - 4
    sky = dict(calm=lambda x, y: .06 + .49 * np.clip((y - edge) / 60, 0, 1), shade=lambda x, y: 1 + (1.3 if not night else .45) * low(y) ** .8)
    for q in range(n):
        a0, a1 = (q - .5) * 360 / n + 4, (q + .5) * 360 / n + 4.05; g.put([(mx, my), spot(mx, my, far, a0), spot(mx, my, far, a1)], "a", (a0 + a1) / 2, None, tone=(.425, .46)[q % 2], dark=(.170, .190)[q % 2], zoom=1.7, joint=.38, **sky)
    if night:
        # ---- The moon: maple within a string of holly, its seas laid in two tones of harewood, and rays about it
        for q in range(48):
            a = q * 7.5 + 3.75; big = q % 2 == 0; o = R + (19 if big else 11); g.put([spot(mx, my, R - 2, a - 3.75), spot(mx, my, o, a), spot(mx, my, R - 2, a + 3.75)], "sl"[q % 2] if big else "l", a, (a,), .5, dark=.42 if big else .34, front=True, depth=.2, joint=.7)
        g.put(disc(mx, my, R + 3.4), "w", 0, None, dark=.3, front=True, depth=.25); g.put(disc(mx, my, R + 1.2), "h", 0, None, dark="#C9BE9C", front=True, depth=.25); moon = disc(mx, my, R - .6); g.put(moon, "m", -24, (60,), .55, dark="#D6CBAE", zoom=1.25, calm=.8, front=True, depth=.25, joint=.7)
        for a in range(0, 360, 30): g.put(M([spot(2, 47, 5, a - 40), spot(2, 47, (30, 17, 23)[a // 30 % 3], a + 6), spot(2, 47, 5, a + 40)]), "h", a, None, dark="#E4DAC0", front=True, depth=.25, joint=.25, clip=[moon])
        for pts, dk, a in SEAS: g.put(smooth(M(pts)), "s", a, (60,), .45, dark=dk, zoom=1.3, calm=.8, front=True, depth=.25, joint=.5, clip=[moon])
        for u, v, q in ((2, 47, 5.2), (-6, -62, 3), (34, 34, 4), (-24, 57, 3.4), (22, 60, 2.6), (62, 24, 2.8), (-13, -4, 2.8)): g.put(disc(*M([(u, v)])[0], q * 1.3, n=40), "h", 0, None, dark="#E0D6BC", front=True, depth=.25, joint=.5, clip=[moon]); g.put(disc(*M([(u, v)])[0], q * .85, n=40), "l", 30, (60,), .5, dark="#A89A74", front=True, depth=.25, joint=.4, clip=[moon])
        for u, v, q in ((-134, -166, 7), (-84, -150, 4.5), (-160, -126, 5), (-158, -80, 4), (128, -166, 6), (164, -160, 4)) if tall else ((-236, -60, 7), (-196, -20, 4.5), (-168, -70, 4), (58, -62, 6), (96, -14, 4.5), (150, -58, 5), (190, -34, 7), (262, -58, 4.5), (150, 14, 4)):
            for a in range(0, 360, 90):
                for t in (-1, 1): g.put([(u, v), spot(u, v, q, a), spot(u, v, q * .36, a + 45 * t)], "h" if t > 0 else "l", a, None, dark="#CFC6A8" if t > 0 else "#8E845E", joint=.5, depth=.05)
    else:
        # ---- The sun: rays of maple and oak, a rim of oak, and a rosette of light woods, every wedge with the grain toward the middle
        for q in range(48):
            a = q * 7.5 + 3.75; big = q % 2 == 0; o = R + (19 if big else 11); g.put([spot(mx, my, R - 2, a - 3.75), spot(mx, my, o, a), spot(mx, my, R - 2, a + 3.75)], "m" if big else "o", a, (a + 180,), .4, tone=.95, front=True, depth=.2, joint=.6)
        g.put(disc(mx, my, R + 3.4), "o", 0, (60,), .4, tone=.9, front=True, depth=.25); g.put(disc(mx, my, R - .6), "h", 0, None, front=True, depth=.25, joint=.7)
        for q in range(32): a0, a1 = q * 11.25, (q + 1) * 11.25 + .1; g.put([spot(mx, my, 34 * R / 76, a0), spot(mx, my, R - 3, a0), spot(mx, my, R - 3, (a0 + a1) / 2), spot(mx, my, R - 3, a1), spot(mx, my, 34 * R / 76, a1)], "mq"[q % 2], (a0 + a1) / 2, None, tone=(1.0, .96)[q % 2], calm=.7, front=True, depth=.25, joint=.4)
        for q in range(16): a = q * 22.5; g.put([spot(mx, my, 33 * R / 76, a - 11.25), spot(mx, my, (62 if q % 2 == 0 else 50) * R / 76, a), spot(mx, my, 33 * R / 76, a + 11.25)], "o" if q % 2 == 0 else "p", a, (a + 180,), .45, tone=1.0, calm=.6, front=True, depth=.25, joint=.5)
        g.put(disc(mx, my, 36 * R / 76), "o", 0, (60,), .4, tone=.85, front=True, depth=.25); g.put(disc(mx, my, 33.4 * R / 76), "h", 0, None, front=True, depth=.25, joint=.6); g.put(disc(mx, my, 31.6 * R / 76), "q", -24, (60,), .35, tone=1.08, zoom=1.2, calm=.7, front=True, depth=.25, joint=.6)
    # ---- Clouds of harewood
    for u, v, q in ((-84, -104, .95), (128, -132, .72)) if tall else ((-160, 10, 1.0), (70, -14, 1.0), (206, 14, .9)):
        c = lambda pts: smooth([(u + a * q, v + b * q) for a, b in pts]); g.put(c([(-58, 4), (-40, -5), (-24, -7), (-10, -18), (10, -17), (22, -8), (40, -9), (58, 3), (30, 8), (-30, 9)]), "s", 0, 90, .6, tone=.95, dark=.42, front=True, depth=.3); g.put(c([(-26, -4), (-10, -14), (8, -13), (16, -5), (-4, -1)]), "h", -10, 90, .4, tone=.98, dark=.45, front=True, depth=.3, joint=.6); g.put(c([(20, 0), (38, -5), (50, 2), (32, 5)]), "h", 0, 90, .4, tone=.95, dark=.42, front=True, depth=.3, joint=.6)
    # ---- Mountains, every slope a piece: by day pale blue
    for u, v, wl, wr, foot in ((-172, -66, 60, 62, 20), (-34, -40, 48, 54, 20), (172, -72, 70, 60, 20), (-108, -84, 62, 66, 24), (92, -58, 58, 62, 24)):
        t, a, b, m = P(u, v), P(u - wl, foot), P(u + wr, foot), P(u + 9, foot); k1, k2 = P(u - 5, v + 30), P(u + 13, v + 42); s_ = lambda a, b, q: (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q); up = True
        g.put([t, k1, m, a], "s", -52, 90, .5, tone=.74, dark=.25, calm=.5, front=up, depth=.4); g.put([t, b, m, k1], "a" if not night else "k", 48, 90, .5, tone=.92, dark=.22, calm=.4, front=up, depth=.4)
        g.put([t, s_(t, a, .30), s_(t, a, .36), s_(k1, a, .10), s_(t, k1, .92)], "h", -52, 90, .4, tone=1.0, dark=.50, calm=.6, front=up, depth=.4, joint=.6); g.put([t, s_(t, k1, .92), s_(t, b, .22), s_(t, b, .28)], "s", 48, 90, .4, tone=.92, dark=.36, calm=.6, front=up, depth=.4, joint=.6)
    # ---- The land: four large quiet pieces, only their grain is drawn
    def hill(top, wood, way, tone, dark, deep, depth, front=False):
        c = smooth([P(*q) for q in top], False, 26); lo, hi = min(q[1] for q in c), max(q[1] for q in c); g.put(c + [(W + 9, H + 9), (-W - 9, H + 9)], wood, way, 90, .8, tone=tone, dark=dark, zoom=1.7, span=(lo, lo + deep * (1 if tall else .4) + (hi - lo) * .5), depth=depth, calm=.34, front=front)
    hill([(-200, -26), (-130, -20), (-60, -9), (10, -4), (80, -9), (140, -19), (200, -24)], "g", 3, .73, .22, 150, .5, True)
    # ---- A village and trees, up beside the light where no icon stands
    q_ = 1.0 if tall else 1.05
    def fir(u, v, z):
        x, y = P(u, v); z *= q_; g.put([(x - 1.2 * z, y - 5 * z), (x + 1.2 * z, y - 5 * z), (x + 1.2 * z, y), (x - 1.2 * z, y)], "w", 90, None, dark=.3, front=True, depth=.6)
        for w_, a, b in ((8.5, -17, -4), (7, -24, -12), (5, -31, -20)): g.put([(x, y + a * z), (x, y + b * z), (x - w_ * z, y + b * z)], "g", 60, None, tone=.80, dark=.28, front=True, depth=.6, joint=.7); g.put([(x, y + a * z), (x + w_ * z, y + b * z), (x, y + b * z)], "g", -60, None, tone=.46, dark=.20, front=True, depth=.6, joint=.7)
    def house(u, v, z, wall, roof):
        x, y = P(u, v); z *= q_; p = lambda *a: [(x + b * z, y + c * z) for b, c in a]; f = dict(front=True, depth=.6)
        g.put(p((-9, 0), (-9, -11), (0, -20), (9, -11), (9, 0)), wall, 90, 90, .6, tone=.98, dark=.36, **f); g.put(p((9, 0), (9, -11), (30, -11), (30, 0)), "o", 0, 90, .6, tone=.8, dark=.30, **f); g.put(p((-1, -22), (20, -22), (33, -9), (11, -9)), roof, 50, 90, .6, tone=1.0, dark=.34, **f); g.put(p((-1, -22), (1.6, -22), (-9.6, -9), (-12.4, -9)), "w", -50, None, tone=.9, dark=.3, **f); g.put(p((20, -27), (24.4, -27), (24.4, -18), (20, -18)), "k", 90, None, dark=.3, **f)
        for a, b in ((-2.6, -9), (14, -7.5), (22, -7.5)): g.put(p((a, b), (a + 5, b), (a + 5, b + 5), (a, b + 5)), "o" if night else "e", 90, None, dark="#FFC85E", joint=.7, **f)
    fir(-168, -19, 1.0); fir(-154, -18, .8); house(-136, -15, .86, "p", "w"); house(-96, -8, 1.0, "m", "c"); fir(-58, -4, .9); fir(108, -9, .8)
    tx, ty = P(144, -12); z = .56 if tall else .60; p = lambda pts: [(tx + a * z, ty + b * z) for a, b in pts]; f = dict(front=True, depth=.6)
    g.put(p(smooth([(-16, 6), (-8, -30), (-10, -78), (-6, -120), (4, -120), (6, -84), (10, -40), (20, 6)])), "w", 86, (0,), .7, tone=1.1, dark=.24, **f); g.put(p([(2, -72), (30, -98), (34, -94), (7, -58)]), "w", -44, None, tone=1.1, dark=.24, **f); g.put(p([(-8, -66), (-34, -92), (-31, -97), (-6, -78)]), "w", 44, None, tone=1.1, dark=.24, **f)
    pad = lambda x, y, w_, h_: smooth([(x - w_, y + h_ * .1), (x - w_ * .86, y - h_ * .62), (x - w_ * .42, y - h_ * .74), (x - w_ * .05, y - h_ * 1.12), (x + w_ * .42, y - h_ * .82), (x + w_ * .84, y - h_ * .58), (x + w_, y + h_ * .08), (x + w_ * .5, y + h_ * .34), (x - w_ * .5, y + h_ * .34)])
    for a, b, w_, h_, wood, tn in ((-30, -102, 34, 22, "G", .72), (36, -104, 30, 20, "g", .84), (-4, -128, 42, 27, "G", .86), (20, -154, 30, 20, "g", .95), (-18, -168, 26, 18, "G", 1.0)): g.put(p(pad(a, b, w_, h_)), wood, 0, 90, 1.1, tone=tn, dark=.32, zoom=.7, calm=.7, **f)
    hill([(-200, 74), (-110, 82), (-10, 78), (90, 70), (200, 80)], "l", -4, .49, .21, 150, .7)
    hill([(-200, 168), (-100, 160), (10, 163), (110, 172), (200, 164)], "o", 3, .455, .20, 150, .8)
    hill([(-200, 248), (-90, 256), (20, 252), (120, 244), (200, 250)], "u", -3, .68, .20, 170, .95)
    return np.clip(fine(g.c, .004), 0, 1), g.front, np.clip(g.depth, 0, 1)


SEAS = (([(-60, 2), (-55, -22), (-42, -36), (-34, -52), (-14, -57), (2, -46), (5, -33), (-6, -22), (-20, -20), (-27, -8), (-20, 6), (-6, 12), (-10, 25), (-26, 27), (-36, 40), (-49, 34), (-52, 18)], "#BDB59C", -40), ([(-36, -34), (-24, -48), (-8, -46), (-4, -35), (-14, -25), (-29, -23)], "#9A9482", 20), ([(-54, 0), (-46, -14), (-36, -8), (-34, 8), (-44, 17), (-52, 12)], "#9A9482", 70),
        ([(9, -43), (24, -47), (33, -36), (31, -24), (44, -20), (56, -6), (57, 9), (48, 16), (40, 8), (38, -4), (26, -2), (15, 5), (6, -4), (10, -17), (4, -28)], "#9A9482", 30), ([(12, -37), (24, -40), (29, -31), (22, -22), (12, -24)], "#BDB59C", -20), ([(30, -16), (42, -14), (50, -3), (46, 5), (36, -9)], "#BDB59C", 40), ([(47, -36), (55, -37), (60, -29), (55, -23), (48, -26)], "#BDB59C", 0))


if __name__ == "__main__":
    both(__file__, {"name": "Inlaid Sky", "about": "Sun by day and moon by night over quiet hills, laid in maple, oak, olive and burl.", "added": "2026-12-28", "tags": ["wood", "inlay", "marquetry", "sun", "moon", "hills", "village", "handmade", "day and night"]}, paint, {"tall": .2427, "wide": .2421})
