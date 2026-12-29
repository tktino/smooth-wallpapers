"""Clay and Paper: every thing is two or three large pieces of warm paper, cut by hand, and a few strokes of ink that do not quite follow the edge.
At most three colors and ink for one thing. Light comes from the upper left; each piece lies on the one below and throws a small soft shadow.
  python3 -W ignore tools/styles/try.py scissors <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
import icons
from mosaic import soft
from washes import noise

P = dict(ivory="#F0E3CC", oat="#DFCBA9", clay="#C96F4E", terra="#A44C33", olive="#7E8350", blue="#5B87B1", heather="#B386AE", ocher="#D6A551", ink="#2B211D")
hue = lambda c: np.array([int(P.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
oval = lambda x, y, a, b=None, turn=0, n=72: np.array([(x + a * math.cos(t) * math.cos(turn) - (b or a) * math.sin(t) * math.sin(turn), y + a * math.cos(t) * math.sin(turn) + (b or a) * math.sin(t) * math.cos(turn)) for t in np.linspace(0, 2 * math.pi, n + 1)])
haze = lru_cache(None)(noise)


def lines(d):
    if isinstance(d, list): return [q for e in d for q in lines(e)]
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
    s.paper("M40 92Q54 86 68 92L76 104H32Z", "clay", .8); s.paper([oval(54, 47, 45), oval(53.4, 47, 37)], "clay", .7); s.paper(oval(53.6, 47, 38.4), "blue", .6)
    s.paper("M24 34Q32 18 50 16Q58 20 51 28Q56 36 45 41Q42 50 35 47Q30 42 21 44Q20 39 24 34Z", "ivory", .6); s.paper("M57 49Q70 42 82 49Q80 64 69 75Q60 72 61 62Q53 57 57 49Z", "ivory", .6)
    s.ink("M20 57Q52 71 87 55", 3, .55); s.ink("M57 13Q82 44 59 81", 3, .5); s.ink("M41 97Q54 93 66 97", 2.8, .5)


def mail(s):                                                 # a letter, half out of its envelope
    s.paper("M6 46L52 10Q55 8 58 10L102 46V60H6Z", "terra", .7); s.paper("M19 22L88 19L90 84H20Z", "oat", .9); s.paper("M5 45L54 76L103 45Q104 72 102 97Q54 100 6 97Q4 72 5 45Z", "clay")
    s.ink("M30 33Q50 30 76 31.4", 3.4, .6); s.ink("M31 44Q46 41 62 43", 3.2, .5); s.ink("M10 93L43 70", 3.2, .5); s.ink("M97 91L66 71", 3.2, .5)


def photos(s):                                               # a print with a white border
    t = lambda d: turned(d, -5); s.paper(t("M6 14L102 13L101 96L7 97Z"), "oat"); s.paper(t("M15 22H93V80H15Z"), "blue", .45); s.paper(t(oval(68, 42, 11.5)), "oat", .7)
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
    s.paper("M68 96Q92 100 95 82Q96 72 88 66Q86 57 94 57Q107 66 106 84Q103 106 76 105Z", "terra", .7); s.paper("M34 54Q54 46 74 54Q86 72 84 104Q54 107 24 104Q22 72 34 54Z", "clay"); s.paper("M54 66Q67 70 67 104Q54 106 41 104Q41 70 54 66Z", "ivory", .6)
    s.paper("M19 6Q31 9 39 16Q54 12 69 16Q77 9 90 6Q95 20 92 33Q95 58 54 61Q14 58 17 33Q14 20 19 6Z", "clay", 1.1); s.paper(oval(54, 48, 15.5, 9.5), "ivory", .5); s.ink("M38 31L38.2 35.4", 8.6, None, much=0, press=((0, 1), (1, .96))); s.ink("M70 31L70.2 35.4", 8.6, None, much=0, press=((0, 1), (1, .96))); s.ink("M50.6 42.6L57.4 42.4", 4.4, None, much=.1); s.ink("M46 47.6Q50 53 54 48.6Q58 53 62 47.4", 2.2, None, much=.1, press=((0, .8), (.5, 1.1), (1, .8)))
    for z in (-1, 1): s.ink([np.array([(54 + z * 19, y), (54 + z * 29, y + e * .5), (54 + z * 38, y + e)], float) for y, e in ((44, -2), (49, 2))], 1.9, .8, much=.2)
    s.ink("M46 17L46.6 24M54 15.6L54 24M62 17L61.4 24", 2.6, None, much=.2); s.ink("M29 74Q27 86 29 98", 3, .5); s.ink("M98 68Q101 82 93 93", 3, .5)


def maps(s):                                                 # a folded sheet, a river, a way
    s.paper("M4 24L38 12V90L4 101Z", "oat"); s.paper("M36 12L71 24V102L36 90Z", "olive", .8); s.paper("M70 24L104 12V90L70 102Z", "oat", .8); s.paper("M4 62Q22 50 37 58Q54 70 70 62Q88 50 104 56V70Q88 64 71 76Q54 84 37 72Q22 64 4 76Z", "blue", .5, .3)
    s.ink("M14 90Q24 84 28 76M45 50Q50 40 60 41M68 40Q78 38 83 34", 3.4, None); s.ink("M84 22L95 32M95 21L85 33", 3.8, None)


def clock(s):                                                # it rings in the morning
    s.paper("M7 29Q8 8 30 8Q40 10 42 18L15 42Q8 38 7 29Z", "clay", .8); s.paper("M101 29Q100 8 78 8Q68 10 66 18L93 42Q100 38 101 29Z", "clay", .8); s.paper("M24 88L14 105L25 106L36 94ZM84 88L94 105L83 106L72 94Z", "clay", .7); s.paper(oval(54, 60, 42), "ocher"); s.paper(oval(54, 60, 31), "ivory", .7)
    s.ink("M54 60L53 38", 4.4, None, much=.2); s.ink("M54 61L70 69", 4.4, None, much=.2); s.ink(oval(55, 59, 26)[40:58], 2.8, .5); s.ink("M16 24Q20 16 28 15M92 24Q88 16 81 15", 2.8, .6)


def video(s):                                                # a reel, the film runs off
    s.paper(strip("M44 92Q72 100 86 92Q94 88 106 95", 15), "oat", .7, .3); [s.ink(f"M{x} {y}L{x + 4} {y - .4}", 4.2, None, much=.1) for x, y in ((77, 96.4), (87, 92), (97, 92.4))]
    s.paper(oval(50, 50, 46), "heather"); [s.paper(oval(50 + 25 * math.sin(t), 50 - 25 * math.cos(t), 12.4), "oat", .5) for t in np.radians((0, 120, 240))]; s.ink(oval(50.4, 50, 4)[:66], 3.4, None, much=.1); s.ink(oval(51, 49, 41)[38:62], 3.4, .6); s.ink(oval(51, 49, 41)[4:20], 3.2, .6)


def files(s):                                                # a folder with two sheets
    s.paper("M6 26Q6 20 12 20H38L47 31H97Q102 31 102 37V92H6Z", "ocher", .8); s.paper(turned("M18 12H84V70H18Z", -4), "oat", .8); s.paper(turned("M28 22H93V80H28Z", 3), "ivory", .7); s.paper("M3 47Q54 43 105 47L100 95Q99 100 93 100H15Q9 100 8 95Z", "ocher", 1.1)
    s.ink("M14 57Q50 53 92 56", 3.4, .6); s.ink("M37 31Q56 29 76 33", 2.8, .5); s.ink("M40 80Q54 77 68 80", 4, .6)


def store(s):                                                # a shop, open
    s.paper("M14 40H94V103Q54 105 14 103Z", "oat"); s.paper("M56 60H82V103H56Z", "clay", .6); s.paper("M16 8H92L105 42Q103 56 92 56Q82 55 79 46Q76 56 66.5 56Q57 55 54 46Q51 56 41.5 56Q32 55 29 46Q26 56 16 56Q5 55 3 42Z", "olive", 1.2)
    s.ink("M35 14L30 40M54 13V40M73 14L78 40", 3.2, .6); s.ink("M23 70H45V88H24V71", 3, .8); s.ink("M76 82L76.4 86", 4.4, None, much=.1)


def notes(s):                                                # a leaf, a pencil
    s.paper("M10 8Q50 5 92 8L93 78L70 102Q40 104 9 101Z", "oat"); s.paper("M93 77L69 103Q71 88 70 79Q82 80 93 77Z", "ivory", .8); s.ink("M22 28Q50 24 78 28", 3.4, .6); s.ink("M22 45Q40 42 60 45", 3.4, .6); s.ink("M22 62Q32 60 42 62", 3.4, .6)
    s.paper(turned("M46 6H62V70L54 90L46 70Z", 42, (54, 54), 1.06, (18, 6)), "heather", 1.1); s.ink(turned("M54 86L54 78", 42, (54, 54), 1.06, (18, 6)), 6, None, much=.1); s.ink(turned("M52 14Q51 38 52 62", 42, (54, 54), 1.06, (18, 6)), 2.8, .6)


def calculator(s):                                           # an abacus
    s.paper(["M8 102L10 30Q12 6 54 5Q96 6 98 30L100 102H88L84 92H24L20 102Z", "M21 82V32Q24 17 54 16Q84 17 87 32V82Z"], "oat", 1.1); [(s.paper(strip(f"M15 {y}Q54 {y - 1} 93 {y}", 4.6), "oat", .4, .2), s.ink(f"M17 {y}Q54 {y - 1} 91 {y}", 2.6, None, much=.2)) for y in (34, 53, 72)]
    for y, l in ((34, ((32, "b"), (46, "b"), (76, "c"))), (53, ((32, "c"), (62, "b"), (76, "b"))), (72, ((32, "b"), (46, "c"), (60, "c")))): [s.paper(oval(x, y, 7.6, 9), "blue" if c == "b" else "clay", .6) for x, c in l]
    s.ink("M34 11.5Q54 8.5 76 12", 2.6, .6)


def games(s):                                                # a wooden top, still turning
    t = lambda d: turned(d, 14, (54, 60)); s.paper(t("M47 4H61L60 30H48Z"), "oat", .8); s.paper(t("M12 46Q30 26 54 26Q78 26 96 46Q92 74 58 103Q54 107 50 103Q16 74 12 46Z"), "blue"); s.paper(t("M13 50Q54 62 95 50Q93 60 86 70Q54 80 22 70Q15 60 13 50Z"), "ocher", .6)
    s.ink(t("M26 40Q40 32 58 33"), 3.4, .6); s.ink(t("M38 82Q46 92 53 98"), 3, .5); s.ink(t("M54 9V22"), 3, .6)
    for d in ("M22 100Q34 109 48 106", "M82 98Q94 95 99 87"): s.paper(strip(d, 7.6), "oat", .6, .2); s.ink(d, 3, .7, much=.3)


def health(s):                                               # an apple a day
    s.paper("M55 26Q58 6 82 5Q84 24 55 26Z", "olive", .8); s.paper("M54 30Q66 20 82 26Q100 34 98 60Q94 92 72 102Q62 105 54 100Q46 105 36 102Q14 92 10 60Q8 34 26 26Q42 20 54 30Z", "clay"); s.ink("M54 34Q55 22 50 12", 4.2, None); s.ink("M22 46Q26 36 37 35", 3.6, .6); s.ink("M60 22Q68 13 77 10", 2.6, .5); s.ink("M88 62Q84 82 70 91", 3.4, .5)


def contacts(s):                                             # everyone's name
    for y, c in ((18, "oat"), (43, "ocher"), (68, "oat")): s.paper(f"M80 {y}H103Q105 {y + 10} 103 {y + 20}H80Z", c, .7)
    s.paper("M10 8Q50 5 92 8L93 100Q50 103 9 100Z", "blue", 1.1); s.paper("M30 28H78V80H30Z", "oat", .6); s.ink(oval(54, 45, 7.4, 8, -1)[2:70], 3.6, None, much=.2); s.ink("M39 72Q42 58 54 58Q66 58 69 71", 3.8, .8); s.ink("M19 14Q17 54 19 94", 3.4, .6)


def wallet(s):                                               # a purse, a note in it
    s.paper(turned("M20 12H84V60H20Z", -5), "oat", .8); s.paper("M6 32Q54 26 100 32Q104 34 104 42V92Q104 99 96 100Q54 103 12 100Q4 99 4 92V40Q4 33 6 32Z", "olive"); s.paper("M72 52H107V78H72Q63 76 63 65Q63 54 72 52Z", "ocher", .8)
    s.ink("M14 42Q54 36 94 42", 3.2, .6); s.ink("M14 91Q40 94 64 92", 3, .5); s.ink(oval(77, 65, 3)[:66], 3.2, None, much=.1); s.ink("M34 20Q48 17 62 18", 3, .5)


def bank(s):                                                 # put by for later
    s.paper("M22 26H86Q99 34 98 52V88Q97 103 82 104Q54 106 26 104Q11 103 10 88V52Q9 34 22 26Z", "blue"); [s.paper(oval(x, y, 12.6), "ocher", .6) for x, y in ((31, 89), (56, 91), (79, 88), (43, 74), (68, 73))]; s.paper("M20 8Q54 5 88 8Q92 18 88 29Q54 32 20 29Q16 18 20 8Z", "oat", 1.)
    s.ink("M28 15Q52 12 78 15", 3.4, .6); s.ink("M20 46Q17 60 19 74", 3.4, .5); [s.ink(oval(x, y, 7, 7)[36:58], 2.6, .6, much=.2) for x, y in ((56, 91), (43, 74), (68, 73), (79, 88))]


def shopping(s):                                             # a cloth bag
    s.paper(turned("M70 -6Q81 -8 84 4L82 60H66Z", 10, (75, 40)), "oat", .8); s.ink(turned("M70 8L79 5M70 20L79 17", 10, (75, 40)), 3, None); s.paper(strip("M34 48Q32 14 52 13Q72 14 72 48", 9), "heather", .8, .3); s.paper("M12 40Q54 36 96 40L103 98Q54 104 5 98Z", "heather"); s.paper("M32 82Q34 58 72 58Q72 84 32 82Z", "olive", .6)
    s.ink("M36 80Q50 72 65 63", 3, .6); s.ink("M20 48Q50 44 86 48", 3.2, .6); s.ink("M36 42Q36 20 52 18", 2.6, .5)


def food(s):                                                 # a bowl, a spoon
    s.paper(turned("M50 2Q60 -4 66 6Q70 18 62 25L62 70H55L54 25Q46 14 50 2Z", 24, (58, 40), 1.04, (20, 0)), "oat", .8); s.paper("M14 50Q20 34 34 40Q42 28 54 37Q66 30 74 40Q90 36 94 50Z", "olive", .8); s.paper("M4 48Q54 44 104 48Q101 80 76 94L74 103H34L32 94Q7 80 4 48Z", "ocher")
    s.ink("M14 57Q50 53 93 57", 3.6, .6); s.ink("M20 68Q26 82 40 89", 3.4, .5); s.ink("M40 98Q54 101 67 98", 3, .5)


def flights(s):                                              # from above, on its way
    t = lambda d: turned(d, 42, (54, 54)); s.paper(t("M48 40L-4 68Q-6 76 0 78L48 66ZM60 40L112 68Q114 76 108 78L60 66Z"), "blue", .8); s.paper(t("M48 88L28 102V109L54 104L80 109V102L60 88Z"), "blue", .7); s.paper(t("M54 -6Q65 2 65 24L62 88Q58 107 54 107Q50 107 46 88L43 24Q43 2 54 -6Z"), "oat", 1.1)
    s.ink(t("M48 10Q54 6 60 10"), 3.4, None, much=.2); s.ink(t("M55 24Q53 54 54 88"), 3, .6); s.ink(t("M40 52L10 68"), 3, .5); s.ink(t("M68 52L98 68"), 3, .5)


def travel(s):                                               # packed
    s.paper(strip("M36 34Q34 8 54 8Q74 8 72 34", 9), "terra", .8, .3); s.paper("M10 28Q54 24 98 28Q104 29 104 36V92Q104 99 97 100Q54 103 11 100Q4 99 4 92V36Q4 29 10 28Z", "clay"); s.paper(turned("M44 50H84V78H44Z", -7, (64, 64)), "oat", .7)
    s.ink("M23 31Q21 64 23 97", 4.4, .8); s.ink("M91 97Q93 64 91 31", 4.4, .8); s.ink(turned("M51 60Q62 57 76 60M51 69Q58 67 65 69", -7, (64, 64)), 3, .6)


def car(s):                                                  # a small round car
    s.paper("M3 78Q0 56 16 51Q22 50 26 46Q34 22 52 19Q74 16 84 32L92 48Q106 52 106 66Q107 78 103 81Q54 84 6 82Z", "olive"); s.paper("M35 47Q40 29 54 27V47ZM60 47V27Q73 26 78 35L84 47Z", "oat", .5); s.paper(oval(27, 82, 15), "clay", .8); s.paper(oval(82, 82, 15), "clay", .8)
    s.ink(oval(27.5, 81.5, 9)[8:70], 3.4, .8); s.ink(oval(82.5, 81.5, 9)[8:70], 3.4, .8); s.ink("M12 62Q40 57 70 60", 3.2, .5); s.ink("M97 58L98 64", 4.4, None, much=.1)


def train(s):                                                # an engine
    s.paper("M18 10H40L36 40H22Z", "ocher", .8); s.paper("M8 40Q10 34 18 34H64V80H12Q4 76 5 58Q5 46 8 40Z", "blue"); s.paper("M58 18Q80 12 106 18L101 30V82H62V30Z", "ocher", .9); s.paper("M71 34H92V54H71Z", "oat", .5); [s.paper(oval(x, y, q), "oat", .8) for x, y, q in ((22, 89, 12.4), (49, 89, 12.4), (84, 84, 18))]
    [s.ink(oval(x, y, q)[a:a + 58], 3.2, .8) for x, y, q, a in ((22, 89, 7.4, 4), (49, 89, 7.4, 20), (84, 84, 12, 8))]; s.ink("M15 46Q34 41 54 43", 3.4, .6); s.ink("M22 87Q52 90 82 86", 3, None); s.ink("M24 16L35 16", 3, .6); s.ink("M65 23Q82 19 98 23", 2.8, .5)


def fitness(s):                                              # a dumbbell
    t = lambda d: turned(d, -28, (54, 54)); s.paper(t("M10 48H98V60H10Z"), "oat", .8); s.paper(t("M-6 38Q-2 34 4 36V72Q-2 74 -6 70ZM104 36Q110 34 114 38V70Q110 74 104 72Z"), "ocher", .8); s.paper(t("M6 26Q18 22 30 26V82Q18 86 6 82ZM78 26Q90 22 102 26V82Q90 86 78 82Z"), "heather")
    s.ink(t("M13 34Q11 52 13 72"), 3.4, .6); s.ink(t("M85 34Q83 52 85 72"), 3.4, .6); s.ink(t("M38 54Q52 51 70 54"), 3.2, .6)


def news(s):                                                 # the paper, rolled
    t = lambda d: turned(d, -34, (54, 54)); s.paper(t("M0 34Q50 30 100 34V76Q50 80 0 76Z"), "oat"); s.paper(t(oval(100, 55, 11, 21)), "ivory", .8); s.paper(t("M44 31Q53 29 62 31V79Q53 81 44 79Z"), "blue", .7)
    s.ink(t(oval(100, 55, 5.6, 13)[6:66]), 3, .8); s.ink(t("M8 44Q22 41 36 43"), 5, .7); s.ink(t("M8 56Q22 54 36 56M8 66Q18 64 30 66"), 2.8, .6); s.ink(t("M69 44Q76 42 84 44M69 56Q76 54 82 56M69 67Q76 65 83 67"), 2.8, .6)


def books(s):                                                # three, one leaning
    s.paper("M6 14Q18 11 31 14V101H6Z", "blue"); s.paper("M33 26Q44 23 56 26V101H33Z", "clay", .9); s.paper(turned("M62 16Q74 13 87 16V103H62Z", -13, (74, 101)), "ocher", 1.); s.ink("M12 28Q19 26 26 28M12 86Q19 84 26 86", 3.2, None); s.ink("M44 42Q43 58 44 74", 3.6, .6); t = lambda d: turned(d, -13, (74, 101)); s.ink(t("M68 32Q75 30 82 32"), 3.2, None); s.ink(t("M68 42Q74 40 80 42"), 3, .6); s.ink(t("M75 62Q74 76 75 92"), 3.2, .6)


def recorder(s):                                             # a microphone
    s.paper("M49 70H59V94H49ZM28 92Q54 87 80 92L83 104H25Z", "ocher", .8); s.paper(["M16 44H28Q28 74 54 74Q80 74 80 44H92Q92 86 54 86Q16 86 16 44Z"], "ocher", .8); s.paper("M54 3Q76 4 76 28V44Q75 66 54 67Q33 66 32 44V28Q32 4 54 3Z", "heather", 1.1)
    s.ink("M42 20Q52 17 65 19", 3.2, .6); s.ink("M41 31Q53 28 67 31", 3.2, .6); s.ink("M42 42Q52 40 63 42", 3.2, .6); s.ink("M36 98Q54 95 72 98", 2.8, .5)


def podcasts(s):                                             # two ears full
    s.paper(["M8 66Q4 6 54 5Q104 6 100 66H88Q90 18 54 17Q18 18 20 66Z"], "olive", .9); s.paper("M4 60Q6 52 18 53H31Q34 78 31 101H18Q4 100 4 88ZM104 60Q102 52 90 53H77Q74 78 77 101H90Q104 100 104 88Z", "ocher")
    s.ink("M16 42Q22 14 52 11", 3.2, .6); s.ink("M13 64Q11 78 14 92", 3.4, .5); s.ink("M25 60Q26 78 24 95", 3, .5); s.ink("M84 60Q82 78 84 95", 3, .5)


def radio(s):                                                # the news and a song
    s.ink("M72 34L98 6", 3.4, None); s.paper(strip("M70 36L98 7", 7), "oat", .6, .2); s.ink("M72 34L97 8", 3, None, much=.2); s.paper("M14 30Q54 26 94 30Q104 32 104 42V88Q103 99 94 100Q54 103 14 100Q5 99 4 88V42Q4 32 14 30Z", "olive"); s.paper(oval(38, 65, 24), "oat", .7); [s.paper(oval(x, 83, 7.4), "ocher", .6) for x in (74, 92)]
    s.ink(oval(38.5, 64.5, 17)[6:62], 3.2, .7); s.ink(oval(38, 65, 7.5)[20:80], 3.2, .8); s.ink("M68 46Q80 43 95 46", 3, .6); s.ink("M83 40L84 53", 3.4, None, much=.2); s.ink("M68 60Q80 58 90 60", 2.8, .5)


def tv(s):                                                   # the evening programme
    s.paper("M22 88L14 106H24L36 88ZM86 88L94 106H84L72 88Z", "clay", .7); s.paper(strip("M52 26L32 3", 6.4), "clay", .6, .2); s.paper(strip("M56 26L76 3", 6.4), "clay", .6, .2); s.paper("M12 22Q54 18 96 22Q104 24 104 32V84Q103 92 96 93Q54 96 12 93Q4 92 4 84V32Q4 24 12 22Z", "heather"); s.paper("M14 34Q46 30 80 34Q83 58 80 82Q46 85 14 82Q11 58 14 34Z", "oat", .7)
    s.ink("M18 72Q34 54 48 64Q60 72 76 60", 3.6, .7); s.ink(oval(60, 46, 4.6)[10:72], 3, .8, much=.2); s.ink("M92 42L92.6 46M92 58L92.6 62", 5.4, None, much=.1); s.ink("M48 21L35 6", 2.4, .6, much=.2)


def translate(s):                                            # what one says, the other hears
    c = "M32 38Q34 66 54 58Q70 50 78 70"; s.paper(strip(c, 8), "oat", .7, .3); s.ink(c, 3.2, None, much=.4); t = lambda d: turned(d, -32, (26, 32), .86, (-6, -7)); u = lambda d: turned(d, -32, (82, 76), .86, (7, 7)); s.paper(t("M4 10Q26 6 48 10L43 58Q26 61 9 58Z"), "blue"); s.paper(u("M61 50Q82 47 103 50L107 98Q82 102 57 98Z"), "clay")
    s.paper(t(oval(26, 10, 22, 6)), "oat", .5); s.paper(u(oval(82, 99, 25, 6.6)), "oat", .5); s.ink(t("M14 24Q13 38 16 52"), 3.4, .6); s.ink(u("M69 58Q67 74 68 88"), 3.4, .6); s.ink(t("M24 42Q32 40 39 42"), 3, .6)


def school(s):                                               # a satchel
    s.paper(strip("M38 24Q38 5 54 5Q70 5 70 24", 8), "clay", .7, .3); s.paper("M14 18Q54 13 94 18Q102 22 102 34V92Q101 102 92 103Q54 106 16 103Q7 102 6 92V34Q6 22 14 18Z", "ocher"); s.paper("M10 20Q54 14 98 20Q104 42 97 62Q54 71 11 62Q4 42 10 20Z", "clay", 1.); s.paper("M26 54H38V80H26ZM70 54H82V80H70Z", "oat", .7)
    s.ink("M18 52Q54 61 90 51", 3.2, .6); s.ink("M29 72L35 72M73 72L79 72", 4, None, much=.1); s.ink("M20 27Q44 22 66 24", 3, .5)


def drawing(s):                                              # a brush and what it makes
    s.paper("M6 80Q2 56 26 52Q40 34 60 48Q86 50 80 74Q84 98 54 98Q42 108 26 99Q8 100 6 80Z", "heather"); s.ink("M18 84Q28 62 40 78Q50 92 62 72", 6, .7); t = lambda d: turned(d, 40, (54, 54), 1.06, (14, -4)); s.paper(t("M49 -14Q54 -18 59 -14L62 44H46Z"), "ocher", 1.1); s.paper(t("M45 40H63V54H45Z"), "oat", .8); s.paper(t("M45 53H63Q65 66 54 78Q43 66 45 53Z"), "heather", .8); s.ink(t("M52 -6Q51 14 52 34"), 2.8, .6); s.ink(t("M50 58Q51 66 54 71"), 3, .6)


def recipes(s):                                              # something on the stove
    s.paper(turned("M50 -6Q62 -8 62 6Q61 14 58 16V60H52V16Q46 6 50 -6Z", 32, (55, 40), 1.02, (24, 4)), "oat", .8); s.paper("M2 54H18V70H2ZM90 54H106V70H90Z", "terra", .7); s.paper("M12 44Q54 40 96 44Q100 72 92 96Q90 102 82 103Q54 106 26 103Q18 102 16 96Q8 72 12 44Z", "clay"); s.paper("M8 40Q12 24 46 22Q82 24 86 42Q50 48 8 44Z", "terra", .9)
    s.ink("M20 38Q44 32 72 37", 3.2, .6); s.ink("M22 56Q20 74 26 90", 3.6, .5); s.ink("M42 23Q42 14 50 15Q55 17 52 24", 3.8, None); s.ink("M44 94Q58 97 74 93", 3, .5)


def tickets(s):                                              # two, torn off
    a = "M4 34H104V46Q95 48 95 55Q95 62 104 64V78H4V64Q13 62 13 55Q13 48 4 46Z"; s.paper(turned(a, 16, (54, 54), 1., (0, -12)), "blue", .9); t = lambda d: turned(d, -12, (54, 54), 1., (0, 14)); s.paper(t(a), "ocher", 1.1); s.ink(t("M34 38L34 43M34 49L34 54M34 60L34 65M34 71L34 75"), 3.2, None, much=.1); s.ink(t("M46 48Q64 44 86 48"), 4.4, .6); s.ink(t("M46 62Q58 60 72 62"), 3.2, .6)


def flashlight(s):                                           # a torch and its light
    t = lambda d: turned(d, 38, (54, 54), .86, (-4, 6)); s.paper(t("M34 34L4 -10Q54 -26 104 -10L74 34Z"), "ocher", .7); s.paper(t("M30 30Q54 26 78 30L70 54V112Q54 116 38 112V54Z"), "olive", 1.1); s.paper(t("M28 26Q54 21 80 26L78 38Q54 42 30 38Z"), "oat", .8)
    s.ink(t("M54 62L54.4 74"), 6.4, None, much=.1); s.ink(t("M44 60Q43 84 44 104"), 3.2, .6); s.ink(t("M30 -2Q50 -9 76 -5"), 3.2, .5); s.ink(t("M36 32Q52 29 70 32"), 2.8, .5)


def compass(s):                                              # which way
    s.paper([oval(54, 11, 11), oval(54, 11, 5.4)], "blue", .7); s.paper(oval(54, 61, 45), "blue"); s.paper(oval(54, 61, 34), "oat", .7); t = lambda d: turned(d, 38, (54, 61)); s.paper(t("M54 32L64 61H44Z"), "clay", .7); s.ink(t("M45 64L54 88L63 64"), 3.8, None, much=.2); s.ink(oval(54.5, 60, 28)[20:38], 2.8, .6); s.ink(oval(54.5, 60, 40)[38:60], 3, .6); s.ink("M54 60.6L54.6 61", 6, None, much=0)


def scanner(s):                                              # a label with its bars
    t = lambda d: turned(d, -9, (54, 58)); s.paper(strip("M34 36Q18 26 22 12Q30 -2 44 6", 6.6), "heather", .6, .3); s.paper(t(["M30 22L104 21V97L30 98L6 74V46Z", oval(27, 60, 5.6)]), "heather"); s.paper(t("M42 33H95V86H42Z"), "oat", .6)
    [s.ink(t(f"M{x} 41L{x} 78"), w, None, much=.12, press=((0, .95), (.5, 1), (1, .9))) for x, w in ((49, 5), (57, 2.6), (64, 4.6), (72, 2.6), (79, 2.6), (87, 5))]


def passwords(s):                                            # a large key, its tag on the ring
    t = lambda d: turned(d, -45, (54, 54), 1.12); u = lambda d: turned(d, 6, (20, 78)); s.paper(u("M8 60Q20 56 32 60V101Q20 105 8 101Z"), "clay", .8); s.ink("M22 40Q17 50 20 65", 2.8, None); s.paper(t("M47 34H61V68H82V79H73V87H86V100H47Z"), "ocher", .8); s.paper(t([oval(54, 14, 25), oval(54, 14, 11.5)]), "ocher", 1.)
    s.ink(t(oval(55, 13, 18.5)[34:62]), 3.4, .6); s.ink(t("M53 46Q52 70 53 94"), 3.2, .6); s.ink(u("M14 78Q20 76 27 78M14 88Q19 86 23 88"), 3, .6)


def security(s):                                             # shut
    s.paper(["M20 54V38Q21 4 54 3Q87 4 88 38V54H73V40Q72 19 54 18Q36 19 35 40V54Z"], "oat", .9); s.paper("M12 48Q54 44 96 48Q102 74 97 100Q54 106 11 100Q6 74 12 48Z", "blue"); s.paper(oval(54, 75, 16), "ocher", .7); s.ink("M54 70L54.4 71", 8.4, None, much=0); s.ink("M54 72L54 83", 4.6, None, much=.1); s.ink("M20 58Q18 74 21 90", 3.4, .5); s.ink("M28 40Q29 14 51 11", 3.2, .6)


def assistant(s):                                            # ring, and it comes
    s.paper(oval(54, 95, 10.5), "ocher", .7); s.paper("M54 5Q61 5 61 13Q82 19 84 46Q85 66 99 82Q100 90 92 90Q54 94 16 90Q8 90 9 82Q23 66 24 46Q26 19 47 13Q47 5 54 5Z", "heather"); s.paper("M17 72Q54 66 91 72L98 82Q99 89 92 90Q54 94 16 90Q9 89 10 82Z", "oat", .6); s.ink("M36 58Q34 32 50 23", 3.6, .6); s.ink("M24 81Q54 76 82 80", 3, .6)
    for z in (-1, 1): d = np.array([(54 + z * 39, 20), (54 + z * 46, 30), (54 + z * 48, 42)], float); s.paper(strip(d, 7.6), "oat", .6, .2); s.ink(d, 3.2, None, much=.2)


def search(s):                                               # a closer look
    s.paper(turned("M35 58H49V104Q42 109 35 104Z", -45, (42, 42), 1.06, (2, 2)), "terra", .8); s.paper(oval(43, 43, 38), "oat"); s.paper("M24 60Q22 30 62 24Q64 60 24 60Z", "olive", .6); s.paper([oval(43, 43, 41), oval(43, 43, 30.5)], "terra", 1.); s.ink("M28 57Q42 44 56 30", 3, .6); s.ink(oval(43.5, 42.4, 36)[36:58], 3.2, .6); s.ink(turned("M41 74L41 98", -45, (42, 42), 1.06, (2, 2)), 3.4, .6)


def downloads(s):                                            # let down on a rope
    c = "M54 -2Q52 14 54 30"; s.paper(strip(c, 7.6), "oat", .7, .2); s.ink(c, 3.2, None, much=.3); s.paper(strip("M16 64Q24 28 54 27Q84 28 92 64", 6.6), "oat", .7, .3); s.ink("M17 60Q25 31 54 28Q82 29 90 58", 2.8, .9, much=.3); s.paper(turned("M32 42H76V74H32Z", -4), "blue", .8); s.ink(turned("M54 43V62M33 54H75", -4), 3, None); s.paper("M6 60Q54 56 102 60L92 102Q54 107 16 102Z", "ocher", 1.1)
    s.ink("M14 69Q50 64 90 68", 3.4, .6); s.ink("M20 80Q50 76 80 80", 3, .6); s.ink("M24 92Q48 89 72 92", 3, .6)


def cloud(s):                                                # over the hill
    s.paper("M2 98Q14 64 46 60Q82 60 106 98Q54 104 2 98Z", "blue"); s.ink("M20 88Q32 72 52 70", 3.2, .5); s.paper("M20 74Q3 72 4 56Q6 42 22 42Q25 20 47 18Q66 18 72 34Q94 30 101 48Q106 70 86 74Z", "oat", 1.2); s.ink("M15 54Q20 49 30 50Q32 31 48 28Q62 28 68 44", 3.6, .6); s.ink("M44 64Q62 61 80 63", 3, .5)


def home(s):                                                 # a house and its tree
    s.paper(oval(92, 58, 15, 23), "olive", .8); s.paper("M18 46H78V102Q48 104 18 102Z", "oat"); s.paper("M48 6L92 50Q90 55 84 54H12Q6 55 5 50Z", "terra", 1.1); s.ink("M93 58Q92 80 93 102", 4, None); s.ink("M40 101Q39 72 41 71Q48 67 56 71Q58 82 56 101", 3.6, None); s.ink("M20 44L47 17L66 35", 3.4, .6); s.ink("M50.6 86L51 87", 4, None, much=0)


def people(s):                                               # arm in arm
    for x, y, c, b in ((23, 36, "blue", 98), (85, 36, "blue", 98), (54, 26, "clay", 103)): s.paper(f"M{x} {y + 8}Q{x + 19} {y + 10} {x + 21} {b}Q{x} {b + 5} {x - 21} {b}Q{x - 19} {y + 10} {x} {y + 8}Z", c, 1.); s.paper(oval(x, y, 13.5), "oat", .8)
    s.ink("M12 74Q28 84 42 66Q54 78 68 65Q80 84 97 73", 3.8, None); s.ink("M47 23Q50 15 58 15", 3, .6); s.ink("M17 32Q21 25 28 26", 3, .6); s.ink("M79 32Q83 25 90 26", 3, .6)


def plants(s):                                               # three leaves
    s.paper("M50 66Q10 62 8 26Q44 24 54 64Z", "olive", .9); s.paper("M58 66Q98 60 101 30Q66 26 54 64Z", "olive", .9); s.paper("M54 68Q30 34 54 2Q78 34 54 68Z", "olive", 1.); s.paper("M20 62Q54 58 88 62L86 74H81Q80 92 74 102Q54 106 34 102Q28 92 27 74H22Z", "clay", 1.1)
    s.ink("M54 58Q52 36 54 14", 3.2, .6); s.ink("M44 56Q30 48 18 34", 3, .6); s.ink("M64 56Q78 48 90 37", 3, .6); s.ink("M30 72Q52 69 76 72", 3.2, .6)


def sleep(s):                                                # the moon on its pillow
    s.paper("M4 72Q8 58 22 63Q54 56 86 63Q100 58 104 72Q100 82 104 95Q98 106 85 101Q54 107 23 101Q10 106 4 95Q8 82 4 72Z", "heather"); s.paper("M66 4Q34 6 30 38Q30 70 62 76Q80 78 92 64Q66 64 58 42Q52 20 66 4Z", "ocher", 1.2); s.ink("M44 22Q36 38 44 54", 3.4, .6); s.ink("M18 74Q22 84 18 93M90 73Q86 84 90 93", 3.2, .7); s.ink("M36 92Q54 95 74 92", 3, .5)


def calm(s):                                                 # three stones
    c = "M4 96Q30 107 54 104Q82 105 104 95"; s.paper(strip(c, 9), "oat", .6, .3); s.ink(c, 3.2, .8); s.paper("M10 84Q12 66 52 66Q96 66 98 82Q96 99 54 99Q12 98 10 84Z", "blue"); s.paper("M22 54Q26 38 56 40Q88 42 88 56Q84 71 54 70Q22 68 22 54Z", "oat", 1.); s.paper("M34 28Q36 12 56 13Q76 15 76 30Q72 45 54 44Q34 42 34 28Z", "heather", 1.)
    s.ink("M20 82Q24 74 42 73", 3.4, .6); s.ink("M32 53Q38 46 54 46", 3.2, .6); s.ink("M42 27Q46 20 56 20", 3.2, .6)


def sports(s):                                               # a ball that jumps
    s.paper(oval(60, 44, 42), "ocher"); s.paper("M28 17Q46 32 42 58Q38 76 30 73Q18 62 18 44Q19 28 28 17Z", "oat", .5) ; s.paper("M92 17Q74 30 77 52Q80 70 89 74Q102 62 102 44Q101 28 92 17Z", "oat", .5); s.ink("M32 19Q49 36 45 58Q42 72 36 78", 3.4, .8); s.ink("M88 14Q71 32 74 52Q77 68 84 77", 3.4, .8)
    c = "M26 101Q58 96 96 100"; s.paper(strip(c, 8), "oat", .6, .3); s.ink(c, 3.4, .7, much=.3)


def work(s):                                                 # a briefcase
    s.paper(strip("M36 32Q34 11 54 11Q74 11 72 32", 9), "olive", .8, .3); s.paper("M10 30Q54 26 98 30Q104 31 104 38L101 92Q100 99 94 100Q54 103 14 100Q8 99 7 92L4 38Q4 31 10 30Z", "olive"); s.paper("M6 32Q54 26 102 32Q105 50 98 57L54 70L10 57Q3 50 6 32Z", "ocher", .9); s.paper("M46 58H62V76Q54 79 46 76Z", "oat", .8)
    s.ink("M14 52L50 62", 3.2, .6); s.ink("M94 50L64 60", 3.2, .6); s.ink("M54 66L54.4 71", 4.4, None, much=.1); s.ink("M18 90Q46 94 78 91", 3, .5); s.ink("M16 38Q40 34 64 36", 2.8, .5)


def gifts(s):                                                # a present
    s.paper("M12 48Q54 45 96 48V102Q54 105 12 102Z", "blue"); s.paper("M5 34Q54 30 103 34V54Q54 57 5 54Z", "blue", 1.); s.paper("M45 33H63V103H45Z", "ocher", .6); s.paper("M54 34Q14 34 18 14Q26 -2 54 34ZM54 34Q94 34 90 14Q82 -2 54 34Z", "ocher", 1.1); s.ink("M48 29Q30 24 27 14", 3.2, .7); s.ink("M60 29Q78 24 81 14", 3.2, .7); s.ink("M14 43Q26 40 40 42", 3, .6); s.ink("M20 62Q18 78 20 94", 3.2, .5); s.ink("M66 60Q65 78 66 98", 3, .6)


def tasks(s):                                                # done, done, still to do
    s.paper("M14 12Q54 9 94 12L97 101Q54 104 11 101Z", "olive"); s.paper("M22 24H86L87 92H21Z", "oat", .7); s.paper("M38 18V10H46Q48 2 54 2Q60 2 62 10H70V24H38Z", "ocher", .8)
    for y, k in ((40, 1), (58, 1), (76, 0)): s.ink(f"M28 {y}L33 {y + 6}L43 {y - 7}", 3.8, None, much=.2) if k else s.ink(f"M30 {y - 5}H40V{y + 5}H30V{y - 4}", 2.6, None, much=.2); s.ink(f"M51 {y}Q62 {y - 2} 77 {y}", 3.2, .6)


def meetings(s):                                             # one table, from above
    for t in (0, 90, 180, 270): s.paper(turned("M33 -2Q54 -9 75 -2Q79 6 74 15Q54 10 34 15Q29 6 33 -2Z", t, (54, 54)), "blue", .8)
    s.paper(oval(54, 54, 36), "heather", 1.1); [s.paper(turned("M44 23H64V41H44Z", t + 6, (54, 54)), "oat", .6) for t in (0, 120, 240)]; [s.ink(turned("M48 29L60 29.4M48 35L56 35.2", t + 6, (54, 54)), 2.4, None, much=.1) for t in (0, 120, 240)]; s.ink(oval(54.5, 53.5, 30.5)[44:56], 3.2, .6)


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
