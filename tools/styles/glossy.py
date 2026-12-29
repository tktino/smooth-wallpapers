"""Pocket Gloss: rounded squares, each filled to its edge by one picture, as on a small glass phone of its first year. Three kinds: a thing seen close (paper, wood, leather, metal, all without gloss),
one clear color with a white sign under a bright upper half that ends in a soft bow, and a small scene. Light from above, soft shadows, a bright upper edge.
Units: the square is 0..1, y down. Everything is drawn three times as large as it is saved, from distances to outlines.
  python3 tools/styles/try.py glossy <picture.png>"""
import pathlib
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from dress import FONTS

N = 1296
Y, X = (np.mgrid[0:N, 0:N] + .5) / N
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
aa = lambda d: np.clip(.5 - d * N / 1.5, 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def circ(x, y, r): return np.hypot(X - x, Y - y) - r


def box(x, y, w, h, r=0., a=0.):
    c, s = np.cos(a), np.sin(a); u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c; qx, qy = np.abs(u) - w + r, np.abs(v) - h + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def seg(x0, y0, x1, y1, r): dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(X - x0 - t * dx, Y - y0 - t * dy) - r


def poly(*p):
    d = np.full((N, N), 1e9); s = np.ones((N, N))
    for i in range(len(p)):
        (ax, ay), (bx, by) = p[i], p[i - 1]; ex, ey, wx, wy = bx - ax, by - ay, X - ax, Y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c = np.stack([Y >= ay, Y < by, ex * wy > ey * wx]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d)


def ramp(t, *c):
    c = np.array([rgb(h) for h in c]); t = np.clip(t, 0, 1) * (len(c) - 1); k = np.minimum(t.astype(int), len(c) - 2); f = (t - k)[..., None]; return c[k] * (1 - f) + c[k + 1] * f


def blur(a, r):
    k = int(.12 * N); p = np.pad(np.float32(a), k, mode="edge"); n = p.shape[0]; fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; return np.fft.irfft2(np.fft.rfft2(p) * np.exp(-2 * np.pi ** 2 * (r * N) ** 2 * (fx ** 2 + fy ** 2)), (n, n))[k:-k, k:-k]


def noise(seed, sx, sy): r = np.random.default_rng(seed).normal(0, 1, (N, N)).astype(np.float32); from_ = np.fft.rfft2(r); fy, fx = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]; g = np.fft.irfft2(from_ * np.exp(-2 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2)), (N, N)); return g / g.std()


class Sq:
    def __init__(s, c): s.c = np.zeros((N, N, 3)) + (rgb(c) if isinstance(c, str) else c)
    def lay(s, m, c, o=1.): m = (np.clip(m, 0, 1) * o)[..., None]; s.c = s.c * (1 - m) + (rgb(c) if isinstance(c, str) else c) * m; return s
    def mul(s, f): s.c = s.c * (f[..., None] if np.ndim(f) == 2 else f); return s
    def shadow(s, d, dy=.012, r=.014, o=.5): a = blur(aa(d), r); k = int(dy * N); a = a[np.clip(np.arange(N) - k, 0, N - 1)]; return s.lay(a, "#000000", o)
    def gloss(s, o=.42, low=.47, bow=.10): d = Y - (low + bow * (1 - ((X - .5) / .5) ** 2) - bow * .5); return s.lay(aa(d) * (1 - .55 * np.clip(Y / low, 0, 1)), "#FFFFFF", o)
    def done(s, edge=.30):
        d = box(.5, .5, .5, .5, 1 / 6); s.lay(np.exp(-np.maximum(-d, 0) / .006) * sm(.55, 0, Y), "#FFFFFF", edge + .15); s.lay(np.exp(-np.maximum(-d, 0) / .010) * sm(.4, 1, Y), "#000000", .38)
        a = np.dstack([np.clip(s.c, 0, 1), aa(d)]); a[..., :3] *= a[..., 3:]; a = a.reshape(432, 3, 432, 3, 4).mean((1, 3)); a[..., :3] /= np.maximum(a[..., 3:], 1e-6); return Image.fromarray(np.uint8(a * 255 + .5))


def phone():
    s = Sq(ramp(Y, "#3B4046", "#17191C")); s.mul(1 + .03 * noise(1, 1, 1)); d = circ(.5, .5, .445); s.shadow(d, .02, .02, .8)
    t = np.arctan2(Y - .5, X - .5); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#8D949B", "#F7F8F9")); s.lay(aa(circ(.5, .5, .432)), ramp(Y, "#F4EFE2", "#D3CBB8"))
    for k in range(10):
        a = np.radians(-58 - 29.5 * k); x, y = .5 + .305 * np.cos(a), .5 + .305 * np.sin(a); h = circ(x, y, .068); s.lay(aa(h - .008), ramp((Y - y) / .16 + .5, "#9A917C", "#FFFDF4")); s.lay(aa(h), ramp((Y - y) / .14 + .5, "#0D0E10", "#3A3E44")); s.lay(aa(circ(x, y + .004, .017)), "#E9E3D2", .95)
    s.lay(aa(seg(.80, .665, .905, .735, .017)), "#000000", .35); s.lay(aa(seg(.80, .655, .905, .725, .016)), ramp(Y * 4 % 1, "#FFFFFF", "#9BA2A9"))
    c = circ(.5, .5, .165); s.shadow(c, .010, .012, .5); s.lay(aa(c), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#949BA2", "#FFFFFF")); s.lay(aa(circ(.5, .5, .145)), ramp((Y - .355) / .29, "#E2574A", "#A3160F")); s.lay(aa(np.maximum(circ(.5, .5, .138), Y - .5 + .25 * (X - .5) ** 2 * 4)), "#FFFFFF", .30); return s.done()


def mail():
    s = Sq(ramp(Y, "#FBF6EA", "#E6DBC4")); g = noise(2, 1.2, 1.2) * .5 + noise(3, 7, 1) * .5; s.mul(1 + .013 * g)
    e = np.abs(box(.5, .5, .5, .5, 1 / 6) + .035) - .022; q = np.floor((X + Y) / .062) % 4; s.lay(aa(e) * (q == 0), "#C8372D"); s.lay(aa(e) * (q == 2), "#2C5C9E")
    for a in ((.075, .93, .43, .56), (.925, .93, .57, .56)): d = seg(*a, .0015); s.lay(blur(aa(d - .004), .004), "#6B5B3C", .55); s.lay(aa(seg(a[0], a[1] + .004, a[2], a[3] + .004, .001)), "#FFFFFF", .8)
    f = np.maximum(poly((.06, .07), (.94, .07), (.94, .17), (.5, .64), (.06, .17)), np.maximum(circ(.5, .02, .60), box(.5, .5, .439, .439, .110))); s.shadow(f, .016, .018, .55); s.lay(aa(f), ramp(Y / .6, "#FFFCF3", "#EFE5D0") * (1 + .012 * g)[..., None]); s.lay(aa(np.abs(f + .003) - .002), "#FFFFFF", .8)
    q2 = np.floor((X + Y) / .062) % 4; b = np.maximum(f, Y - .057); a = np.arctan2(Y - .60, X - .5); w = circ(.5, .60, .125 + .008 * np.sin(5 * a + 1) + .005 * np.sin(9 * a)); s.shadow(w, .012, .014, .55); s.lay(aa(w), ramp((Y - .47) / .26, "#D94236", "#8E120E")); s.lay(np.exp(-((w + .018) / .008) ** 2) * sm(.66, .5, Y + .3 * (X - .5)), "#FFC4B8", .75)
    i = circ(.5, .60, .083); s.lay(aa(np.abs(i) - .004), "#6A0B08", .75); s.lay(aa(np.abs(circ(.5, .604, .083)) - .003), "#FF9384", .45)
    for k in range(6): a = np.pi / 3 * k + np.pi / 6; p = seg(.5 + .012 * np.cos(a), .60 + .012 * np.sin(a), .5 + .052 * np.cos(a), .60 + .052 * np.sin(a), .010); s.lay(aa(p), "#7A0E0A", .8)
    return s.done(.2)


def files():
    br = noise(5, 90, .8); s = Sq(ramp(Y, "#D3D9DF", "#AAB4BE")); s.mul(1 + .035 * br)
    for y, h in ((.25, .205), (.75, .205)):
        d = box(.5, y, .435, h, .03); s.lay(aa(d - .010), "#3A4148", .85); s.lay(aa(box(.5, y + .008, .435, h, .03) - .009), "#FFFFFF", .30); s.lay(aa(d), ramp((Y - y + h) / (2 * h), "#E6EAEE", "#A9B1B9") * (1 + .035 * br)[..., None]); s.lay(aa(np.abs(d + .005) - .003) * sm(y, y - h, Y), "#FFFFFF", .9)
        l = box(.5, y - .075, .165, .062, .012); s.shadow(l, .006, .008, .5); s.lay(aa(l), ramp((Y - y + .14) / .13, "#F2D98C", "#A37A25")); s.lay(aa(box(.5, y - .075, .143, .042, .004)), ramp((Y - y + .12) / .09, "#EDE6D3", "#FFFDF5")); s.lay(aa(box(.5 - .015, y - .087, .095, .006, .003)), "#2F5FA3"); s.lay(aa(box(.5 - .045, y - .062, .065, .005, .003)), "#7A8390")
        k = np.maximum(box(.5, y + .085, .15, .055, .05), -(Y - y - .045)); s.shadow(k, .022, .016, .6); s.lay(aa(k), ramp((Y - y - .04) / .10, "#FFF3C2", "#D9AE4B", "#8A6118")); s.lay(aa(box(.5, y + .048, .172, .010, .008)), ramp((Y - y - .036) / .024, "#FFF8DC", "#A97E2C"))
    return s.done()


def photos():
    s = Sq(ramp(Y / .72, "#1F6FC4", "#5FB0EA", "#CDE9F7", "#FCE7C2")); c = noise(8, 90, 16) + .5 * noise(9, 35, 7); s.lay(sm(.5, 2.0, c + 1.2 - np.abs(Y - .40) * 5), "#FFFFFF", .75)
    for k, (a, b, col) in enumerate((((.60, .045, 5.1), .7, ("#7FA6C4", "#A8C4D6")), ((.68, .035, 8.3), 2.1, ("#3F7F78", "#5E9C86")), ((.77, .03, 6.2), .2, ("#2F7A34", "#69A93B")))):
        y0 = a[0] + a[1] * np.sin(a[2] * X + b) + .012 * np.sin(19 * X + b); m = aa((y0 - Y) * .9); t = noise(20 + k, 5, 2); s.lay(m, ramp((Y - y0) / .16, *col[::-1]) * (1 + (.02 + .035 * k) * t)[..., None])
    for k in range(-9, 10): x0 = .5 + k * .016; s.lay(aa(seg(x0, .80, .5 + k * .16, 1.02, .003 + .001 * abs(k))) * sm(.79, .84, Y), "#D9C94A" if k % 2 else "#2B6B2A", .55)
    cx, cy, r = .53, .335, .235; u = (X - cx) / r; v = (Y - cy) / r; w = np.where(v > 0, 1 - .52 * np.clip(v / 1.32, 0, 1) ** 1.7, 1.); rr = np.hypot(u / w, np.where(v > 0, v / 1.32, v)); d = (rr - 1) * r * .85; lon = np.arcsin(np.clip(u / w / np.sqrt(np.maximum(1 - np.minimum(np.where(v > 0, v / 1.32, v) ** 2, .999), 1e-3)), -1, 1)); g = np.floor(lon / (np.pi / 9) + .5).astype(int)
    P = np.array([rgb(h) for h in ("#D8322A", "#F7B52C", "#FFF4DC", "#1E7FB8")]); z = np.sqrt(np.maximum(1 - rr ** 2, 0)); li = .52 + .62 * np.clip(-.45 * u - .55 * v + .62 * z, 0, 1); s.lay(aa(d), P[g % 4] * li[..., None]); s.lay(aa(d) * np.exp(-(((u + .38) / .22) ** 2 + ((v + .45) / .28) ** 2)), "#FFFFFF", .45); s.lay(aa(np.maximum(d, np.abs(v - .42) - .035)), "#7A1712", .55)
    for x in (-.075, -.03, .03, .075): s.lay(aa(seg(cx + x, cy + .305, cx + x * .55, cy + .39, .0022)), "#4A3A28", .9)
    b = box(cx, cy + .42, .048, .034, .010); s.lay(aa(b), ramp((X - cx + .05) / .1, "#B9823F", "#5E3A17") * (1 + .10 * np.sin(Y * 420))[..., None]); s.lay(aa(box(cx, cy + .388, .052, .007, .005)), "#3B2410"); return s.done()


def settings():
    br = noise(5, .8, 90); s = Sq(ramp(Y, "#DDE2E7", "#B3BCC6")); s.mul(1 + .035 * br)
    for x, at, c in ((.235, .36, "#E0483A"), (.5, .64, "#F2A51E"), (.765, .47, "#2F8FD8")):
        for k in range(9): y = .16 + .085 * k; w = .062 if k % 4 == 0 else .046; [(s.lay(aa(box(x + q * (.050 + w / 2), y, w / 2 * .55, .0032, .002)), "#3A424A", .85), s.lay(aa(box(x + q * (.050 + w / 2), y + .0055, w / 2 * .55, .0018, .001)), "#FFFFFF", .55)) for q in (-1, 1)]
        g = box(x, .5, .020, .385, .020); s.lay(aa(g - .007), ramp(Y, "#5E6770", "#FFFFFF"), .8); s.lay(aa(g), ramp((X - x) / .04 + .5, "#07090B", "#31373D", "#14171A")); s.lay(aa(np.maximum(box(x, (at + .872) / 2, .008, (.872 - at) / 2, .008), at - Y)), c, .95)
        t = box(x, at, .088, .062, .018); s.shadow(t, .026, .020, .75); s.lay(aa(t - .004), "#2B3036", .8); v = (Y - at) / .124 + .5; s.lay(aa(t), ramp(v, "#FFFFFF", "#C3CAD1", "#8B949D", "#E9EDF0", "#737C85") * (1 + .03 * noise(9, 60, .8))[..., None])
        for q in (-.034, -.021, .021, .034): s.lay(aa(box(x, at + q, .074, .0028, .002)), "#4B545C", .7); s.lay(aa(box(x, at + q + .005, .074, .0018, .001)), "#FFFFFF", .8)
        s.lay(aa(box(x, at, .074, .0065, .003)), c); s.lay(aa(np.abs(t + .004) - .002) * sm(at, at - .062, Y), "#FFFFFF", .9)
    for x, y in ((.085, .085), (.915, .085), (.085, .915), (.915, .915)):
        d = circ(x, y, .020)
        if x and y: s.lay(aa(d - .004), "#59626B", .6); s.lay(aa(d), ramp((Y - y) / .04 + .5, "#FFFFFF", "#8A939C")); s.lay(aa(box(x, y, .014, .003, .001, .7)), "#3A424A")
    return s.done()


def music():
    s = Sq(ramp(Y, "#2BB8AE", "#0C8289", "#064A5C")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.02) ** 2) / .10), "#4FE0C0", .45)
    b = np.maximum(np.abs(np.hypot(X - .5, (Y - .50) * .96) - .285) - .030, Y - .575); f = lambda dy: [np.minimum(b, 1), box(.245, .635 + dy, .052, .125, .045, .10), box(.755, .635 + dy, .052, .125, .045, -.10)]
    w = np.minimum(np.minimum(b, box(.262, .635, .072, .130, .055, .10)), box(.738, .635, .072, .130, .055, -.10)); s.shadow(w, .014, .012, .45); s.lay(aa(w), ramp((Y - .2) / .6, "#FFFFFF", "#FFFFFF", "#E2EAEB"))
    for x, a in ((.305, .10), (.695, -.10)): s.lay(aa(box(x, .635, .006, .105, .006, a)), "#9DBFC2")
    s.gloss(.40); return s.done()


def text(t, x, y, h, f="inter", w=600, a=0):
    """Letters as a mask, their middle at x y; the letters are those of the launcher."""
    q = ImageFont.truetype(str(FONTS[0] / f"{f}.ttf"), int(h * N)); q.set_variation_by_axes([w if b"eight" in (o["name"] if isinstance(o["name"], bytes) else o["name"].encode()) else o["default"] for o in q.get_variation_axes()])
    im = Image.new("L", (N, N)); ImageDraw.Draw(im).text((x * N, y * N), t, font=q, fill=255, anchor="mm"); return np.asarray(im.rotate(a, Image.BICUBIC, center=(x * N, y * N)) if a else im, float) / 255


def rad(x, y, r): return np.clip(np.hypot(X - x, Y - y) / r, 0, 1)


def metal(s, d, y, h, *c, rim=True): s.lay(aa(d), ramp((Y - y) / h + .5, *(c or ("#FFFFFF", "#C3CAD1", "#8B949D", "#E9EDF0", "#737C85")))); return s.lay(aa(np.abs(d + .004) - .002) * sm(y, y - h / 2, Y), "#FFFFFF", .8) if rim else s


