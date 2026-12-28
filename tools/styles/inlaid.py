"""Inlaid Wood: true wooden things and pictures laid in wood. Thin pieces of different woods lie flush in each other, on a real board whose lower edge one sees. Color comes only from the wood, and the wood paints: curly maple is water, burl is a tree, a knot is an eye, and the shade is scorched in hot sand.
  V(shape, wood, grain, burn, much)   a piece: which way its grain runs (degrees, 0 is across), and toward which side it is scorched (degrees, 90 is down; several for a round thing; None is not at all)
  fan(x, y, r, n, woods, ...)   wedges round a point, each with the grain toward it
  X(shape)                      sawn out"""
from quiet import *

V = lambda d, w, way=0, burn=60, much=1.0: ("v", d, w, way, burn, much)
X = lambda d: ("x", d)
#            light      ground     late wood  pores  how wide the rings are, how much they show, figure
WOODS = dict(m=("#F8E6BF", "#EBCF9A", "#CDA05F", .10, 9.0, .55, ""),       # maple
             h=("#FFF6DF", "#F4E6C4", "#DCC290", .04, 11.0, .35, ""),      # holly
             o=("#E9B36A", "#D0914A", "#9C5F2B", .55, 6.0, .85, ""),       # oak
             c=("#D0673F", "#B04A2E", "#7E2C1F", .16, 8.0, .75, ""),       # cherry
             w=("#8F6040", "#6E452B", "#40261A", .45, 7.0, .90, ""),       # walnut
             e=("#4A3630", "#2C1F1C", "#150D0C", .35, 5.0, .70, ""),       # ebony
             p=("#EDBE9A", "#D69C77", "#A86F50", .06, 10.0, .40, ""),      # pear
             l=("#D9BC74", "#AD8A45", "#54391C", .08, 5.2, .95, ""),       # olive, with its dark streaks
             k=("#7D6A55", "#584637", "#2E231B", .60, 5.5, .80, ""),       # smoked oak
             g=("#7FAE74", "#568A5A", "#315C40", .20, 8.0, .75, ""),       # stained green
             b=("#5E9CBC", "#37759C", "#1D4B6E", .20, 8.0, .75, ""),       # stained blue
             s=("#C9D3CF", "#A3B1B0", "#74868A", .06, 10.0, .45, "curl"),  # harewood: sycamore turned silver gray
             a=("#8CC4D2", "#4A93B0", "#1F5877", .05, 12.0, .35, "curl"),  # curly maple, stained blue: water
             q=("#FBE3AE", "#E2B66E", "#A8702F", .05, 11.0, .40, "curl"),  # curly maple
             G=("#97B96C", "#5B8A49", "#26492F", .05, 7.0, .8, "burl"),    # stained burl: leaves
             u=("#D79A5B", "#A8683A", "#5A3019", .05, 7.0, .8, "burl"))    # walnut burl
SIZE = .945


def shape(d, n, less=1, by=(0, 0)):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE * less, move=(by[0], by[1] - 1.4))], n)


def fit(parts):
    """How much smaller, and how far moved, so that the thing with its lower edge stays clear of the picture's border."""
    m = 216; a = np.zeros((m, m), np.float32); big = .80
    for o in parts:
        for q in o if isinstance(o, list) else [o]:
            if q[0] == "v": a = np.maximum(a, mask([G([F(q[1]) if isinstance(q[1], str) else q[1]], size=big)], m))
    on = np.argwhere(a > .5) * 108 / m; (y0, x0), (y1, x1) = on.min(0), on.max(0) + .5; k = SIZE / big; w, h, cx, cy = (x1 - x0) * k, (y1 - y0) * k, ((x0 + x1) / 2 - 54) * k, ((y0 + y1) / 2 - 54) * k; less = min(1, 98.6 / w, 95.4 / h); hx_, hy = w * less / 2, h * less / 2
    move = lambda c, half, lo, hi: min(max(c, lo + half), hi - half); X_, Y_ = 54 + cx * less, 54 + cy * less - 1.4; return less, (move(X_, hx_, 4.7, 103.3) - X_, move(Y_, hy, 4.7, 100.1) - Y_)


def timber(n, wood, way, seed):
    """A board of this wood as large as the picture: rings cut lengthwise, with their arches, late wood that ends sharply, and pores. Curl shimmers in bands across the grain; burl whirls round many small eyes."""
    pale, ground, late, pores, wide, much, figure = WOODS[wood]; u = n / 108; r = np.random.default_rng(seed); m = int(n * 1.5); y, x = (np.mgrid[:m, :m].astype(np.float32) - m / 2) / u
    slow, side = noise(m, seed + 1, m / 2.2, m / 5) - .5, noise(m, seed + 2, m / 1.3, m / 14) - .5; fine_ = noise(m, seed + 3, m / 6, m / 95) - .5
    if figure == "burl":
        wx, wy = x + 9 * (noise(m, seed + 7, m / 14, m / 14) - .5), y + 9 * (noise(m, seed + 8, m / 14, m / 14) - .5); near = np.full((m, m), 99, np.float32); gap = 11
        for i in range(-8, 9):
            for j in range(-8, 9): near = np.minimum(near, np.hypot(wx - (i + r.random() * .8) * gap, wy - (j + r.random() * .8) * gap) * r.uniform(.8, 1.5))
        z = near / 2.1 + 1.6 * (noise(m, seed + 9, m / 9, m / 9) - .5); z = z - np.floor(z); ring = np.clip(z ** 1.8 * np.clip((1 - z) / .16, 0, 1), 0, 1) * .8; ring = np.maximum(ring, np.clip(1.25 - near / 1.5, 0, 1)); tone = .75 * (noise(m, seed + 4, m / 8, m / 8) - .5)
    else:
        c, l = r.uniform(-26, 26), r.uniform(-60, 60); arch = np.hypot((y - c) * 1.0, (x - l) * .16 + 5); q = (arch + 13 * slow + 5 * side + 1.1 * fine_) / wide; z = q - np.floor(q); ring = np.clip(z ** 2.4 * np.clip((1 - z) / .10, 0, 1), 0, 1); tone = r.uniform(-.10, .10) + .55 * (noise(m, seed + 4, m / 2, m / 4) - .5)
    dash = noise(m, seed + 5, m / 34, m / 230); dash = np.clip((dash - .69) * 7, 0, 1) * (.35 + .65 * ring); silk = noise(m, seed + 6, m / 12, m / 3) - .5
    if figure == "curl": tone = tone + .42 * np.sin(x / 1.02 + 7 * (noise(m, seed + 7, m / 16, m / 9) - .5)) * (.35 + noise(m, seed + 8, m / 5, m / 5))
    a = hx(ground) + (hx(pale) - hx(ground)) * np.clip(.38 + 1.2 * tone - .9 * ring + .45 * silk + .5 * fine_, 0, 1)[..., None]; a = a + (hx(late) - a) * np.clip(ring * much - .30 * np.minimum(tone, 0), 0, 1)[..., None]; a = a + (hx(late) * .72 - a) * np.clip(dash * pores * 1.3, 0, 1)[..., None]
    im = Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).rotate(-way, Image.BICUBIC); k = (m - n) // 2; return np.asarray(im, np.float32)[k:k + n, k:k + n] / 255


def laid(parts, n):
    u = n / 108; flat = []
    for o in parts: flat += o if isinstance(o, list) else [o]
    place = fit(parts); ms = [shape(o[1], n, *place) for o in flat]; a = np.zeros((n, n), np.float32); c = np.zeros((n, n, 3), np.float32) + hx("#2A1810"); y, x = np.mgrid[:n, :n].astype(np.float32) / n; joint = np.zeros((n, n), np.float32)
    for i, (o, m) in enumerate(zip(flat, ms)):
        if m.max() < .5: continue
        if o[0] == "x": joint = joint * (1 - m); a = a * (1 - m); continue
        _, _, wood, way, burn, much = o; t = timber(n, wood, way, 7 * i + 11); on = np.argwhere(m > .5); (y0, x0), (y1, x1) = on.min(0) / n, on.max(0) / n; soft = blur(m, 2.6 * u)
        if burn is not None:
            deep, lift = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); l = burn if isinstance(burn, tuple) else (burn,)
            for q in l:
                vx, vy = math.cos(math.radians(q)), math.sin(math.radians(q)); s = ((x - (x0 + x1) / 2) * vx + (y - (y0 + y1) / 2) * vy) / (abs(vx) * (x1 - x0) + abs(vy) * (y1 - y0) + 1e-6) + .5
                rim = np.clip((1 - np.clip(soft * 2 - 1, 0, 1)) * np.clip(s * 1.5 - .15, 0, 1), 0, 1); deep = np.maximum(deep, np.clip(np.clip((s - .48) / .52, 0, 1) ** 1.7 * .50 + rim * .42, 0, .74) * much)
                if len(l) == 1: lift = np.clip((.42 - s) / .42, 0, 1) * .16
            t = t * (1 - deep[..., None]) + (t * np.array([.42, .27, .20], np.float32)) * deep[..., None]; t = t + (1 - t) * lift[..., None] * hx("#FFE8BF")
        c = c * (1 - m[..., None]) + t * m[..., None]; a = np.maximum(a, m); edge = np.clip(np.clip(around(m, .24 * u), 0, 1) - np.clip(1 - around(1 - m, .16 * u), 0, 1), 0, 1); joint = np.maximum(joint * (1 - m), edge)
    c = c * (1 - .72 * joint[..., None]) + hx("#1A0F0B") * .72 * joint[..., None]
    k = (x * .8 + y * .6); shine = np.exp(-((k - .42) / .10) ** 2) * .075 + np.exp(-((k - .62) / .035) ** 2) * .035; c = c + (1 - c) * shine[..., None]                    # oil and wax: one broad soft light
    # the rounded upper edge, and below it the board's own thickness in the color of the piece above
    b = blur(a, .6 * u); e = np.clip((b - np.roll(b, (round(.9 * u), round(.6 * u)), (0, 1))) * 1.7, -1, 1) * a; c = c + np.clip(e, 0, 1)[..., None] * hx("#FFE3B4") * .42; c = c * (1 - .35 * np.clip(-e, 0, 1))[..., None]
    thick = 3.3 * u; steps = round(thick); out, al = np.zeros_like(c), np.zeros_like(a); inner = np.clip(1 - around(1 - a, .9 * u), 0, 1); deepc = np.stack([blur(c[..., q] * inner, .8 * u) for q in range(3)], -1) / np.maximum(blur(inner, .8 * u), .02)[..., None]; deepc = np.where((inner > .5)[..., None], c, np.clip(deepc, 0, 1))
    for q in range(steps, 0, -1):
        m = np.roll(a, q, 0); lay = .50 - .20 * q / steps + (.05 if (q * 5 // steps) % 2 else 0); out = out * (1 - m[..., None]) + np.roll(deepc, q, 0) * np.array([1., .90, .84], np.float32) * lay * m[..., None]; al = np.maximum(al, m)
    out = out * (1 - a[..., None]) + c * a[..., None]; return out, np.maximum(al, a)


poly = lambda *p: "M" + "L".join(f"{f(a)} {f(b)}" for a, b in p) + "Z"
at_ = lambda X_, Y_, a, *l: G([F(d) if isinstance(d, str) else d for d in l], turn=a, at=(0, 0), move=(X_, Y_))
box = lambda x, y, w, h: f"M{x} {y}h{w}v{h}h{-w}Z"
spot = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))


def fan(x, y, r, n, woods, inner=0, turn=0, burn=1, clip=None, much=.9):
    """Wedges round a point; the grain of each runs outward and each is scorched toward the next."""
    out = []
    for i in range(n):
        a, b = 360 * i / n + turn, 360 * (i + 1) / n + turn; o = [spot(x, y, r, a + (b - a) * k / 6) for k in range(7)]; q = [spot(x, y, inner, b), spot(x, y, inner, a)] if inner else [(x, y)]; d = poly(*o, *q); out.append(V(F(d, clip=clip) if clip else d, woods[i % len(woods)], (a + b) / 2 - 90, (a + b) / 2 if burn else None, much))
    return out


