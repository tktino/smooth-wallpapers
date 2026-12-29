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


def body(*shapes, up=9., tip=0., melt=1.6, cut=(), drop=None, bulge=.22, wave=1., holes=(), ball=None, lean=.34, field=False):
    """One pour. shapes: outlines, or (path, width) for a rod; they melt together. up: how thick it is at the rim; bulge: how much it goes on rising toward its middle; wave: how unquiet the surface still is; tip: how far it leans back (it then sees more of the wall) or forward (more of the floor); melt: how far corners are rounded off; cut: hollows; drop: a drop of color; lean: how askew the room hangs in it; field: a gray field on the floor; ball: where the lime ball of the room shows in it, if it does: (from the left, from the floor)."""
    f = lambda s: (P(s[0]), s[1]) if isinstance(s, tuple) and len(s) == 2 and not isinstance(s[1], (tuple, list)) else (P(s), 0)
    return dict(shapes=[f(s) for s in shapes], up=up, tip=tip, melt=melt, cut=[f(c) for c in cut], drop=drop, bulge=bulge, wave=wave, ball=ball, lean=lean, field=field, holes=[P(h) for h in holes])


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
    wall = over(wall, "#D3CBE4", 1 - s(-.62, a)); wall = over(wall, "#DAD3E8", s(.84, a)); wall = over(wall, "#6B677F", s(1.22, a)); wall = over(wall, "#B3A6D0", s(1.75, a, .06)); wall = over(wall, "#A79CC9", 1 - s(-1.62, a, .06)); wall = over(wall, "#463C64", step(1.8, 2.4, np.abs(a)))
    x, y = (a + 1.0) / .29, (e - .60) / .34; pane = step(1.04, .96, np.maximum(np.abs(x), np.abs(y))); bars = np.maximum(step(.10, .05, np.abs(x)), step(.09, .045, np.abs(np.abs(y) - .34))); wall = over(wall, "#FFFFFF", pane * (1 - .45 * bars))
    pic = over(wall, ramp(e, (1.35, 1.8, 2.4), [lin(c) for c in ("#EFEBF6", "#A99FC6", "#463C64")]), s(1.02, e))                                                                                    # the ceiling
    floor = ramp(-e, (0, .10, .30, .62, 1.15, 1.45, 1.75), [lin(c) for c in ("#5C5570", "#A198B8", "#CAC2DC", "#D2CAE3", "#B6ADCC", "#777092", "#443D5A")])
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
    for r, dy, much in ((.8, .4, .62), (2.8, 1.7, .50)): sh = np.clip(np.roll(t.blur(m, r * k), (round(dy * k), round(dy * .4 * k)), (0, 1)) * 1.4, 0, 1) * (1 - m); t.C *= (1 - much * sh)[..., None]
    a = m[..., None]; t.C = t.C * (1 - a) + np.clip(pic, 0, 1) * a; t.A = t.A * (1 - m) + m


def build(t, S):
    for i, s in enumerate(S): lay(t, s, i + 1)
    return rim(t)


RIM = [.70, "#8C82AC"]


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


