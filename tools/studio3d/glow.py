"""Soft Glow: small painted models with swollen edges, each in its true color, warm and creamy. Light shines through where a thing is thin, so its rim is always lighter than its middle.
A thing: (shape, its colors from id 10 on)."""

STUFF = """
// a flat outline blown up like a cushion: r how far the edge is round, h how thick it is in the middle
static float puff(float d2, float z, float r, float h) { return (length(float2(max(d2 + r, 0.0), z * r / h)) - r) * min(1.0, h / r) * .92; }
static float3 creamy(float3 c) { return mix(c, float3(1.0, .90, .74), .52); }
static Look soft(float3 p, float3 n, uint c) { Look m; float3 k = lin(c); float e = pow(1 - clamp(n.z, 0.0, 1.0), 1.7), up = smoothstep(-.3, 1.0, dot(n, normalize(float3(-.52, .72, .50))));
    m.col = k * (1 + .04 * fbm(p * 5)); m.rough = .95; m.coat = .30; m.coatrough = .50; m.sheen = creamy(k) * .22; float pale = smoothstep(.45, .85, min(k.x, k.y)); m.glow = k * (.10 + .20 * pale) * float3(1.04, 1.0, .90) + creamy(k) * ((.90 - .35 * pale) * e + .13 * up * up * up); return m; }
static Look dark(float3 p, float3 n, uint c) { Look m = soft(p, n, c); m.coat = .9; m.coatrough = .16; return m; }
static Look stuff(float id, float3 p, float3 n) { Look m; return m; }
"""


def dye(*c):
    """The colors of the parts, from id 10 on. A color that begins with ! is shiny."""
    return "\n".join(f"{'else ' if k else ''}if (id < {10.5 + k}) m = {'dark' if v[0] == '!' else 'soft'}(p, n, 0x{v.lstrip('!')});" for k, v in enumerate(c)) + "\n"


