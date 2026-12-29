"""Boots by the Door: a low, slightly crooked door between two roots of an old oak stands a hand's width open. A strip of light falls out over the moss, a small muddy pair of boots stands beside it. Green morning by day; by night blue, with five fireflies.
  python3 -W ignore wallpapers/boots-by-the-door/make.py <folder> [tall] [wide]      (STEP=12 draws it small and fast)"""
import os, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / p) for p in ("tools", "tools/styles")]
from finds import *

# door: its middle across; ground: where it stands, down; r, cx: how thick the tree is and its middle; names: where the first row of names begins; fire: where the fireflies are and how bright
VIEWS = dict(tall=dict(size=(1082, 2342), door=-3., ground=.397, r=47., cx=0., peak=.235, names=.60, dip=.0007, side=0, ramp=.15, sun=40, fire=((.10, .300, 1.), (.87, .285, .8), (.93, .372, 1.), (.20, .384, .7), (.73, .330, .75))),
             wide=dict(size=(2200, 1400), door=44., ground=.512, r=84., cx=22., peak=.237, names=.66, dip=.00025, side=18, ramp=.10, sun=62, fire=((.055, .345, 1.), (.135, .445, .8), (.545, .425, .9), (.905, .330, .75), (.955, .455, 1.))))
P = dict(day=dict(amb=.86, tone=(.93, 1.0, .90), shade=(.56, .76, .84), sky=("#3E5F48", "#5F8257", "#C3D596"), lamp=.50, own=7, low=.60),
         night=dict(amb=.44, tone=(.44, .68, 1.45), shade=(.32, .52, 1.30), sky=("#0B1630", "#132848", "#1D3B5E"), lamp=1.45, own=9, low=.34))
K, PAD, DW, DH, DZ, OPEN, TILT = int(os.environ.get("STEP", 20)), 6, 7.6, 24., 8.5, 30., -2.5      # dots to a unit; the door: half its width, height, how far in front, how far open, how crooked
GOLD = np.array([1.22, .80, .34], F4)
three = lambda f, a, *k: np.stack([f(a[..., i], *k) for i in range(3)], -1)


def arch(w, h, n=26):
    """A door that ends in a soft point: two arcs that lean on each other."""
    c = w * .75; R = w + c; t = np.linspace(0, math.acos(c / R), n); x = np.maximum(-c + R * np.cos(t), 0); y = h + (np.sin(t) - math.sin(t[-1])) * R * 1.05; return np.vstack([[(w, 0)], np.c_[x, y], np.c_[-x[::-1], y[::-1]][1:], [(-w, 0)]])
def pane(w, h): u, v = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 40), indexing="ij"); a = arch(w, h, 30)[:31]; y = u * h; x = np.interp(y, a[:, 1], a[:, 0]) * v; return np.dstack([x, y, 0 * x - .5]), np.dstack([x, y])


