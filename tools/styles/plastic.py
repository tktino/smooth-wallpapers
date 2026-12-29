"""Soft Plastic: small things of matt plastic and paper, standing on a table, turned a little, light from above. All 61 are turned the same way and stand in the same light. Every thing is a solid worked out by distance, no model and no picture is loaded."""
import sys, numpy as np
from PIL import Image
V = lambda *a: np.array(a, np.float32)
def hexc(h): return (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255) ** 2.2
W, G, M, K = "#FCFCFA", "#CDD1D6", "#8E949C", "#343A44"
OR, BL, GR, YE, RE = "#F5822A", "#3B8FDD", "#82BA36", "#FCC636", "#DD4434"
def rot(p, ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]; q = p.copy(); q[:, i] = c * p[:, i] + s * p[:, j]; q[:, j] = -s * p[:, i] + c * p[:, j]; return q
def box(p, c, h, r=.03): q = np.abs(p - V(*c)) - V(*h) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def cyl(p, c, R, h, ax=1, r=.03):
    q = p - V(*c); o = [i for i in range(3) if i != ax]; a = np.hypot(q[:, o[0]], q[:, o[1]]) - R + r; b = np.abs(q[:, ax]) - h + r; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r
def cap(p, a, b, r): a, b = V(*a), V(*b); t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None]; return np.linalg.norm(p - a - t * (b - a), axis=1) - r
def plate(p, pts, c, h, r=.02):                    # an even-thick sheet with corners pts in x,y, its middle at z = c
    P = np.array(pts, np.float32); x = p[:, :2]; d = np.full(len(p), 1e9, np.float32); s = np.ones(len(p), np.float32)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e, w = b - a, x - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1)); c1, c2, c3 = x[:, 1] >= a[1], x[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    a = s * np.sqrt(d) + r; b = np.abs(p[:, 2] - c) - h + r; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r
def paint(base, *spots):                           # spots: (function of the point, color)
    def f(p):
        c = np.tile(hexc(base), (len(p), 1))
        for w, col in spots: c[w(p)] = hexc(col) if isinstance(col, str) else col(p)[w(p)]
        return c
    return f


B = lambda c, h, r=.03: lambda p: box(p, c, h, r)
C = lambda c, R, h, ax=1, r=.03: lambda p: cyl(p, c, R, h, ax, r)
L = lambda a, b, r: lambda p: cap(p, a, b, r)
F = lambda pts, c, h, r=.02: lambda p: plate(p, pts, c, h, r)
O = lambda c, R: lambda p: np.linalg.norm(p - V(*c), axis=1) - R
def EL(c, R):
    def f(p): q = p - V(*c); a = np.linalg.norm(q / V(*R), axis=1); b = np.linalg.norm(q / V(*R) ** 2, axis=1); return a * (a - 1) / np.maximum(b, 1e-6)
    return f
def TO(c, R, r, ax=2): o = [i for i in range(3) if i != ax]; return lambda p: np.hypot(np.hypot(p[:, o[0]] - c[o[0]], p[:, o[1]] - c[o[1]]) - R, p[:, ax] - c[ax]) - r
def CO(c, low, top, h, r=.03):                     # a cup or a cone, c its middle
    def f(p): q = p - V(*c); t = np.clip((q[:, 1] + h) / (2 * h), 0, 1); a = (np.hypot(q[:, 0], q[:, 2]) - low - (top - low) * t) * .9 + r; b = np.abs(q[:, 1]) - h + r; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r
    return f
U = lambda *f: lambda p: np.minimum.reduce([g(p) for g in f])
CUT = lambda a, *b: lambda p: np.maximum.reduce([a(p)] + [-g(p) for g in b])
AND = lambda *f: lambda p: np.maximum.reduce([g(p) for g in f])
SOFT = lambda k, *f: lambda p: -k * np.log(np.maximum(sum(np.exp(-g(p) / k) for g in f), 1e-30))
R = lambda f, at, ax, deg: lambda p: f(rot(p - V(*at), ax, deg) + V(*at))
FLAT = lambda f: lambda p: f(p[:, [0, 2, 1]])      # what is drawn in x,y lies in x,z
def N(base, *spots): return paint(base, *[((lambda p, w=w: w(p[:, 0], p[:, 1], p[:, 2])), c) for w, c in spots])
def RN(base, at, ax, deg, *spots): return paint(base, *[((lambda p, w=w: (lambda q: w(q[:, 0], q[:, 1], q[:, 2]))(rot(p - V(*at), ax, deg) + V(*at))), c) for w, c in spots])
def seg(x, y, a, b, w): t = np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1); return np.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])) < w
def fade(top, low, y0, y1): return lambda p: hexc(low) + (hexc(top) - hexc(low)) * np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]


def phone():                                       # a cordless telephone in its cradle
    keys = U(*[B((-.26 + .26 * c, .78 - .17 * r, .20), (.10, .06, .04), .03) for r in range(4) for c in range(3)])
    return [(CUT(B((0, .17, .04), (.78, .17, .60), .12), B((0, .7, 0), (.52, .60, .24), .05)), N(G)), (B((0, .95, 0), (.47, .90, .19), .14), N(W)), (B((0, 1.34, .175), (.36, .26, .04), .04), N(K, (lambda x, y, z: (np.abs(x) < .30) & (np.abs(y - 1.34) < .20), "#C9E48C"))),
        (B((0, 1.72, .185), (.15, .03, .02), .02), N(K)), (keys, N(M)), (B((0, .985, .19), (.36, .05, .04), .04), N(OR)), (L((.30, 1.75, -.03), (.30, 2.12, -.03), .095), N(OR)), (C((.62, .33, .44), .05, .03), N(OR))]
def mail():                                        # an open envelope with its letter
    w, h = 1.05, 1.16; lines = lambda x, y, z: (np.abs(x) < .62) & (y > .98) & (((y - .98) % .17) < .055) & (y < 1.62) & ((x < .25) | (y < 1.45))
    return [(F([(-w, 0), (w, 0), (w, h), (0, 1.95), (-w, h)], -.07, .02, .01), N(BL)), (B((0, 1.0, -.015), (.84, .80, .02), .01), N(W, (lines, M))), (F([(-w, 0), (w, 0), (w, h), (0, .58), (-w, h)], .04, .022, .01), N("#F1EEE6")), (F([(-w, 0), (w, 0), (.05, .68), (-.05, .68)], .085, .02, .01), N(W))]
def files():                                       # an open box with cards between dividers
    s = [(CUT(B((0, .50, 0), (.92, .50, .74), .09), B((0, .85, 0), (.83, .72, .65), .04), C((0, 1.02, .74), .24, .3, 2, 0.)), N(BL, (lambda x, y, z: (np.abs(x) < .40) & (np.abs(y - .40) < .15) & (z > .7), W), (lambda x, y, z: (np.abs(x) < .28) & (np.abs(y - .40) < .035) & (z > .7), M)))]
    for z, tab, c, top in ((-.48, -.48, RE, 1.42), (-.20, .0, YE, 1.34), (.08, .48, GR, 1.26)): s += [(U(B((0, top / 2 + .06, z), (.78, top / 2 - .06, .028), .02), B((tab, top + .05, z), (.24, .10, .028), .02)), N(c)), (B((0, top / 2, z + .12), (.76, top / 2 - .08, .06), .015), N(W, (lambda x, y, z, t=top: (np.floor(z * 34) % 2 == 0) & (y > t - .11), "#DAD9D2")))]
    return s
def scene(p):
    x, y = p[:, 0] + .16, p[:, 1]; c = fade("#3E9BE6", "#D6EEFC", .75, 1.75)(p)
    for w, col in ((y < .74 + .16 * np.cos(x * 1.9 + .5), GR), (y < .56 + .12 * np.sin(x * 2.4), "#5B9A24"), ((np.abs(x - .22) < .045) & (y > .62) & (y < 1.1), "#7A4A26"), (np.minimum(np.minimum(np.hypot(x - .22, y - 1.32), np.hypot(x - .02, y - 1.16) + .05), np.hypot(x - .42, y - 1.17) + .05) < .27, "#3F8A2A"), (np.hypot(x - .14, y - 1.40) < .13, "#64B038"), (np.hypot(x + .46, y - 1.50) < .13, YE)): c[w] = hexc(col)
    return c
