"""The dot matrix of a reading screen: a fixed grid of dots, each ink or paper. Gray is only how many of them are ink."""
import numpy as np


def bayer(n=8):
    m = np.zeros((1, 1))
    while len(m) < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + .5) / m.size


def dithered(tone):
    """tone: 0 paper to 1 ink, one value to a dot. The answer is 0 or 1 to a dot."""
    b = bayer()
    h, w = tone.shape
    return (tone > np.tile(b, (h // 8 + 1, w // 8 + 1))[:h, :w]).astype(np.float32)


def dots(on, cell, w, h):
    """The dots drawn: how much ink each pixel of a w x h picture has. Each dot fills its cell but for a fine gap with soft corners."""
    y, x = (np.arange(h) + .5) / cell, (np.arange(w) + .5) / cell
    fy, fx = np.abs(y % 1 - .5)[:, None] * cell, np.abs(x % 1 - .5)[None, :] * cell          # pixels from the middle of the cell
    half, r = cell * .46, cell * .22
    d = np.hypot(np.maximum(fx - (half - r), 0), np.maximum(fy - (half - r), 0)) - r
    cover = np.clip(.5 - d, 0, 1)
    return cover * on[np.minimum(y.astype(int), on.shape[0] - 1)[:, None], np.minimum(x.astype(int), on.shape[1] - 1)[None, :]]
