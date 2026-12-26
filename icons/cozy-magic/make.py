"""Cozy Magic: what an app is for, as a thing from an old workshop. Own designs, no logos. Writes one picture of 192 by 192 for each purpose, on a clear ground."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from paint import *

N, BIGGER = 64, 3
#        color, metal, gloss, light of its own
M = {"brass": ("#E8AE3C", 0.85, 0.3, 0), "dark": ("#7A4A20", 0.8, 0.2, 0), "wood": ("#9A5A30", 0, 0.2, 0), "deep": ("#5A3220", 0, 0.1, 0), "plum": ("#7A3E9A", 0, 0.45, 0), "wine": ("#B8344A", 0, 0.45, 0), "teal": ("#2A8A86", 0, 0.45, 0),
     "navy": ("#2E3E7E", 0, 0.4, 0), "paper": ("#F6E6C2", 0, 0, 0), "white": ("#FFFAF0", 0, 0.2, 0), "ink": ("#33243E", 0, 0.1, 0), "glass": ("#A8DCEE", 0, 1.0, 0), "leaf": ("#5EA04A", 0, 0.1, 0), "rose": ("#F07A92", 0, 0.5, 0),
     "glow": ("#FFE07A", 0, 0, 1), "cyan": ("#8AF0F0", 0, 0, 1), "red": ("#E8404E", 0, 0.9, 0), "cream": ("#FFF0D2", 0, 0.1, 0), "sky": ("#6AB4EC", 0, 0.8, 0), "moss": ("#3E7A4E", 0, 0.4, 0), "steel": ("#C8D0DC", 0.7, 0.3, 0)}
NAMES = list(M)
ICONS = {}


def icon(f):
    ICONS[f.__name__] = f
    return f


def slab(d, z, thick, soft=0.03):
    """A flat shape with some thickness and round edges."""
    a, b = d + soft, np.abs(z) - thick + soft
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - soft


def rect2(x, y, a, b, r=0.05):
    p, q = np.abs(x) - a + r, np.abs(y) - b + r
    return np.sqrt(np.maximum(p, 0) ** 2 + np.maximum(q, 0) ** 2) + np.minimum(np.maximum(p, q), 0) - r


def seg2(x, y, a, b, w):
    d = np.subtract(b, a)
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / float(np.dot(d, d)), 0, 1)
    return np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) - w


def star2(x, y, r, k=5, turn=0.0):
    a = np.arctan2(x, y) + turn
    w = np.abs(np.modf(np.abs(a / (2 * math.pi) * k + 20))[0] - 0.5) * 2      # 1 at the points
    return (np.hypot(x, y) - r * (0.45 + 0.55 * w ** 1.3)) * 0.6


def heart2(x, y, r):
    x, y = np.abs(x) / r, y / r + 0.12
    return np.where(x + y > 0.75, np.hypot(x - 0.42, y - 0.36) - 0.56, np.maximum(np.maximum((x - y) * 0.7071 - 0.62, -y - 0.98), (x + y) * 0.7071 - 0.95)) * r * 0.8


def ring2(x, y, r, w):
    return np.abs(np.hypot(x, y) - r) - w


@icon
def phone(x, y, z):
    s = 0.62 - 0.30 * np.clip((y + 0.72) / 0.9, 0, 1)
    yield np.maximum(np.maximum(np.abs(x) - s - 0.12, np.abs(z) - s * 0.75), np.maximum(-0.74 - y, y - 0.16)) * 0.8 - 0.04, "plum"
    yield box(x, y + 0.74, z, 0.80, 0.07, 0.56, 0.05), "brass"
    a, b = spin(y + 0.26, z - 0.50, 20)
    yield tube(np.hypot(x, a), b, 0.36, 0.05, 0.02), "brass"
    q = np.arctan2(x, a)
    h = np.hypot(np.hypot(x, a) - 0.25, 9e-9) + 0
    k = np.abs(np.modf(np.abs(q / 6.283 * 9 + 20))[0] - 0.5) * 6.283 / 9 * 0.25
    yield np.maximum(np.hypot(k, np.hypot(x, a) - 0.25) - 0.055, np.abs(b) - 0.065), "ink"
    yield tube(np.hypot(x, a), b, 0.11, 0.075, 0.02), "cream"
    c = 0.10 * (x / 0.7) ** 2
    yield stick(x, y - 0.50 + c * 1.2, z, (-0.62, 0, 0), (0.62, 0, 0), 0.10), "plum"
    for s in (-1, 1):
        yield ball(x - s * 0.70, y - 0.32, z, 0.20, 0.17, 0.22), "plum"
        yield tube(np.hypot(x - s * 0.72, z), y - 0.20, 0.20, 0.05, 0.02), "brass"
        yield stick(x, y, z, (s * 0.24, 0.12, 0), (s * 0.28, 0.40, 0), 0.05), "brass"


@icon
def messages(x, y, z):
    d = melt(ball(x, y - 0.10, z, 0.88, 0.68, 0.36), slab(np.maximum(np.maximum(-0.80 - y, y), np.abs(x + 0.42 - (y + 0.4) * 0.35) - 0.30 * np.clip((y + 0.82) / 0.6, 0, 1)), z, 0.14), 0.12)
    yield d, "teal"
    yield np.maximum(np.abs(ball(x, y - 0.10, z, 0.80, 0.60, 0.42)) - 0.02, 0.1 - z) + 0.0, "teal"
    for i, a in enumerate((-0.44, 0, 0.44)):
        yield slab(star2(x - a, y - 0.10, 0.21), z - (0.42 if a == 0 else 0.36), 0.08, 0.02), "glow"
    yield np.hypot(np.maximum(ball(x, y - 0.10, 0 * z, 0.89, 0.69), -9), z) - 0.05, "brass"


@icon
def mail(x, y, z):
    x, y = spin(x, y, 5)
    yield slab(rect2(x, y, 0.88, 0.60, 0.06), z, 0.10, 0.03), "paper"
    flap = np.maximum(np.abs(x) * 0.62 - (y + 0.08) * 0.78, y - 0.60)
    yield slab(np.maximum(flap, -9), z - 0.11, 0.035, 0.02), "cream"
    for s in (-1, 1):
        yield np.maximum(seg2(x, y, (0, -0.08), (s * 0.86, 0.60), 0.022), np.abs(z - 0.14) - 0.03), "wood"
    a = np.arctan2(y + 0.10, x)
    yield slab(np.hypot(x, y + 0.10) - 0.27 - 0.025 * np.sin(a * 7 + 1), z - 0.17, 0.07, 0.03), "wine"
    yield slab(heart2(x, y + 0.10, 0.17), z - 0.25, 0.03, 0.015), "rose"


@icon
def camera(x, y, z):
    yield box(x, y + 0.08, z, 0.84, 0.54, 0.30, 0.08), "navy"
    yield box(x, y - 0.42, z, 0.86, 0.07, 0.32, 0.04), "brass"
    yield box(x, y + 0.58, z, 0.86, 0.06, 0.32, 0.04), "brass"
    yield box(x, y - 0.56, z, 0.30, 0.12, 0.22, 0.05), "brass"
    r = np.hypot(x, y + 0.08)
    yield tube(r, z - 0.36, 0.44, 0.14, 0.04), "brass"
    yield tube(r, z - 0.44, 0.34, 0.13, 0.03), "ink"
    yield ball(x, y + 0.08, z - 0.44, 0.29, 0.29, 0.20), "sky"
    yield slab(star2(x + 0.02, y + 0.06, 0.12, 4), z - 0.64, 0.02, 0.01), "white"
    yield tube(np.hypot(x - 0.58, z), y - 0.54, 0.12, 0.07, 0.02), "wine"
    yield slab(star2(x + 0.62, y - 0.22, 0.13), z - 0.30, 0.04, 0.01), "glow"


@icon
def photos(x, y, z):
    x, y = spin(x, y, -6)
    f = np.abs(rect2(x, y, 0.74, 0.64, 0.05)) - 0.12
    yield slab(f, z, 0.14, 0.06), "brass"
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        yield ball(x - a * 0.76, y - b * 0.66, z - 0.10, 0.15), "dark"
    yield slab(rect2(x, y, 0.70, 0.60), z + 0.04, 0.05, 0.01), "sky"
    yield np.maximum(slab(y + 0.16 - 0.10 * np.sin(x * 4 + 1), z, 0.05, 0.01), np.maximum(np.abs(x) - 0.66, -0.58 - y)), "moss"
    yield np.maximum(slab(y + 0.36 + 0.10 * np.sin(x * 4 + 0.4), z, 0.08, 0.01), np.maximum(np.abs(x) - 0.66, -0.58 - y)), "leaf"
    yield slab(np.hypot(x - 0.30, y - 0.24) - 0.15, z, 0.07, 0.02), "glow"
    yield slab(np.maximum(np.abs(x + 0.24) - 0.30 * np.clip((0.34 - y) / 0.6, 0, 1), np.maximum(-0.30 - y, y - 0.33)), z + 0.0, 0.055, 0.01), "plum"
    yield slab(np.maximum(np.abs(x + 0.24) - 0.30 * np.clip((0.34 - y) / 0.6, 0, 1), np.maximum(0.16 - y + 0.05 * np.sin(x * 24), y - 0.33)), z, 0.065, 0.01), "white"


@icon
def browser(x, y, z):
    d = ball(x, y - 0.16, z, 0.68)
    land = rough(x * 2.4 + 3.1, y * 2.4 + 1.0, z * 2.4, 3) > 0.53
    yield np.where(land, d, d + 0.012), "leaf"
    yield np.where(land, d + 0.012, d), "sky"
    r = np.hypot(x, z)
    yield turned(r, y, [(-0.86, 0.60), (-0.78, 0.62), (-0.70, 0.40), (-0.60, 0.30), (-0.50, 0.42), (-0.40, 0.46)]), "brass"
    u, v = spin(x, y - 0.16, 24)
    yield np.hypot(np.hypot(u, z) - 0.86, v) - 0.035, "brass"
    yield slab(star2(u - 0.80, v, 0.17, 4), z - 0.30, 0.05, 0.02), "glow"


@icon
def calendar(x, y, z):
    yield slab(rect2(x, y + 0.06, 0.72, 0.74, 0.06), z, 0.12, 0.03), "paper"
    yield slab(rect2(x, y - 0.50, 0.74, 0.24, 0.06), z, 0.14, 0.03), "wine"
    for a in (-0.38, 0.38):
        yield np.hypot(np.hypot(y - 0.74, z) - 0.13, x - a) - 0.04, "brass"
    m = np.maximum(np.hypot(x + 0.02, y + 0.24) - 0.36, 0.33 - np.hypot(x - 0.16, y + 0.14))
    yield slab(m, z - 0.13, 0.05, 0.02), "navy"
    yield slab(star2(x - 0.28, y + 0.10, 0.15), z - 0.13, 0.05, 0.015), "glow"
    for a in (-0.4, 0, 0.4):
        yield slab(np.hypot(x - a, y - 0.48) - 0.06, z - 0.14, 0.03, 0.01), "cream"


@icon
def clock(x, y, z):
    r = np.hypot(x, y + 0.12)
    yield tube(r, z, 0.76, 0.15, 0.09), "brass"
    yield tube(r, z - 0.12, 0.60, 0.05, 0.01), "cream"
    a = np.arctan2(x, y + 0.12)
    k = np.abs(np.modf(np.abs(a / 6.283 * 12 + 20.5))[0] - 0.5) * 6.283 / 12 * 0.50
    yield np.maximum(np.maximum(k - 0.028, np.abs(r - 0.50) - 0.055), np.abs(z - 0.17) - 0.02), "ink"
    yield np.maximum(seg2(x, y + 0.12, (0, 0), (-0.24, 0.15), 0.045), np.abs(z - 0.19) - 0.025), "wine"
    yield np.maximum(seg2(x, y + 0.12, (0, 0), (0.27, 0.32), 0.035), np.abs(z - 0.20) - 0.025), "ink"
    yield ball(x, y + 0.12, z - 0.20, 0.07), "brass"
    yield tube(np.hypot(x, z), y - 0.70, 0.11, 0.08, 0.02), "dark"
    yield np.hypot(np.hypot(x, y - 0.86) - 0.14, z) - 0.04, "brass"


@icon
def calculator(x, y, z):
    yield slab(np.abs(rect2(x, y, 0.76, 0.72, 0.05)) - 0.09, z, 0.15, 0.05), "wood"
    yield slab(rect2(x, y - 0.26, 0.74, 0.04, 0.02), z, 0.12, 0.02), "deep"
    for i, (b, c, l, r) in enumerate(((0.47, "wine", 2, 2), (0.02, "glow", 3, 1), (-0.22, "teal", 1, 3), (-0.47, "plum", 2, 2))):
        yield np.hypot(y - b, z) - 0.025, "brass"
        for k in range(l):
            yield tube(np.hypot(y - b, z), x + 0.56 - k * 0.19, 0.125, 0.085, 0.05), "brass" if c == "glow" else c
        for k in range(r):
            yield tube(np.hypot(y - b, z), x - 0.56 + k * 0.19, 0.125, 0.085, 0.05), "brass" if c == "glow" else c


@icon
def maps(x, y, z):
    b = z - 0.05 * np.sin(x * 3.3)
    edge = 0.02 * np.sin(x * 17) * np.sin(x * 7 + 1)
    yield np.maximum(np.maximum(np.abs(b) - 0.045, np.abs(x) - 0.74), np.abs(y + 0.10) - 0.56 - edge) * 0.55, "white"
    for s in (-1, 1):
        yield tube(np.hypot(x - s * 0.76, z + 0.0), y + 0.10, 0.12, 0.64, 0.03), "cream"
        yield tube(np.hypot(x - s * 0.76, z + 0.0), np.abs(y + 0.10) - 0.68, 0.07, 0.07, 0.02), "brass"
    path_ = np.minimum(seg2(x, y, (-0.50, -0.42), (-0.30, -0.12), 0.04), np.minimum(seg2(x, y, (-0.30, -0.12), (0.02, -0.34), 0.04), seg2(x, y, (0.02, -0.34), (0.22, -0.10), 0.04)))
    dash = np.modf(np.abs((x * 1.0 + y * 0.3) * 6 + 20))[0] < 0.62
    yield np.where(dash, np.maximum(path_, np.abs(b - 0.05) - 0.02), 0.05), "wine"
    yield np.maximum(np.maximum(np.hypot(x + 0.42, y - 0.18) - 0.16, -9), np.abs(b - 0.045) - 0.02), "teal"
    d = np.minimum(ball(x - 0.24, y - 0.50, z - 0.22, 0.25), stick(x, y, z, (0.24, 0.42, 0.22), (0.24, -0.08, 0.14), 0.20, 0.02))
    yield d, "wine"
    yield ball(x - 0.24, y - 0.50, z - 0.40, 0.11), "white"


@icon
def music(x, y, z):
    yield box(x + 0.08, y + 0.58, z, 0.62, 0.22, 0.40, 0.04), "wood"
    yield box(x + 0.08, y + 0.80, z, 0.70, 0.05, 0.46, 0.03), "deep"
    yield tube(np.hypot(x + 0.16, z), y + 0.33, 0.44, 0.03, 0.01), "ink"
    yield tube(np.hypot(x + 0.16, z), y + 0.30, 0.14, 0.03, 0.01), "wine"
    # the horn: along a line that goes up and opens to the front
    p = [(0.44, -0.34, -0.1), (0.46, -0.02, -0.12), (0.30, 0.16, -0.05)]
    yield np.minimum(stick(x, y, z, p[0], p[1], 0.045, 0.06), stick(x, y, z, p[1], p[2], 0.06, 0.09)), "brass"
    ax = np.array([-0.52, 0.42, 0.74]) / np.linalg.norm([-0.52, 0.42, 0.74])
    X, Y, Z = x - 0.30, y - 0.14, z + 0.05
    t = X * ax[0] + Y * ax[1] + Z * ax[2]
    r = np.sqrt(np.maximum(X * X + Y * Y + Z * Z - t * t, 0))
    a = np.arctan2(Y, X)
    w = 0.08 + 0.72 * np.clip(t / 0.75, 0, 1) ** 1.8 + 0.018 * np.cos(a * 9) * np.clip(t, 0, 1)
    yield np.maximum(np.abs(r - w) - 0.028, np.maximum(-t, t - 0.72)) * 0.55, "brass"
    yield np.maximum(np.abs(r - w + 0.045) - 0.015, np.maximum(0.06 - t, t - 0.69)) * 0.55, "plum"
    yield stick(x, y, z, (0.62, -0.52, 0.15), (0.84, -0.52, 0.15), 0.035), "brass"
    yield ball(x - 0.86, y + 0.44, z - 0.15, 0.075), "wine"


def gear(x, y, z, r, k, turn, th):
    a = np.arctan2(y, x) + turn
    q = np.clip(np.cos(a * k) * 3.0, -1, 1)
    return slab(np.maximum(np.hypot(x, y) - r * (0.88 + 0.12 * q), r * 0.42 - np.hypot(x, y)) * 0.8, z, th, 0.03)


@icon
def settings(x, y, z):
    yield gear(x + 0.20, y + 0.16, z, 0.66, 9, 0.0, 0.14), "brass"
    yield gear(x - 0.48, y - 0.48, z + 0.06, 0.44, 7, 0.4, 0.12), "steel"
    yield ball(x + 0.20, y + 0.16, z, 0.20, 0.20, 0.20), "wine"
    yield np.hypot(np.hypot(x + 0.20, y + 0.16) - 0.25, z - 0.10) - 0.04, "dark"
    yield ball(x - 0.48, y - 0.48, z + 0.02, 0.14), "teal"


@icon
def files(x, y, z):
    yield box(x, y + 0.36, z, 0.82, 0.36, 0.46, 0.04), "wood"
    r = np.hypot(y + 0.02, z)
    yield np.maximum(np.maximum(r - 0.48, -0.02 - y - 0.0), np.abs(x) - 0.82) * 0.9, "wood"
    for a in (-0.56, 0.56):
        yield np.maximum(np.minimum(np.maximum(r - 0.51, -0.02 - y), box(0 * x, y + 0.36, z, 1, 0.38, 0.49, 0.02)), np.abs(x - a) - 0.08) * 0.9, "brass"
    yield box(x, y + 0.0, z, 0.85, 0.05, 0.50, 0.02), "brass"
    yield box(x, y + 0.70, z, 0.86, 0.05, 0.50, 0.02), "brass"
    yield slab(rect2(x, y + 0.12, 0.17, 0.20, 0.06), z - 0.48, 0.06, 0.02), "brass"
    yield np.maximum(np.minimum(np.hypot(x, y + 0.08) - 0.055, rect2(x, y + 0.18, 0.025, 0.08, 0.01)), np.abs(z - 0.54) - 0.03), "ink"
    yield slab(star2(x - 0.02, y - 0.72, 0.15, 4), z - 0.1, 0.03, 0.01), "glow"


@icon
def notes(x, y, z):
    x, y = spin(x, y, 7)
    yield slab(rect2(x + 0.06, y + 0.06, 0.66, 0.78, 0.07), z, 0.13, 0.03), "moss"
    yield slab(rect2(x + 0.02, y + 0.06, 0.62, 0.72, 0.03), z, 0.10, 0.01) + 0.0, "paper"
    yield slab(rect2(x + 0.60, y + 0.06, 0.08, 0.78, 0.03), z, 0.15, 0.04), "deep"
    for a, b in ((0.56, 0.68), (0.56, -0.80)):
        yield slab(np.abs(x - a) + np.abs(y - b) - 0.17, z, 0.145, 0.02) + 9 * (np.abs(x - a) > 0.2), "brass"
    yield slab(np.maximum(np.hypot(x - 0.02, y + 0.12) - 0.28, 0.25 - np.hypot(x - 0.15, y + 0.04)), z - 0.13, 0.03, 0.01), "glow"
    # a feather to write with
    p, q = (0.66, 0.86), (-0.14, -0.62)
    d = np.subtract(q, p)
    t = ((x - p[0]) * d[0] + (y - p[1]) * d[1]) / float(np.dot(d, d))
    s = ((x - p[0]) * d[1] - (y - p[1]) * d[0]) / float(np.linalg.norm(d))
    w = 0.21 * np.sin(np.clip(t + 0.02, 0, 0.72) / 0.72 * math.pi) ** 0.6 * (t < 0.72)
    notch = 0.03 * (np.modf(np.abs(t * 11 + np.abs(s) * 4))[0] < 0.22)
    yield np.maximum(np.maximum(np.abs(s) - w + notch, np.abs(z - 0.30 - 0.05 * np.abs(s)) - 0.03), np.maximum(-t, t - 0.74)) * 0.7, "rose"
    yield stick(x, y, z, (0.62, 0.80, 0.31), (-0.14, -0.62, 0.22), 0.032, 0.014), "cream"


@icon
def contacts(x, y, z):
    d = ball(x, y + 0.02, 0 * z, 0.70, 0.84)
    yield slab(d, z, 0.10, 0.03), "brass"
    yield np.hypot(d + 0.04, z - 0.10) - 0.07, "brass"
    yield slab(d + 0.14, z - 0.06, 0.07, 0.01), "teal"
    bust = np.minimum(np.hypot(x, (y - 0.18) * 0.92) - 0.21, np.maximum(np.hypot(x / 1.05, y + 0.62) - 0.42, d + 0.17))
    yield np.maximum(bust, np.abs(z - 0.14) - 0.05) - 0.01, "cream"
    yield np.maximum(np.maximum(np.hypot(x, y - 0.24) - 0.25, 0.20 - y + 0.5 * np.abs(x)), np.abs(z - 0.15) - 0.05), "wood"
    yield np.hypot(np.hypot(x, y - 0.90) - 0.09, z) - 0.035, "dark"


@icon
def store(x, y, z):
    s = 0.66 + 0.10 * np.clip(-y, -0.4, 0.8)
    yield np.maximum(np.maximum(np.abs(x) - s, np.abs(z) - 0.30), np.abs(y + 0.22) - 0.56) - 0.05, "plum"
    yield np.maximum(np.maximum(np.abs(np.hypot(x, (y - 0.32) * 0.9) - 0.34) - 0.05, np.abs(z) - 0.05), 0.30 - y), "brass"
    yield slab(np.maximum(rect2(x, y - 0.10, 0.72, 0.28, 0.08), -9), z - 0.34, 0.05, 0.03), "wine"
    yield slab(star2(x, y + 0.16, 0.24), z - 0.42, 0.06, 0.02), "glow"
    for a in (-0.60, 0.60):
        yield ball(x - a, y + 0.10, z - 0.40, 0.05), "brass"


@icon
def weather(x, y, z):
    r = np.hypot(x, z)
    jar = turned(r, y, [(-0.84, 0.52), (-0.78, 0.62), (0.10, 0.64), (0.34, 0.44), (0.44, 0.34), (0.56, 0.36)])
    yield np.maximum(jar, z + 0.05) , "navy"
    yield np.maximum(np.maximum(np.abs(jar) - 0.025, np.abs(z) - 0.10), -9), "glass"
    yield tube(r, y - 0.68, 0.30, 0.13, 0.04), "wood"
    yield np.hypot(r - 0.37, y - 0.52) - 0.05, "brass"
    yield slab(np.hypot(x - 0.16, y - 0.06) - 0.23, z - 0.04, 0.10, 0.05), "glow"
    c = np.minimum(np.minimum(ball(x + 0.12, y + 0.16, z - 0.16, 0.22), ball(x - 0.16, y + 0.22, z - 0.16, 0.17)), np.minimum(ball(x + 0.36, y + 0.26, z - 0.16, 0.14), ball(x - 0.34, y + 0.28, z - 0.16, 0.12)))
    yield np.maximum(c, -0.36 - y), "white"
    for a, b in ((-0.26, -0.50), (0.0, -0.58), (0.26, -0.50)):
        yield stick(x, y, z, (a, b, 0.16), (a + 0.04, b + 0.10, 0.16), 0.045, 0.015), "cyan"
    yield turned(r, y, [(-0.94, 0.56), (-0.84, 0.60), (-0.80, 0.56)], False), "brass"


@icon
def video(x, y, z):
    yield box(x, y + 0.72, z, 0.88, 0.12, 0.36, 0.04), "brass"
    yield slab(rect2(x, y + 0.02, 0.80, 0.70, 0.04), z + 0.16, 0.05, 0.01), "ink"
    yield slab(rect2(x, y - 0.62, 0.90, 0.16, 0.06), z, 0.26, 0.05), "brass"
    for s in (-1, 1):
        w = 0.24 + 0.16 * np.clip((y + 0.25) / 0.8, 0, 1) ** 2
        q = np.abs(x) - 0.84 + w / 2
        yield np.maximum(np.maximum(np.abs(q) - w / 2 - 0.03, np.abs(z - 0.03 - 0.05 * np.sin(np.abs(x) * 36)) - 0.09), np.abs(y + 0.06) - 0.60) * 0.6 + 9 * (x * s < 0), "wine"
    tri = np.maximum(-0.17 - x, (x * 0.62 + np.abs(y + 0.06) * 0.80) - 0.17)
    yield slab(tri, z + 0.04, 0.08, 0.02), "glow"
    for a in (-0.60, -0.20, 0.20, 0.60):
        yield slab(np.hypot(x - a, y - 0.62) - 0.055, z - 0.27, 0.03, 0.01), "wine"


@icon
def health(x, y, z):
    X, Y = np.abs(x), y + 0.16
    d = melt(stick(X, Y, z, (0.34, 0.24, 0), (0.0, -0.46, 0), 0.40, 0.10), ball(X - 0.34, Y - 0.24, z, 0.40, 0.38, 0.36), 0.05)
    yield d, "red"
    yield tube(np.hypot(x, z), y - 0.46, 0.15, 0.13, 0.03), "glass"
    yield np.hypot(np.hypot(x, z) - 0.16, y - 0.42) - 0.05, "brass"
    yield tube(np.hypot(x, z), y - 0.70, 0.17, 0.13, 0.04), "wood"
    beat = [(-0.40, 0.02), (-0.18, 0.02), (-0.07, 0.22), (0.08, -0.22), (0.18, 0.02), (0.40, 0.02)]   # a heartbeat, and never a cross: that sign is protected
    yield np.maximum(np.min([seg2(x, y + 0.02, a, b, 0.045) for a, b in zip(beat, beat[1:])], 0), np.abs(z - 0.36) - 0.12), "cream"


@icon
def games(x, y, z):
    def die(cx, cy, cz, s, t, u):
        X, Z = spin(x - cx, z - cz, t)
        Y, Z = spin(y - cy, Z, u)
        return X / s, Y / s, Z / s, s
    for (cx, cy, cz, s, t, u, m, faces) in ((-0.30, -0.26, 0.0, 0.46, 34, -24, "plum", (5, 3, 1)), (0.42, 0.40, -0.25, 0.34, -30, -28, "teal", (4, 2, 6))):
        X, Y, Z, s = die(cx, cy, cz, s, t, u)
        yield box(X, Y, Z, 1, 1, 1, 0.22) * s, m
        spots = {1: [(0, 0)], 2: [(-.45, -.45), (.45, .45)], 3: [(-.5, -.5), (0, 0), (.5, .5)], 4: [(-.45, -.45), (.45, .45), (-.45, .45), (.45, -.45)], 5: [(-.5, -.5), (0, 0), (.5, .5), (-.5, .5), (.5, -.5)], 6: [(-.45, -.55), (-.45, 0), (-.45, .55), (.45, -.55), (.45, 0), (.45, .55)]}
        for (A, B, C, k) in ((X, Y, Z, faces[0]), (X, Z, Y, faces[1]), (Z, Y, X if t > 0 else -X, faces[2])):
            for a, b in spots[k]:
                yield np.maximum(np.hypot(A - a, B - b) - 0.17, np.abs(C - 1.0) - 0.05) * s, "glow" if m == "plum" else "cream"


def drawn(f):
    def parts(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z)
        for d, m in f(x, y, z):
            yield np.asarray(d, F) * 0.85, NAMES.index(m)

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(M[k][0]) for k in NAMES])[m].copy()
        get = lambda i: np.array([M[k][i] for k in NAMES], F)[m]
        w = np.isin(m, [NAMES.index(k) for k in ("wood", "deep")])
        base = np.where(w[:, None], base * (0.72 + 0.56 * rough(x * 2.2, y * 11, z * 2.2, 3))[:, None], base)
        c = np.isin(m, [NAMES.index(k) for k in ("paper", "cream")])
        base = np.where(c[:, None], base * (0.90 + 0.18 * rough(x * 6, y * 6, z * 6))[:, None], base)
        glow = get(3) > 0
        emit = np.where(glow[:, None], base * (1.0 + 0.5 * np.clip(n[:, 1], 0, 1))[:, None], 0)
        return dict(base=base, metal=get(1), gloss=get(2), emit=emit)
    s = Scene(parts, surface, [((-1.12, -1.05, -0.95), (1.12, 1.08, 0.95))], fade([(0, "#FFE6C4"), (0.4, "#E8C8E8"), (1, "#8A9AE0")]), sun=(-0.50, 0.70, 0.62), warm="#FFE8C4", bright=1.55, cool="#A89AE0", dim=0.85, steps=150)
    p, a, _ = s.picture(N, N, (0.9, 1.5, 9), (0, 0, 0), 27.5, (0.5, 0.5), 4)
    on = a > 0.45
    v = np.clip((p - 0.5) * 1.10 + 0.52, 0, 1)
    g = v.mean(-1, keepdims=True)
    v = np.clip(g + (v - g) * 1.18, 0, 1)
    q = np.pad(on, 1)
    line = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~on   # one dark pixel around it: it can be seen on any wallpaper
    im = Image.fromarray((v * 255).astype("uint8")).quantize(40, Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).convert("RGB")
    v = np.where(line[..., None], np.array([42, 26, 52]), np.array(im))
    alpha = np.where(on | line, 255, 0)
    return Image.fromarray(np.dstack([v, alpha]).astype("uint8"), "RGBA")


def one(k):
    drawn(ICONS[k]).resize((N * BIGGER, N * BIGGER), Image.NEAREST).save(pathlib.Path(__file__).resolve().parent / f"{k}.webp", lossless=True)
    return k


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    want = sys.argv[1:] or list(ICONS)
    with ProcessPoolExecutor(5) as pool:
        print(*pool.map(one, want))
