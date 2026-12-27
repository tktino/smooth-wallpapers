"""The hands: how the sign of an app is drawn. A hand never knows which app it draws. It gets the sign as a mask, asks for
every point how far the edge is, and makes everything from that: strokes, thread, glass, neon. The launcher does the same
with the same numbers (Hands.kt), so a hand works on apps that do not exist yet. docs/HANDS.md has the list.

Lengths are in parts of a sign, 24 across. A sign stands in a field of 40, with room for light and shadow around it.
Colors inside are linear light. python3 tools/hands.py <file> draws a sheet of every hand on easy and hard signs."""
import json, math, pathlib, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from craft import F, blur, gloss, lin, mix, noise, relief, show

FIELD, PER = 40, 16                                               # parts across, samples for one part
N = FIELD * PER
SUN = (-.5, -.72, .8)
_c = (np.arange(N, dtype=F) + .5) / PER - FIELD / 2 + 12
X, Y = _c[None, :].repeat(N, 0), _c[:, None].repeat(N, 1)


# ---- Signs
def path(d):
    """SVG path data as lines: M L H V C A Z, large and small."""
    t = re.findall(r"[MLHVCAZmlhvcaz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", d)
    out, i, c, p, start = [], 0, "M", (0.0, 0.0), (0.0, 0.0)
    def take(n):
        nonlocal i
        v = [float(q) for q in t[i:i + n]]
        i += n
        return v
    while i < len(t):
        if t[i].isalpha():
            c = t[i]
            i += 1
        rel, k = c.islower(), c.upper()
        ox, oy = p if rel else (0.0, 0.0)
        if k == "Z":
            out[-1].append(start)
            p = start
            continue
        if k == "M":
            a, b = take(2)
            p = start = (a + ox, b + oy)
            out.append([p])
            c = "l" if rel else "L"
            continue
        if not out or out[-1][-1] != p:
            out.append([p])
        if k == "L":
            a, b = take(2)
            q = [(a + ox, b + oy)]
        elif k == "H":
            q = [(take(1)[0] + ox, p[1])]
        elif k == "V":
            q = [(p[0], take(1)[0] + oy)]
        elif k == "C":
            v = take(6)
            w = [(v[j] + ox, v[j + 1] + oy) for j in (0, 2, 4)]
            q = [tuple((1 - s) ** 3 * p[m] + 3 * s * (1 - s) ** 2 * w[0][m] + 3 * s * s * (1 - s) * w[1][m] + s ** 3 * w[2][m] for m in (0, 1)) for s in np.linspace(0, 1, 17)[1:]]
        else:
            rx, ry, _, large, sweep, a, b = take(7)
            q = arc(p, rx, ry, large, sweep, (a + ox, b + oy))
        out[-1] += q
        p = q[-1]
    return out


def arc(p, rx, ry, large, sweep, e):
    dx, dy = (p[0] - e[0]) / 2, (p[1] - e[1]) / 2
    if abs(dx) + abs(dy) < 1e-9:
        return [e]
    g = math.sqrt(max(1, dx * dx / rx ** 2 + dy * dy / ry ** 2))
    rx, ry = rx * g, ry * g
    k = math.sqrt(max(0, (rx * ry) ** 2 - (rx * dy) ** 2 - (ry * dx) ** 2) / ((rx * dy) ** 2 + (ry * dx) ** 2)) * (-1 if bool(large) == bool(sweep) else 1)
    cx, cy = k * rx * dy / ry, -k * ry * dx / rx
    a, b = math.atan2((dy - cy) / ry, (dx - cx) / rx), math.atan2((-dy - cy) / ry, (-dx - cx) / rx)
    w = b - a
    w += math.tau if sweep and w < 0 else -math.tau if not sweep and w > 0 else 0
    mx, my = (p[0] + e[0]) / 2 + cx, (p[1] + e[1]) / 2 + cy
    n = max(6, int(abs(w) * 9))
    return [(mx + rx * math.cos(a + w * i / n), my + ry * math.sin(a + w * i / n)) for i in range(1, n + 1)]


def _at(l):
    return [((x - 12 + FIELD / 2) * PER, (y - 12 + FIELD / 2) * PER) for x, y in l]