def photos():                                      # two paper prints, one behind the other
    return [(B((.30, 1.08, -.34), (.84, .94, .03), .02), N(W, (lambda x, y, z: (np.abs(x - .30) < .71) & (y > .46) & (y < 1.89), OR))), (B((.30, .1, -.34), (.5, .1, .06), .03), N(M)), (B((-.16, .95, .06), (.84, .95, .03), .02), N(W, (lambda x, y, z: (np.abs(x + .16) < .71) & (y > .36) & (y < 1.76) & (z > .06), scene)))]
def settings():                                    # a screwdriver and a spanner, crossed
    A = lambda p: rot(p - V(0, 1.02, .12), "z", 40); S = lambda p: rot(p - V(0, 1.02, -.16), "z", -40)
    def handle(p): q = A(p); a = np.arctan2(q[:, 2], q[:, 0]); return (cyl(q, (0, -.72, 0), .215, .50, 1, .10) + .018 * (1 + np.cos(6 * a)) * (np.abs(q[:, 1] + .72) < .36)) * .85
    def key(p):
        q = S(p); f = lambda y: cyl(q, (0, y, 0), .36, .075, 2, .03); d = np.minimum(np.minimum(f(.92), f(-.92)), box(q, (0, 0, 0), (.15, .85, .06), .03)); return np.maximum(np.maximum(d, -box(q, (0, 1.16, 0), (.155, .27, .4), .02)), -cyl(q, (0, -.92, 0), .18, .4, 2, .0))
    return [(key, N("#C9CED5")), (handle, N(OR)), (lambda p: cyl(A(p), (0, -.19, 0), .12, .06), N(K)), (lambda p: np.minimum(cyl(A(p), (0, .36, 0), .075, .56, 1, .01), plate(A(p), [(-.07, .86), (.07, .86), (.135, 1.04), (.105, 1.26), (-.105, 1.26), (-.135, 1.04)], 0, .03, .01)), N("#B4BBC4"))]
def music():                                       # headphones standing on their cushions
    def arc(rad, wide, zr):                        # a band that gets thinner towards its ends, down to nothing
        def f(p): q = p - V(0, 1.12, 0); a = np.abs(np.arctan2(q[:, 0], q[:, 1])); t = np.clip(1.25 - a, 0, 1); d = np.hypot(np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1]) - rad), 0), np.maximum(np.abs(q[:, 2]) - zr, 0)) - wide * (lambda v: v * v * (3 - 2 * v))(np.clip(t * 1.3, 0, 1)) + .012; return np.maximum(d, -q[:, 1]) * .8
        return f
    s = [(lambda p: (lambda q: np.maximum(np.hypot(np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1]) - .86) - .035, 0), np.maximum(np.abs(q[:, 2]) - .13, 0)) - .045, -q[:, 1] - .05))(p - V(0, 1.12, 0)), N(W)), (arc(.80, .075, .11), N(K))]
    for d in (-1, 1): s += [(B((.86 * d, .95, 0), (.055, .26, .10), .04), N(M)), (C((.88 * d, .52, 0), .50, .13, 0, .08), N(OR)), (C((1.0 * d, .52, 0), .28, .04, 0, .03), N(W)), (C((.67 * d, .52, 0), .52, .12, 0, .11), N(K))]
    return s


def dial(cy, rad, *marks): return N(W, *[(lambda x, y, z, a=a: seg(x, y - cy, (rad * .80 * np.sin(a), rad * .80 * np.cos(a)), (rad * .90 * np.sin(a), rad * .90 * np.cos(a)), .028) & (z > 0), M) for a in np.arange(12) * np.pi / 6], *marks)
def clock():                                       # a round table clock on two feet
    return [(CUT(C((0, 1.02, 0), .96, .24, 2, .10), C((0, 1.02, .30), .80, .16, 2, .02)), N(OR)), (C((0, 1.02, .0), .82, .16, 2, .01), dial(1.02, .80, (lambda x, y, z: seg(x, y, (0, 1.02), (-.28, 1.34), .055) & (z > 0), K), (lambda x, y, z: seg(x, y, (0, 1.02), (.34, 1.50), .042) & (z > 0), K))), (C((0, 1.02, .18), .08, .03, 2, .02), N(OR)), (L((-.6, .3, 0), (-.72, .07, 0), .09), N(K)), (L((.6, .3, 0), (.72, .07, 0), .09), N(K))]
def bubble(x, y, w, h, z, t): return U(B((x, y, z), (w, h, .13), .12), F([(x + t, y - h + .1), (x + t + .42, y - h + .1), (x + t + (.02 if t < 0 else .40), y - h - .34)], z, .11, .03))
def messages():                                    # two thick speech bubbles
    return [(bubble(.30, 1.42, .74, .46, -.30, .18), N(BL)), (bubble(-.22, .82, .84, .50, .12, -.55), N(W, (lambda x, y, z: (z > .2) & (np.abs(y - 1.00) < .04) & (x > -.78) & (x < .34), M), (lambda x, y, z: (z > .2) & (np.abs(y - .82) < .04) & (x > -.78) & (x < .30), M), (lambda x, y, z: (z > .2) & (np.abs(y - .64) < .04) & (x > -.78) & (x < -.10), M)))]
def camera():                                      # a small camera
    return [(B((0, .66, 0), (1.05, .66, .30), .12), N(W, (lambda x, y, z: y < .34, G))), (B((-.05, 1.36, 0), (.36, .12, .20), .06), N(G)), (C((-.02, .64, .40), .50, .16, 2, .04), N(M)), (C((-.02, .64, .58), .42, .10, 2, .04), N(K)), (C((-.02, .64, .66), .27, .04, 2, .02), N(BL, (lambda x, y, z: np.hypot(x + .12, y - .74) < .07, W))), (B((.74, 1.06, .30), (.17, .10, .03), .03), N("#FFF6D8")), (C((-.72, 1.36, 0), .15, .07, 1, .04), N(OR))]
def browser():                                     # a globe on its foot
    def land(x, y, z): q = np.sin(3.1 * x + 1.2 * z + .6) * np.cos(2.7 * (y - 1.2) - .5 * x) + .45 * np.sin(5 * (y - 1.2) + 3 * x); return q > .42
    return [(O((0, 1.18, 0), .78), N(BL, (land, GR))), (AND(TO((0, 1.18, 0), .92, .055), lambda p: -p[:, 0] * .85 + (p[:, 1] - 1.18) * .5 - .55), N(G)), (L((0, .14, 0), (0, .30, 0), .09), N(G)), (CO((0, .09, 0), .62, .40, .09, .05), N(W)), (C((0, 2.02, 0), .07, .08), N(OR)), (L((0, .3, 0), (0, .46, 0), .06), N(OR))]
def calendar():                                    # a calendar that stands on the desk
    days = [(lambda x, y, z, a=a, b=b: (np.abs(x + .56 - .28 * a) < .09) & (np.abs(y - 1.0 + .27 * b) < .08) & (z > .1), OR if (a, b) == (3, 1) else M) for a in range(5) for b in range(3)]
    return [(B((0, .92, 0), (.92, .80, .16), .05), N(W, (lambda x, y, z: y > 1.28, OR), *days)), (B((0, .09, 0), (1.0, .09, .34), .05), N(G)), *[(TO((x, 1.72, 0), .15, .04, 0), N(K)) for x in (-.5, .5)]]
