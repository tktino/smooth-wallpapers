#!/usr/bin/env python3
"""Cards, dock and plates of Quiet Page: bare screen with its grid of dots, and one line of dots at the edge."""
import pathlib
import numpy as np
from PIL import Image
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from eink import dots
CELL = 6
LOOKS = {"day": ("#F1EFE8", "#1A1A1B"), "night": ("#1A1A1C", "#C9C9C3")}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def paper(w, h, base, much):
    """Bare screen: every dot a shade lighter than the gaps between them."""
    y, x = np.mgrid[0:h, 0:w]
    gap = ((x % CELL == 0) | (y % CELL == 0)) * -much * 2.2
    return Image.fromarray(np.uint8(np.clip(rgb(base) + gap[..., None], 0, 255)))


def border(base, ink, corner, much, size=360):
    """A square in nine parts, dot by dot: stepped round corners, and inside them a ruled line of dots."""
    n = size // CELL
    def inside(inset, r):                                        # which dots lie in the rounded square
        y, x = np.mgrid[0:n, 0:n] * CELL + CELL / 2
        qx, qy = np.maximum(np.abs(x - size / 2) - (size / 2 - inset - r), 0), np.maximum(np.abs(y - size / 2) - (size / 2 - inset - r), 0)
        return np.hypot(qx, qy) <= r
    big = lambda a: np.kron(a, np.ones((CELL, CELL)))
    edge = inside(0, corner) & ~inside(CELL, corner - CELL)
    ink_ = dots(edge.astype(np.float32), CELL, size, size)[..., None]
    c = np.array(paper(size, size, base, much), float) * (1 - ink_) + rgb(ink) * ink_
    alpha = big(inside(0, corner)) * 255
    return Image.fromarray(np.uint8(np.dstack([c, alpha])), "RGBA")


for part, (base, ink) in LOOKS.items():
    d = HERE / part
    d.mkdir(exist_ok=True)
    much = 2.0 if part == "day" else 1.2
    paper(192, 192, base, much).save(d / "tile.webp", quality=92, method=6)
    border(base, ink, 30, much).save(d / "border.webp", lossless=True, method=6)
    border(base, ink, 60, much).save(d / "dock.webp", lossless=True, method=6)
    paper(432, 432, base, much).save(d / "plate-0.webp", quality=92, method=6)
