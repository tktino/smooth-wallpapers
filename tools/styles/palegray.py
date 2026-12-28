"""Pale Gray, One Dot of Black: a calm full silhouette in light gray, and one small black thing on it, where one looks first. Never two. At night the silhouette is dark and the dot is white."""
from grayblack import *

cut = lambda d, w=4: x(l_(d, w))
dot = lambda X, Y, r=9: k(disc(X, Y, r), 0)
PALE_ = dict(
    phone=[g("M28 44H80C84 44 87 46 89 50L101 86C104 95 99 101 90 101H18C9 101 4 95 7 86L19 50C21 46 24 44 28 44Z"), g("M4 32C4 14 28 8 54 8S104 14 104 32V36C104 42 100 45 95 44L82 41C77 40 75 37 75 32C62 28 46 28 33 32C33 37 31 40 26 41L13 44C8 45 4 42 4 36Z", 4), x(disc(54, 72, 18)), dot(54, 72, 10)],
    messages=[g(rr(4, 10, 100, 72, 28)), g("M24 72H62C56 90 46 99 33 101C27 102 25 97 27 93C30 87 28 80 24 72Z", 0), x(disc(31, 46, 5.6)), x(disc(52, 46, 5.6)), dot(76, 46, 9.5)],
    mail=[g(rr(4, 16, 100, 76, 18)), cut("M2 26L45 56C51 60 57 60 63 56L106 26"), dot(54, 58, 11)],
    camera=[g(rr(4, 26, 100, 70, 20)), g("M30 32C33 14 37 11 45 11H63C71 11 75 14 78 32Z", 0), x(ring(54, 60, 27, False) + ring(54, 60, 23)), dot(54, 60, 10)],
    photos=[g(rr(5, 8, 98, 92, 22)), cut("M20 80L36 60C39 56 43 56 46 60L58 74L68 65C71 62 75 62 78 65L89 77", 5), dot(73, 33, 9.5)],
    maps=[g("M54 4C32 4 16 19 16 41C16 64 38 76 47 98C50 105 58 105 61 98C70 76 92 64 92 41C92 19 76 4 54 4Z"), dot(54, 41, 13)],
    calendar=[g(rr(6, 14, 96, 88, 22)), g(l_("M32 9V24M76 9V24", 11), 0), cut("M0 41H108"), k(rr(62, 62, 23, 22, 7), 0)],
    clock=[g(disc(54, 54, 48)), k(l_("M54 34V55L67 62", 9), 0)],
    music=[g("M36 24C36 16 39 13 46 12L90 4C97 3 100 6 100 12V74H88V34L48 42V86H36Z"), g(disc(29, 85, 19), 0), g(disc(81, 75, 19), 0), dot(29, 85, 9.5)],
    weather=[g(tilt(0, CLOUDY, move=(0, -13))), k("M54 78C60 86 65 91 65 97A11 9.5 0 0 1 43 97C43 91 48 86 54 78Z", 4)],
    settings=[g(tilt(22.5, disc(54, 54, 38), l_("".join(f"M54 54L{f(54+41*math.sin(math.radians(a)))} {f(54-41*math.cos(math.radians(a)))}" for a in range(0, 360, 60)), 21))), dot(54, 54, 12.5)],
    store=[g("M15 50H93V84C93 96 87 102 76 102H32C21 102 15 96 15 84Z"), g("M22 8H86C92 8 95 11 97 16L105 38C107 58 80 60 72 48C66 60 42 60 36 48C28 60 1 58 3 38L11 16C13 11 16 8 22 8Z", 3.6), k("M44 103V82C44 70 64 70 64 82V103Z", 0)],
    health=[g(HEARTY), k(tilt(0, HEARTY, at=(54, 54), move=(17, -9), size=.26), 0)],
    food=[g("M20 66H88L81 94C80 100 76 103 70 103H38C32 103 28 100 27 94Z"), g("M22 61C8 61 5 45 17 40C15 27 28 20 38 24C44 14 64 14 70 24C80 20 93 27 91 40C103 45 100 61 86 61Z", 3.6), k(disc(54, 14, 10.5), 3.6)],
    home=[g("M47 9C51 5 57 5 61 9L101 44C107 50 104 58 96 58H92V84C92 96 87 101 76 101H32C21 101 16 96 16 84V58H12C4 58 1 50 7 44Z"), dot(54, 55, 11)],
    pets=[g("M54 18C82 18 90 34 90 56C90 66 87 71 85 78C81 93 70 102 54 102S27 93 23 78C21 71 18 66 18 56C18 34 26 18 54 18Z"), g("M27 14C13 8 3 20 4 42C5 58 9 70 17 70C26 70 26 52 33 38C38 28 37 18 27 14Z", 3.6), g("M81 14C95 8 105 20 104 42C103 58 99 70 91 70C82 70 82 52 75 38C70 28 71 18 81 14Z", 3.6), x(disc(43, 54, 4.6)), x(disc(65, 54, 4.6)), k("M42 70C42 64 66 64 66 70C66 77 58 82 54 82S42 77 42 70Z", 0)])
PALE_TONES = (("#D3D6DD", "#0A0B0F"), ("#3C3F48", "#FFFFFF"))
STYLE = dict(name="Pale Gray, One Dot of Black", halo=.95, has=tuple(PALE_), draw=lambda job, px, dark: inked(PALE_[job], PALE_TONES[bool(dark)], px))
