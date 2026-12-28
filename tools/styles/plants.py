"""Plants for the page of a collection, each part with its true outline: leaves with teeth and veins, petals, stems, twigs, seeds, pods, bark. Drawn by the same hand as the wallpaper Plant Press."""
import math, zlib
from PIL import Image, ImageDraw
from craft import *

C = lambda h: lin(h) if isinstance(h, str) else h
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
BROWN, STRAW, TWIG, GRASS, SEED = "#6E4322", "#CDB06A", "#6B4A2E", "#7C7A3C", "#3A2618"


def curve(*p, n=24):
    """A smooth line through the given points."""
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]): out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out + [tuple(p[-2])]


# How wide a leaf is on its way (rise, fall), its veins on each side, how far they lean, its margin (kind, depth)
KINDS = dict(birch=(.62, 1.05, 7, .62, "saw", .13), beech=(.72, .78, 8, .70, "wave", .035), willow=(.80, 1.0, 13, 1.1, "saw", .10), laurel=(.75, .85, 8, .85, "wave", .02), poplar=(.20, .92, 6, .55, "saw", .055), aspen=(.42, .62, 6, .60, "bay", .07), oak=(.95, .34, 5, .75, "lobe", .46), fern=(.10, .75, 13, .40, "lobe", .60), lime=(.42, .72, 7, .60, "saw", .06), grass=(.25, .9, 0, 0, "", 0), rose=(.6, .75, 7, .7, "saw", .10), pinna=(.12, .8, 11, .35, "lobe", .55))


