"""For pictures from tales: rooms by candlelight, old wood, stone and books. Used beside paint.py."""
import math
import numpy as np
import kit
from kit import *
from paint import *


def blocks(p, n, w=0.62, h=0.34, joint=0.05):
    """A wall of cut stone: how light each point is, about 1."""
    x, y, z = p.T
    s = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    j = np.floor(y / h)
    u = s / w + 0.5 * (j % 2) + 40
    i = np.floor(u)
    a, b = np.abs(u - i - 0.5) * w, np.abs(y / h - j - 0.5) * h
    gap = np.minimum(w / 2 - a, h / 2 - b)
    return (0.80 + 0.34 * chance(i, j)) * (0.82 + 0.36 * rough(s * 5, y * 5)) * np.clip(gap / joint * 0.6 + 0.45, 0.45, 1)


def planks(s, along_, wide=0.4, long=2.2, seed=0.0):
    """Boards: s across them, along_ in their direction."""
    i = np.floor(s / wide)
    f = np.abs(s / wide - i - 0.5)
    k = along_ / long + chance(i, 2.0, seed)
    seam = (f > 0.46) | (np.abs(np.modf(np.abs(k) + 9)[0] - 0.5) > 0.49)
    grain = rough(s * 9, along_ * 1.3, i, 3)
    return (0.72 + 0.26 * chance(i, np.floor(k), seed) + 0.34 * (grain - 0.4)) * np.where(seam, 0.55, 1)


def grain(p, much=0.5):
    return 1 - much / 2 + much * rough(p[:, 0] * 3 + 0.8 * rough(p[:, 1] * 2, p[:, 2] * 2), p[:, 1] * 11, p[:, 2] * 11, 3)


COVERS = ("#8E2F3C", "#2F5E7A", "#C08A34", "#3E6E4A", "#6A3E7C", "#B8562E", "#2E3F6E", "#A8A07E", "#7A2E54", "#4A7E80")


class Books:
    """Books that stand side by side on a shelf from x0 to x1; or lie in a pile."""

    def __init__(self, x0, x1, y, z, seed=0, high=0.52, thick=0.11, deep=0.18):
        r = np.random.RandomState(seed)
        self.at, x = [], x0
        while x < x1 - thick * 0.6:
            w = thick * (0.7 + 0.7 * r.rand())
            self.at.append((x + w / 2, w / 2 - 0.006, high * (0.70 + 0.30 * r.rand()), r.randint(len(COVERS))))
            x += w
            if r.rand() < 0.07:
                x += thick * 1.6
        self.x0, self.x1, self.y, self.z, self.h, self.deep = x0, x1, y, z, high, deep
        self.edge = np.array([a[0] for a in self.at])
        self.tab = np.array([(a[1], a[2], a[3]) for a in self.at])

    def near(self, x):
        return np.clip(np.searchsorted((self.edge[1:] + self.edge[:-1]) / 2, x), 0, len(self.edge) - 1)

    def dist(self, x, y, z):
        k = self.near(x)
        w, h = self.tab[k, 0], self.tab[k, 1]
        return box(x - self.edge[k], y - self.y - h / 2, z - self.z, w, h / 2, self.deep, 0.012) * 0.8

    def color(self, x, y):
        k = self.near(x)
        h = self.tab[k, 1]
        c = np.stack([rgb(q) for q in COVERS])[self.tab[k, 2].astype(int)]
        t = (y - self.y) / h
        gold = (np.abs(t - 0.82) < 0.025) | (np.abs(t - 0.18) < 0.025) | ((np.abs(t - 0.55) < 0.10) & (np.abs(x - self.edge[k]) < self.tab[k, 0] * 0.45) & (chance(k, 4.0) < 0.5))
        return np.where(gold[:, None], rgb("#E8BE5E"), c * (0.85 + 0.3 * chance(k, 1.0))[:, None])


def candle(x, y, z, at, high, wide=0.075):
    """A candle with drops down its side."""
    r = np.hypot(x - at[0], z - at[2])
    a = np.arctan2(z - at[2], x - at[0])
    d = tube(r, y - at[1] - high / 2, wide, high / 2, 0.02)
    drop = np.maximum(r - wide * 1.22, np.abs(y - at[1] - high * 0.86 + 0.10 * np.sin(a * 3 + at[0] * 5) * high) - high * 0.14)
    return np.minimum(d, drop) * 0.8


def arched(x, y, half, low, spring):
    """Negative inside an opening with a round top: half its width, from low up to spring and the arch above."""
    return np.where(y > spring, np.hypot(x, y - spring) - half, np.maximum(np.abs(x) - half, low - y))


def plain_wall(pic, mask, first, last, dark=None):
    """The wall goes over into one plain color between the pixel rows `first` (plain above it) and `last`, so that nothing
    is busy behind the clock. Gives that color, for the ground of the wallpaper and for `keep` of the Sheet."""
    c = pic[first:last][mask[first:last]].mean(0) if dark is None else rgb(dark) ** (1 / 2.2)
    lum = float(c ** 2.2 @ V(0.2126, 0.7152, 0.0722))
    c = c * min(1, 0.27 / max(lum, 1e-6)) ** (1 / 2.2)                        # white digits have to stand out on it
    k = 1 - step(first, last, np.arange(len(pic)))
    pic[:] = np.where(mask[..., None], pic + (c - pic) * k[:, None, None], pic)
    out = "#%02X%02X%02X" % tuple(int(np.clip(v, 0, 1) * 255 + 0.5) for v in c)
    kit.OWN.add(out)
    return out


def rise(at, off, cell, count, wide, high, colors, every=8, depth=0.6, seed=1, shape=("x",), size=(0.8, 1.3), most=0.9):
    """Sparks, bubbles or notes that go up from one place and get lost."""
    out = []
    for i in range(count):
        a, b, c = (float(chance(i + 1, seed, k)) for k in (1.0, 2.0, 3.0))
        out.append(pixels(list(shape), {"x": colors[i % len(colors)]}, cell * (size[0] + (size[1] - size[0]) * b), depth, at, (round(off[0] + (a - 0.5) * wide, 1), off[1]), moves=[move("y", every, 0, -high * (0.6 + 0.4 * c), phase=(i * 0.618) % 1, ease="line"), move("x", every, 0, 5 * (b - 0.3), -5 * a, 4 * c, phase=(i * 0.618) % 1), move("alpha", every, (0, 0), (0.12, most), (0.7, most * 0.7), (1, 0), phase=(i * 0.618) % 1)]))
    return out


def twinkles(at, cell, places, color="#FFF2C0", every=6, depth=0.7):
    from prism import glints
    return glints(at, places, cell, depth, every, color)
