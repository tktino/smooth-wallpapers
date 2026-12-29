"""Ripple Pond: a duck and two ducklings on a pond, crocheted throughout. The stitches are those of the Crochet icons (tools/styles/crochet.py): each one a V of twisted yarn, laid row by row.
  python3 -W ignore wallpapers/ripple-pond/make.py <folder for the pictures> [tall] [wide] [size, 1 is full]
The peaks it prints belong in wallpaper.json. One unit is ten points of the full picture."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image
import crochet as c

SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}; FINE = 1.3      # worked a little larger, then brought to size
W, H = 3.5, 2.75                                                     # a stitch of the ground, and its row
VIEW = dict(
    tall=dict(seed=4, sky=62, far=91, near=100, calm=126, sun=(81, 81.5, 7), moon=(83, 75.6, 5.8), hills=((88, 4.6, 64, 20), (90.5, 3, 46, -8)),
        ducks=((48.5, 91.6, .97), (77, 94.8, .58), (91.6, 95.4, .52)), reeds=((9.4, 100, 71, 1), (14.2, 101, 78, .5)), lilies=((21.5, 98.9, 1.),)),
    wide=dict(seed=9, sky=31, far=57, near=66, calm=92, sun=(62, 49.5, 7), moon=(62, 44.8, 5.8), hills=((54, 5.4, 96, 34), (56.5, 3.4, 70, 58)),
        ducks=((146, 57.6, .97), (174.5, 60.8, .58), (189, 61.4, .52)), reeds=((207, 66, 44, -.6), (212, 67, 40, -1), (202.5, 67, 50, .4), (9, 67, 46, 1), (13.5, 67, 52, .5)), lilies=((27, 67.5, 1.), (104, 70, .85))))
rgb = lambda v: np.array([int(c.C_.get(v, v).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]); code = lambda v: "#%02X%02X%02X" % tuple(int(255 * min(1, max(0, q)) + .5) for q in v)


def among(stops, t):
    """A color between several, as yarn that changes from row to row."""
    f = np.linspace(0, 1, len(stops)); a = np.array([rgb(v) for v in stops]); return code([np.interp(t, f, a[:, i]) for i in range(3)])


def paint(name, night, size=1.):
    V = VIEW[name]; w_, h_ = (v / 10 for v in SIZE[name]); k = 10 * size * FINE; s = c.Work(w_, h_, k, seed=V["seed"]); depth = np.full((s.h, s.w), .04, np.float32); front = np.zeros((s.h, s.w), np.float32); was = s.z.copy()
    dim = lambda v, by=(.50, .52, .66): code(rgb(v) * by + (0, .01, .03)) if night else v
    def done(z, stands=True):                                # what was just laid down: how near it is, and whether it stands before the clock
        nonlocal was
        new = s.z != was; depth[new] = z; front[new] = stands; was = s.z.copy()

    def field(y0, y1, z, col, amp=0, per=18, ph=0, deep=.5):
        """Rows to and fro; with amp they go up and down as ripple stitch does."""
        n = np.array([0, 0, 1.]); Y, X = np.mgrid[0:s.h, 0:s.w] / k; m = (Y > y0 - amp * np.abs(np.sin(np.pi * (X + ph) / per)) + .6) & (Y < y1) & (s.z < z - .4); s.z[m] = z - .4; s.n[m] = (0, 0, 1); s.c[m] = c.hue(col(0)) * (deep + .06); f = lambda x: -amp * abs(math.sin(math.pi * (x + ph) / per))
        for j in range(int((y1 - y0) / H) + 1):
            for i in range(int((w_ + 8) / W) + 1): x = -4 + (i + .5 * (j % 2)) * W; a = c.unit(np.array([1., (f(x + .3) - f(x - .3)) / .6, 0])); s.stitch(np.array([x, y0 + j * H + f(x), z + .02 * j]), a, np.array([a[1], -a[0], 0]), n, W, H * 1.02, c.hue(col(j)), deep)

    # ---- the sky: even behind the digits; below them it grows light, row by row, toward the hills
    low = V["hills"][0][0]
    def sky(j):
        y = -3 + j * H; t = np.clip((y - V["sky"]) / (low - 5 - V["sky"]), 0, 1)
        if night: return among(("#15203F", "#1B2A52", "#2B3E6C"), t) if (j // 4) % 2 or t > 0 else "#131D3B"
        return among(("#386F86", "#5590A0", "#8FB3A8", "#DDC49A", "#EDB98A"), t) if (j // 4) % 2 or t > 0 else "#366B82"
    field(-3, V["near"], -8, sky, deep=.80); done(.04, False)
    # ---- sun or moon, worked in a finer yarn and sewn on
    x, y, r = V["moon" if night else "sun"]; s.disc(x, y, r, "#F6EDD2" if night else "gold", z=-6.2 if night else -7, up=1.5, w=2.5, h=1.95)
    if not night:
        for i in range(12):
            t = 2 * math.pi * i / 12 + .001
            if math.sin(t) < .3: s.yarn([(x + a * math.cos(t), y + a * math.sin(t)) for a in (r + 1.5, r + 2.8, r + 4.1 - .9 * (i % 2))], "#F0B24A", .72, z=-6.6)
    done(.06)
    # ---- two hills, and the far side of the pond
    for (y, a, per, ph), z, cols, near in zip(V["hills"], (-4.4, -2.6), (("#7FA876", "#8BB27C"), ("#4F8C62", "#589568")), (.12, .18)): field(y, y + 14, z, lambda j: dim(cols[(j // 2) % 2]), a, per, ph); done(near)
    field(V["far"], V["near"] + 6, -1, lambda j: dim(among(("#A9D3C2", "#6FB6AE", "#4A9C9E"), min(1, j / 4))), 1.2, 13.5, 3); done(.26)

    # ---- reeds, their feet in the water
    for x, y, top, lean in V["reeds"]:
        e = (x + 2.6 * lean, top); s.cord([(x, y + 3), (x + .6 * lean, (y + top) / 2), e], .95, dim("leaf"), z=8, w=2.5, h=2); q = (e[1] + 4.5, e[1] + 11); at = lambda v: x + 2.6 * lean * ((y - v) / (y - top)) ** 1.5; s.cord([(at(q[0]), q[0]), (at(q[1]), q[1])], 1.9, dim("#8E5438"), z=9, w=2.6, h=2.1)
        for d, u in ((-1, .55), (1, .38)): m = y - (y - top) * u; s.slab(c.smooth([(x, y + 3), (x + d * 1.4, m + 7), (x + d * 4.6, m), (x + d * 2.6, m + 8), (x + 1., y + 3), (x, y + 3)], 6), dim("#86A957" if d > 0 else "#6B9148"), .9, z=6.5 + d * .8, w=2.5, h=2, lean=d * 14)
    done(.42)
    # ---- the ducks
    for i, (x, y, q) in enumerate(V["ducks"]):
        K = dict(w=max(2.5, 3.2 * q), h=max(2., 2.5 * q)); z = 4 if i == 0 else 6; feather = dict(by=(.70, .70, .76)) if i == 0 else dict(by=(.66, .60, .56)); body, wing = (dim(v, **feather) for v in (("cream", "tan") if i == 0 else ("gold", "#D08A3C")))
        s.rev([(0, -15 * q), (6 * q, -13 * q), (9.6 * q, -5 * q), (9.4 * q, 4 * q), (5.5 * q, 11 * q), (1.8 * q, 17 * q), (0, 18 * q)], body, (x, y, z), turn=-80, wide=.95, **K); s.ball(x - 11 * q, y - 13 * q, 6.6 * q, body, z=z + 1, **K); s.cord([(x - 10 * q, y - 9 * q), (x - 9 * q, y - 3 * q)], 5 * q, body, z=z, ends=(0, 0), **K)
        s.cord([(x - 16 * q, y - 12 * q), (x - 21 * q, y - 11 * q)], [2.8 * q, 2.2 * q], dim("red" if i == 0 else "orange", (.72, .62, .62)), z=z + 2, w=2.3, h=1.8); s.slab([(x - 3 * q, y - 4 * q), (x + 4 * q, y - 7 * q), (x + 13 * q, y - 6 * q), (x + 9 * q, y + 1 * q), (x + 2 * q, y + 3 * q), (x - 3 * q, y)], wing, 2, z=z + 9.6 * q, lean=-8, **K)
        if night: s.yarn([(x - 15.4 * q, y - 14.4 * q), (x - 13.6 * q, y - 13 * q), (x - 11.6 * q, y - 14.4 * q)], "dark", .42 if i == 0 else .34, on=1.)
        else: a, b = x - 13.2 * q, y - 14.4 * q; s.bead(a, b, 1.15 * q if i == 0 else 1.35 * q, z=s.under(a - 1.2 * q, b - 1.2 * q, a + 1.2 * q, b + 1.2 * q))
    done(.50)
    # ---- the pond comes toward us in ripples; farther down it lies still, behind the icons
    n = V["near"]; tone = ("#63B0AA", "#4A9CA0", "#3B8B94", "#317C89", "#2C7180", "#296A79", "#266473"); end = V["calm"]
    for i, (y, z, per, ph) in enumerate(((n, 13, 13.5, 0), (n + 8.5, 15, 15, 5), (n + 17.5, 17, 16.5, 1))): field(y, y + 14, z, lambda j: dim(among(tone[i:i + 2], min(1, j / 2.5))), 2.9, per, ph); done(.60 + .06 * i)
    field(end + 1, h_ + 4, 18.6, lambda j: dim(among(tone[3:], min(1, j / 24))), 2.2, 18.03, 8, deep=.66); done(.80)
    # ---- water lilies: open by day, closed by night
    for x, y, q in V["lilies"]:
        o = s.under(x - 7 * q, y - 2, x + 7 * q, y + 2) + .3; s.slab(c.oval(x + .6 * q, y + 1.2, 8.6 * q, 2.7 * q), dim("#7FA24C"), 1.1, z=o, w=2.5, h=1.9)
        for a, l in (((-28, 5.2), (28, 5.2), (0, 6)) if night else ((-74, 6), (74, 6), (-42, 6.6), (42, 6.6), (0, 6.6), (-20, 4.8), (20, 4.8))): t = math.radians(a); s.cord([(x + v * l * q * math.sin(t), y - .4 - v * l * q * math.cos(t) * .92) for v in (.05, .55, 1)], [1.1 * q, 1.75 * q, .6 * q], dim("#F0A9A0" if abs(a) > 25 else "#F8D3C4", (.70, .62, .72)), z=o + 2.2 - abs(a) / 90, w=2.3, h=1.8)
        if not night: s.ball(x, y - 1.6 * q, 1.7 * q, "gold", z=o + 3.6, w=1.9, h=1.5)
    done(.66)
    if night:                                                # its light, sewn on the ripples
        for i in range(8): y = n + .5 + 3.6 * i; l = (1.8, 3.4, 2.4, 4.2, 2., 3.2, 2.2, 1.4)[i]; x = V["moon"][0] + (0, 1.4, -1.2, .8, -1.6, 1, -.6, .4)[i]; s.yarn([(x - l, y), (x, y - .7), (x + l, y)], "#E9DFC6", .5, on=1.2)
        done(.66)
    v, _ = s.light(); Y, X = np.mgrid[0:s.h, 0:s.w].astype(np.float32) / k
    if night: x, y, r = V["moon"]; d = np.maximum(np.hypot(X - x, Y - y) - r, 0); v = v + ((.30 * np.exp(-d / 3.2) + .13 * np.exp(-d / 10)) * np.where(depth < .05, 1, np.where(depth < .07, .06, np.where(depth < .3, .45, 0))))[..., None] * np.array([.92, .88, .74])
    still = np.clip((Y - end + 8) / 12, 0, 1)[..., None] * .42; mean = np.stack([c.soft(v[..., i].astype(np.float32), round(2.2 * k)) for i in range(3)], -1); v = v * (1 - still) + mean * still
    to = tuple(round(q * size) for q in SIZE[name]); lay = lambda a: np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).resize(to, Image.LANCZOS)); return Image.fromarray(lay(v)), lay(front) / 255., lay(depth) / 255.


def out(folder, names, size):
    """Pictures, what stands before the clock, and depth; every light says where its highest point is."""
    for n in names:
        got = {i: paint(n, i == 3, size) for i in (1, 3)}; h = got[1][1].shape[0]; tops = {i: int(np.argmax((q[1] > .5).sum(1) > 2)) / h for i, q in got.items()}; peak = round(min(tops.values()) - .046, 3); print(n, "highest", {i: round(v, 4) for i, v in tops.items()}, "peak", peak)
        e = int((peak + .27) * h); fade = 1 - c.step(e - .05 * h, e - 2, np.arange(e, dtype=np.float32))
        for i, (im, front, depth) in got.items(): im.save(f"{folder}/{n}-{i}.webp", quality=88, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(front[:e] * fade[:, None] * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=86, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": a = sys.argv[2:]; out(sys.argv[1], [q for q in a if q in VIEW] or list(VIEW), next((float(q) for q in a if q not in VIEW), 1.))
