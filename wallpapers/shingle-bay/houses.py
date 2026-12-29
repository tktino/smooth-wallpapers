"""The buildings of A Little Town for a wide view: the same pieces, stones and lamp as in the icons (tools/styles/masonry.py and littletown.py), painted once by day and once by night,
with the light that comes out of the windows kept apart, so it can shine on what stands around."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "styles")]
import numpy as np
from masonry import *
import littletown as town
from littletown import CREAM, WHITE, OAK, TILE, SLATE, PATINA, GOLD, BLACK, STONE, trim, quiet

FINE = 6                                                     # points for one unit in what is kept
town.smoke = lambda *a, **k: None                            # smoke is painted into the air of the picture instead
_dial, _plain = town.dial, town.plain


def dial(*a, **k):                                           # the clock tower has a lamp behind its faces
    town.plain = lambda c, *q, **w: _plain(c, .1, .02, .34) if c == "#FFF9EA" else _plain(c, *q, **w)
    try: _dial(*a, **k)
    finally: town.plain = _plain


town.dial = dial
DAY = dict(sun=(1.04, .97, .85), sky=(.42, .45, .52), back=(.62, .42, .20), low=(.10, .085, .09), own=.42, street=(0, 0, 0))
NIGHT = dict(sun=(.10, .13, .20), sky=(.055, .078, .16), back=(.03, .03, .05), low=(.018, .022, .045), own=0., street=(.34, .19, .07))


def paint(b):
    """Colors by day and by night and the own light, each with its cover left in, and where the foot of the building is."""
    P = np.concatenate([c[0] for p in b.pieces for c in p.cells]); a = np.stack([P @ RIGHT, -(P @ UP)], 1); lo, hi = a.min(0) - 1, a.max(0) + 1; W0, H0 = (np.ceil((hi - lo) * FINE).astype(int) * int(K / FINE)); at = lambda p: np.stack([np.asarray(p) @ RIGHT, -(np.asarray(p) @ UP)], -1) - lo
    out = np.zeros((H0, W0, 9), F); full = np.zeros((H0, W0), bool); M = {id(DAY): 0, id(NIGHT): 3}
    for p in b.pieces:
        q = [at(c[0]) for c in p.cells]; al = np.concatenate(q); a0 = np.maximum(np.floor(al.min(0) * K) - 1, 0).astype(int); a1 = np.minimum(np.ceil(al.max(0) * K) + 2, (W0, H0)).astype(int); W, H = a1 - a0
        if min(W, H) < 1: continue
        im = Image.new("I", (int(W), int(H)), 0); d = ImageDraw.Draw(im)
        for i, c in enumerate(q): d.polygon([tuple(v) for v in c * K - a0], fill=i + 1)
        idx = np.asarray(im); on = idx > 0
        if not on.any(): continue
        yy, xx = np.nonzero(on); I = idx[on] - 1; X = np.stack([(xx + a0[0]) / K, (yy + a0[1]) / K, np.ones(len(xx))], 1)
        co = np.stack([np.linalg.lstsq(np.c_[c2, np.ones(len(c2))], np.c_[c[1], c[2], c[0][:, 2]], rcond=1e-6)[0] for c, c2 in zip(p.cells, q)]); val = np.einsum("nk,nkm->nm", X, co[I]); u, v = val[:, 0].astype(F), val[:, 1].astype(F); n = val[:, 2:5]; z = val[:, 5]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        t, h, gloss, own = p.mat(u, v); h = np.broadcast_to(h, u.shape); e = .07; hu, hv = ((np.broadcast_to(p.mat(u + x, v + y)[1], u.shape) - h) / e for x, y in ((e, 0), (0, e))); flatn = len(p.cells) == 1
        if flatn: U, V = ways(p.cells[0][2][0])
        else: U = np.cross([0, 0, 1], n); U = U / np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-3); V = np.cross(n, U)
        r = n - np.clip(hu, -1.6, 1.6)[:, None] * U * .55 - np.clip(hv, -1.6, 1.6)[:, None] * V * .55; r = r / np.linalg.norm(r, axis=1, keepdims=True); sun = np.ones(len(u), F); near = np.ones(len(u), F)
        if flatn and p.shade: s_, g_ = b.shades(p.cells[0][0], p.cells[0][2][0], at, a0, (W, H), 1.); sun = 1 - s_[on]; near = 1 - g_[on]
        for v0, v1, k in p.under: near = near * (1 - k * step(v0, v1, v))
        if p.inset or p.edge: g = np.pad(on, 1); k = p.inset * K if p.inset else 1; soft = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(k * .55, .22 * K))), F)[1:-1, 1:-1] / 255
        if p.inset: i1 = np.roll(soft, (round(k * .7), -round(k * .5)), (0, 1)); dim = np.clip(1 - i1[on], 0, 1); t = t * (1 - .75 * dim ** 1.2)[:, None]; own = own * (1 - .8 * dim)
        lit = np.clip(r @ LAMP, 0, 1).astype(F) * sun; sky = (.5 + .5 * r[:, 2]).astype(F); back = np.clip(r @ unit([-.8, -.45, .1]), 0, 1).astype(F); own = np.broadcast_to(np.asarray(own, F), u.shape); sp = np.clip(r @ HALF, 0, 1) ** 38 * sun * .9 + step(.55, .95, r @ unit([-.35, -.25, .9])) * .16
        sl = (slice(a0[1], a1[1]), slice(a0[0], a1[0]))
        for w in (DAY, NIGHT):
            L = lit[:, None] * np.array(w["sun"], F) + (sky[:, None] * np.array(w["sky"], F) + back[:, None] * np.array(w["back"], F) + np.array(w["low"], F) + (np.exp(-np.maximum(z, 0) / 15) * (.35 + .65 * np.clip(1 - r[:, 2], 0, 1)))[:, None] * np.array(w["street"], F)) * near[:, None]
            c = t * L * p.dim + t * (own * w["own"])[:, None]; f_ = 1 if w is DAY else .22; c = c + (sp * gloss)[:, None] * np.array([1, .96, .88], F) * f_
            if p.edge: k = np.clip((.93 - soft[on]) * 2, 0, 1) * .17 * p.edge; c = c * (1 + k * (sun * .8 + .2))[:, None] + k[:, None] * .05 * sun[:, None] * f_
            old = out[sl][on]; k = np.where(full[sl][on], p.clear, 1.)[:, None]; m = M[id(w)]; old[:, m:m + 3] = old[:, m:m + 3] * (1 - k) + c * k
            if w is NIGHT: old[:, 6:9] = old[:, 6:9] * (1 - k) + (t ** 1.25 * own[:, None] * np.array([1.5, 1.12, .74], F)) * k
            out[sl][on] = old
        full[sl] |= on
    r = int(K / FINE); small = lambda q: q.reshape(H0 // r, r, W0 // r, r, -1).mean((1, 3)); cover = small(full.astype(F)); out = small(out)
    ground = [np.stack([w @ RIGHT, -(w @ UP)], 1) for w in (q - (np.maximum(q[:, 2:], 0) / LAMP[2]) * LAMP for q in b.stops)]; foot = [np.stack([w @ RIGHT, -(w @ UP)], 1) for w in (q * [1, 1, 0] for q in b.stops if q[:, 2].min() < 12)]
    return dict(c=out[..., :3], n=out[..., 3:6], l=out[..., 6:], a=cover[..., 0], at=-lo, shade=np.array(ground, object), foot=np.array(foot, object))


# ---- Plain houses for the lanes, so that not every roof is an app
def house(wall, roof, w=17, d=13, h=21, up=15, door="#2C6A74", along="x", floors=1, chimney=1, side=0, pot=None):
    b = Building(); y = -d; b.box(-w - 1.2, w + 1.2, y - 1.2, d + 1.2, 0, 3, stone(STONE, "#A3937A", 8, 4)); H = h * floors; b.box(-w, w, y, d, 3, 3 + H, wall); b.gable(-w, w, y, d, 3 + H, up, roof, wall, along=along, over=2.6)
    for f in range(floors):
        z = 8 + f * h
        for x in ((-w * .56, w * .56) if f == 0 or w < 15 else (-w * .56, 0, w * .56)): b.window("front", y, x, z + 1, 6.4, 8.6, .4 * (f % 2), bars=(2, 2), sill=WHITE)
        b.window("left", -w, side, z + 1, 6.4, 8.6, 0, bars=(2, 2))
    if along == "y": b.window("front", y, 0, H + 6, 5, 6.4, 1., bars=(2, 2))
    b.door("front", y, 0, 3, 6.8, 12.6, .5, wood(door, 3)); b.ball((2.2, y - 1.4, 8.6), .6, GOLD)
    if chimney: x = w * .5 * chimney; q = 3 + H + up * (.55 if along == "x" else .2); b.box(x - 2.6, x + 2.6, 1, 6, q, 3 + H + up + 7, pot or brick("#B4513A")); b.box(x - 3.3, x + 3.3, .3, 6.7, 3 + H + up + 6, 3 + H + up + 8, trim)
    return b


def tree(c="#5C9A48", s=1., kind=0):
    b = Building(); b.bar((0, 0, 0), (0, 0, 14 * s), 1.7 * s, wood(OAK, 3), r2=1.2 * s); G = np.random.default_rng(kind + 3)
    if kind == 9:
        for i in range(5): b.turn(0, 0, [((11 - 2 * i) * s, (6 + 7 * i) * s), (.05, (18 + 7.4 * i) * s)], grass(c), m=40)
        return b
    l = [(9.5 * math.cos(t) * G.uniform(.6, 1), 9.5 * math.sin(t) * G.uniform(.6, 1), G.uniform(14, 21), G.uniform(5.4, 7.4)) for t in np.linspace(0, math.tau, 9)[:-1] + G.random()] + [(0, 0, 22, 9.4), (2, -2, 28.5, 6.4), (-3.4, 1, 26, 6.6)]
    for x, y, z, r in sorted(l, key=lambda q: np.array(q[:3]) @ EYE): b.ball((x * s, y * s, z * s), r * s, grass(c), .92)
    return b


def bush(c="#5C9A48", kind=0):
    b = Building(); G = np.random.default_rng(kind)
    for x in np.linspace(-11, 11, 6): r = G.uniform(4.2, 6.6); b.ball((x, G.uniform(-2, 2), r * .7), r, grass(c), .9)
    return b


def lamp():
    b = Building(); b.turn(0, 0, [(1.9, 0), (1.2, 2.4), (.7, 4)], BLACK); b.bar((0, 0, 3), (0, 0, 19), .6, BLACK, m=10); b.sides(0, 0, 6, 1.5, 2.6, 19, 24, lambda u, v: (flat("#FFE9A8", u), 0 * u, 0, .9), 20); b.sides(0, 0, 6, 3.3, .01, 24, 27, BLACK, 20); return b


def boat(sail="#F6EFE1", hull="#C23B2C"):
    b = Building(); m = plain(hull, .2, .03); s = np.linspace(-1, 1, 15); half = lambda t: 5.2 * (1 - max(t, 0) ** 2.2) * (1 - .25 * max(-t, 0) ** 3); L = 15
    for g in (1, -1): b.skin([[(L * t, g * half(t) * .55, 0), (L * t + 1.4 * max(t, 0), g * half(t), 5 + 1.6 * max(t, 0) ** 2)] for t in s], [[unit((.3 * max(t, 0), g, -.3))] * 2 for t in s], [[(L * t, 0), (L * t, 5)] for t in s], m)
    b.face([(L * t + 1.4 * max(t, 0), -half(t), 4.6 + 1.6 * max(t, 0) ** 2) for t in s] + [(L * t + 1.4 * max(t, 0), half(t), 4.6 + 1.6 * max(t, 0) ** 2) for t in s[::-1]], wood("#C99555", 2.4), n=(0, 0, 1)); b.bar((2, 0, 4), (2, 0, 33), .55, wood(OAK), m=8)
    c = plain(sail, .02, .05); b.solid([(1, 0, 8), (1, 0, 31), (-12, 0, 8.6)], (0, -.3, 0), c, end=c); b.solid([(3, 0, 8), (3, 0, 28), (13, 0, 7.6)], (0, -.3, 0), c, end=c); return b


def lighthouse():
    b = town.flashlight(); b.pieces = [p for p in b.pieces if p.shade or not (len(p.cells) == 1 and abs(p.cells[0][2][0] @ EYE - 1) < 1e-6)]; return b      # its beam is painted into the air


def walker(coat="#C23B2C", legs="#33415C", hair="#5A3A24", skin="#D9A07A", hat=None, x=0., s=1., b=None):
    b = b or Building(); m = plain(coat, .04, .05); at = lambda p: (x + p[0] * s, p[1] * s, p[2] * s)
    for g, k in ((-1.1, 1.2), (1.1, -1.2)): b.bar(at((g, k, 0)), at((g, 0, 5)), .95 * s, plain(legs, .04, .05), m=10)
    b.turn(x, 0, [(2.9 * s, 3.8 * s), (2.5 * s, 7 * s), (1.9 * s, 10.6 * s), (.6 * s, 11.6 * s)], m, m=24)
    for g, k in ((-1, -1.6), (1, 1.2)): b.bar(at((g * 2, 0, 10.2)), at((g * 3.1, k, 5.6)), .8 * s, m, m=10); b.ball(at((g * 3.1, k, 5.2)), .85 * s, plain(skin, .02, .03))
    b.ball(at((0, 0, 13.6)), 2.3 * s, plain(skin, .02, .03)); b.ball(at((.3, .5, 14.2)), 2.35 * s, plain(hair, .04, .1), .9)
    if hat: b.turn(x, 0, [(3.7 * s, 14.9 * s), (3.7 * s, 15.3 * s), (2.1 * s, 15.5 * s), (1.7 * s, 17.4 * s), (.05, 17.6 * s)], plain(hat, .04, .06), m=24)
    return b


def pair(): return walker("#F0B23C", "#5A3A24", "#8A4A2A", "#E8B790", x=4.6, s=.68, b=walker("#2C6A74", "#33415C", "#2E2320", "#B97F58", "#EDE0C4", x=-3))


def cart():
    b = Building(); w = wood("#B4703C", 3)
    for y in (6.4, -6.4):
        if y < 0: b.box(-10, 10, -5.4, 5.4, 6, 11, w); [b.ball((x, k, 11.6), 3., q, .8) for x, k, q in ((-6.4, 2, plain("#E9883A", .2, .05)), (-1, 2.4, grass("#6FA04A")), (5, 2, plain("#C23B2C", .2, .05)), (-4, -2, grass("#5C9A48")), (1.6, -2, plain("#F0B23C", .2, .05)), (6.6, -2, plain("#E9883A", .2, .05)))]
        t = np.linspace(0, math.tau, 25); [b.bar((1 + 5.2 * math.cos(i), y, 5.4 + 5.2 * math.sin(i)), (1 + 5.2 * math.cos(j), y, 5.4 + 5.2 * math.sin(j)), .75, wood(OAK), m=8, ends=False) for i, j in zip(t, t[1:])]; [b.bar((1 - 5 * math.cos(i), y, 5.4 - 5 * math.sin(i)), (1 + 5 * math.cos(i), y, 5.4 + 5 * math.sin(i)), .5, wood(OAK), m=8) for i in (0, math.pi / 3, 2 * math.pi / 3)]
    b.bar((-10, -4, 8), (-21, -4, 9.6), .6, w, m=8); return walker("#C23B2C", "#33415C", "#5A3A24", "#D9A07A", "#EDE0C4", x=-23, b=b)


BRICK, CREAMY, PINK, BLUE_, GREEN_, YELLOW, SAGE, WHITISH, CREAMSTONE = brick(), plaster("#F1E2C4"), plaster("#E9A08E"), plaster("#7FA9C4"), plaster("#9DBB8A"), plaster("#EDBE62"), plaster("#C9CFA0"), plaster("#F4EFE4"), stone("#E3D3B0", "#A3937A", 5, 3); RED = TILE; TEAL_ = shingle("#3F8F86", "#2F716C"); PLUM = shingle("#8A5A7C", "#6E4564"); BLUE = shingle("#4A78B8", "#3A629C"); GREENR = shingle("#4F8A5C", "#3D6F4A"); MOSS = shingle("#C08A4A", "#A3703A")
OWN = dict(lighthouse=lighthouse, lamp=lamp, boat=boat, boat2=lambda: boat("#EDBE62", "#2F6FA8"), tree0=lambda: tree(), tree1=lambda: tree("#6FA04A", .9, 1), tree2=lambda: tree("#4E8A4C", 1.1, 2), bush0=lambda: bush(), bush1=lambda: bush("#6FA04A", 1), pine=lambda: tree("#3F7A52", 1., 9),
    h0=lambda: house(BRICK, SLATE), h1=lambda: house(CREAMY, RED, 15, 12, 20, 15, "#C23B2C", "y"), h2=lambda: house(BLUE_, RED, 16, 13, 19, 14, "#F0B23C"), h3=lambda: house(YELLOW, TEAL_, 13, 12, 19, 15, "#2F7350", "y", 2), h4=lambda: house(BRICK, BLUE, 14, 12, 19, 14, "#2F7350", "y", 2, -1),
    h5=lambda: house(GREEN_, MOSS, 18, 12, 20, 14, "#8A5A34"), h6=lambda: house(PINK, SLATE, 17, 13, 19, 14, "#2C6A74", "x", 2), h7=lambda: house(CREAMY, GREENR, 19, 13, 20, 15, "#C23B2C"), h8=lambda: house(CREAMY, PLUM, 13, 12, 20, 16, "#2C6A74", "y", pot=CREAMSTONE),
    h9=lambda: house(BLUE_, SLATE, 15, 13, 21, 16, "#C23B2C", "y", 1, -1, pot=CREAMSTONE), h10=lambda: house(SAGE, RED, 19, 12, 20, 14, "#F0B23C", "x", 1, -1), h11=lambda: house(YELLOW, PLUM, 17, 13, 20, 15, "#2C6A74", "x", 1, 0), h12=lambda: house(BLUE_, MOSS, 14, 12, 19, 14, "#C23B2C", "y", 2, 1, pot=CREAMSTONE),
    h13=lambda: house(PINK, TEAL_, 16, 12, 20, 15, "#8A5A34", "x", 1, -1, pot=CREAMSTONE), h14=lambda: house(WHITISH, BLUE, 18, 13, 19, 14, "#2F7350", "x", 2, -1), h15=lambda: house(BRICK, MOSS, 16, 12, 21, 15, "#EDE0C4", "y", 1, 0), h16=lambda: house(PINK, GREENR, 15, 12, 20, 16, "#2C6A74", "y", 1, -1, pot=CREAMSTONE),
    h17=lambda: house(YELLOW, RED, 17, 13, 20, 14, "#2C6A74", "x", 1, 1, pot=CREAMSTONE),
    walker=walker, walker1=lambda: walker("#6E4A86", "#2E2320", "#2E2320", "#8A5A3C"), walker2=lambda: walker("#3F8F5C", "#6A4A30", "#C9833A", "#EBC09A", "#C23B2C"), pair=pair, cart=cart)
POT = dict(home=(10.6, 58.7), h1=(7.5, 46), h2=(8, 44), h5=(9, 45), h6=(8.5, 63), h7=(9.5, 46), h9=(-7.5, 48), h10=(-9.5, 45), h12=(7, 63), h14=(-9, 63))      # where the smoke comes out: x and height; for the cottage right and up on the picture
make = lambda name: (OWN.get(name) or town.THINGS[name])()
