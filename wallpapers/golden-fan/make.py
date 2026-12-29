"""A fan of gold rays over steps, laid into lacquer, as rooms of the 1920s loved it: bottle green by day, black by night. Needs numpy. Then run tools/build.py. The drawing is our own; no building is meant."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE


def paint(name, i, over):
    w, h = SCENE[name]; x, y = grid(w, h, over=over); px = 360 / min(w, h) / over; unit = 1 / px; tall = name == "tall"; day = i == 1; H = 390 if tall else 180; W = 180 if tall else 288
    base = 60 if tall else 62; big = 232 if tall else 150; far = np.hypot(x, y - base); a = np.arctan2(x, base - y)
    # ---- Lacquer: deep, polished by hand, with a wide soft shine
    cloud = fbm(x * .007, y * .009, 5, 3); dust = np.clip(fbm(x * 2.3 + .4 * y, y * 2.1 - .3 * x, 2, 5) - .52, 0, 1) * 3
    if day: g = lin("#0C4B40") * (1.08 - .42 * np.hypot(x / W, y / H) ** 2 + .16 * cloud)[..., None] + lin("#7FC4AE") * (.075 * np.exp(-((x + 70 + y * .35) / 95) ** 2) * np.clip(.9 - (y + H) / (2.4 * H), 0, 1))[..., None]
    else: g = lin("#0C0F18") * (1.15 + .5 * cloud)[..., None] + lin("#3A4A70") * (.10 * np.exp(-((x + 70 + y * .35) / 95) ** 2) * np.clip(.9 - (y + H) / (2.4 * H), 0, 1))[..., None]
    # quiet scallops in the lower part, only a breath lighter
    c = 46.0; row = np.floor(y / (c * .5)); best = np.full(x.shape, 9., F)
    for q in (0, 1, 2):
        rr = row + q; cy = rr * c * .5; cxs = np.mod(rr, 2) * c * .5; u = np.mod(x - cxs + c / 2, c) - c / 2; dd = np.hypot(u, y - cy - c * .02); inn = dd < c * .52; best = np.where(inn & (best > 8), np.minimum(np.abs(dd - c * .50), np.abs(dd - c * .34)), best)
    faint = cover(best - .35, px * 2) * np.clip((y - base - 46) / 60, 0, 1) * (.10 if day else .040); g = g + (lin("#B98A36") - g) * faint[..., None]

    # ---- Gold: leaf on a raised bed, brushed, with a horizon in its reflection
    gold_k, bed, black = np.zeros(x.shape, F), np.zeros(x.shape, F), np.zeros(x.shape, F)

    def lay(d, high=1.0):
        nonlocal gold_k, bed
        gold_k = np.maximum(gold_k, cover(d, px * 1.5)); bed = np.maximum(bed, high * np.clip(-d / .8, 0, 1))

    def dark(d):
        nonlocal black, gold_k, bed
        k = cover(d, px * 1.5); black = np.maximum(black, k); gold_k = gold_k * (1 - k); bed = bed * (1 - k)
    n = 15; span = math.radians(86); step_ = 2 * span / (n - 1); idx = np.clip(np.round((a + span) / step_), 0, n - 1); mid = idx * step_ - span; off = np.abs(a - mid); above = y < base
    long = np.where(np.mod(idx, 2) == 0, big, big * .74); long = np.minimum(long, (W - 24) / np.maximum(np.abs(np.sin(mid)), .05)); inner = 78 if tall else 60; t = np.clip((far - inner) / (long - inner), 0, 1); half = (.9 + 4.6 * (1 - t)) if tall else (.8 + 3.6 * (1 - t)); ray = np.maximum(np.maximum(off * far - half, inner - far), far - long); lay(np.where(above, ray, 99))
    thin = np.abs((a + span) / step_ - np.floor((a + span) / step_) - .5) * step_ * far - .45; lay(np.where(above & (np.abs(a) < span), np.maximum(np.maximum(thin, inner + 6 - far), far - big * .56), 99))
    for r0, wd in ((inner - 8, 2.0), (inner - 16, .8), (inner * .50, 1.4)): lay(np.where(above, np.abs(far - r0) - wd, 99))
    m2 = 11; st2 = 2 * span / (m2 - 1); i2 = np.clip(np.round((a + span) / st2), 0, m2 - 1); petal = np.abs(a - (i2 * st2 - span)) * far - 5.2 * np.clip(np.sin(np.clip((far - inner * .54) / (inner * .24), 0, 1) * math.pi), 0, 1) ** .8; lay(np.where(above, np.maximum(np.maximum(petal, inner * .54 - far), far - inner * .78), 99)); lay(np.where(above, far - inner * .40, 99))
    for q in range(4):                                             # steps under the fan
        hw = (92 + 22 * q if tall else 84 + 44 * q); yy = base + 5 + 9.4 * q; dark(rounded(x, y - yy, hw, 4.7, .6)); lay(np.abs(rounded(x, y - yy, hw, 4.7, .6)) - .62)
        for e in (-1, 1): lay(rounded(x - e * (hw - 9), y - yy, 4, 1.3, .3))
    for e, wd in ((W - 9, 1.1), (W - 14, .5)): lay(np.where(True, np.abs(np.abs(x) - e) - wd, 99))
    brushed = fbm(x * .9, y * .035, 3, 17) * .16 + fbm(x * .05, y * .05, 3, 18) * .35; ang = (a / span * 2.2 + far * .004 + brushed + (x + y * .6) * .006); s = .5 + .5 * np.sin(ang * 3.1 + .7); col = mix(lin("#7A4C10"), lin("#E8B94E"), s); col = mix(col, lin("#FFF1BE"), np.clip((s - .72) / .28, 0, 1) ** 1.6 * .9)
    edge = relief(blur(bed, unit * .30), unit, deep=1.1); shin = gloss(blur(bed, unit * .30), unit, sharp=26); col = col * ((.62 if not day else .74) * np.clip(edge, .35, 1.5) + .16)[..., None] + (shin * .10)[..., None]
    g = mix(g, lin("#0D1018") * (1 + .3 * cloud)[..., None] + .006, black)
    shadow = np.roll(blur(gold_k, unit * .9), (round(unit * .8), round(unit * .5)), (0, 1)) * (1 - gold_k); g = g * (1 - (.40 if day else .55) * shadow)[..., None]; g = mix(g, col, gold_k)
    g = g + (dust * (.010 if day else .035))[..., None] * lin("#FFD98A"); g = g + lin("#FFC866") * ((.05 if day else .075) * np.exp(-(far / (inner * 1.5)) ** 2) * (1 - gold_k))[..., None]
    return grain(film(g)), np.zeros(x.shape, F), np.clip(.3 + .5 * gold_k + .2 * (y > base), 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "Golden Fan", "added": "2026-12-28", "about": "Gold rays laid into lacquer. Green by day, black by night.", "tags": ["gold", "black", "green", "1920s", "rays", "lacquer", "elegant", "day and night"]}, paint, {"tall": (390 - 172) / 780, "wide": (180 - 88) / 360}, over=1.5, jobs=2, quality=93, lights=(1, 3))