def maps():                                        # a folded map, open, with a way to a red mark
    way = lambda x: .80 + .30 * np.sin(2.0 * x + .5); xs = np.linspace(-.92, .62, 400); run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(way(xs))))]); end = (.62, way(.62)); steps = 9
    def near(x, y): return np.abs(y - way(x)) / np.sqrt(1 + (.60 * np.cos(2.0 * x + .5)) ** 2)
    dash = lambda x, y, z: (near(x, y) < .036) & (x > -.92) & (x < .53) & ((np.interp(x, xs, run) / run[-1] * steps) % 1 < .58)
    col = N("#F3EFDC", (lambda x, y, z: y > 1.24 + .16 * np.sin(2.2 * x + 2), "#A9D46A"), (lambda x, y, z: np.abs(y - .30 - .12 * np.sin(2.4 * x + 1)) < .10, "#6DB6EE"), (lambda x, y, z: np.abs(x + .30 + .25 * (y - .8)) < .045, YE), (lambda x, y, z: near(x, y) < .085, YE), (dash, RE), (lambda x, y, z: np.hypot(x - end[0], y - end[1]) < .15, W), (lambda x, y, z: np.hypot(x - end[0], y - end[1]) < .115, RE))
    return [(U(*[R(B((-.84 + .56 * i, .82, 0), (.305, .82, .022), .012), (-.84 + .56 * i, 0, 0), "y", 28 * (-1) ** i) for i in range(4)]), col)]
def video():                                       # a clapperboard
    st = lambda x, y, z: np.floor((x + y * .8) * 2.6) % 2 == 0
    return [(B((0, .66, 0), (1.0, .66, .12), .05), N(K, (lambda x, y, z: (np.abs(y - .82) < .025) & (np.abs(x) < .84) & (z > .1), G), (lambda x, y, z: (np.abs(y - .45) < .025) & (np.abs(x) < .84) & (z > .1), G), (lambda x, y, z: (np.abs(x - .12) < .02) & (y < .82) & (y > .2) & (z > .1), G), (lambda x, y, z: (np.abs(y - 1.05) < .05) & (x < .1) & (x > -.8) & (z > .1), OR))), (B((0, 1.42, 0), (1.0, .12, .12), .03), N(W, (st, K))), (R(B((0, 1.68, 0), (1.0, .12, .12), .03), (-1, 1.56, 0), "z", 15), RN(W, (-1, 1.56, 0), "z", 15, (st, K))), (C((-.86, 1.54, .10), .10, .05, 2, .03), N(OR))]
def puff(x, y, z, k=1.): return SOFT(.05, *[O((x + a * k, y + b * k, z + c * k), r * k) for a, b, c, r in ((-.62, .40, 0, .40), (-.12, .66, -.05, .56), (.42, .50, 0, .46), (.80, .32, 0, .32), (0, .36, .16, .36), (.34, .30, .14, .30))])
def level(f): return AND(f, lambda p: .0 - p[:, 1])
def weather():                                     # an open umbrella, standing
    def dome(p): q = p - V(0, 1.02, 0); d = np.linalg.norm(q / V(1.1, .92, 1.1), axis=1) - 1; a = np.arctan2(q[:, 2], q[:, 0]); return np.maximum(np.maximum(np.abs(d * .92) - .03, -q[:, 1] + .13 * np.abs(np.sin(4 * a))), -1e9) * .8
    return [(dome, N(OR, (lambda x, y, z: np.floor((np.arctan2(z, x) / np.pi * 4) + 8) % 2 == 0, W))), (L((0, .26, 0), (0, 2.10, 0), .055), N(M)), (AND(TO((.20, .26, 0), .20, .07), lambda p: p[:, 1] - .28), N(K)), (O((.40, .28, 0), .07), N(K))]
def store():                                       # a little shop with its awning
    awn = R(B((0, 1.30, .62), (1.08, .05, .42), .03), (0, 1.38, .3), "x", 28)
    return [(B((0, .78, 0), (.96, .78, .56), .04), N(W, (lambda x, y, z: (x > -.76) & (x < .22) & (y > .42) & (y < 1.12) & (z > .5), "#7FC0F0"), (lambda x, y, z: (np.abs(x - .56) < .22) & (y < 1.12) & (z > .5), BL))), (B((0, 1.62, 0), (1.02, .10, .62), .04), N(G)), (awn, N(OR, (lambda x, y, z: np.floor((x + 1.08) / .27) % 2 == 0, W))), (O((.42, .58, .58), .045), N(W)), (B((-.27, .38, .60), (.56, .05, .06), .03), N(G))]
def notes():                                       # a writing pad with a pencil before it
    at = (.55, .0, .3); pen = [(R(C((.55, .85, .30), .10, .60, 1, .02), at, "z", 24), N(OR)), (R(C((.55, 1.50, .30), .10, .07, 1, .02), at, "z", 24), N(G)), (R(C((.55, 1.62, .30), .095, .07, 1, .04), at, "z", 24), N(RE)), (R(CO((.55, .13, .30), .02, .10, .13, .01), at, "z", 24), N("#EBCB9A", (lambda x, y, z: y < .09, K)))]
    return [(B((-.12, .95, -.06), (.76, .95, .05), .03), N(BL)), (B((-.12, .95, .04), (.72, .90, .07), .02), N(W, (lambda x, y, z: (np.abs((y - .3) % .22) < .03) & (y < 1.5) & (x > -.70) & (x < .46) & (z > .09), "#A9C7E4"))), (U(*[TO((-.72 + .20 * i, 1.86, .0), .11, .03, 0) for i in range(7)]), N(M)), *pen]
def calculator():
    s = [(B((0, 1.0, 0), (.74, 1.0, .16), .10), N(W)), (B((0, 1.60, .15), (.58, .23, .04), .04), N(K, (lambda x, y, z: (np.abs(x) < .51) & (np.abs(y - 1.60) < .16), "#C9E48C"), )), (C((-.40, .06, 0), .05, .05), N(K))]
    five = [((.24, 1.70), (.08, 1.70)), ((.08, 1.70), (.08, 1.60)), ((.08, 1.60), (.24, 1.60)), ((.24, 1.60), (.24, 1.50)), ((.24, 1.50), (.08, 1.50))]; two = [((.34, 1.70), (.50, 1.70)), ((.50, 1.70), (.50, 1.60)), ((.50, 1.60), (.34, 1.60)), ((.34, 1.60), (.34, 1.50)), ((.34, 1.50), (.50, 1.50))]
    num = lambda x, y, z: (z > .15) & np.logical_or.reduce([seg(x + .06, y, a, b, .018) for a, b in five + two]); s[1] = (s[1][0], N(K, (lambda x, y, z: (np.abs(x) < .51) & (np.abs(y - 1.60) < .16), "#C9E48C"), (num, K)))
    for r in range(4): s += [(U(*[B((-.44 + .29 * c, 1.12 - .27 * r, .17), (.115, .10, .05), .03) for c in range(3)]), N(M)), (B((.43, 1.12 - .27 * r, .17), (.115, .10, .05), .03), N(OR if r == 3 else K))]
    return s
def games():                                       # a game pad, standing on its grips
    body = SOFT(.06, B((0, 1.02, 0), (.84, .42, .17), .16), L((-.80, .92, 0), (-.96, .26, .05), .22), L((.80, .92, 0), (.96, .26, .05), .22))
    return [(body, N(W)), (U(B((-.56, 1.06, .18), (.24, .08, .06), .03), B((-.56, 1.06, .18), (.08, .24, .06), .03)), N(K)), (C((.42, .98, .18), .115, .07, 2, .04), N(OR)), (C((.72, 1.14, .18), .115, .07, 2, .04), N(OR)), (U(B((-.10, .92, .18), (.09, .035, .03), .02), B((.12, .92, .18), (.09, .035, .03), .02)), N(M)), (U(B((-.56, 1.44, -.02), (.26, .07, .12), .05), B((.56, 1.44, -.02), (.26, .07, .12), .05)), N(M))]
