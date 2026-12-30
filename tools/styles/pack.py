"""python3 tools/styles/pack.py <style>...   the 61 pictures of a style, 432 by 432, to icons/<style>/. Then run tools/icons.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from look import *
from icons import JOBS as ALL

NIGHT_TOO = ("colored-outline", "linocut", "folded", "blocks-and-thread", "gray-and-black", "small-planets", "one-dot-of-black", "line-and-one-blue", "little-movers",
             "line-with-a-lamp", "broken-line", "balancing-act", "pink-plaster", "alabaster")          # these have other colors at night
FINE = ("stained-glass", "big-and-clear", "woodblock", "gold-and-black", "blue-brushwork", "leather-and-brass", "washed-ashore", "iced-cookies", "mid-century", "snowed-in", "burin-and-ink", "rolled-paper", "five-chalks", "foil-balloons", "pressed-flowers", "cogs-and-springs", "inlaid-wood", "poured-sweets", "tin-toys", "felt", "tile-street", "little-town", "watercolor", "modeling-clay", "folded-paper", "enamel", "white-thread", "little-stones", "pastel-shelf", "crochet", "drawn-night", "topiary", "drawn-color", "paper-lanterns", "strung-beads", "patchwork", "clay-and-paper", "woven-willow", "cardboard", "fuzzy-wire", "rainbow-scratch", "stoneware", "terrazzo", "balsa-glider", "whittled-wood", "hammered-copper", "blown-glass", "puffer", "palette-knife", "forest-finds", "candlelight", "mended-in-gold", "cut-gems", "shell-and-lacquer", "built-of-sand", "colored-pencil", "bright-metal", "balancing-act", "pink-plaster", "velvet-and-brass", "alabaster")            # long straight edges: without their faintest fringe, so that they are crisp and no check takes it for a shadow
TONE = {("little-stones", "notes"): .92, ("washed-ashore", "recorder"): 1.1, ("forest-finds", "notes"): .92, ("colored-pencil", "weather"): .9}      # tone of four that have nearly the color of a ground they may stand on
ROOT = pathlib.Path(__file__).resolve().parents[2] / "icons"


def save(a):
    k, j, dark = a; s = styles()[k]; im = icon({**s, "halo": 0}, j, 432, dark)     # the halo is laid by the launcher, a rim is in the picture
    if (k, j) in TONE:
        r, g, b, a = im.split(); im = Image.merge("RGBA", [c.point([min(255, round(v * TONE[k, j])) for v in range(256)]) for c in (r, g, b)] + [a])
    if k in FINE:
        im.putalpha(im.getchannel("A").point([min(255, max(0, round((v - 40) * 255 / 175))) for v in range(256)]))
    p = ROOT / k / ("night" if dark else "") / f"{j}.webp"; p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p, "WEBP", lossless=k == "pixel", quality=100 if k == "pixel" else 90, alpha_quality=100, method=6, exact=False); return p.stat().st_size


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as x:
        for k in sys.argv[1:]:
            z = list(x.map(save, [(k, j, d) for d in ((False, True) if k in NIGHT_TOO else (False,)) for j in ALL], chunksize=6)); print(k, len(z), sum(z) // 1024, "KB, largest", max(z) // 1024)
