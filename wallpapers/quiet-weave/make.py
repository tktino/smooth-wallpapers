"""Quiet Weave: broad bands woven over and under, in two shades of one color. Nearly plain where the clock stands. Needs numpy and Pillow; then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from dots import NET, out, rgb


def draw(W, H, night, n=40):
    yy, xx = np.mgrid[:H, :W]; a, b = map(rgb, ("#000074", "#00005E") if night else ("#007C7C", "#006C6C")); o = np.zeros((H, W, 3), np.uint8); o[:] = a
    x0 = (W % n) // 2; X, Y = xx + n - x0, yy; over = (X // n + Y // n) % 2 == 0; u = np.where(over, Y % n, X % n) / n; v = np.where(over, X % n, Y % n) / n
    k = np.zeros((H, W)); k[u > .55] = ((u - .55) / .45 * .85)[u > .55]; k = np.maximum(k, np.where(np.minimum(v, 1 - v) < .14, (.14 - np.minimum(v, 1 - v)) / .14 * .6, 0))
    there = np.clip((yy / H - .27) / .33, 0, 1) * .94 + .06                                     # nearly plain where the clock stands, whole from the middle down
    o[k * there > NET[yy % 4, xx % 4] + .02] = b
    return o


def depth(W, H): return np.full((H, W), .3)


if __name__ == "__main__": out(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent, draw, depth)