FRUIT = "M54 6C66 6 70 16 69 28C68 40 84 44 84 64C84 82 70 90 54 90S24 82 24 64C24 44 40 40 39 28C38 16 42 6 54 6Z"
vio = lambda d: G([F(d) if isinstance(d, str) else d], turn=38, at=(0, 0), size=.83, move=(53, 45.5))
IN = lambda d, w, way=0, burn=None, much=1.0, into=None: V(F(d, clip=into), w, way, burn, much)
ell = lambda x, y, a, b: f"M{f(x - a)} {f(y)}C{f(x - a)} {f(y - b * .5523)} {f(x - a * .5523)} {f(y - b)} {f(x)} {f(y - b)}C{f(x + a * .5523)} {f(y - b)} {f(x + a)} {f(y - b * .5523)} {f(x + a)} {f(y)}C{f(x + a)} {f(y + b * .5523)} {f(x + a * .5523)} {f(y + b)} {f(x)} {f(y + b)}C{f(x - a * .5523)} {f(y + b)} {f(x - a)} {f(y + b * .5523)} {f(x - a)} {f(y)}Z"
leaf = lambda x, y, a, l, w: put_(f"M0 0C{f(l * .25)} {f(-w)} {f(l * .7)} {f(-w)} {f(l)} 0C{f(l * .7)} {f(w)} {f(l * .25)} {f(w)} 0 0Z", x, y, a)


def put_(d, X_, Y_, a=0, s=1, mirror=False):
    """A path of M, L, C and Z turned and moved."""
    v = [float(q) for q in re.findall(r"-?\d+\.?\d*", d)]; k = iter(range(0, len(v), 2)); co, si = math.cos(math.radians(a)) * s, math.sin(math.radians(a)) * s; out = []
    for i in k: x_, y_ = v[i] * (-1 if mirror else 1), v[i + 1]; out.append(f"{f(X_ + x_ * co - y_ * si)} {f(Y_ + x_ * si + y_ * co)}")
    it = iter(out); return re.sub(r"-?\d+\.?\d*\s+-?\d+\.?\d*", lambda _: next(it), d)


BODY = "M45 33C42 23 34 17 25 20C16 23 12 32 11 43C9 54 7 64 1 86L10 91L18 74C29 78 41 71 45 58C47 50 46 45 46 40Z"
WING = "M14 40C22 34 33 41 33 52C31 63 20 71 6 77C8 64 9 51 14 40Z"


def bird(right, back, breast, wing, bars):
    """A songbird on its twig: back, cap, throat, breast, a wing of feathers, tail, beak, and a knot for the eye."""
    q = (lambda d: put_(d, 107.4, 0, mirror=True)) if right else (lambda d: d); w = -1 if right else 1; z = lambda a: 180 - a if right else a; body = q(BODY)
    o = [V(q("M7 62L1 86L10 91L18 72Z"), wing, z(-70), z(120)), V(q("M10 60L5.500 88.500L10 91L18 73Z"), bars[0], z(-70), z(120)), V(body, back, z(-62), z(150)), IN(q("M46 40C48 50 47 56 44 62C39 72 28 78 16 74C28 66 33 58 34 48C35 41 40 39 46 40Z"), breast, z(-55), z(70), 1.0, body), IN(q("M34 48C35 41 40 39 46 40C47 45 47 49 46.500 52C41 53 37 51 34 48Z"), "h", z(-20), z(100), .7, body),
         IN(q("M45 33C42 23 34 17 25 20C20 22 17 25 15 29C25 25 36 28 45 33Z"), bars[1], z(10), z(-120), .6, body)]
    o += [V(q(WING), wing, z(-55), z(130))] + [IN(q(d), k, z(a), z(130), .9, q(WING)) for d, k, a in (("M10 52C18 50 28 50 34 52L30 62C22 60 14 60 6 64Z", bars[1], -20), ("M8 60C16 57 25 57 31 59L25 66C18 65 12 66 4 70Z", wing, -28), ("M6 67C13 64 20 63 27 64L19 71C14 71 10 72 4 76Z", bars[0], -34), ("M12 46C18 42 28 43 33 48L33 53C26 49 17 49 10 53Z", bars[0], 5))]
    return o + [V(q("M45 32.500L53.500 37L45.800 41Z"), "e", z(20), None), V(q("M45.400 36.600L53.500 37L45.800 41Z"), "o", z(10), None), V(q(ell(36.5, 31.5, 4.1, 4.1)), "o", 0, None), V(q(ell(36.5, 31.5, 2.9, 2.9)), "e", 0, None), V(q(ell(37.6, 30.4, .95, .95)), "h", 0, None)]


