"""Little rooms, seen from above at a corner: two walls, a floor and what stands there. a runs along the wall on the right, b
along the wall on the left, both from the corner at the back towards us; y is up. All in metres."""
import math

import numpy as np

import kit
from kit import move, pixels
from paint import *
from cats import grown, islands
from people import lone

HALF = math.sqrt(0.5)
FLOOR, LEFT, RIGHT, EDGE, FRAME, VIEW, TRIM = range(7)               # materials of the shell; things use 10 and more


def block(a, y, b, a0, a1, y0, y1, b0, b1, soft=0.02):
    return box(a - (a0 + a1) / 2, y - (y0 + y1) / 2, b - (b0 + b1) / 2, (a1 - a0) / 2, (y1 - y0) / 2, (b1 - b0) / 2, soft)


def post(a, y, b, ca, cb, r, y0, y1):
    return np.maximum(np.hypot(a - ca, b - cb) - r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2)


def legs(a, y, b, a0, a1, y1, b0, b1, r=0.035, y0=0.0):
    """Four legs of a table or a chair."""
    p, q = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2, np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2
    return np.maximum(np.maximum(np.abs(p), np.abs(q)) - r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2)


def least(*ds):
    return np.min(ds, 0)


def wood(c1, c2, u, v, w=0.0, fine=9):
    """Grain that runs along v."""
    return mix(rgb(c1), rgb(c2), np.clip(rough(u * fine, v * 1.1, w, 4) * 1.6 - 0.3, 0, 1))


def boards(c1, c2, u, v, wide=0.30, long=1.6):
    """A floor of boards that run along v."""
    i = np.floor(u / wide)
    j = np.floor(v / long + chance(i))
    e = (np.modf(np.abs(u / wide) + 50)[0] < 0.07) | (np.modf(np.abs(v / long + chance(i)) + 50)[0] < 0.016)
    return np.where(e[:, None], wood(c1, c2, u, v, i) * 0.6, wood(c1, c2, u, v, i) * (0.86 + 0.22 * chance(i, j))[:, None])


def tiles(c1, c2, u, v, wide=0.5):
    i, j = np.floor(u / wide), np.floor(v / wide)
    e = np.minimum(np.abs(np.modf(np.abs(u / wide) + 50)[0] - 0.5), 1) > 0.465
    e |= np.abs(np.modf(np.abs(v / wide) + 50)[0] - 0.5) > 0.465
    c = np.where(((i + j) % 2 == 0)[:, None], rgb(c1), rgb(c2)) * (0.92 + 0.12 * rough(u * 4, v * 4, i + j, 3))[:, None]
    return np.where(e[:, None], c * 0.78, c)


def books(u, y, v, u0, u1, y0, v0, v1, high=0.30, wide=0.055, seed=0.0, gaps=0.08):
    """A row of books from u0 to u1 that stands at y0; and the colors of all of them."""
    i = np.floor((u - u0) / wide)
    h = high * (0.68 + 0.32 * chance(i, seed))
    d = np.maximum(np.abs(u - u0 - (i + 0.5) * wide) - wide * 0.42, np.abs(y - y0 - h / 2) - h / 2)
    d = np.maximum(d, np.maximum(v0 - v, v - v1 + 0.05 * chance(i, seed, 3.0)))
    d = np.maximum(d, np.maximum(u0 - u, u - u1))
    return np.where(chance(i, seed, 7.0) < gaps, np.maximum(d, 0.03), d) * 0.8


BOOKS = ("#C8483E", "#2E6A9A", "#E0B048", "#3E8A5A", "#7A5AA8", "#F0E4C8", "#B8703A", "#2A8A8A")


def bookcolor(u, y, u0, y0, high=0.30, wide=0.055, seed=0.0):
    i = np.floor((u - u0) / wide)
    c = np.stack([rgb(q) for q in BOOKS])[(chance(i, seed, 1.0) * 7.99).astype(int)]
    t = (y - y0) / high
    return np.where(((np.abs(t - 0.18) < 0.03) | (np.abs(t - 0.5) < 0.03))[:, None] & (chance(i, seed, 5.0) > 0.4)[:, None], c * 0.4 + rgb("#F0D090") * 0.6, c)


