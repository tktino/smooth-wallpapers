"""The other real things: made of metal, wood, leather, glass, paper and cloth. The first three and what they are made of are in crafted.py.
A thing: (shape, look). x and y from about -1 to 1, z toward us, ids from 10 on."""

HEAD = """
static float seg2(float2 p, float2 a, float2 b) { float2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
// a piece of a circle: m its middle angle, h half of its angle
static float arc2(float2 p, float2 c, float r, float m, float h) { float2 q = p - c; float t = atan2(q.y, q.x) - m; t = clamp(t - 6.28319 * round(t / 6.28319), -h, h) + m; return length(q - float2(cos(t), sin(t)) * r); }
// digits, one high and about half as wide, drawn with one stroke; the distance to its middle
static float num(float2 p, int d) { if (d == 9) { p = p * -1.0; d = 6; }
    if (d == 0) return abs((length(p / float2(.23, .42)) - 1) * .27); if (d == 1) return min(seg2(p, float2(.04, .42), float2(.04, -.42)), seg2(p, float2(-.14, .28), float2(.04, .42)));
    if (d == 2) return min(arc2(p, float2(0, .20), .22, 1.15, 1.75), min(seg2(p, float2(.18, .075), float2(-.23, -.42)), seg2(p, float2(-.23, -.42), float2(.24, -.42))));
    if (d == 3) return min(arc2(p, float2(0, .21), .20, .5, 2.1), arc2(p, float2(0, -.19), .23, -.5, 2.1));
    if (d == 4) return min(seg2(p, float2(.10, .42), float2(-.25, -.15)), min(seg2(p, float2(-.25, -.15), float2(.25, -.15)), seg2(p, float2(.10, .42), float2(.10, -.42))));
    if (d == 5) return min(seg2(p, float2(.20, .42), float2(-.17, .42)), min(seg2(p, float2(-.17, .42), float2(-.20, .03)), arc2(p, float2(-.01, -.15), .26, 0, 2.4)));
    if (d == 6) return min(abs(length(p - float2(0, -.18)) - .235), arc2(p, float2(.27, -.16), .505, 2.55, .56));
    if (d == 7) return min(seg2(p, float2(-.22, .42), float2(.24, .42)), seg2(p, float2(.24, .42), float2(-.06, -.42)));
    return min(abs(length(p - float2(0, .21)) - .19), abs(length(p - float2(0, -.20)) - .225)); }
// something that lies, tipped so that we see onto it
static float3 tip(float3 p, float a) { float c = cos(a), s = sin(a); return float3(p.x, c * p.y + s * p.z, c * p.z - s * p.y); }
static float wire(float d2, float z, float r) { return length(float2(d2, z)) - r; }
static Look paper(float3 p, uint c) { Look m; m.col = lin(c) * (1 + .05 * fbm(p * 7) + .03 * noise(float3(p.x * 90, p.y * 30, p.z * 60))); m.rough = 1; m.sheen = m.col * .10; m.bs = 60; m.bh = .0006; return m; }
static Look board(float3 p, uint c) { Look m = paper(p, c); m.col = m.col * (1 + .10 * noise(p * 60)); return m; }
static Look timber(float3 p, uint a, uint b) { Look m = wood(p, lin(a), lin(b)); float pore = smoothstep(.35, .7, noise(float3(p.x * 14, p.y * 210, p.z * 90))); m.col = m.col * (1 - .30 * pore); m.coat = .7; m.coatrough = .20; return m; }
static float bubble(float2 p) { return smin(box2(p, float2(.64, .44), .34), tri2(p, float2(-.40, -.30), float2(-.02, -.34), float2(-.50, -.68)) - .03, .07); }
static float gear2(float2 p, float R, float h, float n) { return (length(p) - R - h * smoothstep(-.30, .30, cos(atan2(p.y, p.x) * n))) * .72; }
static float fold(float x) { return .24 * (abs(fract(x / .92 + .25) - .5) * 2 - .5); }
"""

