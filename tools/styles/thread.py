"""Blocks and Thread: a few flat shapes, squares, circles, quarters, and one fine line, solid or dashed, laid a little beside them. No shade, only overlaps."""
from pen import *
from drawing import fill, stroke, over, solid, picture
from bag import disc, box, rgb

I = np.eye(3)
RED, YELLOW, SEA, VIOLET, DARK, PALE = "#FF4A5F", "#FFCB2E", "#2CC9C4", "#6B3FE4", "#1B1440", "#FFFFFF"
T = lambda d, dash=False: ("thread", d, dash)
N = lambda *d: ("dots", "".join(d), 0)
slice_ = lambda x, y, r, a, b: f"M{f(x)} {f(y)}L" + arc(x, y, r, a, b)[1:] + "Z"

THINGS = dict(
    phone=[(VIOLET, "M10 6H38A64 64 0 0 0 102 70V98A92 92 0 0 1 10 6Z"), (RED, box(6, 6, 38, 30)), (YELLOW, box(72, 64, 30, 38)), T(arc(58, 50, 17, 0, 90)), T(arc(58, 50, 31, 0, 90), True), T(arc(58, 50, 45, 0, 90))],
    messages=[(SEA, "M4 12H74V70H32L14 90V70H4Z"), (VIOLET, "M76 42A28 28 0 0 1 104 70V98H76A28 28 0 0 1 76 42Z"), (YELLOW, disc(76, 70, 9)), T("M18 30H52M18 44H40"), T("M48 4H84V32", True)],
    mail=[(YELLOW, box(4, 30, 82, 60)), (RED, "M4 30H86L45 66Z"), (SEA, disc(86, 88, 15)), T("M16 20H102V68M16 20L59 57L102 20"), T("M79 88L84 93L93 83")],
    camera=[(YELLOW, box(16, 14, 32, 18)), (VIOLET, box(4, 28, 94, 66)), (RED, box(78, 36, 12, 12)), (SEA, disc(48, 61, 25)), (YELLOW, "M48 61V47A14 14 0 0 1 62 61Z"), T(disc(56, 55, 25)), T("M56 20H90V28")],
    photos=[(SEA, box(4, 20, 80, 80)), (YELLOW, disc(60, 42, 14)), (VIOLET, "M40 100L62 66L84 90V100Z"), (RED, "M4 100V84L30 48L64 100Z"), T("M20 14V8H102V88H90"), T("M22 60L30 48L46 72", False)],
    maps=[(YELLOW, box(4, 48, 50, 52)), (SEA, box(54, 48, 50, 52)), (VIOLET, "M54 100V74A26 26 0 0 1 80 100Z"), (RED, "M54 82L30 47A29 29 0 1 1 78 47Z"), (YELLOW, disc(54, 31, 11)), T("M12 92C22 70 34 96 46 88S60 84 72 90S94 84 96 58", True), T(arc(60, 31, 29, 30, 130))],
    calendar=[(YELLOW, box(4, 22, 82, 78)), (RED, box(4, 22, 82, 24)), (SEA, box(16, 56, 16, 16)), (VIOLET, disc(62, 80, 11)), T("M24 12V32M66 12V32"), T("M92 30H100V107H20"), T("M44 64H74M16 86H40")],
    clock=[(YELLOW, disc(48, 58, 44)), (VIOLET, slice_(48, 58, 44, 0, 90)), (SEA, slice_(48, 58, 44, 210, 270)), (RED, disc(48, 58, 7)), T(disc(57, 50, 44)), T("M48 26V58L70 70")],
    music=[(SEA, "M36 16L100 4V72H90V31L46 39V84H36Z"), (RED, disc(28, 84, 20)), (VIOLET, disc(82, 73, 20)), (YELLOW, "M36 16L100 4V14L36 26Z"), T("M2 58C20 42 32 66 54 54S88 44 106 56", False), T("M52 104C68 104 98 104 106 82", True)],
    weather=[(YELLOW, disc(70, 38, 28)), (SEA, box(20, 58, 60, 24) + disc(22, 64, 18) + disc(46, 52, 24) + disc(78, 66, 16)), (VIOLET, slice_(46, 52, 24, 270, 360)), T(arc(70, 38, 36, -10, 120)), T("M30 90L22 106M52 90L44 106M74 90L66 106", True)],
    settings=[(VIOLET, cog(50, 56, 47, 34, 8, .5, .5)), (YELLOW, disc(50, 56, 24)), (RED, slice_(50, 56, 24, 90, 180)), (VIOLET, disc(50, 56, 8)), T(disc(60, 46, 24)), T(arc(56, 50, 50, 10, 90), True)],
    store=[(SEA, box(12, 40, 80, 62)), (VIOLET, box(58, 62, 22, 40)), *[(RED if i % 2 == 0 else YELLOW, f"M{2 + i * 25} 10H{27 + i * 25}V38A12.5 12.5 0 0 1 {2 + i * 25} 38Z") for i in range(4)], T(box(22, 64, 26, 22) + "M35 64V86"), T("M64 82H68"), T("M10 4H108V44M100 58V102", True)],
    health=[(VIOLET, disc(74, 40, 26)), (RED, disc(35, 40, 26)), (RED, "M54.5 20.5L93 58.5L54.5 98L16.5 58.5Z"), (YELLOW, disc(98, 62, 8)), T("M2 62H30L40 42L54 80L64 62H90")],
    food=[(RED, slice_(48, 60, 44, 90, 360)), (YELLOW, slice_(48, 60, 35, 90, 360)), (RED, disc(32, 46, 7.5)), (RED, disc(34, 76, 7.5)), (RED, disc(62, 78, 7.5)), (SEA, "M48 56V44A12 12 0 0 0 36 56ZM18 58H28A10 10 0 0 1 18 68ZM48 80V92A10 10 0 0 1 40 80Z"), (VIOLET, box(44, 66, 8, 8)), T(slice_(58, 50, 44, 0, 90)), T(disc(78, 32, 7))],
    home=[(SEA, box(74, 10, 14, 34)), (YELLOW, box(16, 50, 72, 52)), (RED, "M2 54L52 10L102 54Z"), (VIOLET, "M40 102V80A13 13 0 0 1 66 80V102Z"), T("M58 2L108 46V54M96 62V102", False), T("M24 66H36V78H24ZM70 66H82V78H70Z")],
    pets=[(YELLOW, "M24 14H84V62A30 30 0 0 1 24 62Z"), (VIOLET, "M34 14V52H28A24 24 0 0 1 4 28V14Z"), (VIOLET, "M74 14V52H80A24 24 0 0 0 104 28V14Z"), (RED, "M46 70H62V80A8 8 0 0 1 46 80Z"), (SEA, box(28, 88, 52, 12)), ("nose", "M44 54H64A10 10 0 0 1 44 54Z", 0), N(disc(42, 40, 4), disc(66, 40, 4)), T("M54 62V70M40 70H68"), T("M74 94C92 112 108 96 98 80S82 66 96 58", True)])


