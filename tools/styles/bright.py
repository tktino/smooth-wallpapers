"""Bright Metal: thick, polished metal, as if it had been poured and were still a little liquid. It has no color of its own: it mirrors a pale lilac ceiling, a dark band where the room turns, and a warm violet floor. Its neighbors flow into each other, and one reflection runs through all parts of a thing. Now and then there is one drop of color.
  python3 -W ignore tools/styles/try.py bright <picture.png>"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from mosaic import edt
from pebbles import P, at, curve, disc, lin, step, turned
from patchwork import Table, soft

F = np.float32
# what the metal sees, from the floor right under it (-1) over the turn of the room (0) to the ceiling (1)
ROOM = [(-1.25, "#A98FB8"), (-.98, "#F6E6F0"), (-.66, "#E6D3E4"), (-.47, "#B9A6C4"), (-.375, "#8D7C9E"), (-.355, "#EFE6F2"), (-.315, "#E4DAEA"), (-.295, "#6A5C7C"), (-.17, "#3E3652"), (-.06, "#1D1A2C"), (.0, "#141220"), (.052, "#1B1928"), (.066, "#8E8BA4"), (.17, "#BDBACD"), (.42, "#E9E8F2"), (.70, "#FFFFFF"), (.96, "#DEDAEA"), (1.25, "#A79CC4")]
DROP = dict(lime=("#4C5C06", "#B9D81C", "#F4FFAE"), rose=("#6E2A50", "#E58DB6", "#FFE3F0"), ink=("#0C0A18", "#1C1830", "#6F62A0"))


def body(*shapes, up=9., tip=0., melt=1.6, cut=(), drop=None, win=True, holes=()):
    """One pour. shapes: outlines, or (path, width) for a rod; they melt together. up: how high it stands at most; tip: how far it leans back (it then sees more of the ceiling) or forward; melt: how far corners are rounded off; cut: hollows; drop: a drop of color."""
    f = lambda s: (P(s[0]), s[1]) if isinstance(s, tuple) and len(s) == 2 and not isinstance(s[1], (tuple, list)) else (P(s), 0)
    return dict(shapes=[f(s) for s in shapes], up=up, tip=tip, melt=melt, cut=[f(c) for c in cut], drop=drop, win=win, holes=[P(h) for h in holes])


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


def lay(t, s):
    k = t.k; one = lambda p, w: t.line(p, w) if w else t.shape(p); m = np.maximum.reduce([one(p, w) for p, w in s["shapes"]])
    for h in s["holes"]: m = m * (1 - t.shape(h))
    if s["melt"]: m = step(.40, .60, t.blur(m, s["melt"] * k)) if s["melt"] > .4 else m
    z = pour(m.astype(F), k); u = s["up"] ** 2; z = np.sqrt(np.clip(u * (1 - np.exp(-2 * z / u)), 0, None)); z = t.blur(z, .30 * k); gy, gx = np.gradient(z, 1 / k); l = np.sqrt(1 + gx ** 2 + gy ** 2); up, left, out = gy / l, gx / l, 1 / l
    edge = edt(np.pad(m > .5, 1))[1:-1, 1:-1].astype(F) / k; X, Y = t.x, t.y
    # where in the room the mirror looks: how it is inclined, and a little, where on the thing we are; that carries one reflection across everything
    turn = np.arcsin(np.clip(up, -1, 1)) * 2 / math.pi + .30 * np.arcsin(np.clip(left, -1, 1)) * 2 / math.pi; along = (54 - Y) / 54 + .22 * (54 - X) / 54
    see = 1.06 * turn + .34 * along + s["tip"] + .045 * np.sin(X / 13. + .7) + .03 * np.sin(X / 6.7 - Y / 21.)
    if s["drop"]:
        a, b, c = (lin(v) for v in DROP[s["drop"]]); pic = ramp(turn + .10 * along, (-.9, -.45, -.12, .02, .06, .5, .95), (c * .75 + b * .25, b, a * .7 + b * .3, a * .7 + b * .3, b, b * .8 + c * .2, c))
    else: pic = ramp(see, [a for a, _ in ROOM], [lin(c) for _, c in ROOM])
    # right at the rim it looks past itself, at the wall behind
    rim = step(1.75, .55, edge); wall = lin("#5F5384") if not s["drop"] else lin(DROP[s["drop"]][0]); pic = pic * (1 - .86 * rim)[..., None] + wall * (.86 * rim)[..., None]
    if s["win"]:
        a, b = (left - .46) / .17, (up - .52) / .19; a, b = a * .96 - b * .28, a * .28 + b * .96; pane = step(1.05, .93, np.maximum(np.abs(a), np.abs(b))) * (1 - .55 * step(.13, .06, np.minimum(np.abs(a), np.abs(b)))); pane = pane * step(.4, .9, edge); pic = pic * (1 - pane)[..., None] + np.array([1, 1, 1], F) * pane[..., None]
    for p, w in s["cut"]:
        q = step(.42, .58, t.blur(one(p, w), .35 * k)); e = np.clip(np.roll(t.blur(q, .5 * k), round(-.7 * k), 0) * 1., 0, 1); lip = np.clip(t.blur(q, .45 * k) * 2, 0, 1) * (1 - q); gy_, gx_ = np.gradient(t.blur(q, .5 * k)); low = step(0, .5, -gy_ * k * 1.2 - gx_ * k * .5)
        ys = Y[q > .5]; down = (Y - ys.min()) / max(float(np.ptp(ys)), 1); deep = ramp(down + .12 * np.sin(X / 9.), (0, .55, 1), (lin("#120F22"), lin("#1E1936"), lin("#43396A"))); pic = pic * (1 - lip[..., None] * .55) + np.array([1, 1, 1], F) * (lip * low * .9)[..., None]; pic = pic * (1 - q[..., None]) + deep * q[..., None]
    # what lies on something throws a small shade and stands darkly in its mirror
    for r, dy, much in ((.7, .3, .55), (2.6, 1.6, .42)): sh = np.clip(np.roll(t.blur(m, r * k), (round(dy * k), round(dy * .4 * k)), (0, 1)) * 1.4, 0, 1) * (1 - m); t.C *= (1 - much * sh)[..., None]
    a = m[..., None]; t.C = t.C * (1 - a) + np.clip(pic, 0, 1) * a; t.A = t.A * (1 - m) + m


def build(t, S):
    for s in S: lay(t, s)
    return t


@lru_cache(4)
def whole(job): t = build(Table(), fit(THINGS[job])); return np.clip(t.C / np.maximum(t.A, 1e-3)[..., None], 0, 1) ** (1 / 2.2), t.A


def draw(job, px, night=False):
    pic, a = whole(job); im = np.dstack([pic * a[..., None], a]).astype(F); q = np.stack([np.asarray(Image.fromarray(im[..., i]).resize((px, px), Image.LANCZOS)) for i in range(4)], -1); al = np.clip(q[..., 3:], 0, 1); al = np.where(al < .016, 0, al); return Image.fromarray((np.clip(np.concatenate([q[..., :3] / np.maximum(al, 1e-3), al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ---- the things


THINGS = dict(
    phone=[body((curve("23,82 22,62 32,40 40,32 62,22 82,23"), 19), turned(soft(2, 67, 46, 35, 11), 22, 25, 84.5), turned(soft(67, 2, 35, 46, 11), -22, 84.5, 25), up=14, melt=2.6)],
    messages=[body(soft(3, 6, 66, 50, 22), "14,44 34,50 12,72", up=11, melt=2.4, tip=.0), body(soft(32, 36, 73, 52, 24), "78,78 97,72 99,103", up=12, melt=2.4, tip=.20, cut=[disc(51, 61, 6), disc(68.5, 61, 6)]), body(disc(86, 61, 6.8), up=6, melt=0, drop="lime")],
    camera=[body(soft(17, 15, 20, 20, 6), up=7, drop="lime"), body(soft(3, 26, 102, 70, 18), curve("36,34 42,14 66,14 72,34", n=4), up=11, melt=2.6, tip=.16), body(disc(54, 61, 29, n=90), up=8, melt=0, tip=-.05), body(disc(54, 61, 18, n=90), up=13, melt=0, drop="ink")],
    calendar=[body(soft(5, 15, 98, 89, 17), up=9, melt=1.5, tip=.43, cut=[soft(12.5, 23, 83, 15, 6), ("32,56 42,49 42,87", 8.8), ("56,51 78,51 65,87", 8.8)]), *[body((f"{x},8 {x},28", 9.5), up=6, tip=.05, win=False) for x in (32, 76)]],
    music=[body(("38,84 38,22", 11), ("92,72 92,12", 11), "32.5,13 97.5,2 97.5,26 32.5,37", turned(disc(24, 86, 21, 16), -18, 24, 86), turned(disc(78, 74, 21, 16), -18, 78, 74), up=12, melt=2.)],
    pets=[body((curve("70,96 92,98 102,86 97,70 101,56"), 12), up=8, melt=1.), body(curve("36,48 68,48 77,70 85,92 81,104 23,104 19,92 27,70", True, 6), up=15, melt=1.5, tip=.22), *[body((f"{52 + d * 11},84 {52 + d * 12.5},97", 17), up=8, melt=0, tip=.42, win=False) for d in (-1, 1)],
          body(curve("17,30 14,7 19,3 36,14 52,12 68,14 85,3 90,7 87,30 86,46 72,60 52,64 32,60 18,46", True, 6), up=14, melt=1.2, tip=.25), *[body(disc(52 + d * 17, 35, 8, 8.6), up=5, melt=0, drop="lime", win=False) for d in (-1, 1)], *[body(disc(52 + d * 17, 35, 2.4, 6), up=2, melt=0, drop="ink", win=False) for d in (-1, 1)], body(curve("46.5,46 57.5,46 52,52", True, 5), up=3, melt=0, drop="ink", win=False)],
)
STYLE = dict(name="Bright Metal", has=tuple(THINGS), draw=draw, halo=.55, edge=.8)
