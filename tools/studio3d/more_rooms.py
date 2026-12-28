"""More rooms, each with what its icons and widgets are made of, side by side. Read interiors.py and dresses.py first: the same words, the same numbers.
Icons stand between y = .4 and the floor before the thing in the middle. So everything stands on a plain base, and the floor is plain."""
from interiors import ROOMS, SKY, room, night
from dresses import BRASS, CHROME, DRESSES, ICONS, bur, clo, dress, lac, mar, pla, ter, tra, vel, woo

wea = lambda h: f"weave(P * .35, lin(0x{h}))"
ADDED = "2026-12-28"
OUT = dict(window=None, lights={i: dict(room=c) for i, c in enumerate(((.34, .34, .48), (.36, .44, .58), (.34, .24, .34), (.035, .045, .09)))})   # under the sky
BASE = "ADD(cyl(p - float3(0, .22, .9), .98, .22, .03), 20)\n"          # a round base, .44 high


def icons(ident, which):
    ICONS[ident] = which
    DRESSES[ident]["added"] = ADDED


# ---- 1 Tomato Stair
room("tomato-stair", hero=(0, 2.08, .9), tall=4.5, wide=2.8, sun=(-.62, .60, .52), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    """ + BASE + """
    ADD(cyl(p - float3(0, 1.26, .9), .085, .84, .03), 10) ADD(ball(p - float3(0, 2.14, .9), .13), 11)
    for (int i = 0; i < 10; i++) { float3 q = p - float3(0, .56 + .155 * i, .9); float2 r = rot(q.xz, .55 * i + .3); ADD(box(float3(r.x - .37, q.y, r.y), float3(.37, .032, .15), .025), 10) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xE6D3BC)); else if (id < 2.5) m = lacquer(lin(0xD9BFA2), .16); else if (id < 10.5) m = lacquer(lin(0xD8301C), .02); else if (id < 11.5) m = steel(float3(1.0, .64, .22), .10); else m = plaster(p, lin(0xEAD9C4), .5);
    """, lamp=[((-1.2, 2.0, 2.7), .18, (1.0, .74, .50))])
dress("tomato-stair", "Tomato Stair", "Ten steps up, and nowhere you have to be.", "A red stair that winds round itself in a cream room.", ["red", "cream", "stairs", "spiral", "gloss", "bold"], "Circle", "Space Grotesk", 28,
      ("#4A150C", "#FBF1E4", "#B8240F", "#FFFFFF", [lac("C42A16", .02), lac("A82010", .02), lac("D23A20", .02)], None, None),
      ("#FFEEDF", "#3E1610", "#FF9A80", "#FFEFE2", [lac("8E1C0E", .02), lac("74160A", .02), lac("9A2A14", .02)], None, None))
icons("tomato-stair", "pastel-shelf")

# ---- 2 Lemon Dome
room("lemon-dome", hero=(0, 2.0, .5), tall=4.5, wide=2.8, sun=(-.60, .60, .54), shape="""
    ADD(max(p.z, -ball(p - float3(0, 1.20, .12), .92)), 1) ADD(p.y, 2)
    ADD(cyl(p - float3(0, .22, .75), .80, .22, .03), 20)
    { float3 q = p - float3(0, .44, .75); ADD(smin(egg(q - float3(0, .43, 0), float3(.45, .43, .45)), ball(q - float3(.03, 1.02, 0), .24), .42), 10) ADD(rod(q, float3(.04, 1.22, 0), float3(.12, 1.50, .02), .022), 11) }
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xF2C53A), .8); else if (id < 2.5) m = lacquer(lin(0xE3B032), .18); else if (id < 10.5) m = lacquer(lin(0xF8F3E8), .03); else if (id < 11.5) m = wood(p.yxz, lin(0x2A160C), lin(0x4A2A18)); else m = plaster(p, lin(0xF4CE58), .5);
    """, lamp=[((0, 1.95, .35), .07, (.8, .56, .30)), ((-1.2, 2.0, 2.7), .16, (1.0, .72, .42))])
dress("lemon-dome", "Lemon Dome", "One white pear, and a whole room to applaud it.", "A white pear in a round hollow of lemon plaster.", ["yellow", "lemon", "white", "pear", "plaster", "sunny"], "Circle", "Nunito", 34,
      ("#3A2A06", "#FFF6D8", "#9A5206", "#33240A", [pla("F6D468"), pla("F9E6A6"), lac("F8F1E0", .04)], None, None),
      ("#FFF2C8", "#33280C", "#FFD04A", "#FFF3CC", [pla("6A4E0C"), pla("54400E"), lac("4A3410", .04)], None, None))
icons("lemon-dome", "toy-shelf")

# ---- 3 Coral Ring
room("coral-ring", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.64, .58, .52), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    """ + BASE + """
    { float3 q = p - float3(0, 1.28, .9); ADD(length(float2(length(q.xy) - .66, q.z)) - .175, 10) } ADD(ball(p - float3(.0, .82, .9), .20), 11)
    """, look="""
    if (id < 1.5) { float3 k = cells(p * 38), l = cells(p * 90); m.col = mix(lin(0x9A6A42), lin(0xC79A68), k.z * .7 + .3 * l.z) * (1 - .35 * smoothstep(.75, 1.0, l.z)); m.col = mix(m.col, lin(0xB08358), smoothstep(1.4, 2.1, p.y) * .75); m.rough = 1; } else if (id < 2.5) m = lacquer(lin(0xA87850), .22);
    else if (id < 10.5) m = lacquer(lin(0xF2604A), .02); else if (id < 11.5) m = lacquer(lin(0xF9EBDD), .03); else m = plaster(p, lin(0xC39A70), .6);
    """, lamp=[((-1.2, 2.0, 2.6), .18, (1.0, .72, .48))])
