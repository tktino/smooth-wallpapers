"""Sewn On: thick embroidered patches with a stitched rim. Every part has its own direction of the thread, and that direction makes the shade: threads across the light shine, threads along it lie dark."""
from functools import lru_cache
from PIL import Image
from pen import *
from drawing import fill, stroke
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import N, I, LIGHT, edt, soft, cloudy, step, slope, fit, star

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
    """Walk around a mask and around each hole in it. Every way round is evenly spaced and smooth."""
    p = np.pad(m, 1); ways = []; seen = np.zeros_like(p); turn = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
    ys, xs = np.nonzero(p & ~np.roll(p, 1, 1))
    for y, x in zip(ys, xs):
        if seen[y, x]: continue
        way, at, d, old = [(y, x)], (y, x), 6, 0
        for _ in range(9000):
            for i in range(8):
                e = (d + 6 + i) % 8; n = (at[0] + turn[e][0], at[1] + turn[e][1])
                if p[n]: break
            at, d = n, e; old += seen[at]
            if at == (y, x): break
            way.append(at)
        for v in way: seen[v] = True
        if len(way) > 60 and old < len(way) / 2: ways.append(way)
    out = []
    for way in ways:
        q = np.array(way, np.float32)[:, ::-1] - 1; t = np.exp(-(np.arange(-12, 13) / 6.) ** 2); t /= t.sum()
        out.append(np.stack([np.convolve(np.r_[q[-12:, i], q[:, i], q[:12, i]], t, "valid") for i in (0, 1)], -1)[::4] / K)
    return out


