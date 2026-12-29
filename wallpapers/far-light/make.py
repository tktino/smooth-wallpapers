"""Far Light: a bay, two blue ridges, a sailing boat and a small lighthouse far out, in square dots. By day its lamp is out. Needs numpy and Pillow; then run tools/build.py."""
import pathlib, sys, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from PIL import Image, ImageDraw
from dots import NET, out, rgb


def draw(W, H, night):
    yy, xx = np.mgrid[:H, :W]; C = lambda a, b: rgb(b if night else a); hz = round(H * .715); s = min(W, H) / 180; cx = W / 2
    st = [(0, "#0D1736"), (.35, "#1A2D60"), (.6, "#2F4E8A"), (.715, "#4C6A9C")] if night else [(0, "#2C5796"), (.28, "#426CAB"), (.5, "#6288C0"), (.64, "#839FC8"), (.69, "#B4B8C4"), (.715, "#E4C9A2")]
    t = np.clip(yy / H + (NET[yy % 4, xx % 4] - .5) * .02, 0, 1); t = np.floor(t * 48) / 48
    im = Image.fromarray(np.stack([np.interp(t, [p for p, _ in st], [rgb(c)[k] for _, c in st]) for k in range(3)], -1).astype(np.uint8)); d = ImageDraw.Draw(im); rng = np.random.default_rng(4)
    if night:
        for _ in range(int(W * H / 2100)): x, y = rng.integers(4, W - 4), rng.integers(int(H * .28), int(H * .6)); d.point((int(x), int(y)), rgb("#A9C0E6"))
    ridge = lambda base, amp, c, p: d.polygon([(0, hz)] + [(x, base + amp * (.6 * math.sin(x / 31 + p * 2) + .4 * math.sin(x / 13 + p))) for x in range(0, W + 4, 2)] + [(W, hz)], fill=c)
    ridge(hz - 9, 5, C("#8CA5CA", "#2C487E"), 1); ridge(hz - 4, 3, C("#728FBB", "#253E70"), 2)
    for y in range(hz, H): k = math.floor((y - hz) / max(1, (H - hz) / 11)) / 11; a, b = rgb("#7897C4" if not night else "#3A588F"), rgb("#355B96" if not night else "#0D1734"); d.line([(0, y), (W, y)], fill=tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    for _ in range(int(W * (H - hz) / 170)): f = rng.random() ** 1.3; y = int(hz + 3 + (H - hz - 5) * f); w = int(2 + 14 * f * rng.random() + 1); x = int(rng.integers(-5, W)); d.line([(x, y), (x + w, y)], fill=C("#BFD2EA", "#46659E") if rng.random() < .45 else C("#547AB2", "#1B2E5C"))
    # the headland at the horizon with the small tower: stands between two columns of icons
    q = round(cx + 44 * s) if W < H else round(W * .77)
    d.polygon([(q - 16, hz + 1), (q - 9, hz - 2), (q + 4, hz - 3), (q + 30, hz - 5), (W, hz - 7), (W, hz + 2)] if W < H else [(q - 26, hz + 1), (q - 9, hz - 2), (q + 4, hz - 3), (q + 24, hz - 2), (q + 46, hz + 1)], fill=C("#4A6897", "#152449"))
    d.rectangle((q - 1, hz - 13, q + 1, hz - 3), fill=C("#F4ECD4", "#8C9CC0")); d.point([(q + 1, y) for y in range(hz - 13, hz - 2)], fill=C("#CFC9BE", "#6476A2")); d.line([(q - 1, hz - 9), (q + 1, hz - 9)], fill=C("#4F7FC4", "#3C5C98")); d.line([(q - 1, hz - 6), (q + 1, hz - 6)], fill=C("#4F7FC4", "#3C5C98"))
    d.line([(q - 2, hz - 14), (q + 2, hz - 14)], fill=C("#1F3C78", "#0E1A3A")); d.rectangle((q - 1, hz - 16, q + 1, hz - 15), fill=C("#C9D8EA", "#FFE9A0")); d.line([(q - 1, hz - 17), (q + 1, hz - 17)], fill=C("#B8483E", "#6E3A48")); d.point((q, hz - 18), fill=C("#B8483E", "#6E3A48"))
    for i in range(4 if not night else 5): w = (1, 2, 1, 2, 1)[i]; d.line([(q - w, hz + 4 + i * 3), (q + w, hz + 4 + i * 3)], fill=C("#D5E0EE", "#C9B676"))                 # by day the pale tower, at night its light
    # the boat, far out in open water
    x, y = (round(cx - 0 * s), round(H * .77)) if W < H else (round(W * .3), round(H * .8))
    d.line([(x - 5, y), (x + 5, y)], fill=C("#1F3C78", "#0C1734")); d.line([(x - 4, y + 1), (x + 3, y + 1)], fill=C("#1F3C78", "#0C1734")); d.polygon([(x - 1, y - 2), (x - 1, y - 11), (x - 5, y - 2)], fill=C("#FBF6E6", "#8F9FC4")); d.polygon([(x + 1, y - 2), (x + 1, y - 9), (x + 4, y - 2)], fill=C("#DCE6F3", "#6A7EAC")); d.line([(x, y - 12), (x, y)], fill=C("#1F3C78", "#0C1734"))
    for i in range(3): d.line([(x - 3 + i, y + 3 + i * 2), (x + 3 - i, y + 3 + i * 2)], fill=C("#D9E4F2", "#50689C"))
    return np.array(im)


def depth(W, H):
    y = np.arange(H) / H; return np.repeat(np.interp(y, [0, .68, .72, 1], [.04, .05, .2, .8])[:, None], W, 1)


if __name__ == "__main__": out(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent, draw, depth)
