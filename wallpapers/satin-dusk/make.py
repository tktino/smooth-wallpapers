"""Sheets of satin paper laid over each other before a low sun, each with a soft shadow in a color of its own. Needs numpy. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from render import SCENE

DAY = dict(sky=["#33277A", "#55358F", "#9C4490", "#FF9A84"], sheet=[("#E07860", "#B03C66", "#742666"), ("#BE4C9C", "#863CA6", "#562C94"), ("#7C52D0", "#4E4AC4", "#2E369C"), ("#3C64C8", "#2270AA", "#184E88")], shadow=["#7A1E5A", "#5A1A7A", "#2C1A80", "#12206E"], sun=("#FFE79A", "#FFA268", "#F55C8C"), glow="#FF7A6A", rim="#FFFFFF", deep=.74)
NIGHT = dict(sky=["#0C0A2A", "#150E3E", "#26134F", "#3A1A5C"], sheet=[("#8A3170", "#58256E", "#371858"), ("#5E2B84", "#40238A", "#281460"), ("#3C2C96", "#28308A", "#171A5C"), ("#253C8C", "#174A78", "#0D2A52")], shadow=["#12041E", "#0E0426", "#080428", "#040822"], sun=("#FFF0CC", "#F7B4CC", "#A46CF0"), glow="#C050E0", rim="#E29AE8", deep=.85)


def three(c, t):
    t = np.clip(t, 0, 1) * 2; a, b, d = (lin(v) for v in c); return np.where((t < 1)[..., None], mix(a, b, t), mix(b, d, t - 1))


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H, W = (390, 180) if tall else (180, 288); r = 0 if tall else 1
    # fine satin grain: threads of light along the sheet, and paper under it
    def satin(along, across, seed): return .55 * noise(along * .035, across * 2.3, seed) + .30 * noise(along * .09, across * 4.6, seed + 1) + .30 * noise(x * 1.9, y * 1.9, seed + 2)
    t = np.clip((y + H) / (H + 60), 0, 1); q = np.linspace(0, 1, 4); a = np.stack([np.interp(t + .05 * fbm(x * .004, y * .006, 3, 1), q, [float(lin(v)[j]) for v in c["sky"]]) for j in range(3)], -1).astype(F); a = a * (1 + .030 * satin(x, y, 2))[..., None]
    sx, sy, sr = (62, -46, 50) if tall else (118, -34, 42)
    if i == 3:
        g = np.random.RandomState(4)
        for _ in range(34 if tall else 44): u, v, e = g.uniform(-W, W), g.uniform(-H * .42, 0), g.uniform(.28, .6); a = a + (np.exp(-((x - u) ** 2 + (y - v) ** 2) / e ** 2) * .55)[..., None] * lin("#F4E4FF") * (np.hypot(u - sx, v - sy) > sr + 8)
    # ---- The sun: a round sheet, raised, its shadow warm
    d = np.hypot(x - sx, y - sy) - sr; far = np.hypot(x - sx - 5, y - sy - 16) - sr + 4; a = mix(a, lin(c["glow"]), np.clip(.5 - far / 44, 0, 1) ** 1.7 * (.62 if i == 1 else .75)); a = a + lin(c["glow"]) * (.20 * np.exp(-np.maximum(d, 0) / 46))[..., None] * (.35 if i == 1 else 1)
    u, v = x - sx, y - sy; face = three(c["sun"], .5 + (u * .45 + v * .9) / (2.1 * sr)) * (1 + .050 * satin(u * .8 + v * .6, v * .8 - u * .6, 9) + .10 * np.exp(-((u * .8 + v * .6 + 14) / 15) ** 2))[..., None]; m = cover(d, 1.4 / k); a = mix(a, face, m); lip = np.exp(-((d + .9) / .8) ** 2) * m * np.clip(.35 - (u * .5 + v * .85) / sr, 0, 1); a = mix(a, lin(c["rim"]), lip * .8); a = a * (1 - np.exp(-((d + .5) / 1.1) ** 2) * m * np.clip((u * .5 + v * .85) / sr - .2, 0, 1) * .25)[..., None]
    # ---- Four sheets
    edges = ([lambda u: 20 - 30 * np.sin(u * .0150 + 1.0) - 7 * np.sin(u * .034 + .5), lambda u: 72 + 27 * np.sin(u * .0140 + .5) + 6 * np.sin(u * .031 + 2), lambda u: 156 - 25 * np.sin(u * .0120 + .1) + 6 * np.sin(u * .026 + 1), lambda u: 262 + 27 * np.sin(u * .0125 - .5)],
             [lambda u: 14 - 23 * np.sin(u * .0125 + .4) - 6 * np.sin(u * .027 + .5), lambda u: 48 + 20 * np.sin(u * .0110 + .3) + 5 * np.sin(u * .024 + 2), lambda u: 92 - 17 * np.sin(u * .0100 + .1) + 4 * np.sin(u * .021 + 1), lambda u: 138 + 14 * np.sin(u * .0105 - .5)])[r]
    lift = (15, 20, 26, 30) if tall else (13, 16, 19, 21); depth = np.zeros(x.shape, F)
    for j, f in enumerate(edges):
        e = f(x); slope = np.gradient(e, axis=1) * k; s = 1 / np.sqrt(1 + slope ** 2); d = (y - e) * s                       # how deep into the sheet, over its edge under 0
        # the shadow it throws on what is behind: near and dark at the edge, wide and soft beyond
        gone = np.maximum(-(y - f(x - 5) + 2) * s, 0); shade = .55 * np.exp(-(gone / (lift[j] * .42)) ** 1.5) + .45 * np.exp(-(gone / (lift[j] * 1.5)) ** 1.35); a = a * (1 - np.clip(shade * c["deep"], 0, 1)[..., None] * (1 - lin(c["shadow"][j]) * (1.15 if i == 1 else 1)))
        # folds that run along the sheet, wider the deeper they lie
        p = d / ((30, 38, 58, 74)[j] * (1 if tall else .72)); wave = 6.283 * np.sign(p) * np.abs(p) ** .85 * (1 + .30 * np.sin(x * .0085 + 1.7 * j + .6)) + 2.0 * fbm(x * .0065, y * .004, 3, 20 + j) + .5 * j; calm = (1, .85, .62, .5)[j]; fold = np.sin(wave) + .35 * np.sin(1.9 * wave + x * .012 + j); sheen = np.clip(np.cos(wave + .8), 0, 1) ** 5
        tone = np.clip(.12 + .62 * np.clip(d / ((78, 100, 140, 150)[j] * (1 if tall else .6)), 0, 1) + .13 * calm * fold + .10 * (x / W) * (1 if j % 2 else -1), 0, 1)
        sheet = three(c["sheet"][j], tone) * (1 + (.052, .050, .040, .036)[j] * satin(x + slope * y, d, 30 + 5 * j))[..., None]; sheet = mix(sheet, lin(c["rim"]) if i == 1 else lin(c["sheet"][j][0]) * 1.7, sheen * calm * (.15 if i == 1 else .30) * np.clip(.65 + .8 * noise(x * .011, y * .007, 60 + j), .15, 1)); m = cover(-d, 1.4 / k)
        # the edge of the paper: a bright lip, then a thin turn into shade
        sheet = mix(sheet, lin(c["rim"]), np.exp(-((d - .75) / .62) ** 2) * (.58 if i == 1 else .42) * (1, .12, .16, .16)[j]); sheet = sheet * (1 - .13 * np.exp(-((d - 3.0) / 1.5) ** 2))[..., None]; a = mix(a, sheet, m); depth = np.where(d > 0, .30 + .22 * j, depth)
    return np.clip(grain(a, .007), 0, 1), np.zeros(x.shape, F), depth


if __name__ == "__main__":
    scene(__file__, {"name": "Satin Dusk", "added": "2026-12-28", "about": "Sheets of satin paper before a low sun, each with a soft shadow of its own color.", "tags": ["paper", "satin", "sun", "waves", "soft", "gradient", "calm", "day and night"]}, paint, {"tall": (390 - 112) / 780, "wide": (180 - 86) / 360}, over=1.5, jobs=2, lights=(1, 3))