OV, OI = ell(54, 54, 53, 44), ell(54, 54, 44.5, 35.5)
CUP = "M12 42C12 63 22 76 38 81L38 87C28 89 21 95 19 104L77 104C75 95 68 89 58 87L58 81C74 76 84 63 84 42Z"
BARO = "M54 1C58 1 60 4 64 5C68 6 70 9 68 13L64.500 17C63 26 64 31 70 37C82 43 91 55 91 70C91 90 75 106 54 106C33 106 17 90 17 70C17 55 26 43 38 37C44 31 45 26 43.500 17L40 13C38 9 40 6 44 5C48 4 50 1 54 1Z"
two = lambda x, y, s=1: L(put_("M-8 -6C-8 -17 9 -17 9 -6C9 1 -4 7 -8.500 14L9.500 14", x, y, 0, s), "a", 4.6)
eight = lambda x, y: [V(disc(x, y - 6.8, 9.2), "e", 0, None), V(disc(x, y + 7, 10.4), "e", 0, None)]
turnp = lambda l, a, at=(54, 54), mv=(0, 0): [(o[0], G([F(o[1]) if isinstance(o[1], str) else o[1]], turn=a, at=at, move=mv), *([o[2], o[3] + a, o[4] if o[4] is None else (tuple(q + a for q in o[4]) if isinstance(o[4], tuple) else o[4] + a), o[5]] if o[0] == "v" else [])) for o in [q for w in l for q in (w if isinstance(w, list) else [w])]]
DOG = "M28 12C42 4 66 4 80 12C90 22 90 46 86 64C82 86 70 102 54 102S26 86 22 64C18 46 18 22 28 12Z"
MUZ = "M54 40C60 52 78 58 78 76C78 92 68 102 54 102S30 92 30 76C30 58 48 52 54 40Z"
THINGS_ = dict(
    # a telephone for the wall: bells, horn, receiver on its hook, crank, and a slope to write on
    phone=[V(L("M22 40H34", "a", 5), "e", 0, None), V(L("M78 52H97V66", "a", 5), "e", 0, None), V(ell(97, 71, 6, 8.5), "l", 90, (0, 180)), V("M31 14H77V100C77 103 75 104 73 104H35C33 104 31 103 31 100Z", "w", 90, (0, 180), .7), V(poly((27, 14), (81, 14), (77, 21), (31, 21)), "k", 0, 90), V(poly((36, 25), (72, 25), (72, 97), (36, 97)), "o", 90, 0, .7),
           V(L("M54 13V4", "a", 3), "e", 90, None), V(disc(54, 3.6, 3), "e", 0, None), *[V(f"M{x - 11} 14C{x - 11} -3 {x + 11} -3 {x + 11} 14Z", "q", 0, (0, 180), .8) for x in (40, 68)], V(disc(54, 55, 16.5), "k", 0, 60), V(disc(54, 55, 13), "m", 0, 60), *fan(54, 55, 10.500, 10, ("e", "w"), 0, 0, 0), V(disc(54, 55, 4.6), "e", 0, None), V(poly((36, 84), (72, 84), (72, 97), (36, 97)), "l", 0, 90, .6),
           V("M11 42C8 42 5 38 5 33L5 28L30 28L30 33C30 38 27 42 24 42L23 72C26 75 29 79 30 86L5 86C6 79 9 75 12 72Z", "e", 90, (0, 180), .5), V(poly((3, 86), (32, 86), (32, 93), (3, 93)), "k", 0, (0, 180)), V(poly((11.300, 52), (23.700, 52), (23.500, 57), (11.500, 57)), "m", 0, (0, 180))],
    # two birds in conversation
    messages=[V(L("M13 84C32 79 52 86 95 81", "a", 5.4), "w", 0, 90), V(leaf(50, 84, 58, 19, 5), "G", 58, 150), V(leaf(56, 82, 108, 16, 4.4), "g", 108, 150), *[V(L(d, "a", 2), "e", 90, None) for d in ("M29 74V82", "M34 72V82", "M78 74V82", "M73 72V82")], *bird(False, "b", "c", "b", ("e", "s")), *bird(True, "w", "o", "w", ("q", "c"))],
    # a lake, laid in an oval
    photos=[*[IN(d, "w", a, b, .8, OV) for d, a, b in (("M54 54L-20 -20H128Z", 0, 270), ("M54 54L128 -20V128Z", 90, 0), ("M54 54L128 128H-20Z", 0, 90), ("M54 54L-20 128V-20Z", 90, 180))], V(ell(54, 54, 46.6, 37.6), "m", 0, None), V(OI, "h", 0, 270, .6), IN("M0 0H108V32C80 28 60 36 0 30Z", "s", 0, None, 1, OI), IN("M0 28C40 34 70 26 108 32V37C70 33 40 39 0 34Z", "q", 0, None, 1, OI), IN(disc(72, 39, 6.8), "c", 0, 90, .5, OI),
            IN("M22 60L53 30L62 39L66 37L88 60Z", "s", 60, 20, .9, OI), IN("M53 30L62 39L58.500 43L54 38.500L49 44L44 38.700Z", "h", 60, None, 1, OI), IN("M52 60L82 40L112 60Z", "b", -30, 30, 1, OI), IN("M0 60C20 50 40 54 60 60Z", "g", -8, 90, 1, OI), IN("M0 59H108V80H0Z", "a", 0, 90, .8, OI), *[IN(ell(x, y, w, 1.3), "q", 0, None, 1, OI) for x, y, w in ((72, 62.5, 8), (74, 67, 6), (71, 71.5, 4))], IN("M0 76C24 68 50 78 108 74V100H0Z", "o", -4, 90, 1, OI), IN("M0 84C30 76 60 88 108 82V100H0Z", "g", 4, 90, 1, OI),
            IN("M25 82C28 70 27 60 26 48L32 48C31 60 32 72 36 83Z", "e", 86, None, 1, OI), V("M29 23C36 19 43 25 42 31C48 34 48 43 42 46C40 53 30 55 26 51C18 53 12 46 15 40C11 33 17 26 22 28C23 25 26 23 29 23Z", "G", 0, 60, .8)],
    # a finger post on its hill: to the peaks, to the water
    maps=[V("M47 9L54 1L61 9L61 98L47 98Z", "w", 90, (0, 180), .8), V("M16 14L84 11L103 24L85 37L16 36Z", "o", -1, 90, .8), V("M22 33L34 18L40 25L45 20L55 33.500Z", "w", 60, 20), V("M34 18L40 25L36.500 25.500L34 23L31 26L28.800 24.500Z", "h", 60, None), V("M92 44L24 42L5 54L23 67L92 65Z", "l", 1, 90, .8), *[V(L(f"M48 {y}C53 {y - 5} 57 {y - 5} 62 {y}C67 {y + 5} 71 {y + 5} 76 {y}", "a", 3.2), "a" if y < 55 else "b", 0, None) for y in (50, 58)], *[V(disc(x, y, 1.9), "e", 0, None) for x, y in ((66, 18), (66, 31), (39, 48), (39, 60))], V("M12 105C24 92 42 90 46 91L48.500 86L50.500 91L54 84.500L56.500 91L60 87L62 91C72 91 86 93 96 105Z", "G", 0, 90)],
    # two dice and a row of days with a peg
    calendar=[V("M5 80L12 71L96 71L103 80Z", "o", 0, 270, .6), V("M5 80H103V101C103 103 102 104 100 104H8C6 104 5 103 5 101Z", "w", 0, 90, .8), *[[V(poly((x, 30), (x + 5, 20), (x + 38, 20), (x + 43, 30)), "h", 0, 270, .5), V(poly((x, 30), (x + 43, 30), (x + 43, 76), (x, 76)), k, w, 60, .55), *v] for x, k, w, v in ((9.5, "m", 0, [V(two(31, 53, 1.12), "e", 0, None)]), (55.5, "q", 90, [*eight(77, 53), V(disc(77, 46.2, 4.5), "q", 90, None), V(disc(77, 60, 5.4), "q", 90, None)]))], *[V(disc(17 + 12.3 * i, 92, 3), "e", 0, None) for i in range(7)], V(disc(17 + 12.3 * 3, 92, 5), "c", 0, 60)],
    clock=[V("M2 92C2 84 14 84 20 74C28 58 28 12 54 12S80 58 88 74C94 84 106 84 106 92V94H2Z", "w", 0, 90), V(rr(0, 92, 108, 11, 3), "k", 0, 90), *fan(54, 47, 27, 12, ("m", "o"), 0, 0, 0), V(disc(54, 47, 17), "m", 20, 60), V(L("M54 48V34M54 48L63 53", "a", 4.4), "e", 0, None), V(F("M30 84C38 74 70 74 78 84Z"), "l", 0, 270)],
    music=[V(vio("M-5.5 -56H5.5V6H-5.5Z"), "e", 90, None), V(vio("M-8 -62C-8 -68 8 -68 8 -62L6 -48H-6Z"), "w", 90, 90), *[V(vio(L(f"M{-a} {b}H{a}", "a", 4)), "w", 0, None) for a, b in ((14, -59), (13, -51))], V(vio("M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z"), "c", 90, 60), V(vio(F("M0 -20H40V70H0Z", clip="M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z")), "o", 90, 60), V(vio("M-5.500 -30H5.500L6.500 16H-6.500Z"), "e", 90, None), V(vio(box(-10, 24, 20, 4)), "m", 0, None), V(vio("M-5 36H5L8 54H-8Z"), "e", 90, None), *[V(vio(L(f"M{a * 14} 16C{a * 10} 22 {a * 18} 28 {a * 14} 34", "a", 2.8)), "e", 90, None) for a in (-1, 1)]],
    # a wheel barometer: fair on the right, rain on the left
    weather=[V(BARO, "w", 90, (0, 180), .8), IN("M54 -5V110H-5V-5Z", "w", 84, 180, .9, BARO), V("M49.500 11H58.500V33H49.500Z", "h", 90, None), V(L("M54 31V18", "a", 2.4), "c", 90, None), V(disc(54, 31, 2.7), "c", 0, None), V(disc(54, 71, 30.5), "e", 0, None), V(disc(54, 71, 28.6), "h", 0, 60, .5), *[V(L(f"M{f(spot(54, 71, 24.4, q)[0])} {f(spot(54, 71, 24.4, q)[1])}L{f(spot(54, 71, 27.4, q)[0])} {f(spot(54, 71, 27.4, q)[1])}", "a", 1.5), "e", 90 + q, None) for q in range(-135, 136, 30)], 
             *[V(put_("M0 -7.500L2.600 -12.500L-2.600 -12.500Z".replace("-7.500", "-13.500").replace("-12.500", "-8"), 66, 68, q), "o", q + 90, None) for q in range(0, 360, 45)], V(disc(66, 68, 7), "o", 0, 60), V("M35 73C31 73 29 70 30 67C30 64 33 62 36 63C37 58 45 58 46 63C50 63 51 68 49 71C48 73 47 73 45 73Z", "s", 0, 90), *[V(L(f"M{x} 77L{x - 2} 82", "a", 2.2), "b", 0, None) for x in (35.5, 41, 46.5)], V(poly((52.4, 77), (55.8, 78), (62, 48)), "e", 90, None), V(disc(54, 78, 3.2), "e", 0, None)],
    # a plane, and the shaving that comes out of it
    settings=turnp([V(L("M43 60C32 58 24 48 28 37C32 27 46 27 48 37C49 45 39 47 38 40", "a", 6), "q", 20, None), V("M62 58L86 13L95 17L75 60Z", "s", -63, 0, .7), V("M74 60L93 24L99 28L84 60Z", "l", -63, 20), V("M9 60C9 50 16 44 11 33C9 27 14 22 20 25C28 30 29 48 28 60Z", "w", 80, 0), V("M4 58H104V84H4Z", "o", 0, 90, .8), V("M4 79H104V87H4Z", "w", 0, 90, .8), V("M44 58H72L58 79H54Z", "e", 0, None), V("M60 58H72L58.500 79H56Z", "s", -58, None)], -8, mv=(-1, 2)),
    # a mortar with sage
    health=[V(L("M34 44C30 30 28 20 22 6", "a", 2.4), "g", 70, None), *[V(leaf(x, y, a, l, w), k, a, a + 60, .8) for x, y, a, l, w, k in ((31, 32, -150, 24, 6, "G"), (31, 32, -30, 19, 5.4, "g"), (28, 21, -165, 20, 5.4, "g"), (28, 21, -42, 18, 5, "G"), (23, 9, -95, 9, 3.6, "g"))], V(ell(48, 42, 37, 9.5), "w", 0, 90, .6), V(ell(48, 42, 31.5, 6.6), "e", 0, None),
            V("M52 46L85 9L92 15L62 48C58 50 53 49 52 46Z", "m", -48, 40, .9), V("M82 13L86 8C84 2 92 -2 98 3C104 8 101 16 95 14L90 19Z", "q", -48, 40, .9), IN("M8 42C12 54 84 54 88 42V110H8Z", "w", 0, (0, 180), 1, CUP), IN("M8 56C26 66 70 66 88 56V62C70 72 26 72 8 62Z", "m", 0, (0, 180), .8, CUP), IN("M8 92H88V110H8Z", "k", 0, (0, 180), .9, CUP)],
    food=[V(disc(33, 38, 19), "c", 60, 60), V(disc(80, 42, 17), "g", 30, 60), V(at_(57, 36, 8, put(FRUIT, -30, -34, .56)), "o", 90, 40), V(L("M60 11L62 4", "a", 4.4), "w", 90, None), V(L("M33 20L36 11", "a", 4.4), "w", 90, None), V("M3 52H105C105 78 88 94 70 97H38C20 94 3 78 3 52Z", "w", 0, 90), V("M3 52H105C105 57 104.400 61 103.300 65H4.700C3.600 61 3 57 3 52Z", "m", 0, None), *[V(poly((4.700 + 9.900 * i, 65), (14.600 + 9.900 * i, 65), (9.650 + 9.900 * i, 73)), "o", 90, None) for i in range(1, 9)], V(rr(34, 96, 40, 8, 2), "k", 0, 90)],
    pets=[V("M28 12C42 4 66 4 80 12C90 22 90 46 86 64C82 86 70 102 54 102S26 86 22 64C18 46 18 22 28 12Z", "o", 90, 90), IN("M54 0L52 40L20 66V0Z", "q", 80, 110, .7, DOG), IN("M54 6C62 6 72 8 80 12C90 22 90 46 86 64C80 58 66 52 64 38C62 26 58 14 54 6Z", "w", 70, 90, 1, DOG),
          *[IN(d, k, a, b, .9, DOG) for d, k, a, b in (("M46 0H58L56.500 22L54 42L50 22Z", "h", 90, 90), ("M26 20C32 12 44 14 48 26L47 34C42 26 34 26 27 36Z", "l", 20, 120), ("M62 24C68 14 80 16 84 26L85 38C78 28 70 28 64 36Z", "k", -20, 60), ("M22 58C28 54 36 58 38 66L36 86L22 74Z", "p", 60, 160), ("M86 58C80 54 72 58 70 66L72 86L86 74Z", "l", -60, 20))],
          V(MUZ, "m", 90, 90), *[IN(d, k, a, b, .9, MUZ) for d, k, a, b in (("M54 36L48 56C40 58 32 68 30 82L20 70L36 44Z", "q", 60, 150), ("M54 36L60 56C68 58 76 68 78 82L88 70L72 44Z", "p", -60, 30), ("M28 84C38 78 48 82 54 88C60 82 70 78 80 84V110H28Z", "h", 0, 90), ("M40 92C46 90 50 92 54 95C58 92 62 90 68 92L62 110H46Z", "p", 0, 90))],
          *[V(put_("M28 10C12 8 0 24 2 48C4 62 14 70 20 62C28 50 26 28 34 14Z", 108 if m else 0, 0, mirror=m), "w", 80, 90) for m in (False, True)], *[V(put_(d, 108 if m else 0, 0, mirror=m), k, 180 - a if m else a, 90, .9) for m in (False, True) for d, k, a in (("M9 22C16 20 22 26 24 36C24 46 22 56 18 62C14 60 13 50 13 42C13 34 11 28 9 22Z", "k", 82), ("M4 34C7 30 10 32 12 42C12 50 13 58 16 65C8 66 3 56 2.500 46Z", "l", 78))],
          V("M42 66C42 60 66 60 66 66C66 74 58 78 54 78S42 74 42 66Z", "e", 0, None), V("M47 65C50 62.500 57 62.500 60 64.500C56 65.500 51 66 47 65Z", "k", 0, None), V(L("M54 77V86M54 86C50 93 43 93 40 89M54 86C58 93 65 93 68 89", "a", 2.8), "e", 0, None), *[V(disc(x, y, r_), w, 0, None) for x, y, r_, w in ((38, 45, 6.8, "p"), (71, 45, 6.8, "o"), (38, 45, 5.2, "e"), (71, 45, 5.2, "e"), (36.500, 43.300, 1.7, "h"), (69.500, 43.300, 1.7, "h"))]])
ln = lambda d, w, k="e", way=0, burn=None: V(L(d, "a", w), k, way, burn)
hub = lambda x, y, r, k="w", n=8, tire="e": [V(disc(x, y, r), tire, 0, None), V(disc(x, y, r * .82), k, 0, 60), *fan(x, y, r * .70, n, ("m", "o"), 0, 0, 1), V(disc(x, y, r * .24), "e", 0, None)]
quad = lambda x0, y0, x1, y1: poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))
MBOX, GLOBE, HEAD_, ARCH = "M30 60V34C30 20 38 11 48 11H86C98 11 104 21 104 34V60Z", disc(57, 42, 33), "M50 26C42 27 38 34 38 42C37 46 34 49 33.500 52C33 54 34 55.500 36 55.500L35.500 59L37 61L35.500 63.500C36 65 37 66 38 67C37 71 41 73 48 71L49 84H68V46C68 34 60 26 50 26Z", "M22 98V50C22 26 36 12 54 12S86 26 86 50V98Z"
BASKET, SHIP = "M14 44H94L85 98C85 101 83 102 80 102H28C25 102 23 101 23 98Z", "M7 66C16 72 26 74 40 74H78C88 73 96 68 103 60L94 82C90 90 84 93 76 93H30C20 93 14 86 11 78Z"
KNIGHT = "M37 85C36 72 47 66 52 53C46 57 40 57 35 61C31 66 25 67 21 62C17 58 17 53 21 47C25 38 29 28 37 20L34 6L46 13C66 10 84 26 85 50C86 64 77 74 76 85Z"


