"""Renders a star dune and the sand around it, from first light to night. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

def crest(u):
    """One dune after another: a long slope up, a sharp edge, a steep fall."""
    t = u - np.floor(u)
    return np.where(t < 0.72, (t / 0.72) ** 1.5, ((1 - t) / 0.28) ** 1.25)

Z0 = 7.0
def height(x, z, top):
    w = fbm(x * 0.35, z * 0.35, 3, 3)
    a = crest(x * 0.10 + z * 0.24 + 0.55 * w) * (0.34 + 0.18 * noise(x * 0.2, z * 0.2, 8))
    b = crest(x * 0.32 - z * 0.13 + 0.7 * w + 0.3) * 0.13
    # The large one: three arms that meet in a point.
    q, p = x, z - Z0
    r, t = np.hypot(q, p) + 1e-4, np.arctan2(p, q) + 0.35 * np.sin(1.5 * np.hypot(q, p)) - 0.5
    arms = np.abs(((t / (2 * np.pi) * 3) % 1) - 0.5) * 2
    big = top * np.clip(1 - r / (3.0 + 2.3 * arms ** 2.2), 0, 1) ** (1.05 + 0.35 * (1 - arms))
    return np.maximum(big, 0) + (a + b) * np.clip(r / 3.2, 0.0, 1) - 0.05

INKS = ("#E9B183", "#EDB77C", "#E59A66", "#8E93B8")
def paint(x, z, h, l, i):
    near = np.exp(-z / 3.2)
    lines = np.sin((x * 1.0 + z * 2.3 + 0.35 * fbm(x * 1.6, z * 1.6, 3, 12)) * 46) * near
    return rgb(INKS[i]) * (1 + 0.055 * lines + 0.07 * fbm(x * 3, z * 3, 4, 20))[..., None]

lights = [
    {"sky": [(0, "#5B6FA8"), (0.45, "#B79CC0"), (0.8, "#F3B9A6"), (1, "#FAD6B0")], "from": 72, "high": 13, "light": "#FFC190", "power": 1.25, "shade": "#8478A6", "spot": (0.86, 0.90, 0.0, "#FFD0A0", 0.7), "clouds": (0.15, "#F6C4B8"), "haze": 0.9},
    {"sky": [(0, "#3F8FD0"), (0.55, "#86C0E6"), (1, "#E3EDE6")], "from": 58, "high": 40, "light": "#FFF1D6", "power": 0.95, "shade": "#8E93B0", "clouds": (0.30, "#FFFFFF"), "haze": 0.75},
    {"sky": [(0, "#3A3470"), (0.4, "#94487E"), (0.75, "#EE7A58"), (1, "#FFC070")], "from": -66, "high": 11, "light": "#FF9A58", "power": 1.35, "shade": "#6A4A80", "spot": (0.16, 0.86, 0.045, "#FFC070", 1.0), "clouds": (0.05, "#F58A70"), "haze": 0.9},
    {"sky": [(0, "#0A1130"), (0.6, "#1A2A5A"), (1, "#3C4A82")], "from": 50, "high": 30, "light": "#B8C8FF", "power": 0.55, "shade": "#2A3262", "spot": (0.80, 0.30, 0.035, "#DCE4FF", 0.35), "stars": 1500, "haze": 0.8}]
peak(__file__, land(__file__, height, paint, lights, 0.95, {"tall": (0.5, 0.285), "wide": (0.31, 0.28)}, {"tall": 0.45, "wide": 0.50}, (Z0, 13.0)))
import subprocess
subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[2] / "tools/deepen.py"), pathlib.Path(__file__).resolve().parent.name], check=True)                 # the sky behind the clock
