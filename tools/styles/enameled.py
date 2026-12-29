"""Enamel: things of sheet iron under a coat of glass, as in a kitchen or a garden. The gloss is thick and not quite even, with a soft window in it; rims are rolled and dipped in dark blue;
where a thing was knocked, at corners, feet and handles, the coat is off and the iron shows, with a little rust.
  python3 -W ignore tools/styles/try.py enameled <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from felt import put, disc, egg, box, ONE
from mosaic import edt, soft, step, slope

K = 8                                                        # points for one unit
C_ = dict(white="#F4F2EA", cream="#F3E6C0", navy="#1C2F63", blue="#2A62AE", sky="#7FB4D3", red="#C62B26", orange="#E0672A", yellow="#EDB532", green="#2F7F5B", mint="#9CCBB4", iron="#24252A", rust="#93481D", steel="#AEB6BD",
          paper="#FBF6E8", ink="#2B3352", glass="#22344E", wood="#A86B36", water="#CFE2E6", rubber="#2C2D33", gold="#D9A441", brown="#4A2B1C")
lin = lambda c: np.array([int(C_.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2
unit = lambda v: np.asarray(v, np.float32) / np.linalg.norm(v)
SUN, HALF = unit([-.50, -.62, .60]), unit([-.50, -.62, 1.60])
blur = lambda a, r: soft(a, max(1, round(r * K / 1.6)))


# ---- What a part can be. Always first the path, then the color.
#   r: how wide the edge bends down; up: how much the middle rises; w: line instead of field; rim=[(width, color, path that limits it or None)]; paint=[(path, color, width or 0)] lies under the gloss;
#   dip=[(width, color, "top" or "foot")] on vessels; sheen: a window over the whole face, (x, y, width, height) or None;
#   press=[(path, width, how high)]; chips=[(x, y, r)]; speck=color; win: strength of the window; drop: shadow on what lies below; clip: only inside this path
coat = lambda d, c="white", r=5., **k: dict(form="puff", what="enamel", d=d, c=c, r=r, **k)
pot = lambda d, c="white", **k: dict(form="pot", what="enamel", d=d, c=c, **k)
ball = lambda x, y, r, c="white", what="enamel", **k: dict(form="ball", what=what, d=disc(x, y, r), c=c, at=(x, y, r), **k)                   # turned round an upright axis
tube = lambda d, w, c="navy", what="enamel", **k: dict(form="tube", what=what, d=d, w=w, c=c, **k)
iron = lambda d, r=2., c="iron", **k: dict(form="puff", what="iron", d=d, c=c, r=r, **k)
rod = lambda d, w, c="iron", **k: dict(form="tube", what="iron", d=d, w=w, c=c, **k)
steel = lambda d, r=2., c="steel", **k: dict(form="puff", what="steel", d=d, c=c, r=r, **k)
flat = lambda d, c="paper", r=.6, **k: dict(form="puff", what="flat", d=d, c=c, r=r, **k)
glass = lambda d, c="glass", r=6., **k: dict(form="puff", what="glass", d=d, c=c, r=r, **k)


@lru_cache(None)
def noise(r, seed, n=1200):
    """Soft clouds, about r points wide, around 0 and 1 strong."""
    k = max(4, round(n / r)); a = np.pad(np.random.default_rng(seed).normal(0, 1, (k, k)).astype(np.float32), 4, "wrap")      # it runs on over its border without a seam
    a = np.asarray(Image.fromarray(a, "F").resize((n, n), Image.BICUBIC, box=(4, 4, 4 + k, 4 + k))); return (a - a.mean()) / a.std()


class Shelf:
    def __init__(s): s.n = 108 * K; s.c = np.zeros((s.n, s.n, 3), np.float32); s.a = np.zeros((s.n, s.n), np.float32); s.i = 0

    def mask(s, d, A, b, w=0, wob=0.):
        x0, y0, x1, y1 = b; W, H = (x1 - x0) * 2, (y1 - y0) * 2; m = np.zeros((H, W), bool); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); lines = Image.new("L", (W, H)); pen = ImageDraw.Draw(lines)
        for q, closed in trace(d):
            p = ((np.c_[np.array(q, float), np.ones(len(q))] @ A[:2].T) * K - (x0, y0)) * 2; p = [tuple(v) for v in p]
            if w:
                r = w * z * K; pen.line(p + p[:1] if closed else p, fill=255, width=max(1, round(2 * r)), joint="curve"); [pen.ellipse((x - r, y - r, x + r, y + r), fill=255) for x, y in (p if closed else (p[0], p[-1]))]
            else: im = Image.new("L", (W, H)); ImageDraw.Draw(im).polygon(p, fill=255); m ^= np.asarray(im) > 0
        if w: m = np.asarray(lines) > 0
        return m.reshape(H // 2, 2, W // 2, 2).mean((1, 3)).astype(np.float32)

    def cut(s, r, seed, b): t = noise(r, seed); n = len(t); x0, y0, x1, y1 = b; return t[np.ix_((np.arange(y0, y1) + s.i * 257) % n, (np.arange(x0, x1) + s.i * 149) % n)]

    def lay(s, p):
        s.i += 1; A = p.get("A", ONE); z = math.sqrt(abs(np.linalg.det(A[:2, :2]))); R = A[:2, :2] / z; q = np.concatenate([np.array(v, float) for v, _ in trace(p["d"])]); lo, hi = q.min(0), q.max(0); v = np.c_[q, np.ones(len(q))] @ A[:2].T; e = p.get("w", 0) * z / 2 + 4
        b = (*(max(0, int(t)) for t in (v.min(0) - e) * K), *(min(s.n, int(t) + 1) for t in (v.max(0) + e) * K)); x0, y0, x1, y1 = b
        if x1 - x0 < 4 or y1 - y0 < 4: return
        sl = (slice(y0, y1), slice(x0, x1)); m = s.mask(p["d"], A, b, p.get("w", 0))
        if p.get("clip"): m = m * s.mask(p["clip"], A, b)
        if m.max() < .5: return
        d = edt(m > .5) / K / z; sy, sx = np.mgrid[y0:y1, x0:x1].astype(np.float32) / K; I = np.linalg.inv(A); X, Y = I[0, 0] * sx + I[0, 1] * sy + I[0, 2], I[1, 0] * sx + I[1, 1] * sy + I[1, 2]
        # ---- form
        side = None
        if p["form"] == "pot":
            h_ = np.linspace(lo[1], hi[1], 400); wide = np.zeros((400, 2)); wide[:] = np.nan
            for t, _ in trace(p["d"]):
                t = np.array(list(t) + [t[0]], float)
                for i, y in enumerate(h_):
                    a, c = t[:-1], t[1:]; k = (a[:, 1] <= y) != (c[:, 1] <= y)
                    if k.any(): xs = a[k, 0] + (y - a[k, 1]) * (c[k, 0] - a[k, 0]) / (c[k, 1] - a[k, 1]); wide[i] = np.nanmin([wide[i, 0], xs.min()]), np.nanmax([wide[i, 1], xs.max()])
            ok = ~np.isnan(wide[:, 0]); L_, R_ = (np.interp(h_, h_[ok], wide[ok, j]) for j in (0, 1)); half = np.maximum((R_ - L_) / 2, .3); mid = (R_ + L_) / 2; pad = np.pad(half, 8, "edge"); half_ = np.convolve(pad, np.ones(9) / 9, "same")[8:-8]; inc = np.clip(np.gradient(half_, h_), -2.2, 2.2)
            u = np.clip((X - np.interp(Y, h_, mid)) / np.interp(Y, h_, half), -.985, .985); ny = -np.interp(Y, h_, inc); n = np.stack([u, ny, np.sqrt(1 - u * u)], -1); side = u; tall = np.clip((Y - lo[1]) / (hi[1] - lo[1]), 0, 1); n[..., :2] = n[..., :2] @ R.T; h = np.zeros_like(m)
        elif p["form"] == "ball": x, y, r = p["at"]; u, w_ = (X - x) / r, (Y - y) / r; k = np.minimum(1, .985 / np.maximum(np.hypot(u, w_), 1e-6)); u, w_ = u * k, w_ * k; n = np.stack([u, w_, np.sqrt(np.clip(1 - u * u - w_ * w_, 0, 1))], -1); n[..., :2] = n[..., :2] @ R.T; h = np.zeros_like(m)
        else:
            r = p["w"] / 2 if p["form"] == "tube" else min(p["r"], max(d.max(), .3)); t = 1 - np.clip(d / r, 0, 1); h = r * np.sqrt(np.clip(1 - t * t, 0, 1)) * p.get("steep", 1.)
            if p.get("up"): h = h + p["up"] * blur(np.sin(np.clip(d / max(d.max(), .1), 0, 1) * math.pi / 2), 5 * z)      # no crease where two slopes meet
            if p.get("hollow"): h = -h
            n = None
        for q_ in p.get("press", ()): h = h + q_[2] * blur(s.mask(q_[0], A, b, q_[1]), .55)
        for r_, seed, k in ((40, 3, .035), (100, 5, .16)): h = h + (k if p["what"] in ("enamel", "glass") else 0) * s.cut(r_, seed, b) * p.get("rough", 0 if p["form"] == "ball" else 1)      # the coat is not quite even
        g = slope(blur(h * z, .5 if p["what"] in ("enamel", "glass") else .28)) * K
        if n is None: n = np.dstack([-g, np.ones(m.shape, np.float32)])
        else: n = n + np.dstack([-g, np.zeros(m.shape, np.float32)])
        n = (n / np.linalg.norm(n, axis=-1, keepdims=True)).astype(np.float32); nz = np.clip(n[..., 2], 0, 1); what = p["what"]
        # ---- color under the gloss
        c = np.broadcast_to(lin(p["c"]), m.shape + (3,)).copy(); mix = lambda a, col, k: a * (1 - k[..., None]) + lin(col) * k[..., None]
        if p.get("fade"): x, y, X1, Y1, col = p["fade"]; k = np.clip(((X - x) * (X1 - x) + (Y - y) * (Y1 - y)) / ((X1 - x) ** 2 + (Y1 - y) ** 2) + .05 * s.cut(20, 9, b), 0, 1); c = mix(c, col, k)
        if p.get("speck"): t = s.cut(9, 31, b) + .6 * s.cut(4, 32, b); c = mix(c, p["speck"], step(1.35, 1.6, t) * .92)
        for q_ in p.get("paint", ()): c = mix(c, q_[1], np.clip(blur(s.mask(q_[0], A, b, q_[2] if len(q_) > 2 else 0), .16), 0, 1))
        for q_ in p.get("rim", ()):
            k = step(.35, -.35, d - q_[0] - .10 * q_[0] ** .5 * s.cut(30, 41, b)); k = k * s.mask(q_[2], A, b) if len(q_) > 2 and q_[2] else k; c = mix(c, q_[1], k)
        for w_, col, end in p.get("dip", ()):
            bow = p.get("bow", .10) * np.interp(Y, h_, half) * (1 - nz); e_ = (Y - lo[1] if end == "top" else hi[1] - Y) - bow; c = mix(c, col, step(.3, -.3, e_ - w_ - .10 * s.cut(26, 41, b)))
        # ---- light
        dif = np.clip(n @ SUN, 0, 1); sky = .5 - .5 * n[..., 1]; back = np.clip(n @ unit([.75, .45, .25]), 0, 1); cool, warm = np.array([.92, .97, 1.08], np.float32), np.array([1.05, 1., .93], np.float32)
        L = .44 * sky[..., None] * cool + 1.02 * dif[..., None] * warm + .10 * back[..., None] * np.array([1.1, .95, .85], np.float32) + .05; out = c * L
        fr = .04 + .96 * (1 - nz) ** 5; q = 2 * nz[..., None] * n; win = np.zeros_like(m); wx, wy = q[..., 0] + .56, q[..., 1] + .66
        if what in ("enamel", "glass", "steel"):
            if side is not None:                               # a vessel shows the window bent into a tall strip
                a0, a1 = p.get("pane", (.14, .60)); ty = (tall - a0) / (a1 - a0); win = step(-.72, -.66, side) * step(-.34, -.40, side) * step(0, .05, ty) * step(1, .95, ty) * (1 - .75 * np.exp(-((side + .53) / .018) ** 2)) * (1 - .75 * np.exp(-((ty - .5) / .03) ** 2)); win = win + .26 * step(.74, .78, side) * step(.90, .86, side) * step(-.1, .1, ty) * step(1.35, 1.1, ty)
            elif p["form"] == "tube" and p["w"] < 9: win = np.clip(n @ HALF, 0, 1) ** 60 * .95
            elif p["form"] == "ball" or what == "glass":      # on a ball it bulges
                bx, by = n[..., 0] + .43 - .22 * n[..., 1] ** 2, n[..., 1] + .47 - .22 * n[..., 0] ** 2; win = step(.19, .16, np.abs(bx)) * step(.19, .16, np.abs(by)) * (1 - .7 * np.exp(-(bx / .02) ** 2)) * (1 - .7 * np.exp(-(by / .02) ** 2)) + .30 * np.clip(n @ unit([.62, .55, .55]), 0, 1) ** 26
            else:
                win = .8 * np.clip(n @ HALF, 0, 1) ** 70 * step(.98, .90, nz) + .22 * np.clip(n @ unit([.62, .55, .55]), 0, 1) ** 26
                if p.get("sheen"):                             # the window over a flat face, a little bent by the uneven coat
                    x, y, a, e = p["sheen"]; bx = X - x + .10 * (Y - y) + .28 * s.cut(60, 71, b); by = Y - y + .16 * bx + .28 * s.cut(60, 72, b); ed = lambda v, t: step(0, .5, v) * step(t, t - .5, v); pane = ed(bx, a) * ed(by, e) * (1 - .8 * np.exp(-((bx - a / 2) / .42) ** 2)) * (1 - .8 * np.exp(-((by - e / 2) / .42) ** 2)); win = win + pane * (.62 - .30 * by / e)
            win = blur(win.astype(np.float32), .22) * p.get("win", 1.)
        if what == "enamel": deep = np.exp(-d / .7)[..., None]; out = out * (1 - .30 * deep); out = out * (1 - .5 * fr[..., None]) * (1 - .35 * np.clip(win, 0, 1))[..., None] + (fr * (.10 + .75 * step(.1, -.7, n[..., 1])) + .72 * win)[..., None] * np.array([1, 1.01, 1.03], np.float32)
        elif what == "glass": out = c * (.22 + .5 * back[..., None] ** 2 + .35 * dif[..., None]) + (fr * .5 + .85 * win)[..., None]
        elif what == "steel": env = .30 + .60 * step(-.25, -.45, q[..., 1]) + .25 * step(.15, .5, q[..., 1]) - .20 * np.exp(-((q[..., 1] + .05) / .16) ** 2); out = c * (env + .30 * dif)[..., None] + (.55 * np.clip(n @ HALF, 0, 1) ** 40)[..., None]
        elif what == "iron": out = c * (L + .05) * (1 + .16 * s.cut(2, 51, b))[..., None] + ((.13 + .03 * s.cut(1, 52, b)) * np.clip(n @ HALF, 0, 1) ** 9 + .06 * fr)[..., None]
        else: out = c * (.24 + .40 * sky + .74 * dif)[..., None] * (1 + .02 * s.cut(2, 53, b))[..., None]
        # ---- where it was knocked
        if what == "enamel":
            wild = .40 * s.cut(16, 61, b) + .16 * s.cut(7, 62, b)
            for x, y, r in p.get("chips", ()):
                f_ = (r * (1 + wild * .6) - np.hypot(X - x, (Y - y) * 1.08)); hole = step(-.10, .16, f_); ring_ = step(-.75, -.45, f_) * (1 - hole); t = blur(np.clip(f_, -1.5, 1.2), .2); gg = slope(t) * K; lit = np.clip(gg @ np.array([.62, .78], np.float32), -1, 1)
                rust = np.clip(.40 + .30 * s.cut(16, 63, b) + .08 * s.cut(5, 64, b), 0, 1) * step(1.5, .1, f_); bare = (lin("iron") * 1.2 * (1 - rust[..., None]) + lin("rust") * 1.1 * rust[..., None]) * (.55 + .7 * dif[..., None]) * (1 + .22 * s.cut(2, 65, b))[..., None]
                out = out * (1 - ring_[..., None] * .5) + ring_[..., None] * .5 * np.clip(lin("#D8D2C4") * (.55 - .55 * lit)[..., None], 0, 1); out = out * (1 - hole[..., None]) + bare * hole[..., None]
                run = np.exp(-((X - x - .15 * r * s.cut(30, 66, b)) / (.30 * r)) ** 2) * step(0, .5, Y - y) * np.exp(-np.maximum(Y - y - r, 0) / (1.5 * r)) * (1 - hole) * p.get("stain", .34); out = out * (1 - run[..., None]) + out * run[..., None] * np.array([.93, .62, .36], np.float32)
            holes = np.random.default_rng(s.i + 7); ys, xs = np.nonzero(d > 3.5)
            for _ in range(p.get("pins", 3) if len(ys) > 4000 else 0): i = holes.integers(len(ys)); e = np.hypot(sx - sx[ys[i], xs[i]], sy - sy[ys[i], xs[i]]); out = out * (1 - .75 * step(.30, .14, e))[..., None]
        # ---- shadow on what lies below, then the part
        k = p.get("drop", .55)
        if k: t = np.pad(m, 24)[24 - 10:-24 - 10, 24 - 8:-24 - 8]; t = np.maximum(blur(t, 1.1 * z), .7 * blur(m, .5)); s.c[sl] *= (1 - k * t * (1 - m))[..., None]
        s.c[sl] = s.c[sl] * (1 - m[..., None]) + np.clip(out, 0, 1.6) * m[..., None]; s.a[sl] = s.a[sl] + m * (1 - s.a[sl])

    def picture(s):
        c = s.c / np.maximum(s.a, 1e-3)[..., None]; c = np.where(c > .80, .80 + .20 * np.tanh((c - .80) / .20), c); return Image.fromarray(np.dstack([np.clip(np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255), np.clip(s.a, 0, 1) * 255 + .5]).astype(np.uint8), "RGBA")


def mouth(x, y, a, b, rim="navy", inside="white", w=3.4, **k):
    """An opening seen a little from above: the far wall inside, then the rolled rim."""
    return [flat(egg(x, y, a, b), inside, r=.4, fade=(x - a, y - b, x + a * .6, y + b, "#8E98A8"), drop=0), tube(egg(x, y, a, b), w, rim, **k)]


pol = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
xy = lambda *p: " ".join("%.2f" % v for v in p)

foot = lambda x, X, y, k=.09: f"C{X - (X - x) * .12:.1f} {y + (X - x) * k:.1f} {x + (X - x) * .12:.1f} {y + (X - x) * k:.1f} {x} {y}"      # the round edge of a vessel on the table, from right to left
def lands(x, y, r, lon=14, lat=16, tilt=-14):
    """The old world, seen from far: rough coasts in degrees, laid on a ball."""
    coast = ["-6 35 10 37 11 33 20 31 32 31 35 28 43 12 51 11 47 3 40 -5 40 -15 35 -20 35 -25 31 -30 26 -34 18 -34 15 -27 12 -17 13 -9 9 -1 9 4 4 6 -8 4 -13 8 -17 14 -16 22 -10 30",
             "-9 37 -9 43 -2 44 -2 48 4 51 9 54 9 57 12 55 21 55 24 59 30 60 22 62 25 65 21 65 17 60 14 56 11 59 5 60 8 64 15 68 25 71 40 67 60 69 80 73 104 77 104 20 98 16 92 21 87 20 80 8 73 18 67 25 57 26 50 30 57 24 58 20 52 16 44 13 39 21 35 29 36 36 28 37 27 41 23 37 20 41 13 45 18 40 16 38 9 44 3 42 -1 37", "44 -25 47 -25 50 -15 48 -13 44 -18", "-5 50 1 51 -1 54 -3 58 -6 56 -3 54", "-54 60 -44 60 -22 70 -20 80 -50 82 -66 76", "-81 -5 -70 -18 -71 -40 -66 -55 -62 -40 -48 -27 -35 -8 -50 0 -62 10 -75 10"]
    out, la = [], math.radians(lat)
    for c in coast:
        q = np.array(c.split(), float).reshape(-1, 2); q = np.concatenate([np.linspace(a, b, 7)[:-1] for a, b in zip(q, np.roll(q, -1, 0))]); o, b = np.radians(q[:, 0] - lon), np.radians(q[:, 1])
        u, v, w = np.cos(b) * np.sin(o), np.sin(b) * math.cos(la) - np.cos(b) * np.cos(o) * math.sin(la), np.sin(b) * math.sin(la) + np.cos(b) * np.cos(o) * math.cos(la); k = np.where(w < 0, 1 / np.maximum(np.hypot(u, v), 1e-6), 1.); u, v = u * k * .985, v * k * .985
        if (w > .05).sum() > 3: t = math.radians(tilt); out.append("M" + "L".join(xy(x + r * (a * math.cos(t) + e * math.sin(t)), y - r * (e * math.cos(t) - a * math.sin(t))) for a, e in zip(u, v)) + "Z")
    return out


THINGS = dict(
    phone=[
        rod("M74 92C74 106 96 106 98 92C99 82 92 78 93 66C94 52 96 40 93 28", 2.8, "rubber"),
        coat("M36 26H72C78 26 81 29 82 35L88 88C89 95 85 99 78 99H30C23 99 19 95 20 88L26 35C27 29 30 26 36 26Z", "white", 7, up=2, rim=[(3.2, "navy")], chips=[(23, 92, 3.6), (84, 95, 2.2)], sheen=(27.5, 39, 11, 15)),
        steel("M36 30V20H43V30ZM65 30V20H72V30Z", 2), coat(disc(54, 65, 22), "navy", 4, up=1.5), coat(disc(54, 65, 18.6), "white", 2, drop=.3, pins=0),
        *[iron(disc(*pol(54, 65, 13.2, a), 2.9), 1, drop=0) for a in range(-150, 151, 30)], ball(54, 65, 6.6, "red"),
        coat("M8 23C8 9 26 6 54 6S100 9 100 23C100 30 97 34 91 34H82C77 34 75 31 74 27C73 23 70 21 64 21H44C38 21 35 23 34 27C33 31 31 34 26 34H17C11 34 8 30 8 23Z", "navy", 9, up=2, chips=[(97, 27, 2.4)], sheen=(17, 11, 13, 9))],
    messages=[
        rod("M24 34C10 0 90 0 76 34", 2.8), dict(tube("M41 9.6C46 8 54 8 59 9.6", 6, "wood", "flat")),
        pot("M34 25H66C67 32 68 36 73 42C80 49 83 55 83 64V96" + foot(17, 83, 96) + "V64C17 55 20 49 27 42C32 36 33 32 34 25Z", "sky", dip=[(6, "navy", "foot")], chips=[(23, 97, 3.4)], pane=(.26, .62)),
        pot("M31 20C31 16 38 15 50 15S69 16 69 20V26" + foot(31, 69, 26) + "Z", "white", dip=[(4.4, "navy", "foot")], pane=(.12, .6)), ball(50, 13, 4.6, "navy"), iron(disc(24, 40, 4), 2), iron(disc(76, 40, 4), 2),
        rod("M36 34C46 38 56 38 63 35C70 38 72 44 74 50", 1.4, "#D8C08E"),
        *put([flat("M-27 -17H20L27 -10V19H-27Z", "paper", 1., drop=.7, press=[("M-27 1H27", .5, .15)]), iron(disc(0, -11.6, 2.1), 1, drop=0), flat("M20 -17V-10H27Z", "#D9CFB6", .4), dict(tube("M-20 -3C-16 -6 -14 0 -10 -3S-4 0 0 -3S8 0 19 -4M-20 5C-15 2 -12 8 -7 5S2 8 8 5M-20 13C-16 10 -13 16 -8 13S-1 14 1 12", 2.4, "blue", "flat"), drop=0), coat("M14 16.6C6 11 9 5 14 8.6C19 5 22 11 14 16.6Z", "red", 1.6, drop=.2, pins=0)], 9, move=(71, 68))],
    camera=[
        steel(box(20, 19, 36, 32, 3), 2), iron(box(78, 20, 94, 32, 3), 2), coat("M37 32L42 16C43 13 45 12 48 12H64C67 12 69 13 70 16L75 32Z", "white", 4, rim=[(2., "navy")], pins=0),
        coat("M14 27H94C100 27 104 31 104 37V86C104 92 100 96 94 96H14C8 96 4 92 4 86V37C4 31 8 27 14 27Z", "red", 7, up=1.5, chips=[(8, 91, 4.2), (100, 31, 2.4)], paint=[("M4 40H104V83H4Z", "white")], pins=2, sheen=(9, 44, 12, 16)),
        dict(tube("M4.8 40H103.2M4.8 83H103.2", 2.4), drop=0), iron(disc(54, 61, 28), 3), coat(disc(54, 61, 25.6) + disc(54, 61, 18), "navy", 3.6), steel(disc(54, 61, 18.4) + disc(54, 61, 15), 1.6), ball(54, 61, 15.4, "#1D3B66", "glass", fade=(46, 50, 64, 76, "#4C6FA8")), glass(box(48, 17, 64, 25, 2), "#31537D", 2, win=.4), ball(90, 50, 4.4, "yellow", pins=0)],
    browser=[
        pot("M38 95C40 90 48 88 48 80H60C60 88 68 90 70 95L79 98V101" + foot(29, 79, 101) + "V98Z", "#EAE7DD", dip=[(5, "navy", "foot")], chips=[(33, 102, 2.2)], win=.7),
        rod("M38.6 6.4A41 41 0 1 0 85.8 71.6", 5.4, "iron"), iron(disc(39, 6.6, 4.4), 3, "iron"), iron(disc(85, 72.6, 4.4), 3, "iron"),
        ball(60, 41, 36.4, "blue", win=.8, paint=[(d, "#F8E7B4") for d in lands(60, 41, 36.4)], chips=[(82, 66, 2.6)], pins=2)],
    mail=[
        *put([flat(box(-31, -20, 31, 24, 1), "paper", .8), dict(tube("M-30 -19L0 5L30 -19", 1.7, "#B9AB8A", "flat"), drop=0), coat(box(17, -15, 27, -4, .6), "red", 1, pins=0, drop=.2)], -7, move=(55, 27)),
        coat("M20 41C20 36 34 33 54 33S88 36 88 41L94 50V96C94 101 91 104 86 104H22C17 104 14 101 14 96V50Z", "yellow", 6, up=2, rim=[(3., "navy")], chips=[(18, 99, 3.6)]),
        flat(box(22, 47, 86, 57, 3), "#15161A", 1, drop=0), coat("M17 36C17 31 33 28 54 28S91 31 91 36L99 50C99 53 97 54 94 54H14C11 54 9 53 9 50Z", "navy", 6, up=2, chips=[(94, 51, 2.4)], sheen=(24, 33, 14, 13)),
        coat(box(27, 63, 81, 79, 3), "white", 2, rim=[(1.7, "navy")], pins=0, drop=.4), dict(tube("M35 71H63", 3.4, "ink", "flat"), drop=0), iron(disc(54, 91, 5.6), 2), flat("M54 88A2 2 0 0 1 55 91.6L55.8 94.6H52.2L53 91.6A2 2 0 0 1 54 88Z", "#08080A", .3, drop=0)],
    photos=put([
        coat(box(-47, -37, 47, 41, 9), "white", 4), coat(box(-38, -28, 38, 32, 5), "#DDE4E6", 6, hollow=1, drop=0), flat(box(-35, -25, 35, 29, 4), "#A9CFDA", .6, drop=0, fade=(-35, -25, 35, 29, "#D3E8EC")),
        *put([flat(box(-27, -20, 27, 20, .6), "paper", .6), flat(box(-23, -16, 23, 16, .3), "#A9D0E2", .2, drop=0, paint=[("M-23 16V3L-10 -8L2 4L9 -2L23 9V16Z", "green"), ("M-23 16V10C-8 4 6 14 23 8V16Z", "#7FA650"), (disc(11, -8, 4.6), "yellow")])], -11, move=(-1, 2)),
        dict(tube("M-33 -14C-30 -18 -28 -20 -25 -22M-33 -6C-32 -9 -31 -10 -30 -12M18 26.4C24 26 28 24 32 20", 1.2, "white", "flat"), drop=0),
        tube(box(-47, -37, 47, 41, 9), 6.4, chips=[(-44, 38, 3.8), (47, -20, 2.6)]),
        *put([steel("M-3.4 -30C-3.4 -35 3.4 -35 3.4 -30L2.6 28L.4 34H-.4L-2.6 28Z", 2, "#EEF1F4", drop=.8), steel("M3 -30C3 -34 8 -33 8 -29L3.6 30L1.6 34Z", 1.6, "#D3DAE0")], 42, move=(32, -15))], -6, move=(52, 58), size=.94),
    calendar=[
        rod("M54 7L30 26M54 7L78 26", 2.4), iron(disc(54, 7, 4.2), 3),
        coat(box(12, 22, 96, 104, 9), "white", 6, up=1, rim=[(3, "navy")], paint=[("M12 14H96V44H12Z", "red")], chips=[(15, 99, 4.), (94, 26, 2.2)], pins=4, sheen=(18, 27, 11, 13)),
        dict(tube("M14 45H94", 2.4), drop=0), *[iron(disc(x, 34, 4.4), 2) for x in (36, 74)],
        coat("M27 61C31 51 51 51 51 63C51 69 47 72 43 73.4C48 74.6 53 78 53 84C53 98 30 98 25.6 87L32.6 84C35 91 45.6 90 45.6 84C45.6 78 41 77 36 77V70C41 70 43.8 68 43.8 63.6C43.8 57.6 35.6 58 33.6 63.6Z", "navy", 2.6, pins=0, drop=.25), coat("M61 63L74 53H80V94H72V63.6L64.6 69Z", "navy", 2.6, pins=0, drop=.25)],
    music=[
        coat("M10 82H82L88 100C89 103 87 105 84 105H8C5 105 3 103 4 100Z", "white", 4, up=1, rim=[(2.4, "navy")], chips=[(7, 101, 3.2)], sheen=(14, 89, 11, 9)), rod("M84 94H98V84", 3), dict(tube("M98 85V78", 5.6, "wood", "flat")),
        iron(egg(42, 80, 34, 7), 1.6), dict(tube(egg(42, 79.6, 24, 4.6) + egg(42, 79.6, 15, 2.8), .7, "#5A5C66", "flat"), drop=0), coat(egg(42, 79.4, 7, 1.7), "red", 1, pins=0),
        tube("M62 42C76 58 88 64 84 74C80 82 64 74 54 79", 7.4, "green"), iron(disc(53, 79, 4), 2),
        coat(petals(48, 39, 32.4, 2.6, 8, 0), "green", 34, hollow=1, steep=.62, rim=[(3.2, "navy")], press=[(rays(48, 39, 9, 34, 8, 22.5), 1.8, 1.)], chips=[(20, 54, 2.8), (74, 16, 2)], pins=2, fade=(24, 14, 74, 66, "#4FA37A")), tube(petals(48, 39, 32.8, 2.6, 8, 0), 3.6), dict(ball(51, 42, 7.6, "#0B1A15", "flat"), drop=0)],
    weather=[
        rod("M54 14V6", 2.6), iron(disc(54, 7, 3.8), 2),
        coat("M54 9C74 9 84 20 84 36V88C84 99 76 105 54 105S24 99 24 88V36C24 20 34 9 54 9Z", "white", 6, up=1.5, rim=[(3.2, "navy")], chips=[(30, 98, 3.6), (81, 28, 2.2)], pins=3, paint=[
            (rays(45, 33, 12.4, 17, 10), "yellow", 3), (disc(45, 33, 9.6), "yellow"), ("M46 50C39 50 39 41 46 41C47 33 58 32 61 38C68 34 75 40 72 45C76 47 75 50 71 50Z", "sky"),
            ("M34 60H44M34 68H41M34 76H44M34 84H41M74 60H64M74 68H67M74 76H64M74 84H67", "navy", 2.4)]),
        steel(box(47.6, 53, 60.4, 90, 6.4), 2, "#C9D2D8"), steel(disc(54, 91, 9.6), 3, "#C9D2D8"), flat(box(50.4, 56, 57.6, 88, 3.4), "#F2F0EA", 1, drop=0), coat("M51 64H57V86H51Z", "red", 3, drop=0, pins=0), dict(ball(54, 91, 7, "red", pins=0), drop=0)],
    settings=[
        pot("M42 4H66V104H42Z", "blue", pane=(.62, .80), win=.7), pot("M35 82H73C75 82 75 91 73 91H35C33 91 33 82 35 82Z", "blue", win=.6), pot("M35 93H73C75 93 75 102 73 102H35C33 102 33 93 35 93Z", "blue", win=.6, chips=[(40, 100, 2.6)]), iron(disc(40, 86.6, 2.4), 1), iron(disc(68, 86.6, 2.4), 1), iron(disc(68, 97.6, 2.4), 1),
        *put([tube("".join("M" + xy(*pol(0, 0, 8, a)) + "C" + xy(*pol(0, 0, 18, a + 9), *pol(0, 0, 24, a + 5), *pol(0, 0, 34, a)) for a in range(0, 360, 72)), 7.4, "red", drop=.7),
              coat(petals(0, 0, 39.2, 2.8, 10, 0) + disc(0, 0, 28.4), "red", 6.4, drop=.8, chips=[(-34, 21, 3.8), (24, -32, 2.6)], pins=0), ball(0, 0, 12, "red", pins=0), iron("M" + "L".join(xy(*pol(0, 0, 7.4, a)) for a in range(15, 375, 60)) + "Z", 2, "#5A5C66"), steel(disc(0, 0, 3.6), 2)], 8, move=(54, 47))],
    coffee=[
        tube("M62 32C92 24 92 74 66 78", 6.4, "navy", chips=[(84, 44, 2.6)]), coat("M22 52C14 50 14 40 4 34L11 28C22 34 24 42 32 44L34 66Z", "navy", 5, speck="white", pins=0, chips=[(8, 32, 1.8)]),
        pot("M30 28H62L74 96" + foot(18, 74, 96) + "Z", "navy", speck="white", chips=[(25, 96, 3.6)], pane=(.16, .60)), pot("M28 28C28 19 36 16 46 16S64 19 64 28" + foot(28, 64, 28) + "Z", "navy", speck="white", win=.7), tube("M28.4 28.6C36 32.4 56 32.4 63.6 28.6", 3, "iron"), ball(46, 12.4, 5.6, "iron", pins=0),
        tube("M94 74C107 72 106 92 93 91", 4.6), pot("M62 68H96L94.6 99" + foot(63.4, 94.6, 99) + "Z", "white", dip=[(4, "navy", "foot")], chips=[(68, 100, 2.4)]), *mouth(79, 68, 17, 4.8, w=3.2)[:1], flat(egg(79, 69.2, 14.6, 3.2), "#6B3A1E", .3, drop=0, fade=(66, 66, 92, 72, "#3A1D10")), mouth(79, 68, 17, 4.8, w=3.2)[1]],
    security=[
        rod("M31 52V32C31 1 77 1 77 32V52", 12, "#1B1C21"), iron(box(22, 44, 40, 54, 3), 2, "iron"), iron(box(68, 44, 86, 54, 3), 2, "iron"),
        coat("M22 48H86C93 48 97 52 97 58C97 82 82 98 54 105C26 98 11 82 11 58C11 52 15 48 22 48Z", "green", 7, up=2.4, rim=[(3.2, "navy")], chips=[(17, 54, 3.6), (72, 95, 3.)], sheen=(18, 57, 13, 17)),
        *[iron(disc(x, y, 2.8), 2) for x, y in ((38, 54.4), (86, 60), (54, 97))], coat(disc(54, 73, 15), "white", 3, rim=[(2, "navy")], pins=0), flat("M54 63.6A5 5 0 0 1 57 72.6L59.4 83H48.6L51 72.6A5 5 0 0 1 54 63.6Z", "#0A0A0C", .4, drop=0),
        *put([steel("M0 -4.4C4 -4.4 5 -1 5 3C5 10 8.6 13 8.6 19C8.6 25 5 28 0 28S-8.6 25 -8.6 19C-8.6 13 -5 10 -5 3C-5 -1 -4 -4.4 0 -4.4Z", 3, "#9BA2A9", drop=.8), iron(disc(0, 0, 2.6), 2)], -62, move=(54, 57))],
)


@lru_cache(4)
def big(job):
    s = Shelf()
    for p in THINGS[job]: s.lay(p)
    return s.picture()


@lru_cache(4)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Enamel", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
