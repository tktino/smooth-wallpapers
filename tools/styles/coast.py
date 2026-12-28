"""Coast: things that the sea leaves or a harbor needs, painted in thick matte color. The shade is made of grains, never of a smooth blend."""
from matter import *

FOAM, SAND, DRIFT, OLD, RED, CORAL, TEAL, SEA, NAVY, HEMP, BRASS_, FLOAT, PEBBLE, SUN = "#F7F0E1", "#E6C78F", "#BFA183", "#8F7157", "#DB4A32", "#F2916E", "#2E939B", "#5DB7BC", "#1F3F5E", "#DDB878", "#E0A83E", "#7CC9B0", "#8E9CA6", "#F6BE4A"
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
wave = lambda y, a=3.2, n=3, x0=0, x1=108: f"M{x0} {y}" + "".join(f"q{(x1-x0)/n/4:.1f} {-a} {(x1-x0)/n/2:.1f} 0t{(x1-x0)/n/2:.1f} 0" for _ in range(n))


def scallop(color, deep):
    """A fan shell around 54, 54; the hinge is below."""
    p = []; hx_, hy = 54, 86
    for i in range(0, 169):
        t = math.radians(-84 + i); r = 57 + 2.6 * abs(math.sin(math.radians(i * 180 / 24))) - 13 * abs(math.sin(t)) ** 3
        p.append(f"{hx_ + r * math.sin(t):.1f} {hy - r * math.cos(t):.1f}")
    fan = "M" + "L".join(p) + "L62 92L46 92Z"; ribs = [f"M{hx_ + 9 * math.sin(math.radians(a)):.1f} {hy - 9 * math.cos(math.radians(a)):.1f}L{hx_ + q * math.sin(math.radians(a)):.1f} {hy - q * math.cos(math.radians(a)):.1f}" for a, q in ((-60, 45), (-36, 51), (-12, 54), (12, 54), (36, 51), (60, 45))]
    return [M("plain", color, "M36 80H72L76 96C66 92 42 92 32 96Z", r=4), M("plain", color, fan, r=15, up=.8), I(deep, 4, arc(54, 86, 44, -66, 66), solid=.45, clip=[fan]), I(deep, 3, arc(54, 86, 29, -64, 64), solid=.35, clip=[fan]), I(deep, 3, *ribs, solid=.75)]


def star(color, x=54, y=54, r=48, turn=0):
    """A starfish with soft arms."""
    q = []
    for i in range(10):
        a = math.radians(i * 36 + turn); q.append((x + (r if i % 2 == 0 else r * .43) * math.sin(a), y - (r if i % 2 == 0 else r * .43) * math.cos(a)))
    d = f"M{(q[9][0]+q[0][0])/2:.1f} {(q[9][1]+q[0][1])/2:.1f}" + "".join(f"Q{q[i][0]:.1f} {q[i][1]:.1f} {(q[i][0]+q[(i+1)%10][0])/2:.1f} {(q[i][1]+q[(i+1)%10][1])/2:.1f}" for i in range(10)) + "Z"
    return [M("stone", color, d, r=r * .26, up=.9)]


plank = lambda x, y, w, h, c=DRIFT, a=0, r=2.5: M("wood", c, rr(x, y, w, h, r), r=2.2, ang=a, rough=.5)
dots = lambda c, r, *q: I(c, 1, *[C(x, y, r) for x, y in q])