dress("coral-ring", "Coral Ring", "Cork on the wall, and one round idea in front of it.", "A glossy coral ring before a wall of cork.", ["coral", "cork", "ring", "brown", "warm", "gloss"], "Circle", "Nunito", 32,
      ("#4A2013", "#FBEFE2", "#B23A20", "#4A1810", [lac("F69C88"), lac("F9C2AE"), pla("E6C49C")], None, None),
      ("#FFEDE0", "#3C2318", "#FFA088", "#FFEDE4", [lac("8A2C1C"), pla("5C3C24"), lac("702214")], None, None))
icons("coral-ring", "watercolor")

# ---- 4 Ultraviolet Hall
room("ultraviolet-hall", hero=(0, 2.10, 1.0), tall=4.5, wide=2.8, sun=(-.55, .60, .58), shape="""
    ADD(p.z + 1.4, 1) ADD(p.y, 2)
    for (int i = 0; i < 5; i++) { float d = box2(p.xy - float2(0, .70), float2(1.0 - .13 * i, 1.46 - .13 * i), .34); ADD(push(abs(d) - .065, p.z - 1.0 + .46 * i, .07, .03), 10 + i) }
    ADD(ball(p - float3(0, .98, -.95), .30), 50)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x4A2A9A)); else if (id < 2.5) m = lacquer(lin(0x3C2388), .14); else if (id < 20) { float k = (id - 10) / 4.0; m = lacquer(mix(lin(0x5A34D0), lin(0xE27AE8), k), .06); } else m = shine(U3(44));
    """, lamp=[((0, .98, -.95), .30, (.22, .12, .20)), ((-1.2, 2.0, 2.8), .16, (.70, .55, 1.0))])
dress("ultraviolet-hall", "Ultraviolet Hall", "Keep walking. It gets pinker.", "Five frames, one behind the other, from violet to pink.", ["violet", "purple", "pink", "frames", "gradient", "tunnel"], "Smooth", "Space Grotesk", 34,
      ("#2A1468", "#F1ECFD", "#8A1F9E", "#FFFFFF", [lac("5A34C8"), lac("7A3CC4"), lac("9A3CB4")], None, None),
      ("#F3EDFF", "#22124E", "#F2A0F6", "#FAEEFF", [lac("3A2090"), lac("54248E"), lac("6E2A80")], None, None))
icons("ultraviolet-hall", "glass-shelf")

# ---- 5 Papaya Wave
room("papaya-wave", hero=(0, 2.0, .9), tall=4.5, wide=2.8, sun=(-.74, .52, .42), shape="""
    { float w = mix(.11, .05, smoothstep(1.7, 2.4, p.y)) * smoothstep(.2, .7, p.y); ADD((p.z - w * sin(p.x * 5.2 + 1.1 * sin(p.y * 1.5 + .6))) * .72, 1) } ADD(p.y, 2)
    ADD(box(p - float3(0, .24, .95), float3(1.02, .24, .34), .10), 20)
    ADD(ball(p - float3(-.30, .92, .95), .44), 10) ADD(ball(p - float3(.46, .72, 1.0), .24), 11) ADD(ball(p - float3(-.22, 1.50, .95), .145), 12)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xF08A4A), .5); else if (id < 2.5) m = lacquer(lin(0xDE7B42), .18); else if (id < 10.5) m = lacquer(lin(0xFAF0E2), .03); else if (id < 11.5) m = lacquer(lin(0x16706A), .03); else if (id < 12.5) m = steel(float3(1.0, .64, .22), .08); else m = plaster(p, lin(0xF29C62), .5);
    """, lamp=[((-1.3, 1.7, 1.9), .14, (1.0, .66, .40))])
dress("papaya-wave", "Papaya Wave", "Even the wall is on holiday.", "A wall that rolls like warm water, and three round things before it.", ["papaya", "orange", "wave", "teal", "summer", "plaster"], "Soft", "Nunito", 34,
      ("#4C210C", "#FFF0E1", "#0F6660", "#46200C", [pla("F8B484"), pla("FAD0A8"), lac("F6A66E")], None, None),
      ("#FFEEDC", "#40210F", "#6FD2C6", "#FFF0E0", [pla("87401A"), lac("0E4C48"), pla("6A3214")], None, None))
icons("papaya-wave", "toy-shelf")

