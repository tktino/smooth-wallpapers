"""A weather vane high above the evening clouds: a wild goose, beaten from copper that has gone green, every feather a sheet of its own. By day the low sun warms its belly; at night a thin moon lights it from the left.
The goose is made with tools/styles/copper.py, as the icons are; four dots of the finished picture are one unit. The clouds are banks of domes, one bank before the other. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image
from two import both, fine
import copper as Z
from copper import Table, bead, curve, disc, lin, moved, rivet, rod, sheet, step

F = np.float32; SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}; mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
# goose: where its pole stands, where its shoulder line is, how large it is; far: a second one, small and pale; banks: where each begins, how large its heaps are, how far they rise and fall, how soft it is; even: where names stand; low: wings swept back and the horizon higher, so that the whole bird is seen above two widgets
PLACES = {
    "tall": dict(goose=(149, 151.5, .83), low=True, far=None, moon=(33, 188, 9.5), stars=90, even=((348, 368), (414, 434)),
                 banks=[(253, 9, 7, 1.2), (263, 16, 6, 2.), (278, 30, 5, 7.), (326, 54, 6, 9.), (474, 84, 12, 15.)]),
    "wide": dict(goose=(372, 121.2, .73), low=False, far=(104, 178.5, .17), moon=(206, 140, 8.5), stars=150, even=((232, 251), (282, 301)),
                 banks=[(206, 10, 5, 1.2), (214, 16, 5, 2.), (227, 30, 4, 6.), (263, 54, 5, 9.), (322, 84, 8, 15.)]),
}
DAY = [("#C98E86", "#F6BE97"), ("#94799A", "#D79C98"), ("#5F6192", "#74709A"), ("#4E5A8C", "#6C719F"), ("#3F4C7C", "#5F6997")]
NIGHT = [("#3D4F7E", "#61749F"), ("#30426F", "#50639A"), ("#253660", "#40548A"), ("#1D2C53", "#374B80"), ("#172444", "#2E4071")]
SKY = {1: [(0, "#2C5F8E"), (.25, "#3E7099"), (.36, "#7193A6"), (.47, "#C2A99B"), (.565, "#F0B287"), (1, "#F0B287")], 3: [(0, "#0B1430"), (.25, "#17264E"), (.45, "#2A3E6C"), (.565, "#4B5F8C"), (1, "#4B5F8C")]}


def feather(x, y, deg, l, b):
    """A narrow sheet, rounded at its end, with a fold for the quill; its tip is rubbed bright."""
    q = [(0, -b * .32), (l * .35, -b * .52), (l * .78, -b * .50), (l * .95, -b * .30), (l, b * .05), (l * .93, b * .34), (l * .72, b * .52), (l * .35, b * .50), (0, b * .32)]; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); f = lambda p: [(x + u * c - v * s, y + u * s + v * c) for u, v in p]
    return sheet(curve(f(q), True, 6), "green", 0, 0, 3, seams=[(f([(2, 0), (l * .93, 0)]), 1.2)], bare=[(*f([(l * 1.10, b * .10)])[0], b * .66)], form="bead")


def wing(arm, first, last, long, short, n, wide):
    """Feathers along an arm: the outermost point up and back, the innermost lie along the body; then two shorter rows."""
    a = curve(arm, n=20); L = len(a) - 1; out = []
    for k, (n_, ln, u0) in enumerate(((n, 1., 0), (n - 3, .60, .03), (n - 5, .34, .06))):
        for i in range(n_ - 1, -1, -1) if k == 0 else range(n_): u = u0 + (1 - u0 * 2) * i / (n_ - 1); v = 1 - u; x, y = a[int(round(u * L))]; out.append(feather(x, y, last + (first - last) * u ** 1.25, ln * (short + (long - short) * u ** .8), wide * (1 - .10 * k)))
    return out


def goose(low):
    """Far wing, tail, body with its neck, bill, near wing; seams and small rivets where neck and wing meet the body. low: the wings sweep back over the tail."""
    near = wing("110,68 110,46 101,25 87,8", 236, 163, 53, 41, 12, 9.6); far = wing("117,62 119,44 114,29 104,16", 250, 186, 38, 30, 10, 8.)
    lead = sheet(curve("90,4 107,23 116,46 117.5,62 116,74 112,81.5 107.5,74 104,60 102.5,46 96,27 83,7", True), "green", 3.8, 0, 6, shine=.52); lead2 = sheet(curve("123,60 125,43 120,27 107,13 102,16 111,31 115,45 113,60", True), "green", 3.8, 0, 5, shine=.52)
    nails = ((111.5, 71), (110.5, 58), (108, 44), (102.5, 30), (94.5, 17))
    if low:
        near = wing("111,68 108,52 95,38 66,25", 207, 166, 54, 40, 13, 9.4); far = wing("118,62 116,46 107,33 91,23", 214, 186, 38, 30, 10, 8.); nails = ((111.8, 70), (109, 57), (101, 45.5), (88.5, 36), (74, 28.5))
        lead = sheet(curve("61,20.5 74,21.5 94,29 110,42.5 117.5,57 118,70 113,81.5 107.5,73 104,61.5 96,51 82,40 62,30.5 57,25", True), "green", 3.8, 0, 6, shine=.52); lead2 = sheet(curve("88,17 104,22.5 118,36 125,51 125,61 114,61 111,47 101,35 86,25", True), "green", 3.8, 0, 5, shine=.52)
    body = curve("187,57 183.5,52 176,49.6 168.5,51.6 160,55.8 148,58.6 136,58 122,54.5 104,53.5 80,56.5 56,62.5 40,67 33,71.5 33.5,77.5 40,82 54,88 72,94 94,98.5 112,97 126,89.5 138,78 150,70 162,65 172,64.4 181,64.4 187,62.8", True); tail = [feather(44, 72.5 + i * 1.3, 188 - i * 7, 35, 8.5) for i in (4, 0, 3, 1, 2)]
    neck = curve("133.5,58 130,66 131.5,75 136,79.8", n=8); root = curve("96,74 100,82 109,86 119,82 124,73", n=8); worn = [(29, 73, 4), (75, 59.4, 4), (66, 62.2, 2.6), (127, 57.2, 3.2), (53, 65.2, 2), (149, 59.4, 2.2)]
    return [*far, lead2, *tail, sheet(body, "green", 4.2, 0, 12, form="long", shine=.62, deep=.8, seams=[(neck, 1.3), (root, 1.3)], bare=worn, inlay=[("copper", curve("172.6,53.6 175.6,53.4 176.6,57 175.6,61 173.6,64.6 168.6,64.8 170.4,60", True))]),
            sheet(curve("185,53 188.6,54.8 192.6,58.2 195,61 194.4,63.2 190,64.3 185,64.4 183.4,59", True), "brass", 0, 0, 5, form="long", seams=[([(185.5, 60.6), (189.5, 61.2), (193.4, 62.2)], .55)]), bead(180.6, 56.4, 1.6, "burnt"),
            *[rivet(x + 2.6, y, .95) for x, y in neck[2:-5:4]], *[rivet(x, y + 2.6, .95) for x, y in root[2:-1:4]], *near, lead, *[rivet(x, y, 1.3) for x, y in nails]]


def stand(): return [rod([(106, 96), (106, 165)], 3.7, "green"), *[rod([(106, 106.5), (106 + q * 33, 106.5)], 2.4, "green") for q in (-1, 1)], *[bead(106 + q * 34, 106.5, 3.9, "copper") for q in (-1, 1)], bead(106, 106.5, 4.6, "copper")]


def edges(t, S, dx, dy, z):
    """Where light from one side catches the edge of every sheet, nearer sheets before farther ones."""
    out = np.zeros_like(t.x)
    for s in S:
        a = t.line(s["q"], s["w"]) if s["w"] else t.shape(s["q"]); f = 3.2 if s["form"] == "long" and s["m"] == "green" else 1.; e = np.clip(a - np.roll(t.blur(a, z * f * t.k), (round(dy * f * t.k), round(dx * f * t.k)), (0, 1)), 0, 1) * a; out = out * (1 - a) + e * (1.9 if f > 1 else 0 if s["m"] == "burnt" else 1)
    return out


def vane(k, z, night, low):
    """The goose on its pole on a sheet of its own, with the light of the hour on it. Its own unit (0, 0) lies at (2, 40 z + 2)."""
    t = Table(200 * z + 4, 205 * z + 4, k); S = moved(stand() + goose(low), lambda q: [(x * z + 2, (y + 40) * z + 2) for x, y in q], z)
    for i, s in enumerate(S): Z.lay(t, s, i)
    a = np.clip(t.A, 0, 1); c = t.C; r = z * k; roll = lambda b, dy, dx: np.clip(a - np.roll(t.blur(a, b * r), (round(dy * r), round(dx * r)), (0, 1)), 0, 1) * a
    if night: l = (c @ np.array([.21, .72, .07], F))[..., None]; e = np.clip(roll(.75, -.2, 1.4) * 1.2 + .95 * edges(t, S, 1.4 * z, .75 * z, .65 * z), 0, 1); return (c * .7 + l * .3) * np.array([.21, .29, .46], F) + (c * .9 + .16 * a[..., None]) * np.array([.68, .84, 1.], F) * (e * .95)[..., None], a
    e = roll(1.9, -3.2, -.3) * 1.5 + .75 * edges(t, S, -.2 * z, -1.4 * z, .85 * z); return c * np.array([1.05, .99, .93], F) + (c * .65 + .15 * a[..., None]) * np.array([1., .47, .22], F) * e[..., None], a


def put(pic, c, a, X, Y, haze=0., air=None):
    """What was made on a sheet of its own, brought to its place."""
    h, w = a.shape; H, W = pic.shape[:2]; s = np.s_[max(Y, 0):min(Y + h, H), max(X, 0):min(X + w, W)]; q = np.s_[s[0].start - Y:s[0].stop - Y, s[1].start - X:s[1].stop - X]; C, A = c[q], a[q]
    if haze: C = C * (1 - haze) + air[s] * A[..., None] * haze
    pic = pic.copy(); pic[s] = pic[s] * (1 - A[..., None]) + C; m = np.zeros((H, W), F); m[s] = A; return pic, m


def calm(v, z):
    """Blur, z dots wide, that does not reach round the edges of the picture."""
    q = int(min(4 * z + 8, 360)); v = np.pad(v, q, "edge"); f = np.exp(-2 * np.pi ** 2 * z ** 2 * (np.fft.fftfreq(v.shape[0])[:, None] ** 2 + np.fft.rfftfreq(v.shape[1])[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(v) * f, v.shape)[q:-q, q:-q].astype(F)


def bank(t, g, no, y0, r, rise, blur, side):
    """One bank of heaped cloud: domes on domes, and how much light falls on every spot. It sinks into mist at its foot."""
    k, n = t.k, t.n; wx = t.x + r * (.07 * n["soft"] + .035 * n["mid"]); wy = t.y + r * (.07 * np.roll(n["soft"], 300, 1) + .035 * np.roll(n["mid"], 200, 1)); hgt = np.zeros_like(t.x); ph = g.uniform(0, 6.3, 3); crest = lambda x: y0 - rise * (.55 * math.sin(x / (r * 3.1) + ph[0]) + .45 * math.sin(x / (r * 1.7) + ph[1])); D = []
    for x in np.arange(-r, t.w + r, r * (.62 if no < 2 else .40)):
        q = r * g.uniform(.75, 1.25); x += g.uniform(-.2, .2) * r; y = crest(x) + r * .9; D.append((x, y, q)); D += [(x + q * .82 * math.cos(a), y + q * .82 * math.sin(a), q * g.uniform(.28, .50)) for a in g.uniform(-math.pi * .95, -.05 * math.pi, 6)]; D += [(x + g.uniform(-1, 1) * r, y + r * g.uniform(.5, 1.6), q * g.uniform(.5, .9)) for _ in range(2)]
    for x, y, q in D:
        b = np.s_[max(int((y - 1.4 * q) * k), 0):max(int((y + 1.4 * q) * k), 0), max(int((x - 1.4 * q) * k), 0):max(int((x + 1.4 * q) * k), 0)]
        if hgt[b].size: d = 1 - ((wx[b] - x) ** 2 + (wy[b] - y) ** 2) / q ** 2; hgt[b] = np.maximum(hgt[b], np.sqrt(np.clip(d, 0, 1)) * q + np.where(d > 0, (y - y0) * .18 + r * .3, 0))
    on = np.maximum((hgt > 0).astype(F), step(y0 + r * 1.2, y0 + r * 1.9, t.y)); on = step(.30, .62, calm(on, r * .13 * k)) if no > 1 else on; hgt = np.maximum(calm(hgt, r * (.10 if no > 1 else .01) * k), calm(hgt, r * .22 * k)); m = np.clip(calm(on, .38 * min(blur, 3 if no < 2 else 6.5) * k), 0, 1); m[t.y > .97 * t.h] = 1
    z = .62 * calm(hgt, 1.7 * blur * k) + .38 * calm(hgt, .75 * blur * k); gy, gx = np.gradient(z); l = np.clip(.50 - .40 * gx * k * side + .55 * gy * k, 0, 1); l = np.clip(calm(l, .5 * blur * k), 0, 1); l = l * l * (3 - 2 * l); foot = np.clip((t.y - y0) / (r * 2.6 + 6), 0, 1); l = l * (1 - .55 * foot) + .22 * foot
    low = np.zeros_like(m); q = round(r * .20 * k); low[q:] = m[:-q]; return m, np.clip(l + (.55 if no < 3 else .75) * np.clip(m - calm(low, r * .10 * k), 0, 1), 0, 1.2)


def paint(name, i, scale):
    o = PLACES[name]; W, H = SIZE[name]; k = 4 * scale; night = i == 3; t = Table(W / 4, H / 4, k); n = t.n; x, y = t.x, t.y; near = np.zeros_like(t.A); v = np.clip(y / t.h, 0, 1)
    if o["low"]: v = np.where(v < .255, v, .255 + (v - .255) * 1.66)
    pic = np.stack([np.interp(v, [p for p, _ in SKY[i]], [lin(c)[j] for _, c in SKY[i]]) for j in range(3)], -1).astype(F) * (1 + .012 * n["soft"])[..., None]
    if night:
        g = np.random.default_rng(4); mx, my, r = o["moon"]
        for _ in range(o["stars"]):
            sx, sy, much = g.uniform(3, t.w - 3), g.uniform(4, .52 * t.h), g.uniform(.2, .8)
            if math.hypot(sx - mx, sy - my) < 2 * r: continue
            if sy < .28 * t.h and .08 * t.w < sx < .92 * t.w: much *= .14
            q = np.s_[max(int((sy - 2) * k), 0):int((sy + 2) * k), max(int((sx - 2) * k), 0):int((sx + 2) * k)]; pic[q] += np.array([1, .96, .86], F) * (much * np.exp(-((x[q] - sx) ** 2 + (y[q] - sy) ** 2) / .15))[..., None]
        # a thin moon, and the faint rest of it
        e, e2 = np.hypot(x - mx, y - my), np.hypot(x - mx - .22 * r, y - my + .17 * r); full = step(r + .15, r - .15, e); lit = full * step(r * 1.01 - .35, r * 1.01 + .35, e2)
        pic += np.array([.55, .62, .80], F) * (.13 * np.exp(-(e / (3.1 * r)) ** 2) + .035 * np.exp(-(e / (8.6 * r)) ** 2))[..., None]; pic += np.array([.016, .020, .028], F) * (full * (1 + .10 * n["mid"]))[..., None]; pic = mix(pic, np.array([1., .93, .76], F) * np.ones_like(pic), lit)
    g = np.random.default_rng(21); gx, gy, z = o["goose"]; front = np.zeros_like(t.A)
    for no, (b, (dark, lit)) in enumerate(zip(o["banks"], NIGHT if night else DAY)):
        if no == 1:
            c, a = vane(k, z, night, o["low"]); air = pic
            if o["far"]: fx, fy, fz = o["far"]; q = fz / z; small = lambda u: np.stack([np.asarray(Image.fromarray(u[..., j]).resize((round(u.shape[1] * q), round(u.shape[0] * q)), Image.LANCZOS)) for j in range(u.shape[2])], -1); pic, _ = put(pic, small(c.astype(F)), np.clip(small(a[..., None])[..., 0], 0, 1), round((fx - 106 * fz) * k), round((fy - 40 * fz) * k), .45, air)
            pic, front = put(pic, c, a, round((gx - 106 * z - 2) * k), round((gy - 40 * z - 2) * k)); near = near * (1 - front) + .30 * front
        m, l = bank(t, g, no, *b, 1. if night else -1.); c = (lin(dark) * (1 - l[..., None]) + lin(lit) * l[..., None]) * (1 + .02 * n["soft"])[..., None]; pic = mix(pic, c.astype(F), m); near = near * (1 - m) + (.12, .30, .42, .58, .74)[no] * m
        if no: front = front * (1 - m)
    # names stand on even ground
    for y0, y1 in o["even"]:
        up = 17 if o["low"] else 8
        r = round((y0 - 3) * k); low = pic.copy(); low[:r] = pic[r]; wide = np.stack([calm(low[..., j], 13 * k) for j in range(3)], -1); pic = mix(pic, wide * (1 if night else .93), .85 * step(y0 - up, y0 + 1, y) * step(y1 + up + 1, y1, y))
    return fine(np.clip(pic, 0, 1).astype(F), .005), front, np.clip(near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Into the Wind", "about": "A weather vane high above the evening clouds: a wild goose of green copper. At night a thin moon lights its wings.", "added": "2026-12-29", "tags": ["goose", "bird", "weather vane", "copper", "clouds", "sunset", "moon", "calm", "day and night"]}, paint, {"tall": .2325, "wide": .245}, over=1.5, jobs=1, quality=92)
