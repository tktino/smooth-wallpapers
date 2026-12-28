"""Poured Sweets: things poured from clear colored jelly. Light goes through them, so the side away from the light is the brighter and richer one, and a soft glow of their color lies on the ground below. A few air bubbles; some are sugared, some smooth."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit
from foil import blown

K = N / 108
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K
AWAY = (XS * .6 + YS * .8)                                   # grows with the way that the light has gone


def melt(m, r):
    """Nothing poured has a sharp corner."""
    return np.clip((soft(m, max(1, round(r * K / 2))) - .5) * r * K * 1.1 + .5, 0, 1) if r else m


def jelly(m, color, g, sugar, milk, wide=0):
    """One poured part: its color at each point. Deep where the light comes in, bright where it goes out."""
    on = m > .5; d = soft(edt(on) / K, 2); r = min(9., max(d.max(), 1)) if not wide else wide / 2; h = r * .5 * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) + (.62 * blown(on) if not wide else 0); q = -(slope(soft(h, 6 if not wide else 3)) @ LIGHT) * K
    c = rgb(color); sun = np.clip(min(c[0], c[1]) - c[2], 0, 1); deep = c ** (2 - .5 * sun) * (.66 + .30 * sun); rich = c ** .82; pale = 1 - (1 - c ** .66) * .68; u = AWAY[on]; lo, hi = np.percentile(u, (2, 98)); way = np.clip((AWAY - lo) / max(hi - lo, 1), 0, 1)
    if milk: deep, rich, pale = c * np.array([.86, .80, .82]), c, 1 - (1 - c) * .4
    thin = np.exp(-d / 2.2); core = np.exp(-(((way - .80) / .17) ** 2)) * np.clip(d / 7, 0, 1); t = .16 + .46 * way ** 1.2 + .52 * np.clip(-q, 0, 1.1) - .10 * np.clip(q, 0, 1) + .10 * thin + .17 * core + .035 * cloudy(3, 16); t = np.clip(t, 0, 1.15)[..., None]; a = np.where(t < .5, deep + (rich - deep) * t * 2, rich + (pale - rich) * np.clip(t - .5, 0, .65) * 1.55)
    for _ in range(0 if wide or milk else int(min(9, on.sum() / K / K / 330))):      # air
        ys, xs = np.nonzero(d > min(5.5, d.max() * .7)); i = g.integers(len(ys)); x, y, R = xs[i] / K, ys[i] / K, g.uniform(1.1, 2.5); e = np.hypot(XS - x, YS - y); side = ((XS - x) * .6 + (YS - y) * .8) / R; ringed = np.exp(-((e - R * .84) / (R * .26)) ** 2); a = a + (ringed * np.clip(side, 0, 1) * .55)[..., None] * (1 - a); a = a * (1 - ringed * np.clip(-side, 0, 1) * .40)[..., None]; a = a + (np.exp(-((XS - x + R * .3) ** 2 + (YS - y + R * .4) ** 2) / (R * .24) ** 2) * .7)[..., None] * (1 - a)
    if sugar:                                               # grains lie on it, and take the shine away
        n = cloudy(int(g.integers(99)), 1); s = np.clip((n - .15) * 1.5, 0, 1) * np.clip(d / 1.2, 0, 1); l = -(slope(n) @ LIGHT); a = a + (1 - a) * .13; a = a * (1 - .10 * np.clip(-l * 1.3, 0, 1) * (n > -.2))[..., None]; a = a + (1 - a) * (s * (.22 + .52 * np.clip(l * 1.4, 0, 1)))[..., None]; a = a + (1 - a) * (.10 * np.clip(q, 0, 1))[..., None]
    else:                                                   # wet and smooth: one soft light, and a thin one that has gone round inside
        a = a + (1 - a) * (step(.52, .92, soft(q, 3)) * np.clip((d - .9) / 1.2, 0, 1) * (.62 if not milk else .8))[..., None]; a = a + (1 - a) * (np.exp(-((d - 2.6) / 1.1) ** 2) * np.clip(-q, 0, 1) * .34)[..., None]
    return np.clip(a, 0, 1), pale


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); opt = [r[-1] if isinstance(r[-1], dict) else {} for r in rows]; masks, _, z = fit([(r[0], r[1], r[2] if len(r) > 2 and not isinstance(r[2], dict) else 0) for r in rows], .4, 95)
    a, whole, light = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32), np.zeros((N, N, 3), np.float32)
    for r, o, m in zip(rows, opt, masks):
        w = r[2] * z if len(r) > 2 and not isinstance(r[2], dict) else 0; m = melt(m, o.get("melt", 0 if w else 5)); c, pale = jelly(m, r[0], g, o.get("sugar"), o.get("milk"), w)
        if whole.max() > 0:                                 # what lies on another jelly glows into it, and lets a little of it through
            v = np.zeros((N, N), np.float32); s = int(1.1 * K); v[s:, s * 3 // 4:] = m[:-s, :-(s * 3 // 4)]; v = soft(v, 5) * (1 - m) * whole; a = a * (1 - .40 * v[..., None] * (1 - pale * .55)); c = c * (1 - .13 * whole[..., None]) + a * .13 * whole[..., None]
        a = a * (1 - m[..., None]) + c * m[..., None]; light = light * (1 - m[..., None]) + pale * m[..., None]; whole = np.maximum(whole, m)
    for _ in range(3):                                      # the outline keeps the color of its neighbor
        for v in ((0, 1), (0, -1), (1, 0), (-1, 0)): e = (whole < .5) & (a.sum(-1) < np.roll(a.sum(-1), v, (0, 1))) & (np.roll(whole, v, (0, 1)) > .02); a[e] = np.roll(a, v, (0, 1))[e]
    x, y = int(2.2 * K), int(3.2 * K); near = np.zeros((N, N, 4), np.float32); near[y:, x:, :3], near[y:, x:, 3] = (light * whole[..., None])[:-y, :-x], whole[:-y, :-x]
    near = np.stack([soft(near[..., i], 7) for i in range(4)], -1); glow = near[..., :3] / np.maximum(near[..., 3:], 1e-3); f = .64 * near[..., 3] ** 1.3 * step(0, 3 * K, np.minimum.reduce([XS, YS, 108 - XS, 108 - YS]) * K); glow = np.clip(glow, 0, 1) ** 1.35
    alpha = whole + f * (1 - whole); out = (a * whole[..., None] + glow * (f * (1 - whole))[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


CHERRY, ROSE, ORANGE, LEMON, LIME, MINT, SKY, BERRY, GRAPE, COLA, MILK = "#EE2F45", "#FB6F9C", "#FF8426", "#FFC928", "#7FCB35", "#22BFA0", "#35AEF2", "#3F63DE", "#9A4FD6", "#A4552A", "#FFF3EA"
S, W, T = dict(sugar=1), dict(milk=1), dict(milk=1, melt=2)

# color, shape; a poured line has its width; then: sugar, milk (a white foam sweet), melt (how round the corners are)
THINGS = dict(
    phone=[(LIME, "M20 46H88L104 94A8 8 0 0 1 96 104H12A8 8 0 0 1 4 94Z"), (LIME, "M4 38C2 12 26 4 54 4S106 12 104 38C104 44 80 46 78 36C76 28 70 28 54 28S32 28 30 36C28 46 4 44 4 38Z"), (MILK, disc(54, 72, 21), W), *[(CHERRY, disc(54 + 12 * math.cos(t), 72 + 12 * math.sin(t), 4.4), dict(melt=0)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]],
    messages=[(SKY, "M22 4H86A18 18 0 0 1 104 22V60A18 18 0 0 1 86 78H56L30 104V78H22A18 18 0 0 1 4 60V22A18 18 0 0 1 22 4Z", S), *[(c, disc(x, 41, 9)) for c, x in ((MILK, 28), (LEMON, 54), (ROSE, 80))]],
    mail=[(ORANGE, box(2, 16, 104, 78, 10)), (LEMON, "M4 24C4 18 8 16 12 16H96C100 16 104 18 104 24L62 60C57 64 51 64 46 60Z", S), (CHERRY, "M54 78C42 69 37 64 37 56C37 47 49 46 54 54C59 46 71 47 71 56C71 64 66 69 54 78Z", dict(melt=2))],
    camera=[(GRAPE, "M32 24L40 8H68L76 24H94A12 12 0 0 1 106 36V86A12 12 0 0 1 94 98H14A12 12 0 0 1 2 86V36A12 12 0 0 1 14 24Z"), (MILK, disc(54, 60, 29), W), (SKY, disc(54, 60, 20)), (LEMON, disc(90, 39, 6.5))],
    photos=[(ROSE, box(8, 2, 92, 104, 9), S), (SKY, box(18, 12, 72, 66, 5), dict(melt=2)), (LIME, "M18 78V62L38 42L54 58L66 48L90 68V78Z", dict(melt=3)), (LEMON, disc(72, 30, 8.5))],
    maps=[(LIME, egg(54, 88, 46, 17), S), (CHERRY, "M54 94C44 74 20 62 20 36A34 34 0 0 1 88 36C88 62 64 74 54 94Z"), (MILK, disc(54, 36, 14), W)],
    calendar=[(SKY, box(4, 12, 100, 94, 14)), (CHERRY, "M4 42V26A14 14 0 0 1 18 12H90A14 14 0 0 1 104 26V42Z", dict(melt=3)), (LEMON, "M32 5V24M76 5V24", 10), *[(c, box(x, y, 18, 18, 6), *o) for c, x, y, o in ((MILK, 17, 51, [W]), (MILK, 45, 51, [W]), (MILK, 73, 51, [W]), (MILK, 17, 77, [W]), (LEMON, 45, 77, []), (MILK, 73, 77, [W]))]],
    clock=[(ORANGE, "M28 92L16 104M80 92L92 104", 11), (LEMON, turned("M32 18A22 20 0 0 1 76 18Z", -40), S), (LEMON, turned("M32 18A22 20 0 0 1 76 18Z", 40), S), (MINT, disc(54, 60, 43)), (MILK, disc(54, 60, 30), W), (BERRY, "M54 42V60L68 68", 7.4)],
    music=[(GRAPE, "M34 18L98 4V28L34 42Z", dict(melt=4)), (GRAPE, "M39 24V86M93 14V74", 11), (ROSE, egg(25, 88, 22, 17), S), (ROSE, egg(79, 76, 22, 17), S)],
    weather=[(LEMON, disc(74, 32, 27), S), (SKY, "M24 74A22 22 0 0 1 20 31A28 28 0 0 1 72 27A24 24 0 0 1 86 74Z"), *[(BERRY, f"M{x} {y}C{x + 11} {y + 14} {x + 9} {y + 24} {x} {y + 24}S{x - 11} {y + 14} {x} {y}Z", dict(melt=1)) for x, y in ((28, 80), (54, 82), (80, 80))]],
    settings=[(MINT, cog(54, 54, 53, 39, 7, .5, .66)), (MILK, disc(54, 54, 23), W), (ORANGE, disc(54, 54, 13))],
    store=[(LEMON, box(10, 36, 88, 68, 7)), (COLA, "M22 104V74A13 13 0 0 1 48 74V104Z", dict(melt=2)), (SKY, box(57, 58, 31, 26, 5), dict(melt=2)), *[((CHERRY, MILK)[i % 2], f"M{2 + i * 20.8:.1f} 6H{22.8 + i * 20.8:.1f}V38A10.4 11 0 0 1 {2 + i * 20.8:.1f} 38Z", dict(melt=3, milk=i % 2, sugar=1 - i % 2)) for i in range(5)]],
    health=[(CHERRY, "M54 102C36 86 2 64 2 34C2 4 42 0 54 26C66 0 106 4 106 34C106 64 72 86 54 102Z"), (MILK, "M18 50H36L45 34L59 68L69 50H90", 8, W)],
    food=[(LIME, "M30 62C32 38 44 18 66 8M80 58C80 38 76 22 66 8", 7), (LIME, "M66 8C78 -4 98 0 104 14C92 24 74 22 66 8Z", S), (CHERRY, disc(28, 78, 25)), (CHERRY, disc(81, 76, 25))],
    home=[(COLA, box(74, 8, 16, 34, 4), dict(melt=2)), (ROSE, box(15, 42, 78, 62, 8)), (GRAPE, "M2 52L47 8C51 4 57 4 61 8L106 52C108 60 100 62 96 60H12C8 62 0 60 2 52Z", S), (LEMON, "M42 104V80A12 12 0 0 1 66 80V104Z", dict(melt=2))],
    pets=[(ORANGE, "M12 10C20 6 32 16 38 22C48 18 60 18 70 22C76 16 88 6 96 10C100 24 100 38 98 46C106 74 84 100 54 100S2 74 10 46C8 38 8 24 12 10Z"), (MILK, egg(54, 76, 24, 16), W), (ROSE, "M46 66H62L54 75Z", dict(melt=2)), ("#5A2A1C", disc(32, 50, 7.4), dict(melt=0)), ("#5A2A1C", disc(76, 50, 7.4), dict(melt=0))])

STYLE = dict(name="Poured Sweets", has=tuple(THINGS), draw=draw, halo=.95)