# ---- 6 Bubblegum Organ
room("bubblegum-organ", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.62, .58, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    ADD(box(p - float3(0, .25, .9), float3(1.02, .25, .30), .06), 20)
    { float k = clamp(round(p.x / .262), -3.0, 3.0); float t = 1.90 - .115 * abs(k) - .05 * sin(k * 2.3 + 1.0); float3 q = p - float3(k * .262, 0, .9); ADD(rod(q, float3(0, .4, 0), float3(0, t, 0), .118), 10 + fmod(k + 4.0, 2.0)) ADD(push(length(q.xy - float2(0, .86)) - .046, q.z - .118, .03, .01), 13) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xE79AB4)); else if (id < 2.5) m = lacquer(lin(0xD98AA6), .16); else if (id < 10.5) m = lacquer(lin(0xF58FB4), .02); else if (id < 11.5) m = lacquer(lin(0xFBE3E6), .03); else if (id < 13.5) m = lacquer(lin(0x8E1F48), .1); else m = lacquer(lin(0xC43C6C), .05);
    """, lamp=[((-1.2, 2.0, 2.6), .18, (1.0, .68, .62))])
dress("bubblegum-organ", "Bubblegum Organ", "Seven pipes. It only knows happy songs.", "Seven round pipes in pink and cream, like an organ made of sweets.", ["pink", "pipes", "music", "sweet", "gloss", "fun"], "Smooth", "Nunito", 36,
      ("#5A1230", "#FDEBF0", "#B01C54", "#54102C", [lac("F8A6C2"), lac("FBD0DA"), lac("F6B8CE")], None, None),
      ("#FFE8F0", "#48152A", "#FF9CC0", "#FFEBF2", [lac("8E2450"), lac("701A3E"), lac("A03060")], None, None))
icons("bubblegum-organ", "pastel-shelf")

# ---- 7 Teal Tunnel
room("teal-tunnel", hero=(0, 2.10, 1.0), tall=4.5, wide=2.8, sun=(-.58, .60, .55), shape="""
    { float hole = length(p.xy - float2(0, 1.18)) - .40; ADD(max(p.z + .6, -max(hole, -p.z - 1.6)), 1) } ADD(p.z + 1.6, 3) ADD(p.y, 2)
    for (int i = 0; i < 4; i++) { float r = length(p.xy - float2(0, 1.18 - .0 * i)); ADD(max(push(abs(r - .86 + .135 * i) - .072, p.z - 1.0 + .42 * i, .20, .02), .40 - p.y), 10 + i) }
    ADD(box(p - float3(0, .21, .45), float3(1.02, .21, .85), .03), 20)
    ADD(ball(p - float3(0, .66, 1.0), .24), 15)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x1A6E70)); else if (id < 2.5) m = lacquer(lin(0x12585C), .14); else if (id < 3.5) { float s[4] = {.6, .5, .9, .55}; m.col = 0; m.glow = float3(1.0, .52, .28) * s[L]; } else if (id < 14.5) { float k = (id - 10) / 3.0; m = lacquer(mix(lin(0x0E5C62), lin(0x7ED0C0), k), .08); } else if (id < 15.5) m = lacquer(lin(0xF7944E), .02); else m = paint(p, lin(0x1C7476));
    """, lamp=[((0, 1.2, -1.0), .10, (1.0, .56, .30)), ((-1.2, 2.0, 2.8), .15, (.75, .80, .72))])
dress("teal-tunnel", "Teal Tunnel", "There is an apricot at the end of it.", "Four round gates in teal, and a warm light behind the last.", ["teal", "green", "apricot", "circle", "tunnel", "glow"], "Circle", "Space Grotesk", 32,
      ("#083C40", "#E9F6F3", "#A8440F", "#FFFFFF", [lac("127074"), lac("0E5E64"), lac("A8480F", .03)], None, None),
      ("#E6F8F4", "#0A3034", "#FFA468", "#E9FFFA", [lac("0E4C50"), lac("0A3C42"), lac("7E380E", .03)], None, None))
icons("teal-tunnel", "drawn-color")

# ---- 8 Copper Moon
room("copper-moon", hero=(0, 2.10, .25), tall=4.5, wide=2.8, sun=(-.66, .54, .50), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    { float2 q = p.xy - float2(0, 1.24); float r = length(q); ADD((push(r - .88, p.z - .16 - .05 * smoothstep(.9, .0, r), .045, .02) - .0025 * noise(p * 16)) * .9, 10) }
    ADD(box(p - float3(0, .23, .75), float3(1.10, .23, .30), .02), 20) ADD(egg(p - float3(-.60, .62, .75), float3(.19, .17, .19)), 11) ADD(ball(p - float3(.62, .56, .78), .10), 12)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x1D4238), .9); else if (id < 2.5) m = lacquer(lin(0x17342C), .16);
    else if (id < 10.5) { float g = smoothstep(-.05, .32, fbm(p * 1.9 + 2) + .34 * smoothstep(1.3, .5, p.y)); if (g > .5) { m = plaster(p * 2, mix(lin(0x2F7A68), lin(0x7CC0A8), .5 + fbm(p * 5)), .5); } else { m = steel(float3(.95, .47, .27) * (1 + .15 * fbm(p * 6)), .20); } } else if (id < 11.5) m = steel(float3(.95, .47, .27), .10); else if (id < 12.5) m = lacquer(lin(0xEFE6D2), .06); else m = lacquer(lin(0x12241F), .06);
    """, lamp=[((-1.0, 1.9, 1.7), .13, (1.0, .66, .40))])
dress("copper-moon", "Copper Moon", "Left out in the rain on purpose.", "A disc of copper that has begun to turn green.", ["copper", "green", "patina", "moon", "metal", "dark"], "Circle", "Lora", 26,
      ("#143A2E", "#EDF3EC", "#97420F", "#FFF4E8", [pla("2C6A5A"), lac("9A4A22", .06), pla("23584A")], None, ("#C0703E", 1.4)),
      ("#EAF5EE", "#112A23", "#F2A070", "#FFE9DA", [pla("1E4A3E"), lac("6E3214", .06), pla("183A30")], None, ("#B4683A", 1.3)))
icons("copper-moon", "enamel")

