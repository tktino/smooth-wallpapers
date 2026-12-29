"""Things threaded from glass beads on thin silver wire. Every bead is drawn by itself: its hole, a bright small light, the color that glows on the side away from the light, a colored shadow.
Rows bend with the form and are fitted to its outline, so there is no grid. Units of 108, y down; later calls lie in front. Needs numpy and Pillow."""
from whittle import *
from whittle import away

RUBY, CORAL, AMBER, SUN, LEAF, TEAL, AQUA, BLUE, NAVY, VIOLET, PINK, MILK, CREAM, CLEAR, JET, GOLD, COPPER, STEEL = "#D3182F", "#F4694A", "#EE8A17", "#FFC928", "#3FA83C", "#0E9C95", "#6FD3D6", "#2D7FE8", "#24409C", "#8B4FD8", "#F2649C", "#F8F6F0", "#F6E3BC", "#CFE6F2", "#2A2B38", "#E8AE32", "#C96A32", "#5F83C4"
FINISH = {MILK: "opaque", CREAM: "opaque", JET: "opaque", CLEAR: "clear", AQUA: "clear", GOLD: "lined", COPPER: "lined", STEEL: "lined"}      # the others are colored glass


class Beads(Soap):
    n = 0

    def patch(s, x, y, r):
        a, b, c, d = max(int((y - r) * K), 0), min(int((y + r) * K) + 1, N), max(int((x - r) * K), 0), min(int((x + r) * K) + 1, N)
        if a >= b or c >= d: return None
        yy, xx = np.mgrid[a:b, c:d].astype(F); return np.s_[a:b, c:d], xx / K - x, yy / K - y

    def lay(s, q, m, c): m = m[..., None]; s.C[q] = s.C[q] * (1 - m) + c * m; s.A[q] = np.maximum(s.A[q], m[..., 0])

    def bead(s, x, y, w, h, color, ang=0., kind="seed", finish=None, light=1., ground=True):
        """One bead, w along the wire and h across it. kind: seed, oval, tube, cut (faceted) or drop."""
        s.n += 1; no = s.n; finish = finish or FINISH.get(color, "glass"); got = s.patch(x, y, max(w, h) * .72 + 1.2)
        if got is None: return s
        q, X, Y = got; t = math.radians(ang); c = rgb(color); ct, st = math.cos(t), math.sin(t); f = lambda X, Y: ((X * ct + Y * st) / (w / 2), (-X * st + Y * ct) / (h / 2)); u, v = f(X, Y); pu, pv = {"seed": (2.7, 2.2), "oval": (2.1, 2.1), "tube": (9., 2.5), "cut": (2.3, 2.3), "drop": (2., 2.)}[kind]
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
        spot = np.exp(-(((U + .36) / .17) ** 2 + ((V + .45) / .13) ** 2)) if kind != "tube" else np.exp(-((v - (.52 if ct * ly - st * lx > 0 else -.52)) / .13) ** 2) * step(.92, .70, np.abs(u)); soft_ = np.exp(-(((U + .30) / .42) ** 2 + ((V + .40) / .34) ** 2)); C = np.clip(C * light, 0, 1); C = C + (1 - C) * np.clip((.95 if kind != "tube" else .70) * spot + .16 * soft_, 0, 1)[..., None]; s.lay(q, m, np.clip(C, 0, 1).astype(F)); return s

    def wire(s, pts, w=1.1, color="#C9D2DE", twist=False):
        """Bare wire; twist: two of them wound around each other."""
        p = even(pts, .5)
        if twist: t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1); k = np.sin(np.arange(len(p)) * .5 * 1.5)[:, None] * w * .62; s.wire(p + o * k, w, color); return s.wire(p - o * k, w, color)
        lo, hi = p.min(0) - 2, p.max(0) + 2; a, b, c, d = max(int(lo[1] * K), 0), min(int(hi[1] * K), N), max(int(lo[0] * K), 0), min(int(hi[0] * K), N); im = Image.new("L", (max(d - c, 1), max(b - a, 1))); D = ImageDraw.Draw(im); z = [(x * K - c, y * K - a) for x, y in p]; D.line(z, fill=255, width=max(2, round(w * K)), joint="curve"); m = np.asarray(im, F) / 255; h = soft(m, w * .22); gy, gx = np.gradient(h); f = np.clip(.62 + (-(gx * -.6 + gy * -.8)) * -K * w * .62, .46, 1.35); q = np.s_[a:b, c:d]; sh = np.roll(soft(m, .5), (round(.8 * K), round(.5 * K)), (0, 1)); s.C[q] *= (1 - .45 * sh * (1 - m) * s.A[q])[..., None]; s.lay(q, np.clip(soft(m, .06), 0, 1), np.clip(rgb(color) * f[..., None] + (.5 * np.clip(f - 1, 0, 1))[..., None], 0, 1)); return s

    def row(s, pts, size, color, kind="seed", closed=False, h=None, finish=None, light=1., wire=True, wary=.05):
        """Beads one after the other along a line. color may be a list that goes round."""
        p = even(pts, .25, closed); L_ = len(p) * .25; n = max(1, round(L_ / size)); w = L_ / n; col = color if isinstance(color, (list, tuple)) else [color]
        if wire: s.wire(np.concatenate([p, p[:1]]) if closed else p, .9)
        for i in range(n): k = min(int((i + .5) * w / .25), len(p) - 1); d = p[(k + 3) % len(p) if closed else min(k + 3, len(p) - 1)] - p[k - 3 if closed else max(k - 3, 0)]; j = dice(i, s.n, 5) - .5; s.bead(*p[k], w * (.99 + wary * j), (h or size) * (1 + wary * j), col[i % len(col)], math.degrees(math.atan2(d[1], d[0])) + 6 * j, kind, finish, light * (1 + .12 * j))
        return s

    def fill(s, pts, color, size=6., ang=0., bend=.22, holes=(), pick=None, finish=None, tall=1.0, round_=.35, loops=True, plump=1., kind="seed", warp=False):
        """A body: rows that bend with it, from one edge to the other, each with as many beads as fit. pick(x, y): another color there, or None; ang: how the rows lie; round_: how much narrower beads get toward the edge; loops: the wire turns outside from row to row; warp: the outline bends with the rows, for things with a flat foot or top."""
        s.count += 1; no = s.count; p = path(pts); t = math.radians(ang); R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]], F); c = (p.min(0) + p.max(0)) / 2; o = (p - c) @ R.T; hw, hh = max(np.abs(o[:, 0]).max(), 1e-3), max(np.abs(o[:, 1]).max(), 1e-3); sag = lambda x: bend * hw * (1 - (x / hw) ** 2); low = bend * hw * .5 if warp else 0.; sag0 = sag; sag = (lambda x: sag0(x) - low); v = o[:, 1] - (0 if warp else sag(o[:, 0])); step_ = size * tall * .97; lo, hi = v.min() + size * tall * .5, v.max() - size * tall * .5; n = max(1, round((hi - lo) / step_) + 1); xs = np.arange(-hw, hw + .01, .2); rows = []
        for j in range(n):
            vj = lo + (hi - lo) * (j / (n - 1) if n > 1 else .5); line = np.stack([xs, vj + (0 * xs if warp else sag(xs))], 1) @ R + c; ins = inside(p, line) & (away(p, line[:, 0], line[:, 1]) > size * .40)
            for h in holes: ins &= ~inside(path(h), line) & (away(h, line[:, 0], line[:, 1]) > size * .42)
            k = np.flatnonzero(np.diff(np.concatenate([[0], ins.astype(int), [0]])))
            for a, b in zip(k[::2], k[1::2]):
                x0, x1 = xs[a], xs[b - 1]; m = max(1, round((x1 - x0) / size) + 1); half = warp and m > 3 and j % 2; m, x0, x1 = (m - 1, x0 + .5 * (x1 - x0) / (m - 1), x1 - .5 * (x1 - x0) / (m - 1)) if half else (m, x0, x1); q = np.linspace(-1, 1, m) if m > 1 else np.zeros(1); q = (1 - round_ * .5) * q + round_ * .5 * np.sin(q * np.pi / 2) if m > 2 else q; x = (x0 + x1) / 2 + (x1 - x0) / 2 * q; w = np.gradient(x) if m > 1 else np.array([min(size, x1 - x0 + size * .85)]); rows.append((j, x, vj, w))
        for i, (j, x, vj, w) in enumerate(rows):          # the wire first: along the row, and round to the next one
            q = np.linspace(x[0] - w[0] * .5, x[-1] + w[-1] * .5, 24); e = np.stack([q, vj + sag(q)], 1) @ R + c; s.wire(e, .9)
            if loops and i + 1 < len(rows) and rows[i + 1][0] == j + 1:
                d = 1 if j % 2 else -1; X, W, V = rows[i + 1][1], rows[i + 1][3], rows[i + 1][2]; a = x[-1 if d > 0 else 0] + d * w[-1] * .45; b = X[-1 if d > 0 else 0] + d * W[-1] * .45
                if abs(a - b) < size * 1.3: r = np.linspace(0, 1, 14); s.wire(np.stack([a + (b - a) * r + d * size * .30 * np.sin(r * np.pi), vj + sag(a) + (V + sag(b) - vj - sag(a)) * r], 1) @ R + c, .8)
        for j, x, vj, w in rows:
            for i in range(len(x)):
                d = [dice(i, j, no * 7 + z) - .5 for z in range(5)]; X, Y = np.array([x[i] + .035 * size * d[0], vj + sag(x[i]) + .075 * size * d[1]]) @ R + c; A_, B_ = (np.array([x[i], vj]) @ R + c) if warp else (X, Y); col = (pick(A_, B_) if pick else None) or color; a = math.degrees(math.atan(-2 * bend * x[i] / hw)) + ang + 9 * d[2]; nx, ny = (X - c[0]) / hw, (Y - c[1]) / hh; f = 1.05 - plump * (.17 * nx + .20 * ny) - .10 * plump * max(nx * nx, ny * ny) + .13 * d[3]
                s.bead(X, Y, w[i] * (1.0 + .10 * d[4]), size * tall * (1.0 + .11 * d[2]), col, a, kind, finish, f)
        return s

    def coil(s, x, y, r, color, size=6., ry=None, inner=0., core=None, **k):
        """Rings, one inside the other. color may be a list from the outside in."""
        n = max(1, round((r - inner) / size)); w = (r - inner) / n; col = color if isinstance(color, (list, tuple)) else [color]; z = (ry or r) / r
        for i in range(n):
            q = r - w * (i + .5)
            if q < w * .6: s.bead(x, y, *([w * (1.5 if core else 1.02)] * 2), core or col[min(i, len(col) - 1)], 0, "cut" if core else "seed"); break
            s.row(disc(x, y, q, q * z), w, col[min(i, len(col) - 1)], closed=True, **k)
        return s


def inside(p, q):
    """Which of the points q lie in the outline p."""
    a, b = p, np.roll(p, -1, 0); out = np.zeros(len(q), bool)
    for (ax, ay), (bx, by) in zip(a, b):
        if ay != by: c = (ay > q[:, 1]) != (by > q[:, 1]); out ^= c & (q[:, 0] < (bx - ax) * (q[:, 1] - ay) / (by - ay) + ax)
    return out
