"""Before the Tide: one small sandcastle on an empty beach; the first thin wave has just come up beside it. By day low sun from the left, by night the moon from there, and a small light in the window. The castle is packed with sandcut.py. Needs numpy and Pillow."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / "tools" / d) for d in ("styles", ".")]
from two import both, fine
from sandcut import *
from porcelain import cells

HZ, FOOT, CX, SIZE = 155., 225.5, 135., .79        # the beach, in units: horizon; foot of the castle; its middle; its size against the drawing
# Two windows on the same beach. dots: of the picture to a unit; at: the upper left corner; sky and ground: where their colors change
VIEW = {"tall": dict(size=(1082, 2342), dots=4., at=(0, 0), sky=(0, 90, 138, HZ), ground=(200, 262, 330, 430, 585)), "wide": dict(size=(2200, 1400), dots=4.6, at=(-238, 79), sky=(79, 118, 143, HZ), ground=(200, 236, 258, 292, 383))}
LOOK = {"day": dict(top="#174A78", mid="#22628F", low="#3E7390", sea="#0F4C70", deep="#0B3558", film="#5F96AC", sand="#A09078", wet="#836C4C", foam=(1.02, .98, .92), sun=(1.60, 1.42, 1.10), sky=(.17, .20, .34), warm=(.10, .07, .04), shade=.62, gloss=.42, pale=0., pool=.66),
        "night": dict(top="#0A1530", mid="#122448", low="#2E4C78", sea="#0C2140", deep="#081730", film="#3C5F8E", sand="#4A4A52", wet="#2C3040", foam=(.40, .50, .68), sun=(.40, .345, .345), sky=(.040, .047, .075), warm=(.02, .015, .01), shade=.55, gloss=.60, pale=.12, pool=.80)}


def castle(L):
    """Turned out of buckets, then cut with a knife."""
    s = Sand(w=146, h=134, k=9, o=8); s.sun, s.sky, s.warm, s.pale = L["sun"], L["sky"], L["warm"], L["pale"]; s.big = 0
    def tower(x, r0, r1, y0, y1, n, z, chew=()):
        s.pack(arc(x, y0, r0, 0, 355, 1.8, 60), z + 2, lean=(0, .8)); s.pack(joined([(x - r0, y0), (x + r0, y0)], arc(x, y1, r1, 0, 180, r1 * .20)), z, tube=(x, r0, y0, r1, y1), chew=chew); w = 2 * r0 / (2 * n - 1)
        for i in range(n): a = x - r0 + 2 * i * w; b = .9 * math.sin(math.pi * (i + .3) / (n - .4)); s.pack(rr(a, y0 - 5.6 + b, a + w, y0 + 1.5 + b, .5), z + .6, tube=(x, r0, y0, r1, y1))
        s.line([(x - r0, y0 + 3.6), (x, y0 + 4.8), (x + r0, y0 + 3.6)], 1.5, 1.2, .55)
    s.stone(rr(63.6, 9, 65.4, 34, .6), "#8A6238", 5, 1, 0); s.paper("M65 9.5C71 7 76 13 86 11.5C82 15 81 17 84 21.5C76 23 71 18 65 21Z", RED, 6, (65, 14, 12, 13, .9))
    tower(64.5, 13.5, 16.5, 33, 82, 4, 2); s.carve("M60.6 55L60.6 47C60.6 42 68.4 42 68.4 47L68.4 55Z", 9); s.pack(rr(58.8, 55, 70.2, 57.4, .4), 17)
    s.pack(rr(28, 78, 98, 107, .5), 8, rough=.05); tower(22, 13, 17, 60, 109, 4, 6, [(11, 57, 5)]); tower(105, 12, 16, 66, 109, 4, 6); s.carve(rr(20.2, 73, 23.8, 82, 1.2), 8); s.carve(rr(103.4, 78, 106.6, 86, 1.2), 8)
    for i in range(6): s.pack(rr(36.6 + 9.9 * i, 72.6, 41.6 + 9.9 * i, 79.5, .4), 8)
    s.line([(39, 82.6), (90, 82.6)], 1.5, 1.2, .55); s.pack("M52 112L52 97C52 82 77 82 77 97L77 108Z".replace("M52 112", "M52 108"), 11); s.carve("M55.6 109L55.6 98C55.6 87 73.4 87 73.4 98L73.4 109Z", 11)
    for x, y, a in ((45, 95, 0), (84, 95, 0)): s.shell(x, y, 3.6, 8, a, 7)
    t = np.linspace(2, 126, 120); y = 108.5 - 1.6 * np.exp(-((t - 22) / 14) ** 2) - 1.6 * np.exp(-((t - 104) / 14) ** 2) + .8 * np.sin(t * .9) * np.exp(-((t - 64) / 50) ** 2); y = y + 2.2 * np.exp(-((t - 64) / 26) ** 2) * -1 + 2.2; s.pack(joined(np.stack([t, y], 1), arc(64, 110, 62, 0, 180, 5.5)), 13, low=11, edge=1., rough=.35, lean=(0, .8)); s.loose(3, 50, 113, 16, (.5, 1.4)); s.loose(78, 125, 113, 16, (.5, 1.4), no=2)
    C, A, _ = s.finish(); w, h = round(s.W / 9 * SIZE * k), round(s.H / 9 * SIZE * k); q = np.dstack([lin_(C) * A[..., None], A]); q = np.stack([np.asarray(Image.fromarray(q[..., i].astype(F)).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); return np.clip(q, 0, 2), (lambda x, y: (CX + (x - 64) * SIZE, FOOT + (y - 109) * SIZE)), 8 * SIZE


lin_ = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def blur(a, sx, sy=None):
    for ax, r in ((1, sx), (0, sx if sy is None else sy)):
        r = r * k; i = np.arange(-int(3 * r) - 1, int(3 * r) + 2); g = np.exp(-(i / r) ** 2 / 2); g /= g.sum(); m = len(i) // 2; b = np.moveaxis(a, ax, 0); p = np.pad(b, [(m, m)] + [(0, 0)] * (b.ndim - 1), mode="edge"); n = p.shape[0] + len(g) - 1; b = np.fft.irfft(np.fft.rfft(p, n, axis=0) * np.fft.rfft(g, n).reshape((-1,) + (1,) * (b.ndim - 1)), n, axis=0)[2 * m:][:b.shape[0]]; a = np.moveaxis(b, 0, ax).astype(F)
    return a


def paint(name, light, over):
    global k
    V = VIEW[name]; night = light == 3; L = {a: lin(b) if isinstance(b, str) else b for a, b in LOOK["night" if night else "day"].items()}; ox, oy = V["at"]; k = V["dots"] * over; w, h = (round(q * over) for q in V["size"]); yy, xx = np.mgrid[0:h, 0:w].astype(F); X, Y = (xx + .5) / k + ox, (yy + .5) / k + oy; low = oy + h / k
    ramp = lambda v, xs, cs: np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F); mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
    haze = L["mid"] * .35 + L["low"] * .65; pic = ramp(Y, V["sky"], (L["top"], L["mid"], L["mid"] * .6 + haze * .4, haze)); pic *= (1 + .05 * cloudy(X, Y * 3, 90, 3))[..., None]
    v = np.clip(Y - HZ, .25, None); gx, gz = (X - 135) * 91 / v, 91 * 91 / v                                     # the ground, seen from the height of the horizon: across, and how far away
    # sea: long low swells, each with a light back and a dark face
    n = cloudy(gx, gz * 2.2, 60, 11) + .5 * cloudy(gx, gz * 3, 24, 12); sw = np.sin(gz / 13. + 2.2 * n + gx / 90.); ruf = cloudy(gx, gz * 4, 9, 13) + .6 * cloudy(gx, gz * 5, 3.6, 14); far = step(4, 40, v)
    sea = ramp(v, (0, 3, 13, 27, 44, 60), (haze, haze * .97, L["sea"] * .55 + haze * .45, L["sea"] * .7 + L["deep"] * .3, L["sea"], L["sea"] * .8 + L["film"] * .2)); side = np.clip(np.gradient(blur(ruf + .5 * sw, .35), 1 / k, axis=1) * np.clip(v / 30, .3, 2), -1, 1); sea = sea * (1 + (.20 * sw + .30 * ruf + .34 * side) * step(2, 30, v))[..., None]
    # sand: damp, darker where the water has just been, quiet toward the foot of the picture
    rip = cloudy(gx + 14 * cloudy(gx, gz, 40, 21), gz * 3.4, 13, 22) + .5 * cloudy(gx, gz, 34, 23); near_ = np.clip(v / 110, .35, 3.2); gr = blur(np.random.default_rng(5).standard_normal(X.shape).astype(F), .12); gr = gr / gr.std() * .16 * np.clip(near_, 0, 1.4) + .5 * cloudy(X, Y, 1.1, 25)
    dune = .9 * np.sin(gz * .92 + 3.2 * cloudy(gx, gz * .8, 30, 26) + 1.6 * cloudy(gx, gz, 9, 27) + gx * .05) * step(-.25, .3, cloudy(gx, gz * 1.4, 46, 28) + .1) * step(70, 130, v) + 1.4 * cloudy(gx, gz * 1.5, 12, 29); dy_, dx_ = np.gradient(dune * near_, 1 / k); slope = np.clip((dx_ * .75 + dy_ * .65), -1.2, 1.2); sand = ramp(Y, V["ground"], (L["wet"] * 1.25, L["wet"], L["wet"] * .85, L["wet"] * .74, L["wet"] * .58)); sand = sand * (1 + .08 * rip + .20 * gr + .42 * slope)[..., None]
    # how far the wave has come
    run = 208 + 19 * np.exp(-((X - 24) / 37.) ** 2) + 8 * np.exp(-((X - 262) / 38.) ** 2) - 11 * np.exp(-((X + 62) / 34.) ** 2) + 15 * np.exp(-((X + 158) / 52.) ** 2) + 1.8 * np.sin(X / 13. + .8) + 1.2 * np.sin(X / 5.7) + 2. * cloudy(X, X * 0, 9, 31); e = run - Y; old = 250 + 5 * np.sin((X + 30) / 44.) + 2 * np.sin(X / 15.) - Y
    wetness = step(-14, 5, old + 9 * rip); pools = np.clip(.46 + 1.1 * cloudy(gx + 10 * cloudy(gx, gz, 30, 72), gz * 1.9, 44, 71) + .3 * rip, .32, .95); shine = np.maximum(wetness * (.55 + .45 * np.exp(-np.clip(-e, 0, 99) / 14.)), pools * L["pool"]); mirror = ramp(v, (45, 95, 170, 330), (L["film"], L["film"] * .55 + L["mid"] * .45, L["mid"], L["top"])); sand = mix(sand, mirror, np.clip(L["gloss"] * shine * (1 + .5 * rip), 0, .8))
    film = step(0, 1.2, e); body = mix(sand * .72, L["film"], np.clip(.40 + .015 * e, 0, .75)); body *= (1 + .16 * ruf)[..., None]; water = mix(body, sea, np.maximum(step(14, 46, .15 * e + .85 * (213 - Y)), step(40, 15, v)))
    pic = mix(pic, mix(sand * (1 - .38 * np.exp(-(np.clip(-e, 0, 9) / 1.3) ** 2) * (1 - film))[..., None], water, film), step(-.15, .15, Y - HZ))
    # lace of foam: thick at the rim, then a net with holes that grow, then single threads
    a_, who, mid = cells(gx + 7 * cloudy(gx, gz, 11, 41) + 2.6 * cloudy(gx, gz, 3.4, 47), gz * 1.0 + 7 * cloudy(gx, gz, 11, 42) + 2.6 * cloudy(gx, gz, 3.4, 48), 7., 5); b_, _, _ = cells(gx + 3 * cloudy(gx, gz, 6, 43) + cloudy(gx, gz, 1.4, 49), gz + cloudy(gx, gz, 1.4, 53), 2.7, 9); a_ = blur(a_, .28, .22); b_ = blur(b_, .16, .12); patch = step(-.18, .22, cloudy(gx, gz * 1.6, 30, 44) + .35 * np.exp(-e / 9.)); th = np.clip(3.0 * np.exp(-e / 5.) + .75 * np.exp(-e / 14.), 0, 9); lace = np.maximum(step(th + .5, th * .45, a_), .75 * step(.9 * th + .25, .3 * th, b_) * np.exp(-e / 8.)) * patch * step(30, 6, e) * (.72 + .8 * cloudy(gx, gz, 2.2, 46)); rim = np.exp(-((e - 1.0) / .75) ** 2) * (.80 + .5 * cloudy(X, Y, 4, 45)); foam = np.clip(np.maximum(lace, rim), 0, 1) * film * step(16, 32, v)
    crest = 0
    for y0, wd, no in ((181, .9, 1), (195, 1.4, 2)):                                                       # two small waves behind it
        u = Y - (y0 + 3.4 * np.sin(X / 47. + no * 2.1) + 1.2 * np.sin(X / 13. + no)); on = step(-.10, .22, cloudy(X, X * 0 + no, 38, 50 + no)); crest = np.maximum(crest, on * np.where(u > 0, step(.5, .1, u), np.exp(u / (1.9 * wd))) * step(-.32, .12, cloudy(gx, gz * 2, 4, 52) + .5 * cloudy(gx, gz * 2, 1.7, 54) + .55 * np.exp(-np.abs(u) / (.6 * wd)) - .12)); pic = pic * (1 - .35 * np.exp(-((u - 2.6 * wd) / (1.6 * wd)) ** 2) * (Y > HZ))[..., None]
    foam = np.maximum(foam, blur(np.clip(crest, 0, 1), .22, .14)); high = blur(foam, .32); up = np.clip((np.gradient(high, 1 / k, axis=1) * .8 + np.gradient(high, 1 / k, axis=0) * .5) * 1.1, -1, 1); light = np.array(L["foam"], F) * (.74 + .24 * high + .34 * up)[..., None]; n_ = round(.8 * k); under = np.zeros_like(foam); under[n_:, n_:] = blur(foam, .35)[:-n_, :-n_]; pic = pic * (1 - .34 * np.clip(under - foam, 0, 1))[..., None]
    q, at, off = castle(L); ph, pw = q.shape[:2]; x0, y0 = [int(round(z * k)) for z in np.array(at(0, 0)) - off - (ox, oy)]; full = np.zeros((h, w, 4), F); full[y0:y0 + ph, max(x0, 0):x0 + pw] = q[:, max(-x0, 0):][:, :w]; A = np.clip(full[..., 3], 0, 1)
    # its shadow on the ground: away from the sun, to the right and back, softer the farther it falls
    D = FOOT - HZ; zz = D * (D / np.clip(Y - HZ, 20, None) - 1) * 1.6; hgt = np.clip(zz, 0, None) * .95; sx, sy = CX + (X - CX) * D / np.clip(Y - HZ, 20, None) - hgt * 1.15, FOOT - 1.5 - hgt; iu, iv = np.clip(((sx - ox) * k).astype(int), 0, w - 1), np.clip(((sy - oy) * k).astype(int), 0, h - 1); sh = A[iv, iu] * (sx > ox) * (sx < ox + w / k) * (Y > HZ + 30) * (Y < FOOT + .5); sh = np.where(hgt < 25, blur(sh, .5), blur(sh, 1.6)); near = blur(A * (Y > FOOT - 6), 5, 1.4); cast = np.clip(L["shade"] * sh + .55 * near * (Y > FOOT - 4), 0, .85); tint = np.array([.10, .12, .20], F) if not night else np.array([.05, .07, .12], F)
    pic = mix(pic, light, np.clip(foam, 0, 1)); pic = pic * (1 - cast[..., None] * (1 - tint))
    # and its picture in the wet sand
    iy = np.clip(((2 * (FOOT + 2.6) - Y - oy) * k).astype(int), 0, h - 1); xs = np.clip(((X + 1.3 * rip - ox) * k).astype(int), 0, w - 1); re = full[iy, xs] * (Y > FOOT)[..., None]; re = blur(re, .5, 1.6); down = np.clip(Y - FOOT, 0, None); m = np.clip(.62 * shine * np.exp(-down / 38.) * (1 - .8 * foam), 0, 1); pic = pic * (1 - (re[..., 3] * m)[..., None]) + re[..., :3] * m[..., None] * .75
    pic = pic * (1 - A[..., None]) + full[..., :3]
    foot = 0 * step(-1.2, .6, Y - (FOOT + 1.0 + 1.0 * np.sin(X / 4.) + 2.5 * cloudy(X, X * 0, 6, 61))) * step(118, 60, X) * film; pic = mix(pic, mix(body, light, np.clip(np.maximum(foam, .85 * foot * (Y < FOOT + 3.4)), 0, 1)), foot * step(-.3, .3, e) * (A > .2))        # the water stands a finger deep at its left foot
    if night:
        moon = np.exp(-((X - 60) / (17 + .16 * v)) ** 2); glit = np.clip(.45 + 2.2 * ruf + .5 * sw, 0, 2.4); pic = pic + (moon * np.where(e > 0, glit * step(2, 26, v) * .85, 0) * .16 * (1 - A) * (Y > HZ))[..., None] * lin("#CFE0FF") + (moon * shine * (e <= 0) * np.exp(-down / 46.) * .17 * (1 + 1.4 * rip) * (1 - A))[..., None] * lin("#CFE0FF")
        cx, cy = at(64.5, 49.5); win = np.zeros_like(X); a, b = at(60.9, 42.6), at(68.1, 55); r = (b[0] - a[0]) / 2; inside = (np.abs(X - cx) < r) & (Y < b[1]) & (Y > a[1]) & ((Y > a[1] + r) | (np.hypot(X - cx, Y - a[1] - r) < r)); win = blur(inside.astype(F), .12); d = np.hypot(X - cx, Y - cy)
        warm = lin("#FFB04A"); pic = mix(pic, warm * (.72 + .30 * np.exp(-((Y - b[1] + 2) / 3.) ** 2))[..., None], win); fall = np.exp(-(((X - cx) / (6.5 + .32 * np.clip(Y - cy, 0, 99))) ** 2)) * np.exp(-np.clip(Y - cy, 0, 99) / 17.) * step(cy - 5, cy + 1, Y); spill = (.42 * np.exp(-(d / 6.) ** 2) + .20 * np.exp(-d / 9.) + .42 * fall) * A; pic = pic + spill[..., None] * warm * np.clip(pic * 5.5, .15, 1.2) + (np.exp(-d / 8.) * .05 * (1 - A))[..., None] * warm; pic = pic + (np.exp(-((X - cx) / 27.) ** 2 - ((Y - FOOT - 13) / 9.) ** 2) * (Y > FOOT + 1) * (1 - A) * (.13 + .05 * rip + .02 * gr))[..., None] * warm; ry = 2 * FOOT - cy; pic = pic + (np.exp(-((X - cx) / 3.2) ** 2 - ((Y - ry) / 13.) ** 2) * shine * .16 * (1 + 2 * rip) * (1 - A))[..., None] * warm
    pic = pic / (1 + .08 * pic.max(-1, keepdims=True) ** 2); far_ = np.clip(.08 + .80 * np.clip(v, 0, None) / (low - HZ), 0, 1) * (Y > HZ); return fine(np.clip(pic, 0, 1), .009), np.zeros((h, w), F), np.clip(far_ * (1 - A) + (.10 + .80 * (FOOT - HZ) / (low - HZ)) * A + .04 * (Y <= HZ) * (1 - A), 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Before the Tide", "about": "A small sandcastle with a red flag. The first thin wave has just reached it, and at night a light is on inside.", "added": "2026-12-29", "tags": ["sandcastle", "beach", "sea", "waves", "sand", "flag", "summer", "calm", "day and night"]}, paint, {"tall": .225, "wide": .19}, over=1.5, jobs=2, quality=95)
