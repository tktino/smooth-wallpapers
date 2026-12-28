"""Iced Cookies: a baked cookie in the shape of the thing, smooth icing on it that swells softly at its edge, piped lines and sugar pearls. The dough always shows as a rim."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit
from patches import whole_
from thread import turned

K, DOUGH = N / 108, 6.4                                      # how far the dough reaches beyond the icing


def swell(m, r, high):
    """Icing that has run together: round at its edge, level within. Height in units."""
    d = soft(edt(m > .5) / K, 2); r = min(r, max(d.max(), 1)); return high * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1))


def lit(h, r=3): return -(slope(soft(h, r)) @ LIGHT) * K      # over 0 toward the light, under 0 away from it


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); masks, _, z = fit([(r[0], r[1], r[2] if len(r) > 2 and not isinstance(r[2], str) else 0) for r in rows], DOUGH + .9)
    whole = np.zeros((N, N), np.float32); grit, fine, wide = cloudy(5, 2), cloudy(6, 1), cloudy(7, 14)
    for m in masks: whole = np.maximum(whole, m)
    # ---- the dough: cut out, baked, browner at its edge
    fat = edt(whole < .5) / K < DOUGH + 2.6; body = whole_(soft((edt(fat) / K > 2.6).astype(np.float32), 6) + .012 * wide > .5, 150); d = soft(edt(body) / K, 1); alpha = np.clip(soft(body.astype(np.float32), 1) * 1.6 - .3, 0, 1)
    pale, brown, dark = rgb("#EDBE7C"), rgb("#C98543"), rgb("#97572A"); t = np.clip(d / 6.5 + .10 * wide + .05 * grit, 0, 1)[..., None]; a = np.where(t < .45, dark + (brown - dark) * t / .45, brown + (pale - brown) * (t - .45) / .55)
    q = lit(3.0 * np.sqrt(np.clip(1 - (1 - np.clip(d / 4.2, 0, 1)) ** 2, 0, 1)) + .16 * grit + .10 * fine, 2); a = a * (1 - .42 * np.clip(-q, 0, 1))[..., None]; a = a + (1 - a) * (.34 * np.clip(q, 0, 1))[..., None]
    for _ in range(26):                                     # small holes that the oven leaves
        y, x = g.integers(0, N, 2); r = g.uniform(1.0, 2.2); f = np.exp(-((np.mgrid[0:N, 0:N][0] - y) ** 2 + (np.mgrid[0:N, 0:N][1] - x) ** 2) / (2 * r * r * 2.2)); a = a * (1 - .30 * f)[..., None]
    # ---- the icing, one part after the other
    for r, m in zip(rows, masks):
        w = r[2] * z if len(r) > 2 and not isinstance(r[2], str) else 0; bead = r[-1] == "pearl"; low = np.zeros((N, N), np.float32); s = int(.9 * K); low[s:, s * 3 // 4:] = m[:-s, :-(s * 3 // 4)]; a = a * (1 - .46 * soft(low, 4) * (1 - m))[..., None] * np.array([1, 1, 1])
        h = swell(m, w / 2 if w else 5.2, max(1.6, w * .42) if w else 3.0); q = lit(h, 3); c = rgb(r[0]); face = 1 + .018 * wide - .05 * (np.mgrid[0:N, 0:N].sum(0) / N - 1)
        i = c * face[..., None]; dim = np.clip(-q, 0, 1.2)[..., None]; i = i * (1 - dim * np.array([.30, .34, .30])); i = i + (1 - np.clip(i, 0, 1)) * (.34 * np.clip(q, 0, 1))[..., None]
        shine = np.exp(-((q - .70) / .17) ** 2) * (.85 if bead else .62); u = np.mgrid[0:N, 0:N].sum(0) / N; glow = 0 if w or bead or m.sum() < 1500 * K * K else np.clip(edt(m > .5) / K / 9 - .6, 0, 1) * np.exp(-((u + .05 * wide - .62) / .16) ** 2) * .20; shine = shine + glow
        if bead: ys, xs = np.nonzero(m > .5); R = math.sqrt(len(ys) / math.pi); Y, X = np.mgrid[0:N, 0:N]; shine = .9 * np.exp(-((X - xs.mean() + .34 * R) ** 2 + (Y - ys.mean() + .40 * R) ** 2) / (.24 * R) ** 2)
        i = i + (1 - np.clip(i, 0, 1)) * shine[..., None]; a = a * (1 - m[..., None]) + np.clip(i, 0, 1) * m[..., None]
    return Image.fromarray((np.concatenate([np.clip(a, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


WHITE, BERRY, PINK, LEMON, MINT, SKY, BLUE, LILAC, COCOA, ORANGE, GRASS, NIGHT = "#FFF9EF", "#E0456A", "#F9A3B8", "#FBD54E", "#6FD0B4", "#8CCBF0", "#4B86D6", "#AD8CDD", "#6B3F2E", "#F58B45", "#7FBF55", "#3D4270"
pearls = lambda c, r, *p: [(c, disc(x, y, r), "pearl") for x, y in p]

# color, shape; a piped line has its width; a sugar pearl is named
THINGS = dict(
    phone=[(MINT, "M20 6C28 0 36 2 41 10L48 22C52 29 50 35 44 39L38 43C43 54 53 65 65 71L70 64C74 58 80 57 87 61L98 68C106 73 108 80 102 88C94 100 82 105 68 100C38 90 14 62 7 36C4 22 9 13 20 6Z"), (WHITE, "M17 34C25 58 44 80 68 90", 5), *pearls(BERRY, 4.6, (28, 15), (92, 78))],
    messages=[(LEMON, "M52 38H92A12 12 0 0 1 104 50V78A12 12 0 0 1 96 89V106L78 90H52A12 12 0 0 1 40 78V50A12 12 0 0 1 52 38Z"), (BERRY, "M16 2H76A14 14 0 0 1 90 16V48A14 14 0 0 1 76 62H38L16 82V62A14 14 0 0 1 2 48V16A14 14 0 0 1 16 2Z"), *pearls(WHITE, 6.4, (24, 32), (46, 32), (68, 32))],
    mail=[(SKY, box(2, 14, 104, 80, 8)), (WHITE, "M12 86L38 62M96 86L70 62", 5), (PINK, "M2 26V22A8 8 0 0 1 10 14H98A8 8 0 0 1 106 22V26L60 62C56 65 52 65 48 62Z"), *pearls(BERRY, 9.5, (54, 60))],
    camera=[(NIGHT, "M34 24L40 8H68L74 24Z"), (PINK, box(2, 22, 104, 76, 14)), (WHITE, disc(54, 60, 30)), (NIGHT, disc(54, 60, 22)), (SKY, disc(54, 60, 13)), *pearls(LEMON, 5.6, (91, 37)), *pearls(WHITE, 4, (47, 53))],
    photos=[(WHITE, box(2, 4, 104, 100, 8)), (SKY, box(12, 14, 84, 80, 4)), (LEMON, disc(73, 36, 12)), (GRASS, "M12 70C28 52 48 54 60 68S86 72 96 62V90A4 4 0 0 1 92 94H16A4 4 0 0 1 12 90Z"), *pearls(BERRY, 4.4, (28, 78), (46, 82), (66, 84), (82, 78))],
    maps=[(BERRY, "M54 106C44 84 18 66 18 38A36 36 0 0 1 90 38C90 66 64 84 54 106Z"), (WHITE, disc(54, 38, 17)), (WHITE, "M31 60C36 69 44 78 50 87", 4.4)],
    calendar=[(WHITE, box(4, 10, 100, 94, 10)), (BLUE, "M4 40V20A10 10 0 0 1 14 10H94A10 10 0 0 1 104 20V40Z"), (COCOA, "M32 4V22M76 4V22", 8), *pearls(MINT, 6, (26, 58), (45, 58), (63, 58), (82, 58), (26, 80), (45, 80), (82, 80)), (BERRY, "M63 90C56 84 51 80 51 74C51 67 60 66 63 72C66 66 75 67 75 74C75 80 70 84 63 90Z")],
    clock=[(LILAC, disc(54, 54, 52)), (WHITE, disc(54, 54, 39)), *pearls(BERRY, 4.4, *[(54 + 30 * x, 54 + 30 * y) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))]), (NIGHT, "M54 34V54L68 63", 6.4), *pearls(LEMON, 5, (54, 54))],
    music=[(LILAC, "M50 4C56 24 92 28 84 62C80 50 72 44 61 41V84H50Z"), (LILAC, egg(38, 84, 25, 19)), (WHITE, "M24 80C26 73 33 70 41 71", 4.6), *pearls(LEMON, 4, (72, 38))],
    weather=[(LEMON, disc(72, 36, 22)), (LEMON, "M72 2V6M98 11L95 14M107 36H103M46 11L49 14", 7), (SKY, "M24 92A23 23 0 0 1 20 47A28 28 0 0 1 72 41A25 25 0 0 1 86 92Z"), (WHITE, "M20 74C28 80 34 80 40 74S54 68 60 74S76 80 84 73", 5)],
    settings=[(MINT, cog(54, 54, 52, 40, 8, .46, .64)), (WHITE, disc(54, 54, 27), 5), (NIGHT, disc(54, 54, 14)), *pearls(LEMON, 4.6, (54, 54))],
    store=[(WHITE, box(12, 38, 84, 66, 3)), (COCOA, box(22, 60, 24, 44, 3)), (SKY, box(56, 60, 32, 26, 3)), *pearls(LEMON, 2.8, (40, 83)), *[(BERRY if i % 2 == 0 else WHITE, f"M{2 + i * 20.8:.1f} 4H{22.8 + i * 20.8:.1f}V36A10.4 10.4 0 0 1 {2 + i * 20.8:.1f} 36Z") for i in range(5)]],
    health=[(BERRY, "M54 102C36 86 2 64 2 34C2 4 42 0 54 26C66 0 106 4 106 34C106 64 72 86 54 102Z"), (WHITE, "M16 52H34L44 34L58 70L68 52H92", 6.6)],
    food=[(COCOA, "M20 58H88L78 104H30Z"), (WHITE, "M36 66L41 98M54 66V98M72 66L67 98", 4.4), (PINK, "M20 62C4 62 4 42 18 40C16 26 30 20 36 24C38 8 70 8 72 24C80 20 92 26 90 40C104 42 104 62 88 62C82 68 74 66 70 62C64 68 58 68 54 62C50 68 44 68 38 62C34 66 26 68 20 62Z"), *pearls(LEMON, 3.6, (30, 46), (52, 32), (78, 46)), *pearls(MINT, 3.6, (42, 48), (66, 40)), *pearls(BERRY, 9, (54, 9))],
    home=[(COCOA, box(76, 8, 14, 36, 2)), (ORANGE, box(16, 48, 76, 56, 3)), (WHITE, "M4 52L54 6L104 52", 13), (BERRY, "M20 50L54 18L88 50Z"), (MINT, "M43 104V82A11 11 0 0 1 65 82V104Z"), (WHITE, box(23, 62, 13, 13, 2)), (WHITE, box(72, 62, 13, 13, 2)), *pearls(LEMON, 4.6, (54, 40))],
    pets=[(WHITE, turned("M34 40C24 20 0 28 6 46C-10 54 -2 80 18 78C28 78 34 68 40 68H68C74 68 80 78 90 78C110 80 118 54 102 46C108 28 84 20 74 40Z", -38)), (BERRY, turned("M36 54H72", -38), 6), *pearls(SKY, 5, (22, 60), (36, 78), (72, 30), (86, 48))])

STYLE = dict(name="Iced Cookies", has=tuple(THINGS), draw=draw, halo=.95)
