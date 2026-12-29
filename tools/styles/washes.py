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
            cx, cy = A[:2, :2] @ np.array([bx, by], float) + A[:2, 2]; r = r * z; e = np.hypot(x - cx, y - cy) + r * (.11 * cut(noise(14, 41), b, s.i) + .06 * cut(noise(5, 42), b, s.i)); d = d - .34 * step(r, r * .55, e) + .42 * np.exp(-((e - r) / (.55 + .03 * r)) ** 2)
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
        c = np.clip(base, 0, 1) * np.exp(-s.t); return Image.fromarray((np.dstack([np.clip(c, 0, 1), a]) * 255 + .5).astype(np.uint8), "RGBA")


KEY = ["M-3.4 36C-10 34 -13 30 -13 25A13 13 0 0 1 13 25C13 30 10 34 3.4 36V58H12V63H8V67H12V73H3.4V77H-3.4Z" + disc(0, 25, 6.4),
       "M-3.4 38C-6 39 -15 36 -15 28C-15 20 -8 18 -5 20C-7 11 7 11 5 20C8 18 15 20 15 28C15 36 6 39 3.4 38V78H-3.4V74H-13V68H-9V64H-13V59H-3.4Z" + disc(-8, 27.5, 3.4) + disc(8, 27.5, 3.4) + disc(0, 19, 3),
       "M-3.6 40C-13 36 -16 29 -12 20C-8 12 8 12 12 20C16 29 13 36 3.6 40V62H13V68H3.6V72H11V79H-3.6Z" + "M0 34C-7 30 -8 26 -5.5 21C-3 18 3 18 5.5 21C8 26 7 30 0 34Z"]


