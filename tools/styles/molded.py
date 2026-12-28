"""Poured Sweets, second way: jelly poured into a mold. Every piece has a height at each point, and the light is followed through it: it bends as it goes in, loses the colors that the jelly keeps,
gathers behind, and falls on the ground beside. The eye looks down through the same jelly. So thin places are pale, thick ones deep, and the ground beside a piece is lit in its color."""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import edt, soft, step, slope, fill, stroke
from foil import room as mirrored

M = 864; K = M / 108
YS, XS = np.mgrid[0:M, 0:M].astype(np.float32) / K
SUN = np.array([.46, .58, -.62]); SUN = SUN / np.linalg.norm(SUN); BEND = 1 / 1.40
blur = lambda a, r: soft(a, max(1, round(r * K / 1.6))) if a.ndim == 2 else np.stack([soft(a[..., i], max(1, round(r * K / 1.6))) for i in range(a.shape[-1])], -1)
at = lambda q, x, y: q[np.clip((y * K).astype(np.int32), 0, M - 1), np.clip((x * K).astype(np.int32), 0, M - 1)]
lin = lambda c: rgb(c).astype(np.float32) ** 2.2
keeps = lambda c: -np.log(np.clip(lin(c), .004, .97)) / 27            # what one unit of jelly takes away


def bent(d, n, k):
    """Where a ray goes on, from thin into thick."""
    c = -(n * d).sum(-1); return k * d + (k * c - np.sqrt(np.maximum(1 - k * k * (1 - c * c), 0)))[..., None] * n


def path(d, A, w=0):
    return np.asarray(stroke(trace(d), w, A, M) if w else fill(trace(d), A, M), np.float32)


def shape(p, A, z):
    """The height of a piece: up a slope on every side, round at the top edge, a little sunken in the middle."""
    m = np.zeros((M, M), np.float32)
    for q in p["body"]: m = np.maximum(m, path(q[0], A, q[1] if len(q) > 1 else 0))
    r = p.get("melt", 2.4) * z; m = np.clip((blur(m, r) - .5) * r * K * .9 + .5, 0, 1); d = blur(edt(m > .5) / K / z, .35); H = p.get("h", 17); w = min(p.get("slope", 8), max(d.max() * .96, .5)); u = np.clip(d / w, 0, 1)
    h = H * np.clip(.10 * step(0, .06, u) + .90 * np.sin(u * math.pi / 2) ** .9, 0, 1) - p.get("dip", .10) * H * step(w * .75, w * 1.9, d)
    for q in p.get("domes", ()):                            # round parts: middle, half width, half height, how high, turn
        x, y, a, b, up = q[:5]; t = math.radians(q[5] if len(q) > 5 else 0); B = np.linalg.inv(A); X, Y = B[0, 0] * XS * K + B[0, 1] * YS * K + B[0, 2], B[1, 0] * XS * K + B[1, 1] * YS * K + B[1, 2]; X, Y = X - x, Y - y; X, Y = X * math.cos(t) + Y * math.sin(t), Y * math.cos(t) - X * math.sin(t)
        e = up * np.sqrt(np.clip(1 - (X / a) ** 2 - (Y / b) ** 2, 0, 1)); j = p.get('join', 1.5); h = j * np.logaddexp(h / j, e / j)
    for q in p.get("cuts", ()):                             # pressed in by the mold: line or field, width, how deep, how soft
        h = h - q[2] * blur(path(q[0], A, q[1]), (q[3] if len(q) > 3 else .9) * z)
    h = np.minimum(h, max(H * 2.2, max([q[4] * 1.35 for q in p.get('domes', ())] + [0])) * np.clip(d / max(w * .8, .5), 0, 1) ** .55); h = np.maximum(h, .6 * step(0, .8, d)) * z
    if p.get("tube"):                                       # a stick, or the wall of a coin: from here to there, how thick
        x, y, X, Y, a = p["tube"]; e = A @ np.array([[x, X], [y, Y], [1, 1]]) / K; u = np.array([e[0, 1] - e[0, 0], e[1, 1] - e[1, 0]]); u = u / np.hypot(*u); off = (-(XS - e[0, 0]) * u[1] + (YS - e[1, 0]) * u[0]) / (a * z)
        t = a * z * np.sqrt(np.clip(1.02 - off ** 2, 0, 1)); h = (t + np.minimum(h - H * z, 0) * .25 if p.get("cuts") else t) * step(0, .4, d)
    return m, blur(h, .45) * (m > .02)


