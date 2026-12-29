"""Slow Gloss: Quiet Weave with a gloss that runs over the lower half once, from left to right, and then rests for a long time. Writes live.json and live-night.json; then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from dots import NET, live, move, sprite

N, LOOP, WIDE, STRIP = 40, 24, 24, 20              # a band in dots, seconds, strips of gloss and how wide each is


def cloth(rows, cols):
    """How deep the shade lies at each dot, counted from the middle of the screen."""
    y, x = np.meshgrid(rows, cols, indexing="ij"); over = (x // N + y // N) % 2 == 0; u, v = np.where(over, y % N, x % N) / N, np.where(over, x % N, y % N) / N
    k = np.where(u > .55, (u - .55) / .45 * .85, 0); k = np.maximum(k, np.maximum(.14 - np.minimum(v, 1 - v), 0) / .14 * .6)
    return k, u, y, x


def draw(night):
    a, b, c = (0x000074, 0x00005E, 0x1A1A96) if night else (0x007C7C, 0x006C6C, 0x1A9290); out = []
    for top in (-256, 0):                          # the shade: nearly none where the clock stands, whole below the middle
        k, u, y, x = cloth(np.arange(top, top + 256), np.arange(2 * N)); k = k * (np.clip((y + 90) / 129, 0, 1) * .94 + .06); out.append(sprite(np.where(k > NET[y % 4, x % 4] + .02, b, -1), (.5, .5), (0, 0), (0, top), tile=True))
    for i in range(WIDE):                          # the gloss: strips that stand still and light up one after the other
        left = (i - WIDE // 2) * STRIP; k, u, y, x = cloth(np.arange(4, 230), np.arange(left, left + STRIP)); g = np.clip(1 - np.abs(u - .28) / .24, 0, 1) * .62 * np.clip((y - 4) / 30, 0, 1)
        t = (3 + i * .24) / LOOP; w = 1.1 / LOOP; out.append(sprite(np.where((g > NET[y % 4, x % 4] + .02) & (k < .1), c, -1), (.5, .5), (0, 0), (left, 4), moves=[move("alpha", LOOP, [(0, 0), (.5 - w, 0), (.5, 1), (.5 + w, 0), (1, 0)], .5 - t)]))
    return out, "#%06X" % a


if __name__ == "__main__":
    d = pathlib.Path(__file__).parent
    for night in (0, 1): live(d, "live-night.json" if night else "live.json", *draw(night), LOOP, still=5.88)
