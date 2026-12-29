"""Iced Cookies, second way: dough as thick as a finger, cut out and baked, with a pale top and a brown side; on it icing as a baker lays it. A flooded field has a soft roll at its edge and is level within; what is set into wet icing sinks
and lies level with it; what is piped on dry icing stands up, round, with a drop at each end. Dry icing is matt. Only jam shines."""
from functools import lru_cache
from molded import np, math, Image, trace, disc, egg, box, rot, pt, M, K, XS, YS, SUN, at, blur, lin, path, rough, solid, edt, step, slope

BAKED = dict(light=("#F0C98E", "#D9984F", "#B26D32"), ginger=("#C07F4A", "#A5653A", "#7E4826"), cocoa=("#7A4A33", "#663B28", "#4A281A"))      # top, edge, side


def lit(c, h, z, inner, sheen, wide=5):
    """What light from the upper left makes of a colored, matt height."""
    s = slope(blur(h, .2)) * K; n = np.concatenate([-s, np.ones((M, M, 1))], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True); d = np.clip(-(n @ SUN), 0, 1.6) / -SUN[2]
    hollow = np.clip(1 + (h - blur(h, 2.2 * z)) / z * .20, .5, 1.08) * np.clip(1 + (h - blur(h, .8 * z)) / z * .26, .5, 1.1); d = d * (1 - inner * .5) + blur(d.astype(np.float32), 2 * z) * inner * .5
    q = 2 * n[..., 2:] * n; e = np.array([-.42, -.55, .72]) / math.sqrt(.42 ** 2 + .55 ** 2 + .72 ** 2); shine = np.clip(q[..., 0] * e[0] + q[..., 1] * e[1] + (q[..., 2] - 1) * e[2], 0, 1) ** wide * sheen
    return c * ((.22 + inner * .32 + (.76 - inner * .27) * d) * hollow)[..., None] + shine[..., None] * (.6 + .4 * c)


def thrown(h, m, z, soft_=.5):
    dark = np.zeros((M, M), np.float32); top = h.max()
    for i in range(1, 17): u = top * i / 16; a = u / -SUN[2]; dark = np.maximum(dark, step(.05, .7, at(h, XS - SUN[0] * a, YS - SUN[1] * a) - u))
    return blur(np.maximum(dark, m), soft_ * z)


def rubbed(m, g, z, much, wide):
    """No edge that a hand has cut or piped is quite even."""
    return at(m, XS + rough(g, wide * z) * much * z, YS + rough(g, wide * z) * much * z)


