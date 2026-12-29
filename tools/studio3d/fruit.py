"""Fruit Stand: everything is something one can eat. True fruit, bread, cheese, chocolate; matte skin, wet flesh, soft light, a fine grain.
A thing: (shape, look of its own ids from 40 on). Ids 10 to 27 are the same stuff in every thing."""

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
    else if (k == 23) { m = wet(float3(.018, .014, .014), 0); m.coatrough = .18; m.coat *= mix(1.0, .25, smoothstep(.25, .85, n.y)); }   // licorice
    else if (k == 24) m = wet(lin(0x2F6FE0) * (1 + .10 * g), .12);                                                       // blue jelly
    else if (k == 25) m = wet(lin(0x7CBF3A) * (1 + .08 * g), .10);                                                       // pistachio, lime
    else if (k == 26) { m = wet(lin(0xF6E3BE) * (1 + .04 * g), .06); m.coat = .6; m.coatrough = .22; }                   // white chocolate
    else if (k == 27) m = wet(lin(0x7A3FA8) * (1 + .12 * g), .10);                                                       // grape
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
    # Two cherries on straight stalks under a beam of chocolate: a pair of notes
    "music": ("""
    for (int i = 0; i < 2; i++) { float3 c = i ? float3(.44, -.44, .04) : float3(-.48, -.56, -.02); float3 s = p - c; s = float3(rot(s.xy, -.52), s.z); float l = length(s.xz); ADD((length(s * float3(1, 1.04, 1)) - .42 + .10 * exp(-l * l * 40) * smoothstep(.0, .3, s.y)) * .85, 40) ADD(rod(p, c + float3(.165, .27, 0), float3(c.x + .165, i ? .74 : .62, 0), .046), 14) }
    { float2 q = p.xy - float2(.145, .72 + .14 * (p.x - .145)); float d = max(abs(q.x) - .56, abs(q.y) - .16) + .04; ADD(push(d, p.z, .12, .06) * .9, 12) }
    ADD(leaf(p - float3(.60, .90, .04), 1.25, .32, .14) * .8, 14)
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
    # A clapperboard: a slate of chocolate, a bar of licorice and white chocolate, a jelly to play
    "video": ("""
    { float d = box2(p.xy - float2(0, -.26), float2(.96, .62), .12); ADD(push(d, p.z, .16, .06), 12) ADD(push(tri2(p.xy, float2(-.22, .04), float2(-.22, -.56), float2(.32, -.26)) - .08, p.z - .17, .085, .07), 13) for (int i = -1; i < 2; i += 2) ADD(push(box2(p.xy - float2(0, -.26 + .50 * i), float2(.86, .035), .03), p.z - .16, .035, .025), 15) }
    { float2 q = rot(p.xy - float2(-.86, .44), .22); float k = floor((q.x + .4 * q.y) / .37); ADD(push(box2(q - float2(.88, .15), float2(.94, .165), .07), p.z, .17, .06), fmod(k + 8.0, 2.0) < .5 ? 23.0 : 26.0) } ADD(egg(p - float3(-.80, .42, .17), float3(.085, .085, .05)), 13)
""", ""),
    # A globe of blue jelly with rings of cream on a biscuit
    "browser": ("""
    float3 q = p - float3(0, .16, 0); float3 s = float3(rot(q.xy, .36), q.z); ADD(length(q) - .74, 24) ADD(length(float2(length(s.xz) - .735, s.y)) - .046, 15) for (int i = -1; i < 2; i += 2) ADD(length(float2(length(s.xz) - .62, s.y - .40 * i)) - .042, 15) for (int i = 0; i < 3; i++) { float2 e = rot(s.xz, i * 1.0472 + .3); ADD(length(float2(length(float2(e.x, s.y)) - .735, e.y)) - .042, 15) }
    ADD(cyl(p + float3(0, .68, 0), .20, .12, .05), 12) ADD(cyl(p + float3(0, .88, 0), .56, .095, .07) + .010 * noise(p * 12), 19)
""", ""),
    # A folder of toasted bread, cheese and ham look out like sheets, a leaf of salad between
    "files": ("""
    ADD(push(min(box2(p.xy - float2(0, -.02), float2(.98, .70), .14), box2(p.xy - float2(-.50, .62), float2(.40, .22), .13)), p.z + .18, .085, .06), 10) ADD(push(box2(rot(p.xy - float2(.08, .20), -.05), float2(.78, .62), .05), p.z + .06, .030, .02), 17) ADD(push(box2(rot(p.xy - float2(-.04, .13), .03), float2(.80, .62), .08), p.z - .01, .030, .02), 22) ADD(push(box2(p.xy - float2(0, .02), float2(.88, .66), .06) + .035 * sin(p.x * 17), p.z - .07, .028, .02) * .7, 14)
    { float3 q = float3(p.x, p.y + .74, p.z - .18); q = float3(q.x, rot(q.yz, -.10)); ADD(push(box2(q.xy - float2(0, .52), float2(1.0, .53), .15), q.z, .095, .07), 10) }
""", ""),
    # A biscuit with icing and lines of chocolate; a carrot is the pencil
    "notes": ("""
    float3 q = p + float3(.12, .04, 0); float d = box2(q.xy, float2(.76, .92), .12) + .010 * noise(float3(q.xy * 9, 5)); ADD(push(d, q.z, .13, .07) * .9, 19) ADD(push(d + .08, q.z - .13, .050, .04) * .9, 15) for (int i = 0; i < 4; i++) ADD(rod(q, float3(-.46, .48 - .30 * i, .185), float3(i == 3 ? .0 : .46, .48 - .30 * i, .185), .044), i ? 12.0 : 13.0)
    { float3 s = float3(rot(p.xy - float2(.52, -.16), -.62), p.z - .34); float t = clamp((s.y + .80) / 1.40, 0.0, 1.0); ADD((length(float3(s.x, s.y - clamp(s.y, -.78, .52), s.z)) - mix(.028, .185, pow(t, .75)) + .012 * smoothstep(.75, .98, sin(s.y * 34 + 2 * noise(s * 4)))) * .8, 20) for (int i = -1; i < 2; i++) ADD(rod(s, float3(0, .62, 0), float3(.17 * i, .98, .03 * i), .045), 14) }
""", ""),
    # A game controller of gingerbread with sweets as buttons
    "games": ("""
    float2 a = float2(abs(p.x), p.y); float d = smin(box2(p.xy - float2(0, .16), float2(.66, .38), .32), length((rot(a - float2(.70, -.14), .38)) * float2(1, .64)) - .33, .24) + .008 * noise(float3(p.xy * 9, 2)); ADD(push(d, p.z, .19, .13), 19) ADD(push(abs(d + .085) - .022, p.z - .185, .030, .022), 15) { float3 s = p - float3(-.50, .20, .20); ADD(min(rod(s, float3(-.15, 0, 0), float3(.15, 0, 0), .070), rod(s, float3(0, -.15, 0), float3(0, .15, 0), .070)), 12) }
    { float2 s = p.xy - float2(.50, .20); float2 c = abs(s.x) > abs(s.y) ? float2(sign(s.x) * .155, 0) : float2(0, sign(s.y) * .155); ADD(egg(float3(s - c, p.z - .20), float3(.085, .085, .070)), abs(s.x) > abs(s.y) ? (s.x > 0 ? 13.0 : 24.0) : (s.y > 0 ? 16.0 : 25.0)) } for (int i = -1; i < 2; i += 2) ADD(disc(p - float3(.21 * i, -.12, .20), .130, .070, .05), 12)
""", ""),
    # A book of chocolate with a figure of icing, tabs of jelly
    "contacts": ("""
    float d = box2(p.xy - float2(-.08, 0), float2(.78, .96), .10); ADD(push(d, p.z - .13, .060, .035), 12) ADD(push(d + .05, p.z, .10, .02), 26) ADD(push(d, p.z + .13, .060, .035), 12) ADD(rod(p, float3(-.76, -.86, 0), float3(-.76, .86, 0), .165), 12) for (int i = 0; i < 3; i++) ADD(push(box2(p.xy - float2(.74, .50 - .46 * i), float2(.18, .16), .08), p.z, .08, .06), i == 0 ? 13.0 : (i == 1 ? 16.0 : 25.0))
    { float3 s = p - float3(.05, 0, .19); ADD(egg(s - float3(0, .27, 0), float3(.23, .24, .11)), 15) float b = both(length((s.xy - float2(0, -.44)) * float2(.84, 1)) - .38, -s.y - .44, .10); ADD(push(b, s.z, .09, .07), 15) }
""", ""),
    # A wallet of flat bread, a leaf of salad and a slice of cheese look out like notes
    "wallet": ("""
    ADD(push(box2(rot(p.xy - float2(-.10, .36), -.07), float2(.74, .36), .08) + .030 * sin(p.x * 19), p.z + .10, .035, .025) * .7, 14) ADD(push(box2(rot(p.xy - float2(.08, .30), .05), float2(.72, .36), .05), p.z - .02, .040, .025), 17) float d = box2(p.xy - float2(0, -.16), float2(.98, .66), .22); ADD(push(d, p.z + .16, .11, .09), 10) ADD(max(push(d, p.z - .10, .16, .12), p.y - .34 - .02 * sin(p.x * 5)), 10) ADD(push(box2(p.xy - float2(.76, -.12), float2(.32, .20), .19), p.z - .26, .070, .055), 19) ADD(egg(p - float3(.65, -.12, .34), float3(.115, .115, .065)), 13)
""", ""),
    # A bank of gingerbread, columns of cream, a coin of honey
    "bank": ("""
    ADD(push(tri2(p.xy, float2(-.82, .40), float2(.82, .40), float2(0, .84)) - .12, p.z, .36, .06), 19) ADD(push(abs(tri2(p.xy, float2(-.82, .40), float2(.82, .40), float2(0, .84)) - .075) - .022, p.z - .365, .030, .022), 15) ADD(disc(p - float3(0, .57, .37), .175, .050, .035), 16) ADD(box(p - float3(0, .23, 0), float3(.88, .085, .36), .05), 12) { float x = clamp(round((p.x + .25) / .50), -1.0, 2.0) * .50 - .25; float3 s = p - float3(x, -.24, .14); float a = atan2(s.z, s.x) + s.y * 7; ADD((length(s.xz) - .145 - .020 * cos(a * 5)) * .7 + 10 * step(.42, abs(s.y)), 15) ADD(max((length(s.xz) - .145 - .020 * cos(a * 5)) * .7, abs(s.y) - .42), 15) } ADD(box(p - float3(0, -.24, -.16), float3(.78, .44, .08), .03), 12) ADD(box(p + float3(0, .74, 0), float3(.94, .095, .40), .04), 19) ADD(box(p + float3(0, .92, 0), float3(1.04, .095, .48), .04), 12)
""", ""),
    # A shopping cart: a waffle basket full of fruit, wheels of orange
    "shopping": ("""
    ADD(egg(p - float3(-.26, .38, 0), float3(.27, .27, .25)), 13) ADD(rod(p, float3(-.26, .60, 0), float3(-.20, .76, 0), .030), 18) ADD(egg(p - float3(.18, .34, .10), float3(.24, .23, .23)), 25) ADD(egg(p - float3(.56, .34, 0), float3(.23, .23, .23)), 20) ADD(egg(p - float3(.12, .52, -.12), float3(.20, .20, .20)), 27)
    { float k = clamp((p.y + .42) / .74, 0.0, 1.0); float wide = mix(.58, .86, k); float2 c = float2(p.x - .06, p.y + .05); float b = push(box2(c, float2(wide, .38), .10), p.z, mix(.30, .40, k), .07) * .85; float in_ = push(box2(float2(p.x - .06, p.y - .10), float2(wide - .10, .44), .06), p.z, mix(.20, .30, k), .04) * .85; float2 e = abs(fract(c / .19) - .5); float pit = smoothstep(.12, .24, .5 - max(e.x, e.y)); ADD((max(b, -in_) + .038 * pit * step(.2, p.z)) * .7, 10) }
    ADD(rod(p, float3(-.66, .30, .0), float3(-.92, .62, 0), .075), 18) ADD(rod(p, float3(-.95, .64, -.30), float3(-.95, .64, .30), .095), 12) ADD(rod(p, float3(-.46, -.44, 0), float3(-.40, -.62, 0), .075), 18) ADD(rod(p, float3(-.42, -.62, 0), float3(.62, -.62, 0), .075), 18) for (int i = -1; i < 2; i += 2) for (int j = -1; j < 2; j += 2) { float3 s = p - float3(.08 + .46 * i, -.80, .24 * j); ADD(disc(s, .19, .070, .04), 20) ADD(disc(s - float3(0, 0, .055), .135, .035, .02), 16) ADD(egg(s - float3(0, 0, .08), float3(.05, .05, .03)), 15) }
""", ""),
    # An aeroplane: a long loaf, wings of chocolate wafer, windows of blueberry
    "flights": ("""
    float3 q = float3(rot(p.xy, -.62), p.z); float2 a = float2(abs(q.x), q.y); ADD(length(float3(q.x, max(abs(q.y - .02) - .54, 0.0) * .70, q.z)) - .27 + .008 * noise(q * 9), 10) { float2 c = a - float2(0, .18); float w2 = max(max(c.y + .46 * c.x, -(c.y + .42 + .26 * c.x)), c.x - .90) - .03; ADD(push(w2 * .87, q.z + .05, .075, .035), 12) } { float2 c = a - float2(0, -.56); float w2 = max(max(c.y + .46 * c.x, -(c.y + .24 + .24 * c.x)), c.x - .38) - .03; ADD(push(w2 * .87, q.z, .065, .035), 12) } { float2 c = float2(q.y + .52, q.z); float w2 = max(max(c.x + .5 * c.y, -(c.x + .28 + .2 * c.y)), c.y - .46) - .03; ADD(max(push(w2 * .87, q.x, .060, .035), -c.y), 13) }
    ADD(max(egg(q - float3(0, .54, .05), float3(.25, .30, .255)), abs(q.y - .62) - .085), 15) for (int i = 0; i < 3; i++) ADD(egg(q - float3(0, .28 - .24 * i, .255), float3(.080, .080, .055)), 24) for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .46 * i, max(abs(q.y - .06) - .09, 0.0), q.z + .04)) - .115, 13)
