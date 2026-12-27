"""Sews the icons, widgets and the dock of Scrap Light. Needs numpy. Then run python3 tools/themes.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *

HERE = pathlib.Path(__file__).parent
OVER = 2
DAY = [  # the middle, then the pieces around it
    ("#F4EBD3", ["#7E9FBE", "#F0C8B8", "#E3B048", "#F6F0DF", "#253C6B", "#C4CFA6"]),
    ("#F2E4C2", ["#E59A8C", "#D8E2D6", "#3E5F93", "#F6F0DF", "#8AA07A", "#F2D27A"]),
    ("#F6F0DF", ["#E3B048", "#B9CBD6", "#C9544E", "#EFE3C4", "#C9B6CF", "#7E9FBE"]),
    ("#EFE6D0", ["#8AA07A", "#F2D27A", "#7E9FBE", "#F0C8B8", "#F6F0DF", "#C9544E"]),
    ("#F5EAD6", ["#253C6B", "#C4CFA6", "#F0C8B8", "#B9CBD6", "#E3B048", "#E6D9B8"]),
    ("#F0E6CC", ["#C9B6CF", "#3E5F93", "#F6F0DF", "#E59A8C", "#C4CFA6", "#E3B048"])]
NIGHT = [("#252F4E", 0), ("#2B2E52", 1), ("#1F3A56", 2), ("#3A2A48", 3), ("#263452", 4), ("#2A3A44", 5)]


def plate(k, night):
    n = PLATE * OVER
    x, y = grid(n, n, 108)
    px = 108 / n
    mid, around = DAY[k]
    r = np.random.RandomState(40 + k)
    q = Patchwork(x, y, 60 + k)
    # The middle stays whole and calm. One or two strips go on beside it, as they came to hand.
    a = 21.5
    m = np.ones(x.shape, bool)
    order = ["lb", "tr", "br", "lt", "b", "rb"][k]
    for s in order:
        lean = r.uniform(-0.05, 0.05)
        at = a + r.uniform(-1.0, 1.5)
        if s in "lr":
            v = q._line(m, -at if s == "l" else at, 0, lean, 1)      # d > 0 lies on the left of a line that runs down
            out = v if s == "l" else ~v & m
        else:
            v = q._line(m, 0, -at if s == "t" else at, 1, lean)
            out = ~v & m if s == "t" else v
        c = r.uniform(-14, 14)
        if s in "lr":
            low = q._line(out, 0, c, 1, r.uniform(-0.12, 0.12))
        else:
            low = q._line(out, c, 0, r.uniform(-0.12, 0.12), 1)
        for part in (out & ~low, out & low):
            q.piece[part] = len(q.pieces) + 1
            q.pieces.append(s)
        m &= ~out
    q.piece[m] = 0
    cols = [mid] + [around[i % len(around)] for i in range(len(q.pieces))]
    col = np.stack([lin(h) for h in cols])[q.piece]
    if night:
        dark = lin(NIGHT[k][0])
        col = np.where((q.piece == 0)[..., None], dark, col * 0.34 + dark * 0.10)
    turn = (q.piece % 5 - 2) * 0.03
    th = weave(x + y * turn + q.piece * 3.1, y - x * turn + q.piece * 1.7, 1.45, 3 + k, 1.3)
    # Pieces swell a little between their seams, and the seam itself is folded cloth.
    puff = 1.1 * (1 - np.exp(-q.seam / 3.2)) + 0.35 * np.exp(-((q.seam - 1.6) / 0.7) ** 2)
    lit = relief(puff + 0.05 * noise(x * 0.16, y * 0.16, k), 1 / px, deep=0.55)
    a = col * (th * lit * (1 - 0.34 * np.exp(-(q.seam / 0.42) ** 2)))[..., None]
    sewn = stitches(q.seam, q.along, 2.5, 3.4, 2.0, 0.55, px * 1.5, 0.5) * (q.side > 0)
    a = mix(a, lin("#FFFFFF" if not night else "#C9B58C") * 0.86, (sewn * 0.8)[..., None])
    if night:                                                     # a lamp stands below
        a = a * (0.80 + 0.55 * step(-40, 44, y))[..., None] * lin("#FFEBD0")
    return a


def cloth(col, seed, night=False):
    n = PLATE
    x, y = grid(n, n, 108)
    return lin(col) * (weave(x * 1.0 + y * 0.04, y - x * 0.04, 1.9, seed, 1.4) * (1 + 0.05 * noise(x * 0.1, y * 0.1, seed)))[..., None]


def tile(col, seed):
    u = 512 / 3 / 104
    return seamless(lambda x, y: lin(col) * (weave(x / 3, y / 3, u, seed, 0.75) * (1 + 0.02 * noise(x * 0.012, y * 0.012, seed)))[..., None], 512)


ENDS = ["#E9DDBF", "#7E9FBE", "#E9DDBF", "#E59A8C"]


def border(night):
    s, mid, corner, wide = 40, 52, 28, 7.5
    x, y, d, side, along, px = band(s, mid, corner)
    plain = lin(ENDS[0])
    col = np.tile(plain, x.shape + (1,))
    seam, run = np.minimum(np.abs(d + wide), 9.0), np.where(side < 4, np.arctan2(y, x) * 30, along)
    # Only two corners were mended with another color. Everything else is the hem of one cloth. The seams stay clear of the
    # places where the picture is cut, or their shadow would come back at every repeat.
    cut = mid / 2 + 2.5
    there = (side == 1) | (side == 3)
    bright = there & (np.abs(x) > cut) & (np.abs(y) > cut)
    for i in (1, 3):
        col[bright & (side == i)] = lin(ENDS[i])
    ends = np.where(there, np.minimum(np.abs(np.abs(x) - cut), np.abs(np.abs(y) - cut)), 9.0)
    seam = np.minimum(seam, ends)
    if night:
        col = np.where(bright[..., None], col * 0.42, lin("#2B3350"))
    puff = 1.0 * (1 - np.exp(-seam / 2.2)) * (d > -wide) + 0.9 * np.clip(-d / 1.6, 0, 1)
    lit = relief(puff, 1 / px, deep=0.5)
    a = col * (weave(x, y, mid / 35, 7, 0.0) * lit * (1 - 0.34 * np.exp(-(seam / 0.42) ** 2)))[..., None]
    sewn = stitches(np.abs(d + wide), run, 0.0, 3.25, 1.9, 0.6, px * 1.5, 1.4)
    a = mix(a, lin("#FFFFFF" if not night else "#C9B58C") * 0.8, (sewn * 0.75)[..., None])
    inner = cover(-(d + wide + 0.5), px * 1.5)
    shade = 0.28 * np.exp(-np.clip(-(d + wide), 0, 20) / 1.6) * (d < -wide)    # the band lies on the card
    solid = np.maximum(cover(d, px * 1.5) * np.maximum(inner, sewn * 0.75), shade)
    a = np.where(((d < -wide - 0.5) & (sewn < 0.05))[..., None], 0, a)
    keep(a, solid, HERE / ("night" if night else "day") / "border.webp", ((2 * s + mid) * CARD,) * 2)


def main():
    for night in (False, True):
        to = HERE / ("night" if night else "day")
        for k in range(6):
            a = plate(k, night)
            keep(a, np.ones(a.shape[:2]), to / f"plate-{k}.webp", (PLATE, PLATE), 90)
        s = cloth("#F3E6C8" if night else "#22345F", 5)
        keep(s, np.ones(s.shape[:2]), to / "sign.webp", (288, 288), 88)
        t = tile("#1C2238" if night else "#F5EDD8", 4)
        keep(t, np.ones(t.shape[:2]), to / "tile.webp", None, 86)
        border(night)


main()
