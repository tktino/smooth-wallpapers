"""One Gold Seam: a plain ink blue bowl on a dark table, broken once and mended with lacquer and gold. By day light comes from a window at the left, by night from a low lamp; the seam is the brightest thing in the picture. Drawn with porcelain.py. Needs numpy and Pillow."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / "tools" / d) for d in ("styles", ".")]
from two import *
from porcelain import Ware, cloudy, lin, step, bell, SUN

SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}
TILT = math.radians(14); CO, SI = math.cos(TILT), math.sin(TILT); R, HIGH, FOOT = 32., 28., 12.5
PLACE = {"tall": dict(unit=108, at=(55, 93.7), z=.905, back=85, pane=(.60, .60, (6, 32), (37, 63), (68, 96)), boards=(139, 206)), "wide": dict(unit=200, at=(161.5, 58.5), z=.99, back=48, boards=(91, 116), pane=(.27, .27, (-6, 17), (21, 45), (49, 70)))}
TALLS = np.linspace(0, HIGH, 900)


def wall_(h):
    """How wide the bowl is, by height: a foot ring, then a full round body, a hair wider at the lip."""
    u = np.clip((h - 2.4) / (HIGH - 2.4), 0, 1); return np.where(h < 2.2, FOOT - .10 * h, 13.2 + (R - 13.2) * np.sin(u ** .80 * np.pi / 2) ** .92 ) + .5 * step(.86, 1., u)


def bowl(xx, yy):
    """For each spot: which part of the bowl one sees there, how high up it lies and which way it faces. Units of the bowl, its foot at 0, 0."""
    xs = xx[0]; n = xx.shape; h_out, h_in, z_in = np.full(n, -1., F), np.full(n, -1., F), np.zeros(n, F); r = wall_(TALLS); down = TALLS[::-1]; rd = r[::-1]
    for i, x in enumerate(xs):
        if abs(x) >= R + .5: continue
        ys = yy[:, i]
        ok = rd > abs(x); hh = down[ok]; e = np.maximum.accumulate(-hh * CO + np.sqrt(rd[ok] ** 2 - x * x) * SI)
        if len(hh) > 2: q = np.interp(ys, e, hh, left=-1, right=-1); h_out[:, i] = q
        ri = R + .5 - .95
        if abs(x) < ri:
            zz = np.linspace(-math.sqrt(ri * ri - x * x), math.sqrt(ri * ri - x * x), 400); hi = np.interp(np.hypot(x, zz) + .95, r[60:], TALLS[60:]); hi = np.maximum(hi, 3.4); e = np.maximum.accumulate(-hi * CO + zz * SI); m = ys < -HIGH * CO + zz[-1] * SI; q = np.interp(ys, e, zz, left=99, right=99); q[~m] = 99; z_in[:, i] = q; h_in[:, i] = np.where(q < 98, np.interp(q, zz, hi), -1)
    d = np.gradient(wall_(TALLS), TALLS); d = np.convolve(np.pad(d, 12, mode="edge"), np.ones(25) / 25, "valid"); return h_out, h_in, z_in, d


def on_bowl(*q):
    """Spots given by the angle round the bowl (0 is in front) and the height, as seen."""
    q = np.array(q, float); t = np.linspace(0, len(q) - 1, 40); a, h = np.radians(np.interp(t, range(len(q)), q[:, 0])), np.interp(t, range(len(q)), q[:, 1]); r = wall_(h); return np.stack([r * np.sin(a), -h * CO + r * np.cos(a) * SI], 1)


def paint(name, light, over):
    P = PLACE[name]; W, H = SIZE[name]; k = W / P["unit"] * over; hh, ww = round(H * over), round(W * over); day = light == 1; w, h = P["unit"], H * over / k; X, Y = P["at"]; Z = P["z"]; T = P["back"]
    s = Ware(w=w, h=h, k=k, o=0); yy, xx = np.mgrid[0:s.H, 0:s.W].astype(F); xx, yy = (xx + .5) / k, (yy + .5) / k; c3 = lambda v: v[..., None]
    # the wall, and the light of the window on it
    C = lin("#64533F" if day else "#241C1E") * c3(1 + .05 * cloudy(xx, yy, 40, 1) + .03 * cloudy(xx, yy, 7, 2) + .02 * cloudy(xx, yy, .8, 3)); C = C * c3(.68 + .60 * step(0, T, yy))
    if day:
        u, v = xx - w * P["pane"][0], yy - .30 * (xx - w * P["pane"][1]); pane = sum(step(a - 3, a + 3, u) * step(b + 3, b - 3, u) for a, b in ((-23, -2), (3, 24))) * sum(step(a - 3, a + 3, v) * step(b + 3, b - 3, v) for a, b in P["pane"][2:]) * step(4, .47 * T, yy); C = C * c3(1 + .46 * pane) + c3(.012 * pane) * np.array([1., .72, .42], F)
        C = C * c3(1 - .38 * step(w * .15, w * 1.15, xx) * (1 - pane))
    else:
        g = np.exp(-np.hypot((xx + w * .02) / 58, (yy - T + 2) / 34) ** 1.25); C = C + c3(.115 * g) * np.array([1., .47, .15], F)
    # the table: long dark boards, the grain runs along them and grows broader toward us
    d = np.clip(yy - T, 0, None); far = 34 / (d + 34); gx, gy = (xx - w * .5) * far, 90 * (1 - far)
    grain = .55 * cloudy(gx * .10, gy * 1.4, 1.5, 11) + .35 * cloudy(gx * .05, gy * 2.4, 1.0, 12) + .5 * cloudy(gx * .16, gy * .5, 3.2, 13); tone = np.interp(d / (h - T), [0, .12, .35, 1], [1.5, 1.25, .92, .62]); board = np.zeros_like(yy)
    for b in P["boards"]: tone = tone * (1 + .05 * np.sign(yy - b)); board = np.maximum(board, np.exp(-((yy - b - .5 * cloudy(xx, yy, 30, 17)) / .34) ** 2))
    M = lin("#5A3826" if day else "#38211A") * c3(tone * (1 + .30 * grain * (.45 + .55 * far) + .16 * (.3 + .7 * far) * np.clip(cloudy(gx * .035, gy * 3.2, .9, 15), -1.5, 1.5)) * (1 - .55 * board)); M = M * (np.array([1., 1., 1.], F) + c3(.10 * cloudy(gx * .1, gy, 6, 14)) * np.array([.4, 0, -.5], F))
    if day: q = np.exp(-((xx - w * .22 - .8 * (yy - T)) / 30) ** 2) * np.exp(-d / 26); M = M * c3(1 + .85 * q) + c3(.030 * q) * np.array([1., .82, .6], F)
    else: q = np.exp(-np.hypot((xx - w * .06) / 52, (yy - T - 6) / 24) ** 1.3); M = M * c3(1 + 2.6 * q) + c3(.035 * q) * np.array([1., .5, .17], F)
    m = step(-.25, .25, yy - T); edge = np.exp(-((yy - T - .5) / .55) ** 2) * m; M = M * c3(1 + .55 * edge); C = C * c3(1 - .45 * np.exp(-np.clip(T - yy, 0, None) / 3.)); C = C * c3(1 - m) + M * c3(m)
    # the shadow of the bowl, on the table and up the wall
    x, y = (xx - X) / Z, (yy - Y) / Z; e_ = lambda cx, cy, rx, ry, p: np.exp(-np.hypot((x - cx) / rx, (y - cy) / ry) ** p); wide_ = e_(18, 1.2, 35, 6.6, 2.2); near = e_(4, 1., 19, 5., 3.); touch = np.clip(1.25 * e_(.35, .40, FOOT + 1.5, FOOT * SI + 1.25, 12), 0, 1)                 # soft and wide away from the light, closer, and the dark line of touch
    C = C * c3(1 - m * .62 * wide_) * c3(1 - m * .56 * near) * c3(1 - m * .93 * s.soft(touch, .22))
    # the bowl
    y0 = y; y = y + (.15 * np.sin(.105 * x + 1.) + .05 * np.sin(.27 * x + 2.2)) * step(-10, -HIGH * CO + 4, y)          # the lip is not quite even
    ho, hi, zi, slope = bowl(x, y); on_o, on_i = ho >= 0, hi >= 0; inside = (x / (R - .45)) ** 2 + ((y + HIGH * CO) / ((R - .45) * SI)) ** 2 < 1; lip = ((x / (R + .5)) ** 2 + ((y + HIGH * CO) / ((R + .5) * SI)) ** 2 < 1) & ~inside; body = on_o | inside | lip; on_i &= inside
    r = wall_(np.clip(ho, 0, HIGH)); z = np.sqrt(np.maximum(r * r - x * x, 0)); sl = np.interp(ho, TALLS, slope); q = np.sqrt(1 + sl * sl); nx, nh, nz = x / r / q, -sl / q, z / r / q
    ri = np.hypot(x, zi) + .01; sl = np.interp(hi, TALLS, slope) ; q = np.sqrt(1 + sl * sl); flat = hi < 3.6; ix, ih, iz = np.where(flat, 0, -x / ri / q), np.where(flat, 1, sl / q), np.where(flat, 0, -zi / ri / q)
    nx, nh, nz = [np.where(inside, a, np.where(lip, b, c)) for a, b, c in ((ix, 0., nx), (ih, 1., nh), (iz, 0., nz))]; n = np.stack([nx, -(nh * CO - nz * SI), nh * SI + nz * CO], -1); n = n + .012 * np.stack([cloudy(xx, yy, 9, 21), cloudy(xx, yy, 9, 22), 0 * xx], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True))
    L = np.array([-.72, -.42, .55] if day else [-.86, -.10, .50], F); L /= np.sqrt((L * L).sum()); f = n @ L; t = np.clip(.42 + .58 * f, 0, 1); one, two, deep = lin("#6E9BDA"), lin("#1D4690"), lin("#081845"); B = deep + (two - deep) * c3(step(.12, .72, t)) + (one - two) * c3(.42 * step(.66, 1.05, t)); B = B * c3(1 + .08 * cloudy(xx, yy, 12, 31) + .05 * cloudy(xx, yy, 2.2, 32))
    high = np.where(inside, hi, ho); pool = np.exp(-((ho - 4.6) / 2.2) ** 2) * ~inside; B = B * c3(1 - .45 * pool); B = B * c3(np.where(inside, .42 + .58 * step(4, HIGH, hi) * (.65 + .35 * step(-20, 25, x)), 1))
    a_ = np.arctan2((y + HIGH * CO) / SI, x); turn = lambda z, no: cloudy(np.cos(a_) * R / z, np.sin(a_) * R / z, 1., no); worn = np.clip(.40 + 1.15 * turn(9, 41) + .55 * turn(3., 42), 0, 1.3)          # how far the lip is worn, all the way round
    fine_ = 1 + .10 * cloudy(xx, yy, .5, 43); sand = lin("#D9AE7E") * c3((.42 + .72 * t) * fine_); out_ = np.where(inside, HIGH - hi, np.where(lip, 0, HIGH - ho)); reach = .15 + .95 * worn; q = np.clip(worn * 2.2, 0, 1) * np.where(lip, .92, step(reach * 1.25, reach * .25, out_) * np.where(inside, .55, .85)); pale = np.exp(-(out_ / (1.1 + .7 * worn)) ** 2) * .45
    B = B * c3(1 - pale) + lin("#7E9CC4") * c3(pale * (.45 + .6 * t)); B = B * c3(1 - q) + sand * c3(q)
    soft_ = np.stack([s.soft(np.clip(B[..., j] * 2, 0, 1), .22) / 2 for j in range(3)], -1); rim_ = np.clip(s.soft(lip.astype(F), .30) * 1.4, 0, 1); B = B * c3(1 - .55 * rim_) + soft_ * c3(.55 * rim_)             # and worn round
    foot = step(2.5, 2.1, ho) * on_o * ~inside * ~lip; clay = lin("#A88662") * c3((1 - .45 * step(1.1, 0, ho)) * (.25 + .75 * t) * (1 + .12 * cloudy(xx, yy, .5, 33))); B = B * c3(1 - foot) + clay * c3(foot)
    rx, ry, rz = 2 * n[..., 2] * n[..., 0], 2 * n[..., 2] * n[..., 1], 2 * n[..., 2] ** 2 - 1; gl = (1 - foot) * ~lip * (inside | (ho > 3.2))
    if day: u, v = (rx + .54) / .14, (ry - .34) / .13; w_ = step(1.2, .8, np.abs(u)) * step(1.2, .8, np.abs(v)) * (1 - .75 * bell(u, .0, .12)) * ~inside; w_ = s.soft(w_ * gl, .28) + .10 * inside * np.exp(-(((x - 19) / 7) ** 2 + ((y + HIGH) / 2.6) ** 2)); B = B + c3(w_ * .55 + .07 * gl * np.exp(-((rx + .75) ** 2 + (ry + .1) ** 2) / .18)) * lin("#FFF4E2")
    else: w_ = np.exp(-(((rx + .56) / .09) ** 2 + ((ry - .34) / .10) ** 2)) * ~inside + .16 * inside * np.exp(-(((x - 19) / 7) ** 2 + ((y + HIGH) / 2.6) ** 2)); B = B + c3((w_ * .60 + .08 * np.exp(-((rx + .8) ** 2 + ry ** 2) / .16)) * gl) * lin("#FFC27A")
    rim = np.clip(1 - n[..., 2], 0, 1) ** 2.4; B = B + c3(rim * gl * .10 * step(-.1, .8, ry)) * lin("#D08A58") + c3(rim * gl * .06) * lin("#C8D6EA"); 
    if not day: B = B * (.20 * np.array([1., .92, .95], F) + c3(.55 * np.clip(f, 0, 1) ** 1.2) * np.array([1.1, .82, .62], F))
    a = np.clip(s.soft(body.astype(F), .05) * 2 - 1, 0, 1); s.C = np.maximum(C * c3(1 - a) + B * c3(a), 0).astype(F); s.now = (body & ~inside & ~lip & (ho > 2.4)).astype(F); s.now = s.soft(s.now, .05); s.G = np.stack([-n[..., 0] / np.maximum(n[..., 2], .3), -n[..., 1] / np.maximum(n[..., 2], .3)], -1).astype(F) * .5; keep = s.C.copy()
    # one break: it starts at the lip, where a small piece is lost, and forks
    at = lambda *q: on_bowl(*q) * Z + (X, Y); s.no = 5
    s.seam(at((10, 28), (4, 22), (7, 16.5)), at((7, 16.5), (-12, 14.5), (-33, 16.5), (-45, 22), (-50, 28)), at((7, 16.5), (15, 10.5), (9, 6.5), (13, 2.2)), at((15, 10.5), (36, 11), (54, 9), (65, 9.4)), w=1.2 * Z, much=.42 * Z, pool=1.5)
    s.now = s.soft((body & ~inside).astype(F), .05); lost = on_bowl((4, 28), (6, 26.4), (10, 25.6), (14, 26.6), (16.5, 28)); up = on_bowl((16.5, 28), (10, 28), (4, 28)) * (1 - 1.3 / R, 1) - (0, .34); s.chip(np.concatenate([lost, up]) * Z + (X, Y), w=.9)
    Au = s.Au; lit = (.92 if day else .78) + .66 * np.clip(f, 0, 1) + .5 * bell(x, -14 if day else -18, 10) * np.clip(f + .3, 0, 1); G = s.C * c3(1 + (lit - 1) * Au)
    if not day: tone = G.mean(-1, keepdims=True); G = np.where(c3(Au) > 0, keep * c3(1 - Au) + (G * np.array([1.05, .80, .50], F) * .95 + .02) * c3(Au), G)
    glow = s.soft(Au, 1.1) * (.055 if day else .10) + s.soft(Au, 4.5) * (.05 if day else .16); C = G + c3(glow * (1 - .7 * Au)) * np.array([1., .58, .18], F)
    # its picture in the polished wood
    base = Y + (FOOT * SI + .1) * Z; i0 = int(base * k); n_ = min(int(26 * Z * k), s.H - i0, i0); mir = (C * c3(a))[i0 - n_:i0][::-1]; am = a[i0 - n_:i0][::-1]; mir = np.stack([s.soft(np.pad(mir[..., j], ((0, s.H - n_), (0, 0))), 1.7)[:n_] for j in range(3)], -1); z_ = np.arange(n_) / k / Z; fade = (np.exp(-z_ / 9) * step(1., 7., z_))[:, None]; am = s.soft(np.pad(am, ((0, s.H - n_), (0, 0))), 1.7)[:n_] * (1 - a[i0:i0 + n_]); C[i0:i0 + n_] = C[i0:i0 + n_] * c3(1 - .22 * am * fade) + mir * c3(.17 * fade * (1 - a[i0:i0 + n_]))
    C = C[:hh, :ww]; return fine(np.clip(C, 0, 1), .005), np.zeros((hh, ww), F), np.clip(.12 + .5 * np.clip((yy - T) / (h - T), 0, 1) + .3 * a, 0, 1)[:hh, :ww]


if __name__ == "__main__":
    both(__file__, {"name": "One Gold Seam", "about": "A blue bowl that once broke. Someone put it together again, and the mend is the brightest thing in the room.", "added": "2026-12-29", "tags": ["bowl", "kintsugi", "porcelain", "gold", "blue", "wood", "window light", "calm", "day and night"]}, paint, {"tall": .24, "wide": .165}, over=1.5, jobs=2, quality=92)
