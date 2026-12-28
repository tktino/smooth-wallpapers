"""A shelf of worn books in wine-red leather, with raised bands and gilt stars, and no word on them. By day light falls in from the left, at night a candle stands near. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE

DAY = dict(key=("#FFF0DC", 1.0), fill=("#C9B7B4", .34), gold=("#E9C27C", "#6E4A20"), back=("#4A2622", "#2A1614"), sun=(-.62, -.42, .66))
NIGHT = dict(key=("#FFC48C", .92), fill=("#54484C", .30), gold=("#F2B55E", "#4A2C12"), back=("#33231C", "#1A110D"), sun=(.10, .30, .80))
# leather, how wide, how tall, what stands on it in gold
BOOKS = [("#5E2A2C", 58, 0, "star"), ("#6A2F2A", 46, 22, "vine"), ("#4E2226", 70, -10, "wreath"), ("#633129", 40, 30, "rhomb"), ("#5A2A30", 64, 6, "sun"), ("#6B3A2A", 50, 24, "star"), ("#54252A", 60, -4, "vine"), ("#63292A", 44, 18, "rhomb"), ("#4C2426", 66, 2, "wreath"), ("#5F2E28", 52, 26, "sun"), ("#582629", 60, 8, "star"), ("#672F2C", 48, 16, "vine")]


def ease(a, b, x): return step(a, b, x).astype(F)


def scatter(n, seed, count, long, wide):
    """Scratches: short strokes lying about, 0 to 1."""
    from PIL import ImageDraw
    e = np.random.RandomState(seed); im = Image.new("L", (n[1], n[0])); g = ImageDraw.Draw(im)
    for _ in range(count):
        u, v = e.uniform(0, n[1]), e.uniform(0, n[0]); a = e.normal(1.4, .55); l = long * e.uniform(.3, 1.3); b = e.uniform(-.25, .25); pts = [(u + l * t * math.cos(a + b * t), v + l * t * math.sin(a + b * t)) for t in np.linspace(0, 1, 7)]; g.line(pts, fill=int(e.uniform(60, 230)), width=max(1, round(wide * e.uniform(.5, 1.4))))
    return np.asarray(im, F) / 255


def sign(kind, u, v, s):
    """An ornament of gold around 0, 0, about s high to each side: how far from its edge."""
    r, t = np.hypot(u, v), np.arctan2(v, u); star = lambda n, a, b, z=0: r - (b + (a - b) * np.abs(1 - np.abs(((t + z) * n / (2 * math.pi)) % 1 * 2 - 1)) ** 1.6)
    if kind == "star": return np.minimum(np.minimum(star(4, s, s * .16, math.pi / 4 * 0), star(4, s * .55, s * .12, math.pi / 4)), np.abs(r - s * .74) - s * .028)
    if kind == "sun": return np.minimum(np.minimum(r - s * .34, np.maximum(star(12, s, s * .40), s * .44 - r)), 9)
    if kind == "rhomb": m = np.abs(u) / .62 + np.abs(v); return np.minimum(np.minimum(np.abs(m - s) - s * .05, np.abs(m - s * .74) - s * .025), star(4, s * .46, s * .10))
    if kind == "wreath":
        d = np.abs(r - s * .72) - s * .03
        for j in range(14):
            a = j * 2 * math.pi / 14; q = s * .72; cx, cy = q * math.cos(a), q * math.sin(a)
            for w in (.75, -.75): p, o = math.cos(a + math.pi / 2 + w), math.sin(a + math.pi / 2 + w); U, V = (u - cx) * p + (v - cy) * o - s * .13, -(u - cx) * o + (v - cy) * p; d = np.minimum(d, (np.hypot(U, V * 2.6) - s * .14))
        return np.minimum(d, star(6, s * .36, s * .13))
    d = np.abs(u - s * .20 * np.sin(v / s * 4.2)) - s * .035
    for j in range(7):
        y0 = (j - 3) * s * .30; x0 = s * .20 * math.sin(y0 / s * 4.2); w = 1 if j % 2 else -1; p, o = math.cos(-.6) * w, math.sin(-.6); U, V = (u - x0) * p + (v - y0) * o - s * .19, -(u - x0) * o + (v - y0) * p; d = np.minimum(d, np.hypot(U, V * 2.3) - s * .19)
    return np.where(np.abs(v) > s * 1.05, 9, d)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; day = i == 1; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); top0, foot = (-178, 352) if tall else (-74, 160)
    gr = np.random.RandomState(3); f1 = blur(gr.normal(0, 1, x.shape).astype(F), .30 * k); f1 /= f1.std(); f2 = blur(gr.normal(0, 1, x.shape).astype(F), .85 * k); f2 /= f2.std()
    pits = .55 * np.minimum(f2, .3) + .22 * f1                                                          # the grain of the skin
    # ---- The back of the case: old wood in shadow
    g = fbm(x * .050 + .5 * noise(x * .02, y * .004, 2), y * .0036, 4, 1); fine = noise(x * .62, y * .010, 5); alb = mix(lin(c["back"][1]), lin(c["back"][0]), np.clip(.52 + .55 * g + .05 * fine, 0, 1)); hgt = .10 * fine + .3 * g
    for u in ((-62, 74) if tall else (-190, -66, 62, 186)): q = np.abs(x - u); hgt = hgt - .9 * np.exp(-(q / 1.0) ** 2); alb = alb * (1 - .30 * np.exp(-(q / 1.6) ** 2))[..., None]
    lit0 = np.clip(relief(hgt, k, c["sun"], .85), 0, 1.7); gold = np.zeros(x.shape, F); wear = np.zeros(x.shape, F); cloth = np.ones(x.shape, F) * .25; occ = np.ones(x.shape, F); depth = np.full(x.shape, .12, F)
    # ---- The books, one beside the other
    row = BOOKS if not tall else [BOOKS[1], *BOOKS[2:7]]; gap = 1.0; wide = 0; e = np.random.RandomState(11); sc = 1.0 if tall else 1.0; at = -W - (22 if tall else 30); n = 0; tops = []
    dents = noise(x * .035, y * .035, 12); long_ = noise(x * .05, y * .012, 13); scr = blur(scatter(x.shape, 5, 260 if tall else 300, 26 * k, .30 * k), .12 * k); blot = fbm(x * .020, y * .020, 4, 14)
    while at < W:
        col, wd, low, mark = row[n % len(row)]; wd *= sc; l, r = at, at + wd; at = r + gap; cx, hw = (l + r) / 2, wd / 2; top = top0 + low * (1 if tall else .72); tops.append((l, r, top)); a0, a1 = [int(np.clip((v + W) * k * x.shape[1] / (2 * W * k), 0, x.shape[1])) for v in (l - 2, r + 2)]; n += 1
        if a1 - a0 < 3: continue
        s = np.s_[:, a0:a1]; X, Y = x[s], y[s]; u = (X - cx) / hw; cap = top - 2.6 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .45 * noise(X * .12, Y * 0 + n, 15); inside = np.minimum(np.minimum(X - l - .35 * noise(Y * .05, Y * 0 + n, 16), r - X + .35 * noise(Y * .06, Y * 0 + n, 17)), Y - cap); m = cover(-inside, 1.2 / k)
        round_ = np.sqrt(np.clip(1 - (np.abs(u) * .985) ** 2.3, 0, 1)); Hh = 9.0 * round_                                       # the back of a book is round
        L = foot - top; bands = [top + L * q for q in ((.055, .172, .290, .58, .79) if tall else (.075, .285, .60, .85))]; band = np.zeros(X.shape, F); near = np.full(X.shape, 99, F)
        for b in bands: q = Y - b - .5 * u * u; band = np.maximum(band, np.exp(-np.abs(q / 2.5) ** 3)); near = np.minimum(near, np.abs(q))
        head = np.exp(-((Y - cap - 2.0) / 1.9) ** 2); tail = np.exp(-((Y - foot + 3) / 2.2) ** 2); hinge = np.exp(-((1 - np.abs(u)) * hw - 3.0) ** 2 / 1.6); crease = np.clip(noise(X * .9, Y * .05, 20 + n) - .45, 0, 1) * hinge
        low_ = ease(bands[2 if tall else 1], bands[2 if tall else 1] + 20, Y)      # calmer where the icons stand
        Hh = Hh + (2.3 - (.6 if tall else 1.0) * low_) * band * round_ ** .5 + 1.0 * (head + tail) - .7 * hinge + .30 * pits[s] * (1 - .55 * low_) + .5 * dents[s] - 1.0 * crease - .28 * scr[s] * (1 - .5 * low_)
        rub = np.clip(1.05 * band * ease(-.35, .55, long_[s] + .5 * dents[s]) + .9 * head + .7 * tail + .55 * np.exp(-((1 - np.abs(u)) * hw / 1.7) ** 2) * ease(-.2, .6, long_[s]) + .30 * ease(.25, .8, blot[s]) * round_ ** 3 + .55 * scr[s], 0, 1) * (.72 + .28 * np.clip(f2[s] * .8 + .5, 0, 1))
        base = lin(col) * (1 + .26 * blot[s] + .10 * dents[s] + .035 * f1[s])[..., None] * (1 - .30 * np.clip(-f2[s] - .9, 0, 1))[..., None]; base = mix(base, base * .45, np.clip(hinge * .55 + crease, 0, 1)); base = mix(base, lin("#A8694A"), rub * .46)
        # gold: rules beside the bands, and one ornament where the eye rests
        au = np.zeros(X.shape, F); lim = cover(np.abs(u) - .90, .04)
        for b in bands: q = Y - b - .5 * u * u; au = np.maximum(au, np.maximum(cover(np.abs(np.abs(q) - 5.0) - .42, .7 / k * 1.6), .8 * cover(np.abs(np.abs(q) - 6.7) - .16, .7 / k * 1.6)))
        mid = (bands[1] + bands[2]) / 2 if tall else (bands[0] + bands[1]) / 2; big = min(hw * .62, (bands[2 if tall else 1] - bands[1 if tall else 0]) * .34); uu = hw * np.arcsin(np.clip(u, -1, 1)) * .98; am = np.zeros(X.shape, F); am = np.maximum(am, cover(sign(mark, uu, Y - mid, big), .9 / k))
        if tall: m2 = (bands[0] + bands[1]) / 2; am = np.maximum(am, cover(sign("star" if n % 2 else "rhomb", uu, Y - m2, big * .55), .9 / k))
        lost = ease(-.02, .42, .42 + .7 * blot[s] + .38 * noise(X * .055, Y * .21, 21) + .20 * noise(X * .5, Y * .5, 22) + .10 * f2[s] - .3 * scr[s]); kept = np.clip(ease(-.25, .25, .52 + .55 * blot[s] + .26 * noise(X * .8, Y * .8, 23) + .16 * f2[s] - .5 * scr[s]), .22, 1); last = bands[2 if tall else 1]; fade = (.26 if tall else .10) + (.74 if tall else .90) * ease(last + 24, last + 9, Y)     # rubbed off, more so further down
        au = np.maximum(au * lost, am * kept) * lim * fade
        alb[s] = mix(alb[s], base, m); hgt[s] = mix(hgt[s], Hh, m); gold[s] = mix(gold[s], au, m); wear[s] = mix(wear[s], rub, m); cloth[s] = mix(cloth[s], np.full(X.shape, 1.0, F), m); depth[s] = mix(depth[s], .52 + .20 * round_, m)
        occ[s] = occ[s] * (1 - m * (1 - np.clip(.34 + .66 * ease(0, 9.5, (1 - np.abs(u)) * hw), 0, 1)))                                          # it is dark between two books
    # ---- The shelf they stand on
    board = cover(foot - y, 1.2 / k); bf = np.clip((y - foot) / (H - foot), 0, 1); gg = fbm(x * .006, y * .20, 4, 30); wood = mix(lin("#3A1E16"), lin("#6A3C28"), np.clip(.5 + .5 * gg + .08 * noise(x * .02, y * 1.6, 31), 0, 1)); hb = 3.2 * np.exp(-((y - foot - 4) / 4.5) ** 2) + .25 * gg
    alb = mix(alb, wood, board); hgt = np.where(board > .5, hb, hgt); gold = gold * (1 - board); wear = wear * (1 - board); cloth = mix(cloth, np.full(x.shape, .6, F), board); depth = mix(depth, np.full(x.shape, .85, F), board); occ = occ * (1 - board) + board * (.62 + .38 * ease(0, 7, y - foot))
    # ---- What throws shade on the back wall: the row itself, and the shelf above
    wall = 1 - cover(.5 - cloth, .5); row_ = np.clip(blur(np.clip(1 - wall, 0, 1), 9 * k) * 1.7, 0, 1); occ = occ * (1 - wall * .58 * row_); lid = 54 if tall else 34; occ = occ * (1 - .55 * ease(0, 1, np.clip((-H + lid - y) / lid, 0, 1)))
    # ---- Light
    lit = np.where(cloth < .5, lit0, np.clip(relief(hgt, k, c["sun"], .85), .25, 1.7)); gl = gloss(hgt, k, c["sun"], 22, .85); sharp = gloss(hgt + .05 * f1, k, c["sun"], 70, .85)
    if day: place = .62 + .50 * np.exp(-(((x + W * .75) / (1.25 * W)) ** 2 + ((y - (-60 if tall else -10)) / (.62 * H if tall else 1.1 * H)) ** 2)) + .06 * noise(x * .008, y * .006, 40); place = place * (.80 if tall else .82) * np.where(cloth < .5, .82, 1)
    else:
        fx, fy = (-70, -78) if tall else (-120, 6); r = np.hypot((x - fx) / (1.0 if tall else 1.35), (y - fy) / 1.25); place = 1.02 * np.exp(-(r / (92 if tall else 88)) ** 1.35) + .085
    place = place.astype(F); key, kf = c["key"]; fill, ff = c["fill"]; a = alb * (lin(key) * (kf * lit * place * (.35 + .65 * occ))[..., None] * 1.25 + lin(fill) * (ff * occ)[..., None])
    a = a + lin(key) * ((.050 * gl + .040 * sharp) * place * occ * np.clip(cloth, .15, 1) * (1 - .5 * wear))[..., None]
    au = mix(lin(c["gold"][1]), lin(c["gold"][0]), np.clip(.18 + .60 * (lit - .62) + .55 * gl + .10 * f2, 0, 1)) * (.30 + (.95 if day else 1.25) * place * occ)[..., None]; a = mix(a, au, np.clip(gold, 0, 1) * .92)
    # ---- Dust in the light, hardly to be seen, and the corners
    a = a * (1 - .16 * ease(.60, 1.25, np.hypot(x / W * .8, y / H)))[..., None]; a = a * (1 + .010 * gr.normal(0, 1, x.shape).astype(F))[..., None]
    return np.clip(a, 0, 1), np.zeros(x.shape, F), np.clip(depth, 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "Old Spines", "added": "2026-12-28", "about": "Worn books in wine-red leather side by side on a shelf, with raised bands and gilt ornaments.", "tags": ["books", "leather", "library", "gold", "wine red", "vintage", "candle", "calm", "day and night"]}, paint, {"tall": (390 - 186) / 780, "wide": (180 - 76) / 360}, over=1.5, jobs=2, quality=93, lights=(1, 3))
