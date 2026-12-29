"""Woven Willow: every app a thing that a basket maker has bent. Round rods go over and under thick stakes, row upon row round the form; rims are plaited of three, handles wrapped.
Nothing here is a pattern on a shape: each rod is laid in space, so the outline, the dark between the rows and the light on every rod come from the rods themselves.
Plain weave, plain twill and a plain plait only.
  python3 -W ignore tools/styles/try.py willow <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from mosaic import edt, soft, step
from crochet import Work, smooth, even, unit, line, tilted, cushion, oval, heart
import icons

C_ = dict(white="#F3E3BF", honey="#DDA04A", brown="#8E4B2B", blue="#2F6FB0", green="#4E8B45", red="#D64A32", yellow="#F0BE3C", dark="#2B1A14", ink="#3A231B", cloth="#F6EFE0", leather="#7A4123", wood="#C98D50", steel="#9FB0BC", rose="#E9A08C", sky="#7FB4D8")
hue = lambda c: np.array([int(C_.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2 if isinstance(c, str) else np.asarray(c, np.float32)
SUN = unit(np.array([-.50, -.62, .66])).astype(np.float32); ROW = 8.                 # how high a row is
V = lambda *v: np.array(v, float)


def frame(turn, tilt):
    ct, st, cz, sz = (f(math.radians(v)) for v in (tilt, turn) for f in (math.cos, math.sin)); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ct, st], [0, -st, ct]])


class Basket(Work):
    """On the table, seen from above. x to the right, y down, z toward us."""
    def limb(s, p, q, r0, r1, c, grain, ends=(1, 1), wet=.5):
        """A straight piece of a rod; only at its real ends it is round."""
        k = s.k; x0, y0, x1, y1 = ((v + s.o) * k for v in (p[0], p[1], q[0], q[1])); R = max(r0, r1) * k; a, b = max(0, int(min(y0, y1) - R)), min(s.h, int(max(y0, y1) + R) + 2); e, f_ = max(0, int(min(x0, x1) - R)), min(s.w, int(max(x0, x1) + R) + 2)
        if a >= b or e >= f_: return
        X = np.arange(e, f_, dtype=np.float32)[None] - x0; Y = np.arange(a, b, dtype=np.float32)[:, None] - y0; dx, dy = x1 - x0, y1 - y0; L = math.sqrt(dx * dx + dy * dy) + 1e-3; ux, uy = dx / L, dy / L; l = L / k; steep = l < .45 * abs(q[2] - p[2]); ends = (1, 1) if steep else ends; al = (X * ux + Y * uy) / k; si = (X * -uy + Y * ux) / k; t = np.clip(al / l, 0, 1); r = r0 + (r1 - r0) * t; past = np.where(al < 0, al, np.where(al > l, al - l, 0))
        cap = np.where(al < 0, ends[0], np.where(al > l, ends[1], 0)) > 0; out = np.where(cap, past, 0); dd = si * si + out * out; m = (dd < r * r) & (cap | (np.abs(past) < .16 * r)); h = np.sqrt(np.maximum(r * r - dd, 0)); z = p[2] + t * (q[2] - p[2]) + h; sl = (slice(a, b), slice(e, f_)); m &= z > s.z[sl]
        if not m.any(): return
        z, h, r, si, out = z[m], h[m], r[m], si[m], out[m]; side = si / r; v = out / r - np.clip((q[2] - p[2]) / max(l, .3), -.9, .9) * h / r; n = np.stack([-uy * side + ux * v, ux * side + uy * v, h / r], -1); g = np.interp(side, np.linspace(-1, 1, len(grain)), grain)
        s.z[sl][m] = z; s.n[sl][m] = unit(n); s.c[sl][m] = c * (1 + g)[:, None]; s.wet[sl][m] = wet

    def rod(s, P, r, c, cut=False, wet=.5, vary=.10):
        """A rod along points in space. r: how thick, or a list from start to end; c: a color, or one for each point; cut: its ends show pale wood."""
        P = np.asarray(P, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; n = len(P); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) if isinstance(r, (list, tuple)) else np.full(n, float(r)); many = isinstance(c, list); f0 = s.g.uniform(1 - vary, 1 + vary); grain = s.g.normal(0, .06, 15); along = 1 + .07 * np.interp(np.arange(n), np.linspace(0, n, max(3, n // 9 + 2)), s.g.normal(0, 1, max(3, n // 9 + 2)))
        D = np.diff(P, axis=0); D = unit(D); sharp = np.r_[True, (D[1:] * D[:-1]).sum(1) < .95, True]
        for i in range(n - 1):
            q = c[i] if many else c
            if q is not None: s.limb(P[i], P[i + 1], R[i], R[i + 1], hue(q) * f0 * along[i], grain, (sharp[i] or (many and c[i - 1] is None), sharp[i + 1] or (many and c[i + 1] is None)), wet=wet)
        if cut:
            for i, j in ((0, 1), (n - 1, n - 2)): d = unit(P[i] - P[j]); a = P[i] + d * R[i] * .55 + V(0, 0, R[i] * .5); s.limb(a, a + V(.01, 0, 0), R[i] * .74, R[i] * .74, hue("#EBCB94"), grain, wet=0.)

    def pair(s, P, A, rw, c):
        """A weaver: two slim rods side by side; A: the way across, from row to row."""
        for z in (-1, 1): s.rod(P + A * (z * .49 * rw + s.g.normal(0, .035 * rw)), .53 * rw, c)

    def bent(s, d, r, c, z=0, **k):
        """A rod along a soft line; z: a height or a list."""
        q = line(d) if isinstance(d, str) else smooth(d, 10); p, _, _ = even(q, 1.6); Z = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(z)), z) if isinstance(z, (list, tuple)) else np.full(len(p), float(z)); s.rod(np.c_[p[:, :2], Z], r, c, **k)

    # ---- woven round an axis
    def rev(s, prof, c, at=(54, 54, 0), turn=0, tilt=0, n=14, row=ROW, deep=1., wide=1., inner=None, stake=None, curve=True, spin=0., over=1, core=True):
        """prof: (radius, height) from the top down; tilt: the top comes toward us; n: how many stakes, an even number; c: a color, or what gives one for a row, the angle in it (0 to 1) and the place;
        inner: the color inside, where the thing is open and one looks into it; over: 2 for twill."""
        q = smooth(prof, 14) if curve else np.array(prof, float); q[:, 0] = np.maximum(q[:, 0], .3); p, d, g = even(q, row); M = frame(turn, tilt); at = V(*at); rw = .485 * g; fine = 8; m = n * fine; T = 2 * np.pi * (np.arange(m + 1) / m + spin); cc, ss = np.cos(T), np.sin(T)
        def ring_at(r, y, dr, dy): P = np.stack([r * cc * wide, np.full(m + 1, y), r * ss * deep], -1) @ M.T + at; N = unit(np.stack([dy * cc / wide, np.full(m + 1, -dr), dy * ss / deep], -1) @ M.T); return P, N
        pale = stake or (lambda j, t, P: (c(j, t, P) if callable(c) else c)); K_ = np.arange(m + 1) / fine
        for j in range(len(p)):
            P, N = ring_at(*p[j], *d[j]); r = p[j][0]; flat = min(1, 2 * math.pi * r * (wide + deep) / 2 / n / (1.15 * g)); amp = .62 * rw * step(.18, .8, flat); wave = np.cos(np.pi * (K_ + j)) if over == 1 else np.clip(1.5 * np.cos(np.pi * (K_ + j) / 2 + .8), -1, 1); Q = P + N * (amp * wave)[:, None]; back = N[:, 2] < -.12
            if inner is None and back.all(): continue
            col = [(None if inner is None else hue(inner if not callable(inner) else inner(j, t, P[i])) * .74) if back[i] else hue(c(j, t, P[i]) if callable(c) else c) for i, t in enumerate(np.arange(m + 1) / m)]
            T_ = np.gradient(P, axis=0); A = unit(np.cross(unit(T_), N)); s.pair(Q, A, rw, col); O = P - N * [1.7 * rw] if inner is None else P - N * np.where(back, 1.3, 1.5)[:, None] * rw * [1, 1, 0] - np.where(back, 2.6, 1.2)[:, None] * rw * V(0, 0, 1); s.rod(O, rw * 1.2, [None if (back[i] and inner is None) else hue("dark") * .55 for i in range(m + 1)], wet=0) if core and (inner is None or j > 1) else None
        for i in range(n):
            t = 2 * math.pi * (i / n + spin); a, b = math.cos(t), math.sin(t); pts = []; cs = []
            for j in np.linspace(0, len(p) - 1, 4 * len(p)):
                r, y = (np.interp(j, np.arange(len(p)), p[:, v]) for v in (0, 1)); dr, dy = (np.interp(j, np.arange(len(p)), d[:, v]) for v in (0, 1)); N = unit(M @ V(dy * a / wide, -dr, dy * b / deep)); pts.append(M @ V(r * a * wide, y, r * b * deep) + at); bk = N[2] < -.12; space = 2 * math.pi * r / n
                cs.append(None if (bk and inner is None) or space < .62 * g else (hue(inner) * .74 if bk and not callable(inner) else hue(stake if stake else (c(int(round(j)), i / n, pts[-1]) if callable(c) else c)) * (.74 if bk else .90)))
            s.rod(pts, .40 * g, cs)
        return M

    def ball(s, x, y, r, c, z=0, tall=1., **k): return s.rev([(r * math.sin(t), -r * tall * math.cos(t)) for t in np.linspace(.12, math.pi - .12, 15)], c, (x, y, z), curve=False, **k)

    def disc(s, x, y, r, c, z=0, up=3., turn=0, tilt=90, **k): return s.rev([(r * t, -up * math.sqrt(max(0, 1 - t ** 4))) for t in np.linspace(.06, 1, 14)], c, (x, y, z), turn, tilt, curve=False, **k)

    def hoop(s, r, y, c, th=4., at=(54, 54, 0), turn=0, tilt=0, deep=1., wide=1.):
        """The plaited rim round a form woven with the same place, turn and tilt; r, y: its radius and height there."""
        M = frame(turn, tilt); r = r + .22 * th; q = np.stack([V(r * math.cos(t) * wide, y, r * math.sin(t) * deep) for t in np.linspace(0, 2 * math.pi, 97)[:-1]]) @ M.T + V(*at) + M @ V(0, -.25 * th, 0) + V(0, 0, .3 * th); s.plait(q, th, c, closed=True, up=M @ V(0, -.8, .6) + V(0, 0, .5))

    def tube(s, d, R, c, z=0, n=8, row=ROW, stake=None):
        """Woven round a bent line. R: how thick, or a list."""
        q = smooth(d, 12); p, t, g = even(q, row); m_ = len(p); lie = lambda v: np.interp(np.linspace(0, 1, m_), np.linspace(0, 1, len(v)), v) if isinstance(v, (list, tuple)) else np.full(m_, float(v)); R, Z = lie(R), lie(z); rw = .485 * g; fine = 6; m = n * fine; A = 2 * np.pi * np.arange(m + 1) / m
        at = lambda j, a, off: np.stack([p[j][0] - t[j][1] * np.cos(a) * (R[j] + off), p[j][1] + t[j][0] * np.cos(a) * (R[j] + off), Z[j] + np.sin(a) * (R[j] + off)], -1)
        for j in range(m_): q = c(j, 0, p[j]) if callable(c) else c; s.pair(at(j, A, .62 * rw * np.cos(np.pi * (A * n / 2 / np.pi + j))), V(*t[j][:2], 0), rw, q); s.rod(at(j, A, -2.1 * rw), rw * 1.2, hue("dark") * .55, wet=0)
        for i in range(n): a = 2 * math.pi * i / n; s.rod([at(j, np.array([a]), 0.)[0] for j in range(m_)], .40 * g, [hue(stake or (c(j, 0, p[j]) if callable(c) else c)) * .9 for j in range(m_)])

    # ---- woven flat
    def slab(s, d, c, up=6., z=0, lean=0., row=ROW, gap=None, edge=None, th=3.6, r=None, over=1, stake=None):
        """A flat, plump piece of any outline. c: a color or what gives one at x, y; edge: the color, or the three, of its plaited rim (False: none)."""
        q = line(d); z = s.under(*(.9 * q.min(0) + .1 * q.max(0)), *(.1 * q.min(0) + .9 * q.max(0))) if z == "on" else z; gap = gap or 1.7 * row; k = 3; o = q.min(0) - 4; e_ = np.ceil((q.max(0) - o + 4) * k).astype(int); im = Image.new("L", tuple(e_)); ImageDraw.Draw(im).polygon([tuple(v) for v in (q - o) * k], fill=255); far = edt(np.asarray(im) > 0) / k; r = r or min(1.9 * up, far.max()); hi = up * np.sqrt(np.maximum(0, 1 - (1 - np.clip(far / r, 0, 1)) ** 2)); hi = soft(hi, 2)
        cs, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean)); mid = (q.min(0) + q.max(0)) / 2; ro = np.linalg.norm(q.max(0) - q.min(0)) / 2; rw = .485 * row; N_, M_ = int(ro / row) + 2, int(ro / gap) + 2; fine = 6
        def place(u, v): x, y = mid[0] + u * cs - v * sn, mid[1] + u * sn + v * cs; a, b = int((x - o[0]) * k), int((y - o[1]) * k); ok = 0 <= a < e_[0] and 0 <= b < e_[1] and far[b, a] > (.5 * th if edge is not False else .6); return x, y, (z + hi[b, a] if ok else 0), ok
        for j in range(-N_, N_ + 1):
            pts, col = [], []
            for i in range(-M_ * fine, M_ * fine + 1):
                u = i / fine * gap; x, y, h, ok = place(u, j * row); w = math.cos(math.pi * (i / fine + j)) if over == 1 else max(-1, min(1, 1.5 * math.cos(math.pi * (i / fine + j) / 2 + .8)))
                if ok: pts.append((x, y, h + .62 * rw * w)); a, b, _, _ = place(round(i / fine) * gap, j * row); col.append(c(a, b) if callable(c) else c)
                if (not ok or i == M_ * fine) and pts: s.pair(np.array(pts), V(-sn, cs, 0), rw, col) if len(pts) > 1 else None; pts, col = [], []
        for i in range(-M_, M_ + 1):
            pts, col = [], []
            for j in range(-N_ * 5, N_ * 5 + 1):
                x, y, h, ok = place(i * gap, j / 5 * row)
                if ok: pts.append((x, y, h)); a, b, _, _ = place(i * gap, round(j / 5) * row); col.append(hue(stake or (c(a, b) if callable(c) else c)) * .9)
                if (not ok or j == N_ * 5) and pts: s.rod(pts, .42 * row, col) if len(pts) > 1 else None; pts, col = [], []
        s.lay(np.asarray(im) > 0, hi - 1.5 * rw, o, k, z, hue("dark") * .55, 0)
        if edge is not False: s.plait(np.c_[q[:-1] if np.allclose(q[0], q[-1]) else q, np.full(len(q) - np.allclose(q[0], q[-1]), z + 3)], th, edge or (c if not callable(c) else "honey"), closed=True)

    def lay(s, on, hi, o, k, z, c, wet, tex=None):
        """Puts a drawn height field on the table."""
        f_ = s.k / k; e = (round(on.shape[1] * f_), round(on.shape[0] * f_)); m = np.asarray(Image.fromarray(np.uint8(on * 255)).resize(e, Image.BILINEAR)) > 127; h = np.asarray(Image.fromarray(hi.astype(np.float32)).resize(e, Image.BICUBIC)); h = soft(h, 2); ys, xs = np.nonzero(m); Y, X = ys + round((o[1] + s.o) * s.k), xs + round((o[0] + s.o) * s.k); ok = (Y >= 0) & (X >= 0) & (Y < s.h) & (X < s.w); Y, X, ys, xs = Y[ok], X[ok], ys[ok], xs[ok]; h2 = h if tex is None else h + tex[:h.shape[0], :h.shape[1]]; gy, gx = np.gradient(h2, 1 / s.k); low = s.z[Y, X] < z + h[ys, xs]; Y, X, ys, xs = Y[low], X[low], ys[low], xs[low]
        s.z[Y, X] = z + h[ys, xs]; s.n[Y, X] = unit(np.stack([-gx[ys, xs], -gy[ys, xs], np.ones(len(ys))], -1)); s.c[Y, X] = c; s.wet[Y, X] = wet

    def sheet(s, d, c, up=2., z=0, kind="cloth", r=None):
        """Cotton cloth, leather or wood, cut to any outline."""
        q = line(d); z = s.under(*(.85 * q.min(0) + .15 * q.max(0)), *(.15 * q.min(0) + .85 * q.max(0))) if z == "on" else z; k = 4; o = q.min(0) - 2; e = np.ceil((q.max(0) - o + 2) * k).astype(int); im = Image.new("L", tuple(e)); ImageDraw.Draw(im).polygon([tuple(v) for v in (q - o) * k], fill=255); far = edt(np.asarray(im) > 0) / k; r = r or min(1.6 * up, far.max()); hi = up * np.sqrt(np.maximum(0, 1 - (1 - np.clip(far / r, 0, 1)) ** 2)); a, b = e[1] * s.k // k + 2, e[0] * s.k // k + 2; Y, X = np.mgrid[0:a, 0:b] / s.k
        tex = .05 * (np.sin(X * 2 * np.pi / .95) + np.sin(Y * 2 * np.pi / .95)) + .30 * soft(s.g.normal(0, 1, (a, b)), 9) * 9 * .35 if kind == "cloth" else .10 * soft(s.g.normal(0, 1, (a, b)), 2) * 3 if kind == "leather" else np.zeros((a, b)) if kind == "glass" else .05 * np.sin(Y * 5 + 2 * soft(s.g.normal(0, 1, (a, b)), 14) * 14); s.lay(np.asarray(im) > 0, hi, o, k, z, hue(c), dict(cloth=0, leather=.35, wood=.3, glass=1.)[kind], tex.astype(np.float32))

    # ---- plaits, wrapping, small things
    def plait(s, P, r, c, closed=False, up=(0, 0, 1)):
        """Three rods, one over the other. c: a color, or three."""
        P = np.asarray(P, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; p, t, g = even(P, .20 * r, closed); long = g * len(p); turns = max(1, round(long / (5.2 * r))); th = 2 * np.pi * turns * np.arange(len(p)) / len(p); up = unit(np.asarray(up, float)); O = unit(np.cross(t, up)); N = unit(np.cross(O, t)); c = [c] * 3 if not isinstance(c, (tuple, list)) else c
        for i in range(3): a = th + 2 * np.pi * i / 3; q = p + O * (.74 * r * np.sin(a))[:, None] + N * (.42 * r * np.sin(2 * a))[:, None]; s.rod(np.r_[q, q[:1]] if closed else q, .56 * r, c[i], vary=.05)

    def wrap(s, d, r, c, z=0, th=1.5, core=None):
        """A handle: a thin rod wound tightly round a thick one. c: a color, or what gives one for a turn."""
        q = smooth(d, 12) if not isinstance(d, str) else line(d); p, t, g = even(q, 1.9 * th); m = len(p); Z = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(z)), z) if isinstance(z, (list, tuple)) else np.full(m, float(z)); a = np.radians(np.linspace(-115, 115, 13)); s.rod(np.c_[p, Z], r - .3, core or hue("dark"), wet=0)
        for j in range(m): x = np.stack([p[j][0] - t[j][1] * np.sin(a) * r + t[j][0] * a / 2 * th, p[j][1] + t[j][0] * np.sin(a) * r + t[j][1] * a / 2 * th, Z[j] + np.cos(a) * r], -1); s.rod(x, th, c(j) if callable(c) else c, vary=.05)

    def bead(s, x, y, r, c="dark", wet=1., z=None): z = z if z is not None else s.top(x, y); s.limb(V(x, y, z), V(x + .01, y, z), r, r, hue(c), np.zeros(3), wet=wet)

    def apple(s, x, y, r, c="red", z=0, leaf=False):
        """A fruit: a faint speckle, streaks from its stalk, a soft gloss."""
        old = s.z.copy(); s.bead(x, y, r, c, .22, z=z); m = s.z > old; Y, X = np.nonzero(m); k = s.k; g = s.g.normal(0, 1, s.z.shape).astype(np.float32); dot = np.clip(soft(g, 1) * 3 - 1.35, 0, 1) * .42; a = np.arctan2(Y / k - s.o - y + r * .8, X / k - s.o - x); streak = .035 * np.sin(a * 41 + 3 * np.sin(a * 7)); s.c[m] = s.c[m] * (1 + streak + .05 * soft(g, 5)[m] * 5)[:, None] + dot[m][:, None] * hue("cloth") * .5
        s.bent([(x, y - r * .8), (x + r * .08, y - r * 1.05), (x + r * .3, y - r * 1.4)], r * .11, "brown", z=z + r * .5)
        if leaf: s.sheet(smooth([(x + r * .2, y - r * 1.1), (x + r * .7, y - r * 1.6), (x + r * 1.3, y - r * 1.5), (x + r * .9, y - r * 1.05), (x + r * .2, y - r * 1.1)], 6), "green", 1.2, z=z + r * .5, kind="leather")

    def bee(s, x, y, deg, k=1., z=0, open_=1.):
        """A bee that flies toward deg, its two clear wings apart; open_: how far they are spread."""
        t = math.radians(deg); d = V(math.cos(t), math.sin(t)); n = V(d[1], -d[0]); n = n if n[1] < 0 else -n; at = lambda u, v, w=0.: tuple(V(x, y) + (d * u + n * v) * k) + (z + w * k,); R = [2.0, 3.3, 3.9, 3.9, 3.4, 2.6]
        for a, l, c in ((104 + 40 * open_, 10.5, "#C3DDE8"), (64 + 14 * open_, 14, "#EDF8FB")):
            q = np.array([(1.2 + l * f_ * math.cos(math.radians(a)) - w * math.sin(math.radians(a)), 2.4 + l * f_ * math.sin(math.radians(a)) + w * math.cos(math.radians(a))) for v, f_, w in ((0, 0, .5), (0, .3, 2.2), (0, .65, 3.2), (0, .92, 2.4), (0, 1.03, 0), (0, .9, -2.2), (0, .6, -2.6), (0, .3, -1.6), (0, 0, -.5), (0, 0, .5))]); s.sheet([at(*v)[:2] for v in smooth(q, 5)], c, .9 * k, z=z + (1.2 if a > 100 else 2.6) * k, kind="glass"); e = [at(1.2 + l * f_ * math.cos(math.radians(a)), 2.4 + l * f_ * math.sin(math.radians(a)), 3.4 if a > 100 else 4.8) for f_ in (.1, .85)]; s.rod(e, .22 * k, "#7FA3B2", vary=0)
        for i, c in enumerate(("ink", "yellow", "ink", "yellow", "ink", "yellow")): s.rod([at(-7 + i * 2.1, 0), at(-4.9 + i * 2.1, 0)], [R[i] * k, (R[i + 1] if i < 5 else 2.6) * k], c, vary=.02, wet=.15)
        s.bead(*at(7, .3)[:2], 2.9 * k, "ink", .6, z=z); s.bead(*at(8, 1.2)[:2], .7 * k, "cloth", .5, z=z + 2.6 * k); [s.rod([at(8, 2, 1), at(10, 4.4 + v, 1), at(12, 4.6 + 2 * v, 1)], .4 * k, "ink", vary=0) for v in (0, -1.4)]

    # ---- light
    def light(s):
        k, on = s.k, s.z > -90; z = np.where(on, s.z, -4.); bl = lambda a, r: soft(a, max(1, round(r * k))); dent = np.clip(bl(z, 1.1) - z, 0, 3) * .30 + np.clip(np.where(on, bl(z, 4.) - z, 0), 0, 8) * .085; shut = np.zeros_like(z); f_ = np.hypot(SUN[0], SUN[1])
        for v in (1.2, 2, 3, 4.2, 5.6, 7.2, 9, 11, 13.5, 16, 20):
            dx, dy = round(-SUN[0] / f_ * v * k), round(-SUN[1] / f_ * v * k); t = np.full_like(z, -99.); t[dy:, dx:] = s.z[:s.h - dy, :s.w - dx]; shut = np.maximum(shut, np.clip((t - z - v * SUN[2] / f_) / (.6 + .22 * v), 0, 1))
        shut = bl(shut, .45); n = s.n; d = np.clip((n @ SUN + .22) / 1.22, 0, 1); sky = .5 - .5 * n[..., 1]; lit = (1.06 * d * (1 - .74 * shut) + .20 + .15 * sky) * np.exp(-1.5 * dent); g = s.g.normal(0, 1, z.shape).astype(np.float32); c = s.c * (np.array([1.06, 1.0, .92]) * lit[..., None] + np.array([-.02, 0, .035]) * (1 - np.clip(lit, 0, 1))[..., None]).clip(.02)
        hw = unit(SUN + V(0, 0, 1)).astype(np.float32); q = np.clip(n @ hw, 0, 1); c += (s.wet * (.20 * q ** 14 + .30 * q ** 70) * (1 - .8 * shut) * np.exp(-1.2 * dent))[..., None] * (.55 + .45 * np.sqrt(s.c)); return np.clip(c * (1 + .05 * soft(g, 1))[..., None], 0, 1) ** (1 / 2.2), on

    def picture(s): c, on = s.light(); a = np.clip(soft(on.astype(np.float32), 1) * 1.8 - .5, 0, 1) * on; return Image.fromarray(np.dstack([np.uint8(c * 255 + .5), np.uint8(a * 255 + .5)]))


# ---- The things. s: the table; every one is laid from the back to the front, though the rods find their own depth.
def bands(*c): return lambda j, t, P: c[min(j, len(c) - 1)]


def phone(s):                                                # a receiver, off the hook
    t = lambda q: tilted(q, -38, (54, 46)); a, b = t([(12, 50)])[0], t([(96, 50)])[0]
    s.bent([(a[0] + 8, a[1] + 4), (44, 84), (38, 96), (54, 88), (52, 102), (68, 92), (67, 106), (83, 95), (84, 108), (99, 97), (106, 104)], 2.6, "brown", z=-6, cut=True)
    s.tube(t([(10, 44), (20, 33), (36, 27), (54, 25.5), (72, 27), (88, 33), (98, 44)]), [10, 10.4, 9.6, 9.2, 9.6, 10.4, 10], "yellow", z=4, n=8, row=7.6)
    for q in (a, b): k = dict(turn=142, tilt=30); s.rev([(17.5, -13), (18, -6), (15, 4), (8, 10)], bands("red", "red", "red", "yellow"), (*q, 6), n=14, row=6.6, **k); c = frame(142, 30) @ V(0, -13, 0); s.disc(q[0] + c[0], q[1] + c[1], 16.5, "honey", z=7 + c[2], up=2.4, n=10, row=6, **{"turn": 142, "tilt": 30}); s.hoop(17.5, -13, "white", 3.4, (*q, 6), **k)


def messages(s):                                             # a dove with a note
    s.slab(smooth([(60, 56), (46, 34), (42, 8), (47, -8), (60, 2), (70, 18), (76, 38), (74, 58), (60, 56)], 6), "blue", 4, z=-14, lean=-78, row=7, edge="white", th=3)
    s.slab(smooth([(80, 66), (98, 62), (114, 66), (109, 75), (114, 86), (98, 86), (80, 78), (80, 66)], 6), "blue", 4, z=-4, lean=6, row=6.8, edge="white", th=3)
    s.rev([(2, -40), (9, -32), (15, -18), (17, -2), (14, 14), (8, 30), (4, 40)], "white", (54, 66, 0), turn=-82, n=12, row=7.4); s.ball(18, 50, 13, "white", z=6, n=10, row=6.4)
    s.slab(smooth([(44, 70), (44, 48), (56, 26), (74, 8), (90, 0), (96, 6), (94, 28), (86, 50), (72, 68), (56, 76), (44, 70)], 6), "blue", 5, z=17, lean=-56, row=7, edge="white", th=3.2)
    s.rod([(9, 52, 12), (-3, 56, 12)], [4.4, 1.5], "yellow"); s.sheet(tilted(cushion(-18, 55, 7, 74, 1.4), 12, (-5, 62)), "cloth", 1.6, z=14); s.bent([(-17, 58), (-7, 67), (6, 62)], 1.1, "red", z=16.6); s.bead(17, 45, 3, "dark", 1, z=19)


def mail(s):                                                 # a wide envelope, sealed
    s.slab(cushion(-2, 18, 110, 92, 7), "white", 9, z=-2, row=7.6, edge="honey", th=4.4)
    s.slab("M2 20L106 20Q105 26 98 32L62 61Q54 67 46 61L10 32Q3 26 2 20Z", "honey", 6, z=8, row=7.2, edge="brown", th=3.4)
    s.disc(54, 62, 14, "red", z=19, up=4, n=10, row=6.4); s.hoop(14.5, 0, "red", 3.4, (54, 62, 20), tilt=90)


def camera(s):
    s.sheet(np.r_[smooth([(12, 44), (14, 16), (54, 4), (94, 16), (96, 44)], 12), smooth([(90, 44), (86, 22), (54, 11), (22, 22), (18, 44)], 12)], "leather", 2, z=-4, kind="leather")
    s.slab(cushion(34, 20, 74, 48, 6), "white", 8, z=-2, edge="white"); s.rod([(20, 36, 4), (20, 27, 4)], 5.4, "red"); s.slab(cushion(4, 34, 104, 96, 12), lambda x, y: "white" if y < 47 else "blue", 11, z=-1, edge="white", th=4.2)
    s.rev([(25, -10), (24, 0), (20, 8)], "honey", (54, 67, 12), tilt=82, n=18, row=7, inner="honey"); s.sheet(oval(54, 67, 19, 19), "#1B3556", 5, z=17, kind="glass", r=19); s.hoop(25, -11, ("honey", "honey", "white"), 4.6, (54, 67, 12), tilt=82); s.bead(47.5, 60, 3, "white", .6, z=21); s.bead(60, 73, 1.5, "sky", .6, z=21)


def browser(s):                                              # the globe
    s.rev([(5, -8), (6, 0), (12, 6), (22, 10), (23, 13)], "brown", (54, 98, -6), tilt=14, n=12, row=6); s.hoop(23, 14, "honey", 3.4, (54, 98, -6), tilt=14)
    s.plait([(54 + 46 * math.cos(t), 46 + 46 * math.sin(t), -2) for t in np.radians(np.linspace(-62, 118, 70))], 4.6, "honey")
    def land(j, t, P): x, y = P[0] - 54, P[1] - 46; return "green" if (x + 16) ** 2 / 210 + (y + 17) ** 2 / 130 < 1 or (x + 5) ** 2 / 80 + (y - 14) ** 2 / 260 < 1 or (x - 27) ** 2 / 90 + (y + 6) ** 2 / 190 < 1 else "blue"
    s.ball(54, 46, 38, land, z=0, n=20, row=7.4, turn=24, inner=None); a, b = (V(*(54 + z * 43 * math.sin(math.radians(24)), 46 - z * 43 * math.cos(math.radians(24)), 6)) for z in (1, -1)); [s.bead(q[0], q[1], 4.4, "wood", .4, z=4) for q in (a, b)]


def photos(s):                                               # a hill and the sun
    s.slab(cushion(-2, 12, 110, 96, 5), "sky", 5, z=0, row=7.4, edge="honey", th=6)
    s.slab(smooth([(5, 90), (5, 72), (16, 60), (32, 50), (46, 56), (60, 68), (78, 71), (103, 66), (103, 90)], 8), "green", 4, z=8, row=7.2, edge=False); s.bent([(6, 71), (16, 59), (32, 49), (46, 55), (60, 67), (78, 70), (102, 65)], 3, "green", z=13)
    s.disc(80, 38, 12.5, "yellow", z=10, up=3, n=10, row=6); s.hoop(12.5, 0, "yellow", 3.2, (80, 38, 11), tilt=90)


def calendar(s):                                             # the twelfth
    s.bent([(26, 20), (54, 0), (82, 20)], 1.9, "brown", z=-2); s.bead(54, 0, 5, "wood", .4, z=1); s.slab(cushion(10, 16, 98, 104, 9), lambda x, y: "red" if y < 42 else "white", 8, z=-1, edge="honey", th=4.6)
    s.sheet(cushion(24, 46, 84, 94, 3), "cloth", 2, z=13)
    s.bent("M34 60L42 54V86", 3.3, "brown", z=17); s.bent([(53, 61), (57, 54.5), (65, 53.5), (71, 59), (69, 67), (60, 77), (54, 85.4), (63, 85.6), (74, 85.4)], 3.3, "brown", z=17)


def music(s):                                                # a gramophone, its horn from the side
    s.slab(cushion(4, 80, 82, 108, 6), "honey", 9, z=0, edge="brown", th=3.8); s.disc(46, 77, 32, "brown", z=0, up=2, tilt=16, n=18, row=6.4); s.rod([(84, 94, 4), (97, 94, 4), (97, 100, 4)], 2.2, "wood"); s.rod([(97, 100, 6), (97, 107, 6)], 3.6, "red")
    s.tube([(30, 74), (15, 72), (8, 62), (12, 51), (25, 46)], [5, 5.4, 5.6, 5.8, 6.2], "yellow", z=[10, 10, 10, 10, 10], n=6, row=6)
    k = dict(turn=62, tilt=26); at = (58, 32, 8); s.rev([(37, -38), (29, -31), (20, -18), (13, 0), (8.6, 18), (6, 37)], "blue", at, n=16, inner="red", core=False, **k); s.hoop(37.5, -39, ("white", "yellow", "white"), 4.6, at, **k)


def weather(s):                                              # a sun with a cloud before it
    for i in range(12): t = 2 * math.pi * i / 12 + .13; a, b = (V(46 + r * math.cos(t), 44 + r * math.sin(t), 0) for r in (32, 49)); s.rod([a, b], [4.6, 3.6], "yellow", cut=True)
    s.disc(46, 44, 31, "yellow", z=0, up=9, n=16, row=7.4); s.hoop(31, 0, "honey", 4, (46, 44, 4), tilt=90)
    for x, y in ((56, 104), (73, 110), (90, 104)): s.bent([(x, 84), (x, y - 8)], .9, "brown", z=2); s.rod([(x, y - 9, 4), (x, y, 4)], [1.6, 5.4], "blue")
    s.slab(smooth([(44, 88), (36, 78), (44, 66), (54, 66), (60, 52), (76, 48), (90, 56), (93, 68), (104, 72), (106, 84), (96, 91), (70, 92), (44, 88)], 6), "white", 9, z=12, row=7.2, edge="white", th=3.6)


def settings(s):                                             # spanner and screwdriver
    a, b = (lambda q, t=t: tilted(q, t, (54, 54)) for t in (45, -45)); o = [(-19, -62), (-26, -47), (-21, -33), (-11, -23), (-11, 26), (-19, 36), (-21, 49), (-12, 61), (0, 65), (12, 61), (21, 49), (19, 36), (11, 26), (11, -23), (21, -33), (26, -47), (19, -62), (10, -61), (9.5, -47), (0, -40), (-9.5, -47), (-10, -61)]
    s.slab(a(smooth([(54 + x, 54 + y) for x, y in o + o[:1]], 6)), "blue", 6, z=0, lean=45, row=7, gap=10, edge="white", th=3.4); c = a([(54, 100)])[0]; s.sheet(oval(*c, 8, 8), hue("dark") * .5, .5, z=13); s.hoop(8.4, 0, "white", 3.2, (*c, 12.4), tilt=90)
    s.bent(b([(54, 60), (54, -4)]), 4.6, "steel", z=19, wet=1); s.sheet(b([(48.6, -2), (47, -12), (49, -17), (59, -17), (61, -12), (59.4, -2), (48.6, -2)]), "steel", 3, z=19, kind="glass")
    s.tube(b([(54, 58), (54, 74), (54, 92), (54, 112)]), [8, 12.5, 12, 12.5], lambda j, t, P: "yellow" if j in (1, 6) else "red", z=19, n=10, row=7); s.ball(*b([(54, 113)])[0], 11.6, "red", z=19, n=10, row=6)


def coffee(s):                                               # hot
    for x, q in ((40, 0), (58, 6)): s.bent([(x, 34 - q), (x + 8, 24 - q), (x - 3, 13 - q), (x + 6, 1 - q)], [3.6, 3.2, 1.8], "white", z=0)
    s.wrap([(74, 54), (92, 50), (102, 62), (96, 80), (74, 88)], 5, "honey", z=2, th=2.1); at = (46, 68, 0); s.rev([(33, -30), (36, -14), (36, 4), (31, 22), (24, 30), (12, 32)], bands("brown", "brown", "brown", "blue", "blue", "brown", "brown", "brown"), at, tilt=24, n=16, inner="brown"); M = frame(0, 24); q = M @ V(0, -23, 0) + at
    s.sheet(oval(q[0], q[1], 31, 31 * math.sin(math.radians(24))), "#4A2413", 1, z=q[2], kind="leather"); s.hoop(33.5, -31, "honey", 4.6, at, tilt=24)


def pets(s):                                                 # the cat is in
    s.rev([(5, -46), (22, -42), (37, -29), (45, -10), (47, 10), (45, 28), (41, 38)], lambda j, t, P: "honey" if P[1] > 34 else "green", (54, 56, -34), n=22); s.hoop(43, 40, "honey", 5, (54, 56, -30), tilt=10)
    s.sheet(oval(54, 64, 31, 31), hue("dark") * .5, 1, z=16.4, kind="cloth"); s.plait(np.c_[np.array(oval(54, 64, 32, 32, 60))[:-1], np.full(60, 16.)], 5, ("honey", "white", "honey"), closed=True)
    s.sheet(smooth([(28, 84), (40, 78), (54, 80), (70, 78), (80, 84), (72, 94), (54, 97), (36, 94), (28, 84)], 6), "red", 5, z=14)
    for z in (-1, 1): s.slab([(54 + z * 6, 50), (54 + z * 21, 36), (54 + z * 22, 60), (54 + z * 6, 50)], "white", 3, z=20, row=5, edge="white", th=2.4)
    s.rev([(22 * math.sin(t), -18 * math.cos(t)) for t in np.linspace(.12, math.pi - .12, 13)], "white", (54, 65, 12), n=14, row=6, curve=False, deep=.7)
    for z in (-1, 1): s.bead(54 + z * 9.4, 62, 5.2, "yellow", .5, z=25); s.bead(54 + z * 9.4, 62, 3.5, "dark", 1, z=28.4); s.bead(54 + z * 9.4 - 1.2, 60.8, 1, "cloth", 0, z=32); s.rod([(54 + z * 13, 87, 20), (54 + z * 13, 91, 21)], 5.4, "white")
    s.bead(54, 69.6, 2.8, "rose", .4, z=28); s.bent([(49.6, 74.4), (54, 76.2), (58.4, 74.4)], .8, "brown", z=30)


def maps(s):                                                 # a walker's pack
    at = (54, 64, 0); s.rod([(37, 50, -4), (30, -4, -8)], 8, "cloth"); s.rod([(34.2, 28, -4), (33.6, 23, -4)], 8.8, "red"); s.rod([(30, -4, -8), (29.8, -5.6, -8)], 4.4, "wood"); s.rod([(72, 50, -6), (82, -10, -10)], [3, 2.6], "wood"); s.bead(82.4, -12, 4.6, "brown", .4, z=-10)
    s.rev([(31, -34), (32, -18), (34, 0), (34, 20), (30, 33), (14, 37)], bands("green", "green", "green", "green", "honey", "green", "green", "green", "green"), at, tilt=20, n=18, inner="green"); s.hoop(31, -35, "honey", 5, at, tilt=20)
    for x in (38, 70): s.sheet(cushion(x - 4, 46, x + 4, 100, 2), "leather", 1.6, z=38, kind="leather"); s.rod([(x - 7, 74, 41), (x + 7, 74, 41)], 2.4, "wood")


def clock(s):                                                # ten past ten
    s.plait([(44, 12), (46, 0), (54, -5), (62, 0), (64, 12)], 3, "brown"); s.disc(54, 54, 41, "yellow", z=0, up=6, n=22, row=7.6); s.hoop(41, 0, ("brown", "honey", "brown"), 5.4, (54, 54, 2), tilt=90)
    for x, y in ((54, 23), (85, 54), (54, 85), (23, 54)): s.bead(x, y, 4.6, "brown", .5, z=8)
    s.rod([(54, 54, 15), (35, 42, 15)], [3.8, 3], "ink"); s.rod([(54, 54, 16), (78, 34, 16)], [3.4, 2.4], "ink"); s.bead(54, 54, 5.6, "red", .5, z=17)


def video(s):                                                # a projector
    for x in (28, 74): s.rod([(x, 88, -4), (x + (x - 51) * .22, 106, -4)], 3.6, "wood")
    for x, y, r in ((27, 21, 20), (70, 17, 22)): s.disc(x, y, r, "yellow", z=-4, up=3, n=12, row=6.6); s.hoop(r, 0, "honey", 4, (x, y, -3), tilt=90); s.bead(x, y, 4.6, "brown", .5, z=2)
    s.slab(cushion(12, 42, 84, 94, 9), "brown", 11, z=0, edge="honey", th=4.2); s.tube([(82, 66), (92, 65), (101, 64)], [9, 10, 12.4], "blue", z=2, n=8, row=6.4); s.hoop(12.4, 0, "white", 3.4, (103, 64, 2), turn=90, tilt=8); s.bead(28, 68, 4.4, "red", .5, z=12); s.bead(42, 68, 4.4, "yellow", .5, z=12)


def files(s):                                                # two trays with papers
    for x in (9, 99): s.rod([(x, 20, -6), (x, 104, -6)], 4, "brown", cut=True)
    s.sheet(tilted(cushion(20, 2, 78, 40, 2), -3, (50, 20)), "cloth", 1.5, z=-8); s.sheet(tilted(cushion(34, 9, 92, 40, 2), 3, (60, 20)), "sky", 1.5, z=-5); s.slab(cushion(2, 26, 106, 54, 6), "green", 8, z=0, row=7.4, edge="white", th=4.2)
    s.sheet(tilted(cushion(18, 60, 74, 90, 2), 2, (46, 76)), "yellow", 1.5, z=-8); s.sheet(tilted(cushion(30, 66, 90, 90, 2), -2, (60, 78)), "cloth", 1.5, z=-5); s.slab(cushion(2, 80, 106, 108, 6), "green", 8, z=0, row=7.4, edge="white", th=4.2)


def store(s):                                                # a bushel for sale
    at = (54, 70, 0); [s.apple(x, y, r, c, z) for x, y, r, c, z in ((34, 36, 12, "red", -14), (56, 28, 12.5, "yellow", -16), (77, 37, 12, "red", -14), (25, 47, 11, "red", 0), (45, 44, 12.5, "red", 4), (66, 45, 12.5, "red", 4), (84, 48, 11, "yellow", 0))]
    s.rev([(41, -22), (40, -8), (36, 8), (31, 22), (14, 27)], bands("honey", "honey", "red", "honey", "honey", "honey"), at, tilt=24, n=20, inner="honey"); s.hoop(41, -23, ("honey", "white", "honey"), 5, at, tilt=24)
    s.bent([(70, 64), (76, 72), (82, 78)], 1, "brown", z=42); s.sheet(tilted([(80, 72), (104, 72), (104, 102), (80, 102), (73, 87), (80, 72)], 62, (88, 88)), "cloth", 1.8, z=42); s.bent(tilted([(84, 82), (100, 82)], 62, (88, 88)), 1.4, "red", z=45); s.bent(tilted([(84, 92), (96, 92)], 62, (88, 88)), 1.4, "red", z=45)


def notes(s):                                                # a thick pencil
    a, b = V(94, 14), V(38, 70); d = unit(b - a); s.ball(*(a - d * 2), 12, "red", z=0, n=8, row=6); s.tube([tuple(a), tuple((a + b) / 2), tuple(b)], 13, lambda j, t, P: "white" if j in (1, 2) else "yellow", z=0, n=10, row=7.4)
    q = b + d * 27; s.rod([(*(b - d), 0), (*(b + d * 18), 0)], [12.6, 5.2], "wood", vary=.02); s.rod([(*(b + d * 17), 0), (*q, 0)], [5.6, 1.4], "ink"); s.bent([(6, 104), (18, 99), (30, 105), (44, 100), (58, 105), (74, 101)], 2, "ink", z=-6)


def calculator(s):                                           # scales
    s.rev([(5, -8), (7, 0), (14, 6), (24, 10), (25, 13)], "brown", (54, 96, -4), tilt=16, n=12, row=6); s.hoop(25, 14, "honey", 3.6, (54, 96, -4), tilt=16); s.wrap([(54, 92), (54, 56), (54, 14)], 4.4, "brown", z=0, th=2); s.rod([(9, 25, 5), (54, 18, 5), (99, 11, 5)], [3, 4.4, 3], "wood"); s.bead(54, 14, 6.4, "yellow", .5, z=6)
    for x, y, Y in ((10, 25, 80), (98, 11, 66)):
        [s.rod([(x, y, 4), (x + v, Y - 5 + w, z)], 1, "brown") for v, w, z in ((-19, 0, 0), (19, 0, 0), (0, 5, 18))]; at = (x, Y, 0); s.rev([(20, -6), (17, 3), (8, 9)], "blue", at, tilt=26, n=14, row=6.2, inner="blue"); s.hoop(20.4, -7, "honey", 3.8, at, tilt=26)
    s.apple(10, 66, 11, "red", 2); s.rod([(91, 60, 4), (91, 50, 4)], 6, "yellow"); s.rod([(104, 60, 4), (104, 54, 4)], 5, "yellow")


def games(s):                                                # rings on a peg
    for q in ([(6, 100), (102, 90)], [(8, 86), (100, 106)]): s.rod([(*q[0], -8), (*q[1], -8)], 5.4, "wood", cut=True)
    s.rod([(54, 96, 0), (54, 2, 0)], [5.4, 4.6], "wood"); s.bead(54, 0, 7, "wood", .4, z=0)
    for r, y, c, x, u in ((37, 84, "blue", 54, 0), (31, 66, "yellow", 55, 5), (25, 48, "red", 53, -9)): s.hoop(r, 0, c, 7.4, (x, y, 0), tilt=24, turn=u)


def health(s):                                               # look after yourself
    s.plait([(46, 22), (42, 4), (54, -8), (66, 4), (62, 22)], 3.2, "brown"); s.slab(heart(54, 54, 50), "red", 13, z=0, edge="white", th=5, r=24)
    s.bent([(40, 80), (52, 62), (68, 42)], 1.8, "green", z=17)
    for x, y, t in ((47, 70, -120), (54, 60, 20), (54, 59, -115), (62, 50, 15), (62, 49, -110), (70, 40, -50)): s.sheet(tilted(smooth([(x, y), (x + 6, y - 5), (x + 15, y), (x + 6, y + 5), (x, y)], 6), t, (x, y)), "green", 2, z=17.5, kind="leather")


def contacts(s):                                             # a round box with everyone's name
    s.disc(60, 28, 36, "blue", z=-26, up=5, tilt=66, turn=10, n=18, row=7.2); s.hoop(36, 0, "honey", 4.4, (60, 28, -26), tilt=66, turn=10)
    for x, y, c, t in ((38, 30, "yellow", -7), (54, 26, "cloth", 2), (70, 32, "red", 8)): s.sheet(tilted(cushion(x - 12, y, x + 12, y + 44, 3), t, (x, y + 30)), c, 1.5, z=-6 + (x == 54) * -3); s.bead(x + t * .1, y + 9, 3.2, "ink", .3, z=-4); s.bent([(x - 6, y + 19), (x, y + 14), (x + 6, y + 19)], 1.6, "ink", z=-3)
    at = (54, 76, 0); s.rev([(37, -20), (37.5, -6), (37, 10), (34, 22), (16, 26)], bands("blue", "blue", "honey", "blue", "blue", "blue"), at, tilt=22, n=18, inner="blue"); s.hoop(37.5, -21, "honey", 4.6, at, tilt=22)


def wallet(s):                                               # a clutch
    s.sheet(tilted(cushion(20, 16, 84, 56, 2), -4, (52, 36)), "green", 1.6, z=-8); s.sheet(oval(80, 28, 12, 12), "yellow", 3, z=-6, kind="glass"); s.slab(cushion(0, 32, 108, 98, 14), "brown", 11, z=0, edge="yellow", th=4.4)
    s.sheet(smooth([(4, 30), (54, 26), (104, 30), (104, 44), (84, 58), (62, 64), (54, 65), (46, 64), (24, 58), (4, 44), (4, 30)], 6), "leather", 3, z=12, kind="leather"); s.sheet(cushion(48, 58, 60, 80, 3), "leather", 2, z=14, kind="leather"); s.rod([(40, 72, 17), (68, 72, 17)], 3.8, "wood", cut=True)


def bank(s):                                                 # put by for later
    s.sheet(oval(54, -4, 17, 17), "yellow", 3, z=-2, kind="glass"); s.sheet(oval(54, -4, 11.4, 11.4), "#D9992A", 1, z=1.4, kind="glass"); at = (54, 66, 0)
    s.rev([(28, -34), (34, -22), (38, -4), (37, 14), (31, 30), (15, 36)], bands("green", "green", "white", "green", "green", "white", "green", "green", "green", "green"), at, tilt=14, n=18); s.rev([(4, -14), (16, -12), (26, -6), (31, 1)], "white", (54, 32, 4), tilt=24, n=16, row=6.6); s.hoop(31, 2, "honey", 4.8, (54, 32, 4), tilt=24)
    s.sheet(cushion(38, 14.6, 70, 19, 2), hue("dark") * .5, .6, z=22)


def shopping(s):                                             # a full bag
    for x, t in ((66, 6), (73, 14), (79, 24)): s.rod([(62, 44, -4), (x, 10, -6), (x + t, -14, -6)], [4.2, 5, 2.6], ["white"] * 1 + ["green"] * 2)
    s.rod([(34, 48, -6), (24, 2, -8)], [9.6, 8], "#D8923E"); [s.rod([(23.5 + i * 2.2, 8 + i * 10, 1), (33 + i * 2.2, 4 + i * 10, 1)], 1.5, "cloth") for i in range(3)]
    at = (54, 74, 0); s.wrap([(28, 50), (32, 24), (54, 14), (76, 24), (80, 50)], 3, "leather", z=[14, 12, 10, 12, 14], th=1.7); s.rev([(38, -26), (40, -10), (40, 8), (36, 24), (18, 29)], bands("blue", "blue", "blue", "white", "blue", "blue", "blue", "blue"), at, tilt=20, n=18, deep=.62, inner="blue"); s.hoop(38.5, -27, "white", 4.8, at, tilt=20, deep=.62)


def food(s):                                                 # fresh rolls
    at = (54, 72, 0)
    for x, y, t, z in ((34, 34, -24, -8), (76, 34, 20, -8), (55, 40, -4, 6)):
        s.sheet(tilted(oval(x, y, 21, 14.5), t, (x, y)), "#D58F3B", 11, z=z, kind="leather", r=14); [s.bent(tilted([(x + v - 4, y - 7), (x + v + 1, y), (x + v - 2, y + 7)], t, (x, y)), 1.5, "cloth", z=z + 10.6) for v in (-8, 1, 10)]
    s.rev([(37, -18), (37, -6), (33, 8), (26, 17), (12, 20)], "honey", at, tilt=26, n=20, wide=1.28, inner="honey"); s.hoop(37, -19, ("white", "honey", "white"), 5, at, tilt=26, wide=1.28)
    s.sheet(smooth([(14, 64), (34, 71), (54, 73), (76, 70), (94, 63), (86, 80), (72, 78), (56, 96), (40, 80), (24, 82), (14, 64)], 4), "cloth", 1.6, z=39); s.bent([(24, 75), (40, 76), (56, 90), (72, 74), (86, 74)], 1.1, "red", z=41)


def flights(s):                                              # a balloon
    c = lambda j, t, P: ("red", "white", "red", "yellow")[int(t * 16 + 1000) % 4]; s.rev([(5, -44), (20, -40), (34, -28), (40, -10), (37, 8), (26, 24), (15, 35), (11, 41)], c, (54, 34, 0), n=16, row=7.6); s.hoop(12, 41, "honey", 3.4, (54, 34, 0), tilt=8)
    for a, b in ((44, 43), (64, 65), (50, 50), (58, 58)): s.rod([(a, 74, 6), (b, 92, 6)], 1, "brown")
    at = (54, 100, 0); s.rev([(13, -8), (12.6, 0), (10, 8), (4, 10)], "brown", at, tilt=18, n=10, row=6, inner="brown"); s.hoop(13.4, -9, "honey", 3.6, at, tilt=18)


def travel(s):                                               # a trunk
    s.wrap([(38, 24), (40, 10), (54, 6), (68, 10), (70, 24)], 3.4, "brown", z=0, th=1.8); s.slab(cushion(0, 22, 108, 100, 10), "honey", 13, z=0, edge="brown", th=5); s.plait([(4, 48, 14), (54, 48, 15), (104, 48, 14)], 3.4, "brown")
    for x in (26, 82): s.sheet(cushion(x - 6, 21, x + 6, 101, 3), "leather", 2, z=16, kind="leather"); s.sheet(cushion(x - 9, 54, x + 9, 68, 3), "yellow", 2, z=18, kind="glass"); s.sheet(cushion(x - 5, 57.6, x + 5, 64.4, 1.4), "leather", 1, z=20, kind="leather")


def car(s):                                                  # a small motor car
    s.slab(smooth([(-2, 78), (-2, 58), (8, 50), (24, 46), (34, 24), (50, 18), (72, 19), (84, 28), (92, 46), (108, 52), (111, 66), (110, 78), (-2, 78)], 5), lambda x, y: "white" if 56 < y < 63 else "green", 10, z=0, row=7.4, edge="honey", th=4.2)
    s.sheet(smooth([(35, 44), (42, 28), (55, 25), (55, 44), (35, 44)], 5), "sky", 1.6, z=14.6, kind="glass"); s.sheet(smooth([(61, 44), (61, 25), (74, 27), (83, 44), (61, 44)], 5), "sky", 1.6, z=14.6, kind="glass")
    for x in (24, 86): s.disc(x, 82, 16, "brown", z=11, up=3, n=10, row=6); s.hoop(16, 0, "ink", 4.8, (x, 82, 12), tilt=90); s.bead(x, 82, 4.4, "yellow", .5, z=15)
    s.bead(0, 62, 5, "yellow", .8, z=9); s.bead(109, 60, 3.6, "red", .8, z=9)


def train(s):                                                # an engine, going left
    k = dict(turn=-90, tilt=8); s.rev([(17, -38), (17.4, -10), (17.4, 14), (17, 36)], bands("red", "red", "red", "yellow", "red", "red", "red", "yellow", "red", "red", "red"), (42, 56, 0), n=16, row=7.2, **k); s.hoop(17, -39, "honey", 4.2, (42, 56, 0), **k)
    s.rev([(10.4, -14), (8, -8), (6.4, 0), (7, 12)], "brown", (18, 30, 0), tilt=14, n=10, row=6, inner="brown"); s.hoop(10.6, -15, "honey", 3.2, (18, 30, 0), tilt=14); s.ball(43, 37, 8, "yellow", z=2, n=8, row=5.4)
    s.slab(cushion(64, 20, 102, 82, 4), "blue", 9, z=2, row=7, edge="honey", th=3.8); s.sheet(cushion(73, 32, 94, 52, 3), hue("dark") * .6, .8, z=16); s.plait([(58, 17, 8), (83, 11, 9), (109, 17, 8)], 4.6, "brown"); s.rod([(2, 82, 8), (104, 82, 8)], 4, "brown"); s.rod([(4, 82, 10), (-8, 97, 10)], [4, 2.4], "brown")
    for x, r in ((20, 11), (46, 11), (84, 16)): s.disc(x, 98 - r, r, "honey", z=13, up=2, n=8, row=5.6); s.hoop(r, 0, "red", 3.6, (x, 98 - r, 14), tilt=90); s.bead(x, 98 - r, 3.2, "ink", .5, z=16)


def fitness(s):                                              # a boxing glove
    s.slab(cushion(32, 78, 82, 110, 6), "white", 11, z=0, edge="white", th=4)
    s.slab(smooth([(32, 82), (24, 62), (17, 40), (20, 16), (36, 0), (58, -4), (80, 2), (92, 18), (92, 42), (86, 62), (82, 82), (56, 85), (32, 82)], 6), "red", 17, z=0, r=30, edge="red", th=4)
    s.slab(smooth([(26, 74), (8, 58), (2, 36), (10, 22), (22, 26), (32, 44), (46, 56), (46, 70), (26, 74)], 6), "red", 9, z=13, lean=50, row=7, edge="red", th=3.6)
    for i in range(3): s.rod([(47, 86 + i * 8, 15), (68, 90 + i * 7, 15)], 1.7, "ink"); s.rod([(68, 86 + i * 8, 16), (47, 90 + i * 7, 16)], 1.7, "ink")


def news(s):                                                 # the round with the papers
    s.wrap([(20, 54), (22, 18), (54, -4), (86, 18), (88, 54)], 4, "brown", z=[0, -4, -6, -4, 0], th=2)
    for x, y, t, z in ((34, 24, -14, -8), (74, 22, 13, -10), (54, 14, 1, 0)):
        a, b = tilted([(x, y), (x, 60)], t, (x, 60)); s.rod([(*a, z), (*b, z)], 9.4, "cloth", vary=.03); d = unit(b - a); e = a - d * 1.4; s.bead(*e, 8.4, "white", 0, z=z - 1); s.bent(oval(*(e + V(0, -1.2)), 4.4, 3, 24)[2:22], .9, "ink", z=z + 7); [s.rod([(*(a + d * v + V(-5.4, 0)), z + 8.6), (*(a + d * v + V(w, 0)), z + 8.6)], 1.2, "ink") for v, w in ((9, 5), (15, 5), (21, 1))]
    at = (54, 76, 0); s.rev([(35, -24), (37, -8), (36, 8), (30, 22), (14, 27)], bands("blue", "blue", "white", "blue", "blue", "blue", "blue"), at, tilt=22, n=18, inner="blue"); s.hoop(35.5, -25, ("white", "blue", "white"), 5, at, tilt=22)


def books(s):                                                # two books
    for t, at, c, e, z in ((-9, (38, 50), "blue", "white", -10), (10, (66, 60), "red", "honey", 6)):
        x, y = at; q = lambda d: tilted(d, t, at); s.sheet(q(cushion(x - 24, y - 36, x + 33, y + 43, 3)), "cloth", 5, z=z - 8); s.slab(q(cushion(x - 29, y - 42, x + 28, y + 38, 4)), c, 6, z=z, lean=t, row=7.2, edge=e, th=3.8); s.plait(np.c_[q([(x - 17, y - 40), (x - 17, y), (x - 17, y + 36)]), np.full(3, z + 8)], 3, e)
    s.sheet(tilted([(74, 92), (83, 92), (83, 114), (78.5, 108), (74, 114), (74, 92)], 10, (66, 60)), "yellow", 1.4, z=0)


def recorder(s):                                             # a microphone
    s.rev([(5, -8), (7, -2), (16, 4), (26, 9), (27, 13)], "brown", (54, 94, -4), tilt=18, n=14, row=6); s.hoop(27, 14, "honey", 3.8, (54, 94, -4), tilt=18); s.rod([(54, 92, 0), (54, 74, 0)], 4, "wood"); s.bent([(27, 34), (28, 60), (54, 74), (80, 60), (81, 34)], 3.8, "wood", z=-4); [s.bead(x, 38, 5.4, "red", .5, z=0) for x in (27, 81)]
    s.rev([(5, -38), (15, -34), (21, -24), (22, -10), (22, 8), (18, 20), (6, 25)], lambda j, t, P: "yellow" if P[1] < 36 else "brown", (54, 34, 6), n=14, row=7); s.hoop(22, 0, "white", 4.4, (54, 37, 6), tilt=10)


def podcasts(s):                                             # headphones
    s.wrap([(13, 62), (10, 34), (26, 8), (54, -2), (82, 8), (98, 34), (95, 62)], 5.4, "honey", z=0, th=2.3)
    for z in (-1, 1): x = 54 + z * 41; s.slab(smooth(oval(x, 74, 17, 25), 2), "green", 12, z=4, row=7.2, edge="white", th=4.6); s.slab(smooth(oval(x - z * 15, 74, 7, 21), 2), "brown", 6, z=-4, row=6.6, edge="brown", th=3); s.bead(x, 74, 4.6, "yellow", .5, z=16)


def radio(s):                                                # the round radio
    s.rod([(80, 26, -6), (100, -10, -8)], [2.2, 1.4], "wood"); s.bead(100.4, -11, 3.6, "yellow", .5, z=-8); [s.rod([(x, 88, -4), (x + (x - 54) * .16, 104, -4)], 4.2, "wood") for x in (28, 80)]
    s.slab(cushion(0, 20, 108, 94, 30), "red", 12, z=0, edge="honey", th=5); s.disc(37, 57, 23, "honey", z=12, up=3, n=14, row=6.4); s.hoop(23, 0, "white", 4, (37, 57, 13), tilt=90)
    s.sheet(cushion(67, 38, 97, 56, 4), "cloth", 1.8, z=16.6); s.rod([(78, 41, 20), (81, 53, 20)], 1.5, "red"); [s.bead(x, 73, 5.8, "yellow", .5, z=14) for x in (73, 91)]


def tv(s):                                                   # the evening programme
    s.rod([(54, 20, -6), (34, -8, -6)], [2.4, 1.5], "wood"); s.rod([(54, 20, -6), (76, -8, -6)], [2.4, 1.5], "wood"); [s.rod([(x, 84, -4), (x + (x - 54) * .2, 106, -4)], [4, 3], "wood") for x in (22, 86)]
    s.slab(cushion(-2, 18, 110, 90, 10), "yellow", 11, z=0, edge="brown", th=5); s.sheet(cushion(8, 28, 78, 80, 9), "sky", 3, z=14.4, kind="glass"); s.sheet(smooth([(9, 72), (24, 60), (40, 66), (58, 54), (77, 62), (77, 74), (70, 79), (16, 79), (9, 72)], 6), "green", 1.4, z=16.4); s.sheet(oval(28, 43, 7.4, 7.4), "red", 1.2, z=17)
    [s.bead(93, y, 5.4, "red" if y < 50 else "brown", .5, z=12) for y in (40, 58)]


def translate(s):                                            # two boards on sticks
    for x, y, c, t, z in ((78, 38, "blue", 12, -8), (32, 48, "red", -10, 8)):
        a, b = tilted([(x, y + 26), (x, y + 66)], t, (x, y)); s.rod([(*a, z), (*b, z)], 4.6, "wood", cut=True); s.disc(x, y, 33, c, z=z, up=4, n=20, row=7); s.hoop(33, 0, "honey", 4.4, (x, y, z + 1), tilt=90); s.sheet(oval(x, y, 21, 21), "cloth", 1.8, z=z + 8.6)
    q = lambda d, r=2.7: s.bent(d, r, "ink", z=20); q([(20, 60), (26, 47), (32, 34)]); q([(32, 34), (38, 47), (44, 60)]); q([(24.6, 52), (32, 52), (39.4, 52)])
    q = lambda d, r=2.3: s.bent(d, r, "ink", z=4); q([(77, 21.6), (78.6, 24), (80, 26.4)]); q([(63, 30.6), (78, 30), (93, 29.4)]); q([(86, 32), (80, 44), (64, 54)]); q([(70, 32), (77, 44), (93, 54)])


def school(s):                                               # a cap with a tassel
    at = (54, 62, 0); s.rev([(30, -14), (31, 0), (32, 14), (31, 20)], "blue", at, tilt=14, n=16, row=7); s.hoop(32, 20, "yellow", 4.4, at, tilt=14)
    s.slab([(54, 4), (114, 34), (54, 66), (-6, 34), (54, 4)], "blue", 4, z=22, lean=28, row=7.6, edge="white", th=4.4); s.bead(54, 34, 5, "yellow", .5, z=28)
    s.bent([(54, 34), (78, 36), (99, 46), (101, 66)], 1.9, "yellow", z=[29, 30, 28, 24]); s.bead(101, 69, 5, "yellow", .5, z=24); [s.bent([(101 + v * .3, 72), (101 + v * .8, 84), (101 + v, 98)], 1.8, "yellow", z=24 - abs(v) * .3) for v in (-7, -3.5, 0, 3.5, 7)]


def drawing(s):                                              # an easel
    s.rod([(54, 0, -14), (54, 100, -16)], 3.4, "wood"); [s.rod([(54 + z * 5, -4, -8), (54 + z * 40, 112, -6)], [3.4, 4.2], "wood", cut=True) for z in (-1, 1)]; s.slab(cushion(4, 14, 104, 82, 5), "honey", 5, z=0, row=7.4, edge="red", th=4.4)
    s.sheet(cushion(18, 26, 90, 70, 2), "cloth", 1.6, z=9.6); s.sheet(smooth([(19, 62), (54, 58), (89, 62), (89, 69), (19, 69), (19, 62)], 4), "sky", .8, z=11); s.apple(54, 51, 13, "red", 8, leaf=True); s.plait([(0, 88, 9), (54, 89, 10), (108, 88, 9)], 4.4, "brown")


def recipes(s):                                              # a pot, its lid, a wooden spoon
    a, b = (76, 52), (97, 3); s.rod([(*a, -16), (*b, -16)], [3, 3.6], "wood"); s.sheet(smooth(tilted(oval(99, -4, 9.5, 14), 23, (99, -4)), 2), "wood", 5, z=-18, kind="wood"); at = (54, 76, 0)
    for z in (-1, 1): s.plait([(54 + z * 36, 66, 4), (54 + z * 50, 63, 4), (54 + z * 51, 78, 4), (54 + z * 36, 81, 4)], 4.2, "honey")
    s.rev([(37, -16), (38.5, -2), (38, 14), (33, 25), (16, 28)], bands("red", "red", "red", "white", "red", "red", "red"), at, tilt=16, n=20); s.rev([(4, -14), (18, -12), (30, -6), (38, 2), (39, 7)], "honey", (54, 48, 14), tilt=18, n=18, row=7.2); s.hoop(39.4, 8, "white", 4.8, (54, 48, 14), tilt=18); s.bead(54, 30, 7.6, "red", .4, z=22)


def tickets(s):                                              # a show tent
    c = lambda j, t, P: ("red", "white")[int(t * 18 + 1000) // 1 % 2]; at = (54, 60, 0); s.rod([(54, 0, 0), (54, -18, 0)], 2, "wood"); s.sheet([(55, -19), (80, -12), (55, -4), (55, -19)], "yellow", 1.8, z=0)
    s.rev([(39, -4), (39.4, 16), (39, 40)], c, at, tilt=10, n=18); s.rev([(3, -62), (9, -48), (20, -30), (33, -15), (46, -5)], c, at, tilt=10, n=18, row=7.6); s.hoop(46, -4, "yellow", 5, at, tilt=10); s.sheet([(54, 66), (72, 104), (36, 104), (54, 66)], hue("dark") * .55, 1, z=40); s.plait([(35, 104, 42), (44, 86, 42), (54, 66, 42), (64, 86, 42), (73, 104, 42)], 3.2, "yellow")


def flashlight(s):                                           # a lantern
    s.plait([(40, 8), (42, -10), (54, -17), (66, -10), (68, 8)], 3.4, "brown"); s.sheet(oval(54, 56, 25, 28), "#FFD25E", 8, z=15, kind="glass"); s.sheet(smooth([(54, 36), (63, 54), (60, 68), (54, 72), (48, 68), (45, 54), (54, 36)], 6), "#FFF4C4", 3, z=22.4, kind="glass")
    for a in (-78, -46, -15, 15, 46, 78): x, z = math.sin(math.radians(a)), math.cos(math.radians(a)); s.bent([(54 + x * 23, 24), (54 + x * 35, 44), (54 + x * 36, 62), (54 + x * 27, 88)], 2.9, "honey", z=[z * 23, z * 34, z * 35, z * 27])
    at = (54, 20, 0); s.rev([(5, -18), (15, -13), (25, -3), (29, 7)], "brown", at, tilt=8, n=14, row=6.6); s.hoop(29, 8, "white", 4.4, at, tilt=8); at = (54, 92, 0); s.rev([(28, -7), (29, 2), (26, 12), (12, 15)], "brown", at, tilt=8, n=14, row=6.4); s.hoop(28.4, -8, "white", 4.4, at, tilt=8); s.plait([(54 + 36 * math.sin(t), 56 + 3 * math.cos(t), 37 * math.cos(t)) for t in np.linspace(-1.5, 1.5, 30)], 3, "honey")


def compass(s):                                              # which way
    s.sheet(np.r_[smooth([(38, 22), (34, 0), (54, -16), (74, 0), (70, 22)], 10), smooth([(62, 22), (65, 4), (54, -7), (43, 4), (46, 22)], 10)], "leather", 2, z=-6, kind="leather"); s.disc(54, 62, 40, "white", z=0, up=4, n=22, row=7.4); s.hoop(40, 0, "red", 6, (54, 62, 2), tilt=90)
    for a in range(4): s.bead(54 + 31 * math.sin(a * math.pi / 2), 62 - 31 * math.cos(a * math.pi / 2), 3.2, "blue", .5, z=7)
    q = lambda d: tilted(d, 36, (54, 62)); s.sheet(q([(54, 32), (62.6, 62), (45.4, 62), (54, 32)]), "red", 3.4, z=10, kind="glass"); s.sheet(q([(54, 92), (62.6, 62), (45.4, 62), (54, 92)]), "ink", 3.4, z=10, kind="glass"); s.bead(54, 62, 4.8, "yellow", .6, z=13)


def scanner(s):                                              # a parcel with its bars
    at = (54, 62, 0); s.rev([(35, -30), (36, -10), (36, 14), (35, 38), (20, 44)], "brown", at, tilt=16, n=18); s.rev([(4, -8), (20, -7), (34, -3), (38, 5), (38, 11)], "honey", (54, 27, 15), tilt=22, n=18, row=7.4); s.hoop(38.4, 12, "white", 4.4, (54, 27, 15), tilt=22); s.plait([(48, 17, 23), (50, 7, 27), (54, 4, 27), (58, 7, 27), (60, 17, 23)], 2.8, "red")
    s.sheet(cushion(26, 56, 82, 96, 3), "cloth", 2, z=43); [s.rod([(x, 63, 46.4), (x, 89, 46.4)], r, "ink", vary=.02) for x, r in ((33, 2.6), (40, 1.3), (46, 2.6), (54, 1.4), (60, 1.4), (67, 2.8), (75, 1.6))]


def passwords(s):                                            # a large key
    s.wrap([(42, 46), (70, 74), (100, 104)], 5.4, "honey", z=0, th=2.4); s.wrap([(84, 90), (100, 74)], 4.6, "blue", z=0, th=2.2); s.wrap([(70, 76), (82, 64)], 4.6, "blue", z=0, th=2.2); s.plait([(28 + 23 * math.cos(t), 30 + 23 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 80)[:-1]], 8.6, ("honey", "blue", "honey"), closed=True)
    s.bent([(10, 40), (2, 62), (10, 84), (18, 98)], 1.4, "brown", z=2); [s.bead(x, y, r, c, .5, z=3) for x, y, r, c in ((3, 60, 6, "red"), (5, 74, 7, "yellow"), (12, 89, 8, "red"))]


def security(s):                                             # a gate, shut
    s.slab(cushion(10, 26, 98, 98, 2), "brown", 3, z=0, row=8.6, gap=17, edge=False); [s.rod([(x, 112, 3), (x, 6, 3)], [6.4, 5.8], "green", cut=True) for x in (6, 102)]; [s.rod([(x, 106, 0), (x, 16 + v, 0)], 3.4, "honey", cut=True) for x, v in ((25, 0), (42, -5), (59, -6), (76, -3), (90, 1))]
    s.rod([(-6, 44, 13), (114, 44, 13)], 5.6, "wood", cut=True); [s.sheet(cushion(x - 5, 34, x + 5, 54, 2), "leather", 1.6, z=18, kind="leather") for x in (22, 86)]
    s.bent([(43, 62), (43, 48), (54, 40), (65, 48), (65, 62)], 3, "steel", z=20, wet=1); s.disc(54, 74, 18, "yellow", z=17, up=4, n=12, row=6.2); s.hoop(18, 0, "honey", 4, (54, 74, 18), tilt=90); s.bead(54, 71, 4.4, "ink", .3, z=21); s.rod([(54, 72, 23), (54, 82, 23)], [2, 3], "ink")


def assistant(s):                                            # ring, and it comes
    s.plait([(44, 12), (44, -8), (54, -15), (64, -8), (64, 12)], 3.8, "brown"); s.bead(54, 98, 8.4, "brown", .5, z=2); at = (54, 54, 0)
    s.rev([(6, -42), (18, -37), (25, -22), (27, -2), (32, 18), (43, 32)], bands("yellow", "yellow", "yellow", "yellow", "white", "yellow"), at, tilt=-4, n=18); s.hoop(43, 32, "honey", 5.4, at, tilt=-4)
    for z in (-1, 1): s.sheet(smooth([(54, 18), (54 + z * 14, 6), (54 + z * 32, 6), (54 + z * 31, 24), (54 + z * 14, 27), (54, 20)], 6), "blue", 6, z=22); s.sheet([(54, 20), (54 + z * 22, 46), (54 + z * 14, 47), (54 + z * 10, 54), (54, 20)], "blue", 2.4, z=26)
    s.bead(54, 18, 6.4, "blue", 0, z=30)


def search(s):                                               # it sees everything
    s.bent([(-4, 98), (30, 94), (70, 96), (112, 88)], [5, 5.6, 4], "wood", z=-4, cut=True); [s.sheet(tilted(smooth([(x, y), (x + 7, y - 6), (x + 18, y), (x + 7, y + 6), (x, y)], 6), t, (x, y)), "green", 2.4, z=0, kind="leather") for x, y, t in ((98, 88, -60), (8, 95, 70))]
    s.rev([(12, -44), (26, -36), (33, -18), (34, 4), (30, 24), (20, 38), (8, 43)], "brown", (54, 50, 0), n=18); s.slab(smooth(oval(54, 72, 20, 21), 2), "white", 5, z=34, row=6.8, edge="honey", th=3)
    for z in (-1, 1): s.rod([(54 + z * 18, 12, 14), (54 + z * 31, -4, 10)], [6.6, 2], "brown"); x = 54 + z * 15.4; s.disc(x, 32, 14, "white", z=33, up=2.4, n=10, row=5.2); s.hoop(14, 0, "yellow", 4, (x, 32, 33), tilt=90); s.bead(x, 32, 7.4, "ink", 1, z=33); s.bead(x - 2.4, 29, 2, "cloth", .4, z=39); s.slab(smooth([(54 + z * 31, 34), (54 + z * 42, 52), (54 + z * 38, 78), (54 + z * 27, 86), (54 + z * 26, 60), (54 + z * 31, 34)], 6), "honey", 5, z=20, lean=z * 74, row=6.6, edge="brown", th=3); [s.rod([(54 + z * 10 + v, 90, 22), (54 + z * 10 + v, 99, 18)], 2.4, "yellow") for v in (-4, 0, 4)]
    s.rod([(54, 38, 42), (54, 48, 42)], [4.6, 1.4], "yellow")


def downloads(s):                                            # let down on a rope
    s.rod([(18, -16, -6), (90, -16, -6)], 4.6, "wood", cut=True); s.disc(54, 0, 13, "honey", z=0, up=2, n=8, row=5.8); s.hoop(13, 0, "brown", 4, (54, 0, 1), tilt=90); s.bead(54, 0, 3.4, "ink", .5, z=4); s.rod([(67, 2, 0), (67, 32, 0)], 1.7, "cloth"); s.rod([(41, 2, 0), (41, 18, 0), (38, 30, 0)], 1.7, "cloth"); s.bead(67, 32, 5, "red", .5, z=0)
    for a, z in ((22, 2), (86, 2), (54, 26)): s.rod([(67, 34, 0), (a, 66 + z * .3, z)], 1.4, "cloth")
    s.sheet(tilted(cushion(28, 46, 54, 76, 3), -8, (41, 60)), "#D9A75E", 6, z=-10); s.sheet(tilted(cushion(56, 50, 80, 76, 3), 6, (68, 60)), "red", 6, z=-12); at = (54, 84, 0)
    s.rev([(35, -20), (36, -6), (34, 9), (28, 21), (13, 25)], bands("blue", "blue", "white", "blue", "blue", "blue"), at, tilt=22, n=18, inner="blue"); s.hoop(35.5, -21, "honey", 5, at, tilt=22)


def cloud(s):                                                # clean washing, white and soft
    for x, y, a, b, z in ((26, 38, 19, 16, -14), (54, 22, 24, 22, -16), (82, 36, 20, 17, -14), (40, 40, 20, 16, 0), (69, 41, 20, 16, 0), (18, 50, 13, 10, 4), (90, 50, 13, 10, 4)): s.sheet(smooth(oval(x, y, a, b, 14), 4), "#FFFDF6", 12, z=z, r=14)
    [s.bent(d, 1, "#C9D3DC", z=v) for d, v in (([(40, 20), (50, 14), (60, 16)], -3), ([(28, 40), (38, 34), (48, 37)], 12.6), ([(60, 40), (70, 35), (80, 40)], 12.6))]; at = (54, 76, 0)
    s.rev([(41, -24), (42, -8), (40, 8), (34, 21), (16, 26)], bands("blue", "blue", "white", "blue", "blue", "blue", "blue"), at, tilt=22, n=20, inner="blue"); s.hoop(41.4, -25, "honey", 5, at, tilt=22); [s.plait([(x - z * 1, 60, 6), (x + z * 11, 58, 6), (x + z * 11, 74, 6), (x - z * 1, 76, 6)], 3.4, "honey") for x, z in ((95, 1), (13, -1))]


def home(s):                                                 # a small round house
    s.rod([(80, 26, -10), (80, 0, -10)], 6.4, "red"); s.hoop(6.6, 0, "white", 2.8, (80, 0, -10), tilt=20); at = (54, 66, 0); s.rev([(34, -12), (35, 6), (35, 24), (33, 38)], "honey", at, tilt=6, n=18); s.rev([(4, -66), (14, -52), (27, -34), (39, -17), (49, -3)], "red", at, tilt=6, n=20, row=7.8); s.hoop(49, -2, "white", 5, at, tilt=6)
    s.sheet(np.r_[[(40, 105), (40, 84)], smooth([(40, 84), (43, 76), (50, 73), (57, 76), (60, 84)], 6), [(60, 105), (40, 105)]], "blue", 1.6, z=37.6); s.plait([(38, 105, 39.6), (38, 84, 39.6), (42, 74, 39.6), (50, 70, 39.6), (58, 74, 39.6), (62, 84, 39.6), (62, 105, 39.6)], 3, "brown"); s.bead(56, 92, 2.4, "yellow", .6, z=40); s.sheet(oval(77, 86, 8, 8), "#FFDD7A", 1.6, z=31.5, kind="glass"); s.plait([(77 + 8.6 * math.cos(t), 86 + 8.6 * math.sin(t), 33) for t in np.linspace(0, 2 * math.pi, 40)[:-1]], 2.6, "brown", closed=True)


def people(s):                                               # side by side
    for x, y, c, k, z in ((22, 62, "blue", .92, -8), (87, 62, "yellow", .92, -8), (54, 58, "red", 1.12, 8)):
        s.rev([(6 * k, -26 * k), (12 * k, -20 * k), (15 * k, -4 * k), (19 * k, 16 * k), (24 * k, 36 * k)], c, (x, y, z), tilt=2, n=12, row=6.8); s.hoop(24 * k, 36 * k, "white", 4, (x, y, z), tilt=2); s.hoop(7.4 * k, -25 * k, "white", 3, (x, y, z), tilt=6); s.bead(x, y - 40 * k, 14 * k, "#D9A468", .3, z=z)


def plants(s):                                               # tulips
    for x, X, y, c, z in ((40, 20, 22, "yellow", -8), (68, 88, 22, "yellow", -8), (54, 54, 6, "red", 0)):
        s.bent([(x, 66), ((x + X) / 2, 50), (X, y + 14)], 2.6, "green", z=z); s.slab(np.array([(X + u, y + v) for u, v in smooth([(-15, -15), (-7, -6), (0, -17), (7, -6), (15, -15), (16, 1), (10, 13), (0, 17), (-10, 13), (-16, 1), (-15, -15)], 5)]), c, 9, z=z, row=6, gap=9, edge="white" if c == "red" else "honey", th=2.8)
    for q in ([(46, 70), (28, 56), (14, 60), (4, 72), (24, 70), (46, 74)], [(62, 70), (80, 56), (94, 60), (104, 72), (84, 70), (62, 74)]): s.sheet(smooth(q + q[:1], 6), "green", 3, z=2, kind="leather")
    at = (54, 84, 0); s.rev([(34, -16), (32, -4), (28, 10), (23, 22), (12, 25)], bands("brown", "honey", "brown", "brown", "brown", "brown"), at, tilt=20, n=16, inner="brown"); s.hoop(34.4, -17, "honey", 5.2, at, tilt=20)


def sleep(s):                                                # a cradle
    for z, h in ((-14, 0), (24, 5)): s.bent([(4, 88 + h), (24, 99 + h), (54, 103 + h), (84, 99 + h), (104, 88 + h)], 3.6, "wood", z=z, cut=True)
    s.slab(smooth([(60, 60), (62, 34), (72, 16), (90, 10), (106, 20), (112, 42), (108, 64), (60, 60)], 6), "honey", 14, z=-6, lean=80, row=7.4, edge="white", th=4.2); s.sheet(smooth(oval(78, 53, 19, 9), 2), "cloth", 7, z=6); at = (54, 70, 0)
    s.rev([(38, -16), (38, -4), (34, 10), (27, 19), (12, 22)], "honey", at, tilt=20, n=20, wide=1.34, deep=.8, inner="honey"); s.hoop(38, -17, "white", 4.8, at, tilt=20, wide=1.34, deep=.8)
    s.sheet(smooth([(4, 52), (24, 45), (46, 45), (58, 52), (59, 72), (56, 88), (40, 86), (24, 84), (10, 76), (2, 64), (4, 52)], 5), "blue", 4, z=39); s.bent([(56, 54), (57, 72), (54, 85)], 2.6, "cloth", z=43); [s.bead(x, y, 2.6, "yellow", 0, z=42) for x, y in ((18, 58), (34, 56), (26, 70), (43, 70))]


def calm(s):                                                 # nothing to do
    s.bent([(30, 112), (92, 112)], 4, "wood", z=-20, cut=True); s.wrap([(94, 112), (106, 70), (100, 20), (78, -12), (54, -16)], 4.2, "brown", z=-14, th=2); s.rod([(54, -15, -10), (54, 6, -10)], 1.8, "ink"); s.rev([(5, -46), (20, -42), (33, -28), (39, -8), (39, 14), (32, 32), (18, 44), (6, 47)], "honey", (52, 52, -26), n=20)
    s.sheet(smooth([(52, 22), (72, 32), (80, 54), (72, 78), (52, 86), (32, 78), (24, 54), (32, 32), (52, 22)], 6), hue("dark") * .6, 1, z=18); s.plait([(52 + 29 * math.cos(t), 54 + 33 * math.sin(t), 18) for t in np.linspace(0, 2 * math.pi, 90)[:-1]], 5, ("white", "honey", "white"), closed=True)
    s.sheet(smooth(oval(52, 76, 23, 10), 2), "green", 8, z=18); s.sheet(tilted(cushion(38, 44, 66, 70, 7), -10, (52, 57)), "red", 7, z=19)


def sports(s):                                               # a racket and its ball
    m = (42, 38); q = lambda d: tilted(d, -42, m); a, b = 31, 37
    for k in (0, 1):                                         # the strings, over and under
        for i in range(-3, 4):
            u = i * 8.6; h = (b if k == 0 else a) * math.sqrt(1 - (u / (a if k == 0 else b)) ** 2); n = 48; v = np.linspace(-h, h, n); p = q([(m[0] + u, m[1] + w) if k == 0 else (m[0] + w, m[1] + u) for w in v]); s.rod([(*e, (1.3 if k == 0 else -1.3) * math.cos(math.pi * (w / 8.6 + i))) for e, w in zip(p, v)], 1.9, "cloth" if k == 0 else "white", vary=.03)
    for x in (-1, 1): s.rod([(*e, 1) for e in q([(m[0] + x * 17, m[1] + 31), (m[0] + x * 9, m[1] + 46), (m[0] + x * 2, m[1] + 58)])], [3.4, 3.8, 4], "red")
    s.plait([(*e, 2) for e in q([(m[0] + a * math.cos(t), m[1] + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 110)[:-1]])], 5.4, "red", closed=True); s.wrap([tuple(e) for e in q([(m[0], m[1] + 55), (m[0], m[1] + 72), (m[0], m[1] + 90)])], 5.6, "blue", z=2, th=2.4); s.ball(94, 24, 13, "yellow", z=4, n=10, row=5.6)


def work(s):                                                 # another draft
    g = np.random.default_rng(6)
    def ball(x, y, r, z):
        q = [(x + r * f_ * math.cos(t), y + r * f_ * math.sin(t)) for t, f_ in zip(np.linspace(0, 2 * math.pi, 12, False), g.uniform(.84, 1.08, 12))]; s.sheet(q + q[:1], "cloth", r * .8, z=z, r=r * .9)
        for _ in range(5): a, b = g.uniform(0, 6.3), g.uniform(-1, 1); p = V(x, y) + V(math.cos(a), math.sin(a)) * r * .72; e = V(x, y) + V(math.cos(a + 2 + b), math.sin(a + 2 + b)) * r * .4; s.rod([(*p, z + r * .42), (*((p + e) / 2 + g.normal(0, 1.4, 2)), z + r * .70), (*e, z + r * .66)], r * .05, "#B9AF9C", vary=0)
    ball(36, 24, 15, -14); ball(66, 18, 16, -16); ball(52, 34, 15, 0); at = (52, 68, 0); s.rev([(35, -34), (33, -16), (30, 4), (27, 24), (24, 36), (12, 39)], bands("green", "green", "green", "green", "brown", "green", "green", "green", "green", "green"), at, tilt=20, n=18, inner="green"); s.hoop(35.4, -35, "honey", 5.2, at, tilt=20); ball(92, 97, 13, 10)


def gifts(s):                                                # a present
    at = (54, 70, 0); s.rev([(36, -14), (36, 6), (36, 26), (34, 34)], "red", at, tilt=16, n=18); s.sheet(cushion(46, 40, 62, 112, 1), "yellow", 1.6, z=38); s.rev([(4, -10), (22, -9), (37, -5), (42, 3), (42, 11)], "red", (54, 48, 2), tilt=22, n=20, row=7.4); s.hoop(42.4, 12, "white", 5, (54, 48, 2), tilt=22)
    for z in (-1, 1): s.sheet(smooth([(54, 32), (54 + z * 14, 10), (54 + z * 36, 2), (54 + z * 44, 18), (54 + z * 30, 34), (54, 36)], 7), "yellow", 9, z=20); s.sheet(smooth([(54 + z * 14, 27), (54 + z * 24, 15), (54 + z * 35, 13), (54 + z * 31, 24), (54 + z * 14, 27)], 6), "#A66E1C", 1, z=28.4); s.sheet([(54, 34), (54 + z * 28, 60), (54 + z * 18, 60), (54 + z * 12, 68), (54, 34)], "yellow", 3, z=32)
    s.sheet(cushion(44, 23, 64, 43, 7), "yellow", 7, z=28)


def tasks(s):                                                # done, done, done
    s.plait([(43, 2, 4), (44, -10, 4), (54, -15, 4), (64, -10, 4), (65, 2, 4)], 3.4, "brown"); s.slab(np.r_[smooth([(8, 104), (8, 30), (16, 10), (34, 1), (54, -1), (74, 1), (92, 10), (100, 30), (100, 104)], 6), [(94, 110), (14, 110), (8, 104)]], "blue", 5, z=0, row=7.6, edge="honey", th=4.8)
    for y in (28, 57, 86): s.sheet(cushion(18, y - 11.5, 90, y + 11.5, 5), "cloth", 2, z=10); s.bent([(24, y), (31, y + 7), (44, y - 9)], 3.4, "green", z=14.4); s.rod([(54, y, 13.6), (82, y, 13.6)], 2.6, "brown")


def meetings(s):                                             # a round table and four stools, from above
    for x, y, c in ((8, 8, "blue"), (100, 8, "blue"), (100, 100, "blue"), (8, 100, "blue")): s.disc(x, y, 15.5, c, z=-6, up=5, n=10, row=6); s.hoop(15.5, 0, "blue", 4.4, (x, y, -5), tilt=90)
    s.disc(54, 54, 35, "red", z=2, up=5, n=18, row=7.2); s.hoop(35, 0, "honey", 5.2, (54, 54, 4), tilt=90)
    for t in (45, 135, 225, 315): q = lambda d: tilted(d, t, (54, 54)); s.sheet(q(cushion(46, 25, 62, 43, 1.5)), "cloth", 1.4, z=12); [s.rod([(*e, 14) for e in q([(50, y), (58, y)])], .9, "ink") for y in (31, 36.5)]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals() and callable(globals()[j])}


@lru_cache(8)
def big(job):
    """Laid on a table with room, then into the middle of its picture."""
    s = Basket(seed=1 + sum(map(ord, job)) % 97, pad=27); THINGS[job](s); im = s.picture(); y, x = np.nonzero(s.z > -90); a, b, c, d = x.min(), y.min(), x.max(), y.max(); assert min(a, b) > 0 and c < s.w - 1 and d < s.h - 1, f"{job}: runs off the table"
    r = max(c - a, d - b) / 2 * 108 / 100; return im.crop(tuple(round(v) for v in ((a + c) / 2 - r, (b + d) / 2 - r, (a + c) / 2 + r, (b + d) / 2 + r))).resize((864, 864), Image.LANCZOS)
def draw(job, px=432, dark=0): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Woven Willow", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
