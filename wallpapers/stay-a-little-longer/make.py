"""Stay a Little Longer: a big bear of dark walnut and a small one of light honey wood sit on a hill with their backs to us, the big one has its arm round the small one, and they watch the sun go down. By night it is the moon. Everything is carved from wood, the sun is a turned disc with its rings.
  python3 -W ignore wallpapers/stay-a-little-longer/make.py <folder> [tall] [wide]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from knife import *

# at: where the two sit, across and down; z: how large; sun: its middle across in units of the bears, its top, its radius; crest: the top of the hill; names: where the first row of names begins
VIEW = dict(tall=dict(size=(1082, 2342), at=(.488, .4135), z=.64, sun=(4., .260, 24.5), crest=.392, names=.62, peak=.235), wide=dict(size=(2200, 1400), at=(.700, .514), z=.62, sun=(4., .260, 24.5), crest=.472, names=.655, peak=.237))
# sky: colors down to the crest, by how far it is to there
P = dict(day=dict(sky=[(0, "#1F5A78"), (.36, "#266585"), (.60, "#2F7291"), (.70, "#4A8A9C"), (.84, "#9DB295"), (1, "#F2BC72")], disc="#F2B24A", hill=["#4E7747", "#2A5C44", "#174034", "#102E27"], big="#61392A", cub="#E3A54E", glow=(255, 190, 96), g=.44, sky_=.50, strong=.52, rim=(255, 200, 98), ra=1., sh=.46),
         night=dict(sky=[(0, "#0D1830"), (.36, "#12213F"), (.60, "#1B3154"), (.82, "#2A476A"), (1, "#41628A")], disc="#EFE6CC", hill=["#2C5557", "#1A3F47", "#102A33", "#0B1D26"], big="#58433A", cub="#B8935F", glow=(190, 212, 240), g=.24, sky_=.50, strong=.46, rim=(222, 234, 250), ra=.85, sh=.42))
hexa = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def split(im): v = np.asarray(im, np.float32); return v[..., :3], v[..., 3] / 255


class Scene:
    def __init__(s, view, part): s.v, s.p, s.part = VIEW[view], P[part], part; s.W, s.H = s.v["size"]; s.z = s.v["z"]; s.X = np.arange(s.W, dtype=np.float32)[None]; s.Y = np.arange(s.H, dtype=np.float32)[:, None]; s.ox, s.oy = (s.v["at"][0] - .5) * s.W / 10, (.5 - s.v["at"][1]) * s.H / 10; C_.update(disc=s.p["disc"], big=s.p["big"], cub=s.p["cub"])
    def bench(s): return Bench("bears", k=20, w=s.W / 10, h=s.H / 10, pad=6, view=rot(x=7), scale=1.)
    def cut(s, im): return im.crop((60, 60, 60 + s.W, 60 + s.H))
    def small(s, a): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((s.W + 120, s.H + 120), Image.BOX), np.float32)[60:60 + s.H, 60:60 + s.W]
    def down(s, f): return (.5 - f) * s.H / 10

    def bear(s, b, o, k, c, head, arm, slide):
        """From behind: one pear for the body, one round block for the head, two short ears, feet that just look out."""
        k *= s.z; o = A3(o) * s.z; base = A3((s.ox, s.oy, 0)); b.at(None, base); q = lambda *v: o + A3(v) * k; v = lambda *a: A3(a) * k; st = dict(stain=1., hollow=.3, fine=.42, rubs=0)
        for a in (-1, 1): b.egg(q(a * 11, 3.4, 1), v(6, 4.2, 8), c, 14, uneven=.5, **st)
        b.turned(o, (0, 1, 0), [(-2.5 * k, 9 * k), (1.5 * k, 14 * k), (6 * k, 15.6 * k), (12 * k, 15 * k), (23 * k, 10.6 * k), (29 * k, 6.5 * k)], c, n=9, flat=.86, uneven=.4, phase=8, **st); b.egg(q(0, 5, 13), v(3, 2.8, 2.4), c, 12, uneven=.5, **st)
        if arm: b.limb([q(-3.5, 25.6, 1.2), q(-10.2, 20.4, 3), q(-14, 12.4, 3.6), q(-13, 4.4, 5)], A3((4.2, 5.2, 4.8, 4)) * k, c, n=7, **st)
        T = rot(z=head); h = q(slide, 33.2, 0); b.at(T, h + base)
        for a in (-1, 1): b.turned(v(a * 7.9, 7.6, -1.8), (a * .10, .12, 1), [(0, 3.9 * k), (2.6 * k, 4.3 * k), (4 * k, 3. * k)], c, n=11, uneven=.3, **st)
        b.egg((0, 0, 0), v(11.2, 9.9, 9.4), c, 46, uneven=.22, **{**st, "hollow": 0}); b.at()

    def carve(s):
        p, v, z = s.p, s.v, s.z; x, top, r = v["sun"]; r *= z; b = s.bench(); b.at(None, (x * z + s.ox, s.down(top) - r - 7.4, -60)); b.turned((0, 0, 0), (0, 0, 1), [(0, r - .4), (2, r), (4, r - 2.2 * z)], "disc", n=24, uneven=.5, stain=.75, hollow=0); sun = s.cut(b.picture(sun=unit((-.3, .7, .65)), sky=.88, strong=.16, worn=.45))
        b = s.bench(); N, D = [], []; f = s.W / 1082; top_ = s.down(v["crest"]); cr = top_ - 14.6
        for x_, h_ in ((-52, -6.0), (-20, -1.4), (12, 0), (46, -3.6)):
            for zz, drop, sl in ((-8, 0, .30), (14, -7, .75), (33, -28, 1.7), (52, -70, 3.6), (61, -112, 8)): n = unit((x_ / 210. / f ** .5 + (zz > 0) * .02 * math.sin(x_ + zz), 1, sl)); N.append(n); D.append(n @ A3((x_ * f, cr + h_ + drop, zz)))
        hy = [top_ - q * (s.H / 20 + top_) for q in (0, .14, .42, 1)]; hc = [hexa(c) for c in p["hill"]]
        def green(q, c):
            for i in range(3): c[:, i] = np.interp(-q[:, 1], [-y for y in hy], [y[i] for y in hc])
        here = np.interp(np.arange(b.W), np.arange(0, b.W + 200, 90), np.random.default_rng(6).random(len(np.arange(0, b.W + 200, 90))))[None]; b.body_(N + [(0, 0, -1), (0, -1, 0)], D + [30, 170], "wood", grain=(1, 0, .1), paint=green, hollow=0, box=(A3((-s.W / 20 - 9, -130, 0)), A3((s.W / 20 + 9, 60, 0)))); hill = s.cut(b.picture(sun=unit((-.30, .72, .62)), sky=.80, strong=.26, worn=1.3 * ease((here - .50) / .3) * (np.arange(b.H)[:, None] < (b.mid[1] - top_ + 9 * f) * b.k), hem=.5))
        b = s.bench(); s.bear(b, (-9, 0, 14), 1.10, "big", -10, True, 1.6); s.bear(b, (20, -.2, 16), .72, "cub", 13, False, -1.4); o = A3((-9, 0, 14)); near = b.body + 1; b.at(None, (s.ox, s.oy, 0))
        b.limb([(o + A3(q)) * z for q in ((4.5, 27, 1), (18, 23, 14), (29, 16, 17), (37.5, 11.5, 12.5))], A3((5, 5.4, 5, 4.5)) * z, "big", n=7, stain=1., hollow=.5, fine=.42, rubs=0)
        m = np.zeros((b.H, b.W), np.float32); yy, xx = np.ogrid[:b.H, :b.W]
        for q, t in (((-15.5, 46, 14), 4.6), ((3, 44, 14), 4), ((-21, 24, 16), 4), ((14, 31, 18), 3.4)): a = b.R @ (A3(q) * z + A3((s.ox, s.oy, 0))); u, w = (b.mid[0] + a[0]) * b.k, (b.mid[1] - a[1]) * b.k; np.maximum(m, np.exp(-(((xx - u) ** 2 + (yy - w) ** 2) / (t * z * b.k) ** 2) ** 2), out=m)
        fig = s.cut(b.picture(sun=unit((-.30, .62, .72)), sky=p["sky_"], strong=p["strong"], worn=.06 + .42 * m, close=.8)); Z = np.where(b.ID > 0, b.Z, -60); up = np.clip((Z - np.roll(Z, round(1.0 * z * b.k), 0) - 2.2 * z) / 2, 0, 1) * (b.BODY >= near); return sun, hill, fig, s.small(up)

    def picture(s):
        p, v, W, H, X, Y, z = s.p, s.v, s.W, s.H, s.X, s.Y, s.z; day = s.part == "day"; sun, hill, fig, arm = s.carve(); y = np.arange(H) / H / v["crest"]; A = np.stack([np.interp(y, [q for q, _ in p["sky"]], [hexa(c)[i] for _, c in p["sky"]]) for i in range(3)], -1)[:, None].astype(np.float32) * np.ones((1, W, 1), np.float32)
        u, ua = split(sun); rows, cols = np.nonzero(ua > .5); R = v["sun"][2] * z * 10; cx, cy = cols.mean(), rows.min() + R; d = np.hypot(X - cx, Y - cy); fade = ease((Y / H - v["peak"] + .004) / .05); gl = np.array(p["glow"], np.float32); print(s.part, "sun's top %.4f" % (rows.min() / H), end=" ")
        A += (np.exp(-(np.clip(d - R, 0, None) / (230 * z)) ** 1.1) * p["g"] * fade)[..., None] * gl * .55; g = cloudy(H, W, 1500, 4, 1) * 1.1 + X / 46.; t = table(3); grain = blurred(t[(g * 70).astype(int) % 4096] * .6 + t[(g * 14 + 99).astype(int) % 4096] * .5, 1.1); A *= (1 + .016 * grain + .010 * cloudy(H, W, 260, 8, 3))[..., None]
        ua = blurred(ua, 1.8)[..., None]; A = A * (1 - ua) + u * ua; A += (np.exp(-(np.abs(d - R) / 30) ** 1.2) * (24 if day else 14))[..., None] * gl / 255
        h, ha = split(hill); f, fa = split(fig); ys = np.nonzero(fa.max(1) > .5)[0]; foot, top = ys.max() - round(14 * z), ys.min(); ln = foot - top
        # ---- further down the hill is one even green with only a little grain
        lum = lambda c: c @ np.array([.3, .59, .11], np.float32); calm = (.6 + .4 * ease((Y / H - v["crest"] - .06) / .09))[..., None]; q = (Y / H - v["crest"]) / (1 - v["crest"]); even = np.stack([np.interp(q[:, 0], (0, .14, .42, 1), [hexa(c)[i] for c in p["hill"]]) for i in range(3)], -1)[:, None].astype(np.float32); g = cloudy(H, W, 1500, 12, 1) * 1.2 + (Y + .00012 * (X - cx) ** 2) / 34.; gr = blurred(t[(g * 60).astype(int) % 4096] * .5 + t[(g * 12).astype(int) % 4096] * .5, 1.2); h = h * (1 - calm) + even * .97 * (1 + .016 * gr)[..., None] * calm
        # ---- the light stands behind them: their shadow runs down the hill toward us, softer and paler the further it is
        end = v["names"] * H - 12; L = end - foot; k = L / ln / 1.02; rows = np.arange(H); src = foot - (rows - foot) / k; w = np.clip((rows - foot) / L, 0, 1); sh = np.zeros((H, W), np.float32)
        for i in np.nonzero((rows >= foot - 24) & (rows < end))[0]: x_ = (np.arange(W) - cx) / (1 + .20 * w[i]) + cx; sh[i] = np.interp(x_, np.arange(W), fa[int(np.clip(src[i], 0, foot - 8))]) if src[i] > top - 6 else 0
        q = w[:, None]; soft = [blurred(sh, r) for r in (9, 14, 22)]; sh = (soft[0] * np.clip(1 - 2.4 * q, 0, 1) + soft[1] * np.clip(1 - np.abs(q - .42) / .42, 0, 1) + soft[2] * np.clip((q - .42) / .42, 0, 1)) * (1 - .55 * q) * (1 - ease((q - .52) / .48))
        warm = np.exp(-((X - cx) / (560 * z)) ** 2 - ((Y - foot) / (120 * z)) ** 2)[..., None] * (.24 if day else .16); h = h * (1 + warm * gl / 170); near = np.clip(blurred(np.roll(fa, 8, 0), 9) * 1.5, 0, 1) * ease((Y - foot + 55) / 45); h = h * (1 - p["sh"] * sh)[..., None] * (1 - .42 * near)[..., None]; ha = ha[..., None]; A = A * (1 - ha) + h * ha
        # ---- a thin line of light round both, and along the arm
        gy, gx = np.gradient(blurred(fa, 4)); q = np.hypot(gx, gy) + 1e-6; e = np.clip((1 - blurred(fa, 2.5)) * 2.1 - .05, 0, 1) * np.clip(.62 + .8 * gy / q, 0, 1) * (1 - ease((Y - (foot - 50)) / 45)); e = np.maximum(e, .72 * blurred(arm, 1.1)); e = np.clip(e * p["ra"], 0, 1); e = np.maximum(e, blurred(e * fa, 5) * .42)[..., None]; f = f * (1 - e) + np.array(p["rim"], np.float32) * e
        fa = fa[..., None]; A = A * (1 - fa) + f * fa; A += np.random.default_rng(4).normal(0, 1.1, (H, W, 1)); depth = np.maximum(fa[..., 0], ha[..., 0] * np.clip(.15 + (Y / H - v["crest"]) * 1.1, 0, .8)); return Image.fromarray(A.clip(0, 255).astype(np.uint8)), fa[..., 0], depth


def white(im, a, b):
    """How white stands on the rows from a to b."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v[..., 0] * .2126 + v[..., 1] * .7152 + v[..., 2] * .0722 + .05); return "least %.2f, most %.2f, under 4.5: %.2f %%" % (c.min(), c.max(), (c < 4.5).mean() * 100)


def out(folder, names):
    for n in names:
        got = {i: Scene(n, part).picture() for i, part in ((1, "day"), (3, "night"))}; w, h = VIEW[n]["size"]; peak = VIEW[n]["peak"]; e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, _) in got.items():
            y, x = np.nonzero(front > .2); print(n, i, "bears x %d..%d top %.4f foot %.4f peak %.3f | clock %s; names %s" % (x.min(), x.max(), y.min() / h, y.max() / h, peak, white(im, .03, peak), white(im, VIEW[n]["names"], .96))); im.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEW] or list(VIEW))