def look(p, A, z, floor, g):
    """One piece on what lies below. Gives its picture, its mask, and what light does to the ground around it."""
    m, h = shape(p, A, z); on = m > .5; k = np.broadcast_to(keeps(p["color"]), (M, M, 3)).copy(); milk = np.zeros((M, M), np.float32); tint = np.ones((M, M, 3), np.float32)
    for q in p.get("zones", ()): f = blur(path(q[1], A, q[2] if len(q) > 2 else 0), (q[3] if len(q) > 3 else 2.2) * z)[..., None]; k = k * (1 - f) + keeps(q[0]) * f
    k = k / z * p.get("strong", 1)
    back = np.full((M, M), p.get("back", 0.) * z, np.float32); foam = np.full((M, M), 1. if p.get("back") else 0., np.float32)
    for q in p.get("foam", ()): f = blur(path(q[0], A, q[1] if len(q) > 1 else 0), .5 * z); back = back * (1 - f) + (h - .25 * z) * f; foam = np.maximum(foam, f)
    back = np.minimum(back, np.maximum(h - .1, 0)); s = slope(blur(h, .25)) * K; n = np.concatenate([-s, np.ones((M, M, 1))], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True)

    # the light on its way through
    ys, xs = np.nonzero(on); nn, x, y, zed = n[ys, xs], xs / K, ys / K, h[ys, xs].copy(); c = np.clip(-(nn @ SUN), 0, 1); e = c / nn[:, 2] / -SUN[2] * (1 - .04 - .96 * (1 - c) ** 5); d = bent(np.broadcast_to(SUN, nn.shape), nn, BEND)
    ds = zed / np.maximum(-d[:, 2], .15) / 30; live = np.ones(len(x), bool); lost = np.zeros((len(x), 3), np.float32); x, y = x.astype(np.float32), y.astype(np.float32)
    for _ in range(30):
        x, y, zed = np.where(live, x + d[:, 0] * ds, x), np.where(live, y + d[:, 1] * ds, y), np.where(live, zed + d[:, 2] * ds, zed); lost += at(k, x, y) * (ds * live)[:, None]; live &= (zed <= at(h, x, y)) & (zed > at(back, x, y))
    out = zed > at(h, x, y) - 1e-3; far = np.where(out, np.clip(zed, 0, None) / -SUN[2], 0); x, y = x + SUN[0] * far, y + SUN[1] * far; power = e[:, None] * np.exp(-lost)
    ix, iy = np.clip((x * K).astype(int), 0, M - 1), np.clip((y * K).astype(int), 0, M - 1); E = np.stack([np.bincount(iy * M + ix, power[:, i], M * M).reshape(M, M) for i in range(3)], -1).astype(np.float32); inside = blur(E, .75 * z) * .72 + blur(E, 4 * z) * .34; beside = blur(E, 1.5 * z) * .7 + blur(E, 5 * z) * .5
    if p.get("back"): beside = beside + np.roll(blur(np.exp(-k * 14 * z) * on[..., None], 3.4 * z), (int(7.5 * z * K), int(5.5 * z * K)), (0, 1)) * .5

    gate = np.zeros((M, M), np.float32); sx, sy = int(6 * z * K), int(7.6 * z * K); gate[sy:, sx:] = m[:-sy, :-sx]; beside = beside * step(.05, .75, blur(gate, 4 * z))[..., None]

    # the eye's way down
    v = bent(np.broadcast_to(np.array([0., 0., -1.]), n.shape), n, BEND); t = np.maximum(h - back, 0) / np.maximum(-v[..., 2], .3); X, Y = XS + v[..., 0] * t, YS + v[..., 1] * t; keep = np.exp(-k * t[..., None]); bed = at(blur(floor, .8), X, Y); ff = at(foam, X, Y)[..., None]; bed = bed * (1 - ff) + np.array([.97, .92, .86]) * ff
    sky = np.exp(-k * (h * 1.1)[..., None]); seen = bed * (at(inside, X, Y) * 1.02 + .23 * at(sky, X, Y)) * keep
    haze = blur(E, 5 * z) * .55 + .30 * np.exp(-k * 11 * z); seen = seen + (1 - np.exp(-.020 * t / z))[..., None] * haze * np.exp(-k * t[..., None] * .4)      # jelly is never quite clear
    solid = foam * step(1.2 * z, .3 * z, h - back); shade = np.clip(-(n @ SUN), 0, 1) / -SUN[2]; seen = seen * (1 - solid[..., None]) + (np.array([.98, .92, .83]) * (.62 + .34 * blur(shade.astype(np.float32), .8 * z))[..., None]) * solid[..., None]

    # air: a few round holes in the depth, dark toward the light and bright away from it
    dd = edt(on) / K
    for _ in range(p.get("air", 3)):
        yy, xx = np.nonzero(dd > min(6 * z, dd.max() * .7)); i = g.integers(len(yy)); a, b, R = xx[i] / K, yy[i] / K, g.uniform(.9, 2.1) * z; e = np.hypot(XS - a, YS - b) / R; side = ((XS - a) * .62 + (YS - b) * .78) / R; w = np.exp(-((e - .82) / .22) ** 2)
        seen = seen * (1 - .45 * w * np.clip(-side + .2, 0, 1))[..., None]; seen = seen + (w * np.clip(side, 0, 1) * .5 + .6 * np.exp(-((XS - a + .35 * R) ** 2 + (YS - b + .4 * R) ** 2) / (.17 * R) ** 2))[..., None] * (.4 + .6 * keep)

    # what the skin mirrors: a window up on the left, the pale room around
    if not p.get("sugar"):
        q = 2 * n[..., 2:] * n; fr = .04 + .96 * (1 - n[..., 2]) ** 5; wx, wy = q[..., 0] + .52, q[..., 1] + .62; win = step(.30, .20, np.abs(wx + .3 * wy)) * step(.30, .20, np.abs(wy - .2 * wx)) * (1 - .55 * np.exp(-((wx + .3 * wy) / .035) ** 2))
        seen = seen + (blur(win.astype(np.float32), .3) * p.get("shine", .62) + fr * .55 * step(-.2, .6, -q[..., 1]))[..., None]
    pic = np.clip(seen, 0, 1.4)
    if p.get("sugar"): pic = sugared(pic, on, dd, n, z, g, p["sugar"])

    # the ground: shadow where the piece stands before the sun, and in it the light that came through
    dark = np.zeros((M, M), np.float32); top = h.max()
    for i in range(1, 25): u = top * i / 24; a = u / -SUN[2]; dark = np.maximum(dark, step(.1, 1., at(h, XS + 0 - SUN[0] * a, YS - SUN[1] * a) - u))
    return pic, m, blur(np.maximum(dark, m), .9 * z), beside


# what is not clear: how it mirrors a window, how wide and how strong its sheen, how rough it is, how much light goes round inside
STUFF = dict(licorice=(.34, 7, .34, .004, .05), chocolate=(.10, 9, .30, .006, .12), sugar=(.0, 5, .06, .022, .60), gum=(.0, 6, .07, .018, .40), pearl=(.42, 20, .12, .004, .35), paper=(.0, 3, .02, .014, .50), enamel=(.62, 30, .18, .0, .12), wood=(.0, 6, .06, .02, .3), rock=(.55, 16, .22, .0015, .55), foil=(0, 0, 0, 0, 0))


def rough(g, r):
    a = g.normal(0, 1, (M, M)).astype(np.float32); f = np.fft.rfftfreq(M)[None] ** 2 + np.fft.fftfreq(M)[:, None] ** 2; a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r * K * .6) ** 2 * f), (M, M)).astype(np.float32); return a / a.std()