# ---- 9 Green Onyx
room("green-onyx", hero=(0, 2.06, .9), tall=4.5, wide=2.8, sun=(-.62, .56, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    """ + BASE + """
    ADD(cyl(p - float3(-.30, 1.10, .80), .235, .68, .015), 10) ADD(cyl(p - float3(.24, .90, .95), .205, .48, .015), 11) ADD(cyl(p - float3(.02, .69, 1.30), .17, .27, .015), 12)
    ADD(cyl(p - float3(-.30, 1.80, .80), .245, .022, .008), 13) ADD(cyl(p - float3(.24, 1.40, .95), .215, .022, .008), 13) ADD(cyl(p - float3(.02, .98, 1.30), .18, .022, .008), 13) ADD(ball(p - float3(-.30, 1.955, .80), .135), 13)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xBDB59C), .8); else if (id < 2.5) m = lacquer(lin(0x9A957C), .15);
    else if (id < 12.5) { float3 q = p + id * 2.3; float w = fbm(q * 1.4), b = fbm(float3(q.x * .9 + w, q.y * 3.6 + w * 2.2, q.z * .9)); float3 c = mix(lin(0xC6E8A0), lin(0x2E8A58), smoothstep(-.3, .3, b)); c = mix(c, lin(0xF6F3CF), vein(q, 1.8, .05) * .7); c = mix(c, lin(0x6A4A1A), vein(q + 4, 1.3, .022) * .5); m.col = c * .6; m.coat = 1; m.coatrough = .03; float s[4] = {.32, .10, .62, .62}; m.glow = c * s[L]; }
    else if (id < 13.5) m = steel(float3(1.0, .64, .22), .10); else m = travertine(p, lin(0xD6CDB4));
    """, lamp=[((-1.2, 2.0, 2.7), .16, (1.0, .78, .52)), ((0, 1.1, 1.75), .14, (.10, .16, .07))])
dress("green-onyx", "Green Onyx", "Stone that kept some of the forest.", "Three columns of green onyx with light inside.", ["green", "onyx", "stone", "brass", "glow", "column"], "Soft", "Lora", 26,
      ("#1E3A20", "#F1F4E4", "#7A4E0C", "#173A22", [mar("CFE6B4", "5A9A6A", .7), mar("E4EFCB", "78AE80", .6), tra("DCD3BA")], None, ("#C8923E", 1.2)),
      ("#EEF6DE", "#17301F", "#E6C062", "#F2FBE2", [mar("1E5A38", "7AB07A", .5), lac("143E28", .04), mar("174A30", "6AA070", .5)], None, ("#C8923E", 1.2)))
icons("green-onyx", "drawn-gold")

# ---- 10 Gold Leaf
room("gold-leaf", hero=(0, 2.06, .7), tall=4.5, wide=2.8, sun=(-.70, .54, .46), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    ADD(box(p - float3(0, .22, .9), float3(1.12, .22, .52), .02), 20)
    { float s = .46, x = p.x + .23, t = abs(x / s - 2 * round(x / s / 2)) ; float z = .62 + .20 * t; float d = max(abs(p.z - z) * .90 - .016, box2(p.xy - float2(0, 1.24), float2(.92, .80), .01)); ADD(d * .95, 10) }
    { float3 q = p - float3(.42, .44, 1.18); ADD(smin(egg(q - float3(0, .21, 0), float3(.21, .21, .21)), cyl(q - float3(0, .46, 0), .06, .10, .02), .10), 11) } ADD(ball(p - float3(-.34, .54, 1.22), .10), 12)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x4A2130)); else if (id < 2.5) m = lacquer(lin(0x351722), .14);
    else if (id < 10.5) { float2 g = float2(p.x / .153, p.y / .16), c = floor(g), f = abs(fract(g) - .5); float v = h1(float3(c, 3)); m = steel(float3(1.0, .66, .24) * (.80 + .22 * v), .24 + .10 * v); m.col *= 1 - .22 * smoothstep(.470, .495, max(f.x, f.y)); if (fbm(p * 7 + 3) > .44) m = lacquer(lin(0x8A2A20), .3); }
    else if (id < 11.5) m = lacquer(lin(0x15100F), .02); else if (id < 12.5) m = lacquer(lin(0xC23A24), .04); else m = lacquer(lin(0x2A1119), .06);
    """, lamp=[((-1.1, 1.9, 2.5), .16, (1.0, .72, .42))])
dress("gold-leaf", "Gold Leaf", "Four panels, laid by a steady hand.", "A folding screen in squares of gold leaf, in a room the color of wine.", ["gold", "burgundy", "screen", "metal", "dark", "rich"], "Square", "Lora", 20,
      ("#43131F", "#FAF0E0", "#8E4A08", "#3A1210", [pla("E6B95A"), pla("F0CC7C"), pla("DCA846")], None, ("#C8923E", 1.6)),
      ("#FCEBCB", "#2E1019", "#F2BE5C", "#FFE3A2", [lac("3E1622", .04), lac("16100F", .02), lac("541A28", .04)], BRASS, ("#C8923E", 1.6)))
icons("gold-leaf", "drawn-gold")

