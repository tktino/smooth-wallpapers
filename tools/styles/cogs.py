"""Cogs and Springs: cases of brass, steel and enamel with one opening, and behind it works that fit together: every pair of wheels has teeth of the same size, stands at the right distance, and tooth meets gap. Small red bearings, blue screws."""
import matter
from matter import *

BRASS_, STEEL, BLUE, RED, CREAM, GREEN, NAVY, WHITE, TEAL, DARK, RUBY, SCREW, COPPER = "#D9A441", "#AEB9C2", "#2F5E9C", "#B92F33", "#F2E8D2", "#2E6E54", "#22324E", "#F6F3EA", "#2F8089", "#2A2622", "#D21F3F", "#3454B8", "#C77B4A"
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
C = lambda x, y, r: F(ring(x, y, r, False))
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
R = lambda x, y, w, h, r=0: rr(x, y, w, h, r) if r else f"M{x} {y}H{x + w}V{y + h}H{x}Z"
_shape_of, _skin = matter.shape_of, matter.skin


def shape_of(p, n, seed):
    m = _shape_of(p, n, seed); return m * (1 - mask([G(p["cut"], size=.96)], n)) if p.get("cut") else m


def skin(p, n, seed):
    """Steel, brushed; a plate with rings ground into it, as watchmakers do; a wheel, turned on a lathe."""
    k = n / 108
    if p["stuff"] == "steel": g = .5 * cloud(n, seed + 2, 40, .6, p["ang"]) + .5 * cloud(n, seed + 3, 22, 1.1, p["ang"]); return .90 + .20 * g, .10 * g
    if p["stuff"] == "brass": return .985 + .03 * cloud(n, seed + 2, 9, 9), 0                      # polished, without a grain
    if p["stuff"] == "plate":
        y, x = np.mgrid[0:n, 0:n].astype(np.float32) / k; s = 9.; best = np.full(x.shape, .8, np.float32)
        for a in (0, 1):
            u, v = (x + a * s / 2) % s - s / 2, (y + a * s / 2) % s - s / 2; r = np.hypot(u, v); t = np.arctan2(v, u); best = np.where(r < s * .56, .84 + .26 * np.abs(np.sin(t + .7)) + .07 * np.sin(r * 9), best)
        return best, 0
    return _skin(p, n, seed)


matter.shape_of, matter.skin = shape_of, skin


def P(stuff, color, *shapes, cut=None, **k):
    """A part of the case or of the works. cut: what is taken out of it."""
    return dict(M(stuff, color, *shapes, **k), cut=lay(cut if isinstance(cut, list) else [cut]) if cut else None)


# ---- The works. All teeth of one icon have the same size z: a wheel with n teeth is n * z / 2 in radius
def tooth(x, y, n, z, turn):
    """The outline of a cog; turn: where the middle of its first tooth points, in degrees from above."""
    r, out, a = n * z / 2, [], 360 / n
    for i in range(n): out += [at(x, y, q, turn + a * (i + d)) for d, q in ((-.36, r - 1.12 * z), (-.245, r - .15 * z), (-.12, r + .88 * z), (.12, r + .88 * z), (.245, r - .15 * z), (.36, r - 1.12 * z))]
    return "M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in out) + "Z"


def cog_(x, y, n, z, turn=0, color=BRASS_, arms=0, ruby=True, clip=None, stuff=None):
    """One wheel with its bearing. arms: the number of its spokes."""
    r = n * z / 2; holes = None; stuff = stuff or ("steel" if color == STEEL else "brass")
    if arms:
        i, o = r * .34, r - 1.12 * z - max(1.5, r * .16); q = []
        for j in range(arms):
            a0, a1 = 360 / arms * j + turn, 360 / arms * (j + 1) + turn; g = lambda rad: math.degrees(max(1.1, r * .075) / rad); q.append("M" + "L".join("%.2f %.2f" % at(x, y, rad, t) for rad, t in [*[(o, t) for t in np.linspace(a0 + g(o), a1 - g(o), 10)], *[(i, t) for t in np.linspace(a1 - g(i), a0 + g(i), 6)]]) + "Z")
        holes = [F("".join(q))]
    out = [P(stuff, color, tooth(x, y, n, z, turn), cut=holes, r=.9, up=.8, drop=.8, clip=clip), I("#5A3A12" if color != STEEL else "#46525E", .7, ring(x, y, r - 1.12 * z - .8), solid=.55, rough=0, clip=clip)]
    if ruby: b = max(1.9, min(3.6, r * .20)); out += [P("brass", "#E8BE62", C(x, y, b * 1.45), r=1, drop=.5, clip=clip), P("glass", RUBY, C(x, y, b), r=b * .8, up=.7, drop=0, clip=clip), I("#4A0814", 1, C(x, y, b * .32), rough=0, clip=clip)]
    return out