""", ""),
    # A car: a cake with pink icing, biscuits as wheels
    "car": ("""
    for (int i = -1; i < 2; i += 2) ADD(disc(float3(p.z - .02, p.y + .66, p.x - .66 * i), .28, .17, .06), 12) { float cab = box2(float2(p.x, p.y - .30), float2(.66 - .20 * (p.y - .2), .40), .22); ADD(push(cab, p.z + .10, .40, .17) * .9, 22) ADD(push(cab + .14, p.z - .28, .055, .035) * .9, 26) }
    ADD(push(box2(p.xy - float2(0, -.26), float2(.98, .38), .26), p.z, .52, .20), 22) ADD(max(push(box2(p.xy - float2(0, -.26), float2(.98, .38), .26) - .02, p.z, .54, .20), p.y + .34 + .035 * sin(p.x * 9)), 19) { float3 s = float3(abs(p.x) - .62, p.y + .14, p.z - .50); ADD(disc(s, .19, .070, .04), 15) ADD(egg(s - float3(0, 0, .07), float3(.125, .125, .06)), 16) } ADD(rod(p, float3(-.60, -.56, .54), float3(.60, -.56, .54), .080), 12) ADD(rod(p, float3(-.22, -.16, .52), float3(.22, -.16, .52), .050), 13)
