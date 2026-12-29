"""Watercolor: wet paint on rough cream paper. No line holds the forms: every wash pools dark at its own edge and is thin in the middle, water runs back
into it and leaves a bloom, two colors meet while wet, pigment settles in the grain, a dry brush breaks up at its end, and the light is paper left bare.
  python3 -W ignore tools/styles/try.py washes <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from pen import *
from felt import soft, put, disc, egg, box, ONE

K = 8                                                        # points for one unit
PAPER = np.array([.985, .955, .885], np.float32)
P = dict(red="#D2342F", rose="#D8556B", coral="#E8694A", orange="#EC8A2E", yellow="#F4C22F", ochre="#D59A3C", sand="#E3BE82", brown="#8E5230", umber="#5A3A2C", leaf="#7FA83A", green="#3F8A55", pine="#24604F",
         teal="#1F8A90", sea="#2B7FB0", blue="#2A5FA8", indigo="#2B3A68", sky="#7DB6D6", violet="#6D5494", steel="#5E7488", slate="#41505F", shade="#8A8DA6")
pig = lambda c: np.array([int(P.get(c, c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
wash = lambda d, c, to=None, s=1., **k: dict(of="wash", d=d, c=c, to=to, s=s, **k)              # to: the color it runs into; way: from where to where; bloom: (x, y, r); soft: put on wet paper; bare: paths left dry
brush = lambda d, c, w=3., s=1.1, **k: dict(of="brush", d=d, c=c, w=w, s=s, **k)                 # ends: how thin it begins and ends; dry: from which part of the stroke the brush breaks up
dry = lambda d, **k: dict(of="dry", d=d, **k)                                                   # paper left bare; what was painted there is gone, so what comes next stands in front
pencil = lambda d, w=.55, **k: dict(of="pencil", d=d, w=w, **k)
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


@lru_cache(None)
def noise(r, seed, n=1300):
    """Soft clouds, about r points wide, around 0 and 1 strong."""
    a = np.pad(np.random.default_rng(seed).random((n, n)).astype(np.float32), 4 * r, "wrap"); a = soft(a, r)[4 * r:-4 * r, 4 * r:-4 * r] if r else a; return (a - a.mean()) / a.std()


@lru_cache(None)
def grain():
    """The tooth of the paper: high where it stays dry, low where pigment settles."""
    a = .75 * noise(3, 11) + .55 * noise(6, 12) + .3 * noise(1, 13); return a / a.std()


def cut(t, box_, i=0):
    x0, y0, x1, y1 = box_; n = len(t); return t[np.ix_((np.arange(y0, y1) + i * 311) % n, (np.arange(x0, x1) + i * 173) % n)]


def ways(d, A, close=False):
    return [(np.c_[np.array(q, float), np.ones(len(q))] @ A[:2].T * K, c) for q, c in trace(d)]


class Sheet:
    def __init__(s, n=108): s.n = int(n * K); s.t = np.zeros((s.n, s.n, 3), np.float32); s.on = np.zeros((s.n, s.n), np.float32); s.i = 0      # t: how much light the paint takes, as a logarithm

    def mask(s, l, b, wob=1., soft_=0.):
        """What the paths cover, their edges as unsteady as a wet brush leaves them. Paths inside others are holes."""
        x0, y0, x1, y1 = b; m = np.zeros((y1 - y0, x1 - x0), bool)
        for q in l:
            im = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in q], fill=255); m ^= np.asarray(im) > 0
        a = m.astype(np.float32)
        if wob:
            h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; u, v = (cut(noise(26, k), b, s.i) * 3.4 * wob + cut(noise(8, k + 1), b, s.i) * 1.1 * wob for k in (21, 23)); a = a[np.clip((y + u).astype(int), 0, h - 1), np.clip((x + v).astype(int), 0, w - 1)]
        return soft(a, soft_ * K) if soft_ else np.clip((soft(a, 2) - .5) * 2.4 + .5, 0, 1)

    def room(s, l, more=5):
        q = np.concatenate(l); r = more * K; return max(0, int(q[:, 0].min() - r)), max(0, int(q[:, 1].min() - r)), min(s.n, int(q[:, 0].max() + r) + 1), min(s.n, int(q[:, 1].max() + r) + 1)

    def lay(s, m, b, p, z, A, along=None):
        """Paint on m: thin in the middle, pooled at the edge, settled in the grain."""
        x0, y0, x1, y1 = b; h, w = m.shape; g = cut(grain(), b); y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32) / K; wet = p.get("soft", 0); pool = p.get("pool", 1.) * (0 if wet else 1)
        near, wide = (np.clip(1 - soft(m, r * K * z), 0, 1) * 2 for r in (.42, 2.6)); flow = .6 * cut(noise(60, 31), b, s.i) + .4 * cut(noise(22, 32), b, s.i)
        d = .66 + .15 * flow + pool * (.80 * np.clip(near, 0, 1) ** 1.6 + .30 * np.clip(wide, 0, 1)); d = d + .12 * (y - y0 / K) / max(1, h / K)
        to = np.zeros_like(m)
        if p.get("to"):
            q = p.get("way") or (0, None); P0, P1 = [A[:2, :2] @ np.array(v, float) + A[:2, 2] for v in ((q[0], q[1]), (q[2], q[3]))] if len(q) == 4 else (np.array([(x0 + x1) / 2 / K, y0 / K + 5]), np.array([(x0 + x1) / 2 / K, y1 / K - 5])); v = P1 - P0
            to = step(.15, .85, ((x - P0[0]) * v[0] + (y - P0[1]) * v[1]) / max(1e-3, v @ v) + .16 * flow)
        for bx, by, r in p.get("bloom", ()):                 # water ran back: thin inside, a frayed dark rim where it stopped
            cx, cy = A[:2, :2] @ np.array([bx, by], float) + A[:2, 2]; r = r * z; a = np.arctan2(y - cy, x - cx); q = int(bx * 7 + by * 3)      # lobes large and small, like the edge of a cauliflower
            lobe = sum(v * np.sin(n * a + q * (n + 1.3)) for n, v in ((2, .10), (3, .09), (5, .06), (8, .035), (13, .025))); e = np.hypot(x - cx, (y - cy) * 1.12) - r * lobe + r * .07 * cut(noise(14, 41), b, s.i) + .22 * cut(noise(5, 42), b, s.i)
            d = d - .40 * step(r, r * .35, e) - .10 * step(r + .2, r - .6, e) + .50 * np.exp(-np.abs(e - r) / .55) * (e > r) + .50 * np.exp(-((e - r) / .28) ** 2) * (e <= r) + .13 * np.exp(-((e - r * .62) / .5) ** 2)
        d = np.maximum(d * (1 - .13 * g), .06) * p["s"]
        if along is not None: m = m * along
        c0 = -np.log(np.clip(pig(p["c"]), .02, .995)); c1 = -np.log(np.clip(pig(p.get("to") or p["c"]), .02, .995)); c = c0 * (1 - to[..., None]) + c1 * to[..., None]
        s.t[y0:y1, x0:x1] += c * (d * m)[..., None]; s.on[y0:y1, x0:x1] = np.maximum(s.on[y0:y1, x0:x1], m if not wet else np.zeros_like(m)); return m

    def wash(s, p):
        A = p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); l = [q for q, _ in ways(p["d"], A)]; b = s.room(l, 5 + 2 * p.get("soft", 0)); m = s.mask(l, b, p.get("wob", 1) * z, p.get("soft", 0) * z)
        if p.get("thin"): m = step(.72, .9, soft(m, p["thin"] * K * z))                                     # a little smaller than the paper left for it
        if not p.get("soft"): s.on[b[1]:b[3], b[0]:b[2]] = np.maximum(s.on[b[1]:b[3], b[0]:b[2]], m)            # what is left dry is paper too, not a hole
        for d in p.get("bare", ()): m = m * (1 - s.mask([q for q, _ in ways(d, A)], b, .8 * z))
        if p.get("in"): m = m * s.mask([q for q, _ in ways(p["in"], A)], b, 0)
        s.lay(m, b, p, z, A)

    def dry(s, p):
        A = p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); l = [q for q, _ in ways(p["d"], A)]; b = s.room(l); m = s.mask(l, b, p.get("wob", .5) * z); x0, y0, x1, y1 = b
        s.t[y0:y1, x0:x1] *= 1 - m[..., None]; s.on[y0:y1, x0:x1] = np.maximum(s.on[y0:y1, x0:x1], m)

    def brush(s, p):
        A = p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2])))
        for q, closed in ways(p["d"], A):
            if closed: q = np.r_[q, q[:1]]
            l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(4, int(l[-1] / 3)); t = np.linspace(0, l[-1], n); q = np.c_[np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1])]; u = t / max(l[-1], 1); a, e = p.get("ends", (.6, .35)) if not closed else (1, 1)
            g = np.random.default_rng(s.i + 5); wv = np.interp(u, np.linspace(0, 1, 7), g.normal(1, .10, 7)); w = p["w"] * K * z / 2 * wv * (a + (1 - a) * step(0, .3, u)) * (e + (1 - e) * step(1, .62, u))
            b = s.room([q], p["w"] * z + 3); x0, y0, x1, y1 = b; im = Image.new("L", (x1 - x0, y1 - y0)); al = Image.new("L", im.size); d1, d2 = ImageDraw.Draw(im), ImageDraw.Draw(al)
            for (x, y), r, v in zip(q, w, u): o = (x - x0 - r, y - y0 - r, x - x0 + r, y - y0 + r); d1.ellipse(o, fill=255); d2.ellipse(tuple(np.array(o) + (-4, -4, 4, 4)), fill=int(255 * v))
            m = np.clip((soft(np.asarray(im, np.float32) / 255, 1) - .5) * 2.4 + .5, 0, 1); dry = p.get("dry"); along = None
            if dry is not None: v = np.asarray(al, np.float32) / 255; along = step(-.25, .25, 1.9 - 3.4 * np.clip((v - dry) / (1.001 - dry), 0, 1) - cut(grain(), b) * .9)
            if p.get("lift"): s.t[b[1]:b[3], b[0]:b[2]] *= 1 - np.clip(soft(m, .35 * K) * 2.2, 0, 1)[..., None]      # drawn over other things, which do not shine through
            s.lay(m, b, {**p, "pool": p.get("pool", .7)}, z, A, along)

    def pencil(s, p):
        for q, _ in ways(p["d"], p.get("A", ONE)):
            b = s.room([q], 2); x0, y0, x1, y1 = b; im = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(im).line([(x - x0, y - y0) for x, y in q], fill=255, width=max(1, round(p["w"] * K)), joint="curve")
            m = soft(np.asarray(im, np.float32) / 255, 1) * step(-1.3, .6, cut(grain(), b)); s.t[y0:y1, x0:x1] += .95 * m[..., None]; s.on[y0:y1, x0:x1] = np.maximum(s.on[y0:y1, x0:x1], (m > .15) * 1.)

    def paint(s, l):
        for p in l: s.i += 1; getattr(s, p["of"])(p)
        return s

    def around(s, r):
        """All that is painted, gaps up to r closed."""
        im = Image.fromarray((np.clip(s.on, 0, 1) * 255).astype(np.uint8)); n = int(r * K) * 2 + 1
        a = np.asarray(im, np.float32) / 255; a = (soft(a, r * K * .6) > .06).astype(np.float32); a = (soft(a, r * K * .6) > .93).astype(np.float32); return np.maximum(np.clip((soft(a, 2) - .5) * 2 + .5, 0, 1), s.on)

    def picture(s, ground="own"):
        g = grain()[:s.n, :s.n]; gy, gx = np.gradient(soft(g, 1)); lit = 1 + .035 * (-gx - gy) * 1.6; base = PAPER * lit[..., None]
        if ground == "own": a = s.around(.9)
        else:                                                # a loose piece of paper, torn: a pale fibrous rim where the sheet split
            m = soft(s.around(1.5), 3.2 * K); o = m * (1 + .22 * np.clip(cut(noise(40, 51), (0, 0, s.n, s.n)), -2, 2) + .10 * cut(noise(9, 52), (0, 0, s.n, s.n))); a = step(.045, .075, o); rim = step(.19, .13, o + .02 * noise(5, 53)[:s.n, :s.n]); base = base * (1 - .11 * (1 - rim) * step(.26, .15, o) - .03 * (1 - rim))[..., None]
        c = np.clip(base, 0, 1) * np.exp(-s.t); v = np.zeros_like(a); dx, dy = int(.55 * K), int(.95 * K); v[dy:, dx:] = a[:-dy, :-dx]; v = soft(v, .62 * K) * .50; o = a + v * (1 - a)      # it lies on the ground: a shadow below and to the right
        c = (np.clip(c, 0, 1) * a[..., None] + np.array([.10, .11, .20]) * (v * (1 - a))[..., None]) / np.maximum(o, 1e-4)[..., None]; return Image.fromarray((np.dstack([np.clip(c, 0, 1), o]) * 255 + .5).astype(np.uint8), "RGBA")


KEY = ["M-3.4 36C-10 34 -13 30 -13 25A13 13 0 0 1 13 25C13 30 10 34 3.4 36V58H12V63H8V67H12V73H3.4V77H-3.4Z" + disc(0, 25, 6.4),
       "M-3.4 38C-6 39 -15 36 -15 28C-15 20 -8 18 -5 20C-7 11 7 11 5 20C8 18 15 20 15 28C15 36 6 39 3.4 38V78H-3.4V74H-13V68H-9V64H-13V59H-3.4Z" + disc(-8, 27.5, 3.4) + disc(8, 27.5, 3.4) + disc(0, 19, 3),
       "M-3.6 40C-13 36 -16 29 -12 20C-8 12 8 12 12 20C16 29 13 36 3.6 40V62H13V68H3.6V72H11V79H-3.6Z" + "M0 34C-7 30 -8 26 -5.5 21C-3 18 3 18 5.5 21C8 26 7 30 0 34Z"]


THINGS = dict(
    phone=[
        wash("M31 53C35 47 40 45 45 45H63C69 45 74 48 77 53L92 85C94 91 91 94 86 94H22C17 94 14 91 16 85Z", "red", "rose", 1.15, way=(80, 50, 24, 94), bloom=[(82, 86, 15)], bare=[disc(54, 70, 18.5), "M34 55C37 51 40 49 45 49C41 52 38 57 35 64C31 65 31 60 34 55Z"]),
        wash("M38 36H45V45H38ZM63 36H70V45H63Z", "umber", s=1.1),
        wash("M7 35C7 19 28 12 54 12S101 19 101 35C101 42 98 46 91 46H83C77 46 74 43 74 38C74 32 66 29 54 29S34 32 34 38C34 43 31 46 25 46H17C10 46 7 42 7 35Z", "red", "#A5203A", 1.2, way=(20, 14, 95, 46), bloom=[(20, 40, 13)], bare=["M20 26C28 19 40 17 52 17C41 20 31 22 23 29C20 31 17 29 20 26Z"]),
        wash(disc(54, 70, 17), "sand", s=.55), *[wash(disc(54 + 11.6 * math.sin(t * .56), 70 - 11.6 * math.cos(t * .56), 2.5), "indigo", s=1.1, wob=.5) for t in range(-4, 6)], wash(disc(54, 70, 5.6), "red", s=1.1, wob=.6),
        brush("M17 88C6 88 4 78 10 76S16 66 9 63", "umber", 2.6, dry=.7)],
    food=[
        *put([wash("M0 -36C7 -36 10 -28 12 -20C15 -9 27 -3 27 15C27 31 15 38 0 38S-27 31 -27 15C-27 -3 -15 -9 -12 -20C-10 -28 -7 -36 0 -36Z", "yellow", "leaf", 1.2, way=(-26, 0, 24, 14), bloom=[(12, 22, 13)], bare=["M-13 -4C-19 1 -21 9 -19 17C-15 14 -13 4 -10 -3Z"]),
              wash("M14 -6C24 0 25 10 24 18C22 30 12 34 2 35C12 28 16 14 14 -6Z", "coral", "leaf", .7, soft=1.6, way=(20, -4, 4, 34)), wash("M-22 24C-12 36 10 36 22 26C14 38 -14 40 -22 24Z", "green", s=.6, soft=1.2),
              brush("M0 -34C0 -41 3 -45 8 -49", "umber", 3.6, ends=(.7, 1)), wash("M3 -39C10 -52 25 -52 33 -44C26 -35 12 -34 3 -39Z", "green", "leaf", 1.2, way=(4, -40, 32, -44), bare=["M7 -40L28 -44L8 -39Z"])], 6, move=(37, 53)),
        *put([wash("M0 -27C5 -27 8 -21 9 -15C11 -7 20 -2 20 11C20 23 11 28 0 28S-20 23 -20 11C-20 -2 -11 -7 -9 -15C-8 -21 -5 -27 0 -27Z", "leaf", "ochre", 1.3, way=(-14, -20, 14, 24), bare=["M0 -23C3 -23 5 -19 6 -13C8 -4 16 0 16 11C16 20 9 24 0 24S-16 20 -16 11C-16 0 -8 -4 -6 -13C-5 -19 -3 -23 0 -23Z"]),
              wash("M0 -22C3 -22 4 -18 5 -12C7 -3 15 1 15 11C15 19 8 23 0 23S-15 19 -15 11C-15 1 -7 -3 -5 -12C-4 -18 -3 -22 0 -22Z", "yellow", s=.36), brush("M0 -18C0 -8 0 0 0 5", "ochre", 1.3, .8), wash("M0 3C6 5 7 14 0 18C-7 14 -6 5 0 3Z", "ochre", s=.8), wash("M-2.6 7C-.6 9 -.6 13 -2.6 15C-4.6 13 -4.6 9 -2.6 7ZM2.8 7C4.8 9 4.8 13 2.8 15C.8 13 .8 9 2.8 7Z", "umber", s=1.3, wob=.3)], 14, move=(80, 70))],
    messages=[
        *put([wash("M-4.6 -52H4.6V-42H-4.6Z", "brown", "ochre", 1.1), wash("M-7 -45H7V-40H6V-31C7 -21 19 -19 19 -7V38C19 44 15 47 9 47H-9C-15 47 -19 44 -19 38V-7C-19 -19 -7 -21 -6 -31V-40H-7Z", "teal", "green", .95, way=(-10, -40, 10, 40), bloom=[(12, -16, 12)], bare=["M-10 -6L9 -9L11 29L-9 32Z", "M-15 -6C-14 -9 -12 -11 -11 -12L-12 2L-14 20Z"]),
              wash("M-9 -5L8 -8L10 28L-8 31Z", "sand", s=.42), wash("M8 -8C13 -8 14 -3 10 -2L10 28C14 27 14 23 11 22Z", "ochre", s=.7), brush("M-8.5 12L10 9", "red", 3.4, 1.3, ends=(1, 1)), wash(disc(1, 11, 4), "red", s=1.2, wob=.5)], 38, move=(58, 49)),
        dry("M4 86C14 80 24 79 33 75C41 72 47 78 56 78C68 77 72 82 82 82C92 82 99 86 104 90V96H4Z"), wash("M5 87C15 81 25 80 34 76C41 73 47 79 56 79C68 78 72 83 82 83C92 83 99 87 103 91C96 95 82 93 70 93C48 95 22 95 5 87Z", "sand", "ochre", 1.15, way=(60, 76, 40, 98), bloom=[(82, 90, 9)]), brush("M46 85C56 83 66 86 78 86", "brown", 1.5, .6, dry=.3),
        dry("M3 89C16 95 24 90 36 94S58 91 70 95S92 91 105 93C103 101 88 104 62 104C32 105 6 102 3 89Z"), wash("M4 90C16 96 24 91 36 95S58 92 70 96S92 92 104 94C102 100 88 103 62 103C32 104 7 101 4 90Z", "sky", "sea", 1.2, way=(50, 92, 46, 104), bare=["M20 98L38 98L27 100Z", "M66 99L86 98L72 101Z"])],
    mail=[
        wash("M47 60H61V98H47Z", "brown", "umber", 1.1, way=(46, 70, 62, 74), bare=["M50 66L52 66L51.5 88L50 90Z"]),
        dry("M30 20H80C94 20 101 30 101 44V63H8V42C8 28 16 20 30 20Z"), wash("M38 20H80C94 20 101 30 101 44V63H56V42C56 30 49 22 38 20Z", "blue", "teal", 1.05, way=(60, 24, 98, 62), bloom=[(98, 28, 15)], bare=["M58 26C66 24 74 24 82 26C76 28 68 28 60 30Z"]),
        wash("M8 63V41C8 28 16 20 30 20S53 28 53 41V63Z", "sky", "blue", .95, way=(14, 26, 48, 66), bloom=[(16, 62, 13)], bare=["M14 40C14 33 18 28 23 27C19 32 17 40 17 48Z"]), wash("M24 44C24 41 37 41 37 44V48C37 51 24 51 24 48Z", "indigo", s=1.1, wob=.5),
        dry("M71 38V7H95L89 14L95 21H78V38Z"), wash("M72 38V8H93L87 14L93 20H77V38Z", "red", "coral", 1.25, way=(90, 10, 72, 36)), wash(disc(74.5, 41, 3.6), "umber", s=1.1, wob=.5),
        dry("M19 99C25 92 28 85 30 81C33 85 34 89 36 91C38 85 42 79 46 75C45 83 48 87 50 90C54 85 58 83 60 77C63 83 63 87 66 90C70 87 74 85 78 79C77 87 82 92 89 99Z"), wash("M20 98C26 92 28 86 30 82C33 86 34 90 36 92C38 86 42 80 46 76C45 84 48 88 50 91C54 86 58 84 60 78C63 84 63 88 66 91C70 88 74 86 78 80C77 88 82 93 88 98C70 102 38 102 20 98Z", "leaf", "green", 1.2, way=(30, 80, 80, 100))],
    camera=[
        brush("M15 47C3 28 20 7 42 12S66 20 80 11S106 28 94 47", "brown", 4.4, 1.15, ends=(1, 1)),
        wash("M16 43C16 40 18 38 21 38H37L41 30H67L71 38H87C90 38 92 40 92 43V50H16Z", "steel", "slate", .8, way=(20, 36, 90, 46), bare=["M44 33H62L61 35.5H43Z"]), wash("M20 33H31V38H20ZM77 34H88V38H77Z", "slate", s=1.1, wob=.6),
        dry("M10 48H98V60H10Z"), wash("M10 52C10 50 11 49 13 49H95C97 49 98 50 98 52V90C98 94 96 96 92 96H16C12 96 10 94 10 90Z", "brown", "#A4512B", 1.2, way=(90, 52, 14, 94), bloom=[(92, 92, 17)], bare=["M15 54H27L20 57L16 66Z"]), dry(disc(54, 69, 23.6)), dry("M79 54H92V63H79Z"),
        wash(disc(54, 69, 22), "slate", "steel", 1.1, way=(40, 50, 70, 90), bare=[disc(54, 69, 15.8)]), wash(disc(54, 69, 14.6), "blue", "indigo", 1.35, way=(44, 80, 62, 56), bare=["M45 66C45 61 49 58 53 57.5C50 60 48 63 47.5 67Z", disc(60, 76, 1.8)]), wash("M80 55H91V62H80Z", "yellow", s=1., wob=.5)],
    browser=[
        brush("M37 9C64 -1 95 16 96 45S75 86 50 83", "ochre", 5.4, 1.3, ends=(.9, .9)), wash(disc(38, 9.5, 4.4), "ochre", s=1.4, wob=.5),
        wash("M49 82H60V90H49Z", "ochre", "brown", 1.3), wash("M29 100C29 93 38 90 54 90S80 93 80 100C80 102 78 103 75 103H34C31 103 29 102 29 100Z", "brown", "umber", 1.2, way=(34, 92, 76, 102), bare=["M37 95C41 93.5 46 93 51 93L38 97Z"]),
        dry(disc(52, 45, 35)), wash(disc(52, 45, 34.5), "sea", "blue", 1.1, way=(34, 22, 72, 74), bloom=[(82, 70, 17)]), *[dry(q) for q in ("M39 37C41 33 47 32 52 32.5C57 32 62 33 65 35C67 40 69 44 75 45C74 50 69 54 67 58C67 64 62 71 57 74C53 73 52 67 51 62C50 58 50 55 48 53C43 54 37 52 36 47C35 43 37 40 39 37Z", "M41 28C39 24 44 22 47 20C48 15 54 12 60 13C67 14 75 20 80 28C82 33 78 35 75 32C72 35 68 33 66 30C62 32 60 29 57 28C55 30 52 27 49 28C46 31 42 31 41 28Z", "M19 43C25 44 30 49 30 54C29 61 26 66 23 65C18 58 17 50 19 43Z")],
        wash("M39 37C41 33 47 32 52 32.5C57 32 62 33 65 35C67 40 69 44 75 45C74 50 69 54 67 58C67 64 62 71 57 74C53 73 52 67 51 62C50 58 50 55 48 53C43 54 37 52 36 47C35 43 37 40 39 37Z", "leaf", "ochre", 1.15, way=(60, 66, 50, 34), wob=.6, thin=.9), wash("M41 28C39 24 44 22 47 20C48 15 54 12 60 13C67 14 75 20 80 28C82 33 78 35 75 32C72 35 68 33 66 30C62 32 60 29 57 28C55 30 52 27 49 28C46 31 42 31 41 28Z", "green", "leaf", 1.1, way=(44, 26, 78, 30), wob=.6, thin=.9), wash("M19 43C25 44 30 49 30 54C29 61 26 66 23 65C18 58 17 50 19 43Z", "leaf", "green", 1.1, way=(20, 46, 26, 64), wob=.6, thin=.9)],
    photos=[
        brush("M3 20C22 31 40 32 56 27S90 14 105 19", "umber", 1.7, 1.2, ends=(1, 1)),
        *put([wash("M-23 -27H23V29H-23Z", "sand", s=.34), wash("M-18.5 -22H18.5V16H-18.5Z", "sky", "coral", .9, way=(0, -22, 0, 2), bare=[disc(8, -9, 5)]), wash(disc(8, -9, 4.4), "yellow", s=1.2, wob=.5), dry("M-18.5 3.4C-12 -8.6 -6 -7.6 0 .4C6 -5.6 12 -3.6 18.5 4.4V16H-18.5Z"), wash("M-18.5 4C-12 -8 -6 -7 0 1C6 -5 12 -3 18.5 5V16H-18.5Z", "green", "pine", 1.2, way=(0, -6, 0, 16)), dry("M-3.8 -35.5H3.8V-19.5H-3.8Z"), wash("M-3.4 -35H3.4V-20H-3.4Z", "ochre", "brown", 1.3, wob=.6)], 7, move=(29, 62)),
        *put([wash("M-22 -27H22V29H-22Z", "sand", s=.34), wash("M-17.5 -22H17.5V16H-17.5Z", "yellow", "ochre", .85, way=(0, -22, 0, 16), bloom=[(-14, 14, 13)]), brush("M0 14C-1 8 0 4 0 0", "green", 2.8, 1.2, ends=(1, 1)), *[dry(egg(9.3 * math.sin(t * 1.2566), -5 - 9.3 * math.cos(t * 1.2566), 5.8, 5.8)) for t in range(5)], dry(disc(0, -5, 6)), *[wash(egg(9 * math.sin(t * 1.2566), -5 - 9 * math.cos(t * 1.2566), 5.4, 5.4), "red", "rose", 1.1, wob=.7) for t in range(5)], wash(disc(0, -5, 4), "indigo", s=1.2, wob=.5), dry("M-3.8 -35.5H3.8V-19.5H-3.8Z"), wash("M-3.4 -35H3.4V-20H-3.4Z", "ochre", "brown", 1.3, wob=.6)], -8, move=(79, 57))],
    calendar=[
        dry("M17 15H91V96H18Z"), wash("M16 14H92V31H16Z", "red", "#A5203A", 1.2, way=(20, 16, 90, 30), bare=[disc(54, 21, 5), "M21 18H38L22 21Z"]), wash(disc(54, 21, 3.4), "slate", s=1.3, wob=.4),
        wash("M17 33H91V80L73 98H17Z", "sand", "ochre", .55, way=(30, 40, 96, 110), bloom=[(24, 92, 17)]), dry("M92 79C84 77 77 77 73 79C74 86 74 93 72 99H92Z"), wash("M91 80C84 78 78 78 74 80C75 86 75 92 73 98Z", "ochre", "brown", .95, way=(88, 80, 74, 90)), wash("M91 82L74 99L91 97Z", "shade", s=.8), wash("M17 98H73L70 102H20Z", "ochre", "brown", .9),
        brush("M29 46C35 39 49 41 47 52C46 58 40 60 36 60C44 60 51 64 49 73C47 83 33 85 27 77", "indigo", 6.2, 1.3, ends=(.6, .6)), brush("M61 50C66 48 69 45 71 41V80", "indigo", 6.4, 1.3, ends=(.5, .9))],
    music=[
        *put([wash("M0 -13C7 -17 19 -15 20 -5C20 -1 18 2 19 5L13 6C10 10 10 15 14 20L21 20C20 24 25 28 25 35C25 46 14 50 0 50S-25 46 -25 35C-25 28 -20 24 -21 20L-14 20C-10 15 -10 10 -13 6L-19 5C-18 2 -20 -1 -20 -5C-19 -15 -7 -17 0 -13Z", "orange", "brown", 1.35, way=(-18, 0, 22, 44), bloom=[(-17, 40, 13)], bare=["M-15 -5C-15 -9 -11 -11 -7 -10.5C-11 -8 -12 -5 -12.5 -2Z", "M18 28C22 33 21 40 16 44C18 38 19 33 18 28Z"]),
              dry("M-4.4 -44H4.4L5.4 17H-5.4Z"), dry("M-9 23H9L7.5 28.5H-7.5Z"), dry("M-5 31H5L3.6 48H-3.6Z"), wash("M-3.4 -44H3.4L4.4 16H-4.4Z", "umber", s=1.5, wob=.5), wash("M-3.6 -44C-5 -50 -4 -57 1 -57C6 -57 7 -51 3.6 -44Z", "brown", "umber", 1.3, wob=.6), brush("M-9 -50H9M-8 -45.5H8", "umber", 2.2, 1.3, ends=(1, 1)), wash("M-8 24H8L6.5 27.5H-6.5Z", "sand", s=1.1, wob=.4), wash("M-4 32H4L2.6 47H-2.6Z", "umber", s=1.4, wob=.5),
              brush("M-9 14C-6 17 -14 26 -11 30M9 14C6 17 14 26 11 30", "umber", 2.2, 1.4, ends=(1, 1))], 32, move=(45, 57)),
        dry("M42 97L52 104L58 97L48 90Z"), brush("M49 99L99 24", "brown", 3.8, 1.3, ends=(1, 1)), wash("M44 97L52 102L56 97L48 92Z", "umber", s=1.4, wob=.5)],
    weather=[
        wash("M10 92C16 85 34 86 48 84S86 82 98 90C102 96 84 101 58 101S6 100 10 92Z", "sky", "blue", .95, way=(20, 88, 80, 98), bare=["M22 91L40 89L26 93Z"]), brush("M62 96C74 97 84 95 94 92", "blue", 1.8, .9, dry=.2), wash("M58 95C66 92 80 92 88 95C80 98 66 98 58 95Z", "coral", s=.5, soft=1.),
        *put([dry("M-3.6 28H3.6V35C4 39.6 9.6 39.6 9.6 35V32H16.6V37C16 49 -3 49 -3.6 36Z", wob=.4), brush("M0 -11V35C0 44 13 44 13 34", "umber", 4, 1.35, ends=(1, 1)), dry("M-46 0C-44 -26 -26 -41 0 -44C26 -41 44 -26 46 0C39 -7 30 -7 22 1C13 -7 5 -9 0 -9S-13 -7 -22 1C-30 -7 -39 -7 -46 0Z"), wash("M-46 0C-44 -26 -26 -41 -2 -43C-16 -32 -22 -18 -22 1C-30 -7 -39 -7 -46 0Z", "orange", "red", 1.15, way=(-14, -40, -40, 0), bloom=[(-40, -4, 15)]), wash("M-20.5 1C-20 -18 -13 -34 0 -43C13 -34 20 -18 20.5 1C13 -7 5 -9 0 -9S-13 -7 -20.5 1Z", "yellow", "orange", 1.1, way=(0, -42, 4, 2), bare=["M-13 -12C-11 -22 -8 -29 -4 -34C-6 -26 -8 -18 -9 -11Z"]), wash("M46 0C44 -26 26 -41 2 -43C16 -32 22 -18 22 1C30 -7 39 -7 46 0Z", "red", "#A5203A", 1.15, way=(14, -40, 42, 0), bloom=[(30, -30, 12)]), wash("M-1.8 -50H1.8V-42H-1.8Z", "umber", s=1.3, wob=.4)], 9, move=(56, 52), size=.97)],
    settings=[
        *put([wash("M-7.5 53C-7.5 59 7.5 59 7.5 53L6.5 -1C13 -3 19 -8 20 -14H-4V-24L-8 -50C-19 -45 -25 -34 -23 -23C-21 -12 -15 -4 -7.5 -1Z", "sky", "blue", 1.15, way=(-22, -40, 6, 4), bloom=[(-14, -34, 10)], bare=[disc(0, 49, 3.4), "M-18 -26C-18 -34 -15 -40 -11 -43L-12 -30L-14 -20Z"]), dry("M-7.3 13L7 10L8 53C8 59.5 -8 59.5 -8 53Z", wob=.4), wash("M-6.9 14L6.7 11L7.5 53C7.5 59 -7.5 59 -7.5 53Z" + disc(0, 49, 3.6), "red", "orange", 1.2, way=(-4, 54, 4, 12), wob=.7, bloom=[(4, 50, 8)], bare=["M-4 20L-1.5 19L-2.5 38L-4.5 40Z"]),
              dry("M-4 -27H12V-2H-2Z"), wash("M-1.5 -17H21C25 -26 22 -39 14 -48L7 -45L10 -25H-1.5Z", "blue", "sky", 1.1, way=(2, -20, 18, -44), bare=["M13 -42C17 -36 18 -30 17 -25L15 -25Z"]), wash("M1 -12H12V-4H1Z", "ochre", "brown", 1.4, wob=.5), brush("M4 -12V-4M8.4 -12V-4", "umber", 1.2, 1.3, ends=(1, 1))], 38, move=(47, 56)),
        *put([wash("M-14 0L-7 -12.5H7L14 0L7 12.5H-7Z" + disc(0, 0, 6), "ochre", "brown", 1.3, way=(-10, -10, 10, 12), bare=["M-10 -2L-5.5 -10H-2L-7 -1Z"])], 12, move=(86, 84))],
    passwords=[
        *[q for t, c, e, m in ((47, "steel", "slate", 0), (-47, "ochre", "brown", 1), (0, "coral", "#8A3B25", 2)) for q in put([
            dry(KEY[m], wob=.4), wash(KEY[m], c, e, 1.25, way=(-6, 16, 6, 78), wob=.7, thin=.5)], t, move=(54, 25), size=.88)],
        dry(disc(54, 21, 17.6) + disc(54, 21, 11.4), wob=.4), wash(disc(54, 21, 17) + disc(54, 21, 12.2), "slate", "steel", 1.35, way=(40, 8, 68, 36), wob=.6, bare=["M41 14C43 10 47 7 51 6L45 13L42 18Z"])],
)


# ---- The other 49
on = lambda d, c, to=None, s=1.1, **k: [dry(d, wob=k.get("wob", 1) * .6), wash(d, c, to, s, **{"thin": .5, **k})]      # lies in front of what is there, a hair of dry paper round it
dab = lambda x, y, r, c, to=None, s=1.1, **k: on(disc(x, y, r), c, to, s, **{"wob": .6, "thin": .3, **k})
rod = lambda d, c, w, s=1.2, **k: brush(d, c, w, s, **{"ends": (1, 1), **k})
tuft = lambda x, y, s=1., c="leaf", to="green": put([wash("M-12 0C-9 -4 -9 -8 -8 -11C-5 -8 -4 -5 -3 -3C-2 -8 0 -12 2 -15C3 -10 3 -7 3 -3C5 -6 7 -9 10 -11C9 -6 10 -3 13 0C6 2 -6 2 -12 0Z", c, to, 1.2, wob=.7)], move=(x, y), size=s)
put_path = lambda x, y, d, r, a: disc(round(x + d * math.cos(math.radians(a)), 2), round(y + d * math.sin(math.radians(a)), 2), r)
THINGS.update(
    maps=[
        *on("M8 32L37 22V84L8 94Z", "sand", "leaf", .85, way=(10, 40, 30, 90), bloom=[(14, 84, 14)]), *on("M37 22L69 33V96L37 84Z", "leaf", "green", .8, way=(40, 30, 66, 96), bare=["M37 58C47 52 56 62 69 55V62C56 69 47 59 37 65Z"]), *on("M69 33L100 23V85L69 96Z", "sand", "ochre", .85, way=(72, 30, 98, 90), bloom=[(94, 34, 13)]),
        wash("M8 70C18 60 27 68 37 59V64C27 73 18 66 8 76ZM37 59C47 53 56 63 69 56V61C56 68 47 58 37 64ZM69 56C80 50 90 62 100 54V59C90 67 80 55 69 61Z", "sea", "blue", 1.1, wob=.5), rod("M17 84L24 78M29 72L34 62M39 50L45 46M52 45L59 47M66 44L73 41M79 39L84 38", "red", 2.8), *dab(88, 38, 4.6, "red", s=1.2), *on("M12 40L19 29L26 36L31 33L33 43L12 49Z", "green", "pine", 1.),
        *on("M72 84C72 76 79 73 87 74S101 80 100 87S91 98 83 97S72 91 72 84Z", "violet", "indigo", 1.1, way=(74, 76, 98, 96), bare=["M77 81C79 78 83 77 87 77C83 79 81 81 79 84Z"])],
    clock=[
        rod("M36 84L28 97M72 84L80 97", "umber", 5), rod("M54 25V14M48 13H60", "umber", 3.6), wash("M15 33C12 20 24 9 38 14C42 16 43 18 43 20L20 38C17 37 16 35 15 33Z", "yellow", "ochre", 1.25, way=(20, 12, 34, 36), bare=["M20 27C20 21 25 17 30 16C26 20 24 24 23 29Z"]), wash("M93 33C96 20 84 9 70 14C66 16 65 18 65 20L88 38C91 37 92 35 93 33Z", "yellow", "ochre", 1.25, way=(70, 12, 90, 36)),
        *on(disc(54, 57, 34), "teal", "green", 1.15, way=(30, 30, 76, 84), bloom=[(30, 80, 15)], bare=["M27 46C29 38 35 32 42 29C37 35 33 41 31 48Z"]), *dab(54, 57, 24.4, "sand", "ochre", .45, bloom=[(66, 70, 10)]),
        *[wash(disc(54 + 19.5 * math.sin(t * math.pi / 6), 57 - 19.5 * math.cos(t * math.pi / 6), 2.1 if t % 3 == 0 else 1.2), "umber", s=1.2, wob=.3) for t in range(12)], rod("M54 57L43 49", "indigo", 4.6), rod("M54 57L66 42", "indigo", 3.6), *dab(54, 57, 3.6, "red")],
    video=[
        rod("M48 72L28 100M52 72L54 101M56 72L80 100", "brown", 4.6), *on("M22 45H74V74H22Z", "sea", "blue", 1.15, way=(24, 46, 70, 74), bloom=[(28, 72, 13)], bare=["M27 49H45L28 53Z"]), *on("M74 52H82L97 44V77L82 69H74Z", "brown", "umber", 1.2, way=(76, 50, 96, 74), bare=["M85 53L92 49V56Z"]), *on("M12 52H22V60H12Z", "brown", s=1.1),
        *dab(36, 27, 18.5, "red", "#A5203A", bloom=[(24, 20, 10)]), *dab(66, 32, 14, "orange", "red", bloom=[(72, 40, 8)]), *[q for a in range(5) for q in dab(36 + 10.6 * math.cos(a * 1.2566), 27 + 10.6 * math.sin(a * 1.2566), 3.6, "sand", s=.4)], *[q for a in range(4) for q in dab(66 + 8 * math.cos(a * 1.571 + .5), 32 + 8 * math.sin(a * 1.571 + .5), 2.8, "sand", s=.4)], *dab(36, 27, 2.6, "umber"), *dab(66, 32, 2.2, "umber"), *dab(62, 60, 5, "yellow")],
    files=put([
        wash("M-28 -49L26 -47L26 0L-29 4Z", "sand", s=.8), *on("M-34 -40L20 -43L24 4L-34 4Z", "sand", "ochre", .95, bloom=[(14, -32, 11)]), rod("M-26 -33L10 -35M-26 -26L4 -27.6", "steel", 1.8, .8), *on("M-20 -31L35 -33L36 4L-20 4Z", "sky", s=.8), rod("M-12 -25L28 -26.4", "steel", 1.8, .8),
        *on("M-42 -18H-14L-8 -10H42V41H-42Z", "leaf", "green", 1.15, way=(-36, -14, 38, 40), bloom=[(-26, 34, 18)], bare=["M-37 -13H-19L-36 -9Z"]), *on("M-42 -1L42 -4V4L20 13C8 18 -8 18 -20 13L-42 6Z", "green", "pine", .9, wob=.7),
        rod("M0 11C-9 15 -9 27 0 29C9 27 9 15 0 11", "brown", 2.2, lift=1), *dab(0, 10, 5, "red", s=1.2), *dab(0, 30, 5, "red", "#A5203A", 1.2), rod("M3 32C8 36 14 34 18 38", "brown", 2, lift=1)], -7, move=(54, 57)),
    store=[
        wash("M15 34H20V98H15ZM88 34H93V98H88Z", "brown", "umber", 1.2, wob=.6), wash("M20 38H88V69H20Z", "indigo", s=.55), *[q for i in range(6) for q in on(f"M{12 + 14 * i + max(0, 7 - 2.4 * i)} 11H{26 + 14 * i - max(0, 2.4 * i - 5)}L{24 + 14 * i + (i - 2) * 1.6} 36C{24 + 14 * i + (i - 2) * 1.6} 45 {10 + 14 * i + (i - 3) * 1.6} 45 {10 + 14 * i + (i - 3) * 1.6} 36Z", ("red", "sand")[i % 2], ("#A5203A", "sand")[i % 2], (1.2, .35)[i % 2], **({"bloom": [(16, 38, 11)]} if i == 0 else {"bloom": [(74, 16, 10)]} if i == 4 else {}))],
        *[q for x, y, c in ((29, 66, "orange"), (39, 63, "orange"), (34, 60, "orange"), (49, 66, "leaf"), (59, 66, "leaf"), (54, 59, "green"), (69, 66, "red"), (79, 66, "red"), (74, 60, "red")) for q in dab(x, y, 5.6, c)],
        *on("M11 69H97V98H11Z", "ochre", "brown", 1.15, way=(14, 70, 94, 98), bloom=[(84, 94, 16)]), rod("M13 79H95M13 89H95", "umber", 1.8, .9), *on("M38 74H70V88H38Z", "sand", s=.4), rod("M44 81H64", "indigo", 2.4)],
    notes=[
        *on("M54 32C42 24 22 24 9 30L5 90C20 84 42 84 54 93C66 84 88 84 103 90L99 30C86 24 66 24 54 32Z", "brown", "umber", 1.1), *on("M54 32C42 23 24 23 12 27L9 83C22 78 42 78 54 87Z", "sand", "ochre", .45, way=(40, 30, 10, 90), bloom=[(16, 74, 14)]), *on("M54 32C66 23 84 23 96 27L99 83C86 78 66 78 54 87Z", "sand", "ochre", .5, way=(92, 30, 56, 80), bloom=[(90, 38, 13)]),
        rod("M19 39C28 36 38 37 46 40M18 49C27 46 37 47 46 50M17 59C26 56 36 57 46 60M17 69C26 66 32 66 38 68", "sea", 2.2, .85), wash("M54 32V87L48 82V31Z", "shade", s=.5),
        *put([*on("M-5 -36H5V26H-5Z", "yellow", "orange", 1.25, way=(-5, 0, 5, 0), wob=.5), *on("M-5 -46C-5 -50 5 -50 5 -46V-40H-5Z", "rose", s=1.1, wob=.4), *on("M-5 -41H5V-35H-5Z", "steel", s=1., wob=.4), *on("M-5 26H5L0 41Z", "sand", s=.6, wob=.4), wash("M-1.8 35.6H1.8L0 41Z", "umber", s=1.4, wob=.2)], 40, move=(73, 45))],
    calculator=[
        rod("M24 16V94M84 16V94", "brown", 1), *[rod(f"M20 {y}H88", "umber", 2.2) for y in (28, 45, 62, 79)], *[q for y, c, X in ((28, "red", (27, 38, 49, 78)), (45, "yellow", (27, 57, 68, 79)), (62, "teal", (27, 38, 68, 79)), (79, "blue", (27, 38, 49, 60))) for x in X for q in on(egg(x, y, 5.6, 7.4), c, None, 1.2, wob=.6, thin=.3, **({"bloom": [(x + 3, y + 4, 4.5)]} if (x + y) % 3 == 0 else {}))],
        *on("M10 10H20V97H10Z", "brown", "ochre", 1.15, way=(12, 90, 14, 20), bloom=[(12, 88, 12)]), *on("M88 10H98V97H88Z", "brown", "ochre", 1.15, way=(90, 14, 92, 96), bloom=[(97, 24, 11)]), *on("M6 9H102V19H6Z", "brown", "umber", 1.15, way=(6, 10, 100, 18)), *on("M6 89H102V99H6Z", "umber", "brown", 1.1, way=(6, 90, 100, 98))],
    games=put([
        rod("M0 -46V-22", "brown", 6), *dab(0, -47, 5, "red"), *on("M-10 -24C-4 -28 4 -28 10 -24L36 -10C40 -7 40 -3 37 0H-37C-40 -3 -40 -7 -36 -10Z", "red", "orange", 1.2, way=(-30, -14, 30, -8), bloom=[(24, -4, 13)], bare=["M-26 -9L-10 -18L-20 -7Z"]), *on("M-37 0H37C35 5 32 9 28 12H-28C-32 9 -35 5 -37 0Z", "yellow", "ochre", 1.2, wob=.7), *on("M-28 12H28C24 19 16 25 8 29H-8C-16 25 -24 19 -28 12Z", "teal", "blue", 1.2, bloom=[(-16, 22, 10)]), *on("M-8 29H8L2 45H-2Z", "umber", "brown", 1.2, wob=.6)], 14, move=(50, 53), size=.92) + [
        *dab(20, 86, 11, "blue", "sky", bloom=[(26, 92, 7)], bare=["M14 82C15 79 18 78 20 78L16 85Z"]), wash("M13 90C18 82 24 88 27 80C28 88 22 94 13 90Z", "indigo", s=.8), *dab(90, 89, 9.5, "green", "leaf", bare=["M85 86C86 83 88 82 90 82L87 88Z"]), wash("M83 92C88 86 92 92 97 86C97 93 90 98 83 92Z", "yellow", s=.9)],
    health=[
        *on("M27 8H53V22H27Z", "slate", "indigo", 1.1, bare=["M31 11H36V19H31Z"]), *on("M30 23H50V31C50 36 66 37 66 48V92C66 96 63 99 59 99H21C17 99 14 96 14 92V48C14 37 30 36 30 31Z", "brown", "#B4562A", 1.25, way=(60, 40, 18, 92), bloom=[(22, 92, 17)], bare=["M20 50C20 45 24 42 28 41C25 46 24 52 24 58H20Z"]), *on("M14 57H66V85H14Z", "sand", s=.4),
        wash("M40 82C30 78 28 68 40 60C52 68 50 78 40 82Z", "leaf", "green", 1.15, way=(30, 62, 50, 82), wob=.5), rod("M40 84V68", "pine", 1.6), *put([*on("M0 -26C8 -26 12 -18 10 -9C8 -3 4 -1 3 3L4 40C4 45 -4 45 -4 40L-3 3C-4 -1 -8 -3 -10 -9C-12 -18 -8 -26 0 -26Z", "sky", "blue", 1.1, way=(-8, -20, 8, 40), bloom=[(4, -18, 8)], bare=["M-6 -14C-6 -19 -3 -22 0 -22C-2 -18 -3 -14 -3 -9Z", "M-1 14H1.4L1 36L-.8 34Z"])], 12, move=(86, 52))],
    contacts=[
        *tuft(18, 98, 1.), *tuft(90, 98, .9), *on("M12 30H24V98H12Z", "brown", "umber", 1.15, way=(14, 34, 22, 96), bloom=[(14, 88, 12)]), *on("M84 24H96V98H84Z", "brown", "umber", 1.15, way=(86, 30, 94, 96)), *on("M81 18H99V25H81Z", "umber", s=1.1), *on("M28 56H82V63H28ZM28 80H82V87H28Z", "sea", "blue", 1.05, wob=.6),
        *[q for i in range(5) for q in on(f"M{29 + 11 * i} {45 - 4 * math.sin(i * .785):.1f}L{33.5 + 11 * i} {39 - 4 * math.sin(i * .785):.1f}L{38 + 11 * i} {45 - 4 * math.sin(i * .785):.1f}V95H{29 + 11 * i}Z", "sky", "blue", 1.05, way=(30, 40, 40, 96), wob=.7, **({"bloom": [(50, 90, 13)]} if i == 2 else {}))], *on("M36 62H74V79H36Z", "sand", "ochre", .6, bloom=[(68, 64, 8)]), rod("M42 68H68M42 73H58", "umber", 2),
        *on("M2 31C2 25 34 25 34 31C34 37 2 37 2 31Z", "yellow", "ochre", 1.2, way=(4, 28, 32, 34)), *on("M8 30C8 18 11 12 18 12S28 18 28 30C22 32 14 32 8 30Z", "yellow", "ochre", 1.15, way=(10, 14, 28, 30), bloom=[(25, 17, 7)]), *on("M8 24C14 27 22 27 28 24V30C22 32 14 32 8 30Z", "red", s=1.2, wob=.5)],
    wallet=[
        *on("M20 44C10 58 6 74 14 86C22 97 74 97 82 86C90 74 86 58 76 44Z", "rose", "#8A2F56", 1.2, way=(20, 50, 80, 92), bloom=[(20, 84, 17)], bare=["M21 58C23 53 25 50 27 48C26 56 23 64 21 72C19 68 19 63 21 58Z"]), wash("M34 52C32 62 30 70 32 78C29 70 29 60 34 52ZM60 52C64 62 66 70 64 78C69 70 67 60 60 52Z", "#8A2F56", s=.7, wob=.6),
        *on("M16 45C16 28 30 20 48 20S80 28 80 45L74 46C73 34 63 27 48 27S23 34 22 46Z", "yellow", "ochre", 1.3, way=(20, 24, 78, 44)), *dab(42, 16, 6.4, "ochre", "brown", 1.2), *dab(54, 16, 6.4, "yellow", "ochre", 1.2),
        *dab(86, 84, 13, "ochre", "brown", 1.15, bloom=[(94, 90, 8)]), wash(disc(86, 84, 9.4) + disc(86, 84, 7.4), "brown", s=.9, wob=.4), *dab(72, 93, 8.4, "yellow", "ochre", 1.2), wash(disc(72, 93, 5.8) + disc(72, 93, 4.4), "brown", s=.8, wob=.3)],
    bank=[
        *on("M22 34C14 37 12 42 12 48V88C12 95 17 99 24 99H84C91 99 96 95 96 88V48C96 42 94 37 86 34Z", "sky", "sea", .95, way=(20, 40, 90, 96), bloom=[(86, 50, 13)], bare=["M19 46C19 42 22 40 25 39L23 74L19 82Z"]),
        *[q for i, (x, y) in enumerate(((26, 90), (44, 92), (62, 91), (80, 90), (34, 81), (53, 82), (71, 80), (86, 78), (24, 73), (43, 72), (61, 72), (78, 69), (34, 64), (52, 62))) for q in on(egg(x, y, 10, 5.4), ("yellow", "ochre", "orange")[i % 3], ("ochre", "brown", "brown")[i % 3], 1.15, wob=.6, thin=.3)],
        *on("M16 30C8 32 5 38 9 43C16 38 22 46 30 40C38 46 44 38 54 44C64 38 70 46 78 40C86 46 92 38 99 43C103 38 100 32 92 30Z", "red", "#A5203A", 1.15, way=(10, 32, 98, 42), bloom=[(88, 38, 10)]), *on("M20 27H88V33H20Z", "sand", "ochre", .9, wob=.5), *on("M20 26C20 14 36 9 54 9S88 14 88 26Z", "red", "coral", 1.15, way=(80, 12, 26, 26), bloom=[(34, 16, 12)]), *[q for x, y in ((40, 20), (54, 15), (68, 20)) for q in dab(x, y, 2.6, "sand", s=.3)]],
    shopping=[
        *put([*on("M-4 20C-5 0 -4 -14 -8 -30L-1 -20L2 -38L6 -20L14 -28C8 -12 7 2 6 20Z", "green", "leaf", 1.2, way=(2, -36, 2, 4)), *on("M-4 2H6V24H-4Z", "sand", s=.4)], -14, move=(34, 40)), *put([*on("M-8 30V-26C-8 -34 8 -34 8 -26V30Z", "ochre", "brown", 1.15, way=(-8, -20, 8, 20), bloom=[(4, -22, 8)], bare=["M-3 -20L4 -16L3 -13L-4 -17ZM-4 -8L4 -4L3 -1L-4 -5Z"])], 20, move=(70, 38)),
        *[q for x, y in ((46, 48), (60, 50)) for q in dab(x, y, 9.4, "yellow", "orange", 1.15, bare=[disc(x - 3, y - 4, 1.8)])], rod("M14 58C16 6 92 6 94 58", "brown", 5.4, lift=1), *on("M8 56H100L90 95C89 98 87 99 84 99H24C21 99 19 98 18 95Z", "ochre", "brown", 1.15, way=(14, 58, 90, 98), bloom=[(84, 90, 17)]),
        rod("M13 66C30 70 78 70 96 66M15 76C32 80 76 80 93 76M18 87C34 91 74 91 90 87", "umber", 1.9, .8), rod("M28 62L32 97M42 63L44 98M56 63V98M70 63L67 98M83 62L78 97", "umber", 1.9, .7), *on("M5 52H103V61H5Z", "brown", "ochre", 1.15, wob=.6)],
    flights=[
        wash("M4 90C16 84 30 90 44 86S76 90 104 85C106 92 96 98 70 98S4 100 4 90Z", "sky", "sea", 1.05, bloom=[(22, 94, 11)], bare=["M52 92L72 91L60 95Z"]), rod("M40 60L36 78M66 60L68 78", "umber", 2.8), *on("M16 78H84C90 78 94 75 97 71C97 80 92 87 84 87H24C19 87 16 83 16 78Z", "orange", "red", 1.2, way=(18, 80, 94, 82)),
        *on("M8 44L22 45C30 40 44 37 60 37H74C86 38 92 43 92 50C92 58 84 62 72 62H44C28 62 16 54 8 44Z", "yellow", "orange", 1.25, way=(80, 40, 20, 60), bloom=[(34, 56, 13)]), *on("M5 24C10 22 16 24 18 28L26 44L12 45Z", "red", "#A5203A", 1.2), *on("M56 38C58 31 64 29 70 30C75 31 78 34 79 39Z", "sky", "sea", .8), rod("M58 38L54 30M70 38L72 30", "umber", 2.2), *on("M28 22H90C95 22 95 31 90 31H28C23 31 23 22 28 22Z", "red", "coral", 1.2, way=(30, 24, 90, 30), bloom=[(82, 28, 9)]), *dab(94, 50, 4.4, "umber"), rod("M97 32V68", "umber", 3)],
    travel=[
        *on("M38 30V20C38 14 42 11 47 11H61C66 11 70 14 70 20V30H63V21C63 19 62 18 60 18H48C46 18 45 19 45 21V30Z", "umber", "brown", 1.2, wob=.7), *on("M12 28H96C100 28 102 31 102 35V88C102 93 99 96 95 96H13C9 96 6 93 6 88V35C6 31 8 28 12 28Z", "ochre", "brown", 1.2, way=(12, 30, 98, 96), bloom=[(80, 38, 17)], bare=["M20 33H40L22 36.4Z"]),
        *on("M6 36C6 31 8 28 12 28H20L6 44ZM102 36C102 31 100 28 96 28H88L102 44ZM6 80L20 96H13C9 96 6 93 6 88ZM102 80L88 96H95C99 96 102 93 102 88Z", "umber", s=1.1, wob=.6), *on("M22 29H29V95H22ZM79 29H86V95H79Z", "umber", "brown", 1.05, wob=.5), *put([*on("M-13 -10H13V10H-13Z", "sea", "sky", 1.05, wob=.6), *on("M-9 6L-2 -4L3 3L6 0L10 6Z", "sand", s=.4, wob=.4)], -12, move=(46, 52)), *dab(64, 72, 10, "red", "coral", 1.15), *on("M57 73L64 65L71 73L67 73V78H61V73Z", "sand", s=.35, wob=.4), *put(on("M-10 -6H10V6H-10Z", "leaf", "green", 1.1, wob=.5), 9, move=(42, 80))],
    car=[
        wash("M3 88C20 82 60 86 105 84C107 92 96 97 60 97S2 98 3 88Z", "sand", "ochre", 1.05, bloom=[(18, 92, 9)]), *on("M9 76C6 62 10 55 24 53L33 35C36 28 42 25 50 25H62C72 25 78 29 82 37L88 52C98 54 101 60 100 76C100 80 98 82 94 82H14C11 82 9 80 9 76Z", "teal", "sea", 1.2, way=(20, 40, 96, 82), bloom=[(48, 74, 18)], bare=["M15 62C16 59 19 58 23 57.6L20 62Z"]),
        *on("M33 51L39 37C41 33 44 32 49 32H53V51Z", "sky", s=.5, wob=.6), *on("M58 32H62C69 32 73 34 76 40L81 51H58Z", "sky", s=.5, wob=.6), rod("M10 73H99", "sand", 2.4, .5, lift=1), *[q for x in (28, 80) for q in dab(x, 82, 12.4, "slate", "umber", 1.25)], *[q for x in (28, 80) for q in dab(x, 82, 5.6, "sand", s=.6)], *dab(96, 62, 4, "yellow", s=1.2), rod("M61 57H68", "umber", 2.6)],
    train=[
        wash("M36 26C30 22 32 14 40 14C42 6 54 5 58 11C66 5 78 9 78 16C88 14 96 20 92 26C88 31 74 26 66 28C56 31 44 31 36 26Z", "shade", "sky", .8, way=(34, 20, 92, 20), bloom=[(84, 20, 9), (50, 18, 9)]), *on("M28 34H40L38 52H30Z", "slate", "indigo", 1.15, wob=.7), *on("M25 30H43V36H25Z", "umber", s=1.1, wob=.6), *on("M60 34H98V42H60Z", "red", "#A5203A", 1.2, wob=.7), *on("M64 42H94V84H64Z", "green", "pine", 1.15, way=(66, 44, 92, 84), bloom=[(88, 78, 13)]), *on("M71 47H87V61H71Z", "yellow", s=.7, wob=.6),
        *on("M18 50H66V78H18C12 74 12 54 18 50Z", "green", "teal", 1.15, way=(60, 52, 16, 78), bloom=[(24, 54, 13)], bare=["M24 54H54L26 58Z"]), rod("M34 51V77M50 51V77", "yellow", 3, 1.2, lift=1), *on("M48 50C48 42 58 42 58 50Z", "yellow", "ochre", 1.2, wob=.5), *on("M12 77H98V86H12Z", "red", "#A5203A", 1.2, wob=.6), *on("M12 80L3 97H20V80Z", "umber", s=1.1, wob=.6), *[q for x, r_ in ((32, 10), (54, 10), (81, 13)) for q in (*dab(x, 98 - r_, r_, "slate", "umber", 1.2), *dab(x, 98 - r_, r_ * .42, "red", s=1.1))]],
    fitness=[
        wash("M8 60C4 40 26 18 50 14C78 8 104 26 102 50C102 78 80 98 54 98C28 98 10 82 8 60Z", "sky", "sea", .95, bloom=[(82, 80, 17)], bare=["M20 74C26 82 34 87 42 89C32 89 23 83 20 74Z", "M80 26C88 31 92 38 93 46C89 38 85 32 80 26Z"]),
        *put([*on("M0 -50C13 -36 18 -18 18 2C18 20 15 34 11 42H-11C-15 34 -18 20 -18 2C-18 -18 -13 -36 0 -50Z", "red", "#A5203A", 1.25, way=(-14, -40, 14, 40), bloom=[(-12, 28, 12)]), *on("M0 -40C9 -29 12.6 -15 12.6 2C12.6 18 11 29 8 37H-8C-11 29 -12.6 18 -12.6 2C-12.6 -15 -9 -29 0 -40Z", "ochre", "brown", 1.1, way=(0, -36, 0, 36)), *[q for y, w in ((-18, 10), (3, 13), (23, 11.6)) for q in on(f"M{-w} {y - 3.4}H{w}V{y + 3.4}H{-w}Z", "umber", s=1.15, wob=.5)],
            *[q for t in (-1, 1) for q in put([rod("M-6 0H34", "yellow", 4, 1.3, lift=1), *on("M31 -6C38 -8 46 -7 50 -4V4C46 7 38 8 31 6Z", "yellow", "orange", 1.25, wob=.5)], -14 if t > 0 else 194, move=(t * 12, 8))]], 32, move=(54, 55), size=.97)],
    news=put([
        *on("M-43 -28H36V38H-43Z", "sand", "shade", .7, way=(-40, -20, 34, 40), bloom=[(28, 30, 15)]), *on("M36 -28C46 -26 46 34 38 38H34V-28Z", "shade", "steel", .9, wob=.7), rod("M-36 -20H29", "umber", 6.4, 1.15), wash("M-36 -11H-6V12H-36Z", "sea", "leaf", .95, way=(-30, -10, -20, 12), bare=[disc(-13, -4, 3)]), rod("M0 -9H29M0 -2H29M0 5H24M0 12H29M-36 19H29M-36 26H10", "slate", 2, .8),
        *[q for x in (-13, 15) for q in (*on(disc(x, 24, 13) + disc(x, 24, 9.4), "red", "#A5203A", 1.3, wob=.4, thin=.3), wash(disc(x, 24, 9.4), "sky", s=.5, wob=.4))], rod("M-1 21C0 18 3 18 4 21", "red", 3.4), rod("M28 21L41 8", "red", 3.6), rod("M-26 21L-38 11", "red", 3.6)], -9, move=(55, 54)),
    books=[
        *put([*on("M-10 -38H10V38H-10Z", "red", "#A5203A", 1.2, way=(-8, -30, 8, 38), bloom=[(6, 28, 13)]), *on("M-10 -28H10V-23H-10ZM-10 22H10V27H-10Z", "yellow", s=1.1, wob=.4)], 0, move=(20, 59)), *put([*on("M-12 -44H12V44H-12Z", "teal", "green", 1.2, way=(-8, -40, 10, 44), bloom=[(-10, -30, 15)]), *on("M-12 -20H12V8H-12Z", "sand", s=.45, wob=.5), rod("M-7 -10H7M-7 -3H7", "umber", 1.9)], 0, move=(44, 53)),
        *put([rod("M2 -38C3 -42 1 -45 4 -49", "green", 2.4), *[q for a in range(5) for q in dab(5 + 5 * math.cos(a * 1.2566), -51 + 5 * math.sin(a * 1.2566), 3.7, "violet", "rose", 1.1)], *dab(5, -51, 2.6, "yellow"), *on("M-11 -40H11V40H-11Z", "ochre", "brown", 1.2, way=(-10, -36, 10, 40), bloom=[(8, 24, 14)]), *on("M-11 -30H11V-26H-11ZM-11 26H11V30H-11Z", "umber", s=1.1, wob=.4)], 16, move=(75, 60), size=.94), wash("M4 98H104V101H4Z", "brown", "umber", 1.)],
    recorder=[
        *[q for x, r_, k in ((31, 22, 17), (78, 19, 9)) for q in (*dab(x, 32, r_, "sand", "ochre", .75, bloom=[(x - 12, 22, 9)]), wash(disc(x, 32, k) + disc(x, 32, 5), "brown", "umber", 1.1, wob=.4), *[u for a in range(3) for u in on(put_path(x, 32, r_ * .56, r_ * .2, a * 120 + x), "sand", s=.4, wob=.3, thin=.3)], *dab(x, 32, 3.4, "red", s=1.2))], rod("M31 11C50 7 64 11 78 14", "umber", 2.2),
        *on("M8 47H100C102 47 104 49 104 52V93C104 96 102 98 99 98H9C6 98 4 96 4 93V52C4 49 6 47 8 47Z", "teal", "sea", 1.15, way=(8, 50, 100, 96), bloom=[(18, 90, 17)], bare=["M10 51H36L12 54Z"]), *on("M58 56H94V76H58Z", "sand", s=.5, wob=.6), rod("M62 71C68 61 84 61 90 71", "umber", 1.6), rod("M76 74L85 61", "red", 2), *[q for i in range(3) for q in dab(16 + 13 * i, 65, 4.8, ("red", "yellow", "yellow")[i], ("#A5203A", "orange", "orange")[i], 1.2)],
        *[q for i in range(5) for q in on(f"M{12 + 17 * i} 82H{25 + 17 * i}V91H{12 + 17 * i}Z", "red" if i == 0 else "sand", s=1.2 if i == 0 else .5, wob=.4)]],
    podcasts=[
        *tuft(16, 99, .8), *tuft(94, 100, .8), rod("M24 62L12 99M84 62L96 99", "brown", 5.6), *[q for i in range(5) for q in on(f"M{29 + 10.4 * i} {17 - 6 * math.sin(math.pi * (i + .5) / 5):.1f}C{29 + 10.4 * i} {12 - 6 * math.sin(math.pi * (i + .5) / 5):.1f} {37 + 10.4 * i} {12 - 6 * math.sin(math.pi * (i + .5) / 5):.1f} {37 + 10.4 * i} {17 - 6 * math.sin(math.pi * (i + .5) / 5):.1f}V64H{29 + 10.4 * i}Z", "teal", "green", 1.1, way=(30, 10, 32, 64), wob=.6, **({"bloom": [(36, 24, 9)]} if i == 0 else {"bloom": [(74, 54, 10)]} if i == 4 else {}))],
        rod("M27 26H81", "teal", 4.4), *on("M22 64H86L96 78H12Z", "teal", "sea", 1.15, way=(20, 64, 90, 78), bloom=[(28, 76, 10)]), rod("M20 71H88", "pine", 1.6, .8), *on("M5 50H31V57H5ZM77 50H103V57H77Z", "teal", "green", 1.2, wob=.6), rod("M20 78L18 99M88 78L90 99M10 56L14 76M98 56L94 76", "brown", 4.6),
        rod("M73 56C67 26 105 22 101 54", "umber", 4.6, lift=1), *on(egg(75, 58, 6.6, 9.6), "red", "#A5203A", 1.25, wob=.5, bloom=[(78, 64, 6)]), *on(egg(100, 56, 5.8, 9.2), "red", "orange", 1.25, wob=.5)],
)
THINGS.update(
    radio=[
        *tuft(16, 98, 1.05), *tuft(90, 98, 1.1), *tuft(54, 99, .7), rod("M80 42L99 6", "steel", 2.6, 1.3), *dab(99, 7, 3, "red"), *on("M32 40C32 24 40 22 54 22S76 24 76 40H70C70 30 66 28 54 28S38 30 38 40Z", "umber", "brown", 1.2, wob=.7), *on("M16 38H92C97 38 100 41 100 46V86C100 91 97 94 92 94H16C11 94 8 91 8 86V46C8 41 11 38 16 38Z", "red", "coral", 1.2, way=(12, 40, 96, 92), bloom=[(90, 86, 18)], bare=["M14 43H40L16 47Z"]),
        *dab(34, 68, 18.5, "sand", "ochre", .6), rod("M22 61H46M19 67H49M20 73H48M25 79H43", "umber", 2.4), *on("M58 49H94V63H58Z", "yellow", s=.6, wob=.6), rod("M62 58V54M68 58V54M74 58V54M80 58V54M86 58V54", "umber", 1.6), rod("M77 60V51", "red", 2.2), *dab(67, 78, 7.4, "umber", "brown"), *dab(86, 78, 7.4, "umber", "brown"), rod("M67 78L70 73M86 78L83 73", "sand", 1.8, .5, lift=1)],
    tv=[
        rod("M52 22L34 4M56 22L76 6", "umber", 2.4), *dab(34, 5, 3, "red"), *dab(76, 6, 3, "red"), rod("M26 82L17 100M82 82L91 100", "brown", 4.6), *on("M44 22C44 16 64 16 64 22Z", "umber", s=1.1), *on("M12 22C36 18 72 18 96 22C101 23 103 26 103 31V75C103 80 101 83 96 84C72 87 36 87 12 84C7 83 5 80 5 75V31C5 26 7 23 12 22Z", "orange", "brown", 1.15, way=(8, 24, 98, 84), bloom=[(94, 78, 17)]),
        *on("M18 29C34 26 56 26 71 29C74 30 75 32 75 35V70C75 73 74 75 71 76C56 79 34 79 18 76C15 75 14 73 14 70V35C14 32 15 30 18 29Z", "sky", "sea", .9, way=(20, 30, 40, 60), bloom=[(64, 38, 13)]), *on("M14 62C24 52 34 52 44 60C54 52 66 54 75 60V70C75 73 74 75 71 76C56 79 34 79 18 76C15 75 14 73 14 70Z", "leaf", "green", 1.1, wob=.7), *dab(32, 42, 6, "yellow"), *dab(89, 38, 6, "umber"), *dab(89, 54, 6, "umber"), rod("M84 66H95M84 71H95M84 76H95", "umber", 2)],
    translate=[
        *put([*on("M-20 -14L0 -36L20 -14V36H-20Z" + disc(0, -20, 4), "blue", "sea", 1.15, way=(-18, -20, 18, 34), bloom=[(14, 28, 15)]), *on("M-13 27L-4 -8H4L13 27H6L4 19H-4L-6 27Z" + "M-2.6 13H2.6L0 2Z", "yellow", s=.9, wob=.5, thin=.3)], 9, move=(29, 60), size=.96),
        *put([*on("M-22 -14L0 -36L22 -14V38H-22Z" + disc(0, -20, 4), "sand", "yellow", .95, way=(-18, -20, 18, 34), bloom=[(-16, 30, 14)]), brush("M-2 -10L2 -5", "red", 4.4, 1.3, ends=(.7, 1)), brush("M-15 1H15", "red", 4.6, 1.3, ends=(.9, .9)), brush("M8 3C5 15 -5 25 -15 30", "red", 4.6, 1.3, ends=(1, .5)), brush("M-8 3C-4 15 5 25 15 30", "red", 4.6, 1.3, ends=(1, .6), lift=1)], -8, move=(78, 62), size=.96), rod("M32 41C30 4 72 2 75 43", "brown", 2.8)],
    school=[
        *put([*on("M-5 -44H5V20H-5Z", "yellow", "ochre", 1.2, wob=.5), rod("M-4.6 -38H0M-4.6 -32H-1.6M-4.6 -26H0M-4.6 -20H-1.6", "umber", 1.6)], 10, move=(30, 48)), *put([*on("M-4 -30H4V20H-4Z", "teal", s=1.2, wob=.5), *on("M-4 -30H4L0 -41Z", "sand", s=.6, wob=.4)], -8, move=(42, 44)),
        *on("M42 32V24C42 17 46 15 52 15H60C66 15 70 17 70 24V32H64V25C64 22 63 21 60 21H52C49 21 48 22 48 25V32Z", "umber", s=1.15, wob=.6), *on("M14 34H94C97 34 99 36 99 39V90C99 95 96 98 91 98H17C12 98 9 95 9 90V39C9 36 11 34 14 34Z", "brown", "#A4512B", 1.2, way=(12, 40, 96, 96), bloom=[(22, 90, 17)]),
        *on("M7 32H101C102 48 98 66 90 69H18C10 66 6 48 7 32Z", "#B4562A", "brown", 1.2, way=(10, 34, 96, 68), bloom=[(90, 42, 16)], bare=["M12 36H42L14 41Z"]), *[q for x in (30, 78) for q in (*on(f"M{x - 5} 32H{x + 5}V82H{x - 5}Z", "umber", s=1.05, wob=.5), *on(f"M{x - 7.5} 70H{x + 7.5}V83H{x - 7.5}Z" + f"M{x - 3} 74V79H{x + 3}V74Z", "yellow", "ochre", 1.2, wob=.5))]],
    drawing=[
        *on("M8 14H78L74 52H5Z", "sand", "shade", .8, way=(10, 16, 74, 50), bloom=[(66, 24, 14)]), *[q for i, c in enumerate(("red", "yellow", "sea")) for q in dab(22 + 18 * i, 34, 7.4, c, ("rose", "orange", "teal")[i], .8, bloom=[(24 + 18 * i, 37, 5)])],
        *on("M4 53H84L90 94H8Z", "slate", "indigo", 1.1, way=(8, 54, 84, 94), wob=.7), *[q for i, c in enumerate(("red", "orange", "yellow", "leaf", "green", "sea", "blue", "violet", "rose", "brown")) for x, y in (((12 + 14.4 * (i % 5) + (0 if i < 5 else 1.4)), 58 if i < 5 else 76),) for q in on(f"M{x} {y}H{x + 11}V{y + 13}H{x}Z", c, None, 1.2, wob=.6, thin=.3, **({"bloom": [(x + 8, y + 9, 5)]} if i in (1, 4, 6, 8) else {}))],
        *put([*on("M-3 -8L-2 46H2L3 -8Z", "brown", "umber", 1.25, wob=.4), *on("M-4 -22H4L3 -6H-3Z", "steel", s=1.05, wob=.3), *on("M-4 -22C-7 -30 -3 -38 0 -46C3 -38 7 -30 4 -22Z", "umber", s=1.2, wob=.4), *on("M-4.4 -32C-3 -38 -1 -42 0 -46C1 -42 3 -38 4.4 -32C2 -30 -2 -30 -4.4 -32Z", "red", s=1.2, wob=.4)], -30, move=(82, 58))],
    recipes=[
        *put([*on("M-3 -10H3L4 44H-4Z", "ochre", "brown", 1.15, wob=.5), *on("M0 -38C9 -38 11 -26 9 -18C7 -11 3 -8 0 -8S-7 -11 -9 -18C-11 -26 -9 -38 0 -38Z", "ochre", "brown", 1.15, wob=.7, bloom=[(4, -30, 8)])], 24, move=(64, 44)), rod("M14 53C4 50 4 66 14 66M82 53C93 50 93 66 82 66", "umber", 4.6),
        *on("M10 46H86V80C86 90 80 95 72 95H24C16 95 10 90 10 80Z", "#C9653A", "brown", 1.2, way=(16, 50, 82, 94), bloom=[(26, 86, 19)], bare=["M17 53C20 53 22 53 23 53L22 74C18 72 16 64 17 53Z"]), *on("M6 41H90V49H6Z", "orange", "brown", 1.15, wob=.6), *put(on(egg(0, 0, 9, 11.6), "sand", "orange", .75, bloom=[(3, 5, 7)]), 20, move=(80, 88)), *put(on(egg(0, 0, 8.6, 11), "sand", "ochre", .55), -28, move=(96, 90))],
    coffee=[
        *on("M52 28C66 26 72 34 70 46C69 53 65 58 58 60L56 54C62 52 64 47 64 42C64 36 60 34 53 35Z", "umber", s=1.2, wob=.6), *on("M20 24L8 18L12 30L18 38Z", "steel", "slate", 1.1, wob=.6), *on("M17 22H53L48 56H22Z", "sky", "blue", 1.05, way=(18, 24, 50, 54), bloom=[(46, 32, 13)], bare=["M23 27H28L30 50H26Z"]), *on("M15 17H55V24H15Z", "steel", "slate", 1.1, wob=.6), *on("M28 17L31 11H39L42 17Z", "steel", "slate", 1.05, wob=.5), *dab(35, 8, 4, "umber"), *on("M20 56H50V62H20Z", "slate", s=1.1, wob=.5), *on("M21 62H49L57 97H13Z", "sky", "blue", 1.1, way=(46, 64, 18, 96), bloom=[(18, 92, 15)], bare=["M28 67H32L28 91H23Z"]), rod("M41 64L46 95", "blue", 1.6, .8),
        *on("M95 75C107 73 107 90 93 90L94 85C100 85 100 79 95 80Z", "red", s=1.2, wob=.5), *on("M64 70H97C97 86 92 94 86 95H75C69 94 64 86 64 70Z", "red", "coral", 1.2, way=(66, 72, 94, 94), bloom=[(72, 88, 10)]), *on("M58 94H103C100 100 94 101 90 101H71C67 101 61 100 58 94Z", "red", "#A5203A", 1.15, wob=.6), *on("M66 70C72 66 90 66 95 70C90 74 72 74 66 70Z", "umber", s=1.2, wob=.5), brush("M76 62C71 56 81 52 76 45M86 62C82 57 90 53 86 47", "shade", 2.6, .8, dry=.6)],
    tickets=[
        wash("M3 92C18 84 34 90 54 87S88 84 105 91C105 98 88 101 54 101S2 100 3 92Z", "leaf", "green", 1.15, bloom=[(90, 95, 10)]), rod("M54 24V6", "umber", 2.4), *on("M55 5L74 10L55 17Z", "yellow", "orange", 1.2, wob=.6),
        *[q for i in range(5) for q in on(f"M{16 + 15.2 * i} 56H{31.2 + 15.2 * i}V93H{16 + 15.2 * i}Z", ("red", "sand")[i % 2], ("#A5203A", "ochre")[i % 2], (1.2, .4)[i % 2], wob=.6, **({"bloom": [(22, 88, 11)]} if i == 0 else {}))], *on("M54 60C50 74 46 84 40 93H68C62 84 58 74 54 60Z", "indigo", "umber", 1.1, wob=.7), *on("M54 58C46 72 42 82 34 93H42C48 82 52 72 54 62C56 72 60 82 66 93H74C66 82 62 72 54 58Z", "yellow", "ochre", 1.15, wob=.6),
        *[q for i in range(6) for q in on(f"M54 20L{6 + 16 * i} 54C{6 + 16 * i} 64 {22 + 16 * i} 64 {22 + 16 * i} 54Z", ("red", "sand")[i % 2], ("#A5203A", "ochre")[i % 2], (1.2, .4)[i % 2], wob=.6, **({"bloom": [(88, 50, 13)]} if i == 5 else {"bloom": [(44, 48, 10)]} if i == 2 else {}))]],
    flashlight=[
        rod("M24 58C6 14 30 4 54 4S102 14 84 58", "slate", 3.4, 1.25), *on("M38 26C38 18 46 14 54 14S70 18 70 26Z", "red", "#A5203A", 1.2), *on("M46 9H62V15H46Z", "slate", s=1.1, wob=.6), *on("M34 26H74V32H34Z", "red", "#A5203A", 1.2, wob=.6), *on("M38 32H70C80 42 80 60 72 70H36C28 60 28 42 38 32Z", "yellow", "orange", .95, way=(54, 52, 76, 36), bloom=[(54, 52, 13)]), *on("M54 36C62 46 64 54 60 62C58 66 50 66 48 62C44 54 48 46 54 36Z", "orange", "red", 1.2, wob=.7, way=(54, 60, 54, 38)), *on("M54 50C58 56 57 62 54 63C51 62 50 56 54 50Z", "yellow", s=.8, wob=.4),
        rod("M31 44H77M31 58H77", "slate", 1.8, 1.), rod("M36 29C24 42 24 60 34 72M72 29C84 42 84 60 74 72", "red", 4, 1.25, lift=1), *on("M32 69H76V77H32Z", "slate", "indigo", 1.1, wob=.6), *on("M28 77H80C86 80 88 88 88 98H20C20 88 22 80 28 77Z", "red", "#A5203A", 1.2, way=(24, 80, 84, 98), bloom=[(78, 94, 16)], bare=["M29 83C31 81 34 81 37 81L30 90Z"]), *dab(86, 73, 4.6, "yellow", "ochre")],
    compass=[
        *put([*on(egg(0, 0, 32, 27), "yellow", "brown", 1.2, way=(-20, -20, 24, 20), bloom=[(18, -12, 16)], bare=["M-24 -6C-22 -14 -14 -20 -6 -21C-12 -16 -18 -10 -20 -3Z"]), wash("M0 -14L4 -3L14 0L4 3L0 14L-4 3L-14 0L-4 -3Z", "brown", s=.9, wob=.4)], -12, move=(66, 32), size=.96), *on("M42 42H58V50H42Z", "umber", s=1.1, wob=.5),
        *dab(46, 69, 33, "yellow", "ochre", 1.2, way=(24, 46, 70, 96), bloom=[(22, 90, 13)]), *dab(46, 69, 25.4, "sand", s=.42, bloom=[(60, 84, 11)]), *[wash(disc(46 + 20.4 * math.cos(a * math.pi / 4), 69 + 20.4 * math.sin(a * math.pi / 4), 1.9 if a % 2 == 0 else 1.1), "umber", s=1.2, wob=.2) for a in range(8)], *on("M59 51L51 73L41 65Z", "red", "#A5203A", 1.25, wob=.4), *on("M33 87L51 73L41 65Z", "blue", "indigo", 1.2, wob=.4), *dab(46, 69, 3.2, "yellow", "ochre", 1.2)],
    scanner=[
        *on("M8 60H100L92 70H16Z", "yellow", "ochre", 1.2, wob=.7), *on("M46 68H62V76H46Z", "umber", s=1.1, wob=.6), *on("M22 74H86C92 80 96 90 97 99H11C12 90 16 80 22 74Z", "teal", "green", 1.2, way=(16, 76, 92, 98), bloom=[(22, 96, 17)]), *dab(54, 87, 10, "sand", s=.42), rod("M54 87L59 80", "red", 2.6), *[wash(disc(54 + 7.4 * math.cos(math.pi + a * .628), 87 + 7.4 * math.sin(math.pi + a * .628), 1.), "umber", s=1.2, wob=.2) for a in range(6)],
        *on("M28 14V58C28 63 80 63 80 58V14Z", "red", "coral", 1.2, way=(30, 20, 78, 56), bloom=[(74, 52, 13)]), *on("M28 10C28 3 80 3 80 10V15C80 21 28 21 28 15Z", "sky", "steel", 1.05, wob=.7), rod("M33 10C40 14 68 14 75 10", "slate", 1.6, .9), *on("M35 27H73V53H35Z", "sand", s=.36, wob=.6), rod("M40 31V49M50.6 31V49M66 31V49", "indigo", 3.4, 1.25, wob=.3), rod("M45.4 31V49M56 31V49M60.4 31V49M69.6 31V49", "indigo", 1.7, 1.25)],
    security=[
        *[q for i in range(5) for q in on(f"M{12 + 17 * i} {9 + (i * 7) % 5}H{27 + 17 * i}V{100 - (i * 5) % 4}H{12 + 17 * i}Z", ("sea", "teal")[i % 2], ("teal", "sea")[i % 2], 1.05, way=(20, 10, 24, 98), wob=.8, **({"bloom": [((22, 0, 0, 0, 90)[i], (22, 0, 0, 0, 86)[i], 14)]} if i in (0, 4) else {}))], *on("M8 20H100V31H8ZM8 82H100V92H8Z", "teal", "green", 1.2, wob=.7),
        *[q for i, (x, y) in enumerate(((14, 46), (24, 51), (35, 54), (73, 54), (84, 51), (94, 46))) for q in put([dry(egg(0, 0, 7.4, 5) + egg(0, 0, 3.4, 1.6), wob=.3), wash(egg(0, 0, 6.8, 4.4) + egg(0, 0, 3.6, 1.7), "slate", "umber", 1.25, wob=.3)], (14, 22, 10, -10, -22, -14)[i], move=(x, y))],
        *on("M37 54V44C37 24 71 24 71 44V54H63V45C63 33 45 33 45 45V54Z", "slate", "steel", 1.2, wob=.6, bare=["M41 45C41 38 44 34 48 32L44 44Z"]), *on("M32 52H76C79 52 80 54 80 57V80C80 84 77 86 73 86H35C31 86 28 84 28 80V57C28 54 29 52 32 52Z", "yellow", "ochre", 1.25, way=(32, 54, 76, 86), bloom=[(38, 80, 13)], bare=["M33 57H48L34 60Z"]), *on("M54 61C60 61 62 68 57 71L59 80H49L51 71C46 68 48 61 54 61Z", "umber", s=1.3, wob=.4)],
    assistant=put([
        *on("M-7 -52H7C10 -52 10 -48 9 -44L7 -20H-7L-9 -44C-10 -48 -10 -52 -7 -52Z", "brown", "umber", 1.2, bloom=[(5, -26, 8)], bare=["M-4 -47L-1 -47L-2 -28L-4 -28Z"]), *on("M-9 -22H9V-15H-9Z", "umber", s=1.1, wob=.5), *dab(0, 45, 7.4, "umber", "brown", 1.2), *on("M-9 -16H9C20 -10 21 6 24 20C26 28 31 32 36 37H-36C-31 32 -26 28 -24 20C-21 6 -20 -10 -9 -16Z", "yellow", "ochre", 1.25, way=(-20, 0, 26, 30), bloom=[(20, 26, 18)], bare=["M-13 -8C-11 -11 -8 -12 -5 -12C-9 -4 -12 10 -14 22L-20 24C-17 14 -17 0 -13 -8Z"]), *on("M-38 35H38V42H-38Z", "ochre", "brown", 1.2, wob=.6)], 18, move=(55, 55), size=.95),
    search=[
        *put([*on("M-6.4 32H6.4L8 66C8 71 -8 71 -8 66Z", "brown", "umber", 1.2, way=(0, 34, 0, 68), bloom=[(4, 60, 9)], bare=["M-3 40H-.6L-1.4 60H-3.6Z"]), *on("M-5 28H5V36H-5Z", "yellow", "ochre", 1.2, wob=.5)], -45, move=(43, 43)), *dab(43, 43, 35, "yellow", "ochre", 1.25, way=(20, 20, 66, 66), bloom=[(18, 58, 12)]), *dab(43, 43, 27.6, "sky", "leaf", .42, way=(30, 20, 54, 66), bloom=[(58, 28, 11)]),
        rod("M31 36L24 32M29 45H21M31 53L25 58M55 36L62 32M57 45H65M55 53L61 58M40 27L36 21M46 27L50 21", "umber", 2.2, 1.3), *on("M35 32C35 24 51 24 51 32Z", "umber", s=1.3, wob=.5), *on("M42 32C32 32 29 40 29 47C29 56 35 61 42 62Z", "red", "coral", 1.25, wob=.6, bloom=[(34, 56, 6)]), *on("M44 32C54 32 57 40 57 47C57 56 51 61 44 62Z", "red", "#A5203A", 1.25, wob=.6), *[wash(disc(x, y, 2.5), "umber", s=1.4, wob=.3) for x, y in ((36, 41), (35, 50), (50, 41), (51, 50))]],
    downloads=[
        brush("M9 10C30 6 62 12 100 5", "brown", 6.4, 1.2, ends=(1, .4)), *put(on("M0 0C8 -12 22 -13 30 -5C24 5 10 7 0 0Z", "green", "leaf", 1.2, bare=["M5 -1L25 -5L7 1Z"]), 16, move=(66, 12)), *put(on("M0 0C8 -12 22 -13 30 -5C24 5 10 7 0 0Z", "leaf", "green", 1.2, bloom=[(20, -4, 7)]), 150, move=(44, 12)),
        *put([rod("M0 -21C0 -26 2 -29 4 -31", "umber", 2.6), *on("M0 -23C5 -23 7 -17 8 -12C10 -5 17 -2 17 9C17 19 10 23 0 23S-17 19 -17 9C-17 -2 -10 -5 -8 -12C-7 -17 -5 -23 0 -23Z", "yellow", "leaf", 1.25, way=(-15, 0, 16, 10), bloom=[(8, 14, 9)], bare=["M-8 -2C-12 1 -13 6 -12 10C-9 8 -8 3 -7 -1Z"])], 12, move=(53, 45)),
        *on("M12 74C12 67 96 67 96 74C96 81 12 81 12 74Z", "umber", s=1.05), *[q for x, c in ((36, "yellow"), (54, "leaf"), (72, "orange")) for q in dab(x, 73, 8.4, c, "leaf", 1.15)], *on("M10 75C30 83 78 83 98 75L89 96C88 99 86 100 83 100H25C22 100 20 99 19 96Z", "ochre", "brown", 1.15, way=(14, 78, 92, 98), bloom=[(82, 94, 14)]), rod("M15 85C34 91 74 91 93 85M19 93C36 98 72 98 89 93", "umber", 1.8, .8), rod("M32 81L35 99M46 82L47 100M62 82L61 100M76 81L73 99", "umber", 1.8, .7)],
)
_poplar = lambda x, y, h, c="green", to="pine", **k: [rod(f"M{x} {y}V{y - h * .3}", "umber", 2.4), *on(f"M{x} {y - h}C{x + h * .24} {y - h * .7} {x + h * .22} {y - h * .2} {x + 2} {y - h * .1}H{x - 2}C{x - h * .22} {y - h * .2} {x - h * .24} {y - h * .7} {x} {y - h}Z", c, to, 1.15, **k)]
_boot = lambda c, to, **k: [*on("M-9 -36H9V6C16 9 25 12 25 22V25H-10V8C-9 -4 -9 -20 -9 -36Z", c, to, 1.2, **k), *on("M-11 24H26V29H-11Z", "umber", s=1.2, wob=.5), *on("M-10.4 -38H10.4V-31H-10.4Z", "umber", "brown", 1.05, wob=.6), rod("M0 -22H7M0 -14H7M1 -6H8", "sand", 1.8, .9, lift=1)]
_leaf = lambda x, y, t, z, c="green", to="leaf", **k: put([*on("M0 2C-15 2 -19 -13 -10 -20C-6 -23 -2 -21 0 -17C2 -21 6 -23 10 -20C19 -13 15 2 0 2Z", c, to, 1.15, wob=.8, **k), rod("M0 1V-12M0 -2L-9 -12M0 -2L9 -12", "pine", 1.1, .8)], t, move=(x, y), size=z)
THINGS.update(
    cloud=[
        wash("M4 94C24 86 40 92 56 90S90 86 104 93C104 99 88 101 54 101S4 101 4 94Z", "leaf", "green", 1.15, bloom=[(92, 96, 9)]), *_poplar(18, 94, 38), *_poplar(34, 93, 30, "leaf", "green"), *_poplar(66, 93, 33, "leaf", "green", bloom=[(70, 82, 7)]), *_poplar(83, 93, 42), *_poplar(97, 94, 27, "green", "leaf"), *_poplar(50, 93, 22),
        *on("M20 52C5 52 4 34 17 32C16 18 33 14 40 22C46 6 70 6 74 22C88 16 100 28 94 38C104 46 97 55 86 54C76 60 32 58 20 52Z", "sky", "sea", 1., way=(40, 10, 60, 60), bloom=[(36, 44, 16)], bare=["M26 30C28 26 33 25 37 27C32 28 29 31 28 35Z", "M50 20C55 15 63 15 67 20C61 19 55 20 52 25Z"]), wash("M62 40C74 34 86 38 90 44C84 52 66 52 62 40Z", "violet", s=.45, soft=2)],
    home=[
        wash("M4 91C20 84 36 88 54 86S90 85 104 91C106 98 90 101 54 101S2 99 4 91Z", "leaf", "green", 1.15), *on("M72 14H83V40H72Z", "brown", "red", 1.15, wob=.7), *on("M69 10H86V16H69Z", "umber", s=1.1, wob=.6), *on("M18 48H90V92H18Z", "sand", "ochre", .75, way=(80, 50, 20, 92), bloom=[(26, 84, 14)]), *on("M26 22H82L102 53H6Z", "red", "orange", 1.2, way=(20, 26, 92, 52), bloom=[(86, 46, 18)], bare=["M29 26H46L28 29Z"]), rod("M20 34H88M14 43H96", "#A5203A", 1.6, .8),
        *on("M46 92V70C46 62 62 62 62 70V92Z", "blue", "sea", 1.2, wob=.6), *dab(58, 79, 1.6, "yellow"), *[q for x in (24, 70) for q in (*on(f"M{x} 62H{x + 14}V76H{x}Z", "sky", "sea", .95, wob=.5), rod(f"M{x + 7} 62V76M{x} 69H{x + 14}", "sand", 1.6, .5, lift=1), *on(f"M{x - 2} 77H{x + 16}V82H{x - 2}Z", "green", s=1.15, wob=.6), *[u for i in range(3) for u in dab(x + 2 + 5 * i, 77, 2.4, ("red", "yellow", "rose")[i], s=1.1, thin=.2)])], *on("M46 93H62L74 101H36Z", "sand", "ochre", .9, wob=.7)],
    people=[
        wash("M10 96C28 91 80 91 98 96C96 102 12 102 10 96Z", "shade", "sky", .9, bloom=[(82, 98, 8)]), rod("M38 80L35 97M46 80L48 97M65 80L62 97M73 80L76 97", "indigo", 5.4), rod("M54 8V60", "umber", 2.6),
        *on("M29 52C31 45 53 45 55 52L58 82H25Z", "yellow", "ochre", 1.2, way=(28, 50, 56, 82), bloom=[(32, 76, 13)]), rod("M50 53L55 62", "ochre", 5.4, 1.2, lift=1), *on("M59 53C61 46 80 46 82 53L85 83H56Z", "sea", "blue", 1.2, way=(60, 50, 84, 82), bloom=[(80, 62, 12)]), rod("M61 57L56 66", "blue", 5.4, 1.2, lift=1), *dab(42, 40, 8, "brown", "umber"), *dab(71, 41, 8, "umber", "brown"), *on("M34 36C36 28 48 28 50 36C52 44 48 52 45 54H39C36 52 32 44 34 36Z", "brown", "umber", 1.2),
        *on("M6 34C8 14 32 6 54 6S100 14 102 34C96 29 88 29 82 34C74 28 64 28 54 33C44 28 34 28 26 34C20 29 12 29 6 34Z", "red", "coral", 1.2, way=(10, 20, 98, 24), bloom=[(22, 26, 15), (88, 20, 11)]), rod("M54 7C44 14 30 22 26 33M54 7C64 14 78 22 82 33M54 7V32", "#A5203A", 1.8, .9), *on("M52 2H56V8H52Z", "umber", s=1.2, wob=.3)],
    pets=[
        *on("M10 6H98V86H10Z", "sky", "yellow", .7, way=(54, 6, 54, 84), bloom=[(84, 24, 15)]), *on("M10 64C26 52 40 60 54 56S84 50 98 58V86H10Z", "leaf", "green", .9), *on("M4 3H14V88H4ZM94 3H104V88H94Z", "brown", "umber", 1.1, wob=.6), *on("M4 2H104V10H4Z", "brown", "umber", 1.15, wob=.6), *on("M2 84H106V95H2Z", "brown", "ochre", 1.2, wob=.6, bloom=[(92, 92, 9)]),
        *on("M35 20C40 22 45 26 48 30C52 29 56 29 60 30C63 26 68 22 73 20C75 27 75 33 74 39C74 47 70 52 64 55C75 62 82 74 78 88H30C26 74 33 62 44 55C38 52 34 47 34 39C33 33 33 27 35 20Z", "orange", "brown", 1.25, way=(44, 30, 66, 88), bloom=[(38, 80, 16)]), rod("M54 32V40M48 33L49 39M60 33L59 39M45 62L53 64M44 70L53 71M63 62L55 64M64 70L55 71", "umber", 2.2, .85), brush("M74 84C90 88 92 98 80 101S62 98 66 94", "brown", 6.4, 1.3, ends=(1, .6), lift=1)],
    plants=[
        rod("M54 70C52 54 44 40 36 30M54 70C56 52 62 38 70 26M54 68C54 52 54 40 54 34", "green", 3), *_leaf(28, 62, -58, 1.0, bloom=[(8, -10, 8)]), *_leaf(80, 62, 58, 1.0, "leaf", "green"), *_leaf(40, 68, -20, .95, "leaf", "green"), *_leaf(68, 68, 22, .95, bloom=[(-7, -10, 8)]), *_leaf(54, 58, 0, .8),
        *[q for x, y, z in ((32, 24, 1.), (72, 20, 1.08), (53, 30, .8)) for i, (a, b) in enumerate(((0, 0), (9, 3), (-9, 3), (5, -8), (-5, -8), (0, 8))) for q in on(disc(x + a * z, y + b * z, 6 * z), ("red", "rose", "red", "coral", "red", "rose")[i], ("#A5203A", "red", "rose", "red", "coral", "red")[i], 1.15, wob=.8, thin=.3)],
        *on("M32 76H78L71 98C70 100 68 101 66 101H44C42 101 40 100 39 98Z", "coral", "brown", 1.2, way=(36, 76, 74, 100), bloom=[(44, 96, 15)], bare=["M39 80H43L45 94L42 92Z"]), *on("M27 67H83V77H27Z", "coral", "#B4562A", 1.2, wob=.6)],
    sleep=[
        wash("M3 91C20 85 36 91 54 89S90 86 105 91C106 99 90 101 54 101S2 99 3 91Z", "leaf", "green", 1.1, bloom=[(56, 95, 10)]), *on("M12 40H20L22 94H9Z", "brown", "umber", 1.2, wob=.8), *on("M88 40H96L99 94H86Z", "brown", "umber", 1.2, wob=.8), *on("M16 6C28 4 36 14 32 23C38 32 30 44 19 42C8 46 -1 36 4 26C0 14 6 6 16 6Z", "green", "leaf", 1.2, way=(8, 10, 30, 42), bloom=[(26, 34, 12)]), *on("M92 6C102 6 108 16 104 25C108 36 100 45 90 42C78 46 70 34 76 24C72 13 80 4 92 6Z", "leaf", "green", 1.2, way=(78, 10, 100, 42), bloom=[(82, 14, 11)]),
        rod("M17 52L30 61M91 52L78 61", "umber", 2.6, lift=1), *on("M27 58C36 74 72 74 81 58C82 80 70 88 54 88S26 80 27 58Z", "red", "coral", 1.2, way=(28, 60, 80, 84), bloom=[(68, 80, 12)]), *on("M38 65C42 80 46 86 48 88H42C36 84 33 76 32 65ZM60 69C61 78 61 84 60 88H66C69 82 70 74 69 66Z", "sand", s=.45, wob=.6), *put(on("M-11 -6C-4 -8 4 -8 11 -6C13 -2 13 2 11 6C4 8 -4 8 -11 6C-13 2 -13 -2 -11 -6Z", "sky", "sea", .9, bloom=[(5, 2, 6)]), 24, move=(38, 61))],
    calm=[
        wash("M4 95C24 89 84 89 104 95C104 101 4 101 4 95Z", "leaf", "green", 1.05), rod("M52 5L14 96M56 5L94 96M54 8L60 90", "brown", 4.6), rod("M54 10V34", "umber", 2.), rod("M30 90L76 98M78 90L34 98", "umber", 7, 1.25),
        *on("M55 66C60 72 63 74 65 80C67 78 68 75 68 71C76 80 74 92 66 95H42C33 92 32 80 41 72C41 76 42 78 44 80C46 74 52 72 55 66Z", "orange", "red", 1.2, way=(54, 92, 54, 66), bloom=[(62, 84, 10)]), *on("M54 78C58 84 62 88 58 94H49C45 89 51 85 54 78Z", "yellow", s=1., wob=.6), rod("M40 48C40 32 68 32 68 48", "umber", 2.8), *on("M71 48C78 48 80 42 86 40L88 44C84 48 82 56 72 58Z", "sea", "blue", 1.2, wob=.6), *on("M38 46H70C76 52 76 64 70 68H38C32 64 32 52 38 46Z", "sea", "blue", 1.2, way=(36, 48, 74, 68), bloom=[(40, 62, 11)], bare=["M39 51C42 49 46 49 50 49L41 55Z"]), *on("M44 42H64V47H44Z", "blue", s=1.2, wob=.5), *dab(54, 40, 3, "umber")],
    sports=[
        *put([*on("M-4 16H4V52C4 56 -4 56 -4 52Z", "umber", "brown", 1.25, wob=.5, bare=["M-1.6 24H.4V46H-1.6Z"]), rod("M-3 18L-9 2M3 18L9 2", "red", 3.6, 1.25), rod("M-14 -46V0M-7 -51V5M0 -52V6M7 -51V5M14 -46V0M-20 -38H20M-22 -30H22M-23 -22H23M-22 -14H22M-19 -6H19", "shade", 1.5, 1.), wash(egg(0, -23, 26, 31) + egg(0, -23, 20.6, 25.6), "red", "orange", 1.25, way=(-20, -46, 20, 4), wob=.6, bloom=[(20, -40, 14)])], 32, move=(42, 56)), *dab(82, 82, 15.4, "yellow", "leaf", 1.2, bloom=[(90, 88, 10)]), rod("M70 75C78 76 82 84 78 96M94 74C86 76 84 70 86 67", "sand", 2.2, .4, lift=1)],
    work=[
        wash("M3 92C20 87 90 87 105 92C105 99 90 101 54 101S3 99 3 92Z", "sand", "ochre", 1.05, bloom=[(92, 96, 9)]), *on("M9 10H61V90H9Z", "sky", "sea", 1., way=(12, 8, 58, 88), bloom=[(20, 26, 15)]), rod("M26 11V89M44 11V89", "sea", 1.8, .9), *on("M4 6H10V92H4ZM60 6H66V92H60Z", "green", "pine", 1.15, wob=.5), *on("M4 5H66V12H4Z", "green", "pine", 1.15, wob=.5), *dab(53, 32, 3.4, "yellow", "ochre", 1.2),
        *put(_boot("yellow", "orange", bloom=[(16, 16, 11)]), move=(25, 66), size=1.06), *put(_boot("orange", "brown", bloom=[(-4, -16, 10)]), move=(50, 70), size=1.06), rod("M84 63C84 54 98 54 98 63", "umber", 2.8), *on("M78 72C78 60 106 60 106 72Z", "red", "coral", 1.2, wob=.6), *on("M78 73H106V97H78Z", "red", "#A5203A", 1.2, way=(80, 74, 104, 96), wob=.7, bloom=[(100, 90, 11)]), *on("M88 70H96V78H88Z", "yellow", s=1.1, wob=.4)],
    gifts=put([
        *on("M-42 -20L0 -34L42 -20L0 -4Z", "ochre", "sand", 1.1, way=(-30, -20, 30, -20)), *on("M-42 -19L0 -3V44L-42 26Z", "ochre", "brown", 1.15, way=(-10, 0, -40, 30), bloom=[(-34, 20, 16)]), *on("M42 -19L0 -3V44L42 26Z", "brown", "ochre", .95, way=(40, -10, 2, 40), bloom=[(34, -8, 12)]), rod("M-21 -26.6L21 -11.6V35M21 -26.6L-21 -11.6V35", "red", 3.4, 1.3, lift=1), rod("M-42 3L0 20L42 3", "red", 3.2, 1.3, lift=1),
        *put([rod("M0 2C-8 -8 -22 -34 -30 -40", "pine", 2.2), *[q for x, y, t in ((-10, -10, -80), (-16, -20, -76), (-22, -30, -72), (-7, -12, 14), (-13, -22, 18), (-20, -31, 22)) for q in put(on("M0 0C-4 -5 -3 -11 0 -14C3 -11 4 -5 0 0Z", "green", "leaf", 1.2, wob=.5, thin=.3), t, move=(x, y))]], 50, move=(4, -22), size=.92), *dab(-3, -31, 3.4, "red"), *dab(5, -34, 3.4, "red", "#A5203A"),
        *on("M0 -19C-8 -31 -23 -29 -21 -21C-19 -14 -8 -14 0 -19Z" + "M-6 -20C-11 -25 -17 -25 -16.6 -21C-16 -17 -11 -17 -6 -20Z", "red", s=1.25, wob=.5), *on("M0 -19C8 -31 23 -29 21 -21C19 -14 8 -14 0 -19Z" + "M6 -20C11 -25 17 -25 16.6 -21C16 -17 11 -17 6 -20Z", "red", s=1.25, wob=.5), *dab(0, -19, 3.6, "#A5203A")], 0, move=(54, 63), size=.86),
    tasks=[
        wash("M4 92C24 86 84 86 104 92C105 99 90 101 54 101S3 99 4 92Z", "brown", "umber", 1.1, bloom=[(22, 96, 9)]), rod("M24 30C4 22 0 56 22 60", "teal", 4.6, 1.25), *on("M52 52L82 30L86 35L52 68Z", "teal", "sea", 1.2, wob=.7), *put(on("M-4 -9H4L6 9H-6Z", "teal", "green", 1.2, wob=.5), 52, move=(86, 30)), rod("M28 28C32 10 46 10 50 28", "teal", 4.2, 1.25), *on("M22 27H56V70H22Z", "teal", "sea", 1.2, way=(22, 30, 54, 70), bloom=[(28, 62, 15)], bare=["M27 33H31V56H27Z"]), *on("M19 24H59V30H19Z", "green", "teal", 1.2, wob=.6), *on("M19 67H59V73H19Z", "green", "teal", 1.2, wob=.6), brush("M92 40L93 48M97 38L101 45M89 45L88 53M96 51L97 58", "sea", 2.8, 1.1),
        *[q for x, z in ((24, .7), (44, .8), (66, .95), (90, 1.2)) for q in put([rod("M0 0V-13", "green", 2.6), *on("M0 -11C-2 -20 -10 -21 -14 -18C-12 -11 -6 -8 0 -11Z", "leaf", "green", 1.2, wob=.5, thin=.3), *on("M0 -12C2 -22 10 -23 14 -20C12 -12 6 -9 0 -12Z", "green", "leaf", 1.2, wob=.5, thin=.3)], move=(x, 93), size=z)]],
    meetings=[
        *on("M70 32C88 24 94 48 74 58L71 52C82 46 80 34 71 39Z", "sea", "blue", 1.2, wob=.6), *on("M28 52C18 50 18 34 6 30L12 25C24 28 26 36 34 38Z", "sea", "blue", 1.2, wob=.6), *on("M52 18C70 18 78 32 77 46C76 58 68 66 60 67H42C32 66 26 58 26 46C26 32 34 18 52 18Z", "sky", "sea", 1.2, way=(34, 22, 74, 62), bloom=[(68, 32, 15)], bare=["M34 36C36 29 41 25 46 23C41 29 38 36 37 43Z"]), *on("M34 23C36 13 66 13 69 23C62 28 42 28 34 23Z", "sea", "blue", 1.2, wob=.7), *dab(51, 10, 4.4, "red"), *[q for a in range(5) for q in dab(50 + 7 * math.cos(a * 1.2566 - .3), 48 + 7 * math.sin(a * 1.2566 - .3), 4, "red", "rose", 1.1)], *dab(50, 48, 3, "yellow"),
        *[q for i, (x, y, c, to) in enumerate(((19, 82, "red", "coral"), (84, 82, "yellow", "orange"), (52, 87, "leaf", "green"))) for q in (rod(f"M{x + 12} {y - 5}C{x + 21} {y - 9} {x + 20} {y + 6} {x + 10} {y + 4}", c, 3, 1.25), *on(f"M{x - 14} {y - 10}H{x + 14}C{x + 14} {y + 4} {x + 8} {y + 10} {x + 4} {y + 10}H{x - 4}C{x - 8} {y + 10} {x - 14} {y + 4} {x - 14} {y - 10}Z", c, to, 1.2, wob=.7, bloom=[(x - 7 + 7 * i, y + 5, 8)]), *on(egg(x, y - 10, 13.4, 3.4), "brown", s=1.1, wob=.5), *on(f"M{x - 16} {y + 10}H{x + 16}C{x + 13} {y + 14} {x - 13} {y + 14} {x - 16} {y + 10}Z", c, to, 1.15, wob=.5))]],
)


GROUND = "own"


def big(job, ground=None): return Sheet().paint(THINGS[job]).picture(ground or GROUND)


@lru_cache(4)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Watercolor", halo=dict(width=.6, solid=.95), has=tuple(THINGS), draw=draw)
