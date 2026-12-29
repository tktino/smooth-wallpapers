"""Bright Metal: thick, polished metal, as if it had been poured and were still a little liquid. It has no color of its own. Every part is a real surface; at every dot it is asked which way it leans, and from that where in the room its mirror looks. The room is the one of the wallpaper Liquid Chrome: a dark wall across from us, light walls beside it, a window with panes at the left, a pale ceiling, a violet floor with a gray field, and, where a thing asks for it, a lime ball. Now and then there is one drop of color.
  python3 -W ignore tools/styles/try.py bright <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, soft

F = np.float32
DROP = dict(lime=("#4C5C06", "#B9D81C", "#F4FFAE"), rose=("#6E2A50", "#E58DB6", "#FFE3F0"), ink=("#0C0A18", "#1C1830", "#6F62A0"))


def body(*shapes, up=9., tip=0., melt=1.6, cut=(), drop=None, bulge=.22, wave=1., holes=(), ball=None, lean=.34, field=False, cast=1.):
    """One pour. shapes: outlines, or (path, width) for a rod; they melt together. up: how thick it is at the rim; bulge: how much it goes on rising toward its middle; wave: how unquiet the surface still is; tip: how far it leans back (it then sees more of the wall) or forward (more of the floor); melt: how far corners are rounded off; cut: hollows; drop: a drop of color; lean: how askew the room hangs in it; field: a gray field on the floor; cast: how far it stands before what is behind it; ball: where the lime ball of the room shows in it, if it does: (from the left, from the floor)."""
    f = lambda s: (P(s[0]), s[1]) if isinstance(s, tuple) and len(s) == 2 and not isinstance(s[1], (tuple, list)) else (P(s), 0)
    return dict(shapes=[f(s) for s in shapes], up=up, tip=tip, melt=melt, cut=[f(c) for c in cut], drop=drop, bulge=bulge, wave=wave, ball=ball, lean=lean, field=field, cast=cast, holes=[P(h) for h in holes])


def fit(S, size=101):
    q = np.array([(x + d * w / 2, y + d * w / 2) for s in S for p, w in s["shapes"] for x, y in p for d in (-1, 1)]); a, b = q.min(0), q.max(0); k = size / max(b - a); c = (a + b) / 2; g = lambda p: [((x - c[0]) * k + 54, (y - c[1]) * k + 54) for x, y in p]
    return [dict(s, up=s["up"] * k, shapes=[(g(p), w * k) for p, w in s["shapes"]], cut=[(g(p), w * k) for p, w in s["cut"]], holes=[g(h) for h in s["holes"]]) for s in S]


def pour(m, k):
    """The shape of a liquid held by its edge: a rod comes out round, a wide plate as a soft pillow. Gives half the square of the height."""
    v = None
    for n in (12, 6, 3, 2, 1):
        h, w = -(-m.shape[0] // n), -(-m.shape[1] // n); a = np.asarray(Image.fromarray(m).resize((w, h), Image.BOX), F); on = a > .5; v = np.zeros((h, w), F) if v is None else np.asarray(Image.fromarray(v).resize((w, h), Image.BILINEAR), F); c = (n / k) ** 2
        for _ in range({12: 260, 6: 120, 3: 70, 2: 40, 1: 40}[n]): p = np.pad(v, 1); v = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * c) * .25 * on                                    # twice, so that a round thing comes out as round as a rod
    return v


def ramp(v, xs, cs): return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F)


def room(a, e, ball=None, field=False):
    """The room, by where one looks: a from the left (-) to the right (+), 0 is straight at us; e from the floor to the ceiling."""
    s = lambda x, v, w=.022: step(x - w, x + w, v); over = lambda pic, c, m: pic * (1 - m[..., None]) + (lin(c) if isinstance(c, str) else c) * m[..., None]
    wall = ramp(e, (0, .25, .8, 1.1), [lin(c) for c in ("#14131B", "#24242D", "#565860", "#6E7074")])                       # the dark wall we have behind us
    wall = over(wall, "#DDD7E9", 1 - s(-.62, a)); wall = over(wall, "#E3DFED", s(.84, a)); wall = over(wall, "#6B677F", s(1.22, a)); wall = over(wall, "#B3A6D0", s(1.75, a, .06)); wall = over(wall, "#A79CC9", 1 - s(-1.62, a, .06)); wall = over(wall, "#463C64", step(1.8, 2.4, np.abs(a)))
    x, y = (a + 1.0) / .29, (e - .60) / .34; pane = step(1.04, .96, np.maximum(np.abs(x), np.abs(y))); bars = np.maximum(step(.10, .05, np.abs(x)), step(.09, .045, np.abs(np.abs(y) - .34))); wall = over(wall, "#FFFFFF", pane * (1 - .45 * bars))
    pic = over(wall, ramp(e, (1.35, 1.8, 2.4), [lin(c) for c in ("#F6F3FA", "#A99FC6", "#463C64")]), s(1.02, e))                                                                                    # the ceiling
    floor = ramp(-e, (0, .10, .24, .44, .80, 1.15, 1.45, 1.75), [lin(c) for c in ("#5C5570", "#A198B8", "#DCD7E8", "#E6E3EE", "#CFC8E0", "#ACA2C5", "#777092", "#443D5A")])
    if field: floor = over(floor, "#7F7894", .85 * step(-.16, -.46, e) * step(-1.05, -.46, e) * step(-.25, .65, a))      # a soft gray field on the floor, without an edge; small things leave it out
    pic = over(pic, ramp(np.abs(a), (.8, 1.35), [lin("#0E0D15"), lin("#5F587A")]), s(.05, -e + .10)); pic = over(pic, floor, s(.05, -e))
    if ball: x, y = ball; q = np.hypot(a - x, e - y); pic = over(pic, ramp((y - e) / .17, (-1, .2, 1), [lin(c) for c in ("#DDF04A", "#B9D81C", "#6C7D08")]), step(.18, .15, q))
    return pic


def lay(t, s, seed=1):
    k = t.k; one = lambda p, w: t.line(p, w) if w else t.shape(p); m = np.maximum.reduce([one(p, w) for p, w in s["shapes"]])
    for h in s["holes"]: m = m * (1 - t.shape(h))
    if s["melt"]: m = step(.40, .60, t.blur(m, s["melt"] * k))
    # how high it stands: steep at the rim, then slowly rising to the middle, and nowhere quite still
    v = pour(m.astype(F), k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-2 * v / u)), 0, None)) + s["bulge"] * np.sqrt(2 * v); calm = t.blur(np.roll(t.n["soft"], seed * 131, 1), 11 * k); z = z + s["wave"] * calm / calm.std() * step(0, 9, v ** .5)
    z = t.blur(z, .62 * k); gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny, nz = -gx / l, gy / l, 1 / l; edge = edt(np.pad(m > .5, 1))[1:-1, 1:-1].astype(F) / k; X, Y = t.x, t.y
    # the mirrored direction; a thing has a place in the room too, so the picture goes on from one part to the next
    a = 2 * np.arcsin(np.clip(nx, -1, 1)) + .42 * (X - 54) / 54; e = 2 * np.arcsin(np.clip(ny, -1, 1)) + .38 * (54 - Y) / 54 + s["tip"]; e = e + s["lean"] * a; pic = room(a, e, s["ball"], s["field"])                          # the metal hangs a little askew, so nothing in it lies level
    if s["drop"]:
        d, b, c = (lin(v) for v in DROP[s["drop"]]); lum = pic @ np.array([.21, .72, .07], F); hot = step(.80, .97, lum) * step(.2, .5, e)
        if s["drop"] == "ink": pic = pic * .16 + d + (b - d) * step(.2, -.9, e)[..., None]
        else: pic = d + (b - d) * np.clip(.25 + 1.0 * lum ** .6, 0, 1)[..., None]
        pic = pic * (1 - hot[..., None]) + c * .3 * hot[..., None] + .7 * hot[..., None]
    # where it turns toward the light, a thin bright glint; no line anywhere
    turned_ = step(1.2, 1.6, edge) * step(2.9, 2.0, edge) * step(.25, .95, ny * .8 - nx * .6); pic = pic + (np.array([1, .98, 1], F) - pic) * (.8 * turned_)[..., None]
    for p, w in s["cut"]:
        q = step(.42, .58, t.blur(one(p, w), .35 * k)); e = np.clip(np.roll(t.blur(q, .5 * k), round(-.7 * k), 0) * 1., 0, 1); lip = np.clip(t.blur(q, .45 * k) * 2, 0, 1) * (1 - q); gy_, gx_ = np.gradient(t.blur(q, .5 * k)); low = step(0, .5, -gy_ * k * 1.2 - gx_ * k * .5)
        ys = Y[q > .5]; down = (Y - ys.min()) / max(float(np.ptp(ys)), 1); deep = ramp(down + .12 * np.sin(X / 9.), (0, .55, 1), (lin("#120F22"), lin("#1E1936"), lin("#43396A"))); pic = pic * (1 - lip[..., None] * .55) + np.array([1, 1, 1], F) * (lip * low * .9)[..., None]; pic = pic * (1 - q[..., None]) + deep * q[..., None]
    # what lies on something throws a small shade and stands darkly in its mirror
    for r, dy, much in ((.8, .4, .62), (2.8 * s["cast"], 1.7 * s["cast"], .50 if s["cast"] == 1 else .62)): sh = np.clip(np.roll(t.blur(m, r * k), (round(dy * k), round(dy * .4 * k)), (0, 1)) * 1.4, 0, 1) * (1 - m); t.C *= (1 - much * sh)[..., None]
    a = m[..., None]; t.C = t.C * (1 - a) + np.clip(pic, 0, 1) * a; t.A = t.A * (1 - m) + m


def build(t, S):
    for i, s in enumerate(S): lay(t, s, i + 1)
    return rim(t)


RIM = [.85, "#8C82AC"]


def rim(t):
    """Only where the whole thing ends: there the room is squeezed together, nearly black below and on the side away from the window, paler toward it."""
    k = t.k; edge = edt(np.pad(t.A > .5, 1))[1:-1, 1:-1].astype(F) / k; g = t.blur(t.A, 1.6 * k); gy, gx = np.gradient(g); l = np.maximum(np.hypot(gx, gy), 1e-6); to = (gx * .62 + gy * .78) / l                                    # 1: toward the window
    w = RIM[0]; q = step(w + .12, w - .12, edge) * .96; tone = ramp(to, (-.2, .35, .9), [lin(c) for c in ("#14101F", "#3A3352", RIM[1])]); t.C = t.C * (1 - q)[..., None] + tone * (q * t.A)[..., None]
    return t


@lru_cache(4)
def whole(job): t = build(Table(), fit(THINGS[job])); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things


def _across(q): return turned(q, -45)
def _cap(d, q): return [(54 + d * (x - 54), y) for x, y in P(q)]


def _cog(x, y, r, n, deep=.76, turn=0.):
    q = []
    for i in range(n):
        for d, z in ((-.30, deep), (-.19, 1), (.19, 1), (.30, deep)): t = 2 * math.pi * (i + d + turn) / n; q.append((x + z * r * math.sin(t), y - z * r * math.cos(t)))
    return q


def _drip(x, y, r, h): return curve(f"{x},{y - h} {x + r * .62},{y - r * .75} {x + r},{y + r * .1} {x + r * .7},{y + r * .72} {x},{y + r} {x - r * .7},{y + r * .72} {x - r},{y + r * .1} {x - r * .62},{y - r * .75}", True, 6)
def _slab(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h - w / 2)] + [(x + w / 2 + w / 2 * math.cos(t * math.pi / 14), y + h - w / 2 + w / 2 * math.sin(t * math.pi / 14)) for t in range(1, 14)] + [(x, y + h - w / 2)]


def _face(x, y, w, h, r, *cut): return body(soft(x, y, w, h, r), up=9, melt=1.5, tip=-.20, wave=.5, field=True, cut=cut)
def _t(q, w=0, a=45): return (turned(q, a), w) if w else turned(q, a)
def _m(d, q): return P(q) if d > 0 else _cap(-1, q)
def _leaf(x, y, h, w): return curve([(x, y), (x + w * .8, y - h * .28), (x + w, y - h * .56), (x + w * .5, y - h * .86), (x, y - h), (x - w * .5, y - h * .86), (x - w, y - h * .56), (x - w * .8, y - h * .28)], True, 6)
def _heart(x, y, k): return [(x + k * 16 * math.sin(t) ** 3, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]


THINGS = dict(
    phone=[body((_across(curve("14,41 30,31 54,28 78,31 94,41", n=20)), 21), *[_across(_cap(d, "5,36 30,36 32,56 4,54")) for d in (1, -1)], up=14, melt=2.2, tip=-.16), *[body((_across(_cap(d, "7,55 29.5,58.5")), 15.5), up=9, tip=.12, wave=0) for d in (1, -1)]],
    messages=[body(soft(3, 6, 66, 50, 22), "14,44 34,50 12,72", up=11, melt=2.4, tip=-.14, wave=1.5), body(soft(32, 36, 73, 52, 24), "78,78 97,72 99,103", up=12, melt=2.4, tip=-.12, wave=.6, field=True, cut=[disc(51, 64, 6), disc(68.5, 64, 6)]), body(disc(86, 64, 6.8), up=6, melt=0, drop="lime")],
    camera=[body(soft(9, 16, 19, 20, 6), up=7, drop="lime"), body(soft(3, 26, 102, 70, 18), curve("39,34 45,13 69,13 75,34", n=4), up=11, melt=2.6, wave=1.5, field=True), body(disc(54, 61, 29, n=90), up=8, melt=0, bulge=0, wave=0), body(disc(54, 61, 18, n=90), up=13, melt=0, drop="ink")],
    calendar=[body(soft(5, 15, 98, 89, 17), up=9, melt=1.5, tip=-.20, wave=.35, field=True, cut=[soft(12.5, 22.5, 83, 12, 6), ("32,59 42,53 42,89", 9), ("56,55 77,55 65,89", 9)]), *[body((f"{x},8 {x},28", 9.5), up=6, wave=0) for x in (32, 76)]],
    music=[body(("38,84 38,22", 11), ("92,72 92,12", 11), "32.5,13 97.5,2 97.5,26 32.5,37", turned(disc(24, 86, 21, 16), -18, 24, 86), turned(disc(78, 74, 21, 16), -18, 78, 74), up=12, melt=2., tip=.10)],
    pets=[body((curve("70,96 92,98 102,86 97,70 101,56"), 12), up=8, melt=1., tip=.15), body(curve("36,48 68,48 77,70 85,92 81,104 23,104 19,92 27,70", True, 6), up=15, melt=1.5, tip=.42), *[body((f"{52 + d * 11},84 {52 + d * 12.5},97", 17), up=8, melt=0, wave=0, tip=.12) for d in (-1, 1)],
          body(curve("17,30 14,7 19,3 36,14 52,12 68,14 85,3 90,7 87,30 86,46 72,60 52,64 32,60 18,46", True, 6), up=14, melt=1.2, tip=-.56, wave=.5, lean=.0, cut=[curve("46,46 58,46 52,52.5", True, 5)]), *[body(disc(52 + d * 17, 34, 8.4, 9), up=5, melt=0, wave=0, drop="lime", cut=[disc(52 + d * 17, 34, 2.5, 6.4)]) for d in (-1, 1)]],
    mail=[body(soft(3, 18, 102, 74, 15), up=9, melt=1.5, tip=-.20, wave=.6, field=True), body("7,19 101,19 63,60 54,64 45,60", up=8, melt=3., tip=.02, wave=.5), body(disc(54, 60, 10), up=8, melt=0, wave=0)],
    photos=[body(soft(3, 11, 102, 86, 16), up=9, melt=1.5, wave=.6, cut=[soft(15, 23, 78, 62, 8)]), body(disc(70, 41, 9.5), up=8, melt=0, wave=0, drop="lime"), body("16,84 16,68 38,42 54,63 65,53 92,76 92,84", up=8, melt=2., tip=-.05, wave=.6)],
    maps=[*[body(f"{x},{y} {x + 27},{120 - y} {x + 27},{166 - y} {x},{y + 46}", up=5, melt=.8, tip=t, bulge=.08, wave=.2, cut=[(f"{q},{(65 if q == 54 else 55) + 2} {q},{(65 if q == 54 else 55) + 44}", 3.8) for q in (27, 54, 81)]) for x, y, t in ((0, 65, -.86), (27, 55, -1.22), (54, 65, -.86), (81, 55, -1.22))], body(curve("54,86 43,62 30,43 27,27 35,11 54,2 73,11 81,27 78,43 65,62", True, 6), up=16, melt=2.2, tip=-.30, wave=.3, cast=2.), body(disc(54, 28, 11), up=8, melt=0, wave=0, drop="lime")],
    clock=[*[body(turned(_slab(x - 16, 28, 32, 24)[::-1], 180 + a, x, 28), up=9, melt=2., wave=0) for x, a in ((29, -38), (79, 38))], body(("54,6 54,22", 8), disc(54, 7, 6), up=6, wave=0), *[body((f"{54 + d * 24},88 {54 + d * 33},102", 11), up=7, wave=0) for d in (-1, 1)], body(disc(54, 60, 42, n=90), up=10, melt=0, bulge=0, wave=0), body(disc(54, 60, 31, n=90), up=5, melt=0, tip=-.22, wave=.5, field=True, cut=[("54,61 54,41", 7), ("54,61 68,69", 7)])],
    video=[body(soft(5, 40, 98, 62, 13), up=9, melt=1.5, tip=-.22, wave=.6, field=True), body(turned(soft(5, 20, 98, 19, 6), -11, 12, 34), up=8, melt=1., wave=.4, cut=[turned(f"{x},20 {x + 12},20 {x + 4},39 {x - 8},39", -11, 12, 34) for x in (28, 54, 80)]), body("43,54 72,71 43,88", up=9, melt=3., wave=0, drop="lime")],
    browser=[body((curve("66,5 40,2 17,16 8,40 16,65 38,81 60,82", n=8), 8), ("54,80 54,96", 9), soft(27, 92, 54, 12, 6), up=8, melt=1.5, wave=0), body(disc(60, 42, 34, n=90), up=20, melt=0, drop="ink"), body(curve("33,28 45,15 61,14 67,22 60,30 53,35 50,41 57,44 67,50 67,58 60,71 54,69 52,58 45,50 40,42 34,37", True, 5), up=5, bulge=.08, melt=1.2, wave=.2, tip=-1.05, lean=0), body(curve("76,20 84,26 90,36 91,46 87,56 80,58 76,48 72,40 74,30", True, 5), up=5, bulge=.08, melt=1.2, wave=.2, tip=-1.05, lean=0)],
    files=[body(soft(5, 13, 48, 30, 10), soft(5, 24, 98, 68, 12), up=8, melt=2., wave=.6), body(turned(soft(18, 24, 74, 50, 6), -3), up=5, melt=1., tip=-.30, wave=.4), body(soft(3, 45, 102, 54, 14), up=10, melt=1.5, tip=-.10, wave=.9, field=True)],
    weather=[body(disc(74, 32, 25), up=14, melt=0, wave=.4, drop="lime"), body(disc(27, 56, 19), disc(51, 45, 25), disc(79, 57, 18), soft(10, 52, 88, 23, 11), up=14, melt=2.6, tip=-.05), *[body(_drip(x, y, 7.6, 17), up=7, melt=.6, wave=0) for x, y in ((29, 94), (54, 98), (79, 94))]],
    settings=[body(_cog(41, 43, 40, 8), up=11, melt=2.2, wave=.8, holes=[disc(41, 43, 13)]), body(_cog(84, 84, 24, 7, .74, .2), up=9, melt=1.7, wave=.4, holes=[disc(84, 84, 7.5)])],
    store=[body(soft(11, 38, 86, 65, 7), up=8, melt=1.5, tip=-.22, wave=.6, field=True, cut=[soft(21, 63, 23, 36, 5), soft(54, 63, 33, 23, 5)]), *[body(_slab(3 + 20.4 * i, 7, 20.4, 46), up=8, melt=1.2, wave=0, drop="lime" if i == 2 else None) for i in range(5)]],
    notes=[_face(14, 5, 78, 98, 12, ("36,30 76,30", 7), ("36,48 76,48", 7), ("36,66 58,66", 7)), *[body((f"8,{y} 23,{y}", 8), up=6, wave=0) for y in (24, 54, 84)], body(turned("52.5,38 67.5,38 67.5,85 60,103 52.5,85", 35, 60, 103), up=9, melt=1.4, tip=.10, wave=.2, cast=1.6)],
    calculator=[_face(14, 3, 80, 102, 14, soft(25, 14, 58, 21, 6)), *[body(soft(x - 7.5, y - 7, 15, 14, 5), up=7, wave=0, drop="lime" if (x, y) == (75, 90) else None) for y in (50, 70, 90) for x in (33, 54, 75)]],
    games=[body(curve([(54 + d * x, y) for d, q in ((1, ((0, 30), (22, 25), (40, 33), (50, 62), (50, 84), (38, 91), (26, 79), (15, 71), (0, 71))), (-1, ((15, 71), (26, 79), (38, 91), (50, 84), (50, 62), (40, 33), (22, 25)))) for x, y in q], True, 6), up=13, melt=2., tip=-.12, wave=.8, field=True, cut=[("30,38 30,60", 9), ("19,49 41,49", 9)]), body(disc(72, 56, 6.4), up=6, melt=0, wave=0), body(disc(86, 43, 6.4), up=6, melt=0, wave=0, drop="lime")],
    health=[body(_heart(54, 50, 3.15), up=16, melt=2., tip=-.05, cut=[("20,54 38,54 46,36 58,72 66,54 88,54", 7)])],
    contacts=[body(curve("8,104 10,84 26,70 54,65 82,70 98,84 100,104", n=8), up=14, melt=2.5, tip=.02, cut=[("41,72 54,86 67,72", 5.5)]), body(disc(54, 34, 25, 28), up=17, melt=0, tip=-.02, cast=1.4)],
    wallet=[body(turned(soft(16, 5, 66, 40, 5), -7, 50, 25), up=5, melt=1., wave=.3, tip=-.35), _face(4, 28, 94, 74, 14), body(soft(4, 21, 94, 40, 13), up=8, melt=2., tip=.05, cast=1.2), body(soft(68, 50, 43, 27, 13), up=8, melt=1., wave=0, cast=1.3), body(disc(84, 63.5, 6.5), up=6, melt=0, wave=0, drop="lime")],
    bank=[body(soft(12, 34, 84, 56, 3), up=5, drop="ink"), *[body((f"{x},42 {x},84", 14), up=9, wave=0) for x in (24, 54, 84)], body("54,3 105,33 105,41 3,41 3,33", up=9, melt=2., wave=.5, cut=[disc(54, 25, 5.5)], cast=1.2), body(soft(3, 87, 102, 16, 6), up=8, wave=.3)],
    shopping=[body("15,34 93,34 101,103 7,103", up=10, melt=3.4, tip=-.18, wave=.9, field=True), body((curve("34,56 34,24 40,10 54,5 68,10 74,24 74,56"), 8), up=6, wave=0, cast=1.3)],
    food=[body(disc(54, 54, 33, n=90), up=8, melt=0, bulge=0, wave=0), body(disc(54, 54, 21, n=90), up=5, melt=0, tip=-.10, wave=.5), body(*[(f"{x},10 {x},32", 4.6) for x in (1.5, 9, 16.5)], (curve("1.5,30 3,40 9,44 15,40 16.5,30"), 5), ("9,42 9,96", 8), up=6, melt=.8, wave=0), body(curve("95,8 104,14 107,34 105,56 95,58", True, 6), ("99,54 99,96", 8), up=6, melt=1., wave=0)],
    flights=[body(*[_t(f"{x},44 {x},60", 9) for x in (30, 78)], up=6, wave=0), body(_t("54,13 54,94", 16), _t("54,34 106,68 106,78 54,64 2,78 2,68"), _t("54,80 78,96 78,104 54,97 30,104 30,96"), up=11, melt=2.4, wave=.6, cut=[_t("50,17 58,17", 5.5)])],
    travel=[body((curve("36,30 37,12 44,7 64,7 71,12 72,30"), 8), up=6, wave=0), _face(4, 24, 100, 78, 15), *[body(soft(x, 22, 12, 82, 4), up=6, wave=.3, tip=.16) for x in (17, 79)], body(("62,10 57,40", 3.4), up=3, wave=0), body(turned(soft(45, 38, 22, 32, 6), 7, 56, 38), up=6, melt=1., wave=0, drop="lime", cut=[disc(55, 45, 3)])],
    car=[body(soft(2, 48, 104, 34, 14), "20,54 36,24 72,24 90,54", up=12, melt=3., tip=-.10, wave=.8, cut=["33,48 42,32 53,32 53,48", "59,48 59,32 69,32 78,48"]), *[body(disc(x, 81, 15), up=8, melt=0, drop="ink") for x in (28, 80)], *[body(disc(x, 81, 7.5), up=6, melt=0, wave=0) for x in (28, 80)], body(disc(98, 61, 5.5), up=5, melt=0, wave=0, drop="lime")],
    train=[body("73,8 95,8 90,42 78,42", up=8, melt=1.4, wave=0), body(disc(57, 38, 9), up=8, melt=0, wave=0), body(soft(32, 36, 68, 38, 15), up=13, melt=1.5, wave=.6), body(soft(6, 14, 38, 60, 6), soft(1, 9, 48, 12, 5), up=8, melt=1., wave=.4, tip=-.10, cut=[soft(15, 28, 20, 20, 4)]), body(soft(5, 70, 92, 11, 4), "88,72 107,97 86,97", up=6, melt=1.2, wave=0), *[body(disc(x, y, r), up=7, melt=0, wave=0, cut=[disc(x, y, r * .34)]) for x, y, r in ((25, 85, 16), (56, 90, 11), (78, 90, 11))]],
    fitness=[body(_t("4,54 104,54", 10, -32), up=7, wave=0), *[body(_t(soft(54 + d * x - w / 2, 54 - h / 2, w, h, 6), 0, -32), up=9, wave=.3) for d in (-1, 1) for x, w, h in ((40, 13, 46), (25, 17, 70))]],
    news=[body(turned(soft(22, 7, 78, 92, 7), 6, 60, 54), up=6, melt=1., tip=.18, wave=.4), _face(6, 8, 80, 96, 8, soft(17, 20, 58, 13, 4), soft(17, 43, 27, 25, 4), ("54,47 73,47", 6), ("54,64 73,64", 6), ("20,83 70,83", 6))],
    books=[q for x, y, w, v in ((4, 76, 98, .10), (12, 50, 88, .30), (5, 24, 92, .02)) for q in (body(soft(x, y, w, 25, 9), up=9, melt=1., wave=.3, tip=v), body(soft(x + 26, y + 6.4, w - 24, 12.6, 3), up=4, melt=.6, wave=0, tip=-.50))] + [body("66,57 80,57 80,86 73,78 66,86", up=5, melt=1., wave=0, drop="lime")],
    recorder=[body(soft(78, 48, 13, 24, 5), up=6, wave=0), body(soft(33, 18, 42, 20, 3), up=6, wave=0, tip=.5), body(soft(27, -10, 54, 37, 18), up=12, melt=1., wave=0, cut=[disc(x, y, 3.1) for y, X in ((-1, (45, 54, 63)), (8.5, (40.5, 49.5, 58.5, 67.5)), (18, (45, 54, 63))) for x in X]), _face(22, 32, 64, 84, 15, soft(30, 42, 48, 32, 7)), *[body((f"{x},{58 - h} {x},{58 + h}", 5), up=4, wave=0, tip=-.5) for x, h in ((38, 3), (46, 8), (54, 11), (62, 6), (70, 2.5))], body(disc(54, 94, 11.5), up=8, melt=0, wave=0, drop="lime")],
    podcasts=[body((curve("18,40 19,56 30,72 54,79 78,72 89,56 90,40"), 8.5), ("54,79 54,98", 8.5), soft(28, 93, 52, 12, 6), up=7, melt=1., wave=0), body(soft(33, 3, 42, 65, 21), up=15, melt=1., wave=.5, cut=[(f"43,{y} 65,{y}", 5.5) for y in (22, 35, 48)])],
    radio=[body(("26,34 84,7", 5.5), disc(86, 6, 5.5), up=5, wave=0), _face(3, 30, 102, 72, 15, soft(61, 43, 35, 17, 5)), body(disc(33, 66, 22), up=7, melt=0, bulge=0, wave=0), body(disc(33, 66, 14.5), up=9, melt=0, drop="ink"), body(("83,45 83,58", 5), up=4, wave=0, drop="lime"), *[body(disc(x, 80, 7.6), up=6, melt=0, wave=0) for x in (69, 88)]],
    tv=[body(("35,86 25,104", 9), ("73,86 83,104", 9), ("54,24 33,4", 5.5), ("54,24 75,4", 5.5), up=6, wave=0), _face(2, 20, 104, 71, 16), body(soft(12, 30, 67, 51, 14), up=11, melt=1., drop="ink"), *[body(disc(92, y, 6.4), up=6, melt=0, wave=0) for y in (42, 62)]],
    translate=[body(soft(2, 3, 62, 56, 16), "12,50 34,54 10,77", up=10, melt=2., tip=-.30, wave=.5, cut=[("18,43 29,16 40,43", 6.4), ("23,34 35,34", 5.4)]), body(soft(42, 37, 64, 58, 16), "76,90 97,86 99,106", up=10, melt=2., tip=-.34, wave=.5, cast=1.4, cut=[("74,46 74,54", 6), ("56,59 92,59", 6), (curve("85,60 78,74 57,87"), 6), (curve("63,60 70,74 91,87"), 6)])],
    school=[body(curve("22,46 22,74 34,87 54,91 74,87 86,74 86,46", n=8), up=11, melt=1.6, tip=.10), body("54,9 107,36 54,64 1,36", up=8, melt=2., tip=-.16, wave=.6, cast=1.5), body((curve("54,36 80,42 95,50 95,70"), 5), "89,68 101,68 104,95 86,95", up=6, melt=.8, wave=0, drop="lime")],
    drawing=[body(curve("50,8 82,13 102,36 98,60 82,67 72,74 76,90 62,101 34,96 10,77 4,48 18,20", True, 6), up=10, melt=2., tip=-.12, wave=.8, field=True, holes=[disc(43, 76, 9)], cut=[disc(32, 33, 8), disc(57, 25, 8), disc(80, 39, 8)]), body(disc(23, 57, 9), up=6, melt=0, wave=0, drop="lime"), body(turned(curve("61,40 66,34 71,40 70,72 75,87 66,107 57,87 62,72", True, 6), 33, 66, 106), up=7, melt=.8, wave=0, cast=1.5)],
    recipes=[body(curve("54,24 40,15 20,14 5,18", n=6) + [(5, 91)] + curve("5,91 22,87 40,89 54,98", n=6), up=8, melt=1.6, tip=-.30, wave=.5, cut=[(f"17,{y} 42,{y + 2}", 6) for y in (35, 51, 67)]), body(curve("54,24 68,15 88,14 103,18", n=6) + [(103, 91)] + curve("103,91 86,87 68,89 54,98", n=6), up=8, melt=1.6, tip=-.24, wave=.5), body(disc(80, 40, 11, 15), ("80,50 80,80", 6.5), up=8, melt=1., tip=.24, wave=0, cast=1.3)],
    coffee=[body(disc(50, 90, 48, 12), up=8, melt=0, wave=.3), body((curve("78,44 96,42 101,54 92,67 74,69"), 8.5), up=6, wave=0), body(curve("10,32 13,58 26,80 38,86 62,86 74,80 87,58 90,32", n=7), up=13, melt=1.2, cast=1.2), body(disc(50, 33, 40, 11), up=6, melt=0, wave=0, tip=-.10), body(disc(50, 34, 32, 7), up=4, melt=0, wave=0, drop="ink"), *[body((curve(f"{x},18 {x - 5},11 {x + 3},3"), 5.5), up=4, wave=0) for x in (40, 60)]],
    tickets=[body(turned(soft(8, 14, 92, 46, 9), -16, 54, 40), up=7, melt=1.2, tip=.10, wave=.5, holes=[turned(disc(70, y, 6), -16, 54, 40) for y in (14,)]), body(turned(soft(5, 46, 98, 49, 9), 7, 54, 70), up=8, melt=1.2, tip=-.26, wave=.5, cast=1.5, holes=[turned(disc(71, y, 6.5), 7, 54, 70) for y in (46, 95)], cut=[(turned(f"71,{y} 71,{y + 3}", 7, 54, 70), 5) for y in (59, 69, 79)] + [(turned(f"20,{y} {x},{y}", 7, 54, 70), 7) for y, x in ((63, 54), (78, 42))])],
    flashlight=[body(_t(soft(0, 43, 56, 22, 8), 0, -36), up=9, wave=.3), body(_t("50,43 72,29 72,79 50,65", 0, -36), up=11, melt=1.6, wave=.3), body(_t(soft(69, 26, 11, 56, 5), 0, -36), up=6, wave=0, tip=-.2), body(_t(disc(29, 54, 5.4), 0, -36), up=5, melt=0, wave=0), *[body(_t(q, 8, -36), up=6, wave=0, drop="lime") for q in ("91,54 108,54", "89,34 103,24", "89,74 103,84")]],
    compass=[*[body(turned("54,1 63,20 45,20" if a else "54,-6 65,20 43,20", a, 54, 61), up=6, melt=1., wave=0) for a in (0, 90, 180, 270)], body(disc(54, 61, 45, n=90), up=10, melt=0, bulge=0, wave=0), body(disc(54, 61, 34, n=90), up=9, melt=0, tip=.55, drop="ink"), body(turned("54,30 63.5,61 44.5,61", 34, 54, 61), up=5, melt=1., wave=0, drop="lime"), body(turned("54,92 63.5,61 44.5,61", 34, 54, 61), up=5, melt=1., wave=0, tip=-.5), body(disc(54, 61, 5), up=4, melt=0, wave=0)],
    scanner=[_face(25, 15, 58, 78, 8, ("39,32 69,32", 6.5), ("39,75 58,75", 6.5)), *[body((q, 9), up=6, melt=.8, wave=0) for q in ("4,28 4,4 28,4", "80,4 104,4 104,28", "4,80 4,104 28,104", "80,104 104,104 104,80")], body(("6,54 102,54", 10), up=7, wave=0, cast=1.6)],
    passwords=[body(("46,46 98,98", 13), ("78,80 93,65", 11), ("92,94 106,80", 11), up=8, melt=1.2, wave=.3), body(disc(33, 33, 30), up=11, melt=1., wave=.4, holes=[disc(27, 27, 10)])],
    security=[body((curve("29,56 29,30 37,13 54,6 71,13 79,30 79,56"), 12.5), up=8, wave=0), body(soft(10, 45, 88, 59, 15), up=11, melt=1.6, tip=-.16, wave=.7, field=True, cast=1.2, cut=[disc(54, 68, 8.5), ("54,70 54,87", 7.5)])],
    assistant=[body(disc(54, 95, 10), up=8, melt=0, wave=0), body(("54,8 54,34", 12), disc(54, 8, 9), up=8, melt=1.4, wave=0), body(curve("54,30 68,35 76,56 82,76 98,87 97,94 11,94 10,87 26,76 32,56 40,35", True, 7), up=15, melt=1.4, wave=.6, tip=-.02)],
    search=[body(("70,70 100,100", 16), up=9, wave=0), body(disc(42, 42, 39, n=90), up=9, melt=0, bulge=0, wave=0), body(disc(42, 42, 27, n=90), up=7, melt=0, wave=.4, tip=1.22, lean=.12)],
    downloads=[body(("9,64 9,98 99,98 99,64", 14), up=8, melt=1.4, wave=.3), body("43,3 65,3 65,38 86,38 54,74 22,38 43,38", up=11, melt=3., wave=.3, drop="lime")],
    cloud=[body(disc(76, 24, 19), disc(95, 35, 14), disc(58, 35, 13), soft(46, 29, 63, 20, 10), up=11, melt=2.4, tip=-.02), body(disc(20, 77, 16), disc(43, 65, 23), disc(70, 76, 17), soft(4, 72, 83, 24, 12), up=14, melt=2.6, tip=-.12, cast=1.5)],
    home=[body(soft(75, 8, 15, 34, 3), up=6, wave=0), body("16,48 54,14 92,48 92,103 16,103", up=10, melt=2.4, tip=-.24, wave=.6, field=True, cut=[soft(27, 62, 22, 41, 5)]), body(("7,54 54,11 101,54", 13.5), up=8, melt=1.2, wave=.2, cast=1.4), body(soft(61, 63, 18, 18, 4), up=6, melt=.8, wave=0, drop="lime")],
    people=[body(curve("48,90 50,72 62,62 78,59 94,62 105,74 106,90", n=8), up=11, melt=2., tip=.10), body(disc(81, 31, 18, 20), up=13, melt=0), body(curve("2,104 4,84 18,73 40,69 62,73 76,84 78,104", n=8), up=13, melt=2.2, tip=-.04, cast=1.5, cut=[("30,75 40,86 50,75", 5)]), body(disc(40, 41, 21, 24), up=15, melt=0, tip=-.10, cast=1.5)],
    plants=[*[body(turned(_leaf(54, 66, 62, 12.5), a, 54, 66), up=9, melt=.8, wave=.3) for a in (-40, 40)], body(_leaf(54, 66, 65, 14), up=9, melt=.8, wave=.3, drop="lime"), body("24,68 84,68 77,104 31,104", up=11, melt=2.4, tip=-.04), body(soft(17, 58, 74, 17, 7), up=8, wave=.3)],
    sleep=[body(disc(50, 50, 47, n=90), up=14, melt=1.4, wave=.6, holes=[disc(75, 35, 39, n=90)]), body(disc(62, 85, 13), disc(80, 77, 18), disc(97, 87, 11), soft(50, 82, 58, 17, 8), up=11, melt=2.2, tip=-.14, cast=1.5)],
    calm=[body(disc(54, 88, 52, 15), up=8, melt=0, wave=.4, tip=.10), *[body(turned(_leaf(54, 90, h, w), a, 54, 90), up=9, melt=.8, wave=.2, tip=v, cast=1.2) for a, h, w, v in ((-66, 52, 14, .1), (66, 52, 14, .1), (-35, 66, 16, 0), (35, 66, 16, 0), (0, 76, 18, -.10))]],
    sports=[*[body((curve(_m(d, "26,16 6,17 6,34 16,46 34,50")), 7.5), up=6, wave=0) for d in (1, -1)], body(("54,60 54,88", 11), up=8, wave=0), body(soft(31, 82, 46, 12, 5), soft(23, 92, 62, 13, 5), up=7, wave=0), body(curve("19,9 21,34 33,56 46,66 62,66 75,56 87,34 89,9", n=7), up=14, melt=1.2, tip=-.26), body(disc(54, 10, 36, 7), up=5, melt=0, wave=0, tip=-.1), body(disc(54, 10.5, 28, 4), up=3, melt=0, wave=0, drop="ink")],
    work=[body((curve("36,34 37,16 43,11 65,11 71,16 72,34"), 8.5), up=6, wave=0), _face(3, 30, 102, 70, 13), body(curve("3,38 6,30 14,27 94,27 102,30 105,38 104,58 80,65 54,67 28,65 4,58", True, 5), up=8, melt=1., wave=.6, tip=.03, cast=1.3), body(soft(45, 57, 18, 19, 5), up=7, wave=0, cast=1.2)],
    gifts=[_face(11, 48, 86, 55, 8), body(soft(46, 46, 16, 57, 3), up=5, wave=0, drop="lime"), body(soft(4, 34, 100, 22, 7), up=8, wave=.3, cast=1.3), body(soft(46, 33, 16, 23, 3), up=5, wave=0, drop="lime"), *[body((curve(_m(d, "54,32 38,31 24,22 26,9 40,8 50,19"), True, 7), 8), up=6, melt=.8, wave=0, drop="lime") for d in (1, -1)], body(disc(54, 30, 7), up=6, melt=0, wave=0, drop="lime")],
    tasks=[_face(11, 9, 86, 95, 13, *[q for y in (38, 60) for q in ((f"23,{y} 30,{y + 7} 41,{y - 7}", 6.5), (f"54,{y} 82,{y}", 7))], ("54,82 82,82", 7)), body(soft(35, 2, 38, 19, 7), up=8, wave=0, cast=1.2), body(("22,82 30,90 43,73", 8), up=5, melt=.6, wave=0, drop="lime")],
    meetings=[body(soft(17, 2, 74, 40, 17), "33,38 48,40 32,54", up=11, melt=2., tip=-.14, wave=.6, cut=[disc(x, 22, 5.2) for x in (36, 54, 72)]), *[q for x, v in ((25, 0), (83, .06)) for q in (body(curve(f"{x - 24},104 {x - 22},90 {x - 12},83 {x},81 {x + 12},83 {x + 22},90 {x + 24},104", n=7), up=10, melt=1.8, tip=v), body(disc(x, 66, 13.5, 15), up=11, melt=0, tip=v, cast=1.2))]],
)
STYLE = dict(name="Bright Metal", has=tuple(THINGS), draw=draw, halo=.55, edge=.8)