THINGS = dict(
    phone=[
        wash("M31 53C35 47 40 45 45 45H63C69 45 74 48 77 53L92 85C94 91 91 94 86 94H22C17 94 14 91 16 85Z", "red", "rose", 1.15, way=(80, 50, 24, 94), bloom=[(27, 84, 7)], bare=[disc(54, 70, 18.5), "M34 55C37 51 40 49 45 49C41 52 38 57 35 64C31 65 31 60 34 55Z"]),
        wash("M38 36H45V45H38ZM63 36H70V45H63Z", "umber", s=1.1),
        wash("M7 35C7 19 28 12 54 12S101 19 101 35C101 42 98 46 91 46H83C77 46 74 43 74 38C74 32 66 29 54 29S34 32 34 38C34 43 31 46 25 46H17C10 46 7 42 7 35Z", "red", "#A5203A", 1.2, way=(20, 14, 95, 46), bloom=[(83, 30, 6)], bare=["M20 26C28 19 40 17 52 17C41 20 31 22 23 29C20 31 17 29 20 26Z"]),
        wash(disc(54, 70, 17), "sand", s=.55), *[wash(disc(54 + 11.6 * math.sin(t * .56), 70 - 11.6 * math.cos(t * .56), 2.5), "indigo", s=1.1, wob=.5) for t in range(-4, 6)], wash(disc(54, 70, 5.6), "red", s=1.1, wob=.6),
        brush("M17 88C6 88 4 78 10 76S16 66 9 63", "umber", 2.6, dry=.7)],
    food=[
        *put([wash("M0 -36C7 -36 10 -28 12 -20C15 -9 27 -3 27 15C27 31 15 38 0 38S-27 31 -27 15C-27 -3 -15 -9 -12 -20C-10 -28 -7 -36 0 -36Z", "yellow", "leaf", 1.2, way=(-26, 0, 24, 14), bloom=[(9, 18, 8)], bare=["M-13 -4C-19 1 -21 9 -19 17C-15 14 -13 4 -10 -3Z"]),
              wash("M14 -6C24 0 25 10 24 18C22 30 12 34 2 35C12 28 16 14 14 -6Z", "coral", "leaf", .7, soft=1.6, way=(20, -4, 4, 34)), wash("M-22 24C-12 36 10 36 22 26C14 38 -14 40 -22 24Z", "green", s=.6, soft=1.2),
              brush("M0 -34C0 -41 3 -45 8 -49", "umber", 3.6, ends=(.7, 1)), wash("M3 -39C10 -52 25 -52 33 -44C26 -35 12 -34 3 -39Z", "green", "leaf", 1.2, way=(4, -40, 32, -44), bare=["M7 -40L28 -44L8 -39Z"])], 6, move=(37, 53)),
        *put([wash("M0 -27C5 -27 8 -21 9 -15C11 -7 20 -2 20 11C20 23 11 28 0 28S-20 23 -20 11C-20 -2 -11 -7 -9 -15C-8 -21 -5 -27 0 -27Z", "leaf", "ochre", 1.3, way=(-14, -20, 14, 24), bare=["M0 -23C3 -23 5 -19 6 -13C8 -4 16 0 16 11C16 20 9 24 0 24S-16 20 -16 11C-16 0 -8 -4 -6 -13C-5 -19 -3 -23 0 -23Z"]),
              wash("M0 -22C3 -22 4 -18 5 -12C7 -3 15 1 15 11C15 19 8 23 0 23S-15 19 -15 11C-15 1 -7 -3 -5 -12C-4 -18 -3 -22 0 -22Z", "yellow", s=.36), brush("M0 -18C0 -8 0 0 0 5", "ochre", 1.3, .8), wash("M0 3C6 5 7 14 0 18C-7 14 -6 5 0 3Z", "ochre", s=.8), wash("M-2.6 7C-.6 9 -.6 13 -2.6 15C-4.6 13 -4.6 9 -2.6 7ZM2.8 7C4.8 9 4.8 13 2.8 15C.8 13 .8 9 2.8 7Z", "umber", s=1.3, wob=.3)], 14, move=(80, 70))],
    messages=[
        *put([wash("M-4.6 -52H4.6V-42H-4.6Z", "brown", "ochre", 1.1), wash("M-7 -45H7V-40H6V-31C7 -21 19 -19 19 -7V38C19 44 15 47 9 47H-9C-15 47 -19 44 -19 38V-7C-19 -19 -7 -21 -6 -31V-40H-7Z", "teal", "green", .95, way=(-10, -40, 10, 40), bloom=[(9, 34, 7)], bare=["M-10 -6L9 -9L11 29L-9 32Z", "M-15 -6C-14 -9 -12 -11 -11 -12L-12 2L-14 20Z"]),
              wash("M-9 -5L8 -8L10 28L-8 31Z", "sand", s=.42), wash("M8 -8C13 -8 14 -3 10 -2L10 28C14 27 14 23 11 22Z", "ochre", s=.7), brush("M-8.5 12L10 9", "red", 3.4, 1.3, ends=(1, 1)), wash(disc(1, 11, 4), "red", s=1.2, wob=.5)], 38, move=(58, 49)),
        dry("M4 86C14 80 24 79 33 75C41 72 47 78 56 78C68 77 72 82 82 82C92 82 99 86 104 90V96H4Z"), wash("M5 87C15 81 25 80 34 76C41 73 47 79 56 79C68 78 72 83 82 83C92 83 99 87 103 91C96 95 82 93 70 93C48 95 22 95 5 87Z", "sand", "ochre", 1.15, way=(60, 76, 40, 98), bloom=[(80, 88, 4)]), brush("M46 85C56 83 66 86 78 86", "brown", 1.5, .6, dry=.3),
        dry("M3 89C16 95 24 90 36 94S58 91 70 95S92 91 105 93C103 101 88 104 62 104C32 105 6 102 3 89Z"), wash("M4 90C16 96 24 91 36 95S58 92 70 96S92 92 104 94C102 100 88 103 62 103C32 104 7 101 4 90Z", "sky", "sea", 1.2, way=(50, 92, 46, 104), bare=["M20 98L38 98L27 100Z", "M66 99L86 98L72 101Z"])],
    mail=[
        wash("M47 60H61V98H47Z", "brown", "umber", 1.1, way=(46, 70, 62, 74), bare=["M50 66L52 66L51.5 88L50 90Z"]),
        dry("M30 20H80C94 20 101 30 101 44V63H8V42C8 28 16 20 30 20Z"), wash("M38 20H80C94 20 101 30 101 44V63H56V42C56 30 49 22 38 20Z", "blue", "teal", 1.05, way=(60, 24, 98, 62), bloom=[(88, 50, 7)], bare=["M58 26C66 24 74 24 82 26C76 28 68 28 60 30Z"]),
        wash("M8 63V41C8 28 16 20 30 20S53 28 53 41V63Z", "sky", "blue", .95, way=(14, 26, 48, 66), bare=["M14 40C14 33 18 28 23 27C19 32 17 40 17 48Z"]), wash("M24 44C24 41 37 41 37 44V48C37 51 24 51 24 48Z", "indigo", s=1.1, wob=.5),
        dry("M71 38V7H95L89 14L95 21H78V38Z"), wash("M72 38V8H93L87 14L93 20H77V38Z", "red", "coral", 1.25, way=(90, 10, 72, 36)), wash(disc(74.5, 41, 3.6), "umber", s=1.1, wob=.5),
        dry("M19 99C25 92 28 85 30 81C33 85 34 89 36 91C38 85 42 79 46 75C45 83 48 87 50 90C54 85 58 83 60 77C63 83 63 87 66 90C70 87 74 85 78 79C77 87 82 92 89 99Z"), wash("M20 98C26 92 28 86 30 82C33 86 34 90 36 92C38 86 42 80 46 76C45 84 48 88 50 91C54 86 58 84 60 78C63 84 63 88 66 91C70 88 74 86 78 80C77 88 82 93 88 98C70 102 38 102 20 98Z", "leaf", "green", 1.2, way=(30, 80, 80, 100))],
    camera=[
        brush("M15 47C3 28 20 7 42 12S66 20 80 11S106 28 94 47", "brown", 4.4, 1.15, ends=(1, 1)),
        wash("M16 43C16 40 18 38 21 38H37L41 30H67L71 38H87C90 38 92 40 92 43V50H16Z", "steel", "slate", .8, way=(20, 36, 90, 46), bare=["M44 33H62L61 35.5H43Z"]), wash("M20 33H31V38H20ZM77 34H88V38H77Z", "slate", s=1.1, wob=.6),
        dry("M10 48H98V60H10Z"), wash("M10 52C10 50 11 49 13 49H95C97 49 98 50 98 52V90C98 94 96 96 92 96H16C12 96 10 94 10 90Z", "brown", "#A4512B", 1.2, way=(90, 52, 14, 94), bloom=[(22, 84, 7)], bare=["M15 54H27L20 57L16 66Z"]), dry(disc(54, 69, 23.6)), dry("M79 54H92V63H79Z"),
        wash(disc(54, 69, 22), "slate", "steel", 1.1, way=(40, 50, 70, 90), bare=[disc(54, 69, 15.8)]), wash(disc(54, 69, 14.6), "blue", "indigo", 1.35, way=(44, 80, 62, 56), bare=["M45 66C45 61 49 58 53 57.5C50 60 48 63 47.5 67Z", disc(60, 76, 1.8)]), wash("M80 55H91V62H80Z", "yellow", s=1., wob=.5)],
    browser=[
        brush("M37 9C64 -1 95 16 96 45S75 86 50 83", "ochre", 5.4, 1.3, ends=(.9, .9)), wash(disc(38, 9.5, 4.4), "ochre", s=1.4, wob=.5),
        wash("M49 82H60V90H49Z", "ochre", "brown", 1.3), wash("M29 100C29 93 38 90 54 90S80 93 80 100C80 102 78 103 75 103H34C31 103 29 102 29 100Z", "brown", "umber", 1.2, way=(34, 92, 76, 102), bare=["M37 95C41 93.5 46 93 51 93L38 97Z"]),
        dry(disc(52, 45, 35)), wash(disc(52, 45, 34.5), "sea", "blue", 1.1, way=(34, 22, 72, 74), bloom=[(37, 68, 6)]), *[dry(q) for q in ("M39 37C41 33 47 32 52 32.5C57 32 62 33 65 35C67 40 69 44 75 45C74 50 69 54 67 58C67 64 62 71 57 74C53 73 52 67 51 62C50 58 50 55 48 53C43 54 37 52 36 47C35 43 37 40 39 37Z", "M41 28C39 24 44 22 47 20C48 15 54 12 60 13C67 14 75 20 80 28C82 33 78 35 75 32C72 35 68 33 66 30C62 32 60 29 57 28C55 30 52 27 49 28C46 31 42 31 41 28Z", "M19 43C25 44 30 49 30 54C29 61 26 66 23 65C18 58 17 50 19 43Z")],
        wash("M39 37C41 33 47 32 52 32.5C57 32 62 33 65 35C67 40 69 44 75 45C74 50 69 54 67 58C67 64 62 71 57 74C53 73 52 67 51 62C50 58 50 55 48 53C43 54 37 52 36 47C35 43 37 40 39 37Z", "leaf", "ochre", 1.15, way=(60, 66, 50, 34), wob=.6, thin=.9), wash("M41 28C39 24 44 22 47 20C48 15 54 12 60 13C67 14 75 20 80 28C82 33 78 35 75 32C72 35 68 33 66 30C62 32 60 29 57 28C55 30 52 27 49 28C46 31 42 31 41 28Z", "green", "leaf", 1.1, way=(44, 26, 78, 30), wob=.6, thin=.9), wash("M19 43C25 44 30 49 30 54C29 61 26 66 23 65C18 58 17 50 19 43Z", "leaf", "green", 1.1, way=(20, 46, 26, 64), wob=.6, thin=.9)],
    photos=[
        brush("M3 20C22 31 40 32 56 27S90 14 105 19", "umber", 1.7, 1.2, ends=(1, 1)),
        *put([wash("M-23 -27H23V29H-23Z", "sand", s=.34), wash("M-18.5 -22H18.5V16H-18.5Z", "sky", "coral", .9, way=(0, -22, 0, 2), bare=[disc(8, -9, 5)]), wash(disc(8, -9, 4.4), "yellow", s=1.2, wob=.5), dry("M-18.5 3.4C-12 -8.6 -6 -7.6 0 .4C6 -5.6 12 -3.6 18.5 4.4V16H-18.5Z"), wash("M-18.5 4C-12 -8 -6 -7 0 1C6 -5 12 -3 18.5 5V16H-18.5Z", "green", "pine", 1.2, way=(0, -6, 0, 16)), dry("M-3.8 -35.5H3.8V-19.5H-3.8Z"), wash("M-3.4 -35H3.4V-20H-3.4Z", "ochre", "brown", 1.3, wob=.6)], 7, move=(29, 62)),
        *put([wash("M-22 -27H22V29H-22Z", "sand", s=.34), wash("M-17.5 -22H17.5V16H-17.5Z", "yellow", "ochre", .75, way=(0, -22, 0, 16)), brush("M0 14C-1 8 0 4 0 0", "green", 2.8, 1.2, ends=(1, 1)), *[dry(egg(9.3 * math.sin(t * 1.2566), -5 - 9.3 * math.cos(t * 1.2566), 5.8, 5.8)) for t in range(5)], dry(disc(0, -5, 6)), *[wash(egg(9 * math.sin(t * 1.2566), -5 - 9 * math.cos(t * 1.2566), 5.4, 5.4), "red", "rose", 1.1, wob=.7) for t in range(5)], wash(disc(0, -5, 4), "indigo", s=1.2, wob=.5), dry("M-3.8 -35.5H3.8V-19.5H-3.8Z"), wash("M-3.4 -35H3.4V-20H-3.4Z", "ochre", "brown", 1.3, wob=.6)], -8, move=(79, 57))],
    calendar=[
        dry("M17 15H91V96H18Z"), wash("M16 14H92V31H16Z", "red", "#A5203A", 1.2, way=(20, 16, 90, 30), bare=[disc(54, 21, 5), "M21 18H38L22 21Z"]), wash(disc(54, 21, 3.4), "slate", s=1.3, wob=.4),
        wash("M17 33H91V80L73 98H17Z", "sand", "ochre", .45, way=(30, 40, 96, 110)), dry("M92 79C84 77 77 77 73 79C74 86 74 93 72 99H92Z"), wash("M91 80C84 78 78 78 74 80C75 86 75 92 73 98Z", "ochre", "brown", .95, way=(88, 80, 74, 90)), wash("M91 82L74 99L91 97Z", "shade", s=.8), wash("M17 98H73L70 102H20Z", "ochre", "brown", .9),
        brush("M29 46C35 39 49 41 47 52C46 58 40 60 36 60C44 60 51 64 49 73C47 83 33 85 27 77", "indigo", 6.2, 1.3, ends=(.6, .6)), brush("M61 50C66 48 69 45 71 41V80", "indigo", 6.4, 1.3, ends=(.5, .9))],
    music=[
        *put([wash("M0 -13C7 -17 19 -15 20 -5C20 -1 18 2 19 5L13 6C10 10 10 15 14 20L21 20C20 24 25 28 25 35C25 46 14 50 0 50S-25 46 -25 35C-25 28 -20 24 -21 20L-14 20C-10 15 -10 10 -13 6L-19 5C-18 2 -20 -1 -20 -5C-19 -15 -7 -17 0 -13Z", "orange", "brown", 1.35, way=(-18, 0, 22, 44), bloom=[(-13, 36, 6)], bare=["M-15 -5C-15 -9 -11 -11 -7 -10.5C-11 -8 -12 -5 -12.5 -2Z", "M18 28C22 33 21 40 16 44C18 38 19 33 18 28Z"]),
              dry("M-4.4 -44H4.4L5.4 17H-5.4Z"), dry("M-9 23H9L7.5 28.5H-7.5Z"), dry("M-5 31H5L3.6 48H-3.6Z"), wash("M-3.4 -44H3.4L4.4 16H-4.4Z", "umber", s=1.5, wob=.5), wash("M-3.6 -44C-5 -50 -4 -57 1 -57C6 -57 7 -51 3.6 -44Z", "brown", "umber", 1.3, wob=.6), brush("M-9 -50H9M-8 -45.5H8", "umber", 2.2, 1.3, ends=(1, 1)), wash("M-8 24H8L6.5 27.5H-6.5Z", "sand", s=1.1, wob=.4), wash("M-4 32H4L2.6 47H-2.6Z", "umber", s=1.4, wob=.5),
              brush("M-9 14C-6 17 -14 26 -11 30M9 14C6 17 14 26 11 30", "umber", 2.2, 1.4, ends=(1, 1))], 32, move=(45, 57)),
        dry("M42 97L52 104L58 97L48 90Z"), brush("M48 100L99 24", "brown", 3.2, 1.3, ends=(1, 1)), brush("M55 100L103 31", "shade", 1.5, .9, ends=(1, 1)), wash("M44 97L52 102L56 97L48 92Z", "umber", s=1.4, wob=.5)],
    weather=[
        wash("M10 92C16 85 34 86 48 84S86 82 98 90C102 96 84 101 58 101S6 100 10 92Z", "sky", "blue", .95, way=(20, 88, 80, 98), bare=["M22 91L40 89L26 93Z"]), brush("M62 96C74 97 84 95 94 92", "blue", 1.8, .9, dry=.2), wash("M38 92C46 88 66 88 74 92C66 97 46 97 38 92Z", "coral", s=.55, soft=1),
        *put([brush("M0 -11V35C0 45 14 45 13 35", "umber", 3.8, 1.3, ends=(1, 1)), dry("M-46 0C-44 -26 -26 -41 0 -44C26 -41 44 -26 46 0C39 -7 30 -7 22 1C13 -7 5 -9 0 -9S-13 -7 -22 1C-30 -7 -39 -7 -46 0Z"), wash("M-46 0C-44 -26 -26 -41 -2 -43C-16 -32 -22 -18 -22 1C-30 -7 -39 -7 -46 0Z", "orange", "red", 1.15, way=(-14, -40, -40, 0), bloom=[(-32, -13, 5)]), wash("M-20.5 1C-20 -18 -13 -34 0 -43C13 -34 20 -18 20.5 1C13 -7 5 -9 0 -9S-13 -7 -20.5 1Z", "yellow", "orange", 1.1, way=(0, -42, 4, 2), bare=["M-13 -12C-11 -22 -8 -29 -4 -34C-6 -26 -8 -18 -9 -11Z"]), wash("M46 0C44 -26 26 -41 2 -43C16 -32 22 -18 22 1C30 -7 39 -7 46 0Z", "red", "#A5203A", 1.15, way=(14, -40, 42, 0)), wash("M-1.8 -50H1.8V-42H-1.8Z", "umber", s=1.3, wob=.4)], 9, move=(56, 54))],
    settings=[
        *put([wash("M-7.5 53C-7.5 59 7.5 59 7.5 53L6.5 -1C13 -3 19 -8 20 -14H-4V-24L-8 -50C-19 -45 -25 -34 -23 -23C-21 -12 -15 -4 -7.5 -1Z", "sky", "blue", 1.15, way=(-22, -40, 6, 4), bloom=[(-11, -12, 4)], bare=[disc(0, 49, 3.4), "M-18 -26C-18 -34 -15 -40 -11 -43L-12 -30L-14 -20Z"]), dry("M-7.3 13L7 10L8 53C8 59.5 -8 59.5 -8 53Z", wob=.4), wash("M-6.9 14L6.7 11L7.5 53C7.5 59 -7.5 59 -7.5 53Z" + disc(0, 49, 3.6), "red", "orange", 1.2, way=(-4, 54, 4, 12), wob=.7, bare=["M-4 20L-1.5 19L-2.5 38L-4.5 40Z"]),
              dry("M-4 -27H12V-2H-2Z"), wash("M-1.5 -17H21C25 -26 22 -39 14 -48L7 -45L10 -25H-1.5Z", "blue", "sky", 1.1, way=(2, -20, 18, -44), bare=["M13 -42C17 -36 18 -30 17 -25L15 -25Z"]), wash("M1 -12H12V-4H1Z", "ochre", "brown", 1.4, wob=.5), brush("M4 -12V-4M8.4 -12V-4", "umber", 1.2, 1.3, ends=(1, 1))], 38, move=(47, 56)),
        *put([wash("M-14 0L-7 -12.5H7L14 0L7 12.5H-7Z" + disc(0, 0, 6), "ochre", "brown", 1.3, way=(-10, -10, 10, 12), bare=["M-10 -2L-5.5 -10H-2L-7 -1Z"])], 12, move=(86, 84))],
    passwords=[
        *[q for t, c, e, m in ((47, "steel", "slate", 0), (-47, "ochre", "brown", 1), (0, "coral", "#8A3B25", 2)) for q in put([
            dry(KEY[m], wob=.4), wash(KEY[m], c, e, 1.25, way=(-6, 16, 6, 78), wob=.7, thin=.5)], t, move=(54, 25), size=.88)],
        dry(disc(54, 21, 17.6) + disc(54, 21, 11.4), wob=.4), wash(disc(54, 21, 17) + disc(54, 21, 12.2), "slate", "steel", 1.35, way=(40, 8, 68, 36), wob=.6, bare=["M41 14C43 10 47 7 51 6L45 13L42 18Z"])],
)


GROUND = "own"


def big(job, ground=None): return Sheet().paint(THINGS[job]).picture(ground or GROUND)


@lru_cache(4)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Watercolor", halo=.95, has=tuple(THINGS), draw=draw)
