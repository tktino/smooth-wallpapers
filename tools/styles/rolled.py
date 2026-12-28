"""Rolled Paper: strips of colored paper, rolled up and standing on edge, seen from right above. There are only the pale edges of the paper, the dark between them and the shadow that each strip throws. The strips are wide enough to hold at the size of home."""
from functools import lru_cache
from PIL import Image
from pen import *
from bag import disc, egg, box, rgb
from mosaic import N, LIGHT, edt, soft, cloudy, step, slope, fit

K = N / 108
YS, XS = np.mgrid[0:N, 0:N].astype(np.float32) / K
LOOSE, TIGHT, EDGE = 5.6, 3.9, 2.6                          # from one turn to the next, and how wide an edge is


def turns(d, x, y, cx, cy, gap, way, start):
    """A strip that winds inward from the outline: which turn, and how far from the middle of its edge."""
    t = d / gap + way * np.arctan2(y - cy, x - cx) / 2 / math.pi + start; n = np.floor(t); return n, np.abs(t - n - .5) * gap


def packed(free, big, g):
    """Rolls that touch each other and the wall, large ones first."""
    d = free.copy(); out = []; noise = g.uniform(0, .25, d.shape)
    while len(out) < 60:
        r = min(d.max(), big)
        if r < 3.3: break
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
        d = np.where(here, soft(edt(here) / K, 2), 0); turn = np.zeros((N, N)); off = np.full((N, N), 99.); a[here] = c[0] * (.88, .85, .80) if o.get("sheet") else c[0] * (.60, .52, .48)
        f_ = np.where(m > .5, soft(edt(m > .5) / K, 2), 0) if o.get("full") else d; deep = f_.max(); inside = f_ - EDGE; cx, cy = [v / K for v in np.unravel_index(f_.argmax(), d.shape)[::-1]]; one = 0
        if how in ("coil", "tight"):
            gap = LOOSE if how == "coil" else TIGHT; n = max(1, round((deep - EDGE) / gap)); gap = max((deep - EDGE) / n, 3.6) if deep > EDGE + 2 else gap
            q = inside > .8; t, f = turns(inside, XS, YS, cx, cy, gap, g.choice((-1, 1)), 0); off[q], turn[q] = f[q], 1
        elif how == "rolls":
            for x, y, R in packed(np.where(here, inside, 0), o.get("big", 12), g):
                rho = np.hypot(XS - x, YS - y); q = rho < R; n = max(1, round(R / LOOSE + .2)); gap = R / (n + .15); t, f = turns(R - rho, XS, YS, x, y, gap, g.choice((-1, 1)), g.uniform()); f = np.where(R - rho < EDGE * .92, np.abs(R - rho - EDGE * .46), f); off[q], turn[q] = f[q], one; one += 1
        elif how == "fan":
            w = math.radians(o.get("at", 0)); u = -XS * math.sin(w) + YS * math.cos(w); lo, hi = u[here].min() + EDGE / 2, u[here].max() - EDGE / 2; n = max(1, round((hi - lo) / o.get("gap", 5.4))); t = (u - lo) / (hi - lo) * n; q = inside > .2; off[q], turn[q] = (np.abs(t - np.round(t)) * (hi - lo) / n)[q], np.round(t)[q]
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
    messages=[((SEA, SKY), "M54 6C84 6 106 22 106 46S84 86 54 86C48 86 42 85 37 84L14 102L18 74C8 67 2 57 2 46C2 22 24 6 54 6Z", "rolls", dict(big=9)), *[(c, disc(x, 46, 9.5), "tight") for x, c in ((28, CREAM), (54, CREAM), (80, CREAM))]],
    mail=[(SKY, box(2, 16, 104, 78, 3), "fan", dict(at=90, gap=6)), ((CREAM, SKY), "M2 16H106L54 62Z", "rolls", dict(big=11)), (RED, disc(54, 60, 12), "tight")],
    camera=[(SUN, "M32 26L38 8H70L76 26Z", "fan", dict(gap=5.2)), ((SEA, FOREST), box(2, 24, 104, 74, 12), "rolls", dict(big=9)), (CREAM, disc(54, 61, 30), "tight"), ((PLUM, BLUE), disc(54, 61, 22), "tight"), (RED, disc(91, 38, 6.5), "tight")],
    photos=[(ORANGE, box(2, 6, 104, 96, 4), "coil"), (SKY, box(13, 17, 82, 74), "fan", dict(at=0, gap=6)), (SUN, disc(74, 36, 12), "tight"), ((PLUM, ROSE), "M13 91L40 40L66 91Z", "rolls", dict(big=8)), ((LEAF, FOREST), "M44 91L70 58L95 84V91Z", "rolls", dict(big=8))],
    maps=[((LEAF, FOREST), egg(54, 86, 50, 19), "rolls", dict(big=8.5)), ((RED, ROSE), "M54 92C44 72 24 58 24 34A30 30 0 0 1 84 34C84 58 64 72 54 92Z", "rolls", dict(big=9)), (CREAM, disc(54, 34, 12.5), "tight")],
    calendar=[(CREAM, box(4, 12, 100, 92, 5), "none", dict(sheet=1)), (RED, "M4 38V17A5 5 0 0 1 9 12H99A5 5 0 0 1 104 17V38Z", "rolls", dict(big=8)), *[(INK, box(x - 5, 3, 10, 20, 5), "tight") for x in (30, 78)], *[(RED if i == 4 else BLUE if i % 2 else SEA, disc(25 + i % 3 * 29, 56 + i // 3 * 28, 10.5), "tight") for i in range(6)]],
    clock=[((SKY, BLUE), disc(54, 54, 52), "tight"), (CREAM, disc(54, 54, 37), "none", dict(sheet=1)), *[(ORANGE, disc(54 + 28 * s, 54 + 28 * c, 5), "tight") for s, c in ((0, -1), (1, 0), (0, 1), (-1, 0))], (INK, "M54 32V54L69 66", "tight", 7), (RED, disc(54, 54, 7), "tight")],
    music=[((PLUM, ROSE), "M30 14L102 2V26L30 38Z", "fan", dict(at=-9.5, gap=6)), (PLUM, "M35 24V86M97 14V76", "tight", 10), ((ORANGE, SUN), egg(22, 88, 20, 17), "coil"), ((ORANGE, SUN), egg(84, 78, 20, 17), "coil")],
    weather=[*[(SUN, ray(k), "tight") for k in range(0, 360, 45)], ((ORANGE, SUN), disc(70, 38, 22), "coil", dict(full=1)), ((CREAM, SKY), "M24 102A22 22 0 0 1 20 59A27 27 0 0 1 68 50A25 25 0 0 1 84 102Z", "rolls", dict(big=14))],
    settings=[((SKY, BLUE), cog(54, 54, 52, 39, 8, .46, .66), "rolls", dict(big=9)), (SUN, disc(54, 54, 20), "tight"), (INK, disc(54, 54, 10), "tight")],
    store=[(CREAM, box(10, 40, 88, 62), "fan", dict(at=90, gap=6.4)), (BROWN, box(20, 58, 26, 44), "fan", dict(at=90, gap=5.4)), (SKY, box(56, 58, 32, 26), "rolls", dict(big=8.5)), *[((RED, ROSE) if i % 2 == 0 else CREAM, f"M{2 + i * 20.8:.1f} 6H{22.8 + i * 20.8:.1f}V36A10.4 10.4 0 0 1 {2 + i * 20.8:.1f} 36Z", "fan", dict(at=90, gap=5.4)) for i in range(5)]],
    health=[((RED, ROSE), "M54 102C36 86 2 64 2 34C2 4 42 0 54 26C66 0 106 4 106 34C106 64 72 86 54 102Z", "rolls", dict(big=11)), (CREAM, "M10 52H34L44 34L58 72L68 52H98", "tight", 9)],
    food=[(BROWN, "M60 44L96 4M72 46L106 14", "tight", 7), ((SUN, CREAM), "M10 54C8 38 24 30 36 34C44 24 62 26 68 34C82 28 98 38 98 54Z", "rolls", dict(big=11)), ((RED, ORANGE), "M2 52H106C106 78 92 90 78 96V104H30V96C16 90 2 78 2 52Z", "coil")],
    home=[(BROWN, box(76, 8, 16, 40), "fan", dict(gap=5.4)), ((SUN, CREAM), box(14, 48, 80, 56), "fan", dict(at=0, gap=6)), ((RED, ORANGE), "M0 56L54 4L108 56Z", "rolls", dict(big=8)), ((SEA, FOREST), "M42 104V80A12 12 0 0 1 66 80V104Z", "fan", dict(at=90, gap=5.4)), (SKY, disc(54, 38, 8), "tight")],
    pets=[((ORANGE, SUN), "M54 50C74 50 90 72 90 86C90 100 76 104 54 98C32 104 18 100 18 86C18 72 34 50 54 50Z", "rolls", dict(big=11)), *[((ROSE, ORANGE), egg(x, y, 12.5, 16), "coil") for x, y in ((14, 48), (39, 22), (69, 22), (94, 48))]])

STYLE = dict(name="Rolled Paper", has=tuple(THINGS), draw=draw, halo=.95)
