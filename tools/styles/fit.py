"""python3 tools/styles/fit.py <style>...   measures the 61 of a style and writes fit.json: light things a little larger, heavy ones a little smaller, all in the middle"""
import sys
import look
from look import *
from concurrent.futures import ProcessPoolExecutor
from icons import JOBS as ALL

EVEN = {"neon": (7100, .94, 1.06), "colored-outline": (2900, .95, 1.06)}     # where the line should stay as thick as in the others
ROOM = 102                                                      # units of 108 that a thing may fill


def measure(a):
    k, j = a; look.FIT = {}; s = {**styles()[k], "halo": 0}; x = s["jobs"][j]; s["jobs"] = {j: {**x, "layers": [{"group": x["layers"], "size": .8}]}}     # smaller, so nothing is cut off
    im = np.asarray(icon(s, j, 432, False))[..., 3] > 128; y, x = np.where(im); u = 108 / 432 / .8
    return im.sum() * u * u, ((x.min() + x.max() + 1) / 2 - 216) * u, ((y.min() + y.max() + 1) / 2 - 216) * u, max(np.ptp(x), np.ptp(y)) * u


if __name__ == "__main__":
    p = pathlib.Path(__file__).with_name("fit.json"); o = json.loads(p.read_text()) if p.exists() else {}
    with ProcessPoolExecutor(4) as x:
        for k in sys.argv[1:]:
            m = dict(zip(ALL, x.map(measure, [(k, j) for j in ALL], chunksize=6))); mid, lo, hi = EVEN.get(k, (6500, .88, 1.16)); o[k] = {}
            for j, (area, dx, dy, side) in m.items():
                z = min(float(np.clip((mid / area) ** .3, lo, hi)), ROOM / side); o[k][j] = [round(z, 3), round(-dx * z, 2), round(-dy * z, 2)]
            print(k, "sizes", min(v[0] for v in o[k].values()), "to", max(v[0] for v in o[k].values()))
    p.write_text(json.dumps(o, separators=(",", ":")).replace("},", "},\n") + "\n")
