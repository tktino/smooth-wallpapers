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
    wall = over(wall, "#DDD8E8", 1 - s(-.62, a)); wall = over(wall, "#EDEAF3", s(.84, a)); wall = over(wall, "#6B677F", s(1.22, a)); wall = over(wall, "#B3A6D0", s(1.75, a, .06)); wall = over(wall, "#A79CC9", 1 - s(-1.62, a, .06))
    x, y = (a + 1.0) / .29, (e - .60) / .34; pane = step(1.04, .96, np.maximum(np.abs(x), np.abs(y))); bars = np.maximum(step(.10, .05, np.abs(x)), step(.09, .045, np.abs(np.abs(y) - .34))); wall = over(wall, "#FFFFFF", pane * (1 - .45 * bars))
    pic = over(wall, "#F6F3FA", s(1.02, e))                                                                                    # the ceiling
    floor = ramp(-e, (0, .10, .30, .62, 1.15, 1.5), [lin(c) for c in ("#5C5570", "#A9A2BC", "#DDD8E8", "#EDE9F4", "#C9BCDD", "#8E7FAE")])
    if field: q = np.hypot((a - .52) / .50, (e + .50) / .24); floor = over(floor, "#8A849C", step(1.05, .95, q))      # a gray field on the floor; small things leave it out
    pic = over(pic, "#0E0D15", s(.05, -e + .10)); pic = over(pic, floor, s(.05, -e))
    if ball: x, y = ball; q = np.hypot(a - x, e - y); pic = over(pic, ramp((y - e) / .17, (-1, .2, 1), [lin(c) for c in ("#DDF04A", "#B9D81C", "#6C7D08")]), step(.18, .15, q))
    return pic


def lay(t, s, seed=1):
    k = t.k; one = lambda p, w: t.line(p, w) if w else t.shape(p); m = np.maximum.reduce([one(p, w) for p, w in s["shapes"]])
    for h in s["holes"]: m = m * (1 - t.shape(h))
    if s["melt"]: m = step(.40, .60, t.blur(m, s["melt"] * k))
    # how high it stands: steep at the rim, then slowly rising to the middle, and nowhere quite still
    v = pour(m.astype(F), k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-2 * v / u)), 0, None)) + s["bulge"] * np.sqrt(2 * v); calm = t.blur(np.roll(t.n["soft"], seed * 131, 1), 11 * k); z = z + s["wave"] * calm / calm.std() * step(0, 9, v ** .5)
    z = t.blur(z, .40 * k); gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny, nz = -gx / l, gy / l, 1 / l; edge = edt(np.pad(m > .5, 1))[1:-1, 1:-1].astype(F) / k; X, Y = t.x, t.y
    # the mirrored direction; a thing has a place in the room too, so the picture goes on from one part to the next
    rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1; a = np.arctan2(rx, rz) + .42 * (X - 54) / 54; e = np.arcsin(np.clip(ry, -1, 1)) + .38 * (54 - Y) / 54 + s["tip"]; e = e + s["lean"] * a; pic = room(a, e, s["ball"], s["field"])                          # the metal hangs a little askew, so nothing in it lies level
    if s["drop"]:
        d, b, c = (lin(v) for v in DROP[s["drop"]]); lum = pic @ np.array([.21, .72, .07], F); hot = step(.80, .97, lum) * step(.2, .5, e)
        if s["drop"] == "ink": pic = pic * .10 + d + (b - d) * step(.2, -.9, e)[..., None]
        else: pic = d + (b - d) * np.clip(.25 + 1.0 * lum ** .6, 0, 1)[..., None]
        pic = pic * (1 - hot[..., None]) + c * .3 * hot[..., None] + .7 * hot[..., None]
    # where it turns away: a thin bright line, and outside it the metal's own firm, dark rim
    turned_ = step(1.5, 1.7, edge) * step(2.7, 2.2, edge) * (.25 + .75 * step(-.2, .7, ny * .8 - nx * .6)); pic = pic + (np.array([1, .98, 1], F) - pic) * (.75 * turned_)[..., None]
    rim = step(1.72, 1.48, edge); wall = lin("#241D38") if not s["drop"] else lin(DROP[s["drop"]][0]); pic = pic * (1 - .95 * rim)[..., None] + wall * (.95 * rim)[..., None]
    for p, w in s["cut"]:
        q = step(.42, .58, t.blur(one(p, w), .35 * k)); e = np.clip(np.roll(t.blur(q, .5 * k), round(-.7 * k), 0) * 1., 0, 1); lip = np.clip(t.blur(q, .45 * k) * 2, 0, 1) * (1 - q); gy_, gx_ = np.gradient(t.blur(q, .5 * k)); low = step(0, .5, -gy_ * k * 1.2 - gx_ * k * .5)
        ys = Y[q > .5]; down = (Y - ys.min()) / max(float(np.ptp(ys)), 1); deep = ramp(down + .12 * np.sin(X / 9.), (0, .55, 1), (lin("#120F22"), lin("#1E1936"), lin("#43396A"))); pic = pic * (1 - lip[..., None] * .55) + np.array([1, 1, 1], F) * (lip * low * .9)[..., None]; pic = pic * (1 - q[..., None]) + deep * q[..., None]
    # what lies on something throws a small shade and stands darkly in its mirror
    for r, dy, much in ((.7, .3, .55), (2.6, 1.6, .42)): sh = np.clip(np.roll(t.blur(m, r * k), (round(dy * k), round(dy * .4 * k)), (0, 1)) * 1.4, 0, 1) * (1 - m); t.C *= (1 - much * sh)[..., None]
    a = m[..., None]; t.C = t.C * (1 - a) + np.clip(pic, 0, 1) * a; t.A = t.A * (1 - m) + m


