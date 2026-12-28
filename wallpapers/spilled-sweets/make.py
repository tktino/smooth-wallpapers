"""A few large sweets of clear jelly, spilled on a dark wooden table in low light. The light goes through them and lies on the wood behind them in their color. The jelly is the one of the icons, tools/styles/poured.py. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
import poured
from poured import N, K, LIME, ORANGE, LEMON, SKY, GRAPE, ROSE, CHERRY, disc, egg, turned, star
from board import *

DAY = dict(wood=("#2A1A20", "#38242A", "#2B1B21"), tint=(1, 1, 1), lies=1.0, sugar=.62)
NIGHT = dict(wood=("#0F090D", "#171015", "#0F0A0E"), tint=(.40, .36, .46), lies=.46, sugar=.30)
ROUND, HEART, DROP, BEAN = disc(54, 54, 50), "M54 102C36 86 4 64 4 36C4 6 42 2 54 26C66 2 104 6 104 36C104 64 72 86 54 102Z", "M54 2C66 26 90 44 90 68A36 36 0 0 1 18 68C18 44 42 26 54 2Z", "M30 12C52 -2 62 26 74 34C92 42 108 54 100 78C90 104 54 106 32 88C8 68 4 28 30 12Z"
# color, shape, turned by, middle, size, sugared
PLACES = {"tall": ((CHERRY, ROUND, 0, -14, -108, 130, 0), (SKY, DROP, 38, 96, -92, 100, 0), (LIME, BEAN, -20, -118, -66, 88, 0), (LEMON, HEART, -14, 44, -38, 66, 1), (GRAPE, ROUND, 0, -48, -30, 42, 0), (ORANGE, ROUND, 0, 134, -34, 40, 1)),
          "wide": ((CHERRY, ROUND, 0, -8, -34, 98, 0), (SKY, DROP, 38, 84, -22, 80, 0), (LIME, BEAN, -20, -106, -18, 80, 0), (LEMON, HEART, -14, 152, -16, 62, 1), (GRAPE, ROUND, 0, -178, -8, 48, 0), (ORANGE, ROUND, 0, 206, -4, 36, 1))}


def sweet(color, shape, turn, sugar, seed):
    """One sweet as the icons have it: linear color, where it is, and the color of the light that it lets through."""
    m = poured.fit([(color, turned(shape, turn) if turn else shape)], .4, 104)[0][0]; m = poured.melt(m, 5); a, pale = poured.jelly(m, color, np.random.default_rng(seed), sugar, 0); 
    e = poured.edt(m > .5) / K; r = max(e.max(), 1); u = (poured.XS - 54) * .6 + (poured.YS - 54) * .8; near = poured.step(8, -46, u); a = a * (1 - .30 * near * np.clip(e / 6, 0, 1))[..., None]; w = (poured.XS - 54) * .8 - (poured.YS - 54) * .6; hot = np.exp(-((u + w * w * .011 - 28) / 13) ** 2) * np.clip(e / 9, 0, 1) * (.5 if sugar else 1); a = a + (1 - a) * hot[..., None] * (.10 + .34 * np.asarray(pale, F))      # thicker than an icon: darker toward the light, a hot place where it gathers
    if not sugar: v = (poured.XS - 54) * .8 - (poured.YS - 54) * .6; q = np.exp(-((u + 27 + v * v / 90) / 3.2) ** 4) * poured.step(17, 9, np.abs(v + 2)); a = a + (1 - a) * (.62 * q * np.clip(e / 4, 0, 1))[..., None]      # the window
    return np.clip(a, 0, 1), m, np.array(poured.rgb(color), F)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H = 390 if tall else 180; hh, ww = x.shape
    # ---- the table: dark boards, the grain runs across, a little wax on it
    t = (y + H) / (2 * H); a = np.stack([np.interp(t, (0, .36, 1), [float(lin(v)[j]) for v in c["wood"]]) for j in range(3)], -1).astype(F); bend = y + 7 * fbm(x * .006, y * .011, 3, 4); rings = fbm(x * .004, bend * .10, 4, 5); fine = fbm(x * .020, bend * .85, 3, 6); pore = np.clip(fbm(x * .035, bend * 1.5, 2, 9) - .55, 0, 1); a = a * (1 + .17 * rings + .055 * fine - .30 * pore)[..., None]
    cy = -90 if tall else -26; pool = np.exp(-((x + 20) / (190 if tall else 230)) ** 2 - ((y - cy) / (150 if tall else 95)) ** 2); a = a * (.86 + .42 * pool)[..., None]
    # ---- the sweets, one after the other
    front = np.zeros((hh, ww), F); depth = np.full((hh, ww), .25, F); tint = np.array(c["tint"], F); q = 4; lo = np.zeros((hh // q + 1, ww // q + 1), F); all_ = []
    for j, (color, shape, turn, cx, cy, size, sugar) in enumerate(PLACES[name]):
        b, m, pale = sweet(color, shape, turn, sugar, j + 3); z = round(size * k * 108 / 104); fit = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).resize((z, z), Image.LANCZOS)).clip(0, 1); col = np.stack([fit(b[..., v]) for v in range(3)], -1) ** 2.2; mk = fit(m)
        x0, y0 = round((cx - x[0, 0]) * k - z / 2), round((cy - y[0, 0]) * k - z / 2); xa, xb = max(0, x0), min(ww, x0 + z); full = np.zeros((hh, ww), F); full[y0:y0 + z, xa:xb] = mk[:, xa - x0:xb - x0]; all_.append((full, col, mk, x0, y0, xa, xb, z, size, pale))
    for full, *_, size, pale in all_:                       # first the light behind each of them, long, and gathered in its middle
        s = np.asarray(Image.fromarray(full).resize((ww // q, hh // q), Image.BOX), F); far = np.zeros_like(s); core = np.zeros_like(s); e = size * k / q
        for n in range(3, 15): u = n / 14; dx, dy = round(e * .40 * u), round(e * .50 * u); v = np.zeros_like(s); v[dy or None:, dx or None:] = s[:s.shape[0] - dy, :s.shape[1] - dx]; far = np.maximum(far, v * (1 - u) ** 1.5)
        dx, dy = round(e * .20), round(e * .26); core[dy:, dx:] = s[:-dy, :-dx]; core = blur(core, e * .11) ** 2.4; far = blur(far, e * .07); up = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).resize((ww, hh), Image.BICUBIC)).clip(0, 1); light = pale ** 2.0 + .03
        near = blur(full, 2.6 * k); a = a * (1 - .45 * near)[..., None]; a = a + (up(far) * .30 + up(core) * .62)[..., None] * light * c["lies"] * (1 + .22 * rings - .3 * pore)[..., None]
    g = np.random.default_rng(5)
    for _ in range(330):                                    # sugar that has come off; none behind the clock, little behind the icons
        p = PLACES[name][g.choice((3, 5))]; r, v = abs(g.normal(0, .62)) * p[5] + p[5] * .3, g.uniform(0, 2 * math.pi); u, v, z = p[3] + r * math.cos(v), p[4] + r * .7 * math.sin(v), g.uniform(.35, .8)
        if v < (-150 if tall else -60) or v > (-4 if tall else 24) or abs(u) > x.max(): continue
        ya, xa = int((v - y[0, 0] - 3) * k), int((u - x[0, 0] - 3) * k); o = (slice(max(0, ya), ya + int(6 * k)), slice(max(0, xa), xa + int(6 * k))); X, Y = x[o] - u, y[o] - v; w_ = g.uniform(0, 1.5); A, B = np.abs(X * math.cos(w_) + Y * math.sin(w_)), np.abs(Y * math.cos(w_) - X * math.sin(w_)); m = cover(np.maximum(A, B) - z, 1.5 / k); a[o] = a[o] * (1 - .4 * np.exp(-((X - z * .8) ** 2 + (Y - z) ** 2) / (z * 1.3) ** 2))[..., None]; a[o] = mix(a[o], (lin("#FFF2E6") * tint * c["sugar"] * (.5 + .6 * g.uniform()))[None, None] * (1.1 - .3 * (X + Y) / z)[..., None], m)
    for full, col, mk, x0, y0, xa, xb, z, size, pale in all_:
        o = (slice(y0, y0 + z), slice(xa, xb)); u = slice(xa - x0, xb - x0); f = mk[:, u, None]; body = col ** (1.06 if i == 1 else 1.42) * tint * (1 if i == 1 else 1.22); under = a[o] * .16; a[o] = a[o] * (1 - f) + (body[:, u] * .92 + under) * f; front = np.maximum(front, full); depth = np.maximum(depth, full * (.55 + size / 330))
    a = a * (1 - .18 * np.clip(np.abs(x) / x.max() - .5, 0, 1) ** 1.5)[..., None]
    return grain(film(a), .004), front, blur(depth, 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Spilled Sweets", "about": "A few large sweets of clear jelly on a dark table; the light goes through them and lies on the wood in their color.", "added": "2026-12-28", "tags": ["sweets", "jelly", "table", "light", "day and night"]}, paint, {"tall": (390 - 177) / 780, "wide": (180 - 85) / 360}, over=1.5, jobs=2, lights=(1, 3))
