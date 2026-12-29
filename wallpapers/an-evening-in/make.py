"""An Evening In: one thick candle on an old painted windowsill, behind it the evening and the rain on the pane. By day it has just been blown out and a thin line of smoke rises; at night it burns, and its light lies on the wood, the frame and in the drops.
The view outside is painted once and put out of focus; every drop bends that same view, so it stands on its head in them. Candle and plate are small solid bodies, asked dot by dot. The sill is a plane in perspective. Four dots of the finished picture are one unit.
Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from two import both, fine

F = np.float32
# at: middle of the candle and where it stands; rail: its top; sill: its back edge; eye: the height of the eye; joints: how far from the candle the boards end; tracks: where rain has run down (across, from, to, size of the drop); far: how the sky is stretched between the clock and the rail
PLACES = {
    "tall": dict(size=(270.5, 585.5), at=(172., 221.), rail=197.5, sill=211., eye=60., joints=(91., 238.), dark=150., ends=149.5, lights=21, drops=(26, 130, 1000, 24), tracks=((27, 150, 176, 2.7), (64, 152, 191, 2.3), (101, 151, 168, 2.1), (128, 160, 188, 2.5), (212, 152, 183, 2.4), (240, 150, 171, 2.8), (258, 154, 190, 2.)), sharp=(300, 420, 585)),
    "wide": dict(size=(550., 350.), at=(352., 189.), rail=165.5, sill=179., eye=28., joints=(91., 208.), dark=101., ends=108., lights=40, drops=(52, 260, 1900, 40), tracks=((38, 112, 142, 2.6), (84, 108, 157, 2.2), (131, 110, 130, 2.2), (178, 116, 153, 2.7), (236, 109, 140, 2.3), (283, 118, 158, 2.5), (402, 111, 148, 2.6), (447, 114, 159, 2.2), (489, 109, 134, 2.8), (526, 116, 154, 2.1)), sharp=(235, 290, 350)),
}
Z_, R, TALL, TILT = .92, 20.5, 36., .25                         # the candle: its size in the picture, half its width, its height, and how far one looks down on it
UP = math.sqrt(1 - TILT ** 2); FL = np.array([0, TALL + 12, 0.], F)


def place(name):
    global O, W, H, CX, BASE, RAIL, SILL, EYE
    O = PLACES[name]; W, H = O["size"]; CX, BASE = O["at"]; RAIL, SILL, EYE = O["rail"], O["sill"], O["eye"]


def lin(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2
def step(a, b, v): u = np.clip((v - a) / (b - a), 0, 1); return (u * u * (3 - 2 * u)).astype(F)
def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def freq(s): return np.fft.fftfreq(s[0])[:, None], np.fft.rfftfreq(s[1])[None]
def blur(v, zy, zx=None):
    zx = zy if zx is None else zx; p, q = int(3 * zy + 4), int(3 * zx + 4); w = np.pad(v, ((p, p), (q, q)), "edge"); a, b = freq(w.shape); return np.fft.irfft2(np.fft.rfft2(w) * np.exp(-2 * np.pi ** 2 * ((zy * a) ** 2 + (zx * b) ** 2)), w.shape)[p:-p, q:-q].astype(F)
def blur3(v, *z): return np.stack([blur(v[..., i], *z) for i in range(3)], -1)
def noise(g, shape, zy, zx=None): v = blur(g.normal(0, 1, shape).astype(F), zy, zx); return (v - v.mean()) / v.std()
def look(v, y, x):
    """A picture asked between its dots."""
    y = np.clip(y, 0, v.shape[0] - 1.001); x = np.clip(x, 0, v.shape[1] - 1.001); i, j = y.astype(int), x.astype(int); a, b = (y - i).astype(F), (x - j).astype(F)
    if v.ndim == 3: a, b = a[..., None], b[..., None]
    return (v[i, j] * (1 - b) + v[i, j + 1] * b) * (1 - a) + (v[i + 1, j] * (1 - b) + v[i + 1, j + 1] * b) * a
def ramp(v, stops): return np.stack([np.interp(v, [p for p, _ in stops], [float(lin(c)[i]) for _, c in stops]) for i in range(3)], -1).astype(F)
def small(v): return (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4


# ---- outside
PAD = 90.
def outside(night, k):
    """The view, with room round it for the drops: sharp enough for them, and out of focus for the pane."""
    g = np.random.default_rng(5); h, w = int((RAIL + 143) * k), int((W + 2 * PAD) * k); y, x = (np.mgrid[:h, :w].astype(F) + .5) / k; x -= PAD; a0, b0 = O["dark"], RAIL - O["dark"]; hor = RAIL - 13
    sky = [(0, "#0A1533"), (.67 * a0, "#122650"), (a0, "#1F3E74"), (a0 + .63 * b0, "#4168A2"), (RAIL, "#7E93B4")] if night else [(0, "#325A83"), (.8 * a0, "#38618B"), (a0 + 1, "#3E6893"), (a0 + .42 * b0, "#8CA6BC"), (a0 + .68 * b0, "#EFD6B0"), (RAIL, "#FFEBC4")]
    q = np.linspace(-60, 400, 2000); c = ramp(q, sky); c = np.stack([np.convolve(np.pad(c[:, i], 60, "edge"), np.hanning(121) / np.hanning(121).sum(), "valid") for i in range(3)], -1); p = np.stack([np.interp(y, q, c[:, i]) for i in range(3)], -1).astype(F)
    cl = noise(g, (h, w), 7 * k, 34 * k) + .5 * noise(g, (h, w), 3 * k, 14 * k); m = step(.2, 2.2, cl) * step(a0 - 6, a0 + 20, y); p = mix(p, lin("#24406F" if night else "#8FA6BC") * np.ones_like(p), .5 * m)
    big = noise(g, (h, w), 15 * k, 52 * k) + .45 * noise(g, (h, w), 6 * k, 26 * k); p *= (1 - (.20 if not night else .26) * step(-.6, 1.8, big) + .10 * step(.4, 2.2, -big))[..., None]
    line = lambda y0, a, s: y0 + a * (np.interp(x[0], np.arange(-PAD, W + PAD, s), g.uniform(-1, 1, len(np.arange(-PAD, W + PAD, s)))))[None]
    hill = line(hor - 1, 4.4, 31); p = mix(p, lin("#152A55" if night else "#8C9FB2") * np.ones_like(p), step(-.6, .6, y - hill))
    tree = hor + 8 + 4 * np.sin(x / 19 + 1) + 2.4 * noise(g, (1, w), .1, 5 * k) + 1. * noise(g, (1, w), .1, 1.2 * k); p = mix(p, lin("#091530" if night else "#4C6379") * np.ones_like(p), step(-.5, .5, y - tree)); p *= (1 - .45 * step(RAIL + 3, RAIL + 103, y))[..., None]
    for _ in range(O["lights"]):                                                                                              # windows and lamps over there
        a, b, much = g.uniform(-PAD, W + PAD), g.uniform(hor + 1, RAIL + 2), g.uniform(.12, 1) ** 1.5; much *= abs(a - CX) > 13; d = (np.abs(x - a) < .62) & (np.abs(y - b) < .62); p[d] += lin("#FFB45A") * (much * (30 if night else 1.6))
    q = int(9 * k); p = np.pad(p, ((q, q), (q, q), (0, 0)), "edge"); h, w = p.shape[:2]; out = []
    for r in (.7 * k, 3.9 * k):                                                                                      # a lens makes discs of small lights
        yy, xx = np.mgrid[:h, :w]; d = np.hypot(np.minimum(yy, h - yy), np.minimum(xx, w - xx)); disc = np.clip(r + .5 - d, 0, 1) * (1 + .5 * (d / r) ** 4); disc /= disc.sum(); f = np.fft.rfft2(disc); out.append(np.stack([np.fft.irfft2(np.fft.rfft2(p[..., i]) * f, (h, w)) for i in range(3)], -1).astype(F)[q:-q, q:-q])
    return out


# ---- rain on the pane
def rain(k):
    """How thick the water lies on the pane, and how much of it is to be seen."""
    g = np.random.default_rng(21); h, w = int(SILL * k), int(round(W * k)); Z = np.zeros((h, w), F); S_ = np.ones((h, w), F); clean = np.zeros((h, w), F); y, x = (np.mgrid[:h, :w].astype(F) + .5) / k; put = []; tracks = []; low = O["dark"] - 1
    def drop(a, b, r, much=1., long=1.12):
        n = int((r * 1.9) * k) + 2; q = np.s_[max(int(b * k) - n, 0):int(b * k) + n, max(int(a * k) - n, 0):int(a * k) + n]; X, Y = (x[q] - a) / r, (y[q] - b) / (r * long)
        if not X.size: return
        t = np.arctan2(Y, X); s, c = g.uniform(0, 6.3, 2), g.uniform(.03, .11, 2); d = np.hypot(X, Y) / (1 + c[0] * np.cos(2 * t + s[0]) + c[1] * np.cos(3 * t + s[1]) + .10 * np.sin(t)); z = r * .62 * np.clip(1 - d ** 2.4, 0, None) ** .55; on = z > Z[q]; Z[q] = np.maximum(Z[q], z); S_[q] = np.where(on, much, S_[q]); put.append((a, b, r))
    for a, y0, y1, r in O["tracks"]:
        ys = np.arange(y0, y1, .5); way = np.cumsum(g.normal(0, .10, len(ys))); way = np.convolve(np.pad(way, 6, "edge"), np.ones(13) / 13, "valid"); xs = a + way - way[-1]; tracks.append((xs, ys)); path = np.interp(y[:, 0], ys, xs, left=-99, right=-99)[:, None]; d = np.abs(x - path); wide = (.55 + .5 * step(y0, y1, y)) * r * .42
        clean = np.maximum(clean, step(r * .95, r * .55, d) * step(y0 - 1, y0 + 5, y)); ridge = .16 * np.clip(1 - (d / wide) ** 2, 0, None) ** .5 * step(y0, y0 + 14, y); Z[:] = np.maximum(Z, ridge)
        for i in range(4, len(ys) - 6):
            if g.random() < .15: drop(xs[i] + g.normal(0, .12), ys[i], g.uniform(.22, .62), 1, g.uniform(1.1, 1.7))                   # what stays behind in the track
        drop(a, y1, r, 1, 1.32)
    for much, n, lo, hi, top in ((1, O["drops"][0], 1.1, 2.3, low), (1, O["drops"][1], .5, 1.05, low - 18), (1, O["drops"][2], .16, .46, low - 34), (.5, O["drops"][3], .3, .62, 6)):
        for _ in range(n):
            for _ in range(20):
                a, b, r = g.uniform(1, W - 1), (top + (SILL - 9 - top) * g.random() ** .52 if top > 9 else g.uniform(6, low - 6)), lo + (hi - lo) * g.random() ** 1.7
                if (b > low - 2 or r < .5 or a < 22 or a > W - 22) and math.hypot(a - CX - 15, b - O["ends"] - 5) > 10 and all((a - p) ** 2 + (b - q) ** 2 > ((r + s) * 1.12) ** 2 for p, q, s in put) and all(np.min(np.hypot(xs - a, ys - b)) > r + 1.5 for xs, ys in tracks): drop(a, b, r, much * (.55 + .45 * float(step(low - 14, low + 4, b))), g.uniform(1, 1.25)); break
    return Z, S_, clean


def pane(night, k):
    k2 = 2 * k; near, far = outside(night, k2 / 2); q = k2 / 2; Z, much, clean = rain(k2); h, w = Z.shape; y, x = (np.mgrid[:h, :w].astype(F) + .5) / k2; ask = lambda v, yy, xx: look(v, yy * q - .5, (xx + PAD) * q - .5); g = np.random.default_rng(3)
    p = ask(far, y, x)
    if night:
        d = np.hypot(x - CX, (y - BASE + TALL + 14)) / 62; p = p + lin("#E07A2E") * (.07 * np.exp(-d ** 1.2) * step(O["dark"] - 14, O["dark"] + 12, y))[..., None]
        yy, xx = BASE - 31 - y, x - CX - 31; q_ = np.clip(yy / 21, 0, 1); ghost = step(-.4, .9, 2.9 * (1 - q_) ** .8 * np.sqrt(np.clip(1 - (1 - q_) ** 7, 0, 1)) - np.abs(xx)) * (yy > 0) * (yy < 21); ghost = .55 * blur(ghost, .8 * k2) + .45 * blur(ghost, 2.6 * k2); p = p + lin("#FFB45C") * (.62 * ghost)[..., None]                      # the flame once more, faint in the glass
    veil = step(O["dark"] - 8, RAIL - 7, y) * (1 - clean) * (.75 + .12 * noise(g, (h, w), 1.2 * k2)); p = mix(p, (lin("#4A6290") if night else lin("#D8D6D0")) * np.ones_like(p), .13 * veil)                      # breath on the cold glass, wiped where drops ran
    gy, gx = np.gradient(blur(Z, .10 * k2), 1 / k2); l = np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx / l, -gy / l; on = step(.02, .10, Z) * much; steep = np.hypot(nx, ny)
    c = ask(near, y - ny * .47 * RAIL, x - nx * 70); c = c * (1 - .72 * step(.62, .98, steep) * (1 - .6 * step(0, .8, ny)))[..., None]                      # upside down, dark at the edge
    if night:
        dx, dy = CX - x, BASE - (TALL + 12) * Z_ - y; r = np.hypot(dx, dy) + 1e-3; fall = np.exp(-r / 40); c = c + lin("#FFB650") * (fall * (16. * np.exp(-((nx - .56 * dx / r) ** 2 + (ny - .56 * dy / r) ** 2) / .020) + 1.7 * step(.40, .92, nx * dx / r + ny * dy / r)))[..., None]
    else: c = c + (.9 * np.exp(-((nx + .34) ** 2 + (ny + .5) ** 2) / .006))[..., None]
    return small(mix(p, np.clip(c, 0, 1.6), on))


# ---- candle and plate: small solid bodies
def sm(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)                 # the smaller of two, melted together
def edge(t): return 1.1 * np.sin(t + .6) + .8 * np.sin(2 * t + 2.2) + .42 * np.sin(5 * t + .8) + .22 * np.sin(9 * t) - 4.0 * np.exp(-(np.angle(np.exp(1j * (t - 1.05))) / .30) ** 2)
RUNS = [(1.05, 1.9, -2.2, 24, 1.7), (1.24, 1.5, -1.6, 12, 1.4), (2.25, 1.6, -.8, 16, 1.5)]                                     # angle, width, from, how far down, end
def wax_(q):
    x, h, z = q; r = np.hypot(x, z); t = np.arctan2(z, x); rim = TALL + edge(t); body = r - R - .28 * np.sin(3 * t + .13 * h) - .16 * np.sin(7 * t - .21 * h) - .5 * np.clip(3 - h, 0, 3) ** 2 / 9; top = h - rim; d = -sm(-body, -top, 2.0)
    bowl = -sm(-(r - R + 3.1 + .5 * np.sin(4 * t)), h - (TALL - 7), 3.); d = -sm(-d, bowl, 1.5)
    for a, w, y0, down, end in RUNS:
        s = np.clip((TALL + y0 - h) / down, 0, 1); bend = .035 * np.sin(s * 4 + a); aa = a + bend; cx, cz = (R + .1) * np.cos(aa), (R + .1) * np.sin(aa); hh = TALL + y0 - s * down; d = sm(d, np.sqrt((x - cx) ** 2 + (h - hh) ** 2 + (z - cz) ** 2) - w * (.72 + .28 * s + .32 * step(.82, 1, s)) , 1.1)
    return np.maximum(d, .3 - h)
def plate_(q): x, h, z = q; r = np.hypot(x, z); d = np.hypot(np.clip(r - 25.5, 0, None), h + .7) - .8; return sm(d, np.hypot(r - 26.6, h - .35) - .95, 1.4)
def slope(f, q, e=.05): return (lambda v: v / np.maximum(np.sqrt((v ** 2).sum(0)), 1e-6))(np.stack([f([q[j] + (e if i == j else 0) for j in range(3)]) - f([q[j] - (e if i == j else 0) for j in range(3)]) for i in range(3)]))


def candle(night, k):
    """Its picture, how much it covers, and where that lies on the screen."""
    ox, oy = CX * k, BASE * k; k = k * Z_; k2 = 2 * k; x0, y0 = -34, -TALL - 10; w, h = int(68 * k) * 2, int((TALL + 10 + 9.6) * k) * 2; sy, sx = (np.mgrid[:h, :w].astype(F) + .5) / k2; sx += x0; sy = -(sy + y0)
    d = np.array([0, -TILT, -UP], F); o = [sx, sy * UP + 90 * TILT, -sy * TILT + 90 * UP]; t = np.full(sx.shape, 45., F); f = lambda q: np.minimum(wax_(q), plate_(q)); at = lambda t: [o[0], o[1] + d[1] * t, o[2] + d[2] * t]
    for _ in range(90): t = np.minimum(t + .62 * f(at(t)), 150)
    q = at(t); hit = f(q); on = step(.10, .02, hit) * (t < 149); isw = wax_(q) < plate_(q); n = np.where(isw, slope(wax_, q), slope(plate_, q)); g = np.random.default_rng(8); n = n + np.stack([.030 * noise(g, sx.shape, .5 * k2) + .02 * noise(g, sx.shape, 1.6 * k2) for _ in range(3)]) * isw; n /= np.sqrt((n ** 2).sum(0)); x, hh, z = q; r = np.hypot(x, z); th = np.arctan2(z, x); rim = TALL + edge(th)
    ao = np.clip(np.stack([f([q[i] + n[i] * e for i in range(3)]) / e for e in (.8, 2., 4.5)]).mean(0), 0, 1) ** .8; V = -d; into = np.clip(rim - hh, 0, None); inside = r < R - 1.9 + .3 * np.sin(4 * th); inside &= hh > TALL - 9; pic = np.zeros(sx.shape + (3,), F)
    if night:
        l = np.stack([FL[i] - q[i] for i in range(3)]); m = np.sqrt((l ** 2).sum(0)); l = l / m; direct = np.clip((n * l).sum(0) * .85 + .15, 0, 1) * (14 / m) ** 1.3 * np.where(inside | (hh > rim - 2.2), 1, 0); near = .86 * np.exp(-(into / 11.5) ** 1.15) + .20 * np.exp(-into / 34); near = near * (1 + .12 * np.clip(n[2], 0, 1)) * (1 + .05 * noise(g, sx.shape, 2.2 * k2)); near = np.where(inside, 1.02, near)
        run = np.zeros_like(x)
        for a, w_, y_, down, end in RUNS: run = np.maximum(run, np.exp(-(np.angle(np.exp(1j * (th - a))) * R / w_) ** 2) * (hh < TALL + y_) * (hh > TALL + y_ - down - 2))
        near = near * (1 - .12 * run); wx = ramp(near, [(0, "#2A1A1E"), (.10, "#5E3420"), (.24, "#A75C26"), (.45, "#E8953C"), (.70, "#FFC56A"), (1, "#FFECB4")]) * (.62 + .38 * ao)[..., None] + lin("#FFD890") * (.30 * direct)[..., None]
        wx += lin("#5878B8") * (.05 * np.clip(-n[0], 0, 1) * (1 - near))[..., None] + lin("#E08A3C") * (.10 * np.clip(-n[1] + .3, 0, 1) * np.exp(-hh / 7))[..., None]; hv = l + V[:, None, None]; hv /= np.sqrt((hv ** 2).sum(0)); wx += lin("#FFF0C8") * (.25 * np.clip((n * hv).sum(0), 0, 1) ** 40 * (hh > rim - 3))[..., None]
        shine = np.clip((n * hv).sum(0), 0, 1); pl = lin("#101C44") * (.30 + .5 * np.clip(n[1], 0, 1))[..., None] + lin("#FFA850") * ((.07 * np.clip(n[1], 0, 1) + .9 * shine ** 60) * step(R - 3, R + 7, r))[..., None] + lin("#FF9A3C") * (.22 * np.exp(-(r - R).clip(0) / 3.4) * np.clip(n[1], 0, 1))[..., None]
    else:
        win = np.array([-.42, .52, -.74], F); lit = np.clip((n * win[:, None, None]).sum(0) * .62 + .38, 0, 1); room = np.clip((n * np.array([-.50, .42, .76], F)[:, None, None]).sum(0) * .5 + .5, 0, 1); thin = np.exp(-(into / 6.5) ** 1.2); e = np.clip(1 - (n * V[:, None, None]).sum(0), 0, 1)
        base = lin("#F6E3BE") * np.ones_like(pic); wx = base * ((.15 + .62 * lit ** 1.4 + .30 * room ** 1.3) * (.45 + .55 * ao))[..., None] + lin("#FFCE88") * (.62 * thin * (.55 + .45 * lit))[..., None] + lin("#DCE6F4") * (.30 * e ** 2.6 * step(-.2, .6, -n[0]))[..., None]; wx = wx * (1 + .03 * noise(g, sx.shape, 2.4 * k2) + .012 * noise(g, sx.shape, .4 * k2))[..., None]; wx *= (.80 + .20 * step(0, 9, hh))[..., None]
        ref = -V[:, None, None] + 2 * (n * V[:, None, None]).sum(0) * n; wdw = step(-.05, .25, ref[1]) * step(.9, .55, ref[1]) * step(.1, -.3, ref[2]); pl = lin("#1D3468") * (.35 + .75 * np.clip(n[1], 0, 1))[..., None] + lin("#F4E6CC") * ((.05 + .40 * (1 - np.clip((n * V[:, None, None]).sum(0), 0, 1)) ** 3) * wdw)[..., None]
    pl = pl * (.35 + .65 * ao)[..., None]; pic = np.where(isw[..., None], wx, pl)
    # the melted wax: a clear level, bright round the wick, with the light lying on it
    lev = TALL - 3.4; tt = (o[1] - lev) / TILT; px, pz = o[0], o[2] - UP * tt; pr = np.hypot(px, pz); wet = step(R - 2.7, R - 3.1, pr) * (tt < t - .05); lap = np.exp(-((R - 3.1 - pr) / .5) ** 2)
    if night: c = ramp(np.clip(pr / (R - 3), 0, 1), [(0, "#FFF4CC"), (.35, "#FFE09A"), (1, "#FFC468")]) * .97 + (.5 * np.exp(-((px / 2.4) ** 2 + ((pz - 5) / 9) ** 2)))[..., None]
    else: c = ramp(np.clip(pr / (R - 3), 0, 1), [(0, "#CDB386"), (1, "#E2CBA0")]) * .74 + lin("#E8F0FA") * (.42 * step(-1, -9, pz + .3 * px + 1.2 * np.sin(px / 3)))[..., None]
    pic = mix(pic, c + (.25 * lap)[..., None], wet * .93); a = np.maximum(on, wet * on)
    return small(np.clip(pic, 0, 1.3) * a[..., None]), small(a), int(round(ox + x0 * k)), int(round(oy + y0 * k))


def paint(name, i, scale):
    place(name); night, k = i == 3, 4 * scale; h, w = int(round(H * k)), int(round(W * k)); y, x = (np.mgrid[:h, :w].astype(F) + .5) / k; g = np.random.default_rng(12); pic = np.zeros((h, w, 3), F); p = pane(night, k); pic[:p.shape[0]] = p[:, :w]
    fy, fx = BASE - (TALL * UP + 13) * Z_, CX                                                                                 # the flame on the screen
    # ---- the sill, a plane in perspective: boards of old wood under many coats of paint
    s = np.clip(y - EYE, 60, None); s0 = BASE - EYE; X = (x - W / 2) * s0 / s; deep = s0 / TILT; z = np.maximum(deep - deep * s0 / s, -59); X0 = CX - W / 2; tx, tz = 3., 4.; T = (int(560 * tz), int((1.18 * W + 24) * tx)); warp = noise(g, T, 26 * tz, 60 * tx); long = noise(g, T, .55 * tz, 34 * tx); threads = noise(g, T, .22 * tz, 9 * tx); tz_ = (np.arange(T[0]) / tz)[:, None]; veins = np.abs(np.sin((tz_ + 5 * warp) * .52 + 1.1 * long)) ** 9 * step(-.6, 1.2, noise(g, T, 9 * tz, 40 * tx)); brush = noise(g, T, .35 * tz, 70 * tx); broad = noise(g, T, 22 * tz, 60 * tx); chip = .8 * noise(g, T, .8 * tz, 2.6 * tx) + .6 * noise(g, T, .4 * tz, 1. * tx) + .5 * noise(g, T, 9 * tz, 26 * tx)
    ask = lambda v: look(v, (z + 62) * tz, (X + .59 * W + 12) * tx); joints = np.array(O["joints"]); jd = z[..., None] - joints; near = np.abs(jd).min(-1); jd = np.take_along_axis(jd, np.abs(jd).argmin(-1)[..., None], -1)[..., 0]; px = s ** 2 / (deep * s0)                    # jd < 0: before the gap, seen from the window
    lines = ask(long); vein = ask(veins); bump = .5 * lines + .35 * ask(threads) - 1.1 * vein + .3 * ask(brush); quiet = 1 - .45 * step(O["sharp"][0], O["sharp"][1], y)
    u = np.clip((y - SILL) / (H - SILL), 0, 1); tone = [(0, "#1C3058"), (.13, "#182A52"), (.5, "#13234A"), (1, "#0E1A3A")] if night else [(0, "#7089A6"), (.08, "#58779B"), (.24, "#446690"), (.5, "#3A5B86"), (1, "#304E77")]; wood = ramp(u, tone); wood *= (1 + quiet * (.075 * bump + .030 * ask(broad)) - .28 * vein * quiet)[..., None]; board = np.array([0, .035, -.02], F)[np.searchsorted(joints, z)]; wood *= (1 + board)[..., None]
    wear = step(1.25, 1.75, ask(chip) + 1.5 * np.exp(-near / 2.2) - .25); wood = mix(wood, lin("#A49883" if not night else "#4A4048") * (1 + .10 * lines)[..., None], .62 * wear * np.exp(-near / 6)); lipd = step(.35, 1.0, ask(chip) + 1.2 * np.exp(-near / 2) - .9)
    gap = np.exp(-(jd / 1.05) ** 4); lit_edge = np.exp(-((jd + 2.6) / 1.1) ** 2) if night else np.exp(-((jd - 2.4) / 1.1) ** 2); dark_edge = np.exp(-((jd - 2.2) / 1.6) ** 2) if night else np.exp(-((jd + 2.2) / 1.6) ** 2); wood *= (1 - .72 * gap - .16 * dark_edge * (1 - gap) + (.26 if not night else .15) * lit_edge)[..., None]
    if night:
        # the candle's light on the wood: brightest at the plate, far and soft along the boards; on its way into the blue it goes through russet, never through gray
        rr = np.hypot((X - X0) / 1.55, z * 1.05); e = np.exp(-((rr - 15).clip(0) / 47) ** .92); own = np.exp(-(((X - X0) / (24 + .34 * z.clip(0))) ** 4)) * step(4, 26, z) * np.exp(-z.clip(0) / 95); e = e * (1 - .42 * own)
        warm = ramp(e, [(0, "#1A2142"), (.06, "#2A213F"), (.16, "#4A2A33"), (.34, "#86482A"), (.62, "#C9742F"), (1, "#F2A24C")]) * (1 + quiet * (.075 * bump + .03 * ask(broad)) - .28 * vein * quiet)[..., None] * (1 - .72 * gap + .30 * lit_edge)[..., None]; wood = mix(wood, warm, step(0, .16, e))
    else:
        sheen = np.exp(-(z + 59) / 62) * (1 + .22 * bump * step(-59, 60, z)); wood += lin("#F6E2C0") * (.34 * sheen.clip(0) * (1 - gap))[..., None]; sh = np.exp(-((X - X0 - .30 * (z + 6)) / (22 + .10 * z.clip(0))) ** 4) * step(-8, 10, z) * np.exp(-z.clip(0) / 74); wood *= (1 - .50 * sh)[..., None]
    corner = np.exp(-(z + 59) / 7.); wood *= (1 - .62 * corner)[..., None]; rad = np.hypot((X - X0), z - (2 if night else 3)); wood *= (1 - .78 * step(30, 23, rad) - .20 * step(42, 25, rad))[..., None]
    # what the paint mirrors: the candle, stretched and broken by the brush marks
    C, A, cx, cy = candle(night, k); full = np.zeros((h, w, 3), F); cov = np.zeros((h, w), F); m = np.s_[cy:cy + C.shape[0], cx:cx + C.shape[1]]; full[m] = C; cov[m] = A; ax = BASE + 5.4; back = 2 * ax - y; wob = .7 * lines + .5 * ask(brush); mir_ = look(full, back * k, (x + wob * 1.6) * k) * step(ax, ax + 1.2, y)[..., None]; mir_ = mix(blur3(mir_, 1.6 * k, .8 * k), blur3(mir_, 5 * k, 2.6 * k), step(ax, ax + 26, y)); wood += mir_ * ((.20 if night else .13) * np.exp(-(y - ax).clip(0) / 13) * (1 - .6 * gap))[..., None]
    # what is close to the eye is out of focus
    soft1, soft2 = blur3(wood, .35 * k), blur3(wood, .8 * k); u = step(O["sharp"][0], O["sharp"][1], y); v = step(O["sharp"][1], O["sharp"][2], y); wood = mix(mix(wood, soft1, u), soft2, v); pic = mix(pic, wood, step(-.15, .15, y - SILL))
    # ---- the frame: a rail with its slanted putty edge, and the post at the left, against the light
    gr = noise(g, (h, w), .22 * k, 16 * k); gv = noise(g, (h, w), 16 * k, .22 * k); ch = noise(g, (h, w), .32 * k, .75 * k) + .5 * noise(g, (h, w), .14 * k, .3 * k) + .3 * noise(g, (h, w), 5 * k, 9 * k)
    def frame(d, size, slope_, grain, dist):
        """d: from the outer side inward to the glass; size: how broad it is; slope_: how broad its slanted edge."""
        q = d / size; flat = size - slope_; f = step(flat - .25, flat + .25, d); bead = np.exp(-((d - flat + .7) / .42) ** 2); ridge = np.exp(-((d - flat + 1.6) / .5) ** 2); last = np.exp(-((size - d) / .45) ** 2)
        if night: v = np.clip(dist / .63 * (1 - .40 * f + .9 * ridge + 1.3 * last), 0, 1.25); c = mix(lin("#1A2B54") * (1 - .25 * f)[..., None], ramp(v, [(0, "#1A2142"), (.08, "#2A2340"), (.22, "#4E2E34"), (.5, "#9A5630"), (1, "#E0913F"), (1.25, "#FFC873")]), step(0, .16, v))
        else: c = lin("#4C6A8C") * (1 - .10 * q)[..., None] * (1 - f)[..., None] + lin("#A9B6BE") * (f * (.72 + .5 * (d - flat).clip(0) / slope_))[..., None] + lin("#D8DCDC") * (.16 * ridge + .35 * last)[..., None]
        c = c * (1 - .55 * bead)[..., None] * (1 + .045 * grain)[..., None]; bare = step(2.05, 2.45, ch + 1.0 * ridge + .5 * last - .3); return mix(c, lin("#A89A86" if not night else "#5A4A48") * np.ones_like(c), .70 * bare)
    li = 1.5 * (59 / np.sqrt(59 ** 2 + (x - CX) ** 2 + (1.1 * (y - fy)) ** 2)) ** 3 * .42; d1 = SILL - y; size = SILL - RAIL; c = frame(d1, size, 5., gr, li); c *= (1 - .5 * np.exp(-d1.clip(0) / 1.2))[..., None]; on = step(-.15, .15, d1) * step(size + .15, size - .15, d1); sh = np.exp(-(d1 - size).clip(0) / 1.1) * (d1 > size); pic = mix(pic * (1 - .35 * sh)[..., None], c, on)
    for d2 in [x + 3.5 + .012 * (y - 100)] + ([W - x + 3.5 + .012 * (y - 100)] if name == "wide" else []):
        s2 = 11.; c = frame(d2, s2, 4.6, gv, li * .8); on2 = step(s2 + .15, s2 - .15, d2) * step(-.15, .15, d1) * np.where(d1 < size, step(-.2, .2, (s2 - d2) - (size - d1)), 1); sh = np.exp(-(d2 - s2).clip(0) / 1.1) * (d2 > s2) * (d1 > size); pic = mix(pic * (1 - .35 * sh)[..., None], c * (1 - .4 * np.exp(-((s2 - d2 - size + d1) / .4) ** 2) * (d1 < size))[..., None], on2)
    # ---- the candle
    pic = pic * (1 - cov)[..., None] + full; front = cov.copy(); lev = -(TALL - 3.4) * UP; x_, y_ = x, y; x, y = (x - CX) / Z_, (y - BASE) / Z_; k = k * Z_                     # from here on in the measure of the candle
    def rod(pts, wd): return np.maximum.reduce([step(wd / 2 + .12, wd / 2 - .12, np.hypot(x - np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1) * (c - a) - a, y - np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1) * (e - b) - b)) for (a, b), (c, e) in zip(pts, pts[1:])])
    wick = rod([(0, lev), (.1, lev - 3.4), (.7, lev - 5.4), (1.7, lev - 6.7)], 1.15); front = np.maximum(front, wick); tip = (1.7, lev - 6.7); em = np.exp(-np.hypot(x - tip[0], y - tip[1]) / .9)
    if night:
        Y = (lev - 1.8 - y) / 32.; Xf = x - .5 * Y; v = np.clip(1 - Y, 0, 1); half = 4.8 * v ** .80 * np.sqrt(np.clip(1 - v ** 7, 0, 1)) * 1.12; ins = half - np.abs(Xf); up = (Y > 0) & (Y < 1); body = step(-.28, .55, ins) * up; core = step(.2, 1.9, ins) * step(.10, .30, Y); body = blur(body, .16 * k); zone = np.exp(-((Y - .12) / .085) ** 2) * np.exp(-(Xf / 2.2) ** 2)
        fl = ramp(np.clip(Y, 0, 1), [(0, "#4A62C8"), (.07, "#7A6AA0"), (.16, "#F09A3E"), (.40, "#FFC04E"), (.8, "#FFB040"), (1, "#F58A2A")]) * 1.05; fl = mix(fl, lin("#FFF8DE") * 1.5 * np.ones_like(fl), core * (1 - .55 * zone)); alpha = body * (.45 + .55 * step(.05, .22, Y)); pic = mix(pic, lin("#1C1210") * np.ones_like(pic) + lin("#FF8A34") * (1.2 * em)[..., None], wick); pic = mix(pic, fl, alpha * (1 - .5 * wick))
        src = fl * alpha[..., None]; pic += blur3(src, 1.6 * k) * .30 + blur3(src, 7 * k) * .55 + blur3(src, 22 * k) * .55 * step(O["dark"] - 12, O["dark"] + 8, y_)[..., None]; front = np.maximum(front, step(.02, .5, alpha))
    else:
        pic = mix(pic, lin("#2A2020") * np.ones_like(pic) + lin("#FF6A22") * (1.5 * em ** 1.6)[..., None], wick); pic += lin("#FF7A30") * (.10 * np.exp(-np.hypot(x - tip[0], y - tip[1]) / 2.4))[..., None]
        # the smoke: a thin sheet that folds as it rises; where it lies edge-on it is seen as a line
        kk = 2 * k / Z_; D = np.zeros((2 * h, 2 * w), F); u = np.linspace(0, 1, 2600); top = (O["ends"] - BASE) / Z_; ty = tip[1] - .6 - u * (tip[1] - .6 - top); mid = tip[0] + 1.2 * np.sin(u * 5) * u + 17 * u ** 1.6 + 4.6 * np.sin(u * 9.4 + .2) * u ** 1.1; amp = .14 + 4.6 * u ** 1.6
        for q in np.linspace(-1, 1, 260): xs = mid + amp * np.sin(u * 8.5 + q * 2.6 + .5) * (.5 + .5 * q); ys = ty + 1.8 * u * np.cos(u * 9 + 2.2 * q); np.add.at(D, (((ys * Z_ + BASE) * kk).astype(int).clip(0, 2 * h - 1), ((xs * Z_ + CX) * kk).astype(int).clip(0, 2 * w - 1)), (1 - step(.45, 1, u)) * (.35 + .65 * step(0, .05, u)))
        D = small(blur(D, .8, .8)); D = 1 - np.exp(-D * .10); D = .80 * D + .45 * blur(D, .9 * k); pic = mix(pic, lin("#F3F1EC") * np.ones_like(pic), np.clip(.66 * D, 0, .8))
    lo = np.clip((y_ - SILL) / (H - SILL), 0, 1); near = np.where(y_ > SILL, .16 + .62 * lo ** .7, .10); near = near * (1 - front) + .34 * front
    return fine(np.clip(pic, 0, 1).astype(F), .006), front, np.clip(near, 0, 1).astype(F)


if __name__ == "__main__":
    both(__file__, {"name": "An Evening In", "about": "A thick candle on an old windowsill, rain on the pane behind it. By day it has just been blown out; by night it burns.", "added": "2026-12-29", "tags": ["candle", "rain", "window", "evening", "drops", "cozy", "quiet", "light", "day and night"]}, paint, {"tall": .245, "wide": .30}, over=1, jobs=1, quality=92)