def solid(p, A, z, floor, g):
    """A piece that light does not go through: licorice, chocolate, pressed sugar, gum, paper, foil."""
    m, h = shape(p, A, z); win_, wide, sheen, grain, inner = STUFF[p["of"]]; c = np.broadcast_to(lin(p["color"]), (M, M, 3)).copy(); wrap = np.zeros((M, M), np.float32) + (p["of"] == "foil")
    for q in p.get("zones", ()): f = blur(path(q[1], A, q[2] if len(q) > 2 else 0), (q[3] if len(q) > 3 else .35) * z)[..., None]; c = c * (1 - f) + lin(q[0]) * f
    if p.get("foil"): wrap = path(p["foil"], A); h = h + .7 * z * blur(wrap, .25 * z) * m; c = c * (1 - wrap[..., None]) + lin(p.get("metal", GOLD)) * wrap[..., None]
    if p.get("pulled"):                                     # rock is pulled by hand: no edge in it is quite straight, no color quite even
        a, b = rough(g, 5) * .42 + rough(g, 1.6) * .07, rough(g, 5) * .42 + rough(g, 1.6) * .07; c = blur(at(c, XS + a * z, YS + b * z), .22 * z); c = np.clip(c * (1 + .05 * rough(g, 3) + .015 * rough(g, .6))[..., None], 0, 1); c = c + (1 - c) * (step(3.0, 3.8, rough(g, .45)) * .4)[..., None]
    bump = grain * (rough(g, .16) * .5 + rough(g, .5)) * z * (1 - wrap); crease = (np.maximum(.55 - np.abs(rough(g, 5)), 0) * .42 + rough(g, 3.4) * .10 + np.maximum(.35 - np.abs(rough(g, 2.4)), 0) * .16) * z * wrap * p.get("crease", 1); s = slope(blur(h + bump + crease, .22)) * K; n = np.concatenate([-s, np.ones((M, M, 1))], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    d = np.clip(-(n @ SUN), 0, 1) / -SUN[2]; hollow = np.clip(1 + (h - blur(h, 2.2 * z)) / z * .22, .45, 1.08) * np.clip(1 + (h - blur(h, .9 * z)) / z * .30, .5, 1.1); d = d * (1 - inner * .5) + blur(d.astype(np.float32), 2.5 * z) * inner * .5
    pic = c * ((.24 + inner * .30 + (.72 - inner * .25) * d) * hollow)[..., None]
    if p.get("dust"): a = step(.1, 1.5, rough(g, 2.6) + .5 * rough(g, .35) + np.clip((blur(h, 1.6 * z) - h) / z, -1, 1) * 1.2) * p["dust"]; pic = pic * (1 - a[..., None]) + lin("#9A5A34") * (.35 + .6 * d)[..., None] * a[..., None]
    q = 2 * n[..., 2:] * n; e = np.array([-.42, -.55, .72]); e = e / np.linalg.norm(e); shine = np.clip(q[..., 0] * e[0] + q[..., 1] * e[1] + (q[..., 2] - 1) * e[2], 0, 1) ** wide * sheen if wide else 0
    wx, wy = q[..., 0] + .52, q[..., 1] + .62; win = blur((step(.32, .18, np.abs(wx + .3 * wy)) * step(.32, .18, np.abs(wy - .2 * wx))).astype(np.float32), .35) * win_
    if p['of'] == 'licorice': shine = shine + .11 * np.clip(1 - n[..., 2], 0, 1) ** 1.3 * step(-.9, .5, -q[..., 1] - .4 * q[..., 0])
    pic = pic + ((shine + win) * (1 - wrap) * p.get("shine", 1))[..., None] * (.75 + .25 * np.sqrt(c))
    if wrap.any():
        v = mirrored(-q[..., 1] * .9 + .12, q[..., 0]) ** 1.5; v = blur(v.astype(np.float32), .15); gold = np.clip(c * (v * 1.32 + .10)[..., None] + (np.clip(v - .66, 0, 1) * 1.5)[..., None] * np.sqrt(c), 0, 1.3) * hollow[..., None]; pic = pic * (1 - wrap[..., None]) + gold * wrap[..., None]
    if p.get("sugar"): pic = sugared(np.clip(pic, 0, 1), m > .5, edt(m > .5) / K, n, z, g, p["sugar"])
    dark = np.zeros((M, M), np.float32); top = h.max()
    for i in range(1, 25): u = top * i / 24; a = u / -SUN[2]; dark = np.maximum(dark, step(.1, 1., at(h, XS - SUN[0] * a, YS - SUN[1] * a) - u))
    return np.clip(pic, 0, 1.4), m, blur(np.maximum(dark, m), .9 * z), np.zeros((M, M, 3), np.float32)


def spun(p, A, z, floor, g):
    """Cotton candy: thousands of thin threads round a soft body, thin and loose at the rim."""
    m = path(p["body"][0][0], A); d = blur(edt(m > .5) / K / z, .8); hill = np.zeros((M, M), np.float32)
    for x, y, r in p["puffs"]: a = A @ np.array([x, y, 1]) / K; hill = np.maximum(hill, r * z * np.sqrt(np.clip(1 - ((XS - a[0]) ** 2 + (YS - a[1]) ** 2) / (r * z) ** 2, 0, 1)).astype(np.float32))
    hill = blur(hill, 2.4 * z); s = slope(hill + rough(g, 4.5) * .45 * z) * K; n = np.concatenate([-s, np.ones((M, M, 1))], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True); l = np.clip(-(n @ SUN), 0, 1) / -SUN[2]; l = np.clip(.50 + .44 * l + .035 * rough(g, 1.2), .2, 1.15)
    t = np.clip((XS * .55 + YS * .85 - 38) / 44 + rough(g, 5) * .16, 0, 1)[..., None]; c = lin(p["color"]) * (1 - t) + lin(p["other"]) * t; c = c * (.55 + .45 * l[..., None]) + (1 - c) * (np.clip(l - .55, 0, 1) * .75)[..., None]; c = np.clip(c * np.clip(l * 1.08, 0, 1.12)[..., None], 0, 1)
    lay = Image.new("RGBA", (M, M), (244, 196, 226, 0)); pen = ImageDraw.Draw(lay, "RGBA"); body = step(0, 4.2, d + .8 * rough(g, 1.4)) * step(0, .6, d); near = blur(m, 1.2 * z) > .10; ys, xs = np.nonzero(near); wave = rough(g, 9) * .9
    for i in g.integers(0, len(ys), 26000):
        x, y = float(xs[i]), float(ys[i]); gx, gy = s[ys[i], xs[i]]; a = math.atan2(gx, -gy) + g.normal(0, .28) + wave[ys[i], xs[i]] * .55; bend = g.normal(0, .045); q = [(x, y)]; f = g.uniform(.80, 1.30) if d[ys[i], xs[i]] > 1 else 1.1; col = np.clip(c[ys[i], xs[i]] * f + max(0, f - 1.02) * .7, 0, 1) ** (1 / 2.05)
        for _ in range(int(g.integers(8, 20)) if d[ys[i], xs[i]] > 1 else 5): x += math.cos(a) * 3.4; y += math.sin(a) * 3.4; a += bend; q.append((x, y))
        if d[ys[i], xs[i]] < .5: continue
        pen.line(q, tuple(int(255 * v) for v in col) + (int(g.uniform(40, 105)),), 1 + (g.random() < .3))
    q = np.asarray(lay, np.float32) / 255; w = body + q[..., 3] * (1 - body); pic = (c * (body * (1 - q[..., 3]))[..., None] + q[..., :3] ** 2.05 * q[..., 3:]) / np.maximum(w, 1e-3)[..., None]
    sh = np.zeros((M, M), np.float32); a, b = int(4 * z * K), int(5.2 * z * K); sh[b:, a:] = body[:-b, :-a]; return pic, w, np.maximum(blur(sh, 3 * z) * .6, w), np.zeros((M, M, 3), np.float32)


def sugared(pic, on, dd, n, z, g, much):
    """Coarse grains, each a small cube with a light, a middle and a dark face; a few of them sparkle."""
    lay = Image.new("RGBA", (M, M)); pen = ImageDraw.Draw(lay); ys, xs = np.nonzero(dd > .5 * z); area = len(ys) / K / K / z / z; light = np.clip(-(n @ SUN), 0, 1.3); pic = pic * .86 + .10 * light[..., None]
    for i in g.integers(0, len(ys), int(area * .17 * much)):
        x, y, s = xs[i], ys[i], g.uniform(.62, 1.25) * z * K; c = np.clip(pic[ys[i], xs[i]], 0, 1); l = float(light[ys[i], xs[i]]); q, _ = np.linalg.qr(g.normal(0, 1, (3, 3))); q = q * np.where(q[2] < 0, -1, 1)
        for j in range(3):                                  # the three faces that look up
            a, b, u = q[:, j], q[:, (j + 1) % 3], q[:, (j + 2) % 3]; f = max(0, -float(a @ SUN)); w = np.clip(.16 + .80 * f ** 1.4 + .15 * (l - .8) + g.normal(0, .05), .03, 1); col = np.clip(c * 1.1, 0, 1) * (1 - w) + w
            pen.polygon([(x + s * (a[0] + e * b[0] + r * u[0]), y + s * (a[1] + e * b[1] + r * u[1])) for e, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))], tuple(int(255 * v ** (1 / 2.2)) for v in col) + (215,))
    q = np.asarray(lay, np.float32) / 255; pic = np.clip(pic, 0, 1) * (1 - q[..., 3:]) + q[..., :3] ** 2.2 * q[..., 3:]
    ys, xs = np.nonzero((dd > 2.5 * z) & (light > .75))
    for i in g.integers(0, len(ys), max(3, int(area / 600))) if len(ys) else ():
        a, b, r = XS - xs[i] / K, YS - ys[i] / K, g.uniform(1.6, 3) * z; pic = pic + (np.exp(-(a / .28) ** 2 - np.abs(b) / r * 3) + np.exp(-(b / .28) ** 2 - np.abs(a) / r * 3) + np.exp(-(a * a + b * b) / .55))[..., None] * .8
    return pic