# ---- 11 Salt Rock
room("salt-rock", hero=(0, 2.04, .9), tall=4.5, wide=2.8, sun=(-.62, .56, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    """ + BASE + """
    { float3 q = p - float3(0, .80, .9); float2 r = rot(q.xz, .35); ADD((box(float3(r.x, q.y, r.y), float3(.52, .36, .36), .09) - .035 * noise(p * 4.5) - .012 * noise(p * 15)) * .72, 10) }
    { float3 q = p - float3(.06, 1.42, .9); float2 r = rot(q.xz, -.30); ADD((box(float3(r.x, q.y, r.y), float3(.37, .27, .30), .08) - .032 * noise(p * 5 + 3) - .012 * noise(p * 16)) * .72, 11) }
    { float3 q = p - float3(-.03, 1.87, .9); float2 r = rot(q.xz, .7); ADD((box(float3(r.x, q.y, r.y), float3(.22, .18, .20), .06) - .028 * noise(p * 6 + 7) - .010 * noise(p * 17)) * .72, 12) }
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xB4857A), .8); else if (id < 2.5) m = lacquer(lin(0x93675C), .20); else if (id < 12.5) { float k = .5 + .5 * fbm(p * 2.6 + id * 3); float3 c = mix(lin(0xF7B59A), lin(0xE8704E), clamp(k * 1.3 - .1, 0.0, 1.0)); c = mix(c, lin(0xFCE3D6), smoothstep(.15, .5, fbm(p * 4 + 9))); m.col = c * .75; m.rough = .7; m.coat = .5; m.coatrough = .28; float s[4] = {.20, .05, .48, .50}; m.glow = c * s[L] * (.55 + .7 * k); } else m = wood(p, lin(0x3E2218), lin(0x6A402C));
    """, lamp=[((-1.2, 2.0, 2.7), .15, (1.0, .72, .52)), ((0, 1.1, 1.75), .16, (.20, .09, .05))])
dress("salt-rock", "Salt Rock", "Old sea, warm light.", "Three blocks of pink salt, one on the other, with a glow inside.", ["salt", "pink", "rock", "glow", "warm", "calm"], "Soft", "Lora", 30,
      ("#54241A", "#FCEDE6", "#A83E1E", "#4E1E14", [mar("F6BFA8", "D9775A", .5), mar("FAD6C8", "E39A80", .5), pla("F3B29A")], None, None),
      ("#FFEAE0", "#42211A", "#FFA885", "#FFEDE4", [mar("8A3A26", "E08A68", .35), pla("6A3024"), mar("74301F", "D07A5A", .35)], None, None))
icons("salt-rock", "drawn")

# ---- 12 Pewter Pears
room("pewter-pears", hero=(0, 2.0, .9), tall=4.4, wide=2.75, sun=(-.62, .58, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .24, .9), float3(1.12, .24, .46), .02), 20)
    { float3 q = p - float3(-.36, .48, .78); ADD(smin(egg(q - float3(0, .42, 0), float3(.41, .42, .41)), ball(q - float3(.02, .98, 0), .21), .40), 10) ADD(rod(q, float3(.02, 1.16, 0), float3(-.06, 1.40, 0), .020), 11) }
    { float3 q = p - float3(.40, .48, .92); ADD(smin(egg(q - float3(0, .30, 0), float3(.31, .30, .31)), ball(q - float3(-.02, .70, 0), .155), .30), 12) ADD(rod(q, float3(-.02, .84, 0), float3(.06, 1.02, 0), .017), 11) }
    ADD(egg(p - float3(.02, .60, 1.22), float3(.13, .12, .13)), 13)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x7E93A0), .7); else if (id < 2.5) m = lacquer(lin(0x687C88), .18); else if (id < 10.5) m = steel(float3(.80, .80, .80), .16); else if (id < 11.5) m = wood(p.yxz, lin(0x2A1A12), lin(0x4A3020)); else if (id < 12.5) m = steel(float3(1.0, .70, .34), .14); else if (id < 13.5) m = lacquer(lin(0xB4231E), .03); else m = travertine(p, lin(0xC9CDCB));
    """, lamp=[((-1.2, 2.0, 2.6), .18, (1.0, .78, .56))])
dress("pewter-pears", "Pewter Pears", "A still life that will never go brown.", "Two metal pears and one red cherry on pale stone.", ["pewter", "metal", "pear", "blue", "gray", "still life"], "Circle", "Lora", 28,
      ("#1F3440", "#EFF3F5", "#A3201A", "#1C303C", [lac("C2CED4", .06), lac("D6DDE0", .06), tra("D0D2CC")], None, ("#A9B4BA", 1.4)),
      ("#EDF4F7", "#1E2E38", "#F0B870", "#F1F7FA", [lac("36505E", .06), lac("2A3E4A", .06), lac("701A16", .04)], None, ("#8E9AA2", 1.3)))
icons("pewter-pears", "enamel")

# ---- 13 Saffron Tent
room("saffron-tent", hero=(0, 2.06, 1.1), tall=4.5, wide=2.8, sun=(-.52, .56, .62), shape="""
    ADD(p.z + .5, 1) ADD(p.y, 2)
    { float o = arch2(p.xy * float2(1, 1) - float2(0, .1), .40 + .34 * smoothstep(1.35, .1, p.y), .95); float c = curtain(p, .95, .075, .21, 3); c -= .005 * noise(float3(p.x * 20, p.y * 1.1, 2)); ADD(max(c, -o * .6), 3) }
    ADD(cyl(p - float3(0, .20, .35), .84, .20, .05), 20) ADD(ball(p - float3(0, .92, .30), .30), 50) ADD(cyl(p - float3(0, .52, .30), .13, .12, .02), 10)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xC98A54), .8); else if (id < 2.5) { m = cloth(p, lin(0xB4683A)); m.bh = .003; } else if (id < 3.5) { m = weave(p, mix(lin(0xE8901E), lin(0xF2AE3A), smoothstep(.2, 2.4, p.y))); m.thin = .35; } else if (id < 10.5) m = steel(float3(1.0, .64, .22), .10); else if (id < 21) m = velvet(p, lin(0x9A2E1E)); else m = shine(U3(44));
    """, lamp=[((0, .92, .30), .30, (.26, .16, .085)), ((-1.2, 2.0, 2.9), .16, (1.0, .70, .42))])
