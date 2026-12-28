"""Lit Tiles: a soft square of one deep color with a hair-fine bright edge and a raised sign on it. One lamp from above lights all; every sign throws a glow of its own color on its tile."""
from four import *

TILE = "M54 4C92 4 104 16 104 54S92 104 54 104S4 92 4 54S16 4 54 4Z"
WH = ("#FFFFFF", "#D3DCEE")
# U: a raised part (shape, light color above, deep color below, how high it stands). I: a part pressed into the tile or into what lies below it. V: a flat thing painted on, nothing raised
U = lambda d, a=WH[0], b=WH[1], h=1., inside=None: ("u", d, a, b, h, inside)
I = lambda d, a, b, inside=None: ("i", d, a, b, 1., inside)
V = lambda d, a, b=None, solid=1., inside=None: ("v", d, a, b or a, solid, inside)
bar = lambda x0, y0, x1, y1, w: f"M{x0} {y0}L{x1} {y1}|{w}"          # a line, broad w
PHONE_ = "M31 25C35 21 40 21 43 25L49 35C52 39 51 43 48 46L44 50C48 57 52 61 59 65L63 61C66 58 70 57 74 60L83 66C87 69 88 74 84 78L79 83C75 87 69 88 63 86C44 79 30 65 23 46C21 40 22 34 26 30Z"
BUB = "M54 24C75 24 88 35 88 51S75 78 54 78C50 78 47 78 44 77C39 83 31 87 24 87C28 82 30 77 29 71C23 66 20 59 20 51C20 35 33 24 54 24Z"
CLOUD_ = "M34 82C24 82 17 75 17 66S24 51 33 50C36 40 44 35 53 35C64 35 72 42 74 52C84 52 91 58 91 67S84 82 75 82Z"
HOUSE = "M49 23C52 20 56 20 59 23L89 49C94 54 91 59 86 59H82V79C82 84 79 87 74 87H34C29 87 26 84 26 79V59H22C17 59 14 54 19 49Z"
DOG = "M54 25C72 25 80 36 80 50C80 58 76 62 75 68C73 79 65 86 54 86S35 79 33 68C32 62 28 58 28 50C28 36 36 25 54 25Z"
SLICE = "M20 34C40 24 68 24 88 34L58 87C56 90 52 90 50 87Z"
LIT = dict(
    phone=("#17B45C", "#055A33", [V(ring(72, 36, 33, False) + ring(72, 36, 26), "#8CFFB4", solid=.13), V(ring(72, 36, 21, False) + ring(72, 36, 14), "#8CFFB4", solid=.22), U(PHONE_, "#FFFFFF", "#BFF3D2")]),
    messages=("#16A6C9", "#064A73", [U("M66 20C82 20 93 29 93 42C93 48 90 53 86 56C86 61 88 64 91 67C85 67 80 65 77 62C73 63 70 63 66 63C50 63 39 55 39 42S50 20 66 20Z", "#5FE3F5", "#1487B5", .7), U("M44 38C61 38 73 47 73 61S61 84 44 84C40 84 37 84 34 83C30 87 24 89 18 89C22 85 23 81 22 77C17 73 15 67 15 61C15 47 27 38 44 38Z"), I(disc(31, 61, 4.4), "#0B6E9C", "#1AA3CC"), I(disc(44, 61, 4.4), "#0B6E9C", "#1AA3CC"), I(disc(57, 61, 4.4), "#0B6E9C", "#1AA3CC")]),
    mail=("#3D7BFF", "#10289E", [U("M30 46L54 28L78 46V70H30Z", "#FFD95A", "#FF9E2C", .6), V(bar(40, 47, 68, 47, 3), "#B8620A", solid=.6), V(bar(40, 54, 62, 54, 3), "#B8620A", solid=.6), U("M20 48C20 44 24 43 27 45L54 64L81 45C84 43 88 44 88 48V78C88 83 85 86 80 86H28C23 86 20 83 20 78Z", "#FFFFFF", "#C4D3F7"), V(bar(24, 82, 45, 64, 2.2), "#7F97D6", solid=.7), V(bar(84, 82, 63, 64, 2.2), "#7F97D6", solid=.7)]),
    camera=("#35548F", "#0A1028", [U(disc(54, 56, 32), "#EEF2FA", "#8E98AD"), I(disc(54, 56, 26), "#05070D", "#232A3D"), U(disc(54, 56, 20), "#2C3E78", "#0E1430", .4), I(disc(54, 56, 13), "#3A1E8A", "#28B4F0"), V(disc(54, 56, 6), "#04050C"), V("M42 44A17 17 0 0 1 58 38.5L57 44A12 12 0 0 0 46 49Z", "#FFFFFF", solid=.75), V(disc(62, 65, 2.6), "#BFE9FF", solid=.8), U(disc(87, 22, 4.6), "#FFD76A", "#FF8A1E", .8)]),
    photos=("#5B35B8", "#1B0F4A", [U("M44 20L88 28L79 76L35 68Z", "#FFE1F0", "#E58CC0", .6), U(rr(17, 34, 64, 54, 6), "#FFFFFF", "#DADCF0"), I(rr(23, 40, 52, 36, 3), "#FF8A5C", "#FFD978"), V(disc(60, 52, 6.5), "#FFF6C9"), V("M23 70L40 52L55 68L62 61L75 72V76H23Z", "#A0389B", "#4A1E86", inside=rr(23, 40, 52, 36, 3)), V("M23 76V72C36 64 58 80 75 69V76Z", "#2B1160", inside=rr(23, 40, 52, 36, 3))]),
    maps=("#1C9E86", "#073B42", [U("M16 50L40 42V82L16 90Z", "#B9F28A", "#5CC24E", .7), U("M40 42L68 50V90L40 82Z", "#8FE07A", "#34A35A", .7), U("M68 50L92 42V82L68 90Z", "#B9F28A", "#5CC24E", .7), V("M16 74L40 62L68 76L92 60V67L68 83L40 69L16 81Z", "#FFF3B8", solid=.95), U("M54 70C48 58 36 52 36 37A18 18 0 0 1 72 37C72 52 60 58 54 70Z", "#FF7A62", "#D4172F", 1.2), I(disc(54, 37, 7), "#FFFFFF", "#FFE3DC")]),
    calendar=("#E23A5A", "#6E0B2E", [U(rr(20, 26, 68, 62, 11), "#FFFFFF", "#DCDDE8"), V("M20 44V37C20 30 24 26 31 26H77C84 26 88 30 88 37V44Z", "#FF9BAE", "#F0607C"), *[V(rr(x, y, 8, 8, 2.5), "#B9BED0") for x, y in ((29, 52), (43, 52), (57, 52), (71, 52), (29, 66), (43, 66))], U(rr(55, 64, 25, 17, 5), "#FFB43C", "#F2601F", .5), U(rr(34, 18, 7, 16, 3.5), "#FFFFFF", "#C9CCDC", .6), U(rr(67, 18, 7, 16, 3.5), "#FFFFFF", "#C9CCDC", .6)]),
    clock=("#E0A526", "#6E3A04", [U(disc(54, 54, 37), "#FFFFFF", "#D5DAE8"), I(disc(54, 54, 32), "#DDE2F0", "#FFFFFF"), *[V(bar(*(round(54 + r * g, 2) for r in (24, 28.5) for g in (math.sin(math.radians(a)), -math.cos(math.radians(a)))), 3.4 if a % 90 == 0 else 1.8), "#2A2F45") for a in range(0, 360, 30)], U(bar(54, 54, 40, 45, 6), "#454C6B", "#1B1F33", .5), U(bar(54, 54, 66, 35, 4.6), "#454C6B", "#1B1F33", .5), U(bar(54, 47, 54, 77, 2.2), "#FF7A45", "#E8351C", .5), U(disc(54, 54, 4.6), "#FF8A55", "#E8351C", .5)]),
    music=("#E8479B", "#5E0C62", [V(ring(54, 58, 43, False) + ring(54, 58, 41.5), "#FFC1E6", solid=.16), V(ring(54, 58, 33, False) + ring(54, 58, 31.5), "#FFC1E6", solid=.22), V(ring(54, 58, 23, False) + ring(54, 58, 21.5), "#FFC1E6", solid=.28), U("M41 33C41 29 43 27 47 26L75 20C80 19 83 21 83 26V67A11.5 10 0 1 1 75 58V40L49 46V76A11.5 10 0 1 1 41 67Z", "#FFFFFF", "#FFC9E8")]),
    weather=("#3FA5FF", "#133A9C", [U(disc(67, 39, 19), "#FFE66B", "#FF9A1F"), U(CLOUD_, "#FFFFFF", "#BCD8FA"), U(bar(38, 88, 36, 93, 4), "#A8E4FF", "#4FB4F5", .4), U(bar(54, 88, 52, 93, 4), "#A8E4FF", "#4FB4F5", .4), U(bar(70, 88, 68, 93, 4), "#A8E4FF", "#4FB4F5", .4)]),
    settings=("#5F86CC", "#1C2C66", [U(cog(54, 54, 37, 29, 12, .42, .62) + ring(54, 54, 21), "#FFFFFF", "#AEB7CA"), U(bar(54, 54, 54, 32, 7), "#E8ECF6", "#A3ACC2", .5), U(bar(54, 54, 35, 65, 7), "#E8ECF6", "#A3ACC2", .5), U(bar(54, 54, 73, 65, 7), "#E8ECF6", "#A3ACC2", .5), U(disc(54, 54, 9), "#FFB057", "#EE5A1C", .7)]),
    store=("#8B5CF6", "#331184", [U(rr(26, 46, 56, 40, 5), "#FFFFFF", "#D6CCF5"), I(rr(32, 58, 22, 17, 3), "#6C3FD9", "#A98BFF"), I("M61 86V62C61 60 62 58 64 58H72C74 58 75 60 75 62V86Z", "#5A2BC4", "#8E66F5", "M0 0H108V85H0Z"), *[U(f"M{26+11.2*i:.1f} 24H{37.2+11.2*i:.1f}L{33.6+13.6*i:.1f} 48A6.8 7 0 0 1 {20+13.6*i:.1f} 48Z", *(("#FFC94A", "#FF8A1E"), WH)[i % 2], .45) for i in range(5)]]),
    health=("#FF5A6E", "#8E0B33", [U("M54 87C32 71 19 58 19 42C19 31 27 23 37 23C44 23 50 26 54 33C58 26 64 23 71 23C81 23 89 31 89 42C89 58 76 71 54 87Z", "#FFFFFF", "#FFC4CE"), I("M19 53H39L46 40L56 66L62 53H89|5.2", "#E3173F", "#FF6A80", "M54 87C32 71 19 58 19 42C19 31 27 23 37 23C44 23 50 26 54 33C58 26 64 23 71 23C81 23 89 31 89 42C89 58 76 71 54 87Z")]),
    food=("#F58A2E", "#8A2A0A", [U(SLICE, "#FFE37A", "#FFB52E"), U("M17 33C38 21 70 21 91 33C95 36 91 43 86 41C66 32 42 32 22 41C17 43 13 36 17 33Z", "#E9A050", "#A85318", .7), U(disc(42, 47, 6.2), "#FF6A4A", "#C41E22", .4), U(disc(64, 49, 6.2), "#FF6A4A", "#C41E22", .4), U(disc(53, 66, 6.2), "#FF6A4A", "#C41E22", .4), V(bar(52, 41, 56, 43, 3), "#3E9B3A"), V(bar(50, 55, 54, 53, 3), "#3E9B3A"), V(bar(60, 60, 58, 64, 3), "#3E9B3A")]),
    home=("#20B8A6", "#064C5C", [U(rr(70, 24, 10, 22, 2.5), "#FF9A6B", "#D9502B", .6), U("M27 50H81V80C81 85 79 87 74 87H34C29 87 27 85 27 80Z", "#FFFFFF", "#D2E6E4"), U("M48 23C52 19.5 56 19.5 60 23L91 50C95 54 90 61 85 57L54 31L23 57C18 61 13 54 17 50Z", "#FF9A6B", "#E0452B", .8), I("M46 87V68C46 58 62 58 62 68V87Z", "#FFB72E", "#FFE58A", "M0 0H108V85.8H0Z")]),
    pets=("#B98A5E", "#4A2A1C", [U(DOG, "#FFFFFF", "#EBD7C2"), V("M54 25C72 25 80 36 80 50C80 58 76 62 75 68C66 66 58 56 58 25Z", "#E3A768", "#C98646", inside=DOG), U("M35 29C24 24 14 32 15 47C16 59 19 69 25 69C32 69 33 55 38 44C41 37 40 31 35 29Z", "#A5653A", "#6B3A1E", .7), U("M73 29C84 24 94 32 93 47C92 59 89 69 83 69C76 69 75 55 70 44C67 37 68 31 73 29Z", "#A5653A", "#6B3A1E", .7), V(disc(44, 52, 4.2), "#2B1710"), V(disc(64, 52, 4.2), "#2B1710"), V(disc(45.2, 50.6, 1.3), "#FFFFFF"), V(disc(65.2, 50.6, 1.3), "#FFFFFF"), U("M46 62C46 58 62 58 62 62C62 67 57 70 54 70S46 67 46 62Z", "#4A2A1C", "#1C0E0A", .4), V("M54 69V74M54 74C52 79 45 79 43 75M54 74C56 79 63 79 65 75|2.4", "#5A3322")]))


