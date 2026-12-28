"""Mid-Century: things of the nineteen fifties in swinging, kidney and boomerang shapes, printed in five muted colors with sprayed grain; the thin ink line lies a little beside its color.
  P(shape, color, way, much)  a printed area with grain that thickens toward `way` (degrees, 90 is down); its line is laid beside it
  N(shape, color, way, much)  the same without a line
  K(line, color, width)       a line of its own
  X(shape)                    a hole"""
from quiet import *

P = lambda d, c, way=60, much=.75: ("p", d, c, way, much, 1)
N = lambda d, c, way=60, much=.6: ("p", d, c, way, much, 0)
K = lambda d, c="k", w=2.6: ("k", L(d, "a", w) if isinstance(d, str) else d, c)
X = lambda d: ("x", d)
INKS = dict(m="#EBAE2C", t="#1C8E92", r="#DB5630", o="#8A9A3B", c="#FBEFD3", k="#2D2430", d="#125F6B", w="#FFFBF0", n="#7C3D26")
DEEP = dict(m="#C4701C", t="#0C5566", r="#96292B", o="#4F6428", c="#E2B877", k="#120D18", d="#0A3A48", w="#EBD3A2", n="#3F1B18")
GLOW = dict(m="#FFD873", t="#52BDB4", r="#F68A57", o="#B9C663", c="#FFFCF2", k="#5B4A5C", d="#2D8C92", w="#FFFFFF", n="#B0683F")
SIZE = .95


def shape(d, n):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE)], n)


def spray(n, seed):
    """Fine drops, evenly spread between 0 and 1."""
    q = noise(n, seed, n / 170, n / 170) + .55 * noise(n, seed + 1, n / 95, n / 95); o = np.sort(q[::7, ::7].ravel()); return np.interp(q, o, np.linspace(0, 1, len(o))).astype(np.float32)


def printed(parts, n):
    u = n / 108; y, x = np.mgrid[:n, :n].astype(np.float32) / n; c = np.zeros((n, n, 3), np.float32); a = np.zeros((n, n), np.float32); t, t2 = spray(n, 81), spray(n, 91); ink = hx(INKS["k"]); dot = lambda p, q: np.clip((p - q) * 5 + .5, 0, 1) * np.clip(p * 8, 0, 1)
    ms = [shape(o[1], n) for o in parts]; all_ = np.zeros((n, n), np.float32)
    for o, m in zip(parts, ms): all_ = all_ * (1 - m) if o[0] == "x" else np.maximum(all_, m)
    for o, m in zip(parts, ms):
        if o[0] == "x": a = a * (1 - m); c = c * (1 - m[..., None]); continue
        if o[0] == "k": c = c * (1 - m[..., None]) + hx(INKS[o[2]]) * m[..., None]; a = np.maximum(a, m); continue
        _, _, col, way, much, line = o; on = np.argwhere(m > .5); (y0, x0), (y1, x1) = on.min(0) / n, on.max(0) / n; vx, vy = math.cos(math.radians(way)), math.sin(math.radians(way)); s = ((x - (x0 + x1) / 2) * vx + (y - (y0 + y1) / 2) * vy) / (abs(vx) * (x1 - x0) + abs(vy) * (y1 - y0) + 1e-6) + .5
        under = np.clip(blur(np.roll(m, (round(2.4 * u), round(1.8 * u)), (0, 1)), 2.0 * u), 0, 1) * (1 - m) * a; c = c * (1 - (.50 * dot(under * .95, t))[..., None]) + ink * (.50 * dot(under * .95, t))[..., None]
        dark = dot(np.clip((s - .36) / .64, 0, 1) ** 1.35 * much * 1.05, t); light = dot(np.clip((.42 - s) / .42, 0, 1) ** 1.2 * .72, t2); q = hx(INKS[col]) * (1 - dark[..., None]) + hx(DEEP[col]) * dark[..., None]; q = q * (1 - light[..., None]) + hx(GLOW[col]) * light[..., None]
        q = q * (.975 + .05 * t)[..., None]; c = c * (1 - m[..., None]) + q * m[..., None]; a = np.maximum(a, m)
        if line: e = np.clip(around(m, .95 * u) - (1 - around(1 - m, .95 * u)), 0, 1); e = np.roll(e, (-round(1.5 * u), -round(2.2 * u)), (0, 1)) * all_; c = c * (1 - e[..., None]) + ink * e[..., None]; a = np.maximum(a, e)
    return c / np.maximum(a, 1e-3)[..., None] * (a > 0)[..., None], a


