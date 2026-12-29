"""Warm Inside: one small quilted tent alone on a wide snowfield. By day the low sun comes from the left and the tent throws a long blue shadow; at night a lamp burns in it, and its light comes through the nylon and lies on the snow all round.
The tent is sewn with tools/styles/puffer.py, as the icons are; four dots of the finished picture are one unit. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from two import both, fine
from mosaic import edt
import puffer as Z
from puffer import puff, tape, bend, curve, soft, lin, step, Table

F = np.float32; SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}; mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
# tent: where its left foot is, where it stands, how large it is; hills: how high the far line lies; drifts: where each begins, how far it rises and falls, how long its waves are, where they start, how deep its light goes; tones: which snow each has, dark enough where names stand
PLACES = {
    "tall": dict(tent=(88., 233., .80), rise=221., stars=80, tones=(0, 1, 2, 3, 4, 5), drifts=[(221, 2.2, 52, .6, 14), (240, 3.4, 44, 2.6, 20), (263, 5., 61, 4.6, 30), (297, 7., 70, 1.2, 40), (337, 8., 84, 3.4, 60), (447, 12., 95, 5.4, 90)]),
    "wide": dict(tent=(330., 189., .88), rise=175., stars=130, tones=(0, 1, 3, 4, 4, 5), drifts=[(175, 2.6, 88, 2.2, 13), (196, 3.2, 70, 4.4, 14), (209, 3.4, 96, 1.0, 16), (222, 3.6, 110, 3.6, 24), (258, 5., 120, .4, 34), (308, 6., 140, 2.8, 40)]),
}
SKY = {1: [(0, "#2A5A90"), (.73, "#386C9D"), (.81, "#7699B8"), (.92, "#E3C0A8"), (1, "#F9D6AE")], 3: [(0, "#0A1230"), (.62, "#172850"), (.87, "#2B437A"), (1, "#48639A")]}
SNOW = {1: [("#EBE3E6", "#A9B8D6"), ("#C9D0E2", "#8DA2C9"), ("#9DB0D2", "#738DBB"), ("#7590BD", "#5C78AB"), ("#5876A8", "#4D699B"), ("#526EA0", "#456091")],
        3: [("#7F98C8", "#465F9C"), ("#5E79B1", "#374E8A"), ("#486499", "#2C447C"), ("#364F87", "#243A6E"), ("#2B437A", "#1F3466"), ("#263B70", "#192A57")]}
DOOR = curve("27,80 28,58 35,42 45,36 55,42 62,58 63,80", n=8); SEAMS = [curve("61,4 40,14 22,38 13,82"), curve("62,4 74,16 80,44 80,82"), curve("63,4 88,17 103,44 106,82"), curve("60,4 53,14 47,26 45,37")]; POLES = [curve("66,-1 56,4 39,14 22,38 13,82"), curve("56,-1 64,4 74,16 80,44 80,82")]


def dome(): return [puff("orange", curve("-6,80 1,50 18,23 40,7 62,2 84,7 106,23 122,50 129,80 127,83 -4,83", True), SEAMS, up=17)]
def poles(): return [puff("cobalt", q, w=4.6, up=5, gather=.3) for q in POLES]
def bag(): return [puff("cobalt", soft(29, 68, 33, 15, 6), ["38,67 38,84", "46,67 46,84", "54,67 54,84"], up=8)]
def flap(): return [puff("cobalt", DOOR, w=4, up=5, gather=.3), puff("cream", curve("66,80 65,64 63,52 57,42"), w=8, up=7), tape("ink", [(60.5, 57), (69, 54)], 2.4)]


def tent(k, z, night):
    """The tent on a sheet of its own; its own unit (0, 0) lies at (8 z + 6, 6)."""
    ox, oy = 12 * z + 6, 6 * z + 6; put = lambda q: [(a * z + ox, b * z + oy) for a, b in q]; W, H = 152 * z + 12, 92 * z + 12; new = lambda S, no: (lambda t: ([Z.lay(t, s, i + no) for i, s in enumerate(Z.moved(S, put, z))], (np.clip(t.C, 0, None), np.clip(t.A, 0, 1)))[1])(Table(W, H, k))
    t = Table(W, H, k); x, y = (t.x - ox) / z, (t.y - oy) / z; hole = t.shape(put(DOOR)); sc, sa = new(dome(), 0); pc, pa = new(poles(), 10); bc, ba = new(bag(), 40); fc, fa = new(flap(), 60); ba = ba * hole; bc = bc * hole[..., None]
    if night:
        # the lamp stands low in the tent: the cloth shines most in the middle of each panel and near the ground, and is only a dim red at the top; the seams stay dark
        far = lambda v: edt(v < .5).astype(F) / (k * z); seam = np.zeros_like(x)
        for q in SEAMS: seam = np.maximum(seam, t.line(put(q), 1.0 * z))
        d = np.minimum(far(seam), far(pa)); rim = edt(np.pad(sa > .5, 1))[1:-1, 1:-1].astype(F) / (k * z); panel = 1 - np.exp(-(d / 5.2) ** 1.15)
        cloth = sc.max(-1); cloth = np.clip(cloth / max(float(np.percentile(cloth[sa > .9], 80)), .01), 0, 1.4)                                       # folds and seams of the nylon itself
        e = np.exp(-np.hypot((x - 58) / 66, (y - 70) / 47) ** 1.7); e = (.17 + .95 * e) * (.42 + .66 * panel) * (.70 + .30 * np.clip(rim / 7, 0, 1)) * (.74 + .28 * cloth) * (1 - .45 * np.exp(-(d / .8) ** 2))
        c = np.stack([np.interp(e, (0, .16, .34, .56, .80, 1.05), [lin(v)[j] for v in ("#250B12", "#7E2410", "#D34A12", "#F98325", "#FFB956", "#FFE6A4")]) for j in range(3)], -1).astype(F)
        near = np.exp(-np.hypot((x - 58) / 70, (y - 70) / 50) ** 2); pc = pc * np.array([.16, .16, .22], F) + pa[..., None] * lin("#6A2A1C") * (.55 * near)[..., None]
        room = lin("#FFE9B0") * (.62 + .60 * np.exp(-np.hypot(x - 46, (y - 60) * 1.1) / 24))[..., None]; bc = bc * .55 + ba[..., None] * lin("#7A4A34") * .55; fc = fc * np.array([.62, .46, .34], F) + fa[..., None] * lin("#7A3A18") * .20
    else:
        # low sun from the left: that side bright and warm, the other in blue shade, with a little sun still coming through
        u = (x - 62) / 68; sun = step(.42, -.62, u + .10 * (y - 40) / 40); warm = np.array([1.42, 1.20, .90], F) * sun[..., None] + np.array([.50, .50, .72], F) * (1 - sun[..., None])
        thru = np.exp(-((u - .42) / .36) ** 2) * np.exp(-((y - 42) / 34) ** 2); c = sc * warm + sa[..., None] * lin("#F0561A") * (.10 * thru)[..., None]; pc = pc * (warm * .95 + .08)
        room = lin("#8C4426") * (.42 + .75 * np.exp(-np.hypot((x - 58) / 16, (y - 66) / 20) ** 2))[..., None]; room = room * (.65 + .35 * step(36, 56, y))[..., None]; bc = bc * np.array([.55, .55, .62], F); fc = fc * (warm * .92 + .05)
    a = sa; c = c * a[..., None] if night else c
    for q, m in ((pc, pa), (room * hole[..., None], hole), (bc, ba), (fc, fa)): c = c * (1 - m[..., None]) + q; a = np.maximum(a, m)
    return c, a, (ox, oy)


def paint(name, i, scale):
    o = PLACES[name]; W, H = SIZE[name]; k = 4 * scale; night = i == 3; t = Table(W / 4, H / 4, k); n = t.n; x, y = t.x, t.y; w, h = t.w, t.h; tx, ground, z = o["tent"]; ty = ground - 80 * z; X, Y = (x - tx) / z, (y - ty) / z; v = y / o["rise"]
    e = np.linspace(-.2, 1.2, 1401); g = np.exp(-(np.arange(-120, 121) / 38.) ** 2); sky = [np.convolve(np.pad(np.interp(e, [p for p, _ in SKY[i]], [lin(q)[j] for _, q in SKY[i]]), 120, "edge"), g / g.sum(), "valid") for j in range(3)]; c = np.stack([np.interp(v, e, q) for q in sky], -1).astype(F); pic = c * (1 + .010 * n["soft"])[..., None]
    if not night: pic = pic * (1 + .10 * np.exp(-(x / (.6 * w)) ** 2) * step(.72, 1, v))[..., None]
    else:
        g = np.random.default_rng(8)
        for _ in range(o["stars"]):
            sx, sy, much = g.uniform(3, w - 3), g.uniform(4, .86 * o["rise"]), g.uniform(.2, .85)
            if sy < .245 * h and .08 * w < sx < .92 * w: much *= .16
            q = np.s_[max(int((sy - 2) * k), 0):int((sy + 2) * k), max(int((sx - 2) * k), 0):int((sx + 2) * k)]; pic[q] += np.array([1, .96, .88], F) * (much * np.exp(-((x[q] - sx) ** 2 + (y[q] - sy) ** 2) / .17))[..., None]
    # far away only a soft line of hills, one behind the other
    u = np.arange(-80, w + 80, .25)
    for no, (up, a0, tone) in enumerate(((17, .62, "#46619A" if night else "#D3B4AE"), (9, .70, "#3E5892" if night else "#B4A9BB"))):
        g = np.random.default_rng(61 + no); r_ = sum(np.interp(u, q, g.normal(0, s, len(q))) for s, b in ((.30, 58), (.17, 27), (.07, 11), (.022, 4)) for q in (np.arange(-80, w + 80 + b, b),)); top = np.interp(x, u, o["rise"] - up * (.72 + r_)); m = step(-.7, .9, y - top) * (1 - .75 * np.clip((y - top) / (o["rise"] - top + 1), 0, 1)) * a0; pic = mix(pic, lin(tone) * np.ones_like(pic), m)
    # the snowfield: a few long drifts, one before the other; the light lies on their backs
    on = np.zeros_like(x); snow = np.zeros_like(pic); back = np.zeros_like(x); warm_ = np.zeros_like(x)
    for no, (y0, amp, per, ph, deep) in enumerate(o["drifts"]):
        s_ = np.sin(x / per + ph); crest = y0 + amp * s_ + .35 * amp * np.sin(x / per * 2.3 + 2 * ph); dn = y - crest; soft_ = .3 + .40 * no; m = step(-soft_, soft_, dn); face = .5 + .5 * np.cos(x / per + ph + (.5 if night else 2.6)); l = np.exp(-np.clip(dn, 0, None) / (deep * .42)) * (.34 + .66 * face) + .10 * np.exp(-((dn - deep * .9) / (deep * .4)) ** 2); hi, lo = SNOW[i][o["tones"][no]]
        c = mix(lin(lo) * np.ones_like(pic), lin(hi) * np.ones_like(pic), np.clip(l, 0, 1)); snow = mix(snow, c, m) if no else c; back = back * (1 - m) + l * m; on = np.maximum(on, m); warm_ = warm_ * (1 - m) + m * face * np.exp(-np.clip(dn, 0, None) / 2.6) * max(.9 - .28 * no, 0)
    snow *= (1 + .005 * n["mid"] + .010 * n["fine"] + .010 * n["soft"])[..., None]; far_ = np.clip(Y - 79, 0, None)
    if night:
        # its light on the snow: wide and soft on both sides, stronger before the door
        r = np.hypot((X - 60) / 150, np.where(Y > 78, (Y - 78) / 36, (78 - Y) / 20)); pool = np.exp(-r ** 1.25 * 1.9); wide = 15 + .32 * far_; edge = 6 + .34 * far_; door = step(wide + edge, wide - edge, np.abs(X - 45 + .12 * far_)) * np.exp(-(far_ / 27) ** 1.2) * step(77, 82, Y)
        l = (1.55 * pool + .60 * door) * (.62 + .62 * back); snow = snow * (1 - .55 * np.clip(l, 0, 1))[..., None] + (lin("#FF9836") * np.clip(l, 0, 1.5)[..., None] + lin("#FFC878") * (np.clip(l - .55, 0, 1) * .5)[..., None]) * .78
    else:
        snow = snow + lin("#FFC890") * (.22 * warm_)[..., None]
        # the long shadow of a dome, softer the farther it reaches
        q = 240; s = Table(w + q, h, k); base = [(tx + a * z, ty + b * z) for a, b in curve("2,80 40,74 90,74 128,77 180,82 240,90 296,100 306,107 288,112 220,108 150,102 90,95 40,90 4,86", True)]; m = s.shape(base); reach = np.clip((X - 110) / 190, 0, 1); m = s.blur(m, .9 * z * k)[:, :t.W] * (1 - reach) + s.blur(m, 3.6 * z * k)[:, :t.W] * reach; m *= .95 - .42 * reach
        snow = mix(snow, snow * np.array([.40, .52, .74], F), m)
    pic = mix(pic, snow, on)
    c, a, (ox, oy) = tent(k, z, night); x0, y0 = round((tx - ox) * k), round((ty - oy) * k); hh, ww = a.shape; b = np.s_[y0:y0 + hh, x0:x0 + ww]; A = np.zeros_like(x); C = np.zeros_like(pic); A[b] = a; C[b] = c
    foot = ground + (.8 * np.sin(X / 13) + .25 * np.sin(X / 4.7 + 1) - 1.6 - .9 * np.exp(-((X - 45) / 17) ** 2)) * z; keep = step(.35, -.35, y - foot); A *= keep; C *= keep[..., None]                 # snow has blown against its foot
    if night: halo = (.55 * t.blur(A, 15 * z * k) + .30 * t.blur(A, 5 * z * k)) * (1 - A); pic += lin("#FF8E3A") * (halo * .30 * step(.246 * h, .31 * h, y) * (1 - on))[..., None]
    pic = pic * (1 - A[..., None]) + C; lines = np.zeros_like(x)
    for q in ([(1, 50), (-24, 86)], [(122, 50), (148, 85)]): lines = np.maximum(lines, t.line([(p * z + tx, r * z + ty) for p, r in q], .42))
    pic = mix(pic, lin("#F6EAD3") * np.ones_like(pic) * (.30 if night else .85), lines * .7); lo = np.clip((y - o["rise"]) / (h - o["rise"]), 0, 1); near = (.14 + .62 * lo ** .7) * on; near = near * (1 - A) + .34 * A
    return fine(np.clip(pic, 0, 1).astype(F), .005), A, np.clip(near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Warm Inside", "about": "A small quilted tent alone on a wide field of snow. By night it is lit from within.", "added": "2026-12-29", "tags": ["tent", "snow", "winter", "camping", "lamp", "stars", "quiet", "cozy", "day and night"]}, paint, {"tall": .259, "wide": .30}, over=1.5, jobs=1, quality=92)
