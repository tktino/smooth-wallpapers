"""Blocks and Thread: a few flat shapes, squares, circles, quarters, and one fine line, solid or dashed, laid a little beside them. No shade, only overlaps."""
from pen import *
from drawing import fill, stroke, over, solid, picture
from bag import disc, box, rgb

I = np.eye(3)
RED, YELLOW, SEA, VIOLET, DARK, PALE = "#FF4A5F", "#FFCB2E", "#2CC9C4", "#6B3FE4", "#1B1440", "#FFFFFF"
T = lambda d, dash=False: ("thread", d, dash)
N = lambda *d: ("dots", "".join(d), 0)
slice_ = lambda x, y, r, a, b: f"M{f(x)} {f(y)}L" + arc(x, y, r, a, b)[1:] + "Z"



def turned(d, by=-135):
    """A path turned round the middle."""
    c, n = math.cos(math.radians(by)), math.sin(math.radians(by))
    return "".join("M" + "L".join(f"{f(54 + c * (x - 54) - n * (y - 54))} {f(54 + n * (x - 54) + c * (y - 54))}" for x, y in q) + ("Z" if z else "") for q, z in trace(d))


THINGS = dict(
    phone=[(VIOLET, turned("M36 20H72V44H36Z")), (RED, turned("M4 66V42A22 22 0 0 1 26 20H38V66Z")), (YELLOW, turned("M104 66V42A22 22 0 0 0 82 20H70V66Z")), T(arc(56, 52, 14, 0, 90)), T(arc(56, 52, 28, 0, 90), True), T(arc(56, 52, 42, 0, 90))],
    messages=[(SEA, "M4 12H74V70H32L14 90V70H4Z"), (VIOLET, "M76 42A28 28 0 0 1 104 70V98H76A28 28 0 0 1 76 42Z"), T("M18 30H52M18 44H40"), T("M48 4H84V32", True)],
    mail=[(YELLOW, box(4, 30, 82, 60)), (RED, "M4 30H86L45 66Z"), (SEA, disc(86, 88, 15)), T("M16 20H102V68M16 20L59 57L102 20"), T("M79 88L84 93L93 83")],
    camera=[(YELLOW, box(16, 14, 32, 18)), (VIOLET, box(4, 28, 94, 66)), (SEA, disc(48, 61, 25)), (YELLOW, "M48 61V47A14 14 0 0 1 62 61Z"), T(disc(56, 55, 25)), T("M56 20H90V28")],
    photos=[(SEA, box(4, 20, 80, 80)), (YELLOW, disc(60, 42, 14)), (VIOLET, "M40 100L62 66L84 90V100Z"), (RED, "M4 100V84L30 48L64 100Z"), T("M20 14V8H102V88H90"), T("M22 60L30 48L46 72", False)],
    maps=[(YELLOW, box(4, 48, 50, 52)), (SEA, box(54, 48, 50, 52)), (RED, "M54 82L30 47A29 29 0 1 1 78 47Z"), (YELLOW, disc(54, 31, 11)), T("M12 92C22 70 34 96 46 88S60 84 72 90S94 84 96 58", True), T(arc(60, 31, 29, 30, 130))],
    calendar=[(YELLOW, box(4, 22, 82, 78)), (RED, box(4, 22, 82, 24)), (VIOLET, disc(62, 80, 11)), T("M24 12V32M66 12V32"), T("M92 30H100V107H20"), T("M18 62H72M18 80H38")],
    clock=[(YELLOW, disc(48, 58, 44)), (VIOLET, slice_(48, 58, 44, 0, 90)), (RED, disc(48, 58, 7)), T(disc(57, 50, 44)), T("M48 26V58L70 70")],
    music=[(SEA, "M36 16L100 4V72H90V31L46 39V84H36Z"), (RED, disc(28, 84, 20)), (VIOLET, disc(82, 73, 20)), T("M2 58C20 42 32 66 54 54S88 44 106 56", False), T("M52 104C68 104 98 104 106 82", True)],
    weather=[(YELLOW, disc(70, 38, 28)), (SEA, box(20, 58, 60, 24) + disc(22, 64, 18) + disc(46, 52, 24) + disc(78, 66, 16)), T(arc(70, 38, 36, -10, 120)), T("M30 90L22 106M52 90L44 106M74 90L66 106", True)],
    settings=[(VIOLET, cog(50, 56, 47, 34, 8, .5, .5)), (YELLOW, disc(50, 56, 24)), (VIOLET, disc(50, 56, 8)), T(disc(60, 46, 24)), T(arc(56, 50, 50, 10, 90), True)],
    store=[(SEA, box(12, 40, 80, 62)), *[(RED if i % 2 == 0 else YELLOW, f"M{2 + i * 25} 10H{27 + i * 25}V38A12.5 12.5 0 0 1 {2 + i * 25} 38Z") for i in range(4)], T(box(22, 64, 26, 22) + "M35 64V86"), T("M58 102V62H80V102M64 82H68"), T("M10 4H108V44M100 58V102", True)],
    health=[(VIOLET, disc(74, 40, 26)), (RED, disc(35, 40, 26)), (RED, "M54.5 20.5L93 58.5L54.5 98L16.5 58.5Z"), T("M2 62H30L40 42L54 80L64 62H104")],
    food=[(RED, slice_(48, 60, 44, 90, 360)), (YELLOW, slice_(48, 60, 35, 90, 360)), (RED, disc(32, 46, 7.5)), (RED, disc(34, 76, 7.5)), (RED, disc(62, 78, 7.5)), (SEA, "M48 56V44A12 12 0 0 0 36 56ZM18 58H28A10 10 0 0 1 18 68ZM48 80V92A10 10 0 0 1 40 80Z"), T(slice_(58, 50, 44, 0, 90)), T(disc(78, 32, 7))],
    home=[(SEA, box(74, 10, 14, 34)), (YELLOW, box(16, 50, 72, 52)), (RED, "M2 54L52 10L102 54Z"), (VIOLET, "M40 102V80A13 13 0 0 1 66 80V102Z"), T("M58 2L108 46V54M96 62V102", False), T("M24 66H36V78H24ZM70 66H82V78H70Z")],
    pets=[(YELLOW, "M24 14H84V62A30 30 0 0 1 24 62Z"), (VIOLET, "M34 14V52H28A24 24 0 0 1 4 28V14Z"), (VIOLET, "M74 14V52H80A24 24 0 0 0 104 28V14Z"), (RED, "M46 70H62V80A8 8 0 0 1 46 80Z"), (SEA, box(28, 88, 52, 12)), ("nose", "M44 54H64A10 10 0 0 1 44 54Z", 0), N(disc(42, 40, 4), disc(66, 40, 4)), T("M54 62V70M40 70H68"), T("M74 94C92 112 108 96 98 80S82 66 96 58", True)],
    video=[(VIOLET, box(4, 40, 92, 60)), (YELLOW, "M4 34L88 12L93 28L8 50Z"), (RED, "M38 52L68 70L38 88Z"), T("M22 30L30 44M42 25L50 39M62 19L70 33"), T("M104 48V108H16", True)],
    browser=[(SEA, box(4, 12, 90, 74)), (VIOLET, box(4, 12, 90, 18)), (YELLOW, disc(76, 74, 28)), N(disc(15, 21, 3), disc(25, 21, 3), disc(35, 21, 3)), T("M76 46C58 60 58 88 76 102C94 88 94 60 76 46M48 74H104"), T("M14 44H42M14 56H36")],
    files=[(YELLOW, "M4 22H40L50 34H96V60H4Z"), (RED, box(20, 26, 62, 50)), (VIOLET, "M4 48H96V98H4Z"), T("M30 36H72M30 43H58"), T("M36 70H64V80H36Z"), T("M104 40V106H14", True)],
    notes=[(YELLOW, "M8 8H84V74L58 100H8Z"), (RED, "M84 74H58V100Z"), (VIOLET, "M94 26L106 38L62 82L46 86L50 70Z"), T("M20 26H70M20 42H62M20 58H46"), T("M58 74L46 86")],
    calculator=[(VIOLET, box(16, 4, 70, 100)), (YELLOW, box(26, 14, 50, 22)), *[(RED if i == 5 else SEA, disc(34 + i % 3 * 17, 52 + i // 3 * 17, 6.4)) for i in range(9)], T("M94 14V110H28"), T("M58 25H70M64 19V31")],
    games=[(VIOLET, "M30 28H78A26 26 0 0 1 104 54V74A18 18 0 0 1 72 86L66 78H42L36 86A18 18 0 0 1 4 74V54A26 26 0 0 1 30 28Z"), (YELLOW, "M24 44H36V52H44V64H36V72H24V64H16V52H24Z"), (RED, disc(84, 52, 8)), (SEA, disc(72, 68, 8)), T("M54 28C54 10 78 20 74 4"), T("M8 92C28 108 80 108 100 92", True)],
    contacts=[(RED, box(14, 6, 76, 96)), (YELLOW, disc(54, 40, 17)), (SEA, "M26 84A28 28 0 0 1 82 84Z"), T("M6 22H22M6 42H22M6 62H22M6 82H22"), T("M96 14C104 14 104 32 96 32M96 40C104 40 104 58 96 58M96 66C104 66 104 84 96 84")],
    wallet=[(SEA, "M20 26L80 8L88 40H24Z"), (VIOLET, box(4, 32, 92, 66)), (YELLOW, "M104 52H74A14 14 0 0 0 74 80H104Z"), (RED, disc(76, 66, 5.4)), T("M12 40H88V46M12 40V90H88V86", True), T("M34 32L74 20L77 32")],
    bank=[(YELLOW, box(8, 84, 92, 16)), (VIOLET, box(18, 46, 14, 38) + box(47, 46, 14, 38) + box(76, 46, 14, 38)), (RED, "M4 46L54 8L104 46Z"), (SEA, disc(54, 32, 8)), T("M40 46V84M68 46V84M2 107H106")],
    shopping=[(YELLOW, "M14 36H88L98 102H4Z"), (RED, slice_(51, 102, 34, -90, 90)), T("M34 50V26A17 17 0 0 1 68 26V50"), T("M22 46L14 94", True), (SEA, disc(51, 88, 7))],
    flights=[(RED, turned("M46 38V56L4 74V62Z", 45)), (YELLOW, turned("M62 38V56L104 74V62Z", 45)), (SEA, turned("M54 84L74 96V104H34V96Z", 45)), (VIOLET, turned("M46 100V18A8 14 0 0 1 62 18V100Z", 45)), T(turned("M54 24V84", 45)), T("M4 52L20 36M56 104L72 88", True)],
    travel=[(YELLOW, box(6, 32, 92, 62)), (RED, box(24, 32, 14, 62) + box(66, 32, 14, 62)), (VIOLET, disc(24, 97, 7) + disc(80, 97, 7)), T("M36 32V14H68V32"), T(disc(52, 62, 9)), T("M12 40V86M92 40V86", True)],
    car=[(SEA, "M20 50L34 24H74L92 50Z"), (RED, "M2 50H92A14 14 0 0 1 106 64V82H2Z"), (YELLOW, disc(28, 82, 13) + disc(80, 82, 13)), T("M54 24V82M60 60H68M30 46L40 31H70L82 46"), T("M4 102H104", True)],
    train=[(VIOLET, "M18 30A26 26 0 0 1 44 4H64A26 26 0 0 1 90 30V84H18Z"), (YELLOW, box(28, 24, 52, 26)), (RED, disc(34, 68, 7) + disc(74, 68, 7)), T("M54 24V50"), T("M34 84L16 108M74 84L92 108M26 96H82"), T("M98 24V76", True)],
    fitness=[(VIOLET, box(28, 48, 52, 12)), (RED, box(18, 24, 16, 60) + box(74, 24, 16, 60)), (YELLOW, box(6, 36, 12, 36) + box(90, 36, 12, 36)), T("M2 86C24 108 84 108 106 86", True), T("M26 18V30M82 18V30M48 40V68M60 40V68")],
    news=[(SEA, box(20, 6, 82, 90)), (YELLOW, box(6, 14, 82, 88)), (RED, box(16, 44, 32, 32)), (VIOLET, box(16, 24, 62, 11)), T("M56 46H78M56 58H78M56 70H78M16 88H70"), T("M20 72L30 58L42 72")],
    books=[(RED, box(8, 78, 88, 20)), (YELLOW, box(18, 56, 76, 20)), (VIOLET, box(6, 34, 74, 20)), (SEA, "M34 6H72V32H34Z"), T("M20 78V98M28 78V98M82 56V76M20 34V54"), T("M44 6V26L50 21L56 26V6")],
    recorder=[(VIOLET, box(34, 4, 36, 62, 18)), (YELLOW, "M34 36H70V48A18 18 0 0 1 34 48Z"), (RED, box(30, 92, 44, 12)), T("M22 40V48A30 30 0 0 0 82 48V40M52 78V92"), T("M44 16H60M44 25H60")],
    podcasts=[(VIOLET, "M10 62V48A44 44 0 0 1 98 48V62H84V48A30 30 0 0 0 24 48V62Z"), (RED, box(4, 56, 24, 40)), (YELLOW, box(80, 56, 24, 40)), T("M40 60V80M50 48V92M60 56V84M69 64V76"), T("M92 96C90 106 74 106 62 105")],
    radio=[(RED, box(4, 34, 98, 62)), (YELLOW, disc(34, 65, 21)), (SEA, box(64, 44, 28, 14)), (VIOLET, disc(70, 77, 7) + disc(87, 77, 7)), T("M24 34L84 6"), T(disc(34, 65, 13) + disc(34, 65, 5)), T("M82 44V58")],
    tv=[(VIOLET, box(4, 28, 98, 64)), (SEA, box(14, 38, 60, 44)), (YELLOW, "M14 82A34 34 0 0 1 60 60L74 82Z"), (RED, disc(88, 48, 6) + disc(88, 66, 6)), T("M32 4L52 28L74 8"), T("M24 92V104M82 92V104")],
    translate=[(YELLOW, box(4, 4, 56, 56)), (VIOLET, box(48, 46, 56, 56)), T("M17 48L32 15L47 48M23 36H41"), T("M75 54L78 61M57 67H95M88 67C84 81 74 90 59 95M64 67C68 81 78 90 93 95"), T("M72 14H92V34M36 94H16V74", True)],
    school=[(VIOLET, "M54 14L106 40L54 66L2 40Z"), (YELLOW, "M24 56L54 71L84 56V78C70 92 38 92 24 78Z"), T("M54 40L94 50V82"), (RED, "M88 80H100L104 100H84Z"), T("M10 50V86A10 10 0 0 0 20 100H70", False)],
    drawing=[(SEA, "M8 24H76V92H8Z"), (YELLOW, slice_(8, 92, 48, 0, 90)), (RED, "M88 4L104 20L62 62L46 46Z"), (VIOLET, "M46 46L62 62C58 78 40 78 30 74C40 68 36 54 46 46Z"), T("M18 34H38M18 34V52"), T("M96 58C108 74 100 100 84 100S60 104 40 102", True)],
    recipes=[(RED, "M14 46H88V80A18 18 0 0 1 70 98H32A18 18 0 0 1 14 80Z"), (YELLOW, "M10 46A41 24 0 0 1 92 46Z"), (VIOLET, disc(51, 18, 7)), T("M14 60H2V72H14M88 60H100V72H88"), T("M36 68L42 86M51 68V86M66 68L60 86")],
    coffee=[(VIOLET, "M8 38H78V66A28 28 0 0 1 50 94H36A28 28 0 0 1 8 66Z"), (YELLOW, slice_(43, 38, 26, 90, 270)), (RED, box(2, 96, 84, 9)), T("M78 46H88A14 14 0 0 1 88 74H76"), T("M30 28C22 18 38 14 30 4M52 28C44 18 60 14 52 4")],
    tickets=[(SEA, "M22 14L98 4L103 46L26 56Z"), (RED, "M4 42H96V60A9 9 0 0 0 96 78V96H4V78A9 9 0 0 0 4 60Z"), (YELLOW, disc(34, 69, 14)), T("M66 42V96", True), T("M76 58H86M76 69H86M76 80H86M27 69L32 74L42 63")],
    flashlight=[(VIOLET, box(4, 42, 44, 26)), (RED, "M48 42L64 28V82L48 68Z"), (YELLOW, "M64 28A27 27 0 0 1 64 82Z"), T("M14 55H30"), T("M98 34L108 28M100 55H110M98 76L108 82"), T("M4 78H42", True)],
    compass=[(SEA, disc(50, 58, 45)), (YELLOW, disc(50, 58, 30)), (RED, "M72 36L58 66L42 50Z"), (VIOLET, "M28 80L42 50L58 66Z"), T(disc(58, 50, 45)), T("M50 18V26M50 90V98M10 58H18M82 58H90")],
    scanner=[(YELLOW, box(18, 6, 66, 78)), (VIOLET, box(4, 58, 94, 40)), (SEA, box(16, 70, 70, 10)), T("M30 20H70M30 32H70M30 44H54"), T("M2 58H106"), (RED, disc(84, 89, 4))],
    passwords=[(YELLOW, box(12, 44, 76, 58)), (VIOLET, disc(50, 66, 11)), (VIOLET, "M46 68H54L58 90H42Z"), T("M26 44V28A24 24 0 0 1 74 28V44"), T("M34 44V28A16 16 0 0 1 66 28V44"), T("M20 52V94H80V52", True)],
    security=[(SEA, "M50 4L94 18V50C94 78 76 94 50 104Z"), (VIOLET, "M50 4L6 18V50C6 78 24 94 50 104Z"), (YELLOW, disc(50, 52, 24)), T("M38 52L47 62L64 42"), T("M102 26V56C102 82 88 98 66 108")],
    assistant=[(SEA, box(16, 30, 70, 52)), (VIOLET, box(28, 88, 46, 14)), (YELLOW, disc(38, 52, 9) + disc(64, 52, 9)), (RED, disc(51, 11, 7)), T("M51 18V30M8 46V66M94 46V66"), T("M38 70C46 77 56 77 64 70"), N(disc(38, 52, 3.4), disc(64, 52, 3.4))],
    search=[(RED, "M64 74L74 64L104 94L94 104Z"), (YELLOW, disc(44, 44, 38)), (SEA, disc(44, 44, 26)), T(disc(52, 38, 38)), T(arc(44, 44, 17, 280, 350)), T("M8 94H54", True)],
    downloads=[(VIOLET, "M4 58H34V74H72V58H102V100H4Z"), (RED, "M42 4H64V36H82L53 66L24 36H42Z"), T("M12 48V12H28M94 48V12H78", True), T("M20 88H86")],
    cloud=[(SEA, disc(28, 58, 24) + disc(56, 38, 30) + disc(82, 58, 22) + box(28, 56, 54, 26)), (RED, "M56 40L80 66H66V100H46V66H32Z"), T("M20 92H34M78 92H100"), T(arc(66, 34, 32, -20, 100))],
    people=[(SEA, disc(76, 34, 15)), (VIOLET, "M52 90A25 25 0 0 1 102 90Z"), (YELLOW, disc(38, 36, 19)), (RED, "M4 100A34 34 0 0 1 72 100Z"), T(arc(46, 32, 19, 20, 170)), T("M30 72L38 82L46 72M38 82V100")],
    plants=[(RED, "M22 66H82L74 104H30Z"), (SEA, "M52 58C52 34 34 20 8 18C8 44 26 58 52 58Z"), (YELLOW, "M52 46C52 24 68 8 98 4C98 32 80 46 52 46Z"), T("M52 66C52 46 38 34 24 30M52 54C58 36 72 24 84 18"), T("M16 74H88", False)],
    sleep=[(VIOLET, disc(46, 62, 42)), (YELLOW, "M38 32A32 32 0 1 0 76 72A30 30 0 0 1 38 32Z"), T("M80 22H96L80 40H96"), T("M64 2H76L64 15H76"), T(arc(38, 70, 42, 160, 280), True)],
    calm=[(SEA, "M4 84A50 18 0 0 1 104 84Z"), (VIOLET, "M54 82C24 82 8 62 6 38C32 40 50 56 54 82ZM54 82C84 82 100 62 102 38C76 40 58 56 54 82Z"), (RED, "M54 82C32 62 34 30 54 8C74 30 76 62 54 82Z"), (YELLOW, "M54 82C44 70 44 56 54 44C64 56 64 70 54 82Z"), T("M14 96H94M32 105H76")],
    sports=[(YELLOW, box(4, 6, 84, 54)), (VIOLET, box(32, 24, 28, 24)), (RED, disc(72, 74, 30)), T("M72 44V104M42 74H102M52 52C66 66 66 82 52 96M92 52C78 66 78 82 92 96"), T("M14 102C8 88 14 74 30 72", True)],
    work=[(VIOLET, box(4, 64, 100, 12)), (RED, box(70, 76, 28, 28)), (SEA, box(20, 18, 54, 38)), (YELLOW, box(12, 56, 70, 8)), T("M30 30H52M30 40H62"), T("M14 76V104M78 90H90"), T("M82 24H96V56", True)],
    gifts=[(VIOLET, box(12, 50, 74, 52)), (YELLOW, box(6, 32, 86, 18)), (RED, box(42, 32, 14, 70)), T("M49 32C20 32 16 4 32 6S49 20 49 32C49 20 52 4 66 6S78 32 49 32"), T("M22 62V92M31 62V92M67 62V92M76 62V92", True)],
    tasks=[(VIOLET, box(8, 12, 78, 92)), (YELLOW, box(18, 26, 58, 68)), (RED, box(32, 4, 30, 16)), T("M25 42L30 47L39 36M25 61L30 66L39 55M46 42H68M46 61H68"), (SEA, disc(32, 81, 6)), T("M46 81H64"), T("M94 24V104")],
    meetings=[(SEA, box(4, 12, 98, 66)), (VIOLET, box(53, 12, 49, 66)), (YELLOW, disc(28.5, 36, 11) + disc(77.5, 36, 11)), (RED, "M10 78A18.5 20 0 0 1 47 78ZM59 78A18.5 20 0 0 1 96 78Z"), T("M53 78V98M30 99H76"), T("M42 5H64")])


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
