"""Objects of faience, cut out along their contour and painted by hand on white tin glaze: eight to look at."""
from base import *
COB, SKY, YEL, OCH, MAN, GRN, TIN = "#1D3F94", "#5E8ACB", "#EDB52E", "#C97A1E", "#5B2F52", "#3F8463", "#F3F2EA"
class Faience(Sheet):
    """The white body first, then paint that sinks into it, then the shine over all."""
    def __init__(s, body, seed=1, thick=2.6):
        super().__init__(); s.f, s.seed, s.raise_ = body, seed, np.zeros((N, N), F)
        s.base = lin(TIN) * (1 + .025 * noise(X * .08, Y * .08, seed) + .012 * noise(X * .7, Y * .7, seed + 1))[..., None]; s.thick = thick
        s.wob = .35 * noise(X * .11, Y * .11, seed + 3) + .05 * noise(X * .45, Y * .45, seed + 4)
    def free(s, f, by=0):
        """A painter leaves the white free where a light color will go: paint over paint would turn dull."""
        s.base = mix(s.base, lin(TIN) * (1 + .02 * noise(X * .3, Y * .3, s.seed))[..., None], cover(f.d - by + s.wob * .5, SOFT * 1.6))
    def lay(s, rgb, m):
        """Paint is a film: light goes through it to the white and back."""
        s.base = s.base * (1 - m[..., None] * (1 - np.clip(lin(rgb) if isinstance(rgb, str) else rgb, .004, 1)))
    def wash(s, f, color, much=.9, way=20, dry=.35, dark=None, fall=None, seed=0):
        """A broad brush: streaks along its way, thicker where it stopped at the edge."""
        d = f.d + s.wob * .8; m = cover(d, SOFT * 1.6); t = math.radians(way); u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
        streak = noise(u * .05, v * .95, s.seed + 11 + seed) * .55 + noise(u * .09, v * 2.3, s.seed + 12 + seed) * .3; pool = np.exp(-np.clip(-d, 0, 9) / .8) * .4
        k = np.clip(much * (1 - dry * .5 + dry * streak) + pool * much, 0, 1.25)
        if fall is not None: k = k * fall
        c = lin(color); s.lay(np.exp(np.log(np.clip(c, .004, 1)) * np.clip(k, 0, 1.3)[..., None]), m)
        if dark: q = np.clip(blur((d > -1.6).astype(F), 1.2 * PER) * 1.5 - .5, 0, 1) * m; s.lay(np.exp(np.log(np.clip(lin(dark), .004, 1)) * (.45 * q)[..., None]), m)
    def shade(s, f, x, y, r, color, much=.6):
        """A second wash over the first, for the side away from the light. x, y: where the light is."""
        q = np.clip((np.hypot(X - x, Y - y) - r) / r, 0, 1); q = np.clip(q * 1.5 + .22 * noise(X * .25, Y * .25, s.seed + 21), 0, 1); q = np.round(q * 3) / 3 * .5 + q * .5
        s.lay(np.exp(np.log(np.clip(lin(color), .004, 1)) * (q * much)[..., None]), cover(f.d + s.wob * .6 + .3, SOFT * 1.6))
    def line(s, f, w=1.7, color=COB, vary=.3, ends=True, seed=0):
        """A thin brush: it presses and lifts."""
        a = f.a; run = 1 + vary * (noise(a * .11, a * 0 + 3.7, s.seed + 31 + seed) + .12 * noise(a * .4, a * 0 + 1.1, s.seed + 32 + seed))
        d = np.abs(f.d + s.wob * .55) - w / 2 * run; k = .92 + .16 * noise(X * .5, Y * .5, s.seed + 33); s.lay(np.exp(np.log(np.clip(lin(color), .004, 1)) * np.clip(k, .5, 1.15)[..., None]), cover(d, SOFT * 1.5))
    def draw(s, path, w=1.5, color=COB, taper=True):
        """One free stroke, thin at both ends."""
        for q in path.replace("M", "|M").split("|")[1:]:
            f = Form(line=q, w=0); long = float(f.a[f.d < 3].max()) if (f.d < 3).any() else 1; t = np.clip(f.a / max(long, .1), 0, 1); p = np.sin(np.pi * np.clip(t * .86 + .07, 0, 1)) ** .55 if taper else 1
            s.lay(color, cover(np.abs(f.d + s.wob * .3) - w / 2 * p, SOFT * 1.5))
    def leaf(s, x, y, way, long, wide=.34, color=COB, much=.85):
        """One press of a round brush."""
        t = math.radians(way); u, v = (X - x) * math.cos(t) + (Y - y) * math.sin(t), -(X - x) * math.sin(t) + (Y - y) * math.cos(t); k = np.clip(u / long, 0, 1); w = wide * long * np.sin(np.pi * k ** .7) ** .8 * .5
        m = np.where((u > 0) & (u < long), cover(np.abs(v) - w, SOFT * 1.8), 0); s.lay(np.exp(np.log(np.clip(lin(color), .004, 1)) * (much * (.55 + .6 * k + .15 * noise(X, Y, 5)))[..., None]), m)
    def bloom(s, x, y, r, color=TIN, eye=YEL, n=8):
        """A flower that stays free in a dark field."""
        m = np.zeros((N, N), F)
        for i in range(n):
            t = math.radians(i * 360 / n); u, v = (X - x) * math.cos(t) + (Y - y) * math.sin(t) - r * .24, -(X - x) * math.sin(t) + (Y - y) * math.cos(t); l = r * .76 * (1 if i % 2 == 0 else .74); k = np.clip(u / l, 0, 1); w = .46 * l * np.sin(np.pi * np.clip(k, .001, .999) ** .7) ** .8 * .5; m = np.maximum(m, np.where((u > 0) & (u < l), cover(np.abs(v) - w, SOFT * 1.8), 0))
        s.base = mix(s.base, lin(color), m * .96); s.gem(x, y, r * .21, eye if color == TIN else TIN)
    def reserve(s, path, w): f = Form(line=path, w=0); s.base = mix(s.base, lin(TIN), cover(np.abs(f.d + s.wob * .3) - w / 2, SOFT * 1.5))
    def dot(s, x, y, r, color=COB): s.lay(color, cover(np.hypot(X - x, Y - y) + s.wob * .4 - r, SOFT * 1.6))
    def flower(s, x, y, r, color=COB, eye=YEL, n=8, turn=0):
        for i in range(n): s.leaf(x + r * .24 * math.cos(math.radians(turn + i * 360 / n)), y + r * .24 * math.sin(math.radians(turn + i * 360 / n)), turn + i * 360 / n, r * .76 * (1 if i % 2 == 0 or n < 7 else .74), .42 if n > 6 else .62, color)
        s.gem(x, y, r * .21, eye)
    def gem(s, x, y, r, color=YEL): s.free(Form(circle=(x, y, r)), .15); s.dot(x, y, r, color)
    def up(s, f, high=1.2, r=3):
        """A part that stands out from the body."""
        t = np.clip(-f.d / r, 0, 1); s.raise_ = np.maximum(s.raise_, high * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)))
    def picture(s):
        f = s.f; f.d = f.d - .6; t = np.clip(-f.d / 4.2, 0, 1); h = s.thick * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) + blur(s.raise_, .35 * PER) + .14 * noise(X * .09, Y * .09, s.seed + 41) + .035 * noise(X * .32, Y * .32, s.seed + 42); h = blur(h, .45 * PER)
        l = np.clip(relief(h, PER, deep=.55), .42, 1.22); rgb = s.base * (.12 + .88 * l)[..., None]
        rgb = rgb * (1 - .30 * np.exp(-np.clip(-f.d, 0, 9) / .9) * np.clip((X + Y - 90) / 70, 0, 1))[..., None]                   # the far edge turns away
        gy, gx = np.gradient(h * PER * .55); nx, ny = -gx, -gy                                     # a window and the sky in the glaze
        win = np.clip(1.25 - 1.25 * np.maximum(np.abs(nx + .30) / .20, np.abs(ny + .40) / .24), 0, 1) ** .5; sky = np.clip(.10 - .22 * ny, 0, .3); g = gloss(h, PER, sharp=90, deep=.55)
        sheen = np.clip(1 - np.abs((X * .8 + Y * .6) - 46 + 3 * noise(X * .05, Y * .05, 8)) / 7, 0, 1) * .07
        rgb = rgb + (.8 * win + .5 * g * .8 + sky * .16 + sheen)[..., None] * np.array([.96, .98, 1.0], F)
        rgb = mix(film(rgb), lin(COB) * .8, cover(-f.d - .95 + s.wob * .25, SOFT * 1.4) * .96)                                # a thin cobalt line closes the white rim, so it shows on white too
        s.c[:] = 0; s.a[:] = 0; Sheet.put(s, rgb, f.cov()); return Sheet.picture(s)