REAL = {
    # Two enamel pin badges, blue over white, with an edge of polished steel
    "Messages": ("""
    { float3 q = p - float3(-.26, .26, -.12); float b = bubble(float2(-q.x, q.y)); ADD(push(b, q.z, .075, .035), 10) ADD(push(b + .055, q.z - .030, .055, .012), 11) }
    { float3 q = p - float3(.20, -.16, .13); float b = bubble(q.xy); ADD(push(b, q.z, .075, .035), 10) ADD(push(b + .055, q.z - .030, .055, .012), 12)
      ADD(egg(q - float3(clamp(round(q.x / .27), -1.0, 1.0) * .27, 0, .085), float3(.075, .075, .035)), 10) }
""", """
    if (id < 10.5) m = steel(lin(0xE4E2DC), .09); else if (id < 11.5) m = enamel(float3(.74, .71, .64) * (1 + .03 * fbm(p * 5))); else m = enamel(lin(0x0E4C9E) * (1 + .10 * fbm(p * 3)));
    if (id > 10.5) { m.coat = 1; m.coatrough = .05; }
"""),
    # A letter with a wax seal, and behind it one that shows its stamp
    "Mail": ("""
    { float3 q = p - float3(.14, .25, -.16); q = float3(rot(q.xy, .13), q.z); ADD(push(box2(q.xy, float2(.82, .52), .02), q.z, .022, .008), 10)
      float2 s = q.xy - float2(.62, .31); float edge = box2(s, float2(.125, .150), .0) + .010 * cos(s.x * 190) * cos(s.y * 190); ADD(push(edge, q.z - .026, .006, .002) * .6, 11) }
    { float3 q = p - float3(-.08, -.14, .06); q = float3(rot(q.xy, -.05), q.z); ADD(push(box2(q.xy, float2(.86, .56), .02), q.z, .030, .010), 12)
      float f = tri2(q.xy, float2(-.80, .53), float2(.80, .53), float2(0, -.10)) - .025; ADD(push(f, q.z - .040 - .012 * (q.y + .1), .010, .005), 13)
      float2 s = q.xy - float2(0, -.06); float a = atan2(s.y, s.x), r = length(s); float w = r - .185 - .016 * sin(a * 3 + 1) - .010 * sin(a * 7); float wax = push(w, q.z - .075, .034, .028); wax = max(wax, -push(r - .125, q.z - .115, .020, .010)); ADD(wax * .8, 14)
      ADD(push(heart2(s / .115 + float2(0, .55)) * .115, q.z - .094, .010, .006) * .8, 14) }
""", """
    if (id < 10.5) { m = paper(p, 0x9DB4C4); }
    else if (id < 11.5) { float3 q = p - float3(.14, .25, -.16); float2 s = rot(q.xy, .13) - float2(.62, .31); m = paper(p, 0xE8DFC8); if (max(abs(s.x) - .092, abs(s.y) - .118) < 0) { m.col = lin(0x2F7F78); if (s.y < -.02 + .05 * sin(s.x * 26)) m.col = lin(0x174E55); if (length(s - float2(.03, .05)) < .030) m.col = lin(0xF0B040); } }
    else if (id < 13.5) { m = paper(p, id < 12.5 ? 0xDCC79C : 0xE6D3AA); float3 q = p - float3(-.08, -.14, .06); float2 s = rot(q.xy, -.05); if (id < 12.5) { float k = min(seg2(s, float2(-.86, -.56), float2(-.05, .05)), seg2(s, float2(.86, -.56), float2(.05, .05))); m.col = m.col * (1 - .35 * smoothstep(.012, .0, k)); } }
    else { m = bakelite(p, 0x9A1414); m.coatrough = .16; }
"""),
    # A walnut frame on its foot, with a print of a mountain lake behind glass
    "Photos": ("""
    float3 q = tip(p - float3(0, .06, 0), -.10);
    { float o = box2(q.xy, float2(.98, .76), .03), i = box2(q.xy, float2(.76, .54), .01); float f = push(max(o, -i), q.z, .085, .025); f = max(f, -(length(float2(abs(o + .11) , q.z - .105)) - .030)); ADD(f * .9, 10) }
    ADD(push(box2(q.xy, float2(.78, .56), 0), q.z + .015, .020, .004), 11) ADD(push(abs(box2(q.xy, float2(.752, .532), .01)) - .010, q.z - .030, .012, .004), 13)
    ADD(box(tip(p - float3(0, -.36, -.34), .42), float3(.13, .50, .020), .015), 10)
""", """
    float3 q = tip(p - float3(0, .06, 0), -.10);
    if (id < 10.5) { bool side = abs(q.x) / .98 > abs(q.y) / .76 + (.98 - .76) * .12; float3 w = side ? float3(q.y, q.x, q.z) : q; m = timber(w * 1.3, 0x7A4524, 0x3A1C0D); }
    else if (id < 11.5) { m.col = float3(.70, .66, .58); m.rough = .9; m.coat = 1; m.coatrough = .015; float2 s = q.xy;
      if (max(abs(s.x) - .62, abs(s.y) - .41) < 0) { float y = s.y + .10; bool lake = y < 0; y = abs(y) * (lake ? 1.12 : 1.0); float x = s.x + (lake ? .012 * noise(float3(s.x * 3, s.y * 60, 1)) : 0.0);
        float3 c = mix(lin(0xE9B77E), lin(0x3E7FB4), smoothstep(.02, .42, y)); float far = .30 - .42 * abs(x - .22) + .045 * noise(float3(x * 9, 2, 5)) + .02 * noise(float3(x * 27, 2, 5)); if (y < far) c = mix(lin(0x5B6E90), lin(0xE8EEF4), smoothstep(-.02, .03, y - far + .12 + .05 * noise(float3(x * 20, y * 14, 3))));
        float near = .20 - .40 * abs(x + .34) + .040 * noise(float3(x * 8, 7, 5)); if (y < near) c = mix(lin(0x2A3A58), lin(0xB9C8DC), smoothstep(-.01, .02, y - near + .06 + .04 * noise(float3(x * 24, y * 16, 9)))); float trees = .035 + .030 * abs(noise(float3(x * 34, 1, 8))) + .03 * abs(x); if (y < trees) c = lin(0x12301F);
        if (lake) c = c * float3(.55, .72, .80) + .01; m.col = c * .85; } }
    else m = steel(lin(0xC79A4A), .20);
"""),
    # A folded road map, half open, with a red steel pin in it
    "Maps": ("""
    float3 q = tip(p - float3(0, -.10, 0), .12);
    { float s = (abs(q.z - fold(q.x)) - .009) * .86; ADD(max(s, box2(q.xy, float2(.92, .66), .012)) * .9, 10) }
    { float3 a = float3(.23, .02, fold(.23)), b = a + float3(.10, .56, .30); ADD(rod(q, a, b, .020), 11) ADD(length(q - b) - .165, 12) }
""", """
    float3 q = tip(p - float3(0, -.10, 0), .12);
    if (id < 10.5) { float2 s = q.xy; m = paper(p, 0xD9CDA6); float n = noise(float3(s * 2.6, 4)); if (n > .16) m.col = lin(0x86A860); float w = abs(s.y + .30 - .30 * s.x + .16 * sin(s.x * 5.0)); if (w < .062 || (s.x > .5 && s.y < -.36 + .1 * sin(s.x * 9))) m.col = lin(0x4C93BE);
      float2 g = float2(s.x + .10 * sin(s.y * 4), s.y + .08 * sin(s.x * 3.3)); float road = min(abs(fract(g.x * 2.1 + .2) - .5) / 2.1, abs(fract(g.y * 2.6 + .35) - .5) / 2.6); if (road < .017) m.col = lin(0xF6F0E0); if (abs(g.y - .15 + .22 * g.x) < .026) m.col = lin(0xE59A2C); if (abs(g.y - .15 + .22 * g.x) > .026 && abs(g.y - .15 + .22 * g.x) < .033) m.col = lin(0x8A5A1C);
      float k = abs(fract(s.x / .46 + .5) - .5) * .46; m.col = m.col * (.80 + .20 * smoothstep(0.0, .025, k)); if (box2(s, float2(.875, .615), 0) > 0) m.col = lin(0xE9E1C8); }
    else if (id < 11.5) m = steel(lin(0xE0E0DE), .10); else m = lacquer(lin(0xB0140F), .035);
"""),
    # Two number cubes of beech in a walnut tray, below them the month: a rail with twelve notches and a red peg
    "Calendar": ("""
    float3 q = p - float3(0, .06, 0);
    { float s = q.x > 0 ? 1.0 : -1.0; float3 c = q - float3(s * .435, .18, .02); c = float3(c.x, c.y, c.z); ADD(box(c, float3(.415, .415, .36), .035), 10) }
    ADD(box(q - float3(0, -.30, 0), float3(.98, .06, .46), .025), 11) ADD(box(q - float3(0, -.05, -.42), float3(.98, .31, .045), .025), 11) ADD(box(float3(abs(q.x) - .935, q.y + .15, q.z), float3(.045, .20, .46), .022), 11)
    { float3 b = q - float3(0, -.545, .02); float d = box(b, float3(.94, .165, .40), .030); float k = clamp(round(b.x / .145 + .5), -5.0, 6.0) * .145 - .0725; d = max(d, -(length(float2(b.x - k, b.y - .02)) - .040 + max(0.0, .34 - b.z))); ADD(d, 12) ADD(egg(b - float3(.3625, .02, .41), float3(.062, .062, .050)), 13) }
""", """
    float3 q = p - float3(0, .06, 0);
    if (id < 10.5) { float s = q.x > 0 ? 1.0 : -1.0; float3 c = q - float3(s * .435, .18, .02); m = timber(c.yxz * 1.4 + s, 0xD9B27C, 0xB4854E); m.coat = .3; if (c.z > .30 && num(c.xy / .60, s < 0 ? 2 : 7) < .072) { m.col = float3(.020, .019, .022); m.coat = .5; } }
    else if (id < 11.5) m = timber(q * 1.2, 0x6E3D20, 0x3A1D0E); else if (id < 12.5) m = timber(q * 1.2 + 4, 0xC99C64, 0xA27443); else m = lacquer(lin(0xB3190F), .05);
"""),
    # A record player seen from the corner: walnut, a black record, an arm of steel
    "Music": ("""
    float3 q = tip(p - float3(0, -.02, 0), .62);
    ADD(box(q, float3(1.0, .15, .76), .035), 10) ADD(box(q - float3(0, .152, 0), float3(.955, .012, .715), .008), 11) ADD(cyl(float3(abs(q.x) - .82, q.y + .19, abs(q.z) - .58), .10, .05, .015), 14)
    { float3 d = q - float3(-.24, .20, .02); ADD(cyl(d, .660, .036, .012), 12) ADD(cyl(d - float3(0, .044, 0), .640, .010, .004), 13) ADD(cyl(d - float3(0, .075, 0), .020, .030, .010), 12) }
    { float3 b = float3(.74, .20, -.44); ADD(cyl(q - b, .150, .045, .015), 12) ADD(cyl(q - b - float3(0, .10, 0), .070, .10, .015), 12) float3 a = float3(.74, .33, -.44), c = float3(.70, .33, .16), e = float3(.36, .285, .44);
      ADD(smin(rod(q, a, c, .026), rod(q, c, e, .026), .02), 12) ADD(rod(q, a, a + float3(.012, 0, -.17), .026), 12) ADD(cyl((q - a - float3(.012, 0, -.20)).xzy, .078, .060, .015), 14)
      { float3 t = q - e; t = float3(rot(t.xz, -.88), t.y); ADD(box(float3(t.x - .02, t.y, t.z), float3(.085, .042, .024), .012), 14) } }
    ADD(cyl(q - float3(.76, .195, .50), .085, .035, .012), 12) ADD(egg(q - float3(.52, .17, .62), float3(.026, .02, .026)), 15)
""", """
    float3 q = tip(p - float3(0, -.02, 0), .62); float3 d = q - float3(-.24, .20, .02); float r = length(d.xz);
    if (id < 10.5) m = timber(q * 1.1, 0x8A4B26, 0x42200F); else if (id < 11.5) m = brushed(q, 0xB9B8B4, .30); else if (id < 12.5) m = r < .67 ? spun(d.xzy, float3(0), 0xE0DED8, .16) : steel(lin(0xE6E4DE), .08);
    else if (id < 13.5) { m.col = float3(.010); m.coat = 1; m.coatrough = .07 + .05 * sin(r * 620); float a = atan2(d.z, d.x); m.glow = float3(.12) * pow(abs(cos(a - 2.25)), 40.0) + float3(.05) * pow(abs(cos(a - .6)), 60.0); if (abs(r - .50) < .004 || abs(r - .37) < .004) m.col = float3(.03);
      if (r < .235) { m = paper(p, 0xD8571C); if (r > .195 && r < .205) m.col = lin(0xF3DDB0); if (abs(d.z) < .012 && abs(d.x) > .07 && abs(d.x) < .16) m.col = lin(0xF3DDB0); } }
    else if (id < 14.5) m = black(.25); else m = lit(0xFF8A1E);
"""),
    # An umbrella of wet blue cloth, open, with a wooden handle
    "Weather": ("""
    float3 q = p - float3(.02, .04, 0); q = float3(rot(q.xy, -.34), q.z);
    { float3 c = q - float3(0, -.36, 0); float r = length(c), a = atan2(q.z, q.x); float k = abs(sin(a * 4)); float shell = abs(r - .98 - .030 * k) - .010; ADD(max(shell, .06 + .095 * k - q.y) * .72, 10)
      float s = 6.28319 / 8; float b = round(a / s) * s; float3 e = float3(q.x * cos(b) + q.z * sin(b), q.y, q.z * cos(b) - q.x * sin(b)); ADD(rod(e, float3(.885, .062, 0), float3(.925, .020, 0), .020), 11) ADD(rod(e, float3(.02, .20, 0), float3(.52, .43, 0), .010), 11) }
    ADD(rod(q, float3(0, .60, 0), float3(0, -.62, 0), .024), 11) ADD(rod(q, float3(0, .60, 0), float3(0, .76, 0), .030), 11)
    ADD(wire(min(seg2(q.xy, float2(0, -.46), float2(0, -.76)), arc2(q.xy, float2(.17, -.76), .17, -1.5708, 1.5708)), q.z, .052), 12)
    for (int i = 0; i < 11; i++) { float t = float(i), a = 1.1 + 2.4 * t, b = .22 + .075 * t; float3 g = float3(sin(b) * cos(a), cos(b), sin(b) * sin(a)); float k = abs(sin(a * 4)); ADD(length(q - float3(0, -.36, 0) - g * (.990 + .030 * k)) - .022 - .010 * fract(t * .37), 13) }
""", """
    float3 q = p - float3(.02, .04, 0); q = float3(rot(q.xy, -.34), q.z);
    if (id < 10.5) { float a = atan2(q.z, q.x); float k = abs(sin(a * 4)); m = cloth(p, lin(length(q - float3(0, -.36, 0)) < .985 + .030 * k ? 0x0A2A55 : 0x0D4F9E)); m.coat = .55; m.coatrough = .22; m.col = m.col * (.72 + .28 * smoothstep(.0, .07, k)); }
    else if (id < 11.5) m = steel(lin(0xDCDCD8), .10); else if (id < 12.5) m = timber(q.yxz * 1.6, 0x8E5026, 0x54290F); else { m = enamel(float3(.30, .46, .62)); m.coat = 1; m.coatrough = .01; m.glow = float3(.05, .09, .14); }
"""),
    # A folder of strong cardboard, papers looking out, a red cloth tab
    "Files": ("""
    float3 q = p - float3(0, .02, 0);
    ADD(push(min(box2(q.xy, float2(.90, .64), .05), box2(q.xy - float2(-.48, .60), float2(.32, .14), .06)), q.z + .15, .018, .008), 10)
    for (int i = 0; i < 4; i++) { float t = float(i); float3 b = q - float3(-.02 + .03 * sin(t * 2.3), .10 - .035 * t, -.10 + .045 * t); b = float3(rot(b.xy, .03 * sin(t * 4 + 1)), b.z); ADD(push(box2(b.xy, float2(.80, .62), .01), b.z, .010, .003), 11) }
    { float3 f = q - float3(0, -.64, .07); f = float3(f.x, f.y * .966 + f.z * .259, f.z * .966 - f.y * .259); ADD(push(box2(f.xy - float2(0, .52), float2(.92, .53), .06), f.z, .018, .008), 10) ADD(push(box2(f.xy - float2(.56, 1.00), float2(.17, .16), .02), f.z - .004, .026, .010), 12)
      ADD(length(float3(abs(f.x) - .80, f.y - .10, (f.z - .02) * 1.6)) - .035, 13) }
""", """
    if (id < 10.5) { m = board(p, 0xB98A4C); m.coat = .2; m.coatrough = .5; } else if (id < 11.5) { m = paper(p, 0xE6E0D2); float3 q = p; if (q.y > .30 && abs(fract(q.y * 17) - .5) < .13 && abs(q.x + .05) < .58) m.col = m.col * .55; } else if (id < 12.5) { m = cloth(p, lin(0xA01712)); float g = noise(p * float3(150, 150, 20)); m.col = m.col * (1 + .25 * g); } else m = steel(lin(0xD0A050), .14);
"""),
    # A gear of steel, and in it a small one of brass
    "Settings": ("""
    { float r = length(p.xy); float a = atan2(p.y, p.x), s = 6.28319 / 5; float g = gear2(p.xy, .81, .155, 12); float2 c = rot(p.xy, round((a - .3) / s) * s + .3); float holes = length((c - float2(.555, 0)) * float2(1, .82)) - .145;
      float d = push(max(g, -holes), p.z, .135, .025); d = max(d, -(push(abs(r - .555) - .195, p.z - .150, .045, .012))); ADD(d * .85, 10) ADD(disc(p, .30, .165, .02), 10) }
    { float3 q = p - float3(0, 0, .235); float g = gear2(rot(q.xy, .15), .330, .085, 10); ADD(push(g, q.z, .065, .018) * .9, 11) ADD(disc(q - float3(0, 0, .05), .19, .045, .015), 11)
      float2 b = abs(rot(q.xy, .2)); float hex = max(b.x * .866 + b.y * .5, b.y) - .105; ADD(push(hex, q.z - .125, .055, .015), 12) ADD(disc(q - float3(0, 0, .175), .050, .030, .012), 12) }
""", """
    if (id < 10.5) { m = spun(p, float3(0), 0xC9CCD0, .22); float r = length(p.xy); m.glow = float3(.10, .11, .13) * smoothstep(.2, .9, n.z); if (r > .36 && r < .75 && n.z > .9) { m.col = m.col * .75; m.rough = .34; } } else if (id < 11.5) { m = spun(p, float3(0), 0xD9A03C, .16); m.glow = lin(0xD9A03C) * .10 * smoothstep(.2, .9, n.z); } else m = steel(lin(0xE8E8E6), .09);
"""),
    # A market stall: a striped cloth roof, a wooden counter, three heaps of fruit
    "Store": ("""
    float3 q = p - float3(0, .06, 0);
    { float3 r = q - float3(0, .62, .06); r = float3(r.x, r.y * .906 + r.z * .423, r.z * .906 - r.y * .423); float sag = .018 * cos(r.x * 26.18); ADD(box(r + float3(0, sag * .6, 0), float3(.96, .020, .60), .012) * .85, 10)
      float x = abs(fract(q.x / .24) - .5) * .24; float low = q.y - .20 + sqrt(max(.0, .0144 - x * x)) * .75; ADD(max(push(abs(q.x) - .96, q.z - .598 - .010 * cos(q.x * 26.18), .014, .006), max(-low, q.y - .375)) * .8, 10) }
    { float3 b = float3(abs(q.x) - .86, q.y - .10, abs(q.z) - .44); ADD(box(b + float3(0, .12, 0), float3(.035, .86 + .0 * b.x, .035), .008) + max(0.0, (q.z > 0 ? q.y - .26 : q.y - .80)) * .5, 11) }
    ADD(box(q - float3(0, -.56, 0), float3(.90, .30, .42), .015), 12) ADD(box(q - float3(0, -.245, .02), float3(.96, .030, .50), .012), 11) ADD(box(q - float3(0, -.86, 0), float3(.94, .035, .46), .012), 11)
    for (int k = 0; k < 3; k++) { float t = float(k) - 1; float3 c = q - float3(t * .60, -.13, .14); ADD(max(box(c, float3(.265, .095, .27), .015), -box(c - float3(0, .06, 0), float3(.235, .10, .24), .01)), 11)
      float3 g = float3(c.x - clamp(round(c.x / .155), -1.0, 1.0) * .155, c.y - .075, c.z - clamp(round(c.z / .155), -1.0, 1.0) * .155); ADD(length(g) - .080, 13 + k) float3 e = float3(abs(c.x) - .078, c.y - .185, abs(c.z) - .078); ADD(length(e) - .080, 13 + k) }
""", """
    float3 q = p - float3(0, .06, 0);
    if (id < 10.5) { m = cloth(p, lin(fract(q.x / .48 + .25) < .5 ? 0xB3170F : 0xE8DCC0)); } else if (id < 11.5) m = timber(q * 1.3, 0x9A6233, 0x5E3517);
    else if (id < 12.5) { m = timber(q.yxz * 1.3, 0x2C7A5A, 0x1C5B41); float k = abs(fract(q.x / .20) - .5) * .20; m.col = m.col * (.35 + .65 * smoothstep(.0, .010, .1 - k)); }
    else { m = lacquer(lin(id < 13.5 ? 0xC4170E : id < 14.5 ? 0xE57A08 : 0x5E9E1C) * (1 + .25 * fbm(p * 7)), .16); m.coat = .7; }
"""),
    # A spiral notebook with dotted paper and a pencil on it
    "Notes": ("""
    float3 q = p; float3 s = float3(q.xy - float2(.04, 0), q.z);
    ADD(push(box2(s.xy, float2(.72, .90), .05), q.z + .085, .016, .008), 10) ADD(push(box2(s.xy - float2(.005, 0), float2(.695, .875), .035), q.z + .005, .070, .010), 11)
    { float y = clamp(round(q.y / .135), -6.0, 6.0) * .135; float3 r = float3(q.x + .665, q.y - y, q.z + .005); ADD(length(float2(length(float2(r.x, r.z)) - .118, r.y)) - .017, 12) }
    { float2 b = rot(q.xy - float2(.16, -.10), .92); float z = q.z - .150; float2 v = abs(float2(b.y, z)); float hex = max(v.x * .866 + v.y * .5, v.y); float tipx = b.x + .52; float cone = length(float2(b.y, z)) * .93 - (tipx + .27) * .30;
      ADD(max(hex - .072, max(-tipx - .02, b.x - .55)) * .9, 13) ADD(max(max(max(hex - .070, cone * .95), b.x + .50), -(b.x + .735)) * .9, 14) ADD(max(cone * .95, b.x + .725) * .9, 15)
      ADD(max(length(float2(b.y, z)) - .076 + .004 * cos(b.x * 190), abs(b.x - .60) - .060), 12) ADD(max(length(float2(b.y, z)) - .070, abs(b.x - .70) - .055), 16) }
""", """
    if (id < 10.5) { m = board(p, 0x173B63); m.coat = .3; m.coatrough = .35; }
    else if (id < 11.5) { m = paper(p, 0xEBE4D2); if (n.z > .8) { float2 g = float2(fract(p.x / .105 + .25) - .5, fract(p.y / .105) - .5) * .105; if (length(g) < .0125 && p.x > -.46) m.col = lin(0x6C7C90); float y = p.y / .135; if (length(float2(p.x + .555, (y - round(y)) * .135)) < .026) m.col = float3(.03); } else m.col = m.col * (.80 + .20 * sin(p.z * 420)); }
    else if (id < 12.5) m = steel(lin(0xDEDEDA), .10); else if (id < 13.5) m = lacquer(lin(0xD79A08), .07); else if (id < 14.5) m = timber(p * 2, 0xD8AE78, 0xBE8E58); else if (id < 15.5) m = black(.30); else { m.col = lin(0xC4574F); m.rough = .9; }
"""),
    # An arcade stick: a wooden box, a black plate, a steel shaft with a red ball, two buttons
    "Games": ("""
    float3 q = tip(p - float3(0, -.26, 0), .42);
    ADD(box(q, float3(.96, .22, .66), .05), 10) ADD(box(q - float3(0, .222, 0), float3(.89, .016, .59), .012), 11) ADD(length(float3(abs(q.x) - .80, (q.y - .236) * 1.6, abs(q.z) - .50)) - .034, 12)
    { float3 a = float3(-.36, .24, 0), b = float3(-.44, .98, .04); ADD(egg(q - a, float3(.24, .10, .24)), 13) ADD(cyl(q - a, .27, .018, .008), 12) ADD(rod(q, a, b, .048), 12) ADD(length(q - b) - .245, 14) }
    { float3 c = q - float3(.24, .245, .18); ADD(cyl(c, .195, .040, .015), 13) ADD(smin(cyl(c - float3(0, .06, 0), .150, .050, .030), egg(c - float3(0, .10, 0), float3(.135, .035, .135)), .02), 15) }
    { float3 c = q - float3(.63, .245, -.16); ADD(cyl(c, .195, .040, .015), 13) ADD(smin(cyl(c - float3(0, .06, 0), .150, .050, .030), egg(c - float3(0, .10, 0), float3(.135, .035, .135)), .02), 16) }
""", """
    float3 q = tip(p - float3(0, -.26, 0), .42);
    if (id < 10.5) m = timber(q * 1.1, 0x9C5A2C, 0x552A11); else if (id < 11.5) { m = black(.30); m.col = float3(.018, .019, .024); } else if (id < 12.5) m = steel(lin(0xE6E6E2), .07); else if (id < 13.5) m = black(.18); else if (id < 14.5) m = lacquer(lin(0xB3100C), .025); else if (id < 15.5) m = lacquer(lin(0xE09A06), .05); else m = lacquer(lin(0x0D5FA8), .05);
"""),
    # A stethoscope: steel, and a dark green tube laid in a loop
    "Health": ("""
    float3 q = p - float3(-.20, .10, 0); float3 a = float3(abs(q.x), q.y, q.z);
    { float2 e = float2(.30, .80), k = float2(.40, .40), v = float2(.055, .02); float d = smin(seg2(a.xy, e, k), seg2(a.xy, k, v), .10); ADD(wire(d, q.z, .036), 11) ADD(egg(float3(rot(a.xy - float2(.285, .845), .35), q.z), float3(.058, .085, .058)), 12) }
    { float d = min(seg2(a.xy, float2(.075, .07), float2(0, -.12)), seg2(q.xy, float2(0, -.10), float2(0, -.32))); d = smin(d, arc2(q.xy, float2(.42, -.34), .42, -1.5708, 1.5708), .03); d = smin(d, seg2(q.xy, float2(.84, -.34), float2(.84, .10)), .03); ADD(wire(d, q.z, .060), 10) }
    { float3 c = q - float3(.84, .38, .03); ADD(rod(q, float3(.84, .06, 0), float3(.84, .24, .02), .044), 11) ADD(disc(c, .270, .060, .025), 11) ADD(disc(c - float3(0, 0, .055), .225, .030, .010), 13) ADD(wire(length(c.xy) - .235, c.z - .070, .030), 12) ADD(disc(c + float3(0, 0, .09), .15, .06, .03), 11) }
""", """
    float3 c = p - float3(.64, .48, .03);
    if (id < 10.5) { m = lacquer(lin(0x07523F), .20); m.coat = .7; } else if (id < 11.5) { m = c.x * c.x + c.y * c.y < .09 ? spun(c, float3(0), 0xDADAD6, .15) : steel(lin(0xDCDCD8), .09); } else if (id < 12.5) m = black(.35); else { m = enamel(float3(.62, .60, .55)); m.coatrough = .18; if (abs(length(c.xy) - .15) < .004) m.col = m.col * .6; }
"""),
}
