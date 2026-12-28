"""Cogs and Springs: cases of brass, steel and enamel with one opening, and behind it works that fit together: every pair of wheels has teeth of the same size, stands at the right distance, and tooth meets gap. Small red bearings, blue screws."""
import matter
from matter import *
from drawing import trace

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


def flat(v): return [q for u in v for q in flat(u)] if isinstance(v, (list, tuple)) else [v]


def inside(hole, *works, floor="#43382E", rim=BRASS_, wide=2.6, deep=1.):
    """An opening: the ground plate, the works on it, the shade the case throws in, and a rim around it."""
    hole = hole["path"] if isinstance(hole, dict) else hole; h = F(hole); w = flat(works)
    for q in w:
        if not q["clip"]: q["clip"] = [h]
    return [dict(P("plate", floor, h, r=.4, up=.1, drop=0, gloss=.1)), *w, dict(kind="shade", shapes=[h], deep=deep, clip=None), *([dict(P({STEEL: "steel", BRASS_: "brass", "#F0CE7E": "brass"}.get(rim, "enamel"), rim, L(hole, "a", wide), r=1.1, drop=.7))] if rim else [])]


# ---- More works: every thing gets what would really move it
line_ = lambda x0, y0, x1, y1: f"M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}"
rod = lambda x0, y0, x1, y1, w=2.6, color=STEEL: P("steel" if color in (STEEL, SCREW) else "brass", color, L(line_(x0, y0, x1, y1), "a", w), r=w * .45, drop=.7)
pin = lambda x, y, r=2.2: [P("brass", "#E8BE62", C(x, y, r * 1.45), r=1, drop=.5), P("glass", RUBY, C(x, y, r), r=r * .8, up=.7, drop=0)]
DIGIT = {"0": "M5 0C9 0 10 4 10 8S9 16 5 16S0 12 0 8S1 0 5 0Z", "1": "M1 4L6 0V16", "2": "M1 4C1 -1 10 -1 9.500 5C9 9 2 12 1 16H10", "3": "M1 1H9L5 6.500C11 6.500 11 16 5 16C3 16 1 15 0 13", "4": "M7 16V0L0 11H10", "5": "M9 0H2L1 7C6 5 10 7 10 11C10 15 5 17 0 14.500", "7": "M0 0H10L4 16", "8": "M5 7C1 7 1 0 5 0S9 7 5 7C-1 7 -1 16 5 16S11 7 5 7Z", "6": "M8 0C3 2 0 7 0 11C0 18 10 18 10 11C10 6 3 6 0.500 10"}


def turnd(d, a, x, y, x0=0., y0=0., size=1.):
    """A path drawn around x0, y0, turned by a degrees and laid at x, y."""
    c, w = math.cos(math.radians(a)) * size, math.sin(math.radians(a)) * size
    return "".join("M" + "L".join(f"{x + (u - x0) * c - (v - y0) * w:.2f} {y + (u - x0) * w + (v - y0) * c:.2f}" for u, v in q) + ("Z" if shut else "") for q, shut in trace(d))