def phone():
    hand = Form("M11 34C9 21 24 13 54 13S99 21 97 34C96 42 88 43 82 41C76 39 75 34 75 30C62 27 46 27 33 30C33 34 32 39 26 41C20 43 12 42 11 34Z"); body = Form("M39 33H69C71 45 77 51 85 59C92 67 95 77 95 88Q95 95 88 95H20Q13 95 13 88C13 77 16 67 23 59C31 51 37 45 39 33Z")
    s = Faience(join(hand, body, grow=3), 1); s.wash(body, SKY, .75, 80, dark=COB); s.shade(body, 38, 50, 30, COB, .75); s.wash(hand, COB, .85, 5); s.up(hand, 1.8); s.up(body, .7)
    d = Form(circle=(54, 67, 20)); s.base = mix(s.base, lin(TIN), cover(d.d + s.wob * .6, SOFT * 1.6)); s.wash(d, YEL, .95, 30, dark=OCH); s.up(d, 1.9)
    c = Form(circle=(54, 67, 7.5)); s.base = mix(s.base, lin(TIN), cover(c.d, SOFT * 1.6)); s.flower(54, 67, 6.8, COB, YEL, 6)
    for i in range(10): t = math.radians(-60 + i * 30); s.dot(54 + 13.8 * math.cos(t), 67 + 13.8 * math.sin(t), 2.5, COB)
    for q in (hand, body, d): s.line(q, 1.8)
    s.line(c, 1.1); s.draw("M20 88C22 78 26 70 32 66M88 88C86 78 82 70 76 66", 1.6); s.draw("M24 90H84", 1.3)
    for x in (24, 84): s.leaf(x, 86, -90, 9, .5, COB); s.leaf(x, 86, -40 if x < 50 else -140, 7, .45, COB)
    s.draw("M42 20C50 18 58 18 66 20", 1.4, TIN); return s