def heart(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 1] - .26, p[:, 2] * 1.7], 1); a = np.linalg.norm(q - V(.44, 1.10, 0), axis=1) - .50; t = np.clip(q[:, 1] / 1.0, 0, 1); b = np.hypot(np.maximum(q[:, 0] - .56 * t ** .85, 0) * .80, np.maximum(np.maximum(q[:, 1] - 1.0, -q[:, 1]), 0)); b = np.hypot(b, np.maximum(np.abs(q[:, 2]) - .30 * t ** .5, 0)) - .13; k = .16; h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return (b + (a - b) * h - k * h * (1 - h)) * .5
def health():                                      # a heart on a small foot
    beat = [(-1, 1.2), (-.36, 1.2), (-.20, 1.52), (.02, .84), (.20, 1.34), (.30, 1.2), (1, 1.2)]
    return [(heart, N(RE, (lambda x, y, z: (z > 0) & np.logical_or.reduce([seg(x, y, beat[i], beat[i + 1], .05) for i in range(6)]), W))), (C((0, .10, 0), .46, .10, 1, .05), N(G)), (CO((0, .26, 0), .26, .14, .10, .03), N(W))]
def person(x, z, k, c): return [(O((x, 1.55 * k, z), .35 * k), N(W)), (SOFT(.08, CO((x, .50 * k, z), .56 * k, .34 * k, .50 * k, .10), EL((x, .86 * k, z), (.40 * k, .28 * k, .40 * k))), N(c))]
def contacts():                                    # an address book with its tabs
    tabs = [(B((.80, 1.62 - .36 * i, -.02), (.14, .14, .10), .03), N(c)) for i, c in enumerate((OR, YE, GR, RE))]
    return [(B((-.06, .98, 0), (.80, .98, .20), .06), N(BL, (lambda x, y, z: (np.abs(x - .06) < .46) & (np.abs(y - 1.05) < .56) & (z > .1), W), (lambda x, y, z: (np.hypot(x - .06, y - 1.27) < .19) & (z > .1), M), (lambda x, y, z: (((x - .06) / .34) ** 2 + ((y - .68) / .32) ** 2 < 1) & (y > .68) & (z > .1), M))), (B((.02, .98, 0), (.78, .92, .13), .02), N(W)), *tabs, (U(*[TO((-.84, .4 + .4 * i, 0), .12, .035, 1) for i in range(4)]), N(G))]
def wallet():
    return [(B((0, .66, -.12), (1.0, .66, .12), .08), N("#8A5633")), (B((.10, .98, 0), (.82, .56, .03), .02), N("#9CC76B", (lambda x, y, z: (np.abs(x - .1) < .72) & (np.abs(y - .98) < .47) & (z > 0), "#C5E0A0"))), (B((-.08, .92, .07), (.72, .50, .02), .02), N(BL)), (B((0, .58, .18), (1.0, .58, .10), .08), N("#A56A40", (lambda x, y, z: (np.abs(np.maximum(np.abs(x) - .88, np.abs(y - .58) - .46)) < .012) & (np.floor((x + y) * 12) % 2 == 0), "#E3BE93"))), (B((.80, .62, .24), (.28, .16, .08), .06), N("#8A5633")), (C((.70, .62, .33), .07, .03, 2, .02), N(YE))]
def bank():                                        # a house with columns
    return [(B((0, .08, .05), (1.10, .08, .66), .03), N(G)), (B((0, .22, .02), (.98, .07, .56), .03), N(W)), (B((0, .76, -.10), (.80, .50, .36), .02), N(BL)), *[(C((-.72 + .48 * i, .76, .36), .115, .48, 1, .03), N(W)) for i in range(4)], (B((0, 1.32, .02), (.98, .09, .54), .03), N(G)), (F([(-1.06, 1.40), (1.06, 1.40), (0, 1.92)], .02, .52, .03), N(W, (lambda x, y, z: (np.hypot(x, y - 1.58) < .11) & (z > .4), BL)))]
def shopping():                                    # a paper bag with two handles
    return [(CUT(B((0, .72, 0), (.80, .72, .40), .03), B((0, 1.2, 0), (.75, .5, .35), .02)), N(OR, (lambda x, y, z: (y > .52) & (y < .86) & (z > .3), W))), (B((0, .9, 0), (.76, .36, .36), .02), N("#B85A12")), *[(AND(TO((0, 1.40, z), .36, .045), lambda p: 1.30 - p[:, 1]), N(K if z > 0 else M)) for z in (-.30, .30)]]
def food():                                        # a burger
    seeds = [O((a, 1.10 + b, c), .045) for a, b, c in ((-.4, .24, .45), (0, .35, .35), (.38, .25, .42), (-.62, .10, .40), (.18, .16, .68), (-.18, .17, .68), (.64, .08, .42))]
    return [(AND(EL((0, .92, 0), (1.02, .62, 1.02)), lambda p: .92 - p[:, 1]), N("#E09A48")), (U(*seeds), N(W)), (lambda p: (cyl(p, (0, .84, 0), 1.06, .05, 1, .03) - .035 * np.sin(9 * np.arctan2(p[:, 2], p[:, 0]))) * .7, N(GR)), (C((0, .73, 0), .98, .07, 1, .05), N(RE)), (C((0, .54, 0), 1.0, .14, 1, .09), N("#7A4526")), (B((0, .67, 0), (.80, .02, .80), .01), N(YE)), (C((0, .22, 0), .96, .22, 1, .13), N("#E09A48"))]
def flights():                                     # a model aeroplane on its stand
    at = (0, 1.25, 0); t = 14; Z = lambda f: R(f, at, "z", t)
    return [(Z(SOFT(.05, L((-.80, 1.25, 0), (.70, 1.25, 0), .22), O((.80, 1.22, 0), .18))), RN(W, at, "z", t, (lambda x, y, z: (np.abs(y - 1.31) < .045) & (x > -.6) & (x < .62) & (np.floor(x * 8) % 2 == 0), BL), (lambda x, y, z: y < 1.13, BL))),
        (Z(FLAT(F([(.28, 0), (-.12, 0), (-.52, 1.15), (-.30, 1.15)], 1.20, .035, .02))), N(G)), (Z(FLAT(F([(.28, 0), (-.12, 0), (-.52, -1.15), (-.30, -1.15)], 1.20, .035, .02))), N(G)), (Z(F([(-.58, 1.35), (-1.02, 1.30), (-1.16, 1.88), (-.96, 1.88)], 0, .045, .02)), N(OR)), (Z(FLAT(F([(-.78, -.42), (-1.0, -.42), (-1.0, .42), (-.78, .42), (-.62, 0)], 1.32, .03, .02))), N(G)), (Z(U(L((.10, 1.05, .46), (.34, 1.05, .46), .10), L((.10, 1.05, -.46), (.34, 1.05, -.46), .10))), N(M)), (L((0, .1, 0), (0, 1.1, 0), .05), N(M)), (C((0, .08, 0), .46, .08, 1, .04), N(K))]
def travel():                                      # a suitcase
    return [(B((0, .74, 0), (1.02, .66, .32), .14), N(BL)), *[(B((x, .74, 0), (.075, .68, .345), .05), N("#E7D3AE")) for x in (-.58, .58)], (CUT(B((0, 1.46, 0), (.34, .20, .08), .07), B((0, 1.40, 0), (.22, .14, .3), .05)), N(K)), (U(B((-.58, 1.02, .35), (.11, .09, .03), .02), B((.58, 1.02, .35), (.11, .09, .03), .02)), N(G)), (U(*[O((x, .08, z), .09) for x in (-.8, .8) for z in (-.2, .2)]), N(K)), (C((.0, .66, .31), .22, .025, 2, .01), N(W, (lambda x, y, z: np.hypot(x, y - .66) < .13, OR)))]
