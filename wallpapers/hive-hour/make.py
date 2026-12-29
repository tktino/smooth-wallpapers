"""Hive Hour: a hive woven of willow in an orchard. By day the bees come home with the apples; by night a lantern burns on the stand and they sleep.
  python3 -W ignore wallpapers/hive-hour/make.py <folder> [tall] [wide]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from willow import *

SIZE = dict(tall=(1082, 2342), wide=(2200, 1400))
# back: how far down the meadow begins. A row of trees: which, middle, foot, width, haze, blur. A hive: middle, feet, width of its picture, with basket and lantern
VIEW = dict(
    tall=dict(back=.392, far=[(i % 3, .03 + i * .12 + .01 * math.sin(i * 5), .372 + .002 * math.sin(i * 3), 92) for i in range(9)], mid=[((i + 1) % 3, -.02 + i * .21, .400, 168) for i in range(6)], near=[(0, .03, .437, 300, .05), (2, 1.0, .425, 250, .10)], hives=[(.533, .5045, 1021, True)], blades=[(8, 118, 74, 1), (118, 168, 40, 1)], at=.512),
    wide=dict(back=.442, far=[(i % 3, .01 + i * .062 + .005 * math.sin(i * 5), .421 + .003 * math.sin(i * 3), 96) for i in range(17)], mid=[((i * 2 + 1) % 3, x, .454, 176) for i, x in enumerate((.10, .20, .335, .435, .545, .80, .885, .965))], near=[(0, .055, .566, 380, .03), (2, .975, .542, 320, .07)], hives=[(.345, .497, 320, False), (.665, .597, 800, True)], blades=[(12, 158, 26, 8), (175, 296, 84, 1), (300, 362, 14, 7)], at=.594))


def hive(night, full=True, k=7):
    s = Basket(190, 120, k=k, seed=7, pad=4); at = (68, 58, 0); tl = 9
    prof = smooth([(3, -52), (16, -49), (29, -40), (38, -26), (42.5, -9), (44, 8), (43, 22), (41, 30)], 14); s.rev(prof, "brown", at, tilt=tl, n=26, row=7, curve=False); p, d, g = even(prof, 6.6)
    for i, (r, y) in enumerate(p): s.hoop(r + .6, y, ("honey", "#C98A3C", "#B8742E") if i in (4, 9) else ("honey", "honey", "#C98A3C") if i % 2 else ("honey", "#E9B568", "honey"), 4.1, at, tilt=tl)
    s.hoop(5, -54, ("brown", "honey", "brown"), 2.8, at, tilt=tl)
    s.sheet(np.array([(55, 88), (55, 79), (57, 74), (62, 70.5), (68, 69.5), (74, 70.5), (79, 74), (81, 79), (81, 88), (55, 88)], float), hue("dark") * .5, .6, z=50.4); s.plait([(53.6, 89, 50), (53.6, 79, 50.6), (56, 73, 51), (61.5, 69, 51), (68, 67.8, 51), (74.5, 69, 51), (80, 73, 51), (82.4, 79, 50.6), (82.4, 89, 50)], 3.6, ("brown", "honey", "brown"))
    s.sheet(cushion(12, 89, 124, 98, 1.6), "wood", 3, z=44, kind="wood"); s.sheet(cushion(14, 97, 122, 101, 1), "#8F5C31", 1, z=42, kind="wood"); [s.rod([(x, 98, z), (x - (68 - x) * .04, 110.5, z)], [4, 3.4], "#A8703C" if z > 20 else "#6E4524") for x, z in ((24, 38), (112, 38), (40, 10), (97, 10))]
    if not full: return s.picture()
    # ---- a basket of apples
    b = (147, 90.5, 30); [s.apple(147 + x, 74.5 + y, 8.4, c, z + 24, leaf) for x, y, z, c, leaf in ((2, -3, 4, "#D9A23A", False), (-13, 1, 8, "red", False), (14, 1, 8, "#C2412E", True), (-5, 4, 18, "#C93B2B", True), (8, 4, 17, "red", False))]
    s.wrap([(125, 74.5), (131, 56.5), (147, 48.5), (163, 56.5), (169, 74.5)], 2.6, "brown", z=[28, 22, 20, 22, 28], th=1.4); s.rev([(24.5, -12), (24, -2), (21, 10), (17, 16), (10, 18)], bands("white", "blue", "blue", "white", "blue", "blue", "blue"), b, tilt=20, n=20, row=5.6, deep=.8, inner="blue", core=False); s.hoop(25, -13, "honey", 3.2, b, tilt=20, deep=.8)
    # ---- the lantern
    x = 27; s.sheet(cushion(x - 6, 85, x + 6, 89.6, 1), "brown", 2, z=53, kind="wood"); s.bead(x, 79, 5.2, "yellow" if night else "#E9D9A8", .6, z=52); [s.rod([(x + q, 87, 56 if abs(q) < 5 else 53), (x + q * .95, 73, 56 if abs(q) < 5 else 53)], .9, "brown") for q in (-5.6, 0, 5.6)]; s.hoop(5.4, 0, "brown", 1.6, (x, 73, 52), tilt=20); s.bent([(x - 4, 72), (x, 64.5), (x + 4, 72)], .9, "brown", z=53)
    for u, v, t, q, z, o in (((92, 85.6, 178, .36, 60, .1), (103, 86.2, 8, .33, 60, .1)) if night else ((97, 60, 214, .52, 66, 1), (40, 58, -34, .48, 66, .8), (108, 80, 150, .44, 66, 1), (60, 46, 78, .38, 66, .9), (142, 26, 188, .30, 40, 1))): s.bee(u, v, t, q, z, o)
    return s.picture()


def tree(seed, apples):
    g = np.random.default_rng(seed); s = Basket(100, 120, k=4.5, seed=seed, pad=6); s.rod([(50, 118, -20), (49, 70, -20)], [5, 3.6], "brown"); s.rod([(50, 86, -20), (66, 64, -20)], [3, 2], "brown")
    for x, y, r in ((50, 38, 30), (28, 52, 20), (73, 51, 21)): s.ball(x, y, r, "green" if x == 50 else "#467F40", z=0 if x == 50 else -8, n=18, row=7, turn=g.uniform(-30, 30))
    if apples: [s.apple(x, y, 3.4, "red", s.top(x, y) + .5) for x, y in zip(g.uniform(20, 82, 11), g.uniform(20, 66, 11)) if s.top(x, y) > 0]
    return s.picture()


def scene(name, night, parts):
    """The picture, what stands in front of the clock, and how near everything is."""
    full, small, TR = parts; V = VIEW[name]; W, H = SIZE[name]; back = V["back"]; f_ = back / .392; g = np.random.default_rng(3); X = np.arange(W) / W; Y = np.arange(H) / H; U = np.arange(W) / 1082
    pick = lambda st: np.stack([np.interp(Y, [a * f_ for a, _ in st], [int(c[i:i + 2], 16) for _, c in st]) for i in (1, 3, 5)], -1)[:, None]
    sky = np.repeat(pick([(0, "#070C24"), (.2, "#0F1A40"), (.3, "#213261"), (.36, "#33477A")] if night else [(0, "#1B5C93"), (.2, "#2A70A2"), (.25, "#3A80AB"), (.31, "#86B8C6"), (.36, "#CFE0CF")]), W, 1).astype(np.float32)
    if night:
        for _ in range(round(46 * W * H / 2534044)): x, y = g.integers(4, W - 4), int(g.uniform(.01, .31 * f_) * H); sky[y - 1:y + 1, x - 1:x + 1] += g.uniform(50, 150)
    else:
        a, b = (9, 3) if H > W else (5, 7); c = sum(np.asarray(Image.fromarray(g.normal(0, 1, (a * 2 ** o, b * 2 ** o)).astype(np.float32)).resize((W, H), 3)) / 1.7 ** o for o in range(4)); sky += (np.clip(c - .5, 0, 2) * 9 * np.interp(Y, [.0, .24 * f_, .3 * f_, .36 * f_], [.2, .35, 1, 1])[:, None])[..., None]
    A, M, D, rim = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32); n1 = soft(g.normal(0, 1, (H, W)).astype(np.float32), 1) * 2.2; n2 = np.asarray(Image.fromarray(g.normal(0, 1, (H // 7, W // 3)).astype(np.float32)).resize((W, H), 3))

    def ground(q, c, edge, z):
        m = np.clip((Y[:, None] * H - q[None] * H) / edge, 0, 1); A[:] = A * (1 - m[..., None]) + np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * m[..., None]; M[:] = np.maximum(M, m); D[:] = D * (1 - m) + z * m

    def put(q, x, y, w, haze=0., blur=0, z=.2, moon=0.):
        """x: middle, y: foot of the picture. moon: light on its right side."""
        q = q.resize((round(w), round(q.height * w / q.width)), 1); v = np.asarray(q).astype(np.float32); a = v[..., 3] / 255; c = v[..., :3] * (1 - haze) + np.array([150, 184, 176]) * haze
        if blur: c = np.dstack([soft(c[..., i] * a, blur) for i in range(3)]); a2 = soft(a, blur); c = c / np.maximum(a2, .02)[..., None]; a = a2
        e = max(2, round(w * .016)); r = np.clip(a - soft(np.pad(a, ((0, 0), (0, e)))[:, e:], max(1, e // 2)), 0, 1) * moon; r[:, round(.60 * r.shape[1]):] *= .5
        x0, y0 = round(x * W - w / 2), round(y * H - q.height); xs, ys, xe, ye = max(0, x0), max(0, y0), min(W, x0 + q.width), min(H, y0 + q.height); sl, of = (slice(ys, ye), slice(xs, xe)), (slice(ys - y0, ye - y0), slice(xs - x0, xe - x0)); a = a[of]
        A[sl] = A[sl] * (1 - a[..., None]) + c[of] * a[..., None]; M[sl] = np.maximum(M[sl], a); D[sl] = D[sl] * (1 - a) + z * a; rim[sl] = rim[sl] * (1 - a) + r[of]

    def shadow(x, y, rx, ry, k): d = ((X[None] - x) * W / rx) ** 2 + ((Y[:, None] - y) * H / ry) ** 2; A[:] = A * (1 - k * np.exp(-d * 1.6))[..., None]
    ground((.322 - .022 * np.cos((X - .72) * 4.2) + .004 * np.sin(U * 17)) * f_, "#7FA79A", 2, .06); ground((.350 + .010 * np.sin(U * 5 + 1) + .002 * np.sin(U * 23)) * f_, "#5F9068", 2, .10)
    for i, x, y, w in V["far"]: put(TR[i], x, y, w, .46, 1, .16)
    ground((.366 + .004 * np.sin(U * 6)) * f_, "#6E9C52", 3, .18)
    for i, x, y, w in V["mid"]: shadow(x + 32 / W, y, w * .36, 9, .35); put(TR[i], x, y, w, .22, 1, .26)
    # ---- mown in broad bands that run to the back
    yy = np.clip((Y[:, None] - back) / (1 - back), 0, 1); far = 1 / (.10 + yy); u = (U[None] - .40 * W / 1082) * far * 1.05 + .35 * np.sin(far * .35); mown = .5 + .5 * np.tanh(2.2 * np.sin(u * 3.2 + .6)); base = np.stack([np.interp(yy, [0, .12, .5, 1], v) for v in ((122, 86, 58, 42), (160, 126, 96, 74), (82, 62, 50, 42))], -1)
    grass = base * (1 + .13 * (mown - .5) * np.interp(yy, [0, .25, 1], [1.6, 1.1, .8]))[..., None] * (1 + .030 * n1 + .020 * n2)[..., None]; m = np.clip((Y[:, None] - back - .004 * np.sin(U * 5 + 2)[None]) * H / 4, 0, 1); A[:] = A * (1 - m[..., None]) + grass * m[..., None]; M[:] = np.maximum(M, m); D[:] = D * (1 - m) + (.24 + .66 * yy ** .6) * m
    for i, x, y, w, haze in V["near"]: shadow(x + .025, y, w * .5, 16, .4); put(TR[i], x, y - .001, w, haze, 0, .40, .35)
    glow = []
    for x, y, w, whole in V["hives"]:
        q = full if whole else small; h = q.height * w / q.width; left = x * W - w / 2; at = lambda v: (left + (v + 4) / 198 * w) / W; shadow(at(76), y - .002, w * .33, 21 * w / 1021, .62)
        if whole: shadow(at(148), y - .006, w * .15, 18 * w / 1021, .55); glow.append((at(27) * W, y * H + (79 - 110.5) / 128 * h, w / 1021))
        put(q, x, y + 9.5 / 128 * h / H, w, 0 if whole else .10, 0, .58 if whole else .44, 1. if whole else .6)
    # ---- long grass at the feet: it runs out unevenly, a few tufts farther down
    k = 6; s = Basket(W / k, 66, k=k, seed=11, pad=2)
    for a, b, n, wild in V["blades"]:
        for x in g.uniform(a, b, n):
            y = 27 + 5 * math.sin(x * .13) + 2.5 * math.sin(x * .37 + 1) + abs(g.normal(0, 4.2)) + (g.uniform(-1.5, .4) * wild if wild > 1 else 0)
            for _ in range(int(g.integers(1, 4))): t = x + g.normal(0, 1.5); v = g.uniform(5, 12) * .85; o = g.normal(0, 2.8); s.bent([(t, y + g.uniform(-.8, .8)), (t + o * .3, y - v * .6), (t + o, y - v)], [.3, .62, .22], g.choice(["#5E9447", "#4E8240", "#77A653", "#6B9A4B"]), z=float(g.uniform(0, 5)))
    put(s.picture(), .5, V["at"] + 40 / H * 5.2, W + 4 * k, z=.64)
    if not night: out = sky * (1 - M[..., None]) + A * M[..., None]
    else:
        gl, halo = np.zeros((H, W)), np.zeros((H, W))
        for lx, ly, q in glow: d = np.hypot(np.arange(W)[None] - lx, (np.arange(H)[:, None] - ly) * 1.05) / q; gl += np.exp(-d / 120) * 1.25 + .30 * np.exp(-d / 330); halo += np.exp(-(d / 17) ** 2) * .9 + np.exp(-d / 42) * .42
        out = sky * (1 - M[..., None]) + A * (np.array([.17, .24, .44]) + gl[..., None] * np.array([1.15, .78, .36]) + rim[..., None] * np.array([.62, .72, .92])) * M[..., None] + halo[..., None] * np.array([255, 190, 85])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8)), M, D


def white(im, a, b):
    """How white stands on the rows from a to b."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v @ [.2126, .7152, .0722] + .05); return "least %.2f, under 4.5: %.2f %%" % (c.min(), (c < 4.5).mean() * 100)


def out(folder, names):
    TR = [tree(i, i != 1) for i in (1, 2, 3)]; parts = {n: (hive(n), hive(n, False), TR) for n in (False, True)}
    for n in names:
        got = {i: scene(n, i == 3, parts[i == 3]) for i in (1, 3)}; h = SIZE[n][1]; top = min(int(np.argmax((q[1] > .2).sum(1) > 2)) / h for q in got.values()); peak = round(top - .0255, 3); print(n, "top %.4f peak %.3f" % (top, peak), *("| %s: clock %s; below %s" % (w, white(got[i][0], .04, peak), white(got[i][0], .65, 1)) for i, w in ((1, "day"), (3, "night"))))
        e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, near) in got.items(): im.save(f"{folder}/{n}-{i}.webp", quality=88, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=86, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEW] or list(VIEW))