def messages():
    b = Form("M50 9H88A12 12 0 0 1 100 21V46A12 12 0 0 1 94 57L97 69L82 58H50A12 12 0 0 1 38 46V21A12 12 0 0 1 50 9Z"); f = Form("M22 33H70A14 14 0 0 1 84 47V71A14 14 0 0 1 70 85H42L23 99L26 85H22A14 14 0 0 1 8 71V47A14 14 0 0 1 22 33Z")
    s = Faience(join(b, f, grow=3.3), 2); s.wash(b, YEL, .95, 12, dark=OCH); s.line(b, 1.8); s.draw("M50 17H86", 1.6, OCH); s.draw("M91 24V46", 1.5, OCH)
    s.free(f, .6); s.up(f, 2.4); s.wash(f, COB, .84, 8); s.shade(f, 26, 40, 34, COB, .6); s.line(f, 2.1); i = Form(rect=(14, 39, 64, 40, 9)); s.free(Form(rect=(14, 39, 64, 40, 9), grow=.2)); s.wash(i, SKY, .2, 8); s.line(i, 1.1)
    for x in (27, 46, 65): s.flower(x, 59, 9, COB, YEL, 8)
    return s
def camera():
    f = Form(rect=(8, 29, 92, 63, 11)); t = Form("M35 31L41 18Q42 15 46 15H62Q66 15 67 18L73 31Z"); s = Faience(join(f, t, Form(rect=(15, 22, 13, 10, 3)), grow=3.3), 3)
    k = Form(rect=(15, 22, 13, 10, 3)); s.wash(k, OCH, .9); s.line(k, 1.5); s.wash(t, COB, .8, 0); s.line(t, 1.8); s.free(f); s.wash(f, SKY, .45, 4); s.shade(f, 30, 36, 34, SKY, .7); s.up(f, .8)
    a, b = meet(f, Form("M0 0H108V41H0Z")), meet(f, Form("M0 80H108V108H0Z"))
    for q in (a, b): s.wash(q, COB, .85, 2); s.line(q, 1.2)
    s.line(f, 2)
    for x in range(18, 91, 9):
        if abs(x - 54) > 27: s.gem(x, 35.5, 1.7)
        if abs(x - 54) > 16: s.gem(x, 86, 1.7)
    for x, w in ((19, 0), (89, 180)): s.flower(x, 60.5, 8, COB, YEL, 8)
    o = Form(circle=(54, 61, 26)); s.base = mix(s.base, lin(TIN), cover(o.d + s.wob * .4, SOFT * 1.6)); s.wash(o, YEL, .95, 50, dark=OCH); s.up(o, 2.2); s.line(o, 2)
    m = Form(circle=(54, 61, 18.5)); s.wash(m, MAN, .8, 30); s.line(m, 1.6, MAN); c = Form(circle=(54, 61, 13)); s.base = mix(s.base, lin(TIN), cover(c.d + s.wob * .3, SOFT * 1.6)); s.wash(c, SKY, .9, 40); s.shade(c, 48, 55, 7, COB, 1.1); s.line(c, 1.5)
    s.base = mix(s.base, lin(TIN), cover(np.hypot((X - 49) / 1.3, Y - 55.5) + s.wob * .3 - 2.7, SOFT * 1.6)); return s
