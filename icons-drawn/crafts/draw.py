"""Turns the parts of objects.py into cloth and into glaze."""
from objects import O
import base, numpy as np, math
from base import *
from objects import fit
O = {k: fit(v) for k, v in O.items()}
def form(q):
    k, *v = q.split(" ")
    if k == "c": return Form(circle=tuple(map(float, v)))
    if k == "r": return Form(rect=tuple(map(float, v)))
    if k == "e": x, y, a, b = map(float, v); return Form(f"M{x-a} {y}A{a} {b} 0 1 1 {x+a} {y}A{a} {b} 0 1 1 {x-a} {y}Z")
    if k == "l":
        w, p = q[2:].split(" ", 1); return Form(line=p, w=float(w))
    return Form(q)
def middle(f):
    m = f.d < -.5; return float(X[m].mean()), float(Y[m].mean()), float(X[m].max() - X[m].min()), float(Y[m].max() - Y[m].min()), float(m.sum()) / PER ** 2
def thread(name):
    import cloth as T
    from kogin import sew
    s = T.Cloth(); C = dict(D=T.DEEP, M=T.MID, S=T.SOFTB, P=T.PALE, L=T.LINEN, W=T.COTTON); seed = sum(map(ord, name))
    PAT = dict(A=T.lattice(8, [(0, 1), (4, 4)], 2), B=T.lattice(6, [(0, 1)], 1), C=T.lattice(9, [(0, 1), (4, 5)], 1), N=T.nest((0, 1), (4, 6), (9, 9), (12, 14), (17, 17), (20, 22), (25, 25), (28, 30), (33, 33)))
    for i, (q, t, _) in enumerate(O[name]):
        if t == "-": continue
        k = q[0]; c = C[t[0]]; light_ = t[0] in "LWP"; fl = t[1:]
        if k == "k": x, y, r = map(float, q[2:].split()); s.knot(x, y, r, c)
        elif k == "f": x, y, r = map(float, q[2:].split()); s.stitch(x, y, r, c)
        elif k == "d": w, p = q[2:].split(" ", 1); s.dashes(p, max(float(w), 1.5), c)
        elif k == "l" and float(q.split(" ")[1]) < 6: w, p = q[2:].split(" ", 1); s.string(p, float(w), c, 2.5)
        else:
            f = form(q); x, y, w, h, a = middle(f); pat = next((PAT[z] for z in "ABCN" if z in fl), None); small = min(a / 12, 9); r = 6 if a > 900 else 4
            s.piece(f, c, 2.6 if a > 1500 else 1.8, max(3, min(9, small)), pat, (x, y), 2.4, None if "n" in fl else "cord", seam=((4.4 if a > 700 else 3.2), T.MID if light_ else T.COTTON) if "s" in fl else None, seed=seed + i, far=1.3 if a > 500 else .8)
    return s
def glaze(name):
    import glaze as G
    C = dict(C=G.COB, S=G.SKY, Y=G.YEL, O=G.OCH, V=G.MAN, G=G.GRN, W=G.TIN); EDGE = dict(C=None, S=G.COB, Y=G.OCH, O=G.MAN, V=None, G=G.GRN, W=None); INK = dict(C=G.COB, S=G.COB, Y=G.COB, O=G.MAN, V=G.MAN, G=G.COB, W=G.COB)
    s = G.Faience(None, sum(map(ord, name)) % 97); body = []; under = {}
    for i, (q, _, g) in enumerate(O[name]):
        if g == "-": continue
        k, c, fl = q[0], g[0], g[1:]
        if k == "k":
            x, y, r = map(float, q[2:].split()); f = Form(circle=(x, y, r)); s.gem(x, y, r, C[c]) if r > 2.8 or c in "WY" else (s.free(f), s.dot(x, y, r, C[c]))
            if r > 3.4: s.line(f, 1, INK[c])
            if x < 12 or y < 12 or x > 96: body.append(f)
        elif k == "f":
            x, y, r = map(float, q[2:].split())
            s.bloom(x, y, r, C[c]) if c in "WY" or under.get("last") in tuple("YO") else s.flower(x, y, r, C[c], G.YEL if under.get("last") != "Y" else G.TIN, 8)
        elif k == "d":
            w, p = q[2:].split(" ", 1); s.reserve(p, float(w)) if c in "WY" or under.get("last") in tuple("YO") else None; s.draw(p, float(w) * .95, C[c])
        else:
            f = form(q); x, y, w, h, a = middle(f); way = 80 if h > 1.6 * w else 6 + (i * 37) % 28; body.append(f); s.free(f, .3); under["last"] = c
            if c == "W": s.wash(f, G.SKY, .16, way); s.shade(f, x - w * .2, y - h * .25, max(w, h) * .36, G.SKY, .6)
            else:
                s.wash(f, C[c], dict(C=.86, S=.75, Y=1, O=.9, V=.85, G=.85)[c], way, dark=EDGE[c]); s.shade(f, x - w * .22, y - h * .25, max(w, h) * .32, {"S": G.COB, "Y": G.OCH, "O": G.MAN}.get(c, C[c]), .6 if c != "O" else .4)
            if "+" in fl: s.up(f, 1.8 if a > 300 else 1.3, 3.4 if a > 300 else 2)
            if "n" not in fl: s.line(f, 2 if a > 900 else 1.6 if a > 200 else 1.3, INK[c])
    s.f = join(*body, grow=3.3); return s
