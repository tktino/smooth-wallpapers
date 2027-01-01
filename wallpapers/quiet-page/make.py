#!/usr/bin/env python3
"""A page of a reading screen: one mountain on a grid of dots, as a reading screen draws: gray is only how many dots are ink. By day dark dots on warm paper, by night pale dots on a black page.
Drawn from shapes and noise, nothing else.
  python3 make.py                      writes the four pictures and what stands in front
  python3 make.py quick <folder> [wide]   only looks"""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import both
from eink import dithered, dots

F = np.float32
PEAK = {"tall": .27, "wide": .30}


def lin(v):
    return np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


CELL = 3                                                         # pixels to a dot: 180 dots across a phone


def paint(name, i, over):
    W, H = {"tall": (1082, 2342), "wide": (2200, 1400)}[name]
    W, H = round(W * over), round(H * over)
    w, h = -(-W // CELL), -(-H // CELL)                          # the picture is worked out dot by dot
    yy, xx = np.mgrid[0:h, 0:w]
    y, x = (yy + .5) * CELL / H, (xx + .5 - w / 2) * CELL / H
    top, night, one = PEAK[name], i == 3, 6 / H
    rng = np.random.default_rng(4)

    def wave(seed, length, t):                                   # smooth noise along a line
        r = np.random.default_rng(seed)
        return sum(np.sin(t / (length / k) * 6.283 + r.uniform(0, 6.283)) / k for k in (1, 2.3, 5.1, 11)) / 1.7

    def ridge(summit, cx, left, right, seed, rough):
        d = x - cx
        return summit + np.where(d < 0, -d * left, d * right) + wave(seed, .19, x) * rough * np.clip(np.abs(d) * 9, 0, 1)

    far = np.minimum(ridge(.405, -.20, .34, .30, 2, .016), ridge(.425, .30, .42, .25, 5, .018))
    peak = ridge(top, .045, .78, .70, 7, .012)
    water = .545 if name == "tall" else .72
    if name == "wide":
        far, peak = far + .09, ridge(top + .065, .03, .52, .47, 7, .012)              # on a wide screen the mountain stays under the clock
    # ---- the tones: 0 paper, 1 ink
    if not night:
        sky = .285 if name == "tall" else .35
        tone = np.where(y < sky, 1.0, np.clip((sky + .235 - y) / .235, 0, 1) ** 1.5)
    else:
        tone = .16 * np.clip((y - .30) / .22, 0, 1) * (y < water)
        for _ in range(90):
            sx, sy = rng.uniform(x.min(), x.max()), rng.uniform(.01, .40)
            tone = np.where(np.hypot(x - sx, y - sy) < one * .6, 1.0, tone)
    mx, my, mr = (.185, .318, .034) if name == "tall" else (.36, .43, .045)
    d = np.hypot(x - mx, y - my) - mr
    if not night:                                                # the sun: bare paper with a ring
        tone = np.where(d < one * 1.5, 0.0, tone)
        tone = np.where(np.abs(d) < one * .7, 1.0, tone)
    else:                                                        # the moon: full, with its seas in fewer dots
        face = .96 - .50 * np.clip((wave(21, .03, x * 1.3 + y) + wave(22, .022, y * 1.7 - x) - .2), 0, 1)
        face = np.where(np.hypot(x - mx - .016, y - my + .009) < mr * .98, face * .12, face)
        tone = np.where(d < 0, face, tone)

    def layer(tone, line, fill, crest):
        tone = np.where(y >= line, fill, tone)
        return np.where((y >= line - crest) & (y < line + one * .8), 1.0, tone)       # one clear outline

    tone = layer(tone, far, (.34 - .22 * np.clip((y - far) / .12, 0, 1)) * (.6 if night else 1), one * .2)
    spine = .045 + .10 * np.clip(y - top, 0, 1) + .022 * wave(13, .13, y)
    lee = x > spine
    down = np.clip((y - top) / (water - top), 0, 1)
    gully = .5 + .5 * np.sin((x - (y - top) * np.where(lee, .62, -.62)) * 210 + 3 * wave(15, .05, x + y * .3))   # ribs that run down the flanks
    face = np.where(lee, .70 + .22 * gully, .10 + .26 * gully ** 3) * (1 - .45 * down)
    if night:
        face = face * np.where(lee, .42, .16)
    else:
        snow = top + .055 + .022 * np.abs(wave(19, .05, x))
        face = np.where(y < snow, np.where(lee, face * .9, 0.0), face)
    tone = layer(tone, peak, face, one * .6)
    shore = water + .004 * wave(23, .4, x)
    below = y - shore
    mirror = water + (water - peak) * .55
    row = ((yy // 2) % 2 == 0)
    dash = .80 * np.clip(1 - below / .14, 0, 1) * (y < mirror) * row * (np.sin((x + .006 * wave(25, .02, y)) * 190 + yy * 1.05) > -.4)
    for k in range(22):
        ly = water + .014 + .21 * (k / 22) ** 1.5 + rng.uniform(-.004, .004)
        lx, ln = rng.uniform(x.min(), x.max()), rng.uniform(.012, .05)
        dash = np.where((np.abs(y - ly) < one / 2) & (np.abs(x - lx) < ln), .62 * (1 - k / 34), dash)
    tone = layer(tone, shore, dash * (.6 if night else 1), one * .2)
    # ---- the screen itself
    paper, black = (np.array([14, 14, 15]), np.array([200, 200, 194])) if night else (np.array([233, 231, 223]), np.array([22, 22, 23]))
    ink = dots(dithered(np.clip(tone, 0, 1)), CELL, W, H)
    if not night:                                                # where every dot is ink the screen is one black: nothing flickers behind the clock
        ink = np.where(((np.arange(H) + .5) / H < (.285 if name == "tall" else .35))[:, None], 1.0, ink)
    grain = np.random.default_rng(1).normal(0, 1.0 if night else 1.8, (H, W)) * (1 - ink)
    c = (paper + (black - paper) * ink[..., None] + grain[..., None]) / 255
    big = lambda a: a[(np.arange(H) // CELL)[:, None], (np.arange(W) // CELL)[None, :]]
    front = big((y >= peak - one * .6).astype(F))
    depth = np.maximum(.25 + .2 * big((y >= far).astype(F)), .65 * front)
    return lin(np.clip(c, 0, 1)).astype(F), front.astype(F), depth.astype(F)


if __name__ == "__main__":
    both(__file__, {"name": "Quiet Page", "category": "made-by-hand", "about": "A mountain drawn dot by dot, as a reading screen would: dark on paper by day, pale on black at night.", "added": "2027-01-01",
                    "tags": ["e-paper", "paper", "ink", "black and white", "dot matrix", "mountain", "calm", "minimal", "day and night"]}, paint, PEAK, over=1.0, jobs=2, quality=92)