def mail():
    f = Form(rect=(7, 23, 94, 65, 6)); s = Faience(Form(rect=(7, 23, 94, 65, 6), grow=3.3), 4); s.wash(f, YEL, .95, 6, dark=OCH); s.up(f, .5); g = Form("M8 25Q8 23 12 23H96Q100 23 100 25L60 62Q54 67 48 62Z")
    s.shade(f, 40, 30, 44, OCH, .6); s.draw("M9 86L43 58M99 86L65 58", 1.7)
    s.base = mix(s.base, lin(TIN), cover(g.d + s.wob * .4, SOFT * 1.6)); s.wash(g, COB, .84, 3); s.shade(g, 40, 22, 22, COB, .6); s.up(g, 1.9, 2.4); s.line(g, 1.9); s.line(f, 2.1); s.reserve("M22 28.5H86M22 28.5L50 54M86 28.5L58 54", .9)
    s.bloom(54, 40, 9.5)
    for x, d in ((17, 1), (91, -1)):
        s.draw(f"M{x} 78C{x} 70 {x+4*d} 66 {x+9*d} 66", 1.2); s.leaf(x, 76, -90 + 50 * d, 8, .45); s.leaf(x + 1.5 * d, 70, -90 - 25 * d, 7, .45); s.dot(x + 10 * d, 66, 1.7, OCH)
    w = Form("M54 53C59 51 65 55 64 61C67 66 62 73 56 72C50 75 43 70 44 64C41 58 47 51 54 53Z"); s.base = mix(s.base, lin(TIN), cover(w.d + s.wob * .3, SOFT * 1.6)); s.wash(w, OCH, 1.0, 30, dark=MAN); s.up(w, 3, 3); s.line(w, 1.5, MAN); s.flower(54, 62.5, 6, MAN, YEL, 6); return s