def messages():
    s = Sq(ramp(Y, "#FFB347", "#F2761B", "#B53A06")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#FFC25A", .55)
    b = np.minimum(box(.5, .45, .335, .235, .13), poly((.30, .60), (.235, .845), (.50, .66))); s.shadow(b, .016, .014, .45); s.lay(aa(b), ramp((Y - .2) / .55, "#FFFFFF", "#FFFFFF", "#F2E9E0"))
    for k in (-1, 0, 1): q = circ(.5 + k * .155, .45, .047); s.lay(aa(q), ramp((Y - .40) / .10, "#B53A06", "#F2761B")); s.lay(aa(np.abs(circ(.5 + k * .155, .453, .049)) - .002) * sm(.45, .50, Y), "#FFFFFF", .9)
    return s.gloss(.36).done()


def camera():
    l = noise(31, 3.2, 3.2); s = Sq(ramp(Y, "#3A3D42", "#1B1D20")); s.mul(1 + .13 * np.tanh(l)); metal(s, box(.5, .075, .60, .085, .0), .075, .17, "#F4F6F8", "#B9C0C7", "#8C949C"); s.lay(aa(box(.5, .162, .6, .004)), "#000000", .7)
    f = box(.80, .082, .105, .044, .014); s.lay(aa(f - .007), "#4B535B"); s.lay(aa(f), ramp(X * 26 % 1, "#FFFFFF", "#D7E3EA")); s.lay(aa(circ(.17, .082, .040) - .005), "#5A626A"); s.lay(aa(circ(.17, .082, .040)), ramp((Y - .04) / .08, "#FF7A66", "#B51D12"))
    c = (.5, .575); t = np.arctan2(Y - c[1], X - c[0]); d = circ(*c, .375); s.shadow(d, .022, .022, .75); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (t + .9)), "#7F8890", "#FBFCFD")); r = circ(*c, .345); s.lay(aa(r), ramp(.5 + .5 * np.cos(2 * (t + .9)), "#101214", "#3A3F45")); s.lay(aa(np.abs(circ(*c, .325)) - .013) * (np.sin(t * 90) > 0), "#565D64", .9)
    s.lay(aa(circ(*c, .292)), "#08090A"); s.lay(aa(np.abs(circ(*c, .288)) - .0025), "#8D969E", .8); q = np.hypot(X - c[0], Y - c[1]) / .235; s.lay(aa(circ(*c, .235)), ramp(np.clip(q, 0, 1), "#0A0B1E", "#15235E", "#3A2C86", "#0F4C74", "#06141E"))
    s.lay(aa(circ(*c, .085)), ramp(np.clip(np.hypot(X - c[0], Y - c[1]) / .085, 0, 1), "#000000", "#04050C")); s.lay(aa(np.maximum(circ(*c, .222), -circ(c[0] + .02, c[1] + .115, .262))), "#DCEBFF", .55); s.lay(blur(aa(circ(c[0] + .085, c[1] + .10, .032)), .008), "#C77BE8", .8); s.lay(aa(circ(c[0] - .095, c[1] - .105, .026)), "#FFFFFF", .92); return s.done()


def calendar():
    g = noise(2, 1.4, 1.4); s = Sq(ramp(Y, "#FFFFFF", "#ECEAE4")); s.mul(1 + .010 * g); h = Y - .270; s.lay(aa(h), ramp(Y / .27, "#3BA7A0", "#0E6F76")); s.lay(sm(.31, .27, Y) * (Y > .27), "#000000", .30); s.lay(aa(np.abs(h + .004) - .0015), "#FFFFFF", .45)
    for k in range(6):
        x = .125 + .15 * k; s.lay(aa(circ(x, .165, .024)), "#07393D"); r = box(x, .075, .0125, .098, .012); s.shadow(r, .008, .008, .6); metal(s, r, .10, .20, "#FFFFFF", "#AEB6BE", "#F2F4F6", "#7F8890")
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 1
            if not 1 <= n <= 31: continue
            x, y = .125 + .125 * c, .360 + .128 * r; q = box(x, y, .042, .042, .010); s.lay(aa(q), "#D05A48" if c == 0 else "#7D8A92", .92 if n != 23 else 0)
            if n == 23: s.shadow(circ(x, y, .070), .008, .008, .4); s.lay(aa(circ(x, y, .070)), ramp((Y - y) / .14 + .5, "#FF6A54", "#C01F12")); s.lay(text("23", x, y, .085, w=750), "#FFFFFF")
    f = poly((1.01, .80), (1.01, 1.01), (.78, 1.01)); s.shadow(poly((1.01, .77), (1.01, 1.01), (.75, 1.01)), 0, .012, .35); s.lay(aa(f), "#0E6F76"); s.lay(aa(poly((1.01, .80), (.78, 1.01), (.815, .835))), ramp((X + Y - 1.6) / .24, "#FFFFFF", "#CFCBC0")); return s.done()


def clock():
    t = np.arctan2(Y - .5, X - .5); b = noise(5, 90, .8); s = Sq(ramp(Y, "#F6D98B", "#C08A2C", "#7E5312")); s.mul(1 + .03 * b)
    for x, y in ((.085, .085), (.915, .085), (.085, .915), (.915, .915)): d = circ(x, y, .028); s.lay(aa(d - .004), "#5E3C0B", .7); s.lay(aa(d), ramp((Y - y) / .056 + .5, "#FFF3C6", "#A8741F")); s.lay(aa(box(x, y, .020, .004, .001, .6)), "#4A2E08")
    d = circ(.5, .5, .440); s.shadow(d, .016, .016, .6); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#8F6018", "#FFF0BE")); s.lay(aa(circ(.5, .5, .398)), "#3E2705"); s.lay(aa(circ(.5, .5, .388)), ramp(rad(.45, .38, .6), "#2E5E9E", "#0E2A58"))
    for k in range(60): a = np.radians(6 * k); r0 = .315 if k % 5 == 0 else .350; s.lay(aa(seg(.5 + r0 * np.cos(a), .5 + r0 * np.sin(a), .5 + .366 * np.cos(a), .5 + .366 * np.sin(a), .0095 if k % 5 == 0 else .0028)), "#FFF4D6")
    for a, l, w in ((np.radians(-90 + 10 * 30 + 4.5), .205, .019), (np.radians(-90 + 54), .305, .013)): p = seg(.5 - .055 * np.cos(a), .5 - .055 * np.sin(a), .5 + l * np.cos(a), .5 + l * np.sin(a), w); s.shadow(p, .014, .009, .55); s.lay(aa(p), "#FFF8E4")
    a = np.radians(118); p = seg(.5 - .09 * np.cos(a), .5 - .09 * np.sin(a), .5 + .32 * np.cos(a), .5 + .32 * np.sin(a), .0055); s.shadow(p, .012, .007, .5); s.lay(aa(p), "#FF5A3C"); s.lay(aa(circ(.5, .5, .030)), ramp((Y - .47) / .06, "#FF8A6C", "#C22A12")); g = np.maximum(circ(.5, .5, .380), Y - (.42 + .35 * (X - .5) ** 2)); s.lay(aa(g), ramp(Y / .45, "#FFFFFF", "#9FC0EC"), .20); return s.done()


def browser():
    s = Sq(ramp(Y, "#0D2348", "#17468C", "#2E7CC4")); r = .43; u, v = (X - .5) / r, (Y - .5) / r; q = u * u + v * v; z = np.sqrt(np.maximum(1 - q, 0)); s.lay(np.exp(-np.maximum(np.sqrt(q) - 1, 0) / .10) * (q > .9), "#8FD0FF", .75)
    ca, sa = np.cos(.38), np.sin(.38); x1, y1 = u * ca + v * sa, -u * sa + v * ca; lon, lat = np.arctan2(x1, z + 1e-6) + .5, np.arcsin(np.clip(y1, -1, 1)); n = np.zeros((N, N))
    for k, (f, a) in enumerate(((1.7, 1), (3.3, .5), (7.1, .26), (15., .12), (31., .06))): n += a * (np.sin(lon * f + 2.1 * np.sin(lat * f * 1.3 + k * 1.7) + k * 2.3) * np.cos(lat * f * 1.15 + 1.3 * np.sin(lon * f * .8 + k)))
    m = aa(circ(.5, .5, r)); sea = ramp(np.clip(.5 + .5 * np.sin(lat * 2), 0, 1), "#1C7AC8", "#1163AE"); s.lay(m, sea); land = sm(.12, .16, n); c = ramp(np.clip((n - .1) / 1.1 + .20 * np.abs(lat), 0, 1), "#4FAE4A", "#8DBB4E", "#D9C27A", "#F4EBD0"); s.lay(m * sm(.02, .14, n), "#7FD3EE", .45); s.lay(m * land, c); s.lay(m * sm(1.08, 1.16, np.abs(lat) + .05 * n), "#FFFFFF")
    for k in range(-3, 9): s.lay(m * np.exp(-((np.sin(lon - k * np.pi / 6) * np.cos(lat)) * r / .0016) ** 2) * (np.cos(lon - k * np.pi / 6) > 0), "#FFFFFF", .28)
    for k in range(-2, 3): s.lay(m * np.exp(-((lat - k * np.pi / 6) * r / .0016) ** 2), "#FFFFFF", .28)
    li = .30 + .95 * np.clip(-.48 * u - .55 * v + .68 * z, 0, 1); k = np.where(m > 0, 1 + (li - 1) * m, 1); s.mul(k); g = np.exp(-(((u + .36) / .30) ** 2 + ((v + .50) / .20) ** 2)); s.lay(m * g, "#FFFFFF", .55); return s.done()


def maps():
    g = noise(2, 1.3, 1.3); s = Sq(ramp(Y, "#F4EBD2", "#EADDBB")); w = (1.10 - .60 * X + .035 * np.sin(X * 11 + 1)) - Y; s.lay(aa(w), ramp((Y - .5) / .5, "#8CCDE6", "#5AA9D2")); s.lay(aa(np.abs(w) - .004), "#3F86B4", .8)
    for x, y, r in ((.20, .24, .16), (.86, .40, .13)): d = circ(x, y, r) + .012 * np.sin(np.arctan2(Y - y, X - x) * 7); s.lay(aa(d), "#A9CF84"); s.lay(aa(np.abs(d) - .002), "#6F9E4B", .8)
    for a in ((-.05, .42, .62, .30), (.62, .30, 1.05, .10), (.34, -.05, .44, .60), (.62, .30, .70, .66), (.13, .39, .24, .60)): s.lay(aa(seg(*a, .019)), "#B98E45"); s.lay(aa(seg(*a, .014)), "#FFFFFF" if a[0] != .34 else "#F7C948")
    p = [(.16, .84), (.30, .72), (.42, .56), (.55, .46), (.62, .32), (.78, .225)]; q = []
    for (a, b), (c, d) in zip(p, p[1:]): q += [(a + (c - a) * t, b + (d - b) * t) for t in np.linspace(0, 1, 60)[:-1]]
    L = np.r_[0, np.cumsum([np.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]) for i in range(len(q) - 1)])]
    for k in range(int(L[-1] / .058)): i, j = np.searchsorted(L, (k * .058, k * .058 + .032)); j = min(j, len(q) - 1); s.lay(aa(seg(*q[i], *q[j], .0115)), "#D3281C")
    s.lay(aa(circ(.16, .84, .034)), "#FFFFFF"); s.lay(aa(circ(.16, .84, .026)), "#D3281C")
    for a in (.785, -.785): s.lay(aa(box(.815, .195, .070, .0155, .004, a)), "#D3281C")
    for k, x in enumerate((.25, .5, .75)): e = 1 if k % 2 else -1; s.mul(1 - .13 * np.exp(-np.maximum((X - x) * e, 0) / .07) * ((X - x) * e > 0)); s.lay(aa(np.abs(X - x) - .0012), "#FFFFFF" if k % 2 else "#8D7B52", .75)
    s.mul(1 + .06 * np.cos(X * 4 * np.pi) + .012 * g); s.mul(1 - .07 * (Y > .5) * np.exp(-(Y - .5) / .08)); s.lay(aa(np.abs(Y - .5) - .0012), "#8D7B52", .6); return s.done()


def weather():
    s = Sq(ramp(Y, "#3C5F8C", "#6E9CC2", "#B9D5E2")); c = noise(41, 60, 26); s.lay(sm(.0, 1.8, c + .9 - Y * 2.4), "#2B4567", .65); R = np.random.default_rng(4)
    for i in range(95): x, y, l = R.uniform(-.05, 1.1), R.uniform(-.1, 1), R.uniform(.05, .11); s.lay(aa(seg(x, y, x - l * .28, y + l, .0022)), "#FFFFFF", R.uniform(.35, .8))
    cx, cy, r = .5, .52, .385; q = np.hypot((X - cx) / r, (Y - cy) / (r * .94)); u = (X - cx) / r; h = np.sqrt(np.maximum(1 - np.minimum(((Y - cy) / (r * .94)) ** 2, 1), 1e-4)); lon = np.arcsin(np.clip(u / h, -1, 1)); d = (q - 1) * r * .95; k = np.linspace(-1, 1, 6); sc = np.zeros((N, N))
    for i in range(5): a, b = cx + r * np.sin(k[i] * np.pi / 2), cx + r * np.sin(k[i + 1] * np.pi / 2); m = (a + b) / 2; w = (b - a) / 2; sc = np.maximum(sc, np.where(np.abs(X - m) < w, .066 * min(1, w / .1) * np.sqrt(np.maximum(1 - ((X - m) / w) ** 2, 0)), 0))
    dome = np.maximum(d, Y - (cy + .012 - sc)); s.shadow(seg(.5, .30, .5, .84, .010), .010, .008, .4); st = np.minimum(seg(.5, .40, .5, .835, .0135), np.maximum(np.abs(np.hypot(X - .438, Y - .835) - .062) - .0135, .835 - Y)); s.shadow(st, .012, .010, .4); s.lay(aa(st), ramp((X - .36) / .16, "#7A431B", "#D28B4A", "#8A4E20")); s.shadow(dome, .020, .020, .5)
    seg_ = np.floor((lon / (np.pi / 2) + 1) * 2.5).astype(int); C = np.array([rgb(a) for a in ("#C21F18", "#E8392C", "#F04B3A", "#DE3126", "#A81611", "#A81611")]); s.lay(aa(dome), C[np.clip(seg_, 0, 5)] * (1.10 - .45 * np.clip((Y - .14) / .42, 0, 1))[..., None]); e = np.abs(((lon / (np.pi / 2) + 1) * 2.5 + .5) % 1 - .5); s.lay(aa(dome) * np.exp(-(e * np.cos(lon) / .020) ** 2), "#7D0D09", .6)
    s.lay(aa(dome) * np.exp(-(((X - .37) / .10) ** 2 + ((Y - .27) / .055) ** 2)), "#FFFFFF", .50); s.lay(aa(seg(.5, .095, .5, .14, .011)), "#5E3110"); return s.done()


def notes():
    s = Sq(ramp(Y, "#FFFFFF", "#F3F1EA")); s.mul(1 + .008 * noise(2, 1.2, 1.2))
    for k in range(8): s.lay(aa(np.abs(Y - .235 - .099 * k) - .0022), "#8DB9DC", .95)
    s.lay(aa(np.abs(X - .205) - .0024), "#E2776A", .9)
    for k in range(3): y = .20 + .33 * k; d = circ(.095, y, .035); s.lay(aa(d - .003), "#BDB8A8", .8); s.lay(aa(d), ramp((Y - y) / .07 + .5, "#0F5358", "#1D8187"))
    for k, w in enumerate((.36, .30, .20)):
        y = .205 + .099 * k; x = np.linspace(.26, .26 + w, 90); yy = y + .020 * np.sin(x * 95 + k) * (.6 + .4 * np.sin(x * 23 + 2 * k)); p = [(a, b) for a, b in zip(x, yy)]; im = Image.new("L", (N, N)); ImageDraw.Draw(im).line([(a * N, b * N) for a, b in p], fill=255, width=11, joint="curve"); s.lay(np.asarray(im, float) / 255, "#28508F", .95)
    a = -.86; ca, sa = np.cos(a), np.sin(a); U = lambda u, v: (.615 + u * ca - v * sa, .625 + u * sa + v * ca); u, v = (X - .615) * ca + (Y - .625) * sa, -(X - .615) * sa + (Y - .625) * ca; b = np.maximum(np.maximum(np.abs(v) - .056, u - .60), -u - .235); tip = np.maximum(-u - .365, np.maximum(np.abs(v) - .056 * (u + .365) / .13, u + .235)); w = np.minimum(b, tip); s.shadow(w, .030, .022, .45)
    s.lay(aa(tip), ramp(v / .112 + .5, "#F9DDB0", "#E6B87C")); s.lay(aa(np.maximum(tip, u + .318)), "#24262B"); s.lay(aa(b), np.where((np.abs(v) < .020)[..., None], rgb("#F0503C"), np.where((v < 0)[..., None], rgb("#FF7D63"), rgb("#BE2A1C")))); s.lay(aa(np.maximum(b, np.abs(v + .034) - .006)), "#FFFFFF", .5); s.lay(aa(np.maximum(np.maximum(b, -9), u + .235 - .016 * np.abs(np.cos(np.clip(v / .056, -1, 1) * np.pi * 1.5)))), "#F2CB93"); return s.done()


