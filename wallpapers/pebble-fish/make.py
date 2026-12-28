"""One large fish of river pebbles, laid between still, plain stones. Three rows of the water follow the fish, as in old floors, then the rows run on in slow waves. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
from board import *
from mosaic import edt
import patches

DAY = dict(water=("#1C414E", "#2C5C68", "#234E5A"), joint="#1E4551", mortar="#7D735F", back="#B5482F", side="#D9803F", belly="#EFC873", fin="#C2402F", tail="#D26A3A", band="#F1E6CF", head="#E3A33C", eye="#F6EEDD", pupil="#1D2B3A", bubble="#8FB9BC", light=1.0)
NIGHT = dict(water=("#0B1A26", "#142F40", "#0F2433"), joint="#0C202D", mortar="#2E3644", back="#6B2C36", side="#9A5638", belly="#D9A24A", fin="#7A2E3C", tail="#8C4636", band="#B9BECB", head="#C98A34", eye="#E4E6EE", pupil="#0A1220", bubble="#5F8597", light=.95)
R = 2                                                                       # points for a unit, where the rows are planned


def fish(tall):
    z, ox, oy = (1.0, 0, -89) if tall else (.70, 10, -20)
    put = lambda *p, closed=True: [(u * z + ox, v * z + oy) for u, v in curve(p, closed)]
    return z, put, dict(
        tail=put((84, 4), (108, -22), (150, -56), (158, -40), (142, -4), (160, 36), (150, 52), (108, 26)),
        top=put((-62, -44), (-40, -74), (6, -88), (52, -66), (72, -34), (20, -38)),
        low=put((-16, 46), (6, 66), (40, 88), (50, 82), (46, 60), (56, 34), (20, 38)),
        body=put((-152, 8), (-128, -22), (-84, -48), (-20, -58), (44, -42), (92, -8), (98, 10), (60, 36), (0, 54), (-66, 50), (-122, 32)),
        side=put((-34, 8), (-6, 2), (28, 14), (40, 30), (12, 34), (-20, 26)))


def plan(tall, W, H):
    """The middles of all stones, each with its kind and how deep it lies in its part."""
    r = np.random.default_rng(11); z, put, part = fish(tall); w, h = 2 * W * R, 2 * H * R; at = lambda q: [((u + W) * R, (v + H) * R) for u, v in q]; out = []

    def mask(q): im = Image.new("L", (w, h)); ImageDraw.Draw(im).polygon(at(q), fill=1); return np.asarray(im) > 0

    def row(m, long, kind, far, off=.07):
        for way in patches.border(m):
            q = way * patches.K / R - (W, H); q = np.vstack([q, q[:1]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(1, round(l[-1] / long)); t = (np.arange(n) + r.uniform() + r.normal(0, .10, n)) % n * l[-1] / n
            for u, v in zip(np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1])): out.append((u + r.normal(0, long * off), v + r.normal(0, long * off), kind, far))
    masks = {k: mask(q) for k, q in part.items()}; masks["body"] = masks["body"]; whole = np.any(list(masks.values()), 0); left = np.ones((h, w), bool); step_, long = 10.2 * z, 11.4 * z
    for k in ("side", "body", "low", "top", "tail"):
        m = masks[k] & left; left &= ~masks[k]; d = edt(m) / R
        for i in range(9):
            q = d > (i + .5) * step_
            if q.sum() < 30: break
            row(q, long, k, i)
    d = edt(~whole) / R; g = 11.5 if tall else 10.5
    for i in range(3): row(~(d > (i + .5) * g) , 13, "water", i, .05)
    for i, y in enumerate(np.arange(-H - 20, H + 20, g)):
        x = np.arange(-W - 20, W + 20, 14.5) + r.uniform(0, 14.5); x = x + r.normal(0, 1.2, len(x)); v = y + 7 * np.sin(x / 74 + y / 120) + 4 * np.sin(x / 41 - y / 90 + 1) + r.normal(0, .5, len(x))
        for a, b in zip(x, v):
            p, q = int((a + W) * R), int((b + H) * R)
            if not (0 <= p < w and 0 <= q < h) or d[q, p] > 3 * g + g * .42: out.append((a, b, "water", 9))
    return z, put, whole, out


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); night = i == 3
    z, put, whole, dots = plan(tall, W, H); r = np.random.default_rng(4); p = np.array([(u, v) for u, v, _, _ in dots], F); kind = np.array([q[2] for q in dots]); far = np.array([q[3] for q in dots])
    eye = put((-108, -8), closed=False)[0]; big = [(*eye, 12.5 * z, "eye"), (*eye, 6.2 * z, "pupil")]; mouth = put((-152, 8), closed=False)[0]; big += [(mouth[0] + a, mouth[1] - b, s, "bubble") for a, b, s in (((-10, 24, 5.5), (4, 44, 4), (-6, 60, 3)) if tall else ((-22, 18, 5.5), (-30, 38, 4), (-22, 54, 3)))]
    keep_ = np.ones(len(p), bool)
    for u, v, s, _ in big: keep_ &= np.hypot(p[:, 0] - u, p[:, 1] - v) > s + 3.4
    p, kind, far = p[keep_], kind[keep_], far[keep_]; n = len(p)
    for _ in range(2):                                                      # two that lie too close become one
        ok = np.ones(n, bool)
        for a in range(n):
            if ok[a]: near = np.hypot(p[:, 0] - p[a, 0], p[:, 1] - p[a, 1]) < 6.2 * (z if kind[a] != "water" else 1.0); near[:a + 1] = False; ok &= ~near
        p, kind, far = p[ok], kind[ok], far[ok]; n = len(p)
    # ---- the color of each stone
    u, v = (p - np.array(put((0, 0), closed=False)[0], F)).T / z; t = np.clip((p[:, 1] + H) / (2 * H), 0, 1); wa = [lin(q) for q in c["water"]]
    col = np.where(t[:, None] < .5, wa[0] + (wa[1] - wa[0]) * step(.12, .5, t)[:, None], wa[1] + (wa[2] - wa[1]) * step(.5, .85, t)[:, None]) * (1 + r.normal(0, .085, n))[:, None] * (1 + r.normal(0, .035, (n, 3)))
    f = kind != "water"; s = np.clip((v + 52) / 100 + r.normal(0, .09, n), 0, 1)[:, None]; body = np.where(s < .5, mix(lin(c["back"]), lin(c["side"]), s[:, 0] * 2), mix(lin(c["side"]), lin(c["belly"]), s[:, 0] * 2 - 1))
    put_ = lambda m, q: col.__setitem__(m, (q[m] if np.ndim(q) == 2 else q) * (1 + r.normal(0, .16, m.sum()))[:, None] * (1 + r.normal(0, .04, (m.sum(), 3))))
    put_(kind == "body", body); put_((kind == "body") & (u < -76 + .0022 * (v - 4) ** 2), lin(c["head"])); put_((kind == "body") & (np.abs(u + 70 - .0022 * (v - 4) ** 2) < 6), lin(c["band"]))
    for a in (4, 52): put_((kind == "body") & (np.abs(u - a - .0045 * (v + 4) ** 2) < 5.6), lin(c["band"]))
    for q in ("tail", "top", "low", "side"): put_(kind == q, lin(c["fin"] if q in ("top", "low") else c["tail"])); put_((kind == q) & (far == 0) & (r.uniform(size=n) < .30), lin(c["head"]))
    put_((kind == "side") & (far == 0), lin(c["band"]))
    # ---- how far each point is from the edge of its stone
    e = np.zeros(x.shape, F); who = np.zeros(x.shape, np.int32); size = int(56 * k)
    for b in range(0, x.shape[0], size):
        for a in range(0, x.shape[1], size):
            o = np.s_[b:b + size, a:a + size]; X, Y = x[o], y[o]; q = np.flatnonzero((p[:, 0] > X.min() - 26) & (p[:, 0] < X.max() + 26) & (p[:, 1] > Y.min() - 26) & (p[:, 1] < Y.max() + 26)); P = p[q]
            d = (X[..., None] - P[:, 0]) ** 2 + (Y[..., None] - P[:, 1]) ** 2; j = d.argmin(-1); m = np.take_along_axis(d, j[..., None], -1); gap = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])[j]; side = (d - m) / np.maximum(2 * gap, .01); np.put_along_axis(side, j[..., None], 99, -1)
            soft_ = np.where(f[q][j], .80, .70)[..., None]; e[o] = -(soft_ * np.log(np.exp(-side / soft_).sum(-1, keepdims=True) + 1e-9))[..., 0]; who[o] = q[j]
    infish = f[who]; tone = col[who]
    for a, b, s, q in big: d = s - np.hypot(x - a, y - b); m = d > -1.0; e = np.where(m, d, e); tone = np.where(m[..., None], lin(c[q]), tone); infish = infish | (m if q != "bubble" else False)
    cut = np.where(infish, .50, .55); body_ = cover(-(e - cut), 1.5 / k); round__ = np.where(infish, 4.4, 2.0); high = np.sqrt(np.clip(1 - (1 - np.clip((e - cut) / round__, 0, 1)) ** 2, 0, 1)); gy, gx = np.gradient(blur(high, .35 * k)); lit = (gx * .6 + gy * .8) * k * np.where(infish, 2.1, .62)
    grit = fbm(x * .35, y * .35, 3, 5); vein = noise(x * .10 + who * 3.1, y * .22 + who * 1.7, 6); tone = tone * (1 + np.where(infish, .10, .075) * grit + np.where(infish, .10, .06) * vein)[..., None]
    # ---- joints, pale around the fish and dark in the water
    wide = blur(infish.astype(F), .5 * k); joint = mix(lin(c["joint"]) * (1.05 - .15 * np.abs(y / H))[..., None], lin(c["mortar"]) * (1 + .12 * grit)[..., None], np.clip(wide * 1.6, 0, 1)); cast = np.zeros_like(e); n_ = max(1, int(.9 * k)); cast[n_:, n_:] = body_[:-n_, :-n_]; joint = joint * (1 - np.where(infish, .42, .20) * cast)[..., None]
    a = mix(joint, tone * (1 - np.clip(lit, 0, .62))[..., None] + np.clip(-lit, 0, 1)[..., None] * np.where(infish, .26, .030)[..., None] * (lin("#FFF4DE") if not night else lin("#BFD2FF")), body_)
    # ---- still water lies over all: one slow light, and wet pebbles in the fish
    slow = fbm(x * .008, y * .013, 3, 9); a = a * (1 + (.09 if tall else .08) * slow * np.where(infish, .6, 1))[..., None]; cy = put((0, 0), closed=False)[0][1]; near = np.exp(-((x / (190 if tall else 230)) ** 2 + ((y - cy) / (100 if tall else 84)) ** 2) * 1.2); a = a * (1 + (.16 if not night else .42) * near)[..., None]
    wet = np.exp(-(((e - cut) / round__ - .52) / .16) ** 2) * np.clip(-lit * 2.4, 0, 1) * infish; a = a + (wet * (.20 if not night else .16))[..., None] * lin("#FFFFFF" if not night else "#C9DAFF")
    a = a * (1 - .16 * np.clip(np.abs(x) / W - .55, 0, 1) ** 1.5)[..., None]; depth = np.where(infish, .75, .35).astype(F)
    return grain(film(a * c["light"]), .004), np.zeros_like(x), blur(depth, 6 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Pebble Fish", "about": "One large fish of river pebbles, laid between still, plain stones.", "added": "2026-12-28", "tags": ["fish", "pebbles", "stones", "water", "day and night"]}, paint, {"tall": (390 - 178) / 780, "wide": (180 - 90) / 360}, over=1.5, jobs=2, lights=(1, 3))