def maps():
    a = Form("M8 35L30 26L54 35L78 26L100 35V97L78 88L54 97L30 88L8 97Z"); p = Form("M54 81C46 66 30 53 30 33A24 24 0 0 1 78 33C78 53 62 66 54 81Z"); s = Faience(join(a, p, grow=3.3), 5)
    s.wash(a, YEL, .5, 20, dry=.5); sea = meet(a, Form("M0 20H32C28 36 40 42 36 54C32 66 46 74 40 108H0Z")); s.free(sea); s.wash(sea, SKY, .85, 4, dark=COB); s.line(sea, 1.4)
    land = meet(a, Form("M108 20V56C100 53 94 58 88 53S76 46 72 20Z")); s.free(land); s.wash(land, GRN, .8, 30, dark=GRN); s.line(land, 1.2, GRN)
    s.draw("M101 76C92 72 84 84 74 78S60 88 57 95", 2.2, SKY)
    for x, y in ((86, 68), (93, 67), (68, 92), (89, 90)): s.draw(f"M{x} {y}V{y-4}", 1.2, MAN, False); q = Form(circle=(x, y - 6.5, 3.4)); s.free(q); s.wash(q, GRN, 1, 60); s.line(q, .8, GRN)
    s.draw("M12 48C15 45 18 51 21 48S27 51 30 48M13 58C16 55 19 61 22 58M14 86C17 83 20 89 23 86S29 89 32 86", 1.3)
    for x, d in ((30, 1), (54, -1), (78, 1)): s.draw(f"M{x} {26 if d>0 else 35}V{88 if d>0 else 97}", 1.2, SKY, False)
    for l, r in ((30, 54), (78, 100)): s.lay(np.exp(np.log(lin(SKY)) * .28), cover(a.d, SOFT) * ((X > l) & (X < r)))
    boat = Form("M13 72H27L24 77H16Z"); s.base = mix(s.base, lin(TIN), cover(boat.d - .5, SOFT)); s.wash(boat, OCH); s.line(boat, 1.1); sail = Form("M20 70V58L27 69Z"); s.base = mix(s.base, lin(TIN), cover(sail.d, SOFT)); s.line(sail, 1.1)
    s.line(a, 2); s.base = mix(s.base, lin(TIN), cover(p.d - 1.4, SOFT * 1.6)); s.wash(p, COB, .8, 70); s.shade(p, 44, 24, 18, COB, .8); s.up(p, 3.2, 5); s.line(p, 2)
    c = Form(circle=(54, 33, 13)); s.base = mix(s.base, lin(TIN), cover(c.d + s.wob * .3, SOFT * 1.6)); s.line(c, 1.3); s.flower(54, 33, 12, OCH, YEL, 8); return s
def music():
    # A Portuguese guitar: a body like a pear, twelve strings, a head like a fan
    s0 = Form("M54 40C64 40 68 46 74 52C84 60 88 68 86 79C84 93 71 101 54 101S24 93 22 79C20 68 24 60 34 52C40 46 44 40 54 40Z"); n = Form(rect=(49, 20, 10, 40, 1)); h = Form("M49 26C47 21 42 17 41 13C46 9 62 9 67 13C66 17 61 21 59 26Z")
    s = Faience(join(s0, n, h, grow=3.3), 6); s.wash(s0, YEL, 1, 85, dry=.5, dark=OCH); s.shade(s0, 44, 62, 24, OCH, .75); s.up(s0, 1.6, 5); s.line(s0, 2.1, MAN); e = Form("M54 45C62 45 65 50 71 56C79 63 83 70 81 79C79 90 69 96 54 96S29 90 27 79C25 70 29 63 37 56C43 50 46 45 54 45Z"); s.line(e, 1.0, MAN)
    for q in (n, h): s.base = mix(s.base, lin(TIN), cover(q.d, SOFT * 1.6)); s.wash(q, MAN, .85, 90); s.up(q, 2.6); s.line(q, 1.5, MAN)
    for i in range(6): t = math.radians(-125 + i * 14); s.dot(54 + 15 * math.cos(t), 27 + 14 * math.sin(t), 1.5, YEL); s.base = mix(s.base, lin(YEL), cover(np.hypot(X - 54 - 15 * math.cos(t), Y - 27 - 14 * math.sin(t)) - 1.5, SOFT * 1.5))
    v = Form(circle=(54, 9.6, 4.2)); s.f = join(s0, n, h, v, grow=3.3); s.free(v); s.wash(v, OCH, .9, 20, dark=MAN); s.up(v, 2.2); s.line(v, 1.2, MAN); s.draw('M56.4 10.4C55.8 12.6 51.8 12.4 51.8 9.7C51.8 7.4 55.2 7.4 55 9.8', 1.1, MAN)
    r = Form(circle=(54, 68, 10.5)); s.base = mix(s.base, lin(TIN), cover(r.d, SOFT * 1.6)); s.line(r, 1.6, COB); q = Form(circle=(54, 68, 6.8)); s.wash(q, MAN, 1.1); s.line(q, 1.2, MAN)
    for i in range(16): t = math.radians(i * 22.5); s.dot(54 + 8.6 * math.cos(t), 68 + 8.6 * math.sin(t), .9, COB)
    for x, d in ((37, 1), (71, -1)): s.draw(f"M{x} 90C{x-6*d} 84 {x-5*d} 74 {x} 70", 1.4); s.leaf(x - 3 * d, 84, -90 + 55 * d, 8, .5); s.leaf(x - 4 * d, 78, -90 - 40 * d, 7, .5); s.leaf(x, 71, -90 + 20 * d, 7, .5)
    b = Form(rect=(43, 86, 22, 4, 1.5)); s.base = mix(s.base, lin(TIN), cover(b.d, SOFT)); s.wash(b, MAN, 1); s.up(b, 3)
    for i in range(6): x = 50.5 + i * 1.4; m = cover(np.abs(X - x) - .22, SOFT) * ((Y > 21) & (Y < 87)); s.base = mix(s.base, lin(TIN), m * .95)
    return s
