"""Paper lanterns set down on a wooden landing, still water under them, hills on the other shore. The sun has just gone; at night only the lanterns are left, and what the water makes of them.
The lanterns are built with tools/styles/lanterns.py, as the icons are. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image, ImageDraw
from two import both, fine
import lanterns as L
from lanterns import lan, cane, wire, dot, curve, disc, lin, step, _both

F = np.float32; SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}
SHORE, DECK, DROP = {"tall": .347, "wide": .421}, {"tall": .397, "wide": .480}, {"tall": .409, "wide": .500}      # the far shore, the boards, the water under them
GLOW = np.array([1., .56, .22], F)

THINGS = dict(
    boat=[cane("52,84 52,2", 3.6), lan(L.CREAM, curve("55,7 72,24 88,48 97,70 76,72 55,71") + [(55, 7)], 3, 0, wires=("55,71 84,42",), lamp=[(66, 54, 20)]), lan(L.AMBER, curve("49,14 49,71 30,72 12,70 28,50 42,28", True, 5), 2, 0, lamp=[(38, 56, 16)]), lan(L.CORAL, curve("4,77 52,81 104,76 97,92 84,104 24,104 12,93", True, 6), 1, 5, lamp=[(52, 92, 26)])],
    house=[lan(L.BROWN, "68,8 80,8 80,34 68,34", 1, 0, power=1.2), lan(L.YELLOW, "20,46 88,46 86,104 22,104", 2, 0, wires=("38,46 38,104", "70,46 70,104"), glue=[(L.TEAL, curve("46,104 46,78 54,71 62,78 62,104")), (L.WHITE, "25,68 36,68 36,81 25,81"), (L.WHITE, "72,68 83,68 83,81 72,81")], lamp=[(54, 72, 26)]), lan(L.RED, curve("6,50 24,28 36,14 54,11 72,14 84,28 102,50 78,54 54,55 30,54", True), 2, 5, lamp=[(54, 40, 22)]), wire(curve("54,12 54,2 60,-3 65,2"), 1.8)],
    pear=[cane(curve("54,16 56,6 62,0"), 4, L.DARK), lan(L.GREEN, curve("57,10 70,0 86,0 94,8 80,14 66,14", True), 0, 0, wires=("57,10 92,7",), power=1.2), lan(L.LEAF, _both("0,14 10,17 15,30 22,46 34,62 37,80 28,98 12,105 0,104"), 3, 4, glue=[(L.AMBER, disc(72, 74, 13, 17))], lamp=[(54, 78, 24)])],
    teapot=[lan(L.SKY, curve("30,62 14,60 6,46 0,30 9,27 16,38 26,44 36,46", True), 0, 0, wires=("5,42 15,37", "15,60 24,44"), lamp=[(20, 52, 12)]), wire(curve("84,44 104,40 110,58 98,76 82,80"), 4.4, L.CANE), lan(L.BLUE, _both("0,30 18,32 32,44 38,62 33,84 20,98 0,99"), 3, 5, glue=[(L.CREAM, curve("16,62 34,68 54,70 74,68 92,62 92,72 74,78 54,80 34,78 16,72", True))], lamp=[(54, 66, 27)], power=1.5), lan(L.SKY, _both("0,20 12,22 21,31 0,34"), 0, 3), lan(L.YELLOW, disc(54, 16, 6), 0, 2), lan(L.SKY, "38,97 70,97 74,105 34,105", 0, 3)],
    snail=[lan(L.LEAF, curve("6,104 4,78 8,58 20,52 30,60 28,80 40,90 80,92 112,104", True, 6), 0, 0, wires=("5,74 28,76", "28,82 20,104", "48,91 46,104", "76,92 78,104"), lamp=[(18, 76, 17), (70, 98, 20)]), wire(curve("12,56 8,44 2,36"), 2), wire(curve("22,53 24,42 30,34"), 2), lan(L.AMBER, disc(2, 35, 4)), lan(L.AMBER, disc(30, 33, 4)), lan(L.VIOLET, disc(66, 58, 35), glue=[(L.PINK, curve("66,58 72,54 74,62 66,68 56,64 56,50 68,42 82,48 86,62 78,76 62,80 46,72 42,56 50,40 66,34 84,38"), 5)], lamp=[(66, 58, 27)], power=1.35)],
    can=[wire(curve("84,46 108,44 112,66 104,86 84,92"), 5, L.CANE), wire(curve("40,42 46,18 72,16 80,42"), 4.4, L.CANE), lan(L.CORAL, "44,64 44,80 6,40 14,34", 0, 0, wires=("22,43 18,53", "33,54 31,66"), lamp=[(32, 62, 14)]), lan(L.YELLOW, curve("0,46 20,26 14,22 4,28 -4,38", True, 4), 0, 0, lamp=[(8, 34, 10)]), lan(L.RED, "40,42 84,42 88,104 36,104", 3, 3, glue=[(L.CREAM, disc(62, 74, 13)), (L.AMBER, disc(62, 74, 5.5))], lamp=[(62, 76, 27)])],
)
SPOTS = {"tall": ((300, 338, "boat"), (640, 296, "house"), (902, 214, "pear")),
         "wide": ((170, 232, "teapot"), (470, 336, "boat"), (770, 176, "snail"), (1050, 292, "house"), (1322, 214, "pear"), (1600, 214, "can"))}
POSTS = {"tall": (110, 520, 980), "wide": (60, 430, 800, 1170, 1540)}
END = {"tall": None, "wide": 1776}                    # where the landing stops
ROW = {"tall": None, "wide": (1972, 748, 344)}        # the rowing boat: middle, waterline, length


class Place:
    def __init__(s, name, night, over):
        s.name, s.night, s.k = name, night, over; s.W, s.H = SIZE[name]; s.w, s.h = round(s.W * over), round(s.H * over); s.g = np.random.default_rng(4)
        s.Y, s.X = (np.mgrid[0:s.h, 0:s.w].astype(F) + .5) / over; s.shore, s.deck, s.drop = (v[name] * s.H for v in (SHORE, DECK, DROP)); s.near = np.zeros((s.h, s.w), F)
        s.cloud, s.wide, s.fine, s.ripple, s.grain = s.noise(60, 200), s.noise(14, 120), s.noise(1.2), s.noise(3.2, 60), s.noise(1.1, 46)

    def soft(s, a, ry, rx=None):
        """Blur, wider one way if wanted; the edge is held."""
        ry, rx = ry * s.k, (ry if rx is None else rx) * s.k; p = [int(min(3 * r + 2, n - 1)) for r, n in zip((ry, rx), a.shape)]; q = np.pad(a, [(p[0],) * 2, (p[1],) * 2], mode="reflect"); f, h = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])[None]
        return np.fft.irfft2(np.fft.rfft2(q) * np.exp(-2 * np.pi ** 2 * ((ry * f) ** 2 + (rx * h) ** 2)), q.shape)[p[0]:p[0] + s.h, p[1]:p[1] + s.w].astype(F)

    def noise(s, ry, rx=None): a = s.soft(s.g.normal(0, 1, (s.h, s.w)).astype(F), ry, rx); return a / a.std()
    def tone(s, day, night): return lin(night if s.night else day)
    def put(s, c, m, near=None):
        s.pic = s.pic * (1 - m[..., None]) + c * m[..., None]
        if near is not None: s.near = s.near * (1 - m) + near * m

    def far(s):
        """Sky, three rows of hills, and the water that gives them back."""
        t = [v * s.shore / .347 for v in (0, .14, .252, .313, .347)]; c = np.stack([s.tone(*v) for v in (("#27506A", "#070B1C"), ("#3A6478", "#0C1330"), ("#4E6A76", "#171E46"), ("#C99A78", "#2B2C5C"), ("#F0BE86", "#3E3868"))]); y = s.Y + 20 * s.cloud * (s.Y < s.shore); s.pic = np.stack([np.interp(y, t, c[:, i]) for i in range(3)], -1).astype(F) * (1 + .05 * s.cloud + .02 * s.wide)[..., None]; x = s.X[0] / 1082
        for seed, up, amp, f, col, mist, near in ((3, 82, 23.4, 1.1, ("#8E8C92", "#22264E"), .5, .05), (9, 47, 18.7, 1.7, ("#5E7480", "#171C40"), .4, .09), (21, 16.4, 14, 2.6, ("#37545C", "#0E1430"), .25, .13)):
            top = s.shore - up + sum(amp / q * np.sin(2 * np.pi * (f * q * x + np.random.default_rng(seed + int(q * 10)).uniform())) for q in (1, 2, 3.7, 7.3, 13.1))
            if seed == 21: n = np.arange(0, s.W + 5, 5); top = top + 3.7 * np.abs(np.interp(s.X[0], n, np.random.default_rng(8).normal(0, 1, len(n))))
            m = step(-1.4, 1.4, s.Y - top[None]); v = np.clip((s.Y - top[None]) / 70, 0, 1)[..., None]; s.put((s.tone(*col) * (1 - mist * v) + s.tone("#E8BC90", "#3A3868") * mist * v) * (1 + .05 * s.wide + .03 * s.fine)[..., None], m, near)
        d = s.Y - s.shore; row = np.clip((s.shore - d * .62) * s.k, 0, s.h - 1).astype(int); col = np.clip((s.X + s.ripple * d / 2342 * 26) * s.k, 0, s.w - 1).astype(int); deep = np.clip(d / (.40 * 2342 if s.name == "tall" else .50 * 1400), 0, 1); q = (.80 * deep ** .7)[..., None]
        s.put((s.pic[row, col] * (1 - q) * .86 + s.tone("#1B3D4E", "#060A1A") * q) * (1 + .05 * s.ripple * np.clip(1.2 - deep, 0, 1) + .03 * s.wide)[..., None], step(-1, 1, d), .16 + .74 * deep)

    def landing(s):
        """Two boards, the posts under them, in the light of the lanterns."""
        s.warm = sum(np.exp(-((s.X - x) / (z * .62)) ** 2 - ((s.Y - s.deck) / (z * .30)) ** 2) for x, z, _ in SPOTS[s.name]); d = s.Y - s.deck - 2.2 * np.sin(s.X / 170); end = END[s.name]; on = 1 if end is None else step(1, -1, s.X - end); top, face = step(-1, 1, d) * step(1, -1, d - 15) * on, step(-1, 1, d - 15) * step(1, -1, d - 34) * on; wood = s.tone("#8A6A50", "#2E2636")
        for x in POSTS[s.name]: s.put(wood * (.30 + .3 * np.clip(1 - np.abs(s.X - x + 6) / 16, 0, 1) + .05 * s.grain)[..., None] + GLOW * (.06 * s.warm)[..., None], step(17, 15, np.abs(s.X - x)) * step(-1, 1, d - 33) * step(3, -3, s.Y - s.drop - 28), .62)
        for part, lit in ((top, 1.), (face, .48)): s.put(wood * lit * (1 + .16 * s.grain + .05 * s.fine)[..., None] + GLOW * (s.warm * (.62 if s.night else .40) * lit * (1 + .12 * s.grain))[..., None], part, .66)
        s.pic *= (1 - .7 * np.exp(-((s.X % 361 - 180) / 1.5) ** 2) * (top + face))[..., None]

    def lanterns(s):
        s.lum = np.zeros((s.h, s.w, 4), F)
        for x, z, name in SPOTS[s.name]:
            C, A = L.render(L.fit(THINGS[name], 104)); n = int(z * 1.06 * s.k); im = np.stack([np.asarray(Image.fromarray(v).resize((n, n), Image.LANCZOS)) for v in (C[..., 0], C[..., 1], C[..., 2], A)], -1); low = np.nonzero(im[..., 3].max(1) > .5)[0].max(); x0, y0 = int(x * s.k - n / 2), int((s.deck + 6) * s.k - low); q = np.s_[y0:y0 + n, x0:x0 + n]; a = np.clip(im[..., 3:], 0, 1)
            s.pic[q] = s.pic[q] * (1 - a) + np.clip(im[..., :3], 0, None); s.lum[q] = np.maximum(s.lum[q] * (1 - a) + np.concatenate([im[..., :3], a], -1), 0); s.near[q] = s.near[q] * (1 - a[..., 0]) + .72 * a[..., 0]
        rest = (1 - s.lum[..., 3:]) * (s.Y < s.drop)[..., None]
        for r, d, n in ((46, .26, .62), (13, .05, .13)): s.pic += np.stack([s.soft(s.lum[..., i], r) for i in range(3)], -1) * (n if s.night else d) * rest

    def mirrored(s):
        """And they stand on their heads in the water: soft, because icons stand there too."""
        d = np.clip((s.Y - s.drop) / 468, 0, 1); row = np.clip((s.deck - (s.Y - s.drop)) * s.k, 0, s.h - 1).astype(int); col = np.clip((s.X + s.ripple * (2 + 30 * d)) * s.k, 0, s.w - 1).astype(int); on = (s.Y > s.drop)[..., None]
        ref = s.lum[row, col][..., :3] * on; ref = np.stack([s.soft(ref[..., i], 15, 3.5) for i in range(3)], -1); long = np.stack([s.soft(ref[..., i], 90, 16) for i in range(3)], -1); fade = np.exp(-d * 2.1)[..., None] * step(0, 28, s.Y - s.drop)[..., None]
        s.pic += (ref * (.42 if s.night else .30) * fade + long * (.75 if s.night else .40) * step(0, 70, s.Y - s.drop)[..., None]) * (1 + .22 * s.ripple * step(0, .5, d + .2))[..., None]; s.pic *= (1 - .5 * step(28, 0, s.Y - s.drop) * on[..., 0] * (1 if END[s.name] is None else step(1, -1, s.X - END[s.name])))[..., None]

    def mask(s, q):
        im = Image.new("L", (s.w * 2, s.h * 2)); ImageDraw.Draw(im).polygon([(x * s.k * 2, y * s.k * 2) for x, y in q], fill=255); return np.asarray(im.resize((s.w, s.h), Image.BOX), F) / 255

    def line(s, q, w):
        im = Image.new("L", (s.w * 2, s.h * 2)); ImageDraw.Draw(im).line([(x * s.k * 2, y * s.k * 2) for x, y in q], fill=255, width=max(1, round(w * s.k * 2)), joint="curve"); return np.asarray(im.resize((s.w, s.h), Image.BOX), F) / 255

    def rowing(s):
        """A rowing boat, tied to the last post, its oars laid in."""
        if not ROW[s.name]: return
        cx, wl, l = ROW[s.name]; u = np.linspace(0, 1, 60); X = lambda t: cx - l / 2 + l * t; end = END[s.name]
        edge = wl - 62 + 34 * np.sin(np.pi * u ** .85) - 6 * u; back = wl - 62 - 5 * np.sin(np.pi * u) - 6 * u; foot = wl + 5 * np.sin(np.pi * u); inward = lambda v: .02 + .13 * (1 - v)                         # at the bow the stem leans out
        side = lambda v: [(X(t0 + (1 - t0 - .05 * v) * t), a + (b - a) * v) for t0 in (.12 * v ** 1.4,) for t, a, b in zip(u, edge, foot)]
        away = np.clip(1 - (s.X - cx + l / 2) / l, 0, 1); lamp = GLOW * ((.10 + .42 * away ** 1.6) * (.50 if s.night else .16))[..., None]
        before = s.pic.copy(); all_ = s.mask(side(0) + side(1)[::-1]); inside = s.mask([(X(a), b) for a, b in zip(u, edge)] + [(X(a), b) for a, b in zip(u, back)][::-1]); wood, paint, rim = s.tone("#9A7450", "#2C2636"), s.tone("#B2503A", "#5E2836"), s.tone("#E4CFA4", "#6A5C66")
        s.put(wood * (.34 + .10 * s.grain)[..., None], inside, .78)
        for t in (.24, .50, .76): i = int(t * 59); s.put(wood * (.95 + .12 * s.grain)[..., None] + lamp * .7, s.mask([(X(t - .035), back[i] + 9), (X(t + .035), back[i] + 9), (X(t + .045), edge[i] + 2), (X(t - .045), edge[i] + 2)]) * inside, .78)
        for a, b, y0, y1 in ((.26, .97, 9, -26), (.30, 1.015, 3, -16)):
            q = [(X(a), wl - 44 + y0), (X(b), wl - 60 + y1)]; s.put(rim * .92 + lamp * .4, s.line(q, 5), .78); e = np.array(q[1]); d = (np.array(q[1]) - q[0]) / np.hypot(*(np.array(q[1]) - q[0])); n = np.array([-d[1], d[0]]); s.put(paint * 1.15 + lamp * .4, s.mask([tuple(e + d * a + n * b) for a, b in ((-6, -3), (12, -8), (40, -7), (43, 0), (40, 7), (12, 8), (-6, 3))]), .78)
        for i in range(4):
            v0, v1 = i / 4, (i + 1) / 4; m = s.mask(side(v0) + side(v1)[::-1]); yy = np.interp(s.X, [X(t) for t in u], edge); f = np.clip((s.Y - yy) / np.maximum(wl - yy, 1) * 4 - i, 0, 1); s.put((paint if i else s.tone("#E0C48E", "#57485A")) * ((1.06 - .16 * i) * (1.10 - .42 * f) * (1 + .07 * s.grain))[..., None] + lamp * (1 - .18 * i), m, .80)
        for i in (1, 2, 3): s.put(paint * .30, s.line(side(i / 4), 1.6) * .8, .80)
        s.put(rim + lamp * .8, s.line([(X(a), b) for a, b in zip(u, back)], 4), .78); s.put(rim * 1.05 + lamp, s.line(side(0), 6), .82); s.put(rim * .8 + lamp * .6, s.line([side(v)[0] for v in np.linspace(0, 1, 9)], 6), .82)
        # the post it is tied to, and the rope
        m = step(12, 10.5, np.abs(s.X - end + 26)) * step(-1, 1, s.Y - s.deck + 52) * step(1, -1, s.Y - s.deck - 12); s.put(s.tone("#8A6A50", "#2E2636") * (.55 + .55 * np.clip(1 - np.abs(s.X - end + 30) / 11, 0, 1) + .10 * s.grain)[..., None] + GLOW * (.10 * np.clip((end - 26 - s.X) / 12 + .3, 0, 1))[..., None], m, .68); r = np.linspace(0, 1, 30); a, b = (end - 16, s.deck - 30), (X(.012), edge[0] + 6); rope = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 30 * np.sin(np.pi * t)) for t in r]; c = s.tone("#D8BE8C", "#5A4C54")
        s.put(c * .5, s.line([(x, y + 1.4) for x, y in rope], 4.6), .74); s.put(c, s.line(rope, 3), .74)
        for i in range(3): s.put(c * (1 - .12 * i), s.line([(end - 38, s.deck - 34 + 5 * i), (end - 14, s.deck - 32 + 5 * i)], 3.6), .70)
        # its picture in the water
        d = s.Y - wl; row = np.clip((wl - d * 1.05) * s.k, 0, s.h - 1).astype(int); col = np.clip((s.X + s.ripple * (1.5 + d.clip(0) * .10)) * s.k, 0, s.w - 1).astype(int); m = np.clip(all_ + inside, 0, 1); a = s.soft(m[row, col] * (d > 0), 3.5, 2); c = np.stack([s.soft((s.pic * m[..., None])[row, col][..., i] * (d > 0), 3.5, 2) for i in range(3)], -1) / np.maximum(a, 1e-3)[..., None]; a = a * .62 * np.exp(-d.clip(0) / 60) * (1 - np.clip(all_, 0, 1)) * (d > 0); s.pic = s.pic * (1 - a[..., None]) + c * .62 * a[..., None]

    def paper(s):
        f = Image.fromarray(L.fibers()[0]).resize((round(1082 * s.k),) * 2, Image.LANCZOS); f = np.tile(np.asarray(f), (3, 3))[:s.h, :s.w]; s.pic *= (1 - .05 * f * (1 - s.lum[..., 3]) + .008 * s.fine)[..., None]


def paint(name, i, over):
    s = Place(name, i == 3, over); s.far(); s.landing(); s.lanterns(); s.mirrored(); s.rowing(); s.paper(); return fine(np.clip(s.pic, 0, 1), .005), np.clip(s.lum[..., 3], 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Lamplit Landing", "about": "Paper lanterns set down on a wooden landing, and the lake holds their light. At night they are all that shines.", "added": "2026-12-29", "tags": ["lanterns", "paper", "lake", "water", "landing", "reflection", "evening", "warm light", "boat", "hills", "day and night"]}, paint, {"tall": .2265, "wide": .214}, over=1.5, jobs=2, quality=92)
