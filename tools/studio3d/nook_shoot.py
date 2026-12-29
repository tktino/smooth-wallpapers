#!/usr/bin/env python3
"""Pictures of the book nook for judging: nook_shoot.py. Writes docs/nook/<shape>-<light>.webp (light 1 day, 3 night)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/studio3d")]
from PIL import Image
import numpy as np
from studio import shoot, develop
import nook

to = ROOT / "docs/nook"; to.mkdir(parents=True, exist_ok=True)
want = [("tall", 1, .75, 192), ("tall", 3, .75, 192), ("wide", 1, .6, 192)]
for (name, light, *_), (a, front, far) in zip(want, shoot("book-nook", want)):
    Image.fromarray((develop(a, light) ** (1 / 2.2) * 255).astype(np.uint8)).save(to / f"{name}-{light}.webp", quality=92)