def leaves(x, y, z, foot, count, long, wide, up=1.1, fall=1.0, seed=0.0):
    """A plant of long leaves that lean out from one foot."""
    d = None
    for j in range(count):
        t, e = j * 2.4 + seed, 0.45 + 0.55 * ((j * 0.618) % 1)
        c, s = math.cos(t), math.sin(t)
        A, B = (x - foot[0]) * c + (z - foot[2]) * s, -(x - foot[0]) * s + (z - foot[2]) * c
        reach = long * 0.62 * e
        u = np.clip(A / reach, 0, 1)
        h = foot[1] + long * (up * (1.15 - 0.6 * e) * u ** 0.6 - fall * 0.45 * e * u ** 2.2)
        w = wide * np.sin(np.pi * np.clip(u * 0.92 + 0.06, 0, 1)) ** 0.7
        q = np.maximum(np.maximum(np.abs(B) - w, np.abs(y - h) - 0.012 - 0.03 * (1 - u)), np.maximum(-A - 0.01, A - reach)) * 0.45
        d = q if d is None else np.minimum(d, q)
    return d


def bush(x, y, z, mid, size, count=14, ball_=0.42, seed=0.0):
    """Many small balls: leaves or blossoms close together."""
    d = None
    for j in range(count):
        t, e = j * 2.4 + seed, 1 - 2 * (j + 0.5) / count
        r = math.sqrt(1 - e * e) * size * 0.72
        q = ball(x - mid[0] - r * math.cos(t), y - mid[1] - e * size * 0.72, z - mid[2] - r * math.sin(t), size * ball_, size * ball_ * 0.8, size * ball_)
        d = q if d is None else np.minimum(d, q)
    return d


