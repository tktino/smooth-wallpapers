"""Little Stones: small uneven stones set in pale mortar. The rows of stones follow the outline of each part, as in old floors. Large stones, about thirteen across, so that they hold at the size of home."""
from functools import lru_cache
from PIL import Image
from pen import *
from drawing import fill, stroke
from bag import disc, egg, box, rgb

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


def row(ys, xs, inside, w, long, g):
    """One row of stones: middles at even distances, then a little out of place."""
    k = N / 108; p = np.c_[xs, ys].astype(np.float32) / k; n = max(1, round(len(p) / k / k / (w * long))); q = p[g.permutation(len(p))[:max(900, n * 60)]]
    c = [q[0]]; far = np.hypot(*(q - c[0]).T)
    for _ in range(n - 1): c.append(q[far.argmax()]); far = np.minimum(far, np.hypot(*(q - c[-1]).T))
    c = np.array(c)
    for _ in range(14):
        near = ((q[:, None] - c[None]) ** 2).sum(-1).argmin(1); c = np.array([q[near == i].mean(0) if (near == i).any() else c[i] for i in range(n)])
    c = c + g.normal(0, long * .055, c.shape); dd = ((p[:, None] - c[None]) ** 2).sum(-1); a = dd.argmin(1); e = np.full(len(p), 99., np.float32)
    if n > 1:
        gap = np.sqrt(((c[a][:, None] - c[None]) ** 2).sum(-1)); side = (dd - dd[np.arange(len(p)), a][:, None]) / np.maximum(2 * gap, .01); side[np.arange(len(p)), a] = 99; e = side.min(1)
    s = .75; return a, -s * np.log(np.exp(-e / s) + np.exp(-inside[ys, xs] / s) + 1e-12), c                                              # round corners


def stones(m, big, long, g):
    """Set one part with stones. Gives the number of the stone at each point, how far it is to the edge of its stone, and the middles."""
    k = N / 108; d = edt(m) / k; top = d.max(); rows = max(0, round(top / big - .5)); w = top / (rows + .5) if top < 2.6 * big else big
    d = d * (1 + .05 * cloudy(int(g.integers(1e6)), 26)); band = np.where(m, np.floor(d / w), -1).astype(int); label = np.full(m.shape, -1); edge = np.zeros(m.shape, np.float32); mids = []
    for b in range(band.max(), -1, -1):                                             # from the middle outwards: a splinter is given to the row around it
        here = band == b; ys, xs = np.nonzero(here)
        if len(ys) < 60: band[here] = b - 1 if b else -1; continue
        a, e, c = row(ys, xs, edt(here) / k, w, long, g); keep = np.array([e[a == i].max() if (a == i).any() else 0 for i in range(len(c))]) > min(w * .36, 2.8)
        if b and not keep.all():
            band[ys[~keep[a]], xs[~keep[a]]] = b - 1; here = band == b; ys, xs = np.nonzero(here)
            if len(ys) < 60: band[here] = b - 1; continue
            a, e, c = row(ys, xs, edt(here) / k, w, long, g)
        label[ys, xs] = a + len(mids); edge[ys, xs] = e; mids += list(c)
    return label, edge, np.array(mids)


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
        whole = np.maximum(whole, masks[i])
    out = edt(whole < .5) / k; alpha = 1 - step(1.35, 1.75, out + .10 * cloudy(3, 5))
    ys, xs = np.mgrid[0:N, 0:N] / k; grit = cloudy(5, 1); a = GROUT * (1 + .035 * grit + .03 * cloudy(6, 6))[..., None]; height = np.zeros((N, N), np.float32); color = np.zeros((N, N, 3), np.float32)
    left = np.ones((N, N), bool)
    for r, m in reversed(list(zip(rows, masks))):
        here = (m > .5) & left; left &= ~(m > .5)
        if here.sum() < 80: continue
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


RED, CLAY, OCHRE, SUN, SEA, BLUE, DEEP, GREEN, LEAF, MARBLE, SLATE, ROSE, SKY = "#C8402F", "#D9713F", "#E0A233", "#F2C44A", "#2E9C98", "#2F6FB8", "#22406F", "#4C8A4A", "#8DB255", "#F6EDDC", "#4A4F5E", "#E28C86", "#7DBBDD"
star = lambda x, y, r, q: "M" + "L".join(f"{f(x + (r if i % 2 == 0 else q) * math.sin(i * math.pi / 5))} {f(y - (r if i % 2 == 0 else q) * math.cos(i * math.pi / 5))}" for i in range(10)) + "Z"

