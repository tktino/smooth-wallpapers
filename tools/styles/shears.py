"""Things clipped from living hedge: many small leaves, each with its own light, over a deep shade; and what stands with them: trunks, twigs, clay pots, wooden tubs, and flowers of several kinds set into the form.
Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
from functools import lru_cache
from whittle import *
from whittle import uneven, away, big, smooth

BOX, YEW, OLIVE, COPPER, PRIVET = "#5C8246", "#2F6455", "#97A79B", "#6E3543", "#9FA662"
PINK, RED, WHITE, BLUE, LAVENDER, ORANGE, SUN, CLAY, BARK = "#F27FA6", "#DE2F3C", "#FFFBF2", "#5E97EE", "#9468DC", "#F5862A", "#FBCB34", "#B9694A", "#7E5C3A"
LEAF = {BOX: (2.3, .62), YEW: (2.3, .40), OLIVE: (3.5, .27), COPPER: (2.7, .62), PRIVET: (2.5, .52)}      # length and slimness
TURNS, LARGE = 20, 3


@lru_cache(None)
def leaves(size, slim):
    """One leaf in all directions and three sizes: how much it covers, its light and the shadow below it."""
    out = []
    for k in range(LARGE):
        z = size * K * (.80 + .2 * k); n = int(z / 2 + 4)
        for a in range(TURNS):
            t = 2 * math.pi * a / TURNS; y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(F); u, v = (x * math.cos(t) + y * math.sin(t)) / (z / 2), (-x * math.sin(t) + y * math.cos(t)) / (z / 2); w = slim * np.clip(1 - u * u, 0, 1) ** .9 * (1 - .34 * u); e = (w - np.abs(v)) * z / 2; m = np.clip(e + .5, 0, 1) * (np.abs(u) < 1)
            side = math.copysign(1, L[0] * -math.sin(t) + L[1] * math.cos(t)); lit = .10 * np.tanh(v * 7 * side) + .07 * np.exp(-(v / .07) ** 2) - .07 * np.clip(1 - e / 1.8, 0, 1)
            sh = np.roll(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), F) / 255, (2, 2), (0, 1)); out.append((m[..., None], lit[..., None], (1 - .42 * sh)[..., None], n))
    return out


@lru_cache(None)
def flower(kind, r, color, way):
    """One flower seen from above: its colors and how much it covers."""
    z = r * K; n = int(z * 1.12 + 3); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(F); x, y = x / z, y / z; q = np.hypot(x, y); t = np.arctan2(y, x) + way * 1.37; c = rgb(color); one = np.ones(q.shape + (1,), F); light = np.clip(.62 - .42 * x - .5 * y, 0, 1.2)
    if kind == "rose":                                    # petals that lie over each other, from the outside in; the heart is dark, the rims are light
        a = np.zeros_like(q); C = np.zeros(q.shape + (3,), F); deep, rim = c ** 2.6 * .42, c * .42 + .58 * c ** .35
        for ring, (m, far, big_, up) in enumerate(((6, .52, .47, 1.), (5, .37, .42, .96), (4, .23, .35, .88), (3, .11, .25, .74))):
            for k in range(m):
                w = 2 * np.pi * (k + .5 * ring) / m + way * 1.3 + .25 * (dice(k, ring, way) - .5); z_ = big_ * (.94 + .14 * dice(k, ring, way + 9)); X, Y = x - far * math.cos(w), y - far * math.sin(w); u, v = X * math.cos(w) + Y * math.sin(w), -X * math.sin(w) + Y * math.cos(w); d = np.hypot(u * 1.12, v * .92) / z_
                e = np.clip((1 - d) * z_ * z + .5, 0, 1); sh = np.clip(1.22 - np.hypot((u + .05) * 1.0, v * .9) / z_, 0, .3) / .3; C *= (1 - .34 * sh * (1 - e))[..., None]; f = np.clip(.5 + .5 * u / z_, 0, 1) ** 1.2; f = np.clip(f * up * (.72 + .46 * light) + .22 * step(.80, .97, d) * step(-.2, .5, u / z_), 0, 1); C = C * (1 - e[..., None]) + (deep + (rim - deep) * f[..., None]) * e[..., None]; a = np.maximum(a, e)
        k = step(.13, .03, q)[..., None]; C = C * (1 - .7 * k) + deep * .5 * .7 * k
    elif kind == "daisy":                                 # each leans another way, no two petals are quite alike
        lean = way * 1.1; s_, o_ = math.sin(lean), math.cos(lean); U, V = x * o_ + y * s_, (-x * s_ + y * o_) / (.74 + .05 * (way % 5)); q2, t2 = np.hypot(U, V), np.arctan2(V, U) + way; k = np.floor(t2 * 12 / 2 / np.pi); p = np.abs(np.mod(t2 * 12 / 2 / np.pi, 1) - .5) * 2; far = .98 - .16 * dice(np.mod(k, 12), way, 3)
        a = np.clip((far - .22 * p ** 3 - q2) * z + .5, 0, 1) * np.clip(1.25 - np.clip(p - .72, 0, 1) * 4 * step(.3, .6, q2), 0, 1); C = c * one * (.74 + .22 * light - .20 * p ** 4 - .14 * step(.62, .28, q2) + .08 * (dice(np.mod(k, 12), way, 4) - .5))[..., None]; hx, hy = x + .05 * s_, y - .05 * o_; h = np.hypot(hx, hy); k = np.clip((.30 - h) * z + .5, 0, 1)[..., None]; C = C * (1 - .3 * step(.42, .28, h)[..., None]) * (1 - k) + rgb("#F2B21E") * (.62 + .5 * light)[..., None] * k
    elif kind == "four":                                  # small ones with four petals
        s_, o_ = math.sin(way), math.cos(way); U, V = x * o_ + y * s_, (-x * s_ + y * o_) / (.80 + .06 * (way % 4)); q2 = np.hypot(U, V); p = np.abs(np.cos(2 * np.arctan2(V, U))); a = np.clip((.40 + .56 * p ** .55 - q2) * z + .5, 0, 1); C = c * one * (.60 + .34 * light + .12 * step(.4, .9, q2) - .22 * (1 - p) ** 2)[..., None]; k = np.clip((.15 - q2) * z + .5, 0, 1)[..., None]; C = C * (1 - k) + (.6 * rgb(SUN) + .4) * k
    else:                                                 # berry
        a = np.clip((.94 - q) * z + .5, 0, 1); C = c * one * (.42 + .72 * light)[..., None] + (step(.30, .10, np.hypot(x + .34, y + .38)) * .85)[..., None]
    return a[..., None], C, n


class Hedge(Soap):
    def put(s, x, y, m, c, n, sh=None):
        x, y = int(x * K), int(y * K); a, b, d, e = max(y - n, 0), min(y + n + 1, N), max(x - n, 0), min(x + n + 1, N)
        if a >= b or d >= e: return
        q = (slice(a, b), slice(d, e)); k = (slice(a - y + n, b - y + n), slice(d - x + n, e - x + n)); m = m[k]; C = s.C[q]
        if sh is not None: C = C * sh[k]
        s.C[q] = C * (1 - m) + (c[k] if c.ndim == 3 else c) * m; s.A[q] = np.maximum(s.A[q], m[..., 0])

    def bush(s, pts, color, high=1., deep=20., plane=0, holes=(), cuts=(), bloom=None, rough=.22, twigs=0, shade=.62, leaf=None, grow=1., fall=.30, lift=0.):
        """A clipped form. The light lies on the form first, the leaves follow it. plane: a flat face with clipped edges that are so wide, in place of something round; cuts: (line, width) clipped into it as a groove;
        bloom: (kind, color, size, how much of it is covered); twigs: how many stick out; grow: larger or smaller leaves; lift: more light on flowers in the shade; fall: how much darker it gets toward the ground."""
        s.count += 1; no = s.count; size, slim = LEAF.get(color, (2.4, .55)); size = (leaf or size) * grow; p = uneven(pts, rough, no); sl, a = s.cut(p, 2); m = s.mask(p, sl, a)
        for h in holes: m = m * (1 - s.mask(h, sl, a))
        if s.A.any() and shade: s.under(m, sl, 1.6, 1.8, shade)
        H, W = m.shape; hq, wq = -(-H // Q), -(-W // Q); gy, gx = np.mgrid[0:hq, 0:wq].astype(F); gx, gy = (gx + .5) * W / wq / K + a[0] / K, (gy + .5) * H / hq / K + a[1] / K; px, py = wq * K / W, hq * K / H
        ins = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((wq, hq), Image.BOX), F) / 255; d = away(p, gx, gy)
        for h in holes: d = np.minimum(d, away(h, gx, gy))
        d = np.where(ins > .5, d, -d); R = min(plane or deep, max(d.max(), 1)); t = np.clip(d / R, 0, 1); body = smooth(R * high * (1.05 * t if plane else .74 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))), 4 if plane else 6); dy, dx = np.gradient(body); dy, dx = dy * py, dx * px; k = np.sqrt(dx * dx + dy * dy + .8); f = (-dx * L[0] * 1.02 - dy * L[1] * 1.12 + .80 * L[2]) / k
        f = np.clip(f * .98 + .10, 0, 1.05) * (1 + fall * (.45 - (gy - gy.min()) / max(np.ptp(gy), 1))) + .07 * cloudy(gx, gy, 9, no); g = np.zeros_like(f)
        for line, w in cuts: g = np.maximum(g, step(w * .62, w * .30, away_line(line, gx, gy)))
        f = np.clip(f * (1 - .7 * g), 0, 1.1); c = rgb(color); cool, warm = c * np.array([.24, .34, .50], F), np.clip(c * np.array([1.24, 1.22, 1.16], F) + np.array([.10, .10, .07], F), 0, 1)
        if color in (COPPER, YEW): cool, c, warm = cool * (1.5 if color == YEW else 1.15), c * 1.10, np.clip(warm * 1.13, 0, 1)      # dark leaves need more light where it falls
        def tone(l): l = np.clip(l, 0, 1)[..., None]; q = np.where(l < .55, cool + (c - cool) * l / .55, c + (warm - c) * (l - .55) / .45); return q
        base = m * step(size * .16, size * .60, big(d, m.shape)); F2 = big(f, m.shape); s.C[sl] = s.C[sl] * (1 - base[..., None]) + tone(F2) * .30 * base[..., None] * np.array([.8, .95, 1.], F); s.A[sl] = np.maximum(s.A[sl], base); kinds = leaves(round(size, 2), slim); along = np.arctan2(dx, -dy)
        def paint(gap, seed, up, spread, least=-9., share=1., aligned=0., glint=0.):
            n1, n2 = int(np.ptp(gx) / gap) + 2, int(np.ptp(gy) / gap) + 2; i, j = np.meshgrid(np.arange(n1), np.arange(n2)); i, j = i.ravel(), j.ravel(); order = np.argsort(dice(i, j, seed + 5)); i, j = i[order], j[order]
            x, y = gx.min() + (i + dice(i, j, seed)) * gap, gy.min() + (j + dice(i, j, seed + 1)) * gap; kx, ky = np.clip(((x - gx.min()) * px).astype(int), 0, wq - 1), np.clip(((y - gy.min()) * py).astype(int), 0, hq - 1); D, f0, g0 = d[ky, kx], f[ky, kx], g[ky, kx]; r0, r1, r2, r3 = (dice(i, j, seed + k) for k in (2, 3, 4, 6)); steep = np.clip(np.hypot(dx, dy)[ky, kx] * 1.6, 0, 1)
            way = np.where(r3 < aligned * steep, along[ky, kx] + (r0 - .5) * 1.1, r0 * 2 * np.pi); col = tone(f0 + up + spread * (r1 - .5)) * (1 + .13 * np.stack([r2 - .5, .3 * (r0 - .5), .5 - r2], -1)); sky = (dice(i, j, seed + 7) < glint) & (f0 > .45); col = np.where(sky[:, None], col * .55 + .45 * np.array([.74, .86, .96], F) * np.clip(f0, 0, 1)[:, None], col)
            for q in np.nonzero((D > size * .20) & (f0 > least) & (r2 < share * (1 - .85 * g0)))[0]: m_, v, sh, n = kinds[int(way[q] / 2 / np.pi * TURNS) % TURNS + TURNS * int(r1[q] * LARGE)]; s.put(x[q], y[q], m_, np.clip(col[q] * (1 + 1.3 * v), 0, 1), n, sh)
        paint(size * .56, no * 17, -.22, .16); paint(size * .60, no * 17 + 8, -.03, .20, share=.86, aligned=.5); paint(size * .80, no * 17 + 16, .13, .20, .34, .62, .8, .10)
        for k in range(twigs):                            # a few grew since the last clipping
            up = p[p[:, 1] < np.percentile(p[:, 1], 35)]; e = up[int(dice(k, no, 41) * len(up))]; o = e - p.mean(0); o = o / max(np.hypot(*o), 1e-6); o = turned([o], (dice(k, no, 42) - .5) * 50, (0, 0))[0]; s.stem([e - o * 1.5, e + o * 4.4], .7)
            for z in range(5): m_, v, sh, n = kinds[int((np.arctan2(o[1], o[0]) + (-1) ** z * .8 * (z < 4)) / 2 / np.pi * TURNS) % TURNS + TURNS * 2]; w = e + o * (.8 + 1.05 * z) + np.array([-o[1], o[0]]) * (-1) ** z * .9 * (z < 4); s.put(w[0], w[1], m_, np.clip(warm * .95 * (1 + 1.3 * v), 0, 1), n, sh)
        if bloom:
            kind, col, r, much = bloom; gap = r * 1.72 / math.sqrt(max(much, 1)); q = []; n1, n2 = int(np.ptp(gx) / gap) + 2, int(np.ptp(gy) / gap / .88) + 2
            for j in range(n2):
                for i in range(n1):
                    x, y = gx.min() + (i + .5 * (j % 2) + .55 * (dice(i, j, no + 50) - .5)) * gap, gy.min() + (j + .55 * (dice(i, j, no + 51) - .5)) * gap * .88; kx, ky = int(np.clip((x - gx.min()) * px, 0, wq - 1)), int(np.clip((y - gy.min()) * py, 0, hq - 1))
                    if d[ky, kx] > r * .5 and g[ky, kx] < .4 and cloudy(np.array(x), np.array(y), r * 2.3, no + 3) * .75 + .5 < much * 1.0 + .12 * (dice(i, j, no + 54) - .5): q.append((dice(i, j, no + 52), x, y, f[ky, kx], int(dice(i, j, no + 53) * 9)))
            for _, x, y, l, w in sorted(q): s.bloom(x, y, r * (.84 + .28 * (w % 4) / 3), kind, col, w, .58 + lift + (.50 - lift) * min(max(l, 0), 1))
        return s

    def bloom(s, x, y, r, kind="rose", color=RED, way=0, light=1.):
        """One flower set in the leaves."""
        a, C, n = flower(kind, round(r, 1), color, way); sh = np.asarray(Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), F) / 255; s.put(x, y, a, np.clip(C * light, 0, 1), n, (1 - .55 * np.roll(sh, (3, 3), (0, 1)))[..., None]); return s

    def ring(s, x, y, r, n, size, kind, color, ry=None): [s.bloom(x + r * math.cos(2 * math.pi * k / n - math.pi / 2), y + (ry or r) * math.sin(2 * math.pi * k / n - math.pi / 2), size, kind, color, k) for k in range(n)]; return s

    def vine(s, pts, w, color, **k):
        """A thin hedge along a line, narrower at both ends."""
        p = even(pts, 1.); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1) * (w / 2 * np.sin(np.linspace(.35, np.pi - .35, len(p))) ** .6)[:, None]; return s.bush(np.concatenate([p + o, (p - o)[::-1]]), color, deep=w / 2, **k)

    # -- what they stand in
    def stem(s, pts, w=4.5, color=BARK):
        """A trunk or a twig."""
        p = even(pts, 1.); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1); q = w / 2 * (1 + .12 * np.sin(np.arange(len(p)) * .45)); return s.bar(np.concatenate([p + o * q[:, None], (p - o * q[:, None])[::-1]]), color, wood=True, deep=w / 2, ang=math.degrees(math.atan2(*(p[-1] - p[0])[::-1])))

    def round_(s, pts, color, k0=.36, stripes=0, bands=()):
        """Something turned: light from the left around it."""
        p = path(pts); sl, a = s.cut(p, 1); m = s.mask(p, sl, a); s.under(m, sl, 1, 1.3, .5) if s.A.any() else None; yy, xx = np.mgrid[sl[0], sl[1]].astype(F) / K; x0, x1 = p[:, 0].min(), p[:, 0].max(); u = np.clip((xx - x0) / (x1 - x0) * 2 - 1, -1, 1); f = np.clip(.80 - .55 * (u + .42) ** 2 * np.where(u > -.42, .95, 1.7), .12, 1); c = rgb(color); C = c ** 1.7 * .55 + (c * 1.12 - c ** 1.7 * .55) * f[..., None]; C = C * (1 + .16 * cloudy(xx, yy, 5, 3) + .14 * cloudy(xx, yy, .7, 4))[..., None] + (.16 * np.exp(-((u + .45) / .13) ** 2))[..., None]
        if stripes: ang = np.arcsin(u) / math.pi * stripes; e = np.abs(np.mod(ang, 1) - .5) * 2; C = C * (1 - .55 * step(.86, 1, e) + .10 * (dice(np.floor(ang), 0, 9) - .5) * 2)[..., None]
        for y, w, col in bands: b = step(w / 2, w / 2 - .4, np.abs(yy - y - 1.6 * (1 - u * u)))[..., None]; C = C * (1 - b) + b * rgb(col) * (.45 + .8 * f)[..., None]
        s.C[sl] = s.C[sl] * (1 - m[..., None]) + C * m[..., None]; s.A[sl] = np.maximum(s.A[sl], m); return s

    def pot(s, x, y0, y1, w, color=CLAY): d = w * .74; s.round_(joined([(x - w / 2 + 1, y0 + 4), (x + w / 2 - 1, y0 + 4)], [(x + d / 2, y1 - 1)], arc(x, y1 - 1, d / 2, 0, 180, 2)), color); return s.round_(joined(arc(x, y0 + 5, w / 2 + 1.5, 0, 180, 1.8), arc(x, y0, w / 2 + 1.5, 180, 360, 1.8)), color)
    def stone(s, x, y0, y1, w, color="#DDCBA4"):
        """A foot of old stone, turned."""
        z = (y1 - y0) / 4; d = w * .62; f = lambda y, r, h: s.round_(joined(arc(x, y + h, r, 0, 180, 1.6), arc(x, y, r, 180, 360, 1.6)), color); f(y1 - z - .5, w / 2, z * .6); s.round_([(x - d / 2, y0 + z), (x + d / 2, y0 + z), (x + d / 2 + 1.5, y1 - z), (x - d / 2 - 1.5, y1 - z)], color); return f(y0 + 1, w / 2 - 1, z * .6)
    def lawn(s, x0, x1, y=106, h=11): m = (x0 + x1) / 2; return s.bush(f"M{x0} {y}C{x0 + 2} {y - h * .8} {m - (m - x0) * .5} {y - h} {m} {y - h}C{m + (x1 - m) * .5} {y - h} {x1 - 2} {y - h * .8} {x1} {y}Z", BOX, deep=h * .7, grow=.85)
    def tub(s, x0, x1, y0, y1): return s.round_(joined([(x0, y0), (x1, y0)], [(x1 - 3, y1 - 1)], arc((x0 + x1) / 2, y1 - 1, (x1 - x0) / 2 - 3, 0, 180, 1.8)), "#B98350", stripes=11, bands=((y0 + (y1 - y0) * .24, 2, "#6E7684"), (y0 + (y1 - y0) * .74, 2, "#6E7684")))
    def trough(s, x0, x1, y0, y1): s.bar(box(x0 + 2, y0 + 1, x1 - 2, y1), CLAY, wood=True, deep=5, ang=0); return s.bar(box(x0, y0, x1, y0 + 5), CLAY, wood=True, deep=3, ang=0)


def away_line(p, xx, yy):
    """How far each spot is from an open line."""
    a = path(p); best = np.full(xx.shape, 1e9, F)
    for (ax, ay), (bx, by) in zip(a[:-1], a[1:]):
        dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy
        if q < 1e-9: continue
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / q, 0, 1); best = np.minimum(best, (xx - ax - t * dx) ** 2 + (yy - ay - t * dy) ** 2)
    return np.sqrt(best)