def dough(p, A, z, g):
    """Cut out round its icing, or along a line of its own. Gives picture, mask with the side, height."""
    if p.get("cut"): m = np.maximum.reduce([path(q[0], A, q[1] if len(q) > 1 else 0) for q in p["cut"]])
    else:
        u = np.maximum.reduce([path(q["d"], A, q.get("w", 0)) for q in p["round"]]); r = p["rim"]; m = (edt(edt(u < .5) / K / z < r + 3) / K / z > 3).astype(np.float32)
    for q in p.get("holes", ()): m = m * (1 - path(q, A))
    m = np.clip((blur(rubbed(m, g, z, .16, 4), .9 * z) - .5) * .9 * z * K + .5, 0, 1); on = m > .5; d = blur(edt(on) / K / z, .3); top, edge, side = (lin(c) for c in BAKED[p["bake"]])
    pores = step(1.9, 2.9, rough(g, .42)); h = (3.4 * np.sqrt(np.clip(1 - (1 - np.clip(d / 3.4, 0, 1)) ** 2, 0, 1)) + .10 * rough(g, 1.1) + .055 * rough(g, .3) - .40 * pores)
    for q in p.get("press", ()): h = h - q[2] * blur(path(q[0], A, q[1]), (q[3] if len(q) > 3 else .5) * z)
    h = h * z * (m > .02); t = np.clip(step(4.6, .2, d) + .10 * rough(g, 6) + .07 * rough(g, 1.6), 0, 1)[..., None]; c = (top * (1 - t) + edge * t) * (1 + .05 * rough(g, .5) + .05 * rough(g, 3))[..., None]
    for q in p.get("press", ()): f = blur(path(q[0], A, q[1]), .3 * z)[..., None] * .5; c = c * (1 - f) + edge * f
    if p.get("burnt"): f = (step(6.5, .4, d + .9 * rough(g, 1.6)) * .8)[..., None]; c = c * (1 - f) + side * .55 * f
    pic = lit(np.clip(c, 0, 1), h, z, .35, .03); T = p.get("thick", 4.2) * z; low = np.zeros((M, M), np.float32); how = np.zeros((M, M), np.float32)
    for i in range(1, 15):                                  # the side, seen below and to the right: golden above, brown where it lay on the tray
        f = T * i / 14; dx, dy = round(f * .30 * K), round(f * .95 * K); v = np.zeros_like(m); v[dy:, dx:] = m[:M - dy, :M - dx]; how = np.where((v > .5) & (low < .5), i / 14, how); low = np.maximum(low, v)
    wall = (edge * (1 - how[..., None]) + side * how[..., None]) * (.86 - .34 * how + .05 * rough(g, .5) + .04 * rough(g, 1.6))[..., None]; pic = np.clip(wall, 0, 1) * (1 - m[..., None]) + pic * m[..., None]; full = np.maximum(m, low); far = np.zeros_like(full); k = round(1.6 * z * K); far[k:, k // 2:] = full[:-k, :-(k // 2)]
    return pic, full, blur(np.maximum(full, far), 1.0 * z), m


def icing(p, A, z, g):
    """A flooded field, or a piped line with its drops."""
    w = p.get("w", 0); m = path(p["d"], A, w)
    if w and not p.get("even"):
        for q, closed in trace(p["d"]):
            if not closed: m = np.maximum.reduce([m] + [path(disc(x, y, w * .60), A) for x, y in (q[0], q[-1])])
    r = .5 if w else 1.1; m = np.clip((blur(rubbed(m, g, z, .10 if w else .13, 3), r * z) - .5) * r * z * K * 1.1 + .5, 0, 1); d = blur(edt(m > .5) / K / z, .25); c = np.broadcast_to(lin(p["color"]), (M, M, 3)).copy()
    if p["kind"] == "bead": R = max(d.max(), .3); h = .95 * R * np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1))
    elif w: R = w / 2; h = .92 * R * np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) + .05 * rough(g, 1.4)
    else: h = p.get("h", 2.0) * np.sqrt(np.clip(1 - (1 - np.clip(d / 2.5, 0, 1)) ** 2, 0, 1)) + .16 * np.exp(-((d - 2.2) / .9) ** 2) - .24 * np.exp(-((d - 3.9) / .8) ** 2) * step(4.5, 6, d.max()) + .05 * rough(g, 3)
    for q in p.get("sunk", ()): f = blur(path(q[1], A, q[2] if len(q) > 2 else 0), .28 * z)[..., None]; c = c * (1 - f) + lin(q[0]) * f; h = h - .10 * f[..., 0] * (1 - f[..., 0]) * 4
    h = h * z * (m > .02) + .010 * z * rough(g, .22); pic = lit(np.clip(c * (1 + .018 * rough(g, 5))[..., None], 0, 1), h, z, .50, .30 if p["kind"] == "bead" else .085, 14 if p["kind"] == "bead" else 4)
    return pic, m, thrown(h, m, z), m


def bake(P, seed, size=95):
    """All of one thing, the later parts on top: color, mask, shadow."""
    g = np.random.default_rng(seed); q = []
    for p in P:
        for b in ([(v["d"], v.get("w", 0) + 2 * p["rim"]) for v in p["round"]] if p.get("round") else p.get("cut") or p.get("body") or [(p["d"], p.get("w", 0))]): e = b[1] / 2 if len(b) > 1 else 0; v = np.array([v for t, _ in trace(b[0]) for v in t]); q += [v - e, v + e] + ([v + e + [1.2, 4.0]] if p.get("kind") == "dough" else [])
    q = np.concatenate(q); lo, hi = q.min(0), q.max(0); z = size / max(hi - lo); mid = (lo + hi) / 2; A = np.array([[z * K, 0, (53.4 - mid[0] * z) * K], [0, z * K, (53 - mid[1] * z) * K], [0, 0, 1]]); floor = np.full((M, M, 3), .5, np.float32); whole = np.zeros((M, M), np.float32); a_ = np.zeros((M, M), np.float32)
    for p in P:
        keep = path(p["within"], A) if p.get("within") else 1
        if p.get("of"): pic, m, dark, _ = solid(p, A, z, floor, g); dark = np.maximum(m, blur(dark, 1.8 * z))
        else: pic, m, dark, _ = (dough if p["kind"] == "dough" else icing)(p, A, z, g)
        m, dark = m * keep, dark * keep; floor = floor * (1 - .58 * dark)[..., None]; floor = floor * (1 - m[..., None]) + np.clip(pic, 0, 1.1) * m[..., None]; whole = np.maximum(whole, m); a_ = np.maximum(a_, dark)
    return floor, whole, a_