""", ""),
    # A locomotive: a chocolate roll, a cab of gingerbread, wheels of biscuit
    "train": ("""
    float3 q = p + float3(0, .02, 0); { float3 s = q - float3(-.26, -.06, 0); ADD(push(length(s.yz) - .37, s.x, .60, .10), 21) ADD(push(length(s.yz) - .385, abs(s.x - .02) - .24, .045, .035), 15) } ADD(box(q - float3(.50, .12, 0), float3(.34, .56, .42), .06), 19) ADD(box(q - float3(.50, .72, 0), float3(.46, .080, .52), .05), 22) ADD(box(q - float3(.50, .28, .40), float3(.17, .19, .05), .04), 16)
    { float3 s = q - float3(-.52, .46, 0); ADD(cyl(s - float3(0, .06, 0), .15, .22, .06), 26) ADD(egg(s - float3(0, .34, 0), float3(.22, .13, .22)), 15) } ADD(egg(q - float3(-.08, .33, 0), float3(.16, .16, .16)), 13) ADD(box(q - float3(.0, -.50, 0), float3(.88, .085, .40), .04), 12) ADD(egg(q - float3(-.90, -.02, 0), float3(.10, .14, .14)), 16)
    for (int i = 0; i < 3; i++) { float R = i == 2 ? .28 : .21; float3 s = float3(q.x - (i == 0 ? -.58 : (i == 1 ? -.10 : .50)), q.y + .90 - R, q.z - .40); ADD(disc(s, R, .080, .045), 19) ADD(egg(s - float3(0, 0, .07), float3(R * .50, R * .50, .05)), 15) }
""", ""),
    # A suitcase of waffle with bands of icing
    "travel": ("""
    float3 q = p + float3(0, .12, 0); float d = box2(q.xy, float2(.98, .70), .14); float2 e = abs(fract(q.xy / .245 + .5) - .5); float pit = smoothstep(.12, .24, .5 - max(e.x, e.y)); ADD((push(d, q.z, .26, .09) + .040 * pit * step(.12, q.z) * step(d, -.03)) * .7, 10) for (int i = -1; i < 2; i += 2) { ADD(max(push(d - .022, q.z, .285, .09), abs(q.x - .52 * i) - .105), 12) ADD(push(box2(q.xy - float2(.52 * i, .16), float2(.14, .11), .05), q.z - .29, .045, .035), 16) } { float b = box2(q.xy - float2(0, .74), float2(.32, .22), .18); ADD(max(length(float2(b, q.z)) - .085, .62 - q.y), 12) } ADD(disc(q - float3(0, -.08, .27), .24, .050, .035), 15) ADD(push(star2(q.xy - float2(0, -.08), .15, .5) - .025, q.z - .33, .040, .03), 13)
""", ""),
    # A dumbbell: doughnuts on a stick of pretzel
    "fitness": ("""
    float3 q = float3(rot(p.xy, .55), p.z); q = float3(rot(q.xz, .45), q.y).xzy; ADD(length(float3(max(abs(q.x) - .94, 0.0), q.yz)) - .105, 18) float x = abs(q.x), r = length(q.yz); { float o = length(float2(r - .36, x - .60)) - .225; ADD(o, 10) float a = atan2(q.z, q.y); float side = (x - .60) * 1.0; ADD(max(o - .020, .02 - side + .035 * sin(a * 7)), q.x > 0 ? 22.0 : 12.0) } for (int i = 0; i < 10; i++) { float a = i * .6283 + .2; float2 c = .36 * float2(cos(a), sin(a)) * (1 + .13 * ((i % 3) - 1)); float3 s = float3(x - .835, q.y - c.x, q.z - c.y); ADD(egg(s, float3(.030, i % 2 ? .055 : .028, i % 2 ? .028 : .055)), i % 3 == 0 ? 15.0 : (i % 3 == 1 ? 16.0 : 25.0)) }
""", ""),
    # A newspaper of biscuit and icing with a picture of jam
    "news": ("""
    { float3 q = p - float3(.14, .06, -.14); ADD(push(box2(q.xy, float2(.82, .84), .08) + .008 * noise(float3(q.xy * 9, 7)), q.z, .08, .05), 12) } float3 q = p - float3(-.08, -.04, .04); float d = box2(q.xy, float2(.86, .90), .10) + .008 * noise(float3(q.xy * 9, 1)); ADD(push(d, q.z, .11, .06), 19) ADD(push(d + .07, q.z - .11, .045, .035), 15) ADD(push(box2(q.xy - float2(0, .60), float2(.64, .11), .06), q.z - .155, .045, .035), 12) ADD(push(box2(q.xy - float2(-.32, .10), float2(.32, .27), .08), q.z - .155, .050, .04), 24) ADD(egg(q - float3(-.20, .22, .20), float3(.085, .085, .035)), 16)
    for (int i = 0; i < 3; i++) ADD(rod(q, float3(.20, .32 - .21 * i, .16), float3(.58, .32 - .21 * i, .16), .042), 12) for (int i = 0; i < 2; i++) ADD(rod(q, float3(-.60, -.42 - .21 * i, .16), float3(i ? .20 : .58, -.42 - .21 * i, .16), .042), 12)
""", ""),
    # Three books: slices of layered cake in covers of chocolate, raspberry and pistachio
    "books": ("""
    for (int i = 0; i < 3; i++) { float3 q = p - float3(i == 1 ? .08 : (i == 2 ? -.06 : 0.0), -.56 + .50 * i, 0); q = float3(rot(q.xz, i == 1 ? .20 : (i == 2 ? -.22 : 0.0)), q.y).xzy; float wide = i == 2 ? .72 : .88; float id = i == 0 ? 12.0 : (i == 1 ? 22.0 : 25.0); float cover = max(box(q, float3(wide, .235, .62), .05), -box(q - float3(.12, 0, .12), float3(wide, .150, .62), .02)); ADD(cover, id) ADD(box(q - float3(.03, 0, -.02), float3(wide - .06, .165, .60), .02), abs(q.y) < .050 ? 15.0 : 40.0) }