def pleats(x0, x1, top, bottom, n):
    """The bellows of a camera from the side: folds that go out and in, smaller toward the lens."""
    o = []; e = lambda i, l: l[0] + (l[1] - l[0]) * i / (2 * n) + (0 if i % 2 else 1) * (2.6 if l is bottom else -2.6); xs = lambda i: x0 + (x1 - x0) * i / (2 * n)
    for i in range(2 * n): o.append(V(poly((xs(i), e(i, top)), (xs(i + 1), e(i + 1, top)), (xs(i + 1), e(i + 1, bottom)), (xs(i), e(i, bottom))), "pk"[i % 2], 90, None if i % 2 else 0, .5))
    return o


def woven(shape, x0, y0, x1, y1, cols, rows, woods):
    """Splints over and under."""
    w, h = (x1 - x0) / cols, (y1 - y0) / rows
    return [IN(quad(x0 + w * i, y0 + h * j, x0 + w * (i + 1), y0 + h * (j + 1)), woods[0] if (i + j) % 2 else woods[1 + (j % (len(woods) - 1))], 90 if (i + j) % 2 else 0, (0, 180) if (i + j) % 2 else (90, 270), .55, shape) for j in range(rows) for i in range(cols)]


sail = lambda x, y, w, h, k, b=4: V(f"M{x - w * .46} {y}L{x + w * .46} {y}C{x + w * .5 + b} {y + h * .4} {x + w * .5 + b} {y + h * .7} {x + w * .5} {y + h}C{x + w * .2} {y + h - 3} {x - w * .2} {y + h - 3} {x - w * .5} {y + h}C{x - w * .5 + b} {y + h * .7} {x - w * .46 + b} {y + h * .4} {x - w * .46} {y}Z", k, 90, 0, .6)
card = lambda a, k, *l: turnp([V(rr(22, 12, 64, 46, 4), k, 0, 90, .5), *l], a, at=(54, 86))
THINGS_.update(
    # a letter box on its post
    mail=[V(quad(49, 58, 62, 104), "k", 90, (0, 180)), *[IN(quad(30, a, 110, b), k, 0, 90, .5, MBOX) for a, b, k in ((0, 20, "l"), (20, 30, "w"), (30, 40, "o"), (40, 50, "w"), (50, 64, "l"))], V("M8 60V34C8 19 16 10 28 10S48 19 48 34V60Z", "k", 0, None), V("M12 60V35C12 22 18 14 28 14S44 22 44 35V60Z", "m", 90, (0, 180), .6), V(quad(18, 36, 38, 40.500), "e", 0, None), V(disc(28, 50, 3.4), "w", 0, 60),
          V(quad(4, 60, 106, 67), "w", 0, 90), ln("M80 42V4", 4, "e", 90), V("M80 3H101L96 10L101 17H80Z", "c", 0, 90, .6), V(disc(80, 42, 3.4), "e", 0, None)],
    # a field camera on its legs
    camera=[*[V(L(d, "a", 6), "o", a, 0) for d, a in (("M45 74L18 103", -47), ("M53 74L88 103", 40))], V(L("M49 74V103", "a", 6), "l", 90, 0), *pleats(26, 74, (15, 26), (65, 56), 6), V(poly((8, 6), (27, 10), (27, 70), (8, 74)), "w", 90, 180, .8), V(poly((12, 13), (23, 15.500), (23, 64), (12, 66.500)), "l", 90, 0, .6), V(poly((72, 18), (86, 15), (86, 67), (72, 64)), "o", 90, 0, .7), V(poly((86, 30), (95, 28), (95, 54), (86, 52)), "k", 0, (90, 270)), V(ell(96, 41, 5.5, 14), "e", 0, None), V(ell(96.500, 41, 3.4, 10), "s", 0, 60), V(quad(6, 66, 90, 75), "w", 0, 90), V(quad(38, 75, 62, 81), "k", 0, 90)],
    # a clapper board
    video=[V(quad(8, 40, 100, 102), "w", 0, 90, .6), V(quad(14, 58, 94, 96), "k", 0, None), ln("M14 77H94M54 58V96", 1.8, "h"), *[IN(poly((x, 40), (x + 11.500, 40), (x + 1.500, 54), (x - 10, 54)), "h" if i % 2 else "e", 90, None, 1, quad(8, 40, 100, 54)) for i, x in enumerate([8 + 11.500 * q for q in range(10)])],
           *turnp([V(quad(8, 24, 100, 38), "e", 0, None), *[IN(poly((x, 24), (x + 11.500, 24), (x + 21.500, 38), (x + 10, 38)), "h" if i % 2 else "e", 90, None, 1, quad(8, 24, 100, 38)) for i, x in enumerate([-4 + 11.500 * q for q in range(10)])]], -14, at=(12, 38)), V(disc(14, 39, 3.2), "o", 0, None)],
    # a globe with lands that nobody has sailed to
    browser=[V(L("M83 9C100 24 102 52 86 70C74 82 58 84 44 79", "a", 5.4), "l", 45, 0), V("M50 78H62L64 90H48Z", "w", 90, (0, 180)), V("M28 104C28 95 40 90 56 90S84 95 84 104Z", "k", 0, (0, 180)), V(GLOBE, "a", 0, 50), *[IN(d, k, a, 60, .8, GLOBE) for d, k, a in (("M30 22C38 12 50 10 56 16C62 22 54 26 56 32C58 40 46 40 42 46C36 48 26 40 24 34Z", "u", 0), ("M66 20C74 16 84 24 88 34C84 40 76 36 72 32C66 30 62 26 66 20Z", "l", 20), ("M58 46C66 42 78 44 80 52C82 60 72 72 62 74C56 70 60 62 56 58C52 54 52 50 58 46Z", "m", 60), ("M28 54C34 52 40 56 42 62C44 68 40 70 34 64Z", "o", 30))], V(disc(83, 8, 3.6), "e", 0, None)],
    # a drawer of cards
    files=[V(poly((80, 46), (105, 20), (105, 70), (80, 99)), "w", -46, 0), V(poly((4, 46), (80, 46), (105, 20), (29, 20)), "e", 0, None), *[V(poly((8 + 25 * q, 48 - 26 * q), (8 + 25 * q, y - 26 * q), (8 + 25 * q + s, y - 26 * q), (8 + 25 * q + s + 2, y - 7 - 26 * q), (8 + 25 * q + s + 20, y - 7 - 26 * q), (8 + 25 * q + s + 22, y - 26 * q), (76 + 25 * q, y - 26 * q), (76 + 25 * q, 48 - 26 * q)), k, 0, 90, .5) for q, y, s, k in ((.86, 33, 40, "p"), (.64, 34, 20, "m"), (.42, 33, 2, "l"), (.20, 34, 38, "h"), (.04, 37, 14, "m"))],
           V(quad(4, 46, 80, 99), "o", 0, 90, .8), V(quad(24, 56, 60, 70), "k", 0, None), V(quad(27, 59, 57, 67), "h", 0, None), V(disc(42, 83, 6), "k", 0, 60), V(disc(42, 83, 3.4), "l", 0, 60)],
    # a market cart
    store=[V(quad(19, 26, 24, 62), "k", 90, 0), V(quad(84, 26, 89, 62), "k", 90, 0), *[V(disc(x, 57, 8), k, a, 60) for x, k, a in ((32, "c", 60), (47, "c", 80), (62, "g", 40), (77, "o", 70))], V(poly((8, 58), (100, 58), (94, 77), (14, 77)), "o", 0, 90), V(poly((10.500, 66), (97.500, 66), (96.500, 69), (11.500, 69)), "w", 0, None), V(quad(20, 77, 26, 104), "w", 90, 0), ln("M97 62L107 56", 4.5, "w", -30), *hub(66, 85, 18, "l", 10, "k"),
           *[V(poly((19 + 10 * i, 6), (29 + 10 * i, 6), (6 + 13.700 * (i + 1), 28), (6 + 13.700 * i, 28)), "hl"[i % 2], 90, 90, .7) for i in range(7)], *[V(f"M{f(6 + 13.7 * i)} 28H{f(19.7 + 13.7 * i)}C{f(19.7 + 13.7 * i)} 39 {f(6 + 13.7 * i)} 39 {f(6 + 13.7 * i)} 28Z", "hl"[i % 2], 90, 90, .7) for i in range(7)]],
    # a notebook in wooden covers, and a pencil
    notes=[*turnp([V(rr(16, 10, 68, 92, 3), "u", 90, 0), V(quad(21, 18, 79, 98), "h", 0, 90, .4), V(rr(16, 8, 68, 13, 3), "w", 0, 90), *[ln(f"M29 {y}H{x}", 2, "k") for y, x in ((36, 70), (49, 70), (62, 60))], *[V(disc(x, 14.500, 2.6), "e", 0, None) for x in (30, 50, 70)]], -7), *turnp([V(quad(-4.500, -42, -1.500, 34), "k", 90, None), V(quad(-1.500, -42, 2.500, 34), "o", 90, None), V(quad(2.500, -42, 5.500, 34), "w", 90, None), V(quad(-5, -48, 6, -42), "e", 0, None), V("M-5 -48C-5 -56 6 -56 6 -48Z", "p", 90, (0, 180)), V("M-4.500 34L5.500 34L.5 49Z", "m", 90, 0), V("M-1.200 44H2.200L.5 49.500Z", "e", 0, None)], 42, at=(0, 0), mv=(68, 64))],
    # an abacus
    calculator=[*[ln(f"M14 {y}H94", 2.2, "e") for y in (24, 43, 62, 81)], *[V(ell(x, y, 5.6, 8.2), k, 90, (0, 180), .8) for y, xs, k in ((24, (24, 35.500, 72, 83.500), "o"), (43, (24, 60, 71.500, 83), "w"), (62, (24, 35.500, 47, 83.500), "l"), (81, (24, 60.500, 72, 83.500), "p")) for x in xs], *[V(quad(4, y, 104, y + 9), "k", 0, 90) for y in (6, 91)], *[V(quad(x, 2, x + 10, 104), "w", 90, (0, 180)) for x in (6, 92)]],
    # a knight
    games=[V(KNIGHT, "l", 72, 0), *[IN(d, k, a, b, .9, KNIGHT) for d, k, a, b in (("M46 13C50 24 58 30 62 40L90 30V0H46Z", "k", 40, 40), ("M56 12C62 22 68 28 71 36L96 30V0H56Z", "w", 40, 40), ("M62 40C66 48 67 56 66 64L96 60V28L71 36Z", "k", 0, 40), ("M66 62C66 70 63 78 64 90H96V58Z", "w", -50, 40), ("M71 34C76 44 77 54 76 62L96 60V28Z", "e", 0, None), ("M20 48C26 44 32 48 33 56L34 64L16 70Z", "p", 60, 180), ("M37 20C44 26 46 34 44 42C40 38 34 36 29 36Z", "o", 60, 180), ("M52 53C58 48 60 42 58 34C54 40 48 46 40 50C36 52 34 56 35 61Z", "m", 30, 90))],
           V(ell(41, 30, 3.8, 3.2), "h", 0, None), V(disc(41, 30, 2.5), "e", 0, None), V(ell(23, 54, 1.8, 1.4), "e", 0, None), ln("M22 61C26 61 29 60 31 58", 1.6, "e"), V("M32 85H82L84 92H30Z", "k", 0, (0, 180)), V("M22 104C22 97 28 92 34 92H80C86 92 92 97 92 104Z", "l", 0, (0, 180))],
    # a head in profile, laid in an upright board
    contacts=[V("M12 104V50C12 20 30 2 54 2S96 20 96 50V104Z", "w", 90, (0, 180), .7), V("M19 100V50C19 25 34 9 54 9S89 25 89 50V100Z", "m", 90, None), V(ARCH, "s", 90, 90, .4), IN("M18 104C20 90 38 84 49 81C55 86 63 86 68 80C80 84 90 92 92 104Z", "l", 10, 90, .8, ARCH), IN("M49 81C55 86 63 86 68 80L72 82C66 94 54 94 46 83Z", "h", 0, 90, .6, ARCH), V(HEAD_, "p", 80, 0, .8), V(disc(78, 47, 8.5), "u", 0, 60), V("M39 42C34 28 44 18 57 19C73 20 81 34 77 48C75 58 70 65 66 67C62 60 59 54 57 47C51 46 44 45 39 42Z", "u", 30, 60),
              *[IN(d, k, a, 60, .9, "M39 42C34 28 44 18 57 19C73 20 81 34 77 48C75 58 70 65 66 67C62 60 59 54 57 47C51 46 44 45 39 42Z") for d, k, a in (("M38 34C48 28 62 34 68 66L60 62C58 48 52 42 38 42Z", "w", 40), ("M48 18C62 24 72 36 72 58L78 56V18Z", "k", 50))], V(ell(58, 55, 2.8, 3.8), "p", 0, 60), ln("M42 46H46", 1.8, "e"), ln("M37 61.500H41", 1.3, "c")],
    # a card case
    wallet=[*card(-17, "l"), *card(-1, "h", V(quad(22, 20, 86, 28), "e", 0, None)), *card(15, "p", V(quad(30, 21, 42, 30), "q", 0, 60)), V("M8 48H38C40 60 68 60 70 48H100V97C100 101 98 103 94 103H14C10 103 8 101 8 97Z", "u", 0, 90, .8), V(quad(8, 88, 100, 92), "m", 0, None), V("M8 92H100V97C100 101 98 103 94 103H14C10 103 8 101 8 97Z", "w", 0, 90)],
    # a chest and its coins
    bank=[*[IN(quad(0, a, 108, b), k, 0, 90, .5, "M8 44C8 20 22 10 54 10S100 20 100 44Z") for a, b, k in ((0, 20, "l"), (20, 28, "o"), (28, 36, "l"), (36, 46, "o"))], V(quad(8, 47, 100, 95), "o", 0, 90, .8), V(quad(8, 62, 100, 63.500), "w", 0, None), V(quad(8, 78, 100, 79.500), "w", 0, None), *[V(quad(x, 47, x + 9, 95), "k", 90, 0) for x in (17, 82)], *[IN(quad(x, 0, x + 9, 44), "k", 90, 0, 1, "M8 44C8 20 22 10 54 10S100 20 100 44Z") for x in (17, 82)], V(quad(6, 42, 102, 48), "w", 0, 90), V("M43 40H65V58C65 66 59 70 54 70S43 66 43 58Z", "m", 90, 60), V(disc(54, 52, 3.8), "e", 0, None), V(poly((52.300, 53), (55.700, 53), (57, 63), (51, 63)), "e", 0, None), V(quad(8, 95, 24, 103), "w", 0, 90),
          *[V(ell(80, y, 17, 5.2), k, 0, None) for y, k in ((98, "w"), (95.500, "q"), (92, "w"), (89.500, "q"), (86, "w"), (83.500, "q"))], V(ell(80, 83.500, 12, 3.4), "m", 0, None)],
)

