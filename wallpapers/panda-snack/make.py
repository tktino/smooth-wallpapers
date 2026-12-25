"""Writes live.json: A panda sits in the bamboo and munches. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.65)
q = random.Random(7)
def cane(x, w, c, dark, light, d, p, seed):
    f = random.Random(seed)
    t = "".join(rect(x - w / 2, y, w, 66) for y in range(-520, 400, 70))
    k = "".join(poly(rounded(x - w / 2 - 1.5, y + 65, w + 3, 6, 3)) for y in range(-520, 400, 70))
    s = "".join(rect(x + w * 0.18, y, w * 0.32, 66) for y in range(-520, 400, 70))
    lv = "".join(leaf(x + side * w * 0.4, y + 66, f.uniform(34, 50), f.uniform(5, 7), (0.25 if side > 0 else math.pi - 0.25) + side * a) for y in range(-450, 330, 140) for side in (f.choice([-1, 1]),) for a in (-0.5, 0.1, 0.6))
    m = [move("turn", 6, -0.5, 0.5, -0.5, phase=p)]
    return art(A, (0, 0), d, [(t, c), (s, dark), (k, light), (lv, dark)], m)
B, C = "#2A2838", "#FFFDF6"
munch = [move("turn", 12, -2.5, 2.5, -2.5), move("y", 1.5, 0, 1.6, 0)]
snack = [move("turn", 3, -3, 3, -3)]
layers = [path(oval(0, -30, 164), "#EAF5C4", 0.05, A), *cane(-150, 13, "#A9D48A", "#8FC272", "#C9E8A8", 0.1, 0, 1), *cane(-96, 10, "#B9DE9A", "#9FCC80", "#D3EEB8", 0.08, 0.3, 2), *cane(104, 11, "#B9DE9A", "#9FCC80", "#D3EEB8", 0.08, 0.6, 3), *cane(154, 14, "#A9D48A", "#8FC272", "#C9E8A8", 0.1, 0.4, 4), path(hills(520, [14, 26, 12, 30]), "#7FB85F", 0.2, (0.2, 0.80), tile=520), path(hills(440, [10, 24, 14, 22]), "#5F9F4F", 0.8, (0.5, 0.88), tile=440), path("".join(poly([(x, 0), (x + 4, -h), (x + 8, 0)]) for x, h in ((20, 22), (30, 30), (40, 20), (150, 26), (160, 18), (290, 24), (300, 32), (310, 20), (420, 24))), "#5F9F4F", 0.8, (0, 0.876), tile=440),
          path(oval(0, 122, 112, 14), "#4F8A42", 0.3, A, alpha=0.7), *art(A, (0, 0), 0.4, [(oval(0, 62, 80, 66), C), (curve([(-64, 8), (-40, -14), (0, -20), (40, -14), (64, 8), (74, 34), (40, 18), (0, 12), (-40, 18), (-74, 34)], True), B), (oval(-52, 108, 32, 23) + oval(52, 108, 32, 23), B), (oval(-56, 110, 17, 12.5) + oval(56, 110, 17, 12.5), "#8A7F92"), ("".join(oval(s * 56 + a, 94, 4.6) for s in (-1, 1) for a in (-13, 0, 13)), "#8A7F92")]),
          *art(A, (0, -46), 0.5, [(oval(-58, -48, 24) + oval(58, -48, 24), B), (oval(-58, -46, 13) + oval(58, -46, 13), "#5A5468"), (oval(0, 0, 78, 64), C), (curve([(-52, 8), (-48, -16), (-32, -22), (-18, -8), (-22, 12), (-38, 20)], True) + curve([(52, 8), (48, -16), (32, -22), (18, -8), (22, 12), (38, 20)], True), B), (oval(-32, 0, 8.4) + oval(32, 0, 8.4), "#5F4A44"), (oval(-32, 0, 6) + oval(32, 0, 6), "#14121C"), (oval(-29.6, -3, 2.6) + oval(34.4, -3, 2.6), "#FFFFFF"), (oval(-50, 28, 12, 7) + oval(50, 28, 12, 7), "#FFC4C4"), (curve([(-9, 16), (0, 13), (9, 16), (0, 25)], True), B), (ribbon([(-12, 31, 1), (-6, 34, 1.6), (0, 29, 1.6), (6, 34, 1.6), (12, 31, 1)]) + rect(-0.9, 23, 1.8, 7), B)], munch),
          *art(A, (30, 30), 0.6, [(poly([(-58, -34), (-54, -40), (52, 8), (48, 15)]), "#7FB84F"), (poly([(-55.5, -36.7), (-54, -40), (52, 8), (50.6, 10.6)]), "#A8D96F"), ("".join(poly([(x - 1.6, x * 0.452 - 14.6), (x + 1.8, x * 0.452 - 13), (x - 1.8, x * 0.452 - 5), (x - 5, x * 0.452 - 6.4)]) for x in (-34, -6, 26)), "#5F9A3F"), (leaf(50, 11, 40, 7, -0.5) + leaf(50, 11, 44, 7, 0.2) + leaf(50, 11, 36, 6, 0.9), "#5F9A3F")], snack), path(curve([(-70, 6), (-46, 10), (-14, 30), (-2, 36), (-4, 54), (-24, 56), (-58, 44)], True), B, 0.65, A, moves=snack), path(curve([(70, 6), (76, 30), (66, 54), (46, 56), (40, 44), (50, 32)], True), B, 0.65, A, moves=snack)]
write(__file__, layers, ["#BFE3C0", "#D3EDC0", "#E8F5C8"], [0, 0.4, 0.8], L, still=1, calm=("#BFE3C0", 0.29, 0.13, 0.96))
