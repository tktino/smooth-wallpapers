"""Fruit Stand: everything is something one can eat. True fruit, bread, cheese, chocolate; matte skin, wet flesh, soft light, a fine grain.
A thing: (shape, look of its own ids from 40 on). Ids 10 to 22 are the same stuff in every thing."""

STUFF = """
static Look skin(float3 c, float shine, float own) { Look m; m.col = c; m.coat = shine; m.coatrough = .30; m.rough = .8; m.glow = c * own; return m; }
static Look wet(float3 c, float own) { Look m; m.col = c; m.coat = 1; m.coatrough = .12; m.glow = c * own; return m; }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5); float g = fbm(p * 5), f = noise(p * 38);
    if (k == 10) m = skin(mix(lin(0xE3A052), lin(0xC27A32), smoothstep(-.45, .55, g)) * (1 + .10 * f), .25, .05);       // baked crust
    else if (k == 11) m = skin(lin(0xF7DFAE) * (1 + .10 * g + .07 * f), .0, .06);                                        // crumb of bread
    else if (k == 12) { m = wet(lin(0x4A2413) * (1 + .12 * g), .02); m.coatrough = .22; m.coat = .7; }                   // chocolate
    else if (k == 13) m = wet(lin(0xE3202A) * (1 + .20 * g), .08);                                                       // red fruit
    else if (k == 14) m = skin(lin(0x4F9A2E) * (1 + .22 * g + .06 * f), .35, .06);                                       // leaf and stalk
    else if (k == 15) { m = skin(lin(0xFFFBF2), .30, .0); m.glow = float3(.085, .080, .085); }                           // cream, icing
    else if (k == 16) m = wet(lin(0xFFB012) * (1 + .06 * g), .12);                                                       // yolk, honey
    else if (k == 17) m = skin(lin(0xFFC93A) * (1 + .05 * g), .40, .08);                                                 // cheese
    else if (k == 18) m = skin(lin(0x7A4420) * (1 + .22 * noise(float3(p.x * 30, p.y * 4, p.z * 30))), .15, .03);        // cinnamon, wood of a stalk
    else if (k == 19) m = skin(mix(lin(0xCB8244), lin(0xB56C33), smoothstep(-.5, .5, g)) * (1 + .12 * f), .12, .04);     // biscuit, gingerbread
    else if (k == 20) m = wet(lin(0xFF7A1C) * (1 + .10 * g), .12);                                                       // orange flesh
    else if (k == 21) m = skin(lin(0x6B3216) * (1 + .20 * g + .10 * f), .30, .02);                                       // roasted
    else if (k == 22) m = skin(lin(0xF58FAE), .45, .08);                                                                 // pink icing
    return m; }
"""

