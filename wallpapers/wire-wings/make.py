"""A window sill, late in the day. On a wire stem sits a dragonfly somebody threaded from glass beads; the light goes through its wings and lies in colors on the sill. By night the moon stands behind one wing. The wide picture has a longer sill, with a flower in a glass and a snail.
Drawn bead by bead with tools/styles/glassbeads.py. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image
from render import SCENE
from two import both, fine
from craft import blur
from glassbeads import *
from topiary import polar

SILL = {"tall": 951, "wide": 568}
BACK, LEAN = (55, 33), 74.                                          # where the wings sit, and how the body hangs


# ---- The things. Each is a list of (beads, glass): glass lets through what is behind it.
def wing(ang, long, wide, no, night):
    """Points along ang from the back: an edge of wire, a vein, and cut glass."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); n = np.array([-d[1], d[0]]); o = np.array(BACK) + d * 5; u = np.linspace(0, 1, 40); half = np.maximum(wide * .5 * np.sin(np.pi * u ** .72) ** .62, 1.1 * (1 - u)); p = np.concatenate([o + d * (u * long)[:, None] + n * half[:, None], (o + d * (u * long)[:, None] - n * half[:, None])[::-1]]); b = Beads()
    cols = ("#8FE0F4", "#A9D2FF", "#CFEFFA", "#8FE0F4", "#C6B8FF", "#A5F0DC", "#A9D2FF", "#F3C4E6") if night else ("#2FB6E2", "#4C8DF5", "#62D3EE", "#2FB6E2", "#8A74F2", "#35CFA6", "#4C8DF5", "#EE79BE")
    b.fill(p, cols[0], 5.0, ang, 0, turn=18, dome=.2, pick=lambda x, y: cols[int(dice(int(x * 3), int(y * 3), no) * 7.99)], finish="glass", kind="cut", loops=False, base=False); w = "#C9D2DE" if night else "#41607F"; b.wire([o, o + d * long * .96], 1., w); b.wire(np.concatenate([p, p[:1]]), 1.7, w); return b


def stem():
    b = Beads(); p = path("M46 92C44 74 47 58 51 42C53 34 53 26 52 18"); b.wire(p, 2., twist=True); b.row(p[int(len(p) * .05):int(len(p) * .95)], 4.4, [LEAF, "#5DBB4A"], h=4., wire=False); b.wire(disc(46, 92.5, 9, 2.2), 1.6); b.bead(46, 89.5, 13, 8, AMBER, 0, "oval"); b.wire("M46 82C40 80 34 76 30 71", 1.4); b.bead(24, 65, 20, 11, "#6CCB52", 222, "drop", light=1.1); b.bead(33, 73.5, 5, 5, "#5DBB4A"); return b


def body():
    b = Beads(); ax = np.array([math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))]); n = np.array([-ax[1], ax[0]]); at = lambda u, v=0: np.array(BACK) + ax * u + n * v; tail = lambda u: at(u, -.0035 * max(u - 8, 0) ** 2)
    for s in (-1, 1):
        for u, l in ((-6, -9), (-2, -4), (3, 3)): b.wire([at(u, s * 5), at(u + l * .5, s * 10.5), (50.5 + .4 * s, at(u + l * 1.3)[1])], 1.1, "#5A6478")
    with b.part(.5, 1.6):
        for k in range(8, -1, -1): z = (9.4, 8.6, 8.8, 8.4, 8., 7.6, 7.2, 6.8, 6.3)[k]; u = 10.5 + 4.9 * k; b.bead(*tail(u), 5.2, z, (TEAL, TEAL, BLUE)[k % 3], LEAN + u * .35, light=1.12); b.bead(*tail(u + 2.6), 2., z * .8, GOLD, LEAN + u * .35)
        b.bead(*tail(54.3), 5.6, 5.2, VIOLET, LEAN, "cut")
    with b.part(.5, 1.6): [b.bead(*at(u), z, h, c, LEAN, light=l) for u, z, h, c, l in ((7.2, 5.6, 12.5, TEAL, 1.), (-4.6, 5.8, 13.5, TEAL, 1.15), (1.4, 7.2, 16.5, BLUE, 1.1))]
    with b.part(.5, 1.2): b.bead(*at(-8.2), 6, 9.5, BLUE, LEAN, light=1.1); b.bead(*at(-12.6), 7, 9, TEAL, LEAN)
    with b.part(.4, 1.): [b.bead(*at(-13.6, s * 5.), 9.4, 9., RUBY, LEAN + 20 * s, "cut", light=1.12) for s in (-1, 1)]
    return b


def dragonfly(night): return [(stem(), 0), *[(wing(a, l, w, k, night), 1) for k, (a, l, w) in enumerate(((-16, 49, 19), (13, 43, 17), (166, 49, 19), (137, 42, 17)))], (body(), 0)]