THINGS = {
    # The handset of a telephone, red, with cream ends
    "phone": ("""
    float3 q = float3(rot(p.xy, -.78), p.z); float t = clamp(atan2(q.x, q.y + 1.05), -.62, .62); float3 c = float3(q.x - sin(t) * 1.45, q.y + 1.05 - cos(t) * 1.45, q.z); float grip = length(c * float3(1, 1, .95)) - .205;
    float3 e = float3(abs(q.x) - .84, q.y - .02, q.z); e = float3(rot(e.xy, -.30), e.z); float cup = box(e + float3(0, .10, 0), float3(.30, .27, .30), .24); ADD(smin(grip, cup, .22) * .85, 10)
    ADD(box(e + float3(0, .36, 0), float3(.245, .09, .245), .085), 11)
""", dye("E8442F", "FFE9C4")),
    # Two bubbles: a blue one that speaks and a cream one that answers
    "messages": ("""
    { float2 a = p.xy - float2(-.16, .26); float d = box2(a, float2(.80, .58), .42); d = smin(d, tri2(p.xy, float2(-.66, -.10), float2(-.18, -.22), float2(-.78, -.62)) - .05, .12); ADD(puff(d, p.z, .26, .22), 10)
      for (int i = -1; i < 2; i++) ADD(egg(p - float3(-.16 + .34 * i, .28, .22), float3(.105, .105, .075)), 11) }
    { float2 a = p.xy - float2(.44, -.42); float d = box2(a, float2(.52, .34), .30); d = smin(d, tri2(p.xy, float2(.50, -.60), float2(.84, -.52), float2(.92, -.98)) - .04, .10); ADD(puff(d, p.z - .26, .20, .17), 11) }
""", dye("2E8FE6", "FFF0D6")),
    # An envelope of cream paper with a seal of red wax
    "mail": ("""
    float d = box2(p.xy, float2(1.0, .70), .20); ADD(puff(d, p.z, .18, .19), 10)
    { float f = tri2(p.xy, float2(-.84, .62), float2(.84, .62), float2(0, -.10)) - .10; ADD(puff(f, p.z - .15, .12, .12), 11) }
    { float3 s = p - float3(0, -.12, .27); ADD(puff(length(s.xy) - .22 - .014 * cos(atan2(s.y, s.x) * 7), s.z, .09, .08), 12) float2 h2 = (s.xy + float2(0, .10)) / .19; ADD(puff(heart2(h2) * .19, s.z - .075, .05, .035), 13) }
""", dye("FFDFA6", "FFF0D2", "D93A2B", "FF8B70")),
    # A camera, teal and cream, with a wide round lens
    "camera": ("""
    float3 q = p + float3(0, .08, 0); float d = box2(q.xy, float2(1.0, .66), .26); ADD(puff(d, q.z, .20, .30), 10)
    ADD(puff(box2(q.xy - float2(0, .62), float2(.36, .20), .12), q.z, .12, .22), 10)
    { float e = max(abs(q.y - .33) - .11, d + .03); ADD(max(push(d - .012, q.z, .305, .12), abs(q.y - .30) - .10) * .8, 11) }
    { float3 l = q - float3(0, -.08, .28); float r = length(l.xy); ADD(puff(r - .50, l.z, .14, .18), 11) ADD(puff(r - .38, l.z - .14, .10, .10), 12) ADD(egg(l - float3(0, 0, .18), float3(.27, .27, .12)), 13) ADD(egg(l - float3(-.10, .11, .27), float3(.07, .055, .03)), 11) }
    ADD(box(q - float3(-.68, .70, 0), float3(.16, .10, .14), .08), 14) ADD(egg(q - float3(.70, .32, .31), float3(.12, .09, .06)), 14)
""", dye("1E9C94", "FFEBC8", "274B63", "!16283F", "F9A72B")),
    # A picture in a wooden frame: hills, a sun, a pale sky
    "photos": ("""
    float d = box2(p.xy, float2(.98, .80), .16); ADD(max(puff(d, p.z, .14, .18), -(d + .20)), 10) ADD(push(d + .17, p.z - .02, .05, .02), 11)
    ADD(egg(p - float3(.30, .26, .07), float3(.17, .17, .09)), 12)
    { float cut = d + .195; float a = length(p.xy - float2(-.34, -.92)) - .92, b = length(p.xy - float2(.52, -1.10)) - .86; ADD(max(puff(a, p.z - .06, .16, .08), cut), 13) ADD(max(puff(b, p.z - .08, .16, .09), cut), 14) }
""", dye("B5652B", "8CCBF2", "FFB52E", "3E9E58", "8CC63F")),
    # A folded map with a red pin
    "maps": ("""
    float3 q = p + float3(0, .28, 0); { float x = clamp(q.x, -.92, .92); float k = abs(fract((x + .96) / .96) - .5) * 2; float3 s = float3(q.x, q.y - .10 * k, q.z - .20 * k + .10); float d = box2(s.xy, float2(.96, .58), .12); float b = puff(d, s.z, .07, .07) * .72;
      float road = abs(s.y - .20 * sin(s.x * 3.0 + .6)) - .075; float lake = length((s.xy - float2(-.52, -.26)) * float2(.8, 1.2)) - .20; ADD(b, road < 0 ? 11.0 : (lake < 0 ? 12.0 : 10.0)) }
    { float3 s = p - float3(.24, -.32, .26); ADD(pin(s, .05, .36, .82), 13) ADD(egg(s - float3(-.115, .90, .29), float3(.165, .165, .10)), 14) }
""", dye("9CCB62", "FFF0CF", "58B4E8", "E8402E", "FFF0D8")),
    # A calendar: cream page, red head, one day marked
    "calendar": ("""
    float3 q = p + float3(0, .06, 0); float d = box2(q.xy, float2(.88, .86), .24); ADD(puff(d, q.z, .18, .22), 10) ADD(max(puff(d - .012, q.z, .18, .235), .36 - q.y), 11)
    for (int i = -1; i < 2; i += 2) ADD(rod(q, float3(.42 * i, .74, .16), float3(.42 * i, 1.02, .10), .085), 12)
    { float2 g = q.xy - float2(0, -.24); float2 c = float2(clamp(round(g.x / .42), -1.0, 1.0) * .42, clamp(round(g.y / .38), -.5, .5) * .38); c.y = g.y > 0 ? .19 : -.19; float b = egg(float3(g - c, q.z - .215), float3(.135, .125, .06)); ADD(b, c.x > .2 && c.y < 0 ? 11.0 : 13.0) }
""", dye("FFEFD2", "E54B38", "8A5A3C", "EBC58C")),
    # An alarm clock with two bells
    "clock": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy); ADD(rod(q, float3(-.45, -.60, 0), float3(-.62, -.86, .04), .095), 12) ADD(rod(q, float3(.45, -.60, 0), float3(.62, -.86, .04), .095), 12)
    ADD(puff(r - .80, q.z, .22, .30), 10) ADD(puff(r - .60, q.z - .23, .10, .10), 11)
    { float3 b = float3(abs(q.x) - .52, q.y - .76, q.z); float2 v = rot(b.xy, -.62); float3 e = float3(v.x, v.y, b.z); ADD(max(egg(e, float3(.33, .27, .30)), -e.y - .03) * .9, 13) } ADD(rod(q, float3(0, .78, 0), float3(0, 1.00, 0), .06), 12) ADD(egg(q - float3(0, 1.02, 0), float3(.13, .09, .10)), 12)
    ADD(rod(q, float3(0, 0, .35), float3(-.22, .20, .35), .055), 14) ADD(rod(q, float3(0, 0, .36), float3(.20, .36, .36), .045), 14) ADD(egg(q - float3(0, 0, .37), float3(.085, .085, .06)), 10)