THINGS = dict(
    phone=[(BLUE, "M30 40H78C88 54 100 74 100 98H8C8 74 20 54 30 40Z"), (RED, "M2 42V34C2 4 106 4 106 34V42H78V32C70 26 38 26 30 32V42Z"), (MARBLE, disc(54, 69, 21.5), 0, dict(big=9, long=8.4)), (OCHRE, disc(54, 69, 9.5))],
    messages=[(OCHRE, "M56 40H94A10 10 0 0 1 104 50V78A10 10 0 0 1 100 86V105L80 88H56Z"), (SEA, "M14 4H78A10 10 0 0 1 88 14V56A10 10 0 0 1 78 66H42L18 90V66H14A10 10 0 0 1 4 56V14A10 10 0 0 1 14 4Z", 0, dict(big=7.9)), *[(MARBLE, disc(x, 35, 7.4)) for x in (24, 46, 68)]],
    mail=[(SKY, box(2, 18, 104, 74)), (MARBLE, "M4 18H104L54 62Z"), (RED, disc(54, 60, 11))],
    camera=[(OCHRE, "M32 24L38 8H70L76 24Z"), (CLAY, box(2, 22, 104, 74, 8)), (MARBLE, disc(54, 60, 28)), (BLUE, disc(54, 60, 19)), (DEEP, disc(54, 60, 7)), (SUN, disc(91, 36, 6.5))],
    photos=[(OCHRE, box(2, 6, 104, 94)), (SKY, box(14, 18, 80, 70)), (SUN, disc(36, 38, 10)), (GREEN, "M38 88L68 44L94 72V88Z"), (LEAF, "M14 88V70L30 58L58 88Z")],
    maps=[(LEAF, "M2 62L36 50V96L2 108Z"), (MARBLE, "M36 50L72 62V108L36 96Z"), (SKY, "M72 62L106 50V96L72 108Z"), (RED, "M54 88C44 68 26 54 26 32A28 28 0 0 1 82 32C82 54 64 68 54 88Z"), (MARBLE, disc(54, 32, 10.5))],
    calendar=[(MARBLE, box(4, 14, 100, 92)), (RED, box(4, 14, 100, 26)), *[(SLATE, box(x - 5, 2, 10, 24, 4)) for x in (30, 78)], *[(BLUE if i != 4 else RED, box(16 + i % 3 * 28, 50 + i // 3 * 27, 20, 19), 0, dict(big=20, long=30)) for i in range(6)]],
    clock=[(BLUE, disc(54, 54, 52)), (MARBLE, disc(54, 54, 41)), (DEEP, "M54 54V26M54 54L74 66", 8.5), *[(OCHRE, disc(54 + 33 * a, 54 + 33 * b, 5)) for a, b in ((0, 1), (-1, 0))], (RED, disc(54, 54, 6.5))],
    music=[(SEA, "M34 14L100 2V76H88V32L46 40V88H34Z"), (RED, egg(27, 88, 20, 16)), (RED, egg(81, 76, 20, 16))],
    weather=[(SUN, disc(68, 40, 23)), *[(OCHRE, disc(68 + 34 * math.sin(math.radians(t)), 40 - 34 * math.cos(math.radians(t)), 5.6)) for t in range(-60, 151, 42)], (MARBLE, "M22 90A20 20 0 0 1 20 51A26 26 0 0 1 69 45A23 23 0 0 1 80 90Z"), *[(BLUE, disc(x, 101, 6)) for x in (26, 50, 74)]],
    settings=[*[(BLUE, "M" + "L".join(f"{f(54 + u * math.cos(t) - v * math.sin(t))} {f(54 + u * math.sin(t) + v * math.cos(t))}" for u, v in ((36, -11), (52, -8), (52, 8), (36, 11))) + "Z", 0, dict(big=12, long=30)) for t in (i * math.pi / 4 for i in range(8))], (SLATE, disc(54, 54, 39)), (OCHRE, disc(54, 54, 28.5)), (MARBLE, disc(54, 54, 18.5)), (DEEP, disc(54, 54, 9), 0, dict(big=20, long=30))],
    store=[(MARBLE, box(10, 40, 88, 64)), (BLUE, box(20, 60, 24, 44)), (SKY, box(54, 60, 34, 24)), *[(RED if i % 2 == 0 else SUN, d, 0, dict(big=20, long=40)) for i in range(5) for x in (2 + i * 20.8,) for d in (box(x, 6, 20.8, 12), box(x, 18, 20.8, 12), f"M{f(x)} 30H{f(x + 20.8)}V38A10.4 10.4 0 0 1 {f(x)} 38Z")]],
    health=[(RED, "M54 102C36 86 2 66 2 36C2 6 42 0 54 26C66 0 106 6 106 36C106 66 72 86 54 102Z"), (MARBLE, "M4 50H28L42 28L60 76L72 50H104", 9, dict(inside=1))],
    food=[(SUN, "M10 26L98 26L54 106Z"), (CLAY, "M4 33C-4 24 8 5 54 5S112 24 104 33C98 38 88 27 54 27S10 38 4 33Z", 0), (RED, disc(36, 44, 9.5)), (RED, disc(66, 50, 9.5)), (RED, disc(52, 76, 8)), (GREEN, disc(50, 58, 4.8)), (GREEN, disc(82, 36, 4.8))],
    home=[(SLATE, box(76, 10, 14, 34)), (MARBLE, box(16, 48, 76, 56)), (RED, "M0 56L54 6L108 56H88L54 34L20 56Z"), (CLAY, "M54 32L88 56H20Z"), (BLUE, "M43 104V80A11 11 0 0 1 65 80V104Z"), (SUN, box(24, 68, 12, 14)), (SUN, box(72, 68, 12, 14))],
    pets=[(CLAY, "M10 4L36 20C48 16 60 16 72 20L98 4C102 24 104 40 104 58C104 86 80 104 54 104S4 86 4 58C4 40 6 24 10 4Z"), (ROSE, "M17 17L31 27L15 42Z"), (ROSE, "M91 17L77 27L93 42Z"), (OCHRE, "M43 12H65L54 42Z", 0, dict(inside=1, big=20, long=9)), (MARBLE, egg(54, 80, 23, 16)), (LEAF, disc(32, 55, 10.5)), (LEAF, disc(76, 55, 10.5)), (DEEP, disc(32, 55, 5.6)), (DEEP, disc(76, 55, 5.6)), (RED, "M44 66H64L54 78Z", 0, dict(big=20, long=30))])

STYLE = dict(name="Little Stones", halo=.95, has=tuple(THINGS), draw=draw)