class Room:
    """things(a, y, b, x, z, state) yields (distance, material); paint(a, y, b, n, m, base, emit, state) puts what is special
    into base and emit; colors: material -> color, or (color, gloss). windows: (wall "l" or "r", middle, height of the
    middle, half as wide, half as high); round ones have a high of 0. view(u, v) paints what is seen there (0..1)."""

    def __init__(self, things, paint, colors, light, sky, windows=(), view=None, lamps=(), at=(0.5, 0.725), side=4.0, high=2.75, scale=37, up=180, down=78, wide=236, airy=(), wall=0.13):
        self.things, self.paint, self.colors, self.light, self.sky = things, paint, colors, light, sky
        self.windows, self.view, self.side, self.high, self.wall, self.airy = windows, view, side, high, wall, airy
        self.shot = Shot(at, (0, 38, 62), 0, scale, up, down, wide)
        self.lamps = [(self.world(*q), c, r) for q, c, r in lamps]
        self.pic, cover, _ = self.shot.take(self.scene({}), None, 3)
        self.mask = cover > 0.5
        self.states = []

    def world(self, a, y, b):
        return ((a - b) * HALF, y, (a + b - self.side) * HALF)

    def spot(self, a, y, b):
        q = self.shot.spot(*self.world(a, y, b))
        return round(q[0], 1), round(q[1], 1)

    def inner(self, x, z):
        return self.side / 2 + (x + z) * HALF, self.side / 2 + (z - x) * HALF

    def shell(self, a, y, b):
        s, h, w = self.side, self.high, self.wall
        yield block(a, y, b, -w, s + 0.02, -0.20, 0, -w, s + 0.02, 0.005), FLOOR
        l, r = block(a, y, b, -w, 0, -0.1, h, -w, s, 0.005), block(a, y, b, -w, s, -0.1, h, -w, 0, 0.005)
        f = v = None
        for side, mid, up, hw, hh in self.windows:
            u, d = (b, a) if side == "l" else (a, b)
            e = np.hypot(u - mid, y - up) - hw if hh == 0 else np.maximum(np.abs(u - mid) - hw, np.abs(y - up) - hh)
            if side == "l":
                l = np.maximum(l, -e)
            else:
                r = np.maximum(r, -e)
            g = np.maximum(np.abs(e) - 0.045, np.abs(d + 0.01) - 0.05)
            g = np.minimum(g, np.maximum(np.maximum(np.minimum(np.abs(u - mid), np.abs(y - up - hh * 0.15)) - 0.022, e), np.abs(d + 0.06) - 0.03))
            if hh:
                g = np.minimum(g, np.maximum(np.maximum(np.abs(u - mid) - hw - 0.08, np.abs(y - up + hh + 0.05) - 0.03), np.abs(d - 0.03) - 0.09))
            q = np.maximum(e - 0.01, np.abs(d + w - 0.02) - 0.02)
            f, v = (g, q) if f is None else (np.minimum(f, g), np.minimum(v, q))
        yield l, LEFT
        yield r, RIGHT
        yield np.minimum(block(a, y, b, 0, 0.035, 0, 0.16, 0, s, 0.005), block(a, y, b, 0, s, 0, 0.16, 0, 0.035, 0.005)), TRIM
        if f is not None:
            yield f, FRAME
            yield v, VIEW

    def scene(self, state, alone=None):
        def parts(x, y, z):
            a, b = self.inner(x, z)
            if alone is None:
                yield from self.shell(a, y, b)
                yield from self.things(a, y, b, x, z, state)
            else:
                yield from alone(a, y, b, x, z)

        def surface(p, n, m):
            x, y, z = p.T
            a, b = self.inner(x, z)
            na, nb = (n[:, 0] + n[:, 2]) * HALF, (n[:, 2] - n[:, 0]) * HALF
            N = np.stack([na, n[:, 1], nb], 1)
            base, gloss = np.full(p.shape, 0.5, F), np.zeros(len(p), F)
            for k, c in self.colors.items():
                f = m == k
                if f.any():
                    c, g = c if isinstance(c, tuple) else (c, 0.05)
                    base[f], gloss[f] = rgb(c), g
            emit = np.zeros_like(base)
            cut = ((m == LEFT) & ((y > self.high - 0.01) | (b > self.side - 0.01) | (a < -self.wall + 0.01))) | ((m == RIGHT) & ((y > self.high - 0.01) | (a > self.side - 0.01) | (b < -self.wall + 0.01)))
            v = m == VIEW
            if v.any() and self.view:
                best = np.full(len(p), 9.0)
                for side, mid, up, hw, hh in self.windows:
                    u, d = (b, a) if side == "l" else (a, b)
                    e = np.where((np.abs(u - mid) < hw + 0.05) & (np.abs(y - up) < (hh or hw) + 0.05) & (d < 0), 0, 9)
                    k = v & (e < best)
                    if k.any():
                        s = (u[k] - mid) / hw * (-1 if side == "l" else 1)
                        emit[k] = self.view(s * 0.5 + 0.5, (y[k] - up) / (hh or hw) * 0.5 + 0.5, side)
                        best[k] = 0
            extra = self.paint(a, y, b, N, m, base, emit, state, x, z) or {}
            f = m == FLOOR
            side = f & (n[:, 1] < 0.5)
            base[side] = base[side] * 0 + rgb(self.colors[EDGE]) * 0.8
            base[cut] = rgb(self.colors[EDGE])
            return {**dict(base=base, emit=emit, gloss=gloss), **extra}
        s = self.side * HALF
        return Scene(parts, surface, [((-s - 0.25, -0.24, -s - 0.25), (s + 0.25, self.high + 0.6, s + 0.25))], self.sky, lamps=self.lamps, airy=self.airy, **self.light)

    def also(self, *states):
        """Pictures of the room in other states, to make a palette of."""
        out = []
        for s in states:
            p, c, _ = self.shot.take(self.scene(s), None, 3)
            new = (np.abs(p - self.pic).sum(-1) > 0.05) & (c > 0.5) | ((c > 0.5) & ~self.mask)
            n = np.pad(new, 1).astype(int)
            new &= n[:-2, 1:-1] + n[2:, 1:-1] + n[1:-1, :-2] + n[1:-1, 2:] + n[:-2, :-2] + n[2:, 2:] > 0
            out.append((p, grown(new) & (c > 0.5)))
        return out

    def piece(self, parts, paint=None, box=None, sharp=4, light=None):
        """One thing for itself, in the same light: (picture, mask) as large as the room."""
        keep, old = self.paint, self.light
        if paint:
            self.paint = paint
        if light:
            self.light = {**old, **light}
        p, c, _ = self.shot.take(self.scene({}, alone=parts), None, sharp)
        self.paint, self.light = keep, old
        return p, c > 0.5

    def layers(self, sheet, depth=0.3):
        kit.OWN.update(sheet.ink.values())
        return self.shot.cut(sheet, sheet.rows(self.pic, self.mask), depth)

    def show(self, sheet, changed, every, *keys, depth=0.4, phase=0.0):
        """The changed parts of the room (one of also()), there while the keys say so."""
        p, on = changed
        out = []
        for y0, y1, x0, x1 in islands(on):
            one = np.zeros_like(on)
            one[y0:y1, x0:x1] = on[y0:y1, x0:x1]
            if one.sum() > 3:
                out += self.shot.cut(sheet, sheet.rows(p, one), depth, moves=[move("alpha", every, *keys, phase=phase, ease="step")])
        return out

    def sprite(self, sheet, piece, depth=0.5, **more):
        """A piece() as a layer that can move."""
        return lone(sheet.rows(*piece), sheet.ink, self.shot.cell, depth, self.shot.at, (0, 0), self.shot.hold, **more)

    def shade(self, color, depth=0.1, alpha=0.4):
        """The soft shadow below the room, which floats."""
        kit.OWN.add(color)
        w, h = 176, 74
        rows = []
        for j in range(h):
            r = ""
            for i in range(w):
                q = abs(i - w / 2 + 0.5) / (w / 2) + abs(j - h / 2 + 0.5) / (h / 2)
                r += "x" if q < 0.80 + 0.36 * (BAYER[j % 4][i % 4]) else "."
            rows.append(r)
        return [pixels(rows, {"x": color}, self.shot.cell, depth, self.shot.at, (0, 62), alpha=alpha)]


