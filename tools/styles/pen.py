"""What every style draws with: layers as in icons/drawings.json, on 108 by 108 units. Outer lines run clockwise, holes the other way."""
import itertools, math, pathlib, sys
import numpy as np
sys.path.insert(1, str(pathlib.Path(__file__).resolve().parents[1]))
from drawing import trace

JOBS = "phone messages mail camera photos maps calendar clock music weather settings games".split()
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"
F = lambda d, c="a", **k: {"path": d, "fill": c, **k}
L = lambda d, c="a", w=6, **k: {"path": d, "line": c, "width": w, **k}
C = lambda x, y, r, c="a", **k: {"circle": [x, y, r], "fill": c, **k}
O = lambda x, y, r, c="a", w=6, **k: {"circle": [x, y, r], "line": c, "width": w, **k}
R = lambda x, y, w, h, r=0, c="a", **k: {"rect": [x, y, w, h, r], "fill": c, **k}
B = lambda x, y, w, h, r=0, c="a", t=6, **k: {"rect": [x, y, w, h, r], "line": c, "width": t, **k}
G = lambda l, turn=0, move=None, size=None, at=(54, 54), **k: {"group": l, **({"turn": [turn, *at]} if turn else {}), **({"move": move} if move else {}), **({"size": size} if size else {}), **k}


def ring(x, y, r, hole=True):
    """A circle as part of a path; with hole it runs the other way."""
    s = 0 if hole else 1
    return f"M{f(x-r)} {f(y)}a{f(r)} {f(r)} 0 1 {s} {f(2*r)} 0a{f(r)} {f(r)} 0 1 {s} {f(-2*r)} 0z"


def slot(x, y, w, h, r):
    """A hole with round corners."""
    r = min(r, w / 2, h / 2); q = f"a{f(r)} {f(r)} 0 0 0 "
    return f"M{f(x)} {f(y+r)}v{f(h-2*r)}{q}{f(r)} {f(r)}h{f(w-2*r)}{q}{f(r)} {f(-r)}v{f(2*r-h)}{q}{f(-r)} {f(-r)}h{f(2*r-w)}{q}{f(-r)} {f(r)}z"


def arc(x, y, r, a, b):
    """From a to b in degrees, clockwise, 0 is up."""
    p = [(x + r * math.sin(math.radians(t)), y - r * math.cos(math.radians(t))) for t in (a, b)]
    return f"M{f(p[0][0])} {f(p[0][1])}A{f(r)} {f(r)} 0 {int((b - a) % 360 > 180)} 1 {f(p[1][0])} {f(p[1][1])}"


def cog(x, y, out, into, n, top=.42, foot=.62, turn=0):
    """A wheel with n teeth: top and foot say how wide a tooth is, as a part of its share."""
    q, s = [], 360 / n
    for i in range(n):
        for a, r in ((-foot / 2, into), (-top / 2, out), (top / 2, out), (foot / 2, into)):
            t = math.radians((i + a) * s + turn); q.append(f"{f(x + r * math.sin(t))} {f(y - r * math.cos(t))}")
    return "M" + "L".join(q) + "Z"


def petals(x, y, r, deep, n, turn=0):
    """A soft wheel, like a flower."""
    p = [(r + deep * math.cos(math.radians(k * 5) * n), math.radians(k * 5 + turn)) for k in range(72)]
    return "M" + "L".join(f"{f(x + a * math.sin(t))} {f(y - a * math.cos(t))}" for a, t in p) + "Z"


def rays(x, y, a, b, n, start=0, end=360):
    s = (end - start) / n
    return "".join(f"M{f(x + a * math.sin(t))} {f(y - a * math.cos(t))}L{f(x + b * math.sin(t))} {f(y - b * math.cos(t))}" for t in (math.radians(start + s * i) for i in range(n)))


def hand(d, seed, much=1.1, step=3.5):
    """The same line by an unsteady hand."""
    g, out = np.random.default_rng(seed), ""
    for p, closed in trace(d):
        p = np.array(p + p[:1] if closed else p); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if l[-1] < .5:
            out += f"M{f(p[0][0])} {f(p[0][1])}l.3 .3"; continue
        n = max(3, round(l[-1] / step)); t = np.linspace(0, l[-1], n + 1); q = np.c_[np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])]
        k = max(2, round(l[-1] / 17)); w = np.array([np.interp(np.linspace(0, k, n + 1), range(k + 1), g.normal(0, much, k + 1)) for _ in (0, 1)]).T
        for a in range(1, len(w) - 1):
            w[a] = (w[a - 1] + 2 * w[a] + w[a + 1]) / 4
        q += w; out += "M" + "L".join(f"{f(a)} {f(b)}" for a, b in q)
    return out


def cuts(d, *gaps):
    """The line with gaps: (x, y, how wide the opening is to be seen). A gap lies where the line passes nearest to x, y; room for the round ends is added."""
    out, runs = "", []
    for p, closed in trace(d):
        p = np.array(p + p[:1] if closed else p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, l[-1], .8); t = np.r_[t, l[-1]]
        runs.append((np.c_[np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], t, closed, np.ones(len(t), bool)))
    for x, y, wide in gaps:
        q, t, closed, keep = min(runs, key=lambda r: np.hypot(*(r[0] - (x, y)).T).min()); a = np.abs(t - t[np.hypot(*(q - (x, y)).T).argmin()])
        keep &= (np.minimum(a, t[-1] - a) if closed else a) > (wide + 6.5) / 2
    for q, t, closed, keep in runs:
        n = len(q)
        if closed and not keep.all():                              # begin behind a gap, so that no piece is parted at the start of the path
            k = int(np.flatnonzero(~keep)[0]); q, keep = np.roll(q[:-1], -k, 0), np.roll(keep[:-1], -k)
        i = 0
        for on, part in itertools.groupby(keep):
            m = len(list(part))
            if on and m > 1:
                out += "M" + "L".join(f"{f(a)} {f(b)}" for a, b in q[i:i + m]) + ("Z" if closed and m == n else "")
            i += m
    return out
