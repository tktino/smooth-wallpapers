"""python3 tools/styles/more.py <picture>   first samples of eight more types, six icons each: Balloon, Black Satin, Melt, Building Blocks, Isometric, Two Inks, Linocut, On Foot"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pen import *
from PIL import Image, ImageDraw, ImageFont, ImageOps
from drawing import Drawings
from icons import blur

SIX = "phone mail camera music weather settings".split()
SET = "M30 30C36 28 44 27 54 27C80 27 96 40 96 60V70C96 75 93 78 88 78H76C71 78 68 75 68 70V60C60 57 48 57 40 60V70C40 75 37 78 32 78H20C15 78 12 75 12 70V60C12 48 18 36 30 30Z"
CLOUD = "M28 84C14 84 6 75 6 64S15 46 27 46C31 32 42 24 55 24C70 24 82 35 84 49C95 51 102 58 102 67C102 77 94 84 83 84Z"
NOTE = "M36 78V26C36 22 38 20 42 19L88 8C93 7 96 9 96 14V68H82V34L50 42V78Z"
CAM = "M20 92C12 92 7 87 7 79V44C7 36 12 31 20 31H31L37 20C38 17 41 16 44 16H64C67 16 70 17 71 20L77 31H88C96 31 101 36 101 44V79C101 87 96 92 88 92Z"
ENV = "M18 20H90C97 20 102 25 102 32V78C102 85 97 90 90 90H18C11 90 6 85 6 78V32C6 25 11 20 18 20Z"
turned = lambda *l, t=-135, m=(-3, 4): G(list(l), t, m)
COLORS = {"a": ["#FFFFFF"], "w": ["#FFFFFF"], "k": ["#15172B"]}


def layers(l, px, colors=None):
    return Drawings({"format": 1, "colors": {**COLORS, **(colors or {})}, "jobs": {"x": {"layers": l}}, "looks": {"x": {}}}).icon("x", "x", px)


def mask(l, px):
    return np.asarray(layers(l, px).getchannel("A"), np.float32) / 255


rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


# ---- Things with a real surface: a skin blown up over the outline, then light on it
def dome(m, times=900):
    """How high a skin over the outline stands: the root of a soap film under pressure."""
    n = m.shape[0]; s = np.asarray(Image.fromarray(m).resize((n // 2, n // 2), Image.BOX)); u = np.zeros_like(s); on = s > .5
    for _ in range(times):
        u = (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) + 1) / 4 * on
    return blur(np.asarray(Image.fromarray(np.sqrt(u)).resize((n, n), Image.BICUBIC)), n / 230)


def lit(h, m, deep):
    y, x = np.gradient(h * deep); n = np.stack([-x, -y, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n


def surface(parts, px, how):
    """parts: (layers, color, height). Each lies on those before it and throws a small shadow."""
    n = px * 2; out = np.zeros((n, n, 4), np.float32)
    for l, c, deep in parts:
        m = mask(l, n); h = dome(m); N = lit(h, m, deep); c = rgb(c)
        light = lambda v: np.clip(N @ (np.array(v) / np.linalg.norm(v)), 0, 1)
        if how == "balloon":
            q = c * (.50 + .62 * light((-.45, -.7, .75)))[..., None] + c * .28 * light((.7, .8, .15))[..., None] ** 2
            q += .9 * np.clip((light((-.42, -.62, .8)) - .965) / .025, 0, 1)[..., None] + .35 * (light((.62, .55, .55)) ** 26)[..., None]
        else:
            q = c * (.55 + .7 * light((-.3, -.8, .6)))[..., None] + np.array([.80, .86, 1.]) * (.75 * light((-.35, -.9, .42)) ** 14)[..., None] + np.array([.55, .45, .85]) * (.5 * light((.6, .85, .3)) ** 9)[..., None]
        s = blur(np.roll(m, (n // 60, n // 110), (0, 1)), n / 55) * (out[..., 3] > .5) * .38
        out[..., :3] *= (1 - s * (1 - m))[..., None]
        out = np.concatenate([np.clip(q, 0, 1) * m[..., None], m[..., None]], -1) + out * (1 - m[..., None])
    a = np.maximum(out[..., 3:], 1e-5); return Image.fromarray((np.concatenate([np.clip(out[..., :3] / a, 0, 1), out[..., 3:]], -1) * 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)


wave = lambda w: [L("M67 34C75 36 80 42 82 49M71 15C86 18 97 29 100 44", "a", w)]
BALLOON = dict(
    phone=[([turned(F(SET))], "#2FD07A", 9), (wave(9), "#FFC93A", 7)],
    mail=[([F(ENV)], "#FF7A9C", 8), ([F("M12 24H96C100 26 100 32 96 36L62 62C57 66 51 66 46 62L12 36C8 32 8 26 12 24Z")], "#FFB3C6", 8), ([C(54, 62, 9)], "#FFFFFF", 6)],
    camera=[([F(CAM)], "#8B6CFF", 8), ([C(54, 61, 25)], "#FFFFFF", 6), ([C(54, 61, 16)], "#2A2360", 7), ([C(86, 43, 5)], "#FFD24A", 5)],
    music=[([F(NOTE)], "#FF5FB4", 7), ([C(33, 80, 19)], "#FF5FB4", 8), ([C(79, 70, 19)], "#FF5FB4", 8)],
    weather=[([C(72, 38, 27)], "#FFC533", 8), ([F(CLOUD)], "#CFE6FF", 9)],
    settings=[([F(petals(54, 54, 41, 7, 8))], "#35B8F2", 8), ([C(54, 54, 19)], "#FFFFFF", 7), ([C(54, 54, 9)], "#FF8A3D", 6)])
K, K2 = "#23252F", "#3A3D4C"
NIGHTLY = {"#23252F": "#3B4054", "#3A3D4C": "#6A7192", "#4B4F66": "#8A92B8", "#7A7FA0": "#B9C0E6"}      # lighter on a dark home, or it is gone
SATIN = dict(
    phone=[([turned(F(SET))], K, 9), (wave(7), K2, 7)],
    mail=[([F(ENV)], K, 7), ([L("M14 32L47 58C52 62 56 62 61 58L94 32", "a", 7)], K2, 7)],
    camera=[([F(CAM)], K, 7), ([O(54, 61, 21, "a", 7)], K2, 8), ([C(54, 61, 11)], "#4B4F66", 7), ([C(86, 44, 4.5)], "#7A7FA0", 5)],
    music=[([F(NOTE)], K, 7), ([C(34, 80, 17)], K2, 8), ([C(80, 70, 17)], K2, 8)],
    weather=[([C(72, 38, 25)], K2, 8), ([F(CLOUD)], K, 9)],
    settings=[([F(cog(54, 54, 47, 35, 8, .46, .66) + ring(54, 54, 15))], K, 8), ([O(54, 54, 22, "a", 6)], K2, 7)])


# ---- Melt: the color runs down
def runs(x, y, *drops):
    """Drops side by side under y: (how wide, how long), with a round arch of 5 between them."""
    d = f"M{f(x)} {f(y - 16)}V{f(y)}"
    for i, (w, l) in enumerate(drops):
        r = w / 2; d += f"V{f(y + l)}a{f(r)} {f(r)} 0 0 0 {f(w)} 0V{f(y)}"; x += w
        if i < len(drops) - 1:
            d += "a2.500 2.500 0 0 1 5 0"; x += 5
    return d + f"V{f(y - 16)}Z"


gloss = lambda *l: [L(d, "w", w, solid=.75) for d, w in l]
MELT = dict(
    phone=([C(54, 47, 42), F(runs(19, 68, (10, 12), (12, 30), (10, 14), (11, 24), (8, 8)))], [G([turned(F(SET, "w"))], move=(1, -7), size=.52), *gloss(("M21 36C24 28 29 22 36 18", 4.5), ("M40 88V94", 3.5))], "#FF5FA2>#7A3CFF"),
    mail=([F("M18 10H90C97 10 102 15 102 22V72H6V22C6 15 11 10 18 10Z"), F(runs(6, 72, (12, 8), (11, 26), (9, 4), (13, 17), (10, 7), (16, 24)))], [L("M18 26L47 47C52 51 56 51 61 47L90 26", "w", 7), *gloss(("M28 86V92", 3.5),)], "#FFD23A>#FF3D77"),
    camera=([F("M20 76V26H31L37 15C38 12 41 11 44 11H64C67 11 70 12 71 15L77 26H88C96 26 101 31 101 39V72H7V39C7 31 12 26 20 26Z"), F(runs(7, 72, (13, 20), (9, 5), (12, 28), (11, 9), (10, 18), (14, 6)))], [O(54, 49, 17, "w", 7), C(54, 49, 6, "w"), *gloss(("M17 40C17 37 19 35 22 35", 4.5),)], "#3DF0D0>#3A5BFF"),
    music=([G([F(NOTE), C(33, 80, 17), C(79, 70, 17)], move=(0, -8), size=.92), F(runs(29, 82, (9, 19))), F(runs(72, 74, (9, 27)))], gloss(("M46 30L70 24", 4.5), ("M76.500 88V94", 3.5)), "#FFB03A>#F0309A"),
    weather=([G([F(CLOUD)], move=(0, -16)), F(runs(13, 66, (10, 6), (11, 28), (9, 8), (12, 20), (9, 34), (8, 4)))], gloss(("M18 48C18 42 22 39 27 38", 5), ("M33 86V91", 3.5)), "#7FF0FF>#5A4BFF"),
    settings=([F(cog(54, 46, 43, 32, 8, .46, .66) + ring(54, 46, 14)), F(runs(33, 74, (12, 14), (12, 24), (10, 8)))], gloss((arc(54, 46, 24, 280, 330), 5), ("M56 92V96", 3.5)), "#C8FF5A>#12B886"))

# ---- Building Blocks: circles, halves, squares and corners, put together until they are a thing
q = lambda x, y, r, k, c: F({"tl": f"M{x} {y}V{y-r}A{r} {r} 0 0 0 {x-r} {y}Z", "tr": f"M{x} {y}H{x+r}A{r} {r} 0 0 0 {x} {y-r}Z", "br": f"M{x} {y}V{y+r}A{r} {r} 0 0 0 {x+r} {y}Z", "bl": f"M{x} {y}H{x-r}A{r} {r} 0 0 0 {x} {y+r}Z"}[k], c)
T = lambda d, c: F(d + "Z", c)
r_, b_, y_, g_, p_, n_ = "#F2452D", "#2457F5", "#FFC21A", "#12A56B", "#FF9FC2", "#F4EBDC"
BLOCKS = dict(
    phone=[R(36, 30, 36, 48, 0, b_), q(36, 30, 26, "tl", r_), R(10, 30, 26, 16, 0, r_), q(72, 30, 26, "tr", y_), R(72, 30, 26, 16, 0, y_), R(36, 4, 36, 26, 0, n_), T("M36 78L10 102H54V78", g_), T("M72 78L98 102H54V78", p_), C(54, 54, 14, n_), C(54, 54, 6, r_)],
    mail=[T("M6 20H54V56", r_), T("M102 20H54V56", y_), T("M6 20L54 56L6 92", b_), T("M102 20L54 56L102 92", p_), T("M6 92L54 56L102 92", g_), C(54, 56, 11, n_)],
    camera=[R(6, 32, 48, 60, 0, b_), R(54, 32, 48, 60, 0, r_), R(18, 16, 24, 16, 0, y_), q(74, 32, 16, "tr", g_), q(74, 32, 16, "tl", g_), q(54, 62, 24, "tl", n_), q(54, 62, 24, "br", n_), q(54, 62, 24, "tr", y_), q(54, 62, 24, "bl", p_), C(54, 62, 10, "#15172B")],
    music=[R(34, 28, 14, 52, 0, b_), R(80, 28, 14, 42, 0, r_), T("M34 28V6H94V28", y_), C(30, 82, 18, r_), q(30, 82, 18, "tl", p_), q(30, 82, 18, "br", g_), C(76, 72, 18, b_), q(76, 72, 18, "tr", n_), q(76, 72, 18, "bl", y_)],
    weather=[C(74, 32, 26, y_), q(74, 32, 26, "tr", r_), C(27, 64, 21, b_), C(54, 50, 27, b_), C(82, 66, 19, b_), R(27, 60, 55, 25, 0, b_), q(54, 50, 27, "tl", p_), q(27, 64, 21, "tl", n_), *[F(f"M{x} 90V98A6 6 0 1 1 {x-6} 92Z", c) for x, c in ((30, r_), (55, y_), (80, g_))]],
    settings=[*[G([R(43, 4, 22, 24, 0, c)], t) for t, c in zip(range(0, 360, 45), (r_, y_, b_, p_, g_, r_, y_, b_))], C(54, 54, 36, n_), q(54, 54, 36, "tl", b_), q(54, 54, 36, "br", r_), q(54, 54, 36, "tr", g_), q(54, 54, 36, "bl", y_), C(54, 54, 15, n_)])


# ---- Isometric: seen from above and from the side, with three fixed lights
def at(x, y, z):
    return 54 + (x - y) * .866, 62 + (x + y) * .5 - z


def poly(pts, c):
    a = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(pts, pts[1:] + pts[:1])); pts = pts if a > 0 else pts[::-1]
    return F("M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z", c)


def shades(c):
    c = rgb(c); h = lambda v: "#" + "".join(f"{int(max(0, min(1, x)) * 255):02X}" for x in v); return h(c + (1 - c) * .22), h(c * .94), h(c * np.array([.62, .62, .74]))


def box(x, y, z, w, d, h, c):
    t, l, r = shades(c); X, Y, Z = x + w, y + d, z + h
    return [poly([at(x, y, Z), at(X, y, Z), at(X, Y, Z), at(x, Y, Z)], t), poly([at(x, Y, Z), at(X, Y, Z), at(X, Y, z), at(x, Y, z)], l), poly([at(X, y, Z), at(X, Y, Z), at(X, Y, z), at(X, y, z)], r)]


def on(d, z, c, s=.62, face="top"):
    """A flat drawing of 108 by 108 laid on a face: top, or left at y = z."""
    p = {"top": lambda x, y: at((x - 54) * s, (y - 54) * s, z), "left": lambda x, y: at((x - 54) * s, z, (54 - y) * s)}[face]
    return F("".join("M" + "L".join("{} {}".format(*map(f, p(*v))) for v in l) + "Z" for l, _ in trace(d)), c)


def slab(d, z, h, c, s=.62):
    t, l, r = shades(c); return [on(d, z + i * .8, r, s) for i in range(int(h / .8))] + [on(d, z + h, t, s)]



def upright(d, y0, y1, c, s=.72):
    """The same standing up: its face looks to the lower left."""
    t, l, r = shades(c); n = int((y1 - y0) / .8); return [on(d, y0 + i * .8, r, s, "left") for i in range(n)] + [on(d, y1, l if c != "#F4F8FF" else t, s, "left")]


ISO = dict(
    phone=[*box(-26, -26, -14, 52, 52, 12, "#1FA88A"), *box(-18, -14, -2, 36, 36, 9, "#25C49F"), *[on(ring(54 + 15 * i, 60 + 15 * j, 5, False), 7, "#FFF6E0", .62) for i in (-1, 0, 1) for j in (0, 1, 2)], *box(-30, -26, 4, 14, 14, 8, "#FF6F4E"), *box(16, -26, 4, 14, 14, 8, "#FF6F4E"), *box(-30, -26, 12, 60, 14, 10, "#FF6F4E")],
    mail=[*box(-34, -25, -12, 68, 50, 14, "#FF9F45"), on("M0 14H108L54 62Z", 2, "#FFE0A8", .63), on("M0 14L54 62L108 14L108 20L54 70L0 20Z", 2, "#D9722A", .63), on(ring(54, 62, 11, False), 2, "#E8384F", .63)],
    camera=[*box(-32, -14, -24, 64, 28, 40, "#6C5CE7"), *box(-32, -14, 16, 64, 28, 7, "#F4F0FF"), *box(-24, -8, 23, 16, 14, 6, "#FF7A59"), on(ring(54, 60, 27, False), 14, "#F4F0FF", .62, "left"), on(ring(54, 60, 20, False), 14, "#241B5E", .62, "left"), on(ring(48, 53, 6, False), 14, "#8FE3FF", .62, "left"), on(ring(94, 34, 5, False), 14, "#FFD24A", .62, "left")],
    music=[*box(-24, -20, -34, 48, 40, 70, "#E84393"), on(ring(54, 82, 27, False), 20, "#4A1238", .62, "left"), on(ring(54, 82, 13, False), 20, "#FFC1E0", .62, "left"), on(ring(54, 26, 16, False), 20, "#4A1238", .62, "left"), on(ring(54, 26, 7, False), 20, "#FFC1E0", .62, "left"), *box(-8, -6, 36, 16, 12, 5, "#FFD24A")],
    weather=[*upright(ring(78, 32, 26, False), -12, -6, "#FFC93A"), *upright(CLOUD, 0, 11, "#F4F8FF"), *[p for x in (28, 54, 80) for p in upright(f"M{x-4} 91H{x+4}V104H{x-4}Z", 3, 8, "#3E9BFF")]],
    settings=[*slab(cog(54, 54, 54, 41, 8, .5, .68) + ring(54, 54, 17), -12, 18, "#3FA7F5", .66)])


# ---- Two Inks: a small press, two colors, never quite in register
def press(l1, l2, half, px, dark, sheet=None):
    n = px * 2; a, b, d = mask(l1, n), mask(l2, n), mask(half, n) if half else np.zeros((n, n), np.float32)
    y, x = np.mgrid[:n, :n] * 108 / n; t = math.radians(28); u, v = (x * math.cos(t) + y * math.sin(t)) / 5.2, (y * math.cos(t) - x * math.sin(t)) / 5.2
    r = .20 + .26 * np.clip((y - 15) / 80, 0, 1); dots = np.clip((r - np.hypot(u - np.round(u), v - np.round(v))) * n / 40 + .5, 0, 1) * d
    k = max(1, n // 54); b, dots = np.roll(b, (k, -k), (0, 1)), np.roll(dots, (k, -k), (0, 1)); b = np.maximum(b, dots)
    g = np.random.default_rng(4); grain = lambda: 1 - .22 * np.clip(blur(g.random((n, n)).astype(np.float32), .9 * n / 432) * 5 - 2.6, 0, 1)
    paper = np.clip((blur(np.maximum(a, b), n / 60) - .16) * n / 40 + .5, 0, 1)      # cut clean, so the soft edge of the launcher starts right there
    if sheet:
        paper = np.maximum(paper, mask(sheet, n))
    c = rgb("#FFF9EC") * (1 - (a * grain())[..., None] * (1 - rgb("#FF5A4A"))) * (1 - (b * grain())[..., None] * (1 - rgb("#2B62C9")))
    return Image.fromarray((np.dstack([np.clip(c, 0, 1), paper]) * 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)


INKS = dict(
    phone=([turned(F(SET))], [turned(L("M30 42C44 36 64 36 78 42", "a", 5), R(16, 62, 20, 12, 3), R(72, 62, 20, 12, 3)), *wave(7)], [turned(F("M12 54H96V78H12Z"), t=-135)]),
    mail=([F("M8 24H100L54 62Z"), C(54, 68, 9)], [B(9, 24, 90, 66, 5, "a", 6), L("M12 88L42 58M96 88L66 58", "a", 5)], [F("M10 60H98V88H10Z")], [R(8, 23, 92, 68, 5)]),
    camera=([F(CAM + ring(54, 61, 24)), C(54, 61, 11)], [O(54, 61, 24, "a", 6), C(54, 61, 13), R(76, 38, 15, 7, 2), L("M8 48H28M80 52H100", "a", 5)], [R(8, 66, 92, 24, 8)]),
    music=([C(33, 80, 17), C(79, 70, 17), F("M36 26L96 11V30L36 45Z")], [F("M44 80V24H50V80ZM90 70V12H96V70Z"), L("M46 44L94 32", "a", 5), L("M10 24C14 18 18 30 22 24S30 18 34 24", "a", 4.5)], [C(33, 80, 17), C(79, 70, 17)]),
    weather=([C(70, 36, 25)], [L(CLOUD, "a", 6), L("M34 92L30 102M54 92L50 102M74 92L70 102", "a", 6)], [F(CLOUD)]),
    settings=([F(cog(54, 54, 47, 35, 8, .46, .66) + ring(54, 54, 15))], [O(54, 54, 17, "a", 7)], [F("M0 58H108V108H0Z", clip=cog(54, 54, 47, 35, 8, .46, .66) + ring(54, 54, 15))]))


# ---- Linocut: one ink, and the light is what the knife took away
def knife(x, y, a, b, w=3.2):
    """A cut from x y to a b: thin where the knife goes in, wide where it comes out."""
    l = math.hypot(a - x, b - y); u, v = (a - x) / l, (b - y) / l; m = (x + (a - x) * .7, y + (b - y) * .7); n = (-v * w / 2, u * w / 2)
    return f"M{f(x)} {f(y)}Q{f(m[0] - n[0]*1.3)} {f(m[1] - n[1]*1.3)} {f(a)} {f(b)}Q{f(m[0] + n[0]*1.3)} {f(m[1] + n[1]*1.3)} {f(x)} {f(y)}Z"


def fan(x, y, r0, r1, n, a, b, w=3.2):
    return "".join(knife(x + r0 * math.sin(t), y - r0 * math.cos(t), x + r1 * math.sin(t), y - r1 * math.cos(t), w) for t in np.radians(np.linspace(a, b, n)))


row = lambda x, y, dx, n, a, b, w=3.2: "".join(knife(x + dx * i, y, x + dx * i + a, y + b, w) for i in range(n))
LINO = dict(
    phone=[turned(F(SET), F(row(32, 32, 7, 7, 0, 13), "c"), L("M12 62H40M68 62H96", "c", 3.5), F(row(17, 66, 5, 4, 0, 9, 2.6) + row(73, 66, 5, 4, 0, 9, 2.6), "c")), *wave(7)],
    mail=[F(ENV), L("M9 26L47 57C52 61 56 61 61 57L99 26", "c", 5), F(fan(54, 40, 4, 26, 9, -62, 62, 3.4), "c"), F(row(14, 86, 8, 11, 0, -13), "c"), F(knife(10, 74, 34, 56) + knife(98, 74, 74, 56), "c")],
    camera=[F(CAM), O(54, 61, 25, "c", 4), F(fan(54, 61, 10, 22, 18, 0, 340, 3), "c"), C(54, 61, 6, "c"), F(row(12, 88, 7, 4, 0, -34) + row(80, 88, 6, 4, 0, -30), "c"), R(80, 38, 13, 7, 2, "c"), F(row(42, 19, 6, 5, 0, 9), "c")],
    music=[F(NOTE), C(32, 80, 19), C(78, 70, 19), F(row(42, 25, 0, 1, 0, 1) + "".join(knife(42 + 7 * i, 24 - 1.7 * i, 42 + 7 * i, 37 - 1.7 * i) for i in range(8)), "c"), F(fan(32, 80, 5, 15, 12, 0, 330, 3) + fan(78, 70, 5, 15, 12, 0, 330, 3), "c")],
    weather=[C(74, 34, 20), F(fan(74, 34, 25, 36, 11, -70, 150, 5)), L(CLOUD, "c", 6), F(CLOUD), F(row(18, 80, 8, 10, 0, -15) + fan(55, 54, 10, 24, 8, -75, 75), "c"), F(row(24, 90, 17, 4, -5, 13, 6))],
    settings=[F(cog(54, 54, 49, 37, 10, .5, .68) + ring(54, 54, 13)), O(54, 54, 31, "c", 3.5), F(fan(54, 54, 17, 27, 20, 0, 342, 3) + fan(54, 54, 36, 45, 10, 0, 324, 5), "c")])


# ---- On Foot: every app has legs and somewhere to be
def walk(body, x1, x2, y, a1=None, a2=None, face_=None, front=()):
    ink = lambda d, w=5: L(d, "k", w)
    shoe = lambda x, y, s: [F(f"M{f(x-4*s)} {f(y-6)}C{f(x+3*s)} {f(y-9)} {f(x+13*s)} {f(y-5)} {f(x+13*s)} {f(y+2)}H{f(x-5*s)}Z" if s > 0 else f"M{f(x-5*s)} {f(y+2)}H{f(x+13*s)}C{f(x+13*s)} {f(y-5)} {f(x+3*s)} {f(y-9)} {f(x-4*s)} {f(y-6)}Z", "k")]
    hand_ = lambda p: [C(*p, 6.5, "w"), O(*p, 6.5, "k", 3.5)]
    out = [ink(f"M{x1} {y}C{x1-1} {y+10} {x1-8} {y+10} {x1-9} {100}"), ink(f"M{x2} {y}C{x2+2} {y+8} {x2+7} {y+8} {x2+4} {100}"), *shoe(x1 - 9, 101, 1), *shoe(x2 + 4, 101, 1)]
    for a in (a1, a2):
        if a:
            out += [ink(a[0], 4.5), *hand_(a[1])]
    return out + body + ([] if not face_ else eyes(*face_)) + list(front)


def eyes(x, y, s=1, look=2):
    e = lambda x: [G([C(x, y, 7 * s, "w"), O(x, y, 7 * s, "k", 3), C(x + look * s, y + 1, 3.6 * s, "k")], size=1)]
    return [*e(x - 8.5 * s), *e(x + 8.5 * s), L(f"M{f(x-9*s)} {f(y+13*s)}C{f(x-4*s)} {f(y+20*s)} {f(x+5*s)} {f(y+20*s)} {f(x+10*s)} {f(y+12*s)}", "k", 3.5)]


thing = lambda d, c="a", w=5: [F(d, c), L(d, "k", w)]
rr = lambda x, y, w, h, r: f"M{x+r} {y}h{w-2*r}a{r} {r} 0 0 1 {r} {r}v{h-2*r}a{r} {r} 0 0 1 {-r} {r}h{2*r-w}a{r} {r} 0 0 1 {-r} {-r}v{2*r-h}a{r} {r} 0 0 1 {r} {-r}z"
FOOT = dict(
    phone=walk([*thing("M34 34H74L86 76C87 80 85 83 81 83H27C23 83 21 80 22 76Z"), *thing("M14 28C12 14 30 6 54 6S96 14 94 28C93 34 78 35 75 29L73 23C62 20 46 20 35 23L33 29C30 35 15 34 14 28Z", "b")], 42, 66, 83, ("M24 62C12 60 8 66 9 74", (9, 76)), ("M84 60C94 58 98 52 97 46", (98, 42)), (54, 47, .95)),
    mail=walk([*thing(rr(16, 22, 76, 56, 5)), L("M18 25L54 54L90 25", "k", 5)], 42, 66, 78, ("M16 54C4 54 2 44 8 38", (9, 33)), ("M92 52C100 54 102 62 99 70", (98, 73)), (54, 48, .95), [C(80, 34, 0.1, "k")]),
    camera=walk([*thing("M38 28L43 16H65L70 28Z", "b"), *thing(rr(14, 28, 80, 50, 8)), C(54, 53, 19, "w"), O(54, 53, 19, "k", 5), C(57, 53, 10, "k"), C(61, 49, 3.4, "w"), R(76, 35, 11, 7, 2, "b"), L("M36 33C42 28 48 27 53 28", "k", 4)], 40, 68, 78, ("M14 60C4 62 2 70 6 76", (8, 78)), ("M94 56C102 52 102 44 98 38", (97, 34))),
    music=walk([L("M50 60V14L92 6V48", "k", 13), F("M46 10L96 0V20L46 30Z", "k"), L("M50 60V16L92 8V48", "b", 5), *thing(ring(36, 62, 23, False)), *thing(ring(82, 52, 15, False), "b")], 30, 46, 84, ("M14 66C4 66 2 74 5 80", (7, 82)), None, (37, 58, .85)),
    weather=walk([*[L(d, "k", 5) for d in ("M82 6V1M99 13L103 9M104 31H108",)], *thing(ring(80, 28, 18, False), "b"), *thing("M28 78C14 78 8 70 8 60S16 44 27 44C30 30 40 22 53 22C67 22 78 32 80 46C91 47 98 54 98 62C98 72 91 78 82 78Z")], 42, 66, 78, None, ("M96 68C104 70 104 78 100 82", (99, 84)), (50, 50, 1.05)),
    settings=walk([*thing(cog(54, 46, 41, 31, 8, .5, .7)), C(54, 46, 23, "w"), O(54, 46, 23, "k", 4)], 44, 64, 80, ("M18 60C6 62 3 70 6 76", (8, 79)), ("M91 56C101 54 103 46 101 40", (101, 36)), (54, 42, .9)))
FOOT_C = dict(phone=("#FF6B4A", "#FFC93A"), mail=("#FFD45E", "#FF6B4A"), camera=("#4FA8FF", "#FFC93A"), music=("#FF7FB6", "#FFC93A"), weather=("#BFE3FF", "#FFC93A"), settings=("#3FC9A0", "#FFC93A"))


def draw(style, job, px, dark):
    if style == "Balloon":
        return surface(BALLOON[job], px, "balloon")
    if style == "Black Satin":
        return surface([(l, NIGHTLY[c] if dark else c, h) for l, c, h in SATIN[job]], px, "satin")
    if style == "Two Inks":
        return press(*INKS[job][:3], px, dark, *INKS[job][3:])
    if style == "Melt":
        body, top, c = MELT[job]; m = mask(body, px); y = np.linspace(0, 1, px)[:, None, None]; a, b = map(rgb, c.split(">")); c = np.broadcast_to(a * (1 - y) + b * y, (px, px, 3))
        im = Image.fromarray((np.dstack([c, m]) * 255).astype(np.uint8)); return Image.alpha_composite(im, layers(top, px))
    if style == "Linocut":
        return layers(LINO[job], px, {"a": ["#F3E6CC"], "c": ["#B3321F"]} if dark else {"a": ["#A82A1C"], "c": ["#FBF1DE"]})
    if style == "On Foot":
        return layers([G(FOOT[job], size=.95)], px, dict(zip("ab", ([c] for c in FOOT_C[job]))))
    if style == "Isometric":                                     # the same room for every block, in the middle
        a = mask([G(ISO[job], size=.6)], 216) > .5; y, x = np.where(a.any(1))[0], np.where(a.any(0))[0]; z = min(98 / (np.ptp(x) / 2), 98 / (np.ptp(y) / 2))
        return layers([G([G([G(ISO[job], size=.6)], move=(54 - (x[0] + x[-1] + 1) / 4, 54 - (y[0] + y[-1] + 1) / 4))], size=z)], px)
    return layers([G(BLOCKS[job], size=.96)], px)


HALO = {"Black Satin": .9, "On Foot": .95, "Isometric": .6, "Building Blocks": .6, "Balloon": .6, "Melt": .6}
STYLES = ("Balloon", "Black Satin", "Melt", "Building Blocks", "Isometric", "Two Inks", "Linocut", "On Foot")


def one(a):
    from look import edge
    s, j, px, dark = a; im = draw(s, j, px * 2, dark).resize((px, px), Image.LANCZOS)
    return edge(im, HALO[s], dark, .75 if s == "On Foot" else 1.2) if s in HALO else im


def main():
    want = sys.argv[2:] or STYLES; P, Q = 230, 144; W = 6 * 250 + 20; row_ = 310; root = pathlib.Path(__file__).resolve().parents[2] / "wallpapers"
    jobs = [(s, j, p, d) for s in want for j in SIX for p in (P, Q) for d in (False, True)]
    with ProcessPoolExecutor(4) as x:
        pic = dict(zip(jobs, x.map(one, jobs, chunksize=4)))
    H = row_ * len(want) + 20; o = Image.new("RGB", (W * 2, H + 186 * len(want) + 20), "#EEF1F7"); w = ImageDraw.Draw(o); w.rectangle((W, 0, 2 * W, H), fill="#10142A"); font = ImageFont.load_default(30)
    walls = [ImageOps.fit(Image.open(root / g).convert("RGB"), (W, 186 * len(want) + 20), centering=(.5, .35)) for g in ("quiet-arches/tall-1.webp", "star-map/still-tall.webp")]
    for d in (0, 1):
        o.paste(walls[d], (W * d, H))
        for r, s in enumerate(want):
            w.text((W * d + 20, r * row_ + 12), s, fill=("#141A2E", "#F4F6FF")[d], font=font)
            for i, j in enumerate(SIX):
                a, b = pic[s, j, P, bool(d)], pic[s, j, Q, bool(d)]; o.paste(a, (W * d + 20 + i * 250, r * row_ + 60), a); o.paste(b, (W * d + 63 + i * 250, H + 22 + r * 186), b)
    o.save(sys.argv[1], quality=90)


if __name__ == "__main__":
    main()