@lru_cache(4)
def made(job):
    floor, whole, a_ = bake(THINGS[job], sum(map(ord, job)) + 3); room = step(.6, 4, np.minimum.reduce([XS, YS, 108 - XS, 108 - YS])); f = a_ * .34 * room; alpha = whole + f * (1 - whole); out = np.clip(floor * .98, 0, 1) ** (1 / 2.12) * whole[..., None] / np.maximum(alpha, 1e-3)[..., None]
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    return made(job).resize((px, px), Image.LANCZOS)


SNOW, RED, PINK, YOLK, LEAF, AIR, SEA, PLUM, NAVY, TOFFEE, FUDGE, CREAM = "#FFF8EC", "#D83A50", "#F6A0B4", "#F7C948", "#7DB65A", "#A9D8EE", "#5FC2AC", "#A98BD4", "#3A4C7E", "#DE9C4E", "#6A3E2A", "#FBE9C6"
flood = lambda color, d, *sunk, **k: dict(kind="flood", color=color, d=d, sunk=sunk, **k)
pipe = lambda color, d, w=3.4, **k: dict(kind="line", color=color, d=d, w=w, **k)
beads = lambda color, r, *p: [dict(kind="bead", color=color, d="".join(disc(x, y, r) for x, y in p))]


def cookie(rows, rim=4.6, bake="light", cut=None, holes=(), **k):
    """Icing and the dough under it. Without a cut of its own the dough follows the icing."""
    return [dict(kind="dough", bake=bake, holes=holes, **(dict(cut=cut) if cut else dict(round=[r for r in rows if not r.get("of")], rim=rim)), **k), *rows]


_dial = [pt(54, 70, 15.4, a) for a in np.linspace(-42, 246, 10)]
_ring12 = [pt(54, 54, 40.5, -90 + 30 * i) for i in range(12)]
_reel = [pt(46, 46, 24, -90 + 72 * i) for i in range(5)]
_heart_ = lambda x, y, k: "M" + "L".join(f"{x + (a - 54) * k:.2f} {y + (b - 52) * k:.2f}" for a, b in trace("M54 96C40 84 8 64 8 36C8 12 40 8 54 32C68 8 100 12 100 36C100 64 68 84 54 96Z")[0][0]) + "Z"
_bot = lambda d: rot(d, 32, 54, 54)
_star = lambda x, y, r: "M" + "L".join("{:.2f} {:.2f}".format(*pt(x, y, r if i % 2 == 0 else r * .56, 36 * i - 90)) for i in range(10)) + "Z"
_leaf = lambda x, y: rot(f"M{x} {y - 6}C{x + 5.4} {y - 2} {x + 4.4} {y + 3} {x} {y + 6}C{x - 4.4} {y + 3} {x - 5.4} {y - 2} {x} {y - 6}Z", 35, x, y)
_pin, _whisk = lambda d: rot(d, 45, 54, 54), lambda d: rot(d, -45, 54, 54)
_cross = lambda x, y, r: f"M{x - r} {y - r}L{x + r} {y + r}M{x + r} {y - r}L{x - r} {y + r}"
_flake = lambda x, y, r: "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(x, y, *pt(x, y, r, a)) + "M{:.1f} {:.1f}L{:.1f} {:.1f}L{:.1f} {:.1f}".format(*pt(x, y, r * .92, a - 21), *pt(x, y, r * .58, a), *pt(x, y, r * .92, a + 21)) for a in range(-90, 270, 60))
_edge = lambda y, s: 54 + s * (44 - (y - 56) * .20)