def calculator():
    s = Sq(ramp(Y, "#F1E8D4", "#CDBF9F")); s.mul(1 + .02 * noise(3, 1.1, 1.1)); d = box(.5, .185, .405, .118, .030); s.lay(aa(d - .012), ramp(Y / .32, "#6E6249", "#FFFFFF")); s.lay(aa(d), ramp((Y - .07) / .24, "#8FA582", "#C4D6A8")); s.lay(sm(.10, .066, Y) * aa(d), "#000000", .45); s.lay(text("127", .74, .19, .185, "spacegrotesk", 600), "#1E2A1C", .92); s.lay(text("127", .746, .197, .185, "spacegrotesk", 600), "#1E2A1C", .16)
    T = [("7", "8", "9", "\u00f7"), ("4", "5", "6", "\u00d7"), ("1", "2", "3", "+")]
    for r in range(3):
        for c in range(4):
            x, y = .165 + .2235 * c, .435 + .205 * r; k = box(x, y, .092, .079, .040); q = ("#5A6470", "#2A3038") if c < 3 else (("#FF8A5C", "#D2451A") if r < 2 else ("#3FB9B0", "#0D7A7C")); s.shadow(k, .016, .010, .55); s.lay(aa(k), ramp((Y - y) / .158 + .5, q[1], q[1])); f = box(x, y - .008, .087, .070, .036); s.lay(aa(f), ramp((Y - y) / .15 + .5, *q)); s.lay(aa(np.abs(f + .003) - .0018) * sm(y, y - .07, Y), "#FFFFFF", .75); s.lay(text(T[r][c], x, y - .008, .112, w=650), "#FFFFFF")
    return s.done()


def contacts():
    s = Sq(ramp(Y, "#8C5A34", "#5A3318")); s.mul(1 + .10 * np.tanh(noise(33, 2.4, 2.4)))
    for k, (c, y) in enumerate((("#E2574A", .20), ("#F2A93B", .37), ("#54B06A", .54), ("#3E8FD0", .71))): t = box(.93, y, .075, .068, .020); s.shadow(t, .008, .008, .5); s.lay(aa(t), ramp((Y - y) / .136 + .5, c, c) * (1.14 - .3 * np.clip((Y - y) / .136 + .5, 0, 1))[..., None])
    p = box(.455, .5, .405, .425, .030)
    for o in (.016, .008, 0): q = box(.455 + o, .5 + o * .6, .405, .425, .030); s.shadow(q, .006, .008, .4); s.lay(aa(q), ramp(Y, "#FFFFFF", "#EFE9DC"))
    f = box(.455, .385, .235, .235, .018); s.lay(aa(f - .005), "#B8B2A2"); s.lay(aa(f), ramp((Y - .15) / .47, "#A8DDF0", "#4C9CCB")); cl = lambda d: np.maximum(d, f); b = cl(np.maximum(box(.455, .66, .185, .165, .13), -9)); s.lay(aa(b), ramp((Y - .5) / .13, "#2F6FB0", "#1B4A82")); s.lay(aa(cl(poly((.405, .50), (.505, .50), (.455, .575)))), "#FFFFFF"); s.lay(aa(cl(box(.455, .475, .040, .060, .03))), "#D99A6C"); h = circ(.455, .355, .098); s.lay(aa(h), ramp((Y - .25) / .2, "#F6C79C", "#E3A272")); hr = np.maximum(circ(.455, .335, .112), -np.minimum(box(.470, .395, .098, .078, .06), 9)); s.lay(aa(hr), ramp((Y - .22) / .12, "#7A4A25", "#4A2A12"))
    s.lay(aa(box(.455, .715, .235, .016, .010)), "#3A4652"); s.lay(aa(box(.40, .775, .180, .010, .008)), "#9AA3AB"); s.lay(aa(box(.425, .825, .205, .010, .008)), "#9AA3AB"); return s.done()


