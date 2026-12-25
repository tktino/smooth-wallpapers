"""Writes live.json: the stone over a dark mirror, a white beam that enters and the colors that leave. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
CELL, AT = 5 / 3, (0.5, 0.60)
W, UP, DOWN, S = 486, 138, 172, 98.0
x, y = np.meshgrid((np.arange(W * 3) + 0.5) / 3 - W / 2, UP - (np.arange((UP + DOWN) * 3) + 0.5) / 3)
u, v = x / S, y / S
FLOOR = -0.80


def view(u, v, swing):
    """Dark air, the beam, the colors that leave, and the stone."""
    c, k = spill(u, v, 0.95, swing)
    smoke = 0.55 + 0.9 * rough(u * 1.6 + 5, v * 1.6 + 9, 2.0)
    out = c * (k * 0.62 * smoke)[..., None]
    t = math.radians(14)
    dx, dy = u - APEX[0], v - APEX[1]
    a, b = dx * math.cos(t) + dy * math.sin(t), dy * math.cos(t) - dx * math.sin(t)
    ray = np.where(a < 0.05, np.exp(-(b / 0.020) ** 2) * 1.6 + np.exp(-(b / 0.085) ** 2) * 0.22 * smoke, 0)
    out = out + V(0.93, 0.96, 1.1) * ray[..., None]
    d = tri(u, v)
    inside = mix(glass(u, v, swing, "#2C3450"), V(1.7, 1.75, 1.9), np.where(a < 0.02, np.exp(-(b / 0.03) ** 2), 0) * 0.8)
    return mix(out, inside, step(0.006, -0.006, d))


def whole(swing):
    up = view(u, v, swing)
    # the floor is black and polished: it shows everything again, darker and a little uneven
    deep = np.clip(FLOOR - v, 0, 9)
    wave = (rough(u * 3, deep * 26, 4.0) - 0.5) * 0.10 * np.clip(deep * 5, 0.2, 1)
    low = view(u + wave, 2 * FLOOR - v + wave * 0.4, swing) * (0.36 * np.exp(-deep * 1.5))[..., None]
    c, k = spill(u * 0.8 - 0.1, (v - FLOOR) * 1.6, 0.55, swing)
    low = low + c * (k * 0.10 * np.exp(-deep * 2.2))[..., None]
    out = np.where((v > FLOOR)[..., None], up, low) * (step(UP, UP - 62, y) * step(-DOWN, -DOWN + 40, y))[..., None]
    return tone(out).reshape(UP + DOWN, 3, W, 3, 3).mean((1, 3))


pics = [whole(s) for s in (0, 16, -16)]
bright = pics[0].max(-1)
mask = bright + np.tile(BAYER, (99, 200))[:UP + DOWN, :W] * 0.05 > 0.085
sheet = Sheet([(pics[0], mask)], 90, keep=("#FFFFFF",))
hold = (0.5, UP / (UP + DOWN))
layers = sheet.cut(sheet.rows(pics[0], mask, 0.035), CELL, 0.4, AT, (0, 0), hold)
for k, p in enumerate(pics[1:]):
    on = (np.abs(p - pics[0]).max(-1) > 0.10) & mask & (np.abs(np.arange(W) - W / 2) < 118)
    layers += sheet.cut(sheet.rows(p, on), CELL, 0.41, AT, (0, 0), hold, moves=[move("alpha", 12, *((0, 1, 0, 0, 0) if k == 0 else (0, 0, 0, 1, 0)))])
dust = motes(AT, CELL, 14, 330, -170, 120, ("#FFD9A0", "#9ADFFF", "#FFFFFF", "#C9A0FF"), 0.7, 24, 3, 0.7)
write(__file__, [*layers, *dust, *glints(AT, [(-66, -8, 4), (12, -103, 3), (88, 62, 3)], CELL)], ["#000000", "#05060C", "#04050A"], [0, 0.6, 1], L, still=1)