class Scene:
    def __init__(s, name):
        s.v = VIEWS[name]; s.W, s.H = s.v["size"]; s.floor = (.5 - s.v["ground"]) * s.H / 10; s.B = rot(z=TILT); s.o = A3((s.v["door"], s.floor + .3, DZ)); s.lift = lambda X, Z: s.floor + 1.2 - .085 * (Z - DZ) - .0019 * np.clip(Z - DZ, 0, None) ** 2 + 1.3 * np.sin((X - s.v["door"] - 3) / 16 + .9) * np.cos(Z / 21) + s.v["dip"] * (X - s.v["door"]) ** 2
        s.materials(); s.carve()

    def materials(s):
        floor, rootmoss, turf_ = s.floor, moss("#5F8638", "#28452A", "#8FB055", .50), moss("#5B8640", "#2E5230", "#7FA556", .42)
        def bark(p, q, u, v):
            """Oak: long thick ridges that part and meet, dull and dry, with small cracks across and along them."""
            w = 1.1 * nz(p, q, 18, 3, 3.) + .22 * nz(p, q, 5, 13, 2.6); z = lambda size, seed, st, sh, n, pw=1.25: np.clip(1 - np.abs(nz(p + w + sh, q, size, seed, st)) * n, 0, 1) ** pw
            big, f, g = z(9., 5, 8., 0, 1.7), z(3.4, 11, 10., 40, 2.0), z(1.7, 19, 8., 80, 2.3); on = (1 - f) * (1 - .6 * big); hair = z(.62, 61, 6., 120, 3.2, 1.6) * on; across = z(.95, 67, .55, 160, 4.2, 1.5) * on * np.clip(.5 + nz(p, q, 4, 71), 0, 1); dust = nz(p, q, .34, 73, 1.6); n = nz(p, q, .8, 7, 2.6)
            d = np.clip(.55 * big + .80 * f + .42 * g * (1 - f) + .42 * hair + .40 * across, 0, 1.2); c = mix(hx("#A1836A") * np.ones(p.shape + (1,), F4), hx("#2A2126"), np.clip(d, 0, 1) * .92); c = c * (1 + .12 * n + .10 * dust + .09 * nz(p, q, 2.6, 9, 3) + .12 * nz(p, q, 20, 21, 2))[..., None]
            e = .6 * nz(p, q, 6, 27, 1.) + .45 * nz(p, q, 1.9, 37, 1.) + .25 * nz(p, q, .8, 39, 1.); k = np.clip(e * .85 + .46 - (q - floor) / 11, 0, 1) * np.clip(.72 + .35 * np.sin(p / 11. + .7), 0, 1); k = ease(np.clip(k * 1.25 - .45 * f - .05, 0, 1)) * .92      # moss on the roots, more of it on the weather side
            mc, mh, _, _ = rootmoss(p, q, u, v); return mix(c, mc, k * .94), -1.7 * big * (1 - .4 * k) - 1.95 * f * (1 - .7 * k) - (.75 * g * (1 - f) + .26 * hair + .24 * across) * (1 - k) + .12 * n + .05 * dust * (1 - k) + k * (.10 + .30 * mh), 0, 0
        def turf(p, q, u, v): a, h, g, t = turf_(p, q * .42, u, v); return (a * .55 + hx("#53793A") * .45) * (1 + .08 * nz(p, q, 9, 31))[..., None], h * .30, 0, t
        def planks(p, q, u, v):
            k = p / 3.6 + .5; j = np.clip((np.abs(k % 1 - .5) - .44) / .04, 0, 1); i = np.floor(k); n = nz(p + i * 31, q, .8, 4, 14); wear = np.clip((3.5 - q) / 6, 0, 1); c = hx("#9A6238") * (1 + .18 * n + .14 * nz(i * 7.3, 0 * p, 1, 5))[..., None]; return mix(mix(c, hx("#4B4A34"), wear * .45), hx("#1E120C"), j * .92), .22 * n - 1.0 * j, .03, 0
        bark.rough = 1; turf.rough = .8; s.bark, s.turf, s.planks, s.beam, s.leather = bark, turf, planks, twigskin("#8D6240", "#3F2919"), smooth("#96502C", "#74391F", .30); s.beam.rough = .6

    def tree(s, b):
        v, f, r0, cx = s.v, s.floor, s.v["r"], s.v["cx"]; z = r0 / 47; top = (.5 + .03) * s.H / 10; y = np.linspace(top, f - .04 * 234, 620); t = np.linspace(-.35, math.pi + .35, round(760 * z)); foot = np.exp(-np.clip((y - f) / 10., 0, None) / 1.35); r = r0 + 3. * np.exp(-np.clip((y - f) / 10., 0, None) / 8) + 20 * foot; t0 = math.acos((v["door"] - cx) / r0); a = (t - t0) * z; root = lambda c, w: np.exp(-((a - c) / w) ** 2)
        lobe = 1.05 * root(.46, .17) + root(-.50, .18) + .8 * root(1.02, .20) + .85 * root(-1.08, .22) + .30 * np.cos(9 * a + 14.6) + (.9 * root(1.72, .22) + .8 * root(-1.66, .20) + root(2.36, .22) + .9 * root(-2.25, .2) if z > 1.2 else 0)
        R = r[:, None] + 47 * ((.020 + .25 * foot[:, None]) * lobe - .05 * foot[:, None] * root(0, .30)); X = cx + 2.2 * np.sin(y / 60.)[:, None] + R * np.cos(t); Z = -7.2 - .72 * r0 * math.sin(t0) + .72 * R * np.sin(t); q = np.broadcast_to(y[:, None], X.shape)
        b.sheet(np.dstack([X, q, Z]).transpose(1, 0, 2), np.dstack([np.broadcast_to(t * 42 * z, X.shape), q]).transpose(1, 0, 2), s.bark, two=True, bend=.9)

    def carve(s):
        b = s.b = Stump("boots", k=K, w=s.W / 10 + 2 * s.v["side"], h=s.H / 10, pad=PAD, view=rot(x=9), scale=1.); s.tree(b); q = s.W / 20 + 18 + s.v["side"]; X, Z = np.meshgrid(np.linspace(-q, q, round(q * 13)), np.r_[np.linspace(-90, -24, 70), np.linspace(-23.7, 60, 620), np.linspace(60.5, 235, 350)], indexing="ij"); b.sheet(np.dstack([X, s.lift(X, Z), Z]), np.dstack([X, Z]), s.turf, two=True, bend=1.6)
        part = s.part = {}; B, o = s.B, s.o; b.at(B, o); part["frame"] = len(b.mats); b.slab(arch(DW + .6, DH + .5), -6, -.9, plain("#1A100B"), r=.2, step=.4); part["gold"] = len(b.mats); b.sheet(*pane(DW, DH), plain("#FFD98A"), two=True)
        a = arch(DW + 1.7, DH + 1.7, 14); P_ = np.c_[a, np.full(len(a), .6)]; P_[0, 1] = P_[-1, 1] = -2; b.ball((0, DH + 1.6, .6), (2.25, 1.9), s.beam); b.twig(P_[:15], np.linspace(2.3, 1.7, 15), s.beam, ends=False); b.twig(P_[::-1][:15], np.linspace(2.5, 1.7, 15), s.beam, ends=False); b.slab(bx(-DW - .6, -1.6, DW + .6, .7, .5), -1, 3.2, s.beam, r=.5, step=.4)
        b.at(B @ rot(y=-OPEN), o + B @ A3((-DW, 0, 1.0))); part["door"] = len(b.mats); b.slab(arch(DW, DH) + (DW, 0), -.7, .9, s.planks, r=.5, step=.3, side=plain("#7A4B2B")); [b.slab(bx(.2, y - .9, 11.2, y + .9, .7), .6, 1.7, plain("#2E2A2A", .25), r=.4, step=.3) for y in (5.4, 14.6)]; b.turned((13.1, 10.2, 1.3), (0, 0, 1), [(0, .5), (.7, .6), (1.2, 1.15), (2., 1.1), (2.5, 0)], smooth("#C08A3E", None, .8))
        part["boots"] = len(b.mats); s.base = 1e9                 # the boots: one stands, the other leans on it
        for x, z, turn, lean in ((11.9, DZ + 6.0, -18, 0), (16.6, DZ + 6.7, 6, 15)):
            x += s.v["door"] + 3; y = float(s.lift(A3(x), A3(z + 2.4))) + .30; s.base = min(s.base, y); b.at(rot(z=lean) @ rot(y=turn) * 1.36, (x, y, z)); b.turned((0, .1, 0), (0, 1, 0), [(0, 0), (.1, 1.35), (1.2, 1.42), (3., 1.28), (5., 1.5), (5.5, 1.62), (5.7, 1.35), (5.3, 1.2)], s.leather); b.ball((0, .95, 1.7), (1.42, 2.3), s.leather, axis=(0, 0, 1)); b.ball((0, .02, 1.25), (1.58, .42), plain("#2B1B14")); b.turned((0, 5.3, 0), (0, 1, 0), [(0, 0), (.1, 1.25)], plain("#1C110C"))
        b.at(); s.base_ = b.picture(sun=unit((-.55, .62, .56)), raw=True, long=1.7)

    def paint(s, day):
        b, v, p, k, G = s.b, s.v, P["day" if day else "night"], K, s.v["ground"]; col, a, M, sh = s.base_; ID, door, T = b.ID, v["door"], b.R; h, w = a.shape; X = np.broadcast_to(((np.arange(w) + .5) / k - b.W / k / 2)[None].astype(F4), (h, w)); Y = (b.H / k / 2 - (np.arange(h) + .5) / k)[:, None].astype(F4); Z = np.where(ID > 0, b.Z, -200).astype(F4); f = 1 - (Y + b.H / k / 2 - PAD) / (s.H / 10)
        y, z = T[1, 1] * Y + T[2, 1] * Z, T[1, 2] * Y + T[2, 2] * Z; tone, shade = np.array(p["tone"], F4), np.array(p["shade"], F4); boots, leaf, wood = ID >= s.part["boots"], (ID >= s.part["door"]) & (ID < s.part["boots"]), (ID >= s.part["frame"]) & (ID < s.part["boots"]) & (ID != s.part["gold"])
        bark = (ID == 1)[..., None]; lum = col.mean(-1, keepdims=True); col = np.where(bark, col / (1 + np.clip(lum - 78, 0, None) / 150), col)      # dry bark: its light places stay dull
        n, lum = cloudy(h, w, .9 * k, 41, 2), col.mean(-1, keepdims=True); mud = np.maximum(ease((s.base + 2.6 + .7 * n - y) / .5) * .95, ease((n - 1.15) / .2) * ease((s.base + 6.4 - y) / 1.5) * .85) * boots; col = col + (lum * np.array([1.42, 1.02, .66], F4) * (1 + .12 * n[..., None]) - col) * mud[..., None]
        im = col * (shade * sh[..., None] + tone * (1 - sh[..., None])) * p["amb"]
        if day:                                                   # sun through leaves, from the upper left
            c = .9 * cloudy(h, w, 5 * k, 14, 2) + .7 * cloudy(h, w, 15 * k, 6, 2); spot = ease((blurred(c, 1.1 * k) - .10) / 1.0) * ease((f - G + .197) / .16) * np.exp(-((X - door + 11 - (f - G + .017) * s.H / 39) / v["sun"]) ** 2) * (1 - ease((f - G - .163) / .2)); im = im * (1 + .62 * spot[..., None] * np.array([1.05, 1., .86], F4))
        else:                                                     # a faint blue light from the upper left finds the door, its frame and the boots
            L = unit((-.62, .55, .56)).astype(F4); q = np.clip(M @ L, 0, 1) ** 1.2 * (1 - .5 * sh) * np.where(wood, 1., np.where(boots, .5, 0)); im = im + (col * .35 + col.mean(-1, keepdims=True) * .65) * np.array([.50, .74, 1.12], F4) * (q * .50)[..., None]
        # ---- the light that comes out through the gap: from a lamp far inside, past the edge of the door and the post
        t = math.radians(OPEN); e, j, S0 = s.o + s.B @ A3((-DW + 2 * DW * math.cos(t), 0, 1 + 2 * DW * math.sin(t))), s.o + s.B @ A3((DW, 0, .6)), s.o + s.B @ A3((5.6, 0, -13)); at = lambda q, z: S0[0] + (q[0] - S0[0]) * (z - S0[2]) / (q[2] - S0[2]); zz = np.maximum(z, DZ - 1); d = np.clip(z - DZ, 0, None); soft = .35 + .075 * d
        beam = ease((X - at(e, zz)) / soft * .5 + .5) * ease((at(j, zz) - X) / soft * .5 + .5) * (z > DZ + .4) * np.exp(-(d / 46) ** 1.25) * (.55 + .9 * np.exp(-d / 12)) * np.clip(M[..., 1] * .55 + .55, 0, 1) * (~leaf) * np.exp(-np.clip(y - s.floor - 4, 0, None) / 9); im = im + (col * .45 + col.mean(-1, keepdims=True) * np.array([.78, .62, .45], F4)) * GOLD * (beam * p["lamp"] * 2.1)[..., None]
        g = (e + j) / 2; dx, dy, dz = g[0] - X, np.clip(y, s.floor + 3, s.floor + DH * .72) - y, g[2] + .5 - z; d = np.sqrt(dx * dx + dy * dy + dz * dz) + .5; L = np.stack([dx / d, dy / d, dz / d], -1) @ T.T.astype(F4); near = np.clip((M * L).sum(-1) * .8 + .2, 0, 1) / (1 + (d / 4.2) ** 2.1); im = im + col * GOLD * (near * p["lamp"] * np.where(leaf, .55, np.where(boots, 2.6, 1.1)))[..., None]
        im = im + (boots * np.clip(-M[..., 0] * 1.15 - .18, 0, 1) ** 1.3 * (38 if day else 175))[..., None] * np.array([1.1, .72, .34], F4)      # their warm edge
        # ---- calm behind the clock and below the first row
        q = (1 - ease((f - .14) / .19))[..., None]; m = blurred(im.mean(-1), 5 * k)[..., None]; im = (im * (1 - .62 * q) + m * shade / shade.mean() * .62 * q) * (1 - .30 * q) + q * shade * p["own"]; low = ease((f - G - .053) / v["ramp"])[..., None]; im = im * (1 - p["low"] * low); im = im + (three(blurred, im, 9 * k) - im) * .80 * low
        sky = np.array([hx(c) for c in p["sky"]]); bg = np.stack([np.interp(f[:, 0], [0, .6 * G, G], sky[:, i]) for i in range(3)], -1)[:, None] * np.ones((1, w, 1), F4) * (1 + .10 * cloudy(h, w, 16 * k, 5, 2))[..., None]
        if s.W > s.H:                                             # far trees in the mist
            for x, r, dark in ((-101, 5.5, .42), (-86, 2.6, .26), (-76, 3.8, .34), (-68, 1.8, .2)): r = r * (1 + .5 * np.exp(-np.clip(G - .13 - f, 0, None) / .05)); bg *= (1 - dark * ease((r - np.abs(X - x - 1.4 * np.sin(Y / 23 + x))) / 1.8 + .5) * (1 - .45 * ease((f - G + .25) / .14)))[..., None]
        bg = bg * (1 - (.50 if day else .2) * q); a_ = blurred(a, .5 * k); aa = (a[..., None] * (1 - q) + blurred(a, 3.2 * k)[..., None] * q); im = (three(blurred, im * a[..., None], .5 * k) / np.maximum(a_, .02)[..., None] * (1 - a[..., None]) + im * a[..., None]) * aa + bg * (1 - aa); im = im + (np.exp(-((f - G + .022) / .045) ** 2) * ease((np.abs(X - v["cx"]) - v["r"] + 17) / 26))[..., None] * sky[2] * .16
        lit = ID == s.part["gold"]; im = np.where(lit[..., None], np.array([255, 206, 112], F4) * (1.05 - .22 * np.clip((y - s.floor) / DH, 0, 1))[..., None], im); lf = lit.astype(F4); im = im + ((blurred(lf, 1.1 * k) * 60 + blurred(lf, 3.6 * k) * 150) * (1 - lf) * (.35 if day else 1))[..., None] * GOLD
        im = np.where(im > 222, 222 + 33 * (1 - np.exp((222 - im) / 33)), im).clip(0); half = lambda u: u[:h // 2 * 2, :w // 2 * 2].reshape((h // 2, 2, w // 2, 2) + u.shape[2:]).mean((1, 3)); e_, x_, ww, hh = PAD * k // 2, (PAD + v["side"]) * k // 2, round(s.W / 20 * k), round(s.H / 20 * k); cut = lambda u: half(u)[e_:e_ + hh, x_:x_ + ww]; out = cut(im)
        if not day:
            yy, xx = np.mgrid[:hh, :ww].astype(F4)
            for x, y_, r in v["fire"]: d = np.hypot(xx - x * ww, yy - y_ * hh) / k * 20; out = out + (np.exp(-(d / (4.2 * r)) ** 2) * 205 + np.exp(-(d / (24 * r)) ** 1.3) * 44)[..., None] * np.array([.95, 1., .50], F4)
        size = lambda u: np.asarray(Image.fromarray(u.astype(np.float32)).resize((s.W, s.H), 1)); front = cut((ID >= s.part["frame"]).astype(F4)); near = cut(np.where(ID == 2, np.clip((z + 20) / 110, 0, .85), np.where(ID == 1, .22, 0)).astype(F4))
        out = out + np.random.default_rng(4).normal(0, 1.1, (hh, ww, 1)); return Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((s.W, s.H), 1), size(front), np.maximum(size(near), .5 * size(front))


def white(im, a, b):
    """How white stands on the rows from a to b."""
    v = np.asarray(im, float); v = v[round(a * len(v)):round(b * len(v))] / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); c = 1.05 / (v @ A3((.2126, .7152, .0722)) + .05); return "least %.2f, most %.2f, under 4.5: %.2f %%" % (c.min(), c.max(), (c < 4.5).mean() * 100)


def out(folder, names):
    for n in names:
        s = Scene(n); w, h = s.v["size"]; peak = s.v["peak"]; got = {i: s.paint(i == 1) for i in (1, 3)}; e = int((peak + .27) * h); fade = 1 - np.clip((np.arange(e) - (e - .05 * h)) / (.05 * h - 2), 0, 1)
        for i, (im, front, _) in got.items():
            y, x = np.nonzero(front > .2); print(n, i, "door and boots x %d..%d, y %.4f..%.4f | clock %s; names %s" % (x.min(), x.max(), y.min() / h, y.max() / h, white(im, .03, peak), white(im, s.v["names"], .96))); im.save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([np.asarray(im)[:e], np.uint8(np.clip(front[:e] * fade[:, None], 0, 1) * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2], 0, 1) * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)


if __name__ == "__main__": out(sys.argv[1], [q for q in sys.argv[2:] if q in VIEWS] or list(VIEWS))
