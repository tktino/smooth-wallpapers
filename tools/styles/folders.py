"""Blue Folders: one pale folder with a deep sheet behind it, always the same. Only the sign, cut into its lower right corner, and the place of the tab change."""
from four import *

PALE, DEEP, PAPER = "#A8C5FF", "#1746D8", "#F5F9FF"
BODY = "M14 30H92A10 10 0 0 1 102 40V88A10 10 0 0 1 92 98H14A10 10 0 0 1 4 88V40A10 10 0 0 1 14 30Z"
TABS = [f"M{x} 40V20A8 8 0 0 1 {x+8} 12H{x+28}C{x+33} 12 {x+35} 15 {x+38} 20L{x+44} 32V40Z" for x in (4, 14, 24)]     # left, a little in, near the middle
SHEET = "M30 15H89A11 11 0 0 1 100 26V60H30Z"                      # what looks out behind
cut = lambda *q: ("cut", [L(x, "a", 9) if isinstance(x, str) else x for x in q])
sign = lambda *q: ("sign", [F(x) if isinstance(x, str) else x for x in q])

# place of the tab; then the sign, drawn on 108 by 108
FOLDERS = dict(
    phone=(0, sign("M28 8C35 6 40 8 43 15L50 32C52 38 50 42 46 46L39 51C44 61 50 67 60 71L66 63C69 59 73 58 79 60L95 67C101 70 103 74 102 81C99 95 90 102 78 102C38 100 8 68 6 32C6 18 14 10 28 8Z")),
    messages=(1, sign("M22 8H86C97 8 104 15 104 26V62C104 73 97 80 86 80H56L30 102V80H22C11 80 4 73 4 62V26C4 15 11 8 22 8Z"), cut(C(32, 44, 7), C(54, 44, 7), C(76, 44, 7))),
    mail=(2, sign(rr(3, 16, 102, 78, 13)), cut("M16 32L48 58C52 61 56 61 60 58L92 32")),
    camera=(0, sign("M16 26H28L36 12H72L80 26H92C100 26 105 31 105 39V85C105 93 100 98 92 98H16C8 98 3 93 3 85V39C3 31 8 26 16 26Z"), cut(O(54, 60, 19, "a", 9))),
    photos=(1, sign(rr(4, 8, 100, 92, 15)), cut(C(35, 36, 9.5), F("M18 86L42 56L56 72L72 48L92 80V86Z"))),
    maps=(2, sign("M54 3C31 3 15 19 15 41C15 65 40 80 54 106C68 80 93 65 93 41C93 19 77 3 54 3Z"), cut(C(54, 41, 15))),
    calendar=(0, sign(rr(5, 14, 98, 90, 14), R(24, 2, 14, 26, 7), R(70, 2, 14, 26, 7)), cut("M5 42H103"), cut(R(58, 62, 26, 24, 5))),
    clock=(1, sign(C(54, 54, 50)), cut("M54 26V56L74 68")),
    music=(2, sign("M36 18L100 4V76H84V34L52 41V90H36Z", C(32, 86, 20), C(80, 74, 20))),
    weather=(0, sign(C(74, 34, 26)), ("seam", [F("M28 102C13 102 3 91 3 77S13 53 27 52C31 36 43 28 57 28C74 28 86 40 88 56C99 57 106 66 106 78C106 91 96 102 83 102Z")])),
    settings=(1, sign(cog(54, 54, 53, 39, 8, .5, .68)), cut(C(54, 54, 15))),
    store=(2, sign("M20 6H88L104 36C104 46 97 52 89 52V88C89 97 85 102 76 102H32C23 102 19 97 19 88V52C11 52 4 46 4 36Z"), cut("M10 42C18 54 30 54 38 42C46 54 62 54 70 42C78 54 90 54 98 42"), cut(F("M46 102V76H62V102Z"))),
    health=(0, sign("M54 102C22 80 3 62 3 37C3 18 17 6 33 6C43 6 50 11 54 19C58 11 65 6 75 6C91 6 105 18 105 37C105 62 86 80 54 102Z"), cut("M4 52H34L46 34L60 72L71 52H104")),
    food=(1, sign("M14 4V34C14 46 20 52 28 54V96A8 8 0 0 0 44 96V54C52 52 58 46 58 34V4H48V32H41V4H31V32H24V4Z", "M94 4C78 8 70 24 70 44V62H80V96A8 8 0 0 0 96 96V6C96 4 95 4 94 4Z")),
    home=(2, sign("M46 7C51 3 57 3 62 7L102 44C107 49 104 56 97 56H92V90C92 98 88 102 80 102H28C20 102 16 98 16 90V56H11C4 56 1 49 6 44Z"), cut(F("M42 102V78A12 12 0 0 1 66 78V102Z"))),
    pets=(0, sign("M54 50C70 50 90 72 90 87C90 99 80 104 70 101C60 98 48 98 38 101C28 104 18 99 18 87C18 72 38 50 54 50Z", G([F("M38 4C46 4 52 14 52 25S46 44 38 44S25 36 25 25S30 4 38 4Z")], turn=-8, at=(38, 25)), G([F("M70 4C78 4 83 14 83 25S78 44 70 44S56 36 56 25S62 4 70 4Z")], turn=8, at=(70, 25)), C(13, 50, 12.5), C(95, 50, 12.5))))


def draw(job, px, dark):
    tab, *parts = FOLDERS[job]; n = 2 * px; k = n / 108; whole = lambda l: [G(l, size=.96)]; low = lambda l: whole([G(l, size=.56, move=(12.8, 9.8))])
    sheet, body = mask(whole([F(SHEET)]), n), mask(whole([F(BODY), F(TABS[tab])]), n); seam = around(body, 2.4 * k) * sheet
    c = over(over(np.ones((n, n, 1)) * hx(PAPER), (hx(DEEP), sheet)), (hx(PAPER), seam)); c = over(c, (hx(PALE), body)); a = np.maximum(sheet, body)
    s = np.zeros((n, n), np.float32)
    for kind, l in parts:
        m = mask(low(l), n)
        s = s * (1 - m) if kind == "cut" else np.maximum(s * (1 - around(m, 3 * k)), m) if kind == "seam" else np.maximum(s, m)
    first = np.maximum.reduce([mask(low(l), n) for kind, l in parts if kind != "cut"]); gap = around(first, 3.4 * k)
    c = over(over(c, (hx(PAPER), gap)), (hx(DEEP), s))
    return done(c, np.maximum(a, gap), px)


STYLE = dict(name="Blue Folders", halo=.95, has=tuple(FOLDERS), draw=draw)
