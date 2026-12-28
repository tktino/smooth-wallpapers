"""python3 tools/styles/pack.py <style>...   the 61 pictures of a style, 432 by 432, to icons/<style>/. Then run tools/icons.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from look import *
from icons import JOBS as ALL

NIGHT_TOO = ("colored-outline", "linocut", "folded")                               # these have other colors at night
ROOT = pathlib.Path(__file__).resolve().parents[2] / "icons"


def save(a):
    k, j, dark = a; s = styles()[k]; im = icon({**s, "halo": 0}, j, 432, dark)     # the halo is laid by the launcher, a rim is in the picture
    p = ROOT / k / ("night" if dark else "") / f"{j}.webp"; p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p, "WEBP", lossless=k == "pixel", quality=100 if k == "pixel" else 90, alpha_quality=100, method=6, exact=False); return p.stat().st_size


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as x:
        for k in sys.argv[1:]:
            z = list(x.map(save, [(k, j, d) for d in ((False, True) if k in NIGHT_TOO else (False,)) for j in ALL], chunksize=6)); print(k, len(z), sum(z) // 1024, "KB, largest", max(z) // 1024)