def _fill(lines):
    im = np.zeros((N, N), bool)
    for l in lines:                                               # a hole in a hole is full again
        m = Image.new("1", (N, N))
        if len(l) > 2:
            ImageDraw.Draw(m).polygon(_at(l), 1)
        im ^= np.asarray(m)
    return im


def _lines(lines, w):
    im = Image.new("1", (N, N))
    d, r = ImageDraw.Draw(im), w * PER / 2
    for l in lines:
        q = _at(l)
        d.line(q, 1, max(1, round(2 * r)))
        for x, y in q:
            d.ellipse((x - r, y - r, x + r, y + r), 1)
    return np.asarray(im)


def _reach(m, far):
    """For every sample outside m the distance to it, up to far samples."""
    i = np.arange(N, dtype=np.int32)[None, :]
    l = np.maximum.accumulate(np.where(m, i, -10 ** 5), 1)
    r = np.minimum.accumulate(np.where(m, i, 10 ** 5)[:, ::-1], 1)[:, ::-1]
    g = np.minimum(np.minimum(i - l, r - i), far + 1).astype(F) ** 2
    out = g.copy()
    for s in range(1, far + 1):
        out[s:] = np.minimum(out[s:], g[:-s] + s * s)
        out[:-s] = np.minimum(out[:-s], g[s:] + s * s)
    return np.sqrt(np.minimum(out, far * far))


def away(m, out=5.0, into=9.0):
    """How far the edge of m is, in parts: below 0 inside."""
    d = (_reach(m, int(out * PER)) - _reach(~m, int(into * PER))) / PER
    if not m.any():
        d[:] = 9
    return blur(d.astype(F), .07 * PER)


def cov(d, soft=.09):
    """Covered where d is below 0, with a soft edge."""
    return np.clip(.5 - d / soft, 0, 1).astype(F)