def build(t, S):
    for i, s in enumerate(S): lay(t, s, i + 1)
    return t


@lru_cache(4)
def whole(job): t = build(Table(), fit(THINGS[job])); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things


def _across(q): return turned(q, -45)
def _cap(d, q): return [(54 + d * (x - 54), y) for x, y in P(q)]


THINGS = dict(
    phone=[body((_across(curve("14,41 30,31 54,28 78,31 94,41", n=8)), 21), *[_across(_cap(d, "5,36 30,36 32,56 4,54")) for d in (1, -1)], up=14, melt=2.2, tip=.14), *[body((_across(_cap(d, "7,55 29.5,58.5")), 15.5), up=9, tip=.12, wave=0) for d in (1, -1)]],
    messages=[body(soft(3, 6, 66, 50, 22), "14,44 34,50 12,72", up=11, melt=2.4, tip=-.14, wave=1.5), body(soft(32, 36, 73, 52, 24), "78,78 97,72 99,103", up=12, melt=2.4, tip=-.12, wave=.6, field=True, cut=[disc(51, 64, 6), disc(68.5, 64, 6)]), body(disc(86, 64, 6.8), up=6, melt=0, drop="lime")],
    camera=[body(soft(17, 15, 20, 20, 6), up=7, drop="lime"), body(soft(3, 26, 102, 70, 18), curve("36,34 42,14 66,14 72,34", n=4), up=11, melt=2.6, wave=1.5, field=True), body(disc(54, 61, 29, n=90), up=8, melt=0, bulge=0, wave=0), body(disc(54, 61, 18, n=90), up=13, melt=0, drop="ink")],
    calendar=[body(soft(5, 15, 98, 89, 17), up=9, melt=1.5, tip=-.20, wave=.35, field=True, cut=[soft(12.5, 22.5, 83, 12, 6), ("32,59 42,53 42,89", 9), ("56,55 77,55 65,89", 9)]), *[body((f"{x},8 {x},28", 9.5), up=6, wave=0) for x in (32, 76)]],
    music=[body(("38,84 38,22", 11), ("92,72 92,12", 11), "32.5,13 97.5,2 97.5,26 32.5,37", turned(disc(24, 86, 21, 16), -18, 24, 86), turned(disc(78, 74, 21, 16), -18, 78, 74), up=12, melt=2., tip=.10)],
    pets=[body((curve("70,96 92,98 102,86 97,70 101,56"), 12), up=8, melt=1., tip=.15), body(curve("36,48 68,48 77,70 85,92 81,104 23,104 19,92 27,70", True, 6), up=15, melt=1.5, tip=.42), *[body((f"{52 + d * 11},84 {52 + d * 12.5},97", 17), up=8, melt=0, wave=0, tip=.12) for d in (-1, 1)],
          body(curve("17,30 14,7 19,3 36,14 52,12 68,14 85,3 90,7 87,30 86,46 72,60 52,64 32,60 18,46", True, 6), up=14, melt=1.2, tip=-.04, wave=.6, lean=.10, cut=[curve("46,46 58,46 52,52.5", True, 5)]), *[body(disc(52 + d * 17, 34, 8.4, 9), up=5, melt=0, wave=0, drop="lime", cut=[disc(52 + d * 17, 34, 2.5, 6.4)]) for d in (-1, 1)]],
)
STYLE = dict(name="Bright Metal", has=tuple(THINGS), draw=draw, halo=.9, edge=.35)