def dashes(d, on=5.2, off=5.6):
    """Cut into equal pieces that begin and end with a dash."""
    out = []
    for p, closed in trace(d):
        q = np.array(p + p[:1] if closed else p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(1, round((l[-1] + (0 if closed else off)) / (on + off))); z = (l[-1] + (0 if closed else off)) / n
        for i in range(n):
            t = np.unique(np.r_[i * z, l[(l > i * z) & (l < i * z + z - off)], i * z + z - off]); out.append((np.c_[np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1])].tolist(), False))
    return out


def draw(job, px, dark=False):
    rows, pts = THINGS[job], []
    for r in rows: pts += [v for q, _ in trace(r[1]) for v in q]
    lo, hi = np.min(pts, 0) - 1.6, np.max(pts, 0) + 1.6; z = 99 / max(hi - lo); k = px / 108; m = (lo + hi) / 2; out = np.zeros((px, px, 4), np.float32)
    M = np.array([[z * k, 0, (54 - m[0] * z) * k], [0, z * k, (54 - m[1] * z) * k], [0, 0, 1]])
    for r in rows:
        if r[0] == "thread": a, c = stroke(dashes(r[1]) if r[2] else trace(r[1]), 2.4 / z, M, px), DARK
        else: a, c = fill(trace(r[1]), M, px), {"dots": DARK, "nose": DARK}.get(r[0], r[0])
        if dark and r[0] == "thread": out = over(out, solid(a, rgb(DARK)) * ground + solid(a, rgb(PALE)) * (1 - ground)); continue      # at night the thread is pale where it leaves the blocks
        out = over(out, solid(a, rgb(c))); ground = out[..., 3:].copy()
    return picture(out)


STYLE = dict(name="Blocks and Thread", halo=.95, has=tuple(THINGS), draw=draw)