class Page:
    def __init__(s, n, name="", more=0.):
        """more: units of spare page around the 108."""
        s.k = n / 108; n = round(n * (108 + 2 * more) / 108); s.n = n; ox = oy = -more; y, x = np.mgrid[0:n, 0:n].astype(F); s.x, s.y = (x + .5) / s.k + ox, (y + .5) / s.k + oy; s.a, s.m = np.zeros((n, n, 3), F), np.zeros((n, n), F); s.seed = zlib.crc32(name.encode()) % 9000; s.i = 0; s.move = (54, 54, 0, 1.)

    # ---- Where things lie. Everything drawn inside turned() is turned around the middle
    def turned(s, a, x=54, y=54, size=1.): s.move = (x, y, a, size); return s
    def P(s, x, y):
        X, Y, a, z = s.move; c, w = math.cos(math.radians(a)) * z, math.sin(math.radians(a)) * z; return X + (x - 54) * c - (y - 54) * w, Y + (x - 54) * w + (y - 54) * c
    def next(s): s.i += 1; return s.seed + 37 * s.i
    def part(s, l, t, r, b):
        ox, oy = s.x[0, 0] - .5 / s.k, s.y[0, 0] - .5 / s.k; q = [int(np.clip(v * s.k, 0, s.n)) for v in (l - ox, t - oy, r - ox + 1, b - oy + 1)]; return np.s_[q[1]:q[3], q[0]:q[2]] if q[2] - q[0] > 2 and q[3] - q[1] > 2 else None

    def lay(s, here, m, col, thin=0., lift=.55):
        """One thing on the page: the short shade it throws on what lies below, then the thing. thin: how much shines through."""
        k = s.k; d = max(1, round(3 * lift * k)); z = blur(np.pad(m, d), max(.5, .85 * lift * k)); z = np.roll(z, (max(1, round(.75 * lift * k)), round(.45 * lift * k)), (0, 1))[d:-d, d:-d]; s.a[here] *= (1 - .55 * z * (1 - m))[..., None]; col = np.clip(col, 0, 1)
        if thin: col = mix(col, col * np.clip(s.a[here] * 1.9 + .12, 0, 1), thin * s.m[here])
        s.a[here] = mix(s.a[here], col, m); s.a[here] = np.where((s.m[here] < .01)[..., None], col, s.a[here]); s.m[here] = 1 - (1 - s.m[here]) * (1 - m)

    def axis(s, x0, y0, x1, y1, pad, bend=0.):
        """Places along and beside a line that may be bent."""
        (x0, y0), (x1, y1) = s.P(x0, y0), s.P(x1, y1); z = s.move[3]; pad = pad * z; L = math.hypot(x1 - x0, y1 - y0); r = pad + abs(bend) * L + 2; here = s.part(min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)
        if here is None: return None, None, None, None
        ex, ey = (x1 - x0) / L, (y1 - y0) / L; X, Y = s.x[here] - x0, s.y[here] - y0; u, v = X * ex + Y * ey, -X * ey + Y * ex; t = np.clip(u / L, -.2, 1.2); v = v + bend * 4 * t * (1 - t) * L; return here, u / z, v / z, L / z

    def bow(s, cx, cy, R, a0, a1, pad):
        """Places along and beside a part of a circle, from the angle a0 to a1 (0 is up, to the right)."""
        X, Y = s.P(cx, cy); z = s.move[3]; tn = s.move[2]; r = (R + pad) * z + 2; here = s.part(X - r, Y - r, X + r, Y + r); x, y = s.x[here] - X, s.y[here] - Y; d = np.degrees(np.arctan2(x, -y)) - tn; mid = (a0 + a1) / 2; d = (d - mid + 180) % 360 - 180 + mid; g = 1 if a1 > a0 else -1; return here, g * np.radians(d - a0) * R, g * (np.hypot(x, y) / z - R), abs(math.radians(a1 - a0)) * R

    # ---- Leaves
    def leaf(s, x0, y0, x1, y1, w, kind="beech", color="#6E8A45", old="#B59A4C", bend=0., age=.35, light=None, **k): return s.leaf_(s.axis(x0, y0, x1, y1, w * 1.3, bend), w, kind, color, old, age, light, **k)
    def leaf_(s, where, w, kind, color, old, age=.35, light=None, thin=0., lift=.55, veins=None, stalk=True, prof=None, brown=1.):
        here, u, v, L = where; sd = s.next()
        if here is None: return s
        g = np.random.RandomState(sd); up, fall, nv, lean, edge, deep = KINDS[kind]; nv = veins or nv; c1, c2 = C(color), C(old); wob = noise(u * .09, v * .09, sd); v = v + .012 * w * wob + g.normal(0, .02) * u * u / L; av = np.abs(v); side = v > 0; e = 1.15 / s.k / s.move[3]; pk = up / (up + fall)
        p = prof or (lambda t: (np.clip(t, 0, 1) ** up * np.clip(1 - t, 0, 1) ** fall) / (pk ** up * (1 - pk) ** fall)); t = u / L; W = w * p(t); slope = np.clip((w * p(t + .01) - w * p(t - .01)) / (.02 * L), -3, 3); gap = L / max(nv, 1) * .93; f = ((u - lean * av + .15 * lean * av * av / max(w, 1)) / gap + side * .5) % 1; W0 = W
        if edge == "saw": big, small = f, (f * 3) % 1; W = W * (1 - deep * (1 - (.55 * big + .45 * small))) if kind != "poplar" else W * (1 - deep * (1 - small))
        elif edge == "wave": W = W * (1 - deep + deep * np.cos((f - .5) * 6.283)) * (1 + .03 * noise(u * .25, side * 9., sd + 1))
        elif edge == "bay": W = W * (1 - deep * (1 - np.sqrt(np.clip(1 - (2 * ((f * 2) % 1) - 1) ** 2, 0, 1))))
        elif edge == "lobe": W = W * (1 - deep + deep * np.clip(1 - (2 * f - 1) ** 2, 0, 1) ** .55 * 1.05)
        d = np.maximum((av - W) / np.sqrt(1 + slope * slope), np.maximum(-u, u - L)); m = cover(d, e); r = np.clip(av / np.maximum(W, .3), 0, 1.2); inn = np.clip(W - av, 0, 99)
        # color: yellow first between the veins and at the edge, brown last, the veins stay green longest
        big, mid_, fine_ = noise(u * .05 + g.uniform(0, 50), v * .07, sd + 2), noise(u * .30, v * .30, sd + 3), noise(u * 1.9, v * 1.9, sd + 4) + .6 * noise(u * 4.4, v * 4.4, sd + 5); near_v = np.exp(-((f - .5) * gap / (.22 * gap)) ** 2) if nv else 0.
        c = mix(c1, c2, np.clip(age + .55 * big + .22 * r - .22 * near_v + .25 * (t - .5), 0, 1)); c = c * (1 + .10 * mid_ + .075 * fine_)[..., None]
        if nv:
            wide = np.abs(f - .5) * gap / math.sqrt(1 + lean * lean); pale = light if light is not None else float(c1.mean()) < .13; lat = np.clip(1.25 - wide / (.30 - .16 * r) * .62, 0, 1) * (r < .97); step_ = max(gap * .24, .75); rung = np.abs(((av + .30 * wob + .35 * (f - .5) * gap) / step_ + np.floor((u - lean * av) / gap + side * .5) * .37) % 1 - .5) * step_; rung = np.clip(1 - rung / .16, 0, 1) * .42 * (r < .95) * min(1, s.k / 4); cell = np.abs(noise(u * .95, v * .95, sd + 6)); net = np.clip(1 - cell * 9, 0, 1) * .20 * min(1, s.k / 4); vein = np.maximum(np.maximum(lat * .85, rung), net); hill = .085 * np.sin((f - .5) * 6.283) * (1 - .4 * r); c = c * (1 + hill * np.where(side, 1, -1) * np.sign(.3))[..., None]
            c = mix(c, (mix(c1, C("#D9CF92"), .52) if pale else mix(c1 * .42, C(BROWN), .45)), vein * (.62 if pale else .50))
        else: lines = np.abs(((v + .1 * wob) / (w * .22)) % 1 - .5) * 2; c = c * (1 - .24 * np.clip(1 - lines * 2.2, 0, 1) + .05 * np.sin(v * 5))[..., None]; pale = float(c1.mean()) < .13
        reach = min(2.4, .30 * w); rim = np.exp(-inn / reach); dry = np.clip(rim * (.30 + .95 * noise(u * .16 + 9, v * .16, sd + 7) + .55 * age) + .85 * (t - .90) * 4 * (t > .90), 0, .88) * brown; c = mix(c, C(BROWN) * (1.15 + .35 * mid_)[..., None], dry * .85); c = c * (1 - .36 * np.exp(-inn / .28))[..., None]; c = c * np.where(side, 1.05, .93)[..., None]
        half = (.62 if w > 6 else .42) * (1.1 - .75 * t) * min(1.25, w / 11 + .45); rib = cover(av - half, e) * (t < .97); c = c * (1 - .28 * np.clip(1 - np.abs(v - half - .45) / .5, 0, 1) * (t < .95))[..., None]; c = mix(c, (mix(c1, C("#DCCB8C"), .62) if pale else mix(c1 * .5, C(BROWN), .55)) * (1.12 - .22 * np.sign(v))[..., None], rib * .92); s.lay(here, m, c, thin, lift); return s

    # ---- Petals
    def petal(s, x, y, a, long, w, kind="cosmos", color="#B9587F", base="#74264C", thin=.22, lift=.45, brown=1.):
        x1, y1 = at(x, y, long, a); here, u, v, L = s.axis(x, y, x1, y1, w * 1.2 + long * .12); sd = s.next()
        if here is None: return s
        g = np.random.RandomState(sd); wv = noise(u * .16, v * .16, sd); v = v + g.normal(0, .05) * u * u / L; t = u / L; q = v / w; e = 1.15 / s.k / s.move[3]
        if kind == "daisy": W = w * np.clip(.42 + t * 1.5, 0, 1) ** .9; end = 1 - .16 * np.abs(q) ** 2.4 - .03 * np.cos(q * 7 + g.uniform(-1, 1)); nl = 5
        elif kind == "tulip": W = w * (np.clip(t + .02, 0, 1) ** .48 * np.clip(1 - t, 0, 1) ** .58) * 2.08; end = np.ones_like(q); nl = 11
        elif kind == "poppy": W = w * np.clip(t * 1.7 + .10, 0, 1) ** .72; end = 1 - .30 * np.abs(q) ** 2.2 - .026 * np.sin(q * 8 + 1.1 * wv + sd) - .012 * np.sin(q * 19 + sd); nl = 17
        elif kind == "round": W = w * np.clip(np.sin(np.clip(.10 + t * .86, 0, 1) * math.pi), 0, 1) ** .55; end = 1 - .10 * np.exp(-(q / .16) ** 2) - .06 * q * q; nl = 7
        elif kind == "drop": W = w * (np.clip(1 - t, 0, 1) ** .50 * np.clip(t, 0, 1) ** 1.05) * 2.35; end = np.ones_like(q); nl = 7
        else: W = w * np.clip(np.sin(np.clip(.10 + t * .80, 0, 1) * math.pi * .62), 0, 1) ** 1.15; end = 1 - .10 * q ** 2 - .085 * (1 - np.abs(np.cos(q * math.pi * 1.5 + g.uniform(-.2, .2)))) * 1.3; nl = 13
        z = np.arctan2(v, u + L * .12) / math.atan2(w, L * .8); lines = np.exp(-(np.sin(z * nl * 1.57 + .5 * wv) * 3.0) ** 2); big, small = noise(u * .07 + sd, v * .07, 5), noise(u * 1.2, v * .35, sd + 2) + .5 * noise(u * 3, v * 3, sd + 3); inn = np.minimum(W - np.abs(v), (end - t) * L); m = cover(np.maximum(-inn, -u), e); fade = np.clip((t - .04) / .55, 0, 1); fade = fade * fade * (3 - 2 * fade)
        c = mix(C(base), C(color), fade) * (1 + .14 * big + .06 * small)[..., None]; c = c * (1 - lines * (.24 if L > 12 else .16))[..., None]; h = noise(u * .16, v * .42, sd + 4); c = c * (1 + np.clip((np.roll(h, 2, 0) - h) * s.k * .16, -.15, .15))[..., None]; rim = np.clip(1 - np.clip(inn, 0, 99) / max(.9, min(2.4, w * .22)), 0, 1); c = mix(c, c * C("#C08A58") * 1.05, np.clip(rim * (.40 + .6 * big + .2), 0, .85) * brown); c = c * (1 - .30 * np.exp(-np.clip(inn, 0, 99) / .25))[..., None]; s.lay(here, m, c, thin, lift); return s

    def flower(s, x, y, r, kind="round", n=5, color="#7F95C6", base="#E9E4C0", eye="#D9A02C", w=None, turn=0, eye_r=.16, **k):
        w = w or r * (.60 if n < 7 else 2.5 / n * 1.6); order = [*range(0, n, 2), *range(1, n, 2)]
        for i in order: a = 360 / n * i + turn; s.petal(*at(x, y, r * .05, a), a, r * .95, w, kind, color, base, **k)
        return s.head(x, y, r * eye_r, eye)

    def head(s, x, y, r, color="#C98A1E", dark="#6B3F12"):
        """The heart of a flower: many small florets, set as in nature."""
        m = int(9 + 5 * r * min(1.6, s.k / 3)); s.berry(x, y, r, r, 0, dark, 0, lift=.4)
        for i in range(m): q = math.sqrt((i + .5) / m); s.berry(*at(x, y, r * .96 * q, i * 137.51), r * 1.05 / math.sqrt(m), r * 1.05 / math.sqrt(m), 0, mix(C(color), C(dark), .15 + .5 * (i % 3) / 3 * q), .4, lift=.12)
        return s

    # ---- Stems, twigs, grass, hair
    def stem(s, pts, wide=2.4, color=GRASS, thin=.85, lift=.6, twig=False, ends=False):
        q = [s.P(*p) for p in pts]; z = s.move[3]; wide = wide * z; p = np.array(q); w0 = wide + 2; here = s.part(p[:, 0].min() - w0, p[:, 1].min() - w0, p[:, 0].max() + w0, p[:, 1].max() + w0); sd = s.next()
        if here is None: return s
        x, y = s.x[here], s.y[here]; d, al = stroke(x, y, q); L = float(np.hypot(*np.diff(p, axis=0).T).sum()); hw = wide / 2 * (1 - (1 - thin) * al / L) * (1 + .10 * noise(al * .16, al * 0 + sd, sd))
        if twig: knot = np.exp(-((al % 17 - 8.5) / 1.3) ** 2); hw = hw * (1 + .13 * knot + .05 * noise(al * .8, d * .5, sd + 1))
        m = cover(d - hw, 1.15 / s.k); r = np.clip(d / np.maximum(hw, .1), 0, 1); g = np.gradient(d)
        lit = -(g[1] * -.5 + g[0] * -.8) * s.k; lit = np.clip(lit, -1, 1) * r; c = C(color) * (1.10 - .38 * r ** 2 + .26 * -lit + .13 * noise(al * .12, d * 3.2 * np.sign(lit + .01), sd + 2) + .08 * noise(x * 3, y * 3, sd + 3))[..., None]
        if twig: c = c * (1 - .16 * knot * (.4 + .6 * r) + .13 * noise(al * .5, d * 2.4 * np.sign(lit + .01), sd + 4))[..., None]; spot = np.clip(noise(al * 1.3, d * 2.6 * np.sign(lit + .01) + 7, sd + 5) - .62, 0, 1) * 2.0; c = mix(c, C("#C9AE84"), np.clip(spot, 0, .75))
        s.lay(here, m, c, 0, lift)
        if ends:
            for (a, b), (e, f) in ((q[0], q[1]), (q[-1], q[-2])): s.cut_end(a, b, math.degrees(math.atan2(a - e, -(b - f))), wide * .47)
        return s

    def cut_end(s, x, y, a, r):
        mv = s.move; s.move = (54, 54, 0, 1.); s.berry(x, y, r, r * .62, a, "#D8BE8E", 0, lift=.15); s.berry(x, y, r * .45, r * .26, a, "#B08A54", 0, lift=.05); s.move = mv

    def hairs(s, lines, wide, color, lift=.25, alpha=1.):
        """Many fine lines at once."""
        o = 3; ox, oy = s.x[0, 0] - .5 / s.k, s.y[0, 0] - .5 / s.k; im = Image.new("L", (s.n * o,) * 2); d = ImageDraw.Draw(im)
        for l in lines: d.line([((u - ox) * s.k * o, (v - oy) * s.k * o) for u, v in (s.P(*p) for p in l)], fill=255, width=max(1, round(wide * s.k * o * s.move[3])), joint="curve")
        m = np.asarray(im.resize((s.n, s.n), Image.BOX), F) / 255 * alpha; s.lay(np.s_[:, :], m, C(color) * (1 + .12 * noise(s.x * .7, s.y * .7, 3))[..., None], 0, lift); return s

    def blade(s, x0, y0, x1, y1, w, color="#7E8B48", old=STRAW, bend=0., age=.4): return s.leaf(x0, y0, x1, y1, w, "grass", color, old, bend, age, lift=.45)

    def ear(s, pts, n=9, size=3.4, color="#CBA557", awn=0.):
        """An ear of grass or corn along a line."""
        s.stem(pts, 1.1, "#A98C48"); p = np.array(pts); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for i in range(n):
            q = l[-1] * (.30 + .70 * i / n); x, y = np.interp(q, l, p[:, 0]), np.interp(q, l, p[:, 1]); x2, y2 = np.interp(q + 1, l, p[:, 0]), np.interp(q + 1, l, p[:, 1]); a = math.degrees(math.atan2(x2 - x, -(y2 - y))) if q + 1 < l[-1] else a
            for m in (-1, 1):
                c = at(x, y, size * .75, a + m * 32)
                if awn: s.hairs([(c, at(*c, awn, a + m * 14))], .35, "#C9AA66")
                s.berry(*c, size * .36, size * .86, a + m * 22, color, .3, lines=3)
        return s

    # ---- Seeds and fruit
    def berry(s, x, y, rx, ry=None, a=0., color=SEED, shine=.7, lines=0, lift=.5, spot=None):
        """A seed or a berry: rounded, with a soft light at the upper left."""
        ry = ry or rx; X, Y = s.P(x, y); z = s.move[3]; r = max(rx, ry) * z + 2; here = s.part(X - r, Y - r, X + r, Y + r); sd = s.next()
        if here is None: return s
        q = math.radians(a + s.move[2]); dx, dy = (s.x[here] - X) / z, (s.y[here] - Y) / z; u, v = (dx * math.cos(q) + dy * math.sin(q)) / rx, (-dx * math.sin(q) + dy * math.cos(q)) / ry; d = np.hypot(u, v); m = cover((d - 1) * min(rx, ry), 1.15 / s.k / z); h = np.sqrt(np.clip(1 - d * d, 0, 1)); lx, ly = dx / max(rx, ry), dy / max(rx, ry); lit = np.clip(-.50 * lx - .70 * ly + .55 * h, -1, 1)
        c = C(color) * (.62 + .62 * np.clip(lit, 0, 1) + .10 * noise(dx * .9, dy * .9, sd) + .05 * noise(dx * 4, dy * 4, sd + 1))[..., None]
        if lines: c = c * (1 - .26 * np.exp(-(np.sin(np.arcsin(np.clip(u / np.maximum(np.sqrt(np.clip(1 - v * v, .02, 1)), .1), -1, 1)) * lines) * 2.6) ** 2))[..., None]
        if spot: c = mix(c, C(spot[0]) * (.9 + .2 * h)[..., None], cover((np.hypot(u - spot[1], (v - spot[2]) * 1.3) - spot[3]) * rx + .3 * noise(dx, dy, sd + 2), .8))
        if shine: c = c + (shine * .75 * np.exp(-((lx + .36) ** 2 + (ly + .42) ** 2) / .022))[..., None]
        s.lay(here, m, c * (1 - .35 * np.clip(d, 0, 1) ** 6)[..., None], 0, lift); return s

    def chestnut(s, x, y, r, a=0.):
        s.berry(x, y, r, r * .92, a, "#7A3A16", .8, lift=.7, spot=("#D2B083", .10, .62, .50)); return s

    def slice(s, x, y, r, wood="#D3AC70", bark="#5A3A22", rings=7):
        """A stem cut across: bark, year rings, a crack or two."""
        X, Y = s.P(x, y); z = s.move[3]; R = r * z + 2; here = s.part(X - R, Y - R, X + R, Y + R); sd = s.next(); dx, dy = (s.x[here] - X) / z, (s.y[here] - Y) / z; t = np.arctan2(dy, dx); d = np.hypot(dx, dy) / (1 + .030 * noise(np.cos(t) * 1.6, np.sin(t) * 1.6, sd) + .010 * noise(np.cos(t) * 9, np.sin(t) * 9, sd)); m = cover(d - r, 1.15 / s.k / z); q = d / r; w = np.clip(q / .86, 0, 1); ring_ = (w ** .85 * rings + .22 * noise(dx * .25, dy * .25, sd + 1)) % 1
        c = C(wood) * (1.10 - .34 * ring_ ** 3 - .18 * w + .07 * noise(np.cos(t) * 14, np.sin(t) * 14, sd + 2) + .06 * noise(dx * 2.5, dy * 2.5, sd + 3))[..., None]; g = np.random.RandomState(sd)
        for i in range(3): a = g.uniform(-3.1, 3.1); off = np.abs((t - a + math.pi) % (2 * math.pi) - math.pi) * d; c = c * (1 - .62 * np.clip(1 - off / (.10 + .22 * w), 0, 1) * (w > .16 + .2 * i) * (q < .86))[..., None]
        c = mix(c, C("#8C5E30"), .8 * np.exp(-(q / .07) ** 2)); rind = cover((.86 - q) * r, 1.2 / s.k); c = mix(c, C(bark) * (.95 + .45 * noise(np.cos(t) * 11, np.sin(t) * 11, sd + 4) - .5 * (q - .93) * 6)[..., None], rind); c = mix(c, C("#A77C46"), .55 * np.exp(-((q - .85) / .022) ** 2)); s.lay(here, m, c, 0, .7); return s

    def capsule(s, x, y, r, a=0., color="#B59C6A", stalk=0., lift=.6):
        """A poppy head from the side: a ribbed urn and its scalloped crown."""
        if stalk: s.stem([at(x, y, r * .9, a + 180), at(x, y, r + stalk, a + 180)], r * .26, "#A08850")
        b, tip = at(x, y, r * 1.12, a + 180), at(x, y, r * 1.0, a); here, u, v, L = s.axis(*b, *tip, r * 1.4); sd = s.next(); t = np.clip(u / L, 0, 1); W = r * np.maximum(np.clip(np.sin(math.pi * np.clip(t * .94 + .02, 0, 1) ** .92), 0, 1) ** .62, np.where(t > .5, .50, .24)); e = 1.15 / s.k / s.move[3]; m = cover(np.maximum(np.abs(v) - W, np.maximum(-u, u - L)), e); q = np.clip(v / np.maximum(W, .1), -1, 1); rib = np.exp(-(np.sin(np.arcsin(q) * 5) * 3) ** 2); c = C(color) * (1.12 - .50 * np.abs(q) ** 2.4 - .16 * q - .24 * rib + .12 * noise(u * .3, v * .5, sd) + .07 * noise(u * 2.4, v * 2.4, sd + 1))[..., None]; c = mix(c, C(BROWN), np.clip((np.abs(t - .55) - .36) * 3.4, 0, .5)); s.lay(here, m, c, 0, lift)
        o = at(x, y, r * 1.08, a); here, u, v, L = s.axis(*at(*o, r * .78, a - 90), *at(*o, r * .78, a + 90), r * .8); q = u / L * 2 - 1; hh = r * (.20 + .05 * np.abs(np.sin(q * 9.4))); m = cover(np.maximum(np.abs(v) - hh * np.sqrt(np.clip(1 - q ** 4, 0, 1)), np.maximum(-u, u - L)), e); c = C(color) * (.80 + .30 * np.abs(np.sin(q * 9.4)) - .22 * v / r / .2 * .5 - .25 * np.abs(q) ** 3)[..., None]; s.lay(here, m, mix(c, C(BROWN), .22), 0, .35); return s

    def crown(s, x, y, r, color="#BBA06A", n=12):
        """A poppy head seen from above: a disc with a velvet ray for each chamber."""
        X, Y = s.P(x, y); R = r * s.move[3] + 2; here = s.part(X - R, Y - R, X + R, Y + R); sd = s.next(); dx, dy = (s.x[here] - X) / s.move[3], (s.y[here] - Y) / s.move[3]; t, d = np.arctan2(dx, -dy), np.hypot(dx, dy); f = (t / 2 / math.pi * n) % 1; edge = r * (.90 + .10 * np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))); m = cover(d - edge, 1.15 / s.k); off = np.abs(f - .5) * 2 * math.pi / n * d; ray = cover(off - r * .055 * (1 + .3 * (d / r > .8)), .5) * (d < r * .86) * (d > r * .05); c = C(color) * (1.08 - .22 * (d / r) ** 3 + .16 * (np.abs(f - .5) * 2 - .5) + .10 * noise(dx * .6, dy * .6, sd) + .05 * noise(dx * 3, dy * 3, sd))[..., None]; c = mix(c, C("#4B2C16") * (1 + .25 * noise(dx * 4, dy * 4, sd + 1))[..., None], ray * .9); c = c * (1 - .4 * np.exp(-(edge - d) / .4))[..., None]; s.lay(here, m, c, 0, .7); return s

    def honesty(s, x, y, rx, ry, a=0., seeds=4, stalk=0., color="#DAD6C0", lift=.6, clear=0.):
        """The silver skin that is left of the pod of honesty: thin, pearly, in a frame as fine as a thread, with the shades of its seeds."""
        if stalk: s.stem([at(x, y, ry * .98, a + 180), at(x, y, ry + stalk, a + 180)], 1.3, "#A8925A")
        X, Y = s.P(x, y); z = s.move[3]; R = max(rx, ry) * z * 1.25 + 3; here = s.part(X - R, Y - R, X + R, Y + R); sd = s.next(); q = math.radians(a + s.move[2]); dx, dy = (s.x[here] - X) / z, (s.y[here] - Y) / z; u, v = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); d = np.hypot(u / rx, v / ry); m = cover((d - 1) * min(rx, ry), 1.15 / s.k); pearl = noise(u * .09 + v * .04, v * .06, sd) ; net = np.clip(1 - np.abs(noise(u * .55, v * .35, sd + 1)) * 8, 0, 1); c = C(color) * (1.0 + .16 * pearl - .16 * net + .05 * noise(u * 3, v * 3, sd + 2) - .14 * (u / rx * .5 + v / ry * .6))[..., None]; c = mix(c, C("#C7D3DC"), np.clip(.30 + .5 * pearl, 0, .55)); sheen = np.exp(-((u / rx * .8 + v / ry * .55 + .42) / .16) ** 2); c = c + (.13 * sheen)[..., None]
        for i in range(seeds): g = np.random.RandomState(sd + i); px, py = (-.32 if i % 2 else .32) * rx, (-.42 + .84 * (i // 2) / max(1, (seeds - 1) // 2)) * ry if seeds > 2 else 0.; e = np.hypot((u - px) / (.17 * rx), (v - py) / (.15 * ry)); c = mix(c, C("#8A6A44"), .60 * cover((e - 1) * .17 * rx, 1.0)); c = mix(c, C("#8A7650"), .35 * np.clip(1 - np.abs(v - py - .1 * np.abs(u)) / .3, 0, 1) * (np.abs(u) > abs(px)) * (np.sign(u) == np.sign(px)) * (d < .97))
        rim = np.exp(-((1 - d) * min(rx, ry) / .75) ** 2); c = mix(c, C("#9C8450"), .92 * rim); s.lay(here, m * (1 - clear * (d < .95)), c, 0, lift); tip = at(x, y, ry * .99, a); s.stem([tip, at(*tip, 2.6, a)], .9, "#9C8450", .3); return s

    def key(s, x, y, a, long, color="#C9A65C", seed_="#8A5E30", flip=1):
        """A winged seed of the maple: the nut, and the wing with its veins drawn out from the stiff front edge."""
        x1, y1 = at(x, y, long, a); here, u, v, L = s.axis(x, y, x1, y1, long * .5, -.05 * flip); sd = s.next(); v = v * flip; t = np.clip(u / L, 0, 1); top = -long * .055 * np.sin(math.pi * np.clip(t * .9, 0, 1)) - .4; low = long * .27 * np.sin(np.clip((t - .08) / .68, 0, 1) * math.pi / 2) ** 1.3 * np.sqrt(np.clip(1 - ((t - .66) / .34).clip(0, 1) ** 2.2, 0, 1)) + .9; e = 1.15 / s.k; m = cover(np.maximum(np.maximum(top - v, v - low), np.maximum(-u, u - L)), e); w = v - top; f = np.abs(((u - 1.5 * w + .035 * w * w) / 2.1 + .3 * noise(u * .15, v * .15, sd)) % 1 - .5) * 2.1; big = noise(u * .10, v * .12, sd + 1); c = mix(C(color), C("#A8743A"), np.clip(.25 + .5 * big + .5 * (t - .6), 0, 1)) * (1 - .36 * np.clip(1 - f / .30, 0, 1) + .06 * noise(u * 2, v * 2, sd + 2))[..., None]; c = mix(c, C("#7A5228"), .85 * np.exp(-(w / 1.5) ** 2)); c = c * (1 - .3 * np.exp(-np.clip(low - v, 0, 99) / .4))[..., None]; s.lay(here, m, c, .1, .6); o = at(x, y, long * .10, a); s.berry(*o, long * .115, long * .16, a + 12 * flip, seed_, .35, lines=4); return s

    def ash(s, x, y, a, long, w, color="#A9833F"):
        """A key of the ash tree: a narrow blade, blunt at its end, with the seed at its foot."""
        x1, y1 = at(x, y, long, a); here, u, v, L = s.axis(x, y, x1, y1, w * 1.4); sd = s.next(); t = np.clip(u / L, 0, 1); W = w * np.interp(t, [0, .10, .35, .70, .94, 1], [.30, .52, .66, 1, .92, .66]).astype(F); q = v / w; end = 1 - .025 * np.exp(-(q / .25) ** 2) - .05 * q * q; inn = np.minimum(W - np.abs(v), (end - u / L) * L); m = cover(np.maximum(-inn, -u), 1.15 / s.k); f = np.abs((v / (w * .30) + .12 * noise(u * .2, v * .3, sd)) % 1 - .5) * 2; c = mix(C(color), C("#C6A862"), np.clip(.35 + .6 * noise(u * .12, v * .1, sd + 1), 0, 1)) * (1 - .22 * np.clip(1 - f * 1.8, 0, 1) + .07 * noise(u * 2, v * 2.5, sd + 2))[..., None]; c = mix(c, C(BROWN), .7 * np.exp(-np.clip(inn, 0, 99) / .7)); c = c * (1 - .32 * np.exp(-((u - L * .24) / (L * .15)) ** 2 - (q / .42) ** 2) + .24 * np.exp(-((u - L * .20) / (L * .10)) ** 2 - ((q + .20) / .2) ** 2))[..., None]; s.lay(here, m, c, 0, .6); return s

    def reed(s, pts, wide, color="#6B4022"):
        """The brown head of a bulrush."""
        q = [s.P(*p) for p in pts]; p = np.array(q); z = s.move[3]; w = wide * z; here = s.part(p[:, 0].min() - w, p[:, 1].min() - w, p[:, 0].max() + w, p[:, 1].max() + w); sd = s.next(); x, y = s.x[here], s.y[here]; d, al = stroke(x, y, q); hw = w / 2 * (1 + .02 * noise(al * .5, d * 0, sd)); m = cover(d - hw - .12 * noise(x * 3.5, y * 3.5, sd + 1), 1.2 / s.k); g = np.gradient(d); r = np.clip(d / hw, 0, 1); lit = np.clip((g[1] * -.5 + g[0] * -.8) * s.k, -1, 1) * r; fuzz = noise(x * 2.6, y * 2.6, sd + 2); c = C(color) * (1.08 + .34 * lit - .28 * r ** 3 + .24 * fuzz + .12 * noise(x * 6, y * 6, sd + 3) + .10 * noise(al * .3, d * .2, sd + 4))[..., None]; s.lay(here, m, c, 0, .7); return s

    def catkin(s, x, y, long, w, a=180., color="#C9AF5A", bend=5.):
        """The tassel of the hazel: many small scales, dust of pollen between them."""
        n = max(8, int(long / 1.25)); g = np.random.RandomState(s.next())
        for i in range(n):
            q = i / n; rr = w / 2 * (1 - .62 * q ** 3) * (.70 + .30 * min(1, q * 9)); o = at(x, y, long * q, a + bend * math.sin(q * 3))
            for j in range(3): t = (j + .5 * (i % 2)) / 2.5 * 2 - 1.; e = at(*o, rr * t * .95, a + 90); s.berry(*e, w * .155, w * .20, a + 38 * t, mix(C("#8A5A2A"), C(color), g.uniform(.1, .7)), 0, lift=.28); f = at(*e, w * .19, a); i < n - 3 and s.berry(*f, w * .085, None, 0, "#E9D27A", 0, lift=.12)
        return s

    def cup(s, x, y, w, a=0., color="#9A7444"):
        """The cup of an acorn from the side, open upward."""
        here, u, v, L = s.axis(*at(x, y, w * .62, a + 180), *at(x, y, 0, 0), w * .8); sd = s.next(); t = np.clip(u / L, 0, 1); W = w / 2 * np.sqrt(np.clip(1 - (1 - t) ** 2.4, 0, 1)); m = cover(np.maximum(np.abs(v) - W, np.maximum(-u, u - L)), 1.15 / s.k); gx, gy = w / 9, w / 11; row = np.floor(u / gy); f = np.hypot(((v / gx + row * .5) % 1 - .5), (u / gy) % 1 - .75); c = C(color) * (1.18 - .75 * np.clip(f, 0, 1) - .40 * np.abs(v / w * 2) ** 3 - .20 * v / w + .12 * noise(u, v, sd))[..., None]; s.lay(here, m, c, 0, .6); return s

    def orange(s, x, y, r, n=9, turn=0.):
        """A slice of orange, dried: the rind, the pale ring, the clear chambers."""
        X, Y = s.P(x, y); R = r * s.move[3] + 2; here = s.part(X - R, Y - R, X + R, Y + R); sd = s.next(); dx, dy = s.x[here] - X, s.y[here] - Y; t = np.arctan2(dx, -dy) + math.radians(turn); d = np.hypot(dx, dy) / (1 + .02 * noise(np.cos(t) * 1.5, np.sin(t) * 1.5, sd)) / s.move[3]; q = d / r; m = cover(d - r, 1.15 / s.k); f = (t / 2 / math.pi * n) % 1; off = np.minimum(f, 1 - f) * 2 * math.pi / n * d; cham = cover(np.maximum(1.0 - off, np.maximum(q - .80, .13 - q) * r) + .25 * noise(dx, dy, sd + 1), .8); fib = noise(np.cos(t) * 13, np.sin(t) * 13 + d * .12, sd + 2); c = np.broadcast_to(C("#E9CF92"), d.shape + (3,)) * (1 + .10 * noise(dx, dy, sd + 3))[..., None]; pulp = mix(C("#D8801E"), C("#A34E12"), np.clip(.35 + .5 * noise(dx * .2, dy * .2, sd + 4) + .4 * (q - .4), 0, 1)) * (1 + .22 * fib)[..., None]; c = mix(c, pulp, cham); rind = cover((.90 - q) * r, .9); c = mix(c, C("#C4661A") * (1 + .25 * noise(dx * 3, dy * 3, sd + 5))[..., None], rind); c = c * (1 - .35 * np.exp(-(1 - np.clip(q, 0, 1)) * r / .5))[..., None]; s.lay(here, m, c, 0, .6); return s

    def bell(s, x0, y0, x1, y1, w, color="#A96BA0", inner="#5E2A5A", neck=.30):
        """A flower like a trumpet, from the side: narrow at its stalk, wide and lobed at its mouth."""
        here, u, v, L = s.axis(x0, y0, x1, y1, w * 1.5); sd = s.next(); t = np.clip(u / L, 0, 1); W = w * (neck + (1 - neck) * (.45 * t ** .7 + .55 * t ** 4)); q = v / w; end = 1 - .10 * np.abs(np.sin(q * 4.7)) * 0 - .06 * q * q + .05 * np.cos(q * 9.4); inn = np.minimum(W - np.abs(v), (end - u / L) * L); m = cover(np.maximum(-inn, -u), 1.15 / s.k); r = v / np.maximum(W, .1); lines = np.exp(-(np.sin(r * 8) * 3) ** 2); c = mix(C(color) * .75, C(color), np.clip(t * 1.4, 0, 1)) * (1.10 - .26 * r ** 2 - .12 * r - .22 * lines + .12 * noise(u * .1, v * .1, sd) + .05 * noise(u * 2, v * 1.2, sd + 1))[..., None]; mouth = np.hypot(q / .80, (u / L - 1.0) / .13); c = mix(c, C(inner), .85 * cover((mouth - 1) * w * .4, 1.0)); c = mix(c, c * C("#C08A58"), .8 * np.exp(-np.clip(inn, 0, 99) / .7)); s.lay(here, m, c, .1, .6); return s

    def dial(s, x, y, rx, ry, color="#6F8E4A", old="#C2AE5A", n=9, turn=0., notch=0., age=.3, at_=(0., 0.)):
        """A round leaf that has its stalk in the middle, or one like a kidney with a deep notch: veins run out to all sides and fork."""
        X, Y = s.P(x, y); R = max(rx, ry) * 1.1 + 2; here = s.part(X - R, Y - R, X + R, Y + R); sd = s.next(); dx, dy = s.x[here] - X, s.y[here] - Y; ex, ey = dx - at_[0], dy - at_[1]; tn = math.radians(turn); t0 = np.arctan2(dx / rx, -dy / ry); t = np.arctan2(ex, -ey); t0 = (t0 - tn + math.pi) % (2 * math.pi) - math.pi; d0 = np.hypot(dx / rx, dy / ry); edge = 1 - .030 * np.cos(t0 * n) * (1 if not notch else .4) - .012 * np.cos(t0 * n * 2 + 1) + .015 * noise(np.cos(t0) * 2, np.sin(t0) * 2, sd)
        if notch: edge = edge * (1 - notch * np.exp(-((np.abs(t0) - math.pi) / .30) ** 2)) * (1 + .05 * np.exp(-((np.abs(t0) - 2.55) / .28) ** 2))
        inn = (edge - d0) * min(rx, ry); m = cover(-inn, 1.15 / s.k); d = np.hypot(ex, ey); q = np.clip(d0 / edge, 0, 1); g = (t - tn) / (2 * math.pi) * n + .10 * noise(dx * .07, dy * .07, sd + 1); f = np.abs((g % 1) - .5) * 2 * math.pi / n * d; f2 = np.abs(((g * 2 + .5) % 1) - .5) * math.pi / n * d; main = np.clip(1.2 - f / (.62 - .36 * q), 0, 1); fork = np.clip(1.1 - f2 / .26, 0, 1) * (q > .50) * .75; rung = np.abs(((d + .10 * f * (1 + .3 * np.sin(np.floor(g) * 9)) + .8 * noise(dx * .12, dy * .12, sd + 2)) / 3.4) % 1 - .5) * 3.4; rung = np.clip(1 - rung / .15, 0, 1) * .38; net = np.clip(1 - np.abs(noise(dx * .9, dy * .9, sd + 3)) * 8, 0, 1) * .22; vein = np.maximum(np.maximum(main, fork), np.maximum(rung, net)); c1, c2 = C(color), C(old); big = noise(dx * .05, dy * .05, sd + 4); c = mix(c1, c2, np.clip(age + .55 * big + .30 * q ** 2 - .25 * np.exp(-(f / 1.6) ** 2), 0, 1)) * (1 + .09 * noise(dx * .3, dy * .3, sd + 5) + .07 * noise(dx * 2, dy * 2, sd + 6))[..., None]; pale = float(c1.mean()) < .15; c = mix(c, mix(c1, C("#E0D69A"), .58) if pale else mix(c1 * .42, C(BROWN), .4), vein * .66); c = mix(c, C("#D9CF9C"), .8 * np.exp(-(d / 1.5) ** 2)); dry = np.clip(np.exp(-np.clip(inn, 0, 99) / 2.0) * (.35 + .9 * noise(dx * .1, dy * .1, sd + 7) + .4 * age), 0, .85); c = mix(c, C(BROWN) * 1.1, dry * .8) * (1 - .34 * np.exp(-np.clip(inn, 0, 99) / .3))[..., None]; s.lay(here, m, c, 0, .6); return s

    def pod(s, x0, y0, x1, y1, w, color="#8E9A4C", old="#B08A44", peas=6, bend=0., tail=True):
        """A pea or bean pod, closed: swollen where its seeds lie, with a seam."""
        here, u, v, L = s.axis(x0, y0, x1, y1, w * 1.3, bend); sd = s.next(); t = np.clip(u / L, 0, 1); f = ((t - .10) / .80 * peas) % 1; on = (t > .08) * (t < .92); W = w * np.clip(t * (1 - t) * 4, 0, 1) ** .30 * (1 - .045 * (1 + np.cos(f * 6.283)) * on); m = cover(np.maximum(np.abs(v) - W, np.maximum(-u, u - L)), 1.15 / s.k); q = np.clip(v / np.maximum(W, .2), -1, 1); hump = np.exp(-(((f - .5) / .30) ** 2 + (q / .62) ** 2)) * on; fib = noise(u * .25 - v * .5, v * .9 + u * .22, sd); c = mix(C(color), C(old), np.clip(.25 + .5 * noise(u * .05, v * .08, sd + 1) + .35 * np.abs(q) ** 3, 0, 1)) * (.92 + .34 * hump * (1 - .5 * q) - .30 * np.abs(q) ** 3 - .10 * q + .09 * fib + .05 * noise(u * 2, v * 2, sd + 2))[..., None]; c = mix(c, C("#D8C98C"), .5 * np.exp(-((q + .86) / .05) ** 2)); s.lay(here, m, c, 0, .7)
        if tail: a = math.degrees(math.atan2(x1 - x0, -(y1 - y0))); s.stem([(x1, y1), at(x1, y1, 4, a)], 1.2, "#8A7438", .3); s.stem([(x0, y0), at(x0, y0, 5, a + 180)], 2, "#7C7A3C", .8)
        return s

    def roll(s, x0, y0, x1, y1, w, color="#E6DCC4", end=True, marks=1.):
        """Bark that rolls itself up: light on one side, shade on the other, its layers seen at the end."""
        here, u, v, L = s.axis(x0, y0, x1, y1, w * 1.3); sd = s.next(); q = v / w; bulge = w * .30 * np.sqrt(np.clip(1 - q * q, 0, 1)); m = cover(np.maximum(np.abs(v) - w - .12 * noise(u * .6, v * 0, sd), np.maximum(-u - bulge, u - L - (0 if end else 1) * bulge)), 1.15 / s.k); e = np.arcsin(np.clip(q, -1, 1)) * w; big = fbm(e * .05, u * .04, 3, sd + 1); c = mix(C(color), C("#D8B790"), np.clip(.2 + .5 * big, 0, .7)); a = math.atan2(y1 - y0, x1 - x0) + math.radians(s.move[2]); lx, ly = math.sin(a) * .5 - math.cos(a) * .8, 0; lit = q * lx + .55 * np.sqrt(np.clip(1 - q * q, 0, 1)); c = c * (.52 + .85 * np.clip(lit, 0, 1) + .05 * noise(u * 3, e * .4, sd + 2))[..., None]; row = np.floor(u / 2.3); cell = noise(e * .17 + row * 7.3, row * 1.7, sd + 3); dash = np.clip((cell - .38) * 6, 0, 1) * np.clip(1 - np.abs((u / 2.3) % 1 - .5) * 2.3 / (.20 + .5 * np.clip(cell - .4, 0, 1)), 0, 1); c = mix(c, C("#4A3222"), .8 * marks * dash); s.lay(here, m, c, 0, .8)
        if end:
            z = .30; d = np.hypot((u - L) / (w * z), v / w); m = cover((d - 1) * w * .5, 1.0); t = np.arctan2(v / w, (u - L) / (w * z)); f = np.abs(((d * 4.2 - t / 2 / math.pi) % 1) - .5) * 2; c = C("#D9B98A") * (1.05 - .55 * (f < .32) - .35 * (1 - d))[..., None]; c = c * (1 + .08 * noise(u * 3, v * 3, sd + 4))[..., None]; s.lay(here, m, c, 0, .1)
        return s

    def cane(s, x0, y0, x1, y1, w, color="#7E8A4C", joints=5, teeth="#3A2A1C"):
        """The jointed stem of the horsetail: ribs, and a dark toothed collar at every joint."""
        here, u, v, L = s.axis(x0, y0, x1, y1, w); sd = s.next(); q = np.clip(v / (w / 2), -1.2, 1.2); g = L / joints; f = (u / g) % 1; W = w / 2 * (1 + .06 * np.exp(-((f - .5) * 2 / .92) ** 20) * -1 + .07 * np.exp(-(np.minimum(f, 1 - f) * g / 1.2) ** 2)); m = cover(np.maximum(np.abs(v) - W, np.maximum(-u, u - L)), 1.15 / s.k); rib = np.sin(np.arcsin(np.clip(q, -1, 1)) * 9); c = mix(C(color), C("#B7A45C"), np.clip(.25 + .5 * noise(u * .08, v * .1, sd), 0, 1)) * (1.12 - .42 * np.abs(q) ** 2.4 - .16 * q + .11 * rib + .06 * noise(u * 1.4, v * 3, sd + 1))[..., None]; tip = 2.6 + 1.3 * np.abs(((np.arcsin(np.clip(q, -1, 1)) / math.pi * 7) % 1) - .5) * 2; col_ = (f * g < tip) * (u > 1.5); c = mix(c, C(teeth) * (1.2 - .5 * np.abs(q))[..., None], .88 * col_); s.lay(here, m, c, 0, .7); return s

    def globe(s, x, y, r, color="#7F97C4", dark="#33456E", n=170):
        """The head of a globe thistle: a ball of small stars."""
        s.berry(x, y, r * .90, r * .90, 0, dark, 0, lift=.8); g = np.random.RandomState(s.next()); far = []; near_ = []; tips = []
        for i in range(n):
            q = math.sqrt((i + .5) / n); a = i * 137.508; px, py = at(x, y, r * .97 * math.sin(q * 1.5), a); out_ = q ** 1.6; l = r * .17
            for j in range(6): b = 60 * j + a; e = (px + l * (.75 * math.sin(math.radians(b)) * (1 - .45 * out_) + .85 * out_ * math.sin(math.radians(a))), py - l * (.75 * math.cos(math.radians(b)) * (1 - .45 * out_) + .85 * out_ * math.cos(math.radians(a)))); (near_ if (i + j) % 2 else far).append([(px, py), e])
            tips.append((px, py))
        s.hairs(far, r * .030, mix(C(color), C(dark), .45), .35); s.hairs(near_, r * .032, color, .45)
        for i, (px, py) in enumerate(tips):
            if i % 2 == 0: s.berry(px, py, r * .030, None, 0, "#D8DDEE", 0, lift=.15)
        return s

    def puff(s, x, y, r, n=95):
        """The clock of a dandelion."""
        g = np.random.RandomState(s.next()); s.hairs([[(x, y), at(x, y, r * .80 * math.sqrt((i + .5) / n), i * 137.508)] for i in range(n)], .42, "#B9B79C", .2); back, front_ = [], []
        for i in range(n):
            q = math.sqrt((i + .5) / n); a = i * 137.508; o = at(x, y, r * .80 * q, a)
            for j in range(13): b = 360 / 13 * j + g.uniform(-9, 9); l = r * .215 * g.uniform(.85, 1.1); (back if i % 2 else front_).append([o, (o[0] + l * math.sin(math.radians(b)) * (1 - .3 * q), o[1] - l * math.cos(math.radians(b)) * (1 - .3 * q))])
        s.hairs(back, .62, "#8FA3A0", .3); s.hairs(front_, .50, "#EEF0E6", .35)
        for i in range(0, n, 2): s.berry(*at(x, y, r * .80 * math.sqrt((i + .5) / n), i * 137.508), .55, None, 0, "#FFFFF6", 0, lift=.1)
        s.berry(x, y, r * .13, None, 0, "#8A6A3A", .3)
        for i in range(26): s.berry(*at(x, y, r * .125 * math.sqrt((i + .5) / 26), i * 137.5), .5, .9, i * 137.5, "#4E3820", 0, lift=.1)
        return s

    def fluff(s, x, y, a, long=17.):
        """One seed of the dandelion with its parachute."""
        o = at(x, y, long, a); s.hairs([[(x, y), o]], .5, "#B9B79C"); s.hairs([[o, at(*o, long * .52, a + b)] for b in range(-86, 87, 12)], .55, "#EEF0E6"); s.berry(x, y, .8, 2.2, a, "#6B4A28", 0); return s

    # ---- Bark
    def outline(s, pts, soft=0.):
        o = 3; ox, oy = s.x[0, 0] - .5 / s.k, s.y[0, 0] - .5 / s.k; im = Image.new("L", (s.n * o,) * 2); ImageDraw.Draw(im).polygon([((u - ox) * s.k * o, (v - oy) * s.k * o) for u, v in (s.P(*p) for p in pts)], fill=255); m = np.asarray(im.resize((s.n, s.n), Image.BOX), F) / 255
        return np.clip((blur(m, soft * s.k) - .5) * soft * s.k * 2.2 + .5, 0, 1) if soft else m

    def torn(s, pts, amp=.55, seed=0):
        """A line of points made uneven, as bark tears."""
        g = np.random.RandomState(s.seed + seed); out = []; pts = [q for i, q in enumerate(pts) if math.dist(q, pts[i - 1]) > .2]; n = len(pts)
        for i in range(n):
            a, b = np.array(pts[i], float), np.array(pts[(i + 1) % n], float); l = np.hypot(*(b - a)); m = max(2, int(l / 1.3)); nx, ny = -(b - a)[1] / l, (b - a)[0] / l; o = np.convolve(g.normal(0, 1, m + 4), [.25, .5, .25], "same")[2:-2] * amp
            out += [tuple(a + (b - a) * j / m + np.array((nx, ny)) * (o[j] if j else 0)) for j in range(m)]
        return out

    def bark(s, pts, a=0., color="#E6DCC4", amp=.5, marks=1., curl=0., lift=.7, rough=True):
        """Birch bark: pale sheets that peel, dark dashes across."""
        m = s.outline(s.torn(pts, amp) if rough else pts); q = math.radians(a + s.move[2]); x, y = s.x * math.cos(q) + s.y * math.sin(q), -s.x * math.sin(q) + s.y * math.cos(q); sd = s.next(); big = fbm(x * .035, y * .10, 3, sd); peel = noise(x * .06, y * .22, sd + 1); c = mix(C(color), C("#D8B790"), np.clip(.18 + .55 * big, 0, .75)) * (1 + .05 * noise(x * .4, y * 3.0, sd + 2) + .035 * noise(x * 3, y * 4, sd + 3))[..., None]; e = np.clip(peel * 7, -1, 1); c = c * (1 + .05 * e - .10 * np.exp(-(peel * 26) ** 2))[..., None]; row = np.floor(y / 2.3); cell = noise(x * .17 + row * 7.3, row * 1.7, sd + 4); dash = np.clip((cell - .40) * 6, 0, 1) * np.clip(1 - np.abs((y / 2.3) % 1 - .5) * 2.3 / (.20 + .5 * np.clip(cell - .4, 0, 1)), 0, 1); c = mix(c, C("#4A3222"), .85 * marks * dash); r = blur(m, .9 * s.k); inn = np.clip(1 - (r - .5) * 2, 0, 1); c = mix(c, C("#9A6A3C"), .55 * inn); c = c * (1 - .20 * inn)[..., None]
        s.lay(np.s_[:, :], m, c, 0, lift); return s

    def plait(s, pts, step=9., a=45., colors=("#B88C52", "#8E6236"), soft=1.2, lift=.7):
        """Strips of bark, one over, one under."""
        m = s.outline(pts, soft); q = math.radians(a); x, y = s.x * math.cos(q) + s.y * math.sin(q), -s.x * math.sin(q) + s.y * math.cos(q); i, j = np.floor(x / step), np.floor(y / step); u, v = x / step - i - .5, y / step - j - .5; over_ = (i + j) % 2 == 0; across, along_ = np.where(over_, v, u), np.where(over_, u, v); sd = s.next(); col = np.where(over_[..., None], C(colors[0]), C(colors[1])); g1 = np.where(over_, noise(x * .18, y * 2.4, sd), noise(y * .18, x * 2.4, sd + 1)); tone = np.where(over_, noise(j * 3.3, j * 0 + 1, sd + 2), noise(i * 3.3, i * 0 + 5, sd + 3)); c = col * (1.12 + .15 * g1 + .20 * tone - 1.9 * along_ ** 2 - .10 * np.sign(across))[..., None]; c = c * (1 - .75 * np.clip((np.abs(across) - .44) / .06, 0, 1))[..., None]; r = blur(m, .8 * s.k); c = c * (1 - .45 * np.clip(1 - (r - .5) * 2, 0, 1))[..., None]; s.lay(np.s_[:, :], m, c, 0, lift); return s

    def strip(s, x, y, a=0., long=16., w=4.4):
        """A narrow strip of paper that holds a stem."""
        b, e = at(x, y, long / 2, a - 90), at(x, y, long / 2, a + 90); here, u, v, L = s.axis(*b, *e, w); sd = s.next(); z = .5 * np.abs(((v / 1.3) % 1) - .5); m = cover(np.maximum(np.abs(v) - w / 2 - .08 * noise(u * .6, v, sd), np.maximum(z - u, u - L + z)), 1.15 / s.k); c = C("#E9DFC4") * (1 + .05 * noise(u * .8, v * 2.5, sd + 1) - .05 * v / w - .10 * np.exp(-((u - L / 2) / 2.4) ** 2) * (np.abs(v) < w))[..., None]; s.lay(here, m, c, 0, .4); return s

    def tie(s, x, y, w, color="#BFA45A", n=3, bow=0.):
        """Grass wound around, with a bow if one is wanted."""
        if bow:
            for m in (-1, 1): s.stem(curve((x, y), (x + m * bow * .7, y - bow * .55), (x + m * bow * 1.05, y - bow * .05), (x + m * bow * .5, y + bow * .16), (x, y)), 1.5, color); s.stem(curve((x, y), (x + m * bow * .35, y + bow * .5), (x + m * bow * .62, y + bow * 1.0)), 1.3, color, .5)
        for i in range(n): s.stem([(x - w / 2, y + (i - (n - 1) / 2) * 1.5 + .4), (x + w / 2, y + (i - (n - 1) / 2) * 1.5 - .4)], 1.5, color, 1)
        return s

    def picture(s, px, fill=.945):
        """What lies on the page, moved to the middle and fitted to the frame, on a clear ground."""
        c = np.clip(s.a, 0, 1) ** (1 / 2.2); im = Image.fromarray((np.dstack([c, s.m]) * 255 + .5).astype(np.uint8), "RGBA"); l, t, r, b = Image.fromarray((s.m > .3).astype(np.uint8) * 255).getbbox(); side = max(max(r - l, b - t) / fill, 100 * s.k); x, y = (l + r) / 2, (t + b) / 2
        return im.convert("RGBa").transform((px * 2, px * 2), Image.AFFINE, (side / px / 2, 0, x - side / 2, 0, side / px / 2, y - side / 2), Image.BICUBIC).resize((px, px), Image.BOX).convert("RGBA") if px > 200 else im.convert("RGBa").transform((px * 4, px * 4), Image.AFFINE, (side / px / 4, 0, x - side / 2, 0, side / px / 4, y - side / 2), Image.BICUBIC).resize((px, px), Image.LANCZOS).convert("RGBA")
