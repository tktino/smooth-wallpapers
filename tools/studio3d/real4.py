"""Real things, fourth part."""

HEAD = """
static float3 keyed(float3 p, int k) { float3 q = p - float3(-.10, .50, k == 0 ? .05 : -.07); return float3(rot(q.xy, k == 0 ? .42 : -.30), q.z); }
static float3 lying(float3 p) { float3 q = float3(rot(p.xy, .42), p.z); return float3(rot(q.xz, .95).x, q.y, rot(q.xz, .95).y); }
static float ticket(float2 s) { float o = box2(s, float2(.78, .37), .04); o = max(o, -(length(float2(abs(s.x) - .78, s.y)) - .105)); return max(o, -(length(float2(abs(s.x - .40) , fract(s.y / .074 + .5) * .074 - .037)) - .0135)); }
"""

REAL = {
    # A glass jar with five brushes, paint on them
    "Drawing": ("""
    float3 q = p + float3(0, .46, 0); float r = length(q.xz);
    ADD(both(abs(r - .385 + .05 * smoothstep(.30, .42, q.y)) - .016, abs(q.y) - .46, .015) * .85, 20) ADD(length(float2(r - .345, q.y - .455)) - .028, 20) ADD(cyl(q + float3(0, .44, 0), .385, .035, .02), 20) ADD(cyl(q + float3(0, .20, 0), .350, .19, .01), 21)
    for (int i = 0; i < 5; i++) { float t = float(i) - 2; float3 a = float3(-.13 * t, -.38, .10 * sin(t * 2.1)), b = float3(.24 * t, .66 + .10 * cos(t * 2.3), .13 * cos(t * 1.7)); float3 d = normalize(b - a); float3 e = q - b; float y = dot(e, d); float s = length(e - d * y);
      ADD(rod(q, a, b, .026 + .014 * smoothstep(-.7, -.15, y)) * .95, 10 + i) ADD(max(s - .046 - .006 * smoothstep(-.02, .1, y), abs(y - .055) - .075), 15) ADD(max(s - .060 * sqrt(max(.02, 1 - pow(max(.0, (y - .19) / .20), 2.0))) - .003 * sin(y * 40), abs(y - .24) - .135) * .75, 10 + i) }
""", """
    if (id > 20.5) m = glassy(float3(.60, .86, .96)); else if (id > 19.5) m = glassy(float3(.94, .98, .97)); else if (id > 14.5) m = steel(lin(0xDCDCD8), .12); else { int k = int(id + .5) - 10; uint c = k == 0 ? 0xB3170F : k == 1 ? 0xE09A06 : k == 2 ? 0x0D5FA8 : k == 3 ? 0x2F8A3A : 0x6A2690; m = lacquer(lin(c), .10); if (p.y > .30) { m.coat = .8; m.coatrough = .22; m.bs = 40; m.bh = .002; } }
"""),
    # A copper pot with its lid, brass handles with rivets
    "Recipes": ("""
    float3 q = p + float3(0, .12, 0); float r = length(q.xz);
    ADD(both(r - .66 - .02 * q.y, abs(q.y + .24) - .36, .07) * .95, 10) ADD(length(float2(r - .668, q.y - .115)) - .026, 10)
    ADD(both(length(q - float3(0, -.62, 0)) - 1.02, .135 - q.y, .02), 11) ADD(length(float2(r - .655, q.y - .155)) - .022, 11)
    ADD(smin(cyl(q - float3(0, .42, 0), .060, .07, .02), egg(q - float3(0, .515, 0), float3(.135, .065, .135)), .04), 12)
    { float3 e = float3(abs(q.x) - .70, q.y + .10, q.z); float t = min(seg2(float2(e.x, abs(e.z)), float2(-.02, .20), float2(.15, .20)), seg2(float2(e.x, abs(e.z)), float2(.15, .0), float2(.15, .20))); ADD(smin(length(float2(t, e.y)) - .036, 1.0, .01), 12) ADD(box(float3(e.x + .035, e.y, abs(e.z) - .20), float3(.030, .085, .060), .02), 12) ADD(length(float3(e.x - .002, abs(e.y) - .048, abs(e.z) - .20)) - .022, 13) }
""", """
    float3 q = p + float3(0, .12, 0);
    if (id < 11.5) { m = steel(lin(0xD8703C) * (1 + .10 * noise(p * 3)), .15); float ham = cells(float3(atan2(q.z, q.x) * 5, q.y * 9, 1)).x; m.bs = 9; m.bh = .0030; m.rough = .13 + .06 * ham; m.glow = lin(0xD8703C) * .10; } else if (id < 12.5) { m = steel(lin(0xE8B650), .10); m.glow = lin(0xE8B650) * .06; } else m = steel(lin(0xF0D090), .12);
"""),
    # A cup of espresso: yellow glaze outside, white inside, foam, a steel spoon on the saucer
    "Coffee": ("""
    float3 q = tip(p + float3(.04, .20, 0), .36); float r = length(q.xz);
    { float y = .10 * smoothstep(.30, .80, r); ADD(max(abs(q.y + .30 - y) - .022, r - .80) * .85, 10) ADD(length(float2(r - .795, q.y + .200)) - .024, 10) ADD(cyl(q + float3(0, .34, 0), .34, .03, .015), 10) }
    { float w_ = .30 + .20 * smoothstep(-.30, .10, q.y) + .03 * smoothstep(.1, .5, q.y); float wall = abs(r - w_ + .02) - .022; float d = both(wall, abs(q.y - .13) - .40, .02); d = min(d, max(r - w_, abs(q.y + .24) - .03)); ADD(d * .80, 11) ADD(length(float2(r - .508, q.y - .53)) - .022, 11) ADD(cyl(q - float3(0, .36, 0), .492, .012, .004), 12) }
    { float2 e = float2(q.x - .50, q.y - .16); float t = abs(length(e / float2(1, 1.05)) - .20); ADD(max(length(float2(t, q.z)) - .046, .47 - q.x + .06 * q.y) * .9, 11) }
    { float3 s = q - float3(-.08, -.165, .66); s = float3(rot(s.xz, .30).x, s.y, rot(s.xz, .30).y); ADD(smin(rod(s, float3(-.10, .0, 0), float3(.54, .05, 0), .022), egg(s - float3(-.22, .0, 0), float3(.155, .030, .095)), .04) * .9, 13) }
""", """
    float3 q = tip(p + float3(.04, .20, 0), .36); float r = length(q.xz);
    if (id < 10.5) { m = china(lin(0xE09E0A)); if (r < .40 || abs(r - .66) < .010) m.col = float3(.74, .72, .67); } else if (id < 11.5) { m = china(lin(0xE09E0A)); if ((r < .478 + .04 * smoothstep(.1, .5, q.y) && q.y > -.15 && q.x < .46) || q.y > .532) m.col = float3(.76, .74, .69); }
    else if (id < 12.5) { float s = atan2(q.z, q.x) + 5.5 * r; float foam = .5 + .5 * sin(s * 2 + 1.6 * noise(q * 6)); float edge = smoothstep(.36, .48, r + .03 * noise(q * 9)); m.col = mix(lin(0x3A1A08), lin(0xC98A4A), clamp(edge + .75 * smoothstep(.60, .95, foam) * smoothstep(.02, .2, r), 0.0, 1.0)); m.coat = .7; m.coatrough = .12; if (cells(q * 26).x < .16 && edge > .2) m.col = m.col * .75; } else m = steel(lin(0xE4E4E2), .09);
"""),
    # Two paper tickets as a fan, notched, with a row of holes
    "Tickets": ("""
    { float3 q = p - float3(.05, .22, -.09); q = float3(rot(q.xy, .52), q.z); ADD(push(ticket(q.xy), q.z - .03 * q.x * q.x, .017, .006) * .85, 10) }
    { float3 q = p - float3(-.02, -.16, .06); q = float3(rot(q.xy, .06), q.z); ADD(push(ticket(q.xy), q.z - .05 * q.x * q.x, .017, .006) * .85, 11) }
""", """
    float3 q = id < 10.5 ? p - float3(.05, .22, -.09) : p - float3(-.02, -.16, .06); float2 s = rot(q.xy, id < 10.5 ? .52 : .06); uint a = id < 10.5 ? 0x1C6FA0 : 0xD2381E, b = 0xF2E2BC; m = paper(p, a); m.coat = .15; m.coatrough = .5;
    float o = box2(s - float2(-.17, 0), float2(.48, .275), .05); if (abs(o) < .009 || abs(o + .030) < .004) m.col = lin(b); if (star2(s - float2(-.17, 0), .165, .45) < 0) m.col = lin(0xF0B83A); if (star2(s - float2(-.47, 0), .055, .45) < 0 || star2(s - float2(.13, 0), .055, .45) < 0) m.col = lin(b);
    if (s.x > .47 && s.x < .64 && abs(s.y) < .27) { float n_ = noise(float3(floor(s.y * 62), 3, 1)); if (n_ > -.12) m.col = lin(b); }
"""),
    # A flashlight, lying, ribbed aluminum, its lamp on
    "Flashlight": ("""
    float3 q = lying(p) - float3(-.06, 0, 0); float r = length(q.yz), a = atan2(q.z, q.y);
    ADD(cyl((q - float3(-.36, 0, 0)).yxz, .185, .50, .02), 10) { float2 g = float2(a * 24 / 6.28319, q.x / .050); float kn = min(abs(fract(g.x + g.y * .5) - .5), abs(fract(g.x - g.y * .5) - .5)); ADD((cyl((q - float3(-.40, 0, 0)).yxz, .200, .30, .01) - .010 * smoothstep(.06, .22, kn)) * .8, 11) }
    ADD(cyl((q - float3(-.88, 0, 0)).yxz, .205, .055, .02), 12) ADD(cyl((q - float3(-.955, 0, 0)).yxz, .11, .03, .015), 13)
    { float R = .19 + .19 * smoothstep(.12, .50, q.x); float d = both(r - R, abs(q.x - .44) - .34, .02); d = max(d, -max(r - .325, .70 - q.x)); ADD(d * .8, 10) ADD(length(float2(r - .375, q.x - .70)) - .030, 12) ADD(length(float2(r - .385, q.x - .58)) - .018, 12) }
    ADD(cyl((q - float3(.70, 0, 0)).yxz, .335, .012, .004), 14) ADD(box(q - float3(-.02, .195, .0), float3(.075, .035, .045), .02), 15)
""", """
    float3 q = lying(p) - float3(-.06, 0, 0); float r = length(q.yz);
    if (id < 10.5) { m = lacquer(lin(0x9E1810), .16); m.coat = .8; } else if (id < 11.5) m = rubber(0x1C1E22); else if (id < 12.5) m = steel(lin(0xDEDEDA), .10); else if (id < 13.5) m = rubber(0x141517);
    else if (id < 14.5) { m = black(.02); float ring_ = .5 + .5 * sin(r * 78); m.glow = mix(lin(0xFFF6DC) * 2.4, lin(0xFFD070) * (.75 + .30 * ring_), smoothstep(.06, .22, r)); } else m = lacquer(lin(0xE09A06), .10);
"""),
    # A pocket compass: brass, its lid open, an enamel rose, a blued needle
    "Compass": ("""
    float3 q = tip(p - float3(-.04, -.22, .10), .34); q = float3(q.x, q.y, q.z); float r = length(q.xy);
    { float d = max(disc(q, .70, .15, .05), -disc(q - float3(0, 0, .13), .60, .09, .01)); ADD(d, 10) ADD(disc(q - float3(0, 0, .045), .61, .010, .003), 11) ADD(max(abs(r - .600) - .014, abs(q.z - .10) - .040), 12) }
    { float2 e = rot(q.xy, .60); float n2 = max(abs(e.x) - .075 * (1 - abs(e.y) / .47), abs(e.y) - .47) * .85; ADD(push(n2, q.z - .115, .012, .004), e.y > 0 ? 13 : 14) } ADD(disc(q - float3(0, 0, .13), .052, .022, .012), 10)
    { float3 c = q - float3(0, .70, -.02); c = float3(c.x, tip(c, -1.15).y, tip(c, -1.15).z); float3 l = c - float3(0, .68, 0); ADD(both(disc(l, .69, .055, .035), -disc(l - float3(0, 0, .075), .625, .070, .02), .01), 10) ADD(cyl((q - float3(0, .715, -.02)).yxz, .055, .17, .015), 10) }
    ADD(wire(abs(length(q.xy - float2(0, -.86)) - .115), q.z, .028), 10) ADD(cyl(q - float3(0, -.72, 0), .062, .045, .015), 10)
""", """
    float3 q = tip(p - float3(-.04, -.22, .10), .34); float r = length(q.xy), a = atan2(q.x, q.y);
    if (id < 10.5) { m = steel(lin(0xE2AE4A), .13); m.glow = lin(0xE2AE4A) * .07; } else if (id < 11.5) { m = enamel(float3(.76, .73, .64)); m.coatrough = .05; float s = .785398, k = round(a / s), e = a - k * s; bool big = fmod(k + 8, 2) < .5; float L = big ? .40 : .26; float2 g = float2(sin(e), cos(e)) * r; float wide = (big ? .105 : .08); float t = g.y / L; float side = t < .28 ? t / .28 : (1 - t) / .72; if (t < 1 && abs(g.x) < wide * side) m.col = g.x > 0 ? lin(big ? 0xA51A12 : 0x123A6A) : lin(big ? 0xE46A4A : 0x5A8FC0); if (abs(r - .43) < .004 || abs(r - .56) < .004) m.col = float3(.06); float d = abs(fract(a * 72 / 6.28319 + .5) - .5) / 72 * 6.28319 * r; if (r > .50 && r < .56 && d < .0045) m.col = float3(.06); float d2 = abs(fract(a * 12 / 6.28319 + .5) - .5) / 12 * 6.28319 * r; if (r > .455 && r < .56 && d2 < .008) m.col = float3(.06); }
    else if (id < 12.5) m = steel(lin(0xE2AE4A), .10); else if (id < 13.5) m = steel(lin(0x1A3E9A), .12); else m = steel(lin(0xE6E6E4), .10);
"""),
    # A flat scanner, the lid half open, a line of light under the glass
    "Scanner": ("""
    float3 q = tip(p + float3(0, .28, 0), .46);
    ADD(max(box(q, float3(.92, .13, .66), .05), -box(q - float3(-.04, .13, .02), float3(.76, .020, .52), .01)), 10) ADD(box(q - float3(-.04, .105, .02), float3(.765, .010, .525), .004), 11)
    { float3 l = q - float3(0, .15, -.63); l = float3(l.x, cos(1.02) * l.y + sin(1.02) * l.z * -1.0 * -1.0 * 0.0 + 0.0, l.z); float3 e = q - float3(0, .17, -.62); float c = cos(.92), s = sin(.92); float3 g = float3(e.x, c * e.y - s * e.z, s * e.y + c * e.z); (void) l; ADD(box(g - float3(0, .02, .62), float3(.91, .045, .63), .04), 12) ADD(box(g - float3(-.04, -.030, .62), float3(.76, .012, .52), .01), 13) }
    { float3 s = q - float3(-.10, .125, .06); s = float3(rot(s.xz, .10).x, s.y, rot(s.xz, .10).y); ADD(box(s - float3(.0, .012, .16), float3(.50, .005, .40), .003), 14) }
    for (int i = 0; i < 3; i++) ADD(cyl(q - float3(.80, .135, .46 - .13 * float(i)), .040, .012, .006), 15 + min(i, 1))
""", """
    float3 q = tip(p + float3(0, .28, 0), .46);
    if (id < 10.5) { m = lacquer(lin(0x2A3038), .22); m.coat = .6; } else if (id < 11.5) { m = black(.012); float x = q.x + .52; m.glow = lin(0x8CF0FF) * (2.6 * exp(-x * x * 1600) + .35 * exp(-x * x * 46)) + float3(.010, .016, .020); } else if (id < 12.5) { m = lacquer(lin(0xD8DAD8), .20); m.coat = .6; } else if (id < 13.5) m = rubber(0xE8E8E4);
    else if (id < 14.5) { float2 s = rot((q - float3(-.10, .125, .06)).xz, .10); m = paper(p, 0xF2EEE2); if (s.y > .18 && abs(s.x) < .40) { if (fract(s.y * 21) < .45) m.col = m.col * .45; } if (s.y < .12 && abs(s.x) < .40) m.col = lin(s.x < -.02 ? 0xE07A20 : 0x2C86A8); m.glow = lin(0x8CF0FF) * .30 * exp(-(q.x + .52) * (q.x + .52) * 60); } else if (id < 15.5) m = lit(0x4CE07A); else m = steel(lin(0xDCDCD8), .12);
"""),
    # Two old keys on a steel ring, one of brass, one of iron
    "Passwords": ("""
    ADD(wire(abs(length(p.xy - float2(-.10, .66)) - .23), p.z + .01, .026), 12)
    for (int k = 0; k < 2; k++) { float3 q = keyed(p, k); float3 c = q - float3(0, -.10, 0); float bow_ = k == 0 ? wire(abs(length(float2(abs(c.x) - .095, c.y + .02)) - .125), c.z, .040) : wire(abs(length(c.xy / float2(1.0, .82)) - .195), c.z, .042); if (k == 0) bow_ = min(bow_, wire(abs(length(c.xy - float2(0, .125)) - .105), c.z, .038));
      float d = smin(bow_, rod(q, float3(0, -.30, 0), float3(0, -1.12, 0), .050), .03); d = min(d, cyl(q - float3(0, -.36, 0), .085, .022, .012)); d = min(d, cyl(q - float3(0, -.43, 0), .072, .016, .010)); d = min(d, cyl(q - float3(0, -.82, 0), .070, .016, .010));
      float2 b = q.xy - float2(.16, -1.00); float bit_ = box2(b, float2(.145, .125), .012); bit_ = max(bit_, -box2(b - float2(.12, k == 0 ? .0 : .055), float2(.060, .024), 0)); bit_ = max(bit_, -box2(b - float2(k == 0 ? .0 : .02, k == 0 ? -.12 : -.10), float2(.024, .055), 0)); bit_ = max(bit_, -box2(b - float2(k == 0 ? .02 : -.03, .13), float2(.022, .045), 0)); ADD(min(d, push(bit_, q.z, .034, .008)) * .9, 10 + k) }
""", """
    if (id < 10.5) { m = steel(lin(0xE2AC44), .15); m.glow = lin(0xE2AC44) * .07; m.bs = 12; m.bh = .0012; } else if (id < 11.5) { m = steel(lin(0x565C66), .30); m.bs = 16; m.bh = .0040; m.glow = float3(.012, .014, .018); } else m = steel(lin(0xE2E2E0), .08);
"""),
    # A small safe of steel, hammered gray green, its door closed: a dial and a lever
    "Security": ("""
    float3 q = p - float3(0, .04, 0);
    ADD(box(q, float3(.78, .84, .56), .07), 10) ADD(push(abs(box2(q.xy, float2(.655, .715), .05)) - .012, q.z - .560, .012, .004), 14) ADD(push(box2(q.xy, float2(.635, .695), .04), q.z - .575, .030, .015), 11)
    ADD(cyl(float3(q.x - .69, abs(q.y) - .42, q.z - .58), .045, .115, .015), 12)
    { float3 d = q - float3(-.14, .24, .615); ADD(disc(d, .245, .022, .012), 12) ADD(disc(d - float3(0, 0, .035), .205 + .006 * cos(atan2(d.y, d.x) * 40), .030, .010) * .8, 13) ADD(disc(d - float3(0, 0, .085), .085 + .005 * cos(atan2(d.y, d.x) * 20), .040, .015) * .85, 12) }
    { float3 l = q - float3(-.14, -.30, .62); ADD(disc(l, .120, .035, .015), 12) ADD(disc(l - float3(0, 0, .05), .070, .055, .02), 12) float3 e = float3(rot(l.xy, -.55), l.z - .085); ADD(rod(e, float3(0, 0, 0), float3(.40, 0, .02), .036), 12) ADD(length(e - float3(.43, 0, .02)) - .066, 15) }
    ADD(box(float3(abs(q.x) - .58, q.y + .89, abs(q.z) - .38), float3(.12, .065, .12), .03), 13) for (int i = 0; i < 1; i++) ADD(length(float3(abs(q.x + .0) - .57, abs(q.y) - .63, (q.z - .605) * 1.5)) - .030, 12)
""", """
    float3 q = p - float3(0, .04, 0);
    if (id < 11.5) { m = lacquer(lin(id < 10.5 ? 0x4C6A62 : 0x5C7C72), .14); m.bs = 15; m.bh = .0060; m.coat = .8; } else if (id < 12.5) m = steel(lin(0xDEDEDA), .11); else if (id < 13.5) { m = black(.16); float2 d = q.xy - float2(-.14, .24); float r = length(d), a = atan2(d.x, d.y); float t = abs(fract(a * 50 / 6.28319 + .5) - .5) / 50 * 6.28319 * r; if (q.z > .60 && r > .165 && r < .195 && t < .0032) m.col = float3(.8); float t2 = abs(fract(a * 10 / 6.28319 + .5) - .5) / 10 * 6.28319 * r; if (q.z > .60 && r > .13 && r < .195 && t2 < .006) m.col = float3(.8); } else if (id < 14.5) m = black(.4); else m = lacquer(lin(0xB3150E), .06);
"""),
    # A tin robot with a key in its side, our own design
    "Assistant": ("""
    float3 q = p - float3(0, .02, 0); float ax = abs(q.x);
    ADD(box(q - float3(0, .52, 0), float3(.36, .26, .28), .06), 10) ADD(cyl(q - float3(0, .235, 0), .14, .05, .01), 12) ADD(box(q - float3(0, -.12, 0), float3(.46, .33, .32), .05), 11)
    { float3 e = float3(ax - .155, q.y - .57, q.z - .29); ADD(disc(e, .105, .030, .015), 12) ADD(egg(e - float3(0, 0, .02), float3(.080, .080, .035)), 13) ADD(cyl((float3(ax - .39, q.y - .54, q.z)).yxz, .095, .045, .015), 12) }
    ADD(push(max(box2(q.xy - float2(0, .375), float2(.20, .055), .02), .008 - abs(abs(fract(q.x / .066) - .5) - .5) * .066), q.z - .285, .012, .004), 12)
    ADD(rod(q, float3(0, .78, 0), float3(0, .92, 0), .020), 12) ADD(length(q - float3(0, .96, 0)) - .062, 14)
    { float3 g = q - float3(-.13, -.02, .33); ADD(disc(g, .165, .025, .012), 12) ADD(disc(g - float3(0, 0, .015), .138, .015, .004), 15) } for (int i = 0; i < 3; i++) ADD(egg(q - float3(.24, .10 - .125 * float(i), .33), float3(.050, .050, .035)), 14 + (i == 1 ? 2 : i == 2 ? 3 : 0)) ADD(box(q - float3(0, -.30, .325), float3(.36, .055, .012), .01), 10)
    { float3 a = float3(ax - .54, q.y - .08, q.z); ADD(length(a) - .095, 12) float3 s = float3(.05, -.02, 0), t = float3(.10, -.28, .10); ADD(rod(a, s, t, .062), 10) ADD(rod(a, t, float3(.09, -.40, .22), .055), 12) float3 c = a - float3(.09, -.46, .28); ADD(max(abs(length(c.yz) - .085) - .024, max(abs(c.x) - .045, .03 - c.y * -1.0 - .09)), 14) }
    { float3 l = float3(ax - .21, q.y + .62, q.z); ADD(cyl(l, .115, .20, .01), 10) ADD(max(length(float2(length(l.xz) - .115, fract(l.y / .10) * .10 - .05)) - .016, abs(l.y) - .19), 12) ADD(box(l - float3(.01, -.26, .06), float3(.165, .075, .23), .04), 11) }
    { float3 k = q - float3(.50, -.22, -.12); (void) k; }
""", """
    if (id < 10.5) { m = lacquer(lin(0x1A8A8C), .10); } else if (id < 11.5) m = lacquer(lin(0xC2281A), .10); else if (id < 12.5) m = steel(lin(0xDEDEDA), .12); else if (id < 13.5) { m = black(.02); m.glow = lin(0xFFC24A) * 1.1; } else if (id < 14.5) m = lacquer(lin(0xE2A408), .08);
    else if (id < 15.5) { m = enamel(float3(.76, .73, .64)); m.coatrough = .04; float2 g = p.xy - float2(-.13, .0); float a = atan2(g.x, g.y); float r = length(g); if (r > .085 && r < .115 && abs(a) < 1.9) { m.col = lin(a > .9 ? 0xC2281A : 0x2F8A3A); } if (seg2(g, float2(0), float2(.055, .075)) < .009 || r < .018) m.col = float3(.03); } else if (id < 16.5) m = lacquer(lin(0x2F8A3A), .08); else m = lacquer(lin(0x1C5AA6), .08);
"""),
    # A magnifying glass: a brass ring, a handle of ebony, a true lens
    "Search": ("""
    float3 q = p - float3(-.20, .22, 0); float r = length(q.xy);
    ADD(max(abs(r - .605) - .040, abs(q.z) - .070) - .012, 10) ADD(length(float2(r - .650, abs(q.z) - .045)) - .022, 10)
    { float d = both(length(q - float3(0, 0, -1.38)) - 1.50, length(q - float3(0, 0, 1.38)) - 1.50, .005); ADD(max(d, r - .585), 20) }
    { float3 e = float3(rot(q.xy, -.785), q.z); ADD(cyl((e - float3(.72, 0, 0)).yxz, .062, .085, .015), 10) ADD(cyl((e - float3(.80, 0, 0)).yxz, .090, .030, .015), 10) float x = e.x - 1.14; float R = .085 + .028 * sin(x * 5.2 + 1.2); ADD(both(length(e.yz) - R, abs(x) - .32, .03) * .9, 11) ADD(egg(e - float3(1.47, 0, 0), float3(.060, .080, .080)), 10) ADD(cyl((e - float3(.845, 0, 0)).yxz, .078, .025, .01), 12) }
""", """
    if (id > 19.5) m = glassy(float3(.80, .93, .98)); else if (id < 10.5) { m = steel(lin(0xE2AE4A), .10); m.glow = lin(0xE2AE4A) * .07; } else if (id < 11.5) { m = lacquer(lin(0x7A1A12), .06); m.col = m.col * (1 + .25 * noise(float3(p.x * 9 + p.y * 9, p.x * 60 - p.y * 60, p.z * 60))); } else m = steel(lin(0xE6E6E2), .10);
"""),
    # An open parcel, a blue arrow going into it
    "Downloads": ("""
    float3 q = p + float3(0, .42, 0); float3 b = float3(rot(q.xz, .30).x, q.y, rot(q.xz, .30).y);
    { float o = max(max(abs(b.x) - .64, abs(b.z) - .52), abs(b.y) - .40); float in_ = max(max(abs(b.x) - .615, abs(b.z) - .495), -.37 - b.y); ADD(max(o, -in_) - .004, 10) }
    { float3 f = float3(abs(b.x) - .63, b.y - .40, b.z); f = float3(rot(f.xy, -.50), f.z); ADD(box(f - float3(.165, 0, 0), float3(.165, .012, .50), .006), 10) float3 g = float3(b.x, b.y - .40, b.z - .51); float2 e = rot(g.zy, -.62); ADD(box(float3(g.x, e.y, e.x - .16), float3(.61, .012, .16), .006), 10) float3 k = float3(b.x, b.y - .40, -b.z - .51); float2 l = rot(k.zy, .75); ADD(box(float3(k.x, l.y, l.x - .16), float3(.61, .012, .16), .006), 10) }
    ADD(box(b - float3(0, -.02, .526), float3(.085, .385, .004), .002), 11) ADD(box(b - float3(.40, -.20, .526), float3(.14, .10, .005), .003), 12)
    { float3 a = p - float3(0, .54, .02); float d = min(box2(a.xy - float2(0, .22), float2(.135, .30), .02), tri2(a.xy, float2(-.34, -.04), float2(.34, -.04), float2(0, -.42)) - .02); ADD(push(d, a.z, .10, .035), 13) }
""", """
    float3 q = p + float3(0, .42, 0); float3 b = float3(rot(q.xz, .30).x, q.y, rot(q.xz, .30).y);
    if (id < 10.5) { m = board(p, 0xB07E48); m.coat = .1; m.coatrough = .5; } else if (id < 11.5) { m.col = lin(0xC99A5C); m.coat = .8; m.coatrough = .12; } else if (id < 12.5) { m = paper(p, 0xF0EAD8); float2 s = (b - float3(.40, -.20, .526)).xy; if (abs(s.x) < .11 && s.y > -.075 && s.y < .02 && noise(float3(floor(s.x * 95), 2, 2)) > -.05) m.col = float3(.03); if (abs(s.x) < .11 && abs(s.y - .055) < .012) m.col = float3(.10); } else { m = lacquer(lin(0x0E58B8), .05); }
"""),
}
