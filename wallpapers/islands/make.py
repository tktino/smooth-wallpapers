"""Renders a green rock in a warm sea, from first light to night. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

Z0 = 7.5
def rock(x, z, cx, cz, r, h, seed):
    """A steep rock with a rough foot."""
    q = np.hypot((x - cx), (z - cz) * 0.8) / r
    q = q * (1 + 0.30 * fbm(x * 1.4, z * 1.4, 4, seed))
    return h * (1 / (1 + np.exp(np.clip((q - 0.62) * 9, -30, 30)))) * (0.80 + 0.34 * np.clip(1 - q, 0, 1)) - 0.12
ROCKS = [(-3.6, 12, 1.5, 1.35, 5), (4.4, 15, 2.1, 1.9, 6), (7.5, 21, 2.2, 2.6, 7), (-9.5, 24, 3.4, 2.6, 8), (1.9, 5.2, 0.42, 0.42, 9), (-1.75, 4.1, 0.30, 0.26, 10), (13, 26, 3, 3.1, 11), (-5.8, 8.5, 0.8, 0.7, 13)]
def height(x, z, top):
    rough = 0.11 * fbm(x * 3.2, z * 3.2, 5, 2, True)
    dome = lambda q, k=3.2: np.clip(1 - np.clip(q, 0, 1) ** k, 0, 1) ** 0.62      # steep walls, a round head
    bend = 1 + 0.30 * fbm(x * 1.3, z * 1.3, 4, 21) * np.clip(np.hypot(x, z - Z0), 0, 1)
    main = dome(np.hypot(x / 1.02, (z - Z0) / 1.35) * bend, 1.9) * (top + 0.03)
    side = dome(np.hypot((x - 1.12) / 0.86, (z - Z0 - 0.2) / 1.1) * bend, 2.6) * top * 0.56
    foot = dome(np.hypot((x + 1.05) / 0.72, (z - Z0 + 0.3) / 0.9) * bend, 2.4) * top * 0.33
    big = np.maximum(np.maximum(main, side), foot) - 0.05
    o = big + rough * np.clip(np.hypot(x, z - Z0) * 3, 0, 1) * (big > -0.04)
    for r in ROCKS:
        o = np.maximum(o, rock(x, z, *r) + rough * 0.8)
    beach = 0.30 - 0.085 * z - 0.13 * (np.sqrt((x + 0.25) ** 2 + 0.5) - 0.7) + 0.07 * fbm(x * 1.1, z * 1.1, 3, 30) + 0.012 * fbm(x * 9, z * 9, 3, 31)
    return np.maximum(o, beach)
def paint(x, z, h, l, i):
    v = fbm(x * 7, z * 7 + h * 5, 5, 33)
    green = step(0.40, 0.66, l + 0.22 * v) * step(0.10, 0.24, h + 0.05 * v)
    stone = ramp(np.clip(0.5 + 0.5 * fbm(x * 3 + h * 2, h * 13, 4, 35), 0, 1), [(0, "#6E6257"), (0.55, "#A39482"), (1, "#CDBFA8")])
    leaf = ramp(np.clip(0.5 + 0.7 * v, 0, 1), [(0, "#24543A"), (0.5, "#437E46"), (1, "#8DB257")])
    sand = ramp(np.clip(0.5 + 0.5 * v, 0, 1), [(0, "#E3C795"), (1, "#F6E4BE")])
    o = stone * (1 - green[..., None]) + leaf * green[..., None]
    o = o * (1 + np.exp(-z / 4) * (0.30 * fbm(x * 40, z * 26, 4, 37) + 0.34 * noise(x * 330, z * 120, 38) + 0.22 * noise(x * 170, z * 60, 39)))[..., None]
    low = step(0.14, 0.07, h + 0.02 * v)[..., None]
    return o * (1 - low) + sand * low
lights = [
    {"sky": [(0, "#6C8CC4"), (0.5, "#C8B0D0"), (0.82, "#F9C4B0"), (1, "#FFE0B8")], "from": 96, "high": 15, "light": "#FFC79A", "power": 1.2, "shade": "#8A86B0", "sea": "#3A7F94", "shoal": "#9AD0C4", "spot": (0.88, 0.90, 0.0, "#FFD8B0", 0.6), "clouds": (0.05, "#FBD0C8")},
    {"sky": [(0, "#14588F"), (0.5, "#1F70AC"), (0.8, "#7CC4EA"), (1, "#E2F4F2")], "from": 132, "high": 44, "light": "#FFF6E0", "power": 0.95, "shade": "#92A2B8", "sea": "#0E7F9C", "shoal": "#7FE3D0", "clouds": (0.42, "#FFFFFF"), "haze": 0.8},
    {"sky": [(0, "#33366E"), (0.42, "#8E4C88"), (0.76, "#F0806A"), (1, "#FFCB80")], "from": -98, "high": 14, "light": "#FFA468", "power": 1.3, "shade": "#6E5288", "sea": "#2E4A78", "shoal": "#D89A98", "spot": (0.16, 0.88, 0.045, "#FFC880", 1.0), "clouds": (0.0, "#F9957C")},
    {"sky": [(0, "#081230"), (0.6, "#15305E"), (1, "#36588A")], "from": 140, "high": 34, "light": "#BCD0FF", "power": 0.55, "shade": "#26375E", "sea": "#0E2A4C", "shoal": "#2C6A80", "spot": (0.84, 0.74, 0.035, "#DCE8FF", 0.4), "stars": 1500, "haze": 0.85}]
land(__file__, height, paint, lights, 0.85, {"tall": (0.5, 0.285), "wide": (0.31, 0.28)}, {"tall": 0.455, "wide": 0.50}, (Z0, 9.7), water=0.0, fog=34)
peak(__file__, {"tall": [0.5, 0.258], "wide": [0.31, 0.252]})                                # the top of the rock less the room under the clock
import subprocess
subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[2] / "tools/deepen.py"), pathlib.Path(__file__).resolve().parent.name], check=True)                 # the sky behind the clock