def rack(x, y, a, z, back, front, thick=5., color=STEEL):
    """A toothed bar. x, y: where the wheel touches it; there it has a gap. a: the way it runs, its teeth look to the left of that way."""
    e = math.pi * z; q = [(-back, thick)]; i0, i1 = math.ceil(-back / e - .3), math.floor(front / e + .3); q += [(-back, 1.12 * z)]
    for i in range(i0, i1): q += [(e * (i + .5 + d), h) for d, h in ((-.36, 1.12 * z), (-.13, -.88 * z), (.13, -.88 * z), (.36, 1.12 * z))]
    q = [(max(-back, min(front, u)), v) for u, v in q] + [(front, 1.12 * z), (front, thick)]; return P("steel" if color == STEEL else "brass", color, turnd("M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q) + "Z", a, x, y), r=.9, up=.8, drop=.8)


def on_rack(x, y, a, n, z, **k):
    """A wheel that runs on the rack at x, y: one tooth stands in its gap."""
    u, v = x + math.sin(math.radians(a)) * n * z / 2, y - math.cos(math.radians(a)) * n * z / 2; return cog_(u, v, n, z, a + 180, **k)


def ring_gear(x, y, N, z, ways, n, sun=0, color=BRASS_, arms=0):
    """A ring with teeth inside, wheels that run in it, and the wheel in the middle that drives them."""
    out = [P("brass" if color != STEEL else "steel", color, C(x, y, N * z / 2 + 2.9 * z), cut=tooth(x, y, N, z, 0), r=1, drop=.8)]
    for w in ways: f = (w / (360 / N)) % 1; u, v = at(x, y, z * (N - n) / 2, w); out += cog_(u, v, n, z, w - f * 360 / n, color=STEEL, arms=arms)
    return out + (cog_(x, y, sun, z, 0) if sun else [])


def helix(x0, y0, x1, y1, r, turns, w=2., color="#8FA6C8"):
    """A spring that is pressed together, seen from the side: the rear halves of its rings first, then the front ones."""
    dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); ex, ey = dx / l, dy / l; g = lambda t, s_: (x0 + dx * t - ey * r * s_, y0 + dy * t + ex * r * s_); b, f = "", ""
    for i in range(turns): p, q, m = g(i / turns, -1), g((i + .5) / turns, 1), g((i + 1) / turns, -1); f += line_(*p, *q); b += line_(*q, *m)
    return [P("steel", color, L(b, "a", w * .8), r=w * .35, up=.6, drop=.4, gloss=.1), P("steel", color, L(f, "a", w), r=w * .45, drop=.6)]


def mainspring(x, y, r, turn=0):
    """A band of blue steel, wound around its arbor in a brass barrel."""
    q = [at(x, y, r * (.20 + .70 * t ** .85), 360 * 5 * t + turn) for t in np.linspace(0, 1, 170)]; return [P("brass", "#C9963A", C(x, y, r), r=1.6), P("brass", "#7A5620", C(x, y, r * .90), r=1, up=.2, drop=0), P("steel", "#5C83E0", L("M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q), "a", r * .085), r=r * .04, drop=.7, gloss=.6), P("brass", BRASS_, C(x, y, r * .19), r=1.4), P("steel", "#3C4652", R(x - r * .075, y - r * .075, r * .15, r * .15), r=.6, drop=0)]


def bell(x, y, r): return [P("brass", "#C9963A", C(x, y, r), r=2), P("brass", "#E8BC58", C(x, y, r * .90), r=r * .85, up=.7, drop=0), *screw(x, y, r * .17, 40, STEEL)]


def drum(x, y, w, h, seed=2, clip=None):
    """The roller of a music box, with its pins, and the ends it turns on."""
    g = np.random.default_rng(seed); c = [F(R(x, y, w, h))]; m = int(w / 5.2); return [rod(x - 6, y + h / 2, x + w + 6, y + h / 2, 3.4), P("brass", "#D9A441", R(x, y, w, h, 2), r=h * .5, up=.55), *[I("#6B4712", 1, *[C(x + 4 + i * (w - 8) / max(m - 1, 1), y + 2.6 + j * (h - 5) / 3 + g.uniform(-.8, .8), 1.05) for i in range(m) if g.random() < .62], rough=0, clip=c) for j in range(4)], *[I("#FFF0BE", 1, *[C(x + 4 + i * (w - 8) / max(m - 1, 1) - .5, y + 2.2 + j * (h - 5) / 3, .55) for i in range(m) if g.random() < .5], rough=0, clip=c) for j in range(4)], P("brass", "#B9832C", R(x - 2, y - 1.5, 3.4, h + 3, 1), R(x + w - 1.4, y - 1.5, 3.4, h + 3, 1), r=1)]


def comb(x, y, w, h, n):
    """The steel comb: the longer its tooth, the lower its note."""
    t = w / n; return [P("steel", "#C2CCD4", R(x, y + h * .62, w, h * .38), "".join(f"M{x + t * i + t * .14:.2f} {y + h * .22 * i / n:.2f}h{t * .72:.2f}V{y + h * .8:.2f}h{-t * .72:.2f}Z" for i in range(n)), r=.7, drop=.8)]


def iris(x, y, r, open_, n=7):
    """Blades that close on each other."""
    out = []
    for i in range(n):
        a = 360 / n * i; p = [at(x, y, r * 1.2, a - 30), at(x, y, r * 1.2, a + 74), at(x, y, open_ * 1.10, a + 74 - 8), at(x, y, open_, a + 20)]; out += [P("steel", ("#8D9AA6", "#A9B5BF")[i % 2], "M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in p) + "Z", r=.7, up=.7, drop=.8, ang=a)]
    return out + [q for i in range(n) for q in screw(*at(x, y, r * .86, 360 / n * i + 6), 1.5, 30 * i, "#D9A441")]


def worm(x, y0, y1, r, z, color=STEEL):
    """A screw that turns a wheel: its thread climbs one tooth each time round."""
    e = math.pi * z; n = int((y1 - y0) / e) + 2; return [rod(x, y0 - 9, x, y1 + 9, r * .9), P("steel", color, R(x - r * .72, y0, r * 1.44, y1 - y0, 1), r=r * .6), P("steel", "#C6D0D8", L("".join(line_(x - r, y0 + e * i + e * .30, x + r, y0 + e * i - e * .30) for i in range(1, n) if y0 + e * i + e * .3 <= y1 + .5), "a", e * .42), r=.9, drop=.6)]


def ratchet(x, y, r, n, turn=0, color=BRASS_):
    """A wheel that can only go one way, and the catch that sees to it."""
    q = []
    for i in range(n): a = turn + 360 / n * i; q += [at(x, y, r, a), at(x, y, r * .80, a + 14 / n)]
    tip = at(x, y, r * .82, turn + 360 / n * round((40 - turn) * n / 360) + 14 / n + .5); base = at(x, y, r * 1.32, 78); mid = at(x, y, r * 1.16, 56)
    return [P("brass", color, "M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q) + "Z", r=1), I("#5A3A12", .7, ring(x, y, r * .66), solid=.5, rough=0), *pin(x, y, r * .15), P("steel", "#5C83E0", f"M{tip[0]:.2f} {tip[1]:.2f}L{mid[0]:.2f} {mid[1]:.2f}L{base[0]:.2f} {base[1] - 3:.2f}L{base[0]:.2f} {base[1] + 3:.2f}L{mid[0] - .6:.2f} {mid[1] + 4:.2f}Z", r=.9), *pin(base[0], base[1], 1.8)]


def piston(x, top, bottom, w, head, crank=None):
    """One cylinder: its wall, the piston in it at the height head, and the rod down to the crank."""
    cx, cy = crank or (x, bottom + 8); return [P("steel", "#8D99A4", R(x - w / 2 - 2, top, 2.6, bottom - top), R(x + w / 2 - .6, top, 2.6, bottom - top), R(x - w / 2 - 2, top - 2, w + 4, 3), r=.8, ang=90), rod(x, head + 5, cx, cy, 2.8, COPPER), P("steel", "#D2DAE0", R(x - w / 2 + .8, head, w - 1.6, 9, 1), r=2), I("#4A5560", .9, line_(x - w / 2 + 1, head + 2.6, x + w / 2 - 1, head + 2.6), line_(x - w / 2 + 1, head + 4.8, x + w / 2 - 1, head + 4.8), rough=0)]


def number(x, y, w, h, d, size=1., ink="#1C2434"):
    """A roller with a figure on it."""
    k = h * .56 / 16 * size; return [P("enamel", WHITE, R(x, y, w, h, 1.5), r=h * .42, up=.35, gloss=.2), I(ink, max(1.5, 2.6 * k), turnd(DIGIT[d], 0, x + w / 2, y + h / 2, 5, 8, k), rough=0)]


def belt(x0, y0, r0, x1, y1, r1, w=2.2, color="#6B3A24"):
    """Two pulleys and the leather that runs around both."""
    d = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(x1 - x0, -(y1 - y0))); b = math.degrees(math.acos((r0 - r1) / d)); q = [at(x0, y0, r0, t) for t in np.linspace(a + b, a + 360 - b, 40)] + [at(x1, y1, r1, t) for t in np.linspace(a - b, a + b, 30)]
    return [P("leather", color, L("M" + "L".join(f"{u:.2f} {v:.2f}" for u, v in q) + "Z", "a", w), r=w * .4), *[v for x, y, r_ in ((x0, y0, r0), (x1, y1, r1)) for v in (P("brass", "#D9A441", C(x, y, r_ - w * .4), cut=[C(*at(x, y, r_ * .56, 60 * i + 20), r_ * .17) for i in range(6)] if r_ > 7 else None, r=1.4, drop=.5), *pin(x, y, max(1.5, r_ * .16)))]]


def chain(x, y0, y1, step_=3.6): return [P("brass", "#D9A441", *[L(ring(x, y0 + step_ * i, 1.35), "a", .95) for i in range(int((y1 - y0) / step_) + 1)], r=.5, drop=.5)]
def weight(x, y, w=8., h=17.): return [P("brass", "#E3B252", R(x - w / 2, y, w, h, 2), r=w * .45, up=.8), P("brass", "#B9832C", R(x - w / 2 - .6, y + 2, w + 1.2, 2.2), R(x - w / 2 - .6, y + h - 4, w + 1.2, 2.2), r=.8, drop=0)]
def coil(x, y, w, h, n, color=COPPER): return [P("steel", "#8D99A4", R(x - 3, y - h * .10, 4, h * 1.2, 1), R(x + w - 1, y - h * .10, 4, h * 1.2, 1), r=1), P("brass", "#8E4E2C", R(x, y, w, h), r=1), P("brass", color, "".join(line_(x + w * (i + .5) / n, y + .8, x + w * (i + .5) / n, y + h - .8) for i in range(n)) and L("".join(line_(x + w * (i + .5) / n, y + .8, x + w * (i + .5) / n, y + h - .8) for i in range(n)), "a", w / n * .86), r=w / n * .4, drop=0)]


def make(parts, name, px, fine=1.5):
    n = round(px * fine); k = n / 108; seed = zlib.crc32(name.encode()) % 90000; col, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    for i, p in enumerate(flat(parts)):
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
def wheel_h(x, y, r, n=2, turn=0): return [P("brass", "#D9A441", C(x, y, r), cut=[C(*at(x, y, r * .58, 360 / n * i + turn), r * .26) for i in range(n)], r=1.6), *pin(x, y, r * .17)]
def pill(x, y, w, h): return R(x, y, w, h, min(w, h) / 2)
CUT = "#C8322F"             # where a case is cut open to show what is in it, the cut is painted red, as on models in a museum
sheet_ = lambda *q: en(CREAM, *q, r=3)
RK = math.pi

COGS = dict(
    # two bells, and the hammer between them
    phone=[en(RED, "M30 34H78C84 34 87 38 89 44L103 90C105 98 101 103 94 103H14C7 103 3 98 5 90L19 44C21 38 24 34 30 34Z", r=9), br(R(35, 22, 8, 16, 2), R(65, 22, 8, 16, 2)), en(RED, "M54 5C82 5 102 12 103 24C104 34 99 38 92 38C84 38 80 35 79 28C70 23 38 23 29 28C28 35 24 38 16 38C9 38 4 34 5 24C6 12 26 5 54 5Z", r=7), *inside("M33 47H75C79 47 80 49 81 52L89 86C90 91 88 94 83 94H25C20 94 18 91 19 86L27 52C28 49 29 47 33 47Z", *[coil(x, 50, 13, 9, 5) for x in (38, 57)], bell(35.5, 77, 14.5), bell(72.5, 77, 14.5), rod(54, 60, 55.5, 77, 2.4), P("steel", "#C6D0D8", C(56, 78, 3.6), r=3))],
    messages=[st("M44 4H92C99 4 104 9 104 16V48C104 55 99 60 92 60H44C37 60 32 55 32 48V16C32 9 37 4 44 4Z", r=5), en(BLUE, "M17 32H81C89 32 94 37 94 45V76C94 84 89 89 81 89H44L22 105V89H17C9 89 4 84 4 76V45C4 37 9 32 17 32Z", r=6), *inside(pill(7.500, 44, 83, 33), train(25.5, 60.5, 2.35, (10, 0), (0, 10, 90, S_), (1, 10, 90)))],
    # the flap is the opening; a rack carries the letters along
    mail=[en(CREAM, R(4, 18, 100, 74, 7), r=5), I("#A58A5A", 2, "M7 90L42 58M101 90L66 58", rough=0), *inside("M12 23H96C99 23 100 25 98 27L59 62C56 65 52 65 49 62L10 27C8 25 9 23 12 23Z", rack(54, 32, 180, 2.3, 50, 50, 5.5), on_rack(54, 32, 180, 11, 2.3, arms=4), on_rack(54 - 3 * RK * 2.3, 32, 180, 5, 2.3, color=COPPER), on_rack(54 + 3 * RK * 2.3, 32, 180, 5, 2.3, color=COPPER), wide=3), en(RED, C(54, 69, 10), r=5), I("#7A1C22", 1.6, "M54 64V74M49.700 66.500L58.300 71.500M58.300 66.500L49.700 71.500", rough=0)],
    # the shutter, and the red glass behind it
    camera=[st("M36 22L41 11C42 9 44 8 46 8H62C64 8 66 9 67 11L72 22Z", r=3), en(TEAL, "M16 20H92C99 20 104 25 104 32V84C104 91 99 96 92 96H16C9 96 4 91 4 84V32C4 25 9 20 16 20Z", r=6), br(R(4, 33, 100, 5), r=1.5), st(C(54, 60, 34), r=5), *inside(C(54, 60, 27.5), P("glass", "#7E1626", C(54, 60, 14), r=10, up=.5), iris(54, 60, 27, 9.5), rim=BRASS_, wide=3), P("glass", RUBY, C(91, 28.5, 3.6), r=3), br(R(12, 13, 14, 8, 2), r=2)],
    # a belt lets the sun rise
    photos=[br(R(4, 8, 100, 92, 6), cut=R(17, 21, 74, 66), r=5), *inside(R(17, 21, 74, 66, 2), belt(32, 74, 7, 71, 40, 13), br(tooth(71, 40, 12, 2.4, 0), r=1, color="#F0B93C"), pin(71, 40, 3), en(GREEN, "M10 94V76L38 52L70 94Z", r=3), en(NAVY, "M42 94L72 62L98 88V94Z", r=3), floor="#8FB4CC", rim="#F0CE7E", wide=2.4), *[q for x, y in ((10.5, 14.5), (97.5, 14.5), (10.5, 93.5), (97.5, 93.5)) for q in screw(x, y, 2.7, x)]],
    # a screw that turns a wheel
    maps=[br("M54 82C80 82 98 86 98 93S80 105 54 105S10 101 10 93S28 82 54 82Z", r=4), en(NAVY, "M54 87C66 87 74 89 74 93S66 99 54 99S34 97 34 93S42 87 54 87Z", r=2), en(RED, "M54 3C34 3 20 17 20 35C20 56 42 70 54 96C66 70 88 56 88 35C88 17 74 3 54 3Z", r=8), *inside(C(54, 36, 25.5), cog_(46.5, 36, 16, 2.15, 90 + 360 / 32, arms=5), worm(46.5 + 17.2 + 4.2, 36 - 2.5 * RK * 2.15, 36 + 2.5 * RK * 2.15, 5.4, 2.15), wide=3)],
    calendar=[en(CREAM, R(5, 14, 98, 90, 8), r=5), en(NAVY, "M13 14H95C100 14 103 17 103 22V37H5V22C5 17 8 14 13 14Z", r=4), st(R(25, 4, 8, 22, 4), R(75, 4, 8, 22, 4), r=3), *inside(R(15, 45, 78, 50, 4), rod(10, 70, 98, 70, 4), cog_(23, 70, 14, 2.6, 0, arms=5), cog_(85, 70, 14, 2.6, 12, arms=5, color=STEEL), number(31, 42, 22, 56, "1", .95), number(55, 42, 22, 56, "7", .95)), screw(11, 99, 2), screw(97, 99, 2)],
    # the wheel that ticks, its anchor, and the balance
    clock=[br(R(46, 2, 16, 10, 3), r=3), br(C(54, 58, 47), r=5), en(WHITE, C(54, 58, 40), r=2, gloss=.3), *[I("#1C2434", 3.6 if i % 3 == 0 else 2, "M%.2f %.2fL%.2f %.2f" % (*at(54, 58, 37, 30 * i), *at(54, 58, 31.5, 30 * i)), rough=0) for i in range(12)], *inside(C(54, 58, 28), balance(47, 68, 14.5, 20), ratchet(64, 47, 10.5, 15, 4, STEEL)), st("M51 61L36 37L40 35L57 57Z", r=1.4, color=SCREW), st("M52 55L83 43L84 46L56 61Z", r=1.4, color=SCREW), br(C(54, 58, 4.4), r=2)],
    # the beam is a music box: a roller with pins, and the comb it plucks
    music=[en(RED, "M22 70C34 67 43 74 42 85C41 96 32 104 21 104C10 104 3 98 4 88C5 78 12 72 22 70Z", r=6), en(RED, "M78 66C90 63 99 70 98 81C97 92 88 100 77 100C66 100 59 94 60 84C61 74 68 68 78 66Z", r=6), br(R(32, 30, 10, 57, 2), R(88, 30, 10, 53, 2), r=3), br("M36 4H94C99 4 102 7 102 12V40C102 45 99 48 94 48H32C28 48 26 45 26 41V14C26 8 30 4 36 4Z", r=4), *inside(R(32, 10, 64, 32, 4), drum(37, 12, 54, 13.5), comb(36, 25, 56, 17, 12), rim=STEEL, wide=2.2)],
    # a shaft with three cams lets the drops go one by one
    weather=[br(tooth(74, 32, 16, 3.6, 0), r=2), br(C(74, 32, 19), r=5, color="#F0B93C"), en("#5F92C4", CLOUD_, r=9), *inside(pill(18, 55, 72, 27), *[rod(x, y, x, 86, 3.2) for x, y in ((31, 71), (54, 76), (77, 68))], rod(14, 66, 94, 66, 4), *[[br(turnd("M0 -7C5 -7 7 -3 7 1C7 6 4 11 0 11S-7 6 -7 1C-7 -3 -5 -7 0 -7Z", a, x, 65), r=1.5), pin(x, 65, 2)] for x, a in ((31, 40), (54, 0), (77, 120))], rim=STEEL, wide=2.4), *[st(f"M{x} 90C{x + 4} 96 {x + 4.6} 99 {x + 4} 101.500C{x + 2.6} 105.500 {x - 2.6} 105.500 {x - 4} 101.500C{x - 4.600} 99 {x - 4} 96 {x} 90Z", r=2, color="#7FA9D6") for x in (31, 54, 77)]],
    settings=[br(tooth(54, 54, 12, 7.1, 0), r=4), *inside(C(54, 54, 28.5), train(46, 62, 2.25, (15, 0, A(5, color=STEEL)), (0, 11, 40), (1, 8, 291, dict(color=COPPER)), (0, 8, 128)), rim=STEEL, wide=3.4), *[q for i in range(6) for q in screw(*at(54, 54, 37, 60 * i + 30), 2.2, 50 * i)]],
    # the goods come by on a belt
    store=[en(CREAM, R(11, 38, 86, 66, 3), r=4), en(GREEN, R(71, 57, 20, 47, 2), r=3), br(C(75.5, 82, 2), r=1.4), *inside(R(16, 56, 49, 39, 3), belt(25, 83, 6, 56, 83, 6, 2.6), en(RED, R(20, 63, 11, 13, 1.5), r=1.6), br(R(34, 67, 13, 9, 1.5), r=1.6), en(BLUE, C(56, 70, 5.8), r=4), wide=2.6), *[en((RED, CREAM)[i % 2], f"M{16 + 15.2 * i:.1f} 5H{31.2 + 15.2 * i:.1f}L{24 + 20 * i:.1f} 38C{24 + 20 * i:.1f} 52 {4 + 20 * i:.1f} 52 {4 + 20 * i:.1f} 38Z", r=3.4) for i in range(5)], br(R(14, 3, 80, 6, 2), r=2)],
    health=[en(RED, heart, r=11), *inside(C(54, 48, 28), mainspring(54, 48, 25), wide=3.2), *screw(21, 26, 2.8, 70), *screw(87, 26, 2.8, 20)],
    # a mill for pepper: the screw inside carries the corns down
    food=[br(L("M54 13C66 5 80 5 92 11", "a", 5), r=2), en(RED, C(95, 13, 7), r=5), br("M30 34C30 20 40 12 54 12S78 20 78 34Z", r=5), br(R(26, 33, 56, 7, 3), r=2), en(GREEN, "M30 40H78C76 48 78 54 84 62C90 72 90 86 88 96H20C18 86 18 72 24 62C30 54 32 48 30 40Z", r=7), br(R(15, 94, 78, 10, 3), r=3), *inside("M42 46H66V56L76 72V90H32V72L42 56Z", rod(54, 42, 54, 94, 4), *[br(f"M{54 - w} {y + 5}C{54 - w * .4} {y + 1} {54 + w * .4} {y - 1} {54 + w} {y - 5}L{54 + w} {y - 1}C{54 + w * .4} {y + 4} {54 - w * .4} {y + 6} {54 - w} {y + 9}Z", r=1.4) for y, w in ((50, 8), (60, 10), (70, 15), (81, 18))], *[P("stone", "#4A3A30", C(x, y, 2.5), r=2) for x, y in ((39, 76), (69, 77), (46, 66), (63, 65), (47, 88), (60, 89), (70, 88), (37, 87))], wide=3)],
    # weights on chains, and a pendulum
    home=[st(R(76, 9, 13, 32, 2), r=2), en(CREAM, "M16 48L54 16L92 48V97C92 101 90 104 86 104H22C18 104 16 101 16 97Z", r=4), en(BLUE, "M54 4L107 49L99 58L54 20L9 58L1 49Z", r=4), *inside("M29 62A25 25 0 0 1 79 62V96H29Z", rod(54, 52, 60, 80, 2.2), br(C(61, 83, 7.5), r=5), cog_(54, 52, 13, 2.2, 0, arms=5), chain(39.700, 52, 70), chain(68.500, 52, 62), weight(39.7, 71), weight(71.5 - 3, 62, 8, 14), wide=3), br(R(24, 95, 60, 6, 2), r=2)],
    # wound up, it wags its tail
    pets=[br(L("M88 74H97", "a", 4.4), r=1.6), br("M97 74C91 66 92 57 98 57S107 66 100 74C107 82 104 91 98 91S91 82 97 74Z", cut=[C(98.5, 65, 2.6), C(98.5, 83, 2.6)], r=2), en("#E08A34", SIT, r=8), I("#8A4310", 3, "M54 19V27M46 20L47 26M62 20L61 26", rough=0), en(CREAM, C(43, 33, 5), C(65, 33, 5), r=2), I("#1C1A1E", 1, C(44, 33, 2.9), C(64, 33, 2.9), rough=0), I("#8E2430", 1, F("M50.500 40H57.500L54 44Z"), rough=0), I("#5A2A12", 1.8, "M54 44C53 48 48 48 46 46M54 44C55 48 60 48 62 46", rough=0), br(R(36, 51, 36, 5, 2), r=2), *inside("M40 60H70C78 66 82 76 81 92C81 96 79 98 76 98H50L45 91L36 90L33 82L27 80C28 72 33 65 40 60Z", rod(60, 76, 94, 74, 3.4), mainspring(64, 77, 13), train(41, 84, 1.9, (11, 6, A(4, color=STEEL)),), rod(41, 84, 52, 98, 2.4, COPPER), rim=CUT, wide=2.6)])
COGS.update(
    # the cross that moves the film on, one picture at a time
    video=[*wheel_h(30, 27, 22, 5), *wheel_h(71, 30, 18, 5, 20), en(NAVY, R(5, 48, 74, 54, 7), r=5), br("M80 68L104 55V95L80 82Z", r=4), *inside(R(12, 55, 60, 40, 5), br("M42 58L46 66L55 61L53 70L62 75L53 80L55 89L46 84L42 92L38 84L29 89L31 80L22 75L31 70L29 61L38 66Z", r=1.6), pin(42, 75, 3), st(C(62, 87, 8), r=2), P("brass", RUBY, C(58.500, 82, 2), r=1), pin(62, 87, 1.6))],
    # a globe cut open: a ring with teeth inside, and the wheels that run in it
    browser=[en("#3F7FB5", C(54, 54, 50), r=16), I(GREEN, 1, F("M14 34C24 14 44 8 56 9C60 16 46 20 44 28C46 36 32 38 28 46C22 52 14 46 10 42Z"), F("M72 14C86 18 96 30 99 42C92 46 88 38 80 36C72 32 68 20 72 14Z"), F("M18 62C28 58 36 66 34 74C32 84 28 88 26 90C16 82 12 70 18 62Z"), solid=.95, rough=.6), *inside(C(62, 62, 29), ring_gear(62, 62, 27, 1.75, (0, 120, 240), 9, 9), rim=CUT, wide=3)],
    files=[en("#B9832C", "M8 14H38C42 14 44 16 46 20L50 27H96C100 27 103 30 103 34V60H5V18C5 15 6 14 8 14Z", r=4), sheet_(R(15, 20, 70, 40, 3), R(22, 26, 70, 40, 3)), en("#E0A63E", "M5 42H103V93C103 98 100 101 95 101H13C8 101 5 98 5 93Z", r=6), *inside(pill(14, 57, 80, 30), rack(54, 79, 0, 2.2, 44, 44, 5), on_rack(54, 79, 0, 9, 2.2, arms=4), on_rack(54 - 3 * RK * 2.2, 79, 0, 7, 2.2, color=STEEL), on_rack(54 + 3 * RK * 2.2, 79, 0, 7, 2.2, color=STEEL))],
    # the pencil has a spring in it
    notes=[sheet_(R(8, 5, 74, 98, 6)), I(NAVY, 3.4, "M20 22H70M20 37H60M20 52H48M20 67H36", rough=0), *put([en(RED, "M42 14H66V76L56 98H52L42 76Z", r=5), br(R(41, 8, 26, 9, 2), R(42, 72, 24, 5, 1), r=2), st(R(48, 0, 12, 9, 3), r=2)], 68, 58, 1, 38), *inside(turnd(pill(47.500, 21, 13, 47), 38, 68, 58, 54, 54), helix(*[v for u in ((54, 24), (54, 50)) for v in (68 + (u[1] - 54) * -math.sin(math.radians(38)), 58 + (u[1] - 54) * math.cos(math.radians(38)))], 4.6, 6, 2), rod(68 + 4 * math.sin(math.radians(38)), 58 - 4 * math.cos(math.radians(38)), 68 - 18 * math.sin(math.radians(38)), 58 + 18 * math.cos(math.radians(38)), 5, BRASS_), wide=2.2)],
    calculator=[en(GREEN, R(12, 3, 84, 102, 11), r=7), *inside(R(20, 12, 68, 28, 4), cog_(22, 26, 12, 2.3, 0), *[number(29 + 17.5 * i, 9, 15.5, 34, d, 1.05) for i, d in enumerate("365")], rim=STEEL), *[br(C(29.5 + 16.3 * i, 53 + 14.5 * j, 5.6), r=3, color="#EAD9AE") if i < 3 else en(RED, C(29.5 + 16.3 * i, 53 + 14.5 * j, 5.6), r=3) for i in range(4) for j in range(4) if j < 4]],
    games=[en(NAVY, "M30 24H78C96 24 104 42 106 72C107 90 95 97 86 88L73 74H35L22 88C13 97 1 90 2 72C4 42 12 24 30 24Z", r=9), br("M27 38H35V46H43V54H35V62H27V54H19V46H27Z", r=2), *[P("glass", c, C(x, y, 4.6), r=3) for x, y, c in ((79, 39, "#E0A63E"), (89, 50, RUBY), (79, 61, "#3FA57A"), (69, 50, "#5C83E0"))], *inside(R(47, 30, 14, 40, 7), helix(54, 33, 54, 52, 4.4, 5, 1.8), br(C(54, 57, 5), r=3), rod(54, 60, 54, 72, 3), wide=2.4)],
    # the person is the opening
    contacts=[en(TEAL, R(13, 4, 88, 100, 8), r=6), *[br(R(5, y, 18, 6, 3), r=2) for y in (17, 39, 61, 83)], *inside(ring(60, 34, 15, False) + "M32 86C32 66 42 55 60 55S88 66 88 86C88 90 86 92 82 92H38C34 92 32 90 32 86Z", train(47, 80, 2.0, (13, 0, A(4)), (0, 12, 76, S_), (1, 9, 330, dict(color=COPPER))), balance(60, 34, 11, 20), wide=2.8)],
    # a spring pushes the coins forward
    wallet=[en(GREEN, "M22 28L82 8L90 32H22Z", r=3), en("#8A4A32", R(4, 26, 98, 76, 9), r=6), *inside(pill(12, 45, 62, 34), helix(14, 62, 36, 62, 9, 5, 2.4), *[br(R(x, 48, 7, 28, 2.5), r=2.6, color=c) for x, c in ((38, "#D9A441"), (45.5, "#E8BC58"), (53, "#D9A441"), (60.5, "#E8BC58"))]), en("#6E3626", "M74 50H105V78H74C66 78 62 72 62 64S66 50 74 50Z", r=4), br(C(77, 64, 5.4), r=3)],
    # behind the columns the great wheel turns
    bank=[*inside(R(12, 42, 84, 46), train(42, 68, 2.5, (18, 0, A(6)), (0, 11, 70, S_)), rim=None), en(CREAM, "M54 4L104 34V42H4V34Z", r=4), br(C(54, 27, 7.5), r=3), *[en(CREAM, R(x, 42, 11, 45, 1), r=4) for x in (9, 36, 61, 88)], en(CREAM, R(6, 86, 96, 8, 1), r=2.4), br(R(2, 94, 104, 10, 2), r=2.4)],
    shopping=[st(L("M4 13H17L32 78H92", "a", 6), r=2.6), en(RED, "M20 24H104L94 68H30Z", r=5), *inside("M33 32H92L86 60H40Z", rack(62, 53, 0, 2.1, 30, 30, 5), on_rack(62, 53, 0, 9, 2.1, arms=4), wide=2.4), *wheel_h(41, 93, 10, 5), *wheel_h(83, 93, 10, 5, 30)],
    flights=[*put([en(CREAM, "M54 40L104 58V69L54 62L4 69V58Z", "M54 82L74 94V101L54 97L34 101V94Z", r=4), en(RED, "M54 8C62 14 64 26 64 40L60 92L54 104L48 92L44 40C44 26 46 14 54 8Z", r=7), br("M22 7C36 3 46 6 54 9C62 6 72 3 86 7C76 13 62 13 54 11C46 13 32 13 22 7Z", r=2), br(C(54, 9, 4), r=3)], 52, 56, .98, 42), *inside(turnd(pill(48, 24, 12, 44), 42, 52, 56, 54, 54, .98), rod(*at(52, 56, 30, 42), *at(52, 56, 14, 222), 2.6), *[v for i, q in enumerate((22, 9, -4)) for v in wheel_h(*at(52, 56, q, 42), 5.4, 4, 20 * i)], wide=2.2)],
    # one wheel draws both bolts
    travel=[br(L("M37 24V13C37 8 40 6 44 6H64C68 6 71 8 71 13V24", "a", 6), r=2.6), en("#A9552E", R(4, 22, 100, 82, 10), r=6), br(R(17, 22, 8, 82), R(83, 22, 8, 82), r=2), *inside(pill(28, 46, 52, 34), rod(24, 56, 50, 56, 5), rod(58, 70, 84, 70, 5), st(C(54, 63, 12.5), r=2), I("#46525E", .8, ring(54, 63, 9.5), rough=0), rod(50, 56, 54, 63, 3, BRASS_), rod(58, 70, 54, 63, 3, BRASS_), pin(50, 56, 1.8), pin(58, 70, 1.8), pin(54, 63, 2.6))],
    # the hood is cut away: three pistons on one shaft
    car=[en(BLUE, "M36 44L44 24C46 19 49 17 54 17H72C77 17 80 19 82 23L93 45C101 47 105 52 105 60V82H3V62C3 52 10 46 36 44Z", r=7), P("glass", "#BFD8E6", "M43 43L50 27H62V43Z", "M67 43V27H73L83 43Z", r=2, up=.4), *inside("M10 58C12 53 18 51 24 50H45V74H9Z", *[piston(x, 52, 63, 7.5, h) for x, h in ((17, 53.5), (28, 57), (39, 54))], rod(8, 71, 48, 71, 3.4), rim=CUT, wide=2.4), P("glass", "#FFD66B", C(5.6, 67, 3), r=2), P("glass", RUBY, R(101, 56, 4, 9, 1.5), r=1.5), br(R(3, 77, 102, 6, 2), r=2), *[q for x in (27, 81) for q in (en("#2A2C34", C(x, 87, 16), r=5), *wheel_h(x, 87, 9.5, 5))]],
    # steam pushes the piston, the rod turns the wheels
    train=[en(GREEN, "M20 42H68V78H20C11 78 6 70 6 60S11 42 20 42Z", r=9), br("M20 14H40L36 26V44H24V26Z", r=3), br(C(52, 40, 7), r=4), en(RED, R(64, 18, 36, 62, 3), r=4), br(R(59, 11, 46, 9, 3), r=3), P("glass", "#FFE2A0", R(73, 28, 19, 19, 2), r=2, up=.4), *inside(pill(14, 50, 46, 20), P("steel", "#8D99A4", R(17, 52, 25, 16, 2), r=2), P("plate", "#2A2622", R(19, 54.500, 21, 11), r=.4, up=.1, drop=0), rod(32, 60, 62, 60, 3), st(R(27, 54, 7, 12, 1), r=2, color="#D2DAE0"), wide=2.4), br(R(4, 78, 98, 6, 2), r=2), *[q for x in (23, 50, 82) for q in wheel_h(x, 91, 13, 5, 10)], rod(23, 95, 82, 95, 3.6), *[q for x in (23, 50, 82) for q in screw(x, 95, 1.9)]],
    # inside, a spring says how heavy it is
    fitness=[st("M36 40C30 14 40 5 54 5S78 14 72 40L62 40C65 22 62 16 54 16S43 22 46 40Z", r=4), en(NAVY, "M54 32C80 32 100 48 100 72C100 92 92 104 80 104H28C16 104 8 92 8 72C8 48 28 32 54 32Z", r=12), *inside(R(33, 44, 42, 51, 8), rod(54, 40, 54, 56, 3.4), br(R(40, 54, 28, 5, 2), r=2), helix(54, 59, 54, 82, 9.5, 6, 2.8), br(R(40, 82, 28, 6, 2), r=2), P("steel", RUBY, "M40 71L34 68V74Z", r=1), wide=3)],
    news=[sheet_(R(18, 6, 86, 90, 4)), sheet_(R(5, 13, 86, 90, 4)), I(NAVY, 8, "M16 26H80", rough=0), *inside(R(13, 37, 42, 38, 3), *[v for x, y, r_ in ((25, 47, 8.7), (43, 47, 8.7), (34, 64, 9.6)) for v in (st(C(x, y, r_), r=r_ * .7), *pin(x, y, 2))], P("paper", "#F6EFDD", L("M10 58C16 58 20 57 24 56C36 52 40 58 44 62S50 74 58 72", "a", 2), r=.6), wide=2.4), I(NAVY, 3.4, "M63 42H80M63 54H80M63 66H80M16 85H80M16 95H66", rough=0)],
    # a cam, and the arm that reads it
    books=[sheet_(R(16, 12, 84, 90, 4)), en("#7E2A34", "M14 5H92C96 5 98 7 98 11V88H18C12 88 8 91 8 96V14C8 8 10 5 14 5Z", r=5), en("#7E2A34", "M8 95C8 89 12 86 18 86H98V92H20C14 92 14 98 20 98H98V104H18C12 104 8 101 8 95Z", r=2.4), br(R(16, 5, 5, 81), r=1.4), *inside(R(31, 17, 56, 56, 6), br("M48 28C60 26 70 36 70 49C70 60 62 66 53 64C44 62 42 56 36 54C30 50 32 32 48 28Z", r=2.4), pin(50, 48, 3.2), rod(83, 22, 72, 52, 3.2), pin(83, 24, 2), st(C(72, 51, 3.4), r=2))],
    recorder=[br(L("M23 42V52C23 72 37 82 54 82S85 72 85 52V42", "a", 5.500), R(51, 80, 6, 18), r=2.4), br(R(30, 95, 48, 9, 4), r=3), st("M34 26C34 12 42 3 54 3S74 12 74 26V32H34Z", r=9), I("#46525E", 1.2, *[f"M34 {y}H74" for y in (12, 19, 26)], *[f"M{x} 4V32" for x in (42, 50, 58, 66)], rough=0), en(RED, "M34 32H74V54C74 66 66 74 54 74S34 66 34 54Z", r=7), *inside(R(40, 38, 28, 24, 5), coil(43, 42, 22, 16, 8), wide=2.4)],
    podcasts=[br(L("M15 62V52C15 24 32 9 54 9S93 24 93 52V62", "a", 8), r=3.6), en(RED, R(4, 52, 27, 44, 11), R(77, 52, 27, 44, 11), r=8), br(L("M41 66V70C41 90 67 90 67 70V66M54 86V98M44 99H64", "a", 3.600), r=1.6), en(NAVY, R(42, 32, 24, 49, 12), r=5), *inside(pill(47, 38, 14, 36), helix(54, 41, 54, 58, 4.6, 5, 1.8), br(C(54, 63, 4.6), r=3), wide=2.2)],
    radio=[st(L("M72 32L95 7", "a", 3.4), r=1.4), P("glass", RUBY, C(96, 6, 4.4), r=3), en("#A9552E", R(4, 28, 100, 74, 9), r=6), br(C(31, 66, 20), r=3), I("#5A3A12", 2.2, *[f"M{31 - h} {y}H{31 + h}" for y, h in ((54, 10), (60, 14), (66, 15), (72, 14), (78, 10))], rough=0), *inside(R(57, 38, 40, 54, 5), belt(77, 76, 12, 77, 49, 5.5, 1.8, "#E0D2B0"), P("steel", RUBY, R(64, 56, 8, 3, 1), r=1), wide=2.6)],
    # a disk with holes in a spiral: the first screens were such a wheel
    tv=[st(L("M54 24L36 5M54 24L74 5", "a", 3.4), r=1.4), br(L("M26 96L21 104M82 96L87 104", "a", 5), r=2), en(TEAL, R(4, 22, 100, 76, 10), r=6), *inside(R(12, 30, 66, 60, 11), st(C(45, 60, 27), r=1.4, cut=[C(*at(45, 60, 9.5 + .95 * i, 24 * i), 2.1) for i in range(15)]), pin(45, 60, 4), wide=3), *[br(C(91, y, 5), r=3) for y in (42, 58)], *screw(91, 78, 3.4)],
    translate=[en(CREAM, "M48 3H95C101 3 105 7 105 13V56C105 62 101 66 95 66V80L80 66H48C42 66 38 62 38 56V13C38 7 42 3 48 3Z", r=5), I(NAVY, 4, "M75 13V21M59 24H92M84 25C81 40 70 50 57 56M67 25C71 40 81 50 94 56", rough=0), en(RED, "M14 32H64C70 32 74 36 74 42V82C74 88 70 92 64 92H34L16 106V92H14C8 92 4 88 4 82V42C4 36 8 32 14 32Z", r=6), *inside(R(10, 40, 58, 44, 5), rod(6, 62, 72, 62, 4), cog_(15, 62, 12, 2.4, 0, color=STEEL), cog_(63, 62, 12, 2.4, 15, color=STEEL), P("enamel", WHITE, R(23, 37, 32, 50, 3), r=14, up=.35, gloss=.2), I(NAVY, 5, "M29 75L39 48L49 75M32.500 66H45.500", rough=0), wide=2.6)],
    school=[en(NAVY, "M22 46H86V80C78 92 30 92 22 80Z", r=5), en(NAVY, "M54 10L107 37L54 64L1 37Z", r=4), br(C(54, 37, 4), r=2), *inside("M30 67C44 74 64 74 78 67V78C68 85 40 85 30 78Z", train(37, 77, 1.5, (8, 0), (0, 8, 90, S_), (1, 8, 90), (2, 6, 90, S_)), wide=2), br(L("M54 37L93 46V70", "a", 3.2), r=1.4), br("M88 70H98L101 95H85Z", r=2.6), I("#7A5316", 1, "M90 76L89 94M93 76V94M96 76L97 94", rough=0)],
    # a wheel in a ring draws the flowers
    drawing=[en(CREAM, "M52 6C84 4 105 24 105 50C105 68 92 72 80 70C68 68 62 76 68 86C73 96 66 103 52 103C24 103 3 82 3 55S24 8 52 6Z", r=6), *[en(c, C(x, y, 6.6), r=4) for x, y, c in ((60, 18, RED), (79, 25, "#E0A63E"), (92, 42, GREEN), (46, 92, BLUE))], *inside(C(39, 52, 28.5), ring_gear(39, 52, 24, 1.85, (215,), 13, arms=4), wide=2.8), br(L("M103 73L82 104", "a", 4.4), r=2)],
    # turn the handle, and it stirs
    recipes=[br(R(33, 18, 42, 7, 3), r=2), br(L("M54 20V8H76", "a", 4), r=2), en(RED, C(80, 8, 5.6), r=4), br(R(2, 47, 14, 10, 4), R(92, 47, 14, 10, 4), r=3), en(BLUE, "M11 38H97V84C97 96 90 103 78 103H30C18 103 11 96 11 84Z", r=9), st("M9 38C9 27 26 23 54 23S99 27 99 38Z", r=5), *inside(R(27, 48, 54, 45, 12), rod(54, 40, 54, 88, 4), st(L("M54 60C36 60 36 86 54 88C72 86 72 60 54 60ZM54 64C46 64 46 84 54 86C62 84 62 64 54 64Z", "a", 2.4), r=1.1, color="#C6D0D8"), br(R(40, 50, 28, 6, 1), r=2), wide=3)],
    coffee=[*[en(CREAM, L(f"M{x} 24C{x - 6} 18 {x + 6} 12 {x} 5", "a", 3.4), r=1.4) for x in (36, 51, 66)], en(TEAL, L("M82 44C104 38 106 74 78 74", "a", 7), r=3), en(TEAL, "M12 31H90V62C90 80 78 91 62 91H40C24 91 12 80 12 62Z", r=9), *inside("M25 42H77V62C77 72 70 80 60 80H42C32 80 25 72 25 62Z", br(L("M20 50H66C74 50 74 58 66 58H38C30 58 30 66 38 66H62C70 66 70 74 60 74H36", "a", 4.4), r=2, color=COPPER), P("glass", RUBY, C(66, 50, 2.6), r=2), wide=2.8), br("M4 94H98C96 101 88 105 78 105H24C14 105 6 101 4 94Z", r=3)],
    tickets=[*put([en(RED, "M3 26H105V43A11 11 0 0 0 105 65V82H3V65A11 11 0 0 0 3 43Z", r=5), I(CREAM, 3.4, "M77 32V38M77 46V52M77 60V66M77 74V78", rough=0), I(CREAM, 4, "M88 44V64", rough=0)], 54, 54, .98, -12), *inside(C(42, 56.500, 22), ratchet(37, 59, 14, 12, 10), wide=2.8)],
    flashlight=[*put([P("glass", "#FFE08A", "M37 34L14 2C38 -5 70 -5 94 2L71 34Z", r=4, up=.4), br("M30 30H78V42L68 56H40L30 42Z", r=5), en(RED, R(39, 53, 30, 54, 7), r=7)], 50, 56, .86, 38), *inside(turnd(pill(46, 58, 16, 42), 38, 50, 56, 54, 54, .86), *put([br(R(47, 60, 14, 22, 2), r=5), st(R(51, 57, 6, 4, 1), r=1), *helix(54, 83, 54, 100, 5.4, 4, 2)], 50, 56, .86, 38), wide=2.2)],
    # rings within rings keep the needle level
    compass=[br(C(54, 54, 50), r=5), en(NAVY, C(54, 54, 43), r=2), *[I(CREAM, 3.2 if a % 90 == 0 else 1.8, line_(*at(54, 54, 40, a), *at(54, 54, 35, a)), rough=0) for a in range(0, 360, 30)], *inside(C(54, 54, 32), br(C(54, 54, 28), cut=C(54, 54, 24.5), r=1.4), rod(54, 22, 54, 30, 3), rod(54, 78, 54, 86, 3), st(C(54, 54, 21.5), cut=C(54, 54, 18.5), r=1.4), rod(30, 54, 36, 54, 3, BRASS_), rod(72, 54, 78, 54, 3, BRASS_), wide=2.4), en(RED, "M%.1f %.1fL49 51L59 57Z" % at(54, 54, 30, 40), r=1.6), st("M%.1f %.1fL49 51L59 57Z" % at(54, 54, 30, 220), r=1.6), br(C(54, 54, 4), r=2)],
    # a long screw moves the eye along the lines
    scanner=[br(L("M6 30V14C6 9 9 6 14 6H30M78 6H94C99 6 102 9 102 14V30M102 78V94C102 99 99 102 94 102H78M30 102H14C9 102 6 99 6 94V78", "a", 6.6), r=2.8), sheet_(R(16, 18, 76, 72, 5)), I(NAVY, 1, *[F(R(x, 25, w, 58)) for x, w in ((23, 5), (31, 2.4), (37, 5), (46, 2.4), (52, 2.4), (58, 5.400), (67, 2.4), (73, 5), (82, 3))], rough=0), *inside(pill(10, 43, 88, 22), st(R(12, 50, 84, 8, 1), r=3), st(L("".join(line_(x, 59, x + 3.4, 49) for x in range(12, 96, 5)), "a", 2.2), r=.8, color="#C6D0D8"), br(R(47, 45, 15, 18, 3), r=2.4), P("glass", RUBY, C(54.5, 54, 4.4), r=3), wide=2.4)],
    # the right key lifts every pin to the same height
    passwords=[st("M28 48V33C28 14 38 5 54 5S80 14 80 33V48H68V34C68 22 63 17 54 17S40 22 40 34V48Z", r=5), br(R(10, 44, 88, 60, 9), r=6), *inside(R(18, 51, 66, 44, 5), *[v for i, h in enumerate((5, 9, 3, 7, 5)) for v in (*helix(27 + 11 * i, 53, 27 + 11 * i, 62 + h * .4, 3, 4, 1.3), st(R(24.4 + 11 * i, 62 + h * .4, 5.2, 9 - h * .4 + 1, 1), r=1.4), P("brass", COPPER, R(24.4 + 11 * i, 72, 5.2, 4 + h, 1), r=1.4))], I(RUBY, .9, "M19 71.600H83", rough=0, solid=.8), st("M10 95V84L22 81L27 78L32.500 85L38 81L43.500 83L49 75L54.500 81L60 79L65.500 83L71 77L78 84V95Z", r=1.4, color="#D2DAE0"), rim=CUT, wide=2.8), screw(91, 73, 2.6)],
    security=[en(BLUE, "M54 3L100 18V50C100 78 81 96 54 106C27 96 8 78 8 50V18Z", r=8), br(L("M54 11L92 23.500V50C92 73 76 88 54 97C32 88 16 73 16 50V23.500Z", "a", 2.4), r=1), *inside(C(54, 51, 27), *[rod(*at(54, 51, 11, a), *at(54, 51, 30, a), 6.500) for a in (45, 135, 225, 315)], br(C(54, 51, 14.5), r=2.4), *[pin(*at(54, 51, 10.5, a), 1.7) for a in (45, 135, 225, 315)], st(C(54, 51, 5), r=2), I("#2A2622", 2, "M54 48.500V54", rough=0), wide=3.2)],
    # one can see it think
    assistant=[st(L("M46 14V5", "a", 3), r=1.2), P("glass", RUBY, C(46, 5, 4), r=3), br(R(2, 62, 11, 22, 4), R(79, 62, 11, 22, 4), r=3), *inside("M14 48C14 26 28 13 46 13S78 26 78 48Z", train(32, 38, 1.75, (11, 0, A(4)), (0, 10, 92, S_), (1, 7, 20, dict(color=COPPER))), wide=2.8), en(TEAL, R(10, 46, 72, 57, 12), r=7), en(NAVY, R(19, 56, 54, 32, 10), r=4), P("glass", "#FFD66B", C(34, 69, 5.6), C(58, 69, 5.6), r=3), I("#FFD66B", 3, "M38 79C42 83 50 83 54 79", rough=0), en(CREAM, "M76 14H100C104 14 106 17 106 20V34C106 38 103 40 100 40H92L82 49V40H78C74 40 71 38 71 34V20C71 17 73 14 76 14Z", r=3), I(NAVY, 1, C(80, 27, 2.6), C(88.500, 27, 2.6), C(97, 27, 2.6), rough=0)],
    search=[en(RED, "M66 76L76 66L102 92C107 97 98 106 92 102Z", r=4), br(C(44, 44, 40), r=4), *inside(C(44, 44, 32.5), train(28, 56, 4.2, (13, 0, A(5)), (0, 9, 52, S_)), rim=STEEL, wide=3), I("#FFFFFF", 4, "M22 36C25 27 31 22 39 19", solid=.55, rough=0)],
    # down it goes, tooth by tooth
    downloads=[en(NAVY, "M3 62H26L34 78H74L82 62H105V94C105 100 102 103 96 103H12C6 103 3 100 3 94Z", r=5), en(GREEN, "M37 3H71V38H91L54 76L17 38H37Z", r=5), *inside("M44 9H64V44H72L54 63L36 44H44Z", rack(49, 32, 90, 2.1, 30, 30, 5), on_rack(49, 32, 90, 9, 2.1, arms=4), wide=2.4)],
    cloud=[en("#5F92C4", "M26 92C12 92 3 82 3 68S13 45 27 45C31 27 42 16 57 16C73 16 84 28 86 45C98 46 106 56 106 68C106 82 97 92 84 92Z", r=9), *inside("M54 30L78 56H65V84H43V56H30Z", chain(49, 36, 90), chain(59, 36, 90), cog_(54, 42, 9, 2.0, 0), en(RED, R(45, 62, 18, 13, 2), r=2), rim=BRASS_, wide=2.8)],
    people=[en(BLUE, "M52 96C52 70 60 56 77 56S104 70 104 96C104 100 102 102 98 102H58C54 102 52 100 52 96Z", r=7), en(CREAM, C(77, 37, 15.5), r=9), en(RED, "M4 97C4 66 14 50 36 50S68 66 68 97C68 101 66 104 62 104H10C6 104 4 101 4 97Z", r=8), en(CREAM, C(36, 27, 19), r=11), *inside("M22 66H50C55 70 58 80 58 91C58 94 57 95 54 95H18C15 95 14 94 14 91C14 80 17 70 22 66Z", train(28, 82, 1.9, (12, 0, A(4)), (0, 9, 80, S_)), wide=2.6)],
    # the worm in the pot lifts the stem
    plants=[br(L("M54 66V30", "a", 4), r=1.6), *[br(f"M54 {y}C{54 + m * 8} {y - 16} {54 + m * 24} {y - 20} {54 + m * 38} {y - 16}C{54 + m * 32} {y - 2} {54 + m * 16} {y + 4} 54 {y}Z", r=4, color=c) for y, m, c in ((60, 1, "#5FA37A"), (60, -1, "#4E8F6A"), (43, 1, "#4E8F6A"), (43, -1, "#5FA37A"))], *[en(RED, C(*at(54, 20, 10, 72 * i), 7.4), r=5) for i in range(5)], br(C(54, 20, 6), r=4), en(CREAM, "M20 62H88V76H84L78 99C77 103 75 105 71 105H37C33 105 31 103 30 99L24 76H20Z", r=6), *inside("M36 72H72L67 97H41Z", cog_(61, 86, 8, 2.1, 90 + 22.5 + 180), worm(61 - 8.4 - 3.9, 86 - 1.5 * RK * 2.1, 86 + 1.5 * RK * 2.1, 5, 2.1), wide=2.6)],
    # five wheels, each smaller than the one before
    sleep=[en("#E0A63E", "M68 4C40 6 18 28 18 56S42 105 71 105C84 105 95 100 102 91C74 92 54 75 54 50C54 31 59 15 68 4Z", r=9), *inside("M46 24C30 34 24 50 27 66C30 82 42 94 60 97C70 98 66 92 60 89C46 82 40 66 42 50C43 42 46 36 50 28C52 22 50 21 46 24Z", train(35, 56, 1.7, (9, 0), (0, 8, 184, S_), (1, 8, 140), (0, 7, 8, S_)), rim=STEEL, wide=2.2), br(star5(84, 28, 15, 6.5), r=3), br(star5(86, 62, 9.500, 4.2), r=2)],
    # as in the lamps of old coaches: a spring lifts the candle as it burns down
    calm=[P("glass", "#F08A2C", "M54 1C64 13 68 20 64 28C61 34 47 34 44 28C40 20 46 11 54 1Z", r=5), P("glass", "#FFF0B8", "M54 14C58 20 59 24 57 27C55 30 52 30 50 27C49 24 50 20 54 14Z", r=2, drop=0), en(CREAM, R(35, 34, 38, 54, 4), r=9), *inside("M42 50H66V82H42Z", en(CREAM, R(45, 46, 18, 12), r=5), br(R(43.500, 57, 21, 4, 1), r=1.6), helix(54, 62, 54, 82, 7.4, 5, 2.4), rim=CUT, wide=2.4), br("M10 86H98C98 97 86 105 70 105H38C22 105 10 97 10 86Z", r=5), br(L("M94 88C108 86 108 100 92 100", "a", 4), r=1.8)],
    sports=[en(CREAM, C(54, 54, 50), r=20), I(NAVY, 1, *[F("M" + "L".join("%.1f %.1f" % (54 + 47 * math.sin(math.radians(a + d)) * q, 54 - 47 * math.cos(math.radians(a + d)) * q) for d, q in ((-19, 1.1), (19, 1.1), (15, .84), (0, .72), (-15, .84))) + "Z") for a in range(0, 360, 72)], rough=0), I("#8A93A0", 2, *[line_(*at(54, 54, 27, a), *at(54, 54, 34, a)) for a in range(0, 360, 72)], *[line_(*at(54, 54, 40, a + d), *at(54, 54, 40, a + 72 - d)) for a in range(0, 360, 72) for d in (17,)], rough=0), *inside("M" + "L".join("%.2f %.2f" % at(54, 54, 29, 72 * i) for i in range(5)) + "Z", balance(54, 54, 18, 25), wide=3.4)],
    # push the button, the lever lifts, the lock lets go
    work=[br(L("M37 28V17C37 11 40 8 46 8H62C68 8 71 11 71 17V28", "a", 6.4), r=2.8), en("#8A4A32", R(4, 26, 100, 78, 9), r=6), I("#5A2C1C", 2, "M4 62H28M80 62H104", rough=0), *inside(R(29, 44, 50, 40, 6), rod(29, 74, 60, 74, 6), br("M38 52L66 60C70 61 72 65 70 69C68 72 64 72 62 69L36 58Z", r=2), pin(66, 65, 2.4), helix(44, 59, 44, 71, 4, 4, 1.7), st(R(54, 68, 6, 9, 1), r=1.4), wide=2.8)],
    # and out it jumps
    gifts=[*helix(54, 29, 54, 62, 14, 5, 4), en(RED, "M54 22C40 28 22 22 26 10C30 0 48 6 54 22ZM54 22C68 28 86 22 82 10C78 0 60 6 54 22Z", r=5), br(C(54, 21, 6), r=4), en(TEAL, "M4 58L3 25C3 20 7 19 10 23L22 57Z", r=3), *inside("M12 50H96V66H12Z", *helix(54, 40, 54, 70, 14, 5, 4), rim=None), en(TEAL, R(9, 60, 90, 45, 5), r=6), br(R(47, 60, 14, 45), r=2), br(R(5, 54, 98, 9, 2), r=2.4)],
    tasks=[en("#8A4A32", R(9, 11, 90, 94, 8), r=5), sheet_(R(17, 22, 74, 75, 3)), br("M36 25V16C36 13 38 11 41 11H46C47 1 61 1 62 11H67C70 11 72 13 72 16V25Z", r=3), I(NAVY, 3.6, "M56 42H82M56 60H82M56 78H82", rough=0), *inside(pill(23, 33, 24, 56), rack(29.5, 60, 90, 2.0, 34, 34, 5), on_rack(29.5, 60, 90, 7, 2.0), on_rack(29.5, 60 - 3 * RK * 2, 90, 5, 2.0, color=COPPER), on_rack(29.5, 60 + 3 * RK * 2, 90, 5, 2.0, color=COPPER), wide=2.4)],
    # the bars of the chart are pistons
    meetings=[br(L("M54 72L31 104M54 72L77 104M54 70V100", "a", 5), r=2), en(NAVY, R(5, 9, 98, 68, 5), r=4), *inside(R(13, 18, 82, 50, 3), *[v for x, h, c in ((26, 48, "#D9A441"), (45, 40, COPPER), (64, 31, "#D9A441"), (83, 23, RUBY)) for v in (P("steel", "#8D99A4", R(x - 8, 46, 2.4, 24), R(x + 5.6, 46, 2.4, 24), r=.8), P("brass" if c != RUBY else "enamel", c, R(x - 5, h, 10, 70 - h, 1), r=3))], wide=2.6), br(R(2, 5, 104, 8, 3), r=2.6)])
COGS["tickets"] = put(flat(COGS["tickets"]), 54, 54, .93)

crisp = lambda im: (im.putalpha(im.getchannel("A").point([min(255, max(0, round((v - 40) * 255 / 175))) for v in range(256)])), im)[1]
draw = lambda job, px, dark: crisp(make(COGS[job], "cogs" + job, px))
STYLE = dict(name="Cogs and Springs", halo=.95, has=tuple(COGS), draw=draw)
