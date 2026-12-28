#!/usr/bin/env python3
"""How calm is a wallpaper behind the two rows of icons at the bottom of a home?

  python3 tools/quiet.py <folder of studio.py --look>...    <folder>/<id>/tall-1.png is the day, tall-3.png the night
  python3 tools/quiet.py --made <id>...                     wallpapers that are finished

Prints how much of each row is hard edges, in percent. Up to 9 is fine, above 10 icons get lost in it. The number does not replace a look at full size."""
import pathlib, sys
import numpy as np
from PIL import Image

ROOT, HOME, ROWS, MOST = pathlib.Path(__file__).resolve().parents[1], (1080, 2340), ((1540, 1720), (1830, 2000)), 10


def edges(path):
    im = Image.open(path).convert("L")
    s = max(HOME[0] / im.width, HOME[1] / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - HOME[0]) // 2, (im.height - HOME[1]) // 2
    a = np.asarray(im.crop((x, y, x + HOME[0], y + HOME[1])), float)
    return [float((np.hypot(*np.gradient(a[t:b, 70:1010])) > 8).mean() * 100) for t, b in ROWS]


def main():
    l = sys.argv[1:]
    if l and l[0] == "--made":
        found = [ROOT / "wallpapers" / i for i in l[1:]]
    else:
        found = sorted({p.parent for f in l for p in pathlib.Path(f).glob("*/tall-1.*")})
    if not found:
        sys.exit("no pictures found")
    for d in found:
        day, night = (edges(next(p for p in (d / f"tall-{i}.png", d / f"tall-{i}.webp") if p.exists())) for i in (1, 3))
        print(f"{d.name:20} day {day[0]:5.1f} {day[1]:5.1f}   night {night[0]:5.1f} {night[1]:5.1f}   {'TOO BUSY' if max(day + night) > MOST else 'calm'}")


if __name__ == "__main__":
    main()