def whole_(m, least=260):
    """The same without its small holes."""
    from PIL import ImageDraw
    im = Image.fromarray((np.pad(m, 1) * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(im, (0, 0), 128); q = np.array(im); ys, xs = np.nonzero(q == 0)
    while len(ys):
        ImageDraw.floodfill(im, (int(xs[0]), int(ys[0])), 100); q = np.array(im); one = q == 100
        ImageDraw.floodfill(im, (int(xs[0]), int(ys[0])), 90 if one.sum() > least * K * K else 255); ys, xs = np.nonzero(np.array(im) == 0)
    return (np.array(im) == 255)[1:-1, 1:-1]


def round_(x): return np.sqrt(np.clip(1 - (2 * (x - np.floor(x)) - 1) ** 2, 0, 1))


def shine(a):
    """Thread in this direction, 0 is to the right: how much light it gives back."""
    return .87 + .27 * np.abs(np.sin(a - math.atan2(LIGHT[1], LIGHT[0])))


@lru_cache(8)
def made(job):
    rim, felt, *rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); parts = [(r[0], r[1], r[2] if len(r) > 2 and isinstance(r[2], (int, float)) and len(r) > 3 else 0) for r in rows]; masks, M, z = fit(parts, 7.3)
    whole = np.zeros((N, N), np.float32)
    for m in masks: whole = np.maximum(whole, m)
    fat = edt(whole < .5) / K < 6.4; body = whole_(soft((edt(fat) / K > 2.6).astype(np.float32), 5) > .5); near = np.minimum(edt(body), 99) + np.minimum(edt(~body), 99); near = near / K < 4.6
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
            mid = (u - u.min()) / max(run, 1); tone = shine(t) * (1 + .022 * twist) * (1 + .13 * np.exp(-((mid - .36 - .05 * jump) / .15) ** 2) - .05 * mid)              # the silk shines in one band across all threads
            tone = tone * (1 - .26 * np.exp(-deep / 1.1))
        tone = tone * (.58 + .47 * body_) * (1 + g.normal(0, .045, 400)[n % 400]) * (1 + .03 * grit[ys, xs])
        col = rgb(c); lit = np.clip(tone - 1, 0, 1)[:, None]; col = np.clip(col * np.minimum(tone, 1)[:, None] * (1 - (1 - np.minimum(tone, 1))[:, None] * np.array([.12, .10, -.05])), 0, 1); col = col + (1 - col) * lit * 1.1
        k = m[ys, xs][:, None]; a[ys, xs] = a[ys, xs] * (1 - k) + col * k
    # the rim: thick thread wound over the edge
    s = np.zeros((N, N), np.float32); at = np.full((N, N), 99, np.float32); ys, xs = np.nonzero(near)
    for line in border(body):
        y, x, u, v, long = along(line, True, near); new = np.abs(v) < np.abs(at[y, x]); y, x, u, v = y[new], x[new], u[new], v[new]; s[y, x] = u / long * round(long / 3.5); at[y, x] = v
    off = at[ys, xs]; i = s[ys, xs] + .16 * off; wide = 3.4 + .22 * (round_(i) - .6); cover = np.clip((wide - np.abs(off)) * K + .5, 0, 1)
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
    phone=[GOLD, NAVY, (RED, "M22 6L42 2L54 34L40 43C44 55 53 64 65 68L74 54L106 66L102 86C99 100 90 107 78 105C38 99 9 70 3 30C1 18 8 9 22 6Z", -45), (SEA, "M22 6L42 2L54 34L40 43L17 27Z", 70), (SEA, "M102 86L106 66L74 54L65 68L81 91Z", 20), (CREAM, "M22 46C30 64 44 78 62 86", 6, "line")],
    messages=[SKY, NAVY, (PINK, "M20 6H88A16 16 0 0 1 104 22V62A16 16 0 0 1 88 78H52L26 102V78H20A16 16 0 0 1 4 62V22A16 16 0 0 1 20 6Z", 0), (CREAM, "M24 32H84M24 52H64", 9, "line")],
    mail=[PINK, NAVY, (CREAM, box(4, 16, 100, 78, 4), 0), (SKY, "M4 94L42 54H66L104 94Z", 90), (CREAM, "M4 16H104L58 60C55 63 53 63 50 60Z", 35), (NAVY, "M6 20L50 60C53 63 55 63 58 60L102 20", 3.6, "line"), (RED, "M54 78C44 70 36 64 36 55C36 45 49 43 54 52C59 43 72 45 72 55C72 64 64 70 54 78Z", 90)],
    camera=[ORANGE, INK, (GOLD, "M34 26L40 10H68L74 26Z", 90), (SEA, box(4, 24, 100, 72, 10), 0), (CREAM, "M4 44V34A10 10 0 0 1 14 24H94A10 10 0 0 1 104 34V44Z", 90), (INK, disc(54, 61, 27), 45), (CREAM, disc(54, 61, 22), 5, "line"), (VIOLET, disc(54, 61, 15), -45), (CREAM, disc(48, 55, 5), 0), (RED, disc(90, 34, 5.5), 0)],
    photos=[GOLD, INK, (SKY, box(4, 6, 100, 96, 16), 0), (GOLD, disc(76, 32, 13), -40), (VIOLET, "M4 84L38 30L72 84V90H4Z", 60), (CREAM, "M38 30L52 52L44 58L38 50L31 58L24 52Z", 90), (FOREST, "M4 80C28 66 50 74 66 82S92 88 104 78V86A16 16 0 0 1 88 102H20A16 16 0 0 1 4 86Z", 10)],
    maps=[CREAM, NAVY, (LEAF, "M4 34L36 22V92L4 104Z", 70), (CREAM, "M36 22L70 34V104L36 92Z", 0), (SKY, "M70 34L104 22V92L70 104Z", 110), (GOLD, "M10 84C28 70 40 86 54 80S84 74 98 58", 6, "line"), (RED, "M54 74C46 58 32 48 32 28A22 22 0 0 1 76 28C76 48 62 58 54 74Z", 90), (CREAM, disc(54, 27, 9), 0)],
    calendar=[SKY, NAVY, (CREAM, box(6, 12, 96, 90, 8), 0), (RED, "M6 40V20A8 8 0 0 1 14 12H94A8 8 0 0 1 102 20V40Z", 90), (GOLD, "M32 6V24M76 6V24", 9, "line"), (NAVY, "M28 61L38 55V91M56 63C58 52 77 53 76 65C75 74 62 80 56 90H79", 8, "line")],
    clock=[CREAM, NAVY, (GOLD, "M6 30A22 22 0 0 1 40 10Z", -40), (GOLD, "M102 30A22 22 0 0 0 68 10Z", 40), (RED, "M26 88L16 102M82 88L92 102", 9, "line"), (RED, disc(54, 56, 43), 90), (CREAM, disc(54, 56, 32), 0), (NAVY, "M54 34V57L70 66", 7, "line"), (GOLD, disc(54, 56, 5), 0)],
    music=[GOLD, NAVY, (VIOLET, "M30 10L104 0V24L30 36Z", 80), (VIOLET, "M36 28V88M98 18V78", 12, "line"), (PINK, egg(22, 90, 20, 16), 30), (PINK, egg(84, 80, 20, 16), 30)],
    weather=[SKY, "#2F69AE", (GOLD, "M72 2V12M100 12L93 19M108 42H100M44 12L51 19", 7, "line"), (GOLD, disc(72, 42, 23), -40), (CREAM, "M24 82A20 20 0 0 1 22 43A25 25 0 0 1 68 38A22 22 0 0 1 80 82Z", 0), (CREAM, "M30 90L25 102M52 90L47 102M74 90L69 102", 7, "line")],
    settings=[SKY, INK, (ORANGE, cog(54, 54, 50, 38, 8, .44, .64), 0), (GOLD, disc(54, 54, 28), 7, "line"), (NAVY, disc(54, 54, 17), 45), (CREAM, disc(54, 54, 6), 0)],
    store=[LEAF, INK, (CREAM, box(12, 40, 84, 62), 90), (BROWN, box(20, 58, 26, 44, 2), 90), (GOLD, disc(39, 80, 2.6), 0), (SEA, box(54, 58, 34, 26, 2), -45), *[(RED if i % 2 == 0 else CREAM, f"M{4 + i * 20} 6H{24 + i * 20}V38A10 10 0 0 1 {4 + i * 20} 38Z", 90 if i % 2 == 0 else 0) for i in range(5)]],
    health=[PINK, NAVY, (RED, "M54 100C36 84 4 64 4 34C4 6 42 2 54 26C66 2 104 6 104 34C104 64 72 84 54 100Z", -45), (CREAM, "M14 52H34L44 34L58 70L68 52H94", 7.5, "line")],
    food=[CREAM, FOREST, (GOLD, "M6 46C6 -2 102 -2 102 46Z", 0), (LEAF, "M2 46H106V56C98 66 92 52 84 58S66 66 56 58S36 66 26 58S8 64 2 56Z", 90), (RED, box(8, 58, 92, 11, 4), 0), (BROWN, box(4, 66, 100, 17, 8), 90), (GOLD, "M6 82H102V88A14 14 0 0 1 88 102H20A14 14 0 0 1 6 88Z", 0), (CREAM, "M34 24L40 22M56 16H62M74 26L80 29M50 34H56", 4.6, "line")],
    home=[GOLD, FOREST, (BROWN, box(76, 10, 14, 34), 0), (CREAM, box(16, 46, 76, 56), 0), (RED, "M2 54L54 6L106 54Z", 65), (SEA, "M43 102V78A11 11 0 0 1 65 78V102Z", 90), (GOLD, box(23, 64, 14, 15), -40), (GOLD, box(71, 64, 14, 15), -40), (LEAF, "M4 104C4 92 20 90 26 96C34 92 40 98 40 104ZM104 104C104 92 88 90 82 96C74 92 68 98 68 104Z", 90)],
    pets=[SKY, NAVY, (CREAM, "M54 12C82 12 90 34 90 56C90 86 74 102 54 102S18 86 18 56C18 34 26 12 54 12Z", 90), (ORANGE, "M54 12C82 12 90 34 90 56C90 62 89 68 87 73C72 74 64 60 62 44Z", 60), (BROWN, "M30 14C10 12 0 36 6 62C10 74 24 72 28 58Z", 80), (BROWN, "M78 14C98 12 108 36 102 62C98 74 84 72 80 58Z", 100), (INK, disc(38, 50, 6.5), 0), (INK, disc(70, 50, 6.5), 0), (PINK, "M46 80H62V90A8 8 0 0 1 46 90Z", 90), (INK, "M42 62H66C66 72 58 76 54 76S42 72 42 62Z", 0), (INK, "M54 74V81M38 80C46 84 62 84 70 80", 4, "line")],
    video=[GOLD, INK, (INK, box(2, 12, 104, 84, 8), 0), (SKY, box(24, 20, 60, 68, 4), 90), (RED, "M40 34L72 54L40 74Z", 0), *[(CREAM, box(x, y, 9, 10, 2), 90) for x in (9, 90) for y in (21, 40, 59, 78)]],
    browser=[SKY, NAVY, (CREAM, box(2, 8, 104, 92, 8), 0), (RED, "M2 32V16A8 8 0 0 1 10 8H98A8 8 0 0 1 106 16V32Z", 90), *[(c, disc(x, 20, 4.6), 0) for x, c in ((14, GOLD), (27, CREAM), (40, LEAF))], (SEA, disc(54, 66, 25), -45), (CREAM, "M30 66H78M54 42C40 54 40 78 54 90C68 78 68 54 54 42", 4, "line")],
    files=[CREAM, NAVY, (ORANGE, "M4 24A8 8 0 0 1 12 16H40L50 28H96A8 8 0 0 1 104 36V60H4Z", 90), (SKY, box(18, 34, 72, 40), 0), (GOLD, "M4 50H104V88A8 8 0 0 1 96 96H12A8 8 0 0 1 4 88Z", 0), (RED, box(36, 66, 36, 14, 3), 90)],
    notes=[SKY, NAVY, (GOLD, box(8, 10, 84, 94, 6), 0), (RED, "M8 32V16A6 6 0 0 1 14 10H86A6 6 0 0 1 92 16V32Z", 90), (BROWN, "M24 48H74M24 64H62M24 80H50", 6, "line"), (SEA, "M96 40L108 52L74 88L60 92L63 77Z", 45), (CREAM, "M63 77L74 88L60 92Z", -45)],
    calculator=[ORANGE, INK, (NAVY, box(14, 2, 80, 104, 10), 0), (LEAF, box(24, 12, 60, 22, 3), 90), *[(RED if i == 11 else GOLD if i % 3 == 2 else CREAM, box(24 + i % 3 * 22, 42 + i // 3 * 15, 16, 10, 3), 0 if i % 2 else 90) for i in range(12)]],
    games=[CREAM, NAVY, (VIOLET, "M8 70H100V92A10 10 0 0 1 90 102H18A10 10 0 0 1 8 92Z", 0), (INK, "M44 72V40", 10, "line"), (RED, disc(44, 23, 21), -45), (CREAM, disc(37, 16, 5), 0), (GOLD, disc(78, 86, 8.5), -40), (BROWN, box(24, 64, 40, 12, 5), 90)],
    contacts=[SKY, NAVY, *[(GOLD, box(2, y, 18, 11, 4), 0) for y in (16, 48, 80)], (RED, box(12, 2, 90, 104, 8), 0), (CREAM, disc(58, 54, 34), 90), (SEA, "M34 77A24 22 0 0 1 82 77A34 34 0 0 1 34 77Z", 0), (BROWN, disc(58, 42, 12.5), 45)],
    wallet=[GOLD, FOREST, (LEAF, "M16 34L82 6L94 34Z", -20), (BROWN, box(2, 28, 100, 74, 10), 0), (ORANGE, "M106 50H74A15 15 0 0 0 74 80H106Z", 90), (CREAM, disc(78, 65, 6), 0), (GOLD, "M12 38H90", 4, "line")],
    bank=[CREAM, NAVY, (GOLD, "M2 40L54 4L106 40Z", 0), (SEA, disc(54, 27, 8), 90), *[(CREAM, box(x, 42, 14, 40), 90) for x in (12, 35, 59, 82)], (RED, box(2, 84, 104, 18, 3), 0)],
    shopping=[PINK, NAVY, (BROWN, "M32 40V28A22 22 0 0 1 76 28V40", 8, "line"), (SEA, "M10 34H98L104 104H4Z", 90), (CREAM, petals(54, 68, 17, 5, 5), 0), (GOLD, disc(54, 68, 7), -40)],
    flights=[ORANGE, NAVY, (SKY, turned("M46 38V62L2 82V66Z", 45), -20), (SKY, turned("M62 38V62L106 82V66Z", 45), -70), (RED, turned("M48 80L28 98V108H80V98L60 80Z", 45), -45), (CREAM, turned("M43 102V20A11 18 0 0 1 65 20V102Z", 45), 45), (NAVY, turned("M54 38V70", 45), 5, "line"), (NAVY, turned(disc(54, 20, 5.5), 45), 0)],
    travel=[SKY, NAVY, (INK, "M40 16A14 14 0 0 1 68 16", 7, "line"), (BROWN, box(4, 58, 18, 38, 7), 0), (BROWN, box(86, 58, 18, 38, 7), 0), (ORANGE, "M16 44A38 34 0 0 1 92 44V96A10 10 0 0 1 82 106H26A10 10 0 0 1 16 96Z", 90), (GOLD, "M16 48V42A38 32 0 0 1 92 42V48Z", 0), (RED, box(28, 62, 52, 34, 6), 0), (CREAM, "M34 73H74", 4.4, "line"), (CREAM, disc(54, 27, 7), 0)],
    car=[GOLD, NAVY, (SEA, "M2 58A10 10 0 0 1 12 48L20 46L34 20H74L92 46L98 48A10 10 0 0 1 106 58V84H2Z", 0), (SKY, "M31 46L41 28H51V46ZM58 46V28H69L80 46Z", 90), (CREAM, "M6 64H102", 5, "line"), (INK, disc(28, 84, 17), 0), (INK, disc(80, 84, 17), 0), (CREAM, disc(28, 84, 7.5), 45), (CREAM, disc(80, 84, 7.5), 45)],
    train=[PINK, NAVY, (SKY, "M34 22L26 4H54L46 22Z", 0), (NAVY, box(6, 40, 66, 34, 8), 0), (INK, box(16, 20, 18, 22), 90), (GOLD, disc(52, 36, 10), -40), (RED, box(62, 16, 40, 60, 3), 90), (CREAM, box(72, 26, 20, 20, 2), 0), (GOLD, "M4 78H104", 7, "line"), *[(ORANGE, disc(x, 90, 13), 45) for x in (22, 52, 84)], *[(CREAM, disc(x, 90, 4.5), 0) for x in (22, 52, 84)]],
    fitness=[GOLD, INK, (INK, "M36 46L30 24A16 16 0 0 1 46 7H62A16 16 0 0 1 78 24L72 46", 12, "line"), (RED, "M54 36C82 36 96 54 96 72C96 88 88 98 78 104H30C20 98 12 88 12 72C12 54 26 36 54 36Z", -45), (CREAM, disc(54, 70, 18), 0), (NAVY, star(54, 71, 14, 6.5), 90)],
    news=[ORANGE, NAVY, (SKY, box(84, 24, 22, 78, 5), 90), (CREAM, box(2, 6, 88, 96, 5), 0), (NAVY, box(12, 16, 68, 15, 2), 90), (RED, box(12, 42, 32, 30, 2), -45), (NAVY, "M54 45H78M54 57H78M54 69H78M14 85H78", 5, "line")],
    books=[SKY, NAVY, (RED, "M2 24H106V98H2Z", 90), (CREAM, "M54 26C42 14 24 12 8 14V86C24 84 42 86 54 96Z", 8), (CREAM, "M54 26C66 14 84 12 100 14V86C84 84 66 86 54 96Z", -8), (NAVY, "M20 34C28 33 36 35 42 38M20 50C28 49 36 51 42 54M66 38C72 35 80 33 88 34M66 54C72 51 80 49 88 50", 5, "line"), (GOLD, "M72 60L92 58V100L82 90L72 102Z", 90)],
    recorder=[PINK, NAVY, (GOLD, "M20 46V52A34 32 0 0 0 88 52V46M54 86V98", 8, "line"), (GOLD, box(30, 94, 48, 12, 5), 90), (RED, "M32 26A22 22 0 0 1 76 26V48A22 22 0 0 1 32 48Z", 90), (CREAM, "M32 40V26A22 22 0 0 1 76 26V40Z", 0), (NAVY, "M44 20H64M40 30H68", 4.4, "line")],
    podcasts=[SKY, NAVY, (INK, "M14 62V48A40 40 0 0 1 94 48V62", 12, "line"), (ORANGE, box(2, 54, 28, 46, 9), 0), (ORANGE, box(78, 54, 28, 46, 9), 0), (CREAM, "M12 66V88M96 66V88", 6, "line")],
    radio=[GOLD, NAVY, (INK, "M24 30V18A10 10 0 0 1 34 8H74A10 10 0 0 1 84 18V30", 8, "line"), (SEA, box(2, 28, 104, 70, 8), 0), (INK, disc(26, 71, 19), 45), (INK, disc(82, 71, 19), -45), (CREAM, disc(26, 71, 13), 5, "line"), (CREAM, disc(82, 71, 13), 5, "line"), (CREAM, box(12, 34, 84, 11, 3), 0), (RED, "M66 35V44", 5, "line"), (GOLD, box(48, 53, 12, 36, 3), 0)],
    tv=[SKY, NAVY, (INK, "M34 6L54 26L74 6M28 96L24 104M80 96L84 104", 7, "line"), (ORANGE, box(2, 24, 104, 74, 12), 0), (CREAM, box(11, 33, 68, 56, 10), 90), (SEA, box(17, 39, 56, 44, 7), 0), (PINK, "M36 50L58 61L36 73Z", 90), (BROWN, disc(92, 48, 6), 0), (BROWN, disc(92, 68, 6), 0)],
    translate=[GOLD, NAVY, (SEA, "M12 2H56A10 10 0 0 1 66 12V54A10 10 0 0 1 56 64H26L10 78V64A10 10 0 0 1 2 54V12A10 10 0 0 1 12 2Z", 0), (RED, "M52 40H96A10 10 0 0 1 106 50V92A10 10 0 0 1 98 101V108L88 102H52A10 10 0 0 1 42 92V50A10 10 0 0 1 52 40Z", 90), (CREAM, "M17 53L31 14L43 46M24 40H38", 6, "line"), (CREAM, "M74 48V56M53 62H95M85 62C81 78 71 88 54 94M63 62C67 78 77 88 94 94", 5.6, "line")],
    school=[SKY, INK, (RED, "M24 50H84V78C70 94 38 94 24 78Z", 90), (NAVY, "M54 12L108 40L54 68L0 40Z", 0), (GOLD, "M54 40L92 50V78", 6, "line"), (GOLD, "M84 76H100L104 100H80Z", 90)],
    drawing=[SKY, NAVY, (GOLD, "M50 10C82 10 100 30 100 56C100 78 82 74 72 78C60 83 72 104 50 104C22 104 2 82 2 57S20 10 50 10Z", 0), *[(c, disc(x, y, 9), a_) for x, y, c, a_ in ((24, 48, RED, 0), (42, 28, SEA, 45), (24, 74, VIOLET, 90), (46, 87, CREAM, 0))], (BROWN, "M54 66L92 22", 8, "line"), (INK, "M88 14L98 22L108 0Z", 45)],
    recipes=[GOLD, NAVY, (CREAM, "M22 62A24 24 0 0 1 22 14A34 26 0 0 1 86 14A24 24 0 0 1 86 62V80H22Z", 90), (RED, box(20, 78, 68, 24, 4), 0), (NAVY, "M40 48V68M54 44V68M68 48V68", 4.6, "line")],
    coffee=[PINK, NAVY, (SEA, "M80 48H88A14 14 0 0 1 88 78H78", 9, "line"), (SEA, "M8 36H82V84A16 16 0 0 1 66 100H24A16 16 0 0 1 8 84Z", 0), (BROWN, box(4, 30, 82, 12, 5), 90), (RED, "M45 88C36 81 28 75 28 66C28 57 40 55 45 63C50 55 62 57 62 66C62 75 54 81 45 88Z", 90), (CREAM, "M32 22C26 14 38 12 32 4M56 22C50 14 62 12 56 4", 6, "line")],
    tickets=[SKY, NAVY, (ORANGE, turned("M2 26H106V44A11 11 0 0 0 106 66V84H2V66A11 11 0 0 0 2 44Z", -14), 76), (CREAM, turned("M74 34V76", -14), 5, "line"), (RED, turned(star(38, 57, 23, 11), -14), 0)],
    flashlight=[PINK, NAVY, (GOLD, turned("M34 34L14 2H94L74 34Z", 45), 135), (SEA, turned("M32 34H76V46L66 60H42L32 46Z", 45), 45), (INK, turned(box(42, 60, 24, 46, 6), 45), 135), (RED, turned(disc(54, 76, 6), 45), 0)],
    compass=[CREAM, NAVY, (BROWN, box(44, 0, 20, 14, 5), 0), (GOLD, disc(54, 58, 48), 45), (SKY, disc(54, 58, 36), 0), (RED, turned("M54 24L66 56H42Z", 40), 40), (CREAM, turned("M54 88L66 56H42Z", 40), 130), (NAVY, disc(54, 57, 4.6), 0)],
    scanner=[LEAF, NAVY, (CREAM, "M20 10H66L88 32V98H20Z", 0), (SKY, "M66 10V32H88Z", 90), (NAVY, "M34 34H54M34 76H74M34 88H60", 5, "line"), (RED, "M4 56H104", 8, "line")],
    passwords=[SKY, NAVY, (INK, "M32 50V30A22 22 0 0 1 76 30V50", 11, "line"), (GOLD, box(12, 46, 84, 58, 10), 0), (NAVY, disc(54, 68, 9), 0), (NAVY, "M54 70V88", 8, "line")],
    security=[GOLD, NAVY, (SEA, "M54 4L102 18V54C102 80 80 96 54 106C28 96 6 80 6 54V18Z", 90), (SKY, "M54 4L102 18V54C102 80 80 96 54 106Z", 0), (CREAM, "M32 54L48 71L78 38", 10, "line")],
    assistant=[ORANGE, NAVY, (INK, "M54 26V14", 6, "line"), (RED, disc(54, 8, 7.5), 0), (GOLD, box(0, 48, 14, 28, 5), 90), (GOLD, box(94, 48, 14, 28, 5), 90), (SKY, box(10, 24, 88, 78, 16), 0), (NAVY, box(20, 38, 68, 32, 12), 90), (GOLD, disc(38, 54, 7), 0), (GOLD, disc(70, 54, 7), 0), (NAVY, "M40 85H68", 5.4, "line")],
    search=[GOLD, NAVY, (BROWN, "M72 72L98 98", 15, "line"), (SKY, disc(44, 44, 34), -45), (RED, disc(44, 44, 36), 11, "line"), (CREAM, "M26 42A19 19 0 0 1 42 26", 6, "line")],
    downloads=[SKY, NAVY, (VIOLET, "M2 64H24L34 84H74L84 64H106V104H2Z", 0), (CREAM, disc(90, 94, 4.5), 0), (LEAF, "M40 0H68V32H90L54 68L18 32H40Z", 90)],
    cloud=[GOLD, NAVY, (SKY, "M26 94A25 25 0 0 1 22 45A32 32 0 0 1 82 38A28 28 0 0 1 82 94Z", 0), (CREAM, "M54 42L78 66H63V86H45V66H30Z", 90)],
    people=[CREAM, NAVY, (LEAF, "M48 98A28 34 0 0 1 106 98Z", 0), (BROWN, disc(78, 42, 17), 45), (RED, "M2 104A35 40 0 0 1 74 104Z", 90), (GOLD, disc(38, 36, 21), -40)],
    plants=[PINK, FOREST, (LEAF, "M40 74V20A14 14 0 0 1 68 20V74Z", 90), (LEAF, "M22 28V44A10 10 0 0 0 32 54H44M86 20V36A10 10 0 0 1 76 46H64", 12, "line"), (CREAM, "M48 24V34M60 34V44M48 48V58", 4, "line"), (ORANGE, "M24 76H84L76 106H32Z", 0), (BROWN, box(18, 66, 72, 14, 4), 90), (PINK, petals(54, 8, 7, 2.4, 5), 0)],
    sleep=[SKY, NAVY, (GOLD, "M60 4A50 50 0 1 0 104 72A42 42 0 0 1 60 4Z", -40), (CREAM, "M72 20H90L74 42H92", 7, "line")],
    calm=[GOLD, NAVY, (SEA, box(6, 82, 96, 18, 9), 0), (PINK, "M54 88C24 88 6 66 2 40C30 42 50 58 54 88Z", 40), (PINK, "M54 88C84 88 102 66 106 40C78 42 58 58 54 88Z", -40), (VIOLET, "M54 88C30 66 32 32 54 4C76 32 78 66 54 88Z", 90), (GOLD, disc(54, 66, 8), -40)],
    sports=[LEAF, INK, (CREAM, disc(54, 54, 50), 0), (INK, "M54 36L71 48.500L64.500 69H43.500L37 48.500Z", 90), *[(INK, turned("M40 5H68L62 17L54 21L46 17Z", t), t) for t in range(0, 360, 72)], (INK, "".join(turned("M54 36V20", t) for t in range(0, 360, 72)), 4, "line")],
    work=[SKY, NAVY, (INK, "M36 28V18A8 8 0 0 1 44 10H64A8 8 0 0 1 72 18V28", 8, "line"), (BROWN, box(2, 26, 104, 76, 10), 0), (ORANGE, "M2 36A10 10 0 0 1 12 26H96A10 10 0 0 1 106 36V54L54 68L2 54Z", 90), (GOLD, box(44, 56, 20, 20, 4), 0)],
    gifts=[CREAM, NAVY, (GOLD, "M54 28C20 34 10 2 32 4C46 6 52 18 54 28Z", 40), (GOLD, "M54 28C88 34 98 2 76 4C62 6 56 18 54 28Z", -40), (SEA, box(10, 46, 88, 58, 3), 0), (RED, box(4, 28, 100, 20, 3), 90), (GOLD, box(46, 28, 16, 76), 0)],
    tasks=[PINK, NAVY, (BROWN, box(6, 12, 96, 94, 10), 0), (CREAM, box(17, 24, 74, 72, 3), 90), (GOLD, box(34, 2, 40, 20, 6), 0), (SEA, "M27 45L35 53L46 38M27 74L35 82L46 67", 6.4, "line"), (NAVY, "M58 47H81M58 76H81", 6, "line")],
    meetings=[LEAF, NAVY, (GOLD, "M74 46L106 26V84L74 64Z", 90), (VIOLET, box(2, 18, 78, 74, 12), 0), (CREAM, disc(41, 44, 13), 45), (CREAM, "M16 80A25 20 0 0 1 66 80Z", 90)])

STYLE = dict(name="Sewn On", halo=.95, has=tuple(THINGS), draw=draw)