""", "if (id > 39) m = skin(lin(0xF3CF8C) * (1 + .16 * noise(p * 30) + .08 * fbm(p * 8)), .0, .05);\n"),
    # A cassette of milk chocolate with a label of icing
    "recorder": ("""
    float d = box2(p.xy, float2(1.0, .68), .12); ADD(push(d, p.z, .16, .07), 12) ADD(push(box2(p.xy - float2(0, .10), float2(.82, .42), .10), p.z - .16, .050, .035), 15) ADD(push(box2(p.xy - float2(0, .44), float2(.70, .040), .03), p.z - .21, .025, .02), 13) ADD(push(box2(p.xy - float2(0, .02), float2(.54, .20), .18), p.z - .205, .040, .03), 23) for (int i = -1; i < 2; i += 2) { float2 s = p.xy - float2(.32 * i, .02); float a = atan2(s.y, s.x); ADD(push(length(s) - .145 + .026 * cos(a * 6), p.z - .25, .040, .03), i < 0 ? 20.0 : 16.0) } ADD(push(max(abs(p.x) - .50 - .30 * (-.44 - p.y), abs(p.y + .55) - .11), p.z - .16, .050, .035), 19) for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.26 * i, -.54, .22), float3(.055, .055, .03)), 12)
""", ""),
    # An ice cream in its cone is the microphone, in a stand of chocolate on a biscuit
    "podcasts": ("""
    { float3 q = (p - float3(0, .17, 0)) / .80; { float3 s = q - float3(0, .50, 0); float a = atan2(s.x, s.z); float drip = length(s) - .49 + .018 * noise(s * 8); ADD(drip * .8, 22) ADD((length(float2(length(s.xz) - .40, s.y + .22 + .055 * sin(a * 6))) - .125) * .60, 22) for (int i = 0; i < 16; i++) { float b = i * 2.39996 + .9, k = .25 + .055 * i; float3 c = normalize(float3(cos(b) * k, .85 - .06 * i, sin(b) * k + .25)) * .49; ADD(egg(s - c, float3(.045, .045, .045)) * .8, i % 3 == 0 ? 15.0 : (i % 3 == 1 ? 13.0 : 16.0)) } }
    float y = q.y; float k = clamp((y + 1.0) / 1.22, 0.0, 1.0); float a = atan2(q.x, q.z); float g = max(smoothstep(.80, .97, sin(a * 8 + y * 13)), smoothstep(.80, .97, sin(a * 8 - y * 13))); ADD((max(length(q.xz) - mix(.05, .39, k), abs(y + .39) - .61) - .045 + .024 * (1 - g) * smoothstep(.02, .30, k)) * .57, 10) ADD((length(float2(length(q.xz) - .40, y - .13)) - .065) * .72, 19) }
    { float3 q = p - float3(0, -.04, 0); float2 u = float2(length(float2(q.x, min(q.y, 0.0))) - .64, max(q.y - .60, 0.0)); ADD((length(float3(u, q.z)) - .066) * .95, 12) } for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.64 * i, .57, 0), float3(.115, .115, .115)), 13)
    ADD(rod(p, float3(0, -.68, 0), float3(0, -.90, 0), .070), 12) ADD(disc(float3(p.x, p.z, p.y + .92), .52, .075, .05) + .008 * noise(p * 8), 19)
""", ""),
    # A radio of gingerbread: a biscuit with chocolate drops is the speaker
    "radio": ("""
    float3 q = p + float3(0, .18, 0); float d = box2(q.xy, float2(1.0, .64), .16) + .008 * noise(float3(q.xy * 8, 1)); ADD(rod(p, float3(.60, .42, -.06), float3(.22, .98, -.06), .050), 18) ADD(egg(p - float3(.21, 1.0, -.06), float3(.115, .115, .115)), 13) ADD(push(d, q.z, .28, .08), 19) ADD(push(abs(d + .075) - .020, q.z - .28, .030, .022), 15) { float3 s = q - float3(-.42, -.02, .28); ADD(disc(s, .40, .080, .06) + .012 * noise(s * 9), 11) for (int i = 0; i < 9; i++) { float a = i * 2.39996, k = .115 * sqrt(float(i)); ADD(egg(s - float3(cos(a) * k, sin(a) * k, .075), float3(.058, .058, .045)), 12) } }
    ADD(push(box2(q.xy - float2(.46, .22), float2(.32, .14), .07), q.z - .28, .050, .04), 24) ADD(rod(q, float3(.56, .14, .340), float3(.56, .30, .340), .030), 15) for (int i = 0; i < 2; i++) ADD(disc(q - float3(.30 + .34 * i, -.22, .28), .125, .075, .05), i ? 16.0 : 13.0)
""", ""),
    # A television of toasted bread, a screen of blue jelly, two sticks of licorice
    "tv": ("""
    float3 q = p + float3(0, .16, 0); float d = box2(q.xy, float2(1.0, .70), .26); for (int i = -1; i < 2; i += 2) { ADD(rod(q, float3(.44 * i, -.64, 0), float3(.56 * i, -.86, .05), .090), 18) ADD(rod(q, float3(0, .64, 0), float3(.36 * i, 1.08, 0), .048), 23) ADD(egg(q - float3(.37 * i, 1.10, 0), float3(.110, .110, .110)), 13) } ADD(push(d, q.z, .27, .13), 10) ADD(push(box2(q.xy - float2(-.18, 0), float2(.66, .50), .18), q.z - .26, .050, .035), 15) ADD(push(box2(q.xy - float2(-.18, 0), float2(.56, .40), .15), q.z - .30, .055, .045), 24)
    for (int i = 0; i < 2; i++) ADD(egg(q - float3(.73, .24 - .38 * i, .28), float3(.125, .125, .085)), i ? 16.0 : 12.0) ADD(push(tri2(q.xy, float2(-.28, .15), float2(-.28, -.15), float2(-.02, 0)) - .06, q.z - .36, .045, .035), 15)
""", ""),
    # Two biscuits as speech bubbles with letters of icing
    "translate": ("""
    { float2 a = p.xy - float2(-.34, .34); float d = box2(a, float2(.62, .54), .18); d = smin(d, tri2(p.xy, float2(-.74, -.08), float2(-.36, -.14), float2(-.76, -.46)) - .04, .06) + .008 * noise(float3(p.xy * 9, 1)); ADD(push(d, p.z + .08, .13, .07), 19) ADD(push(d + .065, p.z - .05, .045, .035), 22)
      float3 s = p - float3(-.36, .34, .12); ADD(min(min(rod(s, float3(-.24, -.28, 0), float3(0, .30, 0), .066), rod(s, float3(.24, -.28, 0), float3(0, .30, 0), .066)), rod(s, float3(-.14, -.09, 0), float3(.14, -.09, 0), .056)), 15) }
    { float2 a = p.xy - float2(.38, -.32); float d = box2(a, float2(.60, .54), .18); d = smin(d, tri2(p.xy, float2(.36, -.78), float2(.74, -.74), float2(.80, -1.0)) - .04, .06) + .008 * noise(float3(p.xy * 9, 4)); ADD(push(d, p.z - .20, .13, .07), 19) ADD(push(d + .065, p.z - .33, .045, .035), 12)
      float3 s = p - float3(.38, -.33, .39); float l = min(min(rod(s, float3(-.03, .37, 0), float3(.04, .29, 0), .052), rod(s, float3(-.35, .16, 0), float3(.35, .16, 0), .052)), min(min(rod(s, float3(.18, .16, 0), float3(.02, -.13, 0), .052), rod(s, float3(.02, -.13, 0), float3(-.33, -.34, 0), .052)), min(rod(s, float3(-.18, .16, 0), float3(-.02, -.13, 0), .052), rod(s, float3(-.02, -.13, 0), float3(.33, -.34, 0), .052)))); ADD(l, 15) }
