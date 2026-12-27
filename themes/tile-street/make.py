"""Glazes the icons, widgets and the dock of Tile Street. Needs numpy. Then run python3 tools/themes.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from azulejo import COBALT, OCHRE, SKY, glaze, motif

HERE = pathlib.Path(__file__).parent
GREEN = "#3F7F62"


def pool(x, y, seed):
    """Glaze lies in soft waves, and here and there it has a fine hole."""
    return 0.10 * noise(x * 0.10, y * 0.10, seed) + 0.03 * noise(x * 0.5, y * 0.5, seed + 1)


def fired(a, high, px, shine=0.30, deep=0.7):
    s = (-0.5, -0.75, 0.72)
    return a * np.clip(relief(high, 1 / px, s, deep), 0.4, 1.4)[..., None] + (gloss(high, 1 / px, s, 34, deep) * shine)[..., None]


def plate(k, night):
    """One tile. Its picture is in the corners, as four of them make a whole. The middle is free for the sign."""
    n = PLATE * 2
    x, y = grid(n, n, 108)
    px = 108 / n
    size = 72.0
    soft = px / size / 2 * 1.4
    u, v = np.mod(x / size, 1) / 1 , np.mod(y / size, 1)          # 0 is the middle of the tile
    ax, ay = np.abs(x) / size, np.abs(y) / size                   # 0.5 at its edge
    c = np.hypot(0.5 - ax, 0.5 - ay)
    t = np.arctan2(0.5 - ay, 0.5 - ax)
    w = lambda d, wide: cover(np.abs(d + 0.004 * noise(x * 0.5, y * 0.5, k)) - wide, soft)
    f = lambda d: cover(d + 0.004 * noise(x * 0.5, y * 0.5, k), soft)
    base_h, line, fill = [("#F1F2EC", COBALT, OCHRE), ("#F0F2EE", COBALT, SKY), ("#F3F1E4", GREEN, OCHRE), ("#F1F2EC", COBALT, OCHRE), ("#EEF2F0", COBALT, SKY), ("#F4F0E0", COBALT, OCHRE)][k]
    if night:
        base_h, line, fill = [("#1B3C86", "#E9ECE4", OCHRE), ("#17357A", "#A9C4EA", "#E9ECE4"), ("#1D5548", "#EDE6CC", OCHRE), ("#1B3C86", OCHRE, "#E9ECE4"), ("#1A3F80", "#E9ECE4", SKY), ("#20407F", "#F0D9A0", OCHRE)][k]
    if k in (0, 5):                                               # a quarter of a rose in every corner
        a_, b_ = np.maximum(w(c - 0.185, 0.008), f(np.hypot((c - 0.215) / 1.5, 0.215 * np.sin(np.abs(np.mod(t, np.pi / 8) - np.pi / 16))) - 0.010)), f(c - 0.105)
        a_ = np.maximum(a_, np.where((c > 0.115) & (c < 0.175), f(c * np.abs(np.sin(np.mod(t + np.pi / 12, np.pi / 6) - np.pi / 12)) - 0.013), 0))
    elif k in (1, 3):                                             # petals that point to the middle
        q = np.abs(t - np.pi / 4)
        near = np.abs(np.mod(t + np.pi / 8, np.pi / 4) - np.pi / 8)
        s_ = np.clip((c - 0.05) / 0.17, 0, 1)
        a_ = np.where((c > 0.05) & (c < 0.22), f(c * np.sin(near) - 0.036 * np.sin(np.pi * s_ ** 0.8)), 0)
        b_ = f(c - 0.036)
        a_ = np.maximum(a_, f(np.hypot(np.maximum(ax, ay) - 0.455, np.minimum(ax, ay)) - 0.020))
    elif k == 2:                                                  # a frame that is cut at its corners
        d = np.maximum(np.maximum(ax, ay) - 0.43, (ax + ay) - 0.70)
        a_, b_ = np.maximum(w(d, 0.007), w(d + 0.028, 0.0035)), f(c - 0.070)
    else:                                                         # two rings that meet those of the next tile
        a_, b_ = np.maximum(w(c - 0.20, 0.010), w(c - 0.075, 0.010)), f(np.abs(c - 0.1375) - 0.030)
    base = lin(base_h) * (0.97 + 0.04 * noise(x * 0.09, y * 0.09, 60 + k))[..., None]
    thin = np.clip(0.90 + 0.13 * noise(x * 0.25, y * 0.25, 70 + k), 0, 1)
    a = mix(base, lin(fill), (b_ * thin)[..., None])
    a = mix(a, lin(line), (a_ * thin)[..., None])
    e = np.minimum(0.5 - ax, 0.5 - ay) * size                     # under the round edge of an icon, the edge of the tile
    e = np.where(e > 0, e, 0)
    high = 1.1 * (1 - np.exp(-e / 1.5)) + pool(x, y, 80 + k)
    a = fired(a, high, px, 0.22 if night else 0.10)
    if night:
        a = a * (0.86 + 0.25 * step(-40, 40, y))[..., None]
    return a


def cardtile(night):
    """Bare tin glaze, a little uneven, with nothing painted on it."""
    col = "#152F6B" if night else "#F3F3EC"

    def make(x, y):
        a = lin(col) * (1 + 0.035 * fbm(x * 0.012, y * 0.012, 3, 5) + 0.012 * noise(x * 0.15, y * 0.15, 6))[..., None]
        return a * relief(pool(x / 3, y / 3, 9) * 1.2, 3, deep=0.35)[..., None]
    return seamless(make, 512)


def border(night):
    """A frieze: narrow tiles with one wave that runs all the way round."""
    s, mid, corner, wide = 40, 54, 24, 11.0
    x, y, d, side, along, px = band(s, mid, corner)
    half = (2 * s + mid) / 2
    # How far along the edge one is, also round the corner
    R = corner - wide / 2
    straight, bow = half - corner, np.pi / 2 * R
    cx, cy = np.abs(x) - straight, np.abs(y) - straight
    ang = np.arctan2(np.maximum(cy, 0), np.maximum(cx, 0))
    in_corner = (cx > 0) & (cy > 0)
    # From the middle of a side: along the side, then half of the corner. 13.5 fits the middle part four times.
    run = np.where(in_corner, np.where(ang > np.pi / 4, straight + (np.pi / 2 - ang) * R, straight + ang * R), np.where(np.abs(y) > np.abs(x), np.abs(x), np.abs(y)))
    step_ = 13.5
    total = straight + bow / 2
    in_ = np.abs(run) <= mid / 2
    m = max(1, round((total - mid / 2) / step_ - 0.0))
    pace = (total - mid / 2) / m                                  # beyond the middle part, stretched to end well at the corner
    ph = np.where(in_, run / step_, mid / 2 / step_ + (run - mid / 2) / pace)
    e = -d
    q = (e - wide / 2)
    soft = px * 1.5
    p = np.abs(np.mod(ph, 1) - 0.5) * 2                           # 0 in the middle of a tile, 1 at its joint
    leaf = np.hypot((p - 0.0) * step_ / 2 / 1.55, q * 1.0) - 2.5
    dot = np.hypot((1 - p) * step_ / 2, q) - 1.05
    lines = np.abs(np.abs(q) - 4.1) - 0.42
    ground, ink, gold = ("#1B3C86", "#E9ECE4", OCHRE) if night else ("#F1F2EC", COBALT, OCHRE)
    a = np.tile(lin(ground), x.shape + (1,))
    thin = np.clip(0.92 + 0.12 * noise(x * 0.25, y * 0.25, 7), 0, 1)
    a = mix(a, lin(ink), (np.maximum(cover(leaf, soft), cover(lines, soft)) * thin)[..., None])
    a = mix(a, lin(gold), (np.maximum(cover(dot, soft), cover(leaf + 1.45, soft)) * thin)[..., None])
    joint = (1 - p) * step_ / 2
    seam = np.minimum(np.minimum(joint + 0.0, 9), np.minimum(np.maximum(e, 0), np.abs(wide - e)))
    high = 0.9 * (1 - np.exp(-seam / 0.8))
    a = fired(a, high, px, 0.10, 0.55)
    a = a * (1 - 0.35 * np.exp(-(joint / 0.28) ** 2) * 0.8)[..., None]
    inner = cover(e - wide, soft)
    shade = 0.32 * np.exp(-np.clip(e - wide, 0, 20) / 1.3)
    a = np.where((e > wide + 0.3)[..., None], 0, a)
    keep(a, cover(d, soft) * np.maximum(inner, np.where(e > wide, shade, 0)), HERE / ("night" if night else "day") / "border.webp", ((2 * s + mid) * CARD,) * 2)


def paint(col, seed):
    x, y = grid(432, 432, 108)
    return lin(col) * (1 + 0.10 * noise(x * 0.22, y * 0.10, seed) + 0.05 * noise(x * 0.8, y * 0.3, seed + 1))[..., None]


if __name__ == "__main__":
    for night in (False, True):
        to = HERE / ("night" if night else "day")
        for k in range(6):
            a = plate(k, night)
            keep(a, np.ones(a.shape[:2]), to / f"plate-{k}.webp", (PLATE, PLATE), 90)
        for name, a in (("sign", paint("#F4F2E6" if night else "#1E3F92", 3)), ("tile", cardtile(night))):
            keep(a, np.ones(a.shape[:2]), to / f"{name}.webp", None, 90)
        border(night)
