"""Shingle Bay: A Little Town seen from the hill across the meadow, in the hand of its icons. Buildings come from houses.py; land, water, air and light are painted here.
  python3 -W ignore wallpapers/shingle-bay/make.py <folder for the pictures> [folder that keeps the buildings] [tall] [wide]
It needs tools/styles/littletown.py and masonry.py. The peaks it prints belong in wallpaper.json."""
import math, os, pathlib, pickle, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import houses
from houses import F, FINE, cloudy, step, rgb

KEEP = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}


def building(name, seen={}):
    if name not in seen:
        f = KEEP and KEEP / f"{name}.pkl"
        if f and f.exists(): seen[name] = pickle.loads(f.read_bytes())
        else:
            seen[name] = houses.paint(houses.make(name))
            if f: f.write_bytes(pickle.dumps(seen[name]))
    return seen[name]


def blur(a, r):
    """The mean of the points around, twice, both ways."""
    r = max(1, int(round(r))); n = 2 * r + 1
    for _ in range(2):
        for x in (0, 1): q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in range(a.ndim)], "edge"), x, dtype=np.float64); a = ((q[n:] - q[:-n]) if x == 0 else (q[:, n:] - q[:, :-n])).astype(F) / n
    return a


def far(a, r):
    """A wide blur, made small first."""
    k = max(1, int(r / 6)); h, w = a.shape[:2]; turn = lambda q, s_, f: np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(q[..., i], F), "F").resize(s_, f), F) for i in range(3)]); return np.maximum(turn(blur(turn(a, (w // k, h // k), Image.BOX), r / k * .8), (w, h), Image.BICUBIC), 0)


def line(pts, n=60):
    """A soft curve through points of any size."""
    p = np.array(pts, float); q = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, False): a, b, c, d = q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def area(size, pts, soft=1.): im = Image.new("L", (size[0] * 2, size[1] * 2)); ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255); return np.asarray(im.resize(size, Image.BOX).filter(ImageFilter.GaussianBlur(soft)), F) / 255


def road(size, pts, soft=1.):
    """A lane: x, y, width; flatter than wide, as it lies on the ground."""
    im = Image.new("L", size); d = ImageDraw.Draw(im); [d.ellipse((x - w / 2, y - w * .22, x + w / 2, y + w * .22), fill=255) for x, y, w in line(pts, 90)]; return np.asarray(im.filter(ImageFilter.GaussianBlur(soft)), F) / 255


def blades(name):
    """Grass, blade by blade: short and thin far away, long near by. What it adds to the light of the ground."""
    V = VIEW[name]; W, H = SIZE[name]; hor = V["horizon"]; g = np.random.default_rng(8); im = Image.new("L", (W * 2, H * 2), 128); d = ImageDraw.Draw(im); n = V["blades"]
    Y = np.sort(hor + (H + 24 - hor) * g.random(n) ** .8); X = g.uniform(-10, W + 10, n); t = np.clip((Y - hor) / (H - hor), 0, 1); L = (3 + 19 * t) * g.uniform(.6, 1.25, n); lean = (cloudy(X, Y, 130, 41) * 1.1 + g.normal(0, .26, n)) * L; tone = 128 + g.normal(0, 1, n) * 30 + 46 * cloudy(X, Y, 14, 42); w = np.where(t < .35, 1, 2) + (g.random(n) < t - .5)
    for x, y, l, q, c, k in zip(X * 2, Y * 2, L * 2, lean * 2, tone, w): d.line([(x, y), (x + q * .35, y - l * .6), (x + q, y - l)], fill=int(min(max(c, 40), 225)), width=int(k))
    return np.asarray(im.resize((W, H), Image.BOX), F) / 128 - 1


def clover(name):
    """Pale patches of clover: leaves in threes and round heads, thinner toward the outside."""
    V = VIEW[name]; W, H = SIZE[name]; g = np.random.default_rng(9); leaf, head = (Image.new("L", (W * 2, H * 2)) for _ in (0, 1)); a, b = ImageDraw.Draw(leaf), ImageDraw.Draw(head)
    for X, Y, u, v, n in V["clover"]:
        for i in range(n):
            x, y = 2 * (X + u * g.normal()), 2 * (Y + v * g.normal()); q = g.uniform(3.4, 5.6)
            if i % 7: [a.ellipse((x + q * math.cos(t) - q * .8, y + q * .6 * math.sin(t) - q * .55, x + q * math.cos(t) + q * .8, y + q * .6 * math.sin(t) + q * .55), fill=int(g.uniform(90, 200))) for t in g.random() * 6 + np.array([0, 2.1, 4.2])]
            else: q *= 1.15; b.ellipse((x - q, y - q * .9, x + q, y + q * .9), fill=int(g.uniform(150, 235))); b.ellipse((x - q * .6, y - q * .8, x + q * .5, y + q * .1), fill=255)
    return [np.asarray(i.resize((W, H), Image.BOX), F) / 255 for i in (leaf, head)]


def paint(name, night):
    V = VIEW[name]; W, H = SIZE[name]; y, x = np.mgrid[0:H, 0:W].astype(F); hor = V["horizon"]; u = W / 1082 if name == "tall" else 1.
    mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]; col = lambda c: np.array(rgb(c), F)
    day = not night; ink = (lambda d, n: col(d)) if day else (lambda d, n: col(n))
    # ---- air
    t = np.clip(y / hor, 0, 1); top, mid, low = (ink(*q) for q in (("#2A639E", "#0B1230"), ("#3872A7", "#141E48"), ("#BFD9DF", "#33406E")))
    c = mix(np.broadcast_to(top, (H, W, 3)), mid, step(0, .84, t)); c = mix(c, low, step(.86, 1.0, t) ** 1.2 * (.95 if day else .8))
    c = c * (1 + .025 * cloudy(x, y * 2.2, 260, 3) + .012 * cloudy(x, y, 40, 5))[..., None]
    if night:
        g = np.random.default_rng(5)
        for _ in range(V["stars"]): sx, sy, b = g.uniform(0, W), g.uniform(0, hor * .93), g.uniform(.10, .42); xs, ys = int(sx), int(sy); c[ys:ys + 2, xs:xs + 2] += b * np.array([.8, .88, 1])
    # ---- far hills and the sea
    front = np.zeros((H, W), F); depth = np.full((H, W), .04, F)
    for k, (pts, d, n) in enumerate(V["hills"]):
        l = line(pts); e = np.interp(x[0], l[:, 0], l[:, 1]); m = np.clip(y - e + .5 + 1.6 * cloudy(x, y * 0, 9, 11 + k), 0, 1) * (y < hor + 60); front = np.maximum(front, m); depth = np.maximum(depth, m * (.12 + .06 * k)); c = mix(c, ink(d, n) * (1 + .10 * cloudy(x, y * 1.6, 26, k)[..., None]), m)
    sea = step(hor - .8, hor + .8, y); q = np.clip((y - hor) / V["deep"], 0, 1); s = mix(np.broadcast_to(ink("#7FB4C6", "#26365F"), (H, W, 3)), ink("#2F7F9C", "#101B3C"), q ** .7)
    ripple = np.sin((y + 5 * cloudy(x, y, 60, 7)) / (1.2 + 3.4 * q) * 1.1 + 2.6 * cloudy(x, y * 4, 34, 2)) * step(-.05, .3, cloudy(x, y * 5, 60 + 40 * 1, 9)); s = s * (1 + (.075 if day else .10) * ripple)[..., None]; water = mix(c, s, sea)
    # ---- the land
    land = np.zeros((H, W), F)
    for pts in V["land"]: land = np.maximum(land, area((W, H), line(pts), .9))
    rim = np.clip(blur(land, 3) * 2, 0, 1) * (1 - land); d = np.clip((y - hor) / (H - hor), 0, 1)
    grass = mix(np.broadcast_to(ink("#86B45C", "#1A3038"), (H, W, 3)), ink("#6C9C49", "#14282F"), step(.05, .45, d)); grass = mix(grass, ink("#4C7B3E", "#0D1D27"), step(.42, 1., d))
    tone = .15 * cloudy(x, y * 1.3, 520, 21) + .07 * cloudy(x, y * 1.4, 170, 22) + .05 * cloudy(x, y * 1.4, 26, 23); grass = grass * (1 + tone + .46 * blades(name))[..., None]
    leaf, head = clover(name); grass = mix(grass, ink("#A5C678", "#35505A"), leaf * .55); grass = mix(grass, ink("#F1E6DC", "#76839C"), head * .8)
    lane = np.zeros((H, W), F)
    for pts in V["lanes"]: lane = np.maximum(lane, road((W, H), pts))
    k = (.7 + 3.2 * d) * 4.2; r = np.floor(y / (k * .44)); f = x / k + .5 * (r % 2); a = np.minimum(f % 1, 1 - f % 1) * k; b = np.minimum(y / (k * .44) % 1, 1 - y / (k * .44) % 1) * k * .44; st = step(0, .16, np.minimum(a, b) / k)
    stone = ink("#D9C6A0", "#2C3044") * (1 + .16 * (houses.dice(np.floor(f), r) - .5) + .10 * cloudy(x, y, 30, 4))[..., None] * (.80 + .20 * st)[..., None]; edge = np.clip(blur(lane, 3) * 1.8, 0, 1) * (1 - lane); fade = 1 - .62 * step(V["calm"] - .06 * H, V["calm"] + .10 * H, y)
    ground = mix(grass * (1 - .22 * edge * fade)[..., None], stone, lane * fade)
    under_ = np.maximum(sea, land); front = np.maximum(front, under_); depth = np.where(under_ > .5, .22 + .62 * d, depth); path = lane * fade
    # ---- shadows on the ground
    sh = np.zeros((H, W), F); foot = np.zeros((H, W), F); town = sorted(V["town"], key=lambda q: q[2])
    for n, X, Y, z in town:
        if n in ("boat", "boat2"): continue
        B = building(n); im = [Image.new("L", (W, H)) for _ in (0, 1)]; pens = [ImageDraw.Draw(i) for i in im]
        for pen, l in zip(pens, (B["shade"], B["foot"])): [pen.polygon([(X + p[0] * z, Y + p[1] * z) for p in np.asarray(w, float)], fill=255) for w in l]
        bx = (max(0, int(X - 160 * z)), max(0, int(Y - 90 * z)), min(W, int(X + 90 * z)), min(H, int(Y + 50 * z)))
        if bx[2] - bx[0] < 4 or bx[3] - bx[1] < 4: continue
        for a, i, r in ((sh, im[0], .8 * z), (foot, im[1], 2.4 * z)): v = np.asarray(i.crop(bx).filter(ImageFilter.GaussianBlur(r)), F) / 255; w = a[bx[1]:bx[3], bx[0]:bx[2]]; np.maximum(w, v, out=w)
    dark = np.array([.50, .60, .78], F) if day else np.array([.62, .66, .80], F); ground = ground * (1 - sh[..., None] * (1 - dark) * (1 if day else .6)) * (1 - .42 * np.clip(foot, 0, 1))[..., None]
    c = mix(water, ink("#E9DDBB", "#3A4460"), rim * sea * .6); c = mix(c, ground, land)
    # ---- the light in the windows; the buildings from far to near
    glow = np.zeros((H, W, 3), F); stands = np.zeros((H, W), F); tops = []
    for n, X, Y, z in town:
        B = building(n); k = z / FINE; h, w = B["a"].shape; nw, nh = max(2, round(w * k)), max(2, round(h * k)); x0, y0 = X - B["at"][0] * z, Y - B["at"][1] * z; ix, iy = math.floor(x0), math.floor(y0)
        fit = lambda a: np.asarray(Image.fromarray(np.ascontiguousarray(a, F), "F").resize((nw, nh), Image.BOX if k < .5 else Image.LANCZOS), F)
        a = np.clip(fit(B["a"]), 0, 1); p = np.dstack([fit(B["c" if day else "n"][..., i]) for i in range(3)]); l = np.dstack([fit(B["l"][..., i]) for i in range(3)])
        l = l * 1.36 * BRIGHT.get(n, 1)
        if night: p = p * np.array([2.0, 2.1, 2.3], F) + l
        haze = V["haze"](z) * (.55 if night else 1); p = p * (1 - haze) + ink("#A9C6CE", "#2A3763") * a[..., None] * haze * (1 if day else .8)
        sl = (slice(max(iy, 0), min(iy + nh, H)), slice(max(ix, 0), min(ix + nw, W))); cut = (slice(sl[0].start - iy, sl[0].stop - iy), slice(sl[1].start - ix, sl[1].stop - ix)); a, p, l = a[cut], p[cut], l[cut]
        if not a.size: continue
        if n in ("boat", "boat2"):                           # stands on its own picture in the water
            m = min(a.shape[0], H - Y - 2, int(30 * z)); v = p[::-1][:m] * np.linspace(.55, 0, m)[:, None, None]; q = a[::-1][:m, :, None] * np.linspace(.55, 0, m)[:, None, None]; o = int(Y + 3 * z); part = c[o:o + m, sl[1]]; part[:] = part * (1 - q[:len(part)]) + v[:len(part)] * .8
        c[sl] = c[sl] * (1 - a[..., None]) + np.clip(p, 0, 2); glow[sl] = glow[sl] * (1 - a[..., None]) + l; front[sl] = np.maximum(front[sl], a); stands[sl] = np.maximum(stands[sl], a); depth[sl] = np.where(a > .5, .30 + .62 * np.clip((Y - hor) / (H - hor), 0, 1), depth[sl]); tops.append((round(Y - B["at"][1] * z + np.argmax(B["a"].max(1) > .3) * k), n, X))
    # ---- smoke from a few chimneys, clear and thin, blown to the side and gone below the clock
    for n, L, up in V["smoke"]:
        _, X, Y, z = next(q for q in town if q[0] == n); a, b = houses.POT[n]
        if n == "home": X, Y = X + a * z, Y - b * z
        else: v = np.array([a, 3.5, b + 3.5]); X, Y = X + v @ houses.RIGHT * z, Y - v @ houses.UP * z
        t = np.linspace(0, 1, 150); s_ = 1.5 * z; px, py = X + L * (.06 * t + .94 * t ** 1.5) + s_ * .8 * t * np.sin(t * 11 + X), Y - up * (1 - (1 - t) ** 2.4) + s_ * 1.1 * t * np.sin(t * 13 + X)
        x0, x1, y0, y1 = max(0, int(X - 30)), min(W, int(X + L + 60)), max(0, int(Y - up - 60)), min(H, int(Y + 40)); yy, xx = np.mgrid[y0:y1, x0:x1].astype(F); w = np.zeros(xx.shape, F); lit = np.zeros(xx.shape, F)
        for a, b_, t_ in zip(px, py, t): r = s_ * (.8 + 2.3 * t_ ** .8); q = np.exp(-(((xx - a) ** 2 + ((yy - b_) * 1.25) ** 2) / (r * r)) ** 1.5) * (1 - t_) ** .75 * min(1, .45 + 6 * t_); lit = np.where(q > w, (b_ - yy) / r, lit); w = np.maximum(w, q)
        w = np.clip(w * (.92 + .5 * cloudy(xx, yy * 1.5, 5 * s_ / 2.4, 8)), 0, 1); k = np.clip(.62 + .45 * lit, 0, 1); c[y0:y1, x0:x1] = mix(c[y0:y1, x0:x1], mix(np.broadcast_to(ink("#C3CBD6", "#525F8A"), xx.shape + (3,)), ink("#FFFBF3", "#A3AECB"), k), w * (.88 if day else .62))
        front[y0:y1, x0:x1] = np.maximum(front[y0:y1, x0:x1], w); depth[y0:y1, x0:x1] = np.where(w > .5, .30, depth[y0:y1, x0:x1]); tops.append((y0 + int(np.argmax(w.max(1) > .06)), "smoke of " + n, X))
    # ---- night: what the lamps do to the air, the ground and the water
    if night:
        near, wide_ = far(glow, 5), far(glow, 34); low_ = step(hor - 30, hor + 10, y); lit = land * step(hor, hor + 40, y)
        c = c + near * (.40 + .32 * low_)[..., None] + wide_ * (.40 + lit * (1.9 * stands + 5.2 * (1 - stands) * (1 + 1.7 * path)))[..., None] * np.array([1, .84, .60], F)
        wet = sea * (1 - land) * (1 - stands); streak = np.zeros_like(c)
        for o in range(6, 190, 6): streak[o:] += glow[:-o] * math.exp(-o / 70)
        c = c + far(streak, 6) * wet[..., None] * .20 * (1 + .8 * ripple)[..., None]
        shore = wet * np.clip(far(np.repeat(land[..., None], 3, 2), 58)[..., 0] * 2, 0, 1) * step(hor + 24, hor + 90, y) * step(0, .35, V["warm"](x / W)); glint = step(-.02, .30, cloudy(x, y * 6.5, 30, 12)) * (.6 + .8 * cloudy(x, y * 7, 9, 13)); c = c + (shore * (.07 + .50 * glint))[..., None] * np.array([1, .62, .28], F)      # the town shimmers on the water
        LX, LY = V["lamp"]
        for ang, L, a0, power in V["beam"]:
            dx, dy = x - LX, y - LY; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); al = dx * ca + dy * sa; ac = np.abs(-dx * sa + dy * ca); wd = 4 + np.maximum(al, 0) * a0; m = np.exp(-(ac / wd) ** 2 * 1.6) * (al > 0) * np.exp(-np.maximum(al, 0) / L) * step(0, 14, al); c = c + (m * power)[..., None] * np.array([1, .88, .58], F)
        r = np.hypot(x - LX, y - LY); c = c + (.75 * np.exp(-(r / 9) ** 2) + .20 * np.exp(-(r / 30) ** 1.3))[..., None] * np.array([1, .86, .55], F)
    c = np.where(c > .82, .82 + .18 * np.tanh((c - .82) / .18), c); g = np.random.default_rng(1).normal(0, .0035, (H, W, 1)); return np.clip(c + g, 0, 1), sorted(tops), np.clip(front, 0, 1), depth


BRIGHT = dict(train=.36, plants=.72, tickets=.8)               # these are nearly all window
soft = lambda z: float(np.clip((3.0 - z) * .20, 0, .24))
h_tall = 806
VIEW = dict(
    tall=dict(horizon=h_tall, deep=420, stars=70, calm=1240, haze=soft, blades=95000, warm=lambda q: q * 0 + 1, smoke=[("h1", 105, 26), ("h10", 175, 44), ("h6", 140, 24)],
        clover=[(90, 2262, 62, 24, 190), (560, 2300, 90, 18, 170), (985, 2252, 66, 28, 210), (968, 1412, 60, 15, 90)],
        hills=[([(-40, 768), (120, 752), (300, 774), (480, 760), (640, 776), (800, 786), (960, 780), (1120, 790)], "#86AEC0", "#27335F"), ([(-40, 790), (160, 782), (420, 794), (640, 800), (1120, 812)], "#7FA79A", "#1E2B50")],
        land=[[(-60, 806), (120, 792), (300, 782), (470, 792), (620, 812), (736, 846), (792, 886), (780, 930), (742, 972), (752, 1020), (820, 1062), (930, 1096), (1040, 1112), (1150, 1108), (1260, 1130), (1300, 2440), (-80, 2440)]],
        folds=[([(-20, 1330), (300, 1390), (700, 1350), (1100, 1405)], -.13), ([(-20, 1700), (360, 1650), (760, 1700), (1100, 1640)], -.10), ([(-20, 2030), (420, 2080), (800, 2020), (1100, 2070)], -.10)],
        lanes=[[(-80, 1470, 96), (120, 1430, 84), (330, 1345, 70), (450, 1240, 60), (440, 1130, 52), (470, 1040, 44), (420, 950, 34), (330, 880, 26), (260, 822, 18)], [(-40, 1128, 46), (200, 1140, 48), (430, 1130, 60), (640, 1140, 50), (860, 1160, 44), (1120, 1180, 40)], [(-30, 970, 30), (200, 962, 32), (440, 968, 36), (640, 965, 30), (745, 930, 24)]],
        town=[("pine", 22, 812, 1.7), ("pine", 60, 806, 1.5), ("h5", 122, 838, 2.1), ("browser", 252, 812, 2.35), ("food", 548, 838, 2.2), ("h1", 390, 848, 2.1), ("tree0", 452, 822, 1.7), ("tree1", 646, 838, 1.7), ("lighthouse", 936, 906, 2.35),
              ("tree1", 28, 912, 2.3), ("h3", 138, 920, 2.6), ("h0", 268, 930, 2.6), ("clock", 486, 938, 2.5), ("h8", 590, 926, 2.5), ("h6", 690, 916, 2.4), ("tree2", 380, 912, 2.0),
              ("tree0", 30, 1040, 3.0), ("h7", 156, 1056, 3.0), ("meetings", 332, 1052, 2.8), ("music", 560, 1062, 2.7), ("games", 688, 1052, 2.5), ("tree1", 458, 1010, 2.0),
              ("tree2", 24, 1206, 3.3), ("people", 174, 1218, 3.0), ("h16", 352, 1240, 3.1), ("home", 616, 1250, 3.0), ("h10", 784, 1216, 3.0), ("plants", 926, 1262, 2.8), ("tree0", 280, 1192, 2.3), ("tree1", 1036, 1236, 3.0), ("lamp", 524, 1158, 2.6), ("lamp", 505, 985, 2.), ("lamp", 392, 1332, 3.),
              ("bush0", 30, 1262, 3.0), ("bush1", 262, 1284, 2.6), ("bush0", 742, 1272, 2.7), ("bush1", 828, 1284, 2.8), ("bush0", 1048, 1300, 3.2),
              ("walker2", 456, 1104, 2.3), ("pair", 452, 1196, 2.7), ("cart", 330, 1366, 2.9), ("walker1", 676, 1146, 2.4), ("walker", 446, 992, 1.9),
              ("boat", 880, 1010, 2.2), ("boat2", 998, 962, 1.6)],
        lamp=(936, 763), beam=[(15, 420, .10, .50), (126, 120, .11, .34)]),
    wide=dict(horizon=548, deep=330, stars=90, calm=1010, haze=soft, blades=130000, warm=lambda q: (q - .22) * 2, smoke=[("h2", 130, 15), ("h7", 120, 22), ("h5", 110, 22)],
        clover=[(150, 1335, 90, 26, 230), (760, 1362, 120, 20, 230), (1480, 1350, 110, 22, 220), (2080, 1325, 80, 28, 230), (420, 1010, 60, 12, 70), (1560, 1062, 90, 12, 90)],
        hills=[([(-40, 520), (260, 500), (520, 522), (900, 508), (1300, 500), (1700, 486), (2240, 496)], "#86AEC0", "#27335F"), ([(-40, 540), (500, 543), (900, 532), (1400, 522), (2240, 520)], "#7FA79A", "#1E2B50")],
        land=[[(-90, 566), (60, 556), (220, 560), (330, 582), (318, 612), (200, 634), (60, 640), (-90, 650)], [(2300, 536), (2000, 524), (1700, 522), (1400, 534), (1150, 556), (980, 592), (892, 640), (900, 692), (980, 738), (1020, 792), (960, 850), (760, 892), (420, 912), (120, 918), (-90, 940), (-90, 1500), (2300, 1500)]],
        folds=[([(-20, 1050), (600, 1090), (1300, 1060), (2220, 1110)], -.12), ([(-20, 1260), (700, 1220), (1500, 1270), (2220, 1230)], -.10)],
        lanes=[[(-80, 1080, 88), (300, 1060, 78), (700, 1016, 66), (1010, 985, 58), (1225, 940, 50), (1236, 860, 44), (1400, 826, 40), (1396, 740, 34), (1530, 640, 26), (1700, 588, 18)], [(960, 846, 34), (1230, 850, 42), (1400, 830, 44), (1800, 850, 42), (2280, 862, 44)], [(1010, 720, 28), (1400, 730, 34), (1800, 726, 32), (2280, 738, 30)]],
        town=[("tree1", 30, 606, 1.5), ("food", 176, 606, 1.75), ("pine", 100, 600, 1.4), ("h5", 268, 614, 1.5), ("lighthouse", 610, 712, 2.5),
              ("h1", 1120, 598, 1.9), ("h7", 1252, 590, 1.9), ("pine", 1186, 580, 1.4), ("h15", 1392, 580, 1.9), ("tree0", 1470, 578, 1.5), ("h2", 1570, 574, 1.9), ("pine", 1660, 566, 1.5), ("browser", 1800, 588, 2.2), ("pine", 1900, 562, 1.5), ("h9", 1968, 580, 1.9), ("h11", 2066, 584, 1.9), ("tree1", 2146, 580, 1.8), ("pine", 2184, 574, 1.7),
              ("h13", 1010, 688, 2.4), ("h4", 1130, 700, 2.4), ("h0", 1238, 696, 2.4), ("clock", 1362, 706, 2.3), ("h6", 1492, 694, 2.4), ("h16", 1610, 700, 2.4), ("h3", 1722, 704, 2.4), ("school", 1850, 700, 2.3), ("h14", 1998, 702, 2.4), ("tree2", 1424, 676, 1.7), ("tree0", 2106, 690, 2.2), ("tree2", 2172, 700, 2.5),
              ("h8", 1050, 812, 2.8), ("meetings", 1180, 812, 2.6), ("music", 1500, 818, 2.5), ("tickets", 1660, 816, 2.3), ("games", 1800, 814, 2.35), ("h10", 1940, 818, 2.6), ("files", 2070, 818, 2.5), ("tree1", 2168, 816, 2.8), ("tree0", 1330, 800, 2.2), ("tree1", 1588, 790, 2.1),
              ("home", 1080, 948, 3.0), ("people", 1390, 958, 3.1), ("h12", 1552, 952, 2.9), ("plants", 1700, 968, 2.8), ("train", 1864, 956, 2.9), ("h17", 2040, 958, 2.9), ("tree0", 2146, 960, 3.0), ("tree2", 2200, 976, 3.2), ("tree2", 960, 916, 2.5), ("tree1", 1780, 930, 2.4), ("tree0", 1632, 930, 2.3), ("lamp", 1290, 900, 2.5), ("lamp", 1440, 790, 2.1), ("lamp", 1284, 1000, 2.8), ("lamp", 880, 976, 2.7), ("lamp", 1968, 880, 2.4),
              ("bush0", 1480, 984, 2.7), ("bush1", 1620, 1000, 2.8), ("bush0", 1950, 998, 2.8), ("bush1", 2120, 1010, 2.9), ("bush0", 980, 968, 2.6), ("tree0", 130, 966, 2.8), ("tree2", 54, 990, 3.0), ("bush1", 214, 984, 2.7),
              ("walker2", 1236, 884, 2.4), ("pair", 1212, 952, 2.6), ("cart", 640, 1036, 2.9), ("walker1", 1424, 846, 2.2), ("walker", 1730, 866, 2.2), ("walker1", 1402, 752, 1.8), ("walker2", 360, 1064, 2.7),
              ("boat", 350, 800, 2.6), ("boat2", 800, 800, 2.2), ("boat2", 440, 660, 1.4)],
        lamp=(610, 560), beam=[(9, 560, .085, .46), (172, 520, .085, .40)]),
)


def out(folder, names):
    """Pictures, what stands before the clock, and depth; every light says where its highest point is."""
    for n in names:
        W, H = SIZE[n]; got = {i: paint(n, i == 3) for i in (1, 3)}; top = min(q[1][0][0] for q in got.values()); peak = round(top / H - .025, 3); print(n, "highest", got[1][1][:4], round(top / H, 4), "peak", peak)
        e = int((peak + .27) * H); fade = 1 - step(e - .05 * H, e - 2, np.arange(e, dtype=F))
        for i, (c, _, front, depth) in got.items():
            c = np.uint8(c * 255 + .5); Image.fromarray(c).save(f"{folder}/{n}-{i}.webp", quality=90, method=6); Image.fromarray(np.dstack([c[:e], np.uint8(front[:e] * fade[:, None] * 255 + .5)])).save(f"{folder}/front-{n}-{i}.webp", quality=88, method=6)
        Image.fromarray(np.uint8(got[1][3] * 255)).resize((207, 448) if n == "tall" else (448, 285), Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp", quality=90, method=6)

if __name__ == "__main__": out(sys.argv[1], sys.argv[3:] or list(VIEW))