def car():                                         # a small car
    return [(SOFT(.04, B((0, .50, 0), (1.15, .26, .52), .16), B((-.12, .84, 0), (.66, .26, .44), .18)), N(OR, (lambda x, y, z: (y > .78) & (y < 1.01) & (np.abs(x + .12) < .56) & (np.abs(x + .10) > .04) & (np.abs(z) > .40), "#BFE0F7"), (lambda x, y, z: (y > .78) & (y < 1.02) & (np.abs(z) < .36), "#BFE0F7"))), *[(C((x, .24, z), .25, .09, 2, .04), N(K, (lambda a, b, c, x=x: np.hypot(a - x, b - .24) < .13, W))) for x in (-.68, .66) for z in (-.48, .48)], (U(*[O((1.10, .56, z), .09) for z in (-.34, .34)]), N("#FFF3C4")), (B((0, .34, 0), (1.19, .06, .50), .04), N(G))]
def train():                                       # the front of a train on its rails
    return [(B((0, 1.05, -.35), (.74, .84, .80), .16), N(W, (lambda x, y, z: y < .82, BL), (lambda x, y, z: (np.abs(x) < .56) & (y > 1.08) & (y < 1.60) & (z > .3), "#33556F"), (lambda x, y, z: (np.abs(x) > .6) & (y > 1.12) & (y < 1.55) & (np.floor(z * 3.2) % 2 == 0) & (z < .3), "#33556F"))), (U(*[C((x, .62, .45), .11, .04, 2, .03) for x in (-.46, .46)]), N("#FFF3C4")), (B((0, .30, -.3), (.62, .16, .78), .04), N(K)), (B((0, .34, .50), (.22, .08, .08), .03), N(M)), (U(*[B((x, .11, -.2), (.06, .05, 1.0), .02) for x in (-.52, .52)]), N(G)), (U(*[B((0, .04, -1.0 + .5 * i), (.80, .04, .11), .02) for i in range(4)]), N("#9A6A44")), (B((0, 1.90, -.35), (.34, .07, .5), .04), N(M))]
def fitness():                                     # a dumb-bell
    return [(C((0, .62, 0), .10, 1.0, 0, .03), N(G)), *[(C((d * .62, .62, 0), .62, .13, 0, .06), N(OR)) for d in (-1, 1)], *[(C((d * .90, .62, 0), .46, .11, 0, .06), N(K)) for d in (-1, 1)], *[(C((d * 1.06, .62, 0), .17, .06, 0, .03), N(G)) for d in (-1, 1)]]
def news():                                        # a folded newspaper
    ln = [(lambda x, y, z, a=a: (z > .0) & (np.abs((y - .12) % .15 - .05) < .024) & (y < a[3]) & (y > .14) & (x > a[1]) & (x < a[2]), M) for a in ((0, -.74, -.08, .80), (0, .08, .74, 1.24))]
    return [(B((.06, 1.0, -.16), (.86, .98, .05), .03), N(G)), (B((0, .95, -.03), (.86, .95, .07), .05), N(W, (lambda x, y, z: (np.abs(y - 1.62) < .10) & (np.abs(x) < .74) & (z > 0), K), (lambda x, y, z: (np.abs(y - 1.42) < .018) & (np.abs(x) < .74) & (z > 0), M), *ln, (lambda x, y, z: (x > -.74) & (x < -.08) & (y > .88) & (y < 1.32) & (z > 0), "#7FC0F0"), (lambda x, y, z: (x > -.74) & (x < -.08) & (y > .88) & (y < 1.04 + .10 * np.sin(6 * x)) & (z > 0), GR)))]
def books():                                       # three books, one on the other
    s = []
    for y, w, d, x, c in ((.20, 1.0, .68, 0, BL), (.56, .92, .62, -.05, RE), (.90, .82, .58, .06, GR)):
        h = .19 if y < .5 else .165; s += [(CUT(B((x, y, 0), (w, h, d), .04), B((x + .06, y, .10), (w, h - .045, d), .0)), N(c)), (B((x + .02, y, .0), (w - .06, h - .04, d - .05), .01), N(W, (lambda a, b, z: np.floor(b * 40) % 2 == 0, "#DEDCD3")))]
    return s
def podcasts():                                    # a microphone on its foot
    groove = lambda x, y, z: np.cos(2 * np.pi * (y - 1.42) / .125) < -.25; head = L((0, 1.42, 0), (0, 1.72, 0), .36)
    return [(lambda p: (head(p) - .010 * np.cos(2 * np.pi * (p[:, 1] - 1.42) / .125)) * .8, N("#DDE0E4", (groove, "#767D86"))), (C((0, 1.30, 0), .385, .06, 1, .03), N(OR)), (AND(L((0, 1.08, 0), (0, 1.4, 0), .37), lambda p: p[:, 1] - 1.26), N(W)), (AND(TO((0, 1.28, 0), .54, .05), lambda p: p[:, 1] - 1.36), N(K)), (L((0, .14, 0), (0, .74, 0), .06), N(K)), (C((0, .08, 0), .54, .08, 1, .05), N(G))]
def radio():                                       # a portable radio
    return [(B((0, .66, 0), (1.06, .66, .28), .12), N(W, (lambda x, y, z: (np.abs(x - .52) < .40) & (np.abs(y - 1.02) < .12) & (z > .2), "#FFE9B0"), (lambda x, y, z: (np.abs(x - .44) < .02) & (np.abs(y - 1.02) < .12) & (z > .2), RE))), (C((-.46, .66, .28), .46, .05, 2, .03), N(OR)), (C((-.46, .66, .32), .38, .04, 2, .02), N(K, (lambda x, y, z: (np.hypot((x + 5) % .13 - .065, y % .13 - .065) < .038) & (np.hypot(x + .46, y - .66) < .33), G))), (U(C((.32, .52, .30), .14, .07, 2, .03), C((.72, .52, .30), .14, .07, 2, .03)), N(M)), (L((.86, 1.28, -.12), (.40, 2.16, -.12), .03), N(M)), (O((.40, 2.16, -.12), .055), N(OR)), (CUT(B((-.20, 1.42, 0), (.55, .14, .07), .05), B((-.20, 1.36, 0), (.43, .10, .2), .03)), N(G))]
def recorder():                                    # a pocket recorder with its tape
    return [(B((0, 1.0, 0), (.62, 1.0, .22), .12), N(G)), (B((0, 1.36, .20), (.50, .46, .04), .04), N(K, (lambda x, y, z: (np.abs(x) < .41) & (np.abs(y - 1.36) < .34), W), (lambda x, y, z: (np.abs(x) < .41) & (y > 1.44) & (y < 1.62), OR), (lambda x, y, z: (np.abs(x) < .27) & (np.abs(y - 1.24) < .10), M), (lambda x, y, z: np.hypot(np.abs(x) - .17, y - 1.24) < .055, W))), (C((-.30, .46, .22), .16, .07, 2, .04), N(RE)), (U(B((.06, .46, .22), (.11, .13, .06), .03), B((.34, .46, .22), (.11, .13, .06), .03)), N(W))]
def tv():                                          # a television on its foot
    return [(B((0, 1.12, 0), (1.12, .76, .14), .08), N(K)), (B((0, 1.16, .12), (1.0, .62, .03), .02), N(BL, (lambda x, y, z: x * .5 + y > 1.36, "#63ACEB"), (lambda x, y, z: (x > -.24) & (np.abs(y - 1.16) < (.36 - x) * .56), W))), (B((0, .28, 0), (.16, .16, .07), .02), N(M)), (B((0, .07, 0), (.62, .07, .34), .05), N(G)), (O((.90, .44, .14), .035), N(OR))]
def translate():                                   # two plates, each with a letter of another writing
    han = lambda x, y, z: (z > .2) & (seg(x, y, (.40, 1.12), (.50, .98), .062) | seg(x, y, (.02, .86), (.90, .86), .058) | seg(x, y, (.68, .84), (.06, .18), .062) | seg(x, y, (.24, .80), (.88, .18), .062))
    lat = lambda x, y, z: (z > -.3) & (seg(x, y, (-.86, .92), (-.52, 1.76), .075) | seg(x, y, (-.52, 1.76), (-.18, .92), .075) | seg(x, y, (-.74, 1.18), (-.30, 1.18), .065))
    return [(B((-.42, 1.00, -.30), (.70, 1.00, .12), .10), N(BL, (lat, W))), (B((.46, .66, .16), (.66, .66, .12), .10), N(W, (han, OR)))]