COAST = dict(
    # the receiver is driftwood, and a shell at each end lets you hear the sea
    phone=[rope("M78 96C90 102 100 92 98 80", 5.4), rope("M10 34C4 48 8 62 15 74S22 96 36 97S60 94 78 96", 5.4),
           M("wood", "#A9835C", "M30 6C38 3 44 6 48 13L55 31C57 38 55 42 50 46L42 51C47 61 53 67 62 71L68 63C72 58 76 57 83 60L98 67C105 70 107 75 105 82C101 95 92 101 80 101C40 99 9 68 8 33C8 18 15 9 30 6Z", r=10, ang=46, up=.8, rough=.3), *put(scallop(CORAL, "#A93B2A"), 34, 28, .44, 58), *put(scallop(CORAL, "#A93B2A"), 82, 77, .44, 32)],
    # a letter in a bottle, on its way
    messages=[*put([M("wood", "#B9834F", rr(42, 0, 24, 17, 3), r=3), M("glass", SEA, "M42 13H66V31C66 38 84 40 84 56V97C84 104 79 108 72 108H36C29 108 24 104 24 97V56C24 40 42 38 42 31Z", r=11, up=.7), M("glass", TEAL, rr(38, 12, 32, 8, 4), r=3),
                    M("paper", FOAM, rr(34, 48, 40, 50, 3), r=3, rough=.5), I("#6B5B4B", 3, "M41 58H66M41 67H62M41 85H66", solid=.75), I(RED, 1, R(34, 73, 40, 6)), M("plain", RED, C(54, 76, 6), r=3), I("#FFFFFF", 4, "M30 60V92", solid=.75)], 55, 51, .93, 26),
              M("plain", NAVY, wave(90, 5, 3, 2, 106) + "V96C104 104 98 106 92 106H16C8 106 2 102 2 94Z", r=4), I(FOAM, 3.4, wave(91, 5, 3, 4, 104), solid=.95), I(SEA, 2.6, "M22 99H44M62 98H82", solid=.8)],
    # sealed with a shell, tied with a cord
    mail=[M("paper", FOAM, "M8 20L98 16C101 16 103 18 103 21L105 84C105 88 103 90 100 90L10 94C7 94 5 92 5 89L4 25C4 22 5 20 8 20Z", r=3, rough=.7), I("#A98F6C", 2.6, "M7 91L42 58M102 88L66 57", solid=.8),
          M("paper", "#EBDCC0", "M7 21L99 17C102 18 102 21 100 23L60 62C56 66 51 66 47 62L6 26C5 24 5 22 7 21Z", r=3, rough=.5), rope("M80 16L83 90", 5), rope("M4 77L105 73", 5), *put(scallop(CORAL, "#A93B2A"), 54, 57, .46)],
    # it looks through a porthole
    camera=[rope("M12 40C2 12 30 6 54 6S106 12 96 40", 5.4), M("plain", RED, rr(20, 21, 18, 12, 3), r=3), M("plain", "#C9D6D2", "M42 16H70L76 32H36Z", r=3), M("enamel", TEAL, rr(5, 28, 98, 68, 11), r=6), M("wood", DRIFT, "M5 74H103V85C103 92 98 96 92 96H16C10 96 5 92 5 85Z", r=4),
            M("brass", BRASS_, C(54, 62, 31), r=5), dots("#7A4F16", 2.3, *[(54 + 26 * math.sin(math.radians(a)), 62 - 26 * math.cos(math.radians(a))) for a in range(22, 360, 45)]), M("glass", NAVY, C(54, 62, 20), r=9, up=.6), M("glass", SEA, C(54, 62, 10), r=5), I("#FFFFFF", 4.4, arc(54, 62, 14, -75, -15), solid=.9), M("plain", FOAM, rr(80, 37, 15, 10, 3), r=2)],
    # a day at the beach, framed in driftwood
    photos=[rope("M20 28L54 5L88 28", 4.6), M("plain", "#BFE3E0", R(14, 28, 80, 68)), M("plain", SUN, C(72, 45, 9), r=4, drop=0), M("plain", TEAL, "M12 60H96V84H12Z", r=1, drop=0), I(FOAM, 2.4, wave(68, 2, 4, 16, 92), solid=.7), M("plain", FOAM, "M12 80C30 72 44 86 62 80S84 74 96 78V98H12Z", r=2, drop=.4), M("plain", SAND, "M12 86C30 78 46 91 62 86S84 80 96 84V98H12Z", r=2, drop=0),
            M("plain", NAVY, "M26 60H50L46 67H31Z", r=2, drop=.3), M("plain", FOAM, "M37 34V58H23Z", r=2, drop=.3), M("plain", RED, "M40 38V58H51Z", r=2, drop=.3),
            plank(4, 24, 100, 13), plank(4, 90, 100, 13), plank(6, 20, 13, 86, OLD, 90), plank(89, 20, 13, 86, OLD, 90), *put(star(CORAL, r=50), 91, 92, .34, 12)],
    # a sheet of sea with a float where you want to go
    maps=[M("paper", "#EFE0C0", "M4 36L36 26V94L4 104Z", r=2, rough=.5), M("paper", "#DECDAA", "M36 26L72 36V104L36 94Z", r=2, rough=.5), M("paper", "#EFE0C0", "M72 36L104 26V94L72 104Z", r=2, rough=.5),
          I(SEA, 1, F("M4 60C16 54 22 74 36 70V94L4 104ZM72 62C84 54 92 66 104 58V94L72 104Z"), F("M36 70C48 66 58 78 72 72V104L36 94Z"), solid=.75), I(RED, 3.6, "M13 84L18 80M25 77L29 76M80 86L86 80M80 80L86 86", solid=.95),
          M("plain", RED, "M54 90C50 74 30 58 30 34A24 24 0 0 1 78 34C78 58 58 74 54 90Z", r=10), M("plain", FOAM, "M28 38H80V52H28Z", r=3, up=.3, drop=0, clip=["M54 90C50 74 30 58 30 34A24 24 0 0 1 78 34C78 58 58 74 54 90Z"]), M("wood", OLD, rr(49, 2, 10, 13, 3), r=3, ang=90), I("#FFFFFF", 4, arc(54, 34, 17, -70, -25), solid=.7)],
    # hung on a stick; a starfish for today
    calendar=[rope("M16 16L54 6L92 16", 4.4), M("paper", FOAM, "M12 20H96L98 98C98 101 96 103 93 103H15C12 103 10 101 10 98Z", r=3, rough=.6), M("plain", TEAL, "M12 20H96L97 40H11Z", r=2, up=.4, drop=0), M("wood", DRIFT, "M4 16C10 10 30 14 54 13S98 11 104 16C106 22 100 25 92 24S24 27 10 25C4 24 2 20 4 16Z", r=5, rough=.6),
              *[M("stone", c, C(x, y, 5.6), r=4, drop=.5) for x, y, c in ((26, 54, PEBBLE), (45, 54, "#B5BFC4"), (64, 54, PEBBLE), (83, 54, "#C9B8A2"), (26, 72, "#B5BFC4"), (26, 90, PEBBLE), (45, 90, "#C9B8A2"))], *put(star(CORAL, r=52), 65, 80, .46, 10)],
    # the clock of a ship
    clock=[M("brass", BRASS_, rr(44, 0, 20, 14, 5), r=4), M("brass", BRASS_, C(54, 57, 49), r=7), dots("#7A4F16", 2.8, *[(54 + 43 * math.sin(math.radians(a)), 57 - 43 * math.cos(math.radians(a))) for a in range(30, 390, 60)]), M("plain", NAVY, C(54, 57, 37), r=2), M("paper", FOAM, C(54, 57, 34), r=3),
           I(NAVY, 4, *[f"M{54+26*math.sin(math.radians(a)):.1f} {57-26*math.cos(math.radians(a)):.1f}L{54+30*math.sin(math.radians(a)):.1f} {57-30*math.cos(math.radians(a)):.1f}" for a in range(0, 360, 30)]), M("plain", NAVY, L("M54 57V35", "a", 6.4), r=2, drop=.5), M("plain", RED, L("M54 57L72 67", "a", 6.4), r=2, drop=.5), M("brass", BRASS_, C(54, 57, 5.4), r=3)],
    # two floats of glass on driftwood
    music=[M("wood", DRIFT, "M35 20L46 17V80L36 82Z", r=4, ang=90, rough=.5), M("wood", DRIFT, "M84 10L95 8V68L85 70Z", r=4, ang=90, rough=.5), M("wood", OLD, "M33 18C50 12 78 8 98 2L99 23C80 26 54 32 34 38Z", r=5, ang=-14, rough=.7),
           *[q for x, y, c in ((28, 82, FLOAT), (77, 71, SEA)) for q in (M("glass", c, C(x, y, 20), r=17, up=.8), I("#FFFFFF", 4.4, arc(x, y, 13, -70, -20), solid=.85))], rope("M10 78C20 88 38 88 47 78", 4), rope("M28 62C20 74 20 90 28 101", 4), rope("M59 67C69 77 87 77 96 67", 4), rope("M77 51C69 63 69 79 77 90", 4)],
    # sun, a cloud, and the sea below
    weather=[M("plain", SUN, C(68, 38, 28), r=9), M("plain", TEAL, "M4 74Q17 64 30 74T56 74T82 74T104 72V90C104 99 98 104 90 104H18C10 104 4 99 4 90Z", r=6), I(FOAM, 4, "M6 75Q17 65 30 75T56 75T82 75T102 73"), I(SEA, 3.4, wave(88, 3, 3, 14, 94), solid=.95),
             M("plain", FOAM, "M24 68C12 68 4 61 4 51S12 35 22 35C25 24 34 18 44 18C57 18 66 27 67 39C76 40 81 46 81 54C81 62 75 68 66 68Z", r=9, up=.55)],
    # who holds the wheel sets the course
    settings=[*[M("wood", OLD, G([F("M50 40V16C46 12 47 2 54 2S62 12 58 16V40Z")], turn=a), r=4, ang=90 + a) for a in range(0, 360, 45)], M("wood", "#B4744A", ring(54, 54, 37, False) + ring(54, 54, 24), r=5, lines=.5), *[M("brass", BRASS_, C(54 + 30.5 * math.sin(math.radians(a)), 54 - 30.5 * math.cos(math.radians(a)), 3.6), r=2, drop=.4) for a in range(22, 382, 45)], M("brass", BRASS_, C(54, 54, 14), r=6), M("wood", OLD, C(54, 54, 5.4), r=3)],
    # the stall on the beach
    store=[M("wood", OLD, R(12, 36, 8, 68), r=3, ang=90), M("wood", OLD, R(88, 36, 8, 68), r=3, ang=90), M("plain", NAVY, R(18, 40, 72, 34), r=1), M("plain", CORAL, "M26 74V64C26 56 38 56 38 64V74Z", r=4), M("plain", SUN, C(52, 66, 8), r=5), M("plain", FLOAT, C(68, 67, 8), r=5), M("plain", "#4C3A2E", R(12, 80, 84, 23), r=1), plank(6, 72, 96, 10, DRIFT), *[plank(10, 82 + 7.6 * i, 88, 7.6, (DRIFT, OLD, DRIFT)[i], r=1.5) for i in range(3)],
           *[M("cloth", (RED, FOAM)[i % 2], f"M{14+i*80/7:.1f} 6H{14+(i+1)*80/7:.1f}L{3+(i+1)*102/7:.1f} 38C{3+(i+1)*102/7:.1f} 49 {3+i*102/7:.1f} 49 {3+i*102/7:.1f} 38Z", r=2.4, up=.7, drop=.8) for i in range(7)]],
    # a heart that keeps you above water
    health=[M("enamel", RED, F(heart), r=13, up=.9), *[M("enamel", FOAM, q, r=13, up=.01, drop=0, clip=[heart]) for q in ("M-4 48L26 38L34 58L4 70Z", "M112 48L82 38L74 58L104 70Z", "M44 76L64 76L72 108H36Z")], M("plain", "#8E2A20", "M54 74C40 63 31 54 31 43C31 35 37 31 43 31C48 31 52 34 54 38C56 34 60 31 65 31C71 31 77 35 77 43C77 54 68 63 54 74Z", r=3, up=-1, drop=0),
            I("#FFFFFF", 5, "M18 34C19 26 24 21 31 20", solid=.75)],
    # caught this morning
    food=[M("enamel", FOAM, C(54, 56, 49), r=5), I(TEAL, 3.4, O(54, 56, 43, "a", 3.4)), M("enamel", "#E9E2D2", C(54, 56, 36), r=4, up=-.6, drop=0), M("plain", SUN, C(76, 80, 14), r=4), I(FOAM, 2.4, O(76, 80, 10.4, "a", 2.4), "M76 72V88M69 76L83 84M69 84L83 76", solid=.9),
          M("plain", TEAL, "M76 50L99 33C96 45 97 56 102 67L78 58Z", r=4), M("plain", TEAL, "M40 38C48 24 62 27 66 40Z", r=3), M("plain", SEA, "M8 54C20 34 44 28 62 38C70 42 76 48 82 54C76 62 68 68 60 71C42 78 20 72 8 54Z", r=13, up=.8), I(NAVY, 3, "M34 40C42 48 42 62 34 71", solid=.8), I(NAVY, 2.4, "M50 44C54 48 54 52 50 56M50 58C54 61 54 65 50 68M62 47C66 51 66 55 62 59", solid=.65), M("plain", FOAM, C(24, 51, 5), r=2, drop=0), I(NAVY, 1, C(23.4, 51, 2.8))],
    # a hut on the sand
    home=[M("plain", SAND, "M2 98C20 86 40 92 58 92S92 88 106 97C106 104 100 106 90 106H16C6 106 2 104 2 98Z", r=4), M("plain", FOAM, "M20 40L54 12L88 40V50H20Z", r=1), *[M("wood", (TEAL, FOAM)[i % 2], R(16 + i * 8.45, 34, 8.45, 62), r=1.2, ang=90, drop=0, lines=.5) for i in range(9)], M("wood", RED, "M54 2L106 42L98 53L54 19L10 53L2 42Z", r=4, ang=38, lines=.4), M("plain", FOAM, R(38, 54, 32, 42), r=2), M("wood", NAVY, R(42, 58, 24, 38), r=2, ang=90, lines=.5), M("brass", BRASS_, C(60, 78, 3), r=2), M("plain", RED, C(54, 40, 7.4), r=3), I(FOAM, 1, C(54, 40, 3.2))],
    # the cat of the harbor, asleep in the ropes
    pets=[rope("M12 74C20 60 88 60 96 74", 10, "#C9A365"), *put([M("plain", "#C98A4E", "M16 10C20 4 26 8 40 21Q54 17 68 21C82 8 88 4 92 10C98 24 99 36 101 50C106 78 84 97 54 97S2 78 7 50C9 36 10 24 16 10Z", r=18, up=.7), I(CORAL, 1, F("M22 19L35 28C29 31 25 35 22 41Z"), F("M86 19L73 28C79 31 83 35 86 41Z")), M("plain", FOAM, "M54 50C49 60 36 59 31 72C27 86 40 95 54 95S81 86 77 72C72 59 59 60 54 50Z", r=9, up=.5, drop=0),
                I("#84502A", 5.4, "M54 19V34M41 21L44 33M67 21L64 33M10 58L23 60M12 70L24 68M98 58L85 60M96 70L84 68", solid=.85), I("#4A2C1B", 4.6, "M25 52C28 60 40 60 43 52M65 52C68 60 80 60 83 52"), M("plain", "#C6574A", "M46 65H62C62 71 58 75 54 76C50 75 46 71 46 65Z", r=3, drop=.3), I("#4A2C1B", 3.2, "M54 76V79C51 86 43 85 41 80M54 79C57 86 65 85 67 80")], 54, 47, .88),
          rope("M10 79C18 93 90 93 98 78", 11), rope("M11 89C20 101 88 101 97 89", 11)])

draw = lambda job, px, dark: make(COAST[job], "coast" + job, px, "grain")
STYLE = dict(name="Washed Ashore", halo=.95, has=tuple(COAST), draw=draw)