FUSE, RADIO, BOARD, SHIELD = "M54 4C60 4 62 14 62 26L60 84L57 98H51L48 84L46 26C46 14 48 4 54 4Z", "M12 96V54C12 26 32 3 54 3S96 26 96 54V96Z", "M10 102V48C10 22 30 4 54 4S98 22 98 48V102Z", "M8 10C24 12 42 9 54 3C66 9 84 12 100 10C102 48 92 82 54 104C16 82 6 48 8 10Z"
OCT = poly(*[spot(54, 53, 51, 22.5 + 45 * i) for i in range(8)]); ROUND = disc(54, 53, 50); FAN = "M54 94L" + "L".join(f"{f(spot(54, 94, 69, a)[0])} {f(spot(54, 94, 69, a)[1])}" for a in range(-50, 51, 5)) + "Z"
FAN_IN = "M" + "L".join(f"{f(spot(54, 94, 64, a)[0])} {f(spot(54, 94, 64, a)[1])}" for a in range(-48, 49, 4)) + "L" + "L".join(f"{f(spot(54, 94, 24, a)[0])} {f(spot(54, 94, 24, a)[1])}" for a in range(48, -49, -4)) + "Z"
wide = lambda x, y, a, b, k, way=0, much=.8: V(ell(x, y, a, b), k, way, (90, 270), much)


def doll(x, y, s, scarf, dress, apron, hair):
    """One nesting doll: scarf, face, dress, apron with a flower, and the seam where it opens."""
    q = lambda d: put_(d, x, y, 0, s); B_ = q("M0 -50C14 -50 21 -40 21 -29C21 -20 19 -16 21 -10C28 0 31 12 30 26C29 40 24 50 18 50L-18 50C-24 50 -29 40 -30 26C-31 12 -28 0 -21 -10C-19 -16 -21 -20 -21 -29C-21 -40 -14 -50 0 -50Z")
    return [V(B_, dress, 90, (0, 180), .9), IN(q("M-40 -60L40 -60L40 -14C20 -4 -20 -4 -40 -14Z"), scarf, 0, (0, 180), .9, B_), V(q(ell(0, -29, 14, 14.5)), "h", 90, 90, .4), IN(q("M-16 -46C-8 -50 8 -50 16 -46L15 -28C10 -38 4 -41 0 -41C-4 -41 -10 -38 -15 -28Z"), hair, 0, None, 1, q(ell(0, -29, 14, 14.5))), *[V(q(ell(a, -27, 1.9, 2.3)), "e", 0, None) for a in (-5.5, 5.5)], V(L(q("M-3.500 -20.500C-1.500 -18.500 1.500 -18.500 3.500 -20.500"), "a", 1.7 * s), "c", 0, None),
            V(q("M0 -13L-8 -6L-3 -8L-6 1L0 -5L6 1L3 -8L8 -6Z"), scarf, 90, 90), V(q("M0 2C14 2 19 14 19 26C19 38 13 44 0 44C-13 44 -19 38 -19 26C-19 14 -14 2 0 2Z"), apron, 90, 90, .4), ln(q("M0 40C-1 34 0 28 0 24"), 1.8 * s, "g", 90), *[V(put_("M0 0C3 -4 9 -4 11 0C9 4 3 4 0 0Z", x, y + 21 * s, a, s * .92), k, a, a, .8) for a, k in zip(range(-90, 270, 72), "cocoo")], V(disc(x, y + 21 * s, 2.6 * s), "e", 0, None), *[V(put_("M0 0C3 -3 7 -3 9 0C7 3 3 3 0 0Z", x, y + 37 * s, a, s), "g", a, None) for a in (-25, -155)]]


def pad(x, y, w, h, k="G"):
    return V(f"M{f(x - w)} {f(y)}C{f(x - w * 1.05)} {f(y - h * .7)} {f(x - w * .7)} {f(y - h * .9)} {f(x - w * .5)} {f(y - h * .8)}C{f(x - w * .3)} {f(y - h * 1.35)} {f(x + w * .2)} {f(y - h * 1.35)} {f(x + w * .4)} {f(y - h * .85)}C{f(x + w * .8)} {f(y - h)} {f(x + w * 1.08)} {f(y - h * .5)} {f(x + w)} {f(y)}C{f(x + w * .5)} {f(y + h * .35)} {f(x - w * .5)} {f(y + h * .35)} {f(x - w)} {f(y)}Z", k, 0, 90, .9)