dress("saffron-tent", "Saffron Tent", "Somebody left the light on for you.", "Long saffron cloth, opened in the middle, with a lamp inside.", ["saffron", "orange", "tent", "cloth", "lamp", "warm"], "Arch", "Lora", 32,
      ("#4C220A", "#FFF1DC", "#A03812", "#46200A", [wea("F2B14A"), wea("F6C878"), wea("EFA040")], None, None),
      ("#FFEDD2", "#40200E", "#FFB84C", "#FFEFD4", [wea("85480C"), vel("7A2416"), wea("6C380A")], None, None))
icons("saffron-tent", "drawn-gold")

# ---- 14 Oak Wave
room("oak-wave", hero=(0, 2.04, .9), tall=4.5, wide=2.8, sun=(-.72, .54, .44), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .23, .85), float3(1.12, .23, .42), .03), 20)
    { float s = .098, k = clamp(round(p.x / s), -9.0, 9.0), x = p.x - k * s; float top = 1.62 + .36 * sin(k * .42 + .9); float z = .85 + .13 * sin(p.y * 3.0 + k * .36); ADD(box(float3(x, p.y - (.40 + top) * .5, p.z - z), float3(.026, (top - .40) * .5, .11), .022) * .85, 10) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xA9B39A)); else if (id < 2.5) m = lacquer(lin(0x8E987E), .20); else if (id < 10.5) m = wood(p.yxz, lin(0xA8713E), lin(0xE0B27A)); else m = plaster(p, lin(0xB4BEA6), .5);
    """, lamp=[((-1.1, 1.6, 2.2), .14, (1.0, .74, .46))])
dress("oak-wave", "Oak Wave", "Nineteen boards that learned to swim.", "Slats of oak that move like one slow wave.", ["oak", "wood", "wave", "sage", "green", "calm"], "Soft", "Inter", 26,
      ("#2E3420", "#F3F3E6", "#8A4A12", "#33260F", [woo("D2A468", "E8C594"), pla("C2CBB2"), woo("DDB47C", "F0D2A6")], None, None),
      ("#F3F2E2", "#272D1D", "#EDB56E", "#FBF0DA", [woo("4E3016", "74491F"), pla("3C4730"), woo("42280F", "644018")], None, None))
icons("oak-wave", "watercolor")

# ---- 15 Walnut Discs
room("walnut-discs", hero=(0, 2.06, .8), tall=4.5, wide=2.8, sun=(-.64, .58, .50), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .22, .9), float3(1.02, .22, .40), .02), 20)
    ADD(push(length(p.xy - float2(-.22, 1.20)) - .76, p.z - .60, .05, .02), 10) ADD(push(length(p.xy - float2(.40, .98)) - .54, p.z - .82, .05, .02), 11) ADD(push(length(p.xy - float2(-.38, .75)) - .31, p.z - 1.04, .05, .02), 12) ADD(ball(p - float3(.34, .57, 1.12), .13), 13)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xC4B6D0)); else if (id < 2.5) m = lacquer(lin(0xA899B6), .18); else if (id < 10.5) m = wood(p, lin(0x3E2014), lin(0x7E4A2A)); else if (id < 11.5) m = lacquer(lin(0xECD9EE), .05); else if (id < 12.5) m = wood(p.yxz, lin(0x4A2818), lin(0x8E5832)); else if (id < 13.5) m = lacquer(lin(0xE2602E), .02); else m = plaster(p, lin(0xCDC0D8), .5);
    """, lamp=[((-1.1, 1.9, 2.5), .16, (1.0, .72, .50))])
dress("walnut-discs", "Walnut and Lilac", "Three moons, cut from one tree and one mood.", "Round boards of walnut and lilac, one before the other.", ["walnut", "lilac", "wood", "circle", "purple", "modern"], "Circle", "Inter", 26,
      ("#33203F", "#F5F0F8", "#A83E14", "#FFF4EA", [woo("54301C", "7A4828"), lac("6E4C86", .06), woo("48281A", "6C3E24")], None, None),
      ("#F6EFFA", "#2A1E33", "#FFA070", "#FFF0E2", [woo("341C10", "5C3420"), lac("4A345C", .06), woo("2A160C", "4E2C1A")], None, None))
icons("walnut-discs", "drawn-color")

# ---- 16 Ink Pool
room("ink-pool", hero=(0, 2.02, .6), tall=4.5, wide=2.8, sun=(-.60, .56, .56), shape="""
    ADD(p.z, 1) ADD(max(p.y, -cyl(p - float3(0, 0, 2.3), 1.75, .06, .01)), 2) ADD(p.y + .035, 10)
    { float r = length(p.xy - float2(0, .96)); ADD(push(r - .98, p.z - .03, .05, .01), 11) }
    ADD(ball(p - float3(.26, .16, 1.75), .25), 12) ADD(ball(p - float3(-.52, .07, 2.05), .12), 13)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x9A4C5C), .7); else if (id < 2.5) m = plaster(p, lin(0x7C3A4A), .6); else if (id < 10.5) { m = lacquer(lin(0x0A0C16), .01); } else if (id < 11.5) { float k = smoothstep(.0, 1.9, p.y); m = plaster(p, mix(lin(0xF6B49A), lin(0xE87A78), k), .5); float s[4] = {.12, .0, .30, .26}; m.glow = mix(lin(0xF9B88A), lin(0xE4607A), k) * s[L]; } else if (id < 12.5) m = lacquer(lin(0xF7DCD2), .02); else m = lacquer(lin(0xE0402E), .02);
    """, lamp=[((-1.2, 1.9, 2.5), .16, (1.0, .66, .52))])
