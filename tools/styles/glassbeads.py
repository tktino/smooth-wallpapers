"""Things threaded from glass beads on thin silver wire. Every bead is drawn by itself: its hole, a bright small light, the color that glows on the side away from the light, a colored shadow.
Rows bend with the form and are fitted to its outline, so there is no grid. Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
from contextlib import contextmanager
from whittle import *
from whittle import away

RUBY, CORAL, AMBER, SUN, LEAF, TEAL, AQUA, BLUE, NAVY, VIOLET, PINK, MILK, CREAM, CLEAR, JET, GOLD, COPPER, STEEL, WOOD = "#D3182F", "#F4694A", "#EE8A17", "#FFC928", "#3FA83C", "#0E9C95", "#6FD3D6", "#2D7FE8", "#24409C", "#8B4FD8", "#F2649C", "#F8F6F0", "#F6E3BC", "#CFE6F2", "#2A2B38", "#E8AE32", "#C96A32", "#5F83C4", "#9A5F34"
FINISH = {MILK: "opaque", CREAM: "opaque", JET: "opaque", WOOD: "opaque", CLEAR: "clear", AQUA: "clear", GOLD: "lined", COPPER: "lined", STEEL: "lined"}      # the others are colored glass


class Beads(Soap):
    """dx, dy: moves all that is drawn."""
    n = 0

    def __init__(s, dx=0., dy=0.): super().__init__(); s.dx, s.dy = dx, dy

    def patch(s, x, y, r):
        x, y = x + s.dx, y + s.dy
        a, b, c, d = max(int((y - r) * K), 0), min(int((y + r) * K) + 1, N), max(int((x - r) * K), 0), min(int((x + r) * K) + 1, N)
        if a >= b or c >= d: return None
        yy, xx = np.mgrid[a:b, c:d].astype(F); return np.s_[a:b, c:d], xx / K - x, yy / K - y

    def lay(s, q, m, c): m = m[..., None]; s.C[q] = s.C[q] * (1 - m) + c * m; s.A[q] = np.maximum(s.A[q], m[..., 0])

    def bead(s, x, y, w, h, color, ang=0., kind="seed", finish=None, light=1., ground=True):
        """One bead, w along the wire and h across it. kind: seed, oval, tube, cut (faceted) or drop."""
        s.n += 1; no = s.n; finish = finish or FINISH.get(color, "glass"); got = s.patch(x, y, max(w, h) * .72 + 1.2)
        if got is None: return s
        q, X, Y = got; t = math.radians(ang); c = rgb(color); ct, st = math.cos(t), math.sin(t); f = lambda X, Y: ((X * ct + Y * st) / (w / 2), (-X * st + Y * ct) / (h / 2)); u, v = f(X, Y); pu, pv = {"seed": (2.7, 2.2), "oval": (2.1, 2.1), "tube": (9., 2.5), "cut": (2.3, 2.3), "drop": (2., 2.)}[kind]; pu, pv = (2.05, 2.15) if kind == "seed" and w < h * .72 else (pu, pv)      # seen from the side a bead is round at its ends
        if kind == "drop": v = v / np.clip(.62 + .42 * u, .1, 1.1)
        far = lambda u, v: (np.abs(u) ** pu + np.abs(v) ** pv) ** (1 / min(pu, 2.4)); r = far(u, v); px = min(w, h) / 2 * K; m = np.clip((1 - r) * px + .5, 0, 1)
        if ground:                                        # what is seen between beads: the shade of the ones behind, and a little of their color thrown down
            a, b = f(X - .35, Y - .5); e = far(a / 1.10, b / 1.10); s.lay(q, np.clip((1 - e) * px * .55 + .4, 0, 1) * .93, c ** 1.5 * .30 + np.array([.015, .02, .05], F))
        dx, dy = X / (np.hypot(X, Y) + 1e-5), Y / (np.hypot(X, Y) + 1e-5); rr_ = np.clip(r, 0, 1); lx, ly = -.60, -.80; at = rr_ * (dx * lx + dy * ly)                       # -1 on the side away from the light, 1 toward it
        U, V = X / (min(w, h) / 2), Y / (min(w, h) / 2)
        if kind == "tube": along = u * w / h; U, V = along * ct - v * st, along * st + v * ct; at = np.clip(-v * (ly * ct - lx * st) * -1, -1, 1); at = v * (-st * lx + ct * ly); rr_ = np.clip(np.maximum(np.abs(v), step(.90, 1.02, np.abs(u)) * .9), 0, 1)
        glow = np.exp(-((at + .50) / .42) ** 2) * (1 - .35 * rr_ ** 6); rim = step(.72, 1.0, rr_); deep, lit = c ** 1.9 * .62, np.clip(c ** .62 * 1.06, 0, 1); one = np.ones(r.shape + (1,), F)
        if finish == "opaque": C = c * (.74 + .34 * np.clip(.5 + .62 * at, 0, 1) + .08 * glow)[..., None] * (1 - np.array([.40, .36, .26], F) * rim[..., None]) if color != JET else c * (.55 + .7 * np.clip(.5 + .7 * at, 0, 1) + .8 * glow * .6)[..., None] * (1 - .3 * rim)[..., None]
        elif finish == "clear": g = np.clip(.40 + .75 * glow + .12 * at, 0, 1)[..., None]; C = (c ** 2.4 * .50) * (1 - g) + np.clip(c * 1.06 + .05, 0, 1) * g; C = C * (1 - .50 * rim ** 1.5)[..., None]
        else: g = np.clip(.16 + 1.0 * glow + .16 * (1 - rr_), 0, 1)[..., None]; C = deep * (1 - g) + lit * g; C = C * (1 - .45 * rim)[..., None]
        hole = np.exp(-(v / .17) ** 2) * (np.abs(u) < .97)                                                                                                                                   # the channel, seen through the glass
        if finish == "lined": k = np.exp(-(v / .34) ** 2) * (.62 + .38 * np.sin(u * 5 + v * 7 + no)) * step(1, .8, np.abs(u)); C = C + (np.array([1., .97, .88], F) - C) * (.52 * k)[..., None]
        elif finish != "opaque": C = C * (1 - .30 * hole)[..., None] + (.10 * np.exp(-((v - .24) / .09) ** 2) * (np.abs(u) < .9))[..., None] * lit
        if kind == "cut":                                 # flat faces: a table and two rings of facets, each with a light of its own
            a = np.arctan2(v, u) + .3 + ang * .01; ring = np.where(r < .42, 0, np.where(r < .74 + .06 * np.cos(a * 8), 1, 2)); sec = np.floor((a + ring * np.pi / 8) / (np.pi / 4)); mid = (sec + .5) * np.pi / 4 - ring * np.pi / 8; toward = np.cos(mid) * lx + np.sin(mid) * ly; k = np.where(ring == 0, .64, np.where(ring == 1, .58 - .38 * toward, .42 + .34 * toward)) + .30 * (dice(sec, ring, no) - .5); k = np.clip(k, 0, 1)[..., None]; base = c ** 1.8 * .46; C = np.where(k < .55, base + (c - base) * k / .55, c + (np.clip(lit * .8 + .28, 0, 1) - c) * (k - .55) / .45); C = C * (1 - .35 * step(.88, 1, r))[..., None]
        ends = np.exp(-((np.abs(u) - .96) / .15) ** 2) * (np.abs(v) < .34) * (kind not in ("cut", "drop")); C = C * (1 - .62 * ends)[..., None]
        spot = np.exp(-(((U + .36) / .17) ** 2 + ((V + .45) / .13) ** 2)) if kind != "tube" else np.exp(-((v - (.52 if ct * ly - st * lx > 0 else -.52)) / .13) ** 2) * step(.92, .70, np.abs(u)); soft_ = np.exp(-(((U + .30) / .42) ** 2 + ((V + .40) / .34) ** 2)); light = 1 - (1 - light) * .62 if finish == "opaque" and color != JET and light < 1 else light; C = np.clip(C * (light + max(1 - light, 0) * np.array([0, .06, .20], F)), 0, 1); C = C + (1 - C) * np.clip((.95 if kind != "tube" else .70) * spot + .16 * soft_, 0, 1)[..., None]; s.lay(q, m, np.clip(C, 0, 1).astype(F)); return s

    def wire(s, pts, w=1.1, color="#C9D2DE", twist=False):
        """Bare wire; twist: two of them wound around each other."""
        p = even(pts, .5)
        if twist: t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1); k = np.sin(np.arange(len(p)) * .5 * 1.5)[:, None] * w * .62; s.wire(p + o * k, w, color); return s.wire(p - o * k, w, color)
        p = p + (s.dx, s.dy); lo, hi = p.min(0) - 2, p.max(0) + 2; a, b, c, d = max(int(lo[1] * K), 0), min(int(hi[1] * K), N), max(int(lo[0] * K), 0), min(int(hi[0] * K), N); im = Image.new("L", (max(d - c, 1), max(b - a, 1))); D = ImageDraw.Draw(im); z = [(x * K - c, y * K - a) for x, y in p]; D.line(z, fill=255, width=max(2, round(w * K)), joint="curve"); m = np.asarray(im, F) / 255; h = soft(m, w * .22); gy, gx = np.gradient(h); f = np.clip(.62 + (-(gx * -.6 + gy * -.8)) * -K * w * .62, .46, 1.35); q = np.s_[a:b, c:d]; sh = np.roll(soft(m, .5), (round(.8 * K), round(.5 * K)), (0, 1)); s.C[q] *= (1 - .45 * sh * (1 - m) * s.A[q])[..., None]; s.lay(q, np.clip(soft(m, .06), 0, 1), np.clip(rgb(color) * f[..., None] + (.5 * np.clip(f - 1, 0, 1))[..., None], 0, 1)); return s

    def row(s, pts, size, color, kind="seed", closed=False, h=None, finish=None, light=1., wire=True, wary=.05, form=None, dim=1.):
        """Beads one after the other along a line. color may be a list that goes round."""
        p = even(pts, .25, closed); L_ = len(p) * .25; n = max(1, round(L_ / size)); w = L_ / n; col = color if isinstance(color, (list, tuple)) else [color]
        if wire: s.wire(np.concatenate([p, p[:1]]) if closed else p, .9)
        for i in range(n): k = min(int((i + .5) * w / .25), len(p) - 1); d = p[(k + 3) % len(p) if closed else min(k + 3, len(p) - 1)] - p[k - 3 if closed else max(k - 3, 0)]; j = dice(i, s.n, 5) - .5; s.bead(*p[k], w * (.99 + wary * j), (h or size) * (1 + wary * j), col[i % len(col)], math.degrees(math.atan2(d[1], d[0])) + 6 * j, kind, finish, light * dim * (lit_(*((p[k] - form[:2]) / form[2])) if form else 1) * (1 + .12 * j))
        return s

    @contextmanager
    def part(s, deep=.62, far=2.4):
        """What is drawn inside lies in front and throws a soft shadow on all that was there before."""
        old = s.A.copy(); s.A[:] = 0
        yield s
        a = s.A.copy(); d = round(far * K); sh = np.zeros_like(a); sh[d:, round(d * .7):] = a[:-d, :-round(d * .7)]; sh = soft(sh, far * .55); s.C *= (1 - deep * np.clip(sh, 0, 1) * (1 - a))[..., None]; s.A[:] = np.maximum(old, a)

    def fill(s, pts, color, size=6., ang=0., bend=.22, holes=(), pick=None, finish=None, tall=1.0, turn=60., dome=.5, loops=True, kind="seed", base=True, edge=False):
        """A body in the round: each row runs from edge to edge of the outline and round the front of the form, so beads stand closer and narrower toward the sides and the last one ends on the outline. turn: how far round the sides go, in degrees (15 is nearly flat, 60 a bottle); edge: one clean row along the outline, True or a color of its own; bend: how much the rows sag; dome: how much top and bottom turn away; pick(x, y): another color there, or None."""
        s.count += 1; no = s.count; rim = path(pts); gaps = [path(h) for h in holes]; p = inset(rim, size * .80) if edge else rim; holes = [inset(h, -size * .80) for h in gaps] if edge else gaps; t = math.radians(ang); R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]], F); c = (p.min(0) + p.max(0)) / 2; o = (p - c) @ R.T; hw = max(np.abs(o[:, 0]).max(), 1e-3); lo, hi = o[:, 1].min(), o[:, 1].max(); T = math.radians(turn); st, ct = math.sin(T), math.cos(T); up = .5 * bend * hw * (1 - ct) / st
        n = max(1, round((hi - lo) / (size * tall * .95))); dv = (hi - lo) / n; xs = np.arange(-hw - 1, hw + 1, .1); rows = []; seen = lambda q: np.array(q) @ R + c
        for j in range(n):
            v = lo + dv * (j + .5); ins = np.ones(len(xs), bool)
            for z in (-.22, .22): ins &= inside(p, seen(np.stack([xs, 0 * xs + v + z * dv], 1)))
            for h in holes: ins &= ~inside(h, seen(np.stack([xs, 0 * xs + v], 1)))
            k = np.flatnonzero(np.diff(np.concatenate([[0], ins.astype(int), [0]])))
            for a, b in zip(k[::2], k[1::2]):
                x0, x1 = xs[a], xs[b - 1]
                if x1 - x0 < size * (.5 if edge else .8): continue
                H = (x1 - x0) / 2; m = max(1, round(2 * T * H / st / size)); m = m - 1 if m > 4 and j % 2 else m; e = np.linspace(-T, T, m + 1); x = (x0 + x1) / 2 + H * np.sin(e) / st; mid = (e[1:] + e[:-1]) / 2; rows.append((j, v - up, (x[1:] + x[:-1]) / 2, np.diff(x), mid, H))
        drop = lambda th, H: bend * H * (np.cos(th) - ct) / st; dark = rgb(color) ** 1.6 * .30 + .012
        if edge: s.back(inset(rim, size * .42), dark, [inset(g, -size * .42) for g in gaps])
        for j, v, x, w, th, H in rows:                    # the far side of the thing, dark between the beads, and the wire
            q = np.linspace(-T, T, 30); X = (x[0] - w[0] / 2 + x[-1] + w[-1] / 2) / 2 + (H - .9) * np.sin(q) / st; e = seen(np.stack([X, v + drop(q, H)], 1))
            if base: s.stroke(e[1:-1], dv * .92, dark)
            s.wire(e, .9)
        for a, b in zip(rows, rows[1:]):
            if loops and b[0] == a[0] + 1 and a[0] % 2 == no % 2:
                d = 1 if a[0] % 4 < 2 else -1; k = -1 if d > 0 else 0; xa, xb = a[2][k] + d * a[3][k] / 2, b[2][k] + d * b[3][k] / 2
                if abs(xa - xb) < size * .8: r = np.linspace(0, 1, 14); s.wire(seen(np.stack([xa + (xb - xa) * r + d * size * .22 * np.sin(r * np.pi), a[1] + (b[1] - a[1]) * r], 1)), .8)
        put = []
        for j, v, x, w, th, H in rows:
            y = v + drop(th, H)
            for i in sorted(range(len(x)), key=lambda i: -abs(th[i])):
                d = [dice(i, j, no * 7 + z) - .5 for z in range(4)]; X, Y = seen([x[i], y[i] + .06 * size * d[1]]); col = (pick(*seen([x[i], v + up])) if pick else None) or color; nv = dome * (v + up - (lo + hi) / 2) / ((hi - lo) / 2); nx, ny = np.array([math.sin(th[i]), nv]) @ R; f = lit_(nx, ny) * (1 + .12 * d[3]); a = math.degrees(math.atan(-bend * math.tan(th[i])) if abs(th[i]) < 1.5 else 0) + ang + 6 * d[2] * math.cos(th[i]); put.append((X, Y)); s.bead(X, Y, w[i] * (1.03 + .06 * d[0]), dv * (1.03 + .08 * d[2]), col, a, kind, finish, f)
        if edge:                                          # single beads where the rows left a gap, near tips and corners
            lo_, hi_ = rim.min(0), rim.max(0); g = np.stack(np.meshgrid(np.arange(lo_[0], hi_[0], .7), np.arange(lo_[1], hi_[1], .7)), -1).reshape(-1, 2); g = g[inside(rim, g)]; g = g[away(rim, g[:, 0], g[:, 1]) > size * 1.12]
            for h in gaps: g = g[~inside(h, g)]; g = g[away(h, g[:, 0], g[:, 1]) > size * 1.12]
            far = np.min([np.hypot(g[:, 0] - a, g[:, 1] - b) for a, b in put], 0) if put and len(g) else np.full(len(g), 9e3)
            while len(g) and far.max() > size * .74:
                i = int(far.argmax()); X, Y = g[i]; d = size * min(1, max(.62, 2 * far[i] / size - 1)); nx, ny = (X - c[0]) / hw * st, dome * (Y - c[1]) / max(hi - lo, 1) * 2; s.bead(X, Y, d, d, (pick(X, Y) if pick else None) or color, ang, kind, finish, lit_(nx, ny)); far = np.minimum(far, np.hypot(g[:, 0] - X, g[:, 1] - Y))
        for h, sign in [(rim, 1)] * bool(edge) + [(g, -1) for g in gaps] * bool(edge):
            e = even(inset(h, sign * size * .47), .25, True); m = max(3, round(len(e) * .25 / size)); at = (np.arange(m) * len(e) / m).astype(int); d = e[(at + 4) % len(e)] - e[at - 4]; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; out = np.stack([d[:, 1], -d[:, 0]], 1) * (1 if area(e) > 0 else -1) * sign * .80 * st; s.wire(np.concatenate([e, e[:1]]), .9)
            for k, (i, (dx, dy), (nx, ny)) in enumerate(zip(at, d, out)): X, Y = e[i]; j = dice(k, no, 9) - .5; s.bead(X, Y, len(e) * .25 / m * 1.02, size * (.98 + .06 * j), (pick(X, Y) if pick else None) or (edge if isinstance(edge, str) else color), math.degrees(math.atan2(dy, dx)), "seed", finish, lit_(nx, ny) * (1 + .10 * j))
        return s

    def back(s, pts, c, holes=()):
        """The far side of a thing, seen between its beads."""
        move = lambda p: [((x + s.dx) * K, (y + s.dy) * K) for x, y in p]; im = Image.new("L", (N, N)); D = ImageDraw.Draw(im); D.polygon(move(pts), fill=255); [D.polygon(move(h), fill=0) for h in holes]; s.lay(np.s_[:], soft(np.asarray(im, F) / 255, .08), np.asarray(c, F))

    def stroke(s, pts, w, c):
        """A soft dark band, the inside of a thing."""
        pts = pts + np.array([s.dx, s.dy])
        lo, hi = pts.min(0) - w, pts.max(0) + w; a, b, g, d = max(int(lo[1] * K), 0), min(int(hi[1] * K), N), max(int(lo[0] * K), 0), min(int(hi[0] * K), N); im = Image.new("L", (max(d - g, 1), max(b - a, 1))); ImageDraw.Draw(im).line([(x * K - g, y * K - a) for x, y in pts], fill=255, width=round(w * K), joint="curve"); s.lay(np.s_[a:b, g:d], soft(np.asarray(im, F) / 255, .06), np.asarray(c, F))

    def ball(s, x, y, r, color, size=6., ang=0., nod=20., pick=None, finish=None, kind="seed"):
        """A true ball: rings of beads round an axis that leans ang to the side and nod toward us."""
        q, X, Y = s.patch(x, y, r + 1); s.lay(q, np.clip((r * .985 - np.hypot(X, Y)) * K + .5, 0, 1), rgb(color) ** 1.6 * .28 + .012); n = max(2, round(np.pi * r / size)); a, b = math.radians(ang), math.radians(nod); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); go = lambda v: (lambda u, y_, z: (u * ca - y_ * sa, u * sa + y_ * ca, z))(v[0], v[1] * cb + v[2] * sb, -v[1] * sb + v[2] * cb); every = []
        for i in range(n):
            f = (i + .5) * np.pi / n - np.pi / 2; m = max(1, round(2 * np.pi * math.cos(f) * r / size))
            for k in range(m): l = (k + .5 * (i % 2)) * 2 * np.pi / m; every.append((go((math.cos(f) * math.sin(l), math.sin(f), math.cos(f) * math.cos(l))), go((math.cos(l), 0, -math.sin(l))), go((-math.sin(f) * math.sin(l), math.cos(f), -math.sin(f) * math.cos(l))), i, k))
        for P, e, d, i, k in sorted(every, key=lambda z: z[0][2]):
            if P[2] < .17: continue
            z = 1 - .05 * (1 - P[2]); X, Y = x + r * z * P[0], y + r * z * P[1]; j = dice(i, k, 11) - .5; s.bead(X, Y, size * max(math.hypot(*e[:2]), .34) * 1.02, size * max(math.hypot(*d[:2]), .34) * 1.02, (pick(X, Y) if pick else None) or color, math.degrees(math.atan2(e[1], e[0])), kind, finish, lit_(P[0], P[1]) * (1 + .12 * j))
        return s

    def coil(s, x, y, r, color, size=6., ry=None, inner=0., core=None, form=0, **k):
        """Rings, one inside the other. color may be a list from the outside in."""
        n = max(1, round((r - inner) / size)); w = (r - inner) / n; col = color if isinstance(color, (list, tuple)) else [color]; z = (ry or r) / r
        if not inner: s.back(disc(x, y, r - w * .5, (r - w * .5) * z), (lambda c, white: c * .74 if white else c ** 1.6 * .30 + .012)(rgb(col[min(1, len(col) - 1)]), (k.get("finish") or FINISH.get(col[min(1, len(col) - 1)])) == "opaque" and col[min(1, len(col) - 1)] != JET))
        for i in range(n):
            q = r - w * (i + .5)
            if q < w * .6: s.bead(x, y, *([w * (1.5 if core else 1.02)] * 2), core or col[min(i, len(col) - 1)], 0, "cut" if core else "seed", None if core else k.get("finish")); break
            s.row(disc(x, y, q, q * z), w, col[min(i, len(col) - 1)], closed=True, form=(x, y, r / form) if form else None, **k)
        return s


def area(p): q = np.roll(p, -1, 0); return float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum()) / 2


def inset(pts, d):
    """An outline moved inward by d (outward if d is below 0)."""
    q = even(path(pts), .5, True); t = np.roll(q, -2, 0) - np.roll(q, 2, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1) * (1 if area(q) > 0 else -1); r = q + n * d; ok = (inside(q, r) == (d > 0)) & (away(q, r[:, 0], r[:, 1]) >= abs(d) * .965); return r[ok] if ok.sum() > 8 else q


def lit_(nx, ny):
    """How bright a bead is that looks toward (nx, ny): the light stands upper left, in front."""
    k = nx * nx + ny * ny; nx, ny = (nx, ny) if k < 1 else (nx / math.sqrt(k), ny / math.sqrt(k)); d = max(-.46 * nx - .56 * ny + .69 * math.sqrt(max(1 - nx * nx - ny * ny, 0)), 0); return .52 + .66 * d + .24 * d ** 6


def inside(p, q):
    """Which of the points q lie in the outline p."""
    a, b = p, np.roll(p, -1, 0); out = np.zeros(len(q), bool)
    for (ax, ay), (bx, by) in zip(a, b):
        if ay != by: c = (ay > q[:, 1]) != (by > q[:, 1]); out ^= c & (q[:, 0] < (bx - ax) * (q[:, 1] - ay) / (by - ay) + ax)
    return out
