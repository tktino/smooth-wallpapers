"""A few large sweets, spilled on blue sugar paper. The light goes through the jelly and lies on the paper beside it in its color. The sweets are poured as those of the icons, tools/styles/molded.py. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
import molded
from molded import ANIS, BLACK, CHERRY, GRAPE, LEMON, LIME, ROSE, SKY, HEART, THINGS, ball, bear, box, disc, ring, move, turned
from board import *

DAY = dict(paper=("#2F5C78", "#3A6C88", "#2F5E7A"), tint=(1, 1, 1), lies=1.35, dark=.62)
NIGHT = dict(paper=("#173247", "#22435A", "#193649"), tint=(.50, .47, .60), lies=.80, dark=.55)
_one = lambda q: q if isinstance(q, list) else [q]
SWEETS = {
    "bear": lambda t: _one(bear(CHERRY, 0, 0, 1, t)),
    "slice": [p for p in THINGS["clock"] if p.get("color") not in (ANIS, BLACK)],
    "wheel": [p for p in THINGS["video"][1:]],
    "heart": lambda t: [dict(color=ROSE, body=[(move(HEART, 0, 0, 1, t),)], h=22, slope=24, dip=0, sugar=.6, air=0)],
    "cub": lambda t: _one(bear(LIME, 0, 0, 1, t)),
    "hoop": [dict(color=SKY, body=[(disc(54, 54, 48) + ring(54, 54, 19),)], h=22, slope=14, dip=0, melt=2, air=4)],
    "piece": lambda t: [dict(of="chocolate", color="#8E4A22", body=[(turned(box(8, 8, 92, 92, 16), t),)], h=22, slope=13, dip=0, melt=5, cuts=[(turned("M26 30L82 78M26 54L58 82M50 26L82 54", t), 4, 5, 1)])],
    "red": [ball(54, 54, 48, CHERRY)], "yellow": [ball(54, 54, 48, LEMON)], "violet": [ball(54, 54, 48, GRAPE)]}
# what, middle, size, turned by; the later ones lie on the earlier ones
PLACES = {"tall": (("wheel", 62, -119, 92), ("bear", -50, -90.5, 149, -16), ("slice", 122, -57, 86), ("heart", -142, -48, 70, 14), ("piece", 40, -42, 50, 18), ("cub", -132, -116, 64, 62), ("hoop", 150, -128, 48), ("red", 82, -24, 11), ("yellow", -92, -22, 11), ("violet", 4, -17, 11)),
          "wide": (("wheel", 66, -45, 76), ("heart", -98, -50, 64, -24), ("bear", -34, -32.6, 101, 42), ("slice", 112, -20, 66), ("hoop", 196, -48, 50), ("piece", 178, -21, 38, 40), ("cub", -170, -20, 60, 118), ("red", 146, -68, 9), ("yellow", -116, 2, 9), ("violet", 30, 6, 9), ("yellow", 238, -4, 9), ("red", -214, -56, 9))}


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H = 390 if tall else 180; hh, ww = x.shape
    # ---- the paper: blue and rough, with short fibers and soft waves
    t = (y + H) / (2 * H); a = np.stack([np.interp(t, (0, .40, 1), [float(lin(v)[j]) for v in c["paper"]]) for j in range(3)], -1).astype(F)
    wave = fbm(x * .010 + y * .004, y * .012, 3, 4); fiber = fbm(x * .55 + y * .20, y * .16 - x * .06, 2, 7); speck = fbm(x * .42, y * .42, 2, 9); a = a * (1 + .10 * wave + .050 * fiber + .045 * speck)[..., None]
    cy = -84 if tall else -20; a = a * (.92 + .22 * np.exp(-((x + 20) / (200 if tall else 240)) ** 2 - ((y - cy) / (150 if tall else 95)) ** 2))[..., None]
    # ---- the sweets, one after the other
    front = np.zeros((hh, ww), F); depth = np.full((hh, ww), .25, F); tint = np.array(c["tint"], F); room = molded.step(0, 6, np.minimum.reduce([molded.XS, molded.YS, 108 - molded.XS, 108 - molded.YS]))
    for j, (what, cx, cy, size, *turn) in enumerate(PLACES[name]):
        body, whole, dark, lit = molded.pour(SWEETS[what](*turn) if turn else SWEETS[what], j + 11, 78); z = round(size * k * 108 / 78); fit = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).resize((z, z), Image.LANCZOS), F)
        x0, y0 = round((cx - x[0, 0]) * k - z / 2), round((cy - y[0, 0]) * k - z / 2); xa, xb, ya, yb = max(0, x0), min(ww, x0 + z), max(0, y0), min(hh, y0 + z); o, u = (slice(ya, yb), slice(xa, xb)), (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
        m, d = (fit(v).clip(0, 1)[u] for v in (whole, dark * room)); L, B = (np.stack([fit(v[..., n])[u] for n in range(3)], -1).clip(0, 1.1) for v in (lit * room[..., None], body * whole[..., None]))
        a[o] = a[o] * (1 - c["dark"] * d)[..., None] + L * c["lies"] * (1 + .12 * fiber[o])[..., None] * tint; a[o] = a[o] * (1 - m)[..., None] + B * .97 * tint; front[o] = np.maximum(front[o], m); depth[o] = np.maximum(depth[o], m * (.55 + size / 330))
    return grain(film(a), .004), front, blur(depth, 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Spilled Sweets", "about": "A few large sweets on blue sugar paper; the light goes through the jelly and lies on the paper in its color.", "added": "2026-12-28", "tags": ["sweets", "jelly", "paper", "light", "day and night"]}, paint, {"tall": .258, "wide": .236}, over=1.5, jobs=2, lights=(1, 3))
