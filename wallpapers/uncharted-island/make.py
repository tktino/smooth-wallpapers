"""A sheet of an old sea chart, cut into copper: an island that is on no other map, much empty water, and a small ship on its way. No name stands on it. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE
from two import both, fine

DAY = dict(sea=("#3E5C69", "#4C6C79"), line="#1B3440", pale="#6F8D98", land="#E9DDC0", shade="#C9B78F", ink="#1C2C40", red="#B02A24", glow=0.)
NIGHT = dict(sea=("#12212C", "#1B2F3B"), line="#071119", pale="#3B5665", land="#8FA0A2", shade="#5C7078", ink="#0B1622", red="#C2503A", glow=1.)


def ease(a, b, x): return step(a, b, x).astype(F)


def away(on, cell):
    """How far every place of a map is from the land, in units."""
    big = 1e6; h, w = on.shape; g = np.where(on, 0, big).astype(F)
    for i in range(1, h): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(h - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    d = np.empty_like(g); j = np.arange(w, dtype=F); q = (j[:, None] - j[None, :]) ** 2
    for i in range(h): d[i] = np.sqrt((q + (g[i] ** 2)[None, :]).min(1))
    return d * cell


def pick(m, u, v, cell, half):
    """The map m at u, v, between its cells."""
    h, w = m.shape; a, b = np.clip((u + half[0]) / cell, 0, w - 1.01), np.clip((v + half[1]) / cell, 0, h - 1.01); i, j = a.astype(np.int32), b.astype(np.int32); a, b = a - i, b - j
    return m[j, i] * (1 - a) * (1 - b) + m[j, i + 1] * a * (1 - b) + m[j + 1, i] * (1 - a) * b + m[j + 1, i + 1] * a * b


LEAN = .62                                                                                             # the chart is seen a little from the side


def island(kind):
    """Height of the land on its own map: two peaks, a bay in the south, a beach, an islet."""
    cell, half = .5, (190, 170); u, v = np.meshgrid(np.arange(-half[0], half[0], cell, dtype=F), np.arange(-half[1], half[1], cell, dtype=F)); r = np.hypot(u / 104, v / 86); a = np.arctan2(v, u)
    coast = 1 + .20 * np.sin(a * 2 + .7) + .13 * np.sin(a * 3 - 1.1) + .30 * noise(u * .022, v * .022, 3) + .15 * noise(u * .06, v * .06, 4) + .06 * noise(u * .16, v * .16, 5) - .62 * np.exp(-(((u + 18) / 26) ** 2 + ((v - 76) / 44) ** 2)); s = coast - r
    for x0, y0, q in ((118, 74, 13), (-136, -22, 10), (134, 48, 6)): s = np.maximum(s, (1 + .35 * noise(u * .09, v * .09, 6) - np.hypot(u - x0, (v - y0) * 1.1) / q) * .22)
    rough = 1 - np.abs(noise(u * .034 + .4 * noise(u * .02, v * .02, 8), v * .034, 7)); fine_ = 1 - np.abs(noise(u * .085, v * .085, 9)); top = lambda x0, y0, w, t: t * np.exp(-(np.hypot(u - x0, (v - y0) * 1.15) / w) ** 1.45)
    h = 9 * ease(0, .10, s) * .28 + 9 * ease(.05, .55, s) + (top(20, -30, 34, 92) + top(-40, -14, 28, 54) + top(68, -4, 24, 36)) * (.60 + .30 * rough + .16 * fine_) * ease(.06, .42, s) + 7 * ease(.12, .6, s) * (rough - .5)
    return blur(np.where(s > 0, np.maximum(h, .6), 0).astype(F), 1.2), s, away(s > 0, cell), cell, half


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; day = i == 1; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); e1 = 1.25 / k
    ox, oy, size = (20, -52, 1.0) if tall else (74, 30, .82); H_, S_, D_, cell, half = island(name); X, Y = (x - ox) / size, (y - oy) / size
    # ---- For every place of the picture, which place of the map is seen there: land hides what lies behind it
    n = 1500; vs = np.linspace(-half[1] + 1, half[1] - 1, n, dtype=F); xs = X[0]; ys = Y[:, 0]; E = np.empty((n, len(xs)), F); hh = pick(H_, np.broadcast_to(xs, (n, len(xs))), np.broadcast_to(vs[:, None], (n, len(xs))), cell, half); E[:] = vs[:, None] * LEAN - hh; E = np.minimum.accumulate(E[::-1], 0)[::-1]; row = np.empty(x.shape, F)
    for j in range(len(xs)): row[:, j] = np.interp(ys, E[:, j] + np.arange(n) * 1e-5, np.arange(n))
    v = np.interp(row, np.arange(n), vs).astype(F); far = (ys[:, None] < E[0][None, :]) | (np.abs(X) > half[0] - 2); beyond = ys[:, None] > E[-1][None, :]; v = np.where(far | beyond, Y / LEAN, v); u = X; s = np.where(far | beyond, -1, pick(S_, u, v, cell, half)); d = np.where(far | beyond, 99, pick(D_, u, v, cell, half)); hz = np.where(s > 0, pick(H_, u, v, cell, half), 0); sd_ = s / np.maximum(np.hypot(*np.gradient(s)), 1e-4) / k; land = np.where(np.abs(s) > .5, s > 0, cover(-sd_, e1)).astype(F); on = s > 0
    # ---- Paper: dyed blue, handled for a long time
    fib = noise(x * 1.6, y * .22, 20) * .5 + noise(x * .3, y * 1.9, 21) * .5; stain = fbm(x * .008, y * .008, 4, 22); a = mix(lin(c["sea"][0]), lin(c["sea"][1]), np.clip(.5 + .42 * stain + .05 * fib, 0, 1)); g1 = blur(np.random.RandomState(3).normal(0, 1, x.shape).astype(F), .35 * k); g1 /= g1.std(); a = a * (1 + .016 * g1)[..., None]
    fold = np.zeros(x.shape, F)
    for p in ((x + (60 if not tall else -1.5) + .8 * noise(y * .03, y * 0, 23)), (y - (118 if tall else 74) + .8 * noise(x * .03, x * 0, 24))): fold = np.maximum(fold, np.exp(-(p / .9) ** 2)); a = a * (1 + .030 * np.tanh(p / 3) * np.exp(-np.abs(p) / 16))[..., None]
    a = mix(a, lin(c["pale"]), fold * .16 * (.6 + .4 * fib))
    ink = lambda m, col, much=1.: mix(a, lin(col), np.clip(m, 0, 1) * much)
    cut = lambda dist, wide: cover(np.abs(dist) - wide / 2, e1)                                          # a line; its width may change along the way
    hand = .35 * noise(x * .11, y * .11, 25) + .15 * noise(x * .4, y * .4, 26)
    # ---- The rose, and the lines of the winds that go out from it over the whole sheet
    rx, ry, rr = (-92, 246, 40) if tall else (-176, 78, 34); px, py = x - rx, y - ry; pr, pa = np.hypot(px, py), np.arctan2(px, -py)
    for j in range(16): q = j * math.pi / 8; dist = px * math.cos(q) + py * math.sin(q); fw = px * math.sin(q) - py * math.cos(q); a = ink(cut(dist + .10 * hand, .34 if j % 2 else .46) * (fw > rr * 1.12) * (1 - land) * (.45 + .55 * ease(-.42 * H, -.1 * H, y)), c["line"], .30 if day else .55)
    rose = lambda m, col, much: ink(m, col, much * (.50 if day else .46))
    for q, wd in ((1.10, .8), (1.04, .35), (.62, .4)): a = rose(cut(pr - rr * q + .2 * hand, wd), c["line"], 1)
    a = rose(cut((pa * 32 / math.pi) % 1 * 1 - .5, .22) * (pr > rr * 1.04) * (pr < rr * 1.10), c["line"], 1)
    for lvl, (r0, off, wid, col) in enumerate(((.72, math.pi / 8, .10, "line"), (.84, math.pi / 4, .15, "line"), (1.0, 0, .17, "red"))):
        step_ = math.pi / 4 if lvl == 0 else math.pi / 2; t = (pa - off + step_ / 2) % step_ - step_ / 2; f, sd = pr * np.cos(t) / rr, pr * np.sin(t) / rr; edge = np.abs(sd) - wid * np.clip(np.minimum(f / wid * 1.0, (r0 - f) / (r0 - wid)), 0, 1); inside = cover(edge * rr, e1); a = mix(a, lin(c["sea"][1]) * 1.12, inside); a = rose(inside * (sd > 0), c[col], 1); a = rose(inside * (sd <= 0) * cut((f * rr / 1.5) % 1 * 1.5 - .75, .45), c[col], 1); a = rose(cover(np.abs(edge * rr) - .30, e1), c["line"], 1)
    # ---- Water: lines that follow the coast, closer near it, thinner and paler with every one
    sea = 1 - land; z = d + .5 * hand; reach = 34.0; t = np.clip(z / reach, 0, 1.2); ring_ = 9.5 * np.sqrt(np.maximum(z, 0) / reach) * 1.0; near_ = np.gradient(ring_, axis=0) ** 2 + np.gradient(ring_, axis=1) ** 2; dist = (np.abs((ring_ % 1) - .5) - 0) / np.maximum(np.sqrt(near_) * k * 1.0, 1e-4) * 1.0; broken = ease(-.62 + .9 * t, -.42 + .9 * t, noise(u * .06 + 5, v * .05, 27) + .25 * noise(u * .3, v * .3, 28)); keep_ = (y > oy + size * (-86 * LEAN - 14))
    a = ink(cover(dist - .5 * (1.0 - .55 * t), e1) * sea * broken * (t < 1), c["line"], .92 if day else 1.); a = mix(a, lin(c["pale"]), np.exp(-np.maximum(z, 0) / 7) * sea * (.30 if day else .26) * (d < 60))
    # ---- Swell: a few short strokes, more of them round the ship
    sx, sy, sq = (-128, 19, .92) if tall else (-112, 66, .86); e = np.random.RandomState(12); H0 = -180 if tall else -60
    for j in range(64 if tall else 74):
        if j < 22: qx, qy = sx + e.normal(0, 30), sy + 9 + abs(e.normal(0, 17))
        else: qx, qy = e.uniform(-W, W), e.uniform(oy + 30, H)
        l = e.uniform(7, 15); m_ = np.s_[int(np.clip((qy - 4 + H) * k, 0, x.shape[0])):int(np.clip((qy + 4 + H) * k, 0, x.shape[0])), int(np.clip((qx - l - 2 + W) * k, 0, x.shape[1])):int(np.clip((qx + l + 2 + W) * k, 0, x.shape[1]))]
        if min(x[m_].shape) < 3 or math.hypot(qx - rx, qy - ry) < rr * 1.25: continue
        p, q = (x[m_] - qx) / l, y[m_] - qy; wide = .85 * np.sqrt(np.clip(1 - p * p, 0, 1)); m = np.maximum(cover(np.abs(q + 1.0 * np.sin(p * 5.2)) - wide / 2, e1), cover(np.abs(q - 2.1 + .8 * np.sin(p * 4.4 + .8)) - wide * .36 * (np.abs(p) < .6), e1) * (np.abs(p) < .6)) * (np.abs(p) < 1) * (d[m_] > 26 * 1.0) * (1 - land[m_]); a[m_] = mix(a[m_], lin(c["line"]), m * ((.80 if j < 22 else .46) if day else .85))
    # ---- Land: paper left bare, and every shade on it made of lines
    gy, gx = np.gradient(blur(H_, 1.6) / cell); gx, gy = pick(gx, u, v, cell, half), pick(gy, u, v, cell, half); nn = 1 / np.sqrt(gx * gx + gy * gy + 1); sun = np.array((-.66, -.12, .60), F); sun = sun / np.linalg.norm(sun); lum = (-gx * sun[0] - gy * sun[1] + sun[2]) * nn; dark = np.clip(.50 - .80 * (lum - .36), 0, 1) * ease(.02, .12, s); steep = 1 - nn
    hgt = np.clip(hz / 80, 0, 1); base = mix(lin(c["land"]), lin(c["shade"]), np.clip(.55 * dark + .25 * stain + .06 * fib, 0, 1)) * (1 + .016 * g1)[..., None]; wood_ = ease(.05, .22, s) * ease(24, 12, hz) * ease(-.05, .35, noise(u * .040, v * .040, 30) + .2)
    a = mix(a, base, land)
    warp = 1.6 * noise(u * .05, v * .05, 31) + .5 * noise(u * .2, v * .2, 32); slope_way = (v * .92 + .30 * gx * 6 + warp + .10 * u) / 2.3; sy_ = np.hypot(*np.gradient(slope_way)) * k; q1 = np.abs((slope_way % 1) - .5) / np.maximum(sy_, 1e-3)
    fall = np.arctan2(gy, gx); hach = (u * .96 - .5 * hz + 1.2 * warp) / 2.6; q2 = np.abs((hach % 1) - .5) / np.maximum(np.hypot(*np.gradient(hach)) * k, 1e-3); wide = np.clip(dark * 1.6 - .26, 0, 1.15); m1 = cover(q1 - wide * .62, e1) * (wide > .05) * (sy_ < k * 3); m2 = cover(q2 - np.clip(dark * 1.9 - .88, 0, 1.0) * .58, e1) * (dark > .50); a = mix(a, lin(c["ink"]), np.clip(np.maximum(m1 * ease(1, 9, hz + 4 * dark), m2), 0, 1) * land * .92)
    # the brow of a hill: where the map jumps from one place to one far behind it
    jump = np.zeros(x.shape, F); dv = v[1:] - v[:-1]; jump[1:] = ease(2.0, 6.0, np.abs(dv) * 1.0) * (hz[1:] > 4); jump = np.clip(blur(jump, max(1, .34 * k)) * 2.6, 0, 1); a = mix(a, lin(c["ink"]), jump * land)
    # the coast: a line that swells on the side away from the light
    rim = cover(np.abs(sd_) - .62, e1) * (np.abs(s) < .12); a = mix(a, lin(c["ink"]), rim)
    # ---- Woods, tree by tree, and palms at the bay
    e = np.random.RandomState(31); spots = []
    while len(spots) < 210:
        p, q = e.uniform(-110, 110), e.uniform(-80, 84); ii, jj = int((q + half[1]) / cell), int((p + half[0]) / cell); t = H_[ii, jj]
        if S_[ii, jj] > .07 and 1.5 < t < 25 and noise(np.array([p * .034], F), np.array([q * .034], F), 33)[0] > -.12: spots.append((q, p, t))
    for q, p, t in sorted(spots):
        cx, cy = ox + p * size, oy + (q * LEAN - t) * size; r = e.uniform(2.2, 3.5) * size; m_ = np.s_[int(np.clip((cy - 3 * r + H) * k, 0, x.shape[0])):int(np.clip((cy + r + H) * k, 0, x.shape[0])), int(np.clip((cx - 2 * r + W) * k, 0, x.shape[1])):int(np.clip((cx + 2 * r + W) * k, 0, x.shape[1]))]
        if min(x[m_].shape) < 3: continue
        P, Q = (x[m_] - cx) / r, (y[m_] - cy) / r + 1.05; ang = np.arctan2(Q, P); body = np.hypot(P, Q * .92) - .95 - .13 * np.sin(ang * 5 + p) - .06 * np.sin(ang * 9 + q); b = cover(body * r, e1); lt = -.62 * P - .60 * Q; ln = cover((np.abs(((P * .5 + Q) * r / 1.02) % 1 - .5) * 1.02 - .40 * np.clip(.62 - lt, 0, 1.2)), e1)
        a[m_] = mix(a[m_], lin(c["land"]) * (.98 if day else .9), b); a[m_] = mix(a[m_], lin(c["ink"]), np.maximum(ln * (lt < .5), cover(np.abs(body * r) - .30, e1)) * np.maximum(b, cover(np.abs(body * r) - .30, e1)))
    # ---- The way to it: red dashes from the ship into the bay and up to a cross
    way = [(sx + 13 * sq, sy + 7 * sq)] + [(ox + p * size, oy + q * size) for p, q in (((-88, 40), (-54, 58), (-26, 52), (-16, 38), (0, 25), (16, 17)) if tall else ((-128, 38), (-76, 74), (-28, 60), (-16, 38), (0, 25), (16, 17)))]; pts = []
    P_ = [way[0]] + way + [way[-1]]
    for j in range(1, len(P_) - 2):
        p0, p1, p2, p3 = map(np.array, P_[j - 1:j + 3]); pts += [tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)) for t in np.linspace(0, 1, 9)[:-1]]
    pts.append(way[-1]); dd, al = stroke(x, y, pts); a = mix(a, lin(c["red"]), cover(dd - .85, e1) * (np.abs((al % 6.4) - 3.2) < 1.9) * (al > 3) * .96); qx, qy = x - way[-1][0] - 5, y - way[-1][1] + 4
    for g in (1, -1): a = mix(a, lin(c["red"]), cover(np.maximum(np.abs(qx + g * qy) / 1.414 - 1.05 + .10 * np.abs(qx), np.abs(qx) - 4.2), e1))
    # ---- The ship
    Xs, Ys = (x - sx) / sq, (y - sy) / sq; box = (np.abs(Xs) < 32) & (np.abs(Ys + 14) < 36); ship = np.zeros(x.shape, F); es = e1 / sq
    def piece(dist, col, lines=None, dark_=.5, edge=.55):
        nonlocal a, ship
        m = cover(dist, es) * box; a = mix(a, lin(col), m); ship = np.maximum(ship, m)
        if lines is not None: a = mix(a, lin(c["ink"]), m * cover(np.abs((lines % 1) - .5) * 1.7 - dark_, es * 1.0) * .95)
        a = mix(a, lin(c["ink"]), cover(np.abs(dist) - edge, es) * box); ship = np.maximum(ship, cover(np.abs(dist) - edge, es) * box)
    for u0, t0, t1 in ((-9, -34, 2), (6, -40, 2), (17, -28, 2)): piece(np.maximum(np.abs(Xs - u0) - .55, np.maximum(t0 - Ys, Ys - t1)), c["ink"], edge=.1)
    piece(np.abs(stroke(Xs, Ys, [(-18, -2), (-29, -8)])[0]) - .4, c["ink"], edge=.1)
    for u0, t0, hw, hh_, col in ((-9, -31, 7.5, 9, "land"), (-9, -21, 9, 12, "land"), (6, -37, 8, 10, "land"), (6, -26, 10, 15, "red"), (17, -25, 6, 15, "land")):
        tq = np.clip((Ys - t0) / hh_, 0, 1); bulge = 2.4 * np.sin(tq * math.pi); f = Xs - u0 + bulge * .8; dist = np.maximum(np.abs(f + bulge * .2) - hw * (.80 + .20 * tq), np.maximum(t0 - Ys - .0, Ys - t0 - hh_ + 1.6 * np.sin(np.clip((f / hw + 1) / 2, 0, 1) * math.pi))); piece(dist, c[col], (Xs * .25 + Ys + bulge * .6) / 1.7, .52 * np.clip(.5 + f / hw * .6, 0, 1), .42)
    hull = np.maximum(np.maximum(-Ys - 1.5 - 5.0 * np.clip((Xs - 9) / 12, 0, 1) ** 2 - 2.6 * np.clip((-Xs - 10) / 9, 0, 1) ** 2, Ys - 7.5), np.maximum(Xs - 22 + .42 * (Ys + 5), -Xs - 20 + .85 * (Ys + 3))); piece(hull, c["shade"], (Ys + .012 * Xs * Xs) / 1.9, .62, .6)
    if c["glow"]: a = a + lin("#FFB860") * ((.55 * np.exp(-np.hypot(Xs - 19, Ys + 2) / 2.0) + .16 * np.exp(-np.hypot(Xs - 19, Ys + 2) / 9)))[..., None]; fx, fy = way[-1][0] + 5, way[-1][1] - 4; a = a + lin("#FFB860") * ((.10 * np.exp(-np.hypot(x - fx, y - fy) / 14)))[..., None]
    # wear of the sheet: pale where it was rubbed, darker at its rims
    a = a * (1 - .16 * ease(.62, 1.22, np.hypot(x / W * .85, y / H)))[..., None]; front = np.maximum(land * ~far, ship)
    return np.clip(fine(a, .004), 0, 1), np.clip(front, 0, 1), np.clip(.16 + .30 * land + .45 * land * np.clip(hz / 90, 0, 1) + .30 * ship, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Uncharted Island", "added": "2026-12-28", "about": "An engraved sea chart of an island that is on no other map, a small ship, and much empty water.", "tags": ["map", "sea", "island", "engraving", "ship", "compass", "vintage", "calm", "day and night"]}, paint, {"tall": .2749, "wide": .3028}, over=1.5, jobs=2, quality=93)
