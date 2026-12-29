"""Renders a red butte over a canyon, from first light to night. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

Z0 = 8.0
def steps(h, high, sharp=5.0):
    """Turns a slope into ledges and walls."""
    k = h / high
    f = k - np.floor(k)
    return (np.floor(k) + np.where(f < 0.62, 0.16 * f / 0.62, 0.16 + 0.84 * np.clip((f - 0.62) / 0.38, 0, 1) ** 0.8)) * high
def height(x, z, top):
    n = fbm(x * 0.45, z * 0.45, 4, 4)
    q = np.maximum(np.abs(x) * 1.0, np.abs(z - Z0) * 0.75) * 0.55 + np.hypot(x, (z - Z0) * 0.8) * 0.45
    q = q * (1 + 0.20 * fbm(x * 1.6, z * 1.6, 4, 9)) + 0.03 * fbm(x * 9, z * 9, 3, 15, True)
    talus = np.clip(1 - (q - 0.92) / 1.9, 0, 1) ** 1.7 * top * 0.44
    tower = top * step(1.16, 0.88, q + 0.05 * fbm(x * 5, z * 5, 3, 16)) * (1 - 0.03 * np.clip(q, 0, 1))
    stub = top * 0.80 * step(0.62, 0.42, np.hypot(x - 1.35, (z - Z0) * 0.8) * (1 + 0.25 * fbm(x * 3, z * 3, 3, 18)))      # a smaller one that broke off
    tower = np.maximum(tower, stub)
    big = np.maximum(talus, tower)
    side = step(1.5, 4.2, np.abs(x + 0.5 * np.sin(z * 0.45)) + 0.9 * n - 0.03 * z)
    mesa = steps(side * (0.95 + 0.055 * z) + 0.25 * n, 0.34)
    gorge = -0.55 * np.exp(-((x + 0.75 * np.sin(z * 0.9) + 0.2 * n) / 0.42) ** 2) * step(6.4, 4.6, z)
    floor = 0.07 * fbm(x * 1.5, z * 1.5, 4, 17)
    return np.maximum(np.maximum(big, mesa * step(1.8, 3.2, np.hypot(x, z - Z0))), 0) + floor + gorge
def paint(x, z, h, l, i):
    v = fbm(x * 2.4, z * 2.4, 4, 25)
    band = ramp((h * 2.3 + 0.10 * v + 0.05 * noise(x * 0.8, z * 0.8, 3)) % 1, [(0, "#B4553A"), (0.16, "#D27A50"), (0.30, "#A2452F"), (0.44, "#E09A6C"), (0.52, "#C0603E"), (0.70, "#E8B488"), (0.80, "#B04E36"), (1, "#B4553A")])
    dust = ramp(np.clip(0.5 + 0.5 * v, 0, 1), [(0, "#C8784E"), (1, "#E6A878")])
    flat_ = step(0.72, 0.92, l)[..., None]
    o = band * (1 - flat_) + dust * flat_
    bush = step(0.42, 0.56, noise(x * 11, z * 11, 40) * 0.5 + noise(x * 34, z * 34, 41) * 0.45 + noise(x * 80, z * 80, 42) * 0.25) * step(0.8, 0.93, l) * step(0.35, 0.1, h)
    o = o * (1 - 0.7 * bush[..., None]) + rgb("#6E7448") * 0.7 * bush[..., None]
    return o * (0.93 + 0.12 * fbm(x * 14, z * 14 + h * 20, 3, 44))[..., None]
lights = [
    {"sky": [(0, "#5E78B4"), (0.5, "#C2A4C4"), (0.82, "#F7BDA0"), (1, "#FFDDAE")], "from": 74, "high": 13, "light": "#FFC090", "power": 1.3, "shade": "#8C80AC", "spot": (0.90, 0.90, 0.0, "#FFD0A0", 0.6), "clouds": (0.1, "#F8C8BC")},
    {"sky": [(0, "#164F8E"), (0.5, "#2268A8"), (0.8, "#7FBBE4"), (1, "#EAF0E4")], "from": 128, "high": 44, "light": "#FFF2DA", "power": 1.0, "shade": "#9A9AB2", "clouds": (0.42, "#FFFFFF"), "haze": 0.75},
    {"sky": [(0, "#35306C"), (0.4, "#8A4280"), (0.75, "#EC7056"), (1, "#FFBE6E")], "from": -104, "high": 15, "light": "#FF9C5C", "power": 1.35, "shade": "#70508A", "spot": (0.14, 0.88, 0.0, "#FFB868", 0.8), "clouds": (0.0, "#F4826A")},
    {"sky": [(0, "#090F2C"), (0.6, "#1B2858"), (1, "#44508A")], "from": 120, "high": 36, "light": "#B8C6FF", "power": 0.55, "shade": "#30376A", "spot": (0.84, 0.77, 0.032, "#DCE4FF", 0.35), "stars": 1700, "haze": 0.8}]
land(__file__, height, paint, lights, 1.05, {"tall": (0.5, 0.29), "wide": (0.31, 0.285)}, {"tall": 0.47, "wide": 0.52}, (Z0 - 0.5, 10.4), fog=30)
peak(__file__, {"tall": [0.5, 0.25], "wide": [0.31, 0.24]})                                # the top of the rock less the room under the clock
import subprocess
subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[2] / "tools/deepen.py"), pathlib.Path(__file__).resolve().parent.name], check=True)                 # the sky behind the clock