""", dye("E9533B", "FFF1D8", "9A6238", "FBB52F", "3D2F3E")),
    # A guitar of honey-colored wood
    "music": ("""
    float3 q = float3(rot(p.xy - float2(-.02, -.02), .62), p.z); float d = smin(length(q.xy - float2(0, -.62)) - .50, length(q.xy - float2(0, -.02)) - .345, .22); ADD(puff(d, q.z, .20, .23), 10) ADD(max(puff(d - .015, q.z, .20, .17), abs(q.z) - .12), 11)
    ADD(egg(q - float3(0, -.20, .215), float3(.165, .165, .05)), 12) ADD(box(q - float3(0, -.72, .235), float3(.22, .055, .05), .04), 11)
    ADD(box(q - float3(0, .62, .17), float3(.085, .66, .075), .055), 11) ADD(puff(box2(q.xy - float2(0, 1.26), float2(.155, .20), .07), q.z - .15, .07, .10), 13) for (int i = -1; i < 2; i += 2) for (int j = 0; j < 2; j++) ADD(egg(q - float3(.215 * i, 1.18 + .17 * j, .15), float3(.080, .060, .06)), 14)
    ADD(box(q - float3(0, .16, .262), float3(.045, .92, .010), .008), 14)
""", dye("F2A03A", "8C4A24", "4A2618", "A85A2A", "FFEFD0")),
    # A sun behind a cloud, and it rains three drops
    "weather": ("""
    { float3 q = p - float3(.40, .40, -.20); float a = atan2(q.y, q.x); ADD(puff(length(q.xy) - .36, q.z, .22, .22), 10) float k = round(a / .62831853) * .62831853; float2 c = rot(q.xy, k); ADD(rod(float3(c, q.z), float3(.475, 0, 0), float3(.560, 0, 0), .066), 10) }
    ADD(puffs(p - float3(-.08, -.06, .10)) * .95, 11)
    { float x = clamp(round((p.x + .08) / .46), -1.0, 1.0) * .46 - .08; ADD(pin(p - float3(x, -.84 + .10 * abs(x + .08), .10), .115, .02, .24), 12) }
""", dye("FFB21E", "FFF3E0", "3C9BEA")),
    # A gear wheel with round teeth, slate blue, a cream hub
    "settings": ("""
    float r = length(p.xy), a = atan2(p.y, p.x), s = 6.2831853 / 8; float2 c = rot(p.xy, round(a / s) * s); float d = smin(r - .70, box2(c - float2(.76, 0), float2(.22, .185), .13), .12); d = max(d, .27 - r); ADD(puff(d, p.z, .13, .23), 10)
    { float2 v = float2(r - .37, p.z - .15); ADD(length(v * float2(1, 1.1)) - .115, 11) }
""", dye("3D6FB0", "FFE3B0")),
    # A small shop with a striped awning
    "store": ("""
    float3 q = p + float3(0, .04, 0); ADD(box(q - float3(0, -.36, -.06), float3(.78, .56, .34), .10), 10) ADD(box(q - float3(0, -.90, .0), float3(.92, .085, .48), .07), 14)
    { float x = clamp(round(q.x / .37), -2.0, 2.0); float3 c = float3(q.x - .37 * x, q.y - .40, q.z - .20); c = float3(c.x, rot(c.yz, .42)); float w = box(c, float3(.190, .42, .14), .055); w = min(w, egg(float3(q.x - .37 * x, q.y - .06, q.z - .44), float3(.195, .16, .14))); ADD(w * .9, abs(fmod(abs(x), 2.0)) < .5 ? 11.0 : 12.0) }
    ADD(box(q - float3(-.36, -.50, .28), float3(.19, .34, .05), .045), 13) ADD(egg(q - float3(-.24, -.52, .34), float3(.035, .035, .03)), 10) ADD(box(q - float3(.28, -.42, .28), float3(.30, .22, .05), .045), 15)
""", dye("FFE6BC", "E8493A", "FFF3E0", "2F8F83", "A8683C", "8AD0F0")),
    # A heart with a pulse across it
    "health": ("""
    float2 a = (p.xy + float2(0, .92)) / 1.60; float d = heart2(a) * 1.60 - .05; ADD(puff(d, p.z, .33, .32) * .9, 10)
    { float l = 1e9; float2 v[6] = { float2(-.60, .10), float2(-.26, .10), float2(-.10, .40), float2(.10, -.22), float2(.26, .10), float2(.60, .10) }; for (int i = 0; i < 5; i++) l = min(l, length(float2(rod(float3(p.xy, 0), float3(v[i], 0), float3(v[i + 1], 0), 0.0), p.z - .31)) - .062); ADD(l, 11) }
