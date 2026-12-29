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
}
