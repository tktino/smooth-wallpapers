#!/usr/bin/env python3
"""A desk in the afternoon: walnut, a sheet of paper, a strip of brushed steel and one pencil, with the light of a window across them. At night the moon comes in by the same window, and a lamp is on.
Painted from shapes, shadows and noise, nothing else.
  python3 make.py                      writes the four pictures and what stands in front
  python3 make.py quick <folder> [wide]   only looks"""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import both

F = np.float32
def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class Desk:
    """Units: the picture is 1 high, y down, x from the middle."""
    def __init__(s, h, w): s.h, s.w = h, w; y, x = np.mgrid[0:h, 0:w]; s.y = (y + .5) / h; s.x = (x + .5 - w / 2) / h
    def blur(s, a, sx, sy=None):
        sy = sx if sy is None else sy; k = int(min(.10, 3 * max(sx, sy) + .01) * s.h); p = np.pad(a.astype(F), k, mode="edge"); fy, fx = np.fft.fftfreq(p.shape[0])[:, None], np.fft.rfftfreq(p.shape[1])[None]
        return np.fft.irfft2(np.fft.rfft2(p) * np.exp(-2 * np.pi ** 2 * ((sx * s.h * fx) ** 2 + (sy * s.h * fy) ** 2)), p.shape)[k:-k or None, k:-k or None]
    def noise(s, seed, lx, ly, turn=0.):      # smooth noise with these lengths, the same at every size
        r = np.random.default_rng(seed); n = 56; a = r.uniform(0, 6.283, n); b = r.normal(0, 1, (n, 2)); c, d = np.cos(turn), np.sin(turn); u, v = s.x * c + s.y * d, -s.x * d + s.y * c; return sum(np.cos(b[i, 0] * u / lx + b[i, 1] * v / ly + a[i]) for i in range(n)) * (2 / n) ** .5
    def grain(s, seed, sx, sy):     # drawn wider than the picture, so that no streak ends at its border
        k, j = int(3 * sx * s.h) + 2, int(3 * sy * s.h) + 2; g = np.random.default_rng(seed).normal(0, 1, (s.h + 2 * j, s.w + 2 * k)); fy, fx = np.fft.fftfreq(g.shape[0])[:, None], np.fft.rfftfreq(g.shape[1])[None]
        g = np.fft.irfft2(np.fft.rfft2(g) * np.exp(-2 * np.pi ** 2 * ((sx * s.h * fx) ** 2 + (sy * s.h * fy) ** 2)), g.shape)[j:-j, k:-k]; return g / g.std()
    def aa(s, d): return np.clip(.5 - d * s.h, 0, 1)
    def box(s, x, y, w, h, a, r=.002): c, n = np.cos(a), np.sin(a); u, v = (s.x - x) * c + (s.y - y) * n, -(s.x - x) * n + (s.y - y) * c; p, q = np.abs(u) - w + r, np.abs(v) - h + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r, u, v
    def moved(s, m, dx, dy):        # the shape of a thing, laid where its shadow falls
        i = np.clip(np.arange(s.h) - round(dy * s.h), 0, s.h - 1); j = np.clip(np.arange(s.w) - round(dx * s.h), 0, s.w - 1); return m[i][:, j]
