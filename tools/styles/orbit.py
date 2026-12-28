"""Orbit: every app is a thing of space, or moves like one. Solid black leads, short gray strokes follow: something always circles, flies or shines. At night white leads."""
from grayblack import *


def oval(rx, ry, a, b, turned_=-22, X=54, Y=54):
    """A piece of a slanted orbit, from a to b in degrees, 0 is right, 90 is below."""
    c, s = math.cos(math.radians(turned_)), math.sin(math.radians(turned_)); q = np.radians(np.linspace(a, b, max(4, int(abs(b - a) / 4))))
    return "M" + "L".join(f"{X+rx*math.cos(t)*c-ry*math.sin(t)*s:.2f} {Y+rx*math.cos(t)*s+ry*math.sin(t)*c:.2f}" for t in q)


o_ = lambda d, w=6.4, gap=3.4: g(l_(d, w), gap)
ORB = dict(
    phone=[k(tilt(-135, FON, at=(54, 44), move=(-10, 14), size=.95)), o_(arc(50, 54, 32, 10, 82), 7), o_(arc(50, 54, 48, 12, 35), 7), o_(arc(50, 54, 48, 67, 88), 7), k(disc(87, 23, 8), 3.4)],
    messages=[k("M44 34C68 34 84 47 84 66S68 98 44 98C38 98 33 97 28 95C23 100 15 103 7 102C11 97 13 92 11 86C6 80 4 74 4 66C4 47 20 34 44 34Z"), x(disc(26, 66, 5.4)), x(disc(44, 66, 5.4)), x(disc(62, 66, 5.4)), o_("M58 24L76 6M74 31L102 5M88 42L99 32", 7)],
    mail=[k(tilt(-16, rr(24, 16, 78, 58, 14), at=(63, 45))), x(tilt(-16, l_("M38 34L58 45.5C61 47.5 65 47.5 68 45.5L88 34", 5.6), at=(63, 45))), o_("M5 60L16 57M4 80L28 73M18 97L46 89M62 92L72 89", 7)],
    camera=[g(rr(1, 36, 25, 36, 6)), g(rr(82, 36, 25, 36, 6)), x(l_("M0 54H26M82 54H108", 4)), k(rr(29, 24, 50, 60, 15), 4), x(ring(54, 54, 17, False) + ring(54, 54, 11)), o_("M54 95V104M36 95L32 102M72 95L76 102", 6.4), k(l_("M54 24V14", 6), 0), k(disc(54, 9, 5.6), 0)],
    photos=[k(rr(5, 10, 98, 88, 22)), x(rr(16, 21, 76, 66, 13)), k(disc(54, 55, 17), 0), o_(oval(29, 9, -12, 192, -20, 54, 55), 6, 3.2), g(disc(80, 32, 4.6), 0), g(disc(29, 35, 4.2), 0)],
    maps=[o_(oval(24, 8, -50, 230, 0, 54, 84), 6), o_(oval(46, 17, -62, 60, 0, 54, 85), 6), o_(oval(46, 17, 84, 242, 0, 54, 85), 6), k("M54 3C36 3 24 16 24 32C24 51 42 62 49 79C51 84 57 84 59 79C66 62 84 51 84 32C84 16 72 3 54 3Z", 4), x(disc(54, 32, 11))],
    calendar=[k(rr(6, 16, 96, 86, 22)), g(l_("M37 9V23M71 9V23", 10), 3.6), x("M55 39A23 23 0 1 0 77 70A20 20 0 0 1 55 39Z"), x(disc(77, 46, 4.4)), x(disc(26, 44, 3.4))],
    clock=[k(disc(54, 54, 34)), x(l_("M54 36V55L66 63", 7.4)), o_(arc(54, 54, 47, 62, 200), 6.4), o_(arc(54, 54, 47, 222, 384), 6.4), k(disc(89, 23, 9), 4)],
    music=[k("M54 25C54 18 57 15 63 14L94 8C100 7 103 10 103 16V74H91V35L66 40V86H54Z"), k(disc(50, 86, 16), 0), k(disc(87, 75, 16), 0), o_("M24 24H44M6 42H42M20 60H40M4 80H22", 7)],
    weather=[k(disc(66, 40, 21)), o_(rays(66, 40, 31, 38, 7, -60, 150), 7), k(tilt(0, CLOUDY, move=(-14, 21), size=.78), 4.4)],
    settings=[k(tilt(0, disc(54, 54, 27), l_("".join(f"M54 54L{f(54+30*math.sin(math.radians(a)))} {f(54-30*math.cos(math.radians(a)))}" for a in range(0, 360, 45)), 12))), x(disc(54, 54, 11)), o_(arc(54, 54, 48, 60, 170), 6.4), o_(arc(54, 54, 48, 240, 350), 6.4), k(disc(78, 12, 7), 0), k(disc(30, 96, 7), 0)],
    store=[k("M22 49H86V88C86 92 84 94 80 94H28C24 94 22 92 22 88Z"), x("M44 100V74C44 64 64 64 64 74V100Z"), k("M27 22H81C85 22 87 24 88 27L95 44C97 58 77 60 70 51C64 60 44 60 38 51C31 60 11 58 13 44L20 27C21 24 23 22 27 22Z", 3.6), o_("M54 12V4M31 13L27 6M77 13L81 6M9 27L3 23M99 27L105 23", 6.4), o_("M8 101H100", 6.4)],
    health=[k(tilt(0, HEARTY, size=.8)), o_(oval(50, 12, -10, 194, -10, 54, 48), 6.4, 3.6), k(disc(97, 20, 6), 3), x(disc(30.5, 70.5, 4.4)), x(disc(86.5, 63, 4.6))],
    food=[k("M20 46C20 24 36 14 54 14S88 24 88 46Z"), k("M20 66H88C88 84 78 94 64 94H44C30 94 20 84 20 66Z"), o_(oval(50, 13, -14, 200, -12, 54, 56), 7, 3.8), x(disc(44, 28, 3.2)), x(disc(60, 25, 3.2)), x(disc(68, 35, 3.2))],
    home=[k("M28 48H80V80H28Z"), k("M54 3C64 12 74 24 90 44C93 49 91 53 86 53H22C17 53 15 49 18 44C34 24 44 12 54 3Z", 0), x(disc(54, 35, 9)), x("M45 90V70C45 59 63 59 63 70V90Z"), g("M24 59C14 64 8 73 8 86C8 90 12 91 15 88L24 80Z", 3), g("M84 59C94 64 100 73 100 86C100 90 96 91 93 88L84 80Z", 3), o_("M36 91V97M72 91V97M54 91V103", 7.4)],
    pets=[g(ring(54, 54, 50, False) + ring(54, 54, 42.5)), k("M30 25C31 20 36 20 39 23L46 30Q54 28 62 30L69 23C72 20 77 20 78 25L82 48C85 70 72 84 54 84S23 70 26 48Z"), x(rr(38, 47, 7, 11, 3.5)), x(rr(63, 47, 7, 11, 3.5)), x("M49 64H59C61 64 61 66 60 67L56 71C55 72 53 72 52 71L48 67C47 66 47 64 49 64Z"), g(rr(28, 95, 52, 10, 5), 3)])
ORB_TONES = TONES
STYLE = dict(name="Orbit", halo=.95, has=tuple(ORB), draw=lambda job, px, dark: inked(ORB[job], ORB_TONES[bool(dark)], px))
