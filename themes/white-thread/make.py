"""Stitches the icons, widgets and the dock of White Thread. Needs numpy. Then run python3 tools/themes.py"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from kogin import sew

HERE = pathlib.Path(__file__).parent
CELL = 4 / 3                                                      # one thread of the border, in units


def hemp(x, y, dark, pale, seed, t=1.35):
    u = 0.5 + 0.5 * np.cos(6.2832 * (x / t + 0.05 * noise(x * 0.3, y * 0.05, seed)))
    v = 0.5 + 0.5 * np.cos(6.2832 * (y / t + 0.05 * noise(x * 0.05, y * 0.3, seed + 1)))
    k = np.where(np.mod(np.floor(x / t) + np.floor(y / t), 2) > 0, u ** 0.6 * (0.6 + 0.4 * v), v ** 0.6 * (0.6 + 0.4 * u))
    worn = 0.5 + 0.3 * fbm(x * 0.03, y * 0.03, 3, seed + 2) + 0.12 * noise(np.floor(x / t) * 3.7, y * 0.05, seed + 3)
    return mix(lin(dark), lin(pale), worn) * (0.74 + 0.40 * k)[..., None], k


def lay(cloth, k, cov, body, ply, px, night):
    """Cotton on hemp, with the light from above on the left."""
    lit = relief(k * 0.10 + body * 0.62, 1 / px, (-0.55, -0.75, 0.62), 0.62)
    cotton = mix(lin("#D5CBB6" if night else "#D9D3C6"), lin("#F8EBCF" if night else "#FCF9F0"), 0.35 + 0.65 * body) * (0.86 + 0.14 * ply)[..., None]
    a = cloth * (1 - 0.40 * blur(cov, 0.5 / px) * (1 - cov))[..., None]
    return mix(a, cotton, cov[..., None]) * np.clip(lit, 0.45, 1.35)[..., None]


def plate(k, night):
    n = PLATE * 2
    x, y = grid(n, n, 108)
    px = 108 / n
    cw, ch = 1.3, 1.0
    w, h = 83, 108
    i, j = np.meshgrid(np.arange(w) - w // 2, np.arange(h) - h // 2)
    X, Y = i * cw, j * ch                                         # where a thread is, in units: 36 is the edge that one sees
    foot = lambda j0, turn: _row(i, (j - j0) * turn)

    def _row(i, j):
        """A row of diamonds, with a line on the side of the middle."""
        u = np.abs(np.mod(i + 7, 14) - 7)
        e = 6 - u - np.abs(j - 7)
        return ((e >= 0) & (e <= 1)) | (e >= 4) | ((j == -1) & (np.mod(i, 4) != 2))
    if k == 0:
        on = foot(23, 1) & (j > 21)
    elif k == 1:
        e = np.abs(i) + np.abs(j)                                 # one large diamond, and one sees its corners
        on = (e >= 41) & (np.mod(e - 41, 6) < 3)
    elif k == 2:
        u = np.abs(np.mod(j + 7, 14) - 7)                         # the same row, turned to the side
        e = 6 - u - np.abs(i + 23)
        on = (((e >= 0) & (e <= 1)) | (e >= 4)) & (i < -16)
    elif k == 3:
        on = foot(-23, -1) & (j < -21)
    elif k == 4:
        z = np.abs(np.mod(i + 10, 20) - 10)                       # steps, as on a hillside
        e = j - 23 - z * 0.7
        on = (e >= 0) & (np.mod(np.floor(e), 5) < 3)
    else:
        u = np.abs(np.mod(j + 7, 14) - 7)
        e = 6 - u - np.abs(i - 23)
        on = (((e >= 0) & (e <= 1)) | (e >= 4)) & (i > 16)
    cov, body, ply = sew(x, y, on, cw, ch, -w * cw / 2, -h * ch / 2, px, 0.05, k)
    dark, pale = [("#34568F", "#5277B0"), ("#2A4880", "#456AA6"), ("#3A6092", "#567DB0"), ("#304F8C", "#4C70AE"), ("#2F5A8A", "#4C78A8"), ("#2B437E", "#465FA2")][k]
    if night:
        dark, pale = ("#223866", "#3A5488") if k % 2 else ("#27406E", "#3E5A8C")
    c, q = hemp(x, y, dark, pale, 20 + k)
    a = lay(c, q, cov, body, ply, px, night)
    if night:
        a = a * (0.72 + 0.45 * step(-44, 44, y))[..., None] * lin("#FFE6C4")
    return a


def thread(night):
    """Rows of cotton for the signs: 90 of them in 108 units, as many as the grid in theme.json."""
    n = 720
    x, y = np.meshgrid((np.arange(n) + 0.5) / n * 108, (np.arange(n) + 0.5) / n * 108)
    r = y / 1.2
    v = (r - np.floor(r) - 0.5) * 2
    row = np.floor(r)
    body = np.sqrt(np.clip(1 - (v * 0.94) ** 2, 0, 1))
    ply = 0.5 + 0.5 * np.sin(6.283 * (x / 0.95 + v * 0.55 + row * 0.37))
    lit = 1 - 0.20 * v * np.abs(v)
    return mix(lin("#CFC3AA" if night else "#D2CCBE"), lin("#FFF2D6" if night else "#FFFDF6"), body) * ((0.88 + 0.12 * ply) * lit * (1 + 0.05 * noise(row * 7.3, x * 0.08, 3)))[..., None]


def border(night):
    """A hem of indigo with one row of beans, the smallest diamond there is, all the way round."""
    cells, mid, corner, wide = 111, 64, 28, 7 * CELL + 0.5
    s = (cells * CELL - mid) / 2
    x, y, d, side, along, px = band(s, mid, corner)
    on = np.zeros((cells, cells), bool)
    half, c, R = cells / 2, 3, corner / CELL
    at = [(c + 8 * q, c) for q in range(2, 12)]
    arc = R - c - 0.5
    for q in (1, 2):                                              # two of them follow the round corner
        g = math.asin(1.5 / arc) + (math.pi / 2 - 2 * math.asin(1.5 / arc)) * q / 3
        at.append((R - 0.5 - arc * math.sin(g), R - 0.5 - arc * math.cos(g)))
    for i, j in at:
        i, j = round(i), round(j)
        for a, b in ((i, j), (cells - 1 - j, i), (cells - 1 - i, cells - 1 - j), (j, cells - 1 - i)):
            for r, l in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
                on[b + r, a - l:a + l + 1] = True
    cov, body, ply = sew(x, y, on, CELL, CELL, -cells * CELL / 2, -cells * CELL / 2, px, 0.0, 1)
    t = mid / 48
    u, v = 0.5 + 0.5 * np.cos(6.2832 * x / t), 0.5 + 0.5 * np.cos(6.2832 * y / t)
    k = np.where(np.mod(np.floor(x / t) + np.floor(y / t), 2) > 0, u ** 0.6, v ** 0.6)
    base = lin("#22386C" if night else "#2C4880") * (0.76 + 0.36 * k)[..., None]
    a = lay(base, k, cov, body, ply, px, night)
    e = -d
    roll = relief(1.1 * np.clip(e / 1.5, 0, 1) + 1.1 * np.clip((wide - e) / 1.5, 0, 1), 1 / px, deep=0.35)
    a = a * np.clip(roll, 0.5, 1.3)[..., None]
    inner = cover(e - wide, px * 1.5)
    shade = 0.30 * np.exp(-np.clip(e - wide, 0, 20) / 1.6)
    a = np.where((e > wide + 0.4)[..., None], 0, a)
    keep(a, cover(d, px * 1.5) * np.maximum(inner, np.where(e > wide, shade, 0)), HERE / ("night" if night else "day") / "border.webp", (round(cells * CELL * 3),) * 2)


def tile(night):
    col = "#16213F" if night else "#F3EDDF"
    return seamless(lambda x, y: lin(col) * (weave(x / 3, y / 3, 512 / 3 / 128, 4, 0.8) * (1 + 0.02 * noise(x * 0.012, y * 0.012, 4)))[..., None], 512)


if __name__ == "__main__":
    for night in (False, True):
        to = HERE / ("night" if night else "day")
        for k in range(6):
            a = plate(k, night)
            keep(a, np.ones(a.shape[:2]), to / f"plate-{k}.webp", (PLATE, PLATE), 90)
        for name, a, size in (("sign", thread(night), (432, 432)), ("tile", tile(night), None)):
            keep(a, np.ones(a.shape[:2]), to / f"{name}.webp", size, 88)
        border(night)