def school():                                      # a mortarboard
    return [(CO((0, .36, 0), .62, .56, .36, .06), N("#284C92")), (R(B((0, .80, 0), (.92, .05, .92), .02), (0, .8, 0), "y", 45), N("#3560B0")), (C((0, .88, 0), .09, .04, 1, .02), N(OR)), (L((0, .88, 0), (.94, .87, .34), .028), N(OR)), (L((.94, .87, .34), (1.0, .42, .36), .028), N(OR)), (CO((1.0, .24, .36), .12, .06, .20, .02), N(OR))]
def drawing():                                     # a tin of paint with its brush
    at = (.1, .9, 0)
    return [(CUT(C((0, .62, 0), .72, .62, 1, .03), C((0, 1.3, 0), .65, .24, 1, .01)), N(W, (lambda x, y, z: (y > .30) & (y < .92), BL))), (SOFT(.03, *[L((.70 * np.sin(a), 1.20, .70 * np.cos(a)), (.71 * np.sin(a), low, .71 * np.cos(a)), w) for a, low, w in ((.22, .56, .095), (.50, .86, .075))], *[O((.72 * np.sin(a), low - .01, .72 * np.cos(a)), w) for a, low, w in ((.22, .56, .105), (.50, .86, .085))], AND(TO((0, 1.23, 0), .70, .055, 1), lambda p: .20 - np.cos(np.arctan2(p[:, 0], p[:, 2]) - .36) * .235)), N(OR)), (C((0, 1.02, 0), .66, .06, 1, .0), N(OR)), (TO((0, 1.23, 0), .70, .04, 1), N(G)), (R(L((.1, 1.45, 0), (.1, 2.05, 0), .075), at, "z", -20), N(RE)), (R(C((.1, 1.36, 0), .13, .12, 1, .03), at, "z", -20), N(G)), (R(C((.1, 1.12, 0), .12, .16, 1, .04), at, "z", -20), N("#7A4A26"))]
def recipes():                                     # a cooking pot
    return [(C((0, .52, 0), .92, .52, 1, .12), N(RE)), (C((0, 1.04, 0), .97, .05, 1, .03), N(G)), (AND(EL((0, 1.06, 0), (.92, .32, .92)), lambda p: 1.06 - p[:, 1]), N(W)), (C((0, 1.40, 0), .07, .08), N(K)), (C((0, 1.50, 0), .17, .06, 1, .04), N(K)), *[(CUT(B((d * 1.02, .82, 0), (.20, .06, .28), .05), B((d * 1.0, .82, 0), (.09, .2, .16), .03)), N(K)) for d in (-1, 1)]]
def coffee():                                      # a cup on its saucer
    return [(CO((0, .10, 0), .60, 1.06, .07, .03), N(W)), (CUT(CO((-.04, .74, 0), .46, .74, .60, .05), CO((-.04, 1.22, 0), .58, .68, .20, .01)), N(W, (lambda x, y, z: (y > .72) & (y < .96), OR))), (C((-.04, 1.14, 0), .66, .05, 1, .0), N("#6B3E22")), (CUT(TO((.70, .80, 0), .28, .075), C((-.04, .8, 0), .56, .6)), N(W))]
def tickets():                                     # two tickets, one behind the other
    def one(x, y, z): return CUT(B((x, y, z), (1.0, .52, .035), .02), C((x + .46, y + .52, z), .10, .2, 2, 0.), C((x + .46, y - .52, z), .10, .2, 2, 0.))
    deco = lambda x0, y0, ink: ((lambda x, y, z: (np.abs(x - x0 - .46) < .018) & (np.floor(y * 14) % 2 == 0), ink), (lambda x, y, z: (np.abs(x - x0 + .30) < .50) & (np.abs(y - y0 - .16) < .09), ink), (lambda x, y, z: (np.abs(x - x0 + .42) < .38) & (np.abs(y - y0 + .12) < .04), ink), (lambda x, y, z: (np.abs(x - x0 + .52) < .28) & (np.abs(y - y0 + .27) < .04), ink), (lambda x, y, z: (np.abs(x - x0 - .74) < .13) & (np.abs(y - y0) < .30) & (np.floor(y * 17) % 2 == 0), ink))
    return [(one(.16, 1.12, -.30), N(OR, *deco(.16, 1.12, W))), (B((.16, .3, -.30), (.5, .3, .05), .02), N(M)), (one(-.14, .53, .10), N(W, *deco(-.14, .53, BL)))]
def flashlight():                                  # a torch standing on its end
    return [(C((0, .66, 0), .33, .66, 1, .05), N(OR, (lambda x, y, z: (y > .30) & (y < .95) & (np.floor(np.arctan2(z, x) * 5) % 2 == 0), "#D9661A"))), (CO((0, 1.48, 0), .32, .58, .20, .03), N(K)), (C((0, 1.82, 0), .60, .16, 1, .05), N(K)), (C((0, 1.97, 0), .50, .03, 1, .02), N("#FFF3B0")), (B((0, 1.10, .33), (.09, .13, .05), .04), N(W)), (C((0, .07, 0), .355, .07, 1, .03), N(K))]
def compass():                                     # a pocket compass
    ny = lambda x, y, z: (np.abs((x - 0) * .82 + (y - .98) * .57) * 4.6 + np.abs(-(x) * .57 + (y - .98) * .82) < .60) & (z > 0)
    return [(CUT(C((0, .98, 0), .96, .20, 2, .08), C((0, .98, .26), .80, .14, 2, .02)), N(BL)), (C((0, .98, .0), .82, .13, 2, .01), dial(.98, .80, (ny, W), (lambda x, y, z: ny(x, y, z) & (-x * .57 + (y - .98) * .82 > 0), RE), (lambda x, y, z: ny(x, y, z) & (-x * .57 + (y - .98) * .82 <= 0), K))), (C((0, .98, .15), .07, .03, 2, .02), N(YE)), (C((0, 1.98, 0), .10, .08), N(G)), (TO((0, 2.20, 0), .16, .045), N(G)), (B((0, .09, 0), (.56, .09, .30), .05), N(K))]
def scanner():                                     # a flatbed scanner, its lid up
    return [(B((0, .22, 0), (1.05, .22, .72), .08), N(G)), (B((0, .43, .02), (.90, .025, .58), .01), N("#2B4E6B", (lambda x, y, z: np.abs(x - .10) < .07, "#9BE8FF"), (lambda x, y, z: np.abs(x - .10) < .16, "#3F9ED6"))), (B((0, 1.16, -.62), (1.05, .72, .09), .06), N(W, (lambda x, y, z: (np.abs(x) < .88) & (np.abs(y - 1.14) < .56) & (z > -.6), G))), (B((-.08, 1.10, -.50), (.52, .62, .02), .01), N(W, (lambda x, y, z: (np.abs((y - .6) % .18 - .09) < .03) & (np.abs(x + .08) < .38), M), (lambda x, y, z: (np.abs(x + .22) < .24) & (np.abs(y - 1.45) < .14), OR))), (C((.80, .24, .72), .08, .04, 2, .02), N(OR))]
def passwords():                                   # a key standing on its end
    return [(CUT(C((0, 1.62, 0), .52, .11, 2, .05), C((0, 1.72, 0), .22, .4, 2, .0)), N(YE)), (B((0, .62, 0), (.12, .62, .09), .04), N(YE)), (U(B((.26, .12, 0), (.22, .12, .08), .03), B((.22, .46, 0), (.18, .11, .08), .03)), N(YE)), (C((0, 1.12, 0), .19, .06, 1, .03), N("#D99E1C")), (TO((.10, 1.90, 0), .26, .035, 0), N(G))]
