"""One More Flight: a slender glider of balsa and tissue passes over a meadow, and the last sun shines through its wing. By night the same meadow, and the light through the wing is a big, low moon. On the wide picture a second glider is far away.
  python3 -W ignore wallpapers/one-more-flight/make.py <folder> [tall] [wide]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from balsa import *

# rows: heights of the picture beside the same heights of the tall one, for which everything below is written. s: size of what grows and drifts
# plane: middle and width; light: where the sun and the moon stand, and the moon's radius; small: the glider far away
VIEW = dict(
    tall=dict(size=(1082, 2342), rows=((0, 1), (0, 1)), s=1., plane=(.505, 908), sun=(.285, .372), moon=(.375, .416, 188), peak=.272, small=None),
    wide=dict(size=(2200, 1400), rows=((0, .25, .32, .4385, .4985, .66, 1), (0, .225, .313, .448, .508, .700, 1)), s=.74, plane=(.695, 860), sun=(.575, .372), moon=(.600, .413, 148), peak=.255, small=(.205, .345, 176)))
P = dict(
    day=dict(sky=[(0, "#1F4A84"), (.12, "#28558C"), (.22, "#3A6192"), (.275, "#4E6C97"), (.315, "#8C90AC"), (.355, "#C79E9C"), (.40, "#EFB387"), (.45, "#FFD596")], haze="#FFC98F", hills=["#DDA78E", "#C2938A", "#9A7F7E", "#6F6F66", "#4C5B45"], glow=[(95, 95), (270, 62), (640, 34)], gc=(1, .80, .46), tip="#F4CF6A", mid="#7E8B3A", low="#2F4A2A", dark="#203725", cl=("#B98F98", "#FFD9AE"), at=.390, turn=(-30, -33, 13), wood=.80),
    night=dict(sky=[(0, "#0A1430"), (.15, "#0E1C40"), (.28, "#16305A"), (.38, "#264A74"), (.45, "#416A8E")], haze="#7FA3BC", hills=["#4E7391", "#3F6280", "#2F4E6B", "#213C53", "#162C3C"], glow=[(260, 58), (720, 30)], gc=(.72, .88, 1), tip="#A9C6CC", mid="#35575F", low="#12282F", dark="#0C1A24", cl=("#1D355C", "#5F82A8"), at=.384, turn=(-34, -34, 15), wood=.58))
h3 = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


class Scene:
    def __init__(s, view, part):
        s.v, s.p, s.night = VIEW[view], P[part], part == "night"; s.W, s.H = s.v["size"]; s.s = s.v["s"]; s.X = np.arange(s.W, dtype=np.float32)[None]; s.Y = np.arange(s.H, dtype=np.float32)[:, None]; mine, tall = s.v["rows"][1], s.v["rows"][0]
        s.row = lambda f: np.interp(f, tall, mine) * s.H; s.f = np.interp(np.arange(s.H) / s.H, mine, tall).astype(np.float32); s.F = s.f[:, None]
        l = s.v["moon" if s.night else "sun"]; s.lx, s.ly, s.r = l[0] * s.W, float(s.row(l[1])), l[2] if s.night else 52 * s.s
    def field(s, n, sx, seed, o=5):
        """Soft noise, n points from hill to hill, sx times as wide as high."""
        q = np.random.default_rng(seed); n *= s.s; a = 0
        for i in range(o): a = a + np.asarray(Image.fromarray(q.normal(0, 1, (max(3, int(s.H / (n / 2 ** i))) + 2, max(3, int(s.W / sx / (n / 2 ** i))) + 2)).astype(np.float32)).resize((s.W, s.H), 3)) * .5 ** i
        return a
    def line(s, seed, rough, o=8, start=700):
        q = np.random.default_rng(seed); x = np.arange(s.W) / s.s; a = np.zeros(s.W); w = int(x[-1]) + 2
        for i in range(o): n = start / 2 ** i; k = q.normal(0, 1, int(w / n) + 4); a += np.interp(x, np.arange(int(len(k) * n)), np.asarray(Image.fromarray(k[None].astype(np.float32)).resize((int(len(k) * n), 1), 3))[0]) * rough ** i if i <= 2 else np.interp(x / n, np.arange(len(k)), k) * rough ** i
        return a * s.s

    def moon(s, A, d):
        """Plains in fine grays, a few bright craters with rays, darker at the rim; toward the haze the light turns warm."""
        r = s.r; u, w = (s.X - s.lx) / r, (s.Y - s.ly) / r; q = np.random.default_rng(8); warp = blurred(s.field(26, 1, 71, 5), 1.2) * .055; plain = np.zeros((s.H, s.W), np.float32)
        for x, y, a, b, k in ((-.36, -.42, .30, .25, 1.), (.02, -.36, .20, .18, .9), (.30, -.20, .27, .21, .95), (.50, .06, .19, .24, .8), (-.52, -.02, .24, .34, .8), (-.24, .20, .22, .16, .75), (.66, -.34, .10, .12, .85), (.22, .14, .15, .13, .55)): plain = np.maximum(plain, k * ease(1.25 - np.hypot((u - x + warp) / a, (w - y - warp) / b) * .95 + s_noise(s, 72) * .16))
        fine = np.clip(blurred(s.field(14, 1, 73, 4), .8), -2, 2); g = 1 - .20 * plain * (1 + .13 * fine) + .016 * fine
        for x, y, a, k in ((-.10, .66, .055, .10), (-.33, .06, .040, .09), (.40, .46, .030, .06), (.05, -.70, .026, .05), (-.62, -.38, .024, .07)):
            e = np.hypot(u - x, w - y) / a; t = np.arctan2(w - y, u - x); g = g + k * np.exp(-(e / 1.1) ** 2) + k * .55 * np.exp(-e / 5.5) * np.clip(.4 + .6 * np.cos(t * 7 + x * 30) * np.cos(t * 4 + 1), 0, 1)
        for _ in range(16): x, y = q.normal(0, .42, 2); a = q.uniform(.010, .026); e = np.hypot(u - x, w - y) / a; g = g + .026 * np.exp(-(e - 1.) ** 2 * 5) - .016 * np.exp(-e * e * 2)
        g = g * (1 - .24 * np.clip(d / r, 0, 1) ** 5 - .05 * np.clip(d / r, 0, 1) ** 2); warm = np.clip((w + .45) / 1.05, 0, 1)[..., None]; D = g[..., None] * (h3("#FBF3DD") * (1 - warm) + h3("#FBCF94") * warm)
        m = blurred(np.clip(r - d + .5, 0, 1), .8) * (1 - .92 * ease((s.F - .396) / .040)); return A * (1 - m[..., None]) + D * m[..., None]

    def grass(s, A):
        """Rows of grass one before the other, each a soft mass with light on its tips; toward the icons they grow dark and soft, blade by blade."""
        p, q, z = s.p, np.random.default_rng(11), s.s; tip, mid, low = map(h3, (p["tip"], p["mid"], p["low"])); n = 26; big = s.field(300, 1.6, 31, 3); W, H = s.W, s.H; xs = np.arange(W)
        # poppies: x as a share of the width, the row they stand in, how many, how far apart, stems
        poppies = ((.165, 5, 5, 26, 0), (.215, 6, 3, 18, 0), (.79, 4, 4, 20, 0), (.60, 7, 2, 12, 0), (.80, 10, 5, 74, 1), (.12, 14, 3, 52, 1), (.92, 13, 1, 5, 1)) if W < 1500 else ((.10, 5, 6, 40, 0), (.17, 6, 3, 22, 0), (.47, 4, 4, 26, 0), (.86, 5, 3, 20, 0), (.28, 10, 6, 52, 1), (.79, 12, 3, 30, 1), (.055, 13, 2, 18, 1))
        for r in range(n):
            u = r / 16; y0 = float(s.row(.4985 + .120 * u ** 1.12)); hh = (9 + 60 * min(u, 1.15) ** 1.1) * z; roll = y0 + (8 * np.sin(xs / z / 170 + r * 1.7) * (.4 + u) + 4 * np.sin(xs / z / 61 + r)) * z; u = min(u, 1.); top = int(max(0, y0 - hh * 1.9 - 14)); bot = int(min(H, y0 + hh * 2.2 + 30)); k = 2; m = Image.new("L", (W * k, (bot - top) * k)); d = ImageDraw.Draw(m); tone_ = Image.new("L", m.size, 128); dt = ImageDraw.Draw(tone_); late = np.clip((r - 14) / 11, 0, 1)
            d.polygon([(0, m.height)] + [(int(a) * k, (roll[int(a)] - top) * k) for a in range(0, W, 6)] + [(W * k, (roll[-1] - top) * k), (m.width, m.height)], fill=255); gap = (1.5 + 3.4 * u) * z * (1 + 1.6 * late); at = np.arange(-20, W + 20, gap)
            for a in at + q.uniform(-2, 2, len(at)):
                c = .65 + .5 * math.sin(a / z / 43 + r * 2.1) * math.sin(a / z / 19 + r); l = hh * (.55 + .5 * max(0, c)) * q.uniform(.7, 1.25); lean = (.25 * math.sin(a / z / 90 + r) + q.normal(0, .20)) * l; b = roll[int(np.clip(a, 0, W - 1))] + 3; wd = (.9 + 2.1 * u) * max(z, .8); t = np.linspace(0, 1, 5); cx = a + lean * t ** 1.8; cy = b - l * t * (1 - .10 * t); hw = wd * (1 - t) ** .7 + .15; pol = [((cx[i] - hw[i]) * k, (cy[i] - top) * k) for i in range(5)] + [((cx[i] + hw[i]) * k, (cy[i] - top) * k) for i in range(4, -1, -1)]; d.polygon(pol, fill=255); dt.polygon(pol, fill=int(np.clip(128 + q.normal(0, 26), 50, 205)))
            g = lambda im: np.asarray(im.resize((W, bot - top), 1), np.float32); soft = .55 + .3 * (r > 12) + 3.4 * late ** 1.3; M = blurred(g(m) / 255, soft); To = blurred(g(tone_) / 128, .7 + soft / 2); yy = np.arange(top, bot)[:, None]; t = np.clip((yy - (roll[None] - hh * 1.05)) / (hh * 1.25), 0, 1.6); sun = np.exp(-((s.X - s.lx) / ((300 if s.night else 330) * (1 if W < 1500 else 1.25))) ** 2); far = 1 - u
            k1 = np.clip(np.clip(1 - t * 1.5, 0, 1) ** 1.3 * (.30 + .85 * sun) * (.35 + .75 * far) * (1 - .85 * late), 0, 1); C = (mid * (1 - .62 * u) + low * .62 * u) * np.clip(1.18 - .62 * t, .3, 1.2)[..., None]; C = C * (1 - k1)[..., None] + tip * k1[..., None]; C = C * (1 + .55 * (To - 1))[..., None] * (1 + .07 * big[top:bot])[..., None]; fog = .42 * max(far, 0) ** 3; C = C * (1 - fog) + h3(p["haze"]) * (.62 if s.night else .88) * fog; A[top:bot] = A[top:bot] * (1 - M[..., None]) + C * M[..., None]
            for gx, gr, cnt, wide, stem in poppies if not s.night else ():
                if gr != r: continue
                for i in range(cnt):
                    e_ = (3.4 + 16 * u) * z * q.uniform(.72, 1.18); fx = gx * W + (q.normal(0, wide) if cnt > 1 else 0) * z; fy = y0 - hh * (q.uniform(1.55, 2.2) if stem else q.uniform(.8, 1.4)); s.poppy(A, q, fx, fy, e_, (y0 - fy + hh * .25) if stem else e_ * 1.6, .30 * max(far, 0))
    def poppy(s, A, q, fx, fy, e, l, fog):
        """Two far and three near petals against the light, a dark heart, a thin bent stem that ends in the grass."""
        K = 4; z = int(max(e * 2, l) + 6); im = Image.new("RGBA", (2 * z * K, 2 * z * K)); d = ImageDraw.Draw(im); c = z * K; o = lambda dx, dy, rx, ry, col: d.ellipse([c + (dx - rx) * e * K, c + (dy - ry) * e * K, c + (dx + rx) * e * K, c + (dy + ry) * e * K], fill=col); bend = q.normal(0, .16) * l; t = np.linspace(0, 1, 9); d.line([(c + bend * v * v * K, c + (e * .3 + (l - e * .3) * v) * K) for v in t], fill=(116, 130, 62, 255), width=max(4, int(e * .17 * K)), joint="curve")
        w, ti = q.uniform(.8, 1.1), q.uniform(-.25, .25); [o(x * w, y + ti * x, rx * w, ry, col) for x, y, rx, ry, col in ((-.40, -.20, .44, .38, (170, 34, 22, 255)), (.42, -.22, .42, .38, (182, 38, 22, 255)), (0, -.30, .46, .40, (206, 50, 28, 255)), (0, -.06, .16, .14, (70, 22, 20, 255)), (-.26, .06, .52, .34, (220, 58, 32, 255)), (.28, .08, .50, .32, (234, 74, 38, 255)), (.02, .20, .42, .22, (204, 46, 28, 255)))]
        v = np.asarray(im.resize((2 * z, 2 * z), 1).filter(ImageFilter.GaussianBlur(.6)), np.float32); x1, y1 = int(fx - z), int(fy - z); xa, xb = max(0, x1), min(s.W, x1 + 2 * z); v = v[:, xa - x1:xb - x1]
        if xa >= xb: return
        fade = 1 - ease((np.arange(2 * z) - z - l * .45) / max(l * .45, 1)); a = v[..., 3:] / 255 * fade[:, None, None]; col = v[..., :3] / np.maximum(v[..., 3:] / 255, .02) * 0 + v[..., :3]; col = col * (1 - fog) + h3(s.p["haze"]) * .8 * fog; A[y1:y1 + 2 * z, xa:xb] = A[y1:y1 + 2 * z, xa:xb] * (1 - a) + col * a

    def world(s):
        p, F, night, z = s.p, s.F, s.night, s.s; W, H = s.W, s.H; sky = np.stack([np.interp(s.f, [a for a, _ in p["sky"]], [h3(c)[i] for _, c in p["sky"]]) for i in range(3)], -1).astype(np.float32); A = sky[:, None] * np.ones((1, W, 1), np.float32); gc = np.array(p["gc"], np.float32); d = np.hypot(s.X - s.lx, (s.Y - s.ly) * (1. if night else 1.25)); haze = h3(p["haze"])
        # ---- thin clouds, well below the clock
        n = s.field(190, 4.6, 12, 6); band = np.exp(-((F - (.40 if night else .338)) / .020) ** 2) * (.5 if night or W > 1500 else .8) + .8 * np.exp(-((F - .392) / .020) ** 2); m = (np.clip((n + .05) * .62 * band - .06, 0, .62) * (1 - .95 * np.exp(-(d / ((230 if night else 150) * z)) ** 2)))[..., None]; sh = np.clip((n - np.roll(n, -9, 0)) * 2.2 + .5, 0, 1)[..., None]
        if night:
            q = np.random.default_rng(21); g = np.arange(-6, 7)
            for _ in range(26 if W < 1500 else 34):
                x, y, r = q.uniform(20, W - 20), float(s.row(q.uniform(.285, .40))), q.choice([.9, 1.2, 1.7]); k = q.uniform(110, 200)
                if math.hypot(x - s.lx, y - s.ly) > s.r * 1.5: x, y = int(x), int(y); A[y - 6:y + 7, x - 6:x + 7] += (np.exp(-(g[:, None] ** 2 + g[None] ** 2) / (r * r * 1.3)) * k)[..., None]
        up_ = ease((F - (.20 if night else .262)) / .15)
        for r, k in p["glow"]: A += (np.exp(-(d / (r * z)) ** 1.5) * k * up_)[..., None] * gc
        if night: warm = np.exp(-(d / (330 * z)) ** 2) * ease((F - .40) / .05); A += (warm * 52)[..., None] * np.array([1, .72, .40]); A = s.moon(A, d)
        else: A = np.minimum(A, np.array([255, 238, 196.])); m0 = blurred(np.clip(s.r - d + .5, 0, 1), 2.2)[..., None]; A = A * (1 - m0) + h3("#FFFBEA") * m0
        A = A * (1 - m) + (h3(p["cl"][0]) * (1 - sh) + h3(p["cl"][1]) * sh) * m; mist = s.field(150, 5, 55, 5); xs = np.arange(W)
        for i, c in enumerate(p["hills"]):
            f = float(s.row(.4385 + .0125 * i)) + s.line(40 + i, .44) * (17 if i < 3 else 12) - ((10 if i == 3 else 0) + 8) * z; smooth = np.convolve(np.pad(f, 150, mode="edge"), np.hanning(301) / np.hanning(301).sum(), "valid")
            if i >= 3: f = f - np.abs(s.line(60 + i, .62, 8, 90)) * (5 + 3 * (i - 3)) - 6 * z * np.clip(np.sin(xs / z / (120 + 40 * i) + i * 2), 0, 1)
            m = blurred(np.clip(s.Y - f[None] + .5, 0, 1), .7)[..., None]; dep = np.clip((s.Y - smooth[None] + 6) / ((40 + 8 * i) * z), 0, 1); fog = np.clip(dep * (.80 if i < 4 else .45) + .16 * mist * dep, 0, .92)[..., None]; sun = np.exp(-((s.X - s.lx) / (300 * z ** .3)) ** 2)[..., None] * (.30 - .04 * i); C = h3(c) * (1 - fog) + haze * (fog * (.80 if night else .96)); C = C * (1 - sun) + haze * sun; A = A * (1 - m) + C * m
        s.grass(A)
        if night: k = (np.clip(.34 + .30 * s.field(210, 6, 91, 4), 0, .75) * np.exp(-((F - .503) / .013) ** 2))[..., None]; A = A * (1 - k) + haze * .82 * k
        A += (np.exp(-(d / ((360 if night else 300) * z)) ** 2) * (12 if night else 26))[..., None] * gc * np.clip((F - .44) / .02, 0, 1)[..., None]
        # ---- the meadow goes over into the dark over a long way
        t = ease((F - .515) / .175)[..., None] ** .85; low = h3(p["dark"]) * np.interp(s.f, [.6, 1], [1., .72])[:, None, None] * (1 + .03 * s.field(420, 1, 66, 3))[..., None]; return A * (1 - t) + low * t

    def fly(s, A, x, f, wide, k=8, far=0.):
        """The glider with its middle at x and f, wide points from wing to wing. Gives back where it is."""
        p, cy = s.p, float(s.row(f)); kit = lambda sun: soarer(Kit(*p["turn"], scale=1.12, w=206, h=140, k=k, pad=4, seed=9, sun=sun, wood=p["wood"])).picture(); cw, ch = 214 * k, 148 * k; r = wide / (.905 * cw); x0, y0 = x * s.W - cw * r / 2, cy - ch * r / 2; place = ((s.lx - x0) / r, (s.ly - y0) / r, 330 * s.s / r if not far else 9e3)
        im = kit(place + ((.24, 1.42, (1., .95, .82), (1., .88, .70)) if s.night else (.62, 2.25, (1., .88, .64), (1., .76, .48)))).resize((round(cw * r), round(ch * r)), 1); v = np.asarray(im, np.float32); a = v[..., 3] / 255; C = v[..., :3] * (np.array([.95, .98, 1.]) if s.night else 1.); x0, y0 = round(x0), round(y0); h, w = a.shape
        if not far:                                          # a thin rim of light on the side of the sun
            Y, X = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32); dx, dy = s.lx - X, s.ly - Y; d = np.hypot(dx, dy) + 1; soft = blurred(a, 1.6); gy, gx = np.gradient(soft); rim = np.clip(-(gx * dx + gy * dy) / d * 5.5, 0, 1) * (.18 + .82 * np.exp(-(d / (430 * s.s)) ** 1.6)) * a; C = C + (h3("#DCE8F2" if s.night else "#FFE9B4") - C) * (rim * (.62 if s.night else .85))[..., None]
        else: C = C * (1 - far) + (h3("#33557E") if s.night else h3("#D9A79A")) * far; a = a * .92
        xa, xb = max(0, x0), min(s.W, x0 + w); sl = (slice(y0, y0 + h), slice(xa, xb)); a, C = a[:, xa - x0:xb - x0], C[:, xa - x0:xb - x0]; A[sl] = A[sl] * (1 - a[..., None]) + C * a[..., None]; M = np.zeros((s.H, s.W), np.float32); M[sl] = a; return M

    def picture(s):
        """The picture, what stands in front of the clock, how near everything is."""
        A = s.world(); (x, wide), sm = s.v["plane"], s.v["small"]
        if sm: s.fly(A, sm[0], sm[1], sm[2], 3, .26)
        M = s.fly(A, x, s.p["at"], wide); D = np.where(s.F < .4385, .05, np.where(s.F < .4985, .05 + .15 * (s.F - .4385) / .06, .22 + .68 * np.clip((s.F - .4985) / .5, 0, 1) ** .6)) * np.ones((1, s.W)); D = D * (1 - M) + .62 * M
        return Image.fromarray((A + np.random.default_rng(4).normal(0, 1.2, (s.H, s.W, 1))).clip(0, 255).astype(np.uint8)), M, D


def s_noise(s, seed): return blurred(s.field(40, 1, seed, 5), 1.)


def soarer(s):
    """A slender glider seen from below: long wings with many fine ribs, a bare hull, paper at the nose and on the tail."""
    E = 92; chord = lambda x: (20.5 - 2.5 * x / E) * (1 - .62 * max(0, (x / E - .70) / .30) ** 2.6); lead = lambda x: 12 - 1.2 * x / E - 3.2 * max(0, (x / E - .70) / .30) ** 2.6; rise = lambda x: 4 + .055 * x + .15 * max(0, x - 56); pt = lambda z, x, u: (z * x, rise(x), lead(x) - chord(x) * u); XS = np.r_[np.linspace(0, 84, 15), 88.5, E]; fine = np.linspace(0, E, 50)
    for z in (-1, 1):
        for a, b in zip(XS, XS[1:]): s.tissue([pt(z, a, 0), pt(z, b, 0), pt(z, b, 1), pt(z, a, 1)], "red" if a >= 59 else "cream", [[pt(z, a, .34), pt(z, b, .34)]], w=.8, wrinkle=.8, clear=.30)
        for a in XS[1:-1]: s.strip([pt(z, a, 0), pt(z, a, 1)], .62, .9)
        s.strip([pt(z, x, 0) for x in fine] + [pt(z, E, u) for u in (.3, .7)] + [pt(z, x, 1) for x in fine[::-1]], 1.05, 1.2, n=(0, 1, 0))
    # ---- tail
    F = [(0, 1, -52), (0, 15, -60), (0, 17, -65), (0, 14, -68), (0, 1, -68)]; s.tissue(F, "red", [[(0, 6, -55), (0, 6, -68)], [(0, 11, -58), (0, 11, -68)]], w=.7); s.strip(F, .9, n=(1, 0, 0), closed=True)
    for z in (-1, 1): T = [(0, 1, -52), (z * 18, 1.6, -55), (z * 22, 1.8, -59), (z * 18, 1.6, -63), (0, 1, -63)]; s.tissue(T, "red", [[(z * q, 1.3, -52), (z * q, 1.3, -64)] for q in (5, 10, 15)], w=.7); s.strip(T, .9, n=(0, 1, 0))
    # ---- hull
    Z = [37, 30, 21, 12, 2, -8, -18, -28, -38, -48, -58, -67]; hw = [1.2, 2.4, 3.1, 3.3, 3.2, 2.8, 2.4, 2, 1.6, 1.3, 1, .7]; hi = [1, 2.6, 3.4, 3.8, 3.8, 3.4, 3, 2.6, 2.2, 1.8, 1.4, 1.2]; lo = [-1.6, -4.4, -6, -6.4, -5.8, -4.6, -3.5, -2.6, -1.8, -1.1, -.4, 0]; q = lambda i, a, b: (a * hw[i], hi[i] if b > 0 else lo[i], Z[i]); n = len(Z)
    for a in (-1, 1):
        s.strip([q(i, a, 1) for i in range(n)], .85, n=(1, 0, 0)); s.strip([q(i, a, -1) for i in range(n)], .9, n=(1, 0, 0)); [s.strip([q(i, a, -1), q(i, a, 1)], .65) for i in range(n)]; [s.strip([q(i, a, -1 if i % 2 else 1), q(i + 1, a, 1 if i % 2 else -1)], .5) for i in range(4, n - 1)]
        for i in range(4): s.tissue([q(i, a, -1), q(i, a, 1), q(i + 1, a, 1), q(i + 1, a, -1)], "red", wrinkle=.5)
    for i in range(n): s.strip([q(i, -1, -1), q(i, 1, -1)], .6)
    for i in range(4): s.tissue([q(i, -1, -1), q(i, 1, -1), q(i + 1, 1, -1), q(i + 1, -1, -1)], "red", wrinkle=.5)
    s.ball((0, -.2, 38), 1.7, "orange"); return s


def white(im, a, b):
    """How white stands on the rows from a to b."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v @ [.2126, .7152, .0722] + .05); return "least %.2f, most %.2f, under 4.5: %.2f %%" % (c.min(), c.max(), (c < 4.5).mean() * 100)


def out(folder, names):
    for n in names:
        got = {i: Scene(n, part).picture() for i, part in ((1, "day"), (3, "night"))}; w, h = VIEW[n]["size"]; peak = VIEW[n]["peak"]; e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, _) in got.items():
            y, x = np.nonzero(front > .2); print(n, i, "glider x %d..%d top %.4f foot %.4f peak %.3f | clock %s; names %s" % (x.min(), x.max(), y.min() / h, y.max() / h, peak, white(im, .03, peak), white(im, .64 if n == "tall" else .66, .96))); im.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEW] or list(VIEW))
