#!/usr/bin/env python3
"""Two dunes with tall grass, and a gap between them that leads down to a quiet bay. By day the sun has just come up, by night there are a few stars.

  python3 wallpapers/down-to-the-bay/make.py        needs a C++ compiler; every blade of grass is counted out in shore.cpp"""
import pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *

HERE = pathlib.Path(__file__).resolve().parent
SIZES = {"tall": (1082, 2342, 1.02), "wide": (2200, 1400, .60)}                      # width, height, and how far the eye reaches in, in widths


def paint(name, i, over):
    w, h, reach = SIZES[name]; w, h = round(w * over), round(h * over)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["g++", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-o", t + "/shore", str(HERE / "shore.cpp")], check=True)
        subprocess.run([t + "/shore", t + "/raw", *map(str, (w, h, reach, .36, int(i == 3), 2, 0, int(name == "wide")))], check=True)
        a = np.fromfile(t + "/raw", np.float32).reshape(h, w, 5)
    c = a[..., :3] * (1.15 if i == 3 else 1); c = np.where(c > .7, .7 + (1 - np.exp(-(c - .7) / .3)) * .3, c)              # what is very bright runs out softly
    return fine(np.clip(c, 0, 1).astype(F), .005), np.clip(a[..., 4], 0, 1), np.clip(1.5 * a[..., 3], 0, .8).astype(F)


if __name__ == "__main__":
    both(__file__, {"name": "Down to the Bay", "category": "nature", "about": "A gap between two dunes with tall grass, and quiet water behind it. First light by day, a few stars by night.", "added": "2026-12-29", "tags": ["dunes", "beach", "sea", "bay", "grass", "sand", "sunrise", "stars", "calm", "day and night"]}, paint, {"tall": .2176, "wide": .2176}, over=1.5, jobs=1, quality=88)
