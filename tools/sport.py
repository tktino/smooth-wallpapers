"""What the sports pictures share: balls that spin, a stand full of people, tall lights, and things that fly.
No team, league, brand, name or number is on anything: only plain colors and patterns of our own."""
import math
import numpy as np
from kit import move, pixels
import kit
from paint import *
from people import lone

np.seterr(all="ignore")
SHIRTS = ("#E8505A", "#F8F4EC", "#3A7AD0", "#F8C040", "#4AA86A", "#8A5AC0", "#F08A4A", "#2E3448", "#E8D8C0", "#6AB8D0")


def orb(r, paint, n=6, axis=(0.3, 1, 0.2), sun=(-0.45, 0.70, 0.55), warm="#FFF4E0", bright=1.15, cool="#7A88C0", gloss=0.25):
    """A ball of r pixels in n pictures of one turn: [(picture, mask)]. paint(x, y, z) gives the color of places on it."""
    w = 2 * math.ceil(r) + 2
    yy, xx = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
    X, Y = (xx / r).ravel(), (-yy / r).ravel()
    q = X * X + Y * Y
    on = q < 1
    Z = np.sqrt(np.clip(1 - q, 0, 1))
    N = np.stack([X, Y, Z], 1)
    a = np.array(axis, F) / np.linalg.norm(axis)
    s = np.array(sun, F) / np.linalg.norm(sun)
    out = []
    for k in range(n):
        t = -2 * math.pi * k / n
        P = N * math.cos(t) + np.cross(a, N) * math.sin(t) + a * (N @ a)[:, None] * (1 - math.cos(t))
        c = paint(P[:, 0], P[:, 1], P[:, 2])
        light = rgb(warm) * bright * np.clip(N @ s, 0, 1)[:, None] + rgb(cool) * (0.42 + 0.25 * Y)[:, None]
        h = s + np.array((0, 0, 1), F)
        c = c * light + gloss * (np.clip(N @ (h / np.linalg.norm(h)), 0, 1) ** 40)[:, None]
        c = (c * on[:, None]).reshape(w, 3, w, 3, 3).mean((1, 3))
        m = on.reshape(w, 3, w, 3).mean((1, 3))
        out.append((np.clip(c / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.5))
    return out


def line(*what):
    return np.min([np.abs(w) for w in what], 0)


def basket(x, y, z):
    c = rgb("#E8742A") * (0.90 + 0.18 * chance(np.floor(x * 16), np.floor(y * 16), np.floor(z * 16)))[:, None]
    return np.where((np.min([np.abs(x), np.abs(y), np.abs(np.abs(x) - 0.62)], 0) < 0.040)[:, None], rgb("#2A1814"), c)


def tennis(x, y, z):
    c = rgb("#D8EC3A") * (0.86 + 0.24 * chance(np.floor(x * 14), np.floor(y * 14), np.floor(z * 14)))[:, None]
    return np.where((np.abs(y * y - z * z - 0.9 * x) < 0.10)[:, None], rgb("#FFFFF4"), c)


def baseball(x, y, z):
    f = y * y - z * z - 0.9 * x
    c = np.broadcast_to(rgb("#FFFAF0"), (len(x), 3))
    st = (np.abs(np.abs(f) - 0.10) < 0.055) & (np.modf(np.abs((y + z) * 7 + 20))[0] < 0.6)
    return np.where(st[:, None], rgb("#D8303A"), c)


def cherry(x, y, z):
    """A cricket ball: red leather, a seam with white thread."""
    c = rgb("#C81E2A") * (0.92 + 0.12 * rough(x * 6, y * 6, z * 6, 2))[:, None]
    a = np.arctan2(z, x)
    st = (np.abs(np.abs(y) - 0.10) < 0.045) & (np.modf(np.abs(a * 5 + 40))[0] < 0.62)
    return np.where(st[:, None], rgb("#FFF4E0"), np.where((np.abs(y) < 0.03)[:, None], rgb("#8A1018"), c))


def _faces():
    g = (1 + 5 ** 0.5) / 2
    a = [(0, s, t * g) for s in (-1, 1) for t in (-1, 1)]
    five = np.array([(q[i % 3], q[(i + 1) % 3], q[(i + 2) % 3]) for q in a for i in range(3)], F)
    b = [(s, t, u) for s in (-1, 1) for t in (-1, 1) for u in (-1, 1)] + [(q[i % 3], q[(i + 1) % 3], q[(i + 2) % 3]) for q in [(0, s / g, t * g) for s in (-1, 1) for t in (-1, 1)] for i in range(3)]
    return five / np.linalg.norm(five, axis=1)[:, None], np.array(b, F) / np.linalg.norm(np.array(b, F), axis=1)[:, None]


def football(x, y, z, dark="#22304A"):
    """The old pattern of five and six corners."""
    five, six = _faces()
    P = np.stack([x, y, z], 1)
    a, b = P @ five.T, P @ six.T
    fa, sb = a.max(1) * 1.018, np.sort(b, 1)
    c = np.where((fa > sb[:, -1])[:, None], rgb(dark), rgb("#FFFFFF"))
    seam = np.minimum(np.abs(fa - sb[:, -1]), sb[:, -1] - sb[:, -2]) < 0.014
    return np.where((seam & (fa <= sb[:, -1] + 0.02))[:, None], rgb("#9AA4B4"), c)


def volley(x, y, z, colors=("#FFF6E8", "#F0705A", "#2AA0A0")):
    P = np.stack([x, y, z], 1)
    k = np.abs(P).argmax(1)
    i = np.arange(len(x))
    m = np.maximum(np.abs(P).max(1), 1e-6)
    u = P[i, (k + 1) % 3] / m
    v = np.clip(np.floor((u + 1) * 1.5), 0, 2).astype(int)
    c = np.stack([rgb(q) for q in colors])[(v + k) % 3]
    e = np.minimum(np.abs(np.modf((u + 1) * 1.5)[0] - 0.5) - 0.5 + 0.06, 0) < 0
    e = (np.abs(np.modf((u + 1) * 1.5)[0] - 0.5) > 0.45) | (np.abs(np.sort(np.abs(P), 1)[:, -1] - np.sort(np.abs(P), 1)[:, -2]) < 0.035)
    return np.where(e[:, None], c * 0.55, c)


def turning(sheet, pics, cell, depth, at, off, every, moves=(), **more):
    """The pictures of orb() take turns; one that has a single picture just moves."""
    k, out = len(pics), []
    for i, (a, b) in enumerate(pics):
        s = [(0, 1), (1 / k, 0), (1, 0)] if i == 0 else [(0, 0), (i / k, 1), (1, 1)] if i == k - 1 else [(0, 0), (i / k, 1), ((i + 1) / k, 0), (1, 0)]
        out.append(lone(sheet.rows(a, b), sheet.ink, cell, depth, at, off, (0.5, 0.5), moves=[*moves, *([move("alpha", every, *s, ease="step")] if k > 1 else [])], **more))
    return out


def fly(shot, every, way, n=24, t0=0.0, t1=1.0, phase=0.0, size=True, zero=0.0):
    """Moves (from `at`, without `off`) along way(0..1) -> (x, y, z) in the scene, between the times t0 and t1. size: larger when
    it is near. Outside of that time it waits at the ends."""
    e = shot.eye[2]
    X, Y, K = [], [], []
    for i in range(n + 1):
        t = round(t0 + (t1 - t0) * i / n, 4)
        x, y, z = way(i / n)
        a, b = shot.spot(x, y, z)
        X.append((t, round(a, 2))), Y.append((t, round(b, 2))), K.append((t, round(e / (e - z), 3)))
    pad = lambda k: ([(0, k[0][1])] if k[0][0] > 0 else []) + k + ([(1, k[-1][1])] if k[-1][0] < 1 else [])
    return [move(w, every, *pad(k), phase=phase, ease="line") for w, k in (("x", X), ("y", Y), *([("scale", K)] if size else []))]


def shown(every, t0, t1, phase=0.0, soft=0.004):
    """There only between t0 and t1."""
    k = [(0, 0 if t0 > 0 else 1)]
    if t0 > 0:
        k += [(t0, 0), (t0 + soft, 1)]
    if t1 < 1:
        k += [(t1 - soft, 1), (t1, 0), (1, 0)]
    else:
        k += [(1, 1)]
    return move("alpha", every, *k, phase=phase, ease="smooth")


class Stand:
    """People on steps, a good way behind: from z0 back, y0 up, over the whole width or from x0 to x1."""

    def __init__(self, z0=-9.0, y0=0.9, deep=6.0, high=4.0, x0=-40.0, x1=40.0, board="#2A6AB0", seats="#3A4468"):
        self.z0, self.y0, self.deep, self.high, self.x0, self.x1, self.board, self.seats = z0, y0, deep, high, x0, x1, board, seats

    def dist(self, x, y, z):
        s = self.high / self.deep
        d = np.maximum((y - self.y0 - (self.z0 - z) * s) / math.hypot(1, s), np.maximum(z - self.z0, self.z0 - self.deep - z))
        return np.maximum(np.maximum(d, np.maximum(self.x0 - x, x - self.x1)), -y - 0.5) * 0.9

    def color(self, x, y, z, full=0.86, night=False, seed=0.0, size=0.42):
        up = (y - self.y0) / size
        row = np.floor(up)
        u = x / (size * 0.92) + 0.5 * (row % 2)
        i = np.floor(u)
        a, b = u - i - 0.5, up - row
        here = chance(i, row, seed + 1.0) < full
        c = np.stack([rgb(v) for v in SHIRTS])[(chance(i, row, seed + 2.0) * 9.99).astype(int)]
        skin = np.stack([rgb(v) for v in ("#F0C8A0", "#C88A62", "#8A5A3E", "#E8B080")])[(chance(i, row, seed + 3.0) * 3.99).astype(int)]
        head = np.hypot(a * 0.92, (b - 0.70) * 1.0) < 0.20
        body = (np.abs(a) < 0.36 - 0.20 * np.clip(b - 0.35, 0, 1)) & (b < 0.55)
        out = np.where((here & head)[:, None], skin, np.where((here & body)[:, None], c, rgb(self.seats) * 0.55))
        aisle = np.abs(np.modf(np.abs(x / 6.5 + 40.5))[0] - 0.5) < 0.045
        out = np.where(aisle[:, None], rgb("#A8A8B8") * (0.6 + 0.4 * (b > 0.5))[:, None], out)
        wall = y < self.y0 + 0.02
        pan = np.floor(x / 2.6 + 40) % 2
        return np.where(wall[:, None], np.where((pan > 0)[:, None], rgb(self.board), rgb(self.board) * 0.62 + 0.10), out)


def mast(x, y, z, u, h, w, wide=0.9):
    """A tall light: (pole, lamps)."""
    pole = np.minimum(stick(x, y, z, (u, 0, w), (u, h, w), 0.11, 0.07), box(x - u, y - h, z - w, wide, 0.42, 0.08, 0.02))
    a = np.abs(np.modf(np.abs((x - u) / 0.36 + 40.5))[0] - 0.5) * 0.36
    b = np.abs(np.modf(np.abs((y - h) / 0.36 + 40.5))[0] - 0.5) * 0.36
    lamps = np.maximum(np.hypot(a, b) - 0.135, np.maximum(np.maximum(np.abs(x - u) - wide, np.abs(y - h) - 0.40), np.abs(z - w - 0.10) - 0.05))
    return pole, lamps


def flashes(at, cell, places, every=6, color="#FFFFFF", depth=0.32):
    """Little lights that flash once in a while: cameras in the stands."""
    kit.OWN.add(color)
    out = []
    for i, (x, y) in enumerate(places):
        ph = i * 0.618 % 1
        out.append(dict(pixels([".x.", "xxx", ".x."], {"x": color}, cell, depth, at, (round(x, 1), round(y, 1)), moves=[move("alpha", every, (0, 0), (0.02, 1), (0.05, 0), (1, 0), phase=ph)]), _glow="fire"))
    return out


def lawn(x, z, a="#4E9A3E", b="#5EAE48", wide=1.6, along_="x"):
    """Mown grass in bands."""
    k = np.floor((x if along_ == "x" else z) / wide + 40) % 2
    return np.where((k > 0)[:, None], rgb(a), rgb(b)) * (0.84 + 0.28 * rough(x * 5, z * 5, 0.0, 3))[:, None]
