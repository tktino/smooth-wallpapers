"""Colored Outline, all 61: thick and square. One color says what a thing is, the other what it does."""
from pen import *
from lines import OUT, OUT_COLORS, OUT_NIGHT, STYLES
from filled import heart, shield, star

w = 7.5
a = lambda d: L(d, "a", w)
b = lambda d: L(d, "b", w)
bd = lambda *p: L("".join(f"M{x} {y}h.6" for x, y in p), "b", w + 1.5)
_pal = "M54 12H98V56H76V74H64V96H34L11 73V36Z"
MORE = dict(
    video=("rb", [a("M11 42H97V96H11Z"), a("M12 29L93 12"), b("M46 57V81L68 69Z")]),
    browser=("bo", [a("M11 16H97V94H11ZM11 38H97"), b("M46 52L74 65L62 69L57 81Z")]),
    files=("yb", [a("M11 91V17H42L52 30H97V91Z"), b("M29 62H79M54 62V62")]),
    store=("gr", [b("M20 12H88L98 38V50H10V38ZM40 14V48M68 14V48"), a("M19 62V96H89V62M44 96V72H64V96")]),
    notes=("yv", [a("M62 12H18V96H90V54"), a("M36 76H60"), b("M54 58L88 12L99 21L66 64L52 68Z")]),
    calculator=("sp", [a("M18 11H90V97H18ZM35 31H73"), bd((37, 53), (54, 53), (71, 53), (37, 75)), b("M54 75H72")]),
    health=("rc", [a(cuts(heart, (54, 95, 0))) if 0 else a(heart), b("M24 50H40L49 36L60 65L67 50H84")]),
    contacts=("cp", [a("M22 11H94V97H22ZM11 32H22M11 54H22M11 76H22"), O(58, 42, 11, "b", w), b("M38 78V68H78V78")]),
    wallet=("ov", [a("M11 32V95H97V32ZM11 32L74 12V30"), b("M97 53H70V74H97")]),
    bank=("bo", [a("M11 40L54 13L97 40ZM11 95H97"), b("M24 54V80M44 54V80M64 54V80M84 54V80")]),
    shopping=("pc", [a("M14 36H94V97H14Z"), b("M35 55V13H73V55")]),
    food=("ry", [a("M14 12V40H36V12M25 12V96"), b("M78 96V12C62 22 60 44 60 62H76")]),
    flights=("bc", [G([a("M54 8L64 20V40L100 66V76L64 66V82L76 92V100L54 94L32 100V92L44 82V66L8 76V66L44 40V20Z"), b("M54 32V72")], 42, (-2, 2))]),
    travel=("co", [a("M11 34H97V94H11ZM36 32V13H72V32"), b("M34 50V78M74 50V78")]),
    car=("ry", [a("M12 86V54H22L34 22H74L86 54H96V86ZM24 52H84"), b("M29 70H40M68 70H79"), a("M22 98H32M76 98H86")]),
    train=("gv", [a("M20 11H88V82H20ZM36 90L26 100M72 90L82 100"), b("M36 28H72V48H36Z"), bd((38, 65), (70, 65))]),
    fitness=("vo", [a("M22 27H38V81H22ZM70 27H86V81H70ZM38 54H70"), b("M10 43V65M98 43V65")]),
    news=("sr", [a("M82 38H97V96H11V12H82V94"), b("M28 31H66V52H28Z"), a("M28 69H66M28 82H52")]),
    books=("bo", [a("M12 13H36V96H12ZM36 28H58V96H36"), b("M68 32L86 26L99 91L80 96Z"), a("M22 32H26")]),
    recorder=("rs", [a("M39 11H69V62H39Z"), b("M20 46V80H88V46M54 80V98M36 98H72")]),
    podcasts=("vp", [a("M20 60V34L38 13H70L88 34V60"), a("M12 62H30V95H12ZM78 62H96V95H78Z"), b("M46 70V84M62 70V84M54 60V94")]),
    radio=("oc", [a("M11 36H97V95H11ZM28 34L80 12"), O(36, 65, 13, "b", w), b("M64 57H82M64 74H82")]),
    tv=("cp", [a("M11 32H97V92H11Z"), b("M34 11L54 30L74 11"), a("M80 50V52M80 70V72"), b("M28 50H60V74H28Z")]),
    translate=("bo", [a("M42 70H11V11H66V40"), a("M25 54L38 25L50 54M31 44H45"), b("M58 57H97V97H58Z"), b("M71 71H84M71 83H79")]),
    school=("vy", [a("M54 16L98 41L54 66L10 41Z"), a("M27 58V84H81V58"), b("M97 50V82")]),
    drawing=("po", [a("M38 12H72L97 36V60H72V76L60 97H36L11 72V38Z"), bd((34, 44), (54, 32), (76, 42), (32, 66)), b("M46 80H50")]),
    recipes=("oc", [a("M20 48H88V95H20ZM10 60V70M98 60V70"), b("M20 34L32 22H76L88 34M54 20V11")]),
    coffee=("os", [a("M14 42H78V95H14ZM78 54H97V78H78"), b("M32 28V11M58 28V11")]),
    tickets=("py", [a("M10 28H98V45L88 54L98 63V80H10V63L20 54L10 45Z"), b("M66 40V44M66 53V55M66 65V68M32 54H50")]),
    flashlight=("vy", [G([a("M34 36H74V48L64 62V100H44V62L34 48Z"), a("M54 74V82"), b("M54 8V22M28 14L36 25M80 14L72 25")], 38, (-3, 2))]),
    compass=("cr", [O(54, 54, 42, "a", w), b("M75 33L63 63L33 75L45 45Z")]),
    scanner=("gr", [a("M12 34V12H34M74 12H96V34M96 74V96H74M34 96H12V74"), b("M10 54H98"), a("M36 35H72M36 73H72")]),
    passwords=("yb", [a("M13 48H95V96H13Z"), a("M32 46V28L42 12H66L76 28V46"), b("M54 66V80")]),
    security=("gb", [a("M54 9L95 22V54C95 76 78 92 54 100C30 92 13 76 13 54V22Z"), b("M35 54L49 68L74 42")]),
    assistant=("vc", [a("M18 34H90V93H18ZM54 32V14"), b("M40 55V64M68 55V64M42 79H66"), a("M7 54V74M101 54V74")]),
    search=("bo", [O(46, 46, 33, "a", w), a("M71 71L96 96"), b("M29 46C29 36 36 29 46 29")]),
    downloads=("cg", [a("M12 70V96H96V70"), b("M54 11V70M31 48L54 71L77 48")]),
    cloud=("bv", [a("M36 82H29C17 82 10 74 10 63S18 44 30 44C34 29 44 21 57 21C72 21 84 32 86 46C94 48 99 55 99 64C99 74 91 82 80 82H72"), b("M54 97V54M38 69L54 53L70 69")]),
    home=("rc", [a("M10 54L54 13L98 54"), a("M22 62V96H86V62"), b("M44 96V68H64V96")]),
    people=("cv", [O(38, 32, 17, "a", w), a("M10 95V64H66V95Z"), b("M66 14C86 16 86 48 66 50M80 64H97V95H82")]),
    pets=("oy", [a("M54 52C68 52 84 70 84 82C84 95 72 97 64 92C58 89 50 89 44 92C36 97 24 95 24 82C24 70 40 52 54 52Z"), O(16, 50, 9, "b", w), O(38, 24, 10, "b", w), O(70, 24, 10, "b", w), O(92, 50, 9, "b", w)]),
    plants=("go", [a("M54 66V38M54 44H30L14 14H38L54 38M54 54L68 30H94L80 54Z"), b("M28 70H80L72 97H36Z")]),
    sleep=("vy", [a("M52 11C28 16 12 34 12 57C12 80 30 97 54 97C72 97 88 88 96 74C64 80 38 48 52 11Z"), b("M68 14H94L68 44H96")]),
    calm=("pc", [a("M54 12C70 30 70 58 54 78C38 58 38 30 54 12Z"), a("M34 34C28 32 22 31 17 32C16 56 28 78 54 78C80 78 92 56 91 32C86 31 80 32 74 34"), b("M22 95H86")]),
    sports=("oy", [O(54, 54, 42, "a", w), b("M54 14V94M24 27C40 42 40 66 24 81M84 27C68 42 68 66 84 81")]),
    work=("sy", [a("M11 34H97V94H11ZM36 32V13H72V32"), b("M13 60H42M66 60H95M44 52H64V70H44Z")]),
    gifts=("ry", [a("M12 40H96V58H12ZM21 60V96H87V60"), b("M54 40V96M54 38L28 32L34 12L54 36L74 12L80 32Z")]),
    tasks=("gb", [a("M38 18H18V97H90V18H70"), a("M40 11H68V26H40Z"), b("M35 60L49 74L74 47")]),
    meetings=("vr", [a("M11 26H70V82H11Z"), a("M72 48L97 34V74L72 60"), bd((27, 42)), b("M27 66H54")]))
DAY = dict(g="#0B8A57", y="#A35F00", o="#BF5410", r="#E23B45", p="#D63A90", v="#6A4BE0", b="#2B6BF0", c="#0C8F8F", s="#5C6C94")
NIGHT = dict(g="#3DD693", y="#FFC457", o="#FF9F68", r="#FF7B80", p="#FF8CCB", v="#AC97FF", b="#7DA6FF", c="#4FD0CC", s="#A9B8DC")
_two = lambda t: {"a": [t[0]], "b": [t[1]]}
STYLE = {**STYLES["colored-outline"], "jobs": {**{j: dict(layers=OUT[j], colors=_two(OUT_COLORS[j]), night=_two(OUT_NIGHT[j])) for j in OUT}, **{j: dict(layers=l, colors=_two([DAY[x] for x in c]), night=_two([NIGHT[x] for x in c])) for j, (c, l) in MORE.items()}}, "fit": "colored-outline"}
