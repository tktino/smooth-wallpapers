"""One Leg Up: a flamingo wound from pink chenille stems stands on its one leg on the table, beside it the jar of stems it came from. By night a small lamp, of stems too, burns for it. On the wide picture a second one stands across from it.
  python3 -W ignore wallpapers/one-leg-up/make.py <folder> [tall] [wide]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from stems import *
from PIL import ImageFilter

SIZE = dict(tall=(1082, 2342), wide=(2200, 1400))
# edge: where the table begins. calm: from here down the table is one even ground. A thing: which, middle, foot, width of its picture
VIEW = dict(
    tall=dict(edge=.447, calm=(.56, .66), reach=1., things=(("lamp", .165, .492, 330), ("jar", .835, .497, 318), ("bird", .485, .553, 572))),
    wide=dict(edge=.450, calm=(.60, .67), reach=1.7, things=(("jar", .235, .570, 300), ("bird", .560, .570, 335), ("lamp", .715, .576, 326), ("loose", .105, .556, 290), ("turned", .390, .596, 380), ("beads", .845, .552, 220))))


def bird(turned=False):
    s = Wire(130, 170, k=7, seed=5, pad=8); hot, pale, deep = "#FF4F8E", "#FF86AE", "#E8306F"; s.mirror = 130 if turned else None; X = lambda x: 130 - x if turned else x
    for d in ([(92, 52), (112, 40), (124, 46), (116, 58), (94, 62)], [(92, 58), (114, 58), (122, 68), (110, 74), (92, 68)]): s.bend(d, 4.4, hot, z=-6)
    s.stem([(78, 80, -6), (82, 106, -8), (66, 122, -6), (74, 126, -6)], 3.4, deep); s.stem([(66, 80, 2), (66, 120, 2), (65, 154, 2)], 3.6, deep, ends=(1, 0)); s.spiral(62, 157, 24, 4.4, "yellow", z=-2, sy=.34, out=180)
    s.coil([(3, -36), (13, -31), (21, -18), (24, 0), (20, 16), (12, 28), (3, 36)], 5.2, hot, at=(72, 64, 0), turn=-82, tilt=8); s.spiral(78, 62, 19, 4.6, lambda v: pale if v < 1.6 else deep, z=24, sy=.80, sx=1.25, out=20)
    s.twist([(44, 66), (34, 58), (31, 46), (39, 35), (50, 26), (52, 13), (43, 4), (32, 7)], 5.4, (hot, pale), z=[8, 10, 12, 12, 12, 12, 12, 12]); s.spiral(32, 12, 10.5, 4.6, hot, z=16, out=0, up=2); s.bend([(24, 14), (16, 18), (13, 25)], 4.4, "white", z=[16, 16, 15]); s.bend([(13, 25), (12.5, 30), (15, 34)], [4.2, 3.6, 2.4], "black", z=15); s.wood(X(32), 10, 2.9, "black", z=24, hole=False)
    return s.picture()


def lamp():
    s = Wire(100, 140, k=6, seed=8, pad=8); s.spiral(50, 130, 30, 5, "teal", z=-4, sy=.32, out=0); s.twist([(50, 128), (50, 60)], 5, ("teal", "blue"), z=0); s.coil([(13, -26), (20, -10), (31, 8), (38, 22)], 5.2, lambda j, P: "orange" if j in (0, 6) else "yellow", at=(50, 36, 10), tilt=-8, curve=False, seam=0); s.wood(50, 5, 5, "wood", z=14, hole=False); return s.picture()


def jar():
    s = Wire(110, 170, k=7, seed=4, pad=8)
    for i, (x, c, l, y) in enumerate(((30, "purple", -16, 14), (40, "lime", -8, 2), (50, "red", -3, 20), (60, "yellow", 4, 0), (70, "sky", 11, 12), (80, "orange", 18, 24), (35, "teal", -1, 34), (65, "pink", 6, 34), (76, "green", 3, 38))):
        P = smooth([(x * .8 + 10 - l * .2, 154), (x * .9 + 5, 110), (x + l * .5, 64), (x + l, y)], 14); s.stem(np.c_[P, np.full(len(P), float(i % 3 * 7 - 8))], 4., c, ends=(1, 2 if i in (1, 4, 6) else 1))
    s.spiral(20, 8, 11, 4.2, "purple", z=-6, out=60); im = s.picture().convert("RGBA")
    # ---- the glass
    Y, X = np.mgrid[0:im.height, 0:im.width] / s.k - s.o; x0, x1, y0, y1 = 16, 94, 70, 163; cx, rx = (x0 + x1) / 2, (x1 - x0) / 2; neck = np.interp(Y, [y0, y0 + 5, y0 + 12, y0 + 20], [.90, .88, .90, 1.]); u = np.abs(X - cx) / (rx * neck); bot = y1 - 3 + 4 * np.sqrt(np.clip(1 - u ** 2, 0, 1)); e = np.clip((1 - u) * rx, 0, 99); bar = lambda x, w, a, b: np.exp(-((X - x) / w) ** 2) * np.clip((Y - a) / 8, 0, 1) * np.clip((b - Y) / 10, 0, 1)
    a = (.09 + .55 * np.exp(-e / 1.1) + .16 * np.exp(-e / 6) + .42 * bar(x0 + 11, 2.2, 88, 146) + .18 * bar(x1 - 9, 1.4, 92, 140) + .30 * np.exp(-((bot - Y) / 1.6) ** 2) + .14 * np.exp(-((bot - Y - 6) / 1.2) ** 2)) * ((u < 1) & (Y > y0) & (Y < bot)); q = np.sqrt(((X - cx) / (rx * .92)) ** 2 + ((Y - y0) / 4.6) ** 2)
    a = np.clip(soft(np.maximum(a, .62 * np.exp(-6 * ((q - 1) * rx / 6) ** 2) * (q < 1.3)).astype(np.float32), 1), 0, .85); im.alpha_composite(Image.fromarray(np.dstack([np.full(a.shape, v, np.uint8) for v in (222, 240, 244)] + [np.uint8(a * 255)]))); return im


def loose():
    """Three stems that were left over."""
    s = Wire(120, 34, k=7, seed=6, pad=6); s.bend([(4, 26), (40, 21), (80, 24), (114, 16)], 4, "lime", z=0, ends=(1, 2)); s.bend([(16, 10), (50, 16), (92, 30)], 4, "orange", z=6, ends=(2, 1)); s.spiral(97, 28, 14, 3.8, "orange", z=5, sy=.42, out=200); return s.picture()


def beads():
    s = Wire(80, 30, k=7, seed=9, pad=6); [s.wood(x, y, r, c, z=0, hole=False) for x, y, r, c in ((14, 18, 8, "red"), (34, 21, 6.4, "yellow"), (66, 19, 7.2, "wood"))]; s.button(51, 25, 8, "sky", z=0, sy=.42); return s.picture()


def scene(name, night, parts):
    """The picture, what stands in front of the clock, and how near everything is."""
    V_ = VIEW[name]; W, H = SIZE[name]; edge, calm = V_["edge"], V_["calm"]; g = np.random.default_rng(3); X = np.arange(W)[None]; Y = np.arange(H) / H; col = lambda stops, y: np.stack([np.interp(y, [a for a, _ in stops], [int(c[i:i + 2], 16) for _, c in stops]) for i in (1, 3, 5)], -1)[:, None]
    n = np.asarray(Image.fromarray(g.normal(0, 1, (H // 5, W // 5)).astype(np.float32)).resize((W, H), 3)); n1 = soft(g.normal(0, 1, (H, W)).astype(np.float32), 1); on = np.clip((Y[:, None] - edge) * H / 3 + .5, 0, 1) * np.ones((1, W)); wall = col([(0, "#17586A"), (edge * .5, "#1D6777"), (edge, "#2C8290")], Y); table = col([(edge, "#9A4668"), (edge + .07, "#83375A"), (calm[0], "#6E2D50"), (1, "#672A4B")], Y)
    A = (wall * (1 - on[..., None]) + table * on[..., None]) * (1 + .010 * n + .016 * n1)[..., None]; A *= (1 - .25 * np.exp(-np.abs(Y - edge) * H / 16) * (Y < edge))[:, None, None]; M = on.copy(); near = np.clip((Y - edge) / (1 - edge), 0, 1); D = np.where(Y[:, None] < edge, .05, .22 + .68 * near[:, None] ** .6) * np.ones((1, W)); glow = []

    def put(q, x, y, w, flat=False):
        """x: middle, y: foot of the picture; its shadow falls to the right and back."""
        q = q.resize((round(w), round(q.height * w / q.width)), 1); v = np.asarray(q).astype(np.float32); a = v[..., 3] / 255; x0, y0 = round(x * W - w / 2), round(y * H - q.height)
        def lay(p, X0, Y0, f_):
            ys, xs, ye, xe = max(0, Y0), max(0, X0), min(H, Y0 + p.shape[0]), min(W, X0 + p.shape[1])
            if ys < ye and xs < xe: f_((slice(ys, ye), slice(xs, xe)), (slice(ys - Y0, ye - Y0), slice(xs - X0, xe - X0)))
        if not flat:
            h2 = round(q.height * .20); pad = 30; big = Image.new("L", (q.width + h2 * 5, h2 + 2 * pad)); big.paste(Image.fromarray(np.uint8(a * 255)).resize((q.width, h2), 1), (20, pad)); sh = np.asarray(big.transform(big.size, Image.AFFINE, (1, 2., -2. * (h2 + pad), 0, 1, 0), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9))) / 255.
            def dark(sl, of): A[sl] *= (1 - (.15 if night else .42) * sh[of] * on[sl])[..., None]
            lay(sh, x0 - 20, y0 + q.height - h2 - pad - round(.05 * w), dark)
        d = ((X - x * W) / (w * .40)) ** 2 + ((np.arange(H)[:, None] - (y * H - w * .07)) / (w * (.045 if flat else .075))) ** 2; A[:] = A * (1 - .5 * np.exp(-d * 1.4) * on)[..., None]
        def over(sl, of): k = a[of]; A[sl] = A[sl] * (1 - k[..., None]) + v[of][..., :3] * k[..., None]; M[sl] = np.maximum(M[sl], k); D[sl] = D[sl] * (1 - k) + (.30 + .5 * (y - edge) / .1 * .3) * k
        lay(v, x0, y0, over); return y0
    for which, x, y, w in V_["things"]:
        put(parts[which], x, y, w, which in ("loose", "beads"))
        if which == "lamp": glow.append((x * W, y * H - .758 * w, w / 330))
    if night:
        light = np.zeros((H, W)); shade = np.zeros((H, W)); bulb = np.zeros((H, W))
        for lx, ly, q in glow: dx, dy = (X - lx) / q, (np.arange(H)[:, None] - ly) / q; d = np.hypot(dx, dy) / V_["reach"]; cone = np.clip((dy + 10) / 60, 0, 1) * np.exp(-(dx / (150 * V_["reach"] + .9 * np.clip(dy, 0, 900))) ** 2); light += 1.25 * np.exp(-d / 230) * (.35 + .65 * cone) + .72 * np.exp(-d / 480); shade += np.exp(-((dx / 125) ** 2 + ((dy + 75) / 85) ** 2) ** 2); bulb += np.exp(-((dx / 105) ** 2 + ((dy - 6) / 18) ** 2))
        # ---- the light ends before the names begin: from calm on the table lies in even dark
        t = np.clip((Y - (calm[0] - .06)) / (calm[1] - calm[0] + .04), 0, 1); light = light * (1 - .93 * t * t * (3 - 2 * t))[:, None]
        A = A * (np.array([.16, .20, .38]) + light[..., None] * np.array([1.25, .86, .46]) + shade[..., None] * np.array([.75, .52, .22])) + (bulb * 95)[..., None] * np.array([1, .78, .42])
    return Image.fromarray(A.clip(0, 255).astype(np.uint8)), M, D


def white(im, a, b):
    """How white stands on the rows from a to b, and how even they are."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v @ [.2126, .7152, .0722] + .05); return "least %.2f, most %.2f, under 4.5: %.2f %%" % (c.min(), c.max(), (c < 4.5).mean() * 100)


def out(folder, names):
    parts = dict(bird=bird(), turned=bird(True), lamp=lamp(), jar=jar(), loose=loose(), beads=beads())
    for n in names:
        got = {i: scene(n, i == 3, parts) for i in (1, 3)}; h = SIZE[n][1]; top = int(np.argmax((got[1][1] > .2).sum(1) > 2)) / h; peak = round(top - .0255, 3); print(n, "top %.4f peak %.3f" % (top, peak), *("| %s: clock %s; names %s" % (w, white(got[i][0], .03, peak), white(got[i][0], .66, .96)) for i, w in ((1, "day"), (3, "night"))))
        e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, near) in got.items(): im.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEW] or list(VIEW))