dress("ink-pool", "Ink Pool", "So still that the moon came down to look.", "A pink moon above a round pool as black as ink.", ["pink", "black", "water", "moon", "mirror", "calm"], "Circle", "Lora", 32,
      ("#4A1826", "#FCECEA", "#A82A34", "#FFF2EE", [lac("14121E", .01), pla("9A4456"), lac("2A1A2A", .01)], None, None),
      ("#FFE9E6", "#25121C", "#FF9E94", "#FFE6DE", [lac("0E0D17", .01), pla("5C2634"), lac("1E121E", .01)], None, None))
icons("ink-pool", "drawn-night")

# ---- 17 Smoke Pipes
room("smoke-pipes", hero=(0, 2.06, .9), tall=4.5, wide=2.8, sun=(-.62, .56, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .22, .9), float3(1.02, .22, .40), .02), 20)
    ADD(rod(p, float3(-.46, .56, .9), float3(-.46, 1.62, .9), .050), 50) ADD(rod(p, float3(0, .56, .9), float3(0, 1.90, .9), .050), 51) ADD(rod(p, float3(.46, .56, .9), float3(.46, 1.32, .9), .050), 52)
    if (clear) { ADD(cyl(p - float3(-.46, 1.10, .9), .175, .65, .05), 10) ADD(cyl(p - float3(0, 1.24, .9), .175, .79, .05), 11) ADD(cyl(p - float3(.46, .95, .9), .175, .50, .05), 12) }
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x5E6468), .9); else if (id < 2.5) m = lacquer(lin(0x3E4448), .14); else if (id < 10.5) m = glassy(float3(.42, .40, .44)); else if (id < 11.5) m = glassy(float3(.62, .46, .30)); else if (id < 12.5) m = glassy(float3(.34, .46, .50)); else if (id < 21) m = lacquer(lin(0x1A1C1E), .05); else m = shine(id < 50.5 ? U3(44) : id < 51.5 ? U3(51) : U3(58));
    """, lamp=[((-.46, 1.1, .9), .05, (1.3, .92, .60)), ((0, 1.25, .9), .05, (1.3, .92, .60)), ((.46, .95, .9), .05, (1.3, .92, .60))])
dress("smoke-pipes", "Smoke and Light", "Turn the big light off. This is better.", "Three tall pipes of smoked glass, each with a thin line of light.", ["smoke", "glass", "gray", "lamp", "dark", "glow"], "Smooth", "Inter", 24,
      ("#20272B", "#EFF1F2", "#944A0C", "#FFF6EC", [lac("4A5258", .02), lac("5E4A38", .02), lac("3C5056", .02)], None, ("#8E979C", 1.0)),
      ("#EEF2F4", "#191D20", "#FFBE78", "#FFEBD2", [lac("23282C", .02), lac("38291C", .02), lac("1C2A2E", .02)], None, ("#6C757A", 1.0)))
icons("smoke-pipes", "drawn-night")

# ---- 18 Low Sun
room("low-sun", hero=(0, 2.10, .2), tall=4.5, wide=2.8, sun=(-.60, .56, .56), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(push(length(p.xy - float2(0, 1.22)) - .90, p.z - .10, .05, .015), 10)
    ADD(box(p - float3(0, .24, 1.0), float3(1.5, .24, .36), .20), 20) ADD(egg(p - float3(-.52, .62, 1.0), float3(.20, .15, .18)), 11) ADD(ball(p - float3(.56, .58, 1.0), .11), 12)
    """, look="""
    if (id < 1.5) m = plaster(p, L == 3 ? lin(0x3A2438) : lin(0x8A5670), .6); else if (id < 2.5) m = lacquer(lin(0x5C3850), .16); else if (id < 10.5) { float k = smoothstep(.32, 2.12, p.y); float3 c = mix(lin(0xE8305A), lin(0xFFB23A), k); m.col = c * .6; m.rough = .9; float s[4] = {.42, .24, .90, .70}; m.glow = c * s[L]; } else if (id < 11.5) m = lacquer(lin(0x2A1426), .03); else if (id < 12.5) m = lacquer(lin(0xF6D7B0), .04); else { m = velvet(p, lin(0x5A2448)); m.bh = .003; }
    """, lamp=[((0, 1.2, .9), .20, (.34, .15, .09)), ((-1.2, 2.0, 2.8), .14, (.80, .56, .56))])
dress("low-sun", "Low Sun", "Ten past golden hour, for as long as you like.", "A round light from raspberry to gold, low over a velvet bench.", ["sunset", "pink", "gold", "gradient", "light", "plum"], "Circle", "Nunito", 34,
      ("#4A1636", "#FCEDEB", "#B0223E", "#FFFFFF", [lac("B8304E", .05), lac("B04A1A", .05), vel("7A2A5A")], None, None),
      ("#FFEBE4", "#321628", "#FFB25A", "#FFEEDC", [lac("86203A", .05), lac("7E3610", .05), vel("4E1C3C")], None, None))
icons("low-sun", "cut-paper")

