"""Wet sand at low tide, seen from above: a thin wave runs out in a line of foam, and a scallop shell lies where it stopped. Needs numpy and Pillow. Then run tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE

DAY = dict(sand=("#555D5E", "#6A7273"), wet="#4B5456", water="#4A5B5F", deep="#43555B", sky="#C9D6D6", foam=("#F4F3EA", "#93A3A3"), shell=("#F1DFCB", "#D2937A", "#A05A48"), sun=(-.55, -.62, .56), light=1.0)
NIGHT = dict(sand=("#1A2A30", "#293E46"), wet="#132028", water="#12272F", deep="#0E2129", sky="#5F8299", foam=("#A9C0CE", "#2D4756"), shell=("#C3CACF", "#7C8494", "#3C4656"), sun=(.50, -.52, .50), light=1.0)


def cells(x, y, seed):
    """Distance to the nearest and the second nearest of scattered points, and which one it is: how foam and bubbles lie."""
    i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32); t = np.random.RandomState(seed).rand(256, 256, 3).astype(F); a, b, who = np.full(x.shape, 9, F), np.full(x.shape, 9, F), np.zeros(x.shape, F)
    for p in (-1, 0, 1):
        for q in (-1, 0, 1):
            c = t[(j + q) & 255, (i + p) & 255]; d = np.hypot(i + p + c[..., 0] - x, j + q + c[..., 1] - y); n = d < a; b = np.where(n, a, np.minimum(b, d)); who = np.where(n, c[..., 2], who); a = np.minimum(a, d)
    return a, b, who


def ease(a, b, x): return step(a, b, x).astype(F)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; day = i == 1; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); sun = c["sun"]
    # ---- Where the wave stopped: lobes that run into each other, each as far as its water came
    lobes = [(-190, -128, 170), (-78, -96, 120), (42, -116, 105), (150, -88, 150)] if tall else [(-300, -36, 190), (-170, -10, 150), (-40, -26, 135), (92, -36, 130), (236, -6, 190)]
    u = x + 9 * noise(x * .021, y * .021, 1); front = np.max([b - (u - a) ** 2 / (2 * r) for a, b, r in lobes], 0) + 3.2 * noise(x * .055, y * .03, 2) + 1.3 * noise(x * .16, y * .10, 3) + .5 * noise(x * .5, y * .4, 4)
    d = y - front; t = np.maximum(-d, 0)                                                              # over 0 on the sand, under 0 in the water
    # ---- Sand: ripples the last tide left, grains, a skin of water that shows the sky
    warp = 16 * noise(x * .010, y * .014, 5) + 5 * noise(x * .034, y * .05, 6); p = (y + .16 * x + warp) / 15.5; soft_ = .62 + .38 * fbm(x * .012, y * .016, 2, 8); rip = (np.sin(6.283 * p + .55 * np.sin(6.283 * p)) * soft_).astype(F)
    calm = ease(4, 60, d); hs = .72 * rip * (.25 + .75 * calm) + 1.5 * fbm(x * .03, y * .03, 3, 9); grains = np.random.RandomState(3).normal(0, 1, x.shape).astype(F); g1 = blur(grains, .22 * k); g1 /= g1.std(); g2 = blur(np.random.RandomState(4).normal(0, 1, x.shape).astype(F), .6 * k); g2 /= g2.std()

    sx, sy, sr, turn = (72, -40, 37, .42) if tall else (150, 36, 33, .42); q = np.hypot(x - sx, (y - sy) * 1.05)
    hs = hs - 2.4 * np.exp(-((q - sr * .95) / 9) ** 2) + 1.0 * np.exp(-((q - sr * 1.55) / 11) ** 2)                       # water has washed the sand from round the shell
    lit = relief(hs, k, sun, 1.0); tone = np.clip(.5 + .30 * fbm(x * .011, y * .013, 4, 10) + (lit - 1) * (.85 if day else 1.15), 0, 1); a = mix(lin(c["sand"][0]), lin(c["sand"][1]), tone)
    pale = blur((cells(x * .62, y * .62, 11)[0] < .17).astype(F) * (cells(x * .62, y * .62, 11)[2] > .72), .12 * k); a = a * (1 + (.040 if day else .030) * g1 + .028 * g2)[..., None]; a = mix(a, lin("#D8D2C2" if day else "#7E90A8"), pale * (.17 if day else .10)); a = mix(a, lin("#2E3432" if day else "#0C131C"), blur(((g2 > 2.5)).astype(F), .2 * k) * .28)
    film = np.clip(.55 * np.exp(-np.maximum(d, 0) / 70) + .5 * ease(-.1, .5, noise(x * .010, y * .022, 12) - .55 * rip * .5) * ease(20, 90, d), 0, 1); a = mix(a, lin(c["wet"]), film * .42)
    shine = gloss(hs * .8, k, (sun[0] * .35, sun[1] * .7, 1.0), 26); a = a + lin(c["sky"]) * (film * shine * (.040 if day else .085) + (.018 if day else .030) * film)[..., None]
    if day: a = a + lin("#FFF1D6") * (.05 * film * gloss(hs + .05 * g2, k, (-.30, -.42, .9), 160))[..., None]

    # ---- The moon in the wet sand
    if not day:
        mx, my = (-88, -34) if tall else (-150, 44); wob = 2.6 * noise(x * .08, y * .26, 30) + 1.2 * noise(x * .2, y * .6, 31) + 1.3 * rip; r = np.hypot(x - mx + .22 * wob, (y - my) * .94); a = a + lin("#8FB6CE") * (.24 * np.exp(-(r / 30) ** 1.25))[..., None]; a = mix(a, lin("#EEF2F4") * .92, ease(13.6, 11.2, r) * (.93 + .07 * noise(x * .16, y * .16, 32)))
        trail = np.exp(-((x - mx + wob * 1.6) / 11) ** 2) * np.exp(-((y - my - 8) / 62) ** 2) * np.clip(1.5 * np.sin(y * .62 + 1.1 * noise(x * .05, y * .05, 33)) - .45, 0, 1) * ease(12, 17, r) * ease(3, 14, d); a = mix(a, lin("#C9D8EA"), trail * .55)

    # ---- Small things the wave has carried here
    e = np.random.RandomState(21); drift = 46 if tall else 60
    for n in range(drift):
        px = e.uniform(-W, W); near = e.rand() < .7; fr = np.max([b - (px - a_) ** 2 / (2 * r) for a_, b, r in lobes]); py = fr + (e.uniform(8, 34) if near else e.uniform(34, 240)); size = e.uniform(.7, 1.5) if near else e.uniform(.6, 1.0); col = lin(["#E9E0CE", "#C98B72", "#3E4644", "#A8A79C", "#8A6A5A"][e.randint(5)]) * (1 if day else np.array([.13, .22, .34], F))
        l, r_, t_, b_ = [int(np.clip(v, 0, m)) for v, m in (((px - 8) * k + x.shape[1] / 2, x.shape[1]), ((px + 8) * k + x.shape[1] / 2, x.shape[1]), ((py - 8) * k + x.shape[0] / 2, x.shape[0]), ((py + 8) * k + x.shape[0] / 2, x.shape[0]))]
        if r_ - l < 3 or b_ - t_ < 3 or math.hypot(px - sx, py - sy) < sr + 6: continue
        s = np.s_[t_:b_, l:r_]; X, Y = x[s] - px, y[s] - py; g = e.uniform(0, 3.1); U, V = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g); r = np.hypot(U / e.uniform(1.1, 1.8), V) + .18 * noise(X, Y, n); sh = np.hypot((X + sun[0] * size * .9) , (Y + sun[1] * size * .9)) - size * 1.15
        a[s] = a[s] * (1 - .42 * np.exp(-np.maximum(sh, 0) * 1.6))[..., None]; m = cover(r - size, 1.2 / k); dome = np.clip(1 - (r / size) ** 2, 0, 1); a[s] = mix(a[s], col * (.62 + .5 * np.sqrt(dome) + .28 * (X * sun[0] + Y * sun[1]) / size)[..., None], m)

    # ---- The shell: a fan of ribs that swells toward the sand it lies on
    X, Y = x - sx, y - sy; U, V = (X * math.cos(turn) + Y * math.sin(turn)) / sr, (-X * math.sin(turn) + Y * math.cos(turn)) / sr; V0 = .86 - V; th = np.arctan2(U, np.maximum(V0, 1e-3)); rr = np.hypot(U, V0); n = 9; span = 1.08; f = th / span; rib = np.cos(math.pi * (n * f + (n + 1) % 2)) ** 2
    edge = (1.80 - .43 * np.abs(f) ** 2.1 - .16 * np.abs(f) ** 7) * (1 - .030 * (1 - rib)) + .008 * noise(U * 9, V * 9, 40); rho = np.clip(rr / edge, 0, 1.6); inside = np.maximum((rr - edge), (np.abs(th) - span) * np.maximum(rr, .1)) * sr
    grow = .5 + .5 * np.cos(6.283 * (rho ** 1.6 * 9 + .22 * noise(f * 4, rho * 3, 41))); body = np.sqrt(np.clip(1 - np.clip((rho - .42) / .60, -.72, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (np.abs(f) * .93) ** 3.2, 0, 1)); hh = sr * (.40 * body + .040 * np.clip(rib, 0, 1) ** .7 * np.clip(rho * 1.5, 0, 1) * np.clip((1.02 - rho) * 9, 0, 1) + .0085 * grow * rho) + .05 * g2
    ear = polygon(U, V, [(-.40, .70), (.40, .70), (.30, .93), (-.30, .93)]) * sr - .8; m = cover(np.minimum(inside, 99), 1.3 / k); me = cover(ear, 1.3 / k) * (1 - m); he = 2.2 * np.sqrt(np.clip(-ear / 3.5, 0, 1)) + .35 * np.cos(U * 60)
    both = np.clip(m + me, 0, 1); o = np.array(sun[:2]) / -math.hypot(*sun[:2]); far = lambda z: np.roll(both, (int(round(o[1] * z * k)), int(round(o[0] * z * k))), (0, 1)); shade = .55 * blur(far(8), 3.6 * k) + .35 * blur(far(3), 1.5 * k) + .22 * blur(both, 6 * k); a = a * (1 - np.clip(shade, 0, .82))[..., None]
    col = mix(lin(c["shell"][1]), lin(c["shell"][0]), np.clip(.56 + .20 * rib + .27 * np.sin(rho ** 1.3 * 19 + 1.2 * noise(f * 3, rho * 2, 42) + .5) - .18 * noise(U * 5, V * 5, 43), 0, 1)); col = mix(col, lin(c["shell"][2]), np.clip((1 - rib) ** 2 * .42 + .75 * ease(.42, .05, rho) + .20 * ease(.55, 1, 1 - grow) * rho, 0, 1) * .8)
    light = np.clip(relief(hh, k, sun, 1.0), 0, 1.9); col = col * (.30 + .78 * light)[..., None] + lin("#FFF6E6" if day else "#BFD0EA") * (gloss(hh, k, sun, 34) * (.20 if day else .30))[..., None]; a = mix(a, col, m)
    cole = mix(lin(c["shell"][1]), lin(c["shell"][0]), .45 + .3 * np.cos(U * 60)) * (.35 + .75 * np.clip(relief(he, k, sun), 0, 1.7))[..., None]; a = mix(a, cole, me)
    bank = V * sr - (.90 * sr + 2.0 * noise(x * .10, y * .10, 44) + 1.0 * noise(x * .5, y * .5, 45)); a = mix(a, mix(lin(c["sand"][0]), lin(c["sand"][1]), .42 + .1 * g2) * (1 + .06 * g1)[..., None], both * ease(-.8, 1.4, bank))                       # sand lies over its foot

    # ---- Water over the sand: clear at its edge, deeper above
    sheet = 1 - np.exp(-t / 46); under = np.roll(a, int(1.2 * k), 0); swell = fbm(x * .010 + .4, y * .030, 3, 50); ca = 1 - np.abs(noise(x * .055 + .8 * noise(x * .03, y * .03, 52), y * .085, 51)); ca = ca ** 7; body_ = mix(lin(c["water"]), lin(c["deep"]), ease(20, 150, t) ); body_ = body_ * (1 + .13 * swell + .03 * noise(x * .05, y * .16, 53))[..., None]
    water = mix(under * (.80 if day else .86), body_, np.clip(.30 + sheet, 0, .965)); water = water + lin(c["sky"]) * (.060 * ca * np.exp(-t / 15) + .016 * np.clip(swell, 0, 1) + .010 * ease(.1, .8, noise(x * .022 + 2 * noise(x * .01, y * .02, 54), y * .11, 55)))[..., None]
    a = mix(a, water, ease(-.8, .8, -d))
    # ---- Foam: thick where the wave stopped, then a lace of holes that opens behind it
    vx, vy = x + 7 * noise(x * .05, y * .05, 60) + 2 * noise(x * .17, y * .17, 61), y * 1.25 + 6 * noise(x * .05, y * .05, 62) + 2 * noise(x * .17, y * .17, 63); F1, F2, _ = cells(vx / 13, vy / 13, 64); G1, G2, _ = cells(vx / 5.2, vy / 5.2, 65); B1, _, bw = cells(x / 1.55, y / 1.55, 66); C1, _, cw = cells(x / 3.1, y / 3.1, 67)
    patch = .5 + .5 * fbm(x * .016, y * .024, 3, 68); reach = np.exp(-t / (34 if tall else 26)) * np.clip(patch * 1.9 - .30, 0, 1.25); hole = lambda q, g, a_, b_: ease(-.05, .07, q - (a_ - b_ * reach) - .10 * g); g = noise(x * .11, y * .11, 74); lace = np.maximum(hole(F1, g, .74, .40) * ease(.06, .30, reach), ease(.09, .01, F2 - F1) * ease(.12, .5, reach) * .55) * np.clip(.35 + hole(G1, g, .56, .44), 0, 1) + hole(G1, g, .70, .52) * ease(.30, .75, reach) * .8
    rim = 3.6 + 3.4 * noise(x * .045, y * 0 + .5, 69) + 1.5 * noise(x * .15, y * .1, 70); roll = ease(rim + 1.6, rim - 1.6, t + 1.2 * noise(x * .6, y * .6, 71)) * ease(-1.2, .3, t - np.maximum(d, 0) * 3 + .9 * noise(x * .45, y * .45, 72)); veil = .30 * np.exp(-t / 13) * (d < 0)
    dots = ease(.44, .30, C1 / np.maximum(cw, .3)) * (cw > .90) * ease(26, 4, np.abs(d - 3)) * .8; foam = np.clip(np.maximum(np.maximum(lace * (d < 0), roll), dots) + veil, 0, 1); foam = foam * (.90 + .10 * noise(x * 1.3, y * 1.3, 73)) * ease(125 if tall else 46, 70 if tall else 26, t)
    s = (a * 0)[..., 0] + np.roll(foam, (round(-o[1] * -1.6 * k), round(o[0] * 1.6 * k)), (0, 1)); a = a * (1 - .40 * blur(np.clip(s, 0, 1), .9 * k) * (1 - foam))[..., None]
    fh = 1.5 * blur(foam, .9 * k) + .38 * np.sqrt(np.clip(1 - (B1 / .62) ** 2, 0, 1)) + .55 * np.sqrt(np.clip(1 - (C1 / .55) ** 2, 0, 1)) * (cw > .5) + 1.5 * roll * np.sqrt(np.clip(t / np.maximum(rim, 1), 0, 1) * np.clip(2 - t / np.maximum(rim, 1), 0, 1)); fl = np.clip(relief(fh, k, sun, .75), 0, 1.6)
    a = mix(a, mix(lin(c["foam"][1]), lin(c["foam"][0]), np.clip(fl * .86 - .06, 0, 1)), np.clip(foam, 0, 1) * (.95 if day else .92))
    hi = (gloss(fh, k, sun, 90) * foam * .35)[..., None]; a = a + hi * lin("#FFFFFF" if day else "#DCE8F8")
    a = a * (1 - .10 * ease(.55, 1.15, np.hypot(x / W, y / H)))[..., None]
    a = a * (1 + .010 * np.random.RandomState(1).normal(0, 1, x.shape).astype(F))[..., None]
    return np.clip(a, 0, 1), np.zeros(x.shape, F), np.clip(.35 + .25 * (y + H) / (2 * H) + .30 * both, 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "Low Tide", "added": "2026-12-28", "about": "Wet gray sand seen from above, a line of foam where the wave stopped, and one scallop shell.", "tags": ["beach", "sand", "sea", "foam", "shell", "calm", "gray", "moon", "day and night"]}, paint, {"tall": (390 - 78) / 780, "wide": (180 + 2) / 360}, over=1.5, jobs=2, quality=94, lights=(1, 3))