""", ""),
    # The cap of the school: a square of chocolate on a peanut cup, a tassel of licorice
    "school": ("""
    float3 q = p - float3(0, .16, 0); q = float3(q.x, rot(q.yz, .16)); { float2 s = rot(q.xz, .785); ADD(box(float3(s.x, q.y - .12, s.y), float3(.76, .070, .76), .035), 12) } { float r = length(q.xz), a = atan2(q.z, q.x); float k = clamp((q.y + .62) / .70, 0.0, 1.0); ADD((max(r - mix(.44, .56, k) - .016 * cos(a * 26), abs(q.y + .27) - .33) - .03) * .7, 21) } ADD(egg(q - float3(0, .21, 0), float3(.12, .07, .12)), 13)
    { float3 A = float3(0, .215, 0), B = float3(.62, .215, .38); ADD(rod(q, A, B, .036), 13) ADD(rod(q, B, B - float3(-.04, .50, -.02), .036), 13) float3 s = q - B + float3(-.04, .62, -.02); float a = atan2(s.z, s.x); ADD((max(length(s.xz) - .085 + .035 * s.y - .012 * cos(a * 9), abs(s.y) - .15) - .02) * .8, 13) ADD(egg(s - float3(0, .16, 0), float3(.10, .09, .10)), 16) }
""", ""),
    # A palette of biscuit with jams; the brush is a pretzel stick with cream
    "drawing": ("""
    float2 a = p.xy - float2(-.06, 0); float d = length(a * float2(.92, 1.08)) - .90; d = max(d, .17 - length(a - float2(.36, -.40))) + .008 * noise(float3(p.xy * 8, 2)); ADD(push(d, p.z, .13, .07), 19) float2 v[5] = { float2(-.58, -.08), float2(-.40, .40), float2(.06, .54), float2(.50, .32), float2(-.34, -.48) }; for (int i = 0; i < 5; i++) { float2 c = v[i] + float2(-.06, 0); float t = atan2(p.y - c.y, p.x - c.x); ADD((egg(p - float3(c, .13), float3(.185, .175, .095)) + .012 * sin(t * 3 + i)) * .85, i == 0 ? 13.0 : (i == 1 ? 24.0 : (i == 2 ? 16.0 : (i == 3 ? 25.0 : 27.0)))) }
    { float3 q = float3(rot(p.xy - float2(.36, .02), -.72), p.z - .34); ADD(length(float3(q.x, q.y - clamp(q.y, -.10, .92), q.z)) - .078, 18) ADD(cyl(q + float3(0, .20, 0), .108, .11, .04), 12) ADD(egg(q + float3(0, .46, 0), float3(.130, .24, .11)), 22) }
""", ""),
    # A pumpkin is the cooking pot, its stalk the knob
    "recipes": ("""
    float3 q = p + float3(0, .20, 0); float a = atan2(q.z, q.x); float r = length(q.xz); float rib = .050 * pow(abs(sin(a * 5)), .6); float body = egg(float3(q.x, q.y + .06, q.z) / 1.0, float3(.88, .66, .80)) + .06 - rib; ADD(max(body, abs(q.y - .335) - .022 < 0 ? .04 - abs(q.y - .335) + .0 : -9.0) * .7, 40) for (int i = -1; i < 2; i += 2) ADD(length(float2(length((q.xy - float2(.90 * i, .08)) * float2(1, 1.2)) - .16, q.z)) - .065, 18) { float3 s = q - float3(0, .58, 0); ADD((length(float3(s.x - .10 * s.y, max(abs(s.y - .06) - .17, 0.0), s.z)) - .095 + .015 * cos(a * 6)) * .8, 14) } (void) r;
    for (int i = -1; i < 2; i++) ADD(steam(p - float3(-.02 + .30 * i, .88 + (i == 0 ? .10 : 0.0), -.35), .14) - .012, 15)
""", "if (id > 39) { float3 q = p + float3(0, .20, 0); float a = atan2(q.z, q.x); m = skin(mix(lin(0xE8681A), lin(0xFF9A2E), pow(abs(sin(a * 5)), .8)) * (1 + .06 * noise(p * 20)), .5, .08); }\n"),
    # A cup of biscuit, half in chocolate, a heart of milk on the coffee
    "coffee": ("""
    float3 q = p + float3(.14, .16, 0); ADD(max(cyl(q, .68, .62, .10), -cyl(q - float3(0, .24, 0), .57, .58, .06)) + .008 * noise(q * 9), 19) ADD(max(cyl(q, .705, .64, .10), q.y + .10 + .05 * sin(atan2(q.z, q.x) * 5)), 12) ADD(cyl(q - float3(0, .46, 0), .59, .04, .02), 40) { float3 s = q - float3(.72, .02, 0); ADD(max(length(float2(length(s.xy * float2(1, .90)) - .28, s.z)) - .100, -(length(q.xz) - .62)), 19) }
    for (int i = -1; i < 2; i++) ADD(steam(p - float3(-.14 + .30 * i, .78 + (i == 0 ? .10 : 0.0), 0), .18) - .014, 15)
""", "if (id > 39) { float3 q = p + float3(.14, .16, 0); float2 c = float2(q.x, -q.z) / .62 + float2(0, .52); m = wet(heart2(c) < .0 ? lin(0xF6E2C2) : lin(0x8A4E26), .06); m.coat = .5; }\n"),
    # Two tickets of cheese and ham with a star
    "tickets": ("""
    for (int i = 0; i < 2; i++) { float2 s = rot(p.xy - (i ? float2(-.02, -.12) : float2(.05, .24)), i ? .12 : -.18); float d = box2(s, float2(.98, .50), .09); d = -smin(-d, length(float2(abs(s.x) - 1.0, s.y)) - .17, .05) + .006 * noise(float3(s * 8, i)); ADD(push(d, p.z - (i ? .15 : -.09), .10, .055), i ? 19.0 : 12.0) if (i) { ADD(push(d + .075, p.z - .25, .040, .03), 16) ADD(push(star2(s - float2(-.20, 0), .28, .5) - .045, p.z - .29, .045, .035), 15) for (int j = -1; j < 2; j++) ADD(egg(float3(s - float2(.48, .22 * j), p.z - .29), float3(.050, .070, .03)), 12) } }
