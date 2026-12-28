"""A low kidney table of the nineteen fifties with a lamp and one leaf, printed in a few muted colors with sprayed grain and an ink line laid a little beside them, the way of the icons Mid-Century. By night the lamp is lit. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import *
from render import SCENE
from PIL import ImageDraw

INK = "#1B1622"
# every color: itself, its shade, its light
DAY = dict(wall=("#1D6A72", "#124E58", "#2B7F84"), floor=("#174A55", "#0F3742"), rug=("#5A2C38", "#3F1D2C"), ring="#6E3840", wood=("#E09A2C", "#9A4A1C", "#FFCB66"), edge=("#A8551F", "#6A2C18", "#D98A3C"), leg=("#7A3D22", "#3E1B18", "#B4683A"), brass=("#E9B24A", "#9C5F1E", "#FFE09A"),
           shade=("#F3E3BE", "#D09A55", "#FFF9E8"), lamp=("#D2512E", "#7E2028", "#F58A58"), vase=("#F1E2C0", "#C08E5A", "#FFFAEC"), leaf=("#7E9438", "#3F5A28", "#B7C763"), book=("#D2512E", "#8A2428", "#F08050"), book2=("#EBD9B0", "#C09058", "#FFF6E0"), cup=("#2C9AA0", "#0F5A68", "#6CC8C2"))
NIGHT = dict(wall=("#0E2C3C", "#081C2A", "#133A4A"), floor=("#0A1F2C", "#061520"), rug=("#26142A", "#190D1E"), ring="#321B32", wood=("#A8662A", "#5A2A1C", "#F0B050"), edge=("#6E3520", "#3A1818", "#B06A30"), leg=("#432220", "#1E0E16", "#7A4428"), brass=("#A87C34", "#5E3A1C", "#E8BE6A"),
             shade=("#FFD98A", "#F09A3A", "#FFF4CC"), lamp=("#96362A", "#4A1424", "#E07040"), vase=("#A89478", "#5E4A50", "#F0D4A0"), leaf=("#4C6430", "#22381F", "#93A050"), book=("#8E3228", "#4A1620", "#D06038"), book2=("#A08C68", "#5C4640", "#E8CC94"), cup=("#1C6470", "#0C3644", "#4A9A98"))


def moved(m, dx, dy):
    dx, dy = round(dx), round(dy); q = np.pad(m, ((abs(dy), abs(dy)), (abs(dx), abs(dx))), "edge"); return q[abs(dy) - dy:abs(dy) - dy + m.shape[0], abs(dx) - dx:abs(dx) - dx + m.shape[1]]


def curve(pts, closed=True, n=14):
    p = [np.array(v, float) for v in pts]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)); out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(p[-1])]


class Print:
    """A sheet for prints: shapes in units from the middle, grain sprayed on through them."""
    def __init__(s, name, over):
        w, h = SCENE[name]; s.x, s.y = grid(w, h, over=over); s.k = min(w, h) * over / 360; s.h, s.w = s.x.shape; s.a = np.zeros((s.h, s.w, 3), F); s.t, s.t2 = s.spray(5), s.spray(6)

    def spray(s, seed):
        """Fine drops, evenly spread between 0 and 1."""
        r = np.random.default_rng(seed); z = np.zeros((s.h, s.w), F)
        for size, much in ((.62, 1.0), (1.15, .6)): z += much * np.asarray(Image.fromarray(r.random((round(s.h / s.k / size), round(s.w / s.k / size))).astype(F)).resize((s.w, s.h), Image.BICUBIC))
        o = np.sort(z[::9, ::9].ravel()); return np.interp(z, o, np.linspace(0, 1, len(o))).astype(F)

    def mask(s, *rings, holes=()):
        im = Image.new("L", (s.w * 2, s.h * 2)); g = ImageDraw.Draw(im); at = lambda p: [((u * s.k + s.w / 2) * 2, (v * s.k + s.h / 2) * 2) for u, v in p]
        for p in rings: g.polygon(at(p), fill=255)
        for p in holes: g.polygon(at(p), fill=0)
        return np.asarray(im.reduce(2), F) / 255

    def line(s, rows, wide):
        im = Image.new("L", (s.w * 2, s.h * 2)); g = ImageDraw.Draw(im)
        for p in rows:
            p = (np.array(p, float) * s.k + [s.w / 2, s.h / 2]) * 2; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(2, int(l[-1] / 2))); r = wide * s.k
            for u, v in zip(np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])): g.ellipse((u - r, v - r, u + r, v + r), fill=255)
        return np.asarray(im.reduce(2), F) / 255

    def lay(s, m, c): s.a = mix(s.a, lin(c) if isinstance(c, str) else c, m)
    def dust(s, p, t=None, hard=3.4): p = np.clip(p, 0, 1); return np.clip((p - (s.t if t is None else t)) * hard + .5, 0, 1) * np.clip(p * 8, 0, 1)

    def fat(s, m, r):
        n = r * s.k; z = m
        for q in range(16): z = np.maximum(z, moved(m, n * math.cos(q * math.pi / 8), n * math.sin(q * math.pi / 8)))
        return z

    def part(s, m, three, way=60, much=.8, light=.75, ink=1, box=None):
        """One printed thing: grain of its shade thickens toward `way` (degrees, 90 is down), grain of its light on the other side, and its line laid beside it."""
        on = np.argwhere(m > .5); (v0, u0), (v1, u1) = on.min(0), on.max(0); vx, vy = math.cos(math.radians(way)), math.sin(math.radians(way)); j, i = np.mgrid[:s.h, :s.w].astype(F); q = ((i - (u0 + u1) / 2) * vx + (j - (v0 + v1) / 2) * vy) / (abs(vx) * (u1 - u0) + abs(vy) * (v1 - v0)) + .5
        d = s.dust(np.clip((q - .34) / .66, 0, 1) ** 1.3 * much); e = s.dust(np.clip((.45 - q) / .45, 0, 1) ** 1.2 * light, s.t2); c = mix(np.broadcast_to(lin(three[0]), s.a.shape), lin(three[1]), d); c = mix(c, lin(three[2]), e); s.a = mix(s.a, c, m)
        if ink: r = np.clip(s.fat(m, .55) - (1 - s.fat(1 - m, .55)), 0, 1); s.lay(moved(r, -1.3 * s.k, -1.7 * s.k) * np.maximum(m, .0), INK); s.lay(moved(r, -1.3 * s.k, -1.7 * s.k) * (1 - m) * .85, INK)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; g = Print(name, over); tall = name == "tall"; H, W = (390, 180) if tall else (180, 283); x, y = g.x, g.y; ox, oy, z = (0, -30, .93) if tall else (66, 62, .80)
    f = lambda p: [(ox + u * z, oy + v * z) for u, v in p]; el = lambda a, b, r, q=None, n=80: [(a + r * math.cos(t), b + (q or r) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    # ---- The wall: one color, darker above, with sprayed grain that is nearly its own color
    up = np.clip((y + H) / (H * 1.15), 0, 1); g.a = np.broadcast_to(lin(c["wall"][0]), g.a.shape).astype(F).copy(); g.a = mix(g.a, lin(c["wall"][1]), np.clip(1.05 - up * 1.35, 0, 1) * .75); g.a = mix(g.a, lin(c["wall"][1]), g.dust(np.clip(.62 - up * .62, 0, 1), hard=1.6) * .22)
    lx, ly = ox - 62 * z, oy - 118 * z
    if i == 1:       # the window's light: a leaning field, soft at its rim
        q = g.mask(*[f([(a, -142), (a + 62, -158), (a + 34, 20), (a - 28, 36)]) for a in (-6, 66)]); q = blur(q, 5 * g.k * z); g.a = mix(g.a, lin(c["wall"][2]), np.clip(q * .55 + g.dust(q * .6, hard=2) * .35, 0, 1))
    else:            # the lamp's light on the wall, in three rings of grain
        d = np.hypot(x - lx, (y - ly - 14 * z) * .95) / z; glow = np.clip(1 - d / 96, 0, 1); g.a = mix(g.a, lin("#B5662C"), np.clip(glow ** 1.7 * .60 + g.dust(glow ** 1.5 * .8, hard=2.4) * .24 * np.clip(glow * 2.6 - .75 + .5 * np.clip((y - ly) / (40 * z), -.5, 1), 0, 1), 0, .8))
    # ---- The floor comes without an edge; on it a rug, a kidney of its own
    low = np.clip((y - oy - 6 * z) / (70 * z), 0, 1); low = low * low * (3 - 2 * low); g.a = mix(g.a, lin(c["floor"][0]), low); g.a = mix(g.a, lin(c["floor"][1]), np.clip((y - oy - 60) / 260, 0, 1) * .9)
    if tall: rug = curve([(-150, 82), (-70, 50), (30, 54), (120, 44), (190, 82), (212, 200), (160, 318), (50, 326), (-20, 282), (-90, 292), (-164, 246), (-188, 160)])
    else: rug = curve([(-196, 128), (-120, 108), (-20, 112), (90, 100), (200, 106), (262, 132), (240, 176), (120, 190), (0, 176), (-110, 190), (-190, 164)])
    r = blur(g.mask(rug), 1.3 * g.k); g.lay(r, c["rug"][0]); g.a = mix(g.a, lin(c["rug"][1]), r * np.clip((y - (90 if tall else 110)) / (210 if tall else 70), 0, 1)); g.a = mix(g.a, lin(c["rug"][1]), r * g.dust(np.full_like(x, .30), hard=1.4) * .28)
    inner = blur(g.mask([(v[0] * .84 + (6 if tall else 6), (v[1] - (180 if tall else 146)) * .84 + (180 if tall else 146)) for v in rug]), 1.0 * g.k); g.lay(np.clip(4 * inner * (1 - inner), 0, 1) * .5, c["ring"])
    # ---- The shadow on the rug, then the table: four legs that spread, a kidney for a top
    sh = blur(g.mask(f(el(10, 98, 112, 13))), 5 * g.k * z); g.lay(np.clip(sh * .55 + g.dust(sh * .7, hard=2) * .25, 0, .75), INK)
    front = np.zeros(x.shape, F); depth = np.interp(np.clip((y + H) / (2 * H), 0, 1), [0, .5, 1], [.05, .2, .7]).astype(F)
    def put(m, three, near=.8, **k): nonlocal front, depth; g.part(m, three, **k); front = np.maximum(front, m); depth = np.where(m > .5, near, depth)
    for a, b, l in ((-46, -64, 78), (56, 72, 76)): put(g.mask(f([(a - 4.6, 4), (a + 4.6, 4), (b + 2, l), (b - 2, l)])), (c["leg"][1], INK, c["leg"][0]), .70)
    for a, b, l in ((-92, -116, 98), (92, 116, 96)):
        put(g.mask(f([(a - 6, 6), (a + 6, 6), (b + 2.6, l), (b - 2.6, l)])), c["leg"], .78, way=0); k = (b - a) / (l - 6); put(g.mask(f([(b - 3.4 - 12 * k, l - 12), (b + 3.4 - 12 * k, l - 12), (b + 2.7, l), (b - 2.7, l)])), c["brass"], .78, way=0)
    top = [(-128, -4), (-112, -19), (-66, -26), (-14, -21), (32, -21), (84, -27), (122, -15), (130, 2), (108, 15), (62, 19), (18, 12), (-22, 12), (-66, 20), (-110, 13)]
    put(g.mask(f(curve([(u, v + 8) for u, v in top]))), c["edge"], .8, way=20); put(g.mask(f(curve(top))), c["wood"], .8, way=25, much=.62)
    tm = g.mask(f(curve(top))); g.lay(g.line([f(curve(p, False)) for p in ([(-112, -6), (-70, -14), (-20, -9), (30, -9), (84, -15), (114, -6)], [(-104, 3), (-66, 7), (-20, 1), (24, 1), (66, 8), (104, 4)], [(-90, -14), (-60, -19), (-26, -16)], [(52, -17), (84, -21), (106, -14)])], .42 * z) * tm * .55, c["wood"][1])
    for a, b, r_ in ((-52, 1, 25), (26, 3, 32), (84, -1, 18)): q = blur(g.mask(f(el(a, b, r_, 5))), 1.8 * g.k * z) * tm; g.lay(np.clip(q * .45 + g.dust(q * .7, hard=2.4) * .35, 0, .8), c["wood"][1])
    # ---- The lamp: a foot like a gourd, a neck of brass, one round dome
    put(g.mask(f(curve([(-62, -52), (-52, -48), (-49, -38), (-40, -28), (-37, -14), (-45, -3), (-62, 0), (-79, -3), (-87, -14), (-84, -28), (-75, -38), (-72, -48)]))), c["lamp"], .86, way=30)
    b = g.mask(f(curve([(-62, -52), (-52, -48), (-49, -38), (-40, -28), (-37, -14), (-45, -3), (-62, 0), (-79, -3), (-87, -14), (-84, -28), (-75, -38), (-72, -48)]))); g.lay(b * g.mask(f(curve([(-92, -22), (-62, -17), (-32, -22), (-32, -15), (-62, -9.5), (-92, -15)]))), c["shade"][1] if i == 3 else c["shade"][0]); g.lay(b * g.line([f(curve(p, False)) for p in ([(-88, -26), (-62, -21), (-34, -26)], [(-88, -10.5), (-62, -5), (-34, -10.5)])], .7 * z), INK)
    put(g.mask(f([(-65.500, -82), (-58.500, -82), (-58.500, -50), (-65.500, -50)])), c["brass"], .85, way=0)
    dome = curve([(-62, -140), (-38, -135), (-20, -119), (-11, -97), (-11, -90)], False) + curve([(-11, -88), (-34, -83.500), (-62, -82), (-90, -83.500), (-113, -88)], False) + curve([(-113, -90), (-113, -97), (-104, -119), (-86, -135), (-62, -140)], False)
    dm = g.mask(f(dome)); put(dm, c["shade"], .9, way=40 if i == 1 else 270, much=.75, light=.8); g.lay(g.line([f(curve(p, False)) for p in ([(-62, -139), (-62, -83)], [(-66, -139), (-84, -122), (-90, -84.500)], [(-58, -139), (-40, -122), (-34, -84.500)])], .5 * z) * dm * (.5 if i == 1 else .35), c["lamp"][0]); put(g.mask(f(el(-62, -141.500, 4.600, 4.200))), c["brass"], .9)
    # ---- Two books and a cup
    put(g.mask(f([(-18, -10), (38, -12), (39, -3), (-17, -1)])), c["book"], .88, way=20); put(g.mask(f([(-12, -19), (34, -18), (34, -11), (-12, -10.500)])), c["book2"], .88, way=20); put(g.mask(f(curve([(24, -33), (35, -34), (36, -27), (27, -25)]) ), holes=[f(el(30, -29.500, 3.200, 2.400))]), c["cup"], .88)
    put(g.mask(f([(-3, -37), (26, -37), (24, -26), (18, -19), (5, -19), (-1, -26)])), c["cup"], .9, way=25)
    # ---- A bottle with one leaf
    stem = curve([(82, -40), (80, -62), (88, -84)], False); g.lay(g.line([f(stem)], 1.5 * z), c["leaf"][1]); front = np.maximum(front, g.line([f(stem)], 1.5 * z))
    leaf = curve([(88, -86), (70, -88), (57, -102), (60, -120), (74, -132), (96, -136), (118, -131), (128, -116), (124, -98), (108, -87)])
    cuts = [f(p) for p in ([(52, -100), (52, -108), (80, -104)], [(60, -126), (68, -136), (86, -113)], [(94, -142), (102, -140), (96, -114)], [(126, -128), (134, -118), (102, -108)], [(124, -92), (116, -84), (100, -98)], [(68, -84), (76, -82), (86, -97)])]; lm = g.mask(f(leaf), holes=cuts)
    put(lm, c["leaf"], .92, way=70); g.lay(g.line([f(curve(p, False)) for p in ([(88, -86), (92, -104), (97, -128)], [(89, -92), (76, -97), (64, -112)], [(91, -100), (82, -112), (80, -124)], [(90, -94), (106, -98), (120, -110)], [(92, -104), (104, -112), (112, -125)])], .65 * z) * lm, c["leaf"][2])
    v = curve([(82, -50), (87, -48), (87, -34), (98, -22), (99, -9), (92, -2), (76, -2), (68, -9), (68, -20), (77, -34), (77, -48)]); vm = g.mask(f(v)); put(vm, c["vase"], .92, way=20); g.lay(vm * g.line([f(curve([(60, y_), (84, y_ + 3.500), (106, y_)], False)) for y_ in (-21, -15.500, -10)], .9 * z), c["lamp"][0])
    if i == 3:       # what the lamp reaches is warm
        d = np.hypot(x - lx, y - (oy - 40 * z)) / z; g.a = mix(g.a, g.a * np.array([1.5, 1.12, .78], F) + np.array([.012, .005, 0], F), front * np.clip(1 - d / 130, 0, 1) * (1 - dm))
    return np.clip(fine(g.a, .005), 0, 1), front, depth


if __name__ == "__main__":
    both(__file__, {"name": "Kidney Table", "about": "A low table of the fifties with a lamp and one leaf, in muted colors and sprayed grain.", "added": "2026-12-28", "tags": ["table", "lamp", "leaf", "fifties", "retro", "grain", "room", "day and night"]}, paint, {"tall": .283, "wide": .335})