def security():                                    # a padlock
    return [(B((0, .68, 0), (.86, .68, .34), .14), N(OR)), (U(AND(TO((0, 1.52, 0), .50, .13), lambda p: 1.52 - p[:, 1]), C((-.50, 1.36, 0), .13, .20, 1, .02), C((.50, 1.36, 0), .13, .20, 1, .02)), N(G)), (U(C((0, .80, .33), .15, .03, 2, .01), B((0, .56, .33), (.065, .22, .03), .01)), N(K))]
def assistant():                                   # a bell for the desk
    return [(C((0, .12, 0), 1.02, .12, 1, .06), N(BL)), (AND(EL((0, .30, 0), (.90, .82, .90)), lambda p: .28 - p[:, 1]), N(G)), (C((0, .31, 0), .94, .05, 1, .03), N(W)), (C((0, 1.16, 0), .08, .10), N(M)), (C((0, 1.28, 0), .20, .07, 1, .05), N(OR))]
def search():                                      # a magnifying glass
    at = (0, 1.0, 0); Z = lambda f: R(f, at, "z", 40)
    return [(Z(TO((0, 1.42, 0), .58, .10)), N(G)), (Z(C((0, 1.42, 0), .54, .05, 2, .03)), RN("#BFE3FA", at, "z", 40, (lambda x, y, z: (np.abs(np.hypot(x, y - 1.42) - .38) < .05) & (x < -.02) & (y > 1.40), W))), (Z(C((0, .72, 0), .09, .14)), N(M)), (Z(C((0, .26, 0), .16, .44, 1, .08)), N(OR))]
def downloads():                                   # an arrow that goes into a tray
    return [(CUT(B((0, .32, 0), (1.05, .32, .62), .08), B((0, .52, 0), (.93, .40, .50), .04), B((0, .70, .6), (.52, .30, .4), .05)), N(W)), (F([(-.20, 1.86), (.20, 1.86), (.20, 1.02), (.56, 1.02), (0, .30), (-.56, 1.02), (-.20, 1.02)], 0, .16, .05), N(BL))]
def cloud(): return [(level(puff(-.05, .0, 0)), N(W)), (level(puff(.62, .0, -.55, .74)), N("#A9D3F5"))]
def home():                                        # a house
    return [(B((0, .56, 0), (.80, .56, .62), .03), N(W, (lambda x, y, z: (np.abs(x + .30) < .20) & (y < .76) & (z > .5), BL), (lambda x, y, z: (np.abs(x - .34) < .22) & (np.abs(y - .62) < .20) & (np.minimum(np.abs(x - .34), np.abs(y - .62)) > .025) & (z > .5), "#8CC8F2"))), (F([(-.78, 1.08), (.78, 1.08), (0, 1.72)], 0, .60, .01), N(W)), (U(R(B((-.52, 1.44, 0), (.70, .07, .74), .03), (0, 1.86, 0), "z", 0), ) if 0 else F([(-1.06, 1.00), (0, 1.90), (1.06, 1.00), (1.06, 1.16), (0, 2.06), (-1.06, 1.16)], 0, .74, .02), N(OR)), (B((.50, 1.78, -.20), (.13, .30, .13), .02), N(G)), (O((-.18, .40, .63), .04), N(YE))]
def people(): return person(.52, -.35, 1.08, BL) + person(-.42, .18, .92, OR)
def pets():                                        # a bowl with a bone
    bone = U(L((-.42, 1.02, 0), (.42, 1.02, 0), .13), *[O((x, 1.02 + y, 0), .19) for x in (-.56, .56) for y in (-.13, .13)])
    return [(CUT(CO((0, .36, 0), 1.0, .80, .36, .06), CO((0, .66, 0), .52, .68, .20, .02)), N(RE)), (C((0, .54, 0), .62, .06, 1, .02), N("#A96B3A")), (R(bone, (0, 1.02, 0), "z", 24), N(W))]
def plants():                                      # a plant in its pot
    leaf = lambda a, l, y: R(R(EL((0, y + l * .52, 0), (.20, l * .56, .07)), (0, y, 0), "z", a), (0, y, 0), "y", a * .9)
    return [(CUT(CO((0, .40, 0), .42, .62, .40, .03), CO((0, .82, 0), .5, .52, .14, .01)), N(OR)), (C((0, .78, 0), .68, .10, 1, .03), N("#F39A50")), (C((0, .89, 0), .56, .02, 1, .0), N("#5B3B26")), *[(leaf(a, l, .82), N(c)) for a, l, c in ((-62, .95, "#6AA82E"), (-30, 1.18, GR), (4, 1.38, "#6AA82E"), (36, 1.15, GR), (66, .92, "#6AA82E"))]]
def sleep():                                       # a bed
    return [(B((-1.06, .72, 0), (.08, .72, .74), .06), N("#A9774B")), (B((1.10, .46, 0), (.08, .46, .74), .06), N("#A9774B")), (B((0, .34, 0), (1.05, .12, .68), .04), N("#A9774B")), (B((0, .56, 0), (1.02, .16, .66), .09), N(W)), (B((.32, .62, 0), (.74, .17, .71), .11), N(BL, (lambda x, y, z: x < -.22, W))), (B((-.70, .80, 0), (.24, .11, .48), .10), N(W))]
def calm():                                        # a candle in its dish
    fl = lambda p: SOFT(.04, O((0, 1.52, 0), .13), L((0, 1.56, 0), (0, 1.80, 0), .035))(p)
    return [(CUT(CO((0, .14, 0), .66, .92, .14, .04), CO((0, .26, 0), .66, .78, .12, .01)), N(BL)), (C((0, .70, 0), .42, .58, 1, .05), N(W)), (C((0, 1.30, 0), .03, .10), N(K)), (fl, N(YE, (lambda x, y, z: y < 1.50, OR))), (TO((.98, .26, 0), .16, .05), N(BL))]
def sports():                                      # a ball
    q = lambda x, y, z: rot(np.stack([x, y - .92, z], 1), "z", 24)
    return [(O((0, .92, 0), .92), N(OR, (lambda x, y, z: (lambda a: (np.abs(a[:, 0]) < .035) | (np.abs(a[:, 1]) < .035) | (np.abs(np.hypot(np.abs(a[:, 0]) - 1.0, a[:, 1]) - .62) < .038))(q(x, y, z)), K)))]
def work():                                        # a briefcase
    return [(B((0, .66, 0), (1.10, .66, .30), .10), N("#8A5633", (lambda x, y, z: np.abs(y - .78) < .018, "#5E3820"))), (CUT(B((0, 1.40, 0), (.36, .22, .07), .06), B((0, 1.34, 0), (.24, .16, .3), .04)), N(K)), (U(*[B((x, .78, .30), (.12, .13, .04), .03) for x in (-.55, .55)]), N(YE)), (U(*[B((x, .12, 0), (.14, .13, .32), .06) for x in (-.98, .98)], *[B((x, 1.22, 0), (.14, .12, .32), .06) for x in (-.98, .98)]), N("#6E4326"))]
def gifts():                                       # a present
    loop = lambda d: R(CUT(EL((d * .34, 1.66, 0), (.36, .21, .15)), EL((d * .38, 1.66, 0), (.22, .10, .4))), (0, 1.60, 0), "z", d * 14)
    return [(B((0, .56, 0), (.80, .56, .72), .03), N(W)), (B((0, 1.24, 0), (.90, .18, .82), .04), N(W)), (U(B((0, .56, 0), (.16, .565, .735), .02), B((0, 1.24, 0), (.16, .19, .835), .03), B((0, .56, 0), (.815, .565, .15), .02), B((0, 1.24, 0), (.915, .19, .15), .03)), N(RE)), (U(loop(-1), loop(1), EL((0, 1.55, 0), (.15, .14, .15))), N(RE))]