THINGS = {
    # A banana: it has always been a telephone
    "phone": ("""
    float3 q = float3(rot(p.xy - float2(.10, .08), -.78), p.z); float2 c = q.xy - float2(0, .62); float t = clamp(atan2(c.x, -c.y), -1.02, 1.02); float2 o = float2(sin(t), -cos(t)) * 1.02; float a = atan2(length(c) - 1.02, q.z); float fat = .27 * sqrt(clamp(1 - pow(abs(t) / 1.22, 3.0), 0.0, 1.0)); ADD((length(float3(c - o, q.z)) - fat - .012 * cos(a * 5)) * .80, 40)
    { float2 e = float2(sin(1.05), -cos(1.05)); ADD(rod(float3(c, q.z), float3(e * 1.02, 0), float3(e * 1.02 + float2(cos(1.05), sin(1.05)) * .26, 0), .072), 41) } { float2 e = float2(-sin(1.05), -cos(1.05)); ADD(egg(float3(c - e * 1.02, q.z), float3(.095, .095, .095)), 42) }
""", """
    if (id > 39) { float3 q = float3(rot(p.xy - float2(.10, .08), -.78), p.z); float t = atan2(q.x, .62 - q.y); float e = smoothstep(.62, 1.05, abs(t)); float s = smoothstep(.34, .42, noise(p * 7 + 3)) * .55; m = skin(mix(mix(lin(0xFFD02A), lin(0xB9C23A), e * .75), lin(0x7A4A1C), s) * (1 + .04 * noise(p * 30)), .35, .08); if (id > 40.5) m.col = id > 41.5 ? lin(0x4A3218) : lin(0xA9A93C); }
"""),
    # A biscuit cut as a speech bubble, dipped in icing, with three chocolate drops
    "messages": ("""
    float2 a = p.xy - float2(0, .12); float d = box2(a, float2(.98, .72), .44); d = smin(d, tri2(p.xy, float2(-.62, -.36), float2(-.08, -.46), float2(-.70, -.94)) - .05, .08); d += .012 * noise(float3(p.xy * 9, 1)); ADD(push(d, p.z, .15, .09) * .9, 19) ADD(push(d + .10 + .025 * noise(float3(p.xy * 3.4, 4)), p.z - .14, .055, .05) * .9, 15)
    for (int i = -1; i < 2; i++) { float3 s = p - float3(.42 * i, .13, .19); float up = clamp(s.z / .20, 0.0, 1.0); ADD((length(float3(s.xy, max(s.z - .16, min(s.z, 0.0)))) - .155 * (1 - .62 * up)) * .75, 12) }
""", ""),
    # A pocket of puff pastry folded like a letter, sealed with a raspberry
    "mail": ("""
    float d = box2(p.xy, float2(1.0, .70), .14) + .014 * noise(float3(p.xy * 6, 2)); ADD(push(d, p.z, .20, .15) * .9, 10) { float f = tri2(p.xy, float2(-.80, .56), float2(.80, .56), float2(0, -.10)) - .11; float w2 = .010 * sin(f * 60); ADD((push(f, p.z - .20, .085, .070) + w2 * .5) * .75, 10) }
    { float3 s = p - float3(0, -.08, .36); float3 k = cells(s * 9.5); ADD((egg(s, float3(.215, .215, .17)) - .030 * (1 - smoothstep(.0, .55, k.x))) * .60, 40) }
""", "if (id > 39) m = wet(lin(0xD81E4A) * (1 + .20 * fbm(p * 9)), .10);\n"),
    # A camera of chocolate wafer: a slice of kiwi in a ring of cream is the lens, a red berry the shutter
    "camera": ("""
    float3 q = p + float3(0, .10, 0); float d = box2(q.xy, float2(1.0, .64), .10); float g = max(smoothstep(.030, .012, abs(q.x - .25 * round(q.x / .25))), smoothstep(.030, .012, abs(q.y - .25 * round(q.y / .25)))); ADD(push(d, q.z - .17, .075, .03) + .022 * g * step(.2, q.z), 19) ADD(push(d + .035, q.z, .10, .02), 15) ADD(push(d, q.z + .17, .075, .03), 19)
    ADD(push(box2(q.xy - float2(.12, .70), float2(.34, .16), .07), q.z, .20, .05), 12) ADD(egg(q - float3(-.62, .76, 0), float3(.165, .150, .165)), 13) ADD(rod(q, float3(-.62, .86, 0), float3(-.58, 1.0, 0), .028), 14) ADD(push(box2(q.xy - float2(.76, .40), float2(.12, .09), .05), q.z - .25, .05, .04), 16)
    { float3 l = q - float3(.12, -.04, .25); float r = length(l.xy), a = atan2(l.y, l.x); ADD((length(float2(r - .47, l.z - .06)) - .105 - .030 * cos(a * 14 + r * 16)) * .7, 15) ADD(disc(l - float3(0, 0, .07), .43, .085, .04), 40) }
""", """
    if (id > 39) { float2 l = p.xy + float2(-.12, .14); float r = length(l), a = atan2(l.y, l.x); float ray = noise(float3(cos(a) * 11, sin(a) * 11, r * 2)); m = wet(mix(lin(0x8CC63A), lin(0x5E9E22), smoothstep(-.2, .35, ray)), .12); m.col = mix(m.col, lin(0xF4F3C8), smoothstep(.135, .095, r)); float k = abs(fract(a / 6.28318 * 20) - .5) * 2; float e = length(float2((r - .20) * 1.0, k * .034)); if (e < .032 && k < .62) m.col = lin(0x14100C); }
"""),
    # A slice of toast is the frame; on it a landscape: a yolk as the sun over two green hills
    "photos": ("""
    float d = smin(box2(p.xy - float2(0, -.12), float2(.88, .74), .16), box2(p.xy - float2(0, .44), float2(1.0, .34), .28), .10); ADD(push(d, p.z, .15, .07), 10) ADD(push(d + .10, p.z - .03, .135, .02), 15) float in_ = d + .115;
    { float h1 = max(length((p.xy - float2(-.42, -1.02)) * float2(.84, 1)) - .92, in_), h2 = max(length((p.xy - float2(.52, -1.16)) * float2(.84, 1)) - .90, in_); ADD(push(h1, p.z - .19, .075, .055) + .010 * noise(p * 8), 40) ADD(push(h2, p.z - .24, .075, .055) + .010 * noise(p * 8 + 3), 41) } ADD(egg(p - float3(.40, .34, .17), float3(.225, .225, .165)), 16)
""", "if (id > 39) { m = wet(id < 40.5 ? lin(0x8FC63C) * (1 + .16 * fbm(p * 7)) : lin(0x4F9A2A) * (1 + .20 * fbm(p * 7)), .10); m.coat = .6; m.coatrough = .25; }\n"),
    # A folded map of waffle with a road of honey; a ripe strawberry is the pin
    "maps": ("""
    { float3 q = p + float3(0, .46, 0); float k = abs(fract((q.x + .99) / .99) - .5) * 2; float s = q.y - .13 * k; float d = box2(float2(q.x, s), float2(.99, .48), .06); float2 c = float2(q.x, s) / .165; float2 e = abs(fract(c) - .5); float pit = smoothstep(.12, .24, .5 - max(e.x, e.y)); ADD((push(d, q.z + .10 * k, .115, .04) + .045 * pit * step(0.0, q.z + .10 * k) * step(d, -.04)) * .62, 10)
      float r = abs(s - .17 * sin(q.x * 3.2 + .5)) - .062; ADD(push(max(r, d + .05), q.z + .10 * k - .115, .040, .035) * .65, 41) }
    { float3 q = (p - float3(.10, .24, .22)) / .70; float b = pin(q - float3(0, -.78, 0), .10, .62, .84); float3 k = cells(float3(q.x * 6.6, q.y * 5.0, q.z * 6.6)); float s = smoothstep(.22, .06, k.x); ADD((b + .022 * s) * .75 * .70, 40)
    for (int i = 0; i < 7; i++) { float a = i * .8976 + .2; float2 e = float2(cos(a), sin(a)); float3 s2 = q - float3(0, .60, 0); float al = dot(s2.xz, e), ac = dot(s2.xz, float2(-e.y, e.x)); float w2 = .155 * smoothstep(-.05, .16, al) * smoothstep(.60, .26, al); ADD(max(length(float2(max(abs(ac) - w2, 0.0), s2.y - .10 + .62 * al * al - .16 * al)) - .030, max(al - .60, -al - .04)) * .62 * .70, 14) } ADD(rod(q, float3(0, .66, 0), float3(.10, 1.0, .02), .050) * .70, 14) }
""", """
    if (id > 40.5) m = wet(lin(0xD8892A), .10); else if (id > 39) { float3 q = (p - float3(.10, .24, .22)) / .70; float3 k = cells(float3(q.x * 6.6, q.y * 5.0, q.z * 6.6)); m = wet(mix(lin(0xE0182A), lin(0xF4563A), smoothstep(.25, .62, q.y)), .09); m.coat = .8; m.coatrough = .18; if (k.x < .17) { m = skin(lin(0xF4C65A), .3, .1); } }
"""),
    # A biscuit with white icing: a red band above, two rings of licorice, small dots for the days, one of them red
    "calendar": ("""
    float3 q = p + float3(0, .06, 0); float d = box2(q.xy, float2(.92, .88), .16) + .010 * noise(float3(q.xy * 9, 3)); ADD(push(d, q.z, .15, .08) * .9, 19) float e = d + .085; ADD(max(push(e, q.z - .15, .055, .045), q.y - .36) * .9, 15) ADD(max(push(e, q.z - .16, .065, .055), .38 - q.y) * .9, 13)
    for (int i = -1; i < 2; i += 2) { float3 s = q - float3(.42 * i, .84, .10); ADD(length(float2(length(s.yz * float2(1, .9)) - .19, s.x)) - .062, 40) }
    { float2 g = q.xy - float2(0, -.22); float2 c = float2(clamp(round((g.x - .19) / .38), -2.0, 1.0) * .38 + .19, clamp(round(g.y / .32), -1.0, 1.0) * .32); ADD(egg(float3(g - c, q.z - .205), float3(.100, .100, .060)), c.x > .1 && c.x < .3 && c.y < -.1 ? 13.0 : 12.0) }
""", "if (id > 39) { m = wet(float3(.018, .014, .014), 0); m.coatrough = .18; }\n"),
    # A slice of orange; the hands are cinnamon
    "clock": ("""
    float r = length(p.xy); ADD(disc(p, .96, .14, .08), 40) ADD(disc(p - float3(0, 0, .035), .86, .115, .02), 41) { float a = atan2(p.y, p.x) / 6.28318 * 10; float s = abs(fract(a) - .5); float edge = (.5 - s) * r * .628; float seg = max(max(r - .78, .11 - r), .030 - edge); ADD(push(smin(seg, -9.0 + seg * 0 + 9.0 + seg, .001), p.z - .14, .050, .035) * .8, 42) }
    ADD(rod(p, float3(0, 0, .245), float3(0, .58, .245), .048), 18) ADD(rod(p, float3(0, 0, .245), float3(.36, .20, .245), .055), 18) ADD(egg(p - float3(0, 0, .27), float3(.085, .085, .06)), 12)
""", """
    if (id > 39) { if (id < 40.5) { m = skin(lin(0xFF8410) * (1 + .10 * noise(p * 34)), .45, .10); } else if (id < 41.5) m = skin(lin(0xFFE9BE), .1, .08); else { float r = length(p.xy); float a = atan2(p.y, p.x); m = wet(mix(lin(0xFF9A1E), lin(0xFF7A0A), smoothstep(-.2, .3, noise(float3(r * 5, a * 22, 1)))), .16); } }
"""),
    # Two cherries on their stalks, like two notes
    "music": ("""
    for (int i = 0; i < 2; i++) { float3 c = i ? float3(.48, -.42, .06) : float3(-.46, -.56, -.02); float3 s = p - c; float l = length(s.xz); ADD((length(s * float3(1, 1.04, 1)) - .42 + .10 * exp(-l * l * 40) * smoothstep(.0, .3, s.y)) * .85, 40) float3 A = c + float3(0, .34, 0), B = float3(.16, .86, 0), M = (A + B) * .5 + float3(i ? .20 : -.13, .10, 0); float l1 = 9; float3 o = A; for (int j = 1; j < 7; j++) { float t = j / 6.0; float3 e = A * (1 - t) * (1 - t) + M * 2 * t * (1 - t) + B * t * t; l1 = min(l1, rod(p, o, e, .034)); o = e; } ADD(l1, 14) }
    ADD(egg(p - float3(.17, .88, 0), float3(.10, .065, .075)), 18) ADD(leaf(p - float3(.18, .84, .04), 1.25, .36, .16) * .8, 14)
""", "if (id > 39) { m = wet(mix(lin(0xC80F22), lin(0x8E0A1C), smoothstep(-.3, .3, fbm(p * 2.4))), .09); m.coatrough = .06; }\n"),
    # Whipped cream as a cloud, a slice of lemon as the sun, three blueberries
    "weather": ("""
    { float3 s = p - float3(.40, .46, -.14); s = float3(rot(s.xy, .3), s.z); float r = length(s.xy); ADD(disc(s, .52, .10, .06), 40) ADD(disc(s - float3(0, 0, .03), .455, .085, .02), 41) float a = atan2(s.y, s.x) / 6.28318 * 8; float e = (.5 - abs(fract(a) - .5)) * r * .785; ADD(push(max(max(r - .40, .06 - r), .024 - e), s.z - .105, .035, .025) * .8, 42) }
    ADD(puffs((p - float3(-.04, .02, .12)) / 1.02) + .010 * noise(p * 7), 15) for (int i = -1; i < 2; i++) { float3 s = p - float3(-.04 + .44 * i, -.68 - (i ? 0.0 : .10), .16); float a = atan2(s.x, s.z); ADD((length(s) - .145 + .025 * smoothstep(.055, .02, abs(length(s.xz) - .055)) * step(0.0, s.y)) * .8, 43) (void) a; }
""", """
    if (id > 39) { if (id < 40.5) m = skin(lin(0xFFD21E) * (1 + .08 * noise(p * 34)), .45, .10); else if (id < 41.5) m = skin(lin(0xFFF6D2), .1, .08); else if (id < 42.5) m = wet(lin(0xFFE14A), .16); else m = skin(mix(lin(0x33489E), lin(0x7E93D6), smoothstep(-.1, .4, fbm(p * 6))), .25, .10); }
"""),
    # A ring of pineapple is a gear
    "settings": ("""
    float r = length(p.xy), a = atan2(p.y, p.x); float d = max(r - .92 + .105 * smoothstep(.35, .95, .5 - .5 * cos(a * 11)), .27 + .022 * cos(a * 11) - r); ADD(push(d, p.z, .20, .08) * .72, 40)
""", """
    if (id > 39) { float r = length(p.xy), a = atan2(p.y, p.x); float s = noise(float3(cos(a) * 26, sin(a) * 26, r * 3)); m = wet(mix(lin(0xFFD23A), lin(0xF6A912), smoothstep(-.25, .35, s)), .12); m.col = mix(m.col, lin(0xFFF0A8), smoothstep(.40, .28, r) * .7); m.col = mix(m.col, lin(0xC98A1C), smoothstep(.84, .93, r) * .6); }
"""),
    # A biscuit cut as a bag, half in chocolate
    "store": ("""
    float2 q = p.xy + float2(0, .20); float d = box2(q, float2(.80 - .06 * q.y, .72), .16); { float b = abs(box2(q - float2(0, .74), float2(.36, .38), .34)) - .085; d = min(d, max(b, .50 - q.y)); } d += .012 * noise(float3(p.xy * 9, 3)); ADD(push(d, p.z, .16, .09) * .9, 19) ADD(max(push(d - .022, p.z, .185, .10) * .9, q.y - .02 - .07 * sin(q.x * 6 + 1)), 12)
    for (int i = 0; i < 9; i++) { float2 c = float2(-.56 + .28 * (i % 5) + (i > 4 ? .14 : 0.0), i > 4 ? -.52 : -.22); float2 e = .055 * float2(cos(i * 2.1), sin(i * 2.1)); ADD(rod(p, float3(c.x - e.x, c.y - e.y - .1, .20), float3(c.x + e.x, c.y + e.y - .1, .20), .030), i % 3 == 0 ? 15.0 : (i % 3 == 1 ? 13.0 : 16.0)) }
""", ""),
    # Half an avocado; its stone is a heart
    "health": ("""
    float2 q = p.xy + float2(0, .20); float d = pin(float3(q, 0), .70, .40, .66); ADD(push(d, p.z, .30, .27) * .95, 40) ADD(push(d + .045, p.z - .13, .185, .03) , 41) ADD(push(heart2((q - float2(0, -.42)) / .66) * .66, p.z - .30, .16, .14), 42)
""", """
    if (id > 39) { if (id < 40.5) m = skin(lin(0x2F4A1E) * (1 + .35 * fbm(p * 12)), .4, .04); else if (id < 41.5) { float2 q = p.xy + float2(0, .20); float d = pin(float3(q, 0), .70, .40, .66); m = wet(mix(lin(0xF3E88A), lin(0x9CC544), smoothstep(-.26, -.06, d)), .10); m.coat = .5; m.coatrough = .3; } else { m = wet(lin(0x8A4A20) * (1 + .18 * fbm(p * 6)), .06); m.coatrough = .2; } }
"""),
    # A burger
    "food": ("""
    float r = length(p.xz); { float3 s = p - float3(0, .16, 0); ADD(max(egg(s, float3(.92, .72, .92)), -s.y) - .03, 40) } { float a = atan2(p.z, p.x); ADD((length(float2(max(r - .93, 0.0), p.y - .09 - .055 * sin(a * 9) * smoothstep(.5, .95, r))) - .045) * .6, 14) }
    ADD(cyl(p + float3(0, .04, 0), .88, .065, .05), 13) { float2 s = rot(p.xz, .60); float dr = smoothstep(.70, 1.0, max(abs(s.x), abs(s.y))); ADD((box(float3(s.x, p.y + .15 + .16 * dr, s.y), float3(.86, .035, .86), .03)) * .7, 17) } ADD((cyl(p + float3(0, .33, 0), .90, .135, .11) + .020 * noise(p * 9)) * .85, 21) ADD(cyl(p + float3(0, .63, 0), .88, .165, .13), 10)
    for (int i = 0; i < 16; i++) { float a = i * 2.39996, k = .16 + .058 * i * .8; float3 c = normalize(float3(cos(a) * k, .75, sin(a) * k + .16)) * float3(.94, .74, .94) + float3(0, .19, 0); ADD(egg(p - c, float3(.052, .030, .036)), 11) }
""", "if (id > 39) m = skin(mix(lin(0xE79A3C), lin(0xB8641E), smoothstep(-.1, .55, p.y - .1 + .3 * fbm(p * 3))) , .55, .05);\n"),
    # A gingerbread house with icing on the roof
    "home": ("""
    ADD(push(box2(p.xy - float2(0, -.38), float2(.66, .52), .05), p.z, .46, .04), 19) { float f = tri2(p.xy, float2(-.64, .10), float2(.64, .10), float2(0, .66)); ADD(push(f, p.z, .45, .03), 19) } { float2 a = float2(abs(p.x), p.y - .82); float2 k = float2(.7649, -.6442); float t = clamp(dot(a, k), 0.0, 1.14); float l = length(max(float2(length(a - k * t) - .035, abs(p.z) - .54), 0.0)) - .045; ADD(l, 19)
      float2 b = a - float2(.045, .055); float t2 = clamp(dot(b, k), 0.0, 1.13); float dr = .05 * sin(t2 * 17); ADD(max(length(max(float2(length(b - k * t2) - .02, abs(p.z) - .47 - dr), 0.0)) - .060, -9.0) * .8, 22) }
    ADD(push(box2(p.xy - float2(-.20, -.56), float2(.18, .33), .12), p.z - .46, .045, .035), 12) ADD(egg(p - float3(-.09, -.56, .52), float3(.035, .035, .03)), 16) { float2 s = p.xy - float2(.32, -.36); ADD(push(box2(s, float2(.18, .18), .05), p.z - .46, .035, .03), 16) ADD(min(rod(p, float3(.32, -.54, .505), float3(.32, -.18, .505), .030), rod(p, float3(.14, -.36, .505), float3(.50, -.36, .505), .030)), 15) } ADD(egg(p - float3(0, .34, .46), float3(.12, .12, .07)), 13) ADD(box(p + float3(0, .93, 0), float3(.94, .055, .66), .05), 12)
    for (int i = 0; i < 5; i++) { float x = -.80 + .40 * i; ADD(egg(p - float3(x, -.84, .60), float3(.085, .085, .085)), i % 2 ? 14.0 : 13.0) }
""", ""),
    # A soft bun as a paw, the pads are chocolate
    "pets": ("""
    { float d = smin(length((p.xy - float2(0, -.34)) * float2(.86, 1)) - .43, length((float2(abs(p.x), p.y) - float2(.30, -.56)) * float2(1, 1.05)) - .28, .16); ADD(push(d - .05, p.z, .26, .24), 10) ADD(push(d + .13, p.z - .235, .075, .065), 12) }
    for (int i = 0; i < 4; i++) { float x = i < 2 ? -1.0 : 1.0; bool out_ = i == 0 || i == 3; float2 c = float2(x * (out_ ? .76 : .29), out_ ? .16 : .56); float2 s = rot(p.xy - c, -x * (out_ ? .40 : .10)); float d = length(s * float2(1.25, 1)) - .24; ADD(push(d * .85 - .055, p.z, .22, .18), 10) ADD(push(d * .85 + .055, p.z - .20, .065, .055), 12) }
""", ""),
    # A bar of chocolate with a display of white chocolate; one key is caramel
    "calculator": ("""
    float d = box2(p.xy, float2(.92, .92), .08); ADD(push(d, p.z, .12, .05), 12) { float2 g = p.xy - float2(0, -.13); float2 c = float2(clamp(round((g.x - .22) / .44), -2.0, 1.0) * .44 + .22, clamp(round(g.y / .44), -1.0, 1.0) * .44); float2 s = g - c; float hi = push(box2(s, float2(.185, .185), .04), p.z - .15, .075, .055); ADD(hi, c.x > .1 && c.x < .3 && c.y < -.1 ? 16.0 : 12.0) }
    ADD(push(box2(p.xy - float2(0, .735), float2(.84, .105), .07), p.z - .15, .065, .055), 15)
""", ""),
}
