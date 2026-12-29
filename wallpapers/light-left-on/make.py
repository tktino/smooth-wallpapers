"""A wide field under a big quiet sky, laid down in thick oil color with a knife, and at its edge one small house with a red roof. By day the sun stands low; at night one window is lit and its light lies on the furrows. The strokes come from tools/styles/spatula.py, as in the icons called Palette Knife.
Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
from spatula import *
from two import both, fine
from render import SCENE

SOFT = .40                                               # how much of the darkening toward us is in the strokes; the rest is smooth
U = 7.                                                   # pixels for one unit
# horizon; the foot of the house and its size; the sun; stars; where the picture stands on the scale of the colors (sky, land); from where on names lie over the field
PLACE = {"tall": dict(hz=113., house=(100., 117.), z=1.02, sun=(36., 97.), stars=((17, 87, 3.3), (57, 95, 2.6), (145, 90, 2.8)), sky=([0, 113], [0, 113]), land=([113, 335], [113, 335]), names=180.),
         "wide": dict(hz=86., house=(196., 90.5), z=1.22, sun=(74., 68.), stars=((52, 40, 3.), (100, 62, 2.7), (276, 46, 2.7)), sky=([0, 53, 86], [0, 82, 113]), land=([86, 108, 124, 200], [113, 152, 219, 335]), names=104.)}
SKY = {1: [(0, "#1D4270"), (45, "#265280"), (70, "#28567F"), (84, "#2B5A83"), (91, "#6F9AAE"), (97, "#BFCABB"), (104, "#EBD4A0"), (109, "#F6CF86"), (113, "#F0B865")],
       3: [(0, "#0A1430"), (45, "#121F42"), (70, "#182850"), (88, "#24406E"), (106, "#3A5A86"), (113, "#48699A")]}
LAND = {1: [(111, "#F6D27A"), (126, "#EFB94A"), (152, "#DB982F"), (184, "#B06F2A"), (218, "#7F4F2B"), (256, "#613E2D"), (340, "#432D2E")],
        3: [(111, "#3C4C88"), (131, "#33407A"), (172, "#272E60"), (218, "#1C2148"), (340, "#0F1230")]}
WARM = {1: [(111, "#E8A046"), (140, "#C9662C"), (184, "#8E4628"), (218, "#6B3A28"), (340, "#35222A")],              # what is half mixed into the furrows
        3: [(111, "#5A4C8E"), (140, "#4A3C7C"), (184, "#362C60"), (218, "#282248"), (340, "#17142E")]}


def hue(ramp, y): q = np.array([rgb(c) ** 2.2 for _, c in ramp]); v = np.array([np.interp(y, [a for a, _ in ramp], q[:, i]) for i in range(3)]) ** (1 / 2.2); return "#%02X%02X%02X" % tuple(int(round(255 * k)) for k in np.clip(v, 0, 1))


def paint(name, light, over):
    P = PLACE[name]; day = light == 1; W, H = SCENE[name]; k = U * over; w, h, hz = W / U, H / U, P["hz"]; s = Oil(w=w + 24, h=h + 24, k=k, o=12); s.gloss = .55 if day else .30; r = np.random.default_rng(7); up = lambda y: float(np.interp(y, *P["sky"])); down = lambda y: float(np.interp(y, *P["land"])); mid = w / 2
    flat = dict(bare=0, load=.12, wear=0, nicks=0, torn=0, fine=2, rim=.2); s.knife(box(-11.5, -11.5, w + 11.5, hz + 8), hue(SKY[light], 48), hue(SKY[light], 66), **flat); s.knife(box(-11.5, hz - 1, w + 11.5, h + 11.5), hue(LAND[light], 160), hue(WARM[light], 160), ang=84, **{**flat, "mix": .2})       # a thin first coat
    # the sky from the horizon up; where the clock stands the paint lies thin
    y = hz - 6
    while y > -8:
        e = up(y); wide = np.interp(e, [0, 66, 107], [30, 23, 11]) * min(1, (hz - y + 20) / (113 - e + 20) * 1.15); n = max(2, round(w / (95 if e < 72 else 52))); cut = np.linspace(0, w, n + 1)[1:-1] + r.uniform(-.2, .2, n - 1) * w / n; q = [-16, *cut, w + 16]; thin = np.interp(e, [74, 92], [.26, .55])
        for i in r.permutation(n):
            x0, x1, yy = q[i] - 22, q[i + 1] + 22, y + r.uniform(-2, 2); jump = np.interp(e, [60, 80, 92], [9, 3, 7]); a, b = hue(SKY[light], up(yy) - jump), hue(SKY[light], up(yy) + jump); f = 1 if r.random() < .5 else -1; tilt = r.uniform(-4, 2); l = [(x0, yy - tilt), ((x0 + x1) / 2, yy + 2 * r.uniform(-4, 1)), (x1, yy + tilt)][::f]
            z = wide * r.uniform(.9, 1.1); s.pull(f"M{l[0][0]} {l[0][1]}Q{l[1][0]} {l[1][1]} {l[2][0]} {l[2][1]}", (z * .86, z * 1.08, z, z * .9), a, b, mix=.48, lean=.25 * f, fine=1.25, load=thin, bare=.3, wear=z * .30, nicks=0, torn=1.6, dry=(float(x0 > -30), float(x1 < w + 30))[::f], streak=2.1, rim=.62)
        y -= wide * .62
    if day:                                               # its light on the clouds beside it, and the sun: one thick turn of the knife
        x, y = P["sun"]; soft = dict(mix=.5, bare=.35, fine=1.2, nicks=0, streak=2, rim=.8, wear=1.6, dry=(.25, 1.))
        for x0, x1, yy, z, a in ((x + 7, x + 46, y + 5, 5.5, "#FFE7A6"), (x - 7, x - 34, y + 3, 5., "#FFE3A0"), (x + 5, x + 34, y - 5.5, 4., "#FBE6BC"), (x - 5, x - 27, y - 6.5, 3.6, "#F6E2BE")): s.pull([(x0, yy), ((x0 + x1) / 2, yy - .8), (x1, yy + .4)], (z, z * 1.1, z * .5), a, hue(SKY[1], up(yy) + 3), load=.75, **soft)
        if name == "tall": s.knife(disc(x, y, 8.2), "#FFF3C2", "#FFCF62", round_=(x + 1.2, y + 1.4), mix=.36, lean=.8, bare=0, load=1.5, wear=1.4, fine=.7, streak=2.4, nicks=0); s.dab(x - 1.9, y - 2.1, -42, 8.6, 5.6, "#FFFAE2", "#FFEDB0", mix=.35, load=.9, fine=.7)
        else:                                             # the same sun, and a cloud across its foot
            s.knife(disc(x, y, 8.2), "#FFD95C", "#F6A21C", ang=62, mix=.40, lean=0, bare=0, load=1.3, wear=1.4, fine=.8, streak=1.6, rim=.7, nicks=0); s.dab(x - 1.9, y - 2.3, -42, 8.6, 5.6, "#FFF0A8", "#FFDC70", mix=.35, load=.9, fine=.7)
            s.pull([(x - 21, y + 7.6), (x - 2, y + 6.2), (x + 24, y + 7.4)], (3, 5.6, 2.6), "#FFE7A6", "#F3C97C", load=.8, **{**soft, "dry": (.8, .9), "bare": .15})
    else:
        for i, (x, y, z) in enumerate(P["stars"]): s.dab(x, y, -35 + 50 * i, z * 1.25, z, "#FFF4CF", "#F6D88C", load=1.5, mix=.3)
    # hills, far off
    c = (("#7E9FAE", "#A9B9AE"), ("#6E94AA", "#93ABAD")) if day else (("#1E3054", "#283C62"), ("#1A2B4E", "#243759"))
    s.pull(f"M-14 {hz - 2}C{w * .13} {hz - 7} {w * .32} {hz - 3} {w * .54} {hz - 3}", (13, 12, 9), *c[0], mix=.45, bare=.1, fine=1.4, load=.5, nicks=0); s.pull(f"M{w + 14} {hz - 4}C{w * .9} {hz - 8} {w * .71} {hz - 4} {w * .45} {hz - 1}", (15, 13, 8), *c[1], mix=.45, bare=.1, fine=1.4, load=.5, nicks=0)
    # the field: furrows that run to the house. Far off thin and short, near us broad and long; all bend a little to the left
    X, Y = P["house"]; Z = P["z"]; vx, vy = X + 12 * Z, hz - 5.; s.pull([(-14, hz + 2.5), (w + 14, hz + 2.5)], 9, hue(LAND[light], 111), hue(LAND[light], 122), mix=.45, bare=0, load=.4, nicks=0, streak=2, fine=1.2)
    bend = lambda x, y: x - .0011 * max(0, y - hz) ** 2; far = math.hypot(max(vx, w - vx) + 30, h - vy + 20); rows, a = [], 2.2
    while a < 178: g = math.radians(a); d = 1.9 + 7.4 * math.sin(g) ** 1.2; rows.append((a + d / 2, d)); a += d
    todo = []
    for j, (a, d) in enumerate(rows):
        g = math.radians(a); q = max(6.5 / math.sin(g) * .9, 7.); q *= r.uniform(.6, 1.5)
        while q < far: e = q * r.uniform(1.35, 1.95) + 9; todo.append((q * math.sin(g), j, a + r.uniform(-.8, .8), d, q, e)); q = e * .90
    for _, j, a, d, q0, q1 in sorted(todo):
        g = math.radians(a); p = [(bend(vx + q * math.cos(g), vy + q * math.sin(g)), vy + q * math.sin(g)) for q in np.linspace(q0, q1, 7)]
        if not any(-20 < x < w + 20 and hz - 2 < y < h + 14 for x, y in p): continue
        y = min(p[3][1], h); e = 113 + (down(y) - 113) * SOFT; wd = [max(1.5, 1.42 * math.radians(d) * q) for q in (q0, (q0 + q1) / 2, q1)]; load = np.interp(y, [hz, hz + 26, P["names"] - 12, P["names"] + 10], [.42, .85, .60, .20]); lit = (-9, 10)[j % 2]
        s.pull(p, (wd[0] * .95, wd[1] * 1.04, wd[2] * .96), hue(LAND[light], e + lit), hue(WARM[light], e + lit), mix=r.uniform(.12, .5), lean=.55 * (1 if a < 90 else -1), fine=float(np.clip(wd[1] / 15, .6, 1.7)), load=load, bare=.12, wear=wd[1] * .28, nicks=0, torn=1.5, dry=(.95, .9), streak=1.9, rim=.7)
    # its shadow, short, to the right; then the house, stroke by stroke
    at = lambda *q: [(X + x * Z, Y + y * Z) for x, y in q]; n = dict(nicks=0, bare=.05, shaky=.55, torn=.8, wear=.9, fine=.7)
    s.pull(at((28, .2), (50, 2.6)), (6.5 * Z, 2.5 * Z), "#8A4A34" if day else "#151A3C", "#6A4050" if day else "#1B2148", mix=.4, load=.5, dry=(0, .9), nicks=0, bare=.1, wear=1.5)
    R = ("#F2693C", "#D23A2C", "#A92A30", "#7E2438") if day else ("#8E3A46", "#742E40", "#5A2439", "#3C1A34"); K = ("#FFF6DE", "#F6DDB0", "#E6C393", "#A294B4", "#8C82AA") if day else ("#6675A2", "#53618E", "#465280", "#2F3A66", "#28315A")
    for x, a, b, z in ((3.6, 0, 1, 9), (11, 1, 0, 9), (19, 1, 2, 9.5)): s.pull(at((x, -13), (x + .3, .6)), z * Z, K[a], K[b], mix=.42, load=.75, **n)
    s.pull(at((26.8, -20), (27, .9)), 9 * Z, K[3], K[4], mix=.45, load=.75, **n); s.pull(at((21.6, -28), (21.8, -20)), 4.8 * Z, R[2], R[3], load=.8, **n)
    s.knife(at((22, -10.5), (24.6, -23.5), (27, -23.2), (34.6, -10)), R[3], R[2], ang=58, mix=.4, load=.8, **n)
    for x, a, b, z in ((21, 2, 1, 7.6), (14.6, 1, 2, 8.2), (7.6, 0, 1, 8.2), (1.2, 0, 1, 7.4)): t = (x - 11) / 12; s.pull(at((x * .72 + 6.6, -24), (x + t * 1.5 + .6, -10.2)), (z * .82 * Z, z * Z), R[a], R[b], mix=.42, lean=-.4, load=.72, **n)
    s.pull(at((9.4, -9), (9.7, -2.8)), 5.4 * Z, "#3F6484" if day else "#FFD25E", "#5D829C" if day else "#FFEFB0", mix=.4, load=.55, wear=.7, torn=.3, bare=0, nicks=0, shaky=.4)
    if day: s.pull(at((.1, -10.6), (.3, -.4)), 1.5 * Z, "#FFFDF2", "#FFE9B0", load=.9, bare=0, wear=.6, nicks=0); s.pull(at((3.6, -23), (-1.9, -11.6)), 1.7 * Z, "#FFB877", "#FF8F55", load=.9, bare=0, wear=.6, nicks=0)
    for x0, x1, y, z in ((-9, 13, 1.9, 3.4), (37, 14, 2.2, 3.)): s.pull(at((x0, y + .8), (x1, y)), (z * .5 * Z, z * Z, z * .6 * Z), hue(LAND[light], 116), hue(WARM[light], 118), mix=.35, load=.6, wear=1.2, dry=(.8, .5), streak=2, rim=.8, nicks=0, bare=.2)
    C, _, _ = s.finish(); o = int(12 * k); hh, ww = round(H * over), round(W * over); L = C[o:o + hh, o:o + ww] ** 2.2; yy, xx = np.mgrid[0:hh, 0:ww].astype(F) / k
    e = np.interp(yy[:, 0], *P["land"]); tone = lambda v: np.stack([np.interp(v, [a for a, _ in LAND[light]], [(rgb(c) ** 2.2)[i] for _, c in LAND[light]]) for i in range(3)], -1); far_ = step(Y + 3, Y + 12, yy[:, 0])[:, None]; L = L * (1 + far_ * (tone(e) / tone(113 + (e - 113) * SOFT) - 1))[:, None]
    if day: x, y = P["sun"]; g = np.exp(-np.hypot((xx - x) / 46, (yy - y) / 14)); L = L * (1 + .20 * g)[..., None] + g[..., None] * np.array([.15, .08, .02], F)
    else:
        x, y = X + 9.6 * Z, Y - 6 * Z; dx, dy = xx - x, yy - y; g = .50 * np.exp(-np.hypot(dx, dy) / 3.2) + .09 * np.exp(-np.hypot(dx, dy) / 15); z = np.clip(yy - Y, 0, 99); path_ = dx + .62 * z + .004 * z * z; spill = np.exp(-(path_ / (5 + .62 * z)) ** 2) * step(0, 5, yy - Y) * np.exp(-z / 24); tone = L.mean(-1, keepdims=True)
        L = L + (spill * 1.)[..., None] * (tone * 9 + .02) * np.array([1.25, .60, .16], F) + g[..., None] * np.array([1., .55, .16], F) * .8
        for x, y, z in P["stars"]: L += (.10 * np.exp(-np.hypot(xx - x, yy - y) / (z * 1.6)))[..., None] * np.array([.8, .85, 1.], F)
    im = Image.new("L", (ww, hh), 0); ImageDraw.Draw(im).polygon([(a * k, b * k) for a, b in at((-1, 1), (-3, -11), (4, -24), (27, -24), (34, -11), (31, 1))], fill=255); body = np.asarray(im.filter(ImageFilter.GaussianBlur(k)), F) / 255
    return fine(L, .005), np.zeros((hh, ww), F), np.clip(.10 + .55 * np.clip((yy - hz) / (h - hz), 0, 1) + .25 * body, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Light Left On", "about": "A wide field and one small house. The sun goes down, and somebody has left a light on.", "added": "2026-12-29", "tags": ["field", "house", "oil paint", "sky", "furrows", "yellow", "blue", "red", "calm", "day and night"]}, paint, {"tall": .232, "wide": .235}, over=1, jobs=2, quality=92)
