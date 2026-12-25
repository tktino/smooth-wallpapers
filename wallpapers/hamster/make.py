"""Writes live.json: a hamster in its wheel. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.60)
W, R = (0, -40), 128
run = [["......pp..pp....", ".....aaaaaaaa...", "...aaaaaaaakka..", "..aaaaaaaaakkap.", ".aaaaaaaaaaaaaa.", ".aawwwwwaaawww..", "..wwwwwwwwwww...", "%s"][:7] + [f] for f in ("..pp.......pp...", "...pp....pp.....", ".....pppp.......", "..pp......pp....")]
run = [["......pp..pp....", ".....aaaaaaaa...", "...aaaaaaakkaa..", "..aaaaaaaakwaap.", ".aaaaaaaaaaaaaa.", ".aawwwwwaacccw..", "..wwwwwwwwwww...", f] for f in ("..pp.......pp...", "...pp....pp.....", ".....pppp.......", "...pp...pp......")]
HAM = {"a": "#E8A45E", "w": "#FFF3DF", "k": "#3A2430", "p": "#F2A6A8", "c": "#FFC9B8"}
spokes = "".join(poly([(0, 0), (R * math.cos(i * math.pi / 4), R * math.sin(i * math.pi / 4))], False) for i in range(8))
rungs = "".join(rect(-9, -R - 3, 18, 7) if i == 0 else poly([(x * math.cos(i * math.pi / 12) - y * math.sin(i * math.pi / 12), x * math.sin(i * math.pi / 12) + y * math.cos(i * math.pi / 12)) for x, y in ((-7, -R - 3), (7, -R - 3), (7, -R + 3), (-7, -R + 3))]) for i in range(24))
spin = [move("turn", 3, 0, 360, ease="line")]
q = random.Random(4)
shave = lambda n_, w, y0, y1, s: "".join(poly([(x, y), (x + 9 * math.cos(a), y + 5 * math.sin(a)), (x + 14 * math.cos(a), y + 5 * math.sin(a) + 3), (x + 4, y + 4)]) for x, y, a in [(q.uniform(0, w), q.uniform(y0, y1), q.uniform(0, 6.28)) for _ in range(n_)])
seed = ["..x..", ".xwx.", ".xwx.", "xwxwx", "xwxwx", ".xxx."]
layers = [
    path("".join(oval(x, y, 9) for x, y in ((20, 20), (65, 65), (110, 20), (155, 65))), "#F7C9B0", 0.02, (0, 0), tile=180), path("".join(oval(x + 0, y + k * 90, 9) for k in range(1, 11) for x, y in ((20, 20), (65, 65), (110, 20), (155, 65))), "#F7C9B0", 0.02, (0, 0), tile=180),
    path(rect(-2000, 128, 4000, 1200), "#C98A5E", 0.1, A), path(rect(-2000, 128, 4000, 8), "#E0A878", 0.1, A),
    path(poly([(-70, 128), (-8, -44), (8, -44), (70, 128), (52, 128), (0, -14), (-52, 128)]), "#3F7F8F", 0.2, A),
    path(oval(0, 0, R + 10), "#FFF8EC", 0.25, A, W, alpha=0.35), path(poly(around(0, 0, R + 6)), None, 0.3, A, W, stroke="#4FA8B8", width=9), path(poly(around(0, 0, R - 5)), None, 0.3, A, W, stroke="#7FD0D8", width=3),
    path(spokes, None, 0.3, A, W, stroke="#7FD0D8", width=4, alpha=0.75, moves=spin), path(rungs, "#2F6F80", 0.31, A, W, moves=spin),
    *frames(run, HAM, 7, 0.5, 0.5, A, (4, 84), (0.5, 1), [move("y", 0.5, 0, -5, 0), move("x", 6, -8, 8, -8)]),
    path(oval(0, 0, 13), "#FFD24B", 0.55, A, W), path(oval(0, 0, 6), "#B8702A", 0.55, A, W),
    path(poly([(-124, 118), (124, 118), (136, 134), (-136, 134)]), "#2F6F80", 0.55, A),
    path(shave(70, 420, 150, 330, 1), "#F2CF9A", 0.6, A, tile=420), path(shave(60, 420, 145, 400, 1), "#E8B878", 0.6, A, tile=420),
    path(curve([(-46, 0), (-40, 34), (0, 42), (40, 34), (46, 0)]) + "Z", "#F2545B", 0.7, A, (-108, 196)), path(oval(0, 0, 46, 9), "#B8353F", 0.7, A, (-108, 196)), path("".join(oval(x, y, 6, 4) for x, y in ((-24, -2), (-10, -6), (4, -3), (18, -6), (28, -1), (-2, -10))), "#F7D27A", 0.7, A, (-108, 196)),
    *[pixels(seed, {"x": "#4A3440", "w": "#FFF3DF"}, 3, 0.7, A, (x, y), moves=[move("turn", 12, t, t)]) for x, y, t in ((70, 214, 70), (112, 236, -40), (34, 246, 20))],
    *[path(rect(-1.6, -8, 3.2, 16), "#FFFFFF", 0.4, A, (W[0] + (R + 26) * math.cos(a), W[1] + (R + 26) * math.sin(a)), alpha=0.8, moves=[move("turn", 12, math.degrees(a), math.degrees(a)), move("alpha", 1.5, 0, 1, 0, phase=i / 5)]) for i, a in enumerate((-2.7, -2.3, -0.9, -0.5, 0.1))]]
write(__file__, layers, ["#FFE3CC", "#FFD6BA", "#F9C4A6"], [0, 0.5, 1], L, fps=24, still=1)
