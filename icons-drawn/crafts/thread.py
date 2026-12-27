"""Objects sewn from indigo hemp and undyed linen, with kogin of white cotton: eight to look at."""
from base import *
from kogin import sew, LONGEST
CW, CH = 1.5, 1.16                                      # one warp thread and one row, in units
DEEP, MID, SOFTB, PALE, LINEN, COTTON = "#17254F", "#26448A", "#5478B8", "#9DB6DA", "#DDCBA4", "#F8F4E8"
def lattice(p, bands, small=0):
    """Diamonds p threads from middle to corner. From row to row a stitch grows by one thread on each side."""
    def f(i, j):
        u, v = np.abs(np.mod(i + p, 2 * p) - p), np.abs(np.mod(j + p, 2 * p) - p); e = np.abs(p - u - v); on = np.zeros(i.shape, bool)
        for a, b in bands: on |= (e >= a) & (e <= b)
        if small:
            c = np.minimum(u + v, 2 * p - u - v); on |= c <= small
        return on
    return f
def beans(*at, r=1):
    return lambda i, j: np.any([np.abs(i - a) + np.abs(j - b) <= r for a, b in at], 0)
def nest(*rings):
    """Diamonds in one another round one middle: (from, to) in threads."""
    return lambda i, j: np.any([(np.abs(i) + np.abs(j) >= a) & (np.abs(i) + np.abs(j) <= b) for a, b in rings], 0)
