"""Things clipped from living hedge: many small leaves, each with its own light, over a deep shade; and what stands with them: trunks, twigs, clay pots, wooden tubs, and flowers of several kinds set into the form.
Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
from functools import lru_cache
from whittle import *
from whittle import uneven, away, big, smooth

BOX, YEW, OLIVE, COPPER, GOLD, LIME, PLUM = "#5FB03C", "#36945C", "#AECDBB", "#C0563A", "#F0C63A", "#A6D644", "#A0446E"
PINK, RED, WHITE, BLUE, LAVENDER, ORANGE, SUN, CLAY, BARK = "#F27FA6", "#DE2F3C", "#FFFBF2", "#6FA4EE", "#9A78DC", "#F58A2C", "#FBCB34", "#CC6E48", "#8A6038"
TURNS, LARGE = 20, 3


@lru_cache(None)
def leaves(size, slim):
    """One leaf in all directions and three sizes: how much it covers, its light and the shadow below it."""
    out = []
    for k in range(LARGE):
        z = size * K * (.80 + .2 * k); n = int(z / 2 + 4)
        for a in range(TURNS):
            t = 2 * math.pi * a / TURNS; y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(F); u, v = (x * math.cos(t) + y * math.sin(t)) / (z / 2), (-x * math.sin(t) + y * math.cos(t)) / (z / 2); w = slim * np.clip(1 - u * u, 0, 1) ** .9 * (1 - .34 * u); e = (w - np.abs(v)) * z / 2; m = np.clip(e + .5, 0, 1) * (np.abs(u) < 1)
            side = math.copysign(1, L[0] * -math.sin(t) + L[1] * math.cos(t)); lit = .17 * np.tanh(v * 9 * side) + .16 * np.exp(-(v / .05) ** 2) - .15 * np.clip(1 - e / 2.2, 0, 1) - .10 * u
            sh = np.roll(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), F) / 255, (2, 2), (0, 1)); out.append((m[..., None], lit[..., None], (1 - .50 * sh)[..., None], n))
    return out


@lru_cache(None)
def flower(kind, r, color, way):
    """One flower seen from above: its colors and how much it covers."""
    z = r * K; n = int(z * 1.12 + 3); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(F); x, y = x / z, y / z; q = np.hypot(x, y); t = np.arctan2(y, x) + way * 1.37; c = rgb(color); one = np.ones(q.shape + (1,), F); light = np.clip(.62 - .42 * x - .5 * y, 0, 1.2)
    if kind == "rose":
        edge = .93 + .07 * np.cos(5 * t); turn = np.mod(q * 3.3 - t / 2 / np.pi * 1. + .16 * np.sin(3 * t), 1); v = .16 + 1.0 * turn ** .7 * step(1, .90, turn) - .22 * step(.4, 0, q); a = np.clip((edge - q) * z + .5, 0, 1); C = (c ** 2.4 * .50) * (1 - v[..., None]) + (c * .60 + .40 * c ** .40) * v[..., None]; C = C * (.74 + .42 * light)[..., None]
    elif kind == "daisy":
        p = np.abs(np.mod(t * 11 / 2 / np.pi, 1) - .5) * 2; a = np.clip((.98 - .20 * p ** 3 - q) * z + .5, 0, 1) * np.clip(1.25 - np.clip(p - .74, 0, 1) * 4 * step(.3, .6, q), 0, 1); C = c * one * (.78 + .24 * light - .22 * p ** 4)[..., None]; k = np.clip((.31 - q) * z + .5, 0, 1)[..., None]; C = C * (1 - k) + rgb(SUN) * (.70 + .45 * light)[..., None] * k
    elif kind == "four":                                  # small ones with four petals, as in a ball of hydrangea
        p = np.abs(np.cos(2 * t)); a = np.clip((.52 + .46 * p ** .6 - q) * z + .5, 0, 1); C = c * one * (.72 + .36 * light - .16 * (1 - p) ** 2)[..., None]; k = np.clip((.15 - q) * z + .5, 0, 1)[..., None]; C = C * (1 - k) + (.6 * rgb(SUN) + .4) * k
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

    def bush(s, pts, color, high=1., deep=20., leaf=3.7, slim=.60, holes=(), cuts=(), bloom=None, rough=.35, twigs=2, thick=1., shade=.62, lumps=.16):
        """A clipped form. cuts: (line, width) clipped into it as a groove; bloom: (kind, color, size, how much of it is covered) for flowers; twigs: how many stick out."""
        s.count += 1; no = s.count; p = uneven(pts, rough, no); sl, a = s.cut(p, 2); m = s.mask(p, sl, a)
        for h in holes: m = m * (1 - s.mask(h, sl, a))
        if s.A.any() and shade: s.under(m, sl, 1.5, 1.7, shade)
        H, W = m.shape; hq, wq = -(-H // Q), -(-W // Q); gy, gx = np.mgrid[0:hq, 0:wq].astype(F); gx, gy = (gx + .5) * W / wq / K + a[0] / K, (gy + .5) * H / hq / K + a[1] / K
        ins = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((wq, hq), Image.BOX), F) / 255; d = away(p, gx, gy)
        for h in holes: d = np.minimum(d, away(h, gx, gy))
        d = np.where(ins > .5, d, -d); R = min(deep, max(d.max(), 1)); t = np.clip(d / R, 0, 1); body = smooth(R * .66 * high * (1 - (1 - t) ** 2.3), 3); dy, dx = np.gradient(body); dy, dx = dy / (H / hq / K), dx / (W / wq / K); f = (-dx * LN[0] - dy * LN[1] + .85 * LN[2]) / np.sqrt(dx * dx + dy * dy + .72)
        f = np.clip((f + .06) / 1.0, 0, 1) + lumps * 1.4 * cloudy(gx, gy, 8, no) + lumps * .8 * cloudy(gx, gy, 4, no + 1) - .30 * np.exp(-np.clip(d, 0, 99) / 1.6) * step(-.2, .6, (gx - gx.mean()) / max(np.ptp(gx), 1) + (gy - gy.mean()) / max(np.ptp(gy), 1)); g = np.zeros_like(f)
        for line, w in cuts: g = np.maximum(g, step(w * .62, w * .30, away_line(line, gx, gy)))
        f = f * (1 - .72 * g); c = rgb(color); dark, lit = c ** 1.9 * .34, np.clip(c ** .62 * .90 + .16 * np.array([.95, 1., .55], F), 0, 1); base = m * step(-.1, .9, big(d, m.shape)); s.C[sl] = s.C[sl] * (1 - base[..., None]) + dark * .8 * base[..., None]; s.A[sl] = np.maximum(s.A[sl], base)
        kinds = leaves(leaf, slim)
        def paint(gap, seed, up, least=-9., share=1.):
            n1, n2 = int(np.ptp(gx) / gap) + 2, int(np.ptp(gy) / gap) + 2; i, j = np.meshgrid(np.arange(n1), np.arange(n2)); i, j = i.ravel(), j.ravel(); order = np.argsort(dice(i, j, seed + 5)); i, j = i[order], j[order]
            x, y = gx.min() + (i + dice(i, j, seed)) * gap, gy.min() + (j + dice(i, j, seed + 1)) * gap; kx, ky = np.clip(((x - gx.min()) / (W / wq / K)).astype(int), 0, wq - 1), np.clip(((y - gy.min()) / (H / hq / K)).astype(int), 0, hq - 1); D, f0, g0 = d[ky, kx], f[ky, kx], g[ky, kx]; r0, r1, r2 = dice(i, j, seed + 2), dice(i, j, seed + 3), dice(i, j, seed + 4)
            for q in np.nonzero((D > .25 * leaf * .6) & (f0 > least) & (r2 < share * (1 - .75 * g0)))[0]:
                l = f0[q] + up + .26 * (r1[q] - .5); col = dark + (c - dark) * min(max(l, 0) / .58, 1) if l < .58 else c + (lit - c) * min((l - .58) / .52, 1); col = col * (1 + .10 * np.array([r0[q] - .5, .4 * (r2[q] - .5), -(r0[q] - .5)], F)); m_, v, sh, n = kinds[int(r0[q] * TURNS) % TURNS + TURNS * int(r1[q] * LARGE)]; s.put(x[q], y[q], m_, np.clip(col * (1 + 1.5 * v), 0, 1), n, sh)
        paint(leaf * .50 / thick, no * 17, -.20); paint(leaf * .52 / thick, no * 17 + 6, .06); paint(leaf * .62 / thick, no * 17 + 12, .22, .40, .8)
        for k in range(twigs):                            # a few grew since the last clipping
            up = p[p[:, 1] < np.percentile(p[:, 1], 45)]; e = up[int(dice(k, no, 41) * len(up))]; o = e - p.mean(0); o = o / max(np.hypot(*o), 1e-6); o = turned([o], (dice(k, no, 42) - .5) * 70, (0, 0))[0]
            for z in range(3): m_, v, sh, n = kinds[int(np.degrees(np.arctan2(o[1], o[0]) + (z - 1) * .7) / 360 * TURNS) % TURNS + TURNS * 2]; w = e + o * (.5 + .9 * z); s.put(w[0], w[1], m_, np.clip((c + (lit - c) * .5) * (1 + 1.5 * v), 0, 1), n, sh)
        if bloom:
            kind, col, r, much = bloom; gap = r * 1.62 / math.sqrt(max(much, .05)); q = []; n1, n2 = int(np.ptp(gx) / gap) + 2, int(np.ptp(gy) / gap) + 2
            for j in range(n2):
                for i in range(n1):
                    x, y = gx.min() + (i + .5 * (j % 2) + .5 * (dice(i, j, no + 50) - .5)) * gap, gy.min() + (j + .5 * (dice(i, j, no + 51) - .5)) * gap * .9; kx, ky = int(np.clip((x - gx.min()) / (W / wq / K), 0, wq - 1)), int(np.clip((y - gy.min()) / (H / hq / K), 0, hq - 1))
                    if d[ky, kx] > r * .42 and g[ky, kx] < .4: q.append((dice(i, j, no + 52), x, y, f[ky, kx], int(dice(i, j, no + 53) * 7)))
            for _, x, y, l, w in sorted(q): s.bloom(x, y, r * (.88 + .2 * (w % 3) / 2), kind, col, w, .68 + .44 * min(max(l, 0), 1))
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
