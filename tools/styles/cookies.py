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
    pets=[(WHITE, turned("M34 40C24 20 0 28 6 46C-10 54 -2 80 18 78C28 78 34 68 40 68H68C74 68 80 78 90 78C110 80 118 54 102 46C108 28 84 20 74 40Z", -38)), (BERRY, turned("M36 54H72", -38), 6), *pearls(SKY, 5, (22, 60), (36, 78), (72, 30), (86, 48))],
    video=[(WHITE, box(4, 42, 100, 60, 7)), (NIGHT, turned("M4 22H104V40H4Z", -10)), (WHITE, turned("M22 24L14 38M46 24L38 38M70 24L62 38M94 24L86 38", -10), 7), (BERRY, "M42 54L74 72L42 91Z")],
    browser=[(SKY, disc(54, 54, 50)), (GRASS, "M24 22C40 14 52 22 46 34C40 44 30 40 26 52C18 58 6 48 10 38C14 30 18 26 24 22ZM62 48C76 40 96 44 100 58C98 76 86 92 74 94C64 88 72 74 62 68C54 62 54 54 62 48Z"), *pearls(WHITE, 4, (72, 24), (84, 32), (30, 74), (40, 84))],
    files=[(MINT, box(14, 2, 80, 104, 6)), (WHITE, "M16 37H92M16 71H92", 4.4), (NIGHT, "M44 20H64M44 54H64M44 88H64", 7)],
    notes=[(LEMON, "M8 14H100V74L72 104H8Z"), (ORANGE, "M100 74L72 104V74Z"), (COCOA, "M24 46H82M24 62H82M24 78H58", 5.4), *pearls(BERRY, 9.5, (54, 20))],
    calculator=[(COCOA, "M4 6H104V102H4ZM16 18V90H92V18Z"), (WHITE, "M12 36H96M12 72H96", 4), *pearls(BERRY, 7.6, (26, 36), (42, 36), (80, 36)), *pearls(SKY, 7.6, (28, 72), (66, 72), (82, 72)), (WHITE, "M12 54H96", 4), *pearls(LEMON, 7.6, (30, 54), (58, 54), (74, 54))],
    games=[(LILAC, "M32 24H76C94 24 100 42 104 62C108 82 104 92 94 92C82 92 80 76 70 76H38C28 76 26 92 14 92C4 92 0 82 4 62C8 42 14 24 32 24Z"), (WHITE, "M32 38V60M21 49H43", 8), *pearls(BERRY, 5.4, (78, 38)), *pearls(LEMON, 5.4, (88, 49)), *pearls(MINT, 5.4, (78, 60)), *pearls(SKY, 5.4, (68, 49))],
    contacts=[(BERRY, "M34 2L54 24L74 2", 9), (WHITE, box(12, 24, 84, 82, 9)), (NIGHT, "M44 32H64", 5.4), (SKY, "M30 86A24 24 0 0 1 78 86Z"), (ORANGE, disc(54, 54, 11.5)), (PINK, "M34 96H74", 5)],
    wallet=[(BERRY, "M24 40H84C104 52 108 74 100 90C96 100 86 104 76 104H32C22 104 12 100 8 90C0 74 4 52 24 40Z"), (LEMON, "M22 40C30 20 78 20 86 40", 8), *pearls(LEMON, 7.5, (47, 21), (61, 21)), (WHITE, petals(54, 72, 21, 7, 6)), *pearls(LEMON, 7, (54, 72))],
    bank=[(NIGHT, "M22 92V102M86 92V102", 10), (SKY, box(4, 4, 100, 90, 12)), (WHITE, "M16 16H92V82H16Z", 4), (NIGHT, disc(54, 49, 22)), (WHITE, "M54 34V64M39 49H69", 5), *pearls(LEMON, 7, (54, 49)), *pearls(LEMON, 4, (54, 33), (54, 65), (38, 49), (70, 49))],
    shopping=[(COCOA, "M2 12H18L34 74H88", 7), (MINT, "M20 24H106L92 64H32Z"), (WHITE, "M44 32L48 56M62 32V56M80 32L76 56", 4.6), (BERRY, disc(42, 92, 10)), (BERRY, disc(80, 92, 10)), *pearls(LEMON, 3.8, (42, 92), (80, 92))],
    flights=[(BLUE, "M46 40L2 68V80L46 68ZM62 40L106 68V80L62 68Z"), (BLUE, "M46 84L28 96V104H80V96L62 84Z"), (WHITE, "M42 98V24C42 10 48 2 54 2S66 10 66 24V98C62 106 46 106 42 98Z"), *pearls(SKY, 4, (54, 32), (54, 45), (54, 58), (54, 71)), (NIGHT, "M47 17A9 9 0 0 1 61 17L60 22H48Z")],
    travel=[(COCOA, "M38 24V12A6 6 0 0 1 44 6H64A6 6 0 0 1 70 12V24", 7), (ORANGE, box(4, 22, 100, 78, 11)), (WHITE, "M24 24V98M84 24V98", 5), (SKY, disc(54, 60, 17)), (WHITE, "M44 64L54 48L64 64Z"), *pearls(BERRY, 4, (54, 84)), *pearls(LEMON, 4, (54, 34))],
    car=[(NIGHT, box(12, 80, 20, 22, 5)), (NIGHT, box(76, 80, 20, 22, 5)), (BERRY, "M22 46L32 16A8 8 0 0 1 40 10H68A8 8 0 0 1 76 16L86 46C98 48 104 56 104 66V90H4V66C4 56 10 48 22 46Z"), (SKY, "M32 44L39 22H69L76 44Z"), *pearls(LEMON, 8, (22, 66), (86, 66)), (WHITE, "M42 78H66", 7)],
    train=[(COCOA, "M34 94L22 106M74 94L86 106", 8), (GRASS, "M12 40C12 14 28 4 54 4S96 14 96 40V84A10 10 0 0 1 86 94H22A10 10 0 0 1 12 84Z"), (SKY, "M24 46V38C24 24 34 18 54 18S84 24 84 38V46Z"), (WHITE, "M14 58H94", 5), *pearls(LEMON, 7, (30, 76), (78, 76)), (BERRY, "M46 76H62", 7)],
    fitness=[(BLUE, "M6 34C16 42 26 40 32 26L46 24C52 44 66 54 88 58C100 60 104 68 104 78H6C2 62 2 48 6 34Z"), (WHITE, "M4 84H104V88A8 8 0 0 1 96 96H12A8 8 0 0 1 4 88Z"), (WHITE, "M44 48L56 40M53 57L65 49M64 64L75 57", 5), (LEMON, "M14 62C28 70 40 70 52 72", 6)],
    news=[(SKY, box(84, 28, 20, 74, 5)), (WHITE, box(4, 6, 86, 96, 5)), (NIGHT, "M18 22H76", 9), (BERRY, box(15, 38, 30, 28, 3)), (COCOA, "M56 42H78M56 53H78M56 64H78M18 78H78M18 89H62", 4.6)],
    books=[(BERRY, box(8, 74, 92, 28, 5)), (LEMON, box(16, 42, 86, 28, 5)), (BLUE, box(4, 10, 84, 28, 5)), (WHITE, "M22 12V36M72 12V36M34 44V68M86 44V68M26 76V100M82 76V100", 5), *pearls(WHITE, 4, (47, 24), (60, 56), (54, 88))],
    recorder=[(NIGHT, turned("M42 50H66L61 104A7 6 0 0 1 47 104Z", 42)), (LEMON, turned(box(38, 42, 32, 11, 4), 42)), (LILAC, turned(disc(54, 22, 24), 42)), (WHITE, turned("M36 14L64 40M44 4L74 30M36 30L62 4M46 40L74 14", 42), 3.6), *pearls(BERRY, 4.4, (41, 68))],
    podcasts=[(NIGHT, "M16 60V48A38 38 0 0 1 92 48V60", 11), (NIGHT, "M92 78C92 94 80 98 64 98", 5), (ORANGE, box(4, 46, 24, 40, 10)), (ORANGE, box(80, 46, 24, 40, 10)), (WHITE, "M16 56V76M92 56V76", 5), *pearls(BERRY, 8, (58, 98))],
    radio=[(COCOA, "M10 104V52C10 22 28 4 54 4S98 22 98 52V104Z"), (LEMON, disc(54, 40, 22)), (BERRY, "M54 40L66 30", 5), *pearls(COCOA, 2.8, (54, 24), (38, 40), (70, 44)), (WHITE, "M28 70V92M41 70V92M54 70V92M67 70V92M80 70V92", 5)],
    tv=[(NIGHT, "M34 86L26 98M74 86L82 98", 8), (NIGHT, box(2, 14, 104, 72, 7)), (MINT, box(11, 23, 86, 54, 3)), (WHITE, "M44 35L70 50L44 65Z")],
    translate=[(MINT, box(2, 2, 62, 62, 10)), (LILAC, box(42, 42, 64, 64, 10)), (WHITE, "M18 50L32 16L41 38M24 40H36", 6.4), (WHITE, "M74 50V57M54 65H94M85 65C81 80 71 89 56 95M63 65C67 80 77 89 92 95", 5.6)],
    school=[(LEMON, turned("M43 2H65V106H43Z", 45)), (COCOA, turned("M46 16H54M46 30H58M46 44H54M46 72H54M46 86H58", 45), 3.8), (BERRY, turned("M43 18H65V84H43Z", -45)), (WHITE, turned("M43 84H65L54 106Z", -45)), (NIGHT, turned("M50 98H58L54 106Z", -45)), (PINK, turned("M43 4H65V18H43Z", -45))],
    drawing=[*[(c, f"M{x} 106V{y + 22}L{x + 8} {y}H{x + 18}L{x + 26} {y + 22}V106Z") for c, x, y in ((BERRY, 4, 22), (LEMON, 41, 2), (BLUE, 78, 32))], *[(WHITE, f"M{x} {y}H{x + 16}M{x} 92H{x + 16}", 4.6) for x, y in ((9, 58), (46, 42), (83, 66))]],
    recipes=[(COCOA, "M66 44L92 6", 9), (SKY, "M4 44H104C104 74 90 90 74 96V104H34V96C18 90 4 74 4 44Z"), (LEMON, "M10 44C14 28 26 34 34 30C42 22 54 24 60 32C70 26 82 28 84 36C94 34 98 38 98 44Z"), (WHITE, "M20 62C28 70 36 70 44 62S62 54 70 62S84 68 90 62", 5)],
    coffee=[(WHITE, "M22 30H86L78 106H30Z"), (COCOA, "M25 50H83L79 84H29Z"), (COCOA, "M28 14H80L90 30H18Z"), (COCOA, "M36 6H72", 9), (PINK, "M54 78C46 72 41 69 41 63C41 56 51 55 54 61C57 55 67 56 67 63C67 69 62 72 54 78Z")],
    tickets=[(LEMON, "M14 40C2 36 6 20 18 22C18 8 34 4 40 14C46 0 66 2 68 14C78 6 92 12 90 24C104 22 106 38 94 42Z"), (WHITE, "M12 38H96L86 106H22Z"), (BERRY, "M12 38H28L35 106H22ZM46 38H62L60 106H48ZM80 38H96L86 106H73Z"), *pearls(ORANGE, 4, (28, 26), (54, 18), (78, 28))],
    flashlight=[(NIGHT, "M30 26A24 24 0 0 1 78 26", 6), (BERRY, "M30 26H78L84 38H24Z"), (LEMON, box(28, 38, 52, 48, 3)), (WHITE, "M54 78C44 74 42 64 54 48C66 64 64 74 54 78Z"), (NIGHT, "M30 40V84M78 40V84", 5), (BERRY, "M24 86H84L90 104H18Z")],
    compass=[(LEMON, turned("M54 18L63 45L90 54L63 63L54 90L45 63L18 54L45 45Z", 45)), (BLUE, "M54 0L66 42L108 54L66 66L54 108L42 66L0 54L42 42Z"), (WHITE, disc(54, 54, 11)), (BERRY, "M54 8L61 36H47Z"), *pearls(BERRY, 4.6, (54, 54))],
    scanner=[(WHITE, box(4, 16, 100, 76, 8)), (NIGHT, "M18 28V80M50 28V80M82 28V80", 7), (NIGHT, "M31 28V80M40 28V80M62 28V80M72 28V80M92 28V80", 4), (BERRY, "M4 54H104", 7)],
    passwords=[(LEMON, "M34 4A30 30 0 0 1 62 45L104 87V104H86V92H74V80H62L45 62A30 30 0 1 1 34 4ZM28 18A10 10 0 1 0 28 38A10 10 0 1 0 28 18Z"), (WHITE, "M56 56L88 88", 4.6)],
    security=[(MINT, "M54 2L100 18V52C100 80 78 96 54 106C30 96 8 80 8 52V18Z"), (WHITE, "M54 16L86 27V52C86 72 72 84 54 92C36 84 22 72 22 52V27Z", 4.4), (NIGHT, "M36 54L50 68L74 40", 9)],
    assistant=[(NIGHT, "M54 14V8", 6), *pearls(BERRY, 5.4, (54, 7)), (ORANGE, "M20 66L8 80M88 66L100 80", 10), (NIGHT, "M40 94V103M68 94V103", 11), (SKY, box(24, 14, 60, 42, 11)), (MINT, box(26, 59, 56, 36, 7)), *pearls(NIGHT, 5.6, (42, 32), (66, 32)), (WHITE, "M42 45H66", 4), *pearls(BERRY, 4, (42, 76)), *pearls(LEMON, 4, (54, 76)), *pearls(WHITE, 4, (66, 76))],
    search=[(COCOA, box(44, 30, 20, 34, 3)), (ORANGE, "M18 12H42L48 62V84H6V62Z"), (ORANGE, "M66 12H90L102 62V84H60V62Z"), (NIGHT, disc(26, 80, 23)), (NIGHT, disc(82, 80, 23)), (SKY, disc(26, 80, 14)), (SKY, disc(82, 80, 14)), (WHITE, "M20 20H40M68 20H88", 5), *pearls(WHITE, 3.6, (21, 75), (77, 75))],
    downloads=[(ORANGE, "M12 52H96V98A6 6 0 0 1 90 104H18A6 6 0 0 1 12 98Z"), (LEMON, "M12 52L2 70H28L40 52ZM96 52L106 70H80L68 52Z"), (BLUE, "M43 2H65V36H84L54 72L24 36H43Z"), (WHITE, "M32 90H76", 5)],
    cloud=[(LILAC, "M50 58A19 19 0 0 1 50 22A24 24 0 0 1 92 22A19 19 0 0 1 94 58Z"), (SKY, "M22 98A22 22 0 0 1 18 55A29 29 0 0 1 70 48A25 25 0 0 1 80 98Z"), (WHITE, "M48 88V64M36 74L48 61L60 74", 7)],
    people=[*[(c, f"M{x} 4A14 14 0 0 1 {x + 9} 30H{x + 20}A7 7 0 0 1 {x + 20} 45H{x + 12}V60L{x + 19} 94A8 8 0 0 1 {x + 4} 98L{x} 76L{x - 4} 98A8 8 0 0 1 {x - 19} 94L{x - 12} 60V45H{x - 20}A7 7 0 0 1 {x - 20} 30H{x - 9}A14 14 0 0 1 {x} 4Z") for x, c in ((27, PINK), (81, MINT))], *pearls(NIGHT, 2.8, (22, 16), (32, 16), (76, 16), (86, 16)), *pearls(WHITE, 3.6, (27, 42), (27, 54), (81, 42), (81, 54))],
    plants=[(GRASS, "M54 78V40M54 68C44 68 38 62 36 56M54 68C64 68 70 62 72 56", 7), (LEMON, petals(54, 28, 27, 10, 9)), (COCOA, disc(54, 28, 12)), (BERRY, "M26 76H82L74 106H34Z"), (WHITE, "M34 86H74", 5)],
    sleep=[(COCOA, "M6 14V98M102 52V98", 9), (WHITE, box(10, 42, 34, 24, 9)), (BLUE, "M34 50H92A10 10 0 0 1 102 60V84H8V64H34Z"), (WHITE, "M40 50V82", 5), *pearls(LEMON, 4, (56, 66), (72, 66), (88, 66)), (LEMON, "M78 6A15 15 0 1 0 92 28A13 13 0 0 1 78 6Z")],
    calm=[(LEMON, "M54 2C70 20 70 38 54 42C38 38 38 20 54 2Z"), (ORANGE, "M54 18C61 27 61 35 54 38C47 35 47 27 54 18Z"), (COCOA, "M54 42V52", 5), (LILAC, box(22, 50, 64, 54, 10)), (WHITE, "M22 58A8 8 0 0 1 30 50H78A8 8 0 0 1 86 58V64C80 74 76 62 70 64S64 82 58 78S52 62 46 64S38 72 32 68S24 66 22 64Z"), *pearls(PINK, 4, (38, 88), (54, 88), (70, 88))],
    sports=[(BERRY, turned("M49 62H59V108H49Z", 45)), (BERRY, turned(egg(54, 34, 28, 34), 45)), (WHITE, turned(egg(54, 34, 20, 26), 45)), (SKY, turned("M44 12V56M54 9V59M64 12V56M36 24H72M34 35H74M36 46H72", 45), 3.4), (LEMON, disc(24, 28, 15)), (WHITE, "M14 20C24 22 28 30 26 42", 3.6)],
    work=[(NIGHT, box(16, 14, 76, 58, 7)), (SKY, box(24, 22, 60, 42, 2)), (LILAC, "M12 74H96L106 90A6 6 0 0 1 100 96H8A6 6 0 0 1 2 90Z"), (WHITE, "M34 34H60M34 46H72", 5), *pearls(WHITE, 3.6, (42, 85), (54, 85), (66, 85))],
    gifts=[(LEMON, "M54 26C34 30 22 14 32 6C42 0 52 12 54 26C56 12 66 0 76 6C86 14 74 30 54 26Z"), (LILAC, "M10 34H98L90 106H18Z"), (WHITE, "M10 40H98", 7), (LEMON, "M54 40V104", 9), *pearls(BERRY, 4.4, (32, 58), (76, 58), (34, 82), (74, 82)), *pearls(BERRY, 5.5, (54, 27))],
    tasks=[(GRASS, box(4, 4, 100, 100, 18)), (WHITE, box(18, 18, 72, 72, 9)), (BERRY, "M34 54L50 71L82 32", 11)],
    meetings=[(NIGHT, "M54 80V96", 11), (LILAC, box(26, 90, 56, 16, 8)), (LILAC, disc(54, 44, 42)), (WHITE, disc(54, 44, 28)), (NIGHT, disc(54, 44, 20)), (SKY, disc(54, 44, 11)), *pearls(BERRY, 4, (54, 9)), *pearls(WHITE, 3.6, (47, 37))])

STYLE = dict(name="Iced Cookies", has=tuple(THINGS), draw=draw, halo=.95)
