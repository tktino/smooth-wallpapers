"""Writes live.json: the stone seen through a kaleidoscope: four mirrored patterns that melt into each other. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
CELL, AT = 5 / 3, (0.5, 0.60)


def disc(size, fn):
    """A round picture, size x size pixels, of fn(r, angle, x, y) in units of pixels: colors and cover."""
    k = 3
    x, y = np.meshgrid((np.arange(size * k) + 0.5) / k - size / 2, size / 2 - (np.arange(size * k) + 0.5) / k)
    c, a = fn(np.hypot(x, y), np.arctan2(y, x), x, y)
    part = lambda v: v.reshape(size, k, size, k, -1).mean((1, 3))
    a = a.astype(F)
    cover = part(a)[..., 0]
    return part(tone(c) * a[..., None]) / np.maximum(cover, 1e-6)[..., None], cover > 0.5


def fold(a, many):
    """An angle in a mirror room of 2 x many walls."""
    w = np.pi / many
    return np.abs(np.modf(np.abs(a / (2 * w)) + 0.5)[0] - 0.5) * 2 * w


def gems(r, a, many, at, size, turn, swing=0.0, shift=0.0, dark="#4A5080"):
    """Stones around the middle, each with its mirror image: (color, distance in pixels)."""
    w = np.pi / many
    b = np.modf((a + shift + 20 * np.pi) / (2 * w))
    b = (b[0] - 0.5) * 2 * w
    x, y = r * np.cos(b) - at, np.abs(r * np.sin(b))
    x, y = spin(x, r * np.sin(b), turn)
    u, v = x / size, y / size
    return glass(u, v, swing, dark), tri(u, v) * size


def over(c, on, layer_, d):
    return np.where((d < 0)[..., None], layer_, c), on | (d < 0)


def core(swing, s=0):
    def draw(r, a, x, y):
        f = fold(a, 6)
        k = np.modf(r / 46 + f * 0.8 + s * 0.27)[0]
        c = rainbow(np.abs(k * 2 - 1)) * (0.62 + 0.30 * np.cos(f * 6))[..., None]
        lines = np.minimum(np.abs(np.modf(r / 23 + f * (1.4, 0.2, -0.9, 0.7)[s] + 3)[0] - 0.5) * 23, np.sin(f) * r) - 0.6
        c = mix(np.broadcast_to(rgb("#F0F4FF"), c.shape) * 1.2, c, step(-0.4, 0.6, lines))
        on = r < 46
        q, d = gems(r, a, 6, (28, 26, 30, 24)[s], (21, 19, 17, 20)[s], -80 + 50 * s, swing)
        c, on = over(c, on, q, d)
        q, d = gems(r, a, 6, (13, 16, 12, 34)[s], 11, 100 - 60 * s, -swing, np.pi / 6)
        c, on = over(c, on, q, d)
        c = np.where((r < 5)[..., None], mix(rgb("#FFFFFF") * 1.5, rgb("#FFE8A0") * 1.3, r / 5), c)
        return c, on
    return draw


def middle(swing, s=0):
    def draw(r, a, x, y):
        f = fold(a, 12)
        band = (r > 45) & (r < 74)
        c = rainbow(np.abs(np.modf((r - 45) / 60 + 0.05 * np.cos(f * 12) + s * 0.25)[0] * 2 - 1)) * 0.42
        net = np.minimum(np.abs((r - 45) - f * 90 / np.pi * 3.4) , np.abs((74 - r) - f * 90 / np.pi * 3.4)) - 0.7
        c = mix(np.broadcast_to(rgb("#DCE4FF"), c.shape), c, step(-0.5, 0.6, net))
        c = np.where(((r < 47) | (r > 72))[..., None], rgb("#FFF4D8") * 1.1, c)
        on = band
        q, d = gems(r, a, 12, 60, 17, 10 + 65 * s, swing, (0, np.pi / 12)[s % 2])
        return over(c, on, q, d)
    return draw


def outer(swing, s=0):
    def draw(r, a, x, y):
        q, d = gems(r, a, 9, 89, 25, 10 + 40 * s, swing, (0, np.pi / 9)[s % 2])
        c, on = over(np.zeros((*r.shape, 3)), np.zeros(r.shape, bool), q, d)
        q, d = gems(r, a, 9, 80, 9, 190 - 70 * s, -swing, (np.pi / 9, 0)[s % 2])
        c, on = over(c, on, q, d)
        for rr, ang in ((100, (np.pi / 9, 0)[s % 2]),):
            b = (np.modf((a + ang + 20 * np.pi) / (2 * np.pi / 9))[0] - 0.5) * 2 * np.pi / 9
            px, py = np.abs(r * np.cos(b) - rr), np.abs(r * np.sin(b))
            d = np.maximum(px * 0.5 + py, px) - 4.0
            c, on = over(c, on, np.broadcast_to(rgb("#FFF4D8") * (1.0 + 0.4 * (py < px))[..., None], c.shape), d)
        return c, on
    return draw


def whole(s):
    draw = [fn((0, 22, 0, -22)[s], s) for fn in (outer, middle, core)]
    def all_(r, a, x, y):
        c, on = np.zeros((*r.shape, 3)), np.zeros(r.shape, bool)
        for fn in draw:
            q, o = fn(r, a, x, y)
            c, on = np.where(o[..., None], q, c), on | o
        return c, on
    return disc(216, all_)


# ---- each pattern comes over the one before, which then fades behind it
views = [whole(s) for s in range(4)]
sheet = Sheet(views, 90, keep=("#FFFFFF",))
ways = ([(0, 1), (0.25, 1), (0.37, 0), (0.74, 0), (0.86, 1), (1, 1)], [(0, 0), (0.12, 0), (0.25, 1), (0.50, 1), (0.62, 0), (1, 0)], [(0, 0), (0.37, 0), (0.50, 1), (0.75, 1), (0.87, 0), (1, 0)], [(0, 0), (0.62, 0), (0.75, 1), (0.87, 1), (1, 0)])
layers = [pixels(sheet.rows(pic, on, 0.03), sheet.ink, CELL, 0.36, AT, moves=[move("alpha", L, *keys)]) for (pic, on), keys in zip(views, ways)]
far = []
for i in range(9):                                               # small stones far behind, for wide screens too
    a, b = 235 + 48 * (i // 2) + 20 * chance(i, 3.0), -120 + 300 * chance(i, 5.0)
    s = int(16 + 12 * chance(i, 7.0))
    p, o = disc(s, lambda r, t, x, y, s=s: (glass(x / s * 1.45, y / s * 1.45, 0), tri(x / s * 1.45, y / s * 1.45) < 0))
    l = sheet.tile(sheet.rows(p, o, 0.03), CELL, 0.15, AT, (round((-1 if i % 2 else 1) * a, 1), round(b, 1)))[0]
    l.pop("tile")
    l.update(alpha=0.6, moves=[move("turn", 24, -14, 14, -14, phase=i * 0.3 % 1), move("y", 12, -5, 5, -5, phase=i * 0.21 % 1)])
    far.append(l)
write(__file__, [*stars(160, 6, 1.0), *halo(AT, [(0, 0, 230)], "#5A48C8", 0.45, every=12, depth=0.1), *far, *layers, *glints(AT, [(-40, -46, 3), (62, 30, 3), (-110, 60, 3), (118, -90, 3)], CELL, 0.6, 12)], ["#0A0820", "#151040", "#1C1450", "#0C0A28"], [0, 0.4, 0.62, 1], L, still=1)
