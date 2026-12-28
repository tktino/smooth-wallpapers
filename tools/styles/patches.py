"""Sewn On: thick embroidered patches with a stitched rim. Every part has its own direction of the thread, and that direction makes the shade: threads across the light shine, threads along it lie dark."""
from functools import lru_cache
from PIL import Image
from pen import *
from drawing import fill, stroke
from bag import disc, egg, box, rgb
from mosaic import N, I, LIGHT, edt, soft, cloudy, step, slope, fit

K, THREAD = N / 108, 3.1                                     # a thread is as wide as 1.4 dp at 48 dp
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K


def along(pts, closed, m):
    """For the points of a mask: how far along a line they lie, and how far beside it (left under 0)."""
    q = np.array(pts, np.float32); q = np.vstack([q, q[:1]]) if closed else q; d = np.diff(q, axis=0); l = np.hypot(*d.T); q, d, l = q[:-1][l > .01], d[l > .01], l[l > .01]; at = np.r_[0, np.cumsum(l)]
    ys, xs = np.nonzero(m); p = np.c_[XS[ys, xs], YS[ys, xs]]; s, off = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
    for i in range(0, len(p), 6000):
        v = p[i:i + 6000, None] - q[None]; t = np.clip((v * d).sum(-1) / l ** 2, 0, 1); r = v - t[..., None] * d; n = (r ** 2).sum(-1); j = n.argmin(1); o = np.arange(len(j))
        s[i:i + 6000] = at[j] + t[o, j] * l[j]; off[i:i + 6000] = np.sqrt(n[o, j]) * np.sign(d[j, 0] * r[o, j, 1] - d[j, 1] * r[o, j, 0])
    return ys, xs, s, off, at[-1]


def border(m):
    """Walk around a mask; the longest way round, evenly spaced and smooth."""
    p = np.pad(m, 1); best = []; seen = np.zeros_like(p); turn = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
    ys, xs = np.nonzero(p & ~np.roll(p, 1, 1))
    for y, x in zip(ys, xs):
        if seen[y, x]: continue
        way, at, d = [(y, x)], (y, x), 6; seen[y, x] = True
        for _ in range(9000):
            for i in range(8):
                e = (d + 6 + i) % 8; n = (at[0] + turn[e][0], at[1] + turn[e][1])
                if p[n]: break
            at, d = n, e; seen[at] = True
            if at == (y, x): break
            way.append(at)
        if len(way) > len(best): best = way
    q = np.array(best, np.float32)[:, ::-1] - 1; n = len(q); t = np.exp(-(np.arange(-12, 13) / 6.) ** 2); t /= t.sum()
    q = np.stack([np.convolve(np.r_[q[-12:, i], q[:, i], q[:12, i]], t, "valid") for i in (0, 1)], -1); return q[::4] / K


