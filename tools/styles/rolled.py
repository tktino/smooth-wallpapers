"""Rolled Paper: strips of colored paper, rolled up and standing on edge, seen from right above. There are only the pale edges of the paper, the dark between them and the shadow that each strip throws. The strips are wide enough to hold at the size of home."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from thread import turned
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit, star

K = N / 108
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K
LOOSE, TIGHT, EDGE = 5.6, 3.9, 2.6                          # from one turn to the next, and how wide an edge is


def turns(d, x, y, cx, cy, gap, way, start):
    """A strip that winds inward from the outline: which turn, and how far from the middle of its edge."""
    t = d / gap + way * np.arctan2(y - cy, x - cx) / 2 / math.pi + start; n = np.floor(t); return n, np.abs(t - n - .5) * gap


def packed(free, big, g, least=4.8):
    """Rolls that touch each other and the wall, large ones first."""
    d = free.copy(); out = []; noise = g.uniform(0, .25, d.shape)
    while len(out) < 60:
        r = min(d.max(), big)
        if r < least: break
        j = np.where(d >= r - .01, d + noise, 99).argmin(); y, x = np.unravel_index(j, d.shape); out.append((x / K, y / K, r)); d = np.minimum(d, np.hypot(XS - x / K, YS - y / K) - r - .2)
    return out


@lru_cache(8)
def made(job):
    rows = THINGS[job]; g = np.random.default_rng(sum(map(ord, job))); masks, M, z = fit([(r[0], r[1], r[3] if len(r) > 3 and not isinstance(r[3], dict) else 0) for r in rows], .6)
    whole = np.zeros((N, N), np.float32); left = np.ones((N, N), bool); a = np.zeros((N, N, 3), np.float32); edge = np.zeros((N, N), np.float32); top = np.zeros((N, N, 3), np.float32); grit = cloudy(5, 1)
    for m in masks: whole = np.maximum(whole, m)
    for r, m in reversed(list(zip(rows, masks))):
        here = (m > .5) & left; left &= ~(m > .5)
        if here.sum() < 60: continue
        c = [rgb(v) for v in (r[0] if isinstance(r[0], tuple) else (r[0], r[0]))]; how = r[2]; o = r[-1] if isinstance(r[-1], dict) else {}
        d = np.where(here, soft(edt(here) / K, 2), 0); turn = np.zeros((N, N)); off = np.full((N, N), 99.); a[here] = c[1] * (.88, .85, .80) if o.get("sheet") else c[0] * (.60, .52, .48)
        f_ = np.where(m > .5, soft(edt(m > .5) / K, 2), 0) if o.get("full") else d; deep = f_.max(); inside = f_ - EDGE; cx, cy = [v / K for v in np.unravel_index(f_.argmax(), d.shape)[::-1]]; one = 0
        if how in ("coil", "tight"):
            gap = LOOSE if how == "coil" else TIGHT; n = max(1, round((deep - EDGE) / gap)); gap = max((deep - EDGE) / n, 3.6) if deep > EDGE + 2 else gap
            q = inside > .8; t, f = turns(inside, XS, YS, cx, cy, gap, g.choice((-1, 1)), 0); off[q], turn[q] = f[q], 1
        elif how == "rolls":
            for x, y, R in packed(np.where(here, inside, 0), o.get("big", 12), g, o.get("least", 4.8)):
                rho = np.hypot(XS - x, YS - y); q = rho < R; n = max(1, round(R / LOOSE + .2)); gap = R / (n + .15); t, f = turns(R - rho, XS, YS, x, y, gap, g.choice((-1, 1)), g.uniform()); f = np.where(R - rho < EDGE * .92, np.abs(R - rho - EDGE * .46), f); off[q], turn[q] = f[q], one; one += 1
        elif how == "fan":
            w = math.radians(o.get("at", 0)); u = -XS * math.sin(w) + YS * math.cos(w); lo, hi = u[here].min() + EDGE / 2, u[here].max() - EDGE / 2; n = max(1, round((hi - lo) / o.get("gap", 5.4))); t = (u - lo) / (hi - lo) * n; q = inside > .2; off[q], turn[q] = (np.abs(t - np.round(t)) * (hi - lo) / n)[q], np.round(t)[q]
        elif how == "solid": off[here] = 0
        rim = here & (d < EDGE); on = np.clip((EDGE / 2 - off) * K + .5, 0, 1); on = np.where(here, np.maximum(on, np.clip((EDGE - d) * K + .5, 0, 1)), 0); turn = np.where(rim, 0, turn).astype(int); on = np.maximum(on, np.where(here, np.clip((EDGE - d) * K + .5, 0, 1), 0))
        tone = np.array(c)[turn % 2]; shade = 1 + g.normal(0, .06, 97)[turn % 97]; tone = np.clip(tone * shade[..., None], 0, 1); top[here] = tone[here]; edge = np.where(here, on, edge)
    for _ in range(2):                                      # the soft last point of the outline has the color of its neighbor
        for v in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = left & ~np.roll(left, v, (0, 1)); a[q], top[q], edge[q] = np.roll(a, v, (0, 1))[q], np.roll(top, v, (0, 1))[q], np.roll(edge, v, (0, 1))[q]; left = left & ~q
    # the shadow of each strip falls to the lower right, long and soft
    low = np.zeros((N, N), np.float32)
    for i in range(1, 11): x, y = round(i * .7), round(i * .95); low[y:, x:] = np.maximum(low[y:, x:], edge[:-y, :-x if x else None] * (1 - i / 14))
    a = a * (1.18 - .68 * soft(low, 1))[..., None] * (1 + .03 * grit)[..., None]
    q = -(slope(soft(edge, 2)) @ LIGHT) * K; paper = top + (1 - top) * .10; paper = paper * (1 + .022 * grit)[..., None]; paper = paper * (1 - .20 * np.clip(-q, 0, 1))[..., None]; paper = paper + (1 - np.clip(paper, 0, 1)) * (.34 * np.clip(q, 0, 1))[..., None]
    a = a * (1 - edge[..., None]) + paper * edge[..., None]
    return Image.fromarray((np.concatenate([np.clip(a, 0, 1), whole[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    im = made(job); return im.copy() if px == N else im.resize((px, px), Image.LANCZOS)


RED, ROSE, ORANGE, SUN, LEAF, FOREST, SEA, SKY, BLUE, PLUM, CREAM, BROWN, INK = "#E2433B", "#F48CA0", "#F2843A", "#F8BE3C", "#8CC152", "#2F8A5B", "#1FA6A0", "#72BFEA", "#2F67C4", "#8A56B4", "#FBF0DA", "#9A5F38", "#3B3A5A"

def ray(t):
    """A small petal beside the sun."""
    s, c = math.sin(math.radians(t)), math.cos(math.radians(t)); at = lambda r, w: f"{70 + r * s + w * c:.2f} {38 - r * c + w * s:.2f}"; return f"M{at(23, 0)}C{at(26, -8)} {at(32, -7)} {at(37, 0)}C{at(32, 7)} {at(26, 8)} {at(23, 0)}Z"


# color (or two, turn by turn), shape, how the strip lies: one coil, tight coil, many rolls, or side by side; a line has its width
THINGS = dict(
    phone=[((RED, ORANGE), "M26 26C14 66 42 94 82 82", "tight", 24), ((ORANGE, SUN), disc(34, 24, 21), "coil"), ((ORANGE, SUN), disc(84, 74, 21), "coil")],
    messages=[((SEA, SKY), "M54 6C84 6 106 22 106 46S84 86 54 86C48 86 42 85 37 84L14 102L18 74C8 67 2 57 2 46C2 22 24 6 54 6Z", "rolls", dict(big=13.5, least=5.4)), *[(c, disc(x, 46, 9.5), "tight") for x, c in ((28, CREAM), (54, CREAM), (80, CREAM))]],
    mail=[(SKY, box(2, 16, 104, 78, 3), "fan", dict(at=90, gap=6)), ((BLUE, CREAM), "M2 16H106L54 62Z", "rolls", dict(big=11)), (RED, disc(54, 60, 12), "tight")],
    camera=[(SUN, "M32 26L38 8H70L76 26Z", "fan", dict(gap=5.2)), ((SEA, FOREST), box(2, 24, 104, 74, 12), "rolls", dict(big=9)), (CREAM, disc(54, 61, 30), "tight"), ((PLUM, BLUE), disc(54, 61, 22), "tight"), (RED, disc(91, 38, 6.5), "tight")],
    photos=[(ORANGE, box(2, 6, 104, 96, 4), "coil"), (SKY, box(13, 17, 82, 74), "fan", dict(at=0, gap=6)), (SUN, disc(74, 36, 12), "tight"), ((PLUM, ROSE), "M13 91L40 40L66 91Z", "rolls", dict(big=8)), ((LEAF, FOREST), "M44 91L70 58L95 84V91Z", "rolls", dict(big=8))],
    maps=[((LEAF, FOREST), egg(54, 86, 50, 19), "rolls", dict(big=8.5)), ((RED, ROSE), "M54 92C44 72 24 58 24 34A30 30 0 0 1 84 34C84 58 64 72 54 92Z", "rolls", dict(big=9)), (CREAM, disc(54, 34, 12.5), "tight")],
    calendar=[((SKY, CREAM), box(4, 12, 100, 92, 5), "none", dict(sheet=1)), (RED, "M4 38V17A5 5 0 0 1 9 12H99A5 5 0 0 1 104 17V38Z", "rolls", dict(big=8)), *[(INK, box(x - 5, 3, 10, 20, 5), "tight") for x in (30, 78)], *[(RED if i == 4 else BLUE if i % 2 else SEA, disc(25 + i % 3 * 29, 56 + i // 3 * 28, 10.5), "tight") for i in range(6)]],
    clock=[((SKY, BLUE), disc(54, 54, 52), "tight", dict(full=1)), (CREAM, disc(54, 54, 37), "none", dict(sheet=1)), *[(ORANGE, disc(54 + 28 * s, 54 + 28 * c, 5), "tight") for s, c in ((0, -1), (1, 0), (0, 1), (-1, 0))], (INK, "M54 32V54L69 66", "tight", 7), (RED, disc(54, 54, 7), "tight")],
    music=[((PLUM, ROSE), "M30 14L102 2V26L30 38Z", "fan", dict(at=-9.5, gap=6)), (PLUM, "M35 24V86M97 14V76", "tight", 10), ((ORANGE, SUN), egg(22, 88, 20, 17), "coil"), ((ORANGE, SUN), egg(84, 78, 20, 17), "coil")],
    weather=[*[(SUN, ray(k), "tight") for k in range(0, 360, 45)], ((ORANGE, SUN), disc(70, 38, 22), "coil", dict(full=1)), ((SKY, CREAM), "M24 102A22 22 0 0 1 20 59A27 27 0 0 1 68 50A25 25 0 0 1 84 102Z", "rolls", dict(big=17, least=6.5))],
    settings=[((SKY, BLUE), cog(54, 54, 52, 39, 8, .46, .66), "rolls", dict(big=9, least=6)), (SUN, disc(54, 54, 20), "tight"), (INK, disc(54, 54, 10), "tight")],
    store=[((SUN, CREAM), box(10, 40, 88, 62), "fan", dict(at=90, gap=6.4)), (BROWN, box(20, 58, 26, 44), "fan", dict(at=90, gap=5.4)), (SKY, box(56, 58, 32, 26), "rolls", dict(big=8.5)), *[((RED, ROSE) if i % 2 == 0 else (SUN, CREAM), f"M{2 + i * 20.8:.1f} 6H{22.8 + i * 20.8:.1f}V36A10.4 10.4 0 0 1 {2 + i * 20.8:.1f} 36Z", "fan", dict(at=90, gap=5.4)) for i in range(5)]],
    health=[((RED, ROSE), "M54 102C36 86 2 64 2 34C2 4 42 0 54 26C66 0 106 4 106 34C106 64 72 86 54 102Z", "rolls", dict(big=15, least=6)), (CREAM, "M10 52H34L44 34L58 72L68 52H98", "tight", 9)],
    food=[(BROWN, "M60 44L96 4M72 46L106 14", "tight", 7), ((SUN, CREAM), "M10 54C8 38 24 30 36 34C44 24 62 26 68 34C82 28 98 38 98 54Z", "rolls", dict(big=11)), ((RED, ORANGE), "M2 52H106C106 78 92 90 78 96V104H30V96C16 90 2 78 2 52Z", "coil")],
    home=[(BROWN, box(76, 8, 16, 40), "fan", dict(gap=5.4)), ((SUN, CREAM), box(14, 48, 80, 56), "fan", dict(at=0, gap=6)), ((RED, ORANGE), "M0 56L54 4L108 56Z", "rolls", dict(big=8)), ((SEA, FOREST), "M42 104V80A12 12 0 0 1 66 80V104Z", "fan", dict(at=90, gap=5.4)), (SKY, disc(54, 38, 8), "tight")],
    pets=[((ORANGE, SUN), "M54 50C74 50 90 72 90 86C90 100 76 104 54 98C32 104 18 100 18 86C18 72 34 50 54 50Z", "rolls", dict(big=11)), *[((ROSE, ORANGE), egg(x, y, 12.5, 16), "coil") for x, y in ((14, 48), (39, 22), (69, 22), (94, 48))]],
    video=[((INK, SKY), box(2, 38, 104, 66, 5), "rolls", dict(big=15, least=7)), (RED, "M4 34L100 8L104 22L8 48Z", "fan", dict(at=62, gap=9)), ((SUN, ORANGE), "M40 52L76 71L40 92Z", "coil")],
    browser=[((SEA, SKY), disc(54, 54, 52), "none", dict(sheet=1)), (BLUE, "M54 6V102", "tight", 7), (BLUE, "M6 54H102", "tight", 7), (BLUE, "M54 6C20 28 20 80 54 102C88 80 88 28 54 6Z", "tight", 7), (SEA, disc(54, 54, 48), "tight", 8)],
    files=[((ORANGE, SUN), "M4 26A8 8 0 0 1 12 18H40L50 30H96A8 8 0 0 1 104 38V60H4Z", "tight"), (CREAM, box(16, 36, 76, 40), "fan", dict(gap=5.4)), ((SUN, ORANGE), "M4 54H104V90A8 8 0 0 1 96 98H12A8 8 0 0 1 4 90Z", "rolls", dict(big=15, least=6))],
    notes=[((SUN, CREAM), box(8, 6, 78, 98, 5), "fan", dict(gap=9)), (RED, "M92 26L106 40L62 86L48 72Z", "fan", dict(at=-46, gap=5.6)), (BROWN, "M48 72L62 86L40 94Z", "tight")],
    calculator=[((PLUM, ROSE), box(12, 2, 84, 104, 8), "none"), (SKY, box(23, 13, 62, 21), "fan", dict(gap=5.4)), *[(RED if i == 8 else SUN if i % 3 == 2 else CREAM, disc(32 + i % 3 * 22, 49 + i // 3 * 20.5, 8.4), "tight") for i in range(9)]],
    games=[((LEAF, FOREST), "M4 34H34C26 22 32 6 46 6S66 22 58 34H86V60C98 52 108 60 108 72S98 92 86 84V104H4Z", "rolls", dict(big=15, least=6))],
    contacts=[*[(SUN, box(2, y, 18, 13, 5), "tight") for y in (16, 47, 78)], ((RED, ROSE), box(12, 2, 92, 104, 7), "rolls", dict(big=10, least=6.5)), ((SEA, SKY), "M30 88A28 30 0 0 1 86 88Z", "coil"), (CREAM, disc(58, 38, 16), "tight")],
    wallet=[((LEAF, FOREST), "M14 36L80 6L94 36Z", "fan", dict(at=-24, gap=5.6)), ((BROWN, ORANGE), box(2, 30, 100, 72, 9), "rolls", dict(big=14, least=6)), ((ORANGE, SUN), "M106 50H78A16 16 0 0 0 78 82H106Z", "tight"), (CREAM, disc(80, 66, 7), "tight")],
    bank=[((ORANGE, SUN), "M0 40L54 4L108 40Z", "fan", dict(gap=5.8)), (RED, disc(54, 27, 8.5), "tight"), ((BLUE, INK), box(8, 40, 92, 46), "none"), *[((SKY, CREAM), box(x, 41, 16, 44), "fan", dict(at=90, gap=5.2)) for x in (11, 34, 58, 81)], (ORANGE, box(2, 85, 104, 19), "fan", dict(gap=5.6))],
    shopping=[(BROWN, "M34 42V28A20 20 0 0 1 74 28V42", "tight", 9), ((ROSE, RED), "M10 36H98L104 104H4Z", "fan", dict(at=90, gap=6)), ((SUN, ORANGE), disc(54, 72, 19), "coil")],
    flights=[((RED, ORANGE), turned("M46 38V62L2 82V66Z", 45), "fan", dict(at=20, gap=5.6)), ((RED, ORANGE), turned("M62 38V62L106 82V66Z", 45), "fan", dict(at=70, gap=5.6)), (ORANGE, turned("M48 80L28 98V108H80V98L60 80Z", 45), "tight"), ((SKY, BLUE), turned("M42 104V20A12 18 0 0 1 66 20V104Z", 45), "fan", dict(at=-45, gap=5.6)), (SUN, turned(disc(54, 22, 6), 45), "tight")],
    travel=[(BROWN, "M38 66L46 92M70 66L62 92", "tight", 6), ((RED, SUN), "M54 2C84 2 98 22 98 40C98 58 80 66 70 78H38C28 66 10 58 10 40C10 22 24 2 54 2Z", "fan", dict(at=90, gap=6.4)), ((SUN, ORANGE), "M54 2C68 14 72 24 72 40C72 56 66 66 62 78H46C42 66 36 56 36 40C36 24 40 14 54 2Z", "fan", dict(at=90, gap=6.4)), ((BROWN, ORANGE), box(38, 86, 32, 20, 3), "fan", dict(gap=5.2))],
    car=[((SEA, SKY), "M2 58A10 10 0 0 1 12 48L20 46L34 18H74L92 46L98 48A10 10 0 0 1 106 58V84H2Z", "rolls", dict(big=8, least=5)), (CREAM, "M32 44L41 26H51V44ZM58 44V26H69L79 44Z", "tight"), ((INK, SUN), disc(28, 84, 18), "coil"), ((INK, SUN), disc(80, 84, 18), "coil")],
    train=[(SKY, disc(28, 9, 8), "tight"), (SKY, disc(46, 6, 5.6), "tight"), (INK, "M18 40V22H36V40Z", "fan", dict(at=90, gap=5.6)), ((BLUE, SKY), box(4, 38, 66, 38, 8), "fan", dict(gap=5.8)), ((RED, ORANGE), box(60, 14, 44, 62, 3), "tight"), (CREAM, box(70, 26, 24, 20), "none", dict(sheet=1)), *[((ORANGE, SUN), disc(x, 88, 16), "coil") for x in (20, 54, 88)]],
    fitness=[((SKY, BLUE), "M20 88L88 20", "tight", 11), *[(c, turned(box(x, y, w, h, 4), -45), "fan", dict(at=45, gap=5.6)) for c, x, y, w, h in ((RED, 14, 26, 17, 56), (RED, 77, 26, 17, 56), ((SUN, ORANGE), 0, 36, 14, 36), ((SUN, ORANGE), 94, 36, 14, 36))]],
    news=[((ORANGE, SUN), box(84, 26, 22, 78, 4), "fan", dict(gap=6)), ((SKY, CREAM), box(2, 4, 88, 100, 4), "none", dict(sheet=1)), (RED, box(13, 15, 66, 15), "tight"), ((SEA, SKY), box(13, 40, 33, 33), "coil"), (INK, "M57 45H77M57 58H77M57 71H77M15 87H77", "tight", 6)],
    books=[(RED, "M2 24H106V98H2Z", "none"), ((SKY, CREAM), "M54 26C42 14 24 12 8 14V86C24 84 42 86 54 96Z", "fan", dict(at=6, gap=7)), ((SKY, CREAM), "M54 26C66 14 84 12 100 14V86C84 84 66 86 54 96Z", "fan", dict(at=-6, gap=7)), (SUN, "M70 66L90 64V104L80 94L70 106Z", "fan", dict(at=90, gap=5.4))],
    recorder=[((ORANGE, SUN), box(2, 16, 104, 78, 8), "none"), ((SKY, CREAM), box(12, 25, 84, 42, 6), "none", dict(sheet=1)), ((RED, ROSE), disc(33, 46, 16), "coil"), ((RED, ROSE), disc(75, 46, 16), "coil"), ((BROWN, INK), "M28 94L34 76H74L80 94Z", "fan", dict(gap=5.4))],
    podcasts=[((PLUM, ROSE), "M16 66V52A38 40 0 0 1 92 52V66", "tight", 14), ((ORANGE, SUN), egg(18, 76, 17, 26), "coil"), ((ORANGE, SUN), egg(90, 76, 17, 26), "coil")],
    radio=[(BROWN, "M24 32V20A10 10 0 0 1 34 10H74A10 10 0 0 1 84 20V32", "tight", 8), ((LEAF, FOREST), box(2, 28, 104, 72, 8), "none"), ((CREAM, ORANGE), disc(28, 70, 21), "coil"), ((CREAM, ORANGE), disc(80, 70, 21), "coil"), (SUN, box(14, 35, 80, 11), "fan", dict(at=90, gap=7))],
    tv=[(BROWN, "M32 6L54 28L76 6", "tight", 8), (BROWN, "M26 92L20 104M82 92L88 104", "tight", 8), ((RED, ORANGE), box(2, 26, 104, 70, 10), "tight"), ((SEA, SKY), box(13, 37, 58, 48, 8), "coil"), (SUN, disc(88, 49, 8), "tight"), (SUN, disc(88, 73, 8), "tight")],
    translate=[((SEA, SKY), "M12 2H58A10 10 0 0 1 68 12V54A10 10 0 0 1 58 64H28L10 80V64A10 10 0 0 1 2 54V12A10 10 0 0 1 12 2Z", "none", dict(sheet=1)), ((RED, ROSE), "M50 40H96A10 10 0 0 1 106 50V94A10 10 0 0 1 99 103V108L88 104H50A10 10 0 0 1 40 94V50A10 10 0 0 1 50 40Z", "none", dict(sheet=1)), (INK, "M16 54L30 14L41 46M22 40H38", "solid", 6.4), (INK, "M73 47V55M51 62H95M85 62C81 78 71 89 52 96M61 62C65 78 77 89 96 96", "solid", 6)],
    school=[((RED, ORANGE), "M24 50H84V78C70 94 38 94 24 78Z", "fan", dict(at=90, gap=6)), ((BLUE, SKY), "M54 10L108 40L54 70L0 40Z", "fan", dict(gap=6)), (SUN, "M54 40L93 50V78", "tight", 7), (SUN, "M84 76H102L106 102H80Z", "fan", dict(at=90, gap=5.4))],
    drawing=[((ORANGE, SUN), "M50 6C84 6 106 28 106 56C106 80 86 76 74 80C62 85 74 104 50 104C22 104 2 82 2 55S20 6 50 6Z", "rolls", dict(big=11, least=6.5)), *[(c, disc(x, y, 11.5), "coil") for x, y, c in ((26, 48, RED), (46, 27, SUN), (76, 32, LEAF), (24, 74, BLUE), (48, 86, PLUM))]],
    recipes=[(INK, disc(54, 12, 8.5), "tight"), (INK, "M8 56H100", "tight", 16), ((SUN, ORANGE), "M12 44A42 24 0 0 1 96 44Z", "fan", dict(gap=6)), ((RED, ORANGE), "M14 46H94V88A14 14 0 0 1 80 102H28A14 14 0 0 1 14 88Z", "rolls", dict(big=13, least=6))],
    coffee=[(SKY, disc(36, 14, 10.5), "coil"), (SKY, disc(60, 11, 8), "tight"), ((ORANGE, SUN), "M82 42H90A14 14 0 0 1 90 72H80", "tight", 9), ((RED, ROSE), "M8 32H86V64A28 28 0 0 1 58 92H36A28 28 0 0 1 8 64Z", "fan", dict(gap=6)), ((BROWN, ORANGE), egg(47, 98, 45, 7), "tight")],
    tickets=[((SUN, ORANGE), turned("M2 26H106V44A11 11 0 0 0 106 66V84H2V66A11 11 0 0 0 2 44Z", -14), "fan", dict(at=-14, gap=6.2)), (BROWN, turned("M76 34V76", -14), "tight", 6), ((RED, ROSE), turned(disc(39, 55, 19), -14), "coil")],
    flashlight=[((SUN, CREAM), turned("M32 40L6 2H102L76 40Z", 45), "fan", dict(at=45, gap=6)), ((RED, ORANGE), turned("M30 38H78V52L68 66H40L30 52Z", 45), "tight"), ((SKY, BLUE), turned(box(41, 64, 26, 44, 6), 45), "fan", dict(at=-45, gap=5.6))],
    compass=[(BROWN, box(42, 0, 24, 16, 5), "tight"), ((ORANGE, SUN), disc(54, 58, 48), "tight"), ((SKY, CREAM), disc(54, 58, 36), "none", dict(sheet=1)), (RED, turned("M54 26L67 57H41Z", 40), "tight"), (BLUE, turned("M54 88L67 57H41Z", 40), "tight")],
    scanner=[((SKY, CREAM), "M26 2H82V60H26Z", "none", dict(sheet=1)), (INK, "M37 16H71M37 30H71M37 44H60", "tight", 6), ((PLUM, ROSE), box(2, 54, 104, 50, 9), "fan", dict(gap=6)), (LEAF, "M18 67H90", "tight", 9), (RED, disc(88, 88, 7), "tight")],
    passwords=[((INK, SKY), "M30 54V32A24 24 0 0 1 78 32V54", "tight", 13), ((SUN, ORANGE), box(8, 46, 92, 58, 9), "rolls", dict(big=11, least=6.5)), ((BROWN, ORANGE), "M54 57A13 13 0 0 1 62 80L65 95H43L46 80A13 13 0 0 1 54 57Z", "tight")],
    security=[((BLUE, SKY), "M54 2L104 18V54C104 82 80 98 54 108C28 98 4 82 4 54V18Z", "coil", dict(full=1)), (SUN, "M28 54L47 74L82 36", "solid", 12)],
    assistant=[(INK, "M54 28V14", "tight", 7), (RED, disc(54, 10, 9.5), "tight"), ((ORANGE, SUN), box(0, 48, 14, 32, 5), "tight"), ((ORANGE, SUN), box(94, 48, 14, 32, 5), "tight"), ((SEA, FOREST), box(9, 24, 90, 80, 14), "none"), ((SUN, ORANGE), disc(34, 54, 14.5), "coil"), ((SUN, ORANGE), disc(74, 54, 14.5), "coil"), (CREAM, "M32 87H76", "tight", 10)],
    search=[((BROWN, ORANGE), "M74 74L97 97", "tight", 17), (RED, disc(44, 44, 43), "tight"), ((SKY, BLUE), disc(44, 44, 33), "coil")],
    downloads=[((INK, SKY), "M2 62H22V84H86V62H106V106H2Z", "tight"), ((LEAF, FOREST), "M38 2H70V34H94L54 76L14 34H38Z", "fan", dict(at=90, gap=6))],
    cloud=[((SKY, BLUE), "M26 96A25 25 0 0 1 20 46A34 34 0 0 1 82 38A29 29 0 0 1 84 96Z", "rolls", dict(big=12, least=6)), ((SUN, ORANGE), "M54 38L80 66H65V88H43V66H28Z", "tight")],
    people=[((SEA, SKY), "M0 98A28 32 0 0 1 56 98Z", "tight"), ((PLUM, ROSE), "M52 98A28 32 0 0 1 108 98Z", "tight"), ((ORANGE, SUN), disc(22, 48, 15), "coil"), ((SUN, CREAM), disc(86, 48, 15), "coil"), ((RED, ROSE), "M28 106A26 42 0 0 1 80 106Z", "coil"), ((BROWN, ORANGE), disc(54, 38, 20), "coil")],
    plants=[(FOREST, "M54 76V44", "tight", 7), ((LEAF, FOREST), "M52 70C24 70 6 52 4 26C32 26 52 42 52 70Z", "coil"), ((LEAF, FOREST), "M56 70C84 70 102 52 104 26C76 26 56 42 56 70Z", "coil"), ((ROSE, RED), disc(54, 22, 20), "coil"), ((ORANGE, SUN), "M22 74H86L78 106H30Z", "fan", dict(gap=5.6))],
    sleep=[((SUN, ORANGE), "M60 2A52 52 0 1 0 106 74A44 44 0 0 1 60 2Z", "rolls", dict(big=15, least=5.4)), (SKY, disc(80, 34, 12), "tight"), (SKY, disc(99, 12, 7), "tight")],
    calm=[((SEA, SKY), egg(54, 92, 52, 12), "tight"), ((ROSE, PLUM), "M54 88C22 90 4 68 0 38C30 40 50 58 54 88Z", "coil"), ((ROSE, PLUM), "M54 88C86 90 104 68 108 38C78 40 58 58 54 88Z", "coil"), ((PLUM, ROSE), "M54 90C26 66 28 30 54 2C80 30 82 66 54 90Z", "coil")],
    sports=[((RED, ROSE), disc(48, 58, 47), "tight", dict(full=1)), ((SKY, CREAM), disc(48, 58, 35), "tight", dict(full=1)), ((RED, ROSE), disc(48, 58, 22), "tight", dict(full=1)), (BROWN, "M50 56L90 16", "tight", 7), ((SUN, ORANGE), "M80 14L94 0L96 12L108 14L94 28L82 26Z", "fan", dict(at=-45, gap=5.6))],
    work=[(INK, "M36 30V18A8 8 0 0 1 44 10H64A8 8 0 0 1 72 18V30", "tight", 9), ((BROWN, ORANGE), box(2, 26, 104, 76, 9), "rolls", dict(big=11, least=6)), ((ORANGE, SUN), box(2, 52, 104, 16), "fan", dict(gap=5.4)), (SUN, box(43, 48, 22, 24, 3), "tight")],
    gifts=[((SUN, ORANGE), "M54 30C20 36 6 2 30 2C46 2 54 16 54 30Z", "coil"), ((SUN, ORANGE), "M54 30C88 36 102 2 78 2C62 2 54 16 54 30Z", "coil"), ((SEA, SKY), box(10, 48, 88, 56, 2), "rolls", dict(big=13, least=6)), ((RED, ROSE), box(3, 29, 102, 21, 3), "fan", dict(gap=5.6)), (SUN, box(45, 29, 18, 75), "fan", dict(at=90, gap=5.4))],
    tasks=[((BROWN, ORANGE), box(8, 10, 92, 96, 9), "tight"), ((SKY, CREAM), box(18, 22, 72, 74, 2), "none", dict(sheet=1)), ((SUN, ORANGE), box(34, 0, 40, 22, 6), "tight"), (LEAF, "M28 46L36 55L47 38M28 74L36 83L47 66", "solid", 7), (INK, "M59 47H80M59 75H80", "tight", 7)],
    meetings=[((SUN, ORANGE), "M74 46L106 24V86L74 64Z", "fan", dict(at=90, gap=5.6)), ((PLUM, ROSE), box(2, 16, 80, 78, 11), "rolls", dict(big=9, least=5.6)), ((SEA, SKY), "M17 82A25 24 0 0 1 67 82Z", "tight"), ((CREAM, ORANGE), disc(42, 41, 14), "coil")])

STYLE = dict(name="Rolled Paper", has=tuple(THINGS), draw=draw, halo=.95)