# ---- The same for any picture: what is different from the quiet one, and belts that pass by
def changed(shot, scene, pic, mask, back=None, sharp=3, least=0.05):
    """(picture, mask) of what looks different in another state of a scene."""
    p, c, _ = shot.take(scene, back, sharp)
    new = (np.abs(p - pic).sum(-1) > least) & (c > 0.5)
    n = np.pad(new, 1).astype(int)
    new &= n[:-2, 1:-1] + n[2:, 1:-1] + n[1:-1, :-2] + n[1:-1, 2:] + n[:-2, :-2] + n[2:, 2:] + n[:-2, 2:] + n[2:, :-2] > 1
    return p, grown(new) & (c > 0.5)


def showing(shot, sheet, what, every, *keys, depth=0.4, phase=0.0, moves=()):
    """The changed parts, there while the keys (time, 0 or 1) say so."""
    p, on = what
    out = []
    for y0, y1, x0, x1 in islands(on):
        one = np.zeros_like(on)
        one[y0:y1, x0:x1] = on[y0:y1, x0:x1]
        if one.sum() > 3:
            out += shot.cut(sheet, sheet.rows(p, one), depth, moves=[*moves, move("alpha", every, *keys, phase=phase, ease="step")])
    return out


def paste(belt, on, thing, x, foot):
    """Puts a (picture, mask) onto a belt whose ends meet; x is its middle, foot the row it stands on."""
    p, m = thing
    ys, xs = np.where(m)
    y1 = ys.max() + 1
    H, W = on.shape
    for y, u in zip(ys, xs):
        r = foot - (y1 - y)
        if 0 <= r < H:
            q = int(x + u - p.shape[1] // 2) % W
            belt[r, q], on[r, q] = p[y, u], True