THINGS_.update(
    # a basket of splints
    shopping=[ln("M18 46C18 -10 90 -10 90 46", 6.5, "w", 0, 90), *woven(BASKET, 13, 48, 95, 102, 9, 5, "mowl"), V(quad(9, 41, 99, 50), "w", 0, 90), *[ln(f"M{x} 40L{x + 5} 51", 2.6, "m", 60) for x in range(14, 95, 11)]],
    # a model airplane, from above
    flights=turnp([V(rr(2, 36, 104, 20, 9), "m", 90, 90, .6), *[IN(quad(x, 30, x + 13, 60), k, 90, None, 1, rr(2, 36, 104, 20, 9)) for x, k in ((2, "l"), (28, "h"), (67, "h"), (93, "l"))], *[ln(f"M{x} 37V55", 1.3, "w", 90) for x in (15, 28, 41, 67, 80, 93)], V("M36 90C36 84 44 82 54 82S72 84 72 90L70 95H38Z", "l", 0, 90, .6), V(FUSE, "w", 90, (0, 180), .9), V("M50 84H58L54.800 101H53.200Z", "k", 90, None), V(ell(54, 49, 4.6, 8), "s", 90, 90), V("M47 12C48 4 60 4 61 12L61 16H47Z", "k", 0, (0, 180)), V("M54 4C46 -1 34 0 31 3C34 7 46 7 54 4C62 7 74 8 77 5C74 1 62 0 54 4Z", "o", 0, None), V(disc(54, 4, 3.2), "e", 0, None)], 38, at=(54, 54)),
    # a ship with three masts, on its stand
    travel=[*[ln(d, 2.6, "k", 90) for d in ("M28 72V12", "M54 72V3", "M79 72V14", "M96 65L107 52")], V("M84 18L106 53L87 58Z", "h", 60, 0, .5), *[sail(*a) for a in ((28, 18, 17, 17, "m"), (28, 37, 24, 24, "h"), (54, 8, 17, 14, "h"), (54, 24, 24, 17, "m"), (54, 43, 30, 20, "h"), (78, 20, 15, 16, "h"), (78, 38, 20, 22, "m"))], V("M54 3L42 -1V6Z", "c", 0, None), V(SHIP, "w", 0, 90, .9), IN("M0 66C24 78 84 80 108 58V65C84 86 24 85 0 73Z", "l", 0, None, 1, SHIP), *[V(quad(x, y, x + 4, y + 4), "e", 0, None) for x, y in ((28, 81), (40, 82.500), (52, 83), (64, 82.500), (76, 81))], V("M30 91H38L42 103H26Z", "k", 0, 90), V("M68 91H76L80 103H64Z", "k", 0, 90), V(quad(20, 99, 88, 104), "k", 0, 90)],
    # an open toy car
    car=[ln("M50 50L60 28", 3.4, "k", 60), V("M57 30L64 30L58 50H51Z", "s", 60, 0), V("M4 76V54C4 47 10 44 18 44H26C31 44 33 48 34 53L58 53V48H86C95 48 100 52 101 60L102 76Z", "o", 0, 90, .9), V("M4 76V54C4 47 10 44 18 44H26C31 44 33 48 34 53H40L38 76Z", "l", 0, 90, .8), V("M22 44C24 34 34 34 36 42L39 53H31Z", "k", 60, 0), V(quad(94, 50, 101, 74), "k", 90, 0), *[ln(f"M{x} 55V66", 1.8, "w", 90) for x in (70, 76, 82, 88)], V(disc(102, 56, 5.5), "h", 0, 60), ln("M44 50L48 40", 2.4, "e"), ln("M43 38L53 42", 2.8, "e"), V(quad(6, 74, 100, 80), "w", 0, 90), ln("M4 78C8 56 40 56 46 80H64C68 56 100 56 105 78", 5, "k", 0, 90), *hub(25, 84, 17.5, "l", 10), *hub(84, 84, 17.5, "l", 10), ln("M104 74V84", 3, "e")],
    # a toy engine
    train=[*[V(quad(38, a, 92, b), k, 0, 90, .5) for a, b, k in ((36, 44, "l"), (44, 53, "o"), (53, 62, "l"), (62, 68, "o"))], V(quad(88, 34, 97, 70), "k", 90, (0, 180)), V("M72 36V18L67 8H89L84 18V36Z", "k", 90, (0, 180)), V(quad(65, 5, 91, 11), "w", 0, 90), V("M48 36C48 24 62 24 62 36Z", "m", 0, (0, 180)), V(quad(10, 18, 40, 70), "w", 90, 0, .7), V(rr(16, 26, 18, 18, 2), "h", 0, None), V("M4 20C10 8 40 8 46 20Z", "k", 0, 90), V(quad(4, 68, 98, 77), "w", 0, 90), V("M96 70H100L108 92H92Z", "k", 0, 0), ln("M26 89H66", 4, "e"), *hub(22, 88, 14.5, "l", 8), *hub(52, 88, 14.5, "l", 8), *hub(80, 92, 10.5, "l", 8)],
    # a dumbbell, turned of one piece
    fitness=turnp([V("M26 47C40 42 68 42 82 47V61C68 66 40 66 26 61Z", "m", 0, (90, 270), .9), V(quad(50, 42, 58, 66), "w", 90, (90, 270)), *[q for m in (0, 1) for q in [V(put_("M2 40C2 34 8 28 16 28C24 28 30 34 30 42L30 66C30 74 24 80 16 80C8 80 2 74 2 68Z", 108 if m else 0, 0, mirror=bool(m)), "l", 0, (90, 270), .9), IN(quad(*((13, 20, 19, 90) if not m else (89, 20, 95, 90))), "w", 90, (90, 270), 1, put_("M2 40C2 34 8 28 16 28C24 28 30 34 30 42L30 66C30 74 24 80 16 80C8 80 2 74 2 68Z", 108 if m else 0, 0, mirror=bool(m))), V(rr(30 if not m else 71, 38, 7, 32, 3), "k", 90, (90, 270))]]], -34, at=(54, 54)),
    # a newspaper on its stick
    news=turnp([V("M20 12H96C99 34 95 60 99 88C84 93 60 85 20 90Z", "m", 0, None), V("M20 8H92C95 30 91 56 95 84C80 89 58 81 20 86Z", "h", 90, 0, .5), V(quad(32, 16, 86, 25), "e", 0, None), V(quad(32, 31, 60, 55), "s", 0, 270), IN("M32 50L42 38L49 46L53 42L62 52V60H32Z", "u", 0, None, 1, quad(32, 31, 60, 55)), *[ln(f"M66 {y}H{x}", 2, "k") for y, x in ((33, 86), (40, 86), (47, 84), (54, 85))], *[ln(f"M33 {y}H{x}", 2, "k") for y, x in ((63, 84), (70, 85), (77, 66))], V(rr(13, 0, 10, 96, 5), "w", 90, (0, 180)), V("M13 84H23C27 90 26 104 18 106C10 104 9 90 13 84Z", "l", 90, (0, 180)), V(quad(11, 80, 25, 85), "k", 0, None)], 7, at=(54, 54)),
    # three volumes between two ends
    books=[V(quad(24, 18, 40, 94), "w", 90, (0, 180), .8), *[V(quad(24, y, 40, y + 4), "m", 0, None) for y in (28, 78)], V(quad(41, 30, 59, 94), "g", 90, (0, 180), .8), V(quad(45, 42, 55, 56), "h", 90, None), *turnp([V(quad(62, 24, 79, 92), "l", 90, (0, 180), .8), *[V(quad(62, y, 79, y + 3), "e", 0, None) for y in (34, 40, 80)]], -11, at=(76, 92), mv=(3, 1)), V("M6 94V52C6 44 12 40 18 40L23 40V94Z", "u", 90, 180), V("M102 94V52C102 44 98 40 92 40L83 40V94Z", "u", 90, 0), V(quad(2, 93, 106, 102), "k", 0, 90)],
    # a microphone hung in its ring
    recorder=[V("M49 76H59L61 92H47Z", "l", 90, (0, 180)), V("M24 103C24 95 38 90 54 90S84 95 84 103Z", "w", 0, (0, 180)), V(ring(54, 41, 38, False), "w", 0, 60), X(disc(54, 41, 29.500)), *[ln(f"M{f(spot(54, 41, 16, a)[0])} {f(spot(54, 41, 16, a)[1])}L{f(spot(54, 41, 32, a)[0])} {f(spot(54, 41, 32, a)[1])}", 2.8, "k", a) for a in (45, 135, 225, 315)], V(disc(54, 41, 20), "l", 0, 60), V(disc(54, 41, 16), "e", 0, None), *[V(disc(*spot(54, 41, r_, a), 1.9), "m", 0, None) for r_, n_ in ((0, 1), (6, 6), (11.500, 12)) for a in [360 * i / n_ for i in range(n_)]]],
    # headphones with turned cups
    podcasts=[ln("M18 62C14 -6 94 -6 90 62", 9, "w", 0, 90), ln("M24 44C28 10 80 10 84 44", 3.6, "m", 0), *[q for m in (0, 1) for q in [V(put_("M24 48C33 48 35 58 35 74S33 100 24 100Z", 108 if m else 0, 0, mirror=bool(m)), "e", 90, None), V(put_("M25 45L25 103C10 104 3 92 3 74S10 44 25 45Z", 108 if m else 0, 0, mirror=bool(m)), "l", 90, 0 if m else 180, .9), V(put_("M16 56L16 92C10 92 8 84 8 74S10 56 16 56Z", 108 if m else 0, 0, mirror=bool(m)), "u", 90, None), V(put_("M12 40L24 40L24 52L12 52Z", 108 if m else 0, 0, mirror=bool(m)), "k", 90, (0, 180))]]],
    # a radio with an arched top
    radio=[V(RADIO, "w", 90, (0, 180), .9), IN("M54 0V110H-5V0Z", "w", 84, None, 1, RADIO), V("M22 60V50C22 30 38 13 54 13S86 30 86 50V60Z", "q", 0, 270, .5), *[ln(d, 3.6, "w", 90) for d in ("M54 13V60", "M38 60V44C38 34 46 26 54 24C62 26 70 34 70 44V60", "M38 44C36 36 32 34 27 34M70 44C72 36 76 34 81 34")], V(quad(20, 59, 88, 64), "k", 0, 90), V("M40 82C40 66 68 66 68 82Z", "h", 0, None), ln("M54 81L60 73", 2, "c"), *[V(disc(x, 86, r_), k, 0, 60) for x in (28, 54, 80) for r_, k in ((5.2, "k"), (3, "l"))], V(quad(6, 94, 102, 103), "k", 0, 90)],
    # a set of the fifties
    tv=[*[ln(d, 3, "k", 60) for d in ("M50 18L32 1", "M58 18L78 2")], *[ln(d, 6, "k", 80) for d in ("M22 80L14 102", "M86 80L94 102")], V(rr(4, 16, 100, 66, 9), "w", 0, 90, .8), V(quad(76, 23, 97, 75), "l", 90, None), V("M12 28C12 24 16 22 20 22H62C66 22 70 24 70 28C72 40 72 58 70 70C70 74 66 76 62 76H20C16 76 12 74 12 70C10 58 10 40 12 28Z", "e", 0, None), *[IN(d, k, a, b, .7, "M16 30C16 27 18 25.500 21 25.500H61C64 25.500 66 27 66 30C68 42 68 57 66 68C66 71 64 72.500 61 72.500H21C18 72.500 16 71 16 68C14 57 14 42 16 30Z") for d, k, a, b in (("M0 0H108V60H0Z", "s", 0, 270), ("M0 58C14 44 28 46 40 56L70 50V80H0Z", "g", 0, 90), ("M30 80C44 58 56 60 72 56V80Z", "l", 0, 90))], V(disc(52, 38, 5.5), "o", 0, None), *[V(disc(86.500, y, r_), k, 0, 60) for y in (33, 47) for r_, k in ((5.4, "k"), (2.6, "m"))], *[ln(f"M81 {y}H92", 2, "e") for y in (58, 63.500, 69)]],
    # two pieces that fit
    translate=[V("M56 26H70C66 14 88 14 84 26H104V74C104 78 102 80 98 80H56Z", "w", 0, 90, .8), V("M8 26H56V46C70 40 70 66 56 60V80H38C42 94 20 94 24 80H8C5 80 4 78 4 75V30C4 27 5 26 8 26Z", "m", 90, 90, .7), V(L(put_("M-12 16L0 -16M0 -16L12 16M-7.500 6L7.500 6", 29, 52, 0, 1.1), "a", 5.4), "e", 0, None), V(wen(82, 52, .72, 5), "h", 0, None)],
    # a desk with its bench
    school=[V("M8 66H16L20 98H10Z", "k", 90, 0), V("M30 66H38L36 98H26Z", "k", 90, 0), V("M56 52H70L66 98H54Z", "w", 90, 0), V("M86 44H98L96 98H84Z", "w", 90, 0), V(quad(56, 78, 94, 84), "k", 0, 90), ln("M7 66L2.500 36", 5, "k", 80), V("M-1 26L6 25L10 46L3 47Z", "l", 80, 0), V(quad(2, 60, 44, 68), "l", 0, 90), V("M48 42L104 28V46L50 58Z", "o", -13, 90, .8), V("M44 37L106 21.500V29.500L45.500 44.500Z", "l", -14, 90, .6), V("M58 32L82 26L83 20L59 26Z", "w", -14, None), V("M59 26L70 20L82 17L83 20L59 27Z", "h", -14, None), V("M92 24V15H100V22Z", "e", 0, None), ln("M96 16L103 2", 2.6, "h", 60), V(quad(3, 95, 104, 103), "w", 0, 90)],
    # a palette
    drawing=[*[q for l in (turnp([V(quad(-2.600, -20, 2.600, 40), "o", 90, (0, 180)), V(quad(-3.600, -30, 3.600, -20), "s", 90, (0, 180)), V("M-3.600 -30C-6 -38 -2 -46 1 -50C5 -44 5 -36 3.600 -30Z", k, 90, 0)], a, at=(0, 0), mv=(x, y)) for k, a, x, y in (("k", 28, 74, 46), ("w", 46, 78, 58))) for q in l], V("M50 24C78 20 104 38 104 64C104 90 76 104 46 102C18 100 2 84 4 62C6 40 24 28 50 24Z", "l", -8, 90, .8), X(ell(80, 76, 8, 6.5)), *[V(ell(x, y, a, b), k, w_, 60, .7) for x, y, a, b, k, w_ in ((24, 56, 8, 7, "c", 30), (42, 41, 8, 6.5, "o", 0), (22, 76, 7.5, 6.5, "b", 60), (40, 88, 8, 6, "g", 0), (60, 90, 7, 5.5, "h", 0), (63, 37, 7, 5.5, "e", 0))]],
    # a rolling pin and a spoon
    recipes=[*turnp([V(quad(-3.4, -14, 3.4, 56), "l", 90, (0, 180)), V("M0 -54C11 -54 16 -44 15 -33C14 -21 7 -13 0 -12C-7 -13 -14 -21 -15 -33C-16 -44 -11 -54 0 -54Z", "l", 90, (0, 180), .8), V("M0 -49C8 -49 11.500 -41 11 -33C10 -24 5 -18 0 -17C-5 -18 -10 -24 -11 -33C-11.500 -41 -8 -49 0 -49Z", "o", 90, 0, 1)], -43, at=(0, 0), mv=(52, 50)), *turnp([*[V(m, "k", 90, (0, 180)) for m in ("M-4 -34L-5 -52C-5 -58 5 -58 5 -52L4 -34Z", "M-4 34L-5 52C-5 58 5 58 5 52L4 34Z")], V(rr(-12, -37, 24, 74, 5), "m", 90, (0, 180), .9), *[V(quad(-12, y, 12, y + 3), "w", 0, (0, 180)) for y in (-29, 26)]], 43, at=(0, 0), mv=(54, 54))],
)
THINGS_.update(
    # a coffee mill
    coffee=[V(quad(14, 92, 94, 103), "k", 0, 90), V("M24 56H84L87 93H21Z", "o", 0, 90, .8), V(quad(34, 68, 74, 86), "l", 0, 90, .8), V(disc(54, 77, 4.6), "k", 0, 60), V(quad(18, 48, 90, 57), "w", 0, 90), V("M28 28H80C80 40 68 48 54 48S28 40 28 28Z", "k", 0, (0, 180)), V(quad(24, 23, 84, 30), "e", 0, None), ln("M54 24V12L88 9", 5, "e"), V("M84 -1C84 -5 94 -5 94 -1L92 10H86Z", "l", 90, (0, 180)), V(disc(54, 12, 4.5), "k", 0, None)],
    # a small stage
    tickets=[V(BOARD, "w", 90, (0, 180), .8), V("M18 88V48C18 26 34 13 54 13S90 26 90 48V88Z", "b", 0, 270), V(disc(64, 38, 9), "h", 0, 60), IN("M18 88V70C34 60 44 72 58 66S82 62 92 70V88Z", "g", 0, 90, 1, "M18 88V48C18 26 34 13 54 13S90 26 90 48V88Z"),
             *[IN(put_(d, 108 if m else 0, 0, mirror=bool(m)), k, 90, 180 if m else 0, .9, "M18 88V48C18 26 34 13 54 13S90 26 90 48V88Z") for m in (0, 1) for d, k in (("M10 0L30 0C32 40 26 60 20 74L20 92L10 92Z", "c"), ("M28 0L42 0C42 34 34 58 21 74C27 60 31 40 28 0Z", "c"), ("M40 0L54 0L54 16C48 40 36 60 21 74C35 58 42 34 40 0Z", "c"), ("M18 74L24 72L30 92L10 92Z", "c"))], *[V(ln_, "m", 0, None) for ln_ in (L("M17 75L26 70", "a", 3), L("M91 75L82 70", "a", 3))], *[IN(f"M{x} 0H{x + 12}V{y}C{x + 12} {y + 8} {x} {y + 8} {x} {y}Z", "c", 90, 90, 1, "M18 88V48C18 26 34 13 54 13S90 26 90 48V88Z") for i, (x, y) in enumerate(((18, 34), (30, 24), (42, 19), (54, 19), (66, 24), (78, 34)))], V(poly((18, 86), (90, 86), (100, 98), (8, 98)), "o", 0, 270), V(quad(6, 97, 102, 104), "k", 0, 90), *[q for a, k, x, y in ((-16, "l", 48, 78), (9, "h", 60, 82)) for q in turnp([V("M-24 -12H24V-4C18 -4 18 4 24 4V12H-24V4C-18 4 -18 -4 -24 -4Z", k, 0, 90, .5), ln("M10 -9V9", 1.300, "e"), V(star5(-5, .5, 7.5, 3.200), "w", 0, None)], a, at=(0, 0), mv=(x, y))]],
    # a lantern
    flashlight=[ln("M36 22C36 -4 72 -4 72 22", 4, "k", 0), V(poly((40, 16), (68, 16), (88, 32), (20, 32)), "w", 0, 90), V(quad(24, 32, 84, 92), "q", 90, None), V("M54 40C66 46 78 60 76 92H32C30 60 42 46 54 40Z", "h", 90, None), V(quad(46, 68, 62, 92), "m", 90, (0, 180)), ln("M54 68V62", 2, "e"), V("M54 43C62 52 63 58 61 62C59 67 49 67 47 62C45 58 47 52 54 43Z", "o", 90, 90), V("M54 53C57.500 57 58 60 56.500 62.500C55 64.500 53 64.500 51.500 62.500C50 60 50.500 57 54 53Z", "h", 90, None), *[V(quad(x, 32, x + 6, 92), "k", 90, (0, 180)) for x in (22, 80)], V(quad(16, 30, 92, 36), "k", 0, 90), V(quad(16, 91, 92, 102), "w", 0, 90)],
    # a compass rose
    compass=[V(OCT, "w", 0, 60, .5), *[V(poly(spot(54, 53, 51, 22.5 + 45 * i), spot(54, 53, 51, 67.5 + 45 * i), spot(54, 53, 44, 67.5 + 45 * i), spot(54, 53, 44, 22.5 + 45 * i)), "w", 45 + 45 * i, 45 * i - 45, .9) for i in range(8)], V(disc(54, 53, 40), "m", 0, 60, .5), V(disc(54, 53, 36.500), "a", 0, 60), *[q for a in (45, 135, 225, 315) for q in (V(poly((54, 53), spot(54, 53, 11, a - 45), spot(54, 53, 30, a)), "l", a - 90, None), V(poly((54, 53), spot(54, 53, 30, a), spot(54, 53, 11, a + 45)), "k", a - 90, None))], *[q for a in (0, 90, 180, 270) for q in (V(poly((54, 53), spot(54, 53, 13, a - 45), spot(54, 53, 40, a)), "h", a - 90, a + 90, .5), V(poly((54, 53), spot(54, 53, 40, a), spot(54, 53, 13, a + 45)), "c" if a == 0 else "w", a - 90, None))], V(disc(54, 53, 4.5), "e", 0, None)],
    # a copying press
    scanner=[ln("M12 16L96 9", 5.4, "k", -5), V(disc(10, 16, 8.5), "l", 0, 60), V(disc(98, 9, 8.5), "l", 0, 60), V(quad(49, 10, 59, 66), "m", 90, (0, 180)), *[ln(f"M49.500 {y + 4}L58.500 {y}", 2, "w") for y in (22, 28, 34, 56, 62)], *[V(quad(x, 36, x + 8, 92), "w", 90, (0, 180)) for x in (14, 86)], *[V(disc(x, 34, 5.5), "w", 0, 60) for x in (18, 90)], V("M12 40H96V51C80 51 74 56 68 56H40C34 56 28 51 12 51Z", "w", 0, 90), V("M44 64H64L68 72H40Z", "k", 0, 90), V(quad(24, 71, 84, 80), "o", 0, 90), V(poly((16, 80), (92, 80), (100, 90), (8, 90)), "h", 0, None), *[ln(f"M{a} {y}H{b}", 1.5, "k") for y, a, b in ((84, 26, 82), (87.500, 24, 70))], V(quad(4, 90, 104, 103), "k", 0, 90)],
    # a key
    passwords=turnp([V("M49 40H59V102C59 105 49 105 49 102Z", "o", 90, (0, 180)), V(quad(59, 82, 76, 90), "o", 0, 90), V(quad(59, 93, 72, 100), "o", 0, 90), V(quad(70, 78, 76, 90), "l", 90, 0), V(rr(45, 40, 18, 7, 3), "w", 0, (0, 180)), V(rr(46, 52, 16, 5, 2), "w", 0, (0, 180)), *[V(disc(x, y, 14.500), "l", a, 60) for x, y, a in ((40, 26, 40), (68, 26, -40), (54, 12, 90))], V(disc(54, 26, 11), "l", 0, None), *[X(disc(x, y, 7)) for x, y in ((39, 26), (69, 26), (54, 11))], V(disc(54, 27, 5), "u", 0, None)], 40, at=(54, 54)),
    # a knight's shield
    security=[V(SHIELD, "k", 90, 60), *[IN(d, k, a, b, .9, "M14 16.500C28 18 42 15.500 54 10C66 15.500 80 18 94 16.500C95 50 86 78 54 97C22 78 13 50 14 16.500Z") for d, k, a, b in ((quad(0, 0, 54, 50), "u", 45, 45), (quad(54, 0, 108, 50), "m", -45, 45), (quad(0, 50, 54, 108), "q", -45, 45), (quad(54, 50, 108, 108), "u", 45, 45))], ln("M54 11V96M15 50H93", 2.4, "e"), V(disc(54, 50, 15), "k", 0, 60), V(disc(54, 50, 11), "l", 0, 60), V(disc(54, 50, 4.6), "e", 0, None), *[V(disc(*spot(54, 50, 11.500 + 1.500, q), 1.5), "m", 0, None) for q in range(0, 360, 60)]],
    # a jointed robot
    assistant=[*[V(quad(x, 86, x + 12, 97), "k", 90, (0, 180)) for x in (36, 60)], *[V(rr(x, 95, 20, 9, 3), "w", 0, 90) for x in (32, 57)], ln("M26 54L12 66L14 80", 7, "k", 60), ln("M82 54L98 44L95 26", 7, "k", -60), V(disc(14, 82, 6.5), "l", 0, 60), V(disc(95, 23, 6.5), "l", 0, 60), *[V(disc(x, y, 5.4), "o", 0, 60) for x, y in ((12, 66), (98, 44), (25, 54), (83, 54))], V(rr(27, 46, 54, 42, 5), "o", 0, 90, .8), V(rr(36, 55, 36, 20, 3), "w", 0, None), *[V(disc(x, 65, 4.2), k, 0, None) for x, k in ((44, "l"), (54, "m"), (64, "c"))], V(quad(47, 38, 61, 47), "k", 90, (0, 180)), V(rr(30, 10, 48, 31, 6), "l", 0, 90, .8), *[V(disc(x, 24, r_), k, 0, None) for x in (43, 65) for r_, k in ((6.4, "h"), (3.6, "e"))], V(rr(43, 33.500, 22, 3.6, 1.8), "e", 0, None), ln("M54 10V3", 3, "k"), V(disc(54, 2.500, 3.6), "c", 0, None)],
    # a glass, and burl large under it
    search=turnp([V("M48 70H60L62 100C62 107 46 107 46 100Z", "l", 90, (0, 180)), V(quad(45, 66, 63, 73), "k", 0, (0, 180)), V(disc(54, 35, 34), "w", 0, 60), V(disc(54, 35, 26.500), "m", 0, None), V(disc(54, 35, 25), "s", 0, 60, .5), IN("M36 16C46 8 62 8 70 16C58 14 46 18 36 28Z", "h", -20, None, 1, disc(54, 35, 25))], -42, at=(54, 54), mv=(0, 3)),
    # a bucket let down into the well
    downloads=[V(ell(54, 78, 45, 11), "w", 0, 60), V(ell(54, 77.500, 38, 7.500), "e", 0, None), *[V(quad(x, 26, x + 8, 80), "w", 90, (0, 180)) for x in (17, 83)], ln("M88 41H101V52", 3.6, "e"), V(quad(97, 50, 105, 61), "l", 90, (0, 180)), V(quad(22, 36, 86, 46), "o", 0, (90, 270)), *[ln(f"M{x} 46L{x + 3} 36", 2.4, "m", 80) for x in (47, 51.500, 56)], ln("M54 45V54", 3, "m", 90), ln("M39.500 68L54 53.500L68.500 68", 2.2, "e"),
               V(poly((38, 68), (70, 68), (66, 96), (42, 96)), "p", 90, (0, 180)), *[ln(f"M{x} 69L{54 + (x - 54) * .75} 96", 1.1, "w") for x in (46, 54, 62)], V(poly((38.800, 74), (69.200, 74), (68.700, 78), (39.300, 78)), "e", 0, None), V(ell(54, 68, 16, 3), "k", 0, None),
               *[IN(quad(9 + 11.250 * q, 70, 20.250 + 11.250 * q, 108), "olowlolo"[q], 90, 90, .7, "M9 78C9 93 99 93 99 78L96 97C94 107 14 107 12 97Z") for q in range(8)], IN("M0 88C20 99 88 99 108 88L108 92.500C88 103.500 20 103.500 0 92.500Z", "e", 0, None, 1, "M9 78C9 93 99 93 99 78L96 97C94 107 14 107 12 97Z"), V("M9 77C9 92 99 92 99 77L99 81C99 96 9 96 9 81Z", "w", 0, 90),
               V("M54 2L104 28L99 34H9L4 28Z", "k", 0, 90), *[IN(poly((54, 2), (54 + a * 1.3, 40), (54 + b * 1.3, 40)), k, 90, 90, .7, "M54 6L94 27L14 27Z") for a, b, k in ((-52, -30, "w"), (-30, -9, "o"), (-9, 9, "w"), (9, 30, "o"), (30, 52, "w"))]],
    # a ladder into a cloud
    cloud=[V(ROUND, "w", 0, 60), V(disc(54, 53, 43.500), "m", 0, None), V(disc(54, 53, 42), "a", 0, 270), IN("M0 84C30 70 60 78 108 76V108H0Z", "g", 0, 90, 1, disc(54, 53, 42)), IN("M0 92C40 80 70 90 108 84V108H0Z", "G", 0, 90, 1, disc(54, 53, 42)), *[ln(d, 3.6, "o", 80) for d in ("M36 90L48 44", "M52 90L60 44")], *[ln(f"M{f(36 + 12 * k_)} {f(90 - 46 * k_)}L{f(52 + 8 * k_)} {f(90 - 46 * k_)}", 3, "l") for k_ in (.12, .30, .48, .66, .84)], V("M22 50C12 50 12 36 22 35C22 24 36 20 42 27C48 14 68 16 70 29C80 24 92 32 88 42C92 50 84 54 78 52Z", "s", 0, 90, .8), *[IN(d, "h", a, 90, .5, "M22 50C12 50 12 36 22 35C22 24 36 20 42 27C48 14 68 16 70 29C80 24 92 32 88 42C92 50 84 54 78 52Z") for d, a in (("M36 30C42 14 70 12 72 30C70 40 58 44 48 40C42 40 38 36 36 30Z", -20), ("M12 40C14 30 24 26 34 32C38 40 30 46 22 45Z", 10))]],
    # a house for birds
    home=[V(quad(48, 88, 60, 106), "k", 90, (0, 180)), V("M54 12L92 46V92H16V46Z", "o", 90, 90, .8), ln("M35 34V91M73 34V91", 1.2, "w"), V(disc(54, 52, 16), "l", 0, 60), V(disc(54, 52, 12), "e", 0, None), V(rr(49, 74, 10, 10, 5), "l", 0, 60), V(disc(54, 79, 2.4), "k", 0, None), V("M54 2L2 48L9 57L54 17Z", "w", -41, 45), V("M54 2L106 48L99 57L54 17Z", "k", 41, 135), V(quad(10, 88, 98, 96), "w", 0, 90)],
    # two dolls that fit into each other
    people=[*doll(39, 52, 1.0, "w", "l", "m", "k"), *doll(82, 71, .64, "u", "o", "h", "w")],
    # a small tree in its tray
    plants=[V("M44 84C52 74 40 66 46 56C52 48 66 50 70 38L77 41C76 54 62 58 60 64C58 72 66 76 68 84Z", "w", 80, 0), ln("M50 58C40 54 32 54 27 50", 5, "w", 20), ln("M62 62C72 64 80 64 86 62", 4, "w", 0), pad(27, 48, 23, 15), pad(86, 62, 19, 12), pad(64, 34, 29, 20), pad(58, 18, 17, 11, "g"), V("M20 86C30 78 76 77 88 86Z", "g", 0, 90), V("M10 84H98L92 98H16Z", "k", 0, 90), V(quad(7, 82, 101, 88), "k", 0, 90), *[V(quad(x, 97, x + 12, 103), "e", 0, None) for x in (22, 74)]],
    # a bed
    sleep=[V("M14 60V28C24 8 84 8 94 28V60Z", "w", 0, 90, .8), V(disc(54, 29, 11.500), "b", 0, None), V("M57 20C49 21 46 29 50 35C53 39 59 39 62 36C57 36 53 32 54 27C54 24 55 22 57 20Z", "h", 60, None), *[V(q_, "k", 90, (0, 180)) for q_ in (quad(9, 22, 18, 90), quad(90, 22, 99, 90))], *[V(disc(x, 18, 6.4), "l", 0, 60) for x in (13.500, 94.500)], *[V(f"M{x} 58C{x - 3} 46 {x + 33} 46 {x + 30} 58Z", "h", 0, 90, .6) for x in (21, 57)], V(poly((19, 56), (89, 56), (97, 88), (11, 88)), "m", 0, None),
           *[V(poly((19 + 14 * i - 2 * j * (1 - i / 2.5) , 58 + 10 * j), (19 + 14 * (i + 1) - 2 * j * (1 - (i + 1) / 2.5), 58 + 10 * j), (19 + 14 * (i + 1) - 2 * (j + 1) * (1 - (i + 1) / 2.5), 68 + 10 * j), (19 + 14 * i - 2 * (j + 1) * (1 - i / 2.5), 68 + 10 * j)), "bpslm"[(i * 2 + j * 3) % 5], 90 * ((i + j) % 2), 90, .6) for j in range(3) for i in range(5)], V("M8 100V82C30 74 78 74 100 82V100Z", "w", 0, 90, .8), *[V(quad(x, 74, x + 9, 104), "k", 90, (0, 180)) for x in (4, 95)], *[V(disc(x, 72, 6.4), "l", 0, 60) for x in (8.500, 99.500)]],
    # a water lily, laid in a fan
    calm=[*[V(poly((54, 94), spot(54, 94, 69, a), spot(54, 94, 69, a + 10)), "wk"[(a // 10) % 2], a - 85, None) for a in range(-50, 50, 10)], V(FAN_IN, "a", 0, 90, .7), IN("M0 0H108V46C80 50 30 48 0 52Z", "s", 0, None, 1, FAN_IN), *[IN(d, k, a, 90, .8, FAN_IN) for d, k, a in ((ell(27, 61, 14, 4.500), "G", 0), (ell(82, 60, 14, 4.500), "g", 0), (ell(55, 66, 20, 5), "G", 0))], *[V(put_("M0 0C-8 -8 -8 -20 0 -29C8 -20 8 -8 0 0Z", 54.5, 64, a, s_ * .92), k, a - 90, a + 90, .8) for a, s_, k in ((-74, .92, "p"), (74, .92, "p"), (-52, 1.02, "h"), (52, 1.02, "h"), (-28, 1.05, "p"), (28, 1.05, "p"), (0, 1.08, "h"))], V("M42.500 63C46 55 63 55 66.500 63C61 68 48 68 42.500 63Z", "p", 0, 90), V(disc(54, 93, 5.5), "l", 0, 60)],
    # a racket and a ball
    sports=[*turnp([V(quad(49, 74, 59, 88), "o", 90, (0, 180)), V("M40 58C44 66 48 70 49 78H59C60 70 64 66 68 58L64 54L54 68L44 54Z", "w", 90, 90), V(ell(54, 32, 29, 34), "w", 0, 60), V(ell(54, 32, 26, 31), "m", 0, None), V(ell(54, 32, 24, 29), "o", 0, 60), X(ell(54, 32, 21, 26)), *[IN(quad(x, 0, x + 1.500, 70), "h", 90, None, 1, ell(54, 32, 22.500, 27.500)) for x in (38, 45.500, 53.200, 61, 68.500)], *[IN(quad(20, y, 90, y + 1.500), "h", 0, None, 1, ell(54, 32, 22.500, 27.500)) for y in (12, 20, 28, 36, 44, 52)], V(rr(47.500, 84, 13, 32, 3), "k", 90, (0, 180)), *[ln(f"M48.500 {y + 3}L59.500 {y}", 1.6, "l") for y in (90, 97, 104)]], 40, at=(54, 54), mv=(1, -3)), V(disc(86, 84, 15), "l", 0, 60), ln("M76 74C84 78 86 88 82 97M97 74C90 80 90 90 95 95", 2, "h")],
    # a carrier with tools
    work=[ln("M30 66L22 20", 6, "o", 80), V("M8 14C12 8 22 8 26 11L38 10L39 22L26 23C20 24 12 24 8 26Z", "s", 0, None), V("M66 66L74 26L97 30L88 66Z", "s", 80, 0), V("M72 8C84 4 102 10 103 20C104 32 94 36 88 34L73 30C68 24 67 12 72 8Z", "w", 0, 90), X("M80 15C88 13 95 17 95 22C94 27 88 27 84 25L79 23C77 20 78 16 80 15Z"), V(quad(49, 58, 59, 66), "s", 90, None), V("M47 54L46 34C46 26 62 26 62 34L61 54Z", "p", 90, (0, 180)), V(quad(46.500, 52, 61.500, 58), "k", 0, (0, 180)), V(quad(2, 62, 106, 72), "w", 0, 90), V(poly((4, 72), (104, 72), (98, 102), (10, 102)), "o", 0, 90, .9), ln("M8 87H100", 1.4, "w"), *[V(poly((x, 62), (x + 9, 62), (x + 9 - s_, 102), (x - s_, 102)), "k", 90, (0, 180)) for x, s_ in ((4, -5), (95, 5))], V(rr(38, 78, 32, 9, 4.5), "e", 0, None)],
    # a box with a bow
    gifts=[V(poly((54, 104), (10, 86), (10, 46), (54, 62)), "l", 20, 180, .8), V(poly((54, 104), (98, 86), (98, 46), (54, 62)), "o", -20, 0, .8), V(poly((54, 60), (6, 42), (54, 26), (102, 42)), "m", 0, 270, .5), V(poly((54, 60), (6, 42), (6, 52), (54, 71)), "l", 20, 90), V(poly((54, 60), (102, 42), (102, 52), (54, 71)), "o", -20, 90), V(poly((26, 49.500), (34, 52.500), (34, 95.800), (26, 92.500)), "c", 90, None), V(poly((74, 52.500), (82, 49.500), (82, 92.500), (74, 95.800)), "c", 90, None), V(poly((26, 49.500), (34, 52.500), (82, 35.300), (74, 32.700)), "c", -20, None), V(poly((74, 52.500), (82, 49.500), (34, 32.700), (26, 35.300)), "c", 20, None),
           V("M54 42C40 44 24 34 24 20C24 8 38 8 46 20C50 27 53 34 54 42Z", "c", 50, 200), V("M54 42C68 44 84 34 84 20C84 8 70 8 62 20C58 27 55 34 54 42Z", "c", -50, -20), V("M51 38C42 36 32 28 32 21C33 16 40 18 45 25C48 30 50 34 51 38Z", "e", 50, None), V("M57 38C66 36 76 28 76 21C75 16 68 18 63 25C60 30 58 34 57 38Z", "e", -50, None), V(rr(46, 33, 16, 13, 5), "c", 90, (0, 180))],
    # a board with pegs that move over
    tasks=[V("M4 14C4 10 7 8 10 8H98C101 8 104 10 104 14V26C104 30 101 32 98 32H10C7 32 4 30 4 26Z", "w", 0, 90, .8), *[q for i, (x, k, y) in enumerate(((20, "o", 0), (54, "m", 5), (88, "l", -1))) for q in [ln(f"M{x} 24L{x - 4} {48 + y}M{x} 24L{x + 4} {48 + y}", 2, "h", 90), V(poly((x - 7, 42 + y), (x + 7, 42 + y), (x + 15, 53 + y), (x + 15, 98 + y), (x - 15, 98 + y), (x - 15, 53 + y)), k, 90, 60, .8), V(disc(x, 51 + y, 3.2), "e", 0, None), V(disc(x, 20, 5.4), "k", 0, 60), V(disc(x, 20, 3), "l", 0, None), *([V(L(f"M{x - 8} {77 + y}L{x - 2} {84 + y}L{x + 8.5} {69 + y}", "a", 5), "e", 0, None)] if i < 2 else [])]]],
    # a round table and its chairs
    meetings=[*[q for a in (0, 90, 180, 270) for q in turnp([V(rr(39, 4, 30, 24, 7), "l", 90, 270, .8), V("M36 13C36 3 44 0 54 0S72 3 72 13L68 13C68 7 62 5 54 5S40 7 40 13Z", "k", 0, 270)], a, at=(54, 52))], V(disc(54, 52, 33), "k", 0, 60), V(disc(54, 52, 30.500), "m", 0, None), *fan(54, 52, 28.500, 16, ("u", "w"), 0, 0, 1), V(disc(54, 52, 11), "m", 0, None), *fan(54, 52, 9.500, 8, ("o", "w"), 0, 22.5, 0)],
)


def inlay(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); c, a = laid(THINGS_[job], n); return done(c, np.clip(blur(a, .30 * n / 108), 0, 1), px)


STYLE = dict(name="Inlaid Wood", halo=.95, has=tuple(THINGS_), draw=inlay)
