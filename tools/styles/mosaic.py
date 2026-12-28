"""Little Stones: small uneven stones set in pale mortar. The rows of stones follow the outline of each part, as in old floors. Large stones, about thirteen across, so that they hold at the size of home."""
from functools import lru_cache
from PIL import Image
from pen import *
from drawing import fill, stroke
from bag import disc, egg, box, rgb
from thread import turned

N, I = 432, np.eye(3)
LIGHT = np.array([-.6, -.8])


def edt(m):
    """How far each point inside m is from the outside, in points."""
    big = 1e4; g = np.where(m, big, 0).astype(np.float32)
    for i in range(1, len(g)): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(len(g) - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    g = g ** 2; out = g.copy(); w = g.shape[1]
    for k in range(1, w):
        if k * k > out.max(): break
        out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k); out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
    return np.sqrt(out)


def soft(a, r):
    """Blur: the mean of 2 r + 1 points, twice, both ways."""
    for _ in range(2):
        for x in (0, 1):
            q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], "edge"), x, dtype=np.float64); n = 2 * r + 1
            a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])) / n
    return a.astype(np.float32)


def cloudy(seed, r, n=N):
    a = soft(np.random.default_rng(seed).normal(0, 1, (n, n)), r); return a / a.std()


step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
slope = lambda a: np.stack(np.gradient(a)[::-1], -1)


def fit(rows, grow, room=100):
    """Masks of the parts, the later ones on top, all made as large as the room allows."""
    p = []
    for r in rows:
        w = r[2] / 2 if len(r) > 2 and r[2] else 0; q = np.array([v for s, _ in trace(r[1]) for v in s]); p += [q - w, q + w]
    p = np.concatenate(p); lo, hi = p.min(0), p.max(0); z = (room - 2 * grow) / max(hi - lo); k = N / 108; m = (lo + hi) / 2
    M = np.array([[z * k, 0, (54 - m[0] * z) * k], [0, z * k, (54 - m[1] * z) * k], [0, 0, 1]])
    return [stroke(trace(r[1]), r[2], M, N) if len(r) > 2 and r[2] else fill(trace(r[1]), M, N) for r in rows], M, z


def row(ys, xs, w, long, g):
    """The middles of one row of stones, at even distances, then a little out of place."""
    k = N / 108; p = np.c_[xs, ys].astype(np.float32) / k; n = max(1, round(len(p) / k / k / (w * long))); q = p[g.permutation(len(p))[:max(900, n * 60)]]
    c = [q[0]]; far = np.hypot(*(q - c[0]).T)
    for _ in range(n - 1): c.append(q[far.argmax()]); far = np.minimum(far, np.hypot(*(q - c[-1]).T))
    c = np.array(c)
    for _ in range(14):
        near = ((q[:, None] - c[None]) ** 2).sum(-1).argmin(1); c = np.array([q[near == i].mean(0) if (near == i).any() else c[i] for i in range(n)])
    return c + (g.normal(0, long * .055, c.shape) if n > 1 else 0)