def tasks():                                       # a clipboard with a list
    ti = lambda y0: (lambda x, y, z: (z > .05) & (seg(x, y, (-.56, y0 + .02), (-.46, y0 - .09), .04) | seg(x, y, (-.46, y0 - .09), (-.28, y0 + .14), .04)), GR)
    return [(B((0, 1.0, -.04), (.86, 1.0, .06), .05), N("#A9774B")), (B((0, .92, .035), (.74, .84, .02), .01), N(W, *[(lambda x, y, z, k=k: (np.abs(y - k) < .045) & (x > -.10) & (x < .58) & (z > .05), M) for k in (1.38, .98, .58)], ti(1.38), ti(.98), (lambda x, y, z: (z > .05) & (np.abs(np.maximum(np.abs(x + .42), np.abs(y - .58)) - .11) < .022), M))), (B((0, 1.86, .06), (.36, .13, .08), .04), N(G)), (CUT(C((0, 2.02, .04), .18, .06, 2, .03), C((0, 2.05, .04), .08, .2, 2, 0.)), N(G))]
def meetings():                                    # a flip chart
    return [(U(L((-.40, 1.6, -.10), (-.74, .05, .14), .045), L((.40, 1.6, -.10), (.74, .05, .14), .045), L((0, 1.8, -.12), (0, .05, -.72), .045)), N(M)), (B((0, 1.34, .02), (.88, .70, .04), .03), N(W, *[(lambda x, y, z, a=a, t=t: (np.abs(x - a) < .14) & (y > .86) & (y < t) & (z > .02), c) for a, t, c in ((-.44, 1.14, BL), (0, 1.40, OR), (.44, 1.70, BL))], (lambda x, y, z: (np.abs(y - .84) < .025) & (np.abs(x) < .70) & (z > .02), M))), (B((0, 2.04, .04), (.92, .08, .09), .04), N(K)), (B((0, .62, .10), (.60, .04, .10), .02), N(G))]


THINGS = {f.__name__: f for f in (phone, mail, files, photos, settings, music, clock, messages, camera, browser, calendar, maps, video, weather, store, notes, calculator, games, health, contacts, wallet, bank, shopping, food, flights, travel, car, train, fitness, news, books, podcasts, radio, recorder, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, passwords, security, assistant, search, downloads, cloud, home, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings)}
TURN = -26
def draw(job, n, night=False, over=2):
    turn, parts = TURN, THINGS[job](); el = np.radians(24); f = V(0, -np.sin(el), -np.cos(el)); r = V(1, 0, 0); u = np.cross(r, f); o0 = V(0, .9, 0) - f * 9
    Q = lambda p: rot(p, "y", -turn)
    def dist(p, ids=False):
        q = Q(p); d = np.stack([g(q) for g, _ in parts]); return (d.min(0), d.argmin(0)) if ids else d.min(0)
    def march(o, d, far, steps=90):
        t = np.full(len(o), .0, np.float32); live = np.arange(len(o)); hit = np.zeros(len(o), bool)
        for _ in range(steps):
            if not len(live): break
            h = dist(o[live] + d[live] * t[live, None]); t[live] += h * .9; done = h < .0012; hit[live[done]] = True; live = live[~done & (t[live] < far)]
        return t, hit
    def rays(cx, cy, s, m): g = (np.arange(m) + .5) / m * 2 - 1; X, Y = np.meshgrid(cx + g * s, cy - g * s); D = f * 9 + X.reshape(-1, 1) * r + Y.reshape(-1, 1) * u; return D / np.linalg.norm(D, axis=1)[:, None]
    m = 120; d = rays(0, 0, 1.9, m).astype(np.float32); _, hit = march(np.tile(o0, (m * m, 1)), d, 13); ys, xs = np.where(hit.reshape(m, m)); k = 3.8 / m; x0, x1, y0, y1 = [v * k for v in (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1)]
    s = max(x1 - x0, y1 - y0) / 2 / .885; m = n * over; d = rays((x0 + x1) / 2 - 1.9, 1.9 - (y0 + y1) / 2 - .02 * s, s, m).astype(np.float32); o = np.tile(o0, (m * m, 1)); t, hit = march(o, d, 13)
    out = np.zeros((m * m, 4), np.float32); p = o[hit] + d[hit] * t[hit, None]; e = .002; N = np.stack([dist(p + V(*(e * (i == j) for j in range(3)))) - dist(p - V(*(e * (i == j) for j in range(3)))) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    _, idx = dist(p, True); q = Q(p); col = np.zeros((len(p), 3), np.float32)
    for i, (_, c) in enumerate(parts): w = idx == i; col[w] = c(q[w]) if w.any() else 0
    L_ = V(-.34, .66, .67); L_ /= np.linalg.norm(L_); sh = np.ones(len(p), np.float32); tt = np.full(len(p), .03, np.float32)
    for _ in range(26): h = dist(p + N * .012 + L_ * tt[:, None]); sh = np.minimum(sh, np.clip(.5 + 5 * h / tt, 0, 1)); tt += np.clip(h, .03, .2)
    ao = np.ones(len(p), np.float32)
    for j in (.05, .12, .24, .42): ao -= .32 * np.maximum(j - np.minimum(dist(p + N * j), p[:, 1] + N[:, 1] * j + .02), 0) / j * (.05 / j) ** .25
    ao = np.clip(ao, .25, 1); R = d[hit] - 2 * (d[hit] * N).sum(1)[:, None] * N; dif = np.clip((N @ L_ + .22) / 1.22, 0, 1); sky = .5 + .5 * N[:, 1]; fr = .04 + .5 * (1 - np.clip(-(d[hit] * N).sum(1), 0, 1)) ** 4
    lamp = 1 / (1 + np.exp(-(R @ L_ - .86) * 20)); H = L_ - d[hit]; H /= np.linalg.norm(H, axis=1)[:, None]; sheen = np.clip((N * H).sum(1), 0, 1) ** 28
    c = col * (dif * sh * .92 + ao * (.27 + .38 * sky + .14 * np.clip(N[:, 2], 0, 1)))[:, None] * V(1, .985, .96) + ((.10 * lamp + .10 * sheen) * (.3 + .7 * sh) + fr * sky * .35 * ao)[:, None]
    out[hit, :3] = c / (1 + np.maximum(c - .78, 0) * .55); out[hit, 3] = 1
    g = ~hit & (d[:, 1] < 0); tg = -o[g][:, 1] / d[g][:, 1]; pg = o[g] + d[g] * tg[:, None]; dg = np.maximum(dist(pg), 0); out[g, 3] = np.clip(.50 * np.exp(-(dg / .07)) + .24 * np.exp(-(dg / .22) ** 2), 0, .56) * (dg < .8); X, Y = np.meshgrid(*[np.abs((np.arange(m) + .5) / m * 2 - 1)] * 2); out[g, 3] *= np.clip((1 - np.maximum(X, Y).ravel()[g] - .025) / .09, 0, 1)
    solid = hit.reshape(n, over, n, over).mean((1, 3)).astype(np.float32); ring = solid                       # a thin soft dark edge under the thing, as white paper on a white ground needs it
    for q in range(16): c_, s_ = round(np.cos(q * np.pi / 8) * n / 120), round(np.sin(q * np.pi / 8) * n / 120); ring = np.maximum(ring, np.roll(solid, (s_, c_), (0, 1)))
    a = out.reshape(n, over, n, over, 4); al = a[..., 3:].mean((1, 3)); rgb = (a[..., :3] * a[..., 3:]).mean((1, 3)) / np.maximum(al, 1e-6); own = np.clip(ring - solid, 0, 1)[..., None] * .4; full = al + (1 - al) * own; rgb = (rgb * al + hexc("#20242C") * (1 - al) * own) / np.maximum(full, 1e-6); al = full; return Image.fromarray((np.clip(np.concatenate([np.clip(rgb, 0, 1) ** (1 / 2.2), al], 2), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


STYLE = dict(name="Soft Plastic", has=tuple(THINGS), draw=draw, halo=.95)


def one(a): draw(a[0], a[1]).save(f"{a[0]}.png")


if __name__ == "__main__":
    from multiprocessing import Pool
    n = int(sys.argv[1]); names = sys.argv[2:] or list(THINGS)
    with Pool(7) as pool: pool.map(one, [(k, n) for k in names], chunksize=1)
