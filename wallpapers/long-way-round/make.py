"""One glass float, left by the tide on wet sand. The low sun shines through it from behind; its green light lies on the sand, and the sand mirrors the evening. At night the moon does it. The world stands upside down in the ball, as in every ball of solid glass.
Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import math, numpy as np
from render import SCENE
from two import both, fine
from glazier import F, rgb, cloudy

step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# c, R: middle and radius of the float. horizon: where sea and sky meet. sun, moon: how far to the right of it they stand. side, high: the lamp behind it, in degrees
PLACE = {"tall": dict(c=(585., 762.), R=160., horizon=716., f=1800., sun=285., moon=212., side=17., high=22.),
         "wide": dict(c=(1470., 604.), R=152., horizon=560., f=1700., sun=285., moon=205., side=17., high=22.)}


def blur(a, r):
    """Soft, three passes of a plain mean along each side."""
    n = max(1, int(round(float(r) * 1.0))); a = np.asarray(a, np.float64)
    for ax in (0, 1):
        for _ in range(3): q = np.concatenate([np.repeat(np.take(a, [0], ax), n + 1, ax), a, np.repeat(np.take(a, [-1], ax), n, ax)], ax).cumsum(ax); m = 2 * n + 1; L = q.shape[ax]; a = (np.take(q, range(m, L), ax) - np.take(q, range(0, L - m), ax)) / m
    return a.astype(F)
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
def ramp(t, stops): xs = [s[0] for s in stops]; q = np.array([rgb(s[1]) ** 2.2 for s in stops]); return np.stack([np.interp(t, xs, q[:, i]) for i in range(3)], -1).astype(F)
def pick(img, x, y):
    h, w = img.shape[:2]; x, y = np.clip(x, 0, w - 1.01), np.clip(y, 0, h - 1.01); i, j = x.astype(int), y.astype(int); a, b = (x - i)[..., None], (y - j)[..., None]; return (img[j, i] * (1 - a) + img[j, i + 1] * a) * (1 - b) + (img[j + 1, i] * (1 - a) + img[j + 1, i + 1] * a) * b


def paint(name, i, over=1):
    P = PLACE[name]; W, H = SCENE[name]; day = i == 1; k = 1; w, h = W, H; Z = 1626 / (H - P["horizon"]); y, x = np.mgrid[0:h, 0:w].astype(F); x, y = (x + .5) / k, (y + .5) / k; cx, cy = P["c"]; R, yh, f = P["R"], P["horizon"], P["f"]; yb = cy + R * .87
    SUN = np.array([1.0, .62, .26] if day else [.62, .80, 1.0], F); GLASS = np.array([.16, .80, .50] if day else [.18, .74, .62], F); hx = cx + P["sun" if day else "moon"]
    # sky
    v = np.clip((yh - y) / yh, 0, 1); sky = ramp(v, [(0, "#F7B26A"), (.03, "#EE9450"), (.09, "#BE5E3C"), (.17, "#7E3B3A"), (.27, "#54303F"), (.55, "#3C263E"), (1, "#211A36")] if day else [(0, "#3E6484"), (.04, "#2C4C6C"), (.16, "#1A3050"), (.45, "#101D38"), (1, "#080F22")])
    glow = np.exp(-np.hypot((x - hx) / 420, (y - yh + 10) / 70)); sky = sky + glow[..., None] * SUN * (.95 if day else .20); veil = cloudy(x * .35 + 40, y * 2.2, 120, 3) + .5 * cloudy(x * .3, y * 2.6, 47, 4); sky *= (1 + .16 * veil * step(0, .1, v) * (1 - .5 * v))[..., None]
    # sea, a narrow band
    dy = np.maximum(y - yh, .5); t = (yb - yh) / dy; shore = yh + 54 + 13 * np.sin(x / 230 + .6) + 5 * np.sin(x / 71)
    up = lambda c: pick(sky, x * k, (yh - np.minimum(dy * c, yh - 4)) * k); wave = .8 * cloudy(x * .20, dy * 9 / (1 + dy * .05), 4, 11) + .8 * cloudy(x * .42, dy * 15 / (1 + dy * .05), 3.5, 12)
    sea = up(3.2) * (np.array([.50, .60, .74], F) if day else np.array([.62, .74, .90], F)) * (1 + .55 * wave)[..., None]; path_ = bell(x - hx, 0, (120 if day else 62) + dy * 1.0) * step(.0, .34, wave); sea += path_[..., None] * SUN * (.95 if day else 1.5)
    # wet sand: it mirrors the sky, less and less toward us
    X, D = (x - cx) * t, f * (t - 1); far = step(0, 1500, dy); 
    U = (x - cx) * (190 / dy) ** .55; Vv = 260 * np.log(dy / 190); calm = 1 - .72 * bell(y, yh + 984 / Z, 330 / Z); rip = (.50 * cloudy(U * .16 + .25 * Vv, Vv * 1.5, 15, 21) + .5 * cloudy(U * .22 - .12 * Vv, Vv * 2.6, 13, 22) + .4 * cloudy(U * .06, Vv * .5, 26, 25)) * step(1500, 200, dy * Z) ** .5
    ph = dy ** .70 * 1.75 + 2.6 * cloudy(U * .8, Vv, 60, 27) + 1.6 * cloudy(U * 1.8, Vv * 1.5, 26, 28); crest = (np.sin(ph) ** 2 * np.sin(ph + .5 * np.cos(ph))) * (.5 + 1.1 * step(-.25, .3, cloudy(U * .6, Vv * 1.2, 40, 29))) * step(200, 900, dy * Z) * calm * .8; grain = (.6 * cloudy(x, y * 1.4, 1.5, 24) + .4 * cloudy(x, y * 1.6, 3.6, 23)) * calm
    SP = .8 * cloudy(x, y * 1.25, 1.7, 83) + .7 * cloudy(x, y * 1.4, 4., 84) + .5 * cloudy(x, y * 1.6, 9., 85)
    mir_ = ramp(np.clip(dy * Z / 1620 + .035 * rip - .018 * crest, 0, 1), [(0, "#F6B268"), (.07, "#EA9358"), (.17, "#CE6F58"), (.32, "#A55062"), (.52, "#73395A"), (.75, "#4E2A4C"), (1, "#38203E")] if day else [(0, "#3E6484"), (.08, "#2F4F70"), (.25, "#22395A"), (.5, "#192B48"), (1, "#0E1A30")])
    sand = mir_ * (1 + .10 * rip + .14 * crest + .10 * grain + .26 * SP * step(20, 300, dy) * calm)[..., None]; dry = step(-.12, .22, cloudy(U * .28, Vv * .8, 30, 81) + .30 * cloudy(U * .9, Vv * 2.2, 14, 82) - .03) * step(40, 260, dy) * (1 - .55 * bell(y, yh + 984 / Z, 330 / Z)); sp = .8 * cloudy(x, y * 1.2, 1.7, 83) + .7 * cloudy(x, y * 1.3, 4., 84); sand = sand * (1 - .42 * dry)[..., None] + (dry * (1 + .9 * sp))[..., None] * mir_ * np.array([.40, .34, .30], F); path2 = bell(x - hx + dy * .08, 0, 70 + dy * .22) * np.exp(-dy / 300) * (.30 * step(-.12, .45, rip) + 1.1 * np.exp(-dy / 420) * step(.16, .50, cloudy(x, y * 1.4, 1.25, 86) + .25 * cloudy(x, y * 1.3, 2.2, 87) + .30 * rip)); sand += path2[..., None] * SUN * (.55 if day else .50)
    # its shade, and the light that comes through it
    el, az = math.radians(P["high"]), math.radians(P["side"]); a = -X * math.sin(az) - D * math.cos(az); b = (X * math.cos(az) - D * math.sin(az)) / R; q = (a * math.sin(el) - R * math.cos(el)) / R; r = np.hypot(b, q); wide = .02 + .06 * np.clip(a / 900, 0, 1)
    wob = .05 * cloudy(X, D * .4, 46, 31); soft_ = .34 + .40 * np.clip(a / 700, 0, 1); in_ = 1 - step(1 - soft_, 1 + soft_ * .6, r); gone = np.exp(-(np.clip(a, 0, 5000) / 800) ** 2)
    curve = q + .62 - .55 * b * b + wob; line = bell(curve, 0, .085) * step(.95, .10, np.abs(b)) + .45 * np.exp(-np.clip(curve, 0, 9) / .75) * step(-.12, .14, curve) * step(.95, .0, np.abs(b)); G = GLASS * SUN ** .35
    top = .30 + .70 * step(yb - 14, yb + 52, y); in_ = blur(in_ * gone * top, 9); gone = 1
    sand = sand * (1 - in_ * gone * .50)[..., None] + (in_ * gone * (.17 + 1.35 * line) * (1 + .5 * grain + .25 * rip))[..., None] * G * (1.15 if day else .62)
    # the last water: a thin edge of foam behind it
    e = y - shore + 3 * cloudy(x, 0 * y, 14, 41) + 1.5 * cloudy(x, 0 * y, 4, 47); wet = .80 * step(-34, -3, e + 5 * wave) + .20 * step(-2, 2, e); base = sea * (1 - wet[..., None]) + sand * wet[..., None]
    lace = np.exp(-(e / (1.25 + .5 * cloudy(x, 0 * y, 40, 48))) ** 2) * (.85 + .5 * cloudy(x, y, 6, 43)) + .35 * np.exp(-((e + 9 + 5 * cloudy(x, 0 * y, 50, 46)) / 1.1) ** 2) * step(-.15, .25, cloudy(x, 0 * y, 30, 49)) + .30 * np.exp(-((e - 15 - 8 * cloudy(x, 0 * y, 60, 44)) / 1.8) ** 2) * step(-.1, .3, cloudy(x, 0 * y, 40, 45)); shine = step(-1, 3, e) * np.exp(-np.clip(e, 0, 999) / 13)
    base = base * (1 - .30 * step(-1, 2, e) * np.exp(-np.clip(e, 0, 999) / 3.))[..., None] + (shine * .20)[..., None] * up(1.) + np.clip(lace, 0, 1)[..., None] * (SUN * .55 + .30) * (.80 if day else .30)
    img = np.where((y < yh)[..., None], sky, base); m = np.exp(-((y - yh) / 2.2) ** 2)[..., None]; img = img * (1 - m) + m * blur(img, 2 * k)
    # the float
    s = 2; n = int(R + 6); x0, y0 = int(cx) - n, int(cy) - n; yy, xx = np.mgrid[0:2 * n * k * s, 0:2 * n * k * s].astype(F); xx, yy = (xx + .5) / k / s + x0, (yy + .5) / k / s + y0; u, w_ = (xx - cx) / R, (yy - cy) / R / .985; e2 = u * u + w_ * w_; on = np.clip((1 - np.sqrt(e2)) * R * k * s + .5, 0, 1); e = np.minimum(np.sqrt(e2), .9995); nz = np.sqrt(1 - e * e)
    un = .020 * cloudy(xx, yy, 40, 51) + .008 * cloudy(xx, yy, 14, 52); K = 1. if day else .85; hz = .135 - .15 * u * u + un * .6; g = (w_ - hz) * (1 + .5 * e ** 4); lamp = u + .285; shore_ = -.105 + .03 * u + .012 * cloudy(xx, 0 * yy, 40, 61) + .045 * u * u
    back = ramp(np.clip(g, 0, 1), [(0, "#FFC982"), (.10, "#F4A45E"), (.30, "#D07A50"), (.55, "#935048"), (1, "#3A2440")] if day else [(0, "#5C88A8"), (.12, "#3C6484"), (.4, "#23405E"), (1, "#0C1830")]) + (np.exp(-np.hypot(lamp / .42, (g - .10) / .26)) * (.75 if day else .30))[..., None] * SUN
    above = ramp(np.clip(-g, 0, 1), [(0, "#F2AC66"), (.22, "#E08F5C"), (.45, "#C06C5C"), (.75, "#8C4A5C"), (1, "#4E2A48")] if day else [(0, "#426A8A"), (.3, "#2C4C6C"), (.7, "#1C3252"), (1, "#0F1C34")]) * (1 + .06 * cloudy(xx, yy * 3, 9, 63))[..., None]
    rip_ = cloudy(xx * .35, yy * 2.6, 3.2, 62); water = ramp(np.clip(-g / .12, 0, 1), [(0, "#7A5A62"), (.35, "#4C4458"), (1, "#5E4A5A")] if day else [(0, "#2A4A66"), (.4, "#132A44"), (1, "#1E3A54")]) * (1 + .5 * rip_)[..., None] + (bell(lamp, 0, .11 - g * .5) * step(-.05, .3, rip_) * (.9 if day else 1.1))[..., None] * SUN; px_ = 1.2 / R
    m = step(-px_, px_, g)[..., None]; sh = step(px_ * 1.4, -px_ * 1.4, g - shore_)[..., None]; back = back * m + (1 - m) * (water * (1 - sh) + (above + (bell(lamp, 0, .20) * np.exp(g / .3) * .35)[..., None] * SUN) * sh); back += (bell(g, shore_, .010) * (.8 + .5 * cloudy(xx, yy, 8, 64)) * (.50 if day else .22) + bell(g, .006, .010) * (.25 if day else .12))[..., None] * (SUN * .5 + .4)
    T = .42 + .55 * e ** 4 + 2.0 * step(.80, .985, e) + 1.2 * un * 4 + .10 * cloudy(xx * .7 + yy * .4, yy * .5, 22, 53); C = back * (1.25 if day else 1.6) * (GLASS * 1.04) ** T[..., None]; C += GLASS ** np.array([1.2, .9, 1.1]) * ((.07 if day else .085) * (1 - step(.80, 1, e)))[..., None]
    sx, sy = math.sin(math.radians(38)), -math.cos(math.radians(38)); d = u * sx + w_ * sy; o = -u * sy + w_ * sx                                                              # toward the lamp, and across
    fire = np.exp(-(((e - .80 - .05 * o) / .085) ** 2)) * np.clip(-d, 0, 1) ** 3; C += fire[..., None] * (GLASS ** .8 * .9 + SUN * .12) * .75 * K; C += (bell(e, .945, .020) * np.clip(-d, 0, 1) ** 1.5 * .5 + bell(e, .955, .018) * np.clip(d, 0, 1) ** 1.5 * .8)[..., None] * (GLASS ** .7 * .8 + SUN * .2) * K
    qx, qy = u + .285, w_ - .40; q = np.hypot(qx, qy); C += (1.9 * step(.040, .030, q) + .55 * np.exp(-q / .055) + .16 * np.exp(-q / .16) + .5 * np.exp(-np.abs(qx * .8 + qy * .6) / .006) * np.exp(-q / .07))[..., None] * (SUN * .55 + np.array([.45, .45, .40])) * (1 if day else .75)      # the lamp itself, small, in the ball
    C *= (1 - .62 * step(.965, .995, e))[..., None]
    # the seal where the pipe was, near the edge, seen from the side
    an = np.arctan2(w_, u) - math.radians(203); an = np.arctan2(np.sin(an), np.cos(an)); tr, ta = (e - .845) / .070, an * .86 / .150; q = np.hypot(tr, ta); seal = bell(q, 1, .20); C = C * (1 - .40 * step(1.05, .9, q) - .30 * seal * np.clip(tr * .9 + .2, 0, 1))[..., None] + (seal * np.clip(.35 - tr, 0, 1.3) * .34 + .10 * bell(q, .45, .2))[..., None] * (SUN * .5 + GLASS * .6) * K
    g = np.random.default_rng(5)
    for _ in range(26):
        a_, r_ = g.uniform(0, 6.3), .84 * math.sqrt(g.random()); z = g.uniform(1.1, 3.4) * (1.5 if g.random() < .12 else 1); px, py = cx + r_ * R * math.cos(a_), cy + r_ * R * math.sin(a_); q = np.hypot(xx - px, (yy - py) * g.uniform(.8, 1.1)) / z; i = np.clip((1.05 - q) * z * k + .5, 0, 1); tt = ((xx - px) * sx + (yy - py) * sy) / z; C = C * (1 - .30 * i * np.clip(-tt, 0, 1))[..., None] + (i * np.exp(-((q - .7) / .25) ** 2) * np.clip(tt, 0, 1) * .5)[..., None] * (SUN * .5 + .4) * K
    q = np.hypot((d - .82) / .020, o / .036); C += (1.5 * step(1.1, .8, q) + .22 * np.exp(-(((d - .80) / .045) ** 2 + (o / .34) ** 2)))[..., None] * (SUN * .4 + .6) * (1 if day else .8); left = np.exp(-((u + .86 * np.sqrt(np.clip(1 - w_ ** 2 * .9, 0, 1))) / .035) ** 2) * step(.60, .1, np.abs(w_ + .16)); C += left[..., None] * (rgb("#E9A27E") ** 2.2 if day else rgb("#86A8D0") ** 2.2) * (.26 if day else .20)
    # sunk into the sand: the front of the hollow hides its foot
    hr, hy = R * .56, 17.; foot = cy + R * .815 + hy * np.sqrt(np.clip(1 - ((xx - cx) / hr) ** 2, 0, 1)) + 1.4 * cloudy(xx, 0 * yy, 9, 71); on = on * np.clip((foot - yy) * k * s * .7 + .5, 0, 1)
    ball = np.dstack([C * on[..., None], on]); ball = ball.reshape(2 * n * k, s, 2 * n * k, s, 4).mean((1, 3))
    # it stands in a film of water: its picture upside down, the dark where it touches
    hgt = 2 * n * k; j = np.arange(h); ground = (yb * k); img0 = img; mir = np.zeros((h, w, 4), F); a0, b0 = x0 * k, y0 * k
    for row in range(int(ground), min(h, int(ground + 2 * R * k * 1.15))):
        src = int(ground - (row - ground) / 1.15) - b0
        if 0 <= src < hgt: mir[row, a0:a0 + hgt] = ball[src]
    mir = blur(mir, 2.5 * k) * .5 + blur(mir, 8 * k) * .5; fall = np.exp(-np.clip(y - yb, 0, 999) / 95) * .55 * (1 + .5 * rip); m = np.clip(mir[..., 3] * fall, 0, 1)[..., None]; img = img * (1 - m * .8) + mir[..., :3] * fall[..., None] * .8
    fy = cy + R * .815; z = np.hypot((x - cx) / (R * .56), (y - fy) / 17); pool_ = step(1.72, 1.40, z + .10 * cloudy(x, y, 30, 72)) * step(fy - 9, fy + 3, y); img = img * (1 - pool_[..., None] * .55) + pool_[..., None] * .55 * up(.5) * .75; img *= (1 - .78 * np.exp(-((z - 1.02) / .11) ** 2) * step(fy - 6, fy + 5, y) - .25 * step(2.9, 1.4, z))[..., None]; ring_ = step(2.15, 1.45, z + .28 * cloudy(x, y, 17, 74)) * step(1.00, 1.05, z) * step(fy - 5, fy + 3, y); lit_ = np.exp(-((z - 1.42 - .22 * cloudy(x, y, 17, 74)) / .16) ** 2) * step(-.55, .75, (x - cx) / R); img = img * (1 - ring_[..., None] * .86) + ring_[..., None] * .86 * (np.array([.105, .046, .046], F) if day else np.array([.020, .030, .052], F)) * (1 + .9 * sp + 2.6 * lit_)[..., None]
    al = ball[..., 3:]; img[b0:b0 + hgt, a0:a0 + hgt] = img[b0:b0 + hgt, a0:a0 + hgt] * (1 - al) + ball[..., :3]
    halo = blur(np.clip(img - .60, 0, 2), 16 * k); img = img + halo * .45
    body = np.zeros((h, w), F); body[b0:b0 + hgt, a0:a0 + hgt] = al[..., 0]; return fine(1 - np.exp(-img * 1.12), .006), body, np.clip(.20 + .55 * body + .15 * step(yh, H, y), 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Long Way Round", "about": "A glass float has come ashore after years at sea. The evening shines through it, and at night the moon.", "added": "2026-12-29", "tags": ["sea", "beach", "glass", "float", "evening", "green", "rose", "gold", "calm", "day and night"]}, paint, {"tall": .2321, "wide": .2979}, over=1, jobs=2, quality=92)