def nearest(ys, xs, c):
    p = np.c_[xs, ys].astype(np.float32) * 108 / N; return np.concatenate([((p[i:i + 9000, None] - c[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(p), 9000)])


def inner(label):
    """How far each point is from the edge of its own stone."""
    same = label >= 0; q = np.pad(label, 1, constant_values=-1)
    for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): same &= np.roll(q, d, (0, 1))[1:-1, 1:-1] == label
    return edt(same) * 108 / N


def widest(label, e, n):
    out = np.zeros(n); on = label >= 0; np.maximum.at(out, label[on], e[on]); return out


def stones(m, big, long, g):
    """Set one part with stones: a row along its outline, and within it stones on further rows, each reaching as far as it is the nearest, so that all are plain shapes.
    Gives the number of the stone at each point, how far it is to the edge of its stone, and the middles."""
    k = N / 108; d = edt(m) / k; top = d.max(); rows = max(0, round(top / big - .5)); w = top / (rows + .5) if top < 2.6 * big else big; least = min(w * .30, 2.5)
    d = d * (1 + .04 * cloudy(int(g.integers(1e6)), 26)); band = np.where(m, np.floor(d / w), -1).astype(int); label = np.full(m.shape, -1)
    ys, xs = np.nonzero(band == 0); mids = row(ys, xs, w, long, g); label[ys, xs] = nearest(ys, xs, mids); more = [row(*np.nonzero(band == b), w, long, g) for b in range(1, band.max() + 1) if (band == b).sum() > .35 * w * long * k * k]; ys, xs = np.nonzero(band > 0)
    if more:
        c = np.concatenate(more)
        for _ in range(4):
            keep = np.ones(len(c), bool)
            for i in range(len(c)):                         # two that are too close become one
                if keep[i]: near = np.hypot(*(c - c[i]).T) < .60 * min(w, long); near[:i + 1] = False; keep &= ~near
            c = c[keep]; label[ys, xs] = nearest(ys, xs, c) + len(mids); wide = widest(label, inner(label), len(mids) + len(c))[len(mids):]
            if (wide >= least).all() or len(c) == 1: break
            c = c[wide >= least] if (wide >= least).any() else c[:1]
        mids = np.concatenate([mids, c])
    elif len(ys): label[ys, xs] = nearest(ys, xs, mids)
    for _ in range(3):                                      # a splinter goes to its neighbors
        bad = widest(label, inner(label), len(mids)) < least; bad &= np.bincount(label[label >= 0], minlength=len(mids)) > 0
        if not bad.any() or bad.sum() == len(np.unique(label[label >= 0])): break
        hole = m & bad[np.maximum(label, 0)]; label[hole] = -1
        for _ in range(60):
            if not hole.any(): break
            q = np.pad(label, 1, constant_values=-1)
            for t in ((0, 1), (1, 0), (0, -1), (-1, 0)): v = np.roll(q, t, (0, 1))[1:-1, 1:-1]; hit = hole & (label < 0) & (v >= 0); label[hit] = v[hit]
            hole &= label < 0
    e = inner(label); r = 1.15 if top > 3.5 else .8; core = e > r + .45; reach = edt(~core) / k; e = np.where(core, e, np.maximum(r + .45 - reach, 0) * (label >= 0))         # round corners, and no thin tips
    size = np.bincount(label[label >= 0], minlength=len(mids)) / k / k; wide = widest(label, e, len(mids)); there = size > 0
    if there.sum() > 5:                                     # what is still a thin strip or a crumb between two parts is left to the mortar
        usual = np.median(wide[there]); drop = there & ((size < .25 * np.median(size[there])) | (wide < .52 * usual) | (wide < .72 * usual) & (size > 9 * np.maximum(wide, .1) ** 2)); gone = (label >= 0) & drop[np.maximum(label, 0)]; label[gone] = -1; e = np.where(gone, 0, e)
    return label, soft(e, 1), mids


def shades(c):
    """A stone of one color comes from many rocks: deep, plain, pale, and one that leans to another color."""
    a = rgb(c); return np.array([a * (.60, .60, .70), a * (.80, .80, .86), a, a + (1 - a) * .24, a + (1 - a) * .42])


GROUT, SHADE = rgb("#E9DDC6"), rgb("#8E7C66")


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); masks, _, z = fit(rows, 1.7); k = N / 108
    whole = np.zeros((N, N), np.float32)
    for i, m in enumerate(masks):
        if len(rows[i]) > 3 and rows[i][3].get("inside"): masks[i] = m * (whole > .5)                   # never beyond what lies below
        if len(rows[i]) > 3 and rows[i][3].get("ring"): masks[i] = np.where(edt(m > .5) / k < rows[i][3]["ring"] * z, m, 0)
        whole = np.maximum(whole, masks[i])
    out = edt(whole < .5) / k; alpha = 1 - step(1.35, 1.75, out + .10 * cloudy(3, 5))
    ys, xs = np.mgrid[0:N, 0:N] / k; grit = cloudy(5, 1); a = GROUT * (1 + .035 * grit + .03 * cloudy(6, 6))[..., None]; height = np.zeros((N, N), np.float32); color = np.zeros((N, N, 3), np.float32)
    left = np.ones((N, N), bool)
    for r, m in reversed(list(zip(rows, masks))):
        here = (m > .5) & left; left &= ~(m > .5)
        if here.sum() < 80 or len(r) > 3 and r[3].get("bare"): continue       # bare: only mortar
        o = r[3] if len(r) > 3 else {}; label, edge, mids = stones(here, o.get("big", 8.2), o.get("long", 9.0), g); n = len(mids)
        if not n: continue
        s = shades(r[0]); lo, hi = mids.min(0), mids.max(0); t = ((mids - lo) / np.maximum(hi - lo, 1)) @ (.4, .6)                      # the light lies on the upper left stones
        pick = np.clip(3.1 - 2.3 * t + g.normal(0, .62, n), 0, 4) if n > 3 else np.full(n, 2.3); f = np.floor(pick).astype(int); c = s[f] + (s[np.minimum(f + 1, 4)] - s[f]) * (pick - f)[:, None]
        c = c * (1 + g.normal(0, .016, (n, 3))); on = label >= 0; color[on] = c[label[on]]; height = np.where(on, np.maximum(height, edge), height)
    cover = step(.45, .95, height); lift = step(.4, 2.3, height); q = slope(lift) @ LIGHT * -k
    low = np.zeros((N, N), np.float32); sh = int(.7 * k); low[sh:, sh:] = cover[:-sh, :-sh]; low = soft(low, 2)
    a = a * (1 - .50 * low * (1 - cover))[..., None] + SHADE * (.18 * low * (1 - cover))[..., None]
    rock = np.clip(color * (1 + .055 * grit + .05 * cloudy(9, 4))[..., None], 0, 1); rock = np.clip(rock * (1 - np.clip(-q, 0, 1) * .55)[..., None] + (1 - rock) * (np.clip(q, 0, 1) * .55)[..., None], 0, 1)
    a = a * (1 - cover[..., None]) + rock * cover[..., None]
    return Image.fromarray((np.concatenate([np.clip(a, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


RED, CLAY, OCHRE, SUN, SEA, BLUE, DEEP, GREEN, LEAF, MARBLE, SLATE, ROSE, SKY, VIOLET, TAN = "#C8402F", "#D9713F", "#E0A233", "#F2C44A", "#2E9C98", "#2F6FB8", "#22406F", "#4C8A4A", "#8DB255", "#F6EDDC", "#4A4F5E", "#E28C86", "#7DBBDD", "#7E5FAE", "#B98A55"
star = lambda x, y, r, q: "M" + "L".join(f"{f(x + (r if i % 2 == 0 else q) * math.sin(i * math.pi / 5))} {f(y - (r if i % 2 == 0 else q) * math.cos(i * math.pi / 5))}" for i in range(10)) + "Z"

ONE = dict(big=20, long=60)                                # a tile that is not cut
THINGS = dict(
    phone=[(BLUE, "M30 40H78C88 54 100 74 100 98H8C8 74 20 54 30 40Z"), (RED, "M2 42V34C2 4 106 4 106 34V42H78V32C70 26 38 26 30 32V42Z"), (MARBLE, disc(54, 69, 21.5), 0, dict(big=9, long=8.4)), (OCHRE, disc(54, 69, 9.5))],
    messages=[(OCHRE, "M56 40H94A10 10 0 0 1 104 50V78A10 10 0 0 1 100 86V105L80 88H56Z"), (SEA, "M14 4H78A10 10 0 0 1 88 14V56A10 10 0 0 1 78 66H42L18 90V66H14A10 10 0 0 1 4 56V14A10 10 0 0 1 14 4Z", 0, dict(big=8.8, long=9.6)), *[(MARBLE, disc(x, 35, 7.4)) for x in (24, 46, 68)]],
    mail=[(SKY, box(2, 18, 104, 74)), (MARBLE, "M4 18H104L54 62Z"), (RED, disc(54, 60, 11))],
    camera=[(OCHRE, "M32 24L38 8H70L76 24Z"), (CLAY, box(2, 22, 104, 74, 8)), (MARBLE, disc(54, 60, 28)), (BLUE, disc(54, 60, 19)), (DEEP, disc(54, 60, 7)), (SUN, disc(91, 36, 6.5))],
    photos=[(OCHRE, box(2, 6, 104, 94)), (SKY, box(14, 18, 80, 70)), (SUN, disc(36, 38, 10)), (GREEN, "M38 88L68 44L94 72V88Z"), (LEAF, "M14 88V70L30 58L58 88Z")],
    maps=[(LEAF, "M2 62L36 50V96L2 108Z"), (MARBLE, "M36 50L72 62V108L36 96Z"), (SKY, "M72 62L106 50V96L72 108Z"), (RED, "M54 88C44 68 26 54 26 32A28 28 0 0 1 82 32C82 54 64 68 54 88Z"), (MARBLE, disc(54, 32, 10.5))],
    calendar=[(MARBLE, box(4, 14, 100, 92)), (RED, box(4, 14, 100, 26)), *[(SLATE, box(x - 5, 2, 10, 24, 4)) for x in (30, 78)], *[(BLUE if i != 4 else RED, box(16 + i % 3 * 28, 50 + i // 3 * 27, 20, 19), 0, dict(big=20, long=30)) for i in range(6)]],
    clock=[(BLUE, disc(54, 54, 52)), (MARBLE, disc(54, 54, 41)), (DEEP, "M54 54V26M54 54L74 66", 8.5), *[(OCHRE, disc(54 + 33 * a, 54 + 33 * b, 5)) for a, b in ((0, 1), (-1, 0))], (RED, disc(54, 54, 6.5))],
    music=[(SEA, "M34 14L100 2V76H88V32L46 40V88H34Z"), (RED, egg(27, 88, 20, 16)), (RED, egg(81, 76, 20, 16))],
    weather=[(SUN, disc(68, 40, 23)), *[(OCHRE, disc(68 + 34 * math.sin(math.radians(t)), 40 - 34 * math.cos(math.radians(t)), 5.6)) for t in range(-60, 151, 42)], (MARBLE, "M22 90A20 20 0 0 1 20 51A26 26 0 0 1 69 45A23 23 0 0 1 80 90Z"), *[(BLUE, disc(x, 101, 6)) for x in (26, 50, 74)]],
    settings=[*[(BLUE, "M" + "L".join(f"{f(54 + u * math.cos(t) - v * math.sin(t))} {f(54 + u * math.sin(t) + v * math.cos(t))}" for u, v in ((36, -11), (52, -8), (52, 8), (36, 11))) + "Z", 0, dict(big=12, long=30)) for t in (i * math.pi / 4 for i in range(8))], (SLATE, disc(54, 54, 39)), (OCHRE, disc(54, 54, 28.5)), (MARBLE, disc(54, 54, 18.5)), (DEEP, disc(54, 54, 9), 0, dict(big=20, long=30))],
    store=[(MARBLE, box(10, 40, 88, 64)), (BLUE, box(20, 60, 24, 44)), (SKY, box(54, 60, 34, 34)), *[(RED if i % 2 == 0 else SUN, d, 0, dict(big=20, long=40)) for i in range(5) for x in (2 + i * 20.8,) for d in (box(x, 6, 20.8, 12), box(x, 18, 20.8, 12), f"M{f(x)} 30H{f(x + 20.8)}V38A10.4 10.4 0 0 1 {f(x)} 38Z")]],
    health=[(RED, "M54 102C36 86 2 66 2 36C2 6 42 0 54 26C66 0 106 6 106 36C106 66 72 86 54 102Z"), (MARBLE, "M4 50H28L42 28L60 76L72 50H104", 9, dict(inside=1))],
    food=[(SUN, "M10 26L98 26L54 106Z"), (CLAY, "M4 33C-4 24 8 5 54 5S112 24 104 33C98 38 88 27 54 27S10 38 4 33Z", 0), (RED, disc(31, 41, 8.5), 0, ONE), (RED, disc(56, 53, 9.5), 0, ONE), (RED, disc(80, 40, 7.5), 0, ONE), (GREEN, disc(55, 78, 6.5), 0, ONE)],
    home=[(SLATE, box(76, 10, 14, 34)), (MARBLE, box(16, 48, 76, 56)), (RED, "M0 56L54 6L108 56H88L54 34L20 56Z"), (CLAY, "M54 32L88 56H20Z"), (BLUE, "M43 104V80A11 11 0 0 1 65 80V104Z"), (SUN, box(24, 68, 12, 14)), (SUN, box(72, 68, 12, 14))],
    pets=[(CLAY, "M10 4L36 20C48 16 60 16 72 20L98 4C102 24 104 40 104 58C104 86 80 104 54 104S4 86 4 58C4 40 6 24 10 4Z"), (ROSE, "M17 17L31 27L15 42Z"), (ROSE, "M91 17L77 27L93 42Z"), (OCHRE, "M43 12H65L54 42Z", 0, dict(inside=1, big=20, long=9)), (MARBLE, egg(54, 80, 23, 16), 0, dict(big=7.4, long=8)), (LEAF, disc(32, 55, 10.5)), (LEAF, disc(76, 55, 10.5)), (DEEP, disc(32, 55, 5.6)), (DEEP, disc(76, 55, 5.6)), (RED, "M44 66H64L54 78Z", 0, dict(big=20, long=30))],
    video=[*[(MARBLE if i % 2 else SLATE, f"M{4 + i * 20} 34H{24 + i * 20}L{30 + i * 20} 12H{10 + i * 20}Z", 0, ONE) for i in range(5)], (BLUE, box(4, 36, 100, 66)), (SUN, "M40 50L74 69L40 88Z", 0, ONE)],
    browser=[(SEA, disc(54, 54, 52)), (MARBLE, "M12 54H96M54 12V96", 8), (MARBLE, egg(54, 54, 25, 44), 8), (OCHRE, disc(54, 54, 52), 0, dict(ring=11))],
    files=[(OCHRE, "M4 20H42L52 32H104V60H4Z"), (MARBLE, box(16, 26, 76, 40)), (SUN, "M2 48H106L100 102H8Z")],
    notes=[(MARBLE, box(6, 4, 78, 100)), (SKY, "M18 24H72M18 44H72M18 64H50", 8), (RED, turned("M43 6H65V80H43Z", 40), 0, dict(big=24, long=12)), (OCHRE, turned("M43 80H65L54 104Z", 40), 0, ONE)],
    calculator=[(SLATE, box(12, 2, 84, 104, 8), 0, dict(bare=1)), (SLATE, box(12, 2, 84, 104, 8), 0, dict(ring=8.6, big=20, long=10.5)), (SKY, box(23, 14, 62, 20), 0, dict(big=24, long=16)), *[(RED if i == 11 else OCHRE if i % 3 == 2 else BLUE, box(23 + i % 3 * 22.5, 38 + i // 3 * 14.8, 17, 12), 0, ONE) for i in range(12)]],
    games=[(VIOLET, "M30 24H78A28 28 0 0 1 106 52V76A17 17 0 0 1 76 86L68 76H40L32 86A17 17 0 0 1 2 76V52A28 28 0 0 1 30 24Z"), (MARBLE, "M22 46H48M35 33V59", 10), (RED, disc(84, 42, 7.5), 0, ONE), (SUN, disc(70, 55, 7.5), 0, ONE)],
    contacts=[*[(SUN, box(2, y, 16, 12, 3), 0, ONE) for y in (18, 48, 78)], (CLAY, box(12, 2, 88, 104, 6)), (MARBLE, disc(58, 40, 15)), (MARBLE, "M30 86A28 25 0 0 1 86 86Z")],
    wallet=[(GREEN, "M18 34L84 8L94 34Z"), (CLAY, box(2, 28, 100, 74, 8)), (TAN, "M106 50H72A15 15 0 0 0 72 80H106Z"), (SUN, disc(76, 65, 7), 0, ONE)],
    bank=[(OCHRE, "M2 42L54 4L106 42Z"), (BLUE, disc(54, 29, 8), 0, ONE), (DEEP, box(12, 43, 84, 43)), *[(SKY, box(x, 45, 15, 38), 0, dict(big=20, long=13)) for x in (12, 35, 58, 81)], (SLATE, box(2, 86, 104, 18), 0, dict(big=24, long=17))],
    shopping=[(SLATE, "M34 44V26A20 20 0 0 1 74 26V44", 9), (ROSE, "M12 34H96L104 104H4Z"), (MARBLE, star(54, 70, 22, 11), 0, ONE)],
    flights=[(RED, turned("M46 40V62L2 80V66Z", 45)), (RED, turned("M62 40V62L106 80V66Z", 45)), (OCHRE, turned("M48 82L28 98V106H80V98L60 82Z", 45)), (SKY, turned("M43 102V20A11 18 0 0 1 65 20V102Z", 45)), (DEEP, turned(disc(54, 22, 6), 45), 0, ONE)],
    travel=[(SLATE, "M36 28V8H72V28", 9), (CLAY, box(2, 26, 104, 74, 8)), (OCHRE, box(18, 26, 14, 74), 0, dict(big=20, long=13)), (OCHRE, box(76, 26, 14, 74), 0, dict(big=20, long=13)), (SKY, disc(54, 63, 12), 0, dict(big=20, long=12))],
    car=[(RED, "M2 56L16 50L32 20H72L90 50L106 58V84H2Z"), (SKY, "M27 49L38 28H50V49Z", 0, ONE), (SKY, "M58 28H68L80 49H58Z", 0, ONE), (SLATE, disc(28, 84, 17)), (SLATE, disc(80, 84, 17)), (MARBLE, disc(28, 84, 7), 0, ONE), (MARBLE, disc(80, 84, 7), 0, ONE), (SUN, disc(98, 65, 6), 0, ONE)],
    train=[(SLATE, "M32 90L22 106M76 90L86 106", 9), (GREEN, "M14 26A24 24 0 0 1 38 2H70A24 24 0 0 1 94 26V92H14Z"), (SKY, box(25, 18.5, 26, 28), 0, dict(big=20, long=13)), (SKY, box(57, 18.5, 26, 28), 0, dict(big=20, long=13)), (SUN, disc(32, 72, 8), 0, ONE), (SUN, disc(76, 72, 8), 0, ONE), (RED, box(44, 62, 20, 20), 0, ONE)],
    fitness=[(SLATE, box(22, 46, 64, 16), 0, dict(big=20, long=13)), *[(RED, box(x, 14, 18, 80), 0, dict(big=20, long=15)) for x in (18, 72)], *[(OCHRE, box(x, 28, 14, 52), 0, dict(big=20, long=17)) for x in (2, 92)]],
    news=[(MARBLE, box(4, 8, 100, 92)), (RED, box(15, 19, 78, 15), 0, dict(big=20, long=17)), (SEA, box(15, 43, 36, 46)), (SLATE, "M62 48H92M62 66H92M62 84H92", 8)],
    books=[(RED, box(4, 12, 26, 92)), (OCHRE, box(4, 28, 26, 12), 0, dict(big=20, long=13)), (SEA, box(32, 4, 28, 100)), (SUN, box(32, 74, 28, 12), 0, dict(big=20, long=14)), (BLUE, "M62 24L84 16L106 96L84 104Z"), (MARBLE, "M67 42L89 34L92 45L70 53Z", 0, dict(big=20, long=12))],
    recorder=[(SLATE, "M18 46V52A36 34 0 0 0 90 52V46M54 88V98", 9), (SLATE, box(30, 95, 48, 11), 0, dict(big=20, long=12)), (RED, "M34 24A20 20 0 0 1 74 24V48A20 20 0 0 1 34 48Z"), (MARBLE, box(34, 32, 40, 10), 0, dict(big=20, long=10))],
    podcasts=[(VIOLET, "M16 62V48A38 38 0 0 1 92 48V62", 14), (RED, box(2, 54, 26, 44, 8)), (RED, box(80, 54, 26, 44, 8)), *[(OCHRE, box(x - 4.5, 76 - h, 9, 2 * h, 3), 0, dict(big=20, long=12)) for x, h in ((40, 10), (54, 20), (68, 10))]],
    radio=[(SLATE, "M26 34L86 6", 8), (CLAY, box(2, 32, 104, 70, 8)), (MARBLE, disc(36, 67, 24)), (SLATE, disc(36, 67, 9), 0, ONE), (SUN, box(68, 44, 28, 15), 0, dict(big=20, long=14)), (BLUE, disc(74, 80, 7.5), 0, ONE), (BLUE, disc(93, 80, 7.5), 0, ONE)],
    tv=[(SLATE, "M32 5L54 28L76 5M28 94V104M80 94V104", 8.5), (OCHRE, box(2, 26, 104, 70, 10)), (SKY, box(13, 37, 64, 48, 4)), (LEAF, "M13 85V74L34 58L54 74L64 66L77 76V85Z"), (RED, disc(91, 48, 6.5), 0, ONE), (RED, disc(91, 68, 6.5), 0, ONE)],
    translate=[(RED, box(42, 42, 64, 64, 6)), (SEA, box(2, 2, 62, 62, 6)), (MARBLE, "M17 54L33 13L49 54", 7.5, dict(long=11)), (MARBLE, "M25 41H41", 7, ONE), (MARBLE, "M74 50V57", 7, ONE), (MARBLE, "M53 65H95", 7, dict(long=13)), (MARBLE, "M85 66C80 82 70 92 53 98", 7, dict(long=13)), (MARBLE, "M64 68C68 82 78 92 95 98", 7, dict(long=13))],
    school=[(BLUE, "M22 52H86V78C72 94 36 94 22 78Z"), (SLATE, "M54 12L108 40L54 68L0 40Z"), (SUN, "M54 40L92 50V80", 7.5), (RED, "M84 78H100L104 100H80Z", 0, ONE)],
    drawing=[(OCHRE, "M54 6C86 6 106 28 106 54C106 78 84 74 74 78C62 83 74 102 54 102C24 102 2 80 2 54S24 6 54 6Z"), *[(c, disc(x, y, 9.5), 0, ONE) for x, y, c in ((28, 40, RED), (52, 26, BLUE), (78, 36, GREEN), (26, 68, MARBLE), (48, 84, VIOLET))]],
    recipes=[(SLATE, box(0, 48, 18, 13, 4), 0, ONE), (SLATE, box(90, 48, 18, 13, 4), 0, ONE), (RED, "M14 42H94V80A20 20 0 0 1 74 100H34A20 20 0 0 1 14 80Z"), (OCHRE, "M10 40A44 26 0 0 1 98 40Z"), (SLATE, disc(54, 10, 8), 0, ONE)],
    coffee=[(SKY, "M34 26C26 16 42 12 34 3M58 26C50 16 66 12 58 3", 8), (BLUE, "M82 46H88A15 15 0 0 1 88 76H78", 9.5), (MARBLE, "M6 34H86V66A26 26 0 0 1 60 92H32A26 26 0 0 1 6 66Z"), (BLUE, box(6, 44, 80, 13), 0, dict(big=20, long=13)), (OCHRE, box(2, 95, 88, 11, 4), 0, dict(big=20, long=14))],
    tickets=[(SUN, turned("M2 28H106V44A11 11 0 0 0 106 66V82H2V66A11 11 0 0 0 2 44Z", -14)), (RED, turned(star(38, 56, 22, 11), -14), 0, ONE), (MARBLE, turned("M74 32V78", -14), 8)],
    flashlight=[(SUN, turned("M34 36L14 2H94L74 36Z", 45)), (RED, turned("M32 34H76V48L66 60H42L32 48Z", 45)), (SLATE, turned(box(42, 60, 24, 46, 5), 45)), (OCHRE, turned(disc(54, 74, 6), 45), 0, ONE)],
    compass=[(OCHRE, disc(54, 54, 52)), (MARBLE, disc(54, 54, 40)), (RED, turned("M54 20L66 54H42Z", 40), 0, ONE), (BLUE, turned("M54 88L66 54H42Z", 40), 0, ONE)],
    scanner=[(MARBLE, box(20, 2, 68, 60)), (SKY, "M32 16H76M32 34H76", 8), (SLATE, box(2, 52, 104, 50, 8)), (LEAF, box(14, 64, 80, 11), 0, dict(big=20, long=16)), (RED, disc(88, 89, 5.5), 0, ONE)],
    passwords=[(OCHRE, turned(disc(54, 28, 26) + ring(54, 24, 9) + box(47, 52, 14, 54) + box(60, 66, 17, 11) + box(60, 88, 17, 11), 45))],
    security=[(BLUE, "M54 2L104 18V54C104 82 82 98 54 108C26 98 4 82 4 54V18Z"), (SKY, "M54 2L104 18V54C104 82 82 98 54 108Z"), (MARBLE, "M24 56L36 44L48 57L74 29L86 41L48 81Z", 0, ONE)],
    assistant=[(SLATE, "M54 26V14", 8), (RED, disc(54, 9, 8), 0, ONE), (SLATE, box(0, 48, 12, 28, 4), 0, ONE), (SLATE, box(96, 48, 12, 28, 4), 0, ONE), (SEA, box(10, 26, 88, 74, 14)), (SUN, disc(35, 56, 11), 0, ONE), (SUN, disc(73, 56, 11), 0, ONE), (MARBLE, "M34 82H74", 9)],
    search=[(CLAY, "M72 72L98 98", 17, dict(big=20, long=13)), (OCHRE, disc(44, 44, 42)), (SKY, disc(44, 44, 29)), (MARBLE, disc(35, 34, 7), 0, ONE)],
    downloads=[(SLATE, "M2 62H20V86H88V62H106V104H2Z", 0, dict(big=20, long=12)), (GREEN, "M40 2H68V38H90L54 76L18 38H40Z")],
    cloud=[(SKY, "M26 92A25 25 0 0 1 22 43A32 32 0 0 1 82 36A28 28 0 0 1 82 92Z"), (DEEP, "M54 36L82 64H65V85H43V64H26Z", 0, ONE)],
    people=[(SEA, "M50 98A27 32 0 0 1 106 98Z"), (OCHRE, disc(78, 44, 17)), (BLUE, "M2 104A34 38 0 0 1 72 104Z"), (MARBLE, disc(37, 38, 22))],
    plants=[(GREEN, "M52 66C52 34 34 18 4 16C4 46 22 66 52 66Z"), (LEAF, "M56 60C54 32 70 8 104 4C106 38 88 58 56 60Z"), (CLAY, "M22 74H86L78 106H30Z"), (OCHRE, box(16, 62, 76, 14), 0, dict(big=20, long=13))],
    sleep=[(DEEP, disc(54, 54, 52)), (SUN, "M50 20A35 35 0 1 0 90 66A32 32 0 0 1 50 20Z"), *[(MARBLE, disc(x, y, r), 0, ONE) for x, y, r in ((74, 28, 6), (88, 46, 4.5), (70, 48, 4.5))]],
    calm=[(SEA, "M2 78H106C98 100 78 104 54 104S10 100 2 78Z"), (ROSE, "M54 88C24 88 6 66 2 40C30 42 50 58 54 88ZM54 88C84 88 102 66 106 40C78 42 58 58 54 88Z"), (RED, "M54 88C30 66 32 32 54 4C76 32 78 66 54 88Z"), (SUN, disc(54, 64, 8), 0, ONE)],
    sports=[(CLAY, disc(54, 54, 52)), (SLATE, "M54 3V105M3 54H105M18 18C40 38 40 70 18 90M90 18C68 38 68 70 90 90", 7, dict(inside=1))],
    work=[(SLATE, "M36 28V10H72V28", 9.5), (TAN, box(2, 26, 104, 76, 8)), (CLAY, box(2, 56, 104, 13), 0, dict(big=20, long=13)), (SUN, box(44, 52, 20, 21), 0, ONE)],
    gifts=[(SUN, "M54 28C20 34 10 2 32 4C46 6 52 18 54 28ZM54 28C88 34 98 2 76 4C62 6 56 18 54 28Z"), (RED, box(10, 48, 88, 56)), (CLAY, box(4, 28, 100, 20), 0, dict(big=24, long=14)), (SUN, box(45, 28, 18, 76), 0, dict(big=20, long=14))],
    tasks=[(CLAY, box(6, 10, 96, 96, 8)), (MARBLE, box(17, 22, 74, 74)), (SLATE, box(34, 2, 40, 20, 4), 0, dict(big=20, long=20)), (GREEN, "M26 44L34 52L46 36M26 74L34 82L46 66", 7.5, dict(long=12)), (BLUE, "M58 46H82M58 76H82", 8)],
    meetings=[(CLAY, "M72 46L106 26V84L72 64Z"), (BLUE, box(2, 18, 76, 74, 10)), (MARBLE, disc(40, 44, 13)), (MARBLE, "M16 80A24 20 0 0 1 64 80Z")])

STYLE = dict(name="Little Stones", halo=.95, has=tuple(THINGS), draw=draw)
