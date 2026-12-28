"""Poured Sweets: things poured from clear colored jelly. Light goes through them, so the side away from the light is the brighter and richer one, and a soft glow of their color lies on the ground below. A few air bubbles; some are sugared, some smooth."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit
from foil import blown, star

K = N / 108
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K
AWAY = (XS * .6 + YS * .8)                                   # grows with the way that the light has gone


def melt(m, r):
    """Nothing poured has a sharp corner."""
    return np.clip((soft(m, max(1, round(r * K / 2))) - .5) * r * K * 1.1 + .5, 0, 1) if r else m


def jelly(m, color, g, sugar, milk, wide=0):
    """One poured part: its color at each point. Deep where the light comes in, bright where it goes out."""
    on = m > .5; d = soft(edt(on) / K, 2); r = min(9., max(d.max(), 1)) if not wide else wide / 2; h = r * .5 * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) + (.62 * blown(on) if not wide else 0); q = -(slope(soft(h, 6 if not wide else 3)) @ LIGHT) * K
    c = rgb(color); sun = np.clip(min(c[0], c[1]) - c[2], 0, 1); deep = c ** (2 - .5 * sun) * (.66 + .30 * sun); rich = c ** .74; pale = 1 - (1 - c ** .55) * .60; u = AWAY[on]; lo, hi = np.percentile(u, (2, 98)); way = np.clip((AWAY - lo) / max(hi - lo, 1), 0, 1)
    if milk: deep, rich, pale = c * np.array([.86, .80, .82]), c, 1 - (1 - c) * .4
    thin = np.exp(-d / 2.2); core = np.exp(-(((way - .80) / .17) ** 2)) * np.clip(d / 7, 0, 1); t = .17 + .62 * way ** 1.25 + .56 * np.clip(-q, 0, 1.1) - .10 * np.clip(q, 0, 1) + .20 * thin + .24 * core + .035 * cloudy(3, 16); t = np.clip(t, 0, 1.15)[..., None]; a = np.where(t < .5, deep + (rich - deep) * t * 2, rich + (pale - rich) * np.clip(t - .5, 0, .65) * 1.55)
    for _ in range(0 if wide or milk else int(min(9, on.sum() / K / K / 330))):      # air
        ys, xs = np.nonzero(d > min(5.5, d.max() * .7)); i = g.integers(len(ys)); x, y, R = xs[i] / K, ys[i] / K, g.uniform(1.1, 2.5); e = np.hypot(XS - x, YS - y); side = ((XS - x) * .6 + (YS - y) * .8) / R; ringed = np.exp(-((e - R * .84) / (R * .26)) ** 2); a = a + (ringed * np.clip(side, 0, 1) * .55)[..., None] * (1 - a); a = a * (1 - ringed * np.clip(-side, 0, 1) * .40)[..., None]; a = a + (np.exp(-((XS - x + R * .3) ** 2 + (YS - y + R * .4) ** 2) / (R * .24) ** 2) * .7)[..., None] * (1 - a)
    if sugar:                                               # grains lie on it, and take the shine away
        n = cloudy(int(g.integers(99)), 1); s = np.clip((n - .15) * 1.5, 0, 1) * np.clip(d / 1.2, 0, 1); l = -(slope(n) @ LIGHT); a = a + (1 - a) * .13; a = a * (1 - .10 * np.clip(-l * 1.3, 0, 1) * (n > -.2))[..., None]; a = a + (1 - a) * (s * (.22 + .52 * np.clip(l * 1.4, 0, 1)))[..., None]; a = a + (1 - a) * (.10 * np.clip(q, 0, 1))[..., None]
    else:                                                   # wet and smooth: one soft light, and a thin one that has gone round inside
        a = a + (1 - a) * (step(.52, .92, soft(q, 3)) * np.clip((d - .9) / 1.2, 0, 1) * (.50 if not milk else .8))[..., None]; a = a + (1 - a) * (np.exp(-((d - 2.6) / 1.1) ** 2) * np.clip(-q, 0, 1) * .34)[..., None]
    return np.clip(a, 0, 1), pale


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); opt = [r[-1] if isinstance(r[-1], dict) else {} for r in rows]; masks, _, z = fit([(r[0], r[1], r[2] if len(r) > 2 and not isinstance(r[2], dict) else 0) for r in rows], .4, 95)
    a, whole, light = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32), np.zeros((N, N, 3), np.float32)
    base = np.zeros((N, N), np.float32)
    for r, o, m in zip(rows, opt, masks):
        w = r[2] * z if len(r) > 2 and not isinstance(r[2], dict) else 0; m = melt(m, o.get("melt", 0 if w else 5)); c, pale = jelly(m, r[0], g, o.get("sugar"), o.get("milk"), w)
        if whole.max() > 0:                                 # what lies on another jelly glows into it, and lets a little of it through
            v = np.zeros((N, N), np.float32); s = int(1.1 * K); v[s:, s * 3 // 4:] = m[:-s, :-(s * 3 // 4)]; v = soft(v, 5) * (1 - m) * whole; a = a * (1 - .40 * v[..., None] * (1 - pale * .55)); f = o.get('clear', .05 if o.get('milk') else .16 if w else .30) * whole[..., None]; c = c * (1 - f) + (a * .75 + pale * .25) * f
        a = a * (1 - m[..., None]) + c * m[..., None]; light = light * (1 - m[..., None]) + pale * m[..., None]; whole = np.maximum(whole, m); base = base * (1 - m) + m * (o['rim'] if 'rim' in o else 0 if r[0] == CHERRY else .25 if r[0] in (GRAPE, COLA, BERRY) else 1)
    e = soft(edt(whole > .5) / K, 1); rim = (base * np.exp(-(e / 1.5) ** 2) * (whole > .02))[..., None]; a = a * (1 - rim) + a ** 2.4 * .62 * rim      # at its very edge pale jelly turns the light away
    for _ in range(3):                                      # the outline keeps the color of its neighbor
        for v in ((0, 1), (0, -1), (1, 0), (-1, 0)): e = (whole < .5) & (a.sum(-1) < np.roll(a.sum(-1), v, (0, 1))) & (np.roll(whole, v, (0, 1)) > .02); a[e] = np.roll(a, v, (0, 1))[e]
    x, y = int(2.2 * K), int(3.2 * K); near = np.zeros((N, N, 4), np.float32); near[y:, x:, :3], near[y:, x:, 3] = (light * whole[..., None])[:-y, :-x], whole[:-y, :-x]
    near = np.stack([soft(near[..., i], 8) for i in range(4)], -1); glow = near[..., :3] / np.maximum(near[..., 3:], 1e-3); f = .92 * near[..., 3] ** 1.15 * step(0, 3 * K, np.minimum.reduce([XS, YS, 108 - XS, 108 - YS]) * K); glow = np.clip(glow, 0, 1) ** 1.9
    alpha = whole + f * (1 - whole); out = (a * whole[..., None] + glow * (f * (1 - whole))[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


CHERRY, ROSE, ORANGE, LEMON, LIME, MINT, SKY, BERRY, GRAPE, COLA, MILK = "#EE2F45", "#FB6F9C", "#FF8426", "#FFC928", "#7FCB35", "#22BFA0", "#35AEF2", "#3F63DE", "#9A4FD6", "#A4552A", "#FFF3EA"
S, W, T = dict(sugar=1), dict(milk=1), dict(milk=1, melt=2)

# color, shape; a poured line has its width; then: sugar, milk (a white foam sweet), clear (how much of what lies below shines through), rim (how deep its edge is), melt (how round the corners are)
THINGS = dict(
    phone=[(LIME, "M20 46H88L104 94A8 8 0 0 1 96 104H12A8 8 0 0 1 4 94Z"), (LIME, "M4 38C2 12 26 4 54 4S106 12 104 38C104 44 80 46 78 36C76 28 70 28 54 28S32 28 30 36C28 46 4 44 4 38Z"), (MILK, disc(54, 72, 21), W), *[(CHERRY, disc(54 + 12 * math.cos(t), 72 + 12 * math.sin(t), 4.4), dict(melt=0)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]],
    messages=[(SKY, "M22 4H86A18 18 0 0 1 104 22V60A18 18 0 0 1 86 78H56L30 104V78H22A18 18 0 0 1 4 60V22A18 18 0 0 1 22 4Z", S), *[(c, disc(x, 41, 9), dict(clear=.06)) for c, x in ((MILK, 28), (LEMON, 54), (ROSE, 80))]],
    mail=[(ORANGE, box(2, 16, 104, 78, 10)), (LEMON, "M4 24C4 18 8 16 12 16H96C100 16 104 18 104 24L62 60C57 64 51 64 46 60Z", S), (CHERRY, "M54 78C42 69 37 64 37 56C37 47 49 46 54 54C59 46 71 47 71 56C71 64 66 69 54 78Z", dict(melt=2, clear=.08))],
    camera=[(GRAPE, "M32 24L40 8H68L76 24H94A12 12 0 0 1 106 36V86A12 12 0 0 1 94 98H14A12 12 0 0 1 2 86V36A12 12 0 0 1 14 24Z"), (MILK, disc(54, 60, 29), W), (SKY, disc(54, 60, 20)), (LEMON, disc(90, 39, 6.5), dict(clear=.05))],
    photos=[(ROSE, box(8, 2, 92, 104, 9), S), (SKY, box(18, 12, 72, 66, 5), dict(melt=2)), (LIME, "M18 78V62L38 42L54 58L66 48L90 68V78Z", dict(melt=3)), (LEMON, disc(72, 30, 8.5), dict(clear=.05))],
    maps=[(LIME, egg(54, 88, 46, 17), S), (CHERRY, "M54 94C44 74 20 62 20 36A34 34 0 0 1 88 36C88 62 64 74 54 94Z"), (MILK, disc(54, 36, 14), W)],
    calendar=[(SKY, box(4, 12, 100, 94, 14)), (CHERRY, "M4 42V26A14 14 0 0 1 18 12H90A14 14 0 0 1 104 26V42Z", dict(melt=3)), (LEMON, "M32 5V24M76 5V24", 10), *[(c, box(x, y, 18, 18, 6), *o) for c, x, y, o in ((MILK, 17, 51, [W]), (MILK, 45, 51, [W]), (MILK, 73, 51, [W]), (MILK, 17, 77, [W]), (LEMON, 45, 77, [dict(clear=.05)]), (MILK, 73, 77, [W]))]],
    clock=[(ORANGE, "M28 92L16 104M80 92L92 104", 11), (LEMON, turned("M32 18A22 20 0 0 1 76 18Z", -40), S), (LEMON, turned("M32 18A22 20 0 0 1 76 18Z", 40), S), (MINT, disc(54, 60, 43)), (MILK, disc(54, 60, 30), W), (BERRY, "M54 42V60L68 68", 7.4)],
    music=[(GRAPE, "M34 18L98 4V28L34 42Z", dict(melt=4)), (GRAPE, "M39 24V86M93 14V74", 11), (ROSE, egg(25, 88, 22, 17), dict(sugar=1, rim=.4)), (ROSE, egg(79, 76, 22, 17), dict(sugar=1, rim=.4))],
    weather=[(LEMON, disc(74, 32, 27), S), (SKY, "M24 74A22 22 0 0 1 20 31A28 28 0 0 1 72 27A24 24 0 0 1 86 74Z"), *[(BERRY, f"M{x} {y}C{x + 11} {y + 14} {x + 9} {y + 24} {x} {y + 24}S{x - 11} {y + 14} {x} {y}Z", dict(melt=1)) for x, y in ((28, 80), (54, 82), (80, 80))]],
    settings=[(MINT, cog(54, 54, 53, 39, 7, .5, .66)), (MILK, disc(54, 54, 23), W), (ORANGE, disc(54, 54, 13))],
    store=[(LEMON, box(10, 36, 88, 68, 7)), (COLA, "M22 104V74A13 13 0 0 1 48 74V104Z", dict(melt=2)), (SKY, box(57, 58, 31, 26, 5), dict(melt=2)), *[((CHERRY, MILK)[i % 2], f"M{2 + i * 20.8:.1f} 6H{22.8 + i * 20.8:.1f}V38A10.4 11 0 0 1 {2 + i * 20.8:.1f} 38Z", dict(melt=3, milk=i % 2, sugar=1 - i % 2)) for i in range(5)]],
    health=[(CHERRY, "M54 102C36 86 2 64 2 34C2 4 42 0 54 26C66 0 106 4 106 34C106 64 72 86 54 102Z"), (MILK, "M18 50H36L45 34L59 68L69 50H90", 8, W)],
    food=[(LIME, "M30 62C32 38 44 18 66 8M80 58C80 38 76 22 66 8", 7), (LIME, "M66 8C78 -4 98 0 104 14C92 24 74 22 66 8Z", S), (CHERRY, disc(28, 78, 25)), (CHERRY, disc(81, 76, 25))],
    home=[(COLA, box(74, 8, 16, 34, 4), dict(melt=2)), (ROSE, box(15, 42, 78, 62, 8)), (GRAPE, "M2 52L47 8C51 4 57 4 61 8L106 52C108 60 100 62 96 60H12C8 62 0 60 2 52Z", S), (LEMON, "M42 104V80A12 12 0 0 1 66 80V104Z", dict(melt=2))],
    video=[(GRAPE, box(6, 2, 96, 104, 10)), *[(MILK, box(x, y, 11, 12, 3.5), T) for x in (12, 85) for y in (10, 35, 60, 85)], (LEMON, "M39 28L78 54L39 80Z", dict(melt=6, clear=.08))],
    browser=[(ORANGE, turned("M54 38C94 38 112 46 112 54S94 70 54 70S-4 62 -4 54S14 38 54 38ZM54 47C24 47 10 50 10 54S24 61 54 61S98 58 98 54S84 47 54 47Z", -22), dict(melt=1)), (SKY, disc(54, 54, 35)), (ORANGE, turned("M-2 56C4 65 26 70 54 70S104 65 110 56C102 60 84 61.5 54 61.5S6 60 -2 56Z", -22), dict(melt=1))],
    files=[(ORANGE, "M4 18A8 8 0 0 1 12 10H40L52 24H96A8 8 0 0 1 104 32V90A8 8 0 0 1 96 98H12A8 8 0 0 1 4 90Z"), (LEMON, "M4 46A8 8 0 0 1 12 38H96A8 8 0 0 1 104 46V90A8 8 0 0 1 96 98H12A8 8 0 0 1 4 90Z", S), (MILK, box(36, 60, 36, 15, 5), T)],
    notes=[(LEMON, box(10, 10, 82, 94, 9), S), (CHERRY, "M28 3V20M51 3V20M74 3V20", 9), (COLA, "M26 42H76M26 58H76M26 74H56", 7), (MINT, "M100 44L66 94", 13)],
    calculator=[(ORANGE, box(12, 2, 84, 104, 13), dict(rim=.82)), (MILK, box(23, 13, 62, 24, 6), T), *[(c, disc(x, y, 8), dict(melt=0, clear=.1)) for c, x, y in ((GRAPE, 32, 54), (GRAPE, 54, 54), (LIME, 76, 54), (GRAPE, 32, 73), (GRAPE, 54, 73), (LIME, 76, 73), (GRAPE, 32, 92), (GRAPE, 54, 92), (CHERRY, 76, 92))]],
    games=[(BERRY, turned(box(38, 30, 66, 66, 13), 14)), (CHERRY, turned(box(4, 8, 68, 68, 13), -12)), *[(MILK, turned(disc(x, y, 6.6), -12), dict(milk=1, melt=0)) for x, y in ((21, 25), (55, 25), (38, 42), (21, 59), (55, 59))], *[(MILK, turned(disc(x, y, 5.6), 14), dict(milk=1, melt=0)) for x, y in ((90, 47), (90, 82))]],
    contacts=[*[(c, box(84, y, 20, 24, 6)) for c, y in ((CHERRY, 14), (LEMON, 42), (LIME, 70))], (BERRY, box(6, 2, 86, 104, 11)), (SKY, "M22 84A27 29 0 0 1 76 84Z", dict(melt=4, clear=.1)), (SKY, disc(49, 37, 15), dict(clear=.1))],
    wallet=[(LEMON, turned(box(24, 6, 76, 52, 8), 12)), (CHERRY, turned(box(14, 14, 78, 52, 8), -8)), (MINT, box(4, 36, 94, 66, 14)), (LEMON, disc(82, 69, 10), dict(clear=.1))],
    bank=[(LEMON, "M4 62A40 13 0 0 1 84 62V90A40 13 0 0 1 4 90Z"), (LEMON, "M4 62A40 13 0 0 1 84 62A40 13 0 0 1 4 62Z", dict(sugar=1, melt=1)), (ORANGE, "M20 36A40 13 0 0 1 100 36V54A40 13 0 0 1 20 54Z", dict(clear=.42)), (ORANGE, "M20 36A40 13 0 0 1 100 36A40 13 0 0 1 20 36Z", dict(sugar=1, melt=1)), (LEMON, "M8 14A40 13 0 0 1 88 14V28A40 13 0 0 1 8 28Z", dict(clear=.42)), (LEMON, "M8 14A40 13 0 0 1 88 14A40 13 0 0 1 8 14Z", dict(sugar=1, melt=1))],
    shopping=[(ORANGE, "M22 46L42 6M86 46L66 6", 9), (LIME, "M12 52H96L88 96A9 9 0 0 1 79 104H29A9 9 0 0 1 20 96Z"), (GRAPE, box(1, 38, 106, 18, 9)), (MILK, "M36 66L39 92M54 66V92M72 66L69 92", 7, W)],
    flights=[(SKY, turned("M46 40L4 66C0 70 2 78 8 76L46 66V88L34 97C31 100 32 106 37 105L54 101L71 105C76 106 77 100 74 97L62 88V66L100 76C106 78 108 70 104 66L62 40V14C62 -2 46 -2 46 14Z", 42), dict(melt=4)), (CHERRY, turned("M46 88L34 97C31 100 32 106 37 105L54 101L71 105C76 106 77 100 74 97L62 88Z", 42), dict(melt=2, clear=.1)), (BERRY, turned("M54 12V26", 42), 7)],
    travel=[(COLA, "M54 6V84", 7), (ORANGE, "M60 8C84 26 96 48 98 72H60Z", dict(melt=4)), (LEMON, "M48 20C40 44 26 62 8 72H48Z", dict(melt=4, sugar=1)), (CHERRY, "M4 80H104C100 98 90 106 78 106H30C18 106 8 98 4 80Z")],
    car=[(BERRY, disc(28, 86, 15)), (BERRY, disc(80, 86, 15)), (LEMON, "M8 24A14 14 0 0 1 22 10H74C92 10 104 28 104 50V76A10 10 0 0 1 94 86H14A10 10 0 0 1 4 76V30Z"), (SKY, "M16 26H38V48H16ZM46 26H72V48H46Z", dict(melt=4, clear=.12)), (SKY, "M80 26C90 30 94 38 95 48H80Z", dict(melt=3, clear=.12)), (CHERRY, "M10 64H98", 8), *[(MILK, disc(x, 86, 6), dict(milk=1, melt=0)) for x in (28, 80)]],
    train=[(COLA, "M32 92L20 105M76 92L88 105", 9), (CHERRY, "M14 34A28 30 0 0 1 42 4H66A28 30 0 0 1 94 34V80A14 14 0 0 1 80 94H28A14 14 0 0 1 14 80Z"), (SKY, "M26 28H50V52H26ZM58 28H82V52H58Z", dict(melt=5, clear=.1)), (LEMON, disc(31, 73, 8), dict(clear=.1)), (LEMON, disc(77, 73, 8), dict(clear=.1)), (MILK, "M46 14H62", 7, W)],
    fitness=[(LEMON, "M20 54H88", 13), (BERRY, box(24, 20, 17, 68, 8)), (BERRY, box(67, 20, 17, 68, 8)), (ROSE, box(6, 32, 17, 44, 8), S), (ROSE, box(85, 32, 17, 44, 8), S)],
    news=[(LIME, "M78 34H96A10 10 0 0 1 106 44V88A12 12 0 0 1 82 88Z"), (SKY, "M2 14A8 8 0 0 1 10 6H78A8 8 0 0 1 86 14V90A12 12 0 0 0 96 100H14A12 12 0 0 1 2 88Z"), (BERRY, "M16 22H72", 11), (ORANGE, box(14, 38, 28, 30, 5), dict(melt=2, clear=.06)), (MILK, "M53 42H72M53 54H72M53 66H72M16 82H72", 6, W)],
    books=[(COLA, "M2 26H106V96H2Z"), (LEMON, "M54 28C40 14 22 12 8 16V84C24 80 40 82 54 94Z", dict(melt=3)), (ORANGE, "M54 28C68 14 86 12 100 16V84C84 80 68 82 54 94Z", dict(melt=3)), (CHERRY, "M74 14H88V50L81 43L74 50Z", dict(melt=1))],
    recorder=[(GRAPE, box(2, 18, 104, 74, 11)), (ORANGE, box(14, 28, 80, 36, 9), dict(clear=.15)), *[(MILK, ring(x, 46, 12), dict(milk=1, melt=0)) for x in (34, 74)], (LIME, "M30 92L36 74H72L78 92Z", dict(melt=3, clear=.1))],
    podcasts=[(MINT, "M18 46V54A36 36 0 0 0 90 54V46M54 90V102M34 103H74", 9), (ROSE, box(32, 2, 44, 76, 22)), (GRAPE, "M44 24H64M44 38H64M44 52H64", 6)],
    radio=[(CHERRY, "M34 24V14A10 10 0 0 1 44 4H64A10 10 0 0 1 74 14V24", 8), (MINT, box(2, 22, 104, 80, 24)), (ORANGE, disc(36, 62, 23), dict(sugar=1, clear=.04)), (MILK, "M70 46H92", 9, W), (CHERRY, disc(73, 72, 8), dict(clear=.1)), (LEMON, disc(93, 72, 6), dict(clear=.1))],
    tv=[(LIME, "M34 4L52 26L74 4M28 96L22 106M80 96L86 106", 8), (ORANGE, box(2, 24, 104, 74, 16)), (SKY, box(13, 35, 66, 52, 12), dict(clear=.12)), (CHERRY, disc(92, 48, 6.5), dict(clear=.1)), (LIME, disc(92, 68, 6.5), dict(clear=.1))],
    translate=[(SKY, disc(36, 38, 36)), (CHERRY, disc(72, 70, 36), dict(clear=.36)), (MILK, "M22 54L36 20L50 54M27 43H45", 7.4, W), (MILK, "M74 49V56M55 61H93M86 61C82 76 74 84 60 91M62 61C66 76 74 84 88 91", 6.4, W)],
    school=[(ORANGE, disc(54, 12, 11)), (LEMON, "M54 12C82 12 88 34 90 58C91 72 96 78 104 86H4C12 78 17 72 18 58C20 34 26 12 54 12Z"), (CHERRY, box(1, 76, 106, 15, 7.5)), (GRAPE, disc(54, 97, 10)), (ORANGE, "M26 60H82", 8)],
    drawing=[(SKY, "M6 98C22 74 30 104 46 92S74 82 100 98", 10), (ORANGE, turned("M40 -2H68V74H40Z", 45), dict(melt=2)), (LEMON, turned("M50 -2H58V74H50Z", 45), dict(melt=1, clear=.05)), (CHERRY, turned("M40 -10A8 8 0 0 1 48 -18H60A8 8 0 0 1 68 -10V2H40Z", 45)), (MILK, turned("M40 72H68L54 104Z", 45), dict(milk=1, melt=3)), (COLA, turned("M49 92H59L54 104Z", 45), dict(melt=1, clear=0))],
    recipes=[(COLA, turned("M48 82H60V120H48Z", -45), dict(melt=5)), (BERRY, disc(44, 44, 43)), (MILK, "M22 34C24 16 44 12 56 20C72 18 78 36 70 48C74 66 54 74 44 66C28 74 10 56 22 34Z", W), (ORANGE, disc(47, 43, 13.5), dict(clear=0))],
    coffee=[(ORANGE, "M76 48H88A14 14 0 0 1 88 80H76", 10), (COLA, "M8 36H82V80A24 24 0 0 1 58 104H32A24 24 0 0 1 8 80Z"), (MILK, "M8 36A37 9 0 0 1 82 36A37 9 0 0 1 8 36Z", T), (SKY, "M34 20C26 14 40 8 33 2M56 20C48 14 62 8 55 2", 6.4)],
    tickets=[(ORANGE, turned("M4 30H104V44A10 10 0 0 0 104 64V78H4V64A10 10 0 0 0 4 44Z", 22), dict(melt=3)), (GRAPE, turned("M4 30H104V44A10 10 0 0 0 104 64V78H4V64A10 10 0 0 0 4 44Z", -16), dict(melt=3, clear=.38)), (LEMON, turned(star(44, 54, 17, 8), -16), dict(melt=3, clear=.05)), (MILK, turned("M80 38V42M80 52V56M80 66V70", -16), 6, W)],
    flashlight=[(LEMON, "M54 2A37 37 0 0 1 76 68C71 73 70 77 70 82H38C38 77 37 73 32 68A37 37 0 0 1 54 2Z"), (CHERRY, "M46 78V54L38 42M62 78V54L70 42M46 54H62", 5.6), (SKY, box(35, 78, 38, 12, 6)), (SKY, box(39, 91, 30, 13, 6))],
    compass=[(GRAPE, ring(54, 12, 11), dict(melt=0)), (GRAPE, disc(54, 62, 45)), (MILK, disc(54, 62, 32), W), (CHERRY, "M54 30L65 62H43Z", dict(melt=2)), (SKY, "M54 94L65 62H43Z", dict(melt=2))],
    scanner=[(MINT, "M14 2H66L94 30V98A8 8 0 0 1 86 106H22A8 8 0 0 1 14 98Z"), (LEMON, "M66 2L94 30H74A8 8 0 0 1 66 22Z", dict(melt=2, clear=.1)), (MILK, "M30 34H54M30 82H78", 7, W), (CHERRY, box(0, 50, 108, 14, 7), dict(clear=.2))],
    passwords=[(SKY, "M28 54V34A26 26 0 0 1 80 34V54", 13), (ORANGE, box(10, 46, 88, 60, 14)), (GRAPE, "M54 62A9 9 0 0 1 59 78L62 92H46L49 78A9 9 0 0 1 54 62Z", dict(melt=1, clear=.08))],
    security=[(LIME, "M54 2L100 18V52C100 80 78 97 54 106C30 97 8 80 8 52V18Z"), (MINT, "M54 2L100 18V52C100 80 78 97 54 106Z", dict(melt=2, clear=.15)), (MILK, "M34 54L49 69L76 38", 11, W)],
    assistant=[(LEMON, disc(54, 18, 9)), (CHERRY, "M8 80A46 54 0 0 1 100 80Z"), (GRAPE, box(1, 80, 106, 18, 9))],
    search=[(CHERRY, "M70 70L96 96", 17), (CHERRY, disc(44, 44, 43)), (SKY, disc(44, 44, 30), dict(clear=.08))],
    downloads=[(BERRY, "M40 2H68V36H92L54 78L16 36H40Z"), (LIME, box(4, 88, 100, 17, 8.5), S)],
    cloud=[(GRAPE, "M48 62A22 22 0 0 1 46 20A28 28 0 0 1 94 22A21 21 0 0 1 90 62Z"), (SKY, "M22 98A22 22 0 0 1 18 55A29 29 0 0 1 70 48A25 25 0 0 1 82 98Z", dict(clear=.40)), (MILK, "M50 88V64M38 74L50 62L62 74", 7.4, W)],
    people=[(LEMON, disc(74, 30, 18)), (LEMON, "M42 102A32 48 0 0 1 106 102Z"), (CHERRY, disc(38, 26, 21), dict(clear=.4)), (CHERRY, "M2 104A36 52 0 0 1 74 104Z", dict(clear=.4))],
    plants=[(LIME, "M54 72V26", 8), (LIME, "M54 62C32 64 18 50 18 34C38 32 52 42 54 62Z", dict(melt=3)), (LIME, "M54 62C76 64 90 50 90 34C70 32 56 42 54 62Z", dict(melt=3)), (CHERRY, "M32 2L43 12L54 0L65 12L76 2V20A22 22 0 0 1 32 20Z", dict(melt=4)), (ORANGE, "M22 68H86L78 100A7 7 0 0 1 71 106H37A7 7 0 0 1 30 100Z", S)],
    sleep=[(LEMON, "M64 2A50 50 0 1 0 104 74A42 42 0 0 1 64 2Z"), (SKY, "M50 100A16 16 0 0 1 48 68A22 22 0 0 1 88 62A19 19 0 0 1 88 100Z", dict(clear=.4)), (ROSE, star(88, 26, 16, 8), dict(melt=3))],
    calm=[(GRAPE, "M54 92C20 96 2 76 2 52C24 48 46 62 54 92Z", dict(melt=3)), (GRAPE, "M54 92C88 96 106 76 106 52C84 48 62 62 54 92Z", dict(melt=3)), (ROSE, "M54 94C26 84 16 56 24 30C44 38 56 62 54 94Z", dict(melt=3, clear=.42)), (ROSE, "M54 94C82 84 92 56 84 30C64 38 52 62 54 94Z", dict(melt=3, clear=.42)), (CHERRY, "M54 96C32 74 32 36 54 8C76 36 76 74 54 96Z", dict(melt=3, clear=.42))],
    sports=[(ORANGE, "M26 16H12A8 8 0 0 0 4 24C4 40 14 50 30 50M82 16H96A8 8 0 0 1 104 24C104 40 94 50 78 50", 9), (LEMON, "M22 4H86V30C86 52 74 66 54 66S22 52 22 30Z"), (LEMON, "M54 60V88", 13), (CHERRY, box(26, 86, 56, 19, 7)), (CHERRY, star(54, 32, 17, 8), dict(melt=3, clear=.05))],
    work=[(LIME, "M36 28V18A10 10 0 0 1 46 8H62A10 10 0 0 1 72 18V28", 10), (COLA, box(2, 24, 104, 78, 14)), (ORANGE, "M2 38A14 14 0 0 1 16 24H92A14 14 0 0 1 106 38V52C76 66 32 66 2 52Z", dict(melt=3, clear=.2)), (LEMON, box(45, 52, 18, 18, 6), dict(clear=.05))],
    gifts=[(BERRY, box(12, 48, 84, 56, 9)), (SKY, box(3, 30, 102, 24, 8)), (LEMON, "M54 34V102", 14), (LEMON, "M54 28C40 28 22 26 24 12C28 -4 50 8 54 28C58 8 80 -4 84 12C86 26 68 28 54 28Z", dict(melt=2))],
    tasks=[*[(c, box(2, y, 29, 29, 9)) for c, y in ((LIME, 3), (ORANGE, 40), (ROSE, 77))], *[(BERRY, f"M46 {y}H{x}", 13) for x, y in ((98, 17.5), (84, 54.5), (98, 91.5))], *[(MILK, f"M10 {y}L15 {y + 6}L24 {y - 6}", 5.4, W) for y in (17, 54)]],
    meetings=[(COLA, "M54 78V100M32 102H76", 10), (BERRY, box(1, 6, 106, 76, 12)), (LEMON, disc(36, 34, 11), dict(clear=.08)), (LEMON, "M16 70A20 22 0 0 1 56 70Z", dict(clear=.08, melt=3)), (ROSE, disc(74, 34, 11), dict(clear=.08)), (ROSE, "M54 70A20 22 0 0 1 94 70Z", dict(clear=.3, melt=3))],
    pets=[(ORANGE, "M12 10C20 6 32 16 38 22C48 18 60 18 70 22C76 16 88 6 96 10C100 24 100 38 98 46C106 74 84 100 54 100S2 74 10 46C8 38 8 24 12 10Z"), (MILK, egg(54, 76, 24, 16), W), (ROSE, "M46 66H62L54 75Z", dict(melt=2)), ("#5A2A1C", disc(32, 50, 7.4), dict(melt=0, clear=0)), ("#5A2A1C", disc(76, 50, 7.4), dict(melt=0, clear=0))])

STYLE = dict(name="Poured Sweets", has=tuple(THINGS), draw=draw, halo=.95)