def shape_of(d, inside, n):
    k = {"clip": inside} if inside else {}
    return mask([L(d.split("|")[0], "a", float(d.split("|")[1]), **k) if "|" in d else F(d, **k)], n)


def lit(job, px, dark):
    n = 2 * px; u = n / 108; top, low, l = LIT[job]; T_ = mask([F(TILE)], n); y, x = (np.mgrid[:n, :n].astype(np.float32) + .5) / n
    t = np.clip((y - .04) / .92, 0, 1)[..., None]; c = hx(top) * (1 - t) + hx(low) * t; lamp = np.clip(1 - np.hypot((x - .5) / .62, (y + .02) / .55), 0, 1) ** 1.4; c = c + (1 - c) * (.38 * lamp)[..., None]        # the lamp hangs above the middle
    down = lambda m, k: np.roll(m, round(k * u), 0)
    for kind, d, a, b, h, inside in l:
        m = shape_of(d, inside, n)
        if not m.any():
            continue
        r = np.flatnonzero(m.max(1) > .5); r = (r[0], r[-1] + 1) if len(r) else (0, n); v = np.clip((np.arange(n) - r[0]) / max(1, r[1] - r[0]), 0, 1)[:, None, None]; q = np.broadcast_to(hx(a) * (1 - v) + hx(b) * v, (n, n, 3))
        if kind == "u":
            hue = (hx(a) + hx(b)) / 2
            glow = np.clip(blur(down(m, 5 * h), 6.5 * h * u) * .62, 0, 1)[..., None]; c = c * (1 - glow) + (1 - (1 - c) * (1 - hue * .62)) * glow             # its own color on the tile
            s = blur(down(m, 2.6 * h), 1.9 * h * u)[..., None] * .46; c = c * (1 - s) + c * hx(low) * .5 * s                                                    # and a short shadow
            up = np.clip(m - blur(down(m, 1.1), .5 * u), 0, 1); dn = np.clip(m - blur(down(m, -1.6), 1.0 * u), 0, 1); q = q + (1 - q) * (up * .95)[..., None]; q = q * (1 - .26 * dn[..., None])
        if kind == "i":
            q = q * (1 - .55 * np.clip(m - blur(down(m, 1.8), 1.3 * u), 0, 1)[..., None]); lip = np.clip(down(m, .8) - m, 0, 1)[..., None] * .5; c = c + (1 - c) * lip
        c = over(c, (q, m * (h if kind == "v" else 1)))
    ins = mask([G([F(TILE)], size=.978)], n); edge = np.clip(T_ - ins, 0, 1); near = np.clip(T_ - blur(ins, 2.2 * u), 0, 1); shine = (.50 + .45 * np.clip(1 - y * 2.2, 0, 1) + .25 * np.clip(y * 2.4 - 1.5, 0, 1))
    c = c + (1 - c) * (near * .16 * (1 - y))[..., None]; glint = hx(top) * .45 + .55; c = c * (1 - (edge * shine)[..., None]) + glint * (edge * shine)[..., None]
    return done(c, T_, px)


STYLE = dict(name="Lit Tiles", halo=.95, has=tuple(LIT), draw=lit)
