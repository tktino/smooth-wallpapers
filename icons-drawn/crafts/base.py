"""Shapes for the two crafts: a path on 108 by 108 units becomes a distance to its edge and a place along it."""
import math, numpy as np
from PIL import Image, ImageDraw
from craft import *
from drawing import trace, shape
PX, OVER = 432, 2
N = PX * OVER; PER = N / 108; SOFT = 1 / PER
X, Y = [a.astype(F) for a in np.meshgrid((np.arange(N) + .5) / PER, (np.arange(N) + .5) / PER)]
def plain(q, tol=.03):
    """Fewer points, but every corner stays."""
    keep = np.zeros(len(q), bool); keep[[0, -1]] = True; todo = [(0, len(q) - 1)]
    while todo:
        i, j = todo.pop()
        if j - i < 2: continue
        v = q[j] - q[i]; l = np.hypot(*v); p = q[i + 1:j] - q[i]; d = np.abs(p[:, 0] * v[1] - p[:, 1] * v[0]) / l if l > 1e-6 else np.hypot(*p.T); k = int(d.argmax())
        if d[k] > tol: keep[i + 1 + k] = True; todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return q[keep]
class Form:
    """d: distance to the edge in units, negative inside. a: how far along the edge."""
    def __init__(s, path=None, line=None, w=0, grow=0, **o):
        l = [(np.array(p, float), c) for p, c in (trace(line) if line else trace(path) if path else shape({k: list(v) for k, v in o.items()})) if len(p) > 1]
        s.d = np.full((N, N), 1e9, F); s.a = np.zeros((N, N), F); off = 0
        for p, c in l:
            q = np.vstack([p, p[:1]]) if c or not line else p
            q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > 1e-6]]
            q = plain(q)
            d, a = stroke(X, Y, [tuple(v) for v in q]); near = d < s.d; s.d = np.where(near, d, s.d); s.a = np.where(near, a + off, s.a); off += 50
        if line: s.d = s.d - w / 2
        else:
            im = np.zeros((N, N), bool)
            for p, c in l:
                z = Image.new("1", (N, N)); ImageDraw.Draw(z).polygon([(float(x) * PER - .5, float(y) * PER - .5) for x, y in p], 1); im ^= np.asarray(z)
            s.d = np.where(im, -s.d, s.d)
        s.d = (s.d - grow).astype(F)
    def cov(s, grow=0): return cover(s.d - grow, SOFT)
def join(*f, grow=0):
    o = Form.__new__(Form); o.d = np.minimum.reduce([q.d for q in f]) - grow; k = np.argmin([q.d for q in f], 0); o.a = np.choose(k, [q.a for q in f]); return o
def cut(f, *g):
    o = Form.__new__(Form); o.d, o.a = f.d, f.a
    for q in g: o.a = np.where(-q.d > o.d, q.a, o.a); o.d = np.maximum(o.d, -q.d)
    return o
def meet(f, g):
    o = Form.__new__(Form); o.a = np.where(g.d > f.d, g.a, f.a); o.d = np.maximum(f.d, g.d); return o
class Sheet:
    """Light in linear numbers, colors times how solid they are."""
    def __init__(s): s.c = np.zeros((N, N, 3), F); s.a = np.zeros((N, N), F)
    def put(s, rgb, a): a = np.clip(a, 0, 1)[..., None]; s.c = rgb * a + s.c * (1 - a); s.a = a[..., 0] + s.a * (1 - a[..., 0])
    def shade(s, f, far=1.2, soft=1.4, much=.5, inside=True):
        """What [f] throws on the things under it."""
        m = f.cov(); k = round(far * PER); m = np.pad(m, ((k, 0), (k // 2, 0)))[:N, :N]; m = blur(m, soft * PER / 2) * much
        s.c = s.c * (1 - m)[..., None]
    def picture(s):
        a = np.maximum(s.a, 1e-4)[..., None]; rgb = np.clip(s.c / a, 0, 1) ** (1 / 2.2); z = np.dstack([rgb * s.a[..., None], s.a]).reshape(PX, OVER, PX, OVER, 4).mean((1, 3))
        z[..., :3] /= np.maximum(z[..., 3:], 1e-4); return Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
