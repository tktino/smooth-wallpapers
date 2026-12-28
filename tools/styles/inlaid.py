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
             g=("#7FAE74", "#568A5A", "#315C40", .20, 8.0, .75, ""),       # stained green
             b=("#5E9CBC", "#37759C", "#1D4B6E", .20, 8.0, .75, ""),       # stained blue
             s=("#C9D3CF", "#A3B1B0", "#74868A", .06, 10.0, .45, "curl"),  # harewood: sycamore turned silver gray
             a=("#8CC4D2", "#4A93B0", "#1F5877", .05, 12.0, .35, "curl"),  # curly maple, stained blue: water
             q=("#FBE3AE", "#E2B66E", "#A8702F", .05, 11.0, .40, "curl"),  # curly maple
             G=("#97B96C", "#5B8A49", "#26492F", .05, 7.0, .8, "burl"),    # stained burl: leaves
             u=("#D79A5B", "#A8683A", "#5A3019", .05, 7.0, .8, "burl"))    # walnut burl
SIZE = .945


LESS = dict(health=.955)                                                   # this one reaches farther out than the others


def shape(d, n, less=1):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE * less, move=(0, -1.4))], n)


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


def laid(parts, n, less=1):
    u = n / 108; flat = []
    for o in parts: flat += o if isinstance(o, list) else [o]
    ms = [shape(o[1], n, less) for o in flat]; a = np.zeros((n, n), np.float32); c = np.zeros((n, n, 3), np.float32) + hx("#2A1810"); y, x = np.mgrid[:n, :n].astype(np.float32) / n; joint = np.zeros((n, n), np.float32)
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
vio = lambda d: G([F(d) if isinstance(d, str) else d], turn=38, at=(0, 0), size=.83, move=(52, 48.5))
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
THINGS_ = dict(
    # a telephone for the wall: bells, horn, receiver on its hook, crank, and a slope to write on
    phone=[V(L("M17 78C17 96 30 98 38 90", "a", 2.6), "e", 45, None), V(L("M18 38H34", "a", 4.5), "e", 0, None), V(L("M78 47H94V60", "a", 4), "e", 0, None), V(ell(94, 64, 4.8, 7), "c", 90, (0, 180)), V("M30 14L78 14L78 92C78 101 66 106 54 106C42 106 30 101 30 92Z", "w", 90, (0, 180), .7), V(poly((34, 16), (74, 16), (74, 72), (34, 72)), "o", 90, 0, .7), V(poly((27, 12), (81, 12), (78, 18), (30, 18)), "c", 0, 90),
           V(L("M54 12V4", "a", 2.6), "e", 90, None), V(disc(54, 3.6, 2.8), "e", 0, None), *[V(f"M{x - 9.5} 12C{x - 9.5} -2 {x + 9.5} -2 {x + 9.5} 12Z", "q", 0, (0, 180), .8) for x in (41, 67)], V(disc(54, 43, 14), "c", 0, 60), *fan(54, 43, 11.5, 12, ("e", "w"), 0, 0, 0), V(disc(54, 43, 5.6), "e", 0, None), V(poly((32, 70), (76, 70), (84, 83), (24, 83)), "o", 0, 270), V(poly((24, 83), (84, 83), (84, 88), (24, 88)), "w", 0, 90),
           V("M11.500 38C9 38 7 35 7 31L7 27L27 27L27 31C27 35 25 38 22.500 38L21.500 62C24 64 26 67 27 72L7 72C8 67 10 64 12.500 62Z", "e", 90, (0, 180), .5), V(poly((6, 72), (28, 72), (28, 78), (6, 78)), "c", 0, (0, 180)), V(poly((12.2, 46), (21.8, 46), (21.6, 50), (12.4, 50)), "m", 0, (0, 180))],
    # two birds in conversation
    messages=[V(L("M13 84C32 79 52 86 95 81", "a", 5.4), "w", 0, 90), V(leaf(50, 84, 58, 19, 5), "G", 58, 150), V(leaf(56, 82, 108, 16, 4.4), "g", 108, 150), *[V(L(d, "a", 2), "e", 90, None) for d in ("M29 74V82", "M34 72V82", "M78 74V82", "M73 72V82")], *bird(False, "b", "c", "b", ("e", "s")), *bird(True, "w", "o", "w", ("q", "c"))],
    # a lake, laid in an oval
    photos=[*[IN(d, "w", a, b, .8, OV) for d, a, b in (("M54 54L-20 -20H128Z", 0, 270), ("M54 54L128 -20V128Z", 90, 0), ("M54 54L128 128H-20Z", 0, 90), ("M54 54L-20 128V-20Z", 90, 180))], V(ell(54, 54, 46.6, 37.6), "m", 0, None), V(OI, "h", 0, 270, .6), IN("M0 0H108V32C80 28 60 36 0 30Z", "s", 0, None, 1, OI), IN("M0 28C40 34 70 26 108 32V37C70 33 40 39 0 34Z", "q", 0, None, 1, OI), IN(disc(72, 39, 6.8), "c", 0, 90, .5, OI),
            IN("M22 60L53 30L62 39L66 37L88 60Z", "s", 60, 20, .9, OI), IN("M53 30L62 39L58.500 43L54 38.500L49 44L44 38.700Z", "h", 60, None, 1, OI), IN("M52 60L82 40L112 60Z", "b", -30, 30, 1, OI), IN("M0 60C20 50 40 54 60 60Z", "g", -8, 90, 1, OI), IN("M0 59H108V80H0Z", "a", 0, 90, .8, OI), *[IN(ell(x, y, w, 1.3), "q", 0, None, 1, OI) for x, y, w in ((72, 62.5, 8), (74, 67, 6), (71, 71.5, 4))], IN("M0 76C24 68 50 78 108 74V100H0Z", "o", -4, 90, 1, OI), IN("M0 84C30 76 60 88 108 82V100H0Z", "g", 4, 90, 1, OI),
            IN("M25 82C28 70 27 60 26 48L32 48C31 60 32 72 36 83Z", "e", 86, None, 1, OI), V("M29 23C36 19 43 25 42 31C48 34 48 43 42 46C40 53 30 55 26 51C18 53 12 46 15 40C11 33 17 26 22 28C23 25 26 23 29 23Z", "G", 0, 60, .8)],
    # a finger post on its hill: to the peaks, to the water
    maps=[V("M47 9L54 1L61 9L61 98L47 98Z", "w", 90, (0, 180), .8), V("M16 14L84 11L103 24L85 37L16 36Z", "o", -1, 90, .8), V("M22 33L34 18L40 25L45 20L55 33.500Z", "w", 60, 20), V("M34 18L40 25L36.500 25.500L34 23L31 26L28.800 24.500Z", "h", 60, None), V("M92 44L24 42L5 54L23 67L92 65Z", "c", 1, 90, .8), *[V(L(f"M48 {y}C53 {y - 5} 57 {y - 5} 62 {y}C67 {y + 5} 71 {y + 5} 76 {y}", "a", 3.2), "a" if y < 55 else "h", 0, None) for y in (50, 58)], *[V(disc(x, y, 1.9), "e", 0, None) for x, y in ((66, 18), (66, 31), (39, 48), (39, 60))], V("M12 105C24 92 42 90 46 91L48.500 86L50.500 91L54 84.500L56.500 91L60 87L62 91C72 91 86 93 96 105Z", "G", 0, 90)],
    # two dice and a row of days with a peg
    calendar=[V("M5 80L12 71L96 71L103 80Z", "o", 0, 270, .6), V("M5 80H103V101C103 103 102 104 100 104H8C6 104 5 103 5 101Z", "w", 0, 90, .8), *[[V(poly((x, 30), (x + 5, 20), (x + 38, 20), (x + 43, 30)), "h", 0, 270, .5), V(poly((x, 30), (x + 43, 30), (x + 43, 76), (x, 76)), k, w, 60, .55), *v] for x, k, w, v in ((9.5, "m", 0, [V(two(31, 53, 1.12), "e", 0, None)]), (55.5, "q", 90, [*eight(77, 53), V(disc(77, 46.2, 4.5), "q", 90, None), V(disc(77, 60, 5.4), "q", 90, None)]))], *[V(disc(17 + 12.3 * i, 92, 3), "e", 0, None) for i in range(7)], V(disc(17 + 12.3 * 3, 92, 5), "c", 0, 60)],
    clock=[V("M2 92C2 84 14 84 20 74C28 58 28 12 54 12S80 58 88 74C94 84 106 84 106 92V94H2Z", "w", 0, 90), V(rr(0, 92, 108, 11, 3), "c", 0, 90), *fan(54, 47, 27, 12, ("m", "o"), 0, 0, 0), V(disc(54, 47, 17), "m", 20, 60), V(L("M54 48V34M54 48L63 53", "a", 4.4), "e", 0, None), V(F("M30 84C38 74 70 74 78 84Z"), "o", 0, 270)],
    music=[V(vio("M-5.5 -56H5.5V6H-5.5Z"), "e", 90, None), V(vio("M-8 -62C-8 -68 8 -68 8 -62L6 -48H-6Z"), "w", 90, 90), *[V(vio(L(f"M{-a} {b}H{a}", "a", 4)), "w", 0, None) for a, b in ((14, -59), (13, -51))], V(vio("M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z"), "c", 90, 60), V(vio(F("M0 -20H40V70H0Z", clip="M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z")), "o", 90, 60), V(vio("M-5.500 -30H5.500L6.500 16H-6.500Z"), "e", 90, None), V(vio(box(-10, 24, 20, 4)), "m", 0, None), V(vio("M-5 36H5L8 54H-8Z"), "e", 90, None), *[V(vio(L(f"M{a * 14} 16C{a * 10} 22 {a * 18} 28 {a * 14} 34", "a", 2.8)), "e", 90, None) for a in (-1, 1)]],
    # a wheel barometer: fair on the right, rain on the left
    weather=[V(BARO, "c", 90, (0, 180), .8), IN("M54 -5V110H-5V-5Z", "c", 84, 180, .9, BARO), V("M49.500 11H58.500V33H49.500Z", "h", 90, None), V(L("M54 31V18", "a", 2.4), "c", 90, None), V(disc(54, 31, 2.7), "c", 0, None), V(disc(54, 71, 30.5), "e", 0, None), V(disc(54, 71, 28.6), "h", 0, 60, .5), *[V(L(f"M{f(spot(54, 71, 24.4, q)[0])} {f(spot(54, 71, 24.4, q)[1])}L{f(spot(54, 71, 27.4, q)[0])} {f(spot(54, 71, 27.4, q)[1])}", "a", 1.5), "e", 90 + q, None) for q in range(-135, 136, 30)], 
             *[V(put_("M0 -7.500L2.600 -12.500L-2.600 -12.500Z".replace("-7.500", "-13.500").replace("-12.500", "-8"), 66, 68, q), "o", q + 90, None) for q in range(0, 360, 45)], V(disc(66, 68, 7), "o", 0, 60), V("M35 73C31 73 29 70 30 67C30 64 33 62 36 63C37 58 45 58 46 63C50 63 51 68 49 71C48 73 47 73 45 73Z", "s", 0, 90), *[V(L(f"M{x} 77L{x - 2} 82", "a", 2.2), "b", 0, None) for x in (35.5, 41, 46.5)], V(poly((52.4, 77), (55.8, 78), (62, 48)), "e", 90, None), V(disc(54, 78, 3.2), "e", 0, None)],
    # a plane, and the shaving that comes out of it
    settings=turnp([V(L("M43 60C32 58 24 48 28 37C32 27 46 27 48 37C49 45 39 47 38 40", "a", 6), "q", 20, None), V("M62 58L86 13L95 17L75 60Z", "s", -63, 0, .7), V("M74 60L93 24L99 28L84 60Z", "c", -63, 20), V("M9 60C9 50 16 44 11 33C9 27 14 22 20 25C28 30 29 48 28 60Z", "w", 80, 0), V("M4 58H104V84H4Z", "o", 0, 90, .8), V("M4 79H104V87H4Z", "w", 0, 90, .8), V("M44 58H72L58 79H54Z", "e", 0, None), V("M60 58H72L58.500 79H56Z", "s", -58, None)], -8, mv=(-1, 2)),
    # a mortar with sage
    health=[V(L("M34 44C30 30 28 20 22 6", "a", 2.4), "g", 70, None), *[V(leaf(x, y, a, l, w), k, a, a + 60, .8) for x, y, a, l, w, k in ((31, 32, -150, 24, 6, "G"), (31, 32, -30, 19, 5.4, "g"), (28, 21, -165, 20, 5.4, "g"), (28, 21, -42, 18, 5, "G"), (23, 9, -95, 9, 3.6, "g"))], V(ell(48, 42, 37, 9.5), "w", 0, 90, .6), V(ell(48, 42, 31.5, 6.6), "e", 0, None),
            V("M52 46L85 9L92 15L62 48C58 50 53 49 52 46Z", "m", -48, 40, .9), V("M82 13L86 8C84 2 92 -2 98 3C104 8 101 16 95 14L90 19Z", "q", -48, 40, .9), IN("M8 42C12 54 84 54 88 42V110H8Z", "w", 0, (0, 180), 1, CUP), IN("M8 56C26 66 70 66 88 56V62C70 72 26 72 8 62Z", "m", 0, (0, 180), .8, CUP), IN("M8 92H88V110H8Z", "c", 0, (0, 180), .9, CUP)],
    food=[V(disc(33, 38, 19), "c", 60, 60), V(disc(80, 42, 17), "g", 30, 60), V(at_(57, 36, 8, put(FRUIT, -30, -34, .56)), "o", 90, 40), V(L("M60 11L62 4", "a", 4.4), "w", 90, None), V(L("M33 20L36 11", "a", 4.4), "w", 90, None), V("M3 52H105C105 78 88 94 70 97H38C20 94 3 78 3 52Z", "w", 0, 90), V("M3 52H105C105 57 104.400 61 103.300 65H4.700C3.600 61 3 57 3 52Z", "m", 0, None), *[V(poly((4.700 + 9.900 * i, 65), (14.600 + 9.900 * i, 65), (9.650 + 9.900 * i, 73)), "o", 90, None) for i in range(1, 9)], V(rr(34, 96, 40, 8, 2), "c", 0, 90)],
    pets=[V("M28 12C42 4 66 4 80 12C90 22 90 46 86 64C82 86 70 102 54 102S26 86 22 64C18 46 18 22 28 12Z", "o", 90, 90), V("M54 6C62 6 72 8 80 12C90 22 90 46 86 64C80 58 66 52 64 38C62 26 58 14 54 6Z", "w", 70, 90), V("M54 40C60 52 78 58 78 76C78 92 68 102 54 102S30 92 30 76C30 58 48 52 54 40Z", "m", 90, 90), V("M28 10C12 8 0 24 2 48C4 62 14 70 20 62C28 50 26 28 34 14Z", "c", 80, 90), V("M80 10C96 8 108 24 106 48C104 62 94 70 88 62C80 50 82 28 74 14Z", "c", 100, 90), V("M42 66C42 60 66 60 66 66C66 74 58 78 54 78S42 74 42 66Z", "e", 0, None), V(L("M54 77V86M54 86C50 93 43 93 40 89M54 86C58 93 65 93 68 89", "a", 3.2), "e", 0, None), V(disc(38, 44, 5.4), "e", 0, None), V(disc(71, 44, 5.4), "e", 0, None), V(disc(36.500, 42.500, 1.8), "m", 0, None), V(disc(69.500, 42.500, 1.8), "m", 0, None)])

def inlay(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); c, a = laid(THINGS_[job], n, LESS.get(job, 1)); return done(c, np.clip(blur(a, .30 * n / 108), 0, 1), px)


STYLE = dict(name="Inlaid Wood", halo=.95, has=tuple(THINGS_), draw=inlay)