def shopping():
    s = Sq(ramp(Y, "#FF6FA5", "#DB2A72", "#8C0E45")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#FF8FB8", .5); b = poly((.245, .36), (.755, .36), (.80, .82), (.20, .82)) - .016; h = np.maximum(np.abs(np.hypot((X - .5), (Y - .36) * .92) - .135) - .021, Y - .41); s.shadow(np.minimum(b, h), .016, .014, .45); s.lay(aa(h), "#FFFFFF"); s.lay(aa(b), ramp((Y - .34) / .5, "#FFFFFF", "#FFFFFF", "#F0E3E9"))
    for x in (.365, .635): s.lay(aa(box(x, .395, .021, .021, .006)), "#B81F5E")
    s.lay(aa(box(.5, .735, .277, .012, 0)), "#DB2A72"); s.lay(aa(box(.5, .770, .281, .006, 0)), "#DB2A72"); return s.gloss(.36).done()


def video():
    s = Sq("#14060A"); f = box(.5, .44, .335, .255, .012); s.lay(np.exp(-np.maximum(f, 0) / .10), "#FFE9B0", .55); s.lay(aa(f), ramp(rad(.5, .40, .42), "#FFFFFF", "#CFE6F6", "#8DB9DA")); s.lay(aa(poly((.435, .335), (.435, .545), (.615, .44)) - .012), "#C0261C"); fold = lambda x: .5 + .5 * np.sin(x)
    for sd in (-1, 1): e = .5 + sd * (.345 - .135 * sm(.15, .95, Y) ** 1.4 * -1 - .05 * np.sin(Y * 3.1)); d = (e - X) if sd > 0 else (X - e); q = fold((X - .5) * 88 / (1 + .35 * Y) + sd * Y * 2.2); s.shadow(d, .0, .02, .7); s.lay(aa(d), ramp(q, "#5E0709", "#C21A1C", "#EE4A3E") * (1.12 - .50 * Y)[..., None])
    v = Y - (.135 + .035 * np.abs(np.sin(X * np.pi * 5))); q = fold(X * 100 + 2 * np.sin(X * np.pi * 10)); s.shadow(v, .018, .016, .75); s.lay(aa(v), ramp(q, "#6E090B", "#CF2322", "#F25A48")); s.lay(aa(np.abs(v + .010) - .008), ramp(X * 60 % 1, "#FFE08A", "#B9801F"))
    d = Y - .885; s.lay(aa(-d), ramp((Y - .885) / .115, "#A8662C", "#4E290C") * (1 + .08 * noise(6, 60, 1.2))[..., None]); s.lay(aa(np.abs(d) - .003), "#FFD9A0", .7); return s.done()


def wood(s, m, y0, y1, *c, seed=6, along=True, o=.09): n = noise(seed, 70, 1.3) if along else noise(seed, 1.3, 70); return s.lay(m, ramp((Y - y0) / (y1 - y0), *c) * (1 + o * n)[..., None])


def books():
    s = Sq("#2A1608"); wood(s, np.ones((N, N)), 0, 1, "#4A2A12", "#2A1507"); x = .03
    for w, h, c, t in ((.150, .80, "#B3261E", 0), (.120, .70, "#1F5FA8", 1), (.170, .86, "#2E7D46", 0), (.110, .75, "#E0A021", 1), (.150, .82, "#5B3A8C", 0), (.125, .72, "#D3572A", 1), (.13, .8, "#167A80", 0)):
        k = box(x + w / 2, .90 - h / 2, w / 2 - .004, h / 2, .012); u = (X - x) / w; s.shadow(k, 0, .012, .8); s.lay(aa(k), rgb(c) * (.42 + .95 * np.clip(np.sin(np.clip(u, 0, 1) * np.pi), 0, 1) ** .7)[..., None] * (1 + .05 * noise(12, 1.6, 1.6))[..., None]); g = ramp(u, "#8A5C14", "#FFE9A8", "#A87420")
        for q in ((.09, .115, .87) if t else (.07, .20, .225, .85)): s.lay(aa(np.maximum(k, np.abs(Y - (.90 - h + h * q)) - .0055)), g)
        l = box(x + w / 2, .90 - h * .62, w * .27, h * .11, .008); s.lay(aa(l), g if t else rgb("#F6EBD0")); s.lay(aa(box(x + w / 2, .90 - h * .62, w * .13, .006, .003)), c); s.lay(np.exp(-((u - .30) / .07) ** 2) * aa(k), "#FFFFFF", .22); x += w
    f = Y - .90; s.lay(aa(-f), np.zeros(3)); wood(s, aa(.902 - Y), .90, 1, "#A9672E", "#5E3212"); s.lay(aa(np.abs(Y - .905) - .003), "#FFD29A", .7); s.lay(sm(.16, 0, Y), "#000000", .55); return s.done()


def news():
    g = noise(2, 1.2, 1.2); s = Sq(ramp(Y, "#F7F3E8", "#E6DFCD")); s.mul(1 + .014 * g); [s.lay(aa(box(x, .150, w, .062, .004)), "#23262B") for x, w in ((.215, .125), (.480, .105), (.765, .145))]; [s.lay(aa(box(.5, y, .43, h, 0)), "#23262B") for y, h in ((.272, .0045), (.284, .0015))]
    p = box(.305, .475, .225, .150, .004); s.lay(aa(p - .003), "#5A5A55"); s.lay(aa(p), ramp((Y - .32) / .30, "#5BA7DA", "#C9E5F2", "#FBE0B0")); s.lay(aa(np.maximum(p, .555 + .035 * np.sin(X * 17) - Y)), "#3D7F54"); s.lay(aa(np.maximum(p, circ(.40, .43, .038))), "#FFD257"); s.lay(aa(np.maximum(p, poly((.12, .60), (.22, .42), (.32, .60)))), "#7C93A6"); s.lay(aa(np.maximum(p, poly((.196, .463), (.22, .42), (.244, .463)))), "#FFFFFF")
    R = np.random.default_rng(3)
    for c, (x, y0, n) in enumerate(((.755, .345, 13), (.19, .685, 7), (.42, .685, 7), (.755, .9, 0))):
        for k in range(n): w = (.175 if c == 0 else .100) * (R.uniform(.55, .8) if k in (6, 12) else 1); s.lay(aa(box(x - (.175 if c == 0 else .100) + w, y0 + k * .0465, w, .0085, .002)), "#6B6A64", .9 if k else 1)
    s.lay(aa(box(.755, .345, .175, .016, .002)), "#B5281E"); s.lay(aa(np.abs(X - .553) - .0012), "#8E8A7E", .6); s.mul(1 - .10 * np.exp(-np.abs(Y - .635) / .035) * (Y > .635)); s.lay(aa(np.abs(Y - .635) - .001), "#FFFFFF", .6); return s.done()


def podcasts():
    s = Sq(ramp(Y, "#A05BE8", "#6A25BE", "#360B72")); s.lay(np.exp(-((X - .5) ** 2 + (Y - .42) ** 2) / .06), "#D59BFF", .55); t = box(.5, .375, .150, .235, .150); st = np.minimum(np.minimum(np.maximum(np.abs(np.hypot(X - .5, Y - .47) - .225) - .0155, .47 - Y), box(.5, .755, .0165, .075, .008)), box(.5, .845, .135, .021, .021)); s.shadow(np.minimum(t, st), .016, .014, .5); s.lay(aa(st), ramp((Y - .45) / .42, "#FFFFFF", "#DCCFEA")); metal(s, t, .375, .47, "#FFFFFF", "#E4E0EC", "#B9B2C8")
    m = np.maximum(t + .022, Y - .435); s.lay(aa(m), "#2A1640"); a, b = (X + Y) / .034 % 1, (X - Y) / .034 % 1; s.lay(aa(m) * np.maximum(np.exp(-((a - .5) / .15) ** 2), np.exp(-((b - .5) / .15) ** 2)), ramp((X - .35) / .3, "#8E86A3", "#FFFFFF", "#7E7696")); s.lay(aa(np.maximum(t, np.abs(Y - .455) - .017)), "#FFB12E"); s.lay(aa(np.maximum(t + .012, np.abs(X - .415) - .018)) * .5, "#FFFFFF"); return s.gloss(.30).done()


def radio():
    s = Sq("#8A4B1E"); wood(s, np.ones((N, N)), 0, 1, "#B8702F", "#6B3512", o=.12); c = box(.5, .315, .42, .235, .05); s.lay(aa(c - .012), ramp(Y / .6, "#4A230A", "#E2A763")); s.lay(aa(c), "#C9A66B"); w = (np.sin(X * 330) * np.sin(Y * 330)); s.lay(aa(c), ramp(.5 + .5 * w, "#8F6A33", "#F0D8A4")); s.lay(sm(.12, .07, Y) * aa(c), "#000000", .5)
    d = box(.5, .665, .42, .078, .018); s.lay(aa(d - .010), ramp((Y - .58) / .17, "#8A611C", "#FFE9AC")); s.lay(aa(d), ramp((Y - .59) / .15, "#FFE8B0", "#FFC867", "#F3A437")); s.lay(np.exp(-((X - .5) / .28) ** 2) * aa(d), "#FFF8DC", .6)
    for k in range(25): x = .115 + .77 * k / 24; s.lay(aa(box(x, .637, .0025, .028 if k % 4 == 0 else .015, 0)), "#5A2E0C")
    for k in range(7): s.lay(aa(circ(.115 + .77 * k / 6, .700, .011)), "#5A2E0C")
    s.lay(aa(box(.605, .665, .0065, .074, .002)), "#D3281C"); s.shadow(box(.608, .665, .0065, .074), 0, .004, .3)
    for x in (.215, .785):
        k = circ(x, .860, .078); a = np.arctan2(Y - .86, X - x); s.shadow(k, .014, .012, .65); s.lay(aa(k), ramp(.5 + .5 * np.cos(a * 30), "#2A1206", "#6B3A1C")); metal(s, circ(x, .857, .058), .857, .116, "#FFF0C4", "#D9AE4B", "#8A5E17"); s.lay(aa(seg(x, .857, x + .028, .823, .006)), "#4A2A08")
    for k in range(3): b = box(.405 + .095 * k, .860, .037, .032, .010); s.shadow(b, .010, .008, .5); s.lay(aa(b), ramp((Y - .828) / .064, "#FFFBEF", "#CDBB92"))
    return s.done()


def recorder():
    s = Sq(ramp(Y, "#F4574A", "#C1241C", "#7C0D0C")); b = box(.5, .47, .385, .270, .040); s.shadow(b, .020, .018, .6); s.lay(aa(b), ramp((Y - .2) / .54, "#3E4249", "#1C1E22")); s.lay(aa(np.abs(b + .004) - .002) * sm(.45, .2, Y), "#FFFFFF", .7); l = box(.5, .400, .325, .165, .022); s.lay(aa(l), ramp((Y - .235) / .33, "#FFFDF4", "#EFE6CF"))
    for k, c in enumerate(("#F2A51E", "#E8652A", "#C1241C")): s.lay(aa(np.maximum(l, np.abs(Y - (.470 + .032 * k)) - .012)), c)
    s.lay(aa(box(.5, .300, .230, .008, .003)), "#8FA0B0"); s.lay(aa(box(.5, .275, .230, .003, .001)), "#C8CED4"); w = box(.5, .405, .205, .068, .066); s.lay(aa(w - .006), "#2A2C30"); s.lay(aa(w), "#5C3B22"); s.lay(aa(np.maximum(w, np.abs(X - .5) - .065)), ramp((Y - .34) / .13, "#8CA0AE", "#D8E4EA"))
    for x, r in ((.365, .115), (.635, .078)): s.lay(aa(np.maximum(w, circ(x, .405, r))), "#2B1708"); 
    for x in (.365, .635):
        s.lay(aa(circ(x, .405, .050)), "#FFFFFF"); s.lay(aa(circ(x, .405, .034)), "#26282C")
        for k in range(6): a = np.pi / 3 * k + .2; s.lay(aa(seg(x + .024 * np.cos(a), .405 + .024 * np.sin(a), x + .038 * np.cos(a), .405 + .038 * np.sin(a), .0055)), "#FFFFFF")
    t = poly((.275, .74), (.725, .74), (.690, .640), (.310, .640)); s.lay(aa(t), ramp((Y - .64) / .1, "#4B5058", "#2A2C31")); s.lay(aa(np.abs(t) - .0018), "#0D0E10", .8); [s.lay(aa(circ(x, .700, .014)), "#0B0C0E") for x in (.36, .44, .56, .64)]
    for x, y in ((.145, .230), (.855, .230), (.145, .710), (.855, .710)): s.lay(aa(circ(x, y, .012)), "#B9C0C7"); s.lay(aa(box(x, y, .009, .002, 0, .7)), "#2A2C31")
    return s.gloss(.30, .50).done()


def tv():
    s = Sq(ramp(Y, "#22A6C9", "#0B6C99", "#063A5E")); [s.lay(aa(seg(.5, .30, x, .085, .009)), "#EAF6FB") or s.lay(aa(circ(x, .085, .021)), "#FFFFFF") for x in (.33, .67)]; b = box(.5, .535, .375, .265, .055); f = np.minimum(poly((.26, .79), (.33, .79), (.275, .885), (.235, .885)), poly((.74, .79), (.67, .79), (.725, .885), (.765, .885))); s.shadow(np.minimum(b, f), .018, .016, .55); s.lay(aa(f), "#C9D5DC"); s.lay(aa(b), ramp((Y - .27) / .53, "#FFFFFF", "#DDE5EA")); c = box(.435, .535, .260, .205, .060); s.lay(aa(c - .008), "#8FA0AB"); u, v = (X - .435) / .26, (Y - .535) / .205
    P = np.array([rgb(h) for h in ("#F4F4F0", "#F5D327", "#2CC4D8", "#3CB54A", "#D63A9A", "#E23A2A", "#2B49B8")]); s.lay(aa(c), P[np.clip(((u + 1) * 3.5).astype(int), 0, 6)] * (1.05 - .35 * (u * u + v * v) / 2)[..., None]); s.lay(aa(np.maximum(c + .012, circ(.30, .10, .47))), "#FFFFFF", .32)
    for y in (.405, .515): k = circ(.785, y, .037); s.shadow(k, .008, .008, .4); s.lay(aa(k), ramp((Y - y) / .074 + .5, "#5C6A74", "#1E262C")); s.lay(aa(seg(.785, y, .800, y - .022, .0045)), "#FFFFFF")
    for k in range(4): s.lay(aa(box(.785, .610 + .032 * k, .038, .007, .004)), "#7E8D98")
    return s.gloss(.28, .44).done()


def games():
    s = Sq(ramp(Y, "#1E8A4C", "#0A4A28")); s.mul(1 + .06 * noise(14, 1.3, 1.3)); s.lay(np.exp(-((X - .4) ** 2 + (Y - .35) ** 2) / .12), "#5CCB7F", .4)
    def die(x, y, r, a, c0, c1, dot, n):
        d = box(x, y, r, r, r * .24, a); s.shadow(d, .034, .024, .65); s.lay(aa(d), ramp((X - x + Y - y) / (3 * r) + .5, c0, c1)); s.lay(aa(np.abs(d + .006) - .004) * sm(r * .3, -r, (X - x) * .5 + (Y - y)), "#FFFFFF", .7); ca, sa = np.cos(a), np.sin(a); o = .54 * r
        for u, v in {5: ((0, 0), (o, o), (-o, o), (o, -o), (-o, -o)), 3: ((0, 0), (o, -o), (-o, o)), 6: ((-o, -o), (-o, 0), (-o, o), (o, -o), (o, 0), (o, o))}[n]: q = circ(x + u * ca - v * sa, y + u * sa + v * ca, r * .165); s.lay(aa(q), dot); s.lay(aa(np.maximum(np.abs(q) - .003, -(Y - (y + u * sa + v * ca)))), "#FFFFFF", .45)
    die(.355, .375, .225, -.28, "#FF6A54", "#B3170F", "#FFFFFF", 5); die(.655, .665, .215, .38, "#FFFFFF", "#D5CDBB", "#23262B", 6); return s.done()


def wallet():
    l = noise(33, 2.0, 2.0); s = Sq(ramp(Y, "#9A5A2C", "#5F3013")); s.mul(1 + .09 * np.tanh(l))
    for k, (c, y) in enumerate((("#2F80C8", .085), ("#E8A52A", .165), ("#C93A2E", .245))): d = box(.5, y + .25, .385, .25, .030); s.shadow(d, -.004, .010, .5); s.lay(aa(d), ramp((Y - y) / .10, c, c) * (1.12 - 1.6 * np.clip(Y - y, 0, .2))[..., None]); s.lay(aa(np.abs(d + .003) - .0018) * sm(y + .05, y, Y), "#FFFFFF", .7)
    s.lay(aa(box(.215, .125, .045, .013, .004)), "#FFFFFF", .85); p = np.maximum(.345 - Y + .05 * np.exp(-((X - .5) / .13) ** 4) * 1, -9); s.shadow(p, -.006, .016, .7); s.lay(aa(p), ramp((Y - .34) / .66, "#A9652F", "#6A3615") * (1 + .09 * np.tanh(l))[..., None]); s.lay(aa(np.abs(p + .004) - .0025), "#F2BC82", .7)
    z = np.abs(np.abs(p + .030) - 0) - .0032; s.lay(aa(z) * (np.sin(X * 150) > -.35), "#F4D7A4", .95); e = np.abs(box(.5, .5, .5, .5, 1 / 6) + .035) - .0032; s.lay(aa(e) * (Y > .39) * (np.sin((np.where((X < .1) | (X > .9), Y, X)) * 150) > -.35), "#F4D7A4", .95)
    t = np.minimum(box(.86, .66, .20, .085, .085), 9); s.shadow(t, .012, .014, .6); s.lay(aa(t), ramp((Y - .575) / .17, "#B87238", "#7A411B") * (1 + .08 * np.tanh(l))[..., None]); s.lay(aa(np.abs(t + .016) - .003) * (np.sin(np.where(X < .72, Y, X) * 150) > -.35), "#F4D7A4", .95); metal(s, circ(.752, .66, .034), .66, .068, "#FFF3C6", "#D9AE4B", "#8A5E17"); return s.done()


def bank():
    s = Sq(ramp(Y, "#3E7FD0", "#1C4E9C", "#0C2B63")); g = np.minimum(poly((.5, .165), (.865, .365), (.135, .365)) - .008, box(.5, .392, .365, .022, .004)); c = [box(x, .565, .037, .130, .004) for x in (.225, .408, .592, .775)]; cap = [np.minimum(box(x, .436, .052, .012, .003), box(x, .694, .052, .012, .003)) for x in (.225, .408, .592, .775)]; b = np.minimum(box(.5, .738, .345, .024, .004), box(.5, .795, .385, .027, .004)); a = np.minimum.reduce([g, b, *c, *cap]); s.shadow(a, .016, .014, .5); s.lay(aa(a), ramp((Y - .16) / .66, "#FFFFFF", "#FFFFFF", "#DCE4F0"))
    for x in (.225, .408, .592, .775): [s.lay(aa(box(x + q, .565, .0030, .112, .001)), "#9DB2D2") for q in (-.017, 0, .017)]
    s.lay(aa(circ(.5, .298, .036)), "#1C4E9C"); s.lay(aa(np.abs(circ(.5, .298, .022)) - .004), "#FFFFFF"); s.lay(aa(np.abs(Y - .7665) - .0022) * aa(b - .004), "#8FA6CA"); return s.gloss(.32).done()


def food():
    q = np.floor(X * 9) % 2 + np.floor(Y * 9) % 2; s = Sq(ramp(q / 2, "#FFFFFF", "#F0988E", "#D63B30")); s.mul(1 + .035 * (np.sin(X * 700) * np.sin(Y * 700))); c = (.5, .5); d = circ(*c, .405); s.shadow(d, .022, .024, .6); s.lay(aa(d), ramp(Y, "#FFFFFF", "#D9DDE1")); s.lay(aa(np.abs(circ(*c, .315)) - .003), "#AEB6BD", .7); a = np.arctan2(Y - .5, X - .5); r = np.hypot(X - .5, Y - .5)
    p = r - .300 - .006 * np.sin(9 * a) - .004 * np.sin(17 * a + 1); s.shadow(p, .010, .012, .45); s.lay(aa(p), ramp(np.clip((r - .235) / .07, 0, 1), "#C9742A", "#EDB25F", "#A85A1C") * (1 + .05 * noise(15, 5, 5))[..., None]); t = r - .248 - .008 * np.sin(7 * a + 2); s.lay(aa(t), "#C5301A"); n = noise(16, 14, 14); ch = np.maximum(r - .238 - .010 * np.sin(8 * a + .5), -.03 - n * .03); s.lay(aa(r - .236 - .009 * np.sin(8 * a)) * sm(-1.3, -.2, n), ramp(.5 + .22 * n, "#F9C04A", "#FFE79A"))
    for x, y in ((.40, .385), (.60, .37), (.655, .535), (.36, .57), (.52, .64), (.505, .495)): k = circ(x, y, .053); s.shadow(k, .005, .006, .4); s.lay(aa(k), ramp((Y - y) / .106 + .5, "#E2482F", "#A81E12")); s.lay(aa(np.abs(k + .005) - .003) * sm(y, y - .05, Y), "#FFB09A", .7); [s.lay(aa(circ(x + .025 * np.cos(z), y + .025 * np.sin(z), .006)), "#FFC9A8", .7) for z in (0.4, 2.4, 4.6)]
    for x, y, z in ((.47, .33, .5), (.68, .44, 1.6), (.42, .48, 2.4), (.60, .60, .2), (.42, .675, 1.0)): l = np.maximum(circ(x + .034 * np.cos(z), y + .034 * np.sin(z), .046), circ(x - .034 * np.cos(z), y - .034 * np.sin(z), .046)); s.shadow(l, .004, .004, .4); s.lay(aa(l), ramp((Y - y) / .08 + .5, "#6CC24A", "#2A7A25")); s.lay(aa(np.maximum(l, np.abs((X - x) * np.cos(z) + (Y - y) * np.sin(z)) - .0018)), "#C7EBAA", .8)
    for z in np.radians([18, 78, 138]): s.lay(aa(np.maximum(p, np.abs(-(X - .5) * np.sin(z) + (Y - .5) * np.cos(z)) - .0032)), "#7A2A10", .85)
    return s.done()


def coffee():
    s = Sq("#7A4A24"); wood(s, np.ones((N, N)), 0, 1, "#B27A45", "#7D4B22", along=False, o=.10); [s.lay(aa(np.abs(X - x) - .003), "#3E2008", .75) for x in (.24, .76)]; d = circ(.47, .52, .415); s.shadow(d, .022, .024, .6); s.lay(aa(d), ramp(Y, "#FFFFFF", "#D3D9DE")); s.lay(aa(np.abs(circ(.47, .52, .330)) - .004), "#B7C0C7", .7); h = np.minimum(box(.790, .34, .095, .034, .030, -.62), 9); s.shadow(h, .014, .012, .5); s.lay(aa(h), ramp((Y - .26) / .16, "#FFFFFF", "#CBD2D8")); c = circ(.47, .52, .285); s.shadow(c, .020, .018, .55); s.lay(aa(c), ramp(Y, "#FFFFFF", "#DDE2E6")); s.lay(aa(circ(.47, .52, .252)), "#5A2E10"); x, y = X - .47, Y - .52; r = np.hypot(x, y); s.lay(aa(circ(.47, .52, .248)), ramp(r / .248, "#A9672E", "#8A4B1C", "#5F300F"))
    w = aa(circ(.47, .535, .185) + .0)
    f = np.full((N, N), 1e9)
    for k in range(5): yy = .150 - .062 * k; rr = .150 - .020 * k; e = np.hypot(x, (y - yy + rr * .55) * 1.05) - rr; f = np.minimum(f, np.maximum(np.abs(e + .012) - .0115, -(y - yy + rr * .55) - .02))
    ht = np.minimum(np.minimum(circ(.435, .400, .040), circ(.505, .400, .040)), poly((.400, .420), (.540, .420), (.47, .490))); f = np.minimum(f, ht); f = np.minimum(f, seg(.47, .45, .47, .70, .006)); s.lay(blur(aa(np.maximum(f, r - .225)), .0022), "#FFF1D6", .96); s.lay(aa(np.maximum(np.abs(circ(.47, .52, .243)) - .003, Y - .5)), "#FFD9A8", .5)
    sp = np.minimum(seg(.875, .60, .80, .905, .0135), np.hypot((X - .887) * .97 + (Y - .545) * .24, ((X - .887) * -.24 + (Y - .545) * .97) * .66) - .042); s.shadow(sp, .012, .010, .5); metal(s, sp, .72, .45); return s.done()


def recipes():
    q = np.floor((X + .02) * 8) % 2; s = Sq(ramp(Y, "#F6E7C8", "#E7D0A2")); s.lay(q * .9, "#E9D3A6"); b = np.minimum(box(.5, .53, .385, .400, .045), 9); bo = np.minimum(box(.5, .52, .37, .38, .05), box(.5, .085, .075, .08, .045)); bo = np.maximum(bo, -circ(.5, .072, .025)); s.shadow(bo, .022, .022, .55); wood(s, aa(bo), .05, .9, "#D99A54", "#A9682C", along=False); s.lay(aa(np.abs(bo + .006) - .003), "#FFE0AE", .6)
    for x, y, c0, c1 in ((.335, .395, "#FF5E48", "#B5170E"),): t = circ(x, y, .125); s.shadow(t, .016, .014, .5); s.lay(aa(t), ramp(rad(x - .04, y - .05, .19), "#FF9A86", c0, c1)); [s.lay(aa(np.maximum(circ(x + .018 * np.cos(a) + .030 * np.cos(a + 1.2), y - .055 + .018 * np.sin(a) + .030 * np.sin(a + 1.2), .036), circ(x + .018 * np.cos(a) - .010 * np.cos(a + 1.2), y - .055 + .018 * np.sin(a) - .010 * np.sin(a + 1.2), .036))), "#3F9A35") for a in np.arange(5) * 2 * np.pi / 5]
    for k in range(4): x, y = .285 + .062 * k, .690 + .012 * (k % 2); t = np.hypot((X - x) * 1.7, Y - y) - .074; s.shadow(t, .010, .008, .4); s.lay(aa(t), ramp(rad(x, y, .08), "#E9F6B8", "#A9D25E", "#4E9A36")); s.lay(aa(np.abs(t + .004) - .0035), "#2C6E22")
    a = .20; ca, sa = np.cos(a), np.sin(a); u, v = (X - .690) * ca + (Y - .5) * sa, -(X - .690) * sa + (Y - .5) * ca; bl = np.maximum(np.maximum(u - .075, -u - .055 - .10 * sm(-.05, -.33, v) * 0), np.maximum(v - .105, np.hypot((u - .075) / .130, np.minimum(v - .02, 0) / .325) - 1)); bl = np.maximum(bl, -u - .055); h = np.maximum(np.maximum(np.abs(u - .030) - .040, .115 - v), v - .345); k = np.minimum(bl * .5, h); s.shadow(np.minimum(np.maximum(bl, -1), h), .022, .016, .5); s.lay(aa(bl * .1 if False else bl), ramp((u + .055) / .13, "#FFFFFF", "#D8DEE3", "#98A2AB")); s.lay(aa(np.maximum(bl, -u - .030)) * .35, "#8C969F"); s.lay(aa(h - .006), ramp((u + .015) / .09, "#4A4F56", "#17191C")); [metal(s, circ(.690 + .030 * ca - q * sa, .5 + .030 * sa + q * ca, .011), .5 + q, .02, "#FFFFFF", "#B9C0C7") for q in (.17, .23, .29)]
    return s.done()


def flights():
    s = Sq(ramp(Y, "#1660B8", "#4FA3E6", "#BFE3F6")); c = noise(51, 70, 20) + .5 * noise(52, 22, 8); s.lay(sm(.2, 1.9, c + 2.6 * (Y - .62)), "#FFFFFF", .92); a = -.62; ca, sa = np.cos(a), np.sin(a); u, v = (X - .49) * ca + (Y - .49) * sa, -(X - .49) * sa + (Y - .49) * ca; P = lambda *p: poly(*[(.49 + x * ca - y * sa, .49 + x * sa + y * ca) for x, y in p])
    f = np.maximum(np.hypot(np.maximum(u - .28, 0) * .55, np.where(u < -.15, v / np.clip(1 - (-.15 - u) / .33, .08, 1), v)) - .056, -u - .42); w = np.minimum(P((.11, .02), (-.02, .02), (-.20, .40), (-.13, .40)), P((.11, -.02), (-.02, -.02), (-.20, -.40), (-.13, -.40))) - .008; t = np.minimum(P((-.30, .01), (-.375, .01), (-.445, .145), (-.40, .145)), P((-.30, -.01), (-.375, -.01), (-.445, -.145), (-.40, -.145))) - .006; e = np.minimum(np.minimum(box(.49 + .06 * ca - .165 * sa, .49 + .06 * sa + .165 * ca, .048, .021, .019, a), box(.49 + .06 * ca + .165 * sa, .49 + .06 * sa - .165 * ca, .048, .021, .019, a)), 9)
    al = np.minimum.reduce([f, w, t, e]); s.shadow(al, .075, .030, .30); s.lay(aa(e), ramp(v * 14 % 1, "#D5DCE2", "#8795A1")); s.lay(aa(np.minimum(w, t)), ramp((v + .4) / .8, "#B9C6D0", "#FFFFFF", "#E9EFF3")); s.lay(aa(np.maximum(np.minimum(w, t), .33 - np.abs(v) * 1 - 9 * (u < -.29) * 0)) * (np.abs(v) > .33), "#E2352A"); s.lay(aa(np.maximum(t, .105 - np.abs(v))), "#E2352A"); s.lay(aa(f), ramp(v / .112 + .5, "#FFFFFF", "#FFFFFF", "#A9B8C4")); [s.lay(aa(np.maximum(np.abs(v - q) - .0052, np.abs(u) - .27)) * (np.sin(u * 190) > -.2), "#2B4A66", .9) for q in (-.030, .030)]; s.lay(aa(np.maximum(f + .012, np.maximum(.285 - u, np.abs(u - .312) - .016))), "#1E3A54"); s.lay(aa(np.maximum(np.abs(v) - .0065, np.maximum(u + .27, -u - .425))), "#E2352A"); return s.done()


def car():
    s = Sq(ramp(Y / .60, "#F98F5A", "#FBC98A", "#FDE8C4")); s.lay(aa(circ(.5, .40, .115)), "#FFF6DC"); s.lay(np.exp(-np.maximum(circ(.5, .40, .115), 0) / .09), "#FFF1C8", .6)
    for k, (b, c) in enumerate(((.42, "#B87A8E"), (.49, "#7A4E78"))): s.lay(aa(b + .045 * np.sin(X * (7 + 4 * k) + 2 + k) - Y), c)
    s.lay(aa(.555 - Y), "#3E6B4A"); rd = np.maximum(poly((.47, .555), (.53, .555), (1.25, 1.02), (-.25, 1.02)), .555 - Y); s.lay(aa(rd), ramp((Y - .55) / .45, "#5A6068", "#34383E")); [s.lay(aa(np.maximum(np.abs(X - .5) - .008 - .035 * (y0 - .55), np.abs(Y - y0) - h)), "#FFF3D0") for y0, h in ((.585, .012), (.635, .018))]
    x, y = X - .5, Y; ro = np.maximum(box(.5, .545, .215, .150, .085), -9) + .10 * (Y - .545) * -1 * .6; body = box(.5, .715, .345, .125, .070); bu = box(.5, .815, .355, .038, .034); wh = np.minimum(box(.245, .870, .058, .070, .018), box(.755, .870, .058, .070, .018)); sh = np.hypot((X - .5) / .40, (Y - .935) / .045) - 1; s.lay(blur(aa(sh * .1), .012), "#000000", .6); s.lay(aa(wh), "#15171A"); C = ("#FF5A48", "#D3261A", "#8E0F0A"); s.shadow(np.minimum(ro, body), .006, .010, .4); s.lay(aa(ro), ramp((Y - .39) / .3, *C)); g = np.maximum(box(.5, .535, .180, .100, .050) - .04 * (Y - .535), Y - .622); s.lay(aa(g), ramp((Y - .43) / .19, "#2A4A66", "#8FC3E2")); s.lay(aa(np.maximum(g, np.abs(X - .42 + .5 * (Y - .5)) - .035)), "#FFFFFF", .35)
    s.lay(aa(body), ramp((Y - .59) / .25, *C)); s.lay(aa(np.abs(body + .010) - .004) * sm(.68, .60, Y), "#FFC2B4", .85); [s.lay(aa(box(sd, .600, .030, .022, .016)), "#B31B12") for sd in (.135, .865)]
    for q in (.265, .735): l = circ(q, .715, .062); s.lay(aa(l - .008), ramp((Y - .645) / .14, "#FFFFFF", "#7F8890")); s.lay(aa(l), ramp(rad(q - .012, .70, .075), "#FFFFFF", "#FFF3C2", "#E3C26A")); s.lay(aa(circ(q - .018, .695, .014)), "#FFFFFF")
    gr = box(.5, .725, .120, .040, .020); s.lay(aa(gr - .007), "#E9EDF0"); s.lay(aa(gr), "#1B1E22"); [s.lay(aa(np.maximum(gr, np.abs(Y - q) - .0035)), "#C8CED4") for q in (.708, .726, .744)]; metal(s, bu, .815, .076); p = box(.5, .820, .090, .026, .006); s.lay(aa(p), "#FFFDF2"); [s.lay(aa(box(.5 + .030 * k, .820, .008, .012, .002)), "#2F5FA3") for k in (-2, -1, 1, 2)]; return s.done()
un = np.minimum.reduce


def store():
    s = Sq(ramp(Y, "#7EC3EA", "#D8EEF5")); wall = .22 - Y; s.lay(aa(wall), ramp((Y - .2) / .8, "#E9C79A", "#C98F58")); [s.lay(aa(np.maximum(wall, np.abs(Y - .22 - .052 * k) - .0015)), "#9C6638", .5) for k in range(16)]
    w = box(.345, .655, .245, .195, .010); s.lay(aa(w - .022), ramp(Y, "#1F6B55", "#124536")); s.lay(aa(w), ramp((Y - .46) / .39, "#294B5E", "#F7D58C")); d = box(.795, .725, .125, .265, .010); s.lay(aa(d - .022), "#124536"); s.lay(aa(d), ramp((Y - .46) / .5, "#2B8A6D", "#1A5E49")); g = box(.795, .655, .085, .135, .008); s.lay(aa(g), ramp((Y - .52) / .27, "#2E5468", "#F3D190")); metal(s, circ(.705, .835, .016), .835, .032, "#FFF3C6", "#A8741F")
    for x, h, c in ((.165, .13, "#D8443A"), (.265, .19, "#F2A93B"), (.365, .11, "#3E8FD0"), (.475, .16, "#8A5CC0")): q = box(x, .835 - h / 2, .040, h / 2, .010); s.lay(aa(q), ramp((X - x) / .08 + .5, c, c) * (1.15 - .4 * np.clip((X - x) / .08 + .5, 0, 1))[..., None]); s.lay(aa(box(x, .835 - h, .022, .012, .004)), "#FFF4DC")
    s.lay(aa(np.maximum(w, np.abs(X - .22 + .5 * (Y - .6)) - .04)), "#FFFFFF", .25); s.lay(aa(.935 - Y), ramp((Y - .93) / .07, "#E0D6C2", "#C9BC9F"))
    k = np.floor(X * 7); u = X * 7 - k - .5; a = Y - (.435 + .055 * np.sqrt(np.maximum(1 - (2 * u) ** 2, 0))); s.shadow(a, .028, .018, .6); s.lay(aa(a), np.where((k % 2 == 0)[..., None], rgb("#D93A2C"), rgb("#FFFDF6")) * (1.08 - .50 * np.clip(Y / .5, 0, 1) ** 2 - .10 * np.abs(u))[..., None]); s.lay(aa(np.abs(Y - .435) - .0018), "#5A1610", .5); s.lay(sm(.10, .0, Y), "#FFFFFF", .35); return s.done()


def health():
    s = Sq(ramp(Y, "#7BD88F", "#22A35A", "#0A5E38")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#8CF0A8", .5); t = np.linspace(0, 2 * np.pi, 90)[:-1]; h = poly(*[(.5 + .0215 * 16 * np.sin(a) ** 3, .475 - .0215 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))) for a in t]); s.shadow(h, .016, .014, .45); s.lay(aa(h), ramp((Y - .2) / .6, "#FFFFFF", "#FFFFFF", "#E2F2E8"))
    p = [(.10, .50), (.345, .50), (.395, .44), (.450, .635), (.525, .420), (.575, .55), (.61, .50), (.90, .50)]; l = un([seg(*a, *b, .0165) for a, b in zip(p, p[1:])]); s.lay(aa(np.maximum(l, h + .004)), "#178A4B"); return s.gloss(.36).done()


def train():
    s = Sq(ramp(Y / .6, "#3E8BD0", "#A9D8F0", "#F3EBCB")); s.lay(aa(.44 + .06 * np.sin(X * 8 + 1) - Y), "#5C8F78"); s.lay(aa(.52 + .03 * np.sin(X * 6 + 4) - Y), ramp((Y - .5) / .5, "#7DB04A", "#4C7F30")); bed = np.maximum(poly((.36, .5), (.64, .5), (1.06, 1.02), (-.06, 1.02)), .5 - Y); s.lay(aa(bed), ramp((Y - .5) / .5, "#A59A8A", "#6E655A") * (1 + .10 * noise(18, 2, 2))[..., None])
    for y in (.85, .93, 1.0): s.lay(aa(box(.5, y, .20 + .50 * (y - .5), .017, .004)), "#5A3A20")
    for q in (-1, 1): s.lay(aa(poly((.5 + q * .13, .6), (.5 + q * .16, .6), (.5 + q * .395, 1.02), (.5 + q * .34, 1.02))), ramp((Y - .6) / .4, "#8C949C", "#F1F4F6"))
    s.lay(blur(aa(box(.5, .865, .30, .03, .03)), .012), "#000000", .65); b = np.minimum(box(.5, .50, .275, .345, .13), box(.5, .70, .275, .145, .04)); s.shadow(b, .008, .014, .5); s.lay(aa(b), ramp((X - .22) / .56, "#C9381E", "#F2643C", "#F2643C", "#B32E16")); s.lay(aa(np.abs(b + .008) - .004) * sm(.4, .15, Y), "#FFD0B8", .8); s.lay(aa(np.maximum(b, np.abs(Y - .600 - .10 * np.abs(X - .5)) - .040)), "#FFF6E2"); w = np.maximum(box(.5, .385, .220, .125, .055), -9); s.lay(aa(w - .010), "#5E1A0C"); s.lay(aa(w), ramp((Y - .26) / .25, "#1E3A54", "#7FB4D4")); s.lay(aa(np.abs(X - .5) - .010) * aa(w), "#5E1A0C"); s.lay(aa(np.maximum(w, np.abs(X - .38 + .5 * (Y - .4)) - .028)), "#FFFFFF", .35)
    for x, y, r in ((.315, .725, .040), (.685, .725, .040), (.5, .205, .032)): l = circ(x, y, r); s.lay(aa(l - .008), ramp((Y - y) / .1 + .5, "#FFFFFF", "#7F8890")); s.lay(aa(l), ramp(rad(x, y, r * 1.2), "#FFFFFF", "#FFF2B8", "#EBC45C"))
    s.lay(aa(box(.5, .812, .285, .034, .012)), ramp((Y - .778) / .07, "#5B636B", "#23282D")); [metal(s, circ(x, .812, .026), .812, .052) for x in (.32, .68)]; metal(s, box(.5, .815, .030, .030, .008), .815, .06); return s.done()


def fitness():
    s = Sq(ramp(Y, "#FFD24A", "#F39A12", "#B65A02")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#FFE27A", .55); a = -.55; B = lambda u, w, h, r: box(.5 + u * np.cos(a), .5 + u * np.sin(a), w, h, r, a); d = un([B(0, .20, .030, .010)] + [B(q * .215, .042, .205, .030) for q in (-1, 1)] + [B(q * .305, .036, .150, .028) for q in (-1, 1)] + [B(q * .375, .035, .030, .014) for q in (-1, 1)]); s.shadow(d, .018, .015, .45); s.lay(aa(d), ramp((Y - .2) / .6, "#FFFFFF", "#FFFFFF", "#F3E7D2"))
    for u, h in ((-.2615, .150), (.2615, .150), (-.166, .03), (.166, .03)): s.lay(aa(B(u, .004, h, .002)), "#C9750A", .75)
    [s.lay(aa(B(u, .0045, .030, .002)), "#C9750A", .6) for u in (-.09, -.06, -.03, 0, .03, .06, .09)]; return s.gloss(.36).done()


def translate():
    s = Sq(ramp(Y, "#3A4C66", "#1C2738")); s.mul(1 + .05 * noise(14, 1.3, 1.3))
    for x, y, a, c in ((.375, .375, -.10, ("#FF6E58", "#C4281C")), (.625, .625, .09, ("#3F9BE4", "#155A9E"))):
        k = box(x, y, .265, .265, .045, a); s.shadow(k, .022, .020, .6); s.lay(aa(k), ramp((Y - y) / .53 + .5, "#FFFFFF", "#EDE8DC")); s.lay(aa(k + .028), ramp((Y - y) / .48 + .5, *c)); s.lay(aa(np.maximum(np.abs(k + .032) - .003, Y - y)), "#FFFFFF", .45)
        if x < .5: s.lay(text("A", .365, .362, .38, "inter", 700, 6), "#FFFFFF")
    x, y = .625, .622; R = lambda u, v: (x + u * np.cos(.09) - v * np.sin(.09), y + u * np.sin(.09) + v * np.cos(.09))
    def curve(p0, p1, p2, r0, r1): t = np.linspace(0, 1, 18); q = [R(*((1 - u) ** 2 * np.array(p0) + 2 * u * (1 - u) * np.array(p1) + u * u * np.array(p2))) for u in t]; return un([seg(*m, *n, r0 + (r1 - r0) * u) for m, n, u in zip(q, q[1:], t)])
    s.lay(aa(un([seg(*R(-.012, -.170), *R(.014, -.125), .0165), seg(*R(-.155, -.085), *R(.155, -.085), .0165), curve((.085, -.075), (.035, .085), (-.150, .155), .018, .013), curve((-.080, -.075), (-.025, .080), (.155, .155), .014, .020)])), "#FFFFFF"); return s.done()


def school():
    s = Sq("#A9672E"); wood(s, np.ones((N, N)), 0, 1, "#C98A4B", "#8A4F20", o=.11); b = box(.5, .455, .420, .365, .030); s.lay(aa(b - .010), ramp(Y, "#5A2F10", "#E9B57A")); n = noise(19, 30, 30); s.lay(aa(b), ramp(Y, "#2F6B4F", "#1C4A35") * (1 + .05 * n + .02 * noise(20, 2, 2))[..., None]); s.lay(sm(.12, .08, Y) * aa(b), "#000000", .45); ch = lambda d, o=.92: s.lay(aa(d) * np.clip(.82 + .30 * noise(21, 1.4, 1.4), 0, 1), "#FFFFFF", o)
    P = ((.175, .62), (.455, .62), (.175, .265)); [ch(seg(*P[i], *P[i - 1], .0085)) for i in range(3)]; ch(np.maximum(np.abs(np.maximum(np.abs(X - .195), np.abs(Y - .600)) - .020) - .005, np.minimum(.175 - X, Y - .62))); c = circ(.655, .345, .125); ch(np.abs(c) - .008); ch(seg(.655, .345, .743, .257, .006)); ch(circ(.655, .345, .012)); [ch(seg(.52, y, .52 + w, y, .007), .8) for y, w in ((.565, .30), (.625, .22))]; s.lay(blur(aa(box(.35, .72, .20, .025, .02)), .03), "#FFFFFF", .14)
    t = box(.5, .862, .440, .026, .008); s.shadow(t, .012, .010, .55); s.lay(aa(t), ramp((Y - .836) / .052, "#F0BE82", "#9A5E2A")); [(s.shadow(box(x, .828, w, .013, .006), .004, .004, .5), s.lay(aa(box(x, .828, w, .013, .006)), ramp((Y - .815) / .026, c, c) * (1.08 - .25 * np.clip((Y - .815) / .026, 0, 1))[..., None])) for x, w, c in ((.23, .060, "#FFFFFF"), (.38, .045, "#FFD84D"))]
    a = np.minimum(np.hypot((X - .715) / 1.0, (Y - .752) * 1.02) - .080, np.hypot((X - .785), (Y - .752) * 1.02) - .080); s.shadow(a, .006, .010, .6); s.lay(aa(a), ramp(rad(.71, .71, .19), "#FF9A7E", "#E4342A", "#8E0F10")); s.lay(aa(seg(.75, .690, .762, .640, .0065)), "#4A2A10"); s.lay(aa(np.maximum(circ(.790, .628, .045), circ(.800, .680, .045))), "#5DB043"); return s.done()


def drawing():
    s = Sq(ramp(Y, "#F3F5F6", "#C2C9CF")); s.lay(aa(np.abs(box(.5, .5, .5, .5, 1 / 6) + .030) - .003), "#8B949C", .7); C = ("#E23A2C", "#F58A1F", "#FFD12E", "#5BB947", "#17A2A0", "#2C6FD1", "#6A3FB5", "#E0559A", "#7A4A25")
    for i, c in enumerate(C):
        x, y = .205 + .295 * (i % 3), .205 + .295 * (i // 3); d = box(x, y, .125, .125, .030); s.lay(aa(d - .008), ramp((Y - y) / .27 + .5, "#6F7880", "#FFFFFF")); s.lay(aa(d), ramp((Y - y) / .25 + .5, "#FFFFFF", "#E3E7EA")); n = noise(60 + i, 26, 26); q = d + .016; s.lay(aa(q), rgb(c) * (1 + .07 * n)[..., None]); s.lay(sm(y - .06, y - .11, Y) * aa(q), "#000000", .35); w = np.hypot((X - x - .01) / .085, (Y - y - .012) / .062) - 1 + .12 * n; s.lay(aa(w * .06), rgb(c) * .80); s.lay(np.exp(-((w + .12) / .07) ** 2) * sm(y - .01, y + .06, Y) * aa(q), "#FFFFFF", .5)
    a = -.80; ca, sa = np.cos(a), np.sin(a); u, v = (X - .56) * ca + (Y - .56) * sa, -(X - .56) * sa + (Y - .56) * ca; h = np.maximum(np.abs(v) - .024 - .010 * np.exp(-((u - .06) / .10) ** 2), np.maximum(-u - .03, u - .75)); f = np.maximum(np.abs(v) - .028, np.abs(u + .085) - .058); t = np.maximum(np.hypot(np.maximum(-u - .19, 0) * .36, v) - .036 * np.clip((u + .345) / .12, 0, 1) ** .6, np.maximum(u + .138, -u - .345)); al = un([h, f, t]); s.shadow(al, .030, .020, .5); s.lay(aa(h), ramp(v / .06 + .5, "#FF8A5E", "#E2442A", "#96200E")); s.lay(aa(f), ramp(v / .056 + .5, "#FFFFFF", "#D3DADF", "#7D878F")); [s.lay(aa(np.maximum(f, np.abs(u + q) - .003)), "#6B757D", .8) for q in (.055, .070, .115)]; s.lay(aa(t), ramp(v / .07 + .5, "#B98350", "#6E431E") * (1 + .10 * np.sin(v * 700))[..., None]); s.lay(aa(np.maximum(t, u + .235)), "#2C6FD1"); return s.done()


def tickets():
    s = Sq("#8E1420"); q = .5 + .5 * np.sin(X * 34 + 1.6 * np.sin(Y * 3 + X * 4)); s.lay(np.ones((N, N)), ramp(q, "#5A0810", "#A81C28", "#D23A40")); s.mul(1 + .04 * noise(14, 1.3, 1.3))
    for a, x, y, c0, c1 in ((.32, .50, .54, "#F6EBD0", "#D9C598"), (-.24, .50, .48, "#FFD877", "#E39A22")):
        ca, sa = np.cos(a), np.sin(a); u, v = (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca; t = np.maximum(np.abs(u) - .395, np.abs(v) - .190); t = np.maximum(t, -(np.hypot(np.abs(u) - .395, (v + .19 / 5 * 0) % (.38 / 5) - .038) - .020)); t = np.maximum(t, -(np.hypot(u - .215, np.abs(v) - .190) - .028)); s.shadow(t, .022, .020, .6); s.lay(aa(t), ramp(v / .38 + .5, c0, c1) * (1 + .02 * noise(23, 1.4, 1.4))[..., None])
    s.lay(aa(np.maximum(np.abs(u - .215) - .0035, np.abs(v) - .15)) * (np.sin(v * 230) > 0), "#8A4E08", .9); s.lay(aa(np.abs(np.maximum(np.abs(u + .080) - .235, np.abs(v) - .140)) - .004), "#A85F0C"); st = poly(*[(x + (-.08 + q * np.cos(b)) * ca - q * np.sin(b) * sa, y + (-.08 + q * np.cos(b)) * sa + q * np.sin(b) * ca) for k in range(10) for q, b in ((.108 if k % 2 == 0 else .045, np.pi / 5 * k - np.pi / 2),)]) - .004; s.lay(aa(st), "#C22A1C"); [s.lay(aa(np.maximum(np.abs(u + .08 - q) - .032, np.abs(v - z) - .006)), "#A85F0C") for q in (-.175, .175) for z in (-.03, 0, .03)]; [s.lay(aa(np.maximum(np.abs(u - .292) - w, np.abs(v - z) - .010)), "#A85F0C") for z, w in ((-.075, .038), (-.025, .038), (.025, .038), (.075, .026))]; return s.done()


def flashlight():
    s = Sq(ramp(Y, "#1A2140", "#0B0E1E")); s.mul(1 + .10 * noise(14, 3, 3)); a = -.72; ca, sa = np.cos(a), np.sin(a); ox, oy = .40, .60; u, v = (X - ox) * ca + (Y - oy) * sa, -(X - ox) * sa + (Y - oy) * ca; w = .118 + .44 * np.maximum(u, 0); b = sm(1.0, .55, np.abs(v) / w) * (u > 0) * np.exp(-np.maximum(u, 0) / .60); s.lay(sm(0, .10, b), ramp(b ** .8, "#171C38", "#5A3410", "#C9821C", "#FFD04A", "#FFF6C8"), .97); s.lay(np.exp(-(u ** 2 + (v * 1.0) ** 2) / .03), "#FFE9A0", .6)
    t = np.linspace(0, 1, 2); head = np.maximum(np.maximum(np.abs(v) - (.072 + .052 * sm(-.17, -.02, u)), -u - .185), u - .0); body = np.maximum(np.abs(v) - .066, np.maximum(u + .185, -u - .52)); cap = np.maximum(np.abs(v) - .073, np.maximum(u + .50, -u - .60)); al = un([head, body, cap]); s.shadow(al, .020, .020, .6); m = ("#FFB59A", "#F0583A", "#C2301A", "#6E1408"); s.lay(aa(body), ramp(v / .132 + .5, *m)); s.lay(aa(un([head, cap])), ramp(v / .24 + .5, "#8C959D", "#FFFFFF", "#A4ADB5", "#4B545C")); [s.lay(aa(np.maximum(body, np.abs(u + .225 + .024 * k) - .005)), "#6E1408", .75) for k in range(5)]; [s.lay(aa(np.maximum(cap, np.abs(u + .52 + .018 * k) - .004)), "#4B545C", .8) for k in range(4)]; rim = np.maximum(np.abs(v) - .132, np.abs(u + .012) - .020); s.lay(aa(rim), ramp(v / .264 + .5, "#B9C2CA", "#FFFFFF", "#8C959D")); s.lay(aa(np.hypot((u - .008) / .030, v / .118) * .1 - .1), "#FFFFFF")
    k = np.maximum(np.abs(v + .012) - .021, np.abs(u + .400) - .052); s.lay(aa(k - .006), "#6E1408"); s.lay(aa(k), ramp((u + .45) / .1, "#3A4048", "#15181C")); return s.done()


def compass():
    s = Sq("#5A3318"); wood(s, np.ones((N, N)), 0, 1, "#8A5228", "#4A2710", o=.12); c = (.5, .5); t = np.arctan2(Y - .5, X - .5); d = circ(*c, .425); s.shadow(d, .022, .022, .7); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#8A5E17", "#FFF0BE")); s.lay(aa(circ(*c, .375)), "#4A2E08"); s.lay(aa(circ(*c, .366)), ramp(rad(.45, .42, .5), "#FFFBEC", "#E9DBB6"))
    for k in range(72): a = np.radians(5 * k); r0 = .305 if k % 18 == 0 else (.322 if k % 6 == 0 else .336); s.lay(aa(seg(.5 + r0 * np.cos(a), .5 + r0 * np.sin(a), .5 + .350 * np.cos(a), .5 + .350 * np.sin(a), .006 if k % 18 == 0 else .0022)), "#4A2E12")
    for k in range(8):
        a = np.pi / 4 * k; l = .255 if k % 2 == 0 else .165; w = .042
        for sd, col in ((1, "#2A6E8C"), (-1, "#9CC6D4")): s.lay(aa(poly((.5, .5), (.5 + w * np.cos(a + sd * np.pi / 4) * 1.2, .5 + w * np.sin(a + sd * np.pi / 4) * 1.2), (.5 + l * np.cos(a), .5 + l * np.sin(a)))), col, .9 if k % 2 == 0 else .6)
    a = -1.05; n = lambda sg: poly((.5 + .285 * sg * np.cos(a), .5 + .285 * sg * np.sin(a)), (.5 - .036 * np.sin(a), .5 + .036 * np.cos(a)), (.5 + .036 * np.sin(a), .5 - .036 * np.cos(a))); s.shadow(np.minimum(n(1), n(-1)), .022, .012, .5); sd = -(X - .5) * np.sin(a) + (Y - .5) * np.cos(a); s.lay(aa(n(1)), np.where((sd > 0)[..., None], rgb("#B3170F"), rgb("#F0503C"))); s.lay(aa(n(-1)), np.where((sd > 0)[..., None], rgb("#3A4148"), rgb("#6C757E"))); metal(s, circ(*c, .030), .5, .06, "#FFF3C6", "#D9AE4B", "#8A5E17"); s.lay(aa(np.maximum(circ(*c, .355), circ(.40, .20, .43))), "#FFFFFF", .22); return s.done()


def scanner():
    s = Sq(ramp(Y, "#36404A", "#1B2026")); g = box(.5, .5, .425, .425, .050); s.lay(aa(g - .010), ramp(Y, "#14171A", "#8F99A3")); s.lay(aa(g), ramp(Y, "#16323A", "#0A1A20")); p = box(.5, .5, .295, .375, .008, .05); s.shadow(p, .010, .014, .6); s.lay(aa(p), ramp(Y, "#FFFFFF", "#F1EEE6")); ca, sa = np.cos(.05), np.sin(.05); u, v = (X - .5) * ca + (Y - .5) * sa, -(X - .5) * sa + (Y - .5) * ca; R = lambda x, y, w, h: np.maximum(np.abs(u - x) - w, np.abs(v - y) - h); im = R(-.115, -.195, .125, .110); s.lay(aa(im), ramp((v + .3) / .22, "#4FA6DC", "#D3ECF5")); s.lay(aa(np.maximum(im, -(v + .150 + .025 * np.sin(u * 28)))), "#4E9A46"); s.lay(aa(np.maximum(im, np.hypot(u + .06, v + .245) - .025)), "#FFD24A")
    [s.lay(aa(R(.130 - (.100 - w), y, w, .008)), "#8A929A") for y, w in ((-.285, .1), (-.245, .1), (-.205, .1), (-.165, .1), (-.125, .07))]; [s.lay(aa(R(-.0 - (.235 - w), y, w, .008)), "#8A929A") for y, w in ((-.045, .235), (-.005, .235), (.035, .235), (.075, .20), (.150, .235), (.190, .235), (.230, .235), (.270, .235), (.310, .12))]
    y0 = .565; m = aa(g); s.lay(m * (Y > y0) * .62, "#06222B"); s.lay(m * np.exp(-np.maximum(y0 - Y, 0) / .10) * (Y < y0), "#7DF5E0", .60); s.lay(m * np.exp(-((Y - y0) / .045) ** 2), "#4FF0DA", .85); s.lay(m * np.exp(-((Y - y0) / .013) ** 2), "#FFFFFF"); s.lay(aa(np.maximum(g, X + Y * .9 - .62)), "#FFFFFF", .13); return s.done()


def passwords():
    s = Sq(ramp(Y, "#6B3FB8", "#3A1C78")); s.mul(1 + .06 * noise(14, 1.3, 1.3)); s.lay(np.exp(-((X - .4) ** 2 + (Y - .3) ** 2) / .12), "#A983F0", .4); a = .785; ca, sa = np.cos(a), np.sin(a); u, v = (X - .335) * ca + (Y - .335) * sa, -(X - .335) * sa + (Y - .335) * ca; bow = un([np.hypot(u - .115 * np.cos(q), v - .115 * np.sin(q)) - .100 for q in (np.pi / 2, np.pi, -np.pi / 2)] + [np.hypot(u, v) - .11]); hol = un([np.hypot(u - .115 * np.cos(q), v - .115 * np.sin(q)) - .054 for q in (np.pi / 2, np.pi, -np.pi / 2)]); bow = np.maximum(bow, -hol); R = lambda x, y, w, h: np.maximum(np.abs(u - x) - w, np.abs(v - y) - h); sh = R(.32, 0, .27, .033); col = un([R(.135, 0, .016, .058), R(.175, 0, .011, .048), R(.590, 0, .014, .040)]); bit = np.maximum(R(.515, .085, .062, .080), -un([R(.515, .13, .012, .042), R(.47, .165, .012, .02), R(.56, .10, .02, .012)])); k = un([bow, sh, col, bit]); s.shadow(k, .034, .024, .6)
    G = ("#FFF6CC", "#F0C452", "#B57F1E", "#7E5210"); s.lay(aa(k), ramp((v + .2) / .4, *G)); s.lay(aa(sh), ramp(v / .066 + .5, *G)); s.lay(aa(col), ramp(v / .11 + .5, *G)); s.lay(aa(np.maximum(np.abs(k + .010) - .0045, 0 * k)) * sm(.1, -.1, v), "#FFFDEB", .75); s.lay(aa(np.abs(k) - .002), "#5E3A08", .5); return s.done()


def security():
    br = noise(5, 90, .8); s = Sq(ramp(Y, "#2F86AC", "#124A6B")); s.mul(1 + .035 * br); d = box(.5, .5, .415, .415, .075); s.lay(aa(d - .014), "#0F2029"); s.lay(aa(d), ramp((Y - .08) / .84, "#86CBE6", "#2B7CA6") * (1 + .035 * br)[..., None]); s.lay(aa(np.abs(d + .006) - .003) * sm(.5, .1, Y), "#FFFFFF", .8); s.lay(aa(np.abs(d + .050) - .003), "#23404D", .8); s.lay(aa(np.abs(d + .055) - .002), "#FFFFFF", .35)
    for x in (.155, .845):
        for y in (.155, .845): metal(s, circ(x, y, .023), y, .046)
    t = np.arctan2(Y - .5, X - .42); c = circ(.42, .5, .225); s.shadow(c, .020, .018, .65); s.lay(aa(c), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#7F8890", "#FFFFFF")); s.lay(aa(circ(.42, .5, .200)), ramp(Y, "#23282D", "#0C0E10"))
    for k in range(50): a = 2 * np.pi * k / 50; r0 = .150 if k % 5 == 0 else .168; s.lay(aa(seg(.42 + r0 * np.cos(a), .5 + r0 * np.sin(a), .42 + .186 * np.cos(a), .5 + .186 * np.sin(a), .0045 if k % 5 == 0 else .002)), "#FFFFFF")
    kn = circ(.42, .5, .115) + .005 * np.sin(t * 26); s.shadow(kn, .014, .012, .7); s.lay(aa(kn), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#6F7880", "#FFFFFF")); s.lay(aa(circ(.42, .5, .078)), ramp((Y - .42) / .16, "#C9D0D6", "#FFFFFF")); s.lay(aa(box(.42, .428, .007, .034, .004)), "#D3281C"); s.lay(aa(poly((.42, .322), (.403, .286), (.437, .286))), "#D3281C")
    h = np.minimum(box(.765, .5, .026, .155, .024), circ(.765, .5, .045)); s.shadow(h, .024, .016, .6); metal(s, h, .5, .30, "#FFF6CC", "#E9BE4E", "#9A6A18"); return s.done()


def assistant():
    s = Sq(ramp(Y, "#A92C3E", "#5E0F20")); s.lay(np.exp(-((X - .5) ** 2 + (Y - .35) ** 2) / .10), "#F07A6C", .45); [s.lay(aa(np.abs((X * 8) % 1 - .5) * .125 - .004), "#FFFFFF", .05)]; wood(s, aa(.735 - Y), .73, 1, "#B9743A", "#5E3212"); s.lay(aa(np.abs(Y - .739) - .004), "#FFD9A6", .8); s.lay(blur(aa((np.hypot((X - .5) / .39, (Y - .845) / .045) - 1) * .06), .014), "#000000", .6); b = box(.5, .790, .375, .038, .030); s.lay(aa(b), ramp((Y - .75) / .08, "#4B5058", "#15171A")); s.lay(aa(np.maximum(np.abs(b + .004) - .002, Y - .775)), "#FFFFFF", .6)
    dm = np.maximum(np.hypot(X - .5, (Y - .745) * .86) - .325, Y - .735); rim = box(.5, .738, .345, .017, .015); u = (X - .5) / .33; s.lay(aa(dm), ramp(np.clip(u * .5 + .5, 0, 1), "#8A5A12", "#F7D778", "#FFF3BE", "#DDA938", "#A87420", "#F0C860", "#7A4C0C")); s.lay(aa(dm) * sm(.55, .74, Y), "#7A4C0C", .45); s.lay(aa(dm) * np.exp(-(((X - .385) / .055) ** 2 + ((Y - .505) / .075) ** 2)), "#FFFFFF", .85); s.lay(aa(rim), ramp((Y - .721) / .034, "#FFF6CC", "#D9A63A", "#7E5210")); k = box(.5, .335, .020, .040, .004); s.lay(aa(k), ramp((X - .48) / .04, "#8A5A12", "#FFF3BE", "#8A5A12")); q = box(.5, .290, .060, .023, .020); s.lay(aa(q), ramp((Y - .267) / .046, "#FFF9DC", "#E0AC3C", "#8A5A12"))
    for a in (-.62, 0, .62): s.lay(aa(seg(.5 + .115 * np.sin(a), .270 - .115 * np.cos(a) + .02, .5 + .185 * np.sin(a), .270 - .185 * np.cos(a) + .02, .010)), "#FFE9A8")
    return s.done()


def search():
    def pat(x, y):
        i, j = np.floor(x * 5.5), np.floor(y * 5.5); u, v = x * 5.5 - i - .5, y * 5.5 - j - .5; C = np.array([rgb(h) for h in ("#E8574A", "#F2A93B", "#4FAF6A", "#3E8FD0", "#8A5CC0")]); k = ((i * 2 + j * 3) % 5).astype(int); d = np.where((i + j) % 2 == 0, np.hypot(u, v) - .30, np.maximum(np.abs(u), np.abs(v)) - .26); a = np.clip(.5 - d * N / 5.5 / 1.5, 0, 1)[..., None]; return ramp(y, "#FBF7EC", "#E6DEC9") * (1 - a) + C[k] * a
    s = Sq(pat(X, Y)); s.mul(1 + .012 * noise(2, 1.3, 1.3)); cx, cy, r = .415, .405, .275; a = .785; h = box(cx + .47 * np.cos(a), cy + .47 * np.sin(a), .150, .046, .038, a); f = box(cx + .315 * np.cos(a), cy + .315 * np.sin(a), .040, .031, .008, a); c = circ(cx, cy, r + .035); s.shadow(un([h, f, c]), .034, .024, .55); q = np.hypot(X - cx, Y - cy) / r; z = .46 + .22 * np.clip(q, 0, 1) ** 3; s.lay(aa(circ(cx, cy, r + .01)), pat(.455 + (X - cx) * z, .455 + (Y - cy) * z)); s.lay(aa(circ(cx, cy, r)) * sm(.72, 1, q), "#1F3F5E", .35); s.lay(aa(np.maximum(circ(cx, cy, r - .012), circ(cx - .09, cy - .20, .26))), "#FFFFFF", .38)
    t = np.arctan2(Y - cy, X - cx); s.lay(aa(np.abs(circ(cx, cy, r + .015)) - .021), ramp(.5 + .5 * np.cos(2 * (t + .8)), "#7F8890", "#FFFFFF")); s.lay(aa(np.abs(circ(cx, cy, r - .006)) - .002), "#3A434B", .7); w = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a); s.lay(aa(f), ramp(w / .062 + .5, "#8C959D", "#FFFFFF", "#6B757D")); s.lay(aa(h), ramp(w / .092 + .5, "#4A4F56", "#8A929A", "#23262A", "#0C0D0F")); return s.done()


def heart(cx, cy, k): return poly(*[(cx + k * 16 * np.sin(a) ** 3, cy - k * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))) for a in np.linspace(0, 2 * np.pi, 60)[:-1]])


def frame(x, y, a): ca, sa = np.cos(a), np.sin(a); return (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca
R = lambda u, v, x, y, w, h, r=0.: np.hypot(np.maximum(np.abs(u - x) - w + r, 0), np.maximum(np.abs(v - y) - h + r, 0)) + np.minimum(np.maximum(np.abs(u - x) - w + r, np.abs(v - y) - h + r), 0) - r


def downloads():
    s = Sq(ramp(Y, "#6FC4F5", "#1C7FD6", "#0A3F86")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#6FD0FF", .55); a = np.minimum(box(.5, .305, .072, .150, .010), poly((.275, .425), (.725, .425), (.5, .650)) - .012); t = np.minimum.reduce([box(.5, .790, .315, .036, .020), box(.215, .715, .034, .110, .020), box(.785, .715, .034, .110, .020)]); al = np.minimum(a, t); s.shadow(al, .016, .014, .45); s.lay(aa(al), ramp((Y - .15) / .67, "#FFFFFF", "#FFFFFF", "#DDE9F5")); return s.gloss(.36).done()


def cloud():
    s = Sq(ramp(Y, "#1557B0", "#3F97E2", "#A9DDF5")); s.lay(np.exp(-((X - .80) ** 2 + (Y - .16) ** 2) / .03), "#FFF6CF", .8); s.lay(aa(circ(.80, .16, .070)), "#FFFBE8"); far = noise(8, 90, 14); s.lay(sm(.8, 2.2, far + 1.0 - np.abs(Y - .86) * 6), "#FFFFFF", .8)
    n = noise(71, 13, 11) * .55 + noise(72, 5, 5) * .28 + noise(73, 2, 2) * .12; B = ((.285, .600, .135), (.420, .470, .165), (.590, .420, .185), (.735, .555, .150), (.500, .610, .170), (.20, .665, .085), (.83, .660, .090), (.365, .665, .12), (.65, .665, .12)); d = un([circ(*b) for b in B]); d = np.maximum(d, (Y - .715) * .8) - .012 * n; li = np.zeros((N, N)); w = np.zeros((N, N)) + 1e-9
    for x, y, r in B: q = np.hypot(X - x, Y - y) / r; k = np.exp(-(q / .75) ** 4); z = np.sqrt(np.maximum(1 - np.minimum(q, 1) ** 2, 0)); li += k * (.45 * (X - x) / r - .62 * (Y - y) / r + .50 * z); w += k
    li = li / w + .13 * n; m = sm(.012, -.016, d); s.shadow(d, .05, .035, .18); s.lay(m, ramp(np.clip(.30 + .75 * li - 1.15 * (Y - .50), 0, 1), "#7E9DC4", "#BBD0E8", "#F3F8FD", "#FFFFFF", "#FFFFFF"))
    # a folder sits in the cloud, its lower edge sunk into the white
    bk = np.minimum(box(.5, .500, .205, .150, .020), box(.385, .345, .080, .035, .018)); s.shadow(bk, .012, .016, .40); s.lay(aa(bk), ramp((Y - .31) / .34, "#D8402F", "#8E1A12")); pp = box(.505, .455, .178, .130, .006, -.03); s.shadow(pp, .004, .006, .35); s.lay(aa(pp), ramp((Y - .32) / .2, "#FFFFFF", "#EEF2F5")); [s.lay(aa(box(.49 + q, y, w, .0055, .002, -.03)), "#8FA6BC") for y, w, q in ((.355, .125, 0), (.382, .105, -.02))]
    fr = np.maximum(np.abs(X - .5) - .222 + .05 * (Y - .42), np.abs(Y - .540) - .128) - .010; s.shadow(fr, -.006, .010, .35); s.lay(aa(fr), ramp((Y - .40) / .27, "#FF8A72", "#EB4F3A", "#B92A1C")); s.lay(aa(np.maximum(np.abs(fr + .005) - .0025, Y - .45)), "#FFFFFF", .8)
    puff = un([circ(*b) for b in ((.27, .690, .080), (.385, .705, .072), (.50, .690, .078), (.62, .708, .072), (.735, .690, .078))]) - .012 * n; puff = np.maximum(puff, (Y - .735) * .8); s.lay(sm(.012, -.016, puff), ramp(np.clip(.80 - 2.2 * (Y - .62) + .10 * n, 0, 1), "#A9C2DE", "#E6EFF8", "#FFFFFF")); return s.done()


def home():
    s = Sq(ramp(Y / .75, "#2F7FD0", "#8CC8F0", "#E8F3E6")); c = noise(8, 60, 14); s.lay(sm(.7, 2.1, c + .9 - np.abs(Y - .22) * 5), "#FFFFFF", .85); g = .745 + .025 * np.sin(X * 5 + 1) - Y; s.lay(aa(g), ramp((Y - .73) / .27, "#7CBF45", "#3D7F27") * (1 + .08 * noise(20, 4, 2))[..., None]); s.lay(blur(aa((np.hypot((X - .5) / .40, (Y - .835) / .035) - 1) * .05), .014), "#17380F", .6)
    ch = box(.690, .300, .043, .105, .004); s.lay(aa(ch), ramp((X - .65) / .09, "#C5603C", "#8A3A20")); s.lay(aa(box(.690, .200, .055, .016, .004)), "#E9DCC4"); w = np.maximum(box(.5, .640, .300, .195, .004), -9); gb = poly((.5, .215), (.80, .47), (.20, .47)); wl = np.minimum(w, gb); s.lay(aa(wl), ramp((Y - .25) / .58, "#FFF6DF", "#EFDDB6")); [s.lay(aa(np.maximum(wl, np.abs(Y - .44 - .044 * k) - .0014)), "#C9AE7B", .7) for k in range(9)]; rf = np.minimum(seg(.5, .205, .870, .515, .036), seg(.5, .205, .130, .515, .036)); s.shadow(rf, .024, .014, .5); s.lay(aa(rf), ramp((Y - .17) / .38, "#F2644A", "#A9281A")); s.lay(aa(np.maximum(np.abs(rf + .008) - .003, Y - .53)) * (rf < -.004), "#FFC2AE", .5)
    d = np.maximum(box(.5, .725, .072, .110, .02), -9); s.lay(aa(d - .014), "#FFFFFF"); s.lay(aa(d), ramp((X - .43) / .14, "#2C7FB5", "#195A87")); s.lay(aa(circ(.545, .735, .010)), "#FFD24A")
    for x in (.310, .690): q = box(x, .640, .062, .068, .006); s.lay(aa(q - .013), "#FFFFFF"); s.lay(aa(q), ramp((Y - .57) / .14, "#FFF0A8", "#FFC34A")); s.lay(aa(np.minimum(np.abs(X - x), np.abs(Y - .640)) - .005) * aa(q), "#FFFFFF"); f = box(x, .727, .078, .017, .006); s.lay(aa(f), "#8A4E24"); [s.lay(aa(circ(x + .026 * k, .706 - .004 * (k % 2), .017)), "#E8465A" if k % 2 else "#FF9AB0") for k in (-2, -1, 0, 1, 2)]
    s.lay(aa(circ(.5, .375, .046) - .010), "#FFFFFF"); s.lay(aa(circ(.5, .375, .046)), "#4E8FC0"); s.lay(aa(np.maximum(poly((.455, .83), (.545, .83), (.640, 1.02), (.36, 1.02)), .83 - Y)), ramp((Y - .83) / .17, "#E6D9BE", "#BFAE8C")); return s.done()


def people():
    s = Sq(ramp(Y, "#C6DE5A", "#7FAE1E", "#3F6A0A")); s.lay(np.exp(-((X - .5) ** 2 + (Y - 1.05) ** 2) / .12), "#D8F07A", .5)
    def p(x, y, k): return np.minimum(np.hypot((X - x) * 1.06, Y - y) - .098 * k, np.maximum(box(x, y + .30 * k, .185 * k, .180 * k, .125 * k), Y - y - .345 * k))
    for x, y, k, c0, c1 in ((.285, .375, .86, "#EAF3C4", "#CFE096"), (.715, .375, .86, "#EAF3C4", "#CFE096"), (.5, .415, 1.06, "#FFFFFF", "#F3F8E2")): d = p(x, y, k); s.shadow(d, .010, .014, .5); s.lay(aa(d), ramp((Y - y + .1) / .5, c0, c1))
    return s.gloss(.34).done()


def pets():
    s = Sq(ramp(Y / .8, "#63B7E8", "#D5EEF6")); gr = noise(20, 4, 2); s.lay(aa(.70 - Y), ramp((Y - .7) / .3, "#86C94C", "#3F8A2A") * (1 + .08 * gr)[..., None]); s.lay(blur(aa((np.hypot((X - .5) / .36, (Y - .865) / .045) - 1) * .05), .014), "#17380F", .55); w = np.minimum(box(.5, .655, .300, .205, .006), poly((.5, .235), (.80, .50), (.20, .50))); wood(s, aa(w), .3, .86, "#E9A55C", "#B9702F", o=.09); [s.lay(aa(np.maximum(w, np.abs(Y - .39 - .078 * k) - .0022)), "#7E4718", .8) for k in range(7)]
    dr = np.minimum(circ(.5, .610, .132), box(.5, .735, .132, .125, 0)); s.lay(aa(dr - .018), "#FFF1D2"); s.lay(aa(dr), ramp((Y - .48) / .38, "#1F0F06", "#4A2A14")); rf = np.minimum(seg(.5, .205, .865, .525, .034), seg(.5, .205, .135, .525, .034)); s.shadow(rf, .022, .014, .5); s.lay(aa(rf), ramp((Y - .17) / .38, "#3FA7DC", "#12608F")); pl = box(.5, .405, .085, .036, .012); s.shadow(pl, .006, .006, .5); s.lay(aa(pl), "#FFF6E0"); b = np.minimum(seg(.462, .405, .538, .405, .009), un([circ(.5 + q * .040, .405 + z * .010, .013) for q in (-1, 1) for z in (-1, 1)])); s.lay(aa(b), "#C2482C")
    bw = np.maximum(np.abs(X - .745) - .105 - .22 * (Y - .85), np.abs(Y - .860) - .050) - .010; s.shadow(bw, .010, .012, .5); s.lay(aa(np.hypot((X - .745) / .098, (Y - .812) / .030) * .03 - .03), "#8A4A1E"); s.lay(aa(np.maximum(np.hypot((X - .745) / .085, (Y - .800) / .034) * .03 - .03, Y - .82)), ramp(noise(24, 7, 7) * .25 + .5, "#7E4417", "#C98242")); s.lay(aa(bw), ramp((Y - .8) / .12, "#FF6A54", "#B51D12")); s.lay(aa(np.maximum(bw, np.abs(Y - .824) - .006)), "#FFFFFF", .5); return s.done()


def plants():
    s = Sq(ramp(Y, "#DDF3F2", "#9FD6D8", "#63AEB8")); wood(s, aa(.84 - Y), .84, 1, "#E9B77A", "#A9703A"); s.lay(aa(np.abs(Y - .843) - .003), "#FFF0D2", .8); s.lay(blur(aa((np.hypot((X - .5) / .25, (Y - .895) / .030) - 1) * .05), .012), "#4A2A10", .6)
    def leaf(x0, y0, a, L, W, c0, c1): u, v = frame(x0, y0, a); u = u / L; v = v + .10 * L * np.sin(np.clip(u, 0, 1) * np.pi); d = np.maximum(np.abs(v) - W * np.sin(np.clip(u, 0, 1) ** .75 * np.pi) ** .85, np.maximum(-u, u - 1) * L); s.shadow(d, .010, .012, .30); s.lay(aa(d), np.where((v > 0)[..., None], ramp(u, c1, c1), ramp(u, c0, c0)) * (1.10 - .25 * np.clip(1 - u, 0, 1))[..., None]); s.lay(aa(np.maximum(np.abs(v) - .0035, d)), "#DFF5B8", .9); s.lay(aa(np.maximum(np.abs(((u - np.abs(v) * 2.6 / 1) * 8) % 1 - .5) * L / 8 - .0014, d)), "#DFF5B8", .45)
    for q in ((-2.70, .37, .070), (-.44, .37, .070), (-2.25, .44, .078), (-.89, .44, .078), (-1.88, .47, .080), (-1.24, .49, .080)): leaf(.5, .600, *q, "#6CC04A", "#2F8A33")
    p = np.maximum(np.abs(X - .5) - (.205 - .25 * (Y - .60)), np.abs(Y - .745) - .145) - .006; s.shadow(p, .010, .012, .4); s.lay(aa(p), ramp((X - .29) / .42, "#F29A66", "#E0703A", "#9A3E16")); r = box(.5, .618, .238, .046, .012); s.shadow(r, .014, .012, .5); s.lay(aa(r), ramp((X - .26) / .48, "#FFB585", "#EA7D45", "#A9481C")); s.lay(aa(np.maximum(np.abs(r + .004) - .002, Y - .60)), "#FFFFFF", .6); return s.done()


def sleep():
    s = Sq(ramp(Y, "#0C1440", "#27357E", "#6C6BB5")); T = np.random.default_rng(6)
    for i in range(46):
        x, y, r = T.uniform(.03, .97), T.uniform(.03, .66), T.choice([.0028, .0040, .0062], p=[.6, .28, .12]); q = T.uniform(.5, 1)
        if np.hypot(x - .5, y - .385) < .275: continue
        s.lay(aa(circ(x, y, r)), "#FFFFFF", q); s.lay(np.exp(-(circ(x, y, 0) / (3 * r)) ** 2), "#BFD0FF", .25)
    m = np.maximum(circ(.50, .385, .245), -circ(.605, .320, .215)); s.lay(np.exp(-np.maximum(m, 0) / .06), "#FFE9A8", .45); s.lay(aa(m), ramp((X - .25) / .45, "#FFF8DC", "#FFE08A", "#F2BC4A") * (1 + .025 * noise(26, 12, 12))[..., None])
    for y0, a, c0, c1, k in ((.765, .035, "#5B62B0", "#3B4290", 0), (.835, .045, "#3A3F86", "#1C2158", 2.2)): h = y0 + a * np.sin(X * 6 + k) - Y; s.lay(aa(h), ramp((Y - y0) / .25, c0, c1))
    b = np.minimum(box(.700, .795, .062, .046, .002), poly((.700, .690), (.785, .760), (.615, .760))); s.lay(aa(b), "#14183F"); s.lay(aa(box(.700, .795, .019, .019, .002)), "#FFD25C"); s.lay(np.exp(-(circ(.7, .795, 0) / .05) ** 2), "#FFD25C", .5); return s.done()


def calm():
    s = Sq(ramp(Y, "#0F5F6E", "#2A95A0", "#0D5868")); d = np.hypot(X - .5, (Y - .660) / .42); s.mul(1 + .13 * np.sin(d * 78) * np.exp(-d / .34)); s.lay(sm(.65, 1.7, noise(8, 60, 9)) * .25, "#CFF5F0")
    for x, y, r, a in ((.175, .815, .115, .6), (.840, .770, .125, 2.6), (.79, .175, .085, 3.6)): u, v = X - x, (Y - y) / .55; q = np.hypot(u, v) - r; t = np.arctan2(v, u); w = np.abs((t - a + np.pi) % (2 * np.pi) - np.pi); p = np.maximum(q, -(w - .16) * .1); s.shadow(p, .012, .012, .45); s.lay(aa(p), ramp((Y - y) / .14 + .5, "#8AD06A", "#3B8F45")); s.lay(aa(p) * np.exp(-((np.abs(np.sin(t * 5)) * np.hypot(u, v)) / .004) ** 2), "#D8F5B8", .4)
    def pet(a, L, W, c0, c1, y0=.665): u, v = frame(.5, y0, a); u = u / L; d = np.maximum(np.abs(v) - W * np.sin(np.clip(u, 0, 1) ** .85 * np.pi) ** .8, np.maximum(-u, u - 1) * L); s.shadow(d, .004, .010, .28); s.lay(aa(d), ramp(np.clip(u, 0, 1), c1, c0, "#FFFFFF") * (1 - .05 * np.exp(-(v / .004) ** 2))[..., None]); s.lay(aa(np.abs(d + .002) - .0016), "#FFFFFF", .7)
    for L, W, As, c0, c1 in ((.335, .062, (.06, .42, .80, 1.18, 1.57), "#F7A6CB", "#D6568F"), (.330, .066, (.24, .62, 1.0, 1.38), "#FBC2DB", "#E0719F"), (.275, .064, (.60, 1.05, 1.57), "#FDD8E8", "#EA8AB2")):
        for a in As:
            for q in ({a, np.pi - a}): pet(-q, L, W, c0, c1)
    s.lay(np.exp(-(np.hypot(X - .5, (Y - .655) * 1.6) / .055) ** 2), "#FFE58A", .9); return s.done()


def sports():
    n = noise(20, 4, 2); st = np.floor(X * 5) % 2; s = Sq(ramp(st, "#5DB548", "#46983A") * (1.12 - .35 * Y)[..., None]); s.mul(1 + .09 * n + .05 * noise(27, 1.2, 4)); s.lay(aa(np.abs(Y - .735) - .017) * np.clip(.85 + .15 * n, 0, 1), "#FFFFFF", .92); cx, cy, r = .5, .47, .325; s.lay(blur(aa((np.hypot((X - cx - .02) / .30, (Y - .800) / .055) - 1) * .06), .016), "#0E2E0B", .7); u, v = (X - cx) / r, (Y - cy) / r; z = np.sqrt(np.maximum(1 - u * u - v * v, 0)); m = aa(circ(cx, cy, r)); f = (1 + 5 ** .5) / 2
    V = np.array([(a * p, b * q, 0) for a in (-1, 1) for b in (-1, 1) for p, q in ((1, f),)]); I = np.array([(0, a, b * f) for a in (-1, 1) for b in (-1, 1)] + [(a, b * f, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * f, 0, a) for a in (-1, 1) for b in (-1, 1)]) / np.hypot(1, f)
    ax, ay = .42, .55; Rm = np.array([[np.cos(ay), 0, np.sin(ay)], [0, 1, 0], [-np.sin(ay), 0, np.cos(ay)]]) @ np.array([[1, 0, 0], [0, np.cos(ax), -np.sin(ax)], [0, np.sin(ax), np.cos(ax)]]); I = I @ Rm.T; P = np.stack([u, v, z], -1); D = P @ I.T; o = np.argsort(-D, -1); d1 = np.take_along_axis(D, o[..., :1], -1)[..., 0]; d2 = np.take_along_axis(D, o[..., 1:2], -1)[..., 0]; d3 = np.take_along_axis(D, o[..., 2:3], -1)[..., 0]
    C = I[o[..., 0]]; E2 = I[o[..., 1]]; mid = lambda A, B: ((lambda q: (P * q).sum(-1))((2 * A + B) / np.linalg.norm(2 * A + B, axis=-1, keepdims=True))); pen = d1 * .8506 * 1.0 - 0; e = (P * (C - E2)).sum(-1); L = 1.0515; pe = e / L - .1755 * 1.0; edge = np.where(True, (P * ((C - E2) / L)).sum(-1), 0); q = d1 * (1 / 1) - (d2 * .5 + .5 * d1) ; black = sm(.355, .372, edge * 1.0 + 0.0 * q); s.lay(m, "#FFFFFF"); s.lay(m * black, "#1E2126"); s.lay(m * (1 - black) * np.exp(-(edge / .014) ** 2), "#4A4F56", .9); li = .42 + .72 * np.clip(-.45 * u - .58 * v + .62 * z, 0, 1); k = 1 + (li - 1) * m; s.mul(k); s.lay(m * np.exp(-(((u + .38) / .22) ** 2 + ((v + .48) / .18) ** 2)), "#FFFFFF", .5); return s.done()


def work():
    l = noise(33, 2.2, 2.2); s = Sq(ramp(Y, "#A9632E", "#6B3614")); s.mul(1 + .09 * np.tanh(l)); s.lay(aa(.165 - Y), ramp((Y - .16) / .1, "#A9632E", "#8A4A1E")); h = np.maximum(np.abs(box(.5, .205, .195, .135, .075)) - .026, Y - .215); s.lay(aa(box(.5, .08, .6, .10)), "#33180A", .9); s.shadow(h, .012, .012, .6); s.lay(aa(h), ramp((Y - .04) / .17, "#C98246", "#7A3F18")); b = .200 - Y; s.shadow(b, -.004, .010, .5); s.lay(aa(b), ramp((Y - .2) / .8, "#B0692F", "#6B3614") * (1 + .09 * np.tanh(l))[..., None]); s.lay(aa(np.abs(b + .004) - .003), "#F0BE86", .7); f = np.maximum(b, Y - .590 + .10 * np.clip(np.abs(X - .5) * 2.1, 0, 1) ** 3); s.shadow(f, .018, .016, .6); s.lay(aa(f), ramp((Y - .2) / .4, "#C27A3C", "#8F4F20") * (1 + .09 * np.tanh(l))[..., None]); s.lay(aa(np.abs(f + .028) - .0034) * (np.sin(X * 150) > -.35) * (Y > .3), "#F4D7A4", .95); s.lay(aa(np.abs(f + .004) - .0025) * (Y > .3), "#5A2C0E", .6)
    e = np.abs(box(.5, .5, .5, .5, 1 / 6) + .035) - .0034; s.lay(aa(e) * (Y > .62) * (np.sin(np.where((X < .1) | (X > .9), Y, X) * 150) > -.35), "#F4D7A4", .95)
    for x in (.275, .725): [metal(s, box(x + q * .045, .218, .013, .030, .006), .218, .06, "#FFF3C6", "#D9AE4B", "#8A5E17") for q in (0,)]
    c = box(.5, .590, .100, .082, .020); s.shadow(c, .014, .012, .6); metal(s, c, .590, .164, "#FFF6CC", "#E3B648", "#96691C"); s.lay(aa(np.abs(c + .016) - .0022), "#7A5210", .6); k = np.minimum(circ(.5, .575, .019), poly((.490, .580), (.510, .580), (.517, .627), (.483, .627))); s.lay(aa(k), "#2E1A06"); return s.done()


def gifts():
    dots = np.hypot((X * 7 + .5 * (np.floor(Y * 7) % 2)) % 1 - .5, (Y * 7) % 1 - .5) / 7 - .020; s = Sq(ramp(Y, "#35B7A9", "#0F7E7C")); s.lay(aa(dots), "#A9F0E2", .7); r = noise(5, 60, 1.0); rib = ("#C61F2C", "#FF6A63", "#F0444A", "#A81422")
    v = box(.5, .5, .085, .6); s.shadow(v, 0, .012, .5); s.lay(aa(v), ramp((X - .415) / .17, *rib)); h = box(.5, .5, .6, .085); s.shadow(h, .008, .012, .5); s.lay(aa(h), ramp((Y - .415) / .17, "#FF7A72", "#F0444A", "#A81422")); [s.lay(aa(np.abs(np.abs(q - .5) - .070) - .003), "#FFD0C8", .6) for q in (X,)]
    for sd in (-1, 1): t = poly((.5, .5), (.5 + sd * .105, .52), (.5 + sd * .275, .800), (.5 + sd * .190, .775), (.5 + sd * .135, .850)); s.shadow(t, .014, .014, .5); s.lay(aa(t), ramp(np.abs(X - .5) / .28, "#8E0F1C", "#F0444A", "#FF7A72"))
    for sd in (-1, 1): u, w = frame(.5 + sd * .185, .405, sd * .42); lo = np.hypot(u / .200, w / (.128 * (.62 + .38 * np.clip(.5 + sd * u / .36, 0, 1)))) - 1; s.shadow(lo * .14, .020, .016, .55); s.lay(aa(lo * .14), ramp(w / .25 + .5, "#FF8E84", "#F0444A", "#A81422")); hl = np.hypot((u - sd * .035) / .115, w / .055) - 1; s.lay(aa(hl * .08), ramp(w / .11 + .5, "#6E0A14", "#B51D2A"))
    k = box(.5, .475, .072, .062, .032); s.shadow(k, .012, .010, .6); s.lay(aa(k), ramp((X - .43) / .14, "#D32C38", "#FF8078", "#D32C38", "#A81422")); return s.done()


def tasks():
    s = Sq("#A9652F"); wood(s, np.ones((N, N)), 0, 1, "#C48448", "#87501F", o=.10); p = box(.5, .555, .365, .410, .012)
    for o in (.012, .006, 0): q = box(.5 + o * .6, .555 + o, .365, .410, .010); s.shadow(q, .006, .010, .4); s.lay(aa(q), ramp(Y, "#FFFFFF", "#F0ECE0"))
    c = np.minimum(box(.5, .150, .180, .050, .020), circ(.5, .095, .058)); s.shadow(c, .014, .012, .55); metal(s, c, .13, .20, "#FFFFFF", "#C3CAD1", "#E9EDF0", "#737C85"); s.lay(aa(circ(.5, .090, .026)), "#5A3416")
    for k, y in enumerate((.330, .490, .650, .810)):
        b = box(.255, y, .052, .052, .012); s.lay(aa(b), "#FFFFFF"); s.lay(aa(np.abs(b) - .006), "#4A6A86"); w = (.22, .17, .21, .13)[k]; s.lay(aa(box(.385 + w, y, w, .013, .008)), "#5B6670" if k > 1 else "#A9B2BA")
        if k < 2: m = np.minimum(seg(.222, y - .010, .256, y + .032, .0125), seg(.256, y + .032, .335, y - .072, .0125)); s.lay(aa(m), "#D3281C")
    return s.done()


def meetings():
    s = Sq(ramp(Y / .5, "#EBD9B8", "#D3B98C")); wood(s, np.ones((N, N)), 0, 1, "#B9743A", "#8A4F22", o=.09); f = np.hypot((X - .5) / .335, (Y - .5) / .335) - 1; CH = ("#E8574A", "#F2A93B", "#4FAF6A", "#3E8FD0", "#8A5CC0", "#17A2A0")
    for k, c in enumerate(CH): a = np.pi / 3 * k + np.pi / 6; x, y = .5 + .385 * np.cos(a), .5 + .385 * np.sin(a); d = box(x, y, .072, .100, .040, a); s.shadow(d, .016, .016, .6); s.lay(aa(d), ramp((Y - y) / .2 + .5, c, c) * (1.18 - .36 * np.clip((Y - y) / .2 + .5, 0, 1))[..., None]); b = box(.5 + .447 * np.cos(a), .5 + .447 * np.sin(a), .017, .100, .016, a); s.shadow(b, .006, .006, .5); s.lay(aa(b), rgb(c) * .72)
    t = circ(.5, .5, .310); s.shadow(t, .024, .022, .65); s.lay(aa(t), ramp(Y, "#FFFFFF", "#E4E1D8")); s.lay(aa(np.abs(t + .007) - .003), "#FFFFFF"); s.lay(aa(np.abs(t + .016) - .002), "#B9B3A4", .7)
    for k, c in enumerate(CH):
        a = np.pi / 3 * k + np.pi / 6; x, y = .5 + .205 * np.cos(a), .5 + .205 * np.sin(a); p = box(x, y, .040, .054, .004, a + np.pi / 2 * 0); s.shadow(p, .004, .005, .4); s.lay(aa(p), "#FFFDF4"); u, v = frame(x, y, a); [s.lay(aa(np.maximum(np.abs(u - q) - .0028, np.abs(v) - .036)), "#9AA3AB") for q in (-.018, -.004, .010)]
    m = circ(.5, .5, .062); s.shadow(m, .010, .010, .5); s.lay(aa(m), ramp((Y - .44) / .12, "#8A5A34", "#5A3318")); s.lay(aa(circ(.5, .5, .050)), "#3E8F3A"); [s.lay(aa(circ(.5 + .028 * np.cos(q), .5 + .028 * np.sin(q), .020)), ramp((Y - .45) / .1, "#8AD06A", "#3E8F3A")) for q in np.arange(6) * np.pi / 3]; return s.done()


def travel():
    s = Sq(ramp(Y, "#F6D9A0", "#E3B871")); s.mul(1 + .03 * noise(14, 1.3, 1.3)); h = np.maximum(np.abs(box(.5, .200, .125, .100, .045)) - .021, Y - .24); s.shadow(h, .010, .010, .5); s.lay(aa(h), ramp((Y - .08) / .14, "#8A4E22", "#4E2A0E")); l = noise(33, 2.0, 2.0); b = box(.5, .565, .400, .335, .060); s.shadow(b, .026, .022, .6); s.lay(aa(b), ramp((Y - .23) / .67, "#3F9FB5", "#14596E") * (1 + .06 * np.tanh(l))[..., None]); s.lay(aa(np.maximum(np.abs(b + .006) - .003, Y - .5)), "#FFFFFF", .5)
    for x in (.235, .765): q = np.maximum(np.abs(X - x) - .034, b); s.shadow(np.maximum(q, b), .0, .008, .4); s.lay(aa(q), ramp((X - x) / .068 + .5, "#A9652F", "#C98246", "#7A3F18")); [s.lay(aa(np.maximum(np.abs(np.abs(X - x) - .026) - .0022, b + .01)) * (np.sin(Y * 170) > -.35), "#F4D7A4", .9)]; metal(s, np.maximum(box(x, .385, .046, .034, .008), -box(x, .385, .028, .017, .004)), .385, .068, "#FFF3C6", "#D9AE4B", "#8A5E17")
    for sx in (-1, 1):
        for sy in (-1, 1): cx, cy = .5 + sx * .400, .565 + sy * .335; k = np.maximum(circ(cx, cy, .110), b); s.lay(aa(k), ramp((Y - cy) / .2 + .5, "#C98246", "#7A3F18"))
    def st(d, *c): s.shadow(d, .004, .006, .45); s.lay(aa(d - .012), "#FFFDF4"); s.lay(aa(d), ramp((Y - .3) / .5, *c)) 
    a = circ(.420, .500, .085); st(a, "#FFB23E", "#F0703A"); s.lay(aa(np.maximum(circ(.42, .515, .038), Y - .525)), "#FFF6D0"); s.lay(aa(np.maximum(a + .004, .525 + .006 * np.sin(X * 90) - Y)), "#2C6FB5")
    t = box(.585, .690, .098, .068, .008, -.16); st(t, "#8FD0EC", "#4C9CCB"); s.lay(aa(np.maximum(t, poly((.51, .775), (.575, .655), (.640, .770)))), "#4E6E8A"); s.lay(aa(np.maximum(t, poly((.557, .688), (.575, .655), (.594, .686)))), "#FFFFFF"); g = poly((.605, .375), (.675, .495), (.540, .500)) - .010; st(g, "#7CCB6A", "#2E8F4A"); s.lay(aa(seg(.607, .420, .607, .478, .006)), "#FFFFFF"); s.lay(aa(np.minimum(seg(.607, .440, .588, .425, .005), seg(.607, .455, .628, .438, .005))), "#FFFFFF"); return s.done()


THINGS = {f.__name__: f for f in (phone, mail, files, photos, settings, music, messages, camera, calendar, clock, browser, maps, weather, notes, calculator, contacts, shopping, video, books, news, podcasts, radio, recorder, tv, games, wallet, bank, food, coffee, recipes, flights, car, store, health, train, fitness, translate, school, drawing, tickets, flashlight, compass, scanner, passwords, security, assistant, search, downloads, cloud, home, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings, travel)}


@lru_cache(4)
def whole(job): return THINGS[job]()


def draw(job, px, night=False):
    """The square is a little smaller than the picture, so that the soft edge of the launcher has room round it."""
    k = round(px * .945); im = Image.new("RGBA", (px, px), (0, 0, 0, 0)); im.paste(whole(job).resize((k, k), Image.LANCZOS), ((px - k) // 2,) * 2); return im


STYLE = dict(name="Pocket Gloss", has=tuple(THINGS), draw=draw, halo=.95)
