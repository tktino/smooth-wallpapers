"""Kogin stitching from Tsugaru, for the wallpaper and the theme White Thread.
White cotton runs along the weft over an odd number of warp threads. From row to row a stitch grows or shrinks by one thread
on each side, and that is what makes the diamonds. No stitch is longer than SEVEN threads, or it would catch on things."""
import numpy as np
from craft import *

LONGEST = 7


def diamonds(w, h, wide, tall, bands, dx=0, dy=0, small=None):
    """Nested diamonds that touch, wide by tall threads. bands: (from, to) of the distance to the edge that are stitched.
    small: the size of the little diamonds that fill the middle."""
    i, j = np.meshgrid(np.arange(w) - dx, np.arange(h) - dy)
    u = np.abs(np.mod(i + wide // 2, wide) - wide // 2)
    v = np.abs(np.mod(j + tall // 2, tall) - tall // 2)
    e = wide // 2 - u - np.round(v * wide / tall)                 # how many threads to the edge, the same along a row's stitch
    e = np.where(e < 0, -e, e)
    on = np.zeros((h, w), bool)
    for a, b in bands:
        on |= (e >= a) & (e <= b)
    if small:
        deep = max(b for _, b in bands) + 2
        s = small
        p, q = np.mod(i, 2 * s), np.mod(j, 2 * s)
        near = lambda a, b: np.abs(np.mod(p - a + s, 2 * s) - s) + np.abs(np.mod(q - b + s, 2 * s) - s)
        on |= (e >= deep) & (np.minimum(near(0, 0), near(s, s)) <= s // 2 - 1)
    return on


def runs(on):
    """For every thread: how far to the left and the right end of its stitch. Too long ones are caught down in between."""
    on = on.copy()
    h, w = on.shape
    left, right = np.zeros(on.shape, np.int32), np.zeros(on.shape, np.int32)
    for j in range(h):
        i = 0
        while i < w:
            if not on[j, i]:
                i += 1
                continue
            k = i
            while k < w and on[j, k]:
                k += 1
            n = k - i
            if n > LONGEST:                                       # split with one thread left free, moved from row to row
                step = LONGEST + 1
                for c in range(i + (n % step + (j % 2) * (step // 2)) // 2, k, step):
                    on[j, c] = False
            i = k
    for i in range(w):
        left[:, i] = np.where(on[:, i], (left[:, i - 1] + 1 if i else 1), 0)
    for i in range(w - 1, -1, -1):
        right[:, i] = np.where(on[:, i], (right[:, i + 1] + 1 if i < w - 1 else 1), 0)
    return on, left, right


def sew(x, y, on, cw, ch, x0, y0, px, loose=0.10, seed=0):
    """Thread on cloth: how much of a sample it covers, its height and its own fine lines. cw, ch: one warp and one weft thread."""
    on, left, right = runs(on)
    h, w = on.shape
    wob = loose * ch * noise(x * 0.35, y * 0.35, seed)
    gx, gy = (x - x0) / cw, (y - y0 + wob) / ch
    i, j = np.floor(gx).astype(int), np.floor(gy).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < w) & (j < h)
    i_, j_ = np.clip(i, 0, w - 1), np.clip(j, 0, h - 1)
    is_ = on[j_, i_] & ok
    fx = gx - np.floor(gx)
    a = (left[j_, i_] - 1 + fx) * cw                              # from the left end, and to the right one
    b = (right[j_, i_] - fx) * cw
    v = (gy - np.floor(gy) - 0.5) * 2
    end = np.clip(np.minimum(a, b) / (0.75 * cw), 0, 1)
    half = 0.60 + 0.40 * np.sqrt(end)
    r = np.abs(v) / half
    body = np.where(is_, np.sqrt(np.clip(1 - r * r, 0, 1)), 0) * (0.35 + 0.65 * np.sqrt(end))
    cov = np.where(is_, np.clip((1.06 - r) * ch / 2 / px + 0.5, 0, 1), 0)
    ply = 0.5 + 0.5 * np.sin(6.283 * (a / (cw * 0.62) + v * 0.55))   # it was spun from finer ones
    one = noise(j_ * 5.3 + 0.5, (i_ - left[j_, i_]) * 0.71 + 0.5, seed + 3)   # no two stitches pulled quite alike
    return cov.astype(F), (body * (1 + 0.12 * one)).astype(F), ply.astype(F)