def flower(night):
    """A blue flower and a bud in a small glass of water; the foot at y = 92."""
    a = Beads(); a.row("M44 88C46 66 42 50 45 34", 4.6, [LEAF, "#5DBB4A"], h=5); a.row("M52 88C54 70 62 62 66 50", 4.6, [LEAF, "#5DBB4A"], h=5); a.bead(30, 58, 21, 9.5, "#6CCB52", 38, "drop"); a.bead(67, 46, 11, 14, PINK, 14, "oval"); a.bead(66, 53, 6, 5, LEAF, 0, "oval")
    for k in range(9): x, y = polar((45, 28), 11.5, k * 40 + 12); a.bead(x, y, 15, 9.6, "#5AA2FF" if k % 2 else BLUE, k * 40 + 12, "oval", light=lit_((x - 45) / 26, (y - 28) / 26))
    with a.part(.5, 1.2): a.coil(45, 28, 6.6, SUN, 4.4, core=AMBER)
    g = Beads(); g.fill("M30 60L68 60L64 92L34 92Z", "#BFE6F2", 5.2, bend=.13, turn=60, dome=.3, pick=lambda x, y: "#6CC6EA" if y > 68 else None, finish="glass", loops=False, base=False); return [(a, 0), (g, 1)]


def snail(night):
    """Looking to the left; the foot at y = 92."""
    b = Beads(); [(b.wire(p, 1.3), b.bead(x, y, 4.6, 4.6, RUBY, 0, "cut")) for p, x, y in (("M22 74C20 66 16 62 13 60", 12, 58), ("M26 73C27 65 26 60 25 57", 25, 55))]
    b.row("M20 78C24 84 28 89 36 89", 6.5, "#5CC9B4", h=12); b.row("M34 89.4C52 90 76 90 96 90.4", 6.2, ["#5CC9B4", "#46B8C4"], h=8.4); b.bead(100, 91, 7, 5.4, "#46B8C4", 6, "drop"); b.bead(23, 77.5, 13, 12.5, "#5CC9B4", 0, "oval")
    with b.part(.5, 1.8): b.coil(60, 66, 22, [AMBER, CORAL, SUN, AMBER], 5.6, core=RUBY, form=.8)
    return [(b, 0)]


# ---- The room
def star(s, x, y, r, c, much):
    q = s.box_(x - r * 3, y - r * 3, x + r * 3, y + r * 3); u, v = np.abs(s.x[q] - x) / r, np.abs(s.y[q] - y) / r; s.C[q] += (np.clip(np.exp(-u * 2.2 - v * 16) + np.exp(-v * 2.2 - u * 16) + .8 * np.exp(-(u * u + v * v) * 9), 0, 1) * much)[..., None] * c


