"""Writes live.json: three soft colors that pass through each other. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 48
A = (0.5, 0.5)
wave = lambda w, h, p, deep: "M0 0" + "".join(f"C{n(w * (i + 0.36) / 2)} {n(-h if i % 2 == 0 else h)} {n(w * (i + 0.64) / 2)} {n(-h if i % 2 == 0 else h)} {n(w * (i + 1) / 2)} 0" for i in range(2)) + f"L{w} {deep}L0 {deep}Z"
BANDS = [(0.22, 520, 52, "#F7B79A", 1), (0.34, 640, 66, "#EE9A9A", -1), (0.46, 560, 58, "#D07F9F", 1), (0.58, 700, 70, "#A56BA3", -1), (0.70, 600, 60, "#75589C", 1), (0.82, 660, 64, "#4A4585", -1), (0.93, 540, 50, "#2C3265", 1)]
layers = [path(oval(0, 0, 46), "#FFF6E2", 0.02, (0.5, 0.16), moves=[move("y", 48, 0, 34, 0)])]
for i, (y, w, h, c, way) in enumerate(BANDS):
    m = [move("x", 48, 0, way * w, ease="line"), move("y", (24, 16, 48)[i % 3], -10, 12, -10, phase=i * 0.21)]
    layers += [path(wave(w, h, 0, 900), c, 0.1 + i * 0.12, (0, y), (i * 90 % 360, 0), tile=w, moves=m)]
layers.append(path(poly([(-9, 0), (9, 0), (6, 5), (-6, 5)]) + poly([(0, -20), (0, -2), (11, -2)]) + poly([(-1.5, -16), (-1.5, -2), (-9, -2)]), "#FFF6E2", 0.45, (0.5, 0.46), moves=[move("x", 48, -450, 450, ease="line"), move("y", 48, 10, -22, 14, -20, 10), move("turn", 6, -4, 4, -4)]))
write(__file__, layers, ["#FFE3C4", "#FCD0B0"], [0, 0.5], L, still=20)
