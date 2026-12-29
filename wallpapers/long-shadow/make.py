"""A town square of polished cement from straight above, toward evening. Someone rides across it, small, under a straw hat, a black cat in the basket; the long shadow shows who it is. One curve of brass in the floor, a darker field beyond it, else nothing. By night the shadow is the moon's, and the lamp of the bicycle lays a warm cone on the ground. The wide picture has the curve across the whole square and a bench far off.
The floor and all that lies on it is drawn with tools/styles/cement.py. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
from render import SCENE
from two import both, fine
from cement import *

U = 4.                                                     # pixels of the picture to a unit of the cement
STRAW = "#DDB062"
CHIPS[STRAW] = ("#C4934A", "#EBCB8C")
# wheels: where they stand. meter: pixels. along, up: a meter of the way, a meter of height in the shadow. curve: middle and radius of the brass. bench: where, if there is one
PLACE = {"tall": dict(wheels=(706., 885.), meter=146., along=(146., -10.), up=(-134., -167.), curve=(300., 2060., 1050.), bench=None),
         "wide": dict(wheels=(1330., 655.), meter=140., along=(140., -9.), up=(-122., -148.), curve=(1200., 5742., 5000.), bench=(400., 560.))}


class Floor:
    """What the shadow is drawn on: a, z are meters along the way and meters above the ground."""
    def __init__(f, W, H, at, along, up, m, q=3): f.q, f.at, f.a, f.z, f.m = q, np.array(at), np.array(along), np.array(up), m * .59; f.im = Image.new("L", (W * q, H * q), 0); f.D = ImageDraw.Draw(f.im)
    def to(f, p): return [tuple((f.at + a * f.a + z * f.z) * f.q) for a, z in path(p)]
    def line(f, p, w): r = w * f.m * f.q; [f.D.ellipse([x - r, y - r, x + r, y + r], fill=255) for x, y in f.to(even(p, .006))]
    def blob(f, p): f.D.polygon(f.to(p), fill=255)


def rider(f):
    for a in (-.53, .53):
        f.line(arc(a, .34, .325, 0, 360, n=90), .034); [f.line([(a, .34), (a + .32 * math.cos(t), .34 + .32 * math.sin(t))], .010) for t in np.arange(10) * math.pi / 5 + .2]; f.line([(a, .34), (a + .01, .345)], .06)
    for p in ([(-.53, .34), (-.04, .30), (.36, .76), (-.17, .74), (-.53, .34)], [(-.04, .30), (-.20, .90)], [(.53, .34), (.33, .96), (.45, 1.02)]): f.line(p, .034)
    f.blob([(-.34, .90), (-.08, .90), (-.10, .95), (-.32, .97)]); f.line(arc(-.04, .30, .085), .03)
    f.line([(-.20, .98), (.17, .80), (.05, .20)], .125); f.line([(.05, .17), (.17, .17)], .07); f.line([(-.18, .98), (.10, .66), (-.13, .42)], .115); f.line([(-.13, .40), (-.02, .38)], .07)
    f.blob([(-.33, .93), (-.36, 1.12), (-.20, 1.42), (.02, 1.54), (.16, 1.46), (.12, 1.28), (-.02, 1.10), (-.04, .92)]); f.line([(.06, 1.42), (.22, 1.15), (.43, 1.04)], .075); f.line([(.08, 1.46), (.14, 1.58)], .10); f.blob(arc(.17, 1.68, .115)); f.blob(arc(.15, 1.73, .235, ry=.032)); f.blob([(.03, 1.74), (.06, 1.88), (.25, 1.89), (.28, 1.74)])
    f.blob([(.50, .82), (.80, .82), (.86, 1.08), (.46, 1.08)]); f.blob(arc(.68, 1.17, .105, ry=.095)); f.blob([(.585, 1.20), (.59, 1.34), (.67, 1.25)]); f.blob([(.775, 1.20), (.77, 1.34), (.69, 1.25)])


def bench(f):
    for z0, z1 in ((.40, .46), (.62, .70), (.78, .86)): f.blob([(-.85, z0), (.85, z0), (.85, z1), (-.85, z1)])
    for a in (-.66, .66): f.line([(a, 0), (a, .84)], .05)


def braid(s, p, c, r, pitch, no):
    """Straw laid round and round over what was just cast: rings, and the plait across them."""
    a, b, sl = s.cut(path(p), 1); y, x = np.mgrid[sl[0], sl[1]].astype(F) / s.k; q = np.hypot(x - c[0], y - c[1]) + .10 * cloudy(x, y, 2.4, no); n = np.floor(q / pitch); z = q / pitch - n; t = np.arctan2(y - c[1], x - c[0]) / (2 * np.pi); m = np.round(2 * np.pi * (n + .5) * pitch / (pitch * 1.25)) + 1
    w = np.abs(np.mod(t * m + z * .5 + .5 * np.mod(n, 2), 1) - .5) * 2; s.C[sl] *= (1 + s.on[sl] * (.30 * (np.sin(np.pi * z) - .72) + .16 * (w - .5)))[..., None]


def paint(name, i, over):
    P = PLACE[name]; W, H = SCENE[name]; day = i == 1; B, M = np.array(P["wheels"]), P["meter"]; up = np.array(P["up"]); G1, G2 = ("#A8523B", "#823A33") if day else ("#2A355F", "#1C2344")
    CHIPS[G1] = ("#AC5A45", "#AC5A45", "#974936", "#974936", "#B9705A", "#8E4540") if day else ("#2F3A65", "#2F3A65", "#222B50", "#222B50", "#3B4775", "#29406A"); CHIPS[G2] = ("#8C4139", "#8C4139", "#78342E", "#78342E", "#97503F", "#6F3032") if day else ("#222A4E", "#222A4E", "#171D3A", "#171D3A", "#2A3459", "#1E2F50")
    s = Slab(W / U, H / U, U * over, 0, True); s.U[:] = 1; s.on[:] = 1; y, x = np.mgrid[0:s.H, 0:s.W].astype(F) / s.k; X, Y = x * U, y * U; frame = box(-10, -10, W / U + 10, H / U + 10); zero = np.array((0, 0))
    # the floor; its chips grow quiet where the shadow lies
    s.no = 1; flat = s.cement(frame, G1, zero, x, y, 1.25, 0); chips = s.cement(frame, G1, zero, x, y, 1.25, .20) - flat; far = lambda c, t: np.hypot(X - c[0] - t[0], Y - c[1] - t[1])
    e = up * 1.9; t = np.clip(((X - B[0]) * e[0] + (Y - B[1]) * e[1]) / (e @ e), 0, 1); near = 1 - step(120, 260, np.hypot(X - B[0] - t * e[0], Y - B[1] - t * e[1])); s.C[:] = flat + chips * (1 - .86 * near)[..., None]
    cx, cy, r = P["curve"]; w = math.degrees(math.asin(min(1, (max(cx, W - cx) + 60) / r))); s.field(np.concatenate([arc(cx, cy, r, 270 - w, 270 + w, n=420), [(W + 80, H + 400), (-80, H + 400)]]) / U, G2, w=1.3, big=1.25, share=.14)
    # the shadows
    f = Floor(W, H, B, P["along"], up, M); rider(f)
    if P["bench"]: f.at = np.array(P["bench"]); f.a = np.array((M * .99, M * .12)); bench(f); f.at = B
    m = np.asarray(f.im.resize((s.W, s.H), Image.BILINEAR, reducing_gap=2), F) / 255; b1, b2 = (np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(v * over)), F) / 255 for v in ((.7, 3.6) if day else (1.5, 5.))); q = np.clip(np.hypot(X - B[0], Y - B[1]) / 480, 0, 1); m = b1 * (1 - q) + b2 * q
    s.L *= 1 - m * (.68 if day else .52); s.C *= 1 - m[..., None] * (1 - np.array([.92, .80, 1.12] if day else [.8, .85, 1.], F))
    if day: s.C *= np.array([.86, .82, .84], F)
    # who throws them, from straight above
    s.U[:] = 0; s.U[0, 0] = 1; o = dict(high=1.3, lift=.4, share=.10, big=.22)
    if P["bench"]:
        T = lambda p: (np.array(P["bench"]) + path(p) * M @ np.array([[.993, .12], [-.12, .993]])) / U
        for a in (-.66, .66): s.cast(T(rr(a - .035, -.36, a + .035, .24, .03)), NIGHT, **o)
        for v in (-.33, -.16, -.03, .10): s.cast(T(rr(-.85, v, .85, v + (.075 if v < -.3 else .105), .03)), STRAW, **o)
    T = lambda p: (B + path(p) * M @ np.array([[1, -.068], [.068, 1]])) / U
    for a in (1, -1): s.cast(T(bar([(a * .24, 0), (a * .88, 0)], .06)), NIGHT, **o)
    p = T(rr(.52, -.17, .84, .17, .06)); s.cast(p, STRAW, **o); braid(s, p, T([(.68, 0)])[0], 1, 1.15, 5); s.field(T(rr(.565, -.125, .795, .125, .04)), BRICK, w=.1, share=0); s.cast(T([(.60, -.125), (.665, -.085), (.735, -.075), (.765, 0), (.735, .075), (.665, .085), (.60, .125), (.605, .05), (.595, 0), (.605, -.05)]), NIGHT, high=.7, lift=.3, share=0)
    s.cast(T(bar([(.33, -.36), (.42, -.27), (.43, 0), (.42, .27), (.33, .36)], .055)), NIGHT, **o)
    s.cast(T(joined(arc(-.06, 0, .13, 90, 270, .27), [(.10, -.31), (.33, -.35), (.36, -.28), (.16, -.20)], [(.16, .20), (.36, .28), (.33, .35), (.10, .31)])), CREAM, **o)
    a = np.arange(0, 360, 6); r = .245 * (1 + .022 * np.sin(np.radians(a * 3 + 40)) + .014 * np.sin(np.radians(a * 7)) + .02 * (dice(a, 3) - .5)); c = T([(.06, 0)])[0]
    p = T(np.stack([.06 + r * np.cos(np.radians(a)), r * np.sin(np.radians(a))], 1)); s.cast(p, STRAW, high=.9, lift=1.0, share=0); braid(s, p, c, r, 1.02, 6)
    s.cast(T(disc(.06, 0, .142)), NIGHT, high=.7, lift=.35, share=0); p = T(disc(.055, -.005, .112, .104)); s.cast(p, STRAW, high=2.2, lift=.35, share=0); braid(s, p, c, r, .92, 7)
    s.U[0, 0] = 0; body = s.U.copy(); C = s.C * s.L[..., None] + (s.S * .30)[..., None]
    if day: C = C * (1.02 + .16 * np.clip((X * .5 + Y * .86 - 900) / 1500, -.6, 1))[..., None] * np.array([1.03, 1., .95], F)
    else:
        d = (Y - B[1] + 9, X - B[0] - M * .84); a = np.arctan2(*d); r = np.hypot(*d); cone = np.exp(-((a + .065) / .30) ** 2) * np.exp(-r / 185) * step(0, 14, r) * (1 - body); glint = np.clip(chips.mean(-1) * 16, 0, 1); C = C * np.array([.80, .86, 1.], F) + (cone * (1 + 1.5 * glint))[..., None] * np.array([.86, .55, .10], F)
    return fine(np.clip(C, 0, 1) ** 2.2, .004), body, np.clip(.22 + .5 * body, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Long Shadow", "about": "Someone rides across the square with a cat in the basket. By day the sun draws the shadow, at night the moon.", "added": "2026-12-29", "tags": ["shadow", "bicycle", "cat", "square", "terrazzo", "evening", "red", "blue", "calm", "day and night"]}, paint, {"tall": .2165, "wide": .24}, over=1.5, jobs=2, quality=92)