toe = lambda x, y, t: G([F("M0 -15C8 -15 11 -6 11 2S7 14 0 14S-11 9 -11 2S-8 -15 0 -15Z")], turn=t, at=(0, 0), move=(x, y))
star4 = lambda x, y, r: put("M0 -1C.10 -.25 .25 -.10 1 0C.25 .10 .10 .25 0 1C-.10 .25 -.25 .10 -1 0C-.25 -.10 -.10 -.25 0 -1Z", x, y, r)
ray = lambda a, r0, r1, w: G([F(f"M{54 - w / 2} {54 - r0}L{54 - .7} {54 - r1}H{54 + .7}L{54 + w / 2} {54 - r0}Z")], turn=a)
knob = lambda a, r, q: disc(54 + r * math.sin(math.radians(a)), 54 - r * math.cos(math.radians(a)), q)

FIFTIES = dict(
    phone=[P("M33 40H75C80 58 100 66 101 88C102 98 97 102 88 102H20C11 102 6 98 7 88C8 66 28 58 33 40Z", "r"), P("M6 20C22 2 86 2 102 20C108 27 106 42 99 44C91 46 82 43 80 36C79 31 76 29 71 29H37C32 29 29 31 28 36C26 43 17 46 9 44C2 42 0 27 6 20Z", "t", 80), P(disc(54, 70, 24), "c"), *[N(disc(54 + 15.5 * math.sin(a * math.pi / 4), 70 - 15.5 * math.cos(a * math.pi / 4), 3.7), "k") for a in range(8)], N(disc(54, 70, 7), "m")],
    messages=[P("M58 42C82 36 106 46 106 66C106 78 101 85 93 89L97 104L78 93C58 95 42 86 42 68C42 54 47 45 58 42Z", "m"), P("M44 4C70 2 88 14 88 34C88 54 70 66 46 65C42 65 38 64 35 64L14 80L18 57C8 52 2 44 2 34C2 16 20 5 44 4Z", "t"), N(disc(25, 35, 5.6), "c"), N(disc(45, 35, 5.6), "c"), N(disc(65, 35, 5.6), "c")],
    mail=[P("M8 24C36 18 72 18 100 24C105 48 105 70 101 91C70 97 38 97 7 91C3 70 3 48 8 24Z", "c"), K("M10 88C22 76 32 66 42 58M98 88C86 76 76 66 66 58"), P("M8 24C36 18 72 18 100 24C94 38 76 58 60 66C56 68 52 68 48 66C32 58 14 38 8 24Z", "o", 90), P(disc(54, 64, 12), "r"), N(star4(54, 63, 8.5), "c", 60, 0)],
    camera=[P("M20 27C20 18 24 14 32 14H44C50 14 52 18 53 27Z", "d"), P(disc(85, 21, 17), "c"), N(disc(85, 21, 9), "m"), P("M12 28H96C103 28 107 33 106 41L102 88C101 96 97 100 89 100H19C11 100 7 96 6 88L2 41C1 33 5 28 12 28Z", "r"), N("M4 60H104L103 74H5Z", "c", 0, .4), P(disc(54, 64, 29), "k"), N(disc(54, 64, 21), "t"), N(disc(54, 64, 11), "d"), N(put("M-10 4C-10 -5 -5 -10 4 -10C-1 -7 -5 -3 -6 4Z", 50, 60, .8), "w"), N(rr(12, 37, 16, 9, 3), "m")],
    photos=[P(tilt(-6, "M12 6C40 3 74 3 98 6C102 34 102 64 98 100C72 103 38 103 12 100C8 70 8 36 12 6Z"), "k", 60), N(tilt(-6, rr(19, 14, 71, 78, 3)), "c"), N(tilt(-6, "M22 17H87V89H22Z"), "m", 270, .7), N(tilt(-6, disc(65, 37, 12)), "r"), N(tilt(-6, "M22 64C34 38 44 38 54 58C60 70 74 52 87 60V89H22Z"), "t", 90), N(tilt(-6, "M22 78C40 66 62 72 87 80V89H22Z"), "o", 90), K(tilt(-6, L("M31 82V54M31 66L24 58M31 70L39 61", "a", 2.6)))],
    maps=[P("M4 60L36 52V96L4 104Z", "o"), P("M36 52L72 60V104L36 96Z", "c"), P("M72 60L104 52V96L72 104Z", "t"), K("M10 90C22 78 28 88 40 80S62 92 74 84S92 76 98 68", "k", 2.4), P("M54 2C32 2 20 17 22 36C24 54 46 64 54 90C62 64 84 54 86 36C88 17 76 2 54 2Z", "r"), N(disc(54, 34, 13), "c")],
    calendar=[P("M9 19C38 15 70 15 99 19C103 44 103 74 99 100C70 104 38 104 9 100C5 74 5 44 9 19Z", "c"), P("M9 19C38 15 70 15 99 19C101 28 101.500 36 101.500 46C70 41 38 41 6.500 46C6.500 36 7 28 9 19Z", "t", 0), N(rr(25, 5, 10, 25, 5), "k"), N(rr(73, 5, 10, 25, 5), "k"), *[N(put("M-7 -3C-6 -8 6 -7 7 -2S5 7 -1 7S-8 3 -7 -3Z", X_, Y_, .95), c) for X_, Y_, c in ((27, 62, "o"), (54, 60, "m"), (81, 62, "o"), (27, 84, "m"), (81, 84, "o"))], N(star4(54, 82, 15), "r")],
    clock=[*[N(ray(a, 24, 45, 8), "k") for a in range(0, 360, 30)], *[P(knob(a, 47, 7), c) for a, c in zip(range(0, 360, 30), "rmtrmtrmtrmt")], P(disc(54, 54, 31), "c"), K("M54 55V34M54 55L69 63", "k", 5.2), N(disc(54, 55, 4.6), "r")],
    music=[P("M36 22C36 16 39 13 45 12L92 4C98 3 102 6 102 12L101 78H88L89 34L50 42L49 88H36Z", "t", 90), P(tilt(-20, "M25 72C42 68 54 78 52 88S36 104 22 103S1 95 3 87S13 75 25 72Z", at=(27, 87)), "r"), P(tilt(-20, "M76 60C93 56 105 66 103 76S87 92 73 91S52 83 54 75S64 63 76 60Z", at=(78, 75)), "m"), N("M45 20L94 11.500V19L45 28Z", "c", 0, .3)],
    weather=[*[N(G([F(f"M68.500 13L71 {1 if a % 60 else 5}H73L75.500 13Z")], turn=a, at=(72, 36)), "r") for a in range(-60, 121, 30)], P(disc(72, 38, 25), "m", 90), P("M24 96C10 96 2 86 3 74C4 60 16 52 29 55C32 38 46 30 60 34C70 37 76 44 78 54C94 50 106 60 105 76C104 90 94 97 80 96C62 94 44 97 24 96Z", "c"), K("M18 79C32 72 48 84 62 77S84 76 90 78", "t", 3.6)],
    settings=[P(cog(54, 54, 52, 38, 8, .46, .66, 22.5), "o"), P(disc(54, 54, 26), "m"), *[N(ray(a, 6, 22, 9), "r") for a in range(0, 360, 60)], N(disc(54, 54, 8.5), "c")],
    store=[P("M12 42H96L93 98C93 102 91 104 87 104H21C17 104 15 102 15 98Z", "c"), P("M58 104V70C58 58 84 58 84 70V104Z", "r"), N(disc(78, 84, 2.4), "m"), P("M22 60C32 57 42 57 50 60C52 68 52 76 50 84C42 87 32 87 22 84C20 76 20 68 22 60Z", "m"), P("M18 6C42 2 66 2 90 6L106 38C108 50 90 56 80 46C73 55 61 55 54 46C47 55 35 55 28 46C18 56 0 50 2 38Z", "t", 90), N("M36 3.800C42 3.200 48 3 54 3V46C47 54 35 54 28 46Z", "c", 90, .6), N("M72 3.800C78 4.300 84 5 90 6L106 38C108 50 90 56 80 46Z", "c", 90, .6)],
    health=[P("M52 100C26 84 4 62 4 38C4 18 18 6 34 8C44 9 51 15 55 24C60 13 70 6 82 8C98 11 106 24 104 40C101 64 78 84 52 100Z", "r"), K("M10 54H31L42 34L56 76L67 54H97", "c", 6)],
    food=[N("M52.500 0H55.500V24H52.500Z", "k"), P("M8 78H100C102 92 94 102 80 102H28C14 102 6 92 8 78Z", "m"), P("M6 64C36 60 72 60 102 64C107 68 106 79 101 81C70 85 38 85 7 81C2 79 1 68 6 64Z", "n"), P("M3 56C30 46 78 46 105 56C109 62 103 68 97 66C88 62 86 76 77 74C69 72 68 64 60 66C51 68 52 80 43 77C35 74 38 65 29 66C21 67 19 72 12 70C5 68 0 62 3 56Z", "o", 90), P("M6 52C8 30 28 18 54 18S100 30 102 52C102 56 99 58 95 57C68 53 40 53 13 57C9 58 6 56 6 52Z", "m"), P(disc(54, 11, 9), "o"), N(disc(57, 10, 3), "r"), *[N(tilt(a, put("M0 -4C2 -2 2 3 0 4S-2 -2 0 -4Z", X_, Y_), at=(X_, Y_)), "c", 60, 0) for X_, Y_, a in ((32, 36, 40), (52, 32, 95), (74, 36, -50), (42, 46, 80), (64, 45, 100), (86, 46, -30))]],
    home=[P(rr(78, 14, 13, 66, 2), "r"), P("M54 12L92 100H16Z", "c"), N("M54 30L70 66H38Z", "m", 90), K("M54 30V66M38 66H70"), P("M44 100V76H64V100Z", "t"), N(disc(60, 88, 2.2), "c"), P("M54 1C57 1 59 2 60 5L105 95C108 102 97 107 93 100L54 23L15 100C11 107 0 102 3 95L48 5C49 2 51 1 54 1Z", "o", 90)],
    pets=[P("M68 92C88 98 102 84 98 66C96 56 98 48 104 44C98 38 87 44 86 58C85 72 84 78 72 78Z", "d"), P("M22 4L36 18C41 16 49 16 54 18L68 4C73 18 73 34 66 42C62 47 60 50 62 57C70 70 80 84 78 104H14C12 84 22 70 29 57C31 50 28 47 24 42C17 34 17 18 22 4Z", "t"), N("M34 104C32 86 38 72 46 66C54 72 60 86 58 104Z", "c", 90, .5), N("M30 27C36 22 42 25 42 31C37 34 32 32 30 27ZM60 27C54 22 48 25 48 31C53 34 58 32 60 27Z", "m", 90, 0), K("M37 25.500V31.500M53 25.500V31.500", "k", 2.8), N("M42 36H48L45 40Z", "r", 90, 0), K("M27 37L12 34M27 41L13 43M63 37L78 34M63 41L77 43", "c", 1.8), N("M28 52C38 57 52 57 62 52L64 60C52 65 38 65 27 60Z", "r", 0), N(disc(45, 65, 5), "m")])


def fifties(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); return done(*printed(FIFTIES[job], n), px)


STYLE = dict(name="Mid-Century", halo=.9, has=tuple(FIFTIES), draw=fifties)
