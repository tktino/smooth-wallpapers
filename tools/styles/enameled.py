"""Enamel: things of sheet iron under a coat of glass, as in a kitchen or a garden. The gloss is thick and not quite even, with a soft window in it; rims are rolled and dipped in dark blue;
where a thing was knocked, at corners, feet and handles, the coat is off and the iron shows, with a little rust.
  python3 -W ignore tools/styles/try.py enameled <picture.png>"""
from functools import lru_cache
from PIL import Image, ImageDraw
from pen import *
from felt import put, disc, egg, box, ONE
from mosaic import edt, soft, step, slope

K = 8                                                        # points for one unit
C_ = dict(white="#F4F2EA", cream="#F3E6C0", navy="#1C2F63", blue="#2A62AE", sky="#7FB4D3", red="#C62B26", orange="#E0672A", yellow="#EDB532", green="#2F7F5B", mint="#7FCFA8", iron="#24252A", rust="#93481D", steel="#AEB6BD",
          paper="#FBF6E8", ink="#2B3352", glass="#22344E", wood="#A86B36", water="#CFE2E6", rubber="#2C2D33", gold="#D9A441", brown="#4A2B1C")
lin = lambda c: np.array([int(C_.get(c, c).lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2
unit = lambda v: np.asarray(v, np.float32) / np.linalg.norm(v)
SUN, HALF = unit([-.50, -.62, .60]), unit([-.50, -.62, 1.60])
blur = lambda a, r: soft(a, max(1, round(r * K / 1.6)))


# ---- What a part can be. Always first the path, then the color.
#   r: how wide the edge bends down; up: how much the middle rises; w: line instead of field; rim=[(width, color, path that limits it or None)]; paint=[(path, color, width or 0)] lies under the gloss;
#   dip=[(width, color, "top" or "foot")] on vessels; sheen=(x, y, width, height, strength): a window over a flat face; pane: a window on a vessel (from, to) or a ball (strength); without them a long soft streak;
#   press=[(path, width, how high)]; chips=[(x, y, r)]; speck=color; win: strength of the window; drop: shadow on what lies below; clip: only inside this path
coat = lambda d, c="white", r=5., **k: dict(form="puff", what="enamel", d=d, c=c, r=r, **k)
pot = lambda d, c="white", what="enamel", **k: dict(form="pot", what=what, d=d, c=c, **k)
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
            ok = ~np.isnan(wide[:, 0]); L_, R_ = (np.interp(h_, h_[ok], wide[ok, j]) for j in (0, 1)); half = np.maximum((R_ - L_) / 2, .3); mid = (R_ + L_) / 2; pad = np.pad(half, 8, "edge"); half_ = np.convolve(pad, np.ones(9) / 9, "same")[8:-8]; inc = np.arctan(np.gradient(half_, h_)) * .95; w_ = np.hanning(43); inc = np.convolve(np.pad(inc, 21, "edge"), w_ / w_.sum(), "valid")      # round, without the corners of the drawn line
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
        L = .44 * sky[..., None] * cool + 1.02 * dif[..., None] * warm + .10 * back[..., None] * np.array([1.1, .95, .85], np.float32) + .05 + (.30 * np.clip(n[..., 1], 0, 1)[..., None] * np.array([1.05, 1., .92], np.float32) if side is not None else 0)
        if side is not None: L = L + (.15 * (1 - dif) ** 2)[..., None] * np.array([.75, 1.05, 1.55], np.float32)      # the room shines back, bluish, on the side away from the light
        out = c * L
        fr = .04 + .96 * (1 - nz) ** 5; q = 2 * nz[..., None] * n; win = np.zeros_like(m); wx, wy = q[..., 0] + .56, q[..., 1] + .66
        if what in ("enamel", "glass", "steel"):
            edge = lambda v, t, w=.8: step(0, w, v) * step(t, t - w, v)
            if side is not None:                               # a vessel: a window bent into a tall strip, or one long soft streak
                a0, a1 = p.get("pane") or p.get("streak", (.08, .86)); ty = (tall - a0) / (a1 - a0); bow = side + .05 * np.sin(ty * 3) + .018 * s.cut(70, 73, b)
                if p.get("pane"): win = step(-.74, -.66, bow) * step(-.36, -.44, bow) * step(0, .10, ty) * step(1, .82, ty) * (1 - .6 * np.exp(-((bow + .55) / .022) ** 2)) * (1 - .6 * np.exp(-((ty - .5) / .04) ** 2)) * (.80 - .35 * ty)
                else: win = .62 * np.exp(-((bow + .62) / .055) ** 2) * step(0, .25, ty) * step(1, .45, ty)
                win = win + .24 * step(.74, .80, side) * step(.92, .86, side) * step(-.1, .1, ty) * step(1.35, 1.0, ty)
            elif p["form"] == "tube" and p["w"] < 9: win = np.clip(n @ HALF, 0, 1) ** 60 * .95
            elif p["form"] == "ball" or what == "glass":
                if p.get("pane"): bx, by = n[..., 0] + .43 - .30 * n[..., 1] ** 2, n[..., 1] + .47 - .30 * n[..., 0] ** 2; win = step(.21, .14, np.abs(bx)) * step(.21, .14, np.abs(by)) * (1 - .6 * np.exp(-(bx / .024) ** 2)) * (1 - .6 * np.exp(-(by / .024) ** 2)) * p["pane"]
                else: e = np.hypot(n[..., 0], n[..., 1]); t = np.arctan2(n[..., 1], n[..., 0]) + 2.25; win = .62 * np.exp(-((e - .70) / .055) ** 2) * np.exp(-(t / .52) ** 2) + .5 * np.clip(n @ HALF, 0, 1) ** 90 * (p["form"] != "ball")
                win = win + .28 * np.clip(n @ unit([.62, .55, .55]), 0, 1) ** 26
            else:
                win = .8 * np.clip(n @ HALF, 0, 1) ** 70 * step(.98, .90, nz) + .22 * np.clip(n @ unit([.62, .55, .55]), 0, 1) ** 26; rim_ = max([q_[0] for q_ in p.get("rim", ()) if q_[0] < 8] + [0])
                if p.get("sheen"):                             # the window over a face: it follows the swelling of the metal and fades toward its foot
                    x, y, a, e = p["sheen"][:4]; v = (Y - y) / e - .5; w_ = (X - x) / a - .5; by = Y - y + .16 * (X - x) + 1.5 * w_ * w_ * 2 + .5 * s.cut(50, 72, b); bx = X - x + .10 * (Y - y) + a * .34 * v * v + .5 * s.cut(50, 71, b)
                    pane = edge(bx, a, 1.1) * edge(by, e, 1.3) * (1 - .6 * np.exp(-((bx - a / 2) / .5) ** 2)) * (1 - .6 * np.exp(-((by - e / 2) / .5) ** 2)); win = win + pane * np.clip(.60 - .42 * by / e, 0, 1) * (p["sheen"][4] if len(p["sheen"]) > 4 else 1)
                elif d.max() > rim_ + 3.4:                     # one long streak that runs along the edge, on the side of the light
                    sd = slope(blur(d, 1.6)) * K; sd = sd / np.maximum(np.linalg.norm(sd, axis=-1, keepdims=True), .2); far = sd @ np.array([.62, .78], np.float32)
                    at_ = rim_ + 2.2 + .25 * s.cut(60, 74, b); win = win + .60 * p.get("streak", 1) * np.exp(-((d - at_) / .62) ** 2) * step(.45, .92, far) * np.clip(.62 + .5 * s.cut(70, 75, b), 0, 1)
            win = blur(win.astype(np.float32), .22) * p.get("win", 1.)
        if what == "enamel" and min(hi - lo) > 24 and side is None and p["form"] == "puff":      # a large field: light falls off from top left, the gloss waves, the table shines back from below
            fx, fy = (X - lo[0]) / (hi[0] - lo[0]), (Y - lo[1]) / (hi[1] - lo[1]); out = out * (1.10 - .30 * (.42 * fx + .58 * fy) + .028 * s.cut(70, 76, b))[..., None]; t = step(.70, .98, fy + .022 * s.cut(60, 77, b)); out = out * (1 - .13 * t)[..., None] + t[..., None] * .022 * np.array([1.15, .8, .5], np.float32)
            band = np.exp(-((fy - .70 - .05 * np.sin(fx * 4 + s.i) - .02 * s.cut(60, 78, b)) / .035) ** 2); win = win + .10 * band * step(0, .2, fx) * step(1, .7, fx)
        if what == "enamel": thin = np.exp(-((d - 1.) / .5) ** 2) * np.clip(.18 + .12 * s.cut(24, 79, b), 0, .4) * (d.max() > 4); out = out * (1 - thin[..., None]) + lin("iron") * 1.6 * thin[..., None]      # the glass is thin where the sheet bends
        if what == "enamel": deep = np.exp(-d / .7)[..., None]; out = out * (1 - .30 * deep); out = out * (1 - .5 * fr[..., None]) * (1 - .35 * np.clip(win, 0, 1))[..., None] + (fr * (.10 + .75 * step(.1, -.7, n[..., 1])) + .72 * win)[..., None] * np.array([1, 1.01, 1.03], np.float32)
        elif what == "glass": out = c * (.22 + .5 * back[..., None] ** 2 + .35 * dif[..., None]) + (fr * .5 + .85 * win)[..., None]
        elif what == "steel": env = .44 + .60 * step(-.25, -.45, q[..., 1]) + .25 * step(.15, .5, q[..., 1]) - .14 * np.exp(-((q[..., 1] + .05) / .16) ** 2); out = c * (env + .30 * dif)[..., None] + (.55 * np.clip(n @ HALF, 0, 1) ** 40)[..., None]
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


def mouth(x, y, a, b, rim="navy", inside="white", w=3.4, shade="#7F9ACB", **k):
    """An opening seen a little from above: the far wall inside, then the rolled rim."""
    return [flat(egg(x, y, a, b), inside, r=.4, fade=(x - a, y - b, x + a * .6, y + b, shade), drop=0), tube(egg(x, y, a, b), w, rim, **k)]


foot = lambda x, X, y, k=.09: f"C{X - (X - x) * .12:.1f} {y + (X - x) * k:.1f} {x + (X - x) * .12:.1f} {y + (X - x) * k:.1f} {x} {y}"      # the round edge of a vessel on the table, from right to left
ln = lambda d, w, c="ink", **k: dict(form="tube", what="flat", d=d, w=w, c=c, drop=0, **k)      # a painted or written line
can = lambda x, y, a, Y, b, k=.09: f"M{x - a} {y}H{x + a}L{x + b} {Y}" + foot(x - b, x + b, Y, k) + "Z"      # a vessel: middle, top and its half width, foot and its half width
pol = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
xy = lambda *p: " ".join("%.2f" % v for v in p)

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
        coat("M36 26H72C78 26 81 29 82 35L88 88C89 95 85 99 78 99H30C23 99 19 95 20 88L26 35C27 29 30 26 36 26Z", "white", 7, up=2, rim=[(3.2, "navy")], chips=[(23, 92, 3.6), (84, 95, 2.2)]),
        steel("M36 30V20H43V30ZM65 30V20H72V30Z", 2), coat(disc(54, 65, 22), "navy", 4, up=1.5), coat(disc(54, 65, 18.6), "white", 2, drop=.3, pins=0),
        *[iron(disc(*pol(54, 65, 13.2, a), 2.9), 1, drop=0) for a in range(-150, 151, 30)], ball(54, 65, 6.6, "red"),
        coat("M8 23C8 9 26 6 54 6S100 9 100 23C100 30 97 34 91 34H82C77 34 75 31 74 27C73 23 70 21 64 21H44C38 21 35 23 34 27C33 31 31 34 26 34H17C11 34 8 30 8 23Z", "navy", 9, up=2, chips=[(97, 27, 2.4)], sheen=(16, 11, 16, 9, .9))],
    messages=[
        rod("M24 34C10 0 90 0 76 34", 2.8), dict(tube("M41 9.6C46 8 54 8 59 9.6", 6, "wood", "flat")),
        pot("M34 25H66C67 32 68 36 73 42C80 49 83 55 83 64V96" + foot(17, 83, 96) + "V64C17 55 20 49 27 42C32 36 33 32 34 25Z", "sky", dip=[(6, "navy", "foot")], chips=[(23, 97, 3.4)], pane=(.27, .52)),
        pot("M31 20C31 16 38 15 50 15S69 16 69 20V26" + foot(31, 69, 26) + "Z", "white", dip=[(4.4, "navy", "foot")]), ball(50, 13, 4.6, "navy"), iron(disc(24, 40, 4), 2), iron(disc(76, 40, 4), 2),
        rod("M36 34C46 38 56 38 63 35C70 38 72 44 74 50", 1.4, "#D8C08E"),
        *put([flat("M-27 -17H20L27 -10V19H-27Z", "paper", 1., drop=.7, press=[("M-27 1H27", .5, .15)]), iron(disc(0, -11.6, 2.1), 1, drop=0), flat("M20 -17V-10H27Z", "#D9CFB6", .4), dict(tube("M-20 -3C-16 -6 -14 0 -10 -3S-4 0 0 -3S8 0 19 -4M-20 5C-15 2 -12 8 -7 5S2 8 8 5M-20 13C-16 10 -13 16 -8 13S-1 14 1 12", 2.4, "blue", "flat"), drop=0), coat("M14 16.6C6 11 9 5 14 8.6C19 5 22 11 14 16.6Z", "red", 1.6, drop=.2, pins=0)], 9, move=(71, 68))],
    camera=[
        steel(box(20, 19, 36, 32, 3), 2), iron(box(78, 20, 94, 32, 3), 2), coat("M37 32L42 16C43 13 45 12 48 12H64C67 12 69 13 70 16L75 32Z", "white", 4, rim=[(2., "navy")], pins=0),
        coat("M14 27H94C100 27 104 31 104 37V86C104 92 100 96 94 96H14C8 96 4 92 4 86V37C4 31 8 27 14 27Z", "red", 7, up=1.5, chips=[(8, 91, 4.2), (100, 31, 2.4)], paint=[("M4 40H104V83H4Z", "white")], pins=2),
        dict(tube("M4.8 40H103.2M4.8 83H103.2", 2.4), drop=0), iron(disc(54, 61, 28), 3), coat(disc(54, 61, 25.6) + disc(54, 61, 18), "navy", 3.6), steel(disc(54, 61, 18.4) + disc(54, 61, 15), 1.6), ball(54, 61, 15.4, "#1D3B66", "glass", pane=.95, fade=(46, 50, 64, 76, "#4C6FA8")), glass(box(48, 17, 64, 25, 2), "#31537D", 2, win=.4), ball(90, 50, 4.4, "yellow", pins=0)],
    browser=[
        pot("M38 95C40 90 48 88 48 80H60C60 88 68 90 70 95L79 98V101" + foot(29, 79, 101) + "V98Z", "#EAE7DD", dip=[(5, "navy", "foot")], chips=[(33, 102, 2.2)], win=.7),
        rod("M38.6 6.4A41 41 0 1 0 85.8 71.6", 5.4, "iron"), iron(disc(39, 6.6, 4.4), 3, "iron"), iron(disc(85, 72.6, 4.4), 3, "iron"),
        ball(60, 41, 36.4, "blue", pane=.5, paint=[(d, "#F8E7B4") for d in lands(60, 41, 36.4)], chips=[(82, 66, 2.6)], pins=2)],
    mail=[
        *put([flat(box(-31, -20, 31, 24, 1), "paper", .8), dict(tube("M-30 -19L0 5L30 -19", 1.7, "#B9AB8A", "flat"), drop=0), coat(box(17, -15, 27, -4, .6), "red", 1, pins=0, drop=.2)], -7, move=(55, 27)),
        coat("M20 41C20 36 34 33 54 33S88 36 88 41L94 50V96C94 101 91 104 86 104H22C17 104 14 101 14 96V50Z", "yellow", 6, up=2, rim=[(3., "navy")], chips=[(18, 99, 3.6)]),
        flat(box(22, 47, 86, 57, 3), "#15161A", 1, drop=0), coat("M17 36C17 31 33 28 54 28S91 31 91 36L99 50C99 53 97 54 94 54H14C11 54 9 53 9 50Z", "navy", 6, up=2, chips=[(94, 51, 2.4)]),
        coat(box(27, 63, 81, 79, 3), "white", 2, rim=[(1.7, "navy")], pins=0, drop=.4), dict(tube("M35 71H63", 3.4, "ink", "flat"), drop=0), iron(disc(54, 91, 5.6), 2), flat("M54 88A2 2 0 0 1 55 91.6L55.8 94.6H52.2L53 91.6A2 2 0 0 1 54 88Z", "#08080A", .3, drop=0)],
    photos=put([
        coat(box(-47, -37, 47, 41, 9), "white", 4), coat(box(-38, -28, 38, 32, 5), "#DDE4E6", 6, hollow=1, drop=0), flat(box(-35, -25, 35, 29, 4), "#A9CFDA", .6, drop=0, fade=(-35, -25, 35, 29, "#D3E8EC")),
        *put([flat(box(-27, -20, 27, 20, .6), "paper", .6), flat(box(-23, -16, 23, 16, .3), "#A9D0E2", .2, drop=0, paint=[("M-23 16V3L-10 -8L2 4L9 -2L23 9V16Z", "green"), ("M-23 16V10C-8 4 6 14 23 8V16Z", "#7FA650"), (disc(11, -8, 4.6), "yellow")])], -11, move=(-1, 2)),
        dict(tube("M-33 -14C-30 -18 -28 -20 -25 -22M-33 -6C-32 -9 -31 -10 -30 -12M18 26.4C24 26 28 24 32 20", 1.2, "white", "flat"), drop=0),
        tube(box(-47, -37, 47, 41, 9), 6.4, chips=[(-44, 38, 3.8), (47, -20, 2.6)]),
        *put([steel("M-3.4 -30C-3.4 -35 3.4 -35 3.4 -30L2.6 28L.4 34H-.4L-2.6 28Z", 2, "#EEF1F4", drop=.8), steel("M3 -30C3 -34 8 -33 8 -29L3.6 30L1.6 34Z", 1.6, "#D3DAE0")], 42, move=(32, -15))], -6, move=(52, 58), size=.94),
    calendar=[
        rod("M54 7L30 26M54 7L78 26", 2.4), iron(disc(54, 7, 4.2), 3),
        coat(box(12, 22, 96, 104, 9), "white", 6, up=2, rim=[(3, "navy")], paint=[("M12 14H96V46H12Z", "navy")], chips=[(15, 99, 4.)], pins=4),
        dict(tube("M14 47H94", 2.2, "white"), drop=0), *[iron(disc(x, 35, 4.4), 2, "steel") for x in (34, 74)], coat(egg(54, 65.4, 10.4, 8.2), "red", 4, w=8, pins=0, drop=.3), coat(egg(54, 84, 13, 10.4), "red", 4, w=8, pins=0, drop=0)],
    music=[
        coat("M10 82H82L88 100C89 103 87 105 84 105H8C5 105 3 103 4 100Z", "white", 4, up=1, rim=[(2.4, "navy")], chips=[(7, 101, 3.2)]), rod("M84 94H98V84", 3), dict(tube("M98 85V78", 5.6, "wood", "flat")),
        iron(egg(42, 80, 34, 7), 1.6), dict(tube(egg(42, 79.6, 24, 4.6) + egg(42, 79.6, 15, 2.8), .7, "#5A5C66", "flat"), drop=0), coat(egg(42, 79.4, 7, 1.7), "red", 1, pins=0),
        tube("M62 42C76 58 88 64 84 74C80 82 64 74 54 79", 7.4, "green"), iron(disc(53, 79, 4), 2),
        coat(petals(48, 39, 32.4, 2.6, 8, 0), "green", 34, hollow=1, steep=.62, rim=[(3.2, "navy")], press=[(rays(48, 39, 9, 34, 8, 22.5), 1.8, 1.)], chips=[(20, 54, 2.8), (74, 16, 2)], pins=2, fade=(24, 14, 74, 66, "#4FA37A")), tube(petals(48, 39, 32.8, 2.6, 8, 0), 3.6), dict(ball(51, 42, 7.6, "#0B1A15", "flat"), drop=0)],
    weather=[
        rod("M54 14V6", 2.6), iron(disc(54, 7, 3.8), 2),
        coat("M54 9C76 9 88 20 88 36V88C88 99 78 105 54 105S20 99 20 88V36C20 20 32 9 54 9Z", "white", 6, up=2, rim=[(3.2, "navy")], chips=[(26, 98, 3.6)], pins=3, paint=[
            (rays(42, 33, 11.6, 15.6, 10), "yellow", 3), (disc(42, 33, 9.2), "yellow"), ("M36 56C28 56 28 45 36 45C38 36 48 36 50 43C56 41 59 56 51 56Z", "sky"), ("M33 71H45M33 84H45", "navy", 4)]),
        steel(box(60, 20, 77, 86, 8.4), 2.4, "#C9D2D8"), steel(disc(68.5, 86, 14), 3, "#C9D2D8"), flat(box(64, 24, 73, 82, 4.4), "#F2F0EA", 1, drop=0), coat(box(65, 44, 72, 84, 3), "red", 3.4, drop=0, pins=0), dict(ball(68.5, 86, 10.6, "red", pins=0), drop=0)],
    settings=[
        pot("M42 4H66V104H42Z", "blue", win=.7), pot("M35 82H73C75 82 75 91 73 91H35C33 91 33 82 35 82Z", "blue", win=.6), pot("M35 93H73C75 93 75 102 73 102H35C33 102 33 93 35 93Z", "blue", win=.6, chips=[(40, 100, 2.6)]), iron(disc(40, 86.6, 2.4), 1), iron(disc(68, 86.6, 2.4), 1), iron(disc(68, 97.6, 2.4), 1),
        *put([tube("".join("M" + xy(*pol(0, 0, 8, a)) + "C" + xy(*pol(0, 0, 18, a + 9), *pol(0, 0, 24, a + 5), *pol(0, 0, 34, a)) for a in range(0, 360, 72)), 7.4, "red", drop=.7),
              coat(petals(0, 0, 39.2, 2.8, 10, 0) + disc(0, 0, 28.4), "red", 6.4, drop=.8, chips=[(-34, 21, 3.8), (24, -32, 2.6)], pins=0), ball(0, 0, 12, "red", pins=0), iron("M" + "L".join(xy(*pol(0, 0, 7.4, a)) for a in range(15, 375, 60)) + "Z", 2, "#5A5C66"), steel(disc(0, 0, 3.6), 2)], 8, move=(54, 47))],
    coffee=[
        tube("M62 32C92 24 92 74 66 78", 6.4, "navy", chips=[(84, 44, 2.6)]), coat("M22 52C14 50 14 40 4 34L11 28C22 34 24 42 32 44L34 66Z", "navy", 5, speck="white", pins=0, chips=[(8, 32, 1.8)]),
        pot("M30 28H62L74 96" + foot(18, 74, 96) + "Z", "navy", speck="white", chips=[(25, 96, 3.6)], pane=(.16, .60)), pot("M28 28C28 19 36 16 46 16S64 19 64 28" + foot(28, 64, 28) + "Z", "navy", speck="white", win=.7), tube("M28.4 28.6C36 32.4 56 32.4 63.6 28.6", 3, "iron"), ball(46, 12.4, 5.6, "iron", pins=0),
        tube("M94 74C107 72 106 92 93 91", 4.6), pot("M62 68H96L94.6 99" + foot(63.4, 94.6, 99) + "Z", "white", dip=[(4, "navy", "foot")], chips=[(68, 100, 2.4)]), *mouth(79, 68, 17, 4.8, w=3.2)[:1], flat(egg(79, 69.2, 14.6, 3.2), "#6B3A1E", .3, drop=0, fade=(66, 66, 92, 72, "#3A1D10")), mouth(79, 68, 17, 4.8, w=3.2)[1]],
    security=[
        rod("M31 52V32C31 1 77 1 77 32V52", 12, "#1B1C21"), iron(box(22, 44, 40, 54, 3), 2, "iron"), iron(box(68, 44, 86, 54, 3), 2, "iron"),
        coat("M22 48H86C93 48 97 52 97 58C97 82 82 98 54 105C26 98 11 82 11 58C11 52 15 48 22 48Z", "green", 7, up=2.4, rim=[(3.2, "navy")], chips=[(17, 54, 3.6), (72, 95, 3.)], sheen=(18, 57, 17, 12, .7)),
        *[iron(disc(x, y, 2.8), 2) for x, y in ((38, 54.4), (86, 60), (54, 97))], coat(disc(54, 73, 15), "white", 3, rim=[(2, "navy")], pins=0), flat("M54 63.6A5 5 0 0 1 57 72.6L59.4 83H48.6L51 72.6A5 5 0 0 1 54 63.6Z", "#0A0A0C", .4, drop=0),
        *put([steel("M0 -4.4C4 -4.4 5 -1 5 3C5 10 8.6 13 8.6 19C8.6 25 5 28 0 28S-8.6 25 -8.6 19C-8.6 13 -5 10 -5 3C-5 -1 -4 -4.4 0 -4.4Z", 3, "#9BA2A9", drop=.8), iron(disc(0, 0, 2.6), 2)], -62, move=(54, 57))],
    maps=[
        rod("M54 14V98", 7), ball(54, 9, 6, "red", pins=0), pot("M44 90H64C66 96 78 96 80 100V103" + foot(28, 80, 103) + "V100C30 96 42 96 44 90Z", "navy", chips=[(33, 103, 2)]),
        coat("M18 20H82L99 34L82 48H18C15 48 13 46 13 43V25C13 22 15 20 18 20Z", "blue", 5, up=1.4, rim=[(2.6, "white")], paint=[("M27 34H70", "white", 5.4)], sheen=(24, 24, 15, 8, .8), chips=[(16, 45, 2.6)]),
        coat("M90 54H34L17 67L34 80H90C93 80 95 78 95 75V59C95 56 93 54 90 54Z", "white", 5, up=1.4, rim=[(2.6, "navy")], paint=[("M42 67H82", "red", 5.4)]), *[iron(disc(54, y, 2.4), 1.4, "steel", drop=.3) for y in (25, 43.4, 58.4, 75.6)]],
    clock=[
        rod("M44 13C44 1 64 1 64 13", 4), coat(disc(54, 58, 46), "navy", 8, up=1, chips=[(21, 89, 3.)]), coat(disc(54, 58, 38), "white", 3, up=1.5, drop=.4, pins=4, paint=[*[("M" + xy(*pol(54, 58, 34, a)) + "L" + xy(*pol(54, 58, 27 if a % 90 == 0 else 30, a)), "ink", 4.4 if a % 90 == 0 else 2.6) for a in range(0, 360, 30)]]),
        iron("M51 62L52.6 32H55.4L57 62Z", 1.4, drop=.5), iron("M50.6 60L73 72.6L75 69L55 54Z", 1.4, drop=.5), ball(54, 58, 5, "red", pins=0)],
    video=[
        iron(box(24, 86, 34, 101, 2)), iron(box(72, 86, 82, 101, 2)), rod("M36 50L34 26M74 50L78 34", 5),
        coat(disc(34, 27, 22.6) + "".join(disc(*pol(34, 27, 12.4, a), 5) for a in range(0, 360, 72)), "navy", 3.4, up=1), ball(34, 27, 4.4, "steel", "steel"), coat(disc(80, 33, 17.6) + "".join(disc(*pol(80, 33, 9.8, a), 4) for a in range(36, 396, 72)), "navy", 3, up=1), ball(80, 33, 3.4, "steel", "steel"),
        steel(box(8, 60, 28, 82, 3), 4), coat(box(3, 56, 13, 86, 3), "red", 3, pins=0), coat(box(22, 48, 96, 91, 9), "mint", 7, up=2, rim=[(3, "navy")], chips=[(90, 87, 3.2)], sheen=(31, 54, 14, 11, .8), paint=[("M64 60H84M64 69H84M64 78H84", "navy", 3.6)]), ball(46, 74, 6.4, "red", pins=0)],
    files=[
        coat("M24 26C24 12 40 14 54 5C68 14 84 12 84 26V98H24Z", "white", 5, up=1, rim=[(2.8, "navy")]), iron(disc(54, 16, 3.6), 2),
        *[q for k, (y, c, e) in enumerate(((44, "sky", "yellow"), (67, "sky", "paper"), (90, "sky", "mint"))) for q in (
            *put([flat(box(-32, -24, 30, 10, 1), "paper", .8), ln("M-24 -17H4", 2.6, "steel")], (-4, 3, -3)[k], move=(56, y)), *put([flat(box(-26, -20, 32, 10, 1), ("#F2C95A", "#E88F7C", "#9CCBB4")[k], .8)], (3, -3, 4)[k], move=(52, y)),
            coat(f"M10 {y-9}H98L93 {y+13}H15Z", c, 4, up=1.4, rim=[(2.4, "navy")], chips=[(15, y + 10, 2.8)] if k == 2 else [], pins=1, streak=.9), flat(box(42, y - 3, 66, y + 6, 1.4), "paper", .6, drop=.3))]],
    store=[
        *[ball(x, y, r_, c, pins=0) for x, y, r_, c in ((32, 21, 11, "red"), (76, 21, 11, "green"), (54, 15, 12, "orange"))], rod("M32 11L35 6M54 4V2M76 11L79 6", 1.8, "brown"),
        rod("M54 44V58", 9), pot("M5 27H103C99 41 82 47 54 47S9 41 5 27Z", "yellow", dip=[(3.8, "white", "top")], bow=.03, chips=[(96, 37, 2.4)]),
        coat("M34 54H74L93 96C94 101 92 103 88 103H20C16 103 14 101 15 96Z", "red", 7, up=2, rim=[(3, "navy")], chips=[(19, 99, 3.4)]), coat(disc(54, 76, 21), "white", 3, rim=[(2.4, "navy")], pins=0, paint=[("M" + xy(*pol(54, 78, 17, a)) + "L" + xy(*pol(54, 78, 12, a)), "ink", 2.6) for a in (-100, -60, -20, 20, 60, 100)]), iron("M51 80L64 62L57 82Z", 1, "red", drop=.4), iron(disc(54, 79, 3.6), 2)],
    notes=[
        rod("M54 6L36 20M54 6L72 20", 2.4), iron(disc(54, 7, 4), 2), rod("M84 26C98 34 98 48 95 60", 1.6, "#D8C08E"),
        coat("M20 18H76C82 18 85 21 85 27V94C85 100 82 103 76 103H20C14 103 11 100 11 94V27C11 21 14 18 20 18Z", "red", 5, rim=[(1.6, "navy")], chips=[(15, 99, 3.6)]), flat(box(20, 27, 76, 94, 3), "#2F3B3A", 1.4, drop=0, fade=(20, 27, 76, 94, "#1E2726")),
        ln("M29 40L33 44L40 35M48 40H67M29 58L33 62L40 53M48 58H67", 3.6, "#F3F1E8"), ln("M30 73H38V81H30ZM48 77H62", 3.2, "#F3F1E8"), *put([flat("M-4.6 -13H4.6V13H-4.6Z", "#FBF7EA", 4)], -8, move=(96, 72))],
    calculator=[
        rod("M88 62H101V44", 4), dict(tube("M101 44V34", 8, "wood", "flat")),
        coat("M26 6H76C79 6 81 8 81 11V34H21V11C21 8 23 6 26 6Z", "green", 5, up=1, rim=[(2, "navy")]), flat(box(28, 13, 74, 28, 2), "#15181C", 1, drop=0), *[ln(egg(x, 20.5, 3.2, 4.6), 2.2, "#F6E7B8") for x in (37, 51, 65)],
        coat("M22 32H80L91 82H11Z", "green", 7, up=2, chips=[(86, 77, 2.8)]), *[coat(disc(51 + (i - 1.5) * (13 + j * 1.8), 44 + j * 14, 5.2), "red" if i == 3 else "white", 3.4, up=1, pins=0) for j in range(3) for i in range(4)],
        coat(box(5, 80, 97, 103, 4), "green", 5, up=1, rim=[(2.4, "navy")], chips=[(9, 99, 3)]), ball(51, 91.6, 5, "steel", "steel")],
    games=put([
        coat(box(-43, -43, 43, 43, 7), "white", 5, up=1, rim=[(3.6, "navy")], chips=[(-39, 39, 3.6)], paint=[(box(-31, -31, 31, 31, .5), "ink", 2.8), (box(-19, -19, 19, 19, .5), "ink", 2.8), ("M0 -31V-19M0 31V19M-31 0H-19M31 0H19", "ink", 2.8)]),
        *[q for x, y, c in ((-31, -31, "red"), (0, -31, "red"), (31, -31, "red"), (19, 0, "blue"), (0, 31, "blue"), (-19, 19, "blue"), (31, 31, "red"), (-31, 0, "blue")) for q in (coat(disc(x, y, 9), c, 5, up=1, pins=0, drop=.8), ln(disc(x, y, 4.4), 1, "white"))]], 12, move=(54, 54), size=.96),
    health=[
        rod("M34 34V22C34 12 40 10 46 10H62C68 10 74 12 74 22V34", 6.4), coat("M16 30H92C99 30 103 34 103 41V89C103 96 99 100 92 100H16C9 100 5 96 5 89V41C5 34 9 30 16 30Z", "white", 8, up=2.4, rim=[(3.2, "navy")], chips=[(10, 95, 4)], sheen=(14, 40, 13, 13, .8), pins=4),
        dict(tube("M6 47H33M75 47H102", 2.2), drop=0), steel(box(23, 41, 31, 54, 2), 2), steel(box(77, 41, 85, 54, 2), 2), coat("M54 91C31 75 30 62 36 55C42 49 50 52 54 59C58 52 66 49 72 55C78 62 77 75 54 91Z", "red", 8, up=1.5, pins=0, drop=.3)],
    contacts=[
        coat("M54 4C80 4 90 18 90 34V74C90 92 80 104 54 104S18 92 18 74V34C18 18 28 4 54 4Z", "blue", 7, up=2, rim=[(3.2, "white")], chips=[(25, 90, 3.2)]), iron(disc(54, 13, 2.6), 1.6, "steel"), iron(disc(54, 96, 2.6), 1.6, "steel"),
        coat(box(30, 20, 78, 66, 6), "white", 3, pins=0, drop=.4, paint=[(disc(54, 36, 9.4), "red"), ("M37 66C37 52 45 48 54 48S71 52 71 66Z", "red")]), steel(disc(54, 81, 11), 3), ball(54, 81, 7.4, "white", pins=0)],
    wallet=[
        coat("M17 12H91C95 12 98 15 98 19L102 54H6L10 19C10 15 13 12 17 12Z", "green", 5, rim=[(2.6, "navy")], fade=(54, 12, 54, 54, "#1F5A40"), sheen=(20, 19, 16, 11, .7)), flat("M8 44H100V62H8Z", "#17191E", 1, drop=0),
        *put([flat(box(-19, -13, 19, 14, 1), "#CFE0B8", .8), ln(egg(0, 0, 6, 5), 1.8, "green")], -8, move=(33, 46)), *[steel(disc(x, y, 11), 2.4, "gold", drop=.7) for x, y in ((62, 48), (84, 46), (74, 42))], ln(disc(74, 42, 6.6), 1.4, "#8A5A17"),
        coat("M10 55H98C102 55 104 57 104 61V93C104 99 101 102 96 102H12C7 102 4 99 4 93V61C4 57 6 55 10 55Z", "green", 7, up=2, rim=[(3, "navy")], chips=[(9, 97, 3.6)]), steel(box(43, 60, 65, 82, 4), 2.4), flat("M54 65.6A3.6 3.6 0 0 1 56.2 72L57.6 78H50.4L51.8 72A3.6 3.6 0 0 1 54 65.6Z", "#0A0A0C", .4, drop=0)],
    bank=[
        pot(can(54, 42, 40, 92, 40, .13), "blue", paint=[("M0 60C30 68 78 68 108 60V78C78 86 30 86 0 78Z", "white")], chips=[(19, 95, 3.4)], pane=(.10, .40)), coat(egg(54, 42, 40, 14), "sky", 4, up=1), tube(egg(54, 42, 40, 14), 4, "navy"), flat(box(34, 38.6, 74, 45.4, 3), "#0B0C10", .6, drop=0),
        steel(disc(54, 28, 23), 3, "gold", clip=box(0, -10, 108, 42.6, 0), drop=0), dict(tube(disc(54, 28, 16), 2, "#A87722", "steel"), clip=box(0, -10, 108, 42.6, 0), drop=0), dict(steel("M54 15L57.5 23.4L66.6 24L59.6 29.8L62 38.6L54 33.8L46 38.6L48.4 29.8L41.4 24L50.5 23.4Z", 1.6, "#F0C766"), drop=.3)],
    shopping=[
        tube("M14 50C14 -12 94 -12 94 50", 5.4), *put([pot("M-5 -4H5L6 32H-6Z", "#F3F4E4", fade=(0, 0, 0, 30, "#A9C77B")), flat("M-6 0C-16 -14 -20 -28 -14 -32C-8 -26 -3 -12 -1 0Z", "green", 2), flat("M6 0C16 -12 22 -24 17 -30C9 -26 3 -14 1 0Z", "#3F9A5C", 2), flat("M-3 1C-6 -16 -4 -32 1 -36C6 -30 6 -14 3 1Z", "#56AE62", 2)], 16, move=(74, 42), size=.92),
        *put([pot("M0 -17C9 -17 14 -5 14 3C14 11 8 16 0 16S-14 11 -14 3C-14 -5 -9 -17 0 -17Z", "#F5E9D2", pins=0)], -10, move=(28, 45)), *put([pot("M0 -17C9 -17 14 -5 14 3C14 11 8 16 0 16S-14 11 -14 3C-14 -5 -9 -17 0 -17Z", "#C98A58", pins=0)], 8, move=(51, 43)),
        pot("M8 50H100C98 84 88 98 78 100V102" + foot(30, 78, 102) + "V100C20 98 10 84 8 50Z", "red", dip=[(6, "white", "top")], chips=[(35, 101, 2.6)], pane=(.24, .56)), tube("M7 50C30 57 78 57 101 50", 4.6, "white")],
    food=[
        *[q for x, y, X in ((4, 48, 14.6), (95, 48, 105.4)) for q in (coat(box(x, y, X, 100, 5), "red", 5, pins=0, chips=[(x + 4, 97, 2)] if x > 50 else []),)], steel("M3.6 12C3.6 9 6.8 9 6.8 12V26H7.8V12C7.8 9 11 9 11 12V26H12V12C12 9 15.2 9 15.2 12V32C15.2 38 12.4 41 11.6 50H7.2C6.4 41 3.6 38 3.6 32Z", 1.6, "#FFFFFF"), steel("M96 9C103 12 105.4 26 105.4 40V50H96Z", 1.6, "#FFFFFF"),
        coat(disc(55.5, 54, 34.6), "white", 7, rim=[(4, "navy")], chips=[(80, 77, 2.6)], pins=0), coat(disc(55.5, 54, 23), "#EDEBE2", 3, hollow=1, drop=0, pins=2), *put([ball(0, 0, 17, "red", pins=0, pane=.6), flat("M0 -9L3 -4L10 -6L6 0L11 5L4 5L1 11L-2 5L-9 7L-5 1L-11 -3L-4 -4Z", "green", 1.4, drop=.5), rod("M0 0L3 -5", 2.6, "green")], 0, move=(55.5, 54))],
    flights=[
        rod("M54 52V94", 5), rod("M24 76H84", 4), ball(24, 76, 4.6, "red", pins=0), ball(84, 76, 4.6, "yellow", pins=0), pot("M46 88H62C62 96 76 96 78 100V103" + foot(30, 78, 103) + "V100C32 96 46 96 46 88Z", "navy"),
        coat("M76 32L86 8C87 6 89 5 91 5H98C100 5 101 6 100 8L95 36Z", "red", 4, rim=[(1.8, "navy")]), coat("M12 42C12 32 24 27 40 27H72L99 31C104 32 104 38 99 40L58 57C50 60 34 60 24 57C16 54 12 49 12 42Z", "white", 9, up=2, rim=[(2.6, "navy")], paint=[("M14 45H92", "red", 5)], chips=[(94, 37, 2.2)]),
        glass("M26 30C28 22 36 18 44 19C50 20 53 24 54 29Z", "#5E8DB5", 4), coat("M34 43C44 40 60 42 66 46L80 66C81 69 79 70 76 69L36 50C32 48 31 44 34 43Z", "red", 4, up=1, rim=[(1.8, "navy")], drop=.8), coat("M7 20C11 20 12 32 10 42C12 52 11 64 7 64S2 52 5 42C2 32 3 20 7 20Z", "yellow", 3, pins=0), ball(9, 42, 5, "red", pins=0)],
    travel=[
        iron(box(2, 45, 14, 63, 3), 3), iron(box(94, 34, 106, 48, 3), 3), iron(box(94, 60, 106, 74, 3), 3),
        coat(disc(54, 54, 46.6) + disc(54, 54, 31), "white", 8, rim=[(2.4, "navy")], chips=[(24, 86, 3.6)]), flat(disc(54, 54, 31.6), "#8CC8E4", .6, drop=0, fade=(54, 22, 54, 66, "#D6EEF3"), paint=[(disc(38, 40, 8), "yellow"), ("M20 62H90V90H20Z", "blue"), ("M42 66C46 56 72 54 80 66Z", "#E9C684"), ("M61 62C60 52 62 44 66 38", "brown", 3.4), ("M66 39C58 32 50 34 46 40C54 37 60 38 66 39Z", "green"), ("M66 39C74 31 82 34 84 40C77 37 72 38 66 39Z", "green"), ("M66 39C64 29 56 26 51 28C58 30 62 34 66 39Z", "green"), ("M66 39C70 29 78 27 81 30C75 31 70 34 66 39Z", "green"), ("M66 39C74 42 76 48 75 52C72 46 70 42 66 39Z", "green"), ("M28 74C33 71 37 77 42 74M56 78C61 75 65 81 70 78", "white", 2.2)]),
        dict(tube(disc(54, 54, 31), 4), drop=.5), *[steel(disc(*pol(54, 54, 39, a), 3.2), 2, drop=.4) for a in range(22, 382, 45)]],
    car=[
        tube("M76 88C104 92 103 72 98 58", 5, "rubber", "flat"), ball(48, 17, 13.6, "white", pins=0, pane=.5), coat(box(38, 28, 58, 36, 2), "navy", 3),
        coat("M28 33H68C74 33 77 36 77 42V96H19V42C19 36 22 33 28 33Z", "red", 7, up=2, rim=[(2.6, "navy")], chips=[(23, 91, 3.6)]), coat(box(27, 42, 69, 62, 4), "white", 2.4, pins=0, rim=[(1.8, "navy")]), *[ln(egg(x, 52, 3.4, 4.8), 2.4, "ink") for x in (37, 48, 59)], coat(box(30, 70, 66, 84, 3), "white", 2, pins=0), coat(box(11, 94, 85, 104, 3), "navy", 4, chips=[(16, 101, 2)]),
        steel(box(72, 38, 86, 44, 2), 2, "#F4F6F8"), tube("M91 48C84 50 83 58 90 60", 2.4, "iron", "iron"), iron("M82 35H94C98 35 101 38 101 42V60C101 64 92 64 92 60V48H82Z", 3.4)],
    train=[
        *[rod(f"M64 {y}H80", 2.6) for y in range(56, 98, 9)], rod("M80 50V100", 2.6), coat(box(56, 8, 66, 102, 2), "white", 4, rim=[(1.4, "navy")], pins=1), ball(61, 7, 5.4, "red", pins=0), pot("M42 94H84V102" + foot(42, 84, 102, .06) + "Z", "navy"),
        *put([iron("M-6 -15H23C27 -15 28 -12 28 -9V17C28 20 26 22 23 22H-6Z", 3), ball(14, -4, 7.4, "#E23B2E", "glass", pane=.7), ball(14, 12, 7.4, "#37A66B", "glass", pane=.5), coat("M4 -11H-52C-55 -11 -56 -9 -56 -7V9C-56 11 -55 13 -52 13H4Z", "red", 5, up=1, rim=[(1.8, "navy")], paint=[("M-42 -14V16", "white", 9)], chips=[(-53, 10, 2.6)]), steel(disc(0, 1, 5), 2)], 24, move=(61, 38), size=.94)],
    fitness=[
        rod("M31 48C12 -4 96 -4 77 48", 12.4), pot("M54 34C80 34 94 50 94 70C94 86 84 98 74 102V103" + foot(34, 74, 103, .05) + "V102C24 98 14 86 14 70C14 50 28 34 54 34Z", "orange", dip=[(9, "navy", "foot")], bow=.06, pane=(.22, .50), chips=[(80, 93, 3.4)]), ln("M60 58H50L48.6 68C55 63.6 63 67 62 75C61 82 52 84 47 79", 5.4, "white")],
    news=[
        *put([flat(box(-32, -38, 32, 36, 1), "paper", 1), flat(box(-32, -38, -26, 36, 1), "#E2DAC6", .8, drop=0), ln("M-18 -27H26", 6, "ink"), ln("M4 -12H26M4 -4H26M4 4H26", 2.6, "#7A7F8E"), flat(box(-18, -16, -2, 6, .4), "#8FB7C9", .4, drop=0, paint=[("M-18 6V0L-12 -8L-6 0L-2 -4V6Z", "green")])], -5, move=(54, 43)),
        coat("M9 58C9 55 11 54 14 54H94C97 54 99 55 99 58L91 97C90 101 88 103 84 103H24C20 103 18 101 17 97Z", "yellow", 7, up=2, rim=[(3.2, "navy")], chips=[(21, 98, 3.4)]), coat(box(32, 70, 76, 86, 3), "white", 3, rim=[(1.8, "navy")], pins=0, drop=.3), ln("M41 78H67", 3.8, "navy")],
    books=[
        flat(box(26, 26, 42, 96, 2), "red", 4, paint=[("M26 38H42M26 84H42", "gold", 3)]), flat(box(42, 14, 60, 96, 2), "cream", 4, paint=[("M42 26H60M42 82H60", "navy", 4), (disc(51, 54, 5), "navy")]), *put([flat(box(-8, -66, 8, 0, 2), "green", 4, paint=[("M-8 -54H8M-8 -12H8", "gold", 3)])], 11, move=(70, 95.6)),
        coat("M8 50C8 42 28 38 28 50V92H46C50 92 50 102 46 102H14C10 102 8 100 8 96Z", "blue", 6, up=1, rim=[(2, "navy")], chips=[(12, 98, 3)]), coat("M100 50C100 42 82 38 82 50V92H64C60 92 60 102 64 102H94C98 102 100 100 100 96Z", "blue", 6, up=1, rim=[(2, "navy")])],
    recorder=[
        rod("M54 66V92", 6.4), rod("M16 40C16 74 92 74 92 40", 5), iron(disc(16, 39, 5), 3), iron(disc(92, 39, 5), 3), pot("M44 88H64C66 95 82 95 85 100V103" + foot(23, 85, 103) + "V100C26 95 42 95 44 88Z", "red", dip=[(3, "navy", "foot")], chips=[(29, 102, 2.4)]),
        coat(disc(54, 38, 34), "white", 7, rim=[(2.8, "navy")], chips=[(80, 58, 2.8)]), flat(disc(54, 38, 23), "#1C1E24", 2, drop=0), *[dict(rod(f"M{54 - w} {38 + y}H{54 + w}", 3.4, "steel"), drop=.3) for y, w in ((-15, 13), (-7.5, 18.6), (0, 20), (7.5, 18.6), (15, 13))], dict(tube(disc(54, 38, 23), 3, "navy"), drop=.3)],
    podcasts=[
        rod("M15 60C6 -10 102 -10 93 60", 5.6, "steel"), dict(tube("M28 17C40 5 68 5 80 17", 9, "brown", "flat")), rod("M20 88C24 108 44 92 54 104", 2.6, "rubber"),
        iron(box(20, 46, 37, 92, 8), 6), iron(box(71, 46, 88, 92, 8), 6), coat("M24 44C10 42 4 54 4 69S10 96 24 94C28 94 29 91 29 88V50C29 46 28 44 24 44Z", "red", 9, up=2.4, rim=[(2.6, "navy")], chips=[(11, 88, 3)]), coat("M84 44C98 42 104 54 104 69S98 96 84 94C80 94 79 91 79 88V50C79 46 80 44 84 44Z", "red", 9, up=2.4, rim=[(2.6, "navy")], sheen=(86, 52, 10, 13, .8)),
        coat(disc(16, 69, 6), "white", 3, pins=0, drop=.3), coat(disc(92, 69, 6), "white", 3, pins=0, drop=.3)],
    radio=[
        rod("M26 32V20C26 6 82 6 82 20V32", 5.4), iron(box(18, 92, 32, 102, 3)), iron(box(76, 92, 90, 102, 3)), coat("M20 28H88C98 28 104 34 104 44V82C104 92 98 97 88 97H20C10 97 4 92 4 82V44C4 34 10 28 20 28Z", "mint", 9, up=2.4, rim=[(3, "navy")], chips=[(10, 91, 4)]),
        flat(disc(36, 63, 23), "#1C1E24", 2, drop=0), *[dict(rod(f"M{36 - w} {63 + y}H{36 + w}", 3.2, "white"), drop=.3) for y, w in ((-15, 13), (-7.5, 18.6), (0, 20), (7.5, 18.6), (15, 13))], dict(tube(disc(36, 63, 23.4), 3.4, "navy"), drop=.3),
        flat(box(66, 40, 96, 57, 3), "#F8E7B4", 1, drop=0, paint=[("M71 45V52M77 45V49M83 45V52M89 45V49", "ink", 1.8), ("M80 40V57", "red", 2.4)]), ball(81, 75, 11, "red", pins=0), ln("M81 75L87 68", 2.6, "white")],
    tv=[
        rod("M54 24L32 5M54 24L78 5", 3), ball(32, 6, 3.6, "red", pins=0), ball(78, 6, 3.6, "red", pins=0), rod("M28 86L20 102M80 86L88 102", 5.4), coat("M18 22H90C99 22 104 27 104 36V78C104 87 99 91 90 91H18C9 91 4 87 4 78V36C4 27 9 22 18 22Z", "orange", 8, up=2, rim=[(2.8, "navy")], chips=[(10, 86, 3.6)]),
        coat(box(12, 30, 78, 83, 13), "white", 4, pins=0, drop=.3), glass("M27 35H63C70 35 73 39 73 46V67C73 74 70 78 63 78H27C20 78 17 74 17 67V46C17 39 20 35 27 35Z", "#7FB9BE", 12, fade=(20, 36, 70, 78, "#2F6C7E"), paint=[("M24 66L42 40H53L31 73Z", "#A5D2D5"), ("M38 73L58 44H62L43 73Z", "#8FC4C9")], drop=0), ball(91, 42, 6.4, "white", pins=0), ball(91, 59, 6.4, "white", pins=0), ln("M86 72H96M86 78H96", 2.4, "navy")],
    translate=[
        rod("M8 9H98M10 6V24M26 9V22M46 9V22M66 9V44M88 9V44", 3.6), ball(100, 9, 4.6, "iron", pins=0), iron(box(4, 3, 12, 28, 2), 2),
        coat("M12 19H60C65 19 68 22 68 27V63C68 68 65 71 60 71H12C7 71 4 68 4 63V27C4 22 7 19 12 19Z", "blue", 5, up=1.4, rim=[(2.6, "white")], chips=[(9, 66, 3)]), dict(tube("M15 60L29 30L43 60M20 50H38", 6, "white"), drop=0),
        *put([coat("M59 41H96C101 41 104 44 104 49V95C104 100 101 103 96 103H59C54 103 51 100 51 95V49C51 44 54 41 59 41Z", "white", 5, up=1.4, rim=[(2.8, "navy")], drop=.8), dict(tube("M77.5 50V57M60 60H95M87 61C83 76 74 87 62 93M68 61C72 76 81 87 93 93", 5.2, "red"), drop=0)], 3, at=(77, 44))],
    school=[
        rod("M36 34V24C36 18 40 16 44 16H56C60 16 64 18 64 24V34", 5.4), coat("M8 62C8 36 26 30 50 30S92 36 92 62Z", "blue", 7, up=2, rim=[(2.6, "navy")], sheen=(24, 38, 15, 11, .8)), coat("M8 58H92V94C92 99 90 101 85 101H15C10 101 8 99 8 94Z", "blue", 6, up=2, rim=[(2.6, "navy")], chips=[(13, 96, 3.6)]), dict(tube("M8 59H92", 3, "white"), drop=.4), steel(box(27, 53, 37, 69, 2.4), 2, "#E8ECEF"), steel(box(57, 53, 67, 69, 2.4), 2, "#E8ECEF"),
        coat("M82 66C76 62 62 64 62 80C62 94 72 104 78 104C80 104 81 103 83 103S86 104 88 104C95 104 104 94 104 80C104 64 90 62 82 66Z", "red", 16, up=2, drop=.8, pins=0), rod("M83 67C83 60 85 57 88 54", 2.8, "brown"), flat("M85 61C90 52 98 52 103 55C100 63 92 66 85 61Z", "green", 2)],
    drawing=[
        coat("M50 14C80 10 104 28 104 54C104 72 92 76 82 74C72 72 68 78 72 86C76 96 66 102 52 101C24 100 4 82 4 58C4 34 24 17 50 14Z" + egg(48, 82, 8, 6.4), "white", 7, up=1.4, rim=[(2.8, "navy")], chips=[(12, 82, 3.2)]),
        *[q for x, y, c in ((24, 64, "red"), (25, 42, "orange"), (43, 29, "yellow"), (65, 29, "green"), (84, 43, "blue")) for q in (coat(disc(x, y, 9.6), "#E6E3DA", 3, hollow=1, drop=0, pins=0), ball(x, y + .4, 7.4, c, pins=0, win=.7))],
        *put([dict(tube("M0 -8V46", 6, "red")), steel("M-4 -22H4V-6H-4Z", 2, "#E8ECEF"), flat("M-4.4 -22C-6 -32 -2 -36 0 -44C2 -36 6 -32 4.4 -22Z", "blue", 3)], -48, move=(66, 64), size=.94)],
    recipes=put([
        *put([dict(tube("M0 0V46", 6, "wood", "flat")), flat(egg(0, -8, 8, 12), "wood", 4)], 34, move=(87, 19)),
        tube("M16 60C2 56 2 76 17 76M92 60C106 56 106 76 91 76", 6), pot("M13 48H95C95 66 94 84 90 93C86 101 78 102 54 102S22 101 18 93C14 84 13 66 13 48Z", "orange", dip=[(4, "navy", "top")], bow=.05, chips=[(24, 95, 3.4)], pane=(.24, .56)), flat(egg(54, 47, 40, 7), "#5A2417", .4, drop=0), tube(egg(54, 47, 41, 7.6), 4, "navy"),
        *put([pot("M-40 0C-38 -16 -20 -21 0 -21S38 -16 40 0C30 5 -30 5 -40 0Z", "orange", dip=[(4, "navy", "foot")]), ball(0, -25, 6, "iron", pins=0)], -11, move=(47, 37))], 0, at=(54, 54), move=(0, 0), size=.95),
    tickets=[
        *put([flat("M-14 -13H22A4 4 0 0 0 30 -13H60V-5A5 5 0 0 0 60 5V13H30A4 4 0 0 0 22 13H-14Z", "#F6D98A", 1), ln("M26 -7V7", 1.8, "#A9771E"), *[flat("M" + "L".join(xy(*pol(x, 0, 8 if k % 2 == 0 else 3.4, k * 36)) for k in range(10)) + "Z", "red", .5, drop=0) for x in (9, 43)]], 8, move=(42, 83)),
        rod("M44 40L8 98M44 40L62 66", 5.4), coat(disc(44, 40, 36), "mint", 8, up=2, rim=[(3.2, "navy")], chips=[(18, 63, 3)]), flat(disc(44, 40, 23), "#F6D98A", 2, drop=0, paint=[(disc(44, 40, r_), "#C9A24E", 1.1) for r_ in (20, 17, 14, 11)]), coat(disc(44, 40, 8.4), "red", 5, pins=0), iron(disc(44, 40, 3), 2, "steel")],
    flashlight=[
        rod("M34 26V16C34 4 74 4 74 16V26", 6), coat("M38 18H70L76 30H32Z", "navy", 4), coat("M30 28H78C84 28 87 31 87 37V94C87 100 84 103 78 103H30C24 103 21 100 21 94V37C21 31 24 28 30 28Z", "red", 8, up=2, rim=[(2.8, "navy")], chips=[(26, 98, 3.4), (83, 33, 2.2)]),
        steel(disc(54, 63, 29.6), 4, "#E8ECEF"), dict(ball(54, 63, 24.6, "#FFD766", "flat", fade=(54, 44, 54, 92, "#F3A93A"), paint=[(disc(52, 60, 15), "#FFEFB4"), (disc(51, 58, 8), "#FFFDF2")]), drop=0), dict(tube(disc(54, 63, 24.6), 2, "navy"), drop=0), iron(box(86, 44, 95, 60, 3), 3)],
    compass=[
        pot("M42 84H66C68 94 80 95 84 100V103" + foot(24, 84, 103) + "V100C28 95 40 94 42 84Z", "navy", chips=[(31, 102, 2.2)]), pot("M8 42H100C98 72 82 90 54 90S10 72 8 42Z", "white", dip=[(5, "navy", "foot")], chips=[(24, 74, 3)]), iron(disc(9, 48, 5), 3), iron(disc(99, 48, 5), 3),
        tube(egg(54, 38, 46, 29), 6, "navy"), flat(egg(54, 38, 43, 26.4), "#FBF6E8", 1, drop=0, paint=[*[("M" + xy(54 + 39 * math.sin(a), 38 - 23 * math.cos(a)) + "L" + xy(54 + 33 * math.sin(a), 38 - 19 * math.cos(a)), "ink", 2.8) for a in (k * math.pi / 4 for k in range(8))]]),
        iron("M80 19L62 43L46 33Z", 2, "#D22E26", drop=.6), iron("M28 57L62 43L46 33Z", 2, "#33435F", drop=.4), ball(54, 38, 4, "gold", "steel")],
    scanner=[
        flat("M34 82H92L102 102H26Z", "paper", 1, paint=[("M43 84L38 100M52 84L49.6 100M56 84L55 100M66 84V100M75 84L77 100M80 84L84 100M88 84L94 100", "ink", 3)]),
        rod("M14 94V62C14 52 18 48 26 46", 6), iron(disc(14, 62, 5.6), 3), pot("M4 92H25V101" + foot(3, 26, 101, .12) + "Z", "red", chips=[(8, 100, 2)]), glass(disc(60, 40, 29), "#BFE0E6", 12, pane=.7, drop=0, fade=(40, 20, 76, 64, "#8DBFCB"), paint=[("M44 26V56M55 26V56M71 26V56", "ink", 4), ("M61.6 26V56M78 26V56", "ink", 2)]), tube(disc(60, 40, 31.6), 8.4, "red")],
    passwords=[
        *put([steel(disc(0, -26, 21) + disc(0, -26, 11.4), 5, "#F0C869"), steel("M-5 -7H5V56H-5Z", 4, "#F0C869"), steel("M4 32H21V41H14V45H21V54H4Z", 2.4, "#F0C869"), steel(box(-8, -6, 8, 1, 2), 2, "#F0C869")], 42, move=(51, 45)),
        rod("M66 38C68 44 74 46 80 47", 2, "#D8C08E"), *put([coat("M-16 -30L-8 -38H8L16 -30V24C16 28 14 30 10 30H-10C-14 30 -16 28 -16 24Z", "blue", 5, up=1, rim=[(2.4, "white")], drop=.8, chips=[(-12, 27, 2.4)]), iron(disc(0, -28, 3.6), 1.4, drop=0), *[ball(0, y, 4.8, "white", pins=0) for y in (-12, 2, 16)]], -10, move=(83, 73), size=.96)],
    assistant=[
        pot("M10 84H98C102 84 103 87 103 90V94" + foot(5, 103, 94, .10) + "V90C5 87 6 84 10 84Z", "navy", pins=0), rod("M54 26V14", 6, "steel"), ball(54, 11, 7.4, "red", pins=0), pot("M14 84C12 46 30 24 54 24S96 46 94 84" + foot(14, 94, 84, .05) + "Z", "yellow", dip=[(6, "white", "foot")], bow=.05, pane=(.26, .56))],
    search=put([
        tube("M0 24V62", 9, "navy", chips=[(1, 40, 2)]), tube("M-5 66A5 5 0 1 0 5 66A5 5 0 1 0 -5 66", 3.4, "navy"), coat(disc(0, -12, 37), "white", 9, up=0, rim=[(4.6, "navy")], chips=[(-26, 15, 3)]), coat(disc(0, -12, 28), "#E4E2D9", 9, hollow=1, drop=0, pins=0),
        *[flat(disc(9.4 * (i + j / 2), -12 + 8.2 * j, 2.7), "#20242E", .4, drop=0) for i in range(-3, 4) for j in range(-3, 4) if math.hypot(9.4 * (i + j / 2), 8.2 * j) < 24], ball(9.4 * .5, -20.2, 9, "red", pins=0, drop=.8), flat("M4 -27C2 -33 8 -37 13 -35C12 -30 9 -27 4 -27Z", "green", 1.4)], -40, move=(50, 49), size=.93),
    downloads=[
        pot("M40 58H68V64C68 70 84 72 84 82V99" + foot(24, 84, 99) + "V82C24 72 40 70 40 64Z", "#7FE3B8", what="glass", pane=(.42, .80), paint=[("M20 84C36 81 60 87 90 83V110H20Z", "#2A62AE")]),
        pot("M47 40H61L58 66H50Z", "white"), pot("M9 12H99C97 26 74 32 65 42" + foot(43, 65, 42) + "C34 32 11 26 9 12Z", "white", dip=[(5, "navy", "foot")]), flat(egg(54, 12, 42, 7), "white", .4, drop=0, fade=(10, 6, 98, 18, "#7F9ACB")), tube(egg(54, 12, 44, 7.8), 4.4, "navy", chips=[(96, 15, 2.4)]), ball(54, 75, 5.4, "#7FC4EE", "glass", drop=0)],
    cloud=[
        flat("M46 48C34 50 26 44 28 34C18 32 20 18 31 19C34 6 54 4 60 15C68 9 80 14 80 23C92 22 94 38 83 40C80 48 66 50 60 46C56 49 50 49 46 48Z", "#FFFFFF", 7, up=1.5, drop=0, fade=(50, 14, 58, 50, "#A9DAFB")), flat(egg(26, 47, 7, 5.6), "#D6EAF7", 5, drop=0), flat(egg(17, 55, 4.6, 3.8), "#C2DFF2", 4, drop=0),
        rod("M38 64C36 44 92 44 88 64", 5), coat("M40 76C28 74 30 64 18 60L12 66C22 72 22 86 36 92Z", "red", 5, pins=0, chips=[(16, 65, 1.8)]), pot("M42 62H84C96 70 98 84 96 98" + foot(30, 96, 98) + "C28 84 30 70 42 62Z", "red", dip=[(5, "navy", "foot")], chips=[(36, 98, 3)], pane=(.16, .52)), pot("M44 62C46 55 80 55 82 62" + foot(44, 82, 62) + "Z", "navy"), ball(63, 54, 4.4, "iron", pins=0)],
    home=[
        tube("M46 14C46 2 62 2 62 14", 3.6, "iron", "iron"), coat(box(72, 12, 84, 38, 2), "navy", 3), coat("M17 46H91V94C91 98 89 100 85 100H23C19 100 17 98 17 94Z", "white", 5, up=1.4), coat("M54 10L104 46C106 49 104 53 100 53H8C4 53 2 49 4 46Z", "red", 6, up=2, rim=[(2.4, "navy")]),
        *[q for x in (32, 76) for q in (flat(box(x - 8, 61, x + 8, 79, 2), "#FFD766", .8, drop=0, fade=(x, 61, x, 82, "#F3A93A")), dict(tube(box(x - 8, 61, x + 8, 79, 2) + f"M{x} 61V79M{x-8} 70H{x+8}", 2.4), drop=0))], coat("M45 99V72C45 60 63 60 63 72V99Z", "blue", 3, up=.6, pins=0, drop=.3), ball(59, 83, 2.2, "gold", "steel"), coat(box(9, 97, 99, 104, 3), "navy", 3)],
    people=[
        tube("M62 48C80 42 80 82 60 80", 7, "navy"), pot(can(36, 24, 31, 96, 29, .1), "red", chips=[(13, 97, 3)], paint=[(disc(*pol(36, 62, 9.4, a), 6.6), "white") for a in range(0, 360, 72)] + [(disc(36, 62, 5.4), "yellow")]), *mouth(36, 24, 31, 8, w=4.6),
        tube("M64 72C48 66 48 92 66 92", 5.6, "navy", drop=.8), pot(can(83, 56, 20.4, 98, 19, .1), "sky", paint=[(disc(*pol(83, 78, 6.6, a), 4.6), "white") for a in range(0, 360, 72)] + [(disc(83, 78, 3.8), "yellow")]), *mouth(83, 56, 20.4, 5.6, w=4)],
    pets=[
        *put([flat("M-26 -5C-34 -16 -46 -8 -41 0C-46 8 -34 16 -26 5H26C34 16 46 8 41 0C46 -8 34 -16 26 -5Z", "#E3C08C", 6)], -14, move=(54, 32)), pot("M20 44H88L103 94" + foot(5, 103, 94, .09) + "Z", "sky", dip=[(5, "navy", "foot")], chips=[(16, 95, 3.4)], paint=[("M54 64C61 64 68 74 67 80C66 86 59 83 54 83S42 86 41 80C40 74 47 64 54 64Z", "navy"), (egg(38, 66, 4.6, 6), "navy"), (egg(48, 57, 4.6, 6.2), "navy"), (egg(60, 57, 4.6, 6.2), "navy"), (egg(70, 66, 4.6, 6), "navy")]),
        dict(tube("M20 45C30 53 78 53 88 45", 5), drop=.4)],
    plants=[
        tube("M44 42C36 4 92 6 88 44C88 60 92 72 84 80", 6.4, "navy"), coat("M46 90L24 52L16 48L22 42L31 45L54 68Z", "green", 4, pins=0), *put([coat("M-13 -5H13L10 5H-10Z", "green", 3, rim=[(1.4, "navy")], pins=0), *[flat(disc(x, -4, 1.4), "#10241B", .3, drop=0) for x in (-8, -3, 3, 8)]], -42, move=(15, 43)),
        pot(can(65, 44, 24, 98, 27, .1), "green", dip=[(5, "navy", "foot")], chips=[(43, 99, 3)], pane=(.12, .44), paint=[*[(disc(*pol(68, 74, 8, a), 5.6), "white") for a in range(0, 360, 72)], (disc(68, 74, 4.6), "yellow")]), *mouth(65, 44, 24, 6, w=4), *[flat(f"M{x} {y}C{x+5} {y+7} {x+4} {y+12} {x} {y+12}S{x-5} {y+7} {x} {y}Z", "#4A94D8", 3, drop=0) for x, y in ((8, 58), (20, 68), (8, 80))]],
    sleep=[
        tube("M78 74C104 62 108 92 84 92", 6.4, "navy"), flat("M44 34H62V74H44Z", "#FBF3DC", 7), flat("M44 34C44 30 62 30 62 34V44C62 50 57 50 57 44C57 40 53 40 52 44C51 48 48 46 44 44Z", "#FFFBEE", 3, drop=.2), rod("M53 32V24", 2.2), ln("M53 20C46 14 62 10 54 3", 3.4, "#BFC6D8"),
        pot("M34 62H72L68 90H38Z", "blue", dip=[(3.6, "navy", "top")]), pot("M6 82H100C98 94 82 101 70 102" + foot(36, 70, 102, .05) + "C24 101 8 94 6 82Z", "blue", dip=[(4, "navy", "top")], bow=.05, chips=[(24, 96, 3)]), flat("M56 64.6A9.4 9.4 0 1 0 63 78A7.6 7.6 0 0 1 56 64.6Z", "#F8E7B4", .5, drop=0)],
    calm=[
        tube("M62 26C88 18 86 58 66 60", 6, "navy", chips=[(80, 32, 2)]), pot("M32 14C40 20 56 20 64 10C62 24 60 28 62 34C72 44 74 54 70 66C68 74 30 74 26 66C22 54 26 44 36 34C38 28 36 22 32 14Z", "white", pane=(.40, .72), paint=[("M20 56C36 62 60 62 78 56", "blue", 3.4)]), dict(tube("M31.6 14C40 20 56 20 64.4 10", 4)),
        pot("M4 64H104C102 84 86 96 76 98V101" + foot(32, 76, 101) + "V98C22 96 6 84 4 64Z", "white", dip=[(4, "navy", "foot")], chips=[(36, 101, 2.4)], paint=[("M0 80C30 90 78 90 108 80", "blue", 3.6)]), tube("M4 64C30 71 78 71 104 64", 5, "navy")],
    sports=[
        rod("M84 44C104 34 104 8 78 8C54 8 44 6 32 14", 4.4, "yellow"), tube(egg(82, 44, 8, 8), 3.6, "steel", "steel"), coat("M38 34H99C103 34 105 36 105 40V55C105 59 103 61 99 61H71C74 84 58 103 38 103C18 103 4 88 4 68.5S18 34 38 34Z", "red", 9, up=2.4, rim=[(2.8, "navy")], chips=[(10, 86, 3.4)], sheen=(15, 50, 12, 14, .8)),
        flat("M50 34H66V44L52 51Z", "#17191E", 1, drop=0), coat(disc(38, 69, 17), "white", 3, rim=[(2, "navy")], pins=0, drop=.3), ball(38, 69, 7, "yellow", pins=0)],
    work=[
        pot("M12 74C10 34 32 18 54 18S98 34 96 74Z", "yellow", pane=(.38, .66), chips=[(88, 58, 3)]), coat("M46 20C46 12 62 12 62 20L64 72H44Z", "yellow", 5, up=2, pins=0), pot("M4 76C6 70 20 72 54 72S102 70 104 76C106 84 94 92 54 92S2 84 4 76Z", "yellow", dip=[(4, "navy", "foot")], chips=[(16, 85, 2.6)]),
        iron(box(42, 34, 66, 64, 5), 3), steel(disc(54, 48, 17.6), 4, "#E8ECEF"), dict(ball(54, 48, 13, "#FFD766", "flat", paint=[(disc(52.6, 46, 8), "#FFF6D0")]), drop=0)],
    gifts=[
        pot(can(54, 50, 42, 94, 40, .12), "mint", dip=[(4, "navy", "foot")], chips=[(18, 95, 3)], paint=[("M46 40H62V110H46Z", "red")]), pot("M8 38H100V50" + foot(8, 100, 50, .12) + "Z", "mint", dip=[(3, "navy", "foot")], paint=[("M46 30H62V70H46Z", "red")]), coat(egg(54, 38, 46, 13), "mint", 4, up=1, pins=0, paint=[("M46 20H62V60H46Z", "red"), ("M0 33.5H108V42.5H0Z", "red")]),
        coat("M53 32C38 38 18 30 20 18C22 6 44 12 53 28Z" + "M46 26C40 18 30 16 29 20C28 25 38 29 46 28Z", "red", 4, up=1, pins=0, drop=.6), coat("M55 32C70 38 90 30 88 18C86 6 64 12 55 28Z" + "M62 26C68 18 78 16 79 20C80 25 70 29 62 28Z", "red", 4, up=1, pins=0, drop=.6), *[coat(disc(*pol(54, 28, 7.4, a), 6), "white", 4, pins=0, drop=.3) for a in range(0, 360, 72)], ball(54, 28, 5, "yellow", pins=0)],
    tasks=[
        rod("M14 38C14 -6 86 -6 86 38", 3.6), *put([dict(tube("M0 0V44", 7, "wood", "flat")), flat("M-15 -10H15V2H-15Z", "wood", 3), flat("M-13 -10L-16 -24L-9 -22L-5 -25L0 -22L5 -25L9 -22L16 -24L13 -10Z", "#F4E3B4", 2, press=[("M-9 -22V-10M-3 -22V-10M3 -22V-10M9 -22V-10", 1.4, -.6)])], 28, move=(72, 32), size=.96),
        pot(can(50, 40, 41, 96, 31, .1), "blue", dip=[(5, "navy", "foot")], speck="white", chips=[(26, 97, 3.2)]), *mouth(50, 40, 41, 9, w=5, rim="white", inside="#7E95B4"), flat("M52 42C62 48 82 46 90 40C96 46 100 60 98 72C94 70 92 76 88 73C84 78 80 72 76 76C72 72 68 76 64 72C58 74 56 56 52 42Z", "#F2B93B", 4, press=[("M66 50C68 58 68 64 67 70M80 49C84 56 85 64 85 70", 2.4, -1.4)], paint=[("M59 62C72 68 86 66 99 60", "red", 3)])],
    meetings=[
        tube("M72 32C98 22 98 66 72 64", 6.4, "navy"), coat("M32 62C16 60 20 42 6 36L12 28C28 32 26 44 40 46Z", "white", 5, pins=0, rim=[(1.4, "navy")]), pot("M38 26H68C82 34 86 48 82 62C80 70 74 74 70 74H36C32 74 26 70 24 62C20 48 24 34 38 26Z", "white", pane=(.22, .54), chips=[(77, 66, 2.6)], paint=[*[(disc(*pol(58, 50, 8.4, a), 6), "red") for a in range(0, 360, 72)], (disc(58, 50, 5), "yellow")]), pot("M36 27C38 16 68 16 70 27" + foot(36, 70, 27) + "Z", "navy"), ball(53, 14, 5.4, "red", pins=0),
        *[q for x, c in ((19, "red"), (89, "green"), (54, "blue")) for q in (pot(f"M{x-15} 78H{x+15}C{x+14} 92 {x+9} 99 {x+6} 101" + foot(x - 6, x + 6, 101) + f"C{x-9} 99 {x-14} 92 {x-15} 78Z", c, drop=.8), *mouth(x, 78, 15, 4.4, w=3, rim="white", inside="#8A4A22", shade="#4A2412"))]],
)


@lru_cache(4)
def big(job):
    s = Shelf()
    for p in THINGS[job]: s.lay(p)
    return s.picture()


@lru_cache(4)
def draw(job, px, dark): return big(job).resize((px, px), Image.LANCZOS)


STYLE = dict(name="Enamel", halo=dict(width=1.2, solid=.95), has=tuple(THINGS), draw=draw)