def odd(on):
    """Every stitch goes over 1, 3, 5 or 7 threads. Longer ones are caught down, even ones lose a thread."""
    on = on.copy()
    for r in on:
        i = 0
        while i < len(r):
            if not r[i]: i += 1; continue
            k = i
            while k < len(r) and r[k]: k += 1
            n = k - i
            if n > LONGEST:
                c = i + (n // 2) if n < 16 else i + LONGEST
                r[c] = False; k = c
                n = k - i
                if n > LONGEST: r[i + LONGEST:k] = False; n = LONGEST
            if n % 2 == 0: r[k - 1 if k - 1 > len(r) // 2 else i] = False
            i = k + 1
    return on
COUNTS = {}
class Cloth(Sheet):
    def picture(s, wide=1.7):
        """Every piece is backed with dark indigo that shows beside the cord, so white cord is seen on a light ground too."""
        a = s.a.copy()
        for i in range(24):
            for q in (wide, wide * .5): a = np.maximum(a, np.roll(s.a, (round(q * PER * math.sin(i * math.pi / 12)), round(q * PER * math.cos(i * math.pi / 12))), (0, 1)))
        l = np.clip(relief(blur(a, .5 * PER) * 1.2, PER), .6, 1.3); u = lin(DEEP) * (.9 * weave(X, Y, .95, 77) * l)[..., None]; k = (1 - s.a)[..., None] * a[..., None]; s.c = s.c + u * k; s.a = s.a + k[..., 0]; return Sheet.picture(s)
    def piece(s, f, color, puff=1.8, round_=6, pat=None, at=(54, 54), inset=2.4, edge="cord", tint=COTTON, seam=None, seed=1, far=1.3, much=.5, thread=COTTON, dent=None):
        t = np.clip(-f.d / round_, 0, 1); h = puff * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); h = blur(h, .5 * PER)
        s.shade(f, far, far * 1.2, much)
        w = weave(X, Y, .95, seed, 1.0); fold = noise(X * .09, Y * .07, seed + 9)
        base = lin(color) * (w * (1 + .10 * fold))[..., None]; hh = h + .05 * (w - 1) * 3
        light = 1.0
        if pat:
            n = 82; i, j = np.meshgrid(np.arange(n) - n // 2, np.arange(int(n * 1.3)) - int(n * 1.3) // 2); x0, y0 = at[0] - (n // 2 + .5) * CW, at[1] - (int(n * 1.3) // 2 + .5) * CH
            cx, cy = np.clip(((at[0] + i * CW) * PER).astype(int), 0, N - 1), np.clip(((at[1] + j * CH) * PER).astype(int), 0, N - 1)
            ins = f.d[cy, cx] < -inset - .5
            for side in (-.75, .75): ins &= f.d[cy, np.clip(((at[0] + i * CW + side * CW * .7) * PER).astype(int), 0, N - 1)] < -inset
            on = odd(pat(i, j) & ins)
            for r in on:
                for q in "".join("x" if v else " " for v in r).split(): COUNTS[len(q)] = COUNTS.get(len(q), 0) + 1
            cov, body, ply = sew(X, Y, on, CW, CH, x0, y0, SOFT, .08, seed)
            around = blur(cov, .35 * PER); base = base * (1 - .38 * around * (1 - cov))[..., None]      # it presses into the cloth
            base = mix(base, lin(thread) * (.60 + .40 * body + .07 * (ply - .5))[..., None], cov); hh = hh + .42 * body * cov
        if seam:                                        # a running stitch beside the edge
            m = stitches(f.d, f.a, -seam[0], 4.2, 2.5, .95, SOFT); r = np.clip(1 - ((f.d + seam[0]) / .55) ** 2, 0, 1)
            base = base * (1 - .3 * blur(m, .35 * PER) * (1 - m))[..., None]; base = mix(base, lin(seam[1]) * (.62 + .42 * np.sqrt(r))[..., None], m); hh = hh + .3 * np.sqrt(r) * m
        l = relief(hh, PER, deep=.85); l = np.clip(l, .25, 1.45)
        rgb = base * l[..., None]; rgb = rgb * (1 - .28 * np.exp(-np.clip(-f.d, 0, 9) / 1.3))[..., None]
        s.put(film(rgb), f.cov())
        if edge == "cord": s.rope(f.d, f.a, 2.3, tint, shadow=False)
    def rope(s, d, a, w, color, shadow=True, turn=2.1):
        """Cotton twisted from two, laid along a line. d: distance to its middle."""
        v = d / (w / 2); r2 = np.clip(1 - v * v, 0, 1); cov = cover(np.abs(d) - w / 2, SOFT)
        if shadow or True:
            m = blur(np.roll(cov, (round(.6 * PER), round(.25 * PER)), (0, 1)), .5 * PER) * .45; s.c = s.c * (1 - m * (1 - cov))[..., None]
        tw = np.abs(np.sin(math.pi * (a / turn + v * .38))); fine = .5 + .5 * np.sin(6.283 * (a / .5 - v * .9))
        h = np.sqrt(r2) * w * .42 + tw ** .6 * .35; l = np.clip(relief(h, PER, deep=.9), .3, 1.4)
        s.put(film(lin(color) * (l * (.62 + .38 * tw ** .7) * (.95 + .07 * fine))[..., None]), cov)
    def string(s, path, w=2.2, color=COTTON, turn=2.1):
        f = Form(line=path, w=0); s.rope(f.d, f.a, w, color, turn=turn)
    def knot(s, x, y, r, color=COTTON):
        f = Form(circle=(x, y, r)); s.shade(f, .7, .8, .5); t = np.arctan2(Y - y, X - x); q = np.hypot(X - x, Y - y) / r
        h = r * .8 * np.sqrt(np.clip(1 - q * q, 0, 1)) + .3 * np.abs(np.sin(t * 3 + q * 4)); s.put(film(lin(color) * np.clip(relief(h, PER, deep=.8), .3, 1.35)[..., None] * (.75 + .25 * np.abs(np.sin(t * 3 + q * 4)))[..., None]), f.cov())
def phone():
    s = Cloth(); s.string("M88 84C104 92 107 74 98 68C88 62 84 52 93 49C103 46 106 56 98 58C88 60 80 46 88 37C93 32 100 34 102 27", 2.8)
    f = Form("M17 30C15 19 22 10 31 9C36 8 40 11 42 16L46 28C47 32 46 36 43 39L38 44C42 54 52 65 63 70L68 65C71 62 75 61 79 62L91 66C96 68 99 72 98 77C97 87 88 94 77 92C44 86 22 63 17 30Z")
    s.piece(f, MID, 3.2, 10, lattice(8, [(0, 1), (4, 4)], 2), (43, 62), seed=2)
    s.piece(meet(f, Form("M8 34L52 14L40 -4L4 8Z", )), DEEP, 2.2, 7, None, edge=None, seam=(2.9, COTTON), seed=3, far=.8); s.piece(meet(f, Form("M73 102L89 56L112 60L106 104Z")), DEEP, 2.2, 7, None, edge=None, seam=(2.9, COTTON), seed=4, far=.8)
    s.rope(f.d, f.a, 2.3, COTTON); return s
def messages():
    s = Cloth(); b = Form("M54 9H88A12 12 0 0 1 100 21V46A12 12 0 0 1 95 56L97 69L83 58H54A12 12 0 0 1 42 46V21A12 12 0 0 1 54 9Z")
    s.piece(b, LINEN, 2.2, 8, None, seam=(4.2, MID), seed=5)
    f = Form("M22 33H68A14 14 0 0 1 82 47V71A14 14 0 0 1 68 85H42L24 99L26 85H22A14 14 0 0 1 8 71V47A14 14 0 0 1 22 33Z")
    s.piece(f, MID, 3, 10, lambda i, j: np.any([(np.abs(i - c) + np.abs(j) <= 4) & (np.abs(i - c) + np.abs(j) != 3) for c in (-13, 0, 13)], 0) | ((np.abs(j) >= 13) & (np.abs(j) <= 17) & (np.abs(np.mod(i + 4, 8) - 4) + np.abs(np.abs(j) - 15) <= 1)), (45, 59), seed=6); return s
def camera():
    s = Cloth(); s.string("M14 38C2 20 14 6 32 9C54 13 60 6 78 7C98 8 106 22 94 38", 2.6)
    s.piece(Form("M37 32L42 21Q43 18 47 18H62Q66 18 67 21L72 32Z"), DEEP, 1.6, 5, seed=7)
    f = Form(rect=(8, 29, 92, 62, 13)); s.piece(f, MID, 2.8, 9, lambda i, j: lattice(8, [(0, 1), (4, 4)], 2)(i, j), (54, 60), seed=8)
    s.piece(Form(rect=(77, 35, 15, 10, 3)), LINEN, 1, 3, None, edge=None, seam=(1.6, MID), seed=9, far=.7)
    s.piece(Form(circle=(54, 61, 25)), LINEN, 2.2, 6, None, seam=(4.4, MID), tint=COTTON, seed=10); c = Form(circle=(54, 61, 16.5)); s.piece(c, DEEP, 2.6, 9, nest((0, 1), (4, 4), (7, 9)), (54, 61), seed=11, inset=1.6); return s
def mail():
    s = Cloth(); f = Form(rect=(7, 24, 94, 64, 8)); s.piece(f, LINEN, 2.4, 8, None, seam=(4.6, MID), seed=12)
    s.string("M13 83L41 58M95 83L67 58", 1.7, MID, 1.8)
    g = Form("M10 26Q8 24 13 24H95Q100 24 98 26L59 63Q54 68 49 63Z"); s.piece(g, MID, 2, 7, nest((0, 1), (4, 6), (9, 9), (12, 14), (17, 17), (20, 22), (25, 25), (28, 30), (33, 33)), (54, 37), seed=13)
    s.knot(54, 66, 6.5); s.string("M54 72C48 80 60 82 54 90", 1.6); return s
def maps():
    s = Cloth(); q = [("M8 34L30 25V88L8 97Z", LINEN), ("M30 25L54 34V97L30 88Z", PALE), ("M54 34L78 25V88L54 97Z", LINEN), ("M78 25L100 34V97L78 88Z", PALE)]
    all_ = Form("M8 34L30 25L54 34L78 25L100 34V97L78 88L54 97L30 88L8 97Z")
    for k, (p, c) in enumerate(q): s.piece(Form(p), c, 1.6, 6, None, edge=None, seed=14 + k, far=.6, much=.35)
    s.rope(all_.d, all_.a, 2.3, COTTON)
    r = Form(line="M17 84C28 70 34 82 42 74S56 82 66 84S86 74 91 82", w=0); m = stitches(r.d, r.a, 0, 5.2, 3.2, 1.5, SOFT); s.c *= (1 - .35 * blur(m, .5 * PER))[..., None]; s.put(lin(DEEP) * np.clip(1 - .5 * np.abs(r.d), 0, 1)[..., None] + .03, m)
    f = Form("M54 80C46 66 31 53 31 34A23 23 0 0 1 77 34C77 53 62 66 54 80Z"); s.piece(f, MID, 3.4, 11, nest((8, 8), (11, 13), (16, 18), (21, 21), (24, 26)), (54, 34), seed=20, far=2, much=.6)
    s.piece(Form(circle=(54, 34, 8.5)), LINEN, 1.6, 4, None, seam=(2.6, MID), seed=21, far=.8); return s
def music():
    s = Cloth(); f = join(Form("M34 22Q34 18 38 17L88 7Q93 6 93 11V31L34 43Z"), Form(line="M37.5 24V80", w=8), Form(line="M89.5 14V69", w=8))
    e = [Form(path="M%.2f %.2fa17 13 -18 1 1 32.34 -10.5a17 13 -18 1 1 -32.34 10.5z" % (x - 16.17, y + 5.25)) for x, y in ((26, 82), (78, 71))]
    s.piece(f, MID, 2.2, 6, lambda i, j: lattice(6, [(0, 1)], 1)(i, j) & (25 + j * CH < 39.5 - (63 + i * CW - 34) * .2), (63, 25), seed=22)
    for k, q in enumerate(e): s.piece(q, DEEP, 3.4, 10, nest((0, 1), (4, 6)), ((26, 82), (78, 71))[k], seed=23 + k, inset=2)
    return s
def calendar():
    s = Cloth(); f = Form(rect=(12, 17, 84, 82, 11)); s.piece(f, LINEN, 2.4, 8, None, seed=26)
    g = meet(f, Form("M0 0H108V43H0Z")); s.piece(g, MID, 1.8, 6, lattice(6, [(0, 1)], 1), (54, 31.4), edge=None, seed=27, far=.9, inset=1.6); s.rope(f.d, f.a, 2.3, COTTON); s.string("M12 43H96", 1.8)
    for x in (32, 76): s.string(f"M{x} 27V11", 4.2, COTTON, 2.6)
    for r in range(3):
        for c in range(4):
            x, y = 27 + c * 18, 55 + r * 14.5
            if (r, c) == (1, 2): continue
            z = Form(f"M{x} {y-4.4}L{x+5.6} {y}L{x} {y+4.4}L{x-5.6} {y}Z"); j = np.floor((Y - y) / CH + .5); w = (3 - np.abs(j)) * CW - .2; on = cover(np.maximum(np.abs(X - x) - w, np.abs((Y - y) - j * CH) - .47), SOFT) * (np.abs(j) <= 2)
            s.c *= (1 - .25 * blur(on, .4 * PER) * (1 - on))[..., None]; v = ((Y - y) - j * CH) / .5; s.put(lin(MID) * (.65 + .55 * np.sqrt(np.clip(1 - v * v, 0, 1)))[..., None], on)
    s.piece(Form(circle=(63, 69.5, 9)), DEEP, 2, 5, nest((0, 1), (4, 4)), (63, 69.5), seed=28, inset=1.4, far=1); return s
def weather():
    s = Cloth()
    for k in range(12):
        t = k * math.pi / 6; a, b = (26.5, 31) if k % 2 else (26.5, 33.5); s.string("M%.1f %.1fL%.1f %.1f" % (68 + a * math.cos(t), 38 + a * math.sin(t), 68 + b * math.cos(t), 38 + b * math.sin(t)), 3.2, LINEN, 2.3)
    s.piece(Form(circle=(68, 38, 22)), LINEN, 3, 9, None, tint=COTTON, seam=(4.6, MID), seed=30)
    for x, y in ((30, 91), (50, 94), (70, 91)): s.piece(Form(f"M{x} {y-8}C{x+7} {y+1} {x+5} {y+8} {x} {y+8}S{x-7} {y+1} {x} {y-8}Z"), SOFTB, 1.8, 4, None, seed=31 + x % 5)
    f = Form("M26 83A18.5 18.5 0 0 1 24 46A23 23 0 0 1 66 42A20 20 0 0 1 80 83Z"); s.piece(f, MID, 3.4, 11, lattice(9, [(0, 1), (4, 5)], 1), (51, 63), seed=36, far=2); return s
ALL = dict(phone=phone, messages=messages, camera=camera, mail=mail, maps=maps, music=music, calendar=calendar, weather=weather)
