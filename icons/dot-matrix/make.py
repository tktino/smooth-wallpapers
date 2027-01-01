#!/usr/bin/env python3
"""Every sign of Broken Line, set on a grid of 36 dots as a reading screen would show it: ink dots by day, paper dots by night."""
import pathlib
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent

N, SIZE = 36, 432
CELL = SIZE // N
DARK, LIGHT, GRAY = (26, 26, 27), (232, 232, 226), (128, 128, 125)
for night, ink, rim in ((False, DARK, LIGHT), (True, LIGHT, DARK)):       # the rim is the page: unseen there, and it keeps the sign readable anywhere else
    out = HERE / ("night" if night else "")
    out.mkdir(exist_ok=True)
    for f in sorted((HERE.parent / "broken-line").glob("*.webp")):
        on = np.asarray(Image.open(f).convert("RGBA").getchannel("A").resize((N, N), Image.BOX), float) / 255 > .34
        q = np.pad(on, 1)
        around = np.any([np.roll(q, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)[1:-1, 1:-1] & ~on      # corners too, so nothing leaks
        small = np.zeros((N, N, 4), np.uint8)
        side = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~on
        small[on], small[around], small[side] = (*ink, 255), (*GRAY, 255), (*rim, 255)     # the corners of the rim are a gray in between
        Image.fromarray(small.repeat(CELL, 0).repeat(CELL, 1), "RGBA").save(out / f.name, "WEBP", lossless=True, method=6)
