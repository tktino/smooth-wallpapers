"""Paints indigo cloth with kogin stitching from Tsugaru, in northern Japan. Needs numpy. Then run tools/build.py.
What was checked: white cotton on indigo hemp, over odd numbers of warp threads, in diamonds that sit inside each other, on the
shoulders of a work coat. The arrangement here is our own. tools/kogin.py keeps to the rule."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from kogin import diamonds, sew
from render import SCENE

CW, CH = 2.5, 1.9                                                 # one warp and one weft thread
TOP = {"tall": -164, "wide": -66}                                 # where the points of the first diamonds are
LIGHTS = [  # first light, day, evening, night
    dict(sun="#FFD2B4", power=1.05, sky="#A6B4DC", low=0.42, side=-1, fall=0.75, slats=0.55, lamp=0),
    dict(sun="#FFF3DC", power=1.30, sky="#CAD8EE", low=0.62, side=-1, fall=0.55, slats=0.60, lamp=0),
    dict(sun="#FFC79C", power=1.10, sky="#8C94C8", low=0.42, side=1, fall=0.8, slats=0.60, lamp=0),
    dict(sun="#FFC691", power=0.92, sky="#6C80BC", low=0.30, side=0, fall=1.0, slats=0.0, lamp=1)]


def pattern(w, h):
    """Rows of the first diamonds with bare cloth between their points, and a band of small ones to close them."""
    c = w // 2
    wide, tall = 42, 42
    on = diamonds(w, h, wide, tall, [(1, 3), (6, 7)], c, tall // 2, 6)
    j = np.arange(h)[:, None]
    i = np.arange(w)[None, :]
    # Over the first points only every diamond's own upper half: the edge of the work is a row of peaks.
    u = np.abs(np.mod(i - c + wide // 2, wide) - wide // 2)
    first = (j < tall // 2) & (wide // 2 - u - np.round(np.abs(j - tall // 2)) < 1)
    on &= ~first
    # A band of small ones, where another piece begins.
    b0, b1 = tall * 2 + tall // 2 - 1, tall * 2 + tall // 2 + 19
    band = diamonds(w, h, 14, 14, [(1, 2)], c, b0 + 10, None) | (diamonds(w, h, 14, 14, [(5, 7)], c, b0 + 10, None))
    line = (np.mod(i + j * 2, 4) != 0)
    on = np.where((j >= b0) & (j < b1), band & (j > b0 + 2) & (j < b1 - 3) | line & ((j == b0) | (j == b1 - 1)), on)
    return on & (j < b1)                                          # plain cloth under it, as on a work coat below the shoulders


def paint(name, i, over):
    c = LIGHTS[i]
    w, h = SCENE[name]
    x, y = grid(w, h, over=over)
    px = 360 / min(w, h) / over
    W, H = 360 * w / min(w, h), 360 * h / min(w, h)
    # The cloth lies in one or two soft waves.
    wave = 5.0 * noise(x * 0.008 + 2, y * 0.006, 3) + 2.6 * noise(x * 0.017, y * 0.011 + x * 0.004, 8)
    dy, dx = np.gradient(wave, px)
    u, v = x + wave * 0.5, y + wave * 0.6
    nw, nh = int(W / CW) + 24, int((H / 2 - TOP[name]) / CH) + 12
    nw += 1 - nw % 2
    cov, body, ply = sew(u, v, pattern(nw, nh), CW, CH, -nw * CW / 2, TOP[name], px, seed=2)
    # Hemp under it: coarse, dyed many times, a little faded where it was rubbed.
    warp = 0.5 + 0.5 * np.cos(6.2832 * (u / CW + 0.06 * noise(u * 0.4, v * 0.05, 1)))
    weft = 0.5 + 0.5 * np.cos(6.2832 * (v / CH + 0.08 * noise(u * 0.05, v * 0.4, 2)))
    chk = np.mod(np.floor(u / CW) + np.floor(v / CH), 2)
    hemp = np.where(chk > 0, warp ** 0.6 * (0.6 + 0.4 * weft), weft ** 0.6 * (0.6 + 0.4 * warp))
    slub = noise(np.floor(u / CW) * 3.7, v * 0.05, 5) + noise(u * 0.05, np.floor(v / CH) * 3.7, 6)
    worn = fbm(u * 0.012, v * 0.012, 4, 9)
    dye = mix(lin("#1D2F5E"), lin("#3B5688"), 0.32 + 0.30 * worn + 0.16 * slub)
    height = hemp * 0.24 + body * 0.95
    per = 1 / px
    sun = {-1: (-0.80, -0.62, 0.46), 1: (0.84, -0.50, 0.46), 0: (0.10, 0.92, 0.42)}[c["side"]]
    lit = relief(height, per, sun, 0.62)
    cotton = mix(lin("#D9D2C2"), lin("#FBF7EC"), 0.35 + 0.65 * body) * (0.86 + 0.14 * ply)[..., None]
    a = mix(dye * (0.50 + 0.62 * hemp)[..., None], cotton, cov[..., None])
    dark = blur(cov, 0.7 / px)
    a = a * (1 - 0.42 * dark * (1 - cov))[..., None]              # the shadow a stitch throws
    # Light over all of it.
    broad = 1 + (dx * sun[0] + dy * sun[1]) * -2.1
    if c["lamp"]:
        far = np.hypot(x / 210, (y - H * 0.40) / (H * 0.42))
        beam = np.exp(-far ** 2 * 1.25)
    else:
        q = x * c["side"] * -1
        far = np.clip((q + W / 2) / W, 0, 1) * 0.55 + np.clip((y + H / 2) / H, 0, 1) * 0.55
        beam = 1 - c["fall"] * 0.62 * far
        s = x * 0.94 + y * 0.40 * -c["side"]
        bars = step(0.0, 0.30, np.abs(np.mod(s / 74, 1) - 0.5) * 2 - 0.10)
        bars = blur(bars.astype(F), 5.5 / px)
        beam = beam * (1 - c["slats"] * (1 - bars) * step(-H * 0.30, -H * 0.12, y))
        beam = beam * (0.62 + 0.38 * step(-H * 0.36, -H * 0.14, y))      # quiet behind the clock
    a = a * (lin(c["sky"]) * c["low"] + lin(c["sun"]) * (c["power"] * beam * lit * broad)[..., None])
    a = a * (1 - 0.25 * np.clip(np.hypot(x / W * 2, y / H * 2) - 0.75, 0, 1))[..., None]
    a = a * (1 + np.random.RandomState(i).normal(0, 0.012, a.shape[:2])[..., None].astype(F))
    before = np.clip(cov, 0, 1)
    return film(np.maximum(a, 0) * 1.25), before, 0.30 + 0.35 * blur(cov, 6 / px) + 0.2 * np.clip(y / H + 0.5, 0, 1)


PEAK = {k: (TOP[k] - 0.0) / 360 / SCENE[k][1] * min(SCENE[k]) + 0.5 for k in SCENE}

if __name__ == "__main__":
    scene(__file__, {"name": "White Thread", "order": 2, "about": "Farmers of Tsugaru sewed their summer clothes warm for the snow, one odd count at a time.",
                     "tags": ["japan", "tsugaru", "kogin", "sashiko", "indigo", "embroidery", "stitches", "winter", "craft", "blue", "calm", "day and night"]}, paint, PEAK, quality=76)