@lru_cache(4)
def made(job):
    P = THINGS[job]; g = np.random.default_rng(sum(map(ord, job)) + 7); q = np.concatenate([np.array([v for s, _ in trace(b[0]) for v in s]) + e * (b[1] / 2 if len(b) > 1 else 0) for p in P for b in p["body"] for e in (-1, 1)]); lo, hi = q.min(0), q.max(0); z = 92 / max(hi - lo); mid = (lo + hi) / 2
    A = np.array([[z * K, 0, (52.4 - mid[0] * z) * K], [0, z * K, (51.6 - mid[1] * z) * K], [0, 0, 1]]); floor = np.full((M, M, 3), .93, np.float32); whole = np.zeros((M, M), np.float32); a_, lit = np.zeros((M, M), np.float32), np.zeros((M, M, 3), np.float32)
    for p in P:
        keep_ = path(p['within'], A) if p.get('within') else None
        pic, m, dark, beside = (spun if p.get('of') == 'cotton' else solid if p.get('of') else look)(p, A, z, floor, g); m = m if keep_ is None else m * keep_; dark = dark if keep_ is None else dark * keep_; fall = (1 - dark)[..., None] + dark[..., None] * .16 + beside * .95
        floor = np.clip(floor * np.where(whole[..., None] > .5, .35 + .65 * fall, fall), 0, 1.1) * (1 - m[..., None]) + pic * m[..., None]
        if p.get('of') == 'cotton': loose = (whole < .02) & (m > 0); floor[loose] = pic[loose]      # thin threads keep their own color, not that of the ground
        whole = np.maximum(whole, m); a_ = np.maximum(a_, dark); lit = lit * (1 - dark[..., None] * .5) + beside
    body = np.clip(floor * .97, 0, 1) ** (1 / 2.05)
    room = step(1.4, 6, np.minimum.reduce([XS, YS, 108 - XS, 108 - YS])); peak = lit.max(-1); f = np.clip(a_ * .25 + np.clip(peak, 0, 1.0) * .85, 0, .94) * room; glow = np.clip(lit / np.maximum(peak, .22)[..., None], 0, 1) ** (1 / 1.9) * np.clip(peak * 2.2 + .12, 0, 1)[..., None]
    alpha = whole + f * (1 - whole); inner = body; out = (inner * whole[..., None] + glow * (f * (1 - whole))[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    return made(job).resize((px, px), Image.LANCZOS)


CHERRY, ROSE, ORANGE, LEMON, LIME, MINT, SKY, GRAPE, COLA, CLEAR, BLACK = "#E30A28", "#FF4A82", "#FF6E0A", "#FFB60C", "#5CBE1A", "#0AA884", "#148AEA", "#8434D6", "#6E2C0C", "#DDF2E6", "#0C0408"
pt = lambda x, y, r, a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))


def wedge(x, y, a, r, R, gap):
    """One field of a citrus slice, with round corners once it is melted."""
    e = math.degrees(gap / R / 2); i = math.degrees(gap / max(r, 1) / 2); p = [pt(x, y, r, a + 15)] + [pt(x, y, R, a + t) for t in np.linspace(e, 30 - e, 7)]
    return "M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in p) + "Z"


