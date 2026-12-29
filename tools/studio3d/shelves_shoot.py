#!/usr/bin/env python3
"""Pictures of the shelf rooms for judging: shelves_shoot.py [id ...]. Writes docs/shelves/<id>/<shape>-<light>.webp (light 1 day, 3 night).
--sketch: small and grainy, tall only, to agree a composition before a full render."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/studio3d")]
from PIL import Image
import numpy as np
from studio import shoot, develop
import shelves_window, shelves_cabin, shelves_garden, shelves_bakery, shelves_sixteen

want = [("tall", 1, .75, 192), ("tall", 3, .75, 192), ("wide", 1, .6, 192)]
ids = [a for a in sys.argv[1:] if a != "--sketch"]
sketch = "--sketch" in sys.argv
if sketch:
    want = [("tall", 1, .35, 24), ("tall", 3, .35, 24)]
for ident in ids or ["window-shelves", "porthole-shelves", "garden-shelves", "bakery-shelves"] + shelves_sixteen.IDS:
    to = ROOT / ("docs/shelves/sketch" if sketch else "docs/shelves") / ident; to.mkdir(parents=True, exist_ok=True)
    for (name, light, *_), (a, front, far) in zip(want, shoot(ident, want)):
        Image.fromarray((develop(a, light) ** (1 / 2.2) * 255).astype(np.uint8)).save(to / f"{name}-{light}.webp", quality=92)
