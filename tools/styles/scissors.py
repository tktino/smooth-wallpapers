"""Clay and Paper: every thing is two or three large pieces of warm paper, cut by hand, and a few strokes of ink that do not quite follow the edge.
At most three colors and ink for one thing. Light comes from the upper left; each piece lies on the one below and throws a small soft shadow.
  python3 -W ignore tools/styles/try.py scissors <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
import icons
from mosaic import soft
from washes import noise

P = dict(ivory="#F0E3CC", oat="#DFCBA9", clay="#C96F4E", terra="#A44C33", olive="#7E8350", blue="#6C8AA3", heather="#B386AE", ocher="#D6A551", ink="#2B211D")
hue = lambda c: np.array([int(P.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
oval = lambda x, y, a, b=None, turn=0, n=72: np.array([(x + a * math.cos(t) * math.cos(turn) - (b or a) * math.sin(t) * math.sin(turn), y + a * math.cos(t) * math.sin(turn) + (b or a) * math.sin(t) * math.cos(turn)) for t in np.linspace(0, 2 * math.pi, n + 1)])
haze = lru_cache(None)(noise)


def lines(d):
    if isinstance(d, np.ndarray): return [d.astype(float)]
    return [np.array(q + q[:1] if shut else q, float) for q, shut in trace(d)]


def even(q, step=.7):
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g = np.linspace(0, l[-1], max(2, int(l[-1] / step)) + 1); return np.c_[np.interp(g, l, q[:, 0]), np.interp(g, l, q[:, 1])]


def turned(d, deg=0, at=(54, 54), size=1., move=(0, 0)):
    """The same outline, turned; as one line or several."""
    c, s = math.cos(math.radians(deg)) * size, math.sin(math.radians(deg)) * size; q = [(q - at) @ np.array([[c, s], [-s, c]]) + at + move for q in lines(d)]; return q[0] if len(q) == 1 else q


def chords(q, much):
    """What scissors leave of a curve: straight snips, never further from it than `much`."""
    keep = [0, len(q) - 1]; todo = [(0, len(q) - 1)]
    if np.hypot(*(q[0] - q[-1])) < 1e-6: m = int(np.hypot(*(q - q[0]).T).argmax()); keep.append(m); todo = [(0, m), (m, len(q) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        v = q[b] - q[a]; w = q[a + 1:b] - q[a]; d = np.abs(w[:, 0] * v[1] - w[:, 1] * v[0]) / (np.hypot(*v) + 1e-9); i = int(d.argmax())
        if d[i] > much: keep.append(a + 1 + i); todo += [(a, a + 1 + i), (a + 1 + i, b)]
    return q[sorted(set(keep))]


@lru_cache(None)
def fibers(n=1300):
    """Long thin hairs in the paper, light (+) and dark (-)."""
    g = np.random.default_rng(5); out = np.zeros((n, n), np.float32)
    for sign, many in ((1, 900), (-1, 420)):
        im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
        for _ in range(many):
            x, y, t, b = *g.uniform(0, n, 2), g.uniform(0, 6.3), g.normal(0, .16); p = [(x, y)]
            for _ in range(int(g.uniform(3, 8))): x += 5 * math.cos(t); y += 5 * math.sin(t); t += b; p.append((x, y))
            d.line(p, fill=int(g.uniform(50, 210)))
        out += sign * soft(np.asarray(im, np.float32) / 255, 0)
    return out


def push(a, x, y):
    """The picture moved by whole points; at the border it goes on as it is."""
    h, w = a.shape; return a[np.clip(np.arange(h) - y, 0, h - 1)[:, None], np.clip(np.arange(w) - x, 0, w - 1)[None]]


class Table:
    """w by h units, k points for one unit, pad units of room on every side."""
    def __init__(s, w=108, h=108, k=8, pad=14, seed=1, tone=1.):
        s.k, s.pad, s.i, s.tone = k, pad, seed, np.asarray(tone, np.float32); s.H, s.W = round((h + 2 * pad) * k), round((w + 2 * pad) * k); s.c = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.fall = np.zeros_like(s.a); s.shine = .42; s.Y, s.X = np.mgrid[0:s.H, 0:s.W].astype(np.float32) / k - pad

    def tex(s, t):
        n = len(t); y, x = (np.arange(s.H) + s.i * 131) % n, (np.arange(s.W) + s.i * 71) % n; return t[y[:, None], x[None]]

    def sway(s, q, much):
        g = np.random.default_rng(s.i * 7 + 1); o = np.zeros_like(q)
        for f_, a in ((.045, .75), (.10, .38), (.19, .05)):
            for j in (0, 1): p = g.uniform(0, 6.3); t = g.uniform(0, 6.3); o[:, j] += a * np.sin((q[:, 0] * math.cos(t) + q[:, 1] * math.sin(t)) * f_ * 2 * math.pi / 1.6 + p)
        return q + o * much

    def cut(s, d, much=.75, snip=.17):
        """Where the piece lies, 0 to 1. A path within another is a hole."""
        m = np.zeros((s.H * 2, s.W * 2), bool)
        for q in ([z for e in d for z in lines(e)] if isinstance(d, list) else lines(d)):
            q = chords(s.sway(even(q), much), snip); im = Image.new("L", (s.W * 2, s.H * 2)); ImageDraw.Draw(im).polygon([((x + s.pad) * s.k * 2, (y + s.pad) * s.k * 2) for x, y in q], fill=255); m ^= np.asarray(im) > 0
        return m.astype(np.float32).reshape(s.H, 2, s.W, 2).mean((1, 3))

    def paper(s, d, c, lift=1., much=.75, snip=.17, grain=1., within=None):
        """One piece of paper, laid on what is there. lift: how far it stands off."""
        s.i += 1; m = s.cut(d, much, snip); m = m if within is None else m * within; k = s.k; r = lambda v: max(1, round(v * k))
        t = .5 + .5 * np.sin((s.X * math.cos(s.i) + s.Y * math.sin(s.i)) * .055 + s.i * 1.7)                    # one end lies closer than the other
        near = push(soft(m, r(.32)), r(.45 * lift), r(.6 * lift)); far = push(soft(m, r(1.25 * lift)), r(1.15 * lift), r(1.7 * lift)); sh = np.clip(.34 * near + (.16 + .26 * t) * far, 0, .62)
        s.c *= 1 - sh[..., None] * np.array([.86, .95, 1.], np.float32); s.fall = np.maximum(s.fall, sh * .62)
        base = hue(c) * s.tone; g = .016 * s.tex(haze(1, 21)) + .017 * s.tex(haze(4, 22)) + .011 * s.tex(haze(38, 23)); p = base * (1 + grain * g)[..., None]; h = s.tex(fibers()) * grain; p = p + (np.where(h > 0, .085, .10) * h)[..., None] * (.35 + base)
        e = max(1, round(.21 * k)); lit = np.clip(m - push(m, e, e), 0, 1); low = np.clip(m - push(m, -e, -e), 0, 1); roll = np.clip(m - push(soft(m, r(.7)), r(.5), r(.5)), 0, 1)
        p = p * (1 - .17 * low + .035 * roll)[..., None] + (lit * s.shine)[..., None] * (np.array([1., .97, .91], np.float32) * s.tone * .96 - p); s.lay(p, m); return m

    def lay(s, p, m):
        a = m + s.a * (1 - m); s.c = np.where(a[..., None] > 1e-4, (p * m[..., None] + s.c * (s.a * (1 - m))[..., None]) / np.maximum(a, 1e-4)[..., None], s.c); s.a = a

    def ink(s, d, w=3.2, dry=.55, press=((0, .72), (.1, 1.1), (.45, .92), (.8, .74), (1, .42)), much=.55, c="ink", rim=0.):
        """One stroke of a round brush: it swells, thins and runs dry. dry: from which part of its length; None for never."""
        s.i += 1; g = np.random.default_rng(s.i)
        for q in ([z for e in d for z in lines(e)] if isinstance(d, list) else lines(d)):
            q = even(s.sway(even(q), much), .9); n = len(q) - 1; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; f_ = l / l[-1]; b = np.interp(np.arange(n + 1), np.arange(0, n + 12, 11), g.normal(0, .10, len(range(0, n + 12, 11)))); W = w / 2 * np.interp(f_, *zip(*press)) * (1 + b); near = np.full((s.H, s.W), 99., np.float32); U, V = np.zeros_like(near), np.full_like(near, 99.); R = float(W.max()) + .8
            for i in range(n):
                p, e = q[i], q[i + 1]; x0, x1, y0, y1 = (int(max(0, min(z, (v + s.pad) * s.k))) for v, z in ((min(p[0], e[0]) - R, s.W), (max(p[0], e[0]) + R, s.W), (min(p[1], e[1]) - R, s.H), (max(p[1], e[1]) + R, s.H)))
                if x1 <= x0 or y1 <= y0: continue
                sl = (slice(y0, y1), slice(x0, x1)); X, Y = s.X[sl], s.Y[sl]; v = e - p; L = np.hypot(*v) + 1e-6; v = v / L; t = (X - p[0]) * v[0] + (Y - p[1]) * v[1]; z = np.clip(t, 0, L); D = np.hypot(X - p[0] - z * v[0], Y - p[1] - z * v[1]) - (W[i] * (1 - z / L) + W[i + 1] * z / L); o = (Y - p[1]) * v[0] - (X - p[0]) * v[1]; b_ = D < near[sl]; near[sl][b_] = D[b_]; U[sl][b_] = (l[i] + z)[b_]; V[sl][b_] = o[b_]
            A, B = haze(1, 31), haze(3, 32); N = len(A); at = lambda t, p, r: t[(np.floor(p) + s.i * 91).astype(int) % N, (np.floor(r) + s.i * 57).astype(int) % N]; hair = (.5 * at(A, V * 8, U * 8 / 24) + .8 * at(B, V * 8, U * 8 / 15)) / .94; T = U / l[-1]
            a = np.clip((-near + min(1, w / 3.2) ** 1.6 * (.075 * s.tex(haze(3, 33)) + .04 * s.tex(haze(1, 34)))) * s.k * .8 + .5, 0, 1)
            if dry is not None: a = a * np.clip((hair + .25 * s.tex(haze(2, 35)) - np.interp(T, [0, dry, 1], [-4.5, -2.5, 1.15])) * 1.9 + .5, 0, 1)
            if rim: s.lay(hue("oat") * np.ones_like(s.c), np.clip((.42 - near) * s.k * .5, 0, 1) * rim * (1 - .5 * T))      # on dark paper a pale line lies round it
            pool = np.clip(1 + near / (w * .22), 0, 1); s.lay(hue(c) * (1 + .05 * hair[..., None].clip(-2, 2)) * (1.10 - .16 * pool)[..., None], a * .965)

    def along(s, d, a, b, move=(0, 0), size=1., turn=0, **k):
        """Ink that goes with a part of an outline, from a to b of its length, but beside it."""
        q = lines(d)[0]; q = even(q, .5); n = len(q) - 1; q = q[(np.arange(round(a * n), round(b * n) + 1)) % n]; s.ink(turned(q, turn, q.mean(0), size, move), **k)

    def picture(s):
        o = s.fall * (1 - s.a); a = s.a + o; c = (s.c * s.a[..., None] + np.array([.14, .09, .07], np.float32) * o[..., None]) / np.maximum(a, 1e-4)[..., None]; return Image.fromarray(np.dstack([np.uint8(np.clip(c, 0, 1) * 255 + .5), np.uint8(np.clip(a, 0, 1) * 255 + .5)]))


# ---- The things. s: the table
def phone(s):                                                # a receiver, laid down
    d = turned("M4 50C4 26 28 16 54 16S104 26 104 50V58C104 65 99 69 92 68L79 66C72 65 69 60 69 53V46C60 42 48 42 39 46V53C39 60 36 65 29 66L16 68C9 69 4 65 4 58Z", -42, (54, 46), 1., (0, 6)); s.paper(d, "clay")
    for x in (6, 72): s.paper(turned(f"M{x} 53L{x + 31} 50L{x + 32} 66Q{x + 16} 73 {x - 1} 68Z", -42, (54, 46), 1., (0, 6)), "oat", .8)
    s.ink(turned("M15 38Q26 25 53 24Q80 24 92 37", -42, (54, 46), 1., (0, 6)), 3.8); c = "M46 97Q54 83 61 94Q66 103 73 92Q79 82 85 91Q90 98 98 89"; s.paper(strip(c, 8.4), "oat", .7, .3); s.ink(c, 3.4, .75, much=.3)


def messages(s):                                             # a letter, folded into a plane
    s.paper("M3 47L105 8L50 66Z", "oat"); s.paper("M50 66L105 8L52 99L43 70Z", "terra", .7); s.paper("M105 8L44 71L74 92Z", "clay", 1.1)
    s.ink("M98 14L49 65", 3.2, .6); s.ink("M13 49L84 20", 2.8, .45); c = "M35 80Q28 92 18 89Q10 87 5 97"; s.paper(strip(c, 8.4), "oat", .7, .3); s.ink(c, 3.2, .7, much=.3)


def camera(s):
    s.paper("M32 34L39 17H69L76 34Z", "clay", .7); s.paper("M10 30Q54 27 98 30Q104 31 104 37V85Q104 92 97 92Q54 95 11 92Q4 92 4 85V37Q4 31 10 30Z", "olive"); s.paper(oval(54, 61, 25), "ivory"); s.paper(oval(54, 61, 14.5), "clay", .6)
    s.ink(oval(55.5, 60, 21, 20.4, .5)[8:70], 3.4, .72); s.ink("M13 41Q22 39 30 40", 3.4, .5); s.ink("M84 42L93 41.6", 5, None); s.ink("M47 58Q48 53 53 51.6", 2.6, .6)


def browser(s):                                              # a globe on its foot
    s.paper("M40 92Q54 86 68 92L76 104H32Z", "clay", .8); s.paper([oval(54, 47, 45), oval(52, 47, 38.6)], "clay", .7); s.paper(oval(53, 47, 36.5), "blue")
    s.paper("M24 34Q32 18 50 16Q58 20 51 28Q56 36 45 41Q42 50 35 47Q30 42 21 44Q20 39 24 34Z", "ivory", .6); s.paper("M57 49Q70 42 82 49Q80 64 69 75Q60 72 61 62Q53 57 57 49Z", "ivory", .6)
    s.ink("M20 57Q52 71 87 55", 3, .55); s.ink("M57 13Q82 44 59 81", 3, .5); s.ink("M41 97Q54 93 66 97", 2.8, .5)


def mail(s):                                                 # a letter, half out of its envelope
    s.paper("M6 46L52 10Q55 8 58 10L102 46V60H6Z", "terra", .7); s.paper("M19 22L88 19L90 84H20Z", "oat", .9); s.paper("M5 45L54 76L103 45Q104 72 102 97Q54 100 6 97Q4 72 5 45Z", "clay")
    s.ink("M30 33Q50 30 76 31.4", 3.4, .6); s.ink("M31 44Q46 41 62 43", 3.2, .5); s.ink("M10 93L43 70", 3.2, .5); s.ink("M97 91L66 71", 3.2, .5)


def photos(s):                                               # a print with a white border
    t = lambda d: turned(d, -5); s.paper(t("M6 14L102 13L101 96L7 97Z"), "oat"); s.paper(t("M15 22H93V80H15Z"), "blue", .45); s.paper(t(oval(68, 42, 11.5)), "ivory", .7)
    s.paper(t("M15 64Q30 44 45 52Q58 60 69 62Q82 62 93 54V81H15Z"), "clay", .8); s.ink(t("M18 58Q32 41 47 50Q60 59 73 60Q82 60 90 53"), 3.2, .6); s.ink(t("M61 40Q68 37 76 41"), 2.6, .5)


def calendar(s):                                             # a pad on the wall, the seventh
    s.paper("M10 20H98L99 98Q54 101 9 98Z", "oat", .8); s.paper("M12 18L97 19L95 88Q93 95 86 96L11 95Z", "ivory", .8); s.paper("M9 13Q54 10 99 13L98 38Q54 36 10 38Z", "clay")
    s.ink("M38 51Q54 47 70 50Q58 65 51 85", 7, .75, much=.4); s.ink("M31 20Q27 6 33 5Q39 6 36 20", 3.2, None); s.ink("M73 20Q69 6 75 5Q81 6 78 20", 3.2, None); s.ink("M18 32Q48 29 88 32", 2.8, .45)


def music(s):                                                # two notes under one beam
    s.paper("M33 22L95 6L95 80L85 81L85 34L43 44L43 92L33 92Z", "heather"); s.paper(oval(27, 88, 18.5, 13.6, -.3), "clay"); s.paper(oval(79, 77, 18.5, 13.6, -.3), "clay")
    s.ink("M39 25L89 13", 3.6, .55); s.ink("M38 34Q39 60 38 80", 3, .5); s.ink(oval(28, 87, 12, 8, -.4)[34:62], 3, .5); s.ink(oval(80, 76, 12, 8, -.4)[34:62], 3, .5)


def weather(s):                                              # the sun goes behind a cloud, it rains
    s.paper(oval(70, 34, 28), "ocher"); s.ink(oval(70, 34, 22)[42:66], 3.4, .6); d = "M24 78Q5 77 5 62Q6 48 22 47Q26 29 45 29Q62 30 67 45Q88 43 92 61Q92 77 77 78Z"; s.paper(d, "ivory", 1.2)
    s.ink("M15 57Q19 51 28 52Q31 38 45 37Q57 38 61 49", 3.2, .6); [s.paper(turned("M50 80Q58 90 57 97Q55 103 49 103Q43 102 43 96Q44 89 50 80Z", 14, (50, 90), .92, (x, y)), "blue", .7, .3) for x, y in ((-22, 1), (1, 6), (24, 1))]


def settings(s):                                             # a spanner and its nut
    d = turned("M40 4L43 25Q54 34 65 25L68 4Q84 13 83 31Q80 45 68 50L67 98Q66 108 54 108Q42 108 41 98L40 50Q28 45 25 31Q24 13 40 4Z", 40, (54, 54), 1.02, (-5, 0)); s.paper(d, "ocher")
    s.paper([turned("M78 58L96 58L105 74L96 90L78 90L69 74Z", 8, (87, 74), 1.06, (0, 6)), oval(87, 80, 7.6)], "clay"); s.ink(turned("M59 47Q61 72 59 98", 40, (54, 54), 1.02, (-5, 0)), 3.6, .55); s.ink(turned("M31 17Q28 33 42 43", 40, (54, 54), 1.02, (-5, 0)), 3.2, .5); s.ink(oval(87.6, 79, 11.6)[20:66], 3, .6)


def coffee(s):                                               # a cup on its saucer
    s.paper("M3 88Q54 84 105 88Q98 102 80 103H28Q10 102 3 88Z", "oat", .8); s.paper(["M76 46Q103 42 102 60Q99 77 74 77L75 68Q91 68 92 59Q91 53 77 55Z"], "clay", .7); s.paper("M14 40Q48 37 83 40Q82 70 71 85Q66 91 58 91H39Q30 91 25 84Q15 68 14 40Z", "clay")
    s.paper(strip("M40 33Q31 25 39 18Q46 11 39 3", 7.4), "ivory", .6, .3); s.paper(strip("M59 33Q50 25 58 18Q65 11 58 3", 7.4), "ivory", .6, .3); s.ink("M40 32Q32 25 39.5 18Q46 11 40 5", 3.2, .7, much=.3); s.ink("M59 32Q51 25 58.5 18Q65 11 59 5", 3.2, .7, much=.3)
    s.ink("M20 47Q48 44 77 47", 3.4, .55); s.ink("M24 57Q27 73 35 82", 3.2, .45); s.ink("M18 95Q50 98 88 94", 2.8, .5)


def pets(s):                                                 # a cat that sits and looks at you
    s.paper("M66 98Q92 100 94 82Q95 72 87 66Q85 57 93 57Q106 66 105 84Q102 106 74 105Z", "terra", .7); s.paper("M36 46Q54 40 71 46Q84 66 82 104Q54 107 25 104Q22 66 36 46Z", "clay"); s.paper("M54 62Q66 66 66 104Q54 106 42 104Q42 66 54 62Z", "ivory", .6)
    s.paper("M27 5L43 17Q54 14 65 17L82 5Q88 24 85 38Q80 58 54 59Q28 58 23 38Q20 24 27 5Z", "clay", 1.1); s.ink("M38 34Q41 38 45 34.6", 3.2, None, much=.2); s.ink("M63 34.6Q67 38 70 34", 3.2, None, much=.2); s.ink("M51 43.4L57 43", 4, None, much=.1); s.ink("M46.6 47Q49.6 52.4 54 48Q58.4 52.4 61.4 47", 2.2, None, much=.1, press=((0, .8), (.5, 1.1), (1, .8)))
    s.ink("M31 13L41 21Q54 18 67 21L78 12", 3, .6); s.ink("M30 70Q28 84 30 98", 3, .5); s.ink("M97 68Q100 82 92 93", 3, .5)


def strip(d, w):
    """A narrow piece along a line."""
    q = even(lines(d)[0], 1.2); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-6; n = np.c_[-t[:, 1], t[:, 0]] * w / 2; q = np.r_[q[:1] - t[:1] * w * .3, q, q[-1:] + t[-1:] * w * .3]; n = np.r_[n[:1] * .8, n, n[-1:] * .8]; return np.r_[q + n, (q - n)[::-1], (q + n)[:1]]


THINGS = {j: globals()[j] for j in icons.JOBS if j in globals()}


@lru_cache(4)
def big(job, dark=0):
    """Fills 100 of 108 units, 864 points a side. In the dark the paper is a little deeper."""
    s = Table(seed=1 + sum(map(ord, job)) % 97, tone=(.90, .885, .86) if dark else 1.); THINGS[job](s); m = Image.fromarray(np.uint8(s.a > .5) * 255).getbbox(); x0, y0, x1, y1 = m; assert min(x0, y0) > 8 and x1 < s.W - 8 and y1 < s.H - 8, f"{job} runs off the table"
    n = max(x1 - x0, y1 - y0); q = round(n * 108 / 99); x, y = (x0 + x1 - q) // 2, (y0 + y1 - q) // 2; return s.picture().crop((x, y, x + q, y + q)).resize((864, 864), Image.LANCZOS)


def draw(job, px=432, dark=0): return big(job, int(bool(dark))).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Clay and Paper", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
