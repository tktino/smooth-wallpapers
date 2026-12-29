"""Paper Lanterns: every app is a lantern that somebody built for an evening walk. A frame of thin wire and split cane, colored paper glued over it, a flame inside. The light goes through the paper: hot where the flame is near, deeper where the paper turns away or lies double."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from pebbles import P, at, blur, curve, disc, lin, rough, step, turned
from chalks import box, drawn_line, filled, ring

M = 864; K = M / 108
RED, CORAL, ORANGE, AMBER, YELLOW, CREAM, WHITE, GREEN, LEAF, TEAL, SKY, BLUE, VIOLET, PINK, ROSE, BROWN, INK, CANE, DARK = "#D9301F", "#EC5A3A", "#F0801E", "#F2A51E", "#F8C830", "#F6DDA2", "#F8EBCB", "#3F9A3C", "#8DBB30", "#17968C", "#4FAEDB", "#2C62CC", "#7A48BE", "#EE86A0", "#D63A6C", "#8A4A22", "#1C1626", "#C08A4A", "#6B4224"
FLAME = np.array([1., .71, .40], np.float32)


# ---- what it is built from
def lan(c, poly, hoops=3, staves=3, a=0, sag=.16, lamp=None, power=1., glue=(), holes=(), wires=(), round=1., rim=1.1, reach=None):
    """A hollow body of paper over wire. hoops go across, staves along, both follow the round form; a: how its axis is turned. lamp: where flames stand. glue: sheets glued on, (color, outline) or (color, path, width)."""
    q = P(poly); return dict(kind="lan", c=c, q=q, hoops=hoops, staves=staves, a=a, sag=sag, lamp=lamp, power=power, glue=[(g[0], P(g[1]), *g[2:]) for g in glue], holes=[P(h) for h in holes], wires=[P(w) for w in wires], round=round, rim=rim, reach=reach)


def wire(path, w=1.1, c="#3A2A26"): return dict(kind="wire", c=c, q=P(path), w=w)
def cane(path, w=3., c=CANE, knots=13): return dict(kind="cane", c=c, q=P(path), w=w, knots=knots)


def moved(S, f):
    """Everything set elsewhere: f takes points and gives points."""
    return [dict(s, q=f(s["q"]), **({"glue": [(g[0], f(g[1]), *g[2:]) for g in s["glue"]], "holes": [f(h) for h in s["holes"]], "wires": [f(w) for w in s["wires"]], "lamp": [(*f([l[:2]])[0], *l[2:]) for l in s["lamp"]] if s["lamp"] else None} if s["kind"] == "lan" else {})) for s in S]


def all_turned(S, deg, x=54, y=54): return [dict(s, **({"a": s["a"] + deg} if s["kind"] == "lan" else {})) for s in moved(S, lambda q: turned(q, deg, x, y))]


def fit(S, size=102):
    """So large that it fills the icon and leaves room for the halo."""
    q = np.array([(x + d * s.get("w", 0) / 2, y + d * s.get("w", 0) / 2) for s in S for x, y in s["q"] for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; f = lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p]
    return [dict(s, **({"w": s["w"] * k} if "w" in s else {"glue": [(g[0], g[1], g[2] * k) if len(g) > 2 else g for g in s["glue"]], "lamp": [(*l[:2], *(v * k for v in l[2:3]), *l[3:]) for l in s["lamp"]] if s["lamp"] else None})) for s in moved(S, f)]


# ---- paper
def _roll(r, k): return np.roll(rough(r), (k * 211 % M, k * 397 % M), (0, 1))


@lru_cache(None)
def fibers():
    """Long thin fibers in the sheet: some hold the light back, some let more through."""
    g = np.random.default_rng(11); out = []
    for n, w in ((520, .16), (420, .13)):
        im = Image.new("L", (M * 2, M * 2)); d = ImageDraw.Draw(im)
        for _ in range(n):
            x, y, t, b, l = g.uniform(0, 108), g.uniform(0, 108), g.uniform(0, 6.28), g.normal(0, .16), g.uniform(3, 11); p = [(x, y)]
            for _ in range(12): t += b; x += l / 12 * math.cos(t); y += l / 12 * math.sin(t); p.append((x, y))
            d.line([(u * 2 * K, v * 2 * K) for u, v in p], fill=int(g.uniform(120, 255)), width=max(1, int(w * 2 * K * g.uniform(.7, 1.6))))
        out.append(blur(np.asarray(im.resize((M, M), Image.BOX), np.float32) / 255, 1))
    return out


@lru_cache(None)
def wrinkles():
    """Fine creases where the wet paper dried."""
    a = np.clip(1 - np.abs(_roll(4.2, 3)) / .07, 0, 1) * step(-.2, .9, _roll(9, 5)); b = np.clip(1 - np.abs(_roll(2.6, 8)) / .06, 0, 1) * step(.2, 1.1, _roll(7, 9)); return blur(np.maximum(a, b * .8), 1.4)


def frame(o):
    """The wires of a body: where a plane across or along it would meet the paper."""
    q = np.array(turned(o["q"], -o["a"], 54, 54)); y0, y1 = q[:, 1].min(), q[:, 1].max(); h = y1 - y0; e = np.vstack([q, q[:1]]); ends = {}

    def across(y):
        x = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(e, e[1:]) if (a[1] > y) != (b[1] > y)]; return (min(x), max(x)) if len(x) > 1 else None
    back = lambda p: turned(p, o["a"], 54, 54); H, V = [], []
    for i in range(o["hoops"]):
        y = y0 + h * (i + 1) / (o["hoops"] + 1); r = across(y)
        if r: m, w = (r[0] + r[1]) / 2, (r[1] - r[0]) / 2; H.append(back([(m + w * math.cos(t), y + o["sag"] * w * (math.sin(t) - .35)) for t in np.linspace(math.pi, 0, 30)]))
    ys = np.linspace(y0 + h * .012, y1 - h * .012, 40); r = [across(y) for y in ys]
    for i in range(o["staves"]):
        s = math.sin(math.radians(-90 + 180 * (i + 1) / (o["staves"] + 1))); V.append(back([((a + b) / 2 + s * (b - a) / 2, y) for y, v in zip(ys, r) if v for a, b in [v]]))
    return H, V


def through(c, light, thick):
    """The color of light that has gone through paper of color c, thick sheets deep."""
    return light[..., None] * FLAME * np.power(np.maximum(c, .012), thick[..., None])


def render(S):
    C = np.zeros((M, M, 3), np.float32); A = np.zeros((M, M), np.float32); yy, xx = (np.mgrid[0:M, 0:M].astype(np.float32) + .5) / K; warm = np.zeros((M, M), np.float32)

    def lay(c, a): nonlocal C, A; a = np.clip(a, 0, 1); C = C * (1 - a[..., None]) + c * a[..., None]; A = A * (1 - a) + a
    for i, o in enumerate(S):
        seed = i * 13 + 5
        if o["kind"] != "lan":
            m = drawn_line(o["q"], o["w"], .0, .06 if o["kind"] == "wire" else .12, seed); r = max(1.5, o["w"] * .3 * K); gy, gx = np.gradient(blur(m, r)); L = np.clip(.55 + (gx * .55 + gy * .8) * r * 1.5, 0, 1.2); c = lin(o["c"]) * (.30 + .95 * L)[..., None]
            if o["kind"] == "cane":
                c = c * (1 + .10 * _roll(.5, seed) + .10 * _roll(3, seed))[..., None]; p = np.array(o["q"]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
                for t in np.arange(o["knots"] * .55, l[-1] - 2, o["knots"]):
                    x, y = (np.interp(t, l, p[:, j]) for j in (0, 1)); u, v = (np.interp(t + .5, l, p[:, j]) - np.interp(t - .5, l, p[:, j]) for j in (0, 1)); n = math.hypot(u, v) or 1; s = np.abs((xx - x) * u / n + (yy - y) * v / n); near = np.hypot(xx - x, yy - y) < o["w"]; c = c * (1 - .62 * np.clip(1 - np.abs(s - .25) / .34, 0, 1) * near)[..., None] + (.16 * np.clip(1 - np.abs(s - .9) / .4, 0, 1) * near)[..., None] * lin(CREAM)
            sh = step(.0, .5, blur(m, .5 * K)); C = C * (1 - .45 * sh[..., None]); lay(c + np.minimum(warm, .5)[..., None] * FLAME * lin(o["c"]) * .9, m); continue
        raw = filled(o["q"], o["holes"]); q = np.array(o["q"]); size = math.sqrt(raw.sum()) / K; small = min(np.ptp(q[:, 0]), np.ptp(q[:, 1]))
        # how far the paper has turned away from us
        r = max(2., small * .15 * K); e = np.clip((blur(raw, r) - .47) * 1.95, 0, 1); z = np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)); thick = .66 + o["round"] * 1.25 * (1 / np.maximum(z, .40) - 1)
        mid = q.mean(0); lamps = o["lamp"] or [(mid[0], mid[1] + small * .06)]; F = np.zeros((M, M), np.float32)
        for l in lamps: rr = (l[2] if len(l) > 2 else o["reach"] or size * .36); d2 = ((xx - l[0]) ** 2 + (yy - l[1]) ** 2) / rr ** 2; F += (l[3] if len(l) > 3 else 1.) * (.66 / (1 + d2 ** 1.35) + 1.0 * np.exp(-d2 * 2.9))
        light = o["power"] * (.20 + 4.0 * F); c = np.broadcast_to(lin(o["c"]), (M, M, 3)).copy()
        # sheets glued on the outside: their color lies over the first, their edge is torn a little
        for g in o["glue"]:
            m = filled(g[1]) if len(g) < 3 else drawn_line(g[1], g[2], 0, .1, seed); m = step(.32, .68, blur(m, .12 * K) + .07 * _roll(.5, seed)); c = c * (1 - m[..., None]) + lin(g[0]) * m[..., None]; ed = step(.12, .5, blur(m, .35 * K)) * (1 - step(.55, .95, blur(m, .35 * K))); thick += .22 * m + .55 * ed
        H, V = frame(o); W = np.zeros((M, M), np.float32)
        for p in V[::2]:          # where one sheet ends upon the next
            n = np.array(p); s = turned([(2.4, 0)], o["a"], 0, 0)[0]; m = filled([tuple(v) for v in n] + [tuple(v) for v in (n + s)[::-1]]); thick += .42 * step(.35, .65, blur(m, .10 * K) + .16 * _roll(.8, seed))
        for p in H + V + o["wires"]: W = np.maximum(W, drawn_line(p, .62, 0, .10, seed + len(p)))
        near = blur(W, 1.15 * K); thick += .62 * np.clip(near * 2.1, 0, 1) + .16 * np.clip(blur(W, 3.2 * K) * 4, 0, 1); fd, fl = fibers(); fd, fl = (np.roll(v, (seed * 97 % M, seed * 61 % M), (0, 1)) for v in (fd, fl)); w = np.roll(wrinkles(), (seed * 131 % M, seed * 71 % M), (0, 1)); cloud = .055 * _roll(1.1, seed) + .06 * _roll(4, seed + 1)
        thick = thick * (1 + cloud) + .52 * fd - .26 * fl + .32 * w; light = light * (1 - .13 * w + .10 * np.roll(w, (5, 3), (0, 1)))
        t = through(c, light, np.maximum(thick, .2)); gy, gx = np.gradient(blur(raw, r)); day = np.clip(.5 + (gx * .5 + gy * .8) * r * 1.6 + .5 * (np.roll(near, 6, 0) - np.roll(near, -6, 0)), 0, 1); pic = 1 - np.exp(-t) + (c * (.02 + .13 * day)[..., None])
        a = step(.35, .65, blur(raw, .10 * K)); pic = pic * (1 - W[..., None] * np.array([.80, .90, .96])) + lin("#2A1208") * (.7 * W)[..., None]
        if o["rim"]: m = np.clip((blur(raw, .42 * o["rim"] * K) < .82).astype(np.float32), 0, 1); m = blur(m, 1.2) * a; pic = pic * (1 - .62 * m[..., None]) + lin(o["c"]) * .10 * m[..., None]
        sh = step(.02, .5, blur(raw, .9 * K)); C = C * (1 - .55 * sh[..., None]); lay(np.clip(pic, 0, 1), a); warm = warm * (1 - a) + blur(a * np.minimum(light, 3), 3 * K) * .22 * (1 - a)
    return C, A


@lru_cache(4)
def whole(job): C, A = render(fit(THINGS[job])); return np.clip(C / np.maximum(A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), A


def draw(job, px, night=False):
    """The same by day and by night: the lamp burns at noon too."""
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(np.float32); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things
dot = lambda c, x, y, r, ry=None: (c, disc(x, y, r, ry))
_both = lambda half, x=54: curve([(x + w, y) for w, y in P(half)] + [(x - w, y) for w, y in P(half)[::-1]], True)
_drop = lambda x, y, r: curve([(x, y - 2.1 * r), (x + .8 * r, y - .5 * r), (x + r, y + .3 * r), (x, y + r * 1.1), (x - r, y + .3 * r), (x - .8 * r, y - .5 * r)], True)
_hex = lambda x, y, r, t=0: [at(x, y, r, 60 * i + t) for i in range(6)]
def tassel(x, y, c, l=17, w=6):
    """A knot and threads."""
    return [*[wire(curve([(x, y + 3), (x + d * w * .35, y + l * .45), (x + d * w * .5, y + l)]), 1.3, c) for d in (-1, -.5, 0, .5, 1)], lan(c, disc(x, y + 2, 3.2, 3.6), 0, 0, power=1.2)]


LAND = "24,22 36,14 50,15 54,24 46,32 40,42 32,44 24,36", "44,50 56,48 62,56 58,68 50,78 44,66", "64,16 78,22 86,36 82,50 72,46 68,36 60,30"
THINGS = dict(
    phone=[cane("38,56 36,38", 4), cane("70,56 72,38", 4), lan(RED, curve("30,54 78,54 88,66 97,94 92,102 16,102 11,94 20,66", True), 3, 4, glue=[(CREAM, disc(54, 79, 19)), *[dot(INK, *at(54, 79, 13.2, a), 2.7) for a in range(-60, 300, 36)], dot(RED, 54, 79, 6)], lamp=[(54, 82, 26)]), lan(AMBER, curve("2,44 3,26 18,14 54,9 90,14 105,26 106,44 98,49 82,47 79,34 54,28 29,34 26,47 10,49", True), 0, 7, lamp=[(17, 34, 15), (91, 34, 15), (54, 19, 14, .7)])],
    messages=[*all_turned([lan(TEAL, _both("8,8 8,26 12,36 24,48 26,60 26,96 22,103 0,104"), 3, 0, wires=(curve("50,20 48,34 38,48 37,64 38,102"), curve("58,20 60,34 70,48 71,64 70,102")), glue=[(CREAM, turned("47,46 65,46 65,95 47,95", -13, 56, 70)), (WHITE, turned(disc(56, 46, 9, 3.6), -13, 56, 70)), (BROWN, turned(disc(56, 46, 5.4, 1.9), -13, 56, 70)), (ROSE, turned("47,67 65,67 65,73 47,73", -13, 56, 70)), (ROSE, turned("55,70 49,82 54,81 57,86 60,72", -13, 56, 70))], lamp=[(56, 72, 24)]), lan(LEAF, "43,14 65,14 65,20 43,20", 0, 3), lan(CANE, "46.5,-4 61.5,-4 60.5,14 47.5,14", 1, 2)], 32), wire(curve("80,20 88,26 92,36"), 1.3, "#A82A50"), *tassel(92, 36, ROSE, 20, 7)],
    mail=[lan(RED, curve("5,46 28,26 48,8 54,5 60,8 80,26 103,46", False), 2, 3, lamp=[(54, 34, 22)]), lan(CREAM, "17,20 91,20 91,80 17,80", 0, 0, wires=("17,41 91,41", "54,20 54,80"), glue=[(AMBER, "76,25 86,25 86,37 76,37"), dot(RED, 81, 31, 3)], lamp=[(50, 46, 24)]), lan(CORAL, curve("4,46 6,44 30,60 54,74 78,60 102,44 104,46 105,74 103,100 100,103 54,105 8,103 5,100 3,74", True), 0, 0, wires=("6,102 42,68", "102,102 66,68"), glue=[dot(YELLOW, 54, 76, 9.5), ], lamp=[(54, 82, 32)])],
    camera=[cane("70,100 92,100", 4.4), cane("89,101 89,40", 4.4), lan(TEAL, curve("8,42 44,41 80,42", n=6) + curve("84,46 86,72 84,98", n=6) + curve("80,102 44,103 8,102", n=6) + curve("4,98 2,72 4,46", n=6), 1, 0, wires=(curve("14,42 11,72 14,102"), curve("74,42 77,72 74,102")), lamp=[(44, 72, 30)]), lan(ORANGE, "24,42 29,30 59,30 64,42", 0, 3), lan(RED, "8,42 9,35 19,35 20,42", 0, 1), lan(AMBER, disc(44, 72, 25), 0, 0, glue=[(BLUE, disc(44, 72, 17)), (SKY, disc(44, 72, 9.5)), dot(WHITE, 44, 72, 4.6)], wires=[[at(44, 72, 17, a), at(44, 72, 25, a)] for a in range(15, 375, 30)], lamp=[(44, 72, 15)]), lan(YELLOW, disc(88, 27, 21), 0, 0, wires=[[at(88, 27, 6, a), at(88, 27, 21, a)] for a in range(0, 360, 30)], glue=[dot(ORANGE, 88, 27, 24), dot(YELLOW, 88, 27, 15.8), dot(WHITE, 88, 27, 6)], lamp=[(88, 27, 15)])],
    browser=[cane(ring(52, 44, 42.5, None, -62, 100), 3.4), lan(BLUE, disc(52, 44, 37), 4, 4, a=18, glue=[(LEAF, curve(v, True)) for v in LAND], lamp=[(52, 48, 24)]), cane("45,86 45,97", 5), lan(CORAL, curve("20,107 28,98 45,94 62,98 70,107"), 0, 3, power=1.3)],
    photos=[*[v for x0, x1, y0, y1 in ((2, 36, 24, 12), (36, 72, 12, 24), (72, 106, 24, 12)) for v in (lan(ORANGE if x0 != 36 else AMBER, [(x0, y0), (x1, y1), (x1, y1 + 78), (x0, y0 + 78)], 0, 0, round=.5, wires=[[(x0, y0 + d), (x1, y1 + d)] for d in (26, 52)] + [[((x0 + x1) / 2, (y0 + y1) / 2), ((x0 + x1) / 2, (y0 + y1) / 2 + 78)]], glue=[*([dot(WHITE, 57, 40, 9)] if x0 == 36 else []), (VIOLET, "2,74 12,56 24,44 36,58 48,66 60,54 72,68 86,40 96,48 106,60 106,110 2,110"), (TEAL, curve("2,80 20,70 36,76 54,84 72,78 90,72 106,78") + [(106, 110), (2, 110)]), (LEAF, curve("2,96 20,88 36,86 54,92 72,98 90,90 106,86") + [(106, 110), (2, 110)])], lamp=[((x0 + x1) / 2, (y0 + y1) / 2 + 30, 26)]), cane([(x0, y0 - 2), (x0, y0 + 82)], 2.8, DARK), cane([(x1, y1 - 2), (x1, y1 + 82)], 2.8, DARK), cane([(x0, y0), (x1, y1)], 2.2, DARK), cane([(x0, y0 + 78), (x1, y1 + 78)], 2.2, DARK))]],
    calendar=[lan(BROWN, "80,14 104,92 92,100", 0, 0, wires=("88,44 97,68",), power=1.2), lan(CREAM, "14,18 82,12 95,98 8,104", 0, 0, round=.75, wires=("12,39.5 86.5,35", "10.2,71 90.6,66", "31,16.5 28,102.6", "65.5,13.4 74,99.4"), glue=[(RED, "13,17 83,11 86.5,35 12,40"), (ROSE, "29,57 37,50 42,50 42,91", 6.5), (ROSE, curve("54,59 58,51 67,49 74,54 73,64 64,74 54,89 78,87"), 6.5)], lamp=[(50, 66, 32)]), *[wire(ring(x, y, 3.4, 6., -230, 60), 1.9) for x, y in ((25, 15), (39, 13.8), (57, 12.2), (71, 11))]],
    music=all_turned([*[cane(q, 2.6, knots=99) for q in ("43,-3 65,-3", "43,5 65,5")], lan(BROWN, "51,-12 57,-12 58,52 50,52", 0, 0, power=1.5), lan(AMBER, disc(54, -13, 7), 0, 0, wires=(curve("54,-20 49,-16 50,-9 56,-9 57,-14 53,-14"),)), lan(ORANGE, _both("0,36 10,37 18,43 18,53 11,60 11,66 19,73 25,84 22,97 10,103 0,104"), 3, 0, wires=(curve("45,38 41,50 45,63 39,76 40,101"), curve("63,38 67,50 63,63 69,76 68,101")), glue=[(INK, curve("44.5,72 46.5,76 42.5,82 44.5,88"), 2.4), (INK, curve("63.5,72 61.5,76 65.5,82 63.5,88"), 2.4), (BROWN, "49.5,86 58.5,86 57,101 51,101")], lamp=[(54, 86, 19), (54, 50, 14, .8)]), cane("46,77 62,77", 2.6, knots=99), *[wire([(54 + d * .7, -2), (54 + d, 77), (54 + d * .8, 88)], .7) for d in (-3, -1, 1, 3)]], 38),
    weather=[*[cane([at(70, 34, 27, a), at(70, 34, 36, a)], 3.4) for a in range(-150, 61, 30)], lan(YELLOW, disc(70, 34, 25), 3, 3, lamp=[(70, 34, 17)], power=1.15), *[v for x, y, r in ((26, 98, 6.5), (50, 104, 6.5), (74, 97, 6.5)) for v in (wire([(x, 70), (x, y - 11)], 1.1), lan(BLUE, _drop(x, y, r), 1, 1, power=1.25))], lan(SKY, curve("14,82 2,74 3,60 14,53 20,38 38,32 53,42 68,40 80,51 94,53 102,64 98,77 86,82 50,83", True), 0, 0, wires=(curve("5,66 24,71 52,72 80,71 101,67"), curve("20,38 13,53 15,67 24,82"), curve("38,32 44,50 44,68 40,83"), curve("53,42 61,53 64,68 62,82"), curve("80,51 85,60 85,72 82,82")), lamp=[(35, 60, 22), (74, 66, 17, .8)]), wire(curve("38,33 38,22 34,17 29,20"), 1.6)],
    settings=[*all_turned([lan(BLUE, "46,34 62,34 62,86 46,86", 5, 1), lan(BLUE, curve("46,40 36,30 33,14 40,2 45,0 45,16 54,22 63,16 63,0 68,2 75,14 72,30 62,40", True, 6), 2, 2, lamp=[(54, 28, 16)]), lan(BLUE, disc(54, 94, 16), 1, 2, holes=[disc(54, 94, 7)], lamp=[(54, 94, 14)])], 40), lan(AMBER, _hex(80, 80, 27, 12), 0, 0, holes=[disc(80, 80, 11.5)], wires=[[at(80, 80, 11.5, a), at(80, 80, 27, a)] for a in range(12, 372, 60)] + [ring(80, 80, 18)], lamp=[(80, 80, 19)])],
    coffee=[cane("54,34 54,14", 4), cane("53,14 92,10", 4), lan(RED, disc(94, 4, 7.5, 8.5), 1, 2), lan(YELLOW, _both("0,30 14,32 27,42 31,58 30,62 0,63"), 3, 4, lamp=[(54, 50, 18)]), lan(CORAL, "22,62 86,62 90,102 18,102", 2, 3, sag=.06, glue=[(YELLOW, "35,73 73,73 74,95 34,95"), (BROWN, "38,76 70,76 71,92 37,92"), dot(YELLOW, 54, 84, 3.8)], lamp=[(54, 76, 28)]), lan(BROWN, "14,100 94,100 97,107 11,107", 0, 5, power=1.2), *[lan(BROWN, turned(disc(x, y, 9, 6.6), a, x, y), 0, 0, glue=[(INK, turned(curve([(x - 9, y), (x - 3, y + 1.6), (x + 3, y - 1.6), (x + 9, y)]), a, x, y), 1.6)], power=1.5) for x, y, a in ((90, 101, -30), (104, 98, 40))]],
    pets=[lan(AMBER, curve("74,98 90,96 96,82 90,68 92,58 100,60 105,74 103,94 92,106 74,107", True), 0, 3, lamp=[(92, 98, 12), (97, 72, 10)]), lan(AMBER, curve("54,42 68,48 78,64 84,86 82,102 72,107 36,107 26,102 24,86 30,64 40,48", True), 5, 0, glue=[(WHITE, curve("54,50 63,58 65,76 62,94 54,102 46,94 43,76 45,58", True)), *[(BROWN, q, 3.4) for q in ("26,78 36,80", "25,88 36,89", "82,78 72,80", "83,88 72,89")], *[(WHITE, disc(x, 103, 10, 5.4)) for x in (41, 67)]], lamp=[(54, 80, 24)]), lan(AMBER, curve("21,34 25,2 28,1 41,12 54,10 67,12 80,1 83,2 87,34 83,46 70,56 54,59 38,56 25,46", True, 6), 0, 2, glue=[(PINK, "29,8 37,15 27,22"), (PINK, "79,8 71,15 81,22"), *[(BROWN, q, 3.4) for q in ("54,12 54,24", "46,13 47,21", "62,13 61,21", "24,36 32,37", "84,36 76,37")], (WHITE, curve("54,34 62,40 70,46 66,53 54,57 42,53 38,46 46,40", True)), dot(LEAF, 40, 32, 6.4, 6.8), dot(LEAF, 68, 32, 6.4, 6.8), dot(INK, 40.6, 32, 2.8, 5), dot(INK, 67.4, 32, 2.8, 5), (ROSE, "50,40 58,40 54,45"), (INK, curve("47,49 51,50.5 54,46 57,50.5 61,49"), 1.5)], lamp=[(54, 36, 20)]), *[wire(q, .9) for q in ("36,46 14,42", "36,49 15,51", "72,46 94,42", "72,49 93,51")]],
)
STYLE = dict(name="Paper Lanterns", has=tuple(THINGS), draw=draw, halo=.95)