def desk(h, w, night):
    wide = w > h; s = Desk(h, w); x, y = s.x, s.y; ax = .012
    # walnut: long grain across the desk, dark pores, three boards
    yy = y + .010 * s.noise(1, .30, .11) + .0025 * s.noise(2, .10, .02); bd = np.floor((yy + .115) / .235); t = .5 + .5 * np.sin(yy * 170 + 2.8 * s.noise(3, .55, .05) + bd * 2.1); f = s.grain(4, .030, .0006); p = np.clip(s.grain(5, .012, .0005) - 1.5, 0, 2)
    wood = lin("#5A3D2B") * (1 - .30 * t + .09 * f + .10 * np.sin(bd * 2.3))[..., None] * (1 - .30 * np.clip(p, 0, 1))[..., None]; seam = np.abs((yy + .115) / .235 - np.round((yy + .115) / .235)) * .235; wood *= (1 - .75 * np.exp(-(seam / .0011) ** 2))[..., None]
    alb, hgt = wood.copy(), np.zeros((h, w)); gloss = np.full((h, w), .035) * (1 + .3 * f)
    # what lies on it: outline, height above the desk, look
    things = []
    d, u, v = s.box(*((.11, .850, .520, .330) if wide else (.075, .800, .330, .330)), -.115 if not wide else -.050, .0015); fib = s.grain(6, .0012, .0012) * .012 + s.noise(7, .05, .05) * .006; things.append((d, .0016, lin("#CFC3AC") * (1 + fib)[..., None], .0)); u2, v2 = u, v; paper = d
    d, u, v = s.box(-.100, .985, 1.3 if wide else .420, .092, .012 if wide else .030, .003); br = s.grain(8, .060, .0004) * .055 + s.grain(9, .02, .0006) * .03; things.append((d, .0050, None, br)); steel = (d, u, v)
    a = tilt = -.22 if wide else -.40; L = .135 if wide else .098; px, py = (-.02, .3700) if wide else (.012, .3420); c, n = np.cos(a), np.sin(a); u, v = (x - px) * c + (y - py) * n, -(x - px) * n + (y - py) * c; R = .0105 if wide else .0076; q = np.where(u < -L + .254 * L, R * np.clip((u + L) / (.254 * L), .02, 1), R); pen = np.maximum(np.abs(v) - q, np.maximum(-L - u, u - L))
    # light: a tall window with six panes, its edges softer the farther the bar is away
    if night: tint, amb, dirx = lin("#8FB0E8") * .52, lin("#30415F") * .20, (.55, .84)
    else: tint, amb, dirx = np.array([1.10, .95, .76]) * 1.45, np.array([.56, .55, .56]) * .80, (.55, .84)
    k = .52; lx, ly = x - k * (y - .5) * -1, y + .10 * x; pane = np.zeros((h, w))
    for i in (-2.35, -1.35, 1, 2, 4.35) if wide else range(2):
        for j in range(4): e = .0085; cx, cy = -.150 + .185 * i, .085 + .255 * j; pane = np.maximum(pane, sm(.082 + e, .082 - e, np.abs(lx - cx)) * sm(.115 + e, .115 - e, np.abs(ly - cy)))
    leaf = np.zeros((h, w))
    rnd = np.random.default_rng(12)
    for bx, by, an, n_, bow in ((.32, .575, -2.75, 5, .9), (-.31, .90, -.35, 5, -1.1)):       # two twigs before the window
        for g in range(n_ + 1):
            t = .040 + .046 * g; dr = an + bow * t; cx, cy = bx + t * np.cos(an + bow * t / 2), by + t * np.sin(an + bow * t / 2)
            for sg in ((-1, 1)[g % 2],) if g < n_ else (0,):
                a_ = dr + sg * rnd.uniform(.55, 1.0); l = rnd.uniform(.030, .040); c, n = np.cos(a_), np.sin(a_); u, v = (x - cx) * c + (y - cy) * n, -(x - cx) * n + (y - cy) * c; v = v - rnd.uniform(-2.5, 2.5) * u * u; w_ = rnd.uniform(.013, .018) * np.sin(np.clip(u / (2 * l), 0, 1) ** .75 * np.pi) ** 1.15; leaf = np.maximum(leaf, sm(.0015, -.0015, np.abs(v) - w_) * (u > 0) * (u < 2 * l))
            if g: leaf = np.maximum(leaf, sm(.0014, -.0014, np.hypot(x - ox_, y - oy_) + np.hypot(x - cx, y - cy) - np.hypot(cx - ox_, cy - oy_) - .0002))
            ox_, oy_ = cx, cy
    leaf = s.blur(leaf, .0045); sun = pane * (1 - .62 * leaf); quiet = .50 * sm(.33, .23, y); sun = sun * (1 - quiet) + .42 * quiet        # softer behind the clock
    def drop(m, z, o=1.): return s.blur(s.moved(m, dirx[0] * z, dirx[1] * z), .0006 + .10 * z)
    shade, occ = np.ones((h, w)), np.ones((h, w)); out = None
    for d, z, c, g in things:
        m = s.aa(d); b = drop(m, z * 1.6) * (1 - m); shade = shade * (1 - m) + m; shade *= 1 - .92 * b; occ = occ * (1 - m) + m; occ *= 1 - .45 * s.blur(m, .0035 + z) * (1 - m); alb = alb * (1 - m)[..., None] + (c if c is not None else lin("#8E949B") * (1 + g)[..., None]) * m[..., None]
    pm = s.aa(pen); sh = s.blur(s.moved(pm, dirx[0] * .012, dirx[1] * .012), .0016); shade *= 1 - .93 * sh; occ *= 1 - .5 * s.blur(s.moved(pm, .001, .003), .005)
    img = alb * (sun[..., None] * shade[..., None] * tint + occ[..., None] * amb)
    if night:      # a lamp stands below, out of the picture
        r = np.hypot((x - .20) / 1.0, (y - 1.10) / 1.05); lamp = .62 * np.exp(-(r / .33) ** 2) + .16 * np.exp(-(r / .75) ** 2); img = img + alb * (lamp * occ)[..., None] * np.array([1.30, .72, .33])
    # steel answers the light in long bands, wood with a dull shine
    sd, su, sv = steel; m = s.aa(sd); band = np.exp(-((su - .06) / .10) ** 2) + .55 * np.exp(-((su + .22) / .06) ** 2); img += (m * (band * (.10 if night else .34) + .02) * (1 + 2.2 * things[1][3]))[..., None] * ((np.array([1.2, .85, .55]) if night else np.array([1.05, 1., .94]))); img += (np.exp(-np.abs(sd + .0010) / .0007) * m * (.16 if night else .55) * (sv < 0))[..., None]
    pd = things[0][0]; img += (np.exp(-np.abs(pd + .0006) / .0005) * s.aa(pd) * (v2 < 0) * (1 - m) * (.03 if night else .10))[..., None]; img += (gloss * (1 - s.aa(pd)) * (1 - m) * (.35 + .65 * sun * shade))[..., None] * (tint * .32 + amb * .5)
    # the pencil: steel, with a black grip
    a = tilt; c, n = np.cos(a), np.sin(a); u, v = (x - px) * c + (y - py) * n, -(x - px) * n + (y - py) * c; t = np.clip(v / np.maximum(q, 1e-5), -1, 1); nz = np.sqrt(1 - t * t); sp = np.exp(-((t + .52) / .13) ** 2) * 1.5 + np.exp(-((t - .55) / .2) ** 2) * .22 + .20 * nz + .05; body = (sp * (.62 if night else .85))[..., None] * (lin("#C9D6F0") if night else np.array([1.04, 1., .93])) * (.45 + .75 * s.blur(sun, .004) * 1)[..., None]
    grip = (u > -L + .27 * L) & (u < -L + .76 * L); kn = .5 + .5 * np.sin(u * 2600); body = np.where(grip[..., None], body * (.10 + .14 * kn[..., None]), body); ring = (np.abs(u + L - .262 * L) < .0016) | (np.abs(u + L - .775 * L) < .0016) | (np.abs(u - L + .10 * L) < .0016); body = np.where(ring[..., None], body * .45, body); body = np.where((u < -L + .006)[..., None], body * .25, body)
    clip_ = np.maximum(np.abs(v + .0005) - .0024, np.abs(u - .59 * L) - .27 * L); cm = s.aa(clip_) * pm; body = body * (1 - .45 * (s.aa(clip_ - .0012) * pm))[..., None]; body = body * (1 - cm)[..., None] + (np.array([1., .98, .93]) * (.22 if night else .75)) * cm[..., None]
    if night: body = body + (np.exp(-((t - .72) / .16) ** 2) * .24)[..., None] * np.array([1.3, .72, .33])
    img = img * (1 - pm)[..., None] + body * pm[..., None]
    img = np.maximum(img, 0); l = (img @ np.array([.2126, .7152, .0722]))[..., None]; g = lambda z: np.where(z < .42, z, .42 + .58 * (1 - np.exp(-(z - .42) / .58))); return np.clip(img * g(l) / np.maximum(l, 1e-5), 0, 1), pm, s.aa(things[0][0]), m


def paint(name, i, over):
    w, h = {"tall": (1082, 2342), "wide": (2200, 1400)}[name]; a, pen, paper, steel = desk(round(h * over), round(w * over), i == 3); c = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
    c = np.clip(c + np.random.default_rng(1).normal(0, .0045, c.shape[:2])[..., None], 0, 1).astype(F) ** 2.2; far = .30 + .12 * paper; far = np.maximum(far, .55 * steel); return c, pen.astype(F), np.maximum(far, pen).astype(F)


if __name__ == "__main__":
    # The pencil lies wholly between the clock and the cards. So the peak is not its tip but the place that comes to stand at the foot of the clock.
    both(__file__, {"name": "Clear Desk", "category": "made-by-hand", "about": "A pencil, a sheet of paper, and the sun across the desk. At night the moon comes in, and a lamp is on.", "added": "2026-12-29",
                    "tags": ["desk", "wood", "paper", "steel", "pencil", "window", "light", "calm", "realistic", "day and night"]}, paint, {"tall": .2459, "wide": .2793}, over=1.5, jobs=2, quality=92)