def along(d, every, w, start=6):
    """Short cuts across a line, for the rings of a worm."""
    p = np.array(trace(d)[0][0]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; o = []
    for s in np.arange(start, l[-1] - start, every):
        q = [np.array([np.interp(s + e, l, p[:, i]) for i in (0, 1)]) for e in (-1, 0, 1)]; t = q[2] - q[0]; n = np.array([-t[1], t[0]]) / max(np.hypot(*t), 1e-6) * w / 2; a, b = q[1] - n, q[1] + n; o.append(f"M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}")
    return "".join(o)


HEART = "M54 96C40 84 8 64 8 36C8 12 40 8 54 32C68 8 100 12 100 36C100 64 68 84 54 96Z"
move = lambda d, x, y, s=1, t=0: "".join("M" + "L".join(f"{54 + x + s * (math.cos(math.radians(t)) * (a - 54) - math.sin(math.radians(t)) * (b - 54)):.2f} {54 + y + s * (math.sin(math.radians(t)) * (a - 54) + math.cos(math.radians(t)) * (b - 54)):.2f}" for a, b in q) + ("Z" if c else "") for q, c in trace(d))
spot = lambda x, y, X, Y, s, t: (54 + X + s * (math.cos(math.radians(t)) * (x - 54) - math.sin(math.radians(t)) * (y - 54)), 54 + Y + s * (math.sin(math.radians(t)) * (x - 54) + math.cos(math.radians(t)) * (y - 54)))
WORM = "M8 66C16 72 24 68 28 56C32 42 34 18 41 18C49 18 50 92 59 92C67 92 68 46 75 46C81 46 81 66 88 66C93 66 97 64 100 60"


pale = lambda c: '#' + ''.join(f'{int(255 * (1 - (1 - v) * .74)):02X}' for v in rgb(c))


def bear(color, x, y, s=1, t=0, **k):
    """Stands and holds its belly, as every one of them does."""
    e = [(54, 28, 18, 17, 21), (40, 14, 8, 8, 13), (68, 14, 8, 8, 13), (54, 62, 22, 29, 23), (54, 34, 8.5, 6.6, 28), (39, 57, 6.5, 13, 29, -42), (69, 57, 6.5, 13, 29, 42), (41, 89, 12, 14, 19, 16), (67, 89, 12, 14, 19, -16)]; out = "".join(egg(q[0], q[1], q[2], q[3]) for q in e[:4] + e[7:]) + turned(egg(54, 54, 8, 13), 0).replace("M", "M") * 0
    return dict(color=color, body=[(move(out, x, y, s, t),)], h=11, slope=7, melt=6, join=2.6, zones=[(pale(color), move(''.join(egg(*v) for v in ((40, 13, 9, 9), (68, 13, 9, 9), (41, 90, 13, 14), (67, 90, 13, 14))), x, y, s, t), 0, 4)], dip=0, domes=[(*spot(q[0], q[1], x, y, s, t), q[2] * s, q[3] * s, q[4] * s, (q[5] if len(q) > 5 else 0) + t) for q in e], cuts=[(move(disc(47.5, 26, 1.7) + disc(60.5, 26, 1.7), x, y, s, t), 0, 5, .4), (move("M50 37Q54 40 58 37", x, y, s, t), 1.3, 3, .4)], **k)


# a piece: its color, its outline, how high (h), how wide the slope, round parts (domes), what the mold presses in (cuts), other colors (zones), a milky layer below (back) or up to the skin (foam), sugar
THINGS = dict(
    clock=[dict(color=ORANGE, body=[(disc(54, 54, 50),)], h=15, slope=6, foam=[(disc(54, 54, 43.5),)], air=0),
           ],
    messages=[dict(color=LEMON, body=[(move(HEART, 15, -11, .80, 14),)], melt=6, h=17, slope=12, sugar=1), dict(color=ROSE, body=[(move(HEART, -14, 11, .84, -13),)], melt=6, h=19, slope=13, air=3)],
    health=[dict(color=CHERRY, body=[(WORM, 15)], h=15, slope=7.4, dip=0, zones=[(LEMON, box(56, -10, 80, 130), 0, 7)], cuts=[(along(WORM, 7, 19), 2.6, 6, .8)], sugar=.7, air=0)],
    passwords=[dict(color=SKY, body=[(turned("M54 4A24 24 0 0 1 62 50.6V60H62V98A8 8 0 0 1 46 98V50.6A24 24 0 0 1 54 4ZM54 18A10 10 0 0 0 54 38A10 10 0 0 0 54 18Z", 38),), (turned("M58 74H74A3 3 0 0 1 77 77V81A3 3 0 0 1 74 84H58ZM58 90H70A3 3 0 0 1 73 93V97A3 3 0 0 1 70 100H58Z", 38),)], h=15, slope=6.5, melt=4.5)],
    music=[dict(color=LIME, body=[("M42 80V26M92 70V16", 7.5), ("M38 30C46 12 76 2 97 8C98 22 72 34 38 36Z",)], h=11, slope=5, cuts=[("M44 29C58 24 78 16 92 11", 1.4, 3, .5)], air=1), dict(color=CHERRY, body=[(disc(27, 84, 20),)], h=20, slope=17, dip=.04, cuts=[(egg(37, 73, 3.6, 3), 0, 6, 1.6)], air=2), dict(color=CHERRY, body=[(disc(77, 74, 20),)], h=20, slope=17, dip=.04, cuts=[(egg(87, 63, 3.6, 3), 0, 6, 1.6)], air=2)],
    recipes=[dict(color=CLEAR, body=[("M50 8C68 2 78 14 88 24C102 34 108 48 100 62C94 74 98 84 86 94C74 104 60 94 48 98C32 104 14 98 10 82C6 70 14 64 8 50C2 32 16 24 26 20C34 16 38 12 50 8Z",)], h=10, slope=13, dip=.03, foam=[(box(-20, -20, 150, 150),)], air=0), dict(color="#FFA90A", body=[(disc(52, 53, 23),)], h=21, slope=20, dip=.03, air=3)],
    food=[dict(color=CLEAR, body=[(turned("M46 2H62A3 3 0 0 1 65 5V12A3 3 0 0 1 63 15C63 26 66 32 71 40C76 48 71 56 71 62C71 68 76 72 76 82V98A8 8 0 0 1 68 106H40A8 8 0 0 1 32 98V82C32 72 37 68 37 62C37 56 32 48 37 40C42 32 45 26 45 15A3 3 0 0 1 43 12V5A3 3 0 0 1 46 2Z", 20),)], h=17, slope=9, zones=[(COLA, turned(box(0, 37, 108, 90), 20), 0, 2.6)], cuts=[(turned("M42 15.5H66", 20), 1.6, 5, .5), (turned("M38 60C46 65 62 65 70 60", 20), 1.6, 3.5, .6), (turned("M38 78C46 83 62 83 72 78", 20), 1.6, 3.5, .6)], air=5)],
    car=[dict(color=CHERRY, body=[("M4 66C4 54 12 50 24 48C32 30 42 24 56 24C72 24 80 32 87 47C98 50 104 56 104 68V74A6 6 0 0 1 98 80H10A6 6 0 0 1 4 74Z" + disc(28, 79, 15.5) + disc(80, 79, 15.5),)], h=14, slope=7, melt=2.6, zones=[(COLA, disc(28, 79, 14.5) + disc(80, 79, 14.5), 0, .8), (CLEAR, disc(28, 79, 6) + disc(80, 79, 6) + disc(97, 62, 3.4), 0, .6)], domes=[(28, 79, 16, 16, 21), (80, 79, 16, 16, 21), (97, 62, 4.4, 4.4, 16)], cuts=[("M35 46C39 36 45 32 52 32V46ZM58 32C68 32 73 37 77 46H58Z", 0, 8.5, .8), ("M55 50V72", 1.4, 3, .5), ("M59 56H65", 2, 3, .5)], air=2)],
    travel=[dict(color=ORANGE, body=[("M40 88C30 82 8 72 5 50" + "".join(f"A{9.2} {9.2} 0 0 1 {pt(54, 60, 49, a)[0]:.1f} {pt(54, 60, 47, a)[1]:.1f}" for a in (-157, -128, -104, -76, -52, -23)) + "A9.2 9.2 0 0 1 103 50C100 72 78 82 68 88L78 98A4 4 0 0 1 75 104H33A4 4 0 0 1 30 98Z",)], h=19, slope=17, dip=.02, zones=[(ROSE, egg(54, 34, 70, 34), 0, 12)], cuts=[("".join(f"M{pt(54, 92, 8, a)[0]:.1f} {pt(54, 92, 8, a)[1]:.1f}L{x:.1f} {y:.1f}" for a, x, y in [(-90 + t, *pt(54, 60, 47, b)) for t, b in ((-46, -157), (-28, -128), (-12, -104), (12, -76), (28, -52), (46, -23))]), 2.2, 5, .9), ("M37 91H71", 2, 3, 1)], air=0, sugar=.6)],
    people=[bear(LEMON, 16, -8, .86, 10, air=2), bear(CHERRY, -15, 6, .94, -7, air=3)],
    pets=[dict(color=ORANGE, body=[("M4 56C14 34 34 26 52 28C54 18 64 12 74 14C72 22 74 28 72 36C78 40 82 44 86 46C92 36 98 30 106 28C102 40 102 48 100 54C102 62 104 72 106 82C98 78 90 72 86 64C78 74 68 79 60 81C60 88 54 94 46 94C47 88 46 84 45 82C26 82 12 72 4 56Z",)], h=18, slope=14, dip=.02, melt=1.6, zones=[(LEMON, "M4 60C20 70 60 70 86 58L106 84V110H0Z", 0, 5)], domes=[(23, 50, 6, 6, 20)], cuts=[("M36 34C44 46 44 64 35 76", 2, 4, .7), ("M47 42Q53 47 47 52M47 56Q53 61 47 66M58 40Q64 45 58 50M58 53Q64 58 58 63M69 46Q75 51 69 56", 1.5, 2.6, .5), ("M91 50L102 38M91 55H100M91 60L102 72M60 22L63 32M67 20L67 32", 1.5, 3, .5), (disc(23, 50, 2.4), 0, 6, .4), ("M6 60Q12 62 16 59", 1.4, 3, .4)], air=3)],
    home=[dict(color=LIME, body=[("M4 88C4 78 12 78 24 78H70C76 78 78 72 78 64V44A11 11 0 0 1 100 44V72C100 90 92 98 78 98H12C6 98 4 94 4 88Z",), ("M84 38L78 18M94 38L99 18", 4.4), (disc(78, 16, 4.2) + disc(99, 16, 4.2),)], h=13, slope=7, cuts=[("M86 58Q92 62 97 57", 1.5, 3, .4), ("M84 92V97", .1, .1)], foam=[("M-4 90H80C90 90 97 86 101 78V108H-4Z",)], air=2), dict(color=GRAPE, body=[(disc(43, 52, 34),)], h=22, slope=24, dip=0, zones=[(ROSE, disc(43, 52, 15), 0, 8)], cuts=[("M" + "L".join(f"{43 + r * math.cos(t):.1f} {52 + r * math.sin(t):.1f}" for t, r in ((t, 3 + 27 * (t / 14.2) ** .9) for t in np.linspace(0, 14.2, 90))), 2.6, 6, .8)], air=3)])
_f = "".join(wedge(54, 54, 30 * i - 90, 7, 40.5, 3.6) for i in range(12))
THINGS["clock"] = [dict(color=ORANGE, body=[(disc(54, 54, 50),)], h=14, slope=6, foam=[(disc(54, 54, 44.5),)], air=0), dict(color="#FF9A1C", body=[(_f,)], h=13, slope=5, melt=2.2, dip=.06, air=4), dict(color=BLACK, body=[("M54 54L36 37", 7.4), ("M54 54L76 24", 5.6), (disc(54, 54, 6),)], h=8, slope=3.6, melt=.8, air=0, shine=.8, strong=4)]

GOLD, SILVER, ANIS, PINK, WHITE, DARK, MILKY = "#FFC02E", "#C9CDD6", "#28191F", "#F58AB0", "#FBF1E4", "#5E2C14", "#9A562B"
_arm = lambda k, a, b, r0, e=0: "M" + "L".join(f"{44 + r * math.cos(t):.2f} {44 + r * math.sin(t):.2f}" for t, r in ((t, r0 + 9.2 * (t - a) / (2 * math.pi) + e) for t in np.linspace(a, b, k)))
_wheel, _side = _arm(260, -1.2, 6.5 * math.pi, 9.5) + "M47.4 35.1C52 46 38 42 42 52", [_arm(260, -1.2, 6.5 * math.pi, 9.5, e) for e in (-2.1, 2.1)]
_holes = "".join(f"M{x} {y}V{y + 4.4}H{x + 4.8}V{y}Z" for x in np.arange(47, 100, 9.6).round(1) for y in (76.4, 93.6))
stick = lambda x, y, w, h, t, at_=(54, 112): "M" + "L".join("{:.2f} {:.2f}".format(at_[0] + math.cos(math.radians(t)) * (a - at_[0]) - math.sin(math.radians(t)) * (b - at_[1]), at_[1] + math.sin(math.radians(t)) * (a - at_[0]) + math.cos(math.radians(t)) * (b - at_[1])) for q, _ in trace(box(x, y, w, h, 2.2)) for a, b in q) + "Z"


def coin(y, x=42, a=36, b=12.5, t=11):
    """One of the stack: the wall with its fine ribs, then the face."""
    r = np.linspace(-.97, .97, 34); ribs = "".join(f"M{x + a * u:.1f} {y + b * math.sqrt(1 - u * u):.1f}V{y + t + b * math.sqrt(1 - u * u):.1f}" for u in np.sin(r * math.pi / 2))
    return [dict(of="foil", color=GOLD, body=[(f"M{x - a} {y}A{a} {b} 0 0 0 {x + a} {y}V{y + t}A{a} {b} 0 0 1 {x - a} {y + t}Z",)], h=8, slope=2, dip=0, melt=1, tube=(x, y - 40, x, y + 60, a * 1.01), cuts=[(ribs, .7, 1.6, .3)], crease=.25), dict(of="foil", color=GOLD, body=[(egg(x, y, a, b),)], h=3.2, slope=2.6, dip=0, melt=1, cuts=[(egg(x, y, a * .84, b * .82), 0, 1.5, .5), (egg(x, y, a * .60, b * .58), 0, -1.6, .8), (egg(x, y, a * .50, b * .47), 0, 1.3, .6)], crease=.45)]


def ball(x, y, r, c, of="pearl", **k):
    return dict(of=of, color=c, body=[(disc(x, y, r),)], h=r * .95, slope=r * .98, dip=0, melt=.3, **k)


_face = turned(box(-10, 50, 130, 80), 0); _rim = "M" + "L".join(f"{76 + 26.5 * math.cos(t):.1f} {76 + 26.5 * math.sin(t):.1f}" for t in np.linspace(0, 2 * math.pi, 60)); _beads = "".join(disc(76 + 23.2 * math.cos(t), 76 + 23.2 * math.sin(t), 1.1) for t in np.linspace(0, 2 * math.pi, 31)[:-1])
_torn = "M40 78L46 74L50 79L56 73L61 80L67 76L72 83L78 77L84 81L90 72L96 75L108 66V112H40Z"
_sky, _slice = disc(40, 64, 27.5), disc(40, 64, 36)
_pearls = [(c, 24 + 20 * i, 21 + 20.5 * j) for j in range(4) for i, c in enumerate((CHERRY, LEMON, SKY, GRAPE))]; _gone = {(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1)}; _t = 7
_spot = lambda x, y: spot(x, y, 0, 0, 1, _t)
_sheet = "M12 8" + "H96" + "V94" + "L91 97L86 93L80 98L74 94L68 97L62 92L55 97L48 94L42 98L36 93L30 97L24 94L18 98L12 95Z"
_balls = [(x, y, c) for (x, y), c in zip(((30, 62), (44, 66), (58, 67), (72, 64), (82, 54), (24, 50), (37, 53), (51, 55), (65, 53), (76, 43), (29, 40), (44, 42), (58, 41), (69, 34)), (CHERRY, LEMON, SKY, LIME, ROSE, GRAPE, LIME, ORANGE, CHERRY, LEMON, SKY, ROSE, GRAPE, ORANGE))]
_bars = (("#F7F1E4", LEMON, SKY, LIME, ROSE, CHERRY, "#3B4FD8"))
THINGS.update(
    video=[dict(of="licorice", color=ANIS, body=[("M30 73H105A2 2 0 0 1 107 75V99A2 2 0 0 1 105 101H44C34 101 28 92 30 73Z" + _holes,)], h=5, slope=2, melt=.9, dip=0, cuts=[("M38 82.6H107M38 91.8H107", .9, 1.4, .4)]), dict(of="licorice", color=ANIS, body=[(_wheel, 8.6)], h=10, slope=3.6, dip=0, melt=.6, cuts=[(_side[0], 1.0, 3.4, .35), (_side[1], 1.0, 3.4, .35)], shine=1.15)],
    settings=[dict(of="chocolate", color=DARK, body=[(turned("M46 32V78A15.5 15.5 0 1 0 62 78V32A17.5 17.5 0 0 0 66 1V17L54 23L42 17V1A17.5 17.5 0 0 0 46 32ZM54 84A7.6 7.6 0 1 1 54 99.2A7.6 7.6 0 1 1 54 84Z", 42),)], h=12, slope=3.4, dip=0, melt=1.8, cuts=[(turned(box(50.6, 38, 6.8, 34, 3.4), 42), 0, 4.2, .7)], dust=.42), dict(of="chocolate", color=MILKY, body=[("M" + "L".join(f"{25 + 21 * math.cos(math.radians(a)):.1f} {30 + 21 * math.sin(math.radians(a)):.1f}" for a in range(12, 372, 60)) + "Z" + "M" + "L".join(f"{25 + 9.6 * math.cos(math.radians(-a)):.1f} {30 + 9.6 * math.sin(math.radians(-a)):.1f}" for a in range(0, 360, 12)) + "Z",)], h=13, slope=3, dip=0, melt=1.6, cuts=[(disc(25, 30, 14.6), 0, 1.8, .5), (ring(25, 30, 11.6), .9, 2.2, .3)], dust=.30)],
    bank=[*coin(66, 40), *coin(53, 43), *coin(40, 39), *coin(27, 42), dict(of="chocolate", color=MILKY, body=[(disc(76, 76, 29),)], h=9, slope=3, dip=0, melt=.8, cuts=[(disc(76, 76, 24.8), 0, 2.4, .5), (_beads, 0, -2, .3), ('M' + 'L'.join(f'{76 + r * math.sin(math.pi * i / 5):.1f} {77 - r * math.cos(math.pi * i / 5):.1f}' for i, r in enumerate((17, 7.6) * 5)) + 'Z', 0, -3, .5)], foil=_torn, crease=.9, shine=1.2)],
    photos=[dict(of="rock", color="#E8305A", body=[("M40 64L82 26", 66)], h=30, slope=30, dip=0, melt=.5, tube=(40, 64, 82, 26, 33), zones=[(WHITE, "M31 32L77 -10M50 78L100 34M39 44L88 0", 3.4, .5)], pulled=1), dict(of="rock", color="#E8305A", body=[(_slice,)], h=9, slope=3.4, dip=.02, melt=.6, zones=[(WHITE, disc(40, 64, 31.5), 0, .5), ("#6FC3F2", _sky, 0, .5), ("#FFF7E8", egg(30, 53, 7.5, 3) + egg(35, 51, 5, 3.4), 0, .5), ("#FFC21A", disc(51, 52, 6.4), 0, .4), ("#3E9A5A", "M12.5 66C20 54 28 54 34 62C42 54 54 56 67.4 68A27.5 27.5 0 0 1 12.6 66Z", 0, .5), ("#8CC63A", "M14 73C26 64 42 70 65 75A27.5 27.5 0 0 1 14 73Z", 0, .5), ("#F6E2A0", "M37 91.3C36 84 46 82 41 73C49 80 43 84 47 90.6Z", 0, .4)], pulled=1)],
    cloud=[dict(of="wood", color="#E2BE86", body=[("M54 60V106", 5)], h=3, slope=2.4, dip=0, melt=.8, tube=(54, 60, 54, 106, 2.6)), dict(of="cotton", color="#FF94C4", other="#FFBAD7", body=[("M22 80C6 80 -2 66 6 54C0 40 14 28 27 31C32 12 58 4 70 20C88 14 102 28 98 44C110 54 104 76 88 78C78 88 66 84 58 88C46 90 32 88 22 80Z",)], puffs=[(24, 58, 22), (46, 34, 26), (72, 38, 24), (86, 58, 22), (54, 62, 28), (34, 70, 18), (72, 70, 18)])],
    tasks=[dict(of="paper", color="#A6E3D3", body=[(turned(_sheet, _t),)], h=2.2, slope=1.2, dip=0, melt=.3, zones=[(c, turned(ring(x, y, 5.6), _t), 1.4, .5) for k, (c, x, y) in enumerate(_pearls) if (k % 4, k // 4) in _gone], cuts=[(turned(disc(x, y, 5), _t), 0, 1.0, .5) for k, (c, x, y) in enumerate(_pearls) if (k % 4, k // 4) in _gone]), *[ball(*_spot(x, y), 7.6, c) for k, (c, x, y) in enumerate(_pearls) if (k % 4, k // 4) not in _gone]],
    downloads=[dict(of="enamel", color="#D3142C", body=[("M31 70H77L88 102A4 4 0 0 1 84 106H24A4 4 0 0 1 20 102Z",)], h=12, slope=5, dip=0, melt=2, cuts=[(box(38, 88, 32, 14, 5), 0, 9, .7)]), dict(of="foil", color=SILVER, body=[(disc(54, 78, 7.6),)], h=9, slope=3, dip=0, melt=.6, crease=0, cuts=[("M54 73V83", 3, -3, .5)]), dict(of="paper", color="#FFF0DA", body=[(disc(54, 38, 33),)], h=1, slope=1, dip=0), *[ball(x, y - 4, 8.2, c, within=disc(54, 38, 33)) for x, y, c in reversed(_balls)], dict(color="#EAF4F8", strong=.25, body=[(disc(54, 38, 36),)], h=11, slope=11, dip=0, melt=.3, air=0, shine=.75), dict(of="enamel", color="#D3142C", body=[("M37 6C40 0 68 0 71 6L74 12H34Z",)], h=8, slope=4, dip=0, melt=1.6), ball(54, 95.5, 6.8, SKY)],
    files=[*[q for t, c, y in ((-27, SKY, 12), (27, GRAPE, 12), (-14, LIME, 6), (14, ORANGE, 6), (0, "#E8305A", 1)) for q in (dict(of="gum", color="#F6BDB6", body=[(stick(42.5, y, 23, 84, t, (54, 124)),)], h=3.6, slope=1.2, dip=0, melt=.4, cuts=[("".join(stick(45.2 + 3.4 * i, y + 2.2, .9, 9, t, (54, 124)) for i in range(6)), 0, 1.1, .25)], foil=stick(42, y + 13, 24, 90, t, (54, 124)), metal=SILVER, crease=.3), dict(of="paper", color=c, body=[(stick(42.4, y + 17.5, 23.2, 70, t, (54, 124)),)], h=4.4, slope=1.2, dip=0, melt=.3, zones=[(WHITE, stick(42.4, y + 21, 23.2, 2, t, (54, 124)), 0, .1)], shine=3))], dict(of="foil", color=SILVER, body=[("M27 62L32 57L37 63L43 58L48 64L54 58L60 64L65 58L71 63L76 57L81 62V104A3 3 0 0 1 78 107H30A3 3 0 0 1 27 104Z",)], h=8, slope=4, dip=0, melt=.5, crease=.8), dict(of="paper", color="#0E9C86", body=[(box(25.6, 70, 56.8, 37.4, 2.4),)], h=8.8, slope=3.4, dip=0, melt=.5, zones=[(WHITE, "M25 76.5H83M25 101H83", 1.6, .2)], shine=3)],
    messages=[dict(of="sugar", color="#FFD66B", body=[("M22 6H72A18 18 0 0 1 90 24V48A18 18 0 0 1 72 66H42L20 84V66A18 18 0 0 1 4 48V24A18 18 0 0 1 22 6Z",)], h=13, slope=7, dip=.04, melt=4, cuts=[(disc(26, 34, 5.4) + disc(47, 34, 5.4) + disc(68, 34, 5.4), 0, 5.5, .8)], zones=[("#D8483C", disc(26, 34, 4.4) + disc(47, 34, 4.4) + disc(68, 34, 4.4), 0, .6)]), dict(color=ROSE, body=[(move(HEART, 24, 20, .66, 10),)], h=18, slope=12, melt=5, air=3)],
    people=[bear(LEMON, 11, -8, .88, 13, air=2), bear(CHERRY, -12, 6, .96, -6, air=3)],
    tv=[dict(of="licorice", color=ANIS, body=[("M50 32L30 6M58 32L80 4", 3.6), ("M28 98L22 107M80 98L86 107", 7)], h=4, slope=2, dip=0, melt=.5), ball(30, 6, 4, CHERRY), ball(80, 4, 4, CHERRY), dict(color=ORANGE, body=[(box(3, 28, 102, 74, 14),)], h=15, slope=6, melt=3, air=0, foam=[(box(9, 34, 70, 62, 13),)]), dict(color="#EFE6CC", body=[(box(12, 37, 64, 56, 12),)], h=14, slope=9, melt=3, dip=0, air=3, strong=1.6, zones=[(c, f"M{12 + i * 9.14:.2f} 30H{21.14 + i * 9.14:.2f}V100H{12 + i * 9.14:.2f}Z", 0, .35) for i, c in enumerate(_bars)]), dict(of="licorice", color=ANIS, body=[(disc(91, 48, 7),)], h=8, slope=3, dip=0, melt=.4, cuts=[("M91 42.5V48", 1.8, 4, .4)]), dict(of="licorice", color=ANIS, body=[(disc(91, 67, 7),)], h=8, slope=3, dip=0, melt=.4, cuts=[("M91 67L95 71", 1.8, 4, .4)]), ],
    camera=[dict(of="pearl", color=CHERRY, body=[(box(16, 11, 17, 14, 5),)], h=6, slope=4, dip=0, melt=1), dict(of="licorice", color=ANIS, body=[("M10 21H33L40 9H69L76 21H98A8 8 0 0 1 106 29V87A8 8 0 0 1 98 95H10A8 8 0 0 1 2 87V29A8 8 0 0 1 10 21Z",)], h=13, slope=4.5, dip=0, melt=2), dict(of="sugar", color=PINK, body=[("M2.6 42H105.4V78H2.6Z",)], h=14, slope=3.4, dip=0, melt=.6), dict(of="licorice", color=ANIS, body=[(disc(54, 57, 32),)], h=17, slope=4, dip=0, melt=.6, cuts=[(ring(54, 57, 27.4), 1.6, 5, .5), (disc(54, 57, 23), 0, 7, .6)]), dict(color=SKY, body=[(disc(54, 57, 22),)], h=17, slope=21, dip=0, melt=.5, air=1, zones=[("#0A1E66", disc(54, 57, 9.5), 0, 2.5)], shine=.8), dict(color=LEMON, body=[(box(83, 26, 14, 10, 3),)], h=7, slope=4, melt=.6, air=0)],
    scanner=[dict(of="sugar", color=WHITE, body=[(box(10, 12, 88, 84, 5),)], h=15, slope=3.4, dip=0, melt=1.4), dict(of="licorice", color=ANIS, body=[("".join(box(x, 12.6, w, 82.8, .8) for x, w in ((17, 5), (25, 2.8), (31, 8), (43, 3), (49.5, 5.5), (58.5, 2.8), (65, 9), (78, 3), (85, 6))),)], h=15.6, slope=1.6, dip=0, melt=.5), dict(color=CHERRY, body=[(box(1, 45, 106, 17, 7),)], h=13, slope=7, melt=2, dip=.05, air=4, strong=.8)])
STYLE = dict(name="Poured Sweets", has=tuple(THINGS), draw=draw, halo=.95)