def whole_(m):
    """The same without holes."""
    from PIL import ImageDraw
    im = Image.fromarray((np.pad(m, 1) * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(im, (0, 0), 128); return (np.asarray(im) != 128)[1:-1, 1:-1]


def round_(x): return np.sqrt(np.clip(1 - (2 * (x - np.floor(x)) - 1) ** 2, 0, 1))


def shine(a):
    """Thread in this direction, 0 is to the right: how much light it gives back."""
    return .87 + .27 * np.abs(np.sin(a - math.atan2(LIGHT[1], LIGHT[0])))


@lru_cache(8)
def made(job):
    rim, felt, *rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); parts = [(r[0], r[1], r[2] if len(r) > 2 and isinstance(r[2], (int, float)) and len(r) > 3 else 0) for r in rows]; masks, M, z = fit(parts, 7.3)
    whole = np.zeros((N, N), np.float32)
    for m in masks: whole = np.maximum(whole, m)
    fat = edt(whole < .5) / K < 10; body = whole_(edt(fat) / K > 6.2); line = border(body); near = np.minimum(edt(body), 99) + np.minimum(edt(~body), 99); near = near / K < 4.6
    grit = cloudy(5, 1); weave = .5 + .5 * np.sin((XS + YS) * 2 * math.pi / 2.6); a = rgb(felt) * (.80 + .16 * weave + .03 * grit)[..., None]; alpha = body.astype(np.float32)
    for r, m in zip(rows, masks):
        c, d, how = r[0], r[1], r[-1]; wide = r[2] if len(r) > 3 else 0
        on = m > .02; low = np.zeros((N, N), np.float32); sx, sy = int(.5 * K), int(1.1 * K); low[sy:, sx:] = m[:-sy, :-sx]; a = a * (1 - .50 * soft(low, 3) * (1 - m))[..., None]              # a part lies on the one below
        ys, xs = np.nonzero(on); deep = (edt(m > .5) / K)[ys, xs]; tone = np.ones(len(ys), np.float32)
        if wide:                                            # a line: short threads across it
            s = np.full((N, N), 1e9, np.float32); q = np.zeros((N, N), np.float32); of = np.zeros((N, N), np.float32); ang = np.zeros((N, N), np.float32)
            for e, (p, closed) in enumerate(trace(d)):
                p = np.array(p) @ M[:2, :2].T / K + M[:2, 2] / K; y, x, u, v, long = along(p, closed, on); new = np.abs(v) < np.abs(np.where(s[y, x] > 1e8, 1e9, of[y, x])); y, x, u, v = y[new], x[new], u[new], v[new]; s[y, x] = u; of[y, x] = v
            i = s[ys, xs] / THREAD + .10 * of[ys, xs]; gy, gx = np.gradient(soft(np.where(s > 1e8, 0, s), 2)); lay = np.arctan2(gx[ys, xs], -gy[ys, xs]); n = np.floor(i).astype(int); body_ = round_(i); half = wide * z / 2; puff = np.sqrt(np.clip(1 - (of[ys, xs] / (half + .6)) ** 2, 0, 1)); tone = shine(lay) * (.72 + .36 * puff)
        else:
            t = math.radians(how); u = XS[ys, xs] * math.cos(t) + YS[ys, xs] * math.sin(t); v = -XS[ys, xs] * math.sin(t) + YS[ys, xs] * math.cos(t); v = v + .35 * cloudy(11, 30)[ys, xs]; i = v / THREAD; n = np.floor(i).astype(int); body_ = round_(i)
            jump = g.uniform(0, 1, 400)[n % 400]; long = 30.; run = np.ptp(u); w = u / long + jump; e = np.abs(w - np.round(w)) * long if run > 34 else np.full(len(u), 9.)     # long parts are sewn in several stitches, short ones in one
            body_ = body_ * (1 - .26 * np.exp(-(e / .9) ** 2)); twist = np.sin((u * 1.0 + (i - n) * 3.4) * 2 * math.pi / 3.4)
            mid = (u - u.min()) / max(run, 1); tone = shine(t) * (1 + .035 * twist) * (1 + .13 * np.exp(-((mid - .36 - .05 * jump) / .15) ** 2) - .05 * mid)              # the silk shines in one band across all threads
            tone = tone * (1 - .26 * np.exp(-deep / 1.1))
        tone = tone * (.58 + .47 * body_) * (1 + g.normal(0, .045, 400)[n % 400]) * (1 + .03 * grit[ys, xs])
        col = rgb(c); lit = np.clip(tone - 1, 0, 1)[:, None]; col = np.clip(col * np.minimum(tone, 1)[:, None] * (1 - (1 - np.minimum(tone, 1))[:, None] * np.array([.12, .10, -.05])), 0, 1); col = col + (1 - col) * lit * 1.1
        k = m[ys, xs][:, None]; a[ys, xs] = a[ys, xs] * (1 - k) + col * k
    # the rim: thick thread wound over the edge
    ys, xs, s, off, long = along(line, True, near); n = round(long / 3.5); i = s / long * n + .16 * off; wide = 3.4 + .22 * (round_(i) - .6); cover = np.clip((wide - np.abs(off)) * K + .5, 0, 1)
    f_ = np.zeros((N, N), np.float32); f_[ys, xs] = cover; low = np.zeros((N, N), np.float32); low[4:, 2:] = f_[:-4, :-2]; a = a * (1 - .45 * soft(low, 3) * (1 - f_))[..., None]
    out = np.where(body, 1, -1)[ys, xs] * np.abs(off); gy, gx = np.gradient(soft(np.where(body, edt(body), -edt(~body)), 4)); l = np.maximum(np.hypot(gx, gy), 1e-3); face = -(gx * LIGHT[0] + gy * LIGHT[1])[ys, xs] / l[ys, xs]; tube = np.clip(-out / 3.6, -1, 1)
    tone = (.90 + .30 * tube * face + .10 * np.sqrt(np.clip(1 - tube ** 2, 0, 1))) * (.50 + .56 * round_(i)) * (1 + g.normal(0, .04, 400)[np.floor(i).astype(int) % 400]); col = rgb(rim); col = np.clip(col * np.minimum(tone, 1)[:, None], 0, 1); col = col + (1 - col) * np.clip(tone - 1, 0, 1)[:, None]
    a[ys, xs] = a[ys, xs] * (1 - cover[:, None]) + col * cover[:, None]; alpha = np.maximum(alpha, f_)
    return Image.fromarray((np.concatenate([np.clip(a, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


RED, NAVY, GOLD, CREAM, SEA, SKY, PINK, FOREST, LEAF, BROWN, ORANGE, INK, VIOLET = "#D8372F", "#263A73", "#F3B32B", "#FBF1DC", "#1F9C94", "#6FB9E6", "#F58FA3", "#246B4A", "#7DB648", "#8A4F2C", "#EE7A32", "#2A2438", "#7656B8"

# rim (light enough for blue jeans), ground, then the parts: color, shape, direction of the thread; a line has its width before the word
THINGS = dict(
    phone=[GOLD, NAVY, (RED, "M20 8L38 4L48 32L36 40C40 54 54 68 68 72L76 60L104 70L100 88C98 98 90 104 80 102C42 98 10 66 6 28C4 18 10 10 20 8Z", -45), (SEA, "M20 8L38 4L48 32L36 40L16 24Z", 70), (SEA, "M100 88L104 70L76 60L68 72L84 92Z", 20), (CREAM, "M62 32A18 18 0 0 1 78 48M66 12A38 38 0 0 1 97 44", 7, "line")],
    messages=[SKY, NAVY, (PINK, "M20 6H88A16 16 0 0 1 104 22V62A16 16 0 0 1 88 78H52L26 102V78H20A16 16 0 0 1 4 62V22A16 16 0 0 1 20 6Z", 0), (CREAM, "M24 32H84M24 52H64", 9, "line")],
    mail=[PINK, NAVY, (CREAM, box(4, 16, 100, 78, 4), 0), (SKY, "M4 94L42 54H66L104 94Z", 90), (CREAM, "M4 16H104L58 60C55 63 53 63 50 60Z", 35), (NAVY, "M6 20L50 60C53 63 55 63 58 60L102 20", 3.6, "line"), (RED, "M54 78C44 70 36 64 36 55C36 45 49 43 54 52C59 43 72 45 72 55C72 64 64 70 54 78Z", 90)],
    camera=[ORANGE, INK, (GOLD, "M34 26L40 10H68L74 26Z", 90), (SEA, box(4, 24, 100, 72, 10), 0), (CREAM, "M4 44V34A10 10 0 0 1 14 24H94A10 10 0 0 1 104 34V44Z", 90), (INK, disc(54, 61, 27), 45), (CREAM, disc(54, 61, 22), 5, "line"), (VIOLET, disc(54, 61, 15), -45), (CREAM, disc(48, 55, 5), 0), (RED, disc(90, 34, 5.5), 0)],
    photos=[GOLD, INK, (SKY, box(4, 6, 100, 96, 16), 0), (GOLD, disc(76, 32, 13), -40), (VIOLET, "M4 84L38 30L72 84V90H4Z", 60), (CREAM, "M38 30L52 52L44 58L38 50L31 58L24 52Z", 90), (FOREST, "M4 80C28 66 50 74 66 82S92 88 104 78V86A16 16 0 0 1 88 102H20A16 16 0 0 1 4 86Z", 10)],
    maps=[CREAM, NAVY, (LEAF, "M4 34L36 22V92L4 104Z", 70), (CREAM, "M36 22L70 34V104L36 92Z", 0), (SKY, "M70 34L104 22V92L70 104Z", 110), (GOLD, "M10 84C28 70 40 86 54 80S84 74 98 58", 6, "line"), (RED, "M54 74C46 58 32 48 32 28A22 22 0 0 1 76 28C76 48 62 58 54 74Z", 90), (CREAM, disc(54, 27, 9), 0)],
    calendar=[SKY, NAVY, (CREAM, box(6, 12, 96, 90, 8), 0), (RED, "M6 40V20A8 8 0 0 1 14 12H94A8 8 0 0 1 102 20V40Z", 90), (GOLD, "M32 6V24M76 6V24", 9, "line"), (NAVY, "M28 61L38 55V91M56 63C58 52 77 53 76 65C75 74 62 80 56 90H79", 8, "line")],
    clock=[CREAM, NAVY, (GOLD, "M6 30A22 22 0 0 1 40 10Z", -40), (GOLD, "M102 30A22 22 0 0 0 68 10Z", 40), (RED, "M26 88L16 102M82 88L92 102", 9, "line"), (RED, disc(54, 56, 43), 90), (CREAM, disc(54, 56, 32), 0), (NAVY, "M54 34V57L70 66", 7, "line"), (GOLD, disc(54, 56, 5), 0)],
    music=[GOLD, NAVY, (VIOLET, "M34 12L98 2V26L34 36Z", 80), (VIOLET, "M39 26V86M93 16V76", 10, "line"), (PINK, egg(26, 88, 20, 15), 30), (PINK, egg(80, 78, 20, 15), 30)],
    weather=[SKY, "#2F69AE", (GOLD, "M72 2V12M100 12L93 19M108 42H100M44 12L51 19", 7, "line"), (GOLD, disc(72, 42, 23), -40), (CREAM, "M24 82A20 20 0 0 1 22 43A25 25 0 0 1 68 38A22 22 0 0 1 80 82Z", 0), (CREAM, "M30 90L25 102M52 90L47 102M74 90L69 102", 7, "line")],
    settings=[SKY, INK, (ORANGE, cog(54, 54, 50, 38, 8, .44, .64), 0), (GOLD, disc(54, 54, 28), 7, "line"), (NAVY, disc(54, 54, 17), 45), (CREAM, disc(54, 54, 6), 0)],
    store=[LEAF, INK, (CREAM, box(12, 40, 84, 62), 90), (BROWN, box(20, 58, 26, 44, 2), 90), (GOLD, disc(39, 80, 2.6), 0), (SEA, box(54, 58, 34, 26, 2), -45), *[(RED if i % 2 == 0 else CREAM, f"M{4 + i * 20} 6H{24 + i * 20}V38A10 10 0 0 1 {4 + i * 20} 38Z", 90 if i % 2 == 0 else 0) for i in range(5)]],
    health=[PINK, NAVY, (RED, "M54 100C36 84 4 64 4 34C4 6 42 2 54 26C66 2 104 6 104 34C104 64 72 84 54 100Z", -45), (CREAM, "M14 52H34L44 34L58 70L68 52H94", 7.5, "line")],
    food=[CREAM, FOREST, (GOLD, "M6 46C6 -2 102 -2 102 46Z", 0), (LEAF, "M2 46H106V56C98 66 92 52 84 58S66 66 56 58S36 66 26 58S8 64 2 56Z", 90), (RED, box(8, 58, 92, 11, 4), 0), (BROWN, box(4, 66, 100, 17, 8), 90), (GOLD, "M6 82H102V88A14 14 0 0 1 88 102H20A14 14 0 0 1 6 88Z", 0), (CREAM, "M34 24L40 22M56 16H62M74 26L80 29M50 34H56", 4.6, "line")],
    home=[GOLD, FOREST, (BROWN, box(76, 10, 14, 34), 0), (CREAM, box(16, 46, 76, 56), 0), (RED, "M2 54L54 6L106 54Z", 65), (SEA, "M43 102V78A11 11 0 0 1 65 78V102Z", 90), (GOLD, box(23, 64, 14, 15), -40), (GOLD, box(71, 64, 14, 15), -40), (LEAF, "M4 104C4 92 20 90 26 96C34 92 40 98 40 104ZM104 104C104 92 88 90 82 96C74 92 68 98 68 104Z", 90)],
    pets=[SKY, NAVY, (CREAM, "M54 12C82 12 90 34 90 56C90 86 74 102 54 102S18 86 18 56C18 34 26 12 54 12Z", 90), (ORANGE, "M54 12C82 12 90 34 90 56C90 62 89 68 87 73C72 74 64 60 62 44Z", 60), (BROWN, "M30 14C10 12 0 36 6 62C10 74 24 72 28 58Z", 80), (BROWN, "M78 14C98 12 108 36 102 62C98 74 84 72 80 58Z", 100), (INK, disc(38, 50, 6.5), 0), (INK, disc(70, 50, 6.5), 0), (PINK, "M46 80H62V90A8 8 0 0 1 46 90Z", 90), (INK, "M42 62H66C66 72 58 76 54 76S42 72 42 62Z", 0), (INK, "M54 74V81M38 80C46 84 62 84 70 80", 4, "line")])

STYLE = dict(name="Sewn On", halo=.95, has=tuple(THINGS), draw=draw)
