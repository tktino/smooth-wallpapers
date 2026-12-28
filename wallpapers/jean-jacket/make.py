"""Dark denim from near: one seam, one pocket, and a few embroidered patches sewn on between the clock and the icons. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
from board import *
import patches
from patches import disc, box, petals, star, RED, NAVY, GOLD, CREAM, SEA, SKY, PINK, FOREST, LEAF, BROWN, ORANGE, INK, VIOLET

DAY = dict(cloth="#2B4470", deep="#22375F", pale="#6F8DBB", gold="#D9923A", rivet="#C98B55", light=1.0, sewn=(1.0, 1.0, 1.0))
NIGHT = dict(cloth="#131C36", deep="#0E152B", pale="#33456F", gold="#A8703A", rivet="#8A6650", light=.96, sewn=(.60, .60, .74))
patches.THINGS.update(
    ringed=[CREAM, INK, (VIOLET, disc(54, 54, 32), -20), (PINK, "M25 41C38 48 70 46 83 40A32 32 0 0 1 86 52C68 60 38 60 22 54A32 32 0 0 1 25 41Z", -20), (GOLD, "M24 66C6 80 0 90 6 92C20 98 88 58 102 24C104 16 92 18 82 28", 8, "line"), (SKY, disc(66, 74, 5), 0)],
    mushroom=[SKY, NAVY, (CREAM, "M38 58H70C70 74 76 88 78 96C70 106 38 106 30 96C32 88 38 74 38 58Z", 90), (RED, "M2 58C2 22 26 4 54 4S106 22 106 58C90 68 18 68 2 58Z", 0), (CREAM, disc(34, 34, 10), 90), (CREAM, disc(68, 24, 8), 90), (CREAM, disc(82, 48, 8), 90), (CREAM, disc(54, 52, 6), 90), (LEAF, "M12 106C12 92 24 90 30 100C36 92 44 98 44 106Z", 90)],
    bolt=[GOLD, NAVY, (ORANGE, "M62 2L16 62H48L38 106L92 42H58L74 2Z", -45)],
    daisy=[LEAF, FOREST, (CREAM, petals(54, 54, 40, 11, 8), 0), (GOLD, disc(54, 54, 17), -40)],
    berry=[PINK, FOREST, (RED, "M54 106C26 90 6 62 12 38C18 22 40 20 54 28C68 20 90 22 96 38C102 62 82 90 54 106Z", -45), (LEAF, "M54 34L30 40L36 24L18 14L42 14L54 2L66 14L90 14L72 24L78 40Z", 90), (GOLD, "M32 54V60M54 50V56M76 54V60M43 72V78M65 72V78", 5, "line")],
    comet=[SKY, NAVY, (ORANGE, "M58 40L6 78L46 62L14 104L74 58Z", -45), (GOLD, star(74, 34, 34, 15), -40)])


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; W, H = (180, 390) if tall else (283, 180); night = i == 3; soft = 1.5 / k
    hem = -21 if tall else 12; seam = W - 16; left = -W + 2.5
    # ---- where the cloth is thick, and where years have rubbed it
    pocket = np.maximum(hem - y, left - x); fold = np.clip(-(x - seam) / 1, -99, 99); worn = fbm(x * .012, y * .012, 4, 3); pucker = noise(x * .02, y * .16, 4)

    def cloth(u, v, seed):
        """Twill: strong blue threads down, pale ones across that show as short slanting dots."""
        run = fbm(u * .55, v * .012, 3, seed); cross = fbm(u * .012, v * .55, 3, seed + 1); twill = np.sin((u * 1.0 + v * .62) * 2 * math.pi / 2.7 + .9 * noise(u * .10, v * .10, seed + 2)); dots = np.clip(.5 + .5 * np.sin(v * 2 * math.pi / 1.15 + u * .5), 0, 1); fleck = np.clip(twill, 0, 1) ** 2 * (.35 + .65 * dots)
        base = mix(lin(c["deep"]), lin(c["cloth"]), .55 + .30 * worn + .18 * run) * (1 + .10 * run + .07 * cross + .075 * twill)[..., None]; return mix(base, lin(c["pale"]), fleck * (.105 + .035 * worn + .03 * run))
    a = cloth(x, y, 20); over_ = cloth(x * 1.0 + 31, y + 9, 40) * 1.03; on = cover(pocket, soft)
    # ---- the pocket lies on the jacket: its shadow, then its thick edge
    a = a * (1 - .42 * np.exp(-np.clip(pocket, 0, 99) / 3.2) * (pocket > 0))[..., None]; a = mix(a, over_, on); rim = -pocket
    ridge = lambda d, wide: np.exp(-(d / wide) ** 2)
    a = mix(a, lin(c["pale"]), ridge(rim - .9, .8) * (.26 + .16 * pucker) * on); a = a * (1 + .10 * ridge(rim - 5, 3) * on - .10 * ridge(rim - 11.4, 1.0) * on)[..., None]
    # ---- the one seam, two layers folded into each other, from top to bottom
    d = x - seam; a = a * (1 - .38 * np.exp(-np.clip(-d, 0, 99) / 2.4) * (d < 0))[..., None]; a = np.where((d > 0)[..., None], cloth(x - 13, y + 77, 60) * (1.05 + .05 * pucker)[..., None], a); a = mix(a, lin(c["pale"]), ridge(d - .8, .75) * (.24 + .16 * pucker))

    def sew(a, along, off, mask):
        """Thick yellow thread: stitches with a round body, a small dip in the cloth at both ends."""
        n = np.floor(along / 6.4); t = (along / 6.4 - n) * 6.4 - 3.2; q = np.hypot(np.maximum(np.abs(t) - 1.75, 0), off + .10 * noise(n, 0 * n, 8)); m = cover(q - .95, soft) * mask; dip = np.exp(-(np.hypot(t, off) / 2.6) ** 2 * .8); hole = np.exp(-(np.hypot(np.abs(t) - 3.0, off) / .8) ** 2)
        a = a * (1 - (.20 * dip + .35 * hole) * mask)[..., None]; twist = .5 + .5 * np.sin((along * 1.2 + off * 2.2) * 2.6); body = lin(c["gold"]) * ((.66 + .44 * np.sqrt(np.clip(1 - (q / .95) ** 2, 0, 1))) * (.86 + .2 * twist) * (1 - .22 * np.clip(off, -1, 1)))[..., None]; return mix(a, body, m)
    for g in (4.6, 10.2): a = sew(a, x, y - hem - g, on * (x > left + g - 1) * (x < seam)); a = sew(a, y, x - left - g, on * (y > hem + g))
    for g in (4.2, 10.4): a = sew(a, y + 2, d - g, (d > 0) * 1.0)
    # ---- two rivets hold the corners of the pocket
    for u, v in ((left + 16.5, hem + 16), (seam - 9, hem + 16)):
        q = np.hypot(x - u, y - v); a = a * (1 - .5 * np.exp(-(np.clip(np.hypot(x - u - .8, y - v - 1.2) - 4.2, 0, 99) / 1.6) ** 2))[..., None]; lit = np.clip(-((x - u) * .6 + (y - v) * .8) / 4.6, -1, 1); face = np.where(q < 2.0, -.7 * lit, np.where(q < 3.2, .15, lit)); a = mix(a, lin(c["rivet"]) * np.clip(.62 + .52 * face, .1, 1.3)[..., None], cover(q - 4.7, soft))
    # ---- the patches
    rows = [("ringed", -92, -108, 128, -8), ("mushroom", 84, -94, 104, 7), ("bolt", 2, -148, 62, 10), ("daisy", -10, -66, 66, -6)] if tall else [("ringed", -192, -38, 98, -8), ("berry", -96, -30, 72, 9), ("mushroom", 2, -38, 92, -5), ("bolt", 86, -42, 66, 12), ("comet", 176, -34, 88, 4)]
    for q, u, v, size, turn in rows:
        n = round(size * k); im = patches.made(q).resize((n, n), Image.LANCZOS).rotate(turn, Image.BICUBIC); r = np.asarray(im, F) / 255; X, Y = round((u + W if tall else u + x.shape[1] / k / 2) * k - n / 2), round((v + H) * k - n / 2)
        X = max(0, min(X, a.shape[1] - n)); m = np.zeros(x.shape, F); m[Y:Y + n, X:X + n] = r[..., 3]; f = np.zeros_like(a); f[Y:Y + n, X:X + n] = r[..., :3] ** 2.2
        a = a * (1 - .30 * blur(m, 2.6 * k) * (1 - m))[..., None]; o = int(1.3 * k); low = np.zeros_like(m); low[o:, o // 2:] = m[:-o, :-(o // 2)]; a = a * (1 - .55 * blur(low, .8 * k) * (1 - m))[..., None]; a = mix(a, f * np.array(c["sewn"], F) * .93 * (1 + .05 * worn)[..., None], m)
    # ---- light from the upper left lies on the middle; the top stays deep for the clock
    cy = -90 if tall else -30; near = np.exp(-(((x + 30) / (230 if tall else 300)) ** 2 + ((y - cy) / (120 if tall else 90)) ** 2)); a = a * (.90 + (.22 if not night else .40) * near + .05 * worn)[..., None]
    depth = np.where(pocket < 0, .6, .4).astype(F)
    return grain(film(a * c["light"]), .005), np.zeros_like(x), blur(depth, 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Jean Jacket", "about": "Dark denim from near: one seam, one pocket and a few embroidered patches.", "added": "2026-12-28", "tags": ["denim", "patches", "embroidery", "blue", "day and night"]}, paint, {"tall": (390 - 178) / 780, "wide": (180 - 84) / 360}, over=1.5, jobs=2, lights=(1, 3))