class Room:
    def __init__(s, name, over, night):
        s.w, s.h = SCENE[name]; s.k, s.night, s.name = over, night, name; s.W, s.H = round(s.w * over), round(s.h * over); s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(F); s.x = (s.x + .5) / over; s.y = (s.y + .5) / over; s.C = np.zeros((s.H, s.W, 3), F); s.A = np.zeros((s.H, s.W), F); s.near = np.zeros((s.H, s.W), F); s.sill = SILL[name]

    def box_(s, x0, y0, x1, y1): k = s.k; return np.s_[max(0, int(y0 * k)):min(s.H, int(y1 * k) + 1), max(0, int(x0 * k)):min(s.W, int(x1 * k) + 1)]

    def outside(s, moon, bars):
        """Sky, a garden far out of focus, and the frame of the window."""
        at = s.y / s.sill; stops = [(0, "#0B1530"), (.6, "#16264A"), (1, "#304A74")] if s.night else [(0, "#315E85"), (.56, "#44728F"), (.69, "#8BACAE"), (.80, "#E3C08C"), (.90, "#F2BE76"), (1, "#F5CC88")]
        s.C[:] = np.stack([np.interp(at, [a for a, _ in stops], [rgb(c)[i] for _, c in stops]) for i in range(3)], -1); n = 34 if s.name == "tall" else 60; z = 1 if s.name == "tall" else .72
        for k in range(n):
            u, v, r = dice(k, 1, 3) * s.w, s.sill * (.77 + .26 * dice(k, 2, 3)), (36 + 78 * dice(k, 3, 3)) * z; q = s.box_(u - r - 14, v - r - 14, u + r + 14, v + r + 14); d = np.hypot(s.x[q] - u, s.y[q] - v); m = np.clip((r - d) / 16 + .5, 0, 1) * (.24 + .10 * np.clip(d / r, 0, 1) ** 4); c = rgb(("#1D3A4A", "#2A4668", "#4A5668")[k % 3] if s.night else ("#5F9150", "#FFDD94", "#7FAA62", "#FFC67A")[k % 4]); s.C[q] += (c - s.C[q]) * m[..., None]
        if s.night: x, y, r = moon; d = np.hypot(s.x - x, s.y - y); s.C += (rgb("#FBF3D6") - s.C) * (np.clip((r - d) / 5 + .5, 0, 1) * (.90 + .10 * cloudy(s.x, s.y, 26, 4)))[..., None]; s.C += (.24 * np.exp(-(d / (r * 2.5)) ** 2) * step(s.sill * .5, s.sill * .68, s.y))[..., None] * rgb("#CFDCFF")
        bar = np.zeros_like(s.A); f = np.zeros_like(s.A)
        for x, half in bars: m = np.clip((half - np.abs(s.x - x)) / 2.5 + .5, 0, 1) * (s.y < s.sill); u = (s.x - x) / half; f = np.where(m > 0, 1. - .16 * u - .10 * np.exp(-((np.abs(u) - .55) / .10) ** 2) + .02 * cloudy(s.x * 2, s.y * .12, 8, 4), f); bar = np.maximum(bar, m)
        s.C += (rgb("#2C3A55" if s.night else "#DDD1B8") * f[..., None] - s.C) * bar[..., None]; s.A = np.maximum(s.A, bar); s.near = np.maximum(s.near, bar * .45)

    def inside_(s, panes):
        """The sill and the wall below it. Another window throws a little light across the wall."""
        x, y, b = s.x, s.y, s.sill; deep = 70; t = np.clip((y - b) / (s.h - b), 0, 1); w = rgb("#1B2942" if s.night else "#3D6472") * (1. - .26 * t + .05 * cloudy(x, y, 420, 3) + .030 * cloudy(x, y, 70, 9) + .012 * cloudy(x * .25, y * 2., 7, 5))[..., None]; w *= (1 - .060 * np.exp(-((np.mod(x + 59, 300) - 150) / 6) ** 2))[..., None]
        k = x + .62 * (y - b); soft_ = 46 + 90 * t; fall = step(b + 60, b + 270, y) * step(b + (1000 if s.name == "tall" else 760), b + 330, y); m = sum(step(p - soft_, p + soft_, k) * step(q + soft_, q - soft_, k) for p, q in panes) * fall; leaf = .74 + .26 * np.clip(.5 + 1.1 * cloudy(k * .9, y * .7, 130, 12), 0, 1); w += (m * leaf * (.045 if s.night else .080))[..., None] * rgb("#9FC0FF" if s.night else "#FFD9A0"); s.C = np.where((y >= b)[..., None], w, s.C)
        u = (y - b) / deep; top = (y >= b) & (y < b + deep); lip = (y >= b + deep) & (y < b + deep + 22); s.C = np.where(top[..., None], rgb("#40506F" if s.night else "#D2C6AC") * (1.02 - .12 * u + .035 * cloudy(x * .12, y * 2, 8, 4) + .02 * cloudy(x * .3, y * 3, 5, 6))[..., None], s.C); s.C = np.where(lip[..., None], rgb("#2A3753" if s.night else "#A79F8B") * (1.05 - .012 * (y - b - deep))[..., None], s.C); s.C *= (1 - .38 * np.exp(-np.clip(y - b - deep - 22, 0, None) / 26) * (y >= b + deep + 22))[..., None]; s.A = np.where(y >= b, 1, s.A).astype(F); s.near = np.where(y >= b, np.where(y < b + deep, .60, .50), s.near).astype(F)

    def stand(s, things, x, foot, z, glints=(), slant=1.5):
        """Things made of beads: x of their middle (54), foot: where y = 92 stands; z: scene pixels to a unit."""
        k = s.k; n = round(N / K * z * k); X, Y = round((x - 54 * z) * k), round((foot - 92 * z) * k); P = []
        for b, glass in things: a = np.dstack([np.clip(b.C, 0, 1) * b.A[..., None], b.A]); r = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((n, n), Image.LANCZOS), F) for i in range(4)]); al = np.clip(r[..., 3], 0, 1); P.append((np.clip(r[..., :3] / np.maximum(al, 1e-3)[..., None], 0, 1), al, glass))
        full = np.zeros((n, n, 4), F)                     # the light that went through, laid down in color on the sill
        for c, a, glass in P: full[..., :3] = full[..., :3] * (1 - a[..., None]) + c * a[..., None]; full[..., 3] = np.maximum(full[..., 3], a * (.55 if glass else .62))
        r = round(54 * k * z / 5); g = full[:round(92.6 * z * k)][::-1]; g = np.asarray(Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGBA").resize((n, r), Image.BOX), F) / 255; sh = np.zeros((s.H, s.W, 4), F)
        for j in range(r):
            y, o = round((foot - 3) * k) + j, X + round(j * slant); a, e = max(o, 0), min(s.W, o + n)
            if 0 <= y < s.H and e > a: sh[y, a:e] = g[j, a - o:e - o]
        sh = blur(sh, 2.2 * k); m = sh[..., 3:]; tint = np.where(m > .02, sh[..., :3] / np.maximum(m, .02), 0); tint = tint / np.maximum(tint.max(-1, keepdims=True), .05); on = ((s.y < s.sill + 70) & (s.y >= s.sill))[..., None] * m; s.C = s.C * (1 - on * (.62 - .50 * tint)) + on * tint ** 2 * (.10 if s.night else .18)
        cool = np.array([.66, .78, 1.06], F) if s.night else np.array([1.03, 1., .96], F); y0, y1, x0, x1 = max(Y, 0), min(Y + n, s.H), max(X, 0), min(X + n, s.W); q, t = np.s_[y0:y1, x0:x1], np.s_[y0 - Y:y1 - Y, x0 - X:x1 - X]
        for c, a, glass in P:
            c, a = c[t], a[t][..., None]; behind = s.C[q].copy(); c = c * cool * (.92 if s.night else (.98 if glass else 1.02))
            if glass: hue = c / np.maximum(c.max(-1, keepdims=True), .05); lum = c.mean(-1, keepdims=True); see = (.60 if s.night else .40) * (1 - np.clip((lum - .62) / .25, 0, 1)); c = c * (1 - see) + behind * (.45 + .62 * hue) * see * 1.10 + np.clip(lum - .78, 0, 1) * .15
            s.C[q] = behind * (1 - a) + c * a; s.A[q] = np.maximum(s.A[q], a[..., 0]); s.near[q] = np.maximum(s.near[q], a[..., 0] * .72)
        c = rgb("#E6EEFF" if s.night else "#FFFBEA")
        for u, v, r, much in glints: star(s, x + (u - 54) * z, foot + (v - 92) * z, r * z / 5, c, much)

    def loose(s, beads):
        """Beads that were left over."""
        for x, y, w, h, c, a, kind in beads: b = Beads(); b.bead(54, 90 - h / 2, w, h, c, a, kind, ground=False); s.stand([(b, 0)], x, s.sill + y, 5 if s.name == "tall" else 3.4)

    def lamp(s, x):
        if s.night: d = np.hypot((s.x - x) / 1.2, s.y - s.sill); s.C += (np.exp(-(d / 360) ** 2) * .10)[..., None] * rgb("#FFC070") * (s.y >= s.sill)[..., None]


WINGS = [(*polar(BACK, l, a), r, m) for a, l, r, m in ((-18, 38, 17, .95), (-12, 25, 10, .7), (-22, 47, 11, .8), (11, 34, 13, .8), (173, 40, 15, .9), (169, 24, 10, .7), (139, 33, 13, .8))]


def paint(name, i, over):
    s = Room(name, over, i == 3); b = s.sill; n = s.night
    if name == "tall":
        z, x = 5., 541; s.outside((x + 35 * z, b + 26 - 69 * z, 59), [(0, 34), (1082, 34)]); s.inside_([(560, 860), (960, 1260)]); s.loose([(812, 44, 7, 6, RUBY, 10, "oval"), (850, 57, 6, 5.4, SUN, 0, "cut"), (884, 41, 9, 4.6, BLUE, -14, "tube")]); s.stand(dragonfly(n), x, b + 26, z, WINGS); s.lamp(150)
    else:
        z, x = 3.15, 985; s.outside((x + 35 * z, b + 20 - 68 * z, 35), [(0, 40), (432, 15), (1768, 15), (2200, 40)]); s.inside_([(700, 1120), (1290, 1710), (1900, 2300)]); s.stand(flower(n), 640, b + 26, 2.75); s.loose([(1210, 36, 7, 6, RUBY, 10, "oval"), (1240, 50, 6, 5.4, SUN, 0, "cut"), (1266, 34, 9, 4.6, BLUE, -14, "tube"), (520, 46, 7, 6, TEAL, 0, "oval")]); s.stand(snail(n), 1480, b + 34, 2.7); s.stand(dragonfly(n), x, b + 20, z, WINGS); s.lamp(300)
    return fine(np.clip(s.C, 0, 1) ** 2.2, .006), np.clip(s.A, 0, 1), np.clip(s.near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Wire Wings", "about": "A dragonfly of glass beads on a window sill, colored light at its feet. At night the moon shines through its wing.", "added": "2026-12-29", "tags": ["beads", "glass", "dragonfly", "window", "handmade", "garden", "sunset", "moon", "calm", "day and night"]}, paint, {"tall": .2197, "wide": .2170}, over=1.5, jobs=2, quality=92)
