"""Writes live.json: Simchat Torah: scrolls, flags and a dance that starts over. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.56)
GOLD, G2 = "#F2C75C", "#C9942F"
star6 = lambda x, y, r: "".join(hollow([(x + r * math.sin(a + t), y - r * math.cos(a + t)) for t in (0, 2.0944, 4.18879)], [(x + r * 0.68 * math.sin(a + t), y - r * 0.68 * math.cos(a + t)) for t in (0, 2.0944, 4.18879)]) for a in (0, math.pi))
def scroll(x, y, s, velvet, dark, p, d):
    """A dressed Torah scroll: two rollers, a velvet mantle, crown and breastplate."""
    z = lambda l: [(a * s, b * s) for a, b in l]
    m = [move("turn", 6, -2.5, 2.5, -2.5, phase=p), move("y", 3, 0, -6 * s, 0, phase=p)]
    return art(A, (x, y), d, [("".join(rect((u - 4) * s, -112 * s, 8 * s, 232 * s) + oval(u * s, 122 * s, 8 * s, 6 * s) + oval(u * s, 104 * s, 17 * s, 6 * s) for u in (-24, 24)), "#A8703A"), (curve(z([(-48, 92), (-46, -66), (-42, -80), (-24, -86), (0, -80), (24, -86), (42, -80), (46, -66), (48, 92), (0, 98)]), True), velvet), ("".join(curve(z([(u - 3, 92), (u, 0), (u + 1, -70), (u + 5, 0), (u + 6, 92)]), True) for u in (-32, -12, 10, 30)), dark), ("".join(rect((-47 + 5 * i) * s, 88 * s, 2.6 * s, 14 * s) for i in range(19)) + rect(-48 * s, 80 * s, 96 * s, 5 * s) + star6(0, 44 * s, 27 * s), GOLD),
                              (ribbon([(u * s, v * s, 1.2 * s) for u, v in ((-26, -80), (-14, -56), (0, -50), (14, -56), (26, -80))]), G2), (curve(z([(-23, -46), (0, -56), (23, -46), (22, -16), (0, -4), (-22, -16)]), True), "#E3E8F0"), ("".join(rect((u - 6) * s, -40 * s, 12 * s, 20 * s) + oval(u * s, -40 * s, 6 * s) for u in (-7.5, 7.5)), "#A9B4C6"),
                              (poly(z([(-38, -84), (-44, -122), (-26, -106), (-15, -136), (0, -110), (15, -136), (26, -106), (44, -122), (38, -84)])), GOLD), (rect(-40 * s, -90 * s, 80 * s, 9 * s), G2), ("".join(oval(u * s, v * s, 4.4 * s) for u, v in ((-44, -124), (-15, -138), (15, -138), (44, -124))), "#FFE9A8"), (oval(0, -86 * s, 4 * s) + oval(-20 * s, -86 * s, 3 * s) + oval(20 * s, -86 * s, 3 * s), "#D9344F")], m)
layers = [*glow("#FFE0A0", 250, 0.08, 7, 0.02, (0.5, 0.42), near=0.2), path("".join(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.2), 900 * math.sin(a + 0.2))]) for a in [i * math.pi / 8 for i in range(16)]), "#FFE9B8", 0.03, (0.5, 0.42), alpha=0.16, moves=[move("turn", 24, 0, 45, ease="line")]),
          path("".join(f"M{x} 0C{x + 30} 29 {x + 60} 29 {x + 90} 0" for x in range(0, 360, 90)), None, 0.1, (0, 0.07), tile=360, stroke="#FFF3D6", width=1.6), *[path("".join(poly([(x - 8, 3 + 20 * math.sin(math.pi * (x % 90) / 90)), (x + 8, 3 + 20 * math.sin(math.pi * (x % 90) / 90)), (x, 26 + 20 * math.sin(math.pi * (x % 90) / 90))]) for x in range(11 + 22 * k, 360, 88)), c, 0.1, (0, 0.07), tile=360) for k, c in enumerate(("#F7D26B", "#E8606B", "#6FB0E8", "#7FC98A"))],
          *scroll(-104, 30, 0.82, "#7A2F6B", "#652457", 0.5, 0.3), *scroll(104, 30, 0.82, "#1F7A6B", "#176356", 0.2, 0.3), *scroll(0, 40, 1.35, "#2F55B0", "#254694", 0, 0.5), *falling(34, (30, 50), [[(rect(-3, -2, 6, 4), "#F7D26B")], [(rect(-2, -3, 4, 6), "#6FB0E8")], [(oval(0, 0, 3), "#E8606B")]], L, 5, 0, (6, 14), (3, 5), 0.8)]
write(__file__, layers, ["#2F1F52", "#6B3468", "#B8606B"], [0, 0.45, 1], L, still=1, calm=("#371F55", 0.27, 0.11, 0.75))