""", dye("E63B45", "FFF0DC")),
    # A hamburger: bun, lettuce, cheese, meat
    "food": ("""
    { float3 q = p - float3(0, .20, 0); float t = egg(q, float3(.96, .66, .86)); ADD(-smin(-t, q.y - .02, .16) * .9, 10) float3 v = q / float3(.96, .66, .86); for (int i = 0; i < 7; i++) { float a = i * 2.4 + .4, b = .22 + .105 * i; float3 s = normalize(float3(sin(a) * b, 1.05 - .55 * b, cos(a) * b + .30)); ADD(egg(q - s * float3(.95, .655, .85), float3(.060, .040, .045)), 14) } }
    { float a = atan2(p.z, p.x), r = length(p.xz * float2(1, 1.10)); ADD(length(float2(max(r - .86, 0.0), (p.y - .10 - .045 * sin(a * 11) * smoothstep(.5, .9, r)))) * .7 - .062, 11) }
    ADD(cyl(p + float3(0, .16, 0), .90, .135, .13), 12) { float3 c = p + float3(0, .005, 0); float3 k = float3(rot(c.xz, .62), 0); float dip = .14 * smoothstep(.72, 1.05, max(abs(k.x), abs(k.y))); ADD(box(float3(k.x, c.y + dip, k.y), float3(.80, .040, .80), .035) * .8, 13) }
    ADD(cyl(p + float3(0, .50, 0), .90, .22, .19), 10)
""", dye("E8963C", "7DBB3A", "7A3E22", "FFC02E", "FFEBC0")),
    # A cream house with a red roof and a round bush
    "home": ("""
    float3 q = p + float3(0, .06, 0); ADD(push(smin(box2(q.xy - float2(0, -.38), float2(.66, .50), .10), tri2(q.xy, float2(-.60, .02), float2(.60, .02), float2(0, .62)) - .06, .03), q.z, .42, .09), 10)
    { float2 a = float2(abs(q.x), q.y - .84); float2 c = rot(a, -.755); ADD(push(box2(c - float2(.52, 0), float2(.66, .125), .12), q.z, .55, .12), 11) } ADD(box(q - float3(.42, .72, -.10), float3(.125, .28, .125), .06), 12)
    ADD(box(q - float3(-.20, -.52, .42), float3(.175, .32, .05), .045), 13) ADD(egg(q - float3(-.09, -.54, .48), float3(.035, .035, .03)), 14) ADD(box(q - float3(.30, -.36, .42), float3(.19, .19, .05), .045), 14)
    ADD(egg(q - float3(.74, -.72, .34), float3(.27, .25, .25)), 15) ADD(box(q - float3(0, -.92, 0), float3(.96, .07, .62), .065), 15)
""", dye("FFE9C6", "DD4B35", "B56A44", "2D7F8E", "FFC23D", "74B544")),
    # The head of a ginger cat
    "pets": ("""
    float3 q = p + float3(0, .08, 0); float h_ = egg(q, float3(.94, .78, .66)); { float3 e = float3(abs(q.x) - .60, q.y - .62, q.z); float2 v = rot(e.xy, -.40); float t = puff(tri2(v, float2(-.25, -.30), float2(.25, -.30), float2(0, .26)) - .10, e.z, .16, .17); ADD(smin(h_, t, .14) * .9, 10) float u_ = puff(tri2(v, float2(-.13, -.12), float2(.13, -.12), float2(0, .17)) - .05, e.z - .13, .08, .08); ADD(u_, 12) }
    { float3 e = float3(abs(q.x) - .17, q.y + .27, q.z - .56); ADD(egg(e, float3(.23, .185, .18)), 11) } ADD(egg(q - float3(0, -.14, .735), float3(.095, .065, .06)), 12)
    { float3 e = float3(abs(q.x) - .37, q.y - .10, q.z - .565); ADD(egg(e, float3(.115, .145, .08)), 13) ADD(egg(e - float3(-.03, .055, .065), float3(.035, .040, .025)), 14) }
    for (int i = -1; i < 2; i++) { float3 a = float3(.17 * i, .50 - .03 * abs(i), 0); float z = .66 * sqrt(1 - pow(a.y / .78, 2.0) - pow(a.x / .94, 2.0)); ADD(rod(q, float3(a.x, a.y, z), float3(a.x * .9, a.y + .15, z - .17), .045), 15) }
""", dye("F2953A", "FFF0D8", "F08A78", "!2E2026", "FFF8EC", "C2601E")),
}