class Sign:
    """body: the whole shape without holes. edge: what is drawn inside it (or beside it). solid: the filled sign as one color would show it."""

    def __init__(self, body, detail, lines=None, dots=None):
        self.kept = {}
        self.b, self.lines, self.dots = body, lines, dots
        self.i = detail

    @staticmethod
    def drawn(o, dots=None):
        b, l = path(o["body"]), path(o["detail"]) if o["detail"] else []
        s = Sign(_fill(b), _lines(l, 1.7) if l else None, l, dots)
        if o.get("thin"):                                         # it is made of lines: a line around them would close it
            s.kept["line"], s.thin = s.d("solid"), True
        return s

    @staticmethod
    def brought(im):
        """The one-colored picture that an app brings: im is a mask, a whole sign across."""
        z = round(24 * PER)
        a = Image.new("L", (N, N))
        a.paste(im.convert("L").resize((z, z), Image.LANCZOS), ((N - z) // 2,) * 2)
        a = np.asarray(a.filter(ImageFilter.GaussianBlur(PER * .10))) > 127
        full = np.asarray(_flood(a))
        d = _reach(~a, int(6 * PER)) / PER
        ridge = d[a & (d >= np.maximum.reduce([np.roll(d, s, x) for s in (-1, 1) for x in (0, 1)]) - 1e-3)]
        thick = 2 * float(np.percentile(ridge, 65)) if ridge.size else 0
        s = Sign(full, None)
        holes = full & ~a
        s.kept["solid"] = away(a)
        if thick < 2.7:                                           # drawn with lines already
            s.kept["line"] = s.kept["solid"]
            closed = holes.sum() > .25 * a.sum()
            if closed:                                            # its outline can be filled, and the lines inside go on as lines
                deep = -away(full)
                inner = a & (deep > thick * 1.15)
                s.i = _grow(inner, .25) & a if inner.sum() > PER * PER else None
            s.thin = not closed
        else:
            s.i = holes if holes.any() else None
        return s

    thin = False

    def d(self, what):
        if what not in self.kept:
            if what == "body":
                v = away(self.b)
            elif what == "detail":
                v = away(self.i, 5, 3) if self.i is not None else np.full((N, N), 9, F)
            elif what == "solid":
                b, i = self.d("body"), self.d("detail")
                v = np.minimum(np.maximum(b, -i), np.maximum(i, -b - .0) if self.lines else np.full((N, N), 9, F))
            elif what == "line":
                v = np.minimum(np.abs(self.d("body")) - .85, self.fine(1.7))
            self.kept[what] = v
        return self.kept[what]

    def fine(self, w):
        """The lines inside, w wide."""
        if self.i is None:
            return np.full((N, N), 9, F)
        return self.d("detail") + (1.7 - w) / 2 if self.lines else np.abs(self.d("detail")) - w / 2

    def contour(self, w):
        """The sign as a line of this width."""
        if self.thin or "line" in self.kept and not self.lines and w >= 1.2:
            return self.d("line")
        return np.minimum(np.abs(self.d("body")) - w / 2, self.fine(w))


def _flood(a):
    """a with its holes closed."""
    im = Image.fromarray(np.pad(~a, 1, constant_values=True).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(im, (0, 0), 128)
    return np.asarray(im)[1:-1, 1:-1] != 128


def _grow(m, r):
    return _reach(m, int(r * PER) + 1) <= r * PER


# ---- What the hands share
def shade(P, d, dx, dy, soft, much, dark=0.0):
    """The shadow of whatever d says, moved and soft."""
    m = np.roll(np.clip(.5 - d / .09, 0, 1), (round(dy * PER), round(dx * PER)), (0, 1))
    k = blur(m, soft * PER / 2) * much
    return P * (1 - k[..., None]) + np.asarray(dark, F) * k[..., None]


def dome(d, wide, power=.5):
    """The height of a soft thing: steep at its edge, flat after wide."""
    t = np.clip(-d / wide, 0, 1)
    return wide * (1 - (1 - t) ** 2) ** power


def lamp(h, deep=1.0, low=.35, high=1.5):
    return np.clip(relief(h, PER, SUN, deep), low, high)[..., None]


def turned(a):
    a = math.radians(a)
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


# ---- The hands. s: the sign, P: the plate behind it, c: colors. They give back the picture and where the sign is.
def line(s, P, c):
    d = s.contour(1.75)
    return mix(shade(P, d, 0, .25, .5, .22), c[0], cov(d)), d


def hair(s, P, c):
    d = s.contour(.85)
    return mix(P, c[0], cov(d)), d


def solid(s, P, c):
    d = s.d("solid")
    q = c[0] * (1.0 + .07 * (12 - Y) / 12)[..., None]
    return mix(shade(P, d, 0, .3, .6, .26), np.clip(q, 0, 1), cov(d)), d


def two(s, P, c):
    b, d = s.d("body"), s.contour(1.6)
    Q = mix(P, c[1], cov(b))
    return mix(Q, c[0], cov(d)), d


def cut(s, P, c):
    """A window in the plate. What is behind it lies deeper."""
    d = s.d("solid")
    floor = np.ones((N, N, 1), F) * c[0]
    deep = blur(1 - np.roll(cov(d), (round(.95 * PER), round(.6 * PER)), (0, 1)), .55 * PER)
    floor = floor * (1 - .66 * deep)[..., None]
    gy, gx = np.gradient(blur(cov(d), .10 * PER))
    lip = np.clip((gx * .5 + gy * .72) * -PER * .6, 0, 1)         # the lower edge catches light
    Q = mix(P, floor, cov(d))
    return Q + (1 - Q) * (lip * .75)[..., None], d


def raised(s, P, c):
    d = s.d("solid")
    h = dome(d, .8, .6)
    q = c[0] * lamp(h, 1.0, .45, 1.45)
    P = shade(P, d, .45, .7, .9, .5)
    P = shade(P, d, .1, .15, .25, .35)
    return mix(P, np.clip(q, 0, 1), cov(d)), d


def pressed(s, P, c):
    """A stamp in soft ground, with color in it."""
    d = s.d("solid")
    h = -dome(d, 1.1, .7)
    l = relief(blur(h, .12 * PER), PER, SUN, 1.1)[..., None]
    ground = mix(P, c[0] * (.55 + .45 * P / np.maximum(P.mean((0, 1)), .02)), cov(d + .1, .35))
    out = np.clip(1 - np.abs(d) / .5, 0, 1)[..., None] * (d > 0)[..., None]
    return np.clip(ground * np.clip(l, .5, 1.45) * (1 + out * .14), 0, 1), d


def pixel(s, P, c):
    """16 places across. A sign that has its own drawing for it takes that one."""
    g = 24 / 16
    if s.dots is not None:
        a = s.dots
    else:
        m = np.asarray(Image.fromarray((cov(s.d("solid")) * 255).astype(np.uint8)).crop([round((FIELD - 24) / 2 * PER)] * 2 + [round((FIELD + 24) / 2 * PER)] * 2).resize((16, 16), Image.BOX))
        a = m > 118
    i, j = np.floor(X / g).astype(int), np.floor(Y / g).astype(int)
    pick = lambda di, dj: np.where((i - di >= 0) & (i - di < 16) & (j - dj >= 0) & (j - dj < 16), a[np.clip(j - dj, 0, 15), np.clip(i - di, 0, 15)], False)
    on, under = pick(0, 0), pick(1, 1)
    Q = np.where((under & ~on)[..., None], c[1] if len(c) > 1 else P * .35, P)
    top = on & ~pick(0, 1)
    low = on & ~pick(0, -1)
    q = c[0] * np.where(top, 1.18, np.where(low & (c[0].max() > .2), .72, 1.0))[..., None]
    Q = np.where(on[..., None], np.clip(q, 0, 1), Q)
    return Q.astype(F), np.where(on, -1.0, 1.0).astype(F)


def satin(s, P, c):
    """Sewn: threads side by side, and a turned edge around them."""
    b, d = s.d("body"), s.d("solid")
    if s.thin:
        b = d
    u, v = turned(28)
    w = .62
    lay = np.sin(np.pi * (v / w % 1)) ** .7                       # one thread beside the other
    row = np.floor(v / w)
    slip = noise(row * 1.7, row * .3, 5) * 2.2
    ends = np.abs(((u + slip + (row % 3) * 1.5) % 4.5) - .1) < .16
    h = dome(d, 1.0, .5) * .8 + lay * .17
    q = c[0] * (.80 + .30 * lay)[..., None] * lamp(h, .95, .5, 1.4)
    sheen = gloss(h, PER, SUN, 14, .8) * .16
    q = q * (1 - .22 * ends)[..., None] + sheen[..., None]
    rim = np.abs(b + .1) - .72                                    # the edge is sewn across
    ang = np.arctan2(*np.gradient(blur(b, .3 * PER)))
    along = X * -np.sin(ang) + Y * np.cos(ang)
    cord = np.sin(np.pi * (along / .62 % 1)) ** .8
    e = c[1] if len(c) > 1 else c[0] * .78
    hr = np.sqrt(np.clip(1 - ((b + .1) / .72) ** 2, 0, 1)) * .75 + cord * .12
    r = e * (.78 + .34 * cord)[..., None] * lamp(hr, .9, .5, 1.45)
    a = np.minimum(d, rim)
    P = shade(P, a, .25, .4, .55, .55)
    q = mix(P, np.clip(q, 0, 1), cov(d, .16))
    if not s.thin:
        q = mix(q, np.clip(r, 0, 1), cov(rim, .16))
    return q, a


def brush(s, P, c):
    """One loaded brush: rough edges, streaks, a little dry at the end."""
    d = s.d("solid") if s.thin else np.minimum(np.abs(s.d("body") + .30) - 1.05 - .42 * noise(X * .13, Y * .13, 3), s.fine(1.8))
    u, v = turned(-24)
    hairs = noise(u * .22, v * 3.2, 8)
    d = blur(d + .22 * noise(X * .42, Y * .42, 4) + .10 * noise(u * .5, v * 2.4, 6), .10 * PER)
    dry = np.clip((hairs - .28) * 3.2, 0, 1) * np.clip((u - 10) / 12, 0, 1)
    k = cov(d, .14) * (1 - .75 * dry)
    h = blur(np.clip(-d, 0, .5), .1 * PER) + .10 * hairs
    q = c[0] * (1 + .12 * hairs)[..., None] * lamp(h, .7, .6, 1.35)
    return mix(shade(P, d, .1, .2, .3, .22), np.clip(q, 0, 1), k), d


def chalk(s, P, c):
    d = s.contour(1.9) + .20 * noise(X * 1.6, Y * 1.6, 2)
    r = np.random.RandomState(4).rand(N // 3 + 1, N // 3 + 1).astype(F)
    g = np.asarray(Image.fromarray(r).resize((N, N), Image.BICUBIC))
    g = .55 * g + .45 * (.5 + .5 * noise(X * 2.4, Y * 5.5, 9))
    k = cov(d, .30) * np.clip((g - .22) * 3.4, .30, 1)
    dust = blur(cov(d, .4), .6 * PER) * .16 * (.6 + .8 * g)
    return mix(P, c[0], np.maximum(k, dust)), d


def neon(s, P, c):
    """A glass tube, bent to the sign, with its light on the wall behind."""
    d = s.contour(1.35)
    t = cov(d, .12)
    far, near = blur(t, 2.6 * PER / 2), blur(t, .95 * PER / 2)
    P = shade(P, d, .5, .9, .6, .45)
    Q = P * (1 - .25 * far)[..., None] + c[0] * (far * .85 + near * .75)[..., None]
    core = np.clip(-(d + .16) / .42, 0, 1) ** .8
    q = mix(np.clip(c[0] * 1.25 + .04, 0, 1), np.clip(c[0] * .25 + .85, 0, 1), core)
    return np.clip(mix(Q, q, t), 0, 1), d


def paper(s, P, c):
    """Sheets, each cut a little smaller than the one below, each with its shadow."""
    b, d = s.d("solid") if s.thin else s.d("body"), s.d("solid")
    grain = 1 + .035 * noise(X * 4, Y * 4, 3) + .02 * noise(X * 11, Y * 3, 7)
    for m, col in ((b - 1.7, c[2 % len(c)]), (b - .72, c[1 % len(c)]), (d + .05, c[0])):
        P = shade(P, m, .28, .5, .55, .42)
        P = shade(P, m, .05, .1, .12, .25)
        P = mix(P, col * (grain * (1 + .10 * np.clip(1 - np.abs(m + .12) / .12, 0, 1)))[..., None], cov(m))
    return np.clip(P, 0, 1), d + .05


def halftone(s, P, c):
    """Printed: small dots above, large ones below, and a line around them."""
    b, u, v = s.d("solid") if s.thin else s.d("body"), *turned(45)
    g = 1.22
    a, e = (u / g + .5) % 1 - .5, (v / g + .5) % 1 - .5
    big = np.clip(.26 + .50 * (Y - 3) / 18, .2, .74)
    dot = (np.hypot(a, e) - big) * g
    ring = s.contour(1.45)
    f = c[1] if len(c) > 1 else c[0]
    Q = mix(P, f, cov(np.maximum(dot, b), .12)) if not s.thin else P
    return mix(Q, c[0], cov(ring)), ring


def glass(s, P, c):
    """A thick clear piece, like ice. What is behind it is bent at the edge and shows through, and its rim is white with frost."""
    d = s.d("solid")
    h = dome(d, 1.9, .5)
    gy, gx = np.gradient(blur(h, .14 * PER) * PER)
    x = np.clip(np.arange(N)[None, :] - gx * 1.1 * PER, 0, N - 1).astype(int)
    y = np.clip(np.arange(N)[:, None] - gy * 1.1 * PER, 0, N - 1).astype(int)
    back = blur(P, .10 * PER)[y, x]
    body = mix(np.clip(back * 1.5, 0, 1), c[0], np.full((N, N), .36, F) + .14 * np.clip((12 - Y) / 12, -1, 1))
    rime = np.exp(-(np.maximum(-d - .12, 0) / (.42 + .22 * noise(X * 2.2, Y * 2.2, 4))) ** 2)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    edge = 1 - n
    up = np.clip((gx * .5 + gy * .72) * n, -1, 1)                 # light falls in above and gathers below
    q = body * (1 - .30 * edge * (up < 0))[..., None] + (np.clip(up, 0, 1) ** 1.3 * 1.05 + np.clip(-up, 0, 1) ** 3 * .28)[..., None]
    q = q + (gloss(blur(h, .2 * PER), PER, SUN, 90, 1) * .8)[..., None]
    q = mix(q, np.clip(c[0] * 1.02, 0, 1), rime * (.80 + .2 * noise(X * 5, Y * 5, 9)))
    P = shade(P, d, .35, .85, 1.1, .36)
    return mix(P, np.clip(q, 0, 1), cov(d)), d


def plan(s, P, c):
    """Drawn with a ruler: fine lines, a center, and how wide it is."""
    d = s.contour(.95)
    b = s.d("solid") if s.thin else s.d("body")
    on = b < 0
    l, r, t, e = X[on].min(), X[on].max(), Y[on].min(), Y[on].max()
    fine = np.full((N, N), 9, F)
    rule = lambda u, v, a, z, at: np.maximum(np.abs(v - at) - .13, np.maximum(a - u, u - z))
    dash = lambda u: np.abs((u + .9) % 3.2 - 1.6) - 1.05
    fine = np.minimum(fine, np.maximum(rule(Y, X, t - 2.2, e + 2.2, (l + r) / 2), dash(Y)))
    fine = np.minimum(fine, np.maximum(rule(X, Y, l - 2.2, r + 2.2, (t + e) / 2), dash(X)))
    y = e + 3.1
    fine = np.minimum(fine, rule(X, Y, l, r, y))
    for q in (l, r):
        fine = np.minimum(fine, rule(Y, X, e + .9, y + .7, q))
        fine = np.minimum(fine, np.maximum(np.abs((X - q) + (Y - y)) - .28, np.maximum(np.abs(X - q), np.abs(Y - y)) - .75))
    Q = mix(P, c[1] if len(c) > 1 else c[0], cov(fine, .12) * .55)
    return mix(Q, c[0], cov(d)), d


def puffy(s, P, c):
    """Blown up like a balloon."""
    d = s.d("solid") - .22
    h = dome(d, 2.9, .5)
    h = blur(h, .28 * PER)
    q = c[0] * lamp(h, .62, .42, 1.35)
    low = np.clip(1 - np.abs(d + .55) / .5, 0, 1) * np.clip((Y - 9) / 12, 0, 1) * .16
    q = q + low[..., None] + (gloss(h, PER, SUN, 60, .62) * .95 + gloss(h, PER, SUN, 9, .62) * .10)[..., None]
    P = shade(P, d, .5, .95, 1.1, .5)
    return mix(P, np.clip(q, 0, 1), cov(d)), d


def enamel(s, P, c):
    """Colors between wires of metal."""
    b, d = s.d("solid") if s.thin else s.d("body"), s.contour(1.25)
    floor = c[1 % len(c)] * (1.06 - .012 * Y)[..., None]
    floor = floor + (np.clip(1 - np.abs((X + Y * .6) - 13) / 3.2, 0, 1) ** 2 * .16)[..., None]
    Q = mix(P, floor * (1 - .35 * blur(cov(d), .3 * PER))[..., None], cov(b)) if not s.thin else P
    h = np.sqrt(np.clip(1 - (np.maximum(d + .625, 0) / .625) ** 2, 0, 1)) * .62
    h = blur(h, .06 * PER)
    m = c[0] * lamp(h, 1.0, .45, 1.6) + (gloss(h, PER, SUN, 40, 1) * .8)[..., None]
    Q = shade(Q, d, .2, .35, .3, .5)
    return mix(Q, np.clip(m, 0, 1), cov(d)), d


def linocut(s, P, c):
    """Cut in lino: the sign stands, and the knife left lines around it."""
    d = s.d("solid") + .10 * noise(X * 1.3, Y * 1.3, 5)
    b = s.d("solid") if s.thin else s.d("body")
    a = np.arctan2(Y - 12, X - 12)
    n = 40
    q = np.abs((a / math.tau * n) % 1 - .5) * 2
    r = np.hypot(X - 12, Y - 12)
    ray = (q - .30 - .25 * noise(np.floor(a / math.tau * n) * 3.1, r * .22, 6)) * r * math.pi / n
    ring = np.maximum(ray, np.maximum(1.4 - b, b - 3.3 - .8 * noise(np.floor(a / math.tau * n) * 5.3, 1, 7)))
    press = np.clip(1.04 + .34 * noise(X * 2.6, Y * 2.6, 8), .72, 1)
    Q = mix(P, c[1] if len(c) > 1 else c[0], cov(ring, .14) * .8 * press)
    return mix(Q, c[0], cov(d, .12) * press), d


def knitted(s, P, c, stitch=(3.75, 3.125), size=.46):
    """Knitted in: every stitch has one color. stitch: how large one is on the plate, in units of 108."""
    k = size * 108 / 24                                           # units for one part
    x, y = (X - 12) * k, (Y - 12) * k
    w, h = stitch
    i = np.floor(x / w)
    row = np.floor(y / h + np.abs(np.mod(x / w, 1) - .5) * 1.7)
    cx, cy = (i + .5) * w / k + 12, (row + .5 - .42) * h / k + 12  # the middle of this stitch, in parts
    at = lambda v: np.clip(((v - 12 + FIELD / 2) * PER).astype(int), 0, N - 1)
    a = np.asarray(Image.fromarray((cov(s.d("solid")) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(min(w, h) / k * PER * .36)), F) / 255   # Pillow blurs no floats
    on = a[at(cy), at(cx)] > .46
    wool = P.mean(-1) / np.maximum(blur(P.mean(-1), 2.2 * PER), .004)
    q = c[0] * np.clip(wool, .25, 1.35)[..., None]
    return np.where(on[..., None], np.clip(q, 0, 1), P).astype(F), np.where(on, -1.0, 1.0).astype(F)


HANDS = {"line": line, "hair": hair, "solid": solid, "two": two, "cut": cut, "raised": raised, "pressed": pressed, "pixel": pixel,
         "satin": satin, "brush": brush, "chalk": chalk, "neon": neon, "paper": paper, "halftone": halftone, "glass": glass,
         "plan": plan, "puffy": puffy, "enamel": enamel, "linocut": linocut, "knitted": knitted}


def signs():
    """The signs for the jobs every phone has, and their own drawings in dots."""
    at = pathlib.Path(__file__).parent
    o = json.loads((at / "signs.json").read_text())
    f = at / "pixels.json"
    p = json.loads(f.read_text()) if f.exists() else {}
    return {k: Sign.drawn(v, np.array([[q == "#" for q in r] for r in p[k]]) if k in p else None) for k, v in o.items()}


SIZE = .46


def draw(hand, s, plate, colors, size=SIZE, **more):
    """plate: the picture of a plate, linear, 108 units across. Gives back the same with the sign on it, n by n, and the mask of the sign."""
    n = plate.shape[0]
    z = round(n * size / 24 * FIELD)
    o = (n - z) // 2
    a = plate[max(o, 0):o + z, max(o, 0):o + z] if o >= 0 else np.pad(plate, ((-o, -o), (-o, -o), (0, 0)), "edge")[:z, :z]
    big = np.asarray(resize(a, N))
    q, d = HANDS[hand](s, big, [lin(c) if isinstance(c, str) else c for c in colors], **more)
    q, k = resize(np.asarray(q, F), z), resize(cov(d)[..., None], z)[..., 0]
    x, y = np.minimum(np.arange(z), np.arange(z)[::-1]), None
    t = np.clip(np.minimum(x[None], x[:, None]) / (z * .06), 0, 1)[..., None]     # what a hand throws far ends softly
    out, on = plate.copy(), np.zeros((n, n), F)
    e = max(-o, 0)
    o = max(o, 0)
    m = min(z - e, n - o)
    q, k, t = q[e:e + m, e:e + m], k[e:e + m, e:e + m], t[e:e + m, e:e + m]
    out[o:o + m, o:o + m] = out[o:o + m, o:o + m] * (1 - t) + q * t
    on[o:o + m, o:o + m] = k
    return out, on


def resize(a, n):
    f = Image.BOX if n < a.shape[0] / 3 else Image.LANCZOS if n < a.shape[0] else Image.BICUBIC
    return np.stack([np.asarray(Image.fromarray(np.asarray(a[..., i], F)).resize((n, n), f)) for i in range(a.shape[2])], -1)


# ---- Signs that are hard to draw. Made up, none is of a real app.
def hard():
    n = 480
    out = {}
    def new(name, f):
        im = Image.new("L", (n, n))
        f(ImageDraw.Draw(im), n / 24)
        out[name] = Sign.brought(im)
    from dress import font
    new("disc", lambda d, k: d.ellipse((2 * k, 2 * k, 22 * k, 22 * k), 255))
    new("thin line", lambda d, k: d.line([((2 + 20 * t) * k, (12 + 6 * math.sin(t * 9)) * k) for t in np.linspace(0, 1, 80)], 255, round(.8 * k), "curve"))
    new("letter", lambda d, k: d.text((12 * k, 12 * k), "g", 255, font("Lora", 20 * k, 700), "mm"))
    new("two parts", lambda d, k: (d.rectangle((3 * k, 3 * k, 10 * k, 21 * k), 255), d.ellipse((13 * k, 11 * k, 21 * k, 19 * k), 255)))
    new("very wide", lambda d, k: d.rounded_rectangle((1 * k, 10 * k, 23 * k, 14 * k), 2 * k, 255))
    new("very small", lambda d, k: d.ellipse((10 * k, 10 * k, 14 * k, 14 * k), 255))
    new("ring", lambda d, k: d.ellipse((3 * k, 3 * k, 21 * k, 21 * k), outline=255, width=round(1.6 * k)))
    new("script", lambda d, k: d.text((12 * k, 12 * k), "aq", 255, font("Lora", 17 * k, 500), "mm"))
    new("bars", lambda d, k: [d.rectangle(((3 + 4 * i) * k, (18 - h) * k, (5.4 + 4 * i) * k, 20 * k), 255) for i, h in enumerate((5, 10, 14, 8, 3))])
    def swiss(d, k):
        d.rounded_rectangle((3 * k, 3 * k, 21 * k, 21 * k), 5 * k, 255)
        for x, y, r in ((9, 9, 2.2), (15, 14, 2.8), (9, 16, 1.2)):
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 0)
    new("holes", swiss)
    new("star", lambda d, k: d.polygon([((12 + (10.5 if i % 2 == 0 else 4.4) * math.sin(i * math.pi / 5)) * k, (12.5 - (10.5 if i % 2 == 0 else 4.4) * math.cos(i * math.pi / 5)) * k) for i in range(10)], 255))
    new("two leaves", lambda d, k: (d.pieslice((2 * k, 2 * k, 22 * k, 22 * k), 180, 270, 255), d.pieslice((2 * k, 2 * k, 22 * k, 22 * k), 0, 90, 255)))
    return out


LOOK = {"line": ("#2B4C9B", ["#FFFFFF"]), "hair": ("#101216", ["#F4E9D2"]), "solid": ("#C8261C", ["#FFFFFF"]), "two": ("#F6F4FF", ["#1B2A6B", "#A9C4FF"]),
        "cut": ("#E9DFCB", ["#C2451E"]), "raised": ("#C67253", ["#FBE6D6"]), "pressed": ("#D8B48C", ["#5A2A12"]), "pixel": ("#2A2350", ["#FFE27A", "#130E2A"]),
        "satin": ("#345A86", ["#FFF3DC", "#F0B24A"]), "brush": ("#F3EBDC", ["#1D1A1C"]), "chalk": ("#24463A", ["#F3F6EE"]), "neon": ("#17101F", ["#FF3F7F"]),
        "paper": ("#FFF1DC", ["#D23C1E", "#F3A13B", "#2F8F8A"]), "halftone": ("#FBF1D2", ["#16130E", "#E8402E"]), "glass": ("#3355B8", ["#FFFFFF"]),
        "plan": ("#1756B8", ["#FFFFFF", "#CFE4FF"]), "puffy": ("#FFD9E4", ["#D8185E"]), "enamel": ("#123A4A", ["#F0C870", "#1E8C86"]), "linocut": ("#F2E8D4", ["#1E3A34", "#1E3A34"])}


def main():
    to = pathlib.Path(sys.argv[1])
    some = sys.argv[2].split(",") if len(sys.argv) > 2 else list(HANDS)
    l = {**dict(list(signs().items())[:12]), **hard()}
    z = 144
    from dress import outline
    m = np.asarray(outline("Smooth", z), F)[..., None] / 255
    im = np.full((len(some) * (z + 12) + 12, len(l) * (z + 12) + 12, 3), .55, F)
    for j, h in enumerate(some):
        ground, colors = LOOK[h]
        n = round(z * 1.5)
        for i, s in enumerate(l.values()):
            q, _ = draw(h, s, np.ones((n, n, 1), F) * lin(ground), colors)
            c = (n - z) // 2
            y, x = 12 + j * (z + 12), 12 + i * (z + 12)
            im[y:y + z, x:x + z] = im[y:y + z, x:x + z] * (1 - m) + q[c:c + z, c:c + z] * m
        print(h, flush=True)
    show(im).save(to)


if __name__ == "__main__":
    main()