THINGS = dict(
    phone=[body((_across(curve("14,41 30,31 54,28 78,31 94,41", n=20)), 21), *[_across(_cap(d, "5,36 30,36 32,56 4,54")) for d in (1, -1)], up=14, melt=2.2, tip=-.16), *[body((_across(_cap(d, "7,55 29.5,58.5")), 15.5), up=9, tip=.12, wave=0) for d in (1, -1)]],
    messages=[body(soft(3, 6, 66, 50, 22), "14,44 34,50 12,72", up=11, melt=2.4, tip=-.14, wave=1.5), body(soft(32, 36, 73, 52, 24), "78,78 97,72 99,103", up=12, melt=2.4, tip=-.12, wave=.6, field=True, cut=[disc(51, 64, 6), disc(68.5, 64, 6)]), body(disc(86, 64, 6.8), up=6, melt=0, drop="lime")],
    camera=[body(soft(17, 15, 20, 20, 6), up=7, drop="lime"), body(soft(3, 26, 102, 70, 18), curve("36,34 42,14 66,14 72,34", n=4), up=11, melt=2.6, wave=1.5, field=True), body(disc(54, 61, 29, n=90), up=8, melt=0, bulge=0, wave=0), body(disc(54, 61, 18, n=90), up=13, melt=0, drop="ink")],
    calendar=[body(soft(5, 15, 98, 89, 17), up=9, melt=1.5, tip=-.20, wave=.35, field=True, cut=[soft(12.5, 22.5, 83, 12, 6), ("32,59 42,53 42,89", 9), ("56,55 77,55 65,89", 9)]), *[body((f"{x},8 {x},28", 9.5), up=6, wave=0) for x in (32, 76)]],
    music=[body(("38,84 38,22", 11), ("92,72 92,12", 11), "32.5,13 97.5,2 97.5,26 32.5,37", turned(disc(24, 86, 21, 16), -18, 24, 86), turned(disc(78, 74, 21, 16), -18, 78, 74), up=12, melt=2., tip=.10)],
    pets=[body((curve("70,96 92,98 102,86 97,70 101,56"), 12), up=8, melt=1., tip=.15), body(curve("36,48 68,48 77,70 85,92 81,104 23,104 19,92 27,70", True, 6), up=15, melt=1.5, tip=.42), *[body((f"{52 + d * 11},84 {52 + d * 12.5},97", 17), up=8, melt=0, wave=0, tip=.12) for d in (-1, 1)],
          body(curve("17,30 14,7 19,3 36,14 52,12 68,14 85,3 90,7 87,30 86,46 72,60 52,64 32,60 18,46", True, 6), up=14, melt=1.2, tip=-.56, wave=.5, lean=.0, cut=[curve("46,46 58,46 52,52.5", True, 5)]), *[body(disc(52 + d * 17, 34, 8.4, 9), up=5, melt=0, wave=0, drop="lime", cut=[disc(52 + d * 17, 34, 2.5, 6.4)]) for d in (-1, 1)]],
    mail=[body(soft(3, 18, 102, 74, 15), up=9, melt=1.5, tip=-.20, wave=.6, field=True), body("7,19 101,19 63,60 54,64 45,60", up=8, melt=3., tip=.02, wave=.5), body(disc(54, 60, 10), up=8, melt=0, wave=0)],
    photos=[body(soft(3, 11, 102, 86, 16), up=9, melt=1.5, wave=.6, cut=[soft(15, 23, 78, 62, 8)]), body(disc(70, 41, 9.5), up=8, melt=0, wave=0, drop="lime"), body("16,84 16,68 38,42 54,63 65,53 92,76 92,84", up=8, melt=2., tip=-.05, wave=.6)],
    maps=[body("3,40 36,30 36,94 3,104", up=6, melt=1.2, tip=-.25, wave=.6), body("72,40 105,30 105,94 72,104", up=6, melt=1.2, tip=-.25, wave=.6), body("36,30 72,40 72,104 36,94", up=6, melt=1.2, tip=.22, wave=.6), body(curve("54,82 41,54 32,38 32,22 41,9 54,4 67,9 76,22 76,38 67,54", True, 6), up=13, melt=2.2, tip=-.05, wave=.5), body(disc(54, 27, 9.5), up=7, melt=0, wave=0, drop="lime")],
    clock=[*[body(turned(_slab(x - 16, 28, 32, 24)[::-1], 180 + a, x, 28), up=9, melt=2., wave=0) for x, a in ((29, -38), (79, 38))], body(("54,6 54,22", 8), disc(54, 7, 6), up=6, wave=0), *[body((f"{54 + d * 24},88 {54 + d * 33},102", 11), up=7, wave=0) for d in (-1, 1)], body(disc(54, 60, 42, n=90), up=10, melt=0, bulge=0, wave=0), body(disc(54, 60, 31, n=90), up=5, melt=0, tip=-.22, wave=.5, field=True, cut=[("54,61 54,41", 7), ("54,61 68,69", 7)])],
    video=[body(soft(5, 40, 98, 62, 13), up=9, melt=1.5, tip=-.22, wave=.6, field=True), body(turned(soft(5, 20, 98, 19, 6), -11, 12, 34), up=8, melt=1., wave=.4, cut=[turned(f"{x},20 {x + 12},20 {x + 4},39 {x - 8},39", -11, 12, 34) for x in (28, 54, 80)]), body("43,54 72,71 43,88", up=9, melt=3., wave=0, drop="lime")],
    browser=[body((curve("66,5 40,2 17,16 8,40 16,65 38,81 60,82", n=8), 8), ("54,80 54,96", 9), soft(27, 92, 54, 12, 6), up=8, melt=1.5, wave=0), body(disc(60, 42, 34, n=90), up=20, melt=0, drop="ink"), body(curve("33,28 45,15 61,14 67,22 60,30 53,35 50,41 57,44 67,50 67,58 60,71 54,69 52,58 45,50 40,42 34,37", True, 5), up=7, melt=1.2, wave=.4), body(curve("76,20 84,26 90,36 91,46 87,56 80,58 76,48 72,40 74,30", True, 5), up=7, melt=1.2, wave=.4)],
    files=[body(soft(5, 13, 48, 30, 10), soft(5, 24, 98, 68, 12), up=8, melt=2., wave=.6), body(turned(soft(18, 24, 74, 50, 6), -3), up=5, melt=1., tip=-.30, wave=.4), body(soft(3, 45, 102, 54, 14), up=10, melt=1.5, tip=-.10, wave=.9, field=True)],
    weather=[body(disc(74, 32, 25), up=14, melt=0, wave=.4, drop="lime"), body(disc(27, 56, 19), disc(51, 45, 25), disc(79, 57, 18), soft(10, 52, 88, 23, 11), up=14, melt=2.6, tip=-.05), *[body(_drip(x, y, 7.6, 17), up=7, melt=.6, wave=0) for x, y in ((29, 94), (54, 98), (79, 94))]],
    settings=[body(_cog(41, 43, 40, 8), up=11, melt=2.2, wave=.8, holes=[disc(41, 43, 13)]), body(_cog(84, 84, 24, 7, .74, .2), up=9, melt=1.7, wave=.4, holes=[disc(84, 84, 7.5)])],
    store=[body(soft(11, 38, 86, 65, 7), up=8, melt=1.5, tip=-.22, wave=.6, field=True, cut=[soft(21, 63, 23, 36, 5), soft(54, 63, 33, 23, 5)]), *[body(_slab(3 + 20.4 * i, 7, 20.4, 46), up=8, melt=1.2, wave=0, drop="lime" if i == 2 else None) for i in range(5)]],
)
STYLE = dict(name="Bright Metal", has=tuple(THINGS), draw=draw, halo=.9, edge=.35)