""", ""),
    # A torch: a cucumber to hold, a cone of waffle, the light is a slice of lemon
    "flashlight": ("""
    float3 q = float3(rot(p.xy, -.70), p.z); float y = q.y, a = atan2(q.x, q.z); ADD((length(float3(q.x, y - clamp(y, -.76, .06), q.z)) - .245 - .010 * cos(a * 12) + .008 * noise(q * 14)) * .85, 40) { float k = clamp((y - .02) / .46, 0.0, 1.0); float g = max(smoothstep(.80, .97, sin(a * 8 + y * 13)), smoothstep(.80, .97, sin(a * 8 - y * 13))); ADD((max(length(q.xz) - mix(.24, .46, k), max(-.02 - y, y - .56)) - .04 + .022 * (1 - g)) * .65, 10) ADD(cyl(q - float3(0, .60, 0), .500, .070, .05), 41) ADD(cyl(q - float3(0, .635, 0), .42, .060, .02), 42) } ADD(egg(q - float3(0, -.24, .245), float3(.085, .13, .05)), 13)
    { float3 s = q - float3(0, .30, 0); for (int i = -1; i < 2; i++) { float2 v = rot(s.xy, i * .52); ADD(rod(float3(v, s.z), float3(0, .74, 0), float3(0, .90, 0), .070), 17) } }
""", """
    if (id > 39) { float3 q = float3(rot(p.xy, -.70), p.z); float a = atan2(q.x, q.z); if (id < 40.5) m = skin(mix(lin(0x2F6E22), lin(0x7DB84A), smoothstep(.2, .9, .5 + .5 * cos(a * 12) + .35 * noise(q * float3(9, 3, 9)))), .45, .05); else if (id < 41.5) m = skin(lin(0xFFD21E), .45, .10); else { float s = abs(fract(a / 6.28318 * 9) - .5); m = wet(s > .44 ? lin(0xFFF6D2) : lin(0xFFE14A), .30); } }