def train(x, y, z, first, *more, clip=None):
    """Wheels that drive each other. first: (teeth, turn, options); more: (which wheel it is driven by, teeth, in which direction it stands, options)."""
    w = [(x, y, first[0], first[1], first[2] if len(first) > 2 else {})]
    for i, n, way, *o in more:
        x0, y0, m, t, _ = w[i]; d = z * (m + n) / 2; nx, ny = at(x0, y0, d, way); f = ((way - t) / (360 / m)) % 1; turn = way + 180 + (f - .5) * 360 / n             # here a tooth of the one stands in a gap of the other
        w.append((nx, ny, n, turn, o[0] if o else {}))
    for i in range(len(w)):                                                                       # what does not drive each other must not touch
        for j in range(i):
            if more[i - 1][0] != j and math.dist(w[i][:2], w[j][:2]) < z * (w[i][2] + w[j][2]) / 2 + 1.8 * z: raise ValueError(f"wheels {j} and {i} at {x}, {y} collide by {z * (w[i][2] + w[j][2]) / 2 + 1.8 * z - math.dist(w[i][:2], w[j][:2]):.1f}")
    return [p for u, v, n, t, o in w for p in cog_(u, v, n, z, t, clip=clip, **o)]


def spring(x, y, r0, r1, turns, w=1.1, color="#7FA2F0", clip=None):
    q = [at(x, y, r0 + (r1 - r0) * t, 360 * turns * t) for t in np.linspace(0, 1, int(turns * 30))]; return P("steel", color, L("M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q), "a", w), r=.5, drop=.6, clip=clip)


def balance(x, y, r, turn=0, clip=None):
    """The wheel that swings, with its hair spring and the screws at its rim."""
    a, b = at(x, y, r - 1, turn), at(x, y, r - 1, turn + 180); return [P("brass", "#E3B252", ring(x, y, r), cut=C(x, y, r - max(2.6, r * .17)), r=1.2, clip=clip), P("brass", "#E3B252", L(f"M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}", "a", max(2.4, r * .16)), r=1, clip=clip), *[P("brass", "#F0CE7E", C(*at(x, y, r + .6, turn + 22.5 + 45 * i), max(1.1, r * .075)), r=.8, drop=.5, clip=clip) for i in range(8)], spring(x, y, r * .2, r * .70, 2.6, max(.95, r * .075), clip=clip), P("brass", "#E8BE62", C(x, y, r * .2), r=1, clip=clip), P("glass", RUBY, C(x, y, r * .135), r=r * .1, drop=0, clip=clip)]


def screw(x, y, r=2.6, a=30, color=SCREW):
    u, v = at(x, y, r * .8, a), at(x, y, r * .8, a + 180); return [P("steel", color, C(x, y, r), r=1, up=.7, drop=.5, gloss=.5), I("#0E1834", .9, f"M{u[0]:.2f} {u[1]:.2f}L{v[0]:.2f} {v[1]:.2f}", rough=0)]


def inside(hole, *works, floor="#43382E", rim=BRASS_, wide=2.6, deep=1.):
    """An opening: the ground plate, the works on it, the shade the case throws in, and a rim around it."""
    hole = hole["path"] if isinstance(hole, dict) else hole; h = F(hole); w = [q for v in works for q in (v if isinstance(v, list) else [v])]
    for q in w:
        if not q["clip"]: q["clip"] = [h]
    return [dict(P("plate", floor, h, r=.4, up=.1, drop=0, gloss=.1)), *w, dict(kind="shade", shapes=[h], deep=deep), dict(P("steel" if rim == STEEL else "brass", rim, L(hole, "a", wide), r=1.1, drop=.7))]


def make(parts, name, px, fine=1.5):
    n = round(px * fine); k = n / 108; seed = zlib.crc32(name.encode()) % 90000; col, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); flat = []
    for p in parts: flat += p if isinstance(p, list) else [p]
    for i, p in enumerate(flat):
        s = seed + 61 * i
        if p["kind"] == "shade":
            m = mask([G(p["shapes"], size=.96)], n); z = blur(np.roll(1 - m, (round(3.0 * k), round(2.0 * k)), (0, 1)), 2.4 * k); z = np.maximum(z, .8 * blur(1 - m, 1.6 * k)); col = col * (1 - (.80 * p["deep"] * z * m)[..., None]); continue
        if p["kind"] == "ink":
            m = shaken(mask([G(p["shapes"], size=.96)], n), p["rough"], n, s) * p["solid"] * a
            if p["clip"]: m = m * mask([G(p["clip"], size=.96)], n)
            col = mix(col, hx(p["color"]), m[..., None]); continue
        c, m = part(dict(p, gloss=.38 if p["gloss"] is None and p["stuff"] == "steel" else p["gloss"]), n, s, "light")
        if p["drop"]:
            z = blur(np.roll(m, (round(1.7 * k * p["drop"]), round(1.0 * k * p["drop"])), (0, 1)), 1.4 * k * p["drop"]) * a; z = z * mask([G(p["clip"], size=.96)], n) if p["clip"] else z; col = col * (1 - (.58 * z * (1 - m))[..., None] * np.array((1, .95, .84), np.float32))
        col = mix(col, c, m[..., None]); a = np.maximum(a, m)
    return done(col, a, px)


en = lambda c, *q, r=6, **k: P("enamel", c, *q, r=r, **k)
br = lambda *q, r=3, color=BRASS_, **k: P("brass", color, *q, r=r, **k)
st = lambda *q, r=3, color=STEEL, **k: P("steel", color, *q, r=r, **k)
S_ = dict(color=STEEL); A = lambda n, **k: dict(arms=n, **k)
BUB, BUB2 = "M18 8H90C98 8 104 14 104 22V62C104 70 98 76 90 76H48L25 97V76H18C10 76 4 70 4 62V22C4 14 10 8 18 8Z", "M22 47H78A13 13 0 0 1 78 73H22A13 13 0 0 1 22 47Z"
CLOUD_ = "M27 88C13 88 5 79 5 67S14 47 26 47C30 33 41 26 53 26C68 26 79 36 81 50C93 50 102 58 102 69C102 80 94 88 83 88Z"
SIT = "M30 6L45 19C50 17 58 17 63 19L78 6C81 14 82 22 81 32C80 42 75 48 71 51C84 60 90 74 89 90C89 100 84 104 76 104H30C21 104 17 99 18 89C19 73 26 59 37 51C32 47 28 41 27 32C26 22 27 14 30 6Z"
COGS = dict(
    phone=[en(RED, "M30 34H78C84 34 87 38 89 44L103 90C105 98 101 103 94 103H14C7 103 3 98 5 90L19 44C21 38 24 34 30 34Z", r=9), br(R(35, 22, 8, 16, 2), R(65, 22, 8, 16, 2)), en(RED, "M54 5C82 5 102 12 103 24C104 34 99 38 92 38C84 38 80 35 79 28C70 23 38 23 29 28C28 35 24 38 16 38C9 38 4 34 5 24C6 12 26 5 54 5Z", r=7), *inside(C(54, 69, 26), train(46, 74, 2.3, (17, 0, A(5)), (0, 9, 52, S_), (1, 14, 10, A(4, color=COPPER)), (0, 10, 150, S_))), *[br(C(*at(54, 69, 29.5, a), 1.5), r=1) for a in range(0, 360, 36)]],
    messages=[st("M44 4H92C99 4 104 9 104 16V48C104 55 99 60 92 60H44C37 60 32 55 32 48V16C32 9 37 4 44 4Z", r=5), en(BLUE, "M17 32H81C89 32 94 37 94 45V76C94 84 89 89 81 89H44L22 105V89H17C9 89 4 84 4 76V45C4 37 9 32 17 32Z", r=6), *inside("M24 44H74A16.500 16.500 0 0 1 74 77H24A16.500 16.500 0 0 1 24 44Z", train(25.5, 60.5, 2.35, (10, 0), (0, 10, 90, S_), (1, 10, 90)))],
    mail=[en(CREAM, R(4, 18, 100, 74, 7), r=5), I("#A58A5A", 2, "M7 90L42 56M101 90L66 56", rough=0), en("#E3D3AE", "M8 18H100C102 18 104 20 103 23L61 62C57 66 51 66 47 62L5 23C4 20 6 18 8 18Z", r=5), *inside(C(54, 56, 25), train(33, 74, 1.9, (14, 0, S_)), balance(55, 55, 18.5, 35), wide=3.4), screw(13, 82), screw(95, 82)],
    camera=[st("M36 22L41 11C42 9 44 8 46 8H62C64 8 66 9 67 11L72 22Z", r=3), en(TEAL, "M16 20H92C99 20 104 25 104 32V84C104 91 99 96 92 96H16C9 96 4 91 4 84V32C4 25 9 20 16 20Z", r=6), br(R(4, 33, 100, 5), r=1.5), st(C(54, 60, 33), r=5), *inside(C(54, 60, 25.5), train(43, 64, 2.1, (16, 6, A(4)), (0, 11, 58, S_), (1, 10, 162, dict(color=COPPER))), rim=BRASS_, wide=3), P("glass", RUBY, C(91, 28.5, 3.6), r=3), br(R(12, 13, 14, 8, 2), r=2)],
    photos=[br(R(4, 8, 100, 92, 6), cut=R(17, 21, 74, 66), r=5), *inside(R(17, 21, 74, 66, 2), train(70, 42, 2.2, (13, 4, dict(ruby=True)), (0, 20, 262, A(5, color=STEEL))), en(GREEN, "M10 94V76L38 52L70 94Z", r=3), en(NAVY, "M42 94L72 62L98 88V94Z", r=3), rim="#F0CE7E", wide=2.4), *[q for x, y in ((10.5, 14.5), (97.5, 14.5), (10.5, 93.5), (97.5, 93.5)) for q in screw(x, y, 2.7, x)]],
    maps=[br("M54 82C80 82 98 86 98 93S80 105 54 105S10 101 10 93S28 82 54 82Z", r=4), en(NAVY, "M54 87C66 87 74 89 74 93S66 99 54 99S34 97 34 93S42 87 54 87Z", r=2), en(RED, "M54 3C34 3 20 17 20 35C20 56 42 70 54 96C66 70 88 56 88 35C88 17 74 3 54 3Z", r=8), *inside(C(54, 36, 25.5), train(44, 40, 2.25, (15, 0, A(4)), (0, 9, 60, S_), (1, 9, 158, dict(color=COPPER))), wide=3)],
    calendar=[en(CREAM, R(5, 14, 98, 90, 8), r=5), en(NAVY, "M13 14H95C100 14 103 17 103 22V37H5V22C5 17 8 14 13 14Z", r=4), st(R(25, 4, 8, 22, 4), R(75, 4, 8, 22, 4), r=3), *inside(R(15, 46, 78, 48, 5), train(26, 70, 2.3, (18, 0, A(5)),), train(82, 70, 2.3, (18, 10, A(5, color=STEEL)),), P("enamel", WHITE, R(32, 49, 44, 42, 4), r=9, up=.35, gloss=.2), I("#1C2434", 6.4, "M40 60L46 56V84M55 56H69L60 84", rough=0)), screw(11, 98, 2.2), screw(97, 98, 2.2)],
    clock=[br(R(46, 2, 16, 10, 3), r=3), br(C(54, 58, 47), r=5), en(WHITE, C(54, 58, 40), r=2, gloss=.3), *[I("#1C2434", 3.6 if i % 3 == 0 else 2, "M%.2f %.2fL%.2f %.2f" % (*at(54, 58, 37, 30 * i), *at(54, 58, 31.5, 30 * i)), rough=0) for i in range(12)], *inside(C(54, 58, 27), balance(47, 66, 13.5, 20), train(66, 50, 1.9, (12, 0, S_), (0, 16, 318, A(4)))), st("M51 61L36 37L40 35L57 57Z", r=1.4, color=SCREW), st("M52 55L83 43L84 46L56 61Z", r=1.4, color=SCREW), br(C(54, 58, 4.4), r=2)],
    music=[br("M45 8C46 5 49 4 52 5C60 22 90 22 92 50C92 59 88 66 83 70C84 52 70 44 56 40V78H45Z", r=3.4), en(RED, "M34 52C52 50 62 62 60 77C58 93 44 104 28 103C12 102 3 91 5 78C7 63 19 53 34 52Z", r=7), *inside(C(33, 78, 20.5), train(27.5, 81.5, 2.0, (13, 0, A(4)), (0, 8, 48, S_), (0, 7, 140, dict(color=COPPER))), wide=2.8)],
    # the sun is a wheel, and drives the ones inside the cloud
    weather=[br(tooth(74, 32, 16, 3.6, 0), r=2), br(C(74, 32, 19), r=5, color="#F0B93C"), en("#5F92C4", CLOUD_, r=9), *inside("M30 57H76A11 11 0 0 1 76 79H30A11 11 0 0 1 30 57Z", train(31, 68, 1.75, (10, 0), (0, 12, 90, S_), (1, 9, 90, dict(color=COPPER)), (2, 7, 90)), rim=STEEL, wide=2.4), *[st(f"M{x} 90C{x + 4} 96 {x + 4.6} 99 {x + 4} 101.500C{x + 2.6} 105.500 {x - 2.6} 105.500 {x - 4} 101.500C{x - 4.600} 99 {x - 4} 96 {x} 90Z", r=2, color="#7FA9D6") for x in (28, 54, 80)]],
    settings=[br(tooth(54, 54, 12, 7.1, 0), r=4), *inside(C(54, 54, 28.5), train(46, 62, 2.25, (15, 0, A(5, color=STEEL)), (0, 11, 40), (1, 8, 291, dict(color=COPPER)), (0, 8, 128)), rim=STEEL, wide=3.4), *[q for i in range(6) for q in screw(*at(54, 54, 33.4, 60 * i + 15), 1.7, 50 * i)]],
    store=[en(CREAM, R(11, 38, 86, 66, 3), r=4), en(GREEN, R(69, 57, 22, 47, 2), r=3), br(C(74, 82, 2), r=1.4), *inside(R(16, 55, 46, 40, 3), train(30, 76, 2.3, (13, 0, A(4)), (0, 9, 75, S_), (1, 8, 176, dict(color=COPPER))), wide=2.6), *[en((RED, CREAM)[i % 2], f"M{16 + 15.2 * i:.1f} 5H{31.2 + 15.2 * i:.1f}L{24 + 20 * i:.1f} 38C{24 + 20 * i:.1f} 52 {4 + 20 * i:.1f} 52 {4 + 20 * i:.1f} 38Z", r=3.4) for i in range(5)], br(R(14, 3, 80, 6, 2), r=2)],
    health=[en(RED, heart, r=11), *inside(C(54, 49, 29), train(33, 65, 2.2, (15, 0, S_)), balance(57, 46, 20, 60), wide=3.2), *screw(21, 26, 2.8, 70), *screw(87, 26, 2.8, 20)],
    # a mill for pepper: the one kitchen thing that always had a wheel in it
    food=[br(L("M54 13C66 5 80 5 92 11", "a", 5), r=2), en(RED, C(95, 13, 7), r=5), br("M30 34C30 20 40 12 54 12S78 20 78 34Z", r=5), br(R(26, 33, 56, 7, 3), r=2), en(GREEN, "M30 40H78C76 48 78 54 84 62C90 72 90 86 88 96H20C18 86 18 72 24 62C30 54 32 48 30 40Z", r=7), br(R(15, 94, 78, 10, 3), r=3), *inside(C(54, 70, 23.5), train(44, 74, 2.35, (13, 0, A(4)), (0, 8, 55, S_), (1, 8, 152, dict(color=COPPER))), wide=3)],
    home=[st(R(76, 9, 13, 32, 2), r=2), en(CREAM, "M16 48L54 16L92 48V97C92 101 90 104 86 104H22C18 104 16 101 16 97Z", r=4), en(BLUE, "M54 4L107 49L99 58L54 20L9 58L1 49Z", r=4), *inside("M27 70A27 27 0 0 1 81 70V96H27Z", train(45, 77, 2.45, (15, 0, A(5)), (0, 9, 65, S_), (1, 9, 330, dict(color=COPPER))), wide=3), br(R(26, 95, 56, 6, 2), r=2)],
    # wound up, it wags its tail
    pets=[br(L("M88 74H97", "a", 4.4), r=1.6), br("M97 74C91 66 92 57 98 57S107 66 100 74C107 82 104 91 98 91S91 82 97 74Z", cut=[C(98.5, 65, 2.6), C(98.5, 83, 2.6)], r=2), en("#E08A34", SIT, r=8), I("#8A4310", 3, "M54 19V27M46 20L47 26M62 20L61 26", rough=0), en(CREAM, C(43, 33, 5), C(65, 33, 5), r=2), I("#1C1A1E", 1, C(44, 33, 2.9), C(64, 33, 2.9), rough=0), I("#8E2430", 1, F("M50.500 40H57.500L54 44Z"), rough=0), I("#5A2A12", 1.8, "M54 44C53 48 48 48 46 46M54 44C55 48 60 48 62 46", rough=0), br(R(36, 51, 36, 5, 2), r=2), *inside(C(54, 79.5, 23), train(47, 83, 2.35, (12, 0, A(4)), (0, 9, 48, S_), (0, 7, 150, dict(color=COPPER))), wide=3)])

crisp = lambda im: (im.putalpha(im.getchannel("A").point([min(255, max(0, round((v - 40) * 255 / 175))) for v in range(256)])), im)[1]
draw = lambda job, px, dark: crisp(make(COGS[job], "cogs" + job, px))
STYLE = dict(name="Cogs and Springs", halo=.95, has=tuple(COGS), draw=draw)
