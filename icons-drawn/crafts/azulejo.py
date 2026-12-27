"""Glazed tiles for Tile Street: a pattern of our own, in the way of the stencilled house fronts of Lisbon. Four tiles make one
picture, and the picture goes on in every direction."""
import numpy as np
from craft import *

WHITE, COBALT, OCHRE, SKY = "#EEF0EA", "#23479A", "#DDA335", "#8FB0DC"


def motif(x, y, soft, seed=0, rough=0.006):
    """x, y: -0.5 to 0.5 over four tiles. Gives how much of cobalt, ochre and pale blue lies on a place."""
    x = x + rough * noise(x * 40, y * 40, seed)                   # a brush over a stencil leaves no straight edge
    y = y + rough * noise(x * 40, y * 40, seed + 1)
    r, t = np.hypot(x, y), np.arctan2(y, x)
    near = np.abs(np.mod(t + np.pi / 8, np.pi / 4) - np.pi / 8)   # eight petals, four long and four short
    long = np.mod(np.round(t / (np.pi / 4)), 2) == 0
    reach = np.where(long, 0.345, 0.255)
    k = np.clip((r - 0.075) / (reach - 0.075), 0, 1)
    wide = np.where(long, 0.062, 0.045) * np.sin(np.pi * k ** 0.75) ** 0.8
    off = r * np.sin(near)
    petal = np.where((r > 0.075) & (r < reach), cover(off - wide, soft), 0)
    vein = np.where((r > 0.10) & (r < reach * 0.8), cover(off - 0.006, soft), 0)
    a, b = 0.5 - np.abs(x), 0.5 - np.abs(y)
    c = np.hypot(a, b)
    ring = cover(np.abs(c - 0.205) - 0.014, soft)
    disc = cover(c - 0.095, soft)
    eye = cover(c - 0.035, soft)
    bud = cover(np.abs(r - 0.043) - 0.013, soft)
    # Small leaves along the ring, and a dot between two rings
    m = np.minimum(a, b)
    drop = cover(np.hypot(m, np.maximum(a, b) - 0.30) - 0.022, soft)
    g = np.arctan2(b, a)
    leaf = cover(np.hypot((c - 0.258) / 1.6, 0.258 * (np.abs(np.mod(g + np.pi / 12, np.pi / 6) - np.pi / 12))) - 0.014, soft)
    leaf = np.where((g > 0.35) & (g < 1.22), leaf, 0)
    blue = np.maximum.reduce([petal * (1 - vein), ring, eye, bud, drop, leaf])
    return blue, disc * (1 - eye), cover(r - 0.022, soft) + np.where(c > 0.219, 0, cover(c - 0.19, soft)) * (1 - disc) * 0.9


def glaze(base, seedx, seedy, blue, gold, pale, x, y, colors=(COBALT, OCHRE, SKY)):
    """Paint sinks into the tin glaze: thinner here, thicker there."""
    thin = 0.86 + 0.14 * noise(x, y, 5) + 0.06 * noise(seedx * 3.1, seedy * 7.7, 6)
    a = mix(base, lin(colors[2]), (pale * 0.75 * thin)[..., None])
    a = mix(a, lin(colors[1]), (gold * np.clip(thin, 0, 1))[..., None])
    return mix(a, lin(colors[0]) * (1.25 - 0.25 * thin)[..., None], (blue * np.clip(thin + 0.04, 0, 1))[..., None])