def calendar():
    f = Form(rect=(12, 18, 84, 82, 9)); r = [Form(rect=(x - 3.4, 8, 6.8, 19, 3.4)) for x in (33, 75)]; s = Faience(join(f, *r, grow=3.3), 7); s.wash(f, SKY, .22, 85); s.shade(f, 40, 50, 46, SKY, .6); s.up(f, .6)
    g = meet(f, Form("M0 0H108V43H0Z")); s.wash(g, COB, .85, 3); s.line(g, 1.5); s.line(f, 2.1)
    for x in (22, 54, 86): s.base = mix(s.base, lin(TIN), cover(np.hypot(X - x, Y - 34) - 6, SOFT * 1.6)); s.flower(x, 34, 6, COB, YEL, 8)
    for q in r: s.base = mix(s.base, lin(TIN), cover(q.d, SOFT)); s.wash(q, YEL, 1, 90, dark=OCH); s.up(q, 3, 3); s.line(q, 1.5)
    for j in range(3):
        for i in range(4):
            x, y = 27 + i * 18, 55 + j * 14.8
            if (j, i) != (1, 2): s.dot(x, y, 3.5, COB if (i + j) % 2 else SKY)
    z = Form(circle=(63, 69.8, 9.6)); s.free(z); s.wash(z, YEL, 1, 30, dark=OCH); s.up(z, 1.4); s.line(z, 1.6, OCH); s.flower(63, 69.8, 7.6, MAN, YEL, 8); return s
def weather():
    c = Form("M26 79A18.5 18.5 0 0 1 24 42A23 23 0 0 1 66 38A20 20 0 0 1 80 79Z"); o = Form(circle=(68, 36, 19)); ray = []
    for k in range(8):
        t = k * math.pi / 4; a = 21.5; b = 31.5; p = math.pi / 9.5; ray.append(Form("M%.2f %.2fL%.2f %.2fL%.2f %.2fZ" % (68 + a * math.cos(t - p), 36 + a * math.sin(t - p), 68 + b * math.cos(t), 36 + b * math.sin(t), 68 + a * math.cos(t + p), 36 + a * math.sin(t + p))))
    drops = [Form(f"M{x} {y-10.5}C{x+5} {y-4} {x+8} {y-1} {x+8} {y+3}A8 7.5 0 0 1 {x-8} {y+3}C{x-8} {y-1} {x-5} {y-4} {x} {y-10.5}Z") for x, y in ((28, 91.5), (52, 93), (76, 91.5))]; s = Faience(join(c, o, *ray, *drops, grow=3.5), 8)
    for q in ray: s.wash(q, YEL, 1, 0, dark=OCH); s.line(q, 2.2, COB, .15)
    s.wash(o, YEL, 1, 40, dark=OCH); s.shade(o, 62, 30, 12, OCH, .7); s.up(o, 1.4, 6); s.line(o, 2.2, COB, .15)
    s.base = mix(s.base, lin(TIN), cover(c.d - 1.2, SOFT * 1.6)); s.up(c, 1.9, 9); s.wash(c, SKY, .5, 6, dark=COB); s.shade(c, 42, 40, 24, COB, .95); s.line(c, 4, COB, .1); s.draw("M17 63C16 54 26 49 32 56C35 61 29 66 26 62M34 43C40 32 56 32 59 43C60 51 50 54 48 47M59 43C66 42 71 48 69 54M77 69C85 67 87 57 80 52M34 71H50M55 71H60", 1.8)
    for q in drops: s.wash(q, COB, .95, 90, dark=COB); s.up(q, 2.2); s.line(q, 2.2)
    return s
import draw as _d
from objects import O as _o
from functools import partial
ALL = dict({k: partial(_d.glaze, k) for k in _o}, phone=phone, messages=messages, camera=camera, mail=mail, maps=maps, music=music, calendar=calendar, weather=weather)
