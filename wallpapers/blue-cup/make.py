"""A white cup from near with three strokes of blue, in the shade of a blue room. The cup is traced as a solid thing: light from one window, its reflection in the glaze, soft shadows. Needs numpy. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *
from render import SCENE

DAY = dict(top="#3A5488", far="#4E6BA2", near="#3B568C", foot="#2C4373", key=1.12, sky=.40, tint="#FFFFFF", cool="#B9CCF2", window=7.0, room="#5C78B4", patch=1.3)
NIGHT = dict(top="#0A1230", far="#17244F", near="#101B40", foot="#0A1230", key=.52, sky=.075, tint="#A8C0FF", cool="#6F8CDC", window=4.5, room="#16255A", patch=3.6)
TILT, FAR_ = math.radians(19), 9.0
WASH, FULL, POOL = lin("#8DB4EE"), lin("#2A5FD0"), lin("#0F2A86")
LIGHT = np.array([-.58, .58, .74], F) / np.linalg.norm([-.58, .58, .74])
unit = lambda v: v / np.sqrt((v * v).sum(-1, keepdims=True))
ease = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))

# ---- The profile of cup and saucer, turned around the upright line: a table of distances over radius and height
TOP = 1.36
wall = lambda y: .47 + .53 * np.clip((y - .13) / (TOP - .13), 0, 1) ** .50
CUP = [(0, .17)] + [(.30, .165), (.44, .175)] + [(float(wall(y)), float(y)) for y in np.linspace(.24, TOP, 44)]
FOOT = [(.40, .16), (.39, .075)]
DISH = [(0, .060)] + [(float(e), float(.060 + .135 * np.clip((e - .50) / 1.0, 0, 1) ** 1.9)) for e in np.linspace(.50, 1.50, 34)]
N, RMAX, YLO, YHI = 700, 3.2, -.6, 2.6


def table():
    r, y = np.meshgrid(np.linspace(0, RMAX, N, dtype=F), np.linspace(YLO, YHI, N, dtype=F)); cup = np.minimum(stroke(r, y, CUP)[0] - .034, stroke(r, y, FOOT)[0] - .045); dish = stroke(r, y, DISH)[0] - .032
    full = polygon(r, y, [(-1, .16), (.44, .16)] + CUP[3:] + [(-1, TOP)]); return cup, dish, full


T = None


def look(t, r, y):
    a, b = np.clip(r / RMAX, 0, .9985) * (N - 1), np.clip((y - YLO) / (YHI - YLO), 0, .9985) * (N - 1); i, j = a.astype(np.int32), b.astype(np.int32); a, b = a - i, b - j; t = t.ravel(); k = j * N + i
    return (t[k] * (1 - a) + t[k + 1] * a) * (1 - b) + (t[k + N] * (1 - a) + t[k + N + 1] * a) * b


def solid(p):
    """The distance to cup, handle and saucer."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = np.hypot(x, z); c = look(T[0], r, y); d = look(T[1], r, y)
    a = .30; hx_, hz = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a); u, v = hx_ - .98, y - .80; q = np.hypot(u, v * .93 + u * .18) - .37
    h = np.hypot(np.maximum(np.abs(q) - .012, 0), hz * .82) - .070; h = np.maximum(h, -look(T[2], r, y) - .0); k = .07; m = np.clip(.5 + .5 * (h - c) / k, 0, 1); c = h * (1 - m) + c * m - k * m * (1 - m)
    return np.minimum(c, d)


def march(o, v, steps, far):
    t = np.zeros(len(o), F); live = np.arange(len(o)); hit = np.zeros(len(o), bool)
    for _ in range(steps):
        d = solid(o[live] + v[live] * t[live, None]); done = d < .0011; hit[live[done]] = True; t[live] += d * .86; live = live[~done & (t[live] < far)]
        if not len(live): break
    if len(live): hit[live] = solid(o[live] + v[live] * t[live, None]) < .012          # rays that graze the rim
    return t, hit


def shade_of(p, soft=5.0):
    """How much of the window a place sees: 1 is all of it."""
    s, t = np.ones(len(p), F), np.full(len(p), .03, F)
    for _ in range(30):
        d = solid(p + LIGHT * t[:, None]); s = np.minimum(s, .5 + .5 * soft * d / t); t = t + np.clip(d, .025, .22)
    s = np.clip(s, 0, 1); return s * s * (3 - 2 * s)


def near_of(p, n):
    """How open a place is."""
    a = np.zeros(len(p), F)
    for i, e in enumerate((.05, .12, .24, .42, .70)): a += np.clip(e - solid(p + n * e), 0, None) * .62 ** i * 2.0
    return np.clip(1 - 1.25 * a, 0, 1)


