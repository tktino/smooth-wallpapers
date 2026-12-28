"""python3 tools/styles/all.py <style> <picture> [pixels]   all 61 of one style, on a light and a dark ground"""
import sys
from concurrent.futures import ProcessPoolExecutor
from look import *
from icons import JOBS as ALL


def main():
    k, to = sys.argv[1:3]; px = int(sys.argv[3]) if len(sys.argv) > 3 else 168; g, n = 14, 11; have = [j for j in ALL if j in styles()[k].get("jobs", styles()[k].get("has", ()))]
    jobs = [(k, j, px, d) for d in (False, True) for j in have]; rows = -(-len(have) // n); W, H = n * (px + g) + g, rows * (px + g) + g
    with ProcessPoolExecutor(4) as x:
        pics = list(x.map(one, jobs, chunksize=8))
    for d in (0, 1):
        o = Image.new("RGB", (W, H), ("#EEF1F7", "#10142A")[d])
        for i in range(len(have)):
            im = pics[d * len(have) + i]; o.paste(im, (g + i % n * (px + g), g + i // n * (px + g)), im)
        o.save(to.replace(".", f"-{'day' if not d else 'night'}."))


if __name__ == "__main__":
    main()