# ---- 19 White Courtyard
room("white-courtyard", hero=(0, 2.05, .6), tall=4.6, wide=2.9, sun=(-.80, .56, .42), **OUT, shape="""
    ADD(p.z + 7, 9) ADD(p.y, 2)
    { float w = box(p - float3(0, .82, -.1), float3(9, 1.02, .18), .05); w = max(w, -arch2(p.xy - float2(-.28, .1), .40, .86)); ADD(w, 1) } ADD(box(p - float3(-.28, .6, -.26), float3(.5, .9, .03), .005), 3)
    for (int i = 0; i < 4; i++) ADD(box(p - float3(1.02, .16 + .16 * i, .92 - .20 * i), float3(.42, .16 + .16 * i, .16), .03), 1)
    { float3 q = p - float3(.24, 0, 1.15); ADD(max((length(q.xz) - .19 - .16 * q.y) * .95, abs(q.y - .24) - .24), 10) ADD(rod(q, float3(0, .4, 0), float3(.02, 1.0, 0), .026), 11) ADD((ball(q - float3(.02, 1.34, 0), .42) - .045 * noise(p * 10) - .022 * noise(p * 26)) * .62, 12) }
    """, look=SKY + """
    if (id < 1.5) m = plaster(p, lin(0xF1EBE0), 1.1); else if (id < 2.5) m = plaster(p, lin(0xD9CBB6), .7); else if (id < 3.5) m = wood(p.yxz, lin(0x1C4E9A), lin(0x2A6CC0)); else if (id < 10.5) m = plaster(p, lin(0xC8623A), .7); else if (id < 11.5) m = wood(p.yxz, lin(0x4A3422), lin(0x7A5A3C)); else { m.col = mix(lin(0x2C5524), lin(0x86A848), clamp(.5 + .7 * noise(p * 13) + .4 * noise(p * 40), 0.0, 1.0)); m.rough = .9; }
    """, lamp=[((-.95, 1.9, 1.4), .12, (1.0, .66, .38)), ((-.2, 2.0, 3.2), .16, (.8, .62, .48))])
dress("white-courtyard", "White Courtyard", "Shade until four. Then lemonade.", "White walls, a blue door and one round tree in a clay pot.", ["white", "blue", "courtyard", "tree", "sky", "summer"], "Arch", "Nunito", 26,
      ("#12305E", "#F8F4EB", "#A8421A", "#FFFFFF", [woo("1C4E9A", "2A62B0"), pla("A84E2A"), woo("23589E", "2F68B2")], None, None),
      ("#EFF4FF", "#14264A", "#FFA878", "#F3F7FF", [woo("143868", "1E4A84"), pla("74341A"), woo("10305C", "1A4278")], None, None))
icons("white-courtyard", "little-town")

# ---- 20 Cactus Court
room("cactus-court", hero=(0, 2.04, .8), tall=4.6, wide=2.9, sun=(-.78, .58, .42), **OUT, shape="""
    ADD(p.z + 7, 9) ADD(p.y, 2) ADD(box(p - float3(0, .80, -.1), float3(9, .92, .16), .03), 1)
    ADD(box(p - float3(0, .21, .85), float3(1.06, .21, .36), .03), 20)
    { float3 q = p - float3(-.16, .40, .85); float a = atan2(q.x, q.z); ADD((rod(q, float3(0, 0, 0), float3(0, 1.46, 0), .20) - .016 * cos(a * 14)) * .85, 10) }
    { float3 q = p - float3(-.60, .40, .92); float a = atan2(q.x, q.z); ADD((rod(q, float3(0, 0, 0), float3(0, .72, 0), .14) - .012 * cos(a * 12)) * .85, 10) }
    { float3 q = p - float3(.48, .62, .98); float a = atan2(q.x, q.z); ADD((egg(q, float3(.29, .25, .29)) - .016 * cos(a * 16)) * .75, 11) ADD(ball(q - float3(0, .27, 0), .055), 12) } ADD(ball(p - float3(-.16, 2.07, .85), .055), 12)
    """, look=SKY + """
    if (id < 1.5) m = plaster(p, lin(0xE2617E), 1.3); else if (id < 2.5) m = plaster(p, lin(0xD08A66), 1.2); else if (id < 10.5) m = plaster(p * 2, lin(0x3E8A62), .4); else if (id < 11.5) m = plaster(p * 2, lin(0x6AA868), .4); else if (id < 12.5) m = lacquer(lin(0xFFD23A), .2); else m = plaster(p, lin(0xD85272), 1.0);
    """, lamp=[((-1.0, 1.5, 1.9), .13, (1.0, .64, .42)), ((1.1, .5, 1.9), .10, (1.0, .56, .36))])
dress("cactus-court", "Cactus Court", "Do not hug. Do admire.", "Round and tall cacti before a pink wall, under an open sky.", ["cactus", "pink", "green", "sky", "sunny", "plants"], "Flower", "Nunito", 30,
      ("#4E1428", "#FEEFEA", "#1F6A44", "#FFFFFF", [pla("B83A58"), pla("2C704C"), pla("B4502A")], None, None),
      ("#FFEAE8", "#40162A", "#8FD8A4", "#FFF0EE", [pla("80243E"), pla("1E5236"), pla("7A341A")], None, None))
icons("cactus-court", "drawn")

# ---- Six rooms that are there already and had no icons of their own
for ident, which in {"oxblood": "enamel", "ombre-drape": "glass-shelf", "sunset-steps": "cut-paper", "amber-glass": "drawn-gold", "burl-and-black": "drawn-night", "paper-moon": "watercolor"}.items():
    icons(ident, which)