def window(v, at=(-.80, -.10, .60)):
    """The window as the glaze sees it: two rows of three panes, up on the left."""
    w = np.array(at, F); w = w / np.linalg.norm(w); a = np.cross([0, 1, 0], w).astype(F); a /= np.linalg.norm(a); b = np.cross(w, a).astype(F); d = np.maximum((v * w).sum(-1), 1e-3); x, y = (v * a).sum(-1) / d, (v * b).sum(-1) / d
    s = lambda q, h: ease(h + .02, h - .02, np.abs(q)); m = s(x, .30) * s(y, .50) * ((v * w).sum(-1) > .2); return m * (1 - s(x, .018)) * (1 - s(y - .19, .016)) * (1 - s(y + .19, .016)) * ease(-.52, .10, y)


STROKES = [([(-.66, 1.20), (-.68, .98), (-.56, .74), (-.33, .55)], .175), ([(.03, 1.26), (-.05, 1.00), (-.045, .72), (.02, .42)], .215), ([(.70, 1.13), (.66, .94), (.54, .76), (.36, .60)], .165)]


def paint_on(p):
    """Blue on the outer wall: how much it covers and how deep it is. A loaded brush: thin at first, full in the middle, a pool where it stopped."""
    u, v = np.arctan2(p[:, 0], p[:, 2]), p[:, 1]; a, pig = np.zeros(len(p), F), np.zeros(len(p), F)
    for k, (pts, w) in enumerate(STROKES):
        q = np.array(pts, float); t = np.linspace(0, 1, 40); s = np.linspace(0, 1, len(q)); line = np.c_[[np.polyval(np.polyfit(s, q[:, i], 3), t) for i in (0, 1)]].T; d, l = stroke(u, v, [tuple(e) for e in line]); l = l / l.max() if len(l) and l.max() > 0 else l
        wide = w / 2 * (.16 + .84 * np.clip(l / .70, 0, 1) ** .85) * (1 + .15 * np.exp(-((l - .92) / .13) ** 2)) * (1 + .05 * noise(l * 9, d * 0, 3 + k)); e = d / wide; m = np.clip((1 - e) * wide / .007 + .5, 0, 1)
        hair = noise(l * 3.2, d * 95 * np.sign(u - np.interp(v, line[::-1, 1], line[::-1, 0])), 8 + k); g = .30 + .20 * np.clip((e - .55) / .35, 0, 1) - .12 * np.exp(-(l / .2) ** 2) + .74 * np.clip((l + .16 * e * e - .38) / .62, 0, 1) ** 1.7 + .13 * hair * (1 - l) + .05 * noise(u * 7, v * 7, 5)
        a, pig = np.maximum(a, m), np.where(m > a, g, pig)
    return a, pig


def blue(d):
    c = mix(WASH, FULL, ease(.24, .46, d)); return mix(c, POOL, ease(.58, .96, d))