"""),
    # A compass: a round biscuit with icing, the needle is strawberry and blueberry jam
    "compass": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy), a = atan2(q.y, q.x); ADD(hoop(p - float3(0, .92, 0), .14, .066), 18) ADD(push(r - .88 - .022 * cos(a * 22), q.z, .16, .09) * .85, 19) ADD(push(r - .73, q.z - .16, .050, .04), 15) for (int i = 0; i < 4; i++) { float b = i * 1.5708; ADD(egg(q - float3(sin(b) * .57, cos(b) * .57, .21), float3(.066, .066, .045)), 12) } { float2 c = rot(q.xy, .60); float w2 = (abs(c.x) - .18 * (1 - abs(c.y) / .54)) * .93; ADD(max(push(w2, q.z - .25, .055, .04), abs(c.y) - .54), c.y > 0 ? 13.0 : 24.0) } ADD(egg(q - float3(0, 0, .33), float3(.100, .100, .055)), 16)
""", ""),
    # A slice of toast between corners of licorice; a line of jam runs over it
    "scanner": ("""
    { float d = smin(box2(p.xy - float2(0, -.10), float2(.52, .58), .10), box2(p.xy - float2(0, .42), float2(.60, .24), .20), .08); ADD(push(d, p.z, .13, .06), 10) ADD(push(d + .065, p.z - .02, .125, .02), 11) for (int i = 0; i < 3; i++) if (i != 1) ADD(rod(p, float3(-.30, .34 - .30 * i, .15), float3(.30, .34 - .30 * i, .15), .042), 12) ADD(rod(p, float3(-.30, -.48, .15), float3(.06, -.48, .15), .042), 12) }
    { float2 a = abs(p.xy); float l = min(length(float2(a.x - clamp(a.x, .60, .80), a.y - .96)), length(float2(a.x - .88, a.y - clamp(a.y, .62, .88)))); float c = abs(length(max(a - float2(.80, .88), 0.0)) - .08); if (a.x > .80 && a.y > .88) l = min(l, c); ADD(length(float2(l, p.z)) - .092, 25) } ADD(rod(p, float3(-.92, .03, .24), float3(.92, .03, .24), .075) + .008 * sin(p.x * 20), 13)
""", ""),
    # A padlock: a block of cheese, the shackle is a pretzel
    "passwords": ("""
    float3 q = p + float3(0, .30, 0); { float2 a = float2(abs(q.x), q.y - .42); float t = a.y > .30 ? abs(length(float2(a.x, a.y - .30)) - .43) : abs(a.x - .43); ADD(max(length(float2(t, q.z)) - .130, .30 - q.y), 21) } { float b = push(box2(q.xy, float2(.80, .62), .14), q.z, .32, .08); float hole = min(min(length(q - float3(.56, -.34, .34)) - .13, length(q - float3(-.54, .30, .36)) - .15), min(length(q - float3(-.50, -.36, .34)) - .09, length(q - float3(.50, .36, .34)) - .08)); ADD(both(b, -hole, .04) * .9, 17) } ADD(egg(q - float3(0, .07, .32), float3(.150, .150, .05)), 12) ADD(rod(q, float3(0, .02, .325), float3(0, -.20, .325), .070), 12)
    for (int i = 0; i < 7; i++) { float t = -.9 + i * .3; float2 c = float2(sin(t), cos(t)) * .43 + float2(0, .72); ADD(box(q - float3(c, .125) - float3(.03 * ((i % 3) - 1), .03 * ((i % 2) * 2 - 1), 0), float3(.026, .026, .022), .008), 15) }
""", ""),
    # A shield of biscuit and pistachio icing, a tick of cream
    "security": ("""
    float d = shield(p.xy - float2(0, .06), 1.10) + .010 * noise(float3(p.xy * 9, 1)); ADD(push(d, p.z, .17, .09), 19) ADD(push(d + .12, p.z - .16, .065, .05), 25) { float3 s = p - float3(0, -.02, .25); ADD(min(rod(s, float3(-.30, .02, 0), float3(-.08, -.22, 0), .092), rod(s, float3(-.08, -.22, 0), float3(.33, .27, 0), .092)), 15) }
""", ""),
    # A robot of white chocolate with a face of dark chocolate, eyes of blueberry
    "assistant": ("""
    float3 q = p - float3(0, .08, 0); ADD(box(q, float3(.82, .64, .50), .24), 10) ADD(push(box2(q.xy - float2(0, -.02), float2(.62, .42), .18), q.z - .48, .065, .05), 12) ADD(egg(float3(abs(q.x) - .26, q.y - .06, q.z - .54), float3(.110, .125, .065)), 15) { float t = clamp(atan2(q.x, -(q.y - .0)), -.60, .60); ADD(length(float3(q.xy - float2(sin(t), -cos(t)) * .26, q.z - .55)) - .040, 15) } ADD(egg(float3(abs(q.x) - .88, q.yz), float3(.14, .23, .23)), 13) ADD(rod(q, float3(0, .60, 0), float3(0, .86, 0), .050), 18) ADD(egg(q - float3(0, .94, 0), float3(.145, .145, .145)), 16) ADD(box(p + float3(0, .84, 0), float3(.52, .15, .34), .08), 19)
""", ""),
    # A magnifying glass: a doughnut with pink icing, a lens of blue jelly, a stick of cinnamon
    "search": ("""
    float3 q = p - float3(-.20, .22, 0); float r = length(q.xy), a = atan2(q.y, q.x); ADD(egg(q, float3(.50, .50, .13)), 24) ADD(length(float2(r - .58, q.z)) - .190, 10) ADD(max(length(float2(r - .58, q.z)) - .212, .015 - q.z + .040 * sin(a * 7)), 22) for (int i = 0; i < 14; i++) { float b = i * .4488 + .1; float k = .58 + .085 * ((i % 3) - 1); float2 c = k * float2(cos(b), sin(b)), e = .036 * float2(cos(i * 2.1), sin(i * 2.1)); ADD(rod(q, float3(c - e, .205), float3(c + e, .205), .024), i % 4 == 0 ? 15.0 : (i % 4 == 1 ? 16.0 : (i % 4 == 2 ? 25.0 : 13.0))) } ADD(egg(q - float3(-.20, .20, .11), float3(.11, .085, .035)), 15)
    { float3 s = float3(rot(q.xy, .785), q.z); s.y = -s.y; float b = atan2(s.x, s.z); ADD((max(length(s.xz) - .145 - .014 * cos(b * 3 + 1), abs(s.y - 1.05) - .33) - .02) * .85, 18) }
""", ""),
    # An arrow of pistachio falls into a box of chocolate
    "downloads": ("""
    { float d = smin(box2(p.xy - float2(0, .48), float2(.20, .42), .07), tri2(p.xy, float2(-.38, .16), float2(.38, .16), float2(0, -.24)) - .09, .04) + .006 * noise(float3(p.xy * 9, 1)); ADD(push(d, p.z, .12, .06), 19) ADD(push(d + .055, p.z - .11, .050, .04), 25) } { float3 q = p + float3(0, .58, 0); ADD(max(box(q, float3(.94, .36, .54), .06), -box(q - float3(0, .20, 0), float3(.80, .38, .40), .04)), 12) for (int i = -2; i < 3; i++) ADD(box(q - float3(.36 * i, -.02, .54), float3(.135, .24, .035), .03), 12) ADD(egg(q - float3(0, -.02, .58), float3(.10, .10, .05)), 13) }
""", ""),
    # Candyfloss as a cloud, an arrow of cream
    "cloud": ("""
    { float3 q = (p - float3(0, .06, 0)) / 1.08; float n2 = fbm(q * 5) * .07 + noise(q * 22) * .012; ADD((puffs(q) + n2) * .75, 40) } { float3 s = p - float3(-.10, .0, .60); ADD(min(min(rod(s, float3(0, -.24, 0), float3(0, .24, 0), .080), rod(s, float3(0, .24, 0), float3(-.19, .06, 0), .080)), rod(s, float3(0, .24, 0), float3(.19, .06, 0), .080)), 12) } ADD(rod(p, float3(.10, -.30, -.05), float3(.16, -.98, -.05), .055), 15)
""", "if (id > 39) { m = skin(mix(lin(0xF9A9CC), lin(0xFFD3E4), smoothstep(-.3, .4, fbm(p * 5))), .0, .12); m.sheen = lin(0xFFC0DA) * .5; }\n"),
    # Two people of gingerbread
    "people": ("""
    for (int i = 0; i < 2; i++) { float3 q = (p - (i ? float3(-.32, -.06, .16) : float3(.42, .16, -.14))) / (i ? 1.0 : .88); float2 a = float2(abs(q.x), q.y); float d = length(q.xy - float2(0, .52)) - .34; d = smin(d, length(float2(a.x - clamp(a.x, 0.0, .40), q.y - .06 + .10 * a.x)) - .165, .10); d = smin(d, box2(q.xy - float2(0, -.18), float2(.22, .28), .15), .10); { float2 s = a - float2(.13, -.36), e = float2(.17, -.42); float t = clamp(dot(s, e) / dot(e, e), 0.0, 1.0); d = smin(d, length(s - e * t) - .165, .06); } ADD(push(d, q.z, .125, .08) * .85, 19) ADD(egg(float3(a.x - .12, q.y - .58, q.z - .125), float3(.040, .050, .035)), 12) { float t = clamp(atan2(q.x, -(q.y - .54)), -.75, .75); ADD(length(float3(q.xy - float2(0, .54) - float2(sin(t), -cos(t)) * .17, q.z - .13)) - .028, 15) } for (int j = 0; j < 2; j++) ADD(egg(q - float3(0, .06 - .22 * j, .13), float3(.060, .060, .045)), i ? 13.0 : 25.0) }
""", ""),
    # Mint in a cup of biscuit, chocolate is the soil
    "plants": ("""
    { float3 q = p + float3(0, .60, 0); float a = atan2(q.z, q.x); float k = clamp((q.y + .36) / .72, 0.0, 1.0); float r = length(q.xz) - mix(.36, .52, k) - .016 * cos(a * 24); ADD((max(r, abs(q.y) - .34) - .04) * .7, 22) ADD(egg(q - float3(0, .32, 0), float3(.50, .13, .50)) + .035 * noise(q * 11), 12) } { float3 q = p + float3(0, .24, 0); ADD(rod(q, float3(0, 0, 0), float3(0, .72, 0), .040), 14) for (int i = 0; i < 7; i++) { bool top = i == 6; float y0 = i < 2 ? .16 : (i < 4 ? .42 : .64); float t = top ? 0.0 : (i % 2 ? -1.0 : 1.0) * (i < 2 ? 1.15 : (i < 4 ? .95 : .72)); float L = top ? .50 : (i < 2 ? .72 : (i < 4 ? .66 : .50)); float3 s = float3(rot(q.xy - float2(0, y0), t), q.z - .05 - .03 * (i % 3)); float wide = L * .27 + .014 * sin(s.y * 34); ADD((egg(s - float3(0, L * .5, .05 * sin(s.y * 5)), float3(wide, L * .52, .060)) - .010 * cos(s.x * 40 - 3 * s.y)) * .6, i % 3 == 1 ? 25.0 : 14.0) } }
""", ""),
    # A croissant is the moon, two stars of biscuit
    "sleep": ("""
    float2 q = p.xy - float2(.08, 0); float t = atan2(q.y, -q.x); float lim = 1.62; float tc = clamp(t, -lim, lim); float2 c = float2(-cos(tc), sin(tc)) * .62; float k = abs(tc) / lim; float seg = abs(tc) / .47; float f = fract(seg + .5) - .5; float R = mix(.375, .09, pow(k, 1.35)) * (1 - .10 * smoothstep(.25, .5, abs(f))) ; float d = length(float3(q - c, p.z)) - R; float ridge = .014 * sin(atan2(length(q) - .62, p.z) * 3 + t * 9); ADD((d + ridge) * .62, 40)
    { float2 s = p.xy - float2(.40, .22); ADD(push(star2(s, .27, .5) - .07, p.z, .10, .06), 19) ADD(push(star2(s, .20, .5) - .045, p.z - .10, .040, .03), 16) } { float2 s = p.xy - float2(.52, -.34); ADD(push(star2(s, .16, .5) - .055, p.z, .09, .05), 19) ADD(push(star2(s, .11, .5) - .035, p.z - .09, .035, .025), 15) }
""", "if (id > 39) { float2 q = p.xy - float2(.08, 0); float t = atan2(q.y, -q.x); float f = abs(fract(abs(t) / .47 + .5) - .5); float lay = noise(float3(t * 26, (length(q) - .62) * 7, p.z * 7)); m = skin(mix(lin(0xE9A345), lin(0x9A4E18), smoothstep(.10, .42, f + .10 * lay)) * (1 + .16 * lay), .55, .05); m.coatrough = .22; }\n"),
    # Macarons, one on the other, like calm stones; a leaf of mint
    "calm": ("""
    for (int i = 0; i < 3; i++) { float R = i == 0 ? .80 : (i == 1 ? .66 : .52); float3 q = p - float3(i == 1 ? .06 : (i == 2 ? -.02 : 0.0), i == 0 ? -.66 : (i == 1 ? -.13 : .34), 0); float r = length(q.xz), hh = i == 0 ? .30 : (i == 1 ? .27 : .24); float id = i == 0 ? 22.0 : (i == 1 ? 25.0 : 15.0); float s = abs(q.y) - .085; ADD(max(egg(float3(q.x, s, q.z), float3(R, hh - .07, R)), -s), id) float a = atan2(q.z, q.x); ADD((length(float2(max(r - R + .035, 0.0), abs(q.y) - .085)) - .045 - .014 * noise(float3(a * R * 24, q.y * 20, i))) * .7, id) ADD(cyl(q, R - .05, .070, .03), i == 0 ? 13.0 : (i == 1 ? 12.0 : 16.0)) }
    { float3 s = p - float3(-.02, .56, .02); ADD(leaf(s, -.62, .22, .11) * .85, 14) ADD(leaf(s - float3(0, 0, .02), .55, .26, .12) * .85, 14) }
""", ""),
    # An orange with seams of chocolate is a basketball
    "sports": ("""
    float3 q = float3(rot(p.xy, .32), p.z); q = float3(rot(q.xz, .42), q.y).xzy; float l = min(min(abs(q.x), abs(q.y)), abs(length(q.xy - float2(sign(q.x) * 1.16, 0)) - .74)); float pore = smoothstep(.20, .0, cells(q * 15).x); ADD((length(p) - .93 + .010 * pore) * .85, 40) ADD(max(length(p) - .945, l - .034), 12) { float3 s = p - float3(.05, .92, 0); ADD(cyl(s, .055, .06, .02), 18) ADD(leaf(s - float3(.02, .02, .02), -.95, .26, .12) * .85, 14) }
""", "if (id > 39) m = skin(lin(0xFF8410) * (1 + .10 * noise(p * 34)), .5, .10);\n"),
    # A briefcase of gingerbread with a lid of chocolate
    "work": ("""
    float3 q = p + float3(0, .16, 0); { float b = box2(q.xy - float2(0, .72), float2(.34, .24), .16); ADD(max(length(float2(b, q.z)) - .095, .58 - q.y), 21) } float d = box2(q.xy, float2(1.0, .68), .16); ADD(push(d, q.z, .32, .10) + .008 * noise(q * 9), 19) ADD(max(push(d - .024, q.z, .345, .10), -.02 - q.y + .12 * q.x * q.x + .030 * sin(q.x * 9)), 12) for (int i = -1; i < 2; i += 2) ADD(push(box2(q.xy - float2(.50 * i, .04), float2(.120, .165), .06), q.z - .35, .055, .045), 16) ADD(push(heart2((q.xy - float2(0, -.52)) / .34) * .34, q.z - .32, .050, .04), 15)
""", ""),
    # A cake as a present, a ribbon of raspberry
    "gifts": ("""
    ADD(box(p - float3(0, -.42, 0), float3(.74, .50, .58), .07), 11) ADD(max(box(p - float3(0, -.42, 0), float3(.750, .50, .590), .07), abs(p.y + .46) - .055), 13) ADD(box(p - float3(0, .12, 0), float3(.86, .17, .68), .10) + .0, 26) { float drip = p.y + .10 + .06 * sin(p.x * 11) + .06 * sin(p.z * 11); ADD(max(box(p - float3(0, -.20, 0), float3(.785, .30, .625), .07), -drip) * .7, 26) } ADD(box(p - float3(0, -.42, 0), float3(.16, .515, .640), .05), 13) ADD(box(p - float3(0, -.42, 0), float3(.800, .515, .15), .05), 13) ADD(box(p - float3(0, .12, 0), float3(.17, .186, .700), .05), 13) ADD(box(p - float3(0, .12, 0), float3(.880, .186, .16), .05), 13)
    { float3 q = float3(abs(p.x), p.y - .34, p.z); float2 v = rot(q.xy - float2(.34, .22), .95); float l = length(v * float2(1.6, 1)) - .30; ADD(length(float2(l, q.z)) * .75 - .090, 13) } ADD(egg(p - float3(0, .42, .02), float3(.17, .15, .17)), 16)
""", ""),
    # A clipboard: chocolate board, a sheet of icing, ticks
    "tasks": ("""
    float3 q = p + float3(0, .06, 0); ADD(push(box2(q.xy, float2(.80, .94), .12), q.z, .13, .06), 12) ADD(push(box2(q.xy - float2(0, -.06), float2(.65, .77), .07) + .006 * noise(float3(q.xy * 8, 2)), q.z - .13, .050, .035), 15) ADD(push(box2(q.xy - float2(0, .86), float2(.36, .15), .08), q.z - .14, .10, .06), 19) ADD(hoop(q - float3(0, 1.0, .12), .10, .060), 19)
    for (int i = 0; i < 3; i++) { float y = .40 - .41 * i; ADD(push(box2(q.xy - float2(-.36, y), float2(.14, .14), .05), q.z - .18, .045, .035), i < 2 ? 25.0 : 16.0) if (i < 2) { float3 s = q - float3(-.36, y, .230); ADD(min(rod(s, float3(-.065, 0, 0), float3(-.015, -.050, 0), .028), rod(s, float3(-.015, -.050, 0), float3(.070, .055, 0), .028)), 15) } ADD(rod(q, float3(-.06, y, .185), float3(.44, y, .185), .046), 12) }
""", ""),
    # A call with others: a screen of chocolate, two figures of biscuit before jelly
    "meetings": ("""
    float3 q = p - float3(0, .10, 0); ADD(push(box2(q.xy, float2(1.0, .72), .12), q.z, .13, .06), 12) for (int i = 0; i < 2; i++) { float x = i ? .44 : -.44; ADD(push(box2(q.xy - float2(x, 0), float2(.40, .56), .08), q.z - .13, .040, .03), i ? 16.0 : 24.0) ADD(egg(q - float3(x, .17, .17), float3(.170, .175, .090)), i ? 19.0 : 15.0) float b = both(length((q.xy - float2(x, -.42)) * float2(.88, 1)) - .31, -q.y - .47, .06); ADD(push(b, q.z - .17, .075, .06), i ? 19.0 : 15.0) } ADD(box(p + float3(0, .74, 0), float3(.12, .14, .09), .04), 18) ADD(cyl(p + float3(0, .92, 0), .48, .075, .05) + .008 * noise(p * 9), 19)
""", ""),
}