THINGS = dict(
    phone=[*cookie([flood(SEA, "M32 42H76L97 86A9 9 0 0 1 89 100H19A9 9 0 0 1 11 86Z"), flood(RED, "M4 28C4 12 28 7 54 7S104 12 104 28C104 38 98 42 90 42C80 42 80 34 75 31C62 27 46 27 33 31C28 34 28 42 18 42C10 42 4 38 4 28Z", h=3.2)]), pipe(SNOW, "M14 24C22 15 38 13 54 13", 2.8), flood(SNOW, disc(54, 70, 22.5)), *beads(NAVY, 3.0, *_dial), flood(YOLK, disc(54, 70, 7.4))],
    messages=[*cookie([flood("#A9D9BC", _bot("M43 14H65V28C65 36 82 40 82 56V96A10 10 0 0 1 72 106H36A10 10 0 0 1 26 96V56C26 40 43 36 43 28Z")), flood(TOFFEE, _bot("M45 -4H63L62 14H46Z"))]), pipe("#7CBF98", _bot("M41 19H67"), 5), flood(CREAM, _bot("M42 56H66V97H42Z"), h=3.4), flood(CREAM, _bot(egg(54, 54, 12, 5.6)), h=2.4), pipe(TOFFEE, _bot("M61 55C58 58 48 58 47 54C47 51 58 50 59 53C59 55 53 56 52 54"), 1.5), pipe(RED, _bot("M43 76H65"), 4.4), *beads(RED, 4.6, pt(54, 54, 22, 122)), pipe(SNOW, _bot("M33 60V88"), 3.4)],
    calendar=[q for i, (x, y) in enumerate(_ring12) for c in [RED if i == 1 else (AIR, PINK, YOLK, "#E8894A")[((i + 1) % 12) // 3]] for q in (*cookie([flood(c, disc(x, y, 9.6))], rim=3.4, thick=3), *([pipe(SNOW, _heart_(x, y, .11), 2.4)] if i == 1 else [
        pipe(SNOW, "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*pt(x, y, 5, a), *pt(x, y, 5, a + 180)) for a in (30, 90, 150)), 1.7), *beads(SNOW, 1.9, *[pt(x, y, 3.6, a) for a in range(-90, 270, 72)]), pipe(SNOW, disc(x, y, 3.8), 2.2), flood(SNOW, _leaf(x, y), ("#E8894A", rot(f"M{x} {y - 4}V{y + 6}", 35, x, y), 1.1), h=1.4)][slice(*(((0, 1), (1, 2), (2, 3), (3, 4))[((i + 1) % 12) // 3]))]))],
    video=[dict(kind="dough", bake="cocoa", cut=[("M44 84H106V108H56C48 108 42 100 44 84Z",)], thick=3, holes=()), *[flood(SNOW, "".join(box(x, y, 5.4, 5, 1.2) for x in (71, 81, 91, 100)), h=1.2) for y in (86.4, 100.4)], dict(kind="dough", bake="light", cut=[(disc(46, 46, 46),)], holes=(), thick=5), dict(of="enamel", color="#B3122E", body=[("".join(disc(x, y, 11.4) for x, y in _reel),)], h=5, slope=9, dip=0, melt=.5, shine=1.3), dict(kind="dough", bake="light", cut=[(disc(46, 46, 46),)], holes=[disc(x, y, 10) for x, y in _reel], thick=3.2), pipe(SNOW, disc(46, 46, 39.6), 3), *[pipe(SNOW, disc(x, y, 12.4), 2.4) for x, y in _reel], flood(NAVY, disc(46, 46, 7)), *beads(SNOW, 2.2, (46, 46))],
    files=[*[q for i, (x, y) in enumerate(((2, 76), (6, 52), (0, 28))) for q in (dict(of="biscuit", color="#E2A85E", body=[(f"M{x + 1} {y + 1}H{x + 99}V{y + 25}H{x + 1}Z",)], h=5, slope=1.6, dip=0, melt=1), *[dict(of="sugar", color=(PINK, CREAM, "#C98A5A")[i], body=[(f"M{x + 3.4} {y + v}H{x + 96.6}", 4)], h=4.6, slope=1.6, dip=0, melt=.4) for v in (8.6, 18)])], dict(of="biscuit", color="#ECB66C", body=[("M18 8H82L100 30H0Z",)], h=5, slope=2, dip=0, melt=1, cuts=[("".join(f"M{18 + 64 * i / 6:.1f} 9L{100 * i / 6:.1f} 29" for i in range(1, 6)) + "M12 15H88M7 22H94", 1.7, 2.2, .5)]),
           pipe(SNOW, "M46 8L42 30V101", 3.6, even=1), pipe(SNOW, "M54 8L52 30V101", 3.6, even=1), pipe(SNOW, "M8 20H93", 3.4, even=1), pipe(SNOW, "M48 19C38 6 26 8 28 15C30 22 40 21 48 19C58 6 72 6 71 14C70 22 58 22 48 19L37 30M48 19L62 31", 3.4), *beads(SNOW, 3.6, (48, 19))],
    settings=[*cookie([flood(FUDGE, _whisk("M54 -14C80 -14 82 24 62 48H46C26 24 28 -14 54 -14Z")), flood(SEA, _whisk("M46 46H62L60 114A6 6 0 0 1 48 114Z")), flood(RED, _pin("M48 -18A6 6 0 0 1 60 -18V126A6 6 0 0 1 48 126Z"), h=3), flood(TOFFEE, _pin(box(40, 8, 28, 92, 7)), ("#C9843A", _pin("M47 14V92M56 20V94M62 13V80"), 1.3), h=4.6)]),
              *[pipe(SNOW, _whisk(d), 2.8, even=1) for d in ("M49 46C30 22 34 -10 54 -10S78 22 59 46", "M52 46C43 22 44 -10 54 -10S65 22 56 46")], pipe(SNOW, _whisk("M45 47H63"), 4.4)],
    games=[*[dict(kind="dough", bake="ginger", cut=[(d, 8)], thick=3, holes=()) for d in ("M4 36H104", "M4 72H104", "M36 4V104", "M72 4V104")], *[q for x, y in ((18, 18), (54, 54), (90, 90)) for q in cookie([pipe(RED, _cross(x, y, 8.4), 6.4, even=1)], rim=3.4, thick=3)], *[q for x, y in ((90, 18), (18, 54), (54, 90)) for q in cookie([pipe(SEA, disc(x, y, 9.6), 6.4)], rim=3.2, thick=3, holes=[disc(x, y, 4)])]],
    shopping=[*cookie([pipe(TOFFEE, "M14 58C14 -14 94 -14 94 58", 8), flood(TOFFEE, "M8 56H100L91 102A5 5 0 0 1 86 106H22A5 5 0 0 1 17 102Z"), flood(PINK, rot(egg(33, 47, 12, 16), -14, 33, 47), *[(RED, disc(x, y, 1.6)) for x, y in ((29, 40), (36, 45), (31, 50), (38, 37))], h=4), flood(AIR, rot(egg(76, 47, 12, 16), 14, 76, 47), *[(NAVY, disc(x, y, 1.5)) for x, y in ((72, 42), (80, 45), (75, 50), (78, 37))], h=4), flood(YOLK, egg(54, 44, 13, 17), (SNOW, "M42 41Q48 37 54 41T66 41", 3), h=5)], holes=["M24 34C28 8 80 8 84 34C76 24 66 24 54 24S32 24 24 34Z"]), *[pipe(FUDGE, "M14 58C14 -14 94 -14 94 58", 2.4)], flood(TOFFEE, "M8 56H100L91 102A5 5 0 0 1 86 106H22A5 5 0 0 1 17 102Z"),
              *[pipe("#F0BE78" if (i + j) % 2 else "#C67F38", f"M{_edge(62 + 10.4 * i, -1) + (j + .16) * (_edge(62 + 10.4 * i, 1) - _edge(62 + 10.4 * i, -1)) / 7:.1f} {62.4 + 10.4 * i + v:.1f}h{(_edge(62 + 10.4 * i, 1) - _edge(62 + 10.4 * i, -1)) / 7 * .68:.1f}", 3.3, even=1) for i in range(4) for j in range(7) for v in (0, 3.6, 7.2) if (i + j) % 2], *[pipe("#C67F38", f"M{_edge(62 + 10.4 * i, -1) + (j + .5) * (_edge(62 + 10.4 * i, 1) - _edge(62 + 10.4 * i, -1)) / 7:.1f} {61.4 + 10.4 * i:.1f}v9.2", 5, even=1) for i in range(4) for j in range(7) if (i + j) % 2 == 0], pipe(TOFFEE, "M7 57H101", 6), pipe("#F0BE78", "".join(f"M{8 + 7 * i} 59.4L{12 + 7 * i} 54.6" for i in range(13)), 2.2)],
    train=[*cookie([flood(SNOW, "M22 26C10 26 6 14 14 9C14 -2 30 -6 36 3C46 -4 58 4 54 13C62 20 52 30 42 26C36 32 26 32 22 26Z", h=3.4), flood(NAVY, "M20 48L16 34H36L32 48Z"), flood(RED, "M12 50A6 6 0 0 1 18 44H66V80H12Z"), flood(SEA, "M62 24H98V80H62Z"), flood(NAVY, "M56 16H104V25H56Z"), flood(FUDGE, "M4 92L14 78H100V88H14Z"), *[flood(FUDGE, disc(x, y, r)) for x, y, r in ((24, 92, 11), (47, 92, 11), (82, 87, 16))]]), pipe(YOLK, "M28 46V78M52 46V78", 3.4), flood(CREAM, box(71, 32, 19, 19, 4)), pipe(YOLK, "M69 64H92", 3), *beads(YOLK, 3.8, (12.5, 62)), *[pipe(SNOW, disc(x, y, r), 2.5) for x, y, r in ((24, 92, 6.6), (47, 92, 6.6), (82, 87, 11))], *beads(YOLK, 2.8, (24, 92), (47, 92)), *beads(YOLK, 3.6, (82, 87)), pipe("#D5DCE4", "M14 17C16 9 27 9 26 16C25 21 18 20 20 16M31 10C36 3 47 7 44 14C42 19 35 17 37 13", 2.4)],
    translate=[*cookie([pipe(SEA, "M62 56H112M87 44V56M102 58C97 78 82 92 62 100M72 58C78 78 92 92 112 100", 8.6, even=1)], rim=4.4, bake="ginger"), *cookie([pipe(RED, "M4 74L28 12L52 74M14 52H42", 10.6, even=1)], rim=4.8), pipe(SNOW, "M7 70L27 18", 2.6), pipe(SNOW, "M66 55H108", 2.4)],
    scanner=[dict(kind="dough", bake="light", cut=[(disc(42, 66, 42),)], holes=(), press=[(disc(42, 66, 32), 2.6, 1.6, .5), (_flake(42, 66, 25), 4.4, 2.2, .6)]), dict(of="wood", color="#B06A34", body=[(rot(box(48, 34, 62, 17, 5), 40, 79, 42),)], h=13, slope=5, dip=0, melt=1.4, cuts=[(rot("M49 46H109", 40, 79, 42), 1.6, 4, .5)]), dict(of="wood", color="#C98548", body=[(rot("M70 36C74 26 72 20 68 14C62 2 70 -10 80 -10S98 2 92 14C88 20 86 26 90 36Z", 40, 79, 42),)], h=17, slope=10, dip=0, melt=1.4, cuts=[(rot("M70 17Q80 21 90 17", 40, 79, 42), 1.6, 4, .5)])],
    cloud=[*[dict(of="paper", color=RED, body=[(d, 2.6)], h=2.4, slope=1.2, dip=0, melt=.3) for d in ("M54 14C44 4 46 -10 54 -10S64 4 54 14", "M24 56V88", "M54 60V100", "M84 56V84")], *cookie([flood(SNOW, "M22 62C2 62 0 38 17 34C16 18 36 12 44 21C52 4 80 6 82 25C102 22 112 42 100 54C96 61 90 62 84 62Z", h=2.6)], rim=5), pipe(AIR, "M20 50C14 44 22 36 28 42C32 47 25 52 23 47M40 36C36 24 54 20 58 31C60 40 48 43 47 35M74 48C70 38 86 34 90 43C92 51 82 54 81 47", 3),
           *[q for x, y, c in ((24, 88, YOLK), (54, 100, PINK), (84, 84, YOLK)) for q in cookie([flood(c, _star(x, y, 10.5))], rim=3.4, thick=3)]])

STYLE = dict(name="Iced Cookies", has=tuple(THINGS), draw=draw, halo=.95)
