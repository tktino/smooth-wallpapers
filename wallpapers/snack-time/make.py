"""Writes live.json: an arcade game that never was: a frog, a long tongue and flying snacks. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, FLOOR = 16, (0.5, 0.45), 180
SNACK = [
    (["..xxxxxx..", ".xxsxxxgx.", "xxgx..xxxx", "xxx....xsx", "xsx....xxx", "xxxx..xgxx", ".xxsxxxxx.", "..bbbbbb.."], {"x": "#FF8FBF", "s": "#FFF3B0", "g": "#8FF0E0", "b": "#D99A5E"}),
    (["....r.....", "...www....", "..wwwpw...", ".wpwwwww..", "wwwwwpwww.", ".bcbcbcb..", ".bcbcbcb..", "..cbcbc..."], {"r": "#F2545B", "w": "#FFF6E6", "p": "#FFB3D0", "b": "#4FA8C8", "c": "#7FD0E8"}),
    (["..mmmm..", ".mmkmmm.", "mmmmmkmm", "mkmmmmmm", "yyyyyyyy", ".yoyoyo.", "..yoyo..", "...yo...", "....y..."], {"m": "#9BE8C0", "k": "#4A2C2A", "y": "#F2B96B", "o": "#D9924A"}),
    (["..tttttt..", ".tstttstt.", "tttsttttst", "llllllllll", "rrryrryrrr", "mmmmmmmmmm", ".tttttttt."], {"t": "#E8A04F", "s": "#FFF0C8", "l": "#7CD06A", "r": "#E8483F", "y": "#FFD66B", "m": "#7A4030"})]
GOAL = [(3, 1, 2.6), (0, 3, 6.2), (4, 2, 9.6), (1, 3, 12.8)]          # column, row, second
home = lambda c, r: ((c - 2) * 64 + (16 if r % 2 else -16), r * 44 - 112)
wave = lambda r: [move("x", 8, -18, 18, -18, phase=r * 0.13), move("y", 4, -6, 6, -6, phase=r * 0.21)]
def where(r, t):
    at = lambda m: (lambda p: (lambda i, f: m["keys"][i][1] + (m["keys"][i + 1][1] - m["keys"][i][1]) * f * f * (3 - 2 * f))(int(p * 2), p * 2 % 1))((t / m["every"] + m["phase"]) % 1)
    return at(wave(r)[0]), at(wave(r)[1])
layers = [{"kind": "scatter", "seed": 8, "count": 90, "cell": 2, "colors": ["#FFFFFF", "#FFE07A", "#FF9ADB"], "every": [2, 8], "glow": [0.05, 0.8], "between": [0, 0.7]}, *glow("#5E3FC8", 320, 0.05, 6, 0.02, (0.5, 0.4), near=0.2)]
hop, tongues = [(0, 0)], []
for c, r, t in GOAL:
    dx, dy = where(r, t)
    x, y = home(c, r)[0] + dx, home(c, r)[1] + dy
    hop += [((t - 0.9) / L, x), ((t + 0.8) / L, x)]
    long = FLOOR - 26 - y
    tongues += [path(rect(-3, -long, 6, long) + oval(0, -long, 7), "#FF6F8F", 0.62, A, (x, FLOOR - 26), moves=[move("scale", L, (0, 0), ((t - 0.22) / L, 0), (t / L, 1), ((t + 0.3) / L, 0), (1, 0), ease="line"), move("alpha", L, (0, 0), ((t - 0.22) / L, 1), ((t + 0.3) / L, 0), (1, 0), ease="step")]),
                path("".join(rect(18 * math.cos(i * 0.785) - 2.5, 18 * math.sin(i * 0.785) - 2.5, 5, 5) for i in range(8)), "#FFF3B0", 0.62, A, (x, y), moves=[move("scale", L, (0, 0.3), (t / L, 0.3), ((t + 0.45) / L, 1.5), (1, 1.5), ease="line"), move("alpha", L, (0, 0), ((t - 0.05) / L, 0), (t / L, 1), ((t + 0.45) / L, 0), (1, 0), ease="line")])]
hop.append((1, 0))
for r in range(4):
    for c in range(5):
        x, y = home(c, r)
        got = [t for a, b, t in GOAL if (a, b) == (c, r)]
        m = wave(r)
        if got:
            t = got[0]
            m = m + [move("y", L, (0, 0), (t / L, 0), ((t + 0.3) / L, FLOOR - 26 - y), ((t + 0.31) / L, -560), (0.93, -560), (0.99, 0), (1, 0)), move("alpha", L, (0, 1), ((t + 0.28) / L, 0), ((t + 1) / L, 1), (1, 1), ease="step")]
        layers.append(pixels(*SNACK[r], 3.6, 0.4, A, (x, y), moves=m))
frog = ["..kk....kk..", ".kwwk..kwwk.", ".kwkk..kkwk.", ".gggggggggg.", "gggggggggggg", "gggrrrrrrggg", "gggggggggggg", ".gyyyyyyyyg.", "gggyyyyyyggg", "gg.gg..gg.gg"]
blink = [frog[0].replace("k", "g"), frog[1].replace("w", "g").replace("k", "g"), frog[2].replace("w", "k").replace("k", "k")] + frog[3:]
leap = [move("x", L, *hop), move("y", 1, 0, -3, 0)]
eyes = [(0, 1), (0.92, 0), (1, 0)], [(0, 0), (0.92, 1), (1, 1)]
layers += [path(ALL(FLOOR), "#1F6F8F", 0.5, A), path("".join(rect(x, FLOOR + y, w, 4) for x, y, w in ((10, 16, 60), (130, 34, 40), (220, 14, 80), (60, 58, 50), (260, 70, 60))), "#5FC8D8", 0.5, A, tile=360, alpha=0.6, moves=[move("x", 16, 0, 360, ease="line")]),
           path(oval(0, FLOOR + 5, 186, 14), "#2F8F5A", 0.55, A), path(oval(0, FLOOR + 2, 180, 10), "#6BD07A", 0.55, A), *tongues,
           *[pixels(f, {"k": "#1B2A2E", "w": "#FFFFFF", "g": "#4FC06A", "r": "#C83F5A", "y": "#D8F5A0"}, 4.6, 0.64, A, (0, FLOOR + 6), (0.5, 1), moves=leap + [move("alpha", 4, *k, ease="step")]) for f, k in zip((frog, blink), eyes)],
           pixels(["..x.x..", ".xxxxx.", ".xyyyx.", "..xxx..", "...g...", "...g..."], {"x": "#FF9ADB", "y": "#FFE07A", "g": "#2F8F5A"}, 4, 0.6, A, (150, FLOOR + 4), (0.5, 1), moves=[move("turn", 4, -5, 5, -5)])]
write(__file__, layers, ["#1A1040", "#35207A", "#6A3FA0"], [0, 0.5, 0.85], L, fps=30, still=2.62)