def paint(name, i, over):
    global T
    if T is None: T = table()
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); tall = name == "tall"; H, W = (390, 180) if tall else (180, 283); cx, cy, s = (-12, -86, 86) if tall else (112, 42, 78)
    fwd = np.array([0, -math.sin(TILT), -math.cos(TILT)], F); up = np.array([0, math.cos(TILT), -math.sin(TILT)], F); aim = np.array([0, .62, 0], F); eye = aim - fwd * FAR_
    ux, uy = (x - cx) / s, (y - cy) / s; v = np.stack([ux, -uy * up[1] + fwd[1] * FAR_, -uy * up[2] + fwd[2] * FAR_], -1).astype(F); v = unit(v)
    # ---- Room and table are one sweep, so there is no edge behind the clock
    t = (y + H) / (2 * H); stops = [0, .30, .56, 1]; cols = np.stack([lin(c[k]) for k in ("top", "far", "near", "foot")]); a = np.stack([np.interp(t, stops, cols[:, j]) for j in range(3)], -1).astype(F)
    a = a * (1 + .035 * fbm(x * .012, y * .016, 3, 2) + .020 * noise(x * .22, y * .9, 4) * ease(-H * .1, H * .35, y))[..., None] * (1 - .20 * np.clip((np.hypot(x / W, y / H * .75) - .55) / .8, 0, 1) ** 1.5)[..., None]
    down = np.where(v[..., 1] < -.02, -eye[1] / np.minimum(v[..., 1], -.02), 60); ground = eye + v * down[..., None]; gx, gz = ground[..., 0], ground[..., 2]
    # the window on the table, thrown long and soft
    lx, lz = gx + .35, gz - 1.9; q = lx * .80 + lz * .60, -lx * .60 + lz * .80; pane = lambda e, a_, b_: ease(a_ - .16, a_ + .16, e) * ease(b_ + .16, b_ - .16, e); pat = pane(q[0], -2.2, .1) * (pane(q[1], -1.35, -.10) + pane(q[1], .10, 1.35)) * (1 - pane(q[0], -1.12, -.98) * .8); a = a * (1 + c["patch"] * .42 * pat * ease(3.6, .2, np.abs(gz - 1.6)))[..., None]
    # ---- Shadow and mirror of the cup on the table
    m = (np.abs(ux) < 3.0) & (uy > -1.2) & (uy < 2.6) & (down < 40); p = ground[m]; p[:, 1] = 0; n = np.zeros_like(p); n[:, 1] = 1; sh = shade_of(p + n * .004, 3.2); op = near_of(p, n); f = ease(3.0, 1.9, np.abs(ux[m])) * ease(2.6, 1.7, uy[m]) * ease(-1.2, -.6, uy[m]); dark = 1 - (1 - (.50 + .50 * sh) * (.35 + .65 * op)) * f
    r = v[m] * np.array([1, -1, 1], F); o = p + n * .01; mt, mh = march(o, r, 40, 4); mir = np.zeros(len(p), F); fade = np.exp(-mt / .30) * (.08 + .5 * (1 - np.abs(v[m][:, 1])) ** 5) * mh; g = a[m] * dark[:, None]; a[m] = g + lin(c["cool"]) * (fade * (.55 if i == 1 else .14))[:, None]
    # ---- The cup itself, looked at with four rays for a dot along its outline
    box = (np.abs(ux) < 1.95) & (np.abs(uy) < 1.75); base = v[box]; back = a[box]; total = np.zeros_like(back); cov = np.zeros(len(back), F); step = 360 / min(w, h) / over / s / FAR_
    for jx, jy in ((-.25, -.25), (.25, .25), (-.25, .25), (.25, -.25)):
        d = base + np.array([1, 0, 0], F) * (jx * step) + up * (jy * step); d = unit(d); o = np.broadcast_to(eye, d.shape) + d * 6.2; tt, hit = march(o, d, 120, 7); out = back.copy()
        if hit.any():
            d = d[hit]; p = o[hit] + d * tt[hit, None]; e = .009; n = unit(np.stack([solid(p + np.array(k, F) * e) - solid(p - np.array(k, F) * e) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)); q = p + n * .012; lit = np.clip((n * LIGHT).sum(-1) * .86 + .14, 0, 1) * shade_of(q, 4.5); op = near_of(q, n)
            skin = np.broadcast_to(lin("#F6F8FD"), p.shape).copy(); rad = np.hypot(p[:, 0], p[:, 2]); outer = (p[:, 1] > .22) & (p[:, 1] < TOP + .02) & (rad > wall(p[:, 1]) + .008) & (rad < wall(p[:, 1]) + .055); pa, pg = paint_on(p); hx_ = p[:, 0] * math.cos(.30) + p[:, 2] * math.sin(.30); pa = pa * outer; skin = mix(skin, blue(pg), pa * .97)
            col = skin * (lin(c["tint"]) * c["key"] * lit[:, None] + lin(c["cool"]) * (c["sky"] * (.55 + .45 * n[:, 1]) * op)[:, None] + lin(c["room"]) * (.42 * (1 - lit) * op * np.clip(.6 + .4 * n[:, 0], 0, 1))[:, None])
            col = col * mix(np.ones(3, F), lin("#7E9DDC"), (1 - op) * .55); re = d - 2 * (d * n).sum(-1, keepdims=True) * n; fr = .045 + .955 * (1 - np.clip(-(d * n).sum(-1), 0, 1)) ** 5
            away = ease(.02, .16, solid(q + re * .22)); col = col * (1 - fr[:, None]) + (lin(c["room"]) * (.9 + .5 * np.clip(re[:, 1:2], -1, 1)) + (np.where(outer, .55 * window(re, (-.74, -.52, .42)), window(re)) * c["window"] * away)[:, None] * lin(c["tint"])) * np.minimum(fr, .55)[:, None]; out[hit] = film(col)
        total += out / 4; cov += hit / 4
    a[box] = total; depth = np.interp(t, [0, .3, 1], [.05, .15, .8]).astype(F); k = np.zeros(len(back), F) + depth[box]; depth[box] = np.where(cov > .5, .72, k); front = np.zeros(x.shape, F); front[box] = cov
    return np.clip(fine(a), 0, 1), front, depth


if __name__ == "__main__":
    both(__file__, {"name": "Blue Cup", "about": "A white cup from near with three strokes of blue, in the shade of a blue room.", "added": "2026-12-28", "tags": ["cup", "porcelain", "blue", "brush", "tea", "still life", "calm", "day and night"]}, paint, {"tall": 0.256, "wide": 0.379})
